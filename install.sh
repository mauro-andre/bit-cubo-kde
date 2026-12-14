#!/usr/bin/env bash
# ============================================================================
#  Bit Cubo — tema completo para KDE Plasma 6 (Kinoite / Bazzite / Fedora KDE)
#  Instala DOIS temas globais: "Bit Cubo" (dark) e "Bit Cubo Light".
#  Cobre: cores, application style (Kvantum), plasma style, window decorations,
#         ícones (Papirus + pastas teal), cursores, splash screen, wallpaper.
#  Login (plasmalogin) e Plymouth (boot) são configurados na marca dark e NÃO
#  mudam ao alternar o tema global. Sons ficam no padrão KDE.
#
#  Uso:  ./install.sh            (aplica dark)
#        ./install.sh --light    (aplica light)
#        ./install.sh --no-sudo  (só usuário; pula login/Plymouth/pacotes)
#        ./install.sh --no-pwa-fix (pula regras de PWAs de navegadores Flatpak)
#        ./install.sh --no-blur  (não força Blur do KWin nem painel translúcido)
#
#  Depois de instalar, os dois temas aparecem em Configurações → Tema global,
#  e você alterna por lá (ou rodando o script com --dark/--light).
# ============================================================================
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
REPO="$PWD"

MODE="dark"; USE_SUDO=1; PWA_FIX=1; BLUR=1
for a in "$@"; do
  case "$a" in
    --light) MODE="light" ;;
    --dark)  MODE="dark" ;;
    --no-sudo) USE_SUDO=0 ;;
    --no-pwa-fix) PWA_FIX=0 ;;
    --no-blur) BLUR=0 ;;
    -h|--help) grep '^#' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) echo "Opção desconhecida: $a"; exit 1 ;;
  esac
done

log(){ printf '\033[1;36m[bit-cubo]\033[0m %s\n' "$*"; }
warn(){ printf '\033[1;33m[bit-cubo]\033[0m %s\n' "$*"; }
apply_wallpaper(){
  local img="$1" i
  for i in 1 2 3; do
    if plasma-apply-wallpaperimage "$img" >/dev/null 2>&1; then return 0; fi
    sleep 1
  done
  warn "Não foi possível aplicar o wallpaper $img."
  return 1
}
SUDO=""
if [ "$USE_SUDO" = 1 ] && [ "$(id -u)" -ne 0 ]; then
  if command -v sudo >/dev/null; then SUDO="sudo"; else warn "sudo indisponível; pulando parte de sistema."; USE_SUDO=0; fi
fi

# --- caminhos de usuário -----------------------------------------------------
UD="$HOME/.local/share"
CS="$UD/color-schemes"; KON="$UD/konsole"; PLASMA="$UD/plasma/desktoptheme"
AUR="$UD/aurorae/themes"; ICONS="$UD/icons"; LNF="$UD/plasma/look-and-feel"
WP="$UD/wallpapers/BitCubo"; KV="$HOME/.config/Kvantum"; CUR="$HOME/.icons"
mkdir -p "$CS" "$KON" "$PLASMA" "$AUR" "$ICONS" "$LNF" "$WP" "$KV" "$CUR"

if [ "$MODE" = dark ]; then
  SCHEME="BitCuboDark"; WPFILE="bit-cubo-dark-wave-center.png"; ICON_THEME="Papirus-Dark"
  LNF_ID="com.bitcubo.desktop"; KV_THEME="BitCubo"; PLASMA_THEME="BitCubo"; ACCENT="30,205,188"
else
  SCHEME="BitCuboLight"; WPFILE="bit-cubo-light-wave-center.png"; ICON_THEME="Papirus-Light"
  LNF_ID="com.bitcubo.light.desktop"; KV_THEME="BitCuboLight"; PLASMA_THEME="BitCuboLight"; ACCENT="35,189,188"
fi

