#!/usr/bin/env python3
"""Gera os assets Bit Cubo recolorindo bases open-source (dev-time).
Bases: Catppuccin-Mocha-Teal (Kvantum), Dracula (Plasma/Aurorae), Bibata-Ice (cursors).
Também gera as variantes glass/opacas do plasma style usadas pelo Blur Kit.
Paleta Bit Cubo: teal #1ecdbc / #23BDBC, azul #2B5884, verde #21db97,
navy #060c11 / #0d1620 / #14212e, texto #d7e3ec, muted #8fa6b8."""
import os, re, shutil, struct, sys, collections, gzip, json
import xml.etree.ElementTree as ET

HOME = os.path.expanduser("~")
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = "/tmp/opencode/bitcubo-src"

# ---- mapas de cor (hex, case-insensitive) ----
CATPPUCCIN = {
    "#1e1e2e": "#0d1620", "#181825": "#060c11", "#11111b": "#060c11",
    "#313244": "#14212e", "#45475a": "#1a2b3d", "#585b70": "#24384c",
    "#6c7086": "#8fa6b8", "#7f849c": "#8fa6b8", "#9399b2": "#a9bccb",
    "#a6adc8": "#b8c7d4", "#bac2de": "#c5d3df", "#cdd6f4": "#d7e3ec",
    "#b4befe": "#5ce0d0", "#89b4fa": "#2b5884", "#74c7ec": "#5ce0d0",
    "#89dceb": "#5ce0d0", "#94e2d5": "#1ecdbc", "#a6e3a1": "#21db97",
    "#f9e2af": "#e0a82e", "#fab387": "#e0a82e", "#eba0ac": "#d64545",
    "#f38ba8": "#d64545", "#cba6f7": "#23bdbc", "#f5c2e7": "#23bdbc",
    "#f2cdcd": "#d7e3ec", "#f5e0dc": "#d7e3ec",
}
DRACULA = {
    "#282a36": "#0d1620", "#21222c": "#060c11", "#191a22": "#060c11",
    "#1e1f29": "#060c11", "#232629": "#0d1620", "#272834": "#0d1620",
    "#16171d": "#060c11", "#44475a": "#2b5884", "#6272a4": "#8fa6b8",
    "#f8f8f2": "#d7e3ec", "#bd93f9": "#1ecdbc", "#ff79c6": "#23bdbc",
    "#8be9fd": "#5ce0d0", "#50fa7b": "#21db97", "#f1fa8c": "#e0a82e",
    "#ffb86c": "#e0a82e", "#ff5555": "#d64545", "#d3dae3": "#d7e3ec",
    "#5294e2": "#2b5884", "#5e81ac": "#2b5884", "#93cee9": "#5ce0d0",
    "#e74c3c": "#d64545", "#4ee176": "#21db97", "#383c4a": "#14212e",
    "#432f52": "#14212e", "#3daee9": "#23bdbc", "#2980b9": "#2b5884",
    "#3498db": "#23bdbc",
    # tasks.svgz / widgets Dracula
    "#333647": "#14212e", "#2b2d3b": "#0d1620", "#c3c7d1": "#d7e3ec",
    "#ff4d62": "#d64545", "#ff2851": "#d64545",
    "#1a86f2": "#2b5884", "#268aff": "#2b5884", "#0050be": "#2b5884", "#61c0fc": "#5ce0d0",
    "#cfb0fa": "#1ecdbc", "#ffebff": "#d7e3ec", "#ffdfff": "#d7e3ec", "#ffdeff": "#d7e3ec",
    "#ffa6bc": "#23bdbc", "#ff92ac": "#23bdbc",
    "#00c694": "#1ecdbc", "#00e27d": "#21db97", "#bdfff7": "#5ce0d0", "#e3f3f4": "#d7e3ec",
}
# Máscara do Aurorae: define a região de blur da moldura/título da janela.
# Sem esses elementos "mask-*", o KWin desliga o blur da decoração.
AURORAE_MASK = """
  <rect id="mask-center" style="opacity:1;fill:#000000;fill-opacity:1;stroke:none" width="50" height="50" x="17" y="17" />
  <path id="mask-top" style="opacity:1;fill:#000000;fill-opacity:1;stroke:none" d="m 17,10 h 50 v 7 h -50 z" />
  <path id="mask-bottom" style="opacity:1;fill:#000000;fill-opacity:1;stroke:none" d="m 17,67 h 50 v 7 h -50 z" />
  <path id="mask-left" style="opacity:1;fill:#000000;fill-opacity:1;stroke:none" d="m 10,17 v 50 h 7 v -50 z" />
  <path id="mask-right" style="opacity:1;fill:#000000;fill-opacity:1;stroke:none" d="m 67,17 v 50 h 7 v -50 z" />
  <path id="mask-topleft" style="opacity:1;fill:#000000;fill-opacity:1;stroke:none" d="m 17,10 v 7 h -7 v -2 c 0,-2.77 2.23,-5 5,-5 z" />
  <path id="mask-topright" style="opacity:1;fill:#000000;fill-opacity:1;stroke:none" d="m 67,10 v 7 h 7 v -2 c 0,-2.77 -2.23,-5 -5,-5 z" />
  <path id="mask-bottomleft" style="opacity:1;fill:#000000;fill-opacity:1;stroke:none" d="m 17,74 v -7 h -7 v 2 c 0,2.77 2.23,5 5,5 z" />
  <path id="mask-bottomright" style="opacity:1;fill:#000000;fill-opacity:1;stroke:none" d="m 67,74 v -7 h 7 v 2 c 0,2.77 -2.23,5 -5,5 z" />
"""

