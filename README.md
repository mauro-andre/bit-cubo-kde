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
| Window decorations | Aurorae BitCubo | Breeze nativo |
| Ícones | Papirus-Dark + pastas teal | Papirus-Light + pastas teal |
| Cursores | BitCubo (base Breeze + indicadores teal) | idem |
| Splash screen (KSplash) | logo branco / navy | logo colorido / claro |
| Wallpaper | 4K dark | 4K light |
| Konsole | perfil Bit Cubo | idem |
| Login (plasmalogin/SDDM) | wallpaper da marca | (não muda com o tema global) |
| Plymouth (splash de boot) | navy + spinner teal + logo | (não muda com o tema global) |
| Sons | padrão KDE | padrão KDE |

> Login, Plymouth, Konsole e sons **não** fazem parte do tema global e permanecem como estão
> ao alternar dark/light.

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
plasma/BitCubo{,Light}/    # plasma style (desktoptheme)
aurorae/BitCubo/           # window decoration (dark)
cursors/BitCubo/           # cursores (base Breeze + toques teal)
look-and-feel/             # temas globais + splash (com.bitcubo.desktop / .light.desktop)
wallpapers/                # 4K dark + light
konsole/                   # color scheme + perfil
plymouth/bit-cubo/         # splash de boot
sddm/BitCubo/              # login (fallback p/ distros com SDDM)
assets/                    # logos fonte (PNG)
scripts/papirus-folders    # recolor de pastas (MIT)
scripts/pwa-flatpak-fix.sh # regras de PWAs Flatpak (chamado pelo install)
scripts/recolor.py         # DEV-ONLY: regenera assets a partir das bases (não usado no install)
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