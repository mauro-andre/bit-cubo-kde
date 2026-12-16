#!/usr/bin/env python3
"""Gera os wallpapers Wave oficiais e previews das alternativas (dev-time).

Paleta oficial: A ("Ameixa + Menta") + sombra preset "strong".
Alternativas mantidas para preview: B ("100% Marca") e C ("Aurora fria").

Os PNGs de origem (Wave originais, sem sombra e com as cores antigas) ficam em
wallpapers/src/; o script sempre lê deles, nunca dos arquivos finais. Este
script:
  1. detecta as 7 curvas de fronteira entre as faixas (a geometria é a mesma no
     dark e no light; a detecção combina as duas imagens base sem logo);
  2. reconstrói as curvas que saem da tela (C1 acima do topo, C7 abaixo da base);
  3. recolore as faixas warm (coral/vermelho/amarelo) mapeando o matiz e
     preservando luz/saturação/gradiente, com transição refeita por mistura;
  4. desenha, por fronteira, uma sombra de contato + uma sombra difusa que cai
     só na faixa de baixo (clipada entre a fronteira atual e a próxima);
  5. preserva o logo (variantes center/corner) por cima, integrado à nova cor
     de fundo e à sombra através da translucidez.

Uso:
  python3 scripts/wallpaper_shadow.py --apply         # oficializa A + strong em wallpapers/ (e sddm)
  python3 scripts/wallpaper_shadow.py --alternatives  # previews das alternativas B/C em wallpapers/preview/
"""
import argparse
import colorsys
import math
import os
import shutil
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WP = os.path.join(REPO, "wallpapers")
SOURCES = os.path.join(WP, "src")
PREVIEW = os.path.join(WP, "preview")

# Oficial: paleta A + sombra marcada. As alternativas B/C ficam em ALT_PALETTES.
OFFICIAL = {"palette": "a", "preset": "strong"}

W, H = 3840, 2160
STEP = 4  # amostra a detecção a cada 4 px; as curvas são interpoladas

# Presets: (dx, dy, sigma, opacidade) para a sombra difusa e para a de contato.
# 4K: sombra cai para baixo/levemente à direita, na faixa de baixo.
PRESETS = {
    "subtle": {
        "dark": {
            "color": (2, 6, 11),
            "diffuse": (4, 18, 34, 0.34),
            "contact": (2, 6, 7, 0.17),
        },
        "light": {
            "color": (27, 58, 87),
            "diffuse": (4, 14, 30, 0.16),
            "contact": (2, 5, 6, 0.09),
        },
    },
    "strong": {
        "dark": {
            "color": (2, 6, 11),
            "diffuse": (6, 26, 44, 0.50),
            "contact": (2, 8, 8, 0.24),
        },
        "light": {
            "color": (27, 58, 87),
            "diffuse": (6, 20, 38, 0.24),
            "contact": (2, 6, 7, 0.14),
        },
    },
}


# Paletas para as faixas fora da paleta original (coral/vermelho e amarelo).
# Chave = índice da faixa (0..7 de cima para baixo; band 3 = coral/vermelho,
# band 4 = amarelo no light / menta claro no dark). Valor = (hue°, sat_mul).
# O transform preserva L (peso/valor da faixa) e mapeia o matiz, mantendo o
# gradiente original (variação de L/S) intacto.
# A = oficial; B e C = alternativas mantidas para preview.
ALT_PALETTES = {
    "a": {  # Ameixa + Menta (OFICIAL)
        "dark": {3: (288.0, 0.85)},
        "light": {3: (288.0, 0.62), 4: (158.0, 0.60)},
    },
    "b": {  # 100% Marca (azul/ciano/verde) — alternativa
        "dark": {3: (207.0, 0.80)},
        "light": {3: (188.0, 0.65), 4: (158.0, 0.60)},
    },
    "c": {  # Aurora fria (violeta + azul-pervinca) — alternativa
        "dark": {3: (278.0, 0.85)},
        "light": {3: (275.0, 0.65), 4: (225.0, 0.55)},
    },
}
ALT_NAMES = {
    "a": "ameixa-menta",
    "b": "marca",
    "c": "aurora-fria",
}


def sample_xs():
    xs = list(range(0, W, STEP))
    if xs[-1] != W - 1:
        xs.append(W - 1)
    return xs


