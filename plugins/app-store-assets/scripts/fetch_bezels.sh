#!/bin/bash
# Download Apple's official device bezels (Product Bezels from Apple Design Resources)
# straight from Apple into the shared data folder on this Mac. Bezels may not be
# redistributed, so the plugin does not ship them.
#
# Data folder: ~/Library/Application Support/app-store-assets/
# (change it with the environment variable APP_STORE_ASSETS_HOME).
#
# Usage:
#   fetch_bezels.sh --list                        list the bezels in the data folder
#   fetch_bezels.sh <DMG name> --accept-license   download and add them to the data folder
#     e.g. fetch_bezels.sh Bezel-iPhone-18 --accept-license
#          fetch_bezels.sh "Bezel-iPad-Pro-(M5)" --accept-license
#
# Find the DMG name from the "Product Bezels" links on https://developer.apple.com/design/resources/
# (https://devimages-cdn.apple.com/design/resources/download/<name>.dmg). Use the latest devices.
#
# --accept-license means the user has agreed to the "Apple Design Resources License" in the DMG.
# If you run this on someone's behalf, ask them to agree first.
set -euo pipefail

# data_home.py decides the data folder (so render.py and this script always agree)
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
HOME_DIR="$(python3 "$SCRIPT_DIR/data_home.py" || true)"
if [[ -z "$HOME_DIR" ]]; then
  echo "Could not find the data folder (check that python3 \"$SCRIPT_DIR/data_home.py\" runs)" >&2
  exit 4
fi
BEZEL_DIR="$HOME_DIR/bezels"

if [[ "${1:-}" == "--list" ]]; then
  echo "Data folder: $BEZEL_DIR"
  NAMES="$(ls -1 "$BEZEL_DIR" 2>/dev/null | grep -i '\.png$' || true)"
  echo "${NAMES:-(empty)}"
  exit 0
fi

NAME="${1:-}"
ACCEPT="${2:-}"
if [[ -z "$NAME" ]]; then
  sed -n '2,19p' "$0" | sed 's/^# \{0,1\}//'
  exit 1
fi
NAME="${NAME%.dmg}"
URL="https://devimages-cdn.apple.com/design/resources/download/${NAME}.dmg"

if [[ "$ACCEPT" != "--accept-license" ]]; then
  cat <<EOF
These bezels require agreeing to the Apple Design Resources License.
  - Use: mocking up the UI of apps for Apple platforms and showing it as images
  - Do not build the bezels themselves into a product or redistribute them
  - Full text: "Apple Design Resources License.rtf" in the DMG (also copied to $BEZEL_DIR/licenses/ after download)
If you agree, run it again with --accept-license:
  $0 "$NAME" --accept-license
EOF
  exit 2
fi

WORK="$(mktemp -d)"
MNT="$WORK/mnt"
cleanup() {
  hdiutil detach "$MNT" >/dev/null 2>&1 || true
  rm -rf "$WORK"
}
trap cleanup EXIT

echo "Downloading: $URL"
curl -fsSL -o "$WORK/bezel.dmg" "$URL"

mkdir -p "$MNT" "$BEZEL_DIR/licenses"
# Answer "agree" to the license shown when the DMG is attached (only reached with --accept-license).
# yes stops with SIGPIPE once hdiutil exits, so pipefail is off for this line only.
set +o pipefail
yes | hdiutil attach -nobrowse -readonly -mountpoint "$MNT" "$WORK/bezel.dmg" >/dev/null 2>&1
set -o pipefail
if [[ ! -d "$MNT/PNG" ]]; then
  echo "Could not open the DMG, or it has no PNG folder. Contents: $(ls "$MNT" 2>/dev/null | tr '\n' ' ')" >&2
  exit 3
fi

COUNT=0
while IFS= read -r -d '' png; do
  cp "$png" "$BEZEL_DIR/"
  COUNT=$((COUNT + 1))
done < <(find "$MNT/PNG" -name '*.png' -print0 2>/dev/null)
find "$MNT" -maxdepth 1 -name '*License*' -exec cp {} "$BEZEL_DIR/licenses/${NAME} - License.rtf" \; 2>/dev/null || true

if [[ "$COUNT" -eq 0 ]]; then
  echo "No PNG files found (the DMG layout may have changed). Contents:" >&2
  ls "$MNT" >&2
  exit 3
fi
echo "Added $COUNT files to $BEZEL_DIR:"
ls -1 "$BEZEL_DIR" | grep -i '\.png$' | grep -i -- "$(echo "$NAME" | sed 's/^Bezel-//; s/-/ /g' | cut -c1-6)" || true
