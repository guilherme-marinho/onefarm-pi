#!/usr/bin/env bash
# instalar_totem.sh — configura o Raspberry Pi como totem (kiosk) do Ponto de
# Abastecimento OneFarm: abre o site do totem em tela cheia travada, desliga o
# apagar de tela, aplica rotação opcional e religa o navegador se ele cair.
#
# NÃO controla a bomba — só exibe a interface da nuvem. O acionamento físico é
# feito pela API (api.py / onefarm-pi.service), que a nuvem chama pelo túnel.
#
# Rode como o usuário do desktop (ex.: onefarm), NÃO como root:
#   ./instalar_totem.sh                 # pergunta o Device Secret
#   TOTEM_TOKEN=xxxx ./instalar_totem.sh
#   ./instalar_totem.sh xxxx            # token como 1º argumento
#
# Variáveis opcionais:
#   TOTEM_URL      URL base do site (padrão https://app.onefarm.com.br)
#   TOTEM_ROTACAO  none | left | right | inverted (padrão none)
#   TOTEM_CHROMIUM caminho do Chromium (padrão: autodetecta chromium-browser/chromium)
set -euo pipefail

BASE_URL="${TOTEM_URL:-https://app.onefarm.com.br}"
TOKEN="${TOTEM_TOKEN:-${1:-}}"
ROTACAO="${TOTEM_ROTACAO:-none}"

CFG_DIR="$HOME/.config/onefarm-totem"
LAUNCHER="$HOME/.local/bin/onefarm-totem-kiosk.sh"
AUTOSTART="$HOME/.config/autostart/onefarm-totem.desktop"

# --- binário do Chromium (Bookworm usa 'chromium'; versões antigas, 'chromium-browser') ---
CHROMIUM="${TOTEM_CHROMIUM:-}"
if [ -z "$CHROMIUM" ]; then
  if command -v chromium-browser >/dev/null 2>&1; then CHROMIUM=chromium-browser
  elif command -v chromium >/dev/null 2>&1; then CHROMIUM=chromium
  else
    echo "ERRO: Chromium não encontrado. Rode o passo 1 do manual (apt install chromium)." >&2
    exit 1
  fi
fi

# --- Device Secret (token da estação) ---
if [ -z "$TOKEN" ]; then
  read -rp "Cole o Device Secret desta fazenda (token da estação): " TOKEN
fi
TOKEN="$(printf '%s' "$TOKEN" | tr -d '[:space:]')"
if [ -z "$TOKEN" ]; then echo "ERRO: token vazio — nada foi configurado." >&2; exit 1; fi

# guarda o token num arquivo protegido; o launcher lê dele (não fica no .desktop)
mkdir -p "$CFG_DIR"; chmod 700 "$CFG_DIR"
printf '%s\n' "$TOKEN" > "$CFG_DIR/token"; chmod 600 "$CFG_DIR/token"

# --- launcher: anti-blank + rotação + watchdog do Chromium ---
mkdir -p "$(dirname "$LAUNCHER")"
cat > "$LAUNCHER" <<LAUNCH
#!/usr/bin/env bash
# Gerado por instalar_totem.sh — não edite à mão; rode o instalador de novo.
set -u
BASE_URL="$BASE_URL"
CFG_DIR="$CFG_DIR"
CHROMIUM="$CHROMIUM"
ROTACAO="$ROTACAO"

# não deixa a tela apagar / entrar em economia de energia
xset s off || true
xset s noblank || true
xset -dpms || true

# rotação opcional da tela + do toque (ajuste TOTEM_ROTACAO ao reinstalar)
if [ "\$ROTACAO" != "none" ]; then
  OUT=\$(xrandr --query 2>/dev/null | awk '/ connected/{print \$1; exit}')
  [ -n "\${OUT:-}" ] && xrandr --output "\$OUT" --rotate "\$ROTACAO" 2>/dev/null || true
  case "\$ROTACAO" in
    left)     M="0 -1 1 1 0 0 0 0 1" ;;
    right)    M="0 1 0 -1 0 1 0 0 1" ;;
    inverted) M="-1 0 1 0 -1 1 0 0 1" ;;
    *)        M="" ;;
  esac
  # aplica a matriz nos dispositivos de entrada (não-touch ignoram com erro suprimido).
  # se o toque ficar invertido, troque left<->right aqui.
  if [ -n "\$M" ]; then
    xinput --list --name-only 2>/dev/null | while read -r DEV; do
      xinput --set-prop "\$DEV" "Coordinate Transformation Matrix" \$M 2>/dev/null || true
    done
  fi
fi

TOKEN="\$(cat "\$CFG_DIR/token" 2>/dev/null || true)"
URL="\$BASE_URL/ponto-abastecimento#token=\$TOKEN"

# watchdog: se o Chromium cair, religa em 3s
while true; do
  "\$CHROMIUM" --kiosk --incognito --noerrdialogs --disable-infobars \
    --disable-session-crashed-bubble --disable-pinch \
    --overscroll-history-navigation=0 --disable-features=TranslateUI \
    "\$URL" || true
  sleep 3
done
LAUNCH
chmod +x "$LAUNCHER"

# --- autostart (XDG): abre o totem ao entrar na sessão do desktop ---
mkdir -p "$(dirname "$AUTOSTART")"
cat > "$AUTOSTART" <<DESKTOP
[Desktop Entry]
Type=Application
Name=OneFarm Totem
Comment=Abre o Ponto de Abastecimento em tela cheia
Exec=$LAUNCHER
X-GNOME-Autostart-enabled=true
DESKTOP

echo
echo "OK — totem configurado para: $BASE_URL/ponto-abastecimento#token=<token desta fazenda>"
echo "  Rotação da tela: $ROTACAO"
echo "  Launcher:  $LAUNCHER"
echo "  Autostart: $AUTOSTART"
echo
echo "Reinicie para abrir em tela cheia:  sudo reboot"
