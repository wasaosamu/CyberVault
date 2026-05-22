#!/usr/bin/env bash
set -euo pipefail

# Build a CyberVault.dmg from dist/CyberVault.app using hdiutil.
# Layout inside the .dmg:
#   /CyberVault.app
#   /Applications (symlink — user drags the app onto it to install)

cd "$(dirname "$0")/.."

APP_NAME="CyberVault"
APP_PATH="dist/${APP_NAME}.app"
DMG_PATH="dist/${APP_NAME}.dmg"
STAGING="dist/dmg_staging"

if [[ ! -d "$APP_PATH" ]]; then
  echo "Error: $APP_PATH not found. Run: .venv/bin/pyinstaller --noconfirm CyberVault.spec"
  exit 1
fi

rm -rf "$STAGING" "$DMG_PATH"
mkdir -p "$STAGING"

cp -R "$APP_PATH" "$STAGING/"
ln -s /Applications "$STAGING/Applications"

hdiutil create \
  -volname "$APP_NAME" \
  -srcfolder "$STAGING" \
  -ov \
  -format UDZO \
  "$DMG_PATH"

rm -rf "$STAGING"

echo ""
echo "Created: $DMG_PATH"
ls -lh "$DMG_PATH"
