#!/bin/bash
# create_icon.sh - Generate .icns app icon from a Python-generated PNG.
#
# 1. Runs generate_icon.py to create assets/icon_base.png (1024x1024)
# 2. Uses sips to resize into all required sizes for an .iconset
# 3. Uses iconutil to convert .iconset -> .icns

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

ASSETS_DIR="$PROJECT_ROOT/assets"
BASE_PNG="$ASSETS_DIR/icon_base.png"
ICONSET_DIR="$ASSETS_DIR/AppIcon.iconset"
ICNS_FILE="$ASSETS_DIR/AppIcon.icns"

echo "=== Generating base icon PNG ==="
python3 "$SCRIPT_DIR/generate_icon.py" "$BASE_PNG"

if [ ! -f "$BASE_PNG" ]; then
    echo "ERROR: Failed to generate $BASE_PNG"
    exit 1
fi

echo "=== Creating iconset ==="
rm -rf "$ICONSET_DIR"
mkdir -p "$ICONSET_DIR"

# Required sizes: 16, 32, 128, 256, 512 (plus @2x variants)
declare -a SIZES=(
    "icon_16x16:16"
    "icon_16x16@2x:32"
    "icon_32x32:32"
    "icon_32x32@2x:64"
    "icon_128x128:128"
    "icon_128x128@2x:256"
    "icon_256x256:256"
    "icon_256x256@2x:512"
    "icon_512x512:512"
    "icon_512x512@2x:1024"
)

for entry in "${SIZES[@]}"; do
    name="${entry%%:*}"
    pixels="${entry##*:}"
    output="$ICONSET_DIR/${name}.png"
    cp "$BASE_PNG" "$output"
    sips -z "$pixels" "$pixels" "$output" --out "$output" > /dev/null 2>&1
    echo "  Created ${name}.png (${pixels}x${pixels})"
done

echo "=== Converting to .icns ==="
iconutil -c icns "$ICONSET_DIR" -o "$ICNS_FILE"

if [ -f "$ICNS_FILE" ]; then
    echo "Icon created: $ICNS_FILE"
    # Clean up iconset directory
    rm -rf "$ICONSET_DIR"
else
    echo "ERROR: Failed to create $ICNS_FILE"
    exit 1
fi

echo "=== Done ==="
