#!/usr/bin/env python3
"""
Automated Twitter bookmarks sync workflow.

Opens Chrome to Twitter bookmarks, waits for export, auto-imports.

Usage:
    python scripts/sync_twitter_bookmarks.py [--timeout 300]
"""

import os
import sys
import time
import subprocess
from pathlib import Path
from datetime import datetime

# Paths
PKM_ROOT = Path(__file__).parent.parent
DOWNLOADS = Path.home() / "Downloads"

# File patterns to detect (now using glob patterns)
FILE_PATTERNS = [
    "twitter*bookmark*.json",
    "bookmark*.json",
]

# Timeout in seconds (default 5 minutes)
DEFAULT_TIMEOUT = 300


def send_notification(title, message, sound="Glass"):
    """Send macOS notification."""
    try:
        subprocess.run([
            "osascript", "-e",
            f'display notification "{message}" with title "{title}" sound name "{sound}"'
        ], check=True, capture_output=True)
    except:
        pass


def open_chrome_to_bookmarks():
    """Open Chrome browser to Twitter bookmarks page."""
    print("Opening Chrome to Twitter bookmarks...")

    # Try to open Chrome to Twitter bookmarks
    chrome_paths = [
        "/Applications/Google Chrome.app",
        "/Applications/Chrome.app",
    ]

    chrome_path = None
    for path in chrome_paths:
        if Path(path).exists():
            chrome_path = path
            break

    if not chrome_path:
        print("⚠️  Chrome browser not found. Please install Chrome.")
        print("   Download: https://www.google.com/chrome/")
        return False

    try:
        subprocess.run([
            "open", "-a", chrome_path,
            "https://twitter.com/i/bookmarks"
        ], check=True)
        print("✓ Chrome opened to Twitter bookmarks")
        return True
    except Exception as e:
        print(f"Error opening Chrome: {e}")
        return False


def find_latest_export():
    """Find the most recent Twitter bookmarks export file."""
    candidates = []

    # Search for files matching patterns
    for pattern in FILE_PATTERNS:
        for filepath in DOWNLOADS.glob(pattern):
            if filepath.is_file():
                candidates.append((filepath, filepath.stat().st_mtime))

    if not candidates:
        return None

    # Return most recently modified file
    candidates.sort(key=lambda x: x[1], reverse=True)
    return candidates[0][0]


def wait_for_export(timeout=DEFAULT_TIMEOUT):
    """Wait for user to export bookmarks file."""
    print(f"\nWaiting for bookmark export (timeout: {timeout}s)...")
    print("Steps:")
    print("  1. Twitter bookmarks page is loading...")
    print("  2. Scroll through bookmarks (extension captures automatically)")
    print("  3. Click extension icon in toolbar")
    print("  4. Click 'Export Bookmarks' → Save as JSON")
    print("  5. Script will auto-detect and import!\n")

    # Send notification
    send_notification(
        "Twitter Export Ready",
        "Scroll bookmarks → Click extension → Export JSON"
    )

    # Get initial state
    initial_file = find_latest_export()
    initial_time = initial_file.stat().st_mtime if initial_file else 0

    start_time = time.time()

    while True:
        # Check for new file
        latest_file = find_latest_export()

        if latest_file:
            latest_time = latest_file.stat().st_mtime

            # Debug: show what we found
            elapsed = time.time() - start_time
            if int(elapsed) % 10 == 0 and elapsed > 0:  # Every 10 seconds
                print(f"  [Debug] Found: {latest_file.name}, modified {latest_time - start_time:.1f}s ago")

            # New file detected (modified after we started)
            if latest_time > start_time:
                print(f"\n✓ Export detected: {latest_file.name}")
                return latest_file

        # Check timeout
        elapsed = time.time() - start_time
        if elapsed > timeout:
            print(f"\n⚠️  Timeout after {timeout}s - no export detected")
            return None

        # Show progress
        remaining = int(timeout - elapsed)
        if remaining % 30 == 0:  # Every 30 seconds
            print(f"  Still waiting... ({remaining}s remaining)")

        time.sleep(1)


def import_bookmarks(json_file):
    """Import bookmarks using existing script."""
    print(f"\nImporting bookmarks from {json_file.name}...")

    try:
        result = subprocess.run([
            "python3",
            str(PKM_ROOT / "scripts" / "import_twitter_bookmarks.py"),
            str(json_file)
        ], check=True, capture_output=True, text=True)

        print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Import failed: {e}")
        print(e.stdout)
        print(e.stderr)
        return False


def sync_to_raindrop():
    """Sync imported bookmarks to Raindrop."""
    print(f"\nSyncing to Raindrop...")

    try:
        result = subprocess.run([
            "python3",
            str(PKM_ROOT / "scripts" / "sync_twitter_to_raindrop.py")
        ], check=True, capture_output=True, text=True)

        print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Raindrop sync failed: {e}")
        print(e.stdout)
        print(e.stderr)
        return False


def main():
    """Main workflow."""
    print("=== Automated Twitter Bookmarks Sync ===\n")

    # Parse timeout argument
    timeout = DEFAULT_TIMEOUT
    if "--timeout" in sys.argv:
        try:
            idx = sys.argv.index("--timeout")
            timeout = int(sys.argv[idx + 1])
        except:
            print("Invalid timeout, using default 300s")

    # Step 1: Open Chrome to bookmarks
    if not open_chrome_to_bookmarks():
        print("\n❌ Failed to open Chrome")
        sys.exit(1)

    # Give browser time to load
    time.sleep(3)

    # Step 2: Wait for export
    export_file = wait_for_export(timeout)

    if not export_file:
        print("\n⚠️  No export detected. You can run manually:")
        print(f"    python3 scripts/import_twitter_bookmarks.py ~/Downloads/twitter-bookmarks.json")
        sys.exit(0)

    # Step 3: Import to local markdown
    if not import_bookmarks(export_file):
        print("\n❌ Import failed")
        send_notification(
            "Twitter Sync Failed",
            "Check terminal for details",
            sound="Basso"
        )
        sys.exit(1)

    # Step 4: Sync to Raindrop
    if sync_to_raindrop():
        print("\n✅ Twitter → Raindrop sync complete!")
        send_notification(
            "Twitter → Raindrop Complete",
            "Bookmarks imported and synced to Raindrop"
        )
    else:
        print("\n⚠️  Import succeeded but Raindrop sync failed")
        send_notification(
            "Raindrop Sync Failed",
            "Local import OK, but Raindrop sync failed",
            sound="Basso"
        )
        sys.exit(1)


if __name__ == "__main__":
    main()