# RGB triples (Dracula .colors / aurorae .rc)
DRACULA_RGB = {
    (40,42,54):(13,22,32),(68,71,90):(43,88,132),(98,114,164):(143,166,184),
    (248,248,242):(215,227,236),(189,147,249):(30,205,188),(255,121,198):(35,189,188),
    (139,233,253):(92,224,208),(80,250,123):(33,219,151),(241,250,140):(224,168,46),
    (255,184,108):(224,168,46),(255,85,85):(214,69,69),(33,34,44):(6,12,17),
    (25,26,34):(6,12,17),(30,31,41):(6,12,17),(35,38,41):(13,22,32),
    (39,40,52):(13,22,32),(22,23,29):(6,12,17),(211,218,227):(215,227,236),
    (82,148,226):(43,88,132),(94,129,172):(43,88,132),(147,206,233):(92,224,208),
    (231,76,60):(214,69,69),(78,225,118):(33,219,151),(110,89,145):(30,205,188),
    (61,174,233):(35,189,188),(41,128,185):(43,88,132),(218,68,83):(214,69,69),
    (246,116,0):(224,168,46),(189,195,199):(143,166,184),(56,56,56):(89,110,128),
    (71,71,71):(89,110,128),(112,111,110):(143,166,184),(78,78,78):(89,110,128),
    (120,120,120):(143,166,184),(202,203,209):(215,227,236),(115,118,131):(143,166,184),
}

def sub_hex(text, mapping):
    def repl(m):
        h = m.group(0).lower()
        return mapping.get(h, m.group(0))
    return re.sub(r"#[0-9a-fA-F]{6}\b", repl, text)

def sub_rgb(text, mapping):
    def repl(m):
        nums = tuple(int(x) for x in re.split(r"\s*,\s*", m.group(0).strip()))
        if len(nums) == 3 and nums in mapping:
            return ",".join(str(v) for v in mapping[nums])
        return m.group(0)
    return re.sub(r"\b\d{1,3}\s*,\s*\d{1,3}\s*,\s*\d{1,3}\b", repl, text)

