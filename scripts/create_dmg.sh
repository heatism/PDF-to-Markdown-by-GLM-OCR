#!/bin/bash
# create_dmg.sh - Create a distributable DMG with Applications shortcut.
#
# Usage: bash scripts/create_dmg.sh [app_path] [version]
#   app_path  - Path to the .app bundle (default: dist/PDF to Markdown.app)
#   version   - Version string for the DMG filename (default: 1.0.0)

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

APP_PATH="${1:-$PROJECT_ROOT/dist/PDF to Markdown.app}"
VERSION="${2:-1.0.0}"
APP_NAME="PDF to Markdown"
DMG_NAME="PDFtoMarkdown-${VERSION}"
DMG_FINAL="$PROJECT_ROOT/dist/${DMG_NAME}.dmg"
DMG_TEMP="$PROJECT_ROOT/dist/${DMG_NAME}-temp.dmg"
STAGING_DIR="$PROJECT_ROOT/dist/dmg"

if [ ! -d "$APP_PATH" ]; then
    echo "ERROR: App bundle not found at: $APP_PATH"
    exit 1
fi

echo "=== Creating DMG: $DMG_NAME ==="

# Clean up previous artifacts
rm -rf "$STAGING_DIR" "$DMG_TEMP" "$DMG_FINAL"

# Stage files
echo "  Staging files..."
mkdir -p "$STAGING_DIR"
cp -R "$APP_PATH" "$STAGING_DIR/"
ln -s /Applications "$STAGING_DIR/Applications"

# Calculate required size (app size + 20MB padding)
APP_SIZE_KB=$(du -sk "$STAGING_DIR" | awk '{print $1}')
DMG_SIZE_KB=$((APP_SIZE_KB + 20480))

# Create temporary read-write DMG
echo "  Creating temporary DMG..."
hdiutil create \
    -srcfolder "$STAGING_DIR" \
    -volname "$APP_NAME" \
    -fs HFS+ \
    -fsargs "-c c=64,a=16,e=16" \
    -format UDRW \
    -size "${DMG_SIZE_KB}k" \
    "$DMG_TEMP"

# Mount the temporary DMG
echo "  Configuring DMG layout..."
MOUNT_OUTPUT=$(hdiutil attach -readwrite -noverify "$DMG_TEMP")
DEVICE=$(echo "$MOUNT_OUTPUT" | grep '/dev/' | head -1 | awk '{print $1}')
MOUNT_POINT="/Volumes/$APP_NAME"

# Wait for mount with timeout
TIMEOUT=20
ELAPSED=0
while [ ! -d "$MOUNT_POINT" ] && [ $ELAPSED -lt $TIMEOUT ]; do
    sleep 1
    ELAPSED=$((ELAPSED + 1))
done
if [ ! -d "$MOUNT_POINT" ]; then
    echo "ERROR: Mount point $MOUNT_POINT did not appear after ${TIMEOUT}s"
    exit 1
fi

# Set Finder window layout via AppleScript
osascript <<APPLESCRIPT
tell application "Finder"
    tell disk "$APP_NAME"
        open
        set current view of container window to icon view
        set toolbar visible of container window to false
        set statusbar visible of container window to false
        set bounds of container window to {400, 200, 900, 500}
        set theViewOptions to the icon view options of container window
        set arrangement of theViewOptions to not arranged
        set icon size of theViewOptions to 80
        set position of item "$APP_NAME.app" of container window to {130, 150}
        set position of item "Applications" of container window to {370, 150}
        close
        open
        update without registering applications
    end tell
end tell
APPLESCRIPT

# Small delay for Finder to apply layout
sleep 3

# Unmount
hdiutil detach "$DEVICE" -quiet

# Convert to compressed read-only DMG
echo "  Compressing DMG..."
hdiutil convert "$DMG_TEMP" \
    -format UDZO \
    -imagekey zlib-level=9 \
    -o "$DMG_FINAL"

# Clean up
rm -f "$DMG_TEMP"
rm -rf "$STAGING_DIR"

echo ""
echo "=== DMG created successfully ==="
echo "  Output: $DMG_FINAL"
echo "  Size: $(du -sh "$DMG_FINAL" | awk '{print $1}')"
