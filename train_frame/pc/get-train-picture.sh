#!/usr/bin/env bash
# Gets the newest train picture for a Linux Mint computer.
#   ./get-train-picture.sh http://homeassistant.local:8765 1920x1080             one time
#   ./get-train-picture.sh http://homeassistant.local:8765 1920x1080 --install   each 30 minutes
#   ... --wallpaper    also makes it the desktop background (Cinnamon)
#   TRAIN_TOKEN=... ./get-train-picture.sh ...    if Train Frame requires its access token. The script saves the
#                      token in ~/.config/train-frame/token, and only you can read it. You give it one time.
#   ./get-train-picture.sh http://homeassistant.local:8765 k7m2qz4a       one computer in the list of Train Frame:
#                      its "Name of the picture for the scripts" goes in the place of the size
#   ./get-train-picture.sh --remove                                              stops it
set -euo pipefail

token_file="${XDG_CONFIG_HOME:-${HOME:?}/.config}/train-frame/token"
units="${XDG_CONFIG_HOME:-${HOME:?}/.config}/systemd/user"
if [[ "${1:-}" == --remove ]]; then
  systemctl --user disable --now train-picture.timer 2>/dev/null || true
  rm -f "${units:?}/train-picture.timer" "${units:?}/train-picture.service"
  rm -f "${token_file:?}"
  systemctl --user daemon-reload
  echo "The timer is removed. The pictures stay in the folder."
  exit 0
fi

server="${1:?Give the server address, for example http://homeassistant.local:8765}"
size="${2:?Give the size: 1920x1080, 1080x1920, 2560x1440 or 1440x2560, or the name of the picture}"
shift 2
install=0 wallpaper=0
for a in "$@"; do
  case "$a" in
    --install) install=1 ;;
    --wallpaper) wallpaper=1 ;;
    *) echo "Unknown option: $a" >&2; exit 2 ;;
  esac
done
[[ "$server" =~ ^https?://[A-Za-z0-9.:_-]+/?$ ]] || { echo "The server address is not valid" >&2; exit 2; }
case "$size" in
  1920x1080 | 1080x1920 | 2560x1440 | 1440x2560) path="screen/$size.png" ;;
  *) [[ "$size" =~ ^[a-z0-9]{8,12}$ ]] || { echo "The size is not valid" >&2; exit 2; }
     path="frame/$size.png" ;;
esac

pictures="$(xdg-user-dir PICTURES 2>/dev/null || true)"
folder="${TRAIN_FOLDER:-${pictures:-$HOME/Pictures}/TrainFrame}"
mkdir -p "$folder"
new="$(mktemp "$folder/.new-XXXXXX")"
trap 'rm -f "${new:?}"' EXIT
if [[ -n "${TRAIN_TOKEN:-}" ]]; then
  [[ "$TRAIN_TOKEN" =~ ^[A-Za-z0-9_-]+$ ]] || { echo "The token is not valid" >&2; exit 2; }
  mkdir -p "$(dirname "$token_file")"
  (umask 077; rm -f "${token_file:?}"; printf '%s\n' "$TRAIN_TOKEN" >"$token_file")
fi
# The token goes to curl on its input, so that the list of processes does not show it.
login=""
if [[ -r "$token_file" ]]; then login="header = \"Authorization: Bearer $(<"$token_file")\""; fi
curl --config - --fail --silent --show-error --max-time 60 --retry 2 -o "$new" "${server%/}/$path" <<<"$login"
if [[ "$(head -c 8 "$new" | od -An -tx1 | tr -d ' \n')" != 89504e470d0a1a0a ]]; then
  echo "The server did not send a picture. The old picture stays." >&2
  exit 1
fi
chmod 644 "$new"
mv -f "$new" "$folder/train.png"        # one file, so the screen saver shows no old times
echo "Saved: $folder/train.png"

if ((wallpaper)); then
  # Two file names in turn: Cinnamon sees the change each time.
  back="${XDG_DATA_HOME:-$HOME/.local/share}/train-frame"
  mkdir -p "$back"
  next=a.png old=b.png
  if [[ "$(cat "$back/current" 2>/dev/null)" == a.png ]]; then next=b.png old=a.png; fi
  cp "$folder/train.png" "$back/$next"
  gsettings set org.cinnamon.desktop.background picture-uri "file://$back/$next"
  gsettings set org.cinnamon.desktop.background picture-options 'zoom'
  echo "$next" >"$back/current"
  rm -f "${back:?}/${old:?}"
fi

if ((install)); then
  me="$(readlink -f "$0")"
  opt=""
  if ((wallpaper)); then opt=" --wallpaper"; fi
  mkdir -p "$units"
  printf '[Unit]\nDescription=Get the newest train picture\n\n[Service]\nType=oneshot\nExecStart=/usr/bin/env bash "%s" %s %s%s\n' \
    "$me" "$server" "$size" "$opt" >"$units/train-picture.service"
  printf '[Unit]\nDescription=Get the newest train picture each 30 minutes\n\n[Timer]\nOnCalendar=*:01,31\nOnStartupSec=1min\nPersistent=true\n\n[Install]\nWantedBy=timers.target\n' \
    >"$units/train-picture.timer"
  systemctl --user daemon-reload
  systemctl --user enable --now train-picture.timer
  echo "The computer now gets a new picture each 30 minutes."
fi