def recolor_tree(dst, hexmap=None, rgbmap=None, exts=(".svg",".svgz",".colors",".rc",".kvconfig",".desktop",".json",".txt",".qml")):
    for root,_,files in os.walk(dst):
        for fn in files:
            low = fn.lower()
            if not low.endswith(exts): continue
            p = os.path.join(root,fn)
            try:
                if low.endswith(".svgz"):
                    t = gzip.decompress(open(p,"rb").read()).decode("utf-8")
                else:
                    t = open(p,encoding="utf-8").read()
            except (UnicodeDecodeError,IsADirectoryError,OSError): continue
            o = t
            if hexmap: t = sub_hex(t,hexmap)
            if rgbmap: t = sub_rgb(t,rgbmap)
            if t != o:
                if low.endswith(".svgz"):
                    open(p,"wb").write(gzip.compress(t.encode("utf-8"),mtime=0))
                else:
                    open(p,"w",encoding="utf-8").write(t)

def build_kvantum():
    src = f"{SRC}/kvantum/themes/catppuccin-mocha-teal"
    dst = f"{REPO}/kvantum/BitCubo"
    if os.path.exists(dst): shutil.rmtree(dst)
    shutil.copytree(src,dst)
    for fn in os.listdir(dst):
        if fn.startswith("catppuccin-mocha-teal"):
            os.rename(f"{dst}/{fn}", f"{dst}/BitCubo{fn[len('catppuccin-mocha-teal'):]}")
    recolor_tree(dst,hexmap=CATPPUCCIN)
    kv = f"{dst}/BitCubo.kvconfig"
    t = open(kv).read().replace("Catppuccin-Mocha-Teal","Bit Cubo Dark").replace("elkrien based on Arc Dark style","Bit Cubo (base Catppuccin-Mocha-Teal, recolorido)").replace("reduce_menu_opacity=0","reduce_menu_opacity=12")
    open(kv,"w").write(t)
    print("kvantum OK")

def build_plasma():
    src = f"{HOME}/.local/share/plasma/desktoptheme/Dracula"
    dst = f"{REPO}/plasma/BitCubo"
    if os.path.exists(dst): shutil.rmtree(dst)
    shutil.copytree(src,dst)
    recolor_tree(dst,hexmap=DRACULA,rgbmap=DRACULA_RGB)
    # colors file: usa o KColorScheme Bit Cubo + grupos extras que o Plasma espera
    base = open(f"{REPO}/color-schemes/BitCuboDark.colors").read()
    base = base.replace("ColorScheme=BitCuboDark","ColorScheme=BitCubo").replace("Name=Bit Cubo Dark","Name=Bit Cubo")
    extra = """
[Colors:Header]
BackgroundAlternate=13,22,32
BackgroundNormal=13,22,32
DecorationFocus=30,205,188
DecorationHover=35,189,188
ForegroundActive=35,189,188
ForegroundInactive=143,166,184
ForegroundLink=35,189,188
ForegroundNegative=214,69,69
ForegroundNeutral=224,168,46
ForegroundNormal=215,227,236
ForegroundPositive=33,219,151
ForegroundVisited=143,166,184

[Colors:Header][Inactive]
BackgroundAlternate=10,18,27
BackgroundNormal=10,18,27
ForegroundInactive=143,166,184
ForegroundNormal=143,166,184

[ColorEffects:Disabled]
Color=89,110,128
ColorAmount=0.0
ColorEffect=0
ContrastAmount=0.65
ContrastEffect=1
IntensityAmount=0.1
IntensityEffect=2

[ColorEffects:Inactive]
ChangeSelectionColor=true
Color=143,166,184
ColorAmount=0.025
ColorEffect=2
ContrastAmount=0.1
ContrastEffect=2
Enable=false
IntensityAmount=0
IntensityEffect=0
"""
    open(f"{dst}/colors","w").write(base+extra)
    md = f"{dst}/metadata.desktop"
    if os.path.exists(md):
        t = open(md).read()
        t = re.sub(r"Name=.*","Name=Bit Cubo",t,count=1)
        t = re.sub(r"X-KDE-PluginInfo-Name=.*","X-KDE-PluginInfo-Name=BitCubo",t,count=1)
        open(md,"w").write(t)
    build_blur_variants(dst)
    print("plasma OK")

