#!/bin/bash
# Setup script for PKM web server as system service

set -e

echo "======================================"
echo "PKM Web Server Setup"
echo "======================================"
echo

# Get the current directory
PKM_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
echo "📁 PKM Directory: $PKM_DIR"
echo

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3 first."
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"
echo

# Install Python dependencies
echo "📦 Installing Python dependencies..."
pip3 install Flask flask-cors

echo
echo "✅ Dependencies installed"
echo

# Create logs directory
mkdir -p "$PKM_DIR/logs"
echo "✅ Created logs directory"
echo

# Update the plist file with correct paths
PLIST_FILE="$PKM_DIR/com.pkm.webserver.plist"
PLIST_DEST="$HOME/Library/LaunchAgents/com.pkm.webserver.plist"

echo "📝 Configuring launch agent..."

# Replace placeholder paths in plist
sed "s|REPLACE_WITH_FULL_PATH|$PKM_DIR|g" "$PLIST_FILE" > "$PLIST_DEST"

echo "✅ Launch agent configured"
echo

# Load the launch agent
echo "🚀 Loading launch agent..."

# Unload if already loaded
launchctl unload "$PLIST_DEST" 2>/dev/null || true

# Load the new agent
launchctl load "$PLIST_DEST"

echo "✅ Launch agent loaded"
echo

# Wait a moment for service to start
sleep 2

# Check if service is running
if curl -s http://localhost:5000 > /dev/null 2>&1; then
    echo "✅ Web server is running!"
    echo
    echo "======================================"
    echo "Setup Complete!"
    echo "======================================"
    echo
    echo "🌐 Access your PKM system at:"
    echo "   • Local: http://localhost:5000"
    echo "   • Reading Session: http://localhost:5000/session"
    echo
    echo "📱 Next steps:"
    echo "   1. Open the URL on your iPhone to test"
    echo "   2. Create an iOS Shortcut (see QUICKSTART.md)"
    echo "   3. Assign shortcut to Action Button"
    echo
    echo "🔧 Management commands:"
    echo "   Stop:  launchctl unload ~/Library/LaunchAgents/com.pkm.webserver.plist"
    echo "   Start: launchctl load ~/Library/LaunchAgents/com.pkm.webserver.plist"
    echo "   Logs:  tail -f $PKM_DIR/logs/webserver.log"
    echo
else
    echo "⚠️  Web server may not be running. Check logs:"
    echo "   tail -f $PKM_DIR/logs/webserver.error.log"
    echo
    echo "To manually start the server for testing:"
    echo "   python3 $PKM_DIR/scripts/web_server.py"
fi