# --- 1. assets de usuário (instala AMBOS os dois temas) ---------------------
log "Instalando assets Bit Cubo (dark + light)…"
cp -f color-schemes/*.colors "$CS/"
cp -f konsole/*.colorscheme konsole/*.profile "$KON/"
cp -f wallpapers/*.png "$WP/"
rm -rf "$PLASMA/BitCubo" "$PLASMA/BitCuboLight" "$AUR/BitCubo" "$AUR/BitCuboLight" "$CUR/BitCubo" \
       "$LNF/com.bitcubo.desktop" "$LNF/com.bitcubo.light.desktop" "$KV/BitCubo" "$KV/BitCuboLight"
cp -r plasma/BitCubo plasma/BitCuboLight "$PLASMA/"
cp -r aurorae/BitCubo aurorae/BitCuboLight "$AUR/"
cp -r cursors/BitCubo "$CUR/"
cp -r look-and-feel/com.bitcubo.desktop look-and-feel/com.bitcubo.light.desktop "$LNF/"
cp -r kvantum/BitCubo kvantum/BitCuboLight "$KV/"

# --- 2. ícones Papirus (dark + light, cópia gravável) + pastas teal ----------
ensure_papirus(){
  local t="$1"
  if [ -d "$ICONS/$t" ]; then return 0; fi
  if [ -d "/usr/share/icons/$t" ]; then
    log "Copiando $t do sistema para ~/.local (gravável)…"
    cp -r "/usr/share/icons/$t" "$ICONS/"; return 0
  fi
  if [ "$USE_SUDO" = 1 ] && command -v rpm-ostree >/dev/null; then
    log "Instalando papirus-icon-theme via rpm-ostree (apply-live)…"
    $SUDO rpm-ostree install -A papirus-icon-theme 2>/dev/null || $SUDO rpm-ostree install papirus-icon-theme || true
    [ -d "/usr/share/icons/$t" ] && cp -r "/usr/share/icons/$t" "$ICONS/" && return 0
  fi
  warn "$t não encontrado; ícones ficarão no tema atual."
  return 1
}
# A base Papirus é necessária: Papirus-Dark/Light têm symlinks para ../Papirus.
ensure_papirus Papirus || true
for t in Papirus-Dark Papirus-Light; do
  if ensure_papirus "$t" && [ -x scripts/papirus-folders ]; then
    bash scripts/papirus-folders -C teal -t "$t" -u 2>/dev/null \
      || bash scripts/papirus-folders -C teal -t "$t" || warn "papirus-folders falhou em $t."
  fi
done
log "Pastas Papirus → teal (dark + light)."

# --- 3. motor Kvantum (application style, usado pelos dois temas) ------------
KV_OK=0
if rpm -q kvantum >/dev/null 2>&1 || ls /usr/lib*/qt6/plugins/styles/kvantum.so >/dev/null 2>&1; then
  KV_OK=1
elif [ "$USE_SUDO" = 1 ] && command -v rpm-ostree >/dev/null; then
  log "Instalando Kvantum via rpm-ostree (apply-live)…"
  if $SUDO rpm-ostree install -A kvantum 2>/dev/null || $SUDO rpm-ostree install kvantum; then KV_OK=1; fi
fi
[ "$KV_OK" = 1 ] || warn "Kvantum indisponível; application style usará Breeze (segue as cores)."

# --- 4. aplicar o tema global escolhido --------------------------------------
log "Aplicando tema global: $LNF_ID ($MODE)…"
WPPATH="$WP/$WPFILE"
plasma-apply-lookandfeel -a "$LNF_ID" 2>/dev/null || true
plasma-apply-desktoptheme "$PLASMA_THEME" 2>/dev/null || true
plasma-apply-colorscheme "$SCHEME" 2>/dev/null || true
plasma-apply-cursortheme BitCubo 2>/dev/null || true
apply_wallpaper "$WPPATH" || true

kwriteconfig6 --file kdeglobals --group General --key ColorScheme "$SCHEME"
kwriteconfig6 --file kdeglobals --group General --key AccentColor "$ACCENT"
kwriteconfig6 --file kdeglobals --group Icons --key Theme "$ICON_THEME"
kwriteconfig6 --file kcminputrc --group Mouse --key cursorTheme BitCubo
kwriteconfig6 --file plasmarc --group Theme --key name "$PLASMA_THEME"
kwriteconfig6 --file ksplashrc --group KSplash --key Theme "$LNF_ID"
kwriteconfig6 --file ksplashrc --group KSplash --key Engine KSplashQML