def build_blur_variants(dst):
    """Cria as variantes glass do plasma style para o Blur Kit.

    O painel usa widgets/panel-background; popups usam widgets/background,
    tooltips widgets/tooltip e diálogos dialogs/background. Todas as
    variantes (base, translucent, solid, opaque) usam os mesmos alphas
    finais do preset Lucid, com navy Bit Cubo explícito (#0d1620).
    """
    variants = {
        "widgets/background.svgz": ("0.9", 0.35, 0.35),
        "widgets/panel-background.svgz": ("0.75", 0.22, 0.22),
        "dialogs/background.svgz": ("0.75", 0.40, 0.40),
        "widgets/tooltip.svgz": ("0.9", 0.40, 0.40),
    }
    def read_svgz(path):
        return gzip.decompress(open(path,"rb").read()).decode("utf-8")
    def write_svgz(path, text):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        ET.fromstring(text)
        open(path,"wb").write(gzip.compress(text.encode("utf-8"),mtime=0))

    for rel,(old,base_alpha,trans_alpha) in variants.items():
        src = f"{dst}/{rel}"
        if not os.path.exists(src): continue
        text = read_svgz(src)
        text = text.replace("#232530","#0d1620").replace("#31363b","#14212e")
        text = text.replace(f"opacity:{old};fill:#0d1620",
                            f"opacity:{base_alpha};fill:#0d1620")
        write_svgz(src, text)

        trans = text.replace(f"opacity:{base_alpha};fill:#0d1620",
                             f"opacity:{trans_alpha};fill:#0d1620")
        write_svgz(f"{dst}/translucent/{rel}", trans)

        write_svgz(f"{dst}/solid/{rel}", text)
        write_svgz(f"{dst}/opaque/{rel}", text)

    open(f"{dst}/plasmarc","w").write("[AdaptiveTransparency]\nenabled=true\n")

def build_aurorae_blur(dst):
    """Torna a moldura Aurorae translúcida e adiciona a máscara de blur."""
    svg = f"{dst}/decoration.svg"
    if not os.path.exists(svg): return
    text = open(svg,encoding="utf-8").read()
    text = text.replace("opacity:1;fill:#060c11","opacity:0.45;fill:#060c11")
    if 'id="mask-center"' not in text:
        text = text.replace("</svg>", AURORAE_MASK + "</svg>")
    ET.fromstring(text)
    open(svg,"w",encoding="utf-8").write(text)
    print("aurorae blur OK")

LIGHT_AURORAE = {
    "#060c11": "#eef3f7", "#0d1620": "#e4ebf1", "#14212e": "#c9d6e0",
    "#1a2b3d": "#b8c7d4", "#24384c": "#a9bccb", "#8fa6b8": "#5b7285",
    "#a9bccb": "#5b7285", "#b8c7d4": "#4a6076", "#c5d3df": "#1b3a57",
    "#d7e3ec": "#1b3a57", "#5ce0d0": "#23bdbc", "#1ecdbc": "#23bdbc",
    "#23bdbc": "#23bdbc", "#21db97": "#178055", "#e0a82e": "#8a6d1f",
    "#d64545": "#b91c1c", "#0c0e14": "#5b7285",
}