def raw_bounds(im, xs):
    """Pontos de fronteira por coluna (centroide de cada transição nítida)."""
    px = im.load()
    out = {}
    for x in xs:
        col = [px[x, y] for y in range(H)]
        cand = []
        for y in range(4, H - 4):
            a, b = col[y - 3], col[y + 3]
            d = abs(a[0] - b[0]) + abs(a[1] - b[1]) + abs(a[2] - b[2])
            if d >= 20:
                cand.append((y, d))
        groups = []
        for y, d in cand:
            if groups and y - groups[-1][-1][0] <= 8:
                groups[-1].append((y, d))
            else:
                groups.append([(y, d)])
        bounds = []
        for g in groups:
            if len(g) <= 12:
                s = sum(d for _, d in g)
                bounds.append(sum(y * d for y, d in g) / s)
        out[x] = bounds
    return out


def _linreg(xs, ys):
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    den = sum((x - mx) ** 2 for x in xs)
    if den == 0:
        return 0.0
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den


def build_curves(xs):
    """Retorna 7 curvas (listas de y por x amostrado) a partir das imagens-base."""
    dark = Image.open(os.path.join(SOURCES, "bit-cubo-dark-wave.png")).convert("RGB")
    light = Image.open(os.path.join(SOURCES, "bit-cubo-light-wave.png")).convert("RGB")
    bd = raw_bounds(dark, xs)
    bl = raw_bounds(light, xs)

    merged = {}
    for x in xs:
        pts = sorted(bd[x] + bl[x])
        m = []
        for y in pts:
            if m and y - m[-1][-1] <= 6:
                m[-1].append(y)
            else:
                m.append([y])
        merged[x] = [sum(g) / len(g) for g in m]

    # Faixas de visibilidade (verificadas na análise): C1 sai pelo topo em
    # ~2590 e reentra em ~3540; C7 entra pela base em ~2750 e sai em ~3762.
    curves = [dict() for _ in range(7)]
    for x in xs:
        pts = merged[x]
        n = len(pts)
        if x <= 2588:
            idxs = range(0, 6)          # C1..C6
        elif x <= 2748:
            idxs = range(1, 6)          # C2..C6 (C1 acima do topo)
        elif x <= 3536:
            idxs = range(1, 7)          # C2..C7 (C1 acima, C7 já entrou)
        elif x <= 3760:
            idxs = range(0, 7)          # C1..C7
        else:
            idxs = range(0, 6)          # C1..C6 (C7 saiu pela base)
        if n != len(idxs):
            raise RuntimeError(f"x={x}: esperava {len(idxs)} fronteiras, achei {n}: {pts}")
        for k, i in enumerate(idxs):
            curves[i][x] = pts[k]

    # Suaviza levemente o jitter de detecção (média móvel de 5 amostras)
    def smooth(d, win=5):
        ks = sorted(d)
        vals = [d[k] for k in ks]
        out = {}
        for j, k in enumerate(ks):
            a = max(0, j - win // 2)
            b = min(len(vals), j + win // 2 + 1)
            out[k] = sum(vals[a:b]) / (b - a)
        return out

    curves = [smooth(c) for c in curves]

    # C1: extrapolação linear dos dois lados para dentro do vão acima do topo.
    c1_visible = sorted(curves[0])
    left = [x for x in c1_visible if x <= 2588]
    right = [x for x in c1_visible if x >= 3540]
    l_tail = left[-60:]
    r_head = right[:60]
    l_x0, l_y0 = left[-1], curves[0][left[-1]]
    r_x0, r_y0 = right[0], curves[0][right[0]]
    sl = _linreg(l_tail, [curves[0][x] for x in l_tail])
    sr = _linreg(r_head, [curves[0][x] for x in r_head])
    for x in xs:
        if 2588 < x < 3540:
            yl = l_y0 + sl * (x - l_x0)
            yr = r_y0 + sr * (x - r_x0)
            curves[0][x] = max(yl, yr)  # fica o menos negativo (curva mais suave)

    # C7: extrapolação linear para fora da tela (acima da base/topo).
    c7_visible = sorted(curves[6])
    l_head = c7_visible[:60]
    r_tail = c7_visible[-60:]
    l_x0, l_y0 = l_head[0], curves[6][l_head[0]]
    r_x0, r_y0 = r_tail[-1], curves[6][r_tail[-1]]
    sl = _linreg(l_head, [curves[6][x] for x in l_head])
    sr = _linreg(r_tail, [curves[6][x] for x in r_tail])
    for x in xs:
        if x < 2752:
            curves[6][x] = l_y0 + sl * (x - l_x0)
        elif x > 3760:
            curves[6][x] = r_y0 + sr * (x - r_x0)

    return [dict(sorted(c.items())) for c in curves]


def curves_full_x(curves):
    """Interpola as curvas para todos os x de 0..W-1."""
    full = []
    for c in curves:
        ks = sorted(c)
        ys = [c[k] for k in ks]
        arr = [0.0] * W
        j = 0
        for x in range(W):
            while j + 1 < len(ks) and ks[j + 1] <= x:
                j += 1
            if x <= ks[0]:
                arr[x] = ys[0]
            elif x >= ks[-1]:
                arr[x] = ys[-1]
            else:
                x0, x1 = ks[j], ks[j + 1]
                t = (x - x0) / (x1 - x0)
                arr[x] = ys[j] + (ys[j + 1] - ys[j]) * t
        full.append(arr)
    return full


def _polygon_above(curve, dx=0, dy=0):
    """Máscara L: região acima da curva deslocada (dx, dy)."""
    mask = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(mask)
    pts = [(0, -H)]
    for x in range(W):
        sx = x - dx
        if sx < 0:
            sx = 0
        elif sx >= W:
            sx = W - 1
        pts.append((x, curve[sx] + dy))
    pts.append((W - 1, -H))
    d.polygon(pts, fill=255)
    return mask


def _polygon_band(top_curve, bottom_curve):
    """Máscara L da faixa entre a curva de cima e a de baixo."""
    mask = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(mask)
    pts = [(x, top_curve[x]) for x in range(W)]
    pts += [(x, bottom_curve[x]) for x in range(W - 1, -1, -1)]
    d.polygon(pts, fill=255)
    return mask


def _polygon_below(curve):
    mask = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(mask)
    pts = [(x, curve[x]) for x in range(W)]
    pts += [(W - 1, H + 10), (0, H + 10)]
    d.polygon(pts, fill=255)
    return mask


def _apply_shadow_mask(img, color, mask):
    """Compõe color sobre img usando mask (L, 0..255) como alpha."""
    solid = Image.new("RGB", (W, H), color)
    return Image.composite(solid, img, mask)


def _opacity_lut(opacity):
    return [min(255, int(round(v * opacity))) for v in range(256)]


def _transform_hls(rgb, hue_deg, sat_mul):
    r, g, b = rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0
    _h, l, s = colorsys.rgb_to_hls(r, g, b)
    s2 = min(1.0, s * sat_mul)
    r2, g2, b2 = colorsys.hls_to_rgb(hue_deg / 360.0, l, s2)
    return (
        max(0, min(255, int(round(r2 * 255)))),
        max(0, min(255, int(round(g2 * 255)))),
        max(0, min(255, int(round(b2 * 255)))),
    )


def recolor_base(base, curves, theme, palette):
    """Recolore as faixas warm (coral/vermelho/amarelo) preservando gradientes.

    Faixas-alvo vêm de ALT_PALETTES[palette][theme]; a transição suave (~10 px)
    em volta das fronteiras é refeita por mistura de cores (unmix) entre as
    cores originais das duas faixas, agora com as cores de destino — sem franja
    com o matiz antigo.
    """
    transforms = ALT_PALETTES[palette][theme]
    src = base.load()
    out = base.copy()
    dst = out.load()
    HW = 5  # meia-largura da zona de transição (px); borda original ~6 px

    for x in range(W):
        e = [curves[k][x] for k in range(7)]

        # Zonas de transição das fronteiras que tocam alguma faixa-alvo
        for k in range(7):
            above_target = k in transforms
            below_target = (k + 1) in transforms
            if not (above_target or below_target):
                continue
            ec = e[k]
            z0 = max(0, int(math.floor(ec - HW)))
            z1 = min(H - 1, int(math.ceil(ec + HW)))
            ya = z0 - 1
            yb = z1 + 1
            if ya < 0 or yb >= H:
                continue
            a0 = src[x, ya]
            b0 = src[x, yb]
            a1 = _transform_hls(a0, *transforms[k]) if above_target else a0
            b1 = _transform_hls(b0, *transforms[k + 1]) if below_target else b0
            dr, dg, db = b0[0] - a0[0], b0[1] - a0[1], b0[2] - a0[2]
            den = dr * dr + dg * dg + db * db
            if den == 0:
                continue
            for y in range(z0, z1 + 1):
                p = src[x, y]
                t = ((p[0] - a0[0]) * dr + (p[1] - a0[1]) * dg + (p[2] - a0[2]) * db) / den
                if t < 0.0:
                    t = 0.0
                elif t > 1.0:
                    t = 1.0
                dst[x, y] = (
                    int(round(a1[0] + (b1[0] - a1[0]) * t)),
                    int(round(a1[1] + (b1[1] - a1[1]) * t)),
                    int(round(a1[2] + (b1[2] - a1[2]) * t)),
                )

        # Interiores das faixas-alvo (fora das zonas de transição)
        for b, tf in transforms.items():
            top = e[b - 1]
            bot = e[b]
            y_start = int(math.ceil(top + HW)) + 1
            y_end = int(math.floor(bot - HW)) - 1
            for y in range(max(0, y_start), min(H - 1, y_end) + 1):
                dst[x, y] = _transform_hls(src[x, y], *tf)

    return out


def render(base_path, logo_path, theme, preset, curves, palette=None):
    base_orig = Image.open(base_path).convert("RGB")
    base = recolor_base(base_orig, curves, theme, palette) if palette else base_orig
    params = PRESETS[preset][theme]
    color = params["color"]

    # Máscaras de faixa abaixo de cada fronteira (uma por fronteira)
    bands = []
    for i in range(7):
        if i < 6:
            bands.append(_polygon_band(curves[i], curves[i + 1]))
        else:
            bands.append(_polygon_below(curves[6]))

    out = base
    for i in range(7):
        for layer in ("diffuse", "contact"):
            dx, dy, sigma, opacity = params[layer]
            occluder = _polygon_above(curves[i], dx, dy)
            blurred = occluder.filter(ImageFilter.GaussianBlur(sigma))
            clipped = ImageChops.darker(blurred, bands[i])
            clipped = clipped.point(_opacity_lut(opacity))
            out = _apply_shadow_mask(out, color, clipped)

    # Logo como camada por cima: o variants já traz o logo (com sua própria
    # sombra e transparência) composto sobre o fundo plano B. Para o novo fundo
    # B' (com as sombras das faixas), o pixel vira C' = C + t*(B' - B), onde t é
    # a transmitância local do logo: 1 onde não há logo, ~0.36/0.34 nos traços
    # translúcidos (dark/light) e C/B na sombra própria do logo. Assim a sombra
    # das faixas passa por trás do logo sem "apagar" nem criar halos.
    if logo_path and os.path.abspath(logo_path) != os.path.abspath(base_path):
        variant = Image.open(logo_path).convert("RGB")
        diff = ImageChops.difference(variant, base_orig)
        bbox = diff.getbbox()
        if bbox:
            pb, pv, po = base_orig.load(), variant.load(), out.load()
            t_logo = 0.36 if theme == "dark" else 0.34
            for y in range(bbox[1], bbox[3]):
                for x in range(bbox[0], bbox[2]):
                    b = pb[x, y]
                    c = pv[x, y]
                    o = po[x, y]
                    if c == b:
                        continue  # sem logo: po já é o fundo sombreado B'
                    db = o[0] - b[0], o[1] - b[1], o[2] - b[2]
                    if db == (0, 0, 0):
                        po[x, y] = c
                        continue
                    if all(c[i] <= b[i] for i in range(3)) and all(b[i] > 0 for i in range(3)):
                        ratios = [c[i] / b[i] for i in range(3)]
                        if max(ratios) - min(ratios) < 0.12:
                            t = max(0.0, min(1.0, sum(ratios) / 3))
                        else:
                            t = t_logo
                    else:
                        t = t_logo
                    po[x, y] = tuple(
                        max(0, min(255, int(round(c[i] + t * db[i])))) for i in range(3)
                    )

    return out


def _font(size):
    for p in (
        "/usr/share/fonts/google-noto/NotoSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def _comparison_grid(theme, panels, out_path):
    """Grade 2x2 com recortes 1200x522 + rótulo em cada painel."""
    fg = "#d7e3ec" if theme == "dark" else "#1b3a57"
    bg = "#060c11" if theme == "dark" else "#eef3f7"
    font = _font(24)
    box = (1000, 600, 2840, 1400)
    cell_w, cell_h, label_h = 1200, 522, 44
    gap = 12
    cols, rows = 2, 2
    sheet = Image.new(
        "RGB",
        (cols * cell_w + (cols - 1) * gap, rows * (cell_h + label_h) + (rows - 1) * gap),
        bg,
    )
    for idx, (label, img) in enumerate(panels):
        crop = img.convert("RGB").crop(box).resize((cell_w, cell_h), Image.Resampling.LANCZOS)
        cell = Image.new("RGB", (cell_w, cell_h + label_h), bg)
        cell.paste(crop, (0, label_h))
        ImageDraw.Draw(cell).text((16, 8), label, fill=fg, font=font)
        cx = (idx % cols) * (cell_w + gap)
        cy = (idx // cols) * (cell_h + label_h + gap)
        sheet.paste(cell, (cx, cy))
    sheet.save(out_path, compress_level=6)
    print(f"[grid] {os.path.relpath(out_path, REPO)} -> {os.path.getsize(out_path) // 1024} KB")


def _source_paths(theme):
    return (
        os.path.join(SOURCES, f"bit-cubo-{theme}-wave.png"),
        os.path.join(SOURCES, f"bit-cubo-{theme}-wave-center.png"),
        os.path.join(SOURCES, f"bit-cubo-{theme}-wave-corner.png"),
    )


def apply_official(curves):
    """Escreve os 6 Wave oficiais (paleta A + sombra strong) e sincroniza o SDDM."""
    for theme in ("dark", "light"):
        base, center, corner = _source_paths(theme)
        variants = (
            ("", base, None),
            ("-center", base, center),
            ("-corner", base, corner),
        )
        for suffix, base_src, logoSrc in variants:
            out = os.path.join(WP, f"bit-cubo-{theme}-wave{suffix}.png")
            print(f"[apply] {os.path.relpath(out, REPO)}")
            im = render(
                base_src,
                logoSrc,
                theme,
                OFFICIAL["preset"],
                curves,
                palette=OFFICIAL["palette"],
            )
            im.save(out, compress_level=6)
            print("        ok", os.path.getsize(out) // 1024, "KB")

    sddm_bg = os.path.join(REPO, "sddm", "BitCubo", "background.png")
    src_bg = os.path.join(WP, "bit-cubo-dark-wave-center.png")
    if os.path.exists(os.path.join(REPO, "sddm", "BitCubo")):
        shutil.copyfile(src_bg, sddm_bg)
        print(f"[apply] {os.path.relpath(sddm_bg, REPO)} (cópia do dark-wave-center)")


def generate_alternatives(curves):
    alt_names = {
        "b": "B — 100% Marca",
        "c": "C — Aurora fria",
    }
    alt_imgs = {theme: {} for theme in ("dark", "light")}
    for letter in ("b", "c"):
        slug = ALT_NAMES[letter]
        for theme in ("dark", "light"):
            base, center, _ = _source_paths(theme)
            out = os.path.join(PREVIEW, f"alt-{letter}-{slug}-{theme}-wave-center.png")
            print(f"[alt {letter}] {theme} -> {os.path.relpath(out, REPO)}")
            im = render(base, center, theme, OFFICIAL["preset"], curves, palette=letter)
            im.save(out, compress_level=6)
            alt_imgs[theme][letter] = im
            print("          ok", os.path.getsize(out) // 1024, "KB")

    for theme in ("dark", "light"):
        base, center, _ = _source_paths(theme)
        official_path = os.path.join(WP, f"bit-cubo-{theme}-wave-center.png")
        if os.path.exists(official_path):
            official = Image.open(official_path).convert("RGB")
        else:
            official = render(
                base, center, theme, OFFICIAL["preset"], curves, palette=OFFICIAL["palette"]
            )
        before = render(base, center, theme, OFFICIAL["preset"], curves, palette=None)
        panels = [
            ("Antes — coral/amarelo + sombra marcada", before),
            ("Oficial — A: Ameixa + Menta", official),
            (alt_names["b"], alt_imgs[theme]["b"]),
            (alt_names["c"], alt_imgs[theme]["c"]),
        ]
        grid_path = os.path.join(PREVIEW, f"comparison-palettes-{theme}.png")
        _comparison_grid(theme, panels, grid_path)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--apply",
        action="store_true",
        help="gera os 6 Wave oficiais (paleta A + sombra strong) em wallpapers/ e sincroniza o SDDM",
    )
    ap.add_argument(
        "--alternatives",
        action="store_true",
        help="gera previews das alternativas B/C e as grades comparativas em wallpapers/preview/",
    )
    args = ap.parse_args()
    if not args.apply and not args.alternatives:
        ap.print_help()
        sys.exit(1)

    curves = curves_full_x(build_curves(sample_xs()))
    if args.apply:
        apply_official(curves)
    if args.alternatives:
        os.makedirs(PREVIEW, exist_ok=True)
        generate_alternatives(curves)


if __name__ == "__main__":
    main()