# application style: dark=Kvantum BitCubo; light=Breeze nativo (segue as cores).
# O tema Kvantum base fica sempre BitCubo p/ o Tema global dark funcionar via GUI.
printf '[General]\ntheme=BitCubo\n' > "$KV/kvantum.kvconfig"
if [ "$MODE" = dark ] && [ "$KV_OK" = 1 ]; then
  kwriteconfig6 --file kdeglobals --group KDE --key widgetStyle kvantum
else
  kwriteconfig6 --file kdeglobals --group KDE --key widgetStyle breeze
fi

# window decoration: Aurorae BitCubo no dark; Aurorae BitCuboLight no light
if [ "$MODE" = dark ]; then
  kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library org.kde.kwin.aurorae
  kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key theme __aurorae__svg__BitCubo
else
  kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library org.kde.kwin.aurorae
  kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key theme __aurorae__svg__BitCuboLight
fi

# Konsole (perfil dark/light da marca) + lock screen
if [ "$MODE" = dark ]; then
  KONSOLE_PROFILE="BitCubo.profile"
else
  KONSOLE_PROFILE="BitCuboLight.profile"
fi
kwriteconfig6 --file konsolerc --group "Desktop Entry" --key DefaultProfile "$KONSOLE_PROFILE"
kwriteconfig6 --file kscreenlockerrc --group Greeter --group Wallpaper --group org.kde.image --group General --key Image "$WPPATH"
kwriteconfig6 --file kscreenlockerrc --group Greeter --group Wallpaper --group org.kde.image --group General --key PreviewImage "$WPPATH"

