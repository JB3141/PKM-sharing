#!/bin/bash
# Rebuild PKM Sync.app with URL scheme registration
# This script ensures the pkmsync:// URL scheme is always properly configured
#
# NOTE: Builds in project folder to maintain iTerm automation permissions

set -e

PKM_ROOT="$( cd "$( dirname "${BASH_SOURCE[0]}" )/.." && pwd )"
APP_NAME="PKM Sync.app"
APP_PATH="$PKM_ROOT/$APP_NAME"
APPLESCRIPT="$PKM_ROOT/scripts/pkm_sync_handler.applescript"
# CONFIGURATION: Update this to your own bundle ID (reverse domain format)
BUNDLE_ID="com.user.pkmsync"

echo "🔨 Rebuilding PKM Sync.app..."

# Remove old app if it exists
if [ -d "$APP_PATH" ]; then
    echo "  Removing old build..."
    rm -rf "$APP_PATH"
fi

# Compile AppleScript
echo "  Compiling AppleScript..."
osacompile -o "$APP_PATH" "$APPLESCRIPT"

# Configure Info.plist with bundle ID and URL scheme
echo "  Configuring bundle identifier and URL scheme..."
INFO_PLIST="$APP_PATH/Contents/Info.plist"

# Add CFBundleIdentifier and CFBundleVersion using plutil
plutil -insert CFBundleIdentifier -string "$BUNDLE_ID" "$INFO_PLIST"
plutil -insert CFBundleVersion -string "1.0" "$INFO_PLIST"
echo "  ✓ Added bundle identifier: $BUNDLE_ID"

# Add URL scheme configuration using plutil
plutil -insert CFBundleURLTypes -xml '<array><dict><key>CFBundleURLName</key><string>PKM Sync URL</string><key>CFBundleURLSchemes</key><array><string>pkmsync</string></array></dict></array>' "$INFO_PLIST"
echo "  ✓ Added URL scheme to Info.plist"

# Sign the app to bind Info.plist
echo "  Code signing app to bind Info.plist..."
codesign -f -s - --deep "$APP_PATH"
echo "  ✓ App signed successfully"

# Register with Launch Services
echo "  Registering with macOS Launch Services..."
/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -f "$APP_PATH"
echo "  ✓ Registered bundle ID: $BUNDLE_ID"

echo ""
echo "✅ PKM Sync.app rebuilt successfully!"
echo ""
echo "📍 App location: $APP_PATH"
echo ""
echo "Test it:"
echo "  open 'pkmsync://sync'"
echo ""
