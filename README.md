# Bit Cubo — tema completo para KDE Plasma 6

Tema **Bit Cubo** (dark + light) para KDE Plasma 6, pensado para **Fedora Kinoite / Bazzite**
(e qualquer Fedora KDE atômico ou tradicional). Instala tudo com um script só, sem manter
distro custom: é a sua identidade visual por cima de uma base já mantida.

Dois temas globais aparecem em **Configurações → Cores e temas → Tema global**:
- **Bit Cubo** (dark)
- **Bit Cubo Light**

## O que o tema cobre

| Componente | Dark | Light |
|---|---|---|
| Color scheme | BitCuboDark | BitCuboLight |
| Application style | Kvantum BitCubo | Breeze nativo (segue as cores) |
| Plasma style | BitCubo | BitCuboLight |
| Window decorations | Aurorae BitCubo (moldura/título glass) | Aurorae BitCuboLight (moldura/título glass) |
| Ícones | Papirus-Dark + pastas teal | Papirus-Light + pastas teal |
| Cursores | BitCubo (base Breeze + indicadores teal) | idem |
| Splash screen (KSplash) | logo branco / navy | logo colorido / claro |
| Wallpaper | 4K Wave + logo central (levemente transparente) | idem, versão clara |
| Konsole | perfil Bit Cubo | perfil Bit Cubo Light |
| Login (plasmalogin/SDDM) | wallpaper da marca | (não muda com o tema global) |
| Plymouth (splash de boot) | navy + spinner teal + logo | (não muda com o tema global) |
| Blur (painel, popups, janelas, Konsole) | ativado | ativado |
| Sons | padrão KDE | padrão KDE |

> Login, Plymouth e sons **não** fazem parte do tema global e permanecem como estão
> ao alternar dark/light. O Konsole alterna entre os perfis Bit Cubo e Bit Cubo Light.

## Instalação

```bash
git clone https://github.com/mauro-andre/bit-cubo-kde.git
cd bit-cubo-kde
./install.sh            # aplica o dark
# ou
./install.sh --light    # aplica o light
```

O script pede `sudo` uma vez para a parte de sistema (login + Plymouth + pacotes).
Opções:
- `--dark` / `--light` — qual tema global aplicar (os dois são sempre instalados).
- `--no-sudo` — só a parte de usuário (pula login/Plymouth/instalação de pacotes).
- `--no-pwa-fix` — pula as regras automáticas de PWAs de navegadores Flatpak.
- `--no-blur` — não força o Blur do KWin nem deixa os painéis translúcidos.

Depois de instalar, alterne livremente pela GUI (**Tema global**) ou rodando o script.
**Reboot** recomendado na primeira vez (carrega Kvantum, splash e login em tudo).

### O que o script faz com sudo
- Instala **Kvantum** e **Papirus** via `rpm-ostree install --apply-live` (se faltarem).
- Configura o **login** (plasmalogin em `/etc/plasmalogin.conf`; SDDM em distros antigas).
- Configura o **Plymouth** Bit Cubo e regenera o initramfs (`rpm-ostree initramfs --enable`).
  Isso é feito **uma vez**; re-runs pulam a regeneração (marcador em `/usr/local/share/bit-cubo/`).

### Fedora atômico (Kinoite/Bazzite)
`/usr` é read-only. Os assets de sistema vão para **`/usr/local`** (gravável) e o Plymouth usa
`ThemeDir=/usr/local/share/plymouth/themes`, sobrevivendo a updates. Assets de usuário ficam em
`~/.local/share` e `~/.icons` (cursores).

## PWAs do Chromium/Flatpak no Wayland (KDE Plasma 6.8+)

No Plasma 6.8+ com Wayland, PWAs instalados pelo Chromium/Chrome Flatpak podem
aparecer agrupados no ícone do navegador. O Chromium anuncia o app_id
`chrome-<id>-<perfil>` sem o prefixo do Flatpak; o KWin 6.8+ substitui esse
app_id pelo id do sandbox (`org.chromium.Chromium`), e o task manager perde a
associação com o `.desktop` do PWA.

O Chromium já tem a variável oficial `CHROME_WEB_APP_DESKTOP_ID_PREFIX`. O
`install.sh` executa automaticamente o `scripts/pwa-flatpak-fix.sh` quando o
Flatpak está presente (use `--no-pwa-fix` para pular). O script detecta o
prefixo dos `.desktop` de PWA já instalados e aplica o override de usuário no
Flatpak.

Ele também garante a regra geral dos **ícones dos PWAs**: o Flatpak do Chromium
já usa `~/.var/app/<app>/data/applications` → `~/.local/share/applications`;
o script cria o equivalente `data/icons` → `~/.local/share/icons` (uma vez por
Flatpak). Assim qualquer `Icon=` com caminho absoluto dentro do data do Flatpak
resolve no tema hicolor, inclusive com o PWA fechado — sem editar nenhum
`.desktop` e sem tratar PWA A ou B. Se o app já tem um diretório `icons`
próprio, ele é mantido intacto.

O instalador já aplica a regra; para rodar isoladamente (reaplicar, diagnosticar
ou reverter o agrupamento):

```bash
./scripts/pwa-flatpak-fix.sh --check   # diagnóstico
./scripts/pwa-flatpak-fix.sh           # aplica
./scripts/pwa-flatpak-fix.sh --revert  # remove o override de agrupamento
```

Depois, **feche todas as janelas do navegador e abra de novo** (as abas voltam).
Só afeta Flatpaks; Chromium/Chrome nativo (RPM) não precisa.

## Blur / vidro (painel, popups, janelas e Konsole)