# --- 5. login (plasmalogin/SDDM) — sempre wallpaper dark da marca ------------
if [ "$USE_SUDO" = 1 ]; then
  log "Configurando tela de login (marca dark)…"
  $SUDO mkdir -p /usr/local/share/bit-cubo/wallpapers
  $SUDO cp -f wallpapers/*.png /usr/local/share/bit-cubo/wallpapers/
  if [ -d /usr/lib/plasmalogin ] || command -v plasmalogin >/dev/null 2>&1; then
    $SUDO kwriteconfig6 --file /etc/plasmalogin.conf --group Greeter --key WallpaperPlugin org.kde.image
    $SUDO kwriteconfig6 --file /etc/plasmalogin.conf --group Greeter --group Wallpaper --group org.kde.image --group General --key Image "file:///usr/local/share/bit-cubo/wallpapers/bit-cubo-dark-wave-center.png"
    $SUDO kwriteconfig6 --file /etc/plasmalogin.conf --group Greeter --group Wallpaper --group org.kde.image --group General --key PreviewImage "file:///usr/local/share/bit-cubo/wallpapers/bit-cubo-dark-wave-center.png"
    $SUDO rm -f /etc/plasmalogin.conf.d/bitcubo.conf
    log "Login: plasmalogin → wallpaper Bit Cubo."
  elif command -v sddm >/dev/null 2>&1 || [ -d /usr/lib/sddm ]; then
    $SUDO mkdir -p /usr/local/share/sddm/themes /etc/sddm.conf.d
    $SUDO cp -r sddm/BitCubo /usr/local/share/sddm/themes/
    printf '[Theme]\nCurrent=BitCubo\nThemeDir=/usr/local/share/sddm/themes\n' | $SUDO tee /etc/sddm.conf.d/bitcubo.conf >/dev/null
    log "Login: SDDM → tema Bit Cubo."
  else
    warn "Display manager não identificado; login não alterado."
  fi
else
  warn "Sem sudo: login não configurado."
fi

# --- 5b. Plymouth (splash de boot) — sempre dark da marca --------------------
if [ "$USE_SUDO" = 1 ] && command -v rpm-ostree >/dev/null 2>&1; then
  log "Configurando Plymouth Bit Cubo (splash de boot)…"
  $SUDO mkdir -p /usr/local/share/plymouth/themes /etc/plymouth /usr/local/share/bit-cubo
  $SUDO rm -rf /usr/local/share/plymouth/themes/bit-cubo
  $SUDO cp -r plymouth/bit-cubo /usr/local/share/plymouth/themes/
  $SUDO tee /etc/plymouth/plymouthd.conf >/dev/null <<'EOF'
[Daemon]
Theme=bit-cubo
ThemeDir=/usr/local/share/plymouth/themes
EOF
  if [ ! -f /usr/local/share/bit-cubo/.plymouth-applied ]; then
    log "Regenerando initramfs com o tema (rpm-ostree initramfs --enable)…"
    if $SUDO rpm-ostree initramfs --enable 2>&1 | tail -4; then
      $SUDO touch /usr/local/share/bit-cubo/.plymouth-applied
      log "Plymouth Bit Cubo pronto — aplica no próximo boot."
    else
      warn "Falha ao regenerar initramfs; splash de boot pode continuar Fedora."
    fi
  else
    log "Plymouth já aplicado antes; pulando regeneração do initramfs."
  fi
else
  warn "Sem sudo/rpm-ostree: Plymouth não configurado."
fi

# --- 5c. PWAs de navegadores Flatpak (agrupamento + ícones) ------------------
if [ "$PWA_FIX" = 1 ]; then
  if command -v flatpak >/dev/null 2>&1; then
    log "Aplicando regras de PWAs de navegadores Flatpak…"
    if ! bash scripts/pwa-flatpak-fix.sh; then
      warn "Falha nas regras de PWAs; rode scripts/pwa-flatpak-fix.sh manualmente."
    fi
  else
    log "Flatpak não encontrado; pulando regras de PWAs."
  fi
else
  log "Regras de PWAs Flatpak puladas (--no-pwa-fix)."
fi

# --- 5d. blur (painel, popups do Plasma, menus Kvantum e Konsole) ------------
# Os assets glass e os configs de Kvantum/Konsole já vêm nos temas. Aqui só
# garantimos o efeito do KWin e deixamos os painéis existentes translúcidos.
if [ "$BLUR" = 1 ]; then
  log "Ativando blur do Bit Cubo (painel, menus e Konsole)…"
  kwriteconfig6 --file kwinrc --group Plugins --key blurEnabled true
  kwriteconfig6 --file kwinrc --group Effect-blur --key BlurStrength 4
  kwriteconfig6 --file kwinrc --group Effect-blur --key NoiseStrength 0
  # KConfig diferencia maiúsculas: as chaves são BlurStrength/NoiseStrength.
  # O reconfigure geral do KWin não recarrega plugins; usamos a interface de efeitos.
  if command -v gdbus >/dev/null 2>&1; then
    # unload/load garante que o KWin leia as chaves novas (ele não recarrega
    # efeitos com o reconfigure geral, e as chaves são case-sensitive).
    gdbus call --session --dest org.kde.KWin --object-path /Effects \
      --method org.kde.kwin.Effects.unloadEffect blur >/dev/null 2>&1 || true
    gdbus call --session --dest org.kde.KWin --object-path /Effects \
      --method org.kde.kwin.Effects.loadEffect blur >/dev/null 2>&1 || true
    gdbus call --session --dest org.kde.KWin --object-path /Effects \
      --method org.kde.kwin.Effects.reconfigureEffect blur >/dev/null 2>&1 || true
  fi
  if [ "$MODE" = light ]; then
    # Breeze não lê o reduce_menu_opacity do Kvantum; 88% casa com os 12% do dark.
    kwriteconfig6 --file breezerc --group Style --key MenuOpacity 88
  fi
  if [ -f "$HOME/.config/plasmashellrc" ]; then
    grep -oE '^\[PlasmaViews\]\[Panel [0-9]+\]$' "$HOME/.config/plasmashellrc" 2>/dev/null \
      | sed -E 's/^\[PlasmaViews\]\[Panel ([0-9]+)\]$/\1/' \
      | while read -r n; do
          kwriteconfig6 --file plasmashellrc --group PlasmaViews --group "Panel $n" --key panelOpacity 2 || true
        done || true
  fi
  log "Blur ativo; painel translúcido aplica no próximo login/restart do plasmashell."
else
  log "Blur não forçado (--no-blur); assets glass permanecem instalados."
fi

# --- 6. refresh --------------------------------------------------------------
kbuildsycoca6 --noincremental >/dev/null 2>&1 || true
dbus-send --session --dest=org.kde.KWin --type=method_call /KWin org.kde.KWin.reconfigure >/dev/null 2>&1 || true

log "Tema Bit Cubo aplicado ($MODE). Os dois temas (dark/light) estão em Configurações → Tema global."
[ "$KV_OK" = 1 ] && log "Kvantum: logout/reboot para o application style carregar em todos os apps."
log "Dica: reboot garante splash + login + Kvantum em tudo."