#!/usr/bin/env bash
# ============================================================================
#  Bit Cubo — fix de agrupamento de PWAs do Chromium/Chrome Flatpak no Wayland
#
#  No KDE Plasma 6.8+ com Wayland, o Chromium Flatpak anuncia o app_id do PWA
#  como "chrome-<id>-<perfil>" (ou "brave-...", "msedge-..."). O KWin 6.8+
#  substitui app_ids de Flatpak que não começam com o id do sandbox pelo id do
#  app (ex.: org.chromium.Chromium). Resultado: todas as janelas de PWA viram
#  "org.chromium.Chromium" e o task manager as agrupa no ícone do navegador.
#
#  O Chromium tem a variável oficial CHROME_WEB_APP_DESKTOP_ID_PREFIX, que faz
#  o app_id do PWA incluir o prefixo do Flatpak e casar com o .desktop que o
#  próprio Chromium instalou:
#
#    org.chromium.Chromium.flextop.chrome-<id>-Default.desktop
#
#  Este script detecta o prefixo a partir dos .desktop de PWA já instalados e
#  aplica o override de usuário no Flatpak. É reversível e não usa sudo.
#
#  Uso:
#    scripts/pwa-flatpak-fix.sh            # aplica
#    scripts/pwa-flatpak-fix.sh --check    # só diagnostica
#    scripts/pwa-flatpak-fix.sh --revert   # remove o override
#
#  Depois de aplicar, feche TODAS as janelas do navegador e abra de novo.
# ============================================================================
set -euo pipefail

APPS_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
BROWSERS=(
  "org.chromium.Chromium"
  "com.google.Chrome"
  "com.brave.Browser"
  "com.microsoft.Edge"
  "io.github.ungoogled_software.ungoogled_chromium"
)
MODE="apply"

usage() {
  tail -n +2 "$0" | grep '^#' | sed 's/^# \{0,1\}//'
}

case "${1:-}" in
  ""|--apply) MODE="apply" ;;
  --check)    MODE="check" ;;
  --revert)   MODE="revert" ;;
  -h|--help)  usage; exit 0 ;;
  *) echo "Opção desconhecida: $1" >&2; usage >&2; exit 1 ;;
esac

if ! command -v flatpak >/dev/null 2>&1; then
  echo "flatpak não encontrado." >&2
  exit 1
fi

installed="$(flatpak list --app --columns=application 2>/dev/null || true)"

# Deriva o prefixo a partir do nome do .desktop de PWA.
# Ex.: org.chromium.Chromium.flextop.chrome-<id>-Default.desktop
#      -> org.chromium.Chromium.flextop.
prefix_from_desktop() {
  local base="$1" stem
  stem="${base%.desktop}"
  if [[ "$stem" =~ ^(.+\.)(chrome|brave|msedge|chromium)-[a-p]{32}-[^.]+$ ]]; then
    printf '%s' "${BASH_REMATCH[1]}"
    return 0
  fi
  if [[ "$stem" =~ ^(.+\.)[a-p]{32}-[^.]+$ ]]; then
    printf '%s' "${BASH_REMATCH[1]}"
    return 0
  fi
  return 1
}

found_any=0
changed=0

for app in "${BROWSERS[@]}"; do
  if ! grep -qx "$app" <<<"$installed"; then
    continue
  fi
  found_any=1

  mapfile -t desktops < <(
    find "$APPS_DIR" -maxdepth 1 -type f -name "${app}.*.desktop" -printf '%f\n' 2>/dev/null | sort
  )

  declare -A prefixes=()
  declare -a pwa_files=()
  for base in "${desktops[@]}"; do
    if p="$(prefix_from_desktop "$base")"; then
      prefixes["$p"]=1
      pwa_files+=("$base")
    fi
  done

  echo "== $app"
  if [ "${#prefixes[@]}" -eq 0 ]; then
    echo "   nenhum .desktop de PWA encontrado em $APPS_DIR"
    echo "   (instale um PWA no navegador primeiro)"
    unset prefixes
    continue
  fi
  if [ "${#prefixes[@]}" -gt 1 ]; then
    echo "   AVISO: mais de um prefixo detectado; usando o primeiro:"
    printf '     %s\n' "${!prefixes[@]}"
  fi
  prefix="$(printf '%s\n' "${!prefixes[@]}" | sort | head -n1)"
  echo "   prefixo detectado: $prefix"
  echo "   PWAs: ${#pwa_files[@]}"
  printf '     %s\n' "${pwa_files[@]}"

  current="$(flatpak override --user --show "$app" 2>/dev/null \
    | sed -n 's/^CHROME_WEB_APP_DESKTOP_ID_PREFIX=//p' | head -n1 || true)"

  case "$MODE" in
    check)
      if [ "$current" = "$prefix" ]; then
        echo "   override: OK ($current)"
      elif [ -n "$current" ]; then
        echo "   override: DIFERENTE ($current; esperado $prefix)"
      else
        echo "   override: ausente"
      fi
      ;;
    revert)
      if [ -n "$current" ]; then
        flatpak override --user --unset-env=CHROME_WEB_APP_DESKTOP_ID_PREFIX "$app"
        echo "   override removido"
        changed=1
      else
        echo "   override já ausente"
      fi
      ;;
    apply)
      if [ "$current" = "$prefix" ]; then
        echo "   override: já aplicado"
      else
        flatpak override --user \
          --env="CHROME_WEB_APP_DESKTOP_ID_PREFIX=${prefix}" "$app"
        echo "   override aplicado"
        changed=1
      fi
      ;;
  esac
  unset prefixes
done

if [ "$found_any" -eq 0 ]; then
  echo "Nenhum Chromium/Chrome/Brave/Edge Flatpak instalado."
  exit 0
fi

if [ "$MODE" != "check" ] && [ "$changed" -eq 1 ]; then
  echo
  echo "Feche TODAS as janelas do navegador e abra de novo para o novo app_id valer."
  echo "As abas voltam; o override é de usuário e reversível com --revert."
fi