O preset final é o **Lucid**: painel **0.22**, menu/popups **0.35**, tooltip
**0.40**, diálogos **0.40** e título das janelas **0.45** — no dark e no
light. No Light, o plasma style BitCuboLight (base Breeze) usa os mesmos
alphas e o Breeze application style é ajustado para `MenuOpacity=88`. Os menus
do Kvantum ficam com 12% de transparência e o Konsole com 15% + blur. O
conteúdo das janelas continua opaco, por legibilidade e performance.

No dark e no light, a decoração **Aurorae** fornece uma região de blur (`mask`
no `decoration.svg`): a moldura e a barra de título ficam com alpha 0.45 e o
fundo desfocado. Isso vale para janelas que usam a decoração do sistema; apps
com decoração própria (CSD) não usam essa moldura.

O `install.sh` ativa o efeito **Blur** do KWin com `BlurStrength=4` e
`NoiseStrength=0`, recarrega o efeito via DBus e deixa os painéis existentes
em **Translúcido**. Use `--no-blur` para não forçar esses ajustes (os assets
glass do tema continuam instalados). Ajuste fino em **Configurações → Efeitos
de Área de Trabalho → Blur**. Depois de mudar a opacidade do painel, pode ser
necessário reiniciar o `plasmashell` ou sair/entrar.

## Wallpapers

O padrão é o **Bit Cubo Wave com o cubo central levemente transparente**
(`bit-cubo-dark-wave-center.png` / `bit-cubo-light-wave-center.png`): faixas
grandes com gradientes internos, **sombra de camadas marcada** (cada faixa
parece recortada por cima da de baixo) e o logo em ~61% de opacidade. Os Wave
oficiais usam a paleta **A (Ameixa + Menta)**: no dark a faixa quente virou
ameixa/roxo; no light o coral virou lavanda e o amarelo virou menta.
Também ficam instalados, para escolher em **Configurações → Papel de parede**:

- `bit-cubo-dark-wave-corner.png` / `bit-cubo-light-wave-corner.png` — logo no canto;
- `bit-cubo-dark-wave.png` / `bit-cubo-light-wave.png` — Wave sem logo;
- `bit-cubo-dark-aurora.png` / `bit-cubo-light-frost.png` — Aurora/Frost;
- `bit-cubo-dark.png` / `bit-cubo-light.png` — Minimal.

Os PNGs de origem (sem sombra e com as cores antigas) ficam em
`wallpapers/src/`. O `scripts/wallpaper_shadow.py` (dev-only) gera os oficiais
com `--apply` (paleta A + sombra `strong`, e sincroniza o
`sddm/BitCubo/background.png`) e mantém as alternativas de cor **B (100% Marca)**
e **C (Aurora fria)** como previews em `wallpapers/preview/` (`--alternatives`,
que também atualiza as grades comparativas).

## Nota sobre o Light e o Kvantum
O KDE não permite trocar o **tema do Kvantum** pelo Tema global (o `plasma-apply-lookandfeel`
só grava um whitelist de configs). Por isso o **Light usa Breeze nativo** no application style,
que segue as cores BitCuboLight (accent teal) e atualiza ao vivo. O Dark usa o Kvantum BitCubo
custom. O tema Kvantum **BitCuboLight** fica instalado como extra (selecionável no Kvantum Manager).

## Estrutura

```
install.sh                 # instalador (entry point)
color-schemes/             # BitCuboDark / BitCuboLight (.colors)
kvantum/BitCubo{,Light}/   # application style (Kvantum)
plasma/BitCubo{,Light}/    # plasma style (inclui variantes glass/opacas no dark)
aurorae/BitCubo/           # window decoration dark (mask de blur na moldura)
cursors/BitCubo/           # cursores (base Breeze + toques teal)
look-and-feel/             # temas globais + splash (com.bitcubo.desktop / .light.desktop)
wallpapers/                # 4K Wave oficial (A + sombra marcada; center/corner/sem logo) + Aurora/Frost/Minimal
wallpapers/src/            # DEV: PNGs de origem (Wave sem sombra, cores antigas) usados pelo gerador
wallpapers/preview/        # DEV: previews das alternativas B/C + grades comparativas
konsole/                   # color scheme + perfil
plymouth/bit-cubo/         # splash de boot
sddm/BitCubo/              # login (fallback p/ distros com SDDM)
assets/                    # logos fonte (PNG)
scripts/papirus-folders    # recolor de pastas (MIT)
scripts/pwa-flatpak-fix.sh # regras de PWAs Flatpak (chamado pelo install)
scripts/recolor.py         # DEV-ONLY: regenera assets e variantes glass (não usado no install)
scripts/wallpaper_shadow.py # DEV-ONLY: gera Wave oficiais (paleta A + sombra strong) e previews B/C
```

## Créditos e licenças

Tema Bit Cubo © Mauro André — **GPL-3.0-or-later** (ver `LICENSE`).

Assets derivados de projetos open-source, recoloridos para a paleta Bit Cubo:
- **Kvantum**: [Catppuccin](https://github.com/catppuccin/kvantum) (MIT) — mocha-teal / latte-teal.
- **Plasma dark / Aurorae**: [Dracula](https://github.com/EliverLara/Ant-Dracula) (GPL-3.0).
- **Plasma light / Cursores / Decoration**: KDE **Breeze** (LGPL-2.1-or-later).
- **Ícones**: [Papirus](https://github.com/PapirusDevelopmentTeam/papirus-icon-theme) (GPL-3.0) +
  [papirus-folders](https://github.com/PapirusDevelopmentTeam/papirus-folders) (MIT).
- **Plymouth**: base spinner do Fedora, recolorido.
- Wallpapers e logos: originais Bit Cubo.

As marcas/cores pertencem à Bit Cubo. Os temas de terceiros mantêm suas licenças originais.