def build_aurorae_light():
    src = f"{REPO}/aurorae/BitCubo"
    dst = f"{REPO}/aurorae/BitCuboLight"
    if os.path.exists(dst): shutil.rmtree(dst)
    shutil.copytree(src,dst)
    dec = f"{dst}/decoration.svg"
    t = open(dec,encoding="utf-8").read()
    t = re.sub(r"#[0-9a-fA-F]{6}\b", lambda m: LIGHT_AURORAE.get(m.group(0).lower(),m.group(0)), t)
    open(dec,"w",encoding="utf-8").write(t)
    rc = f"{dst}/BitCuborc"
    if os.path.exists(rc): os.rename(rc,f"{dst}/BitCuboLightrc")
    rc = f"{dst}/BitCuboLightrc"
    t = open(rc).read()
    t = t.replace("ActiveFocusedTabColor=89,110,128","ActiveFocusedTabColor=201,214,224")
    t = t.replace("ActiveTextColor=215,227,236","ActiveTextColor=27,58,87")
    t = t.replace("ActiveUnfocusedTabColor=143,166,184","ActiveUnfocusedTabColor=91,114,133")
    t = t.replace("InactiveFocusedTabColor=143,166,184","InactiveFocusedTabColor=216,226,234")
    t = t.replace("InactiveTextColor=143,166,184","InactiveTextColor=91,114,133")
    t = t.replace("InactiveUnfocusedTabColor=143,166,184","InactiveUnfocusedTabColor=91,114,133")
    t = t.replace("UseTextShadow=true","UseTextShadow=false")
    open(rc,"w").write(t)
    md = f"{dst}/metadata.desktop"
    t = open(md).read()
    t = re.sub(r"^Name=.*","Name=Bit Cubo Light",t,count=1,flags=re.M)
    t = re.sub(r"X-KDE-PluginInfo-Name=.*","X-KDE-PluginInfo-Name=BitCuboLight",t,count=1)
    open(md,"w").write(t)
    print("aurorae light OK")

def build_aurorae():
    src = f"{HOME}/.local/share/aurorae/themes/Dracula"
    dst = f"{REPO}/aurorae/BitCubo"
    if os.path.exists(dst): shutil.rmtree(dst)
    shutil.copytree(src,dst)
    if os.path.exists(f"{dst}/Dracularc"): os.rename(f"{dst}/Dracularc",f"{dst}/BitCuborc")
    recolor_tree(dst,hexmap=DRACULA,rgbmap=DRACULA_RGB)
    rc = f"{dst}/BitCuborc"
    if os.path.exists(rc):
        rct = sub_rgb(open(rc).read(),DRACULA_RGB)
        open(rc,"w").write(rct)
    md = f"{dst}/metadata.desktop"
    t = open(md).read()
    t = re.sub(r"^Name=.*","Name=Bit Cubo",t,count=1,flags=re.M)
    t = re.sub(r"X-KDE-PluginInfo-Name=.*","X-KDE-PluginInfo-Name=BitCubo",t,count=1)
    open(md,"w").write(t)
    build_aurorae_blur(dst)
    print("aurorae OK")

def build_cursors():
    # Base sóbria: Breeze (KDE). Mantém preto/branco; tinge SÓ pixels coloridos
    # (spinners de busy, badges de dnd/link) com teal/azul da marca.
    src = "/usr/share/icons/breeze_cursors"
    if not os.path.isdir(src): src = f"{HOME}/.local/share/icons/breeze_cursors"
    dst = f"{REPO}/cursors/BitCubo"
    if os.path.exists(dst): shutil.rmtree(dst)
    shutil.copytree(src,dst)
    # index.theme LIMPO (sem nomes localizados Breeze / inherits de cursor)
    open(f"{dst}/index.theme","w").write(
        "[Icon Theme]\n"
        "Name=BitCubo\n"
        "Comment=Bit Cubo cursors (base Breeze; indicadores teal)\n"
        "Inherits=hicolor\n"
    )
    TEAL=(30,205,188); BLUE=(43,88,132)
    cdir=f"{dst}/cursors"; n=0
    for fn in os.listdir(cdir):
        p=os.path.join(cdir,fn)
        if os.path.islink(p) or not os.path.isfile(p): continue
        data=bytearray(open(p,"rb").read())
        if data[:4]!=b"Xcur": continue
        magic,hdr,ver,ntoc=struct.unpack_from("<4sIII",data,0)
        changed=False
        for i in range(ntoc):
            typ,sub,pos=struct.unpack_from("<III",data,16+i*12)
            if typ!=0xfffd0002: continue
            hs,t2,ns,v,w,h,xh,yh,delay=struct.unpack_from("<IIIIIIIII",data,pos)
            off=pos+hs
            for j in range(off,off+w*h*4,4):
                b,g,r,a=data[j],data[j+1],data[j+2],data[j+3]
                if a==0: continue
                rr=r*255//a; gg=g*255//a; bb=b*255//a
                mx=max(rr,gg,bb); mn=min(rr,gg,bb)
                if mx-mn < 28: continue          # neutro (preto/branco/cinza) -> mantém Breeze
                if bb>=rr and gg>=rr:            # ciano/teal/azul -> teal marca
                    nr,ng,nb=TEAL
                elif rr>gg and rr>bb:            # rosa/vermelho -> azul marca
                    nr,ng,nb=BLUE
                else:                            # verde/amarelo -> verde marca
                    nr,ng,nb=(33,219,151)
                data[j]=nb*a//255; data[j+1]=ng*a//255; data[j+2]=nr*a//255
                changed=True
        if changed:
            open(p,"wb").write(data); n+=1
    print(f"cursors OK (base Breeze; {n} arquivos com indicadores tingidos)")

# ---- Catppuccin Latte -> Bit Cubo Light ----
LATTE = {
    "#eff1f5":"#eef3f7","#e6e9ef":"#e4ebf1","#dce0e8":"#d8e2ea",
    "#ccd0da":"#c9d6e0","#bcc0cc":"#b8c7d4","#acb0be":"#a9bccb",
    "#9ca0b0":"#8fa6b8","#8c8fa1":"#7d94a8","#7c7f93":"#6b8299",
    "#6c6f85":"#5b7285","#5c5f77":"#4a6076","#4c4f69":"#1b3a57",
    "#7287fd":"#2b5884","#1e66f5":"#2b5884","#209fb5":"#23bdbc",
    "#04a5e5":"#23bdbc","#179299":"#23bdbc","#2d9ca2":"#23bdbc",
    "#40a02b":"#178055","#df8e1d":"#8a6d1f","#fe640b":"#c2540a",
    "#e64553":"#b91c1c","#d20f39":"#b91c1c","#8839ef":"#2b5884",
    "#ea76cb":"#23bdbc","#dd7878":"#b91c1c","#dc8a78":"#c2540a",
}

def _plasma_colors(scheme_file, cs_name, disp_name):
    base = open(f"{REPO}/color-schemes/{scheme_file}").read()
    base = base.replace(f"ColorScheme={cs_name}",f"ColorScheme={cs_name}").replace(f"Name={disp_name}",f"Name={disp_name}")
    return base

def build_kvantum_light():
    src = f"{SRC}/kvantum/themes/catppuccin-latte-teal"
    dst = f"{REPO}/kvantum/BitCuboLight"
    if os.path.exists(dst): shutil.rmtree(dst)
    shutil.copytree(src,dst)
    for fn in os.listdir(dst):
        if fn.startswith("catppuccin-latte-teal"):
            os.rename(f"{dst}/{fn}", f"{dst}/BitCuboLight{fn[len('catppuccin-latte-teal'):]}")
    recolor_tree(dst,hexmap=LATTE)
    kv=f"{dst}/BitCuboLight.kvconfig"
    t=open(kv).read().replace("Catppuccin-Latte-Teal","Bit Cubo Light").replace("elkrien based on Arc Dark style","Bit Cubo Light (base Catppuccin-Latte-Teal, recolorido)").replace("reduce_menu_opacity=0","reduce_menu_opacity=12")
    open(kv,"w").write(t)
    print("kvantum light OK")

