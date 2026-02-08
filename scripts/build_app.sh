#!/bin/bash
# build_app.sh - Master build script for PDF to Markdown .app bundle.
#
# Steps:
#   1. Generate app icon (.icns)
#   2. Verify PyInstaller is installed
#   3. Clean previous build artifacts
#   4. Run PyInstaller with spec file
#   5. Ad-hoc code sign the .app
#   6. Create DMG

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

APP_NAME="PDF to Markdown"
APP_PATH="$PROJECT_ROOT/dist/$APP_NAME.app"
VERSION="${VERSION:-1.0.0}"

echo "========================================"
echo "  PDF to Markdown - macOS App Builder"
echo "========================================"
echo ""

# -------------------------------------------
# Step 1: Generate app icon
# -------------------------------------------
echo "[1/6] Generating app icon..."
if [ -f "$PROJECT_ROOT/assets/AppIcon.icns" ]; then
    echo "  Icon already exists, skipping."
else
    bash "$SCRIPT_DIR/create_icon.sh"
fi
echo ""

# -------------------------------------------
# Step 2: Verify PyInstaller
# -------------------------------------------
echo "[2/6] Checking PyInstaller..."
if ! python3 -m PyInstaller --version > /dev/null 2>&1; then
    echo "  PyInstaller not found. Installing..."
    pip3 install pyinstaller
fi
echo "  PyInstaller $(python3 -m PyInstaller --version)"
echo ""

# -------------------------------------------
# Step 3: Clean previous build
# -------------------------------------------
echo "[3/6] Cleaning previous build artifacts..."
rm -rf "$PROJECT_ROOT/build" "$PROJECT_ROOT/dist"
echo "  Cleaned."
echo ""

# -------------------------------------------
# Step 4: Run PyInstaller
# -------------------------------------------
echo "[4/6] Building .app with PyInstaller..."
cd "$PROJECT_ROOT"
python3 -m PyInstaller PDFtoMarkdown.spec --noconfirm
echo ""

# -------------------------------------------
# Step 5: Verify and sign
# -------------------------------------------
echo "[5/6] Verifying and signing..."
if [ ! -d "$APP_PATH" ]; then
    echo "ERROR: Build failed - $APP_PATH not found"
    exit 1
fi

echo "  App bundle created: $APP_PATH"
echo "  Size: $(du -sh "$APP_PATH" | awk '{print $1}')"

# Ad-hoc code signing (no Apple Developer ID)
echo "  Signing with ad-hoc identity..."
codesign --force --deep --sign - "$APP_PATH"
echo "  Signed."

# Verify signature
if codesign --verify --deep --strict "$APP_PATH" 2>/dev/null; then
    echo "  Signature verified."
else
    echo "  WARNING: Signature verification failed (may still work)."
fi
echo ""

# -------------------------------------------
# Step 6: Create DMG
# -------------------------------------------
echo "[6/6] Creating DMG..."
bash "$SCRIPT_DIR/create_dmg.sh" "$APP_PATH" "$VERSION"
echo ""

echo "========================================"
echo "  Build complete!"
echo "========================================"
echo ""
echo "  App:  $APP_PATH"
echo "  DMG:  $PROJECT_ROOT/dist/PDFtoMarkdown-${VERSION}.dmg"
echo ""
echo "  Note: Since this app is not signed with an Apple Developer ID,"
echo "  users will need to right-click -> Open on first launch."