def build_light_glass(dst):
    """Ajusta os fundos Breeze do light para o preset Lucid."""
    targets={
        "widgets/panel-background.svgz": (("0.85","0.22"),),
        "translucent/widgets/panel-background.svgz": (("0.85","0.22"),),
        "opaque/widgets/panel-background.svgz": (("1","0.22"),),
        "widgets/background.svgz": (("1","0.35"),),
        "translucent/widgets/background.svgz": (("0.8","0.35"),("1","0.35")),
        "solid/widgets/background.svgz": (("0.85","0.35"),),
        "widgets/tooltip.svgz": (("0.85","0.40"),),
        "translucent/widgets/tooltip.svgz": (("0.85","0.40"),),
        "opaque/widgets/tooltip.svgz": (("1","0.40"),),
        "dialogs/background.svgz": (("0.85","0.40"),),
        "translucent/dialogs/background.svgz": (("0.85","0.40"),),
        "opaque/dialogs/background.svgz": (("1","0.40"),),
    }
    for rel,repls in targets.items():
        p=f"{dst}/{rel}"
        if not os.path.exists(p): continue
        t=gzip.decompress(open(p,"rb").read()).decode("utf-8")
        for old,new in repls:
            t=t.replace(f"opacity:{old};fill:currentColor",f"opacity:{new};fill:currentColor")
        ET.fromstring(t)
        open(p,"wb").write(gzip.compress(t.encode("utf-8"),mtime=0))
    print("light glass OK")

def build_plasma_light():
    src = "/usr/share/plasma/desktoptheme/default"
    dst = f"{REPO}/plasma/BitCuboLight"
    if os.path.exists(dst): shutil.rmtree(dst)
    shutil.copytree(src,dst)
    # colors = BitCuboLight + grupos extras (SVGs Breeze sao tingidos pelo colors)
    base = open(f"{REPO}/color-schemes/BitCuboLight.colors").read()
    base = base.replace("ColorScheme=BitCuboLight","ColorScheme=BitCuboLight").replace("Name=Bit Cubo Light","Name=Bit Cubo Light")
    extra = """
[Colors:Header]
BackgroundAlternate=238,243,247
BackgroundNormal=238,243,247
DecorationFocus=35,189,188
DecorationHover=43,88,132
ForegroundActive=43,88,132
ForegroundInactive=91,114,133
ForegroundLink=43,88,132
ForegroundNegative=185,28,28
ForegroundNeutral=138,109,31
ForegroundNormal=27,58,87
ForegroundPositive=23,128,85
ForegroundVisited=91,114,133

[Colors:Header][Inactive]
BackgroundAlternate=245,248,250
BackgroundNormal=245,248,250
ForegroundInactive=91,114,133
ForegroundNormal=91,114,133

[ColorEffects:Disabled]
Color=143,166,184
ColorAmount=0.0
ColorEffect=0
ContrastAmount=0.65
ContrastEffect=1
IntensityAmount=0.1
IntensityEffect=2

[ColorEffects:Inactive]
ChangeSelectionColor=true
Color=91,114,133
ColorAmount=0.025
ColorEffect=2
ContrastAmount=0.1
ContrastEffect=2
Enable=false
IntensityAmount=0
IntensityEffect=0
"""
    open(f"{dst}/colors","w").write(base+extra)
    # metadata.json: Id/Name BitCuboLight
    mp=f"{dst}/metadata.json"
    m=json.load(open(mp))
    kp=m.get("KPlugin",{})
    kp["Id"]="BitCuboLight"; kp["Name"]="Bit Cubo Light"; kp["Description"]="Bit Cubo Light plasma style (base Breeze, teal)"
    for k in list(kp.keys()):
        if k.startswith("Name[") or k.startswith("Description["): del kp[k]
    m["KPlugin"]=kp
    json.dump(m,open(mp,"w"),indent=4,ensure_ascii=False)
    # plasmarc: adaptive transparency (como breeze-light)
    open(f"{dst}/plasmarc","w").write("[AdaptiveTransparency]\nenabled=true\n")
    build_light_glass(dst)
    print("plasma light OK")

if __name__=="__main__":
    build_kvantum(); build_plasma(); build_aurorae(); build_cursors()
    build_kvantum_light(); build_plasma_light(); build_aurorae_light()