#!/usr/bin/env python3
"""
Sync items from Apple Notes "PKM Inbox" to PKM system.

Reads the "PKM Inbox" note, extracts items above the separator line,
saves them to inbox/, and moves synced items below the separator.

Note Structure:
    === YOUR NOTE (add above this line) ===
    [Your new items here, separated by ---]

    === SYNCED (don't edit below) ===
    [Previously synced items for reference]

Usage:
    python scripts/sync_apple_notes.py
"""

import os
import sys
import subprocess
import json
from datetime import datetime, timezone
from pathlib import Path
import hashlib

# Paths
PKM_ROOT = Path(__file__).parent.parent
INBOX_DIR = PKM_ROOT / "inbox"
METADATA_DIR = PKM_ROOT / ".metadata"
NOTES_STATE_FILE = METADATA_DIR / "apple-notes-sync-state.json"

# Ensure directories exist
INBOX_DIR.mkdir(exist_ok=True)

# Note name
NOTE_NAME = "PKM Inbox"
SEPARATOR_TOP = "=== YOUR NOTE (add above this line) ==="
SEPARATOR_BOTTOM = "=== SYNCED (don't edit below) ==="


def send_notification(title, message, success=True):
    """Send macOS notification."""
    sound = "Glass" if success else "Basso"
    try:
        subprocess.run([
            "osascript", "-e",
            f'display notification "{message}" with title "{title}" sound name "{sound}"'
        ], check=True, capture_output=True)
    except Exception as e:
        print(f"Failed to send notification: {e}")


def read_note_content():
    """Read content from Apple Notes using AppleScript."""
    applescript = f'''
tell application "Notes"
    set noteFound to false
    repeat with acc in accounts
        repeat with fold in folders of acc
            repeat with n in notes of fold
                if name of n is "{NOTE_NAME}" then
                    set noteFound to true
                    return body of n
                end if
            end repeat
        end repeat
    end repeat

    if not noteFound then
        return "NOTE_NOT_FOUND"
    end if
end tell
'''

    try:
        result = subprocess.run(
            ["osascript", "-e", applescript],
            capture_output=True,
            text=True,
            check=True
        )
        content = result.stdout.strip()

        if content == "NOTE_NOT_FOUND":
            return None

        return content
    except subprocess.CalledProcessError as e:
        print(f"Error reading note: {e}")
        print(f"Output: {e.output}")
        return None


def write_note_content(new_content):
    """Write content back to Apple Notes using AppleScript."""
    # Convert to proper HTML for Apple Notes
    # Each line should be wrapped in <div> tags
    lines = new_content.split('\n')
    html_lines = [f'<div>{line if line.strip() else "<br>"}</div>' for line in lines]
    html_content = ''.join(html_lines)

    # Escape quotes and backslashes for AppleScript
    escaped_content = html_content.replace('\\', '\\\\').replace('"', '\\"')

    applescript = f'''
tell application "Notes"
    set noteFound to false
    repeat with acc in accounts
        repeat with fold in folders of acc
            repeat with n in notes of fold
                if name of n is "{NOTE_NAME}" then
                    set noteFound to true
                    set body of n to "{escaped_content}"
                    return "SUCCESS"
                end if
            end repeat
        end repeat
    end repeat

    if not noteFound then
        return "NOTE_NOT_FOUND"
    end if
end tell
'''

    try:
        result = subprocess.run(
            ["osascript", "-e", applescript],
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout.strip() == "SUCCESS"
    except subprocess.CalledProcessError as e:
        print(f"Error writing note: {e}")
        return False


def parse_note_content(content):
    """Parse note content into new items and synced items."""
    # Strip HTML tags that Apple Notes might add
    import re
    # Simple HTML stripping - Apple Notes uses basic HTML
    content = re.sub(r'<div[^>]*>', '\n', content)
    content = re.sub(r'</div>', '', content)
    content = re.sub(r'<br\s*/?>', '\n', content)
    content = re.sub(r'<[^>]+>', '', content)
    content = content.replace('&nbsp;', ' ')
    content = content.strip()

    # Remove the title line if it's present (Apple Notes includes it in body)
    lines = content.split('\n')
    if lines and lines[0].strip() == NOTE_NAME:
        content = '\n'.join(lines[1:]).strip()

    # Find separator positions
    # Items to sync are BEFORE the top separator (more intuitive)
    if SEPARATOR_TOP in content:
        top_split = content.split(SEPARATOR_TOP, 1)
        new_section = top_split[0].strip()  # Items BEFORE top separator = new items
        after_top = top_split[1] if len(top_split) > 1 else ""
    else:
        # No separators yet - treat everything as new
        return content, "", ""

    if SEPARATOR_BOTTOM in after_top:
        bottom_split = after_top.split(SEPARATOR_BOTTOM, 1)
        synced_section = bottom_split[1].strip() if len(bottom_split) > 1 else ""
    else:
        # No bottom separator yet
        synced_section = ""

    return new_section, synced_section, ""


def split_into_items(text):
    """Split text into individual items using --- separator."""
    if not text:
        return []

    # Split by triple dash
    items = text.split('\n---\n')
    # Filter out empty items
    items = [item.strip() for item in items if item.strip()]

    return items


def save_item_to_inbox(item_text, index):
    """Save a single item to inbox/ as markdown file."""
    timestamp = datetime.now().strftime("%Y-%m-%d-%H%M%S")

    # Generate a short hash from content for uniqueness
    content_hash = hashlib.sha256(item_text.encode()).hexdigest()[:6]

    filename = f"apple-notes-{timestamp}-{index}-{content_hash}.md"
    filepath = INBOX_DIR / filename

    # Create frontmatter
    frontmatter = f"""---
source: apple-notes
imported_date: {datetime.now(timezone.utc).isoformat()}
---

"""

    full_content = frontmatter + item_text + "\n"

    try:
        filepath.write_text(full_content)
        return True
    except Exception as e:
        print(f"Error writing {filename}: {e}")
        return False


def reconstruct_note(new_items_text, synced_section):
    """Reconstruct note with items moved to synced section."""
    # Clear top section, move synced items to bottom
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")

    # Build synced history with new items - each sync gets its own line with blank line after
    synced_with_new = f"""[Synced on {timestamp}]
{new_items_text}"""

    if synced_section:
        # Add separator between sync entries
        synced_with_new += f"\n\n---\n\n{synced_section}"

    synced_with_new = synced_with_new.strip()

    # Reconstruct full note with proper spacing:
    # - Title on first line
    # - Blank lines for easy content addition
    # - Separators
    # - Synced history
    reconstructed = f"""{NOTE_NAME}



{SEPARATOR_TOP}

{SEPARATOR_BOTTOM}

{synced_with_new}"""

    return reconstructed


def main():
    """Main sync function."""
    print("=== Apple Notes Sync Started ===", file=sys.stderr)

    # Track synced items for summary
    synced_items = []

    # Read note content
    print(f"Reading '{NOTE_NAME}' note...", file=sys.stderr)
    content = read_note_content()

    if content is None:
        error_msg = f"Note '{NOTE_NAME}' not found. Please create it in Apple Notes."
        print(f"Error: {error_msg}", file=sys.stderr)
        print("\nTo set up:", file=sys.stderr)
        print(f"1. Open Apple Notes", file=sys.stderr)
        print(f"2. Create a new note named '{NOTE_NAME}'", file=sys.stderr)
        print(f"3. Add this structure:", file=sys.stderr)
        print(f"   {SEPARATOR_TOP}", file=sys.stderr)
        print(f"   [Your items here]", file=sys.stderr)
        print(f"   {SEPARATOR_BOTTOM}", file=sys.stderr)
        send_notification("Apple Notes Sync Failed", error_msg, success=False)
        # Output error JSON
        output = {"source": "Apple Notes", "new": 0, "updated": 0, "errors": 1, "warnings": 0, "items": []}
        print(json.dumps(output, indent=2))
        sys.exit(1)

    # Parse content
    new_section, synced_section, before_top = parse_note_content(content)

    if not new_section:
        print("No new items to sync", file=sys.stderr)
        send_notification("Apple Notes Sync", "No new items", success=True)
        # Output JSON
        output = {"source": "Apple Notes", "new": 0, "updated": 0, "errors": 0, "warnings": 0, "items": []}
        print(json.dumps(output, indent=2))
        return

    # Split into individual items
    items = split_into_items(new_section)

    if not items:
        print("No new items found (empty section)", file=sys.stderr)
        send_notification("Apple Notes Sync", "No new items", success=True)
        # Output JSON
        output = {"source": "Apple Notes", "new": 0, "updated": 0, "errors": 0, "warnings": 0, "items": []}
        print(json.dumps(output, indent=2))
        return

    print(f"Found {len(items)} item(s) to sync", file=sys.stderr)

    # Save each item
    saved_count = 0
    failed_count = 0
    for i, item in enumerate(items, 1):
        print(f"Saving item {i}/{len(items)}...", file=sys.stderr)
        if save_item_to_inbox(item, i):
            saved_count += 1
            # Add to synced items
            synced_items.append({
                "content": item.strip()
            })
        else:
            print(f"  ⚠️  Failed to save item {i}", file=sys.stderr)
            failed_count += 1

    # Update note - move synced items to bottom section
    print("Updating Apple Notes...", file=sys.stderr)
    new_note_content = reconstruct_note(new_section, synced_section)

    if write_note_content(new_note_content):
        print(f"✓ Note updated - {saved_count} items moved to synced section", file=sys.stderr)
    else:
        print("⚠️  Warning: Items saved to inbox/ but failed to update note", file=sys.stderr)

    # Summary
    print("\n=== Sync Complete ===", file=sys.stderr)
    print(f"Items synced: {saved_count}", file=sys.stderr)
    print(f"Saved to: {INBOX_DIR}/", file=sys.stderr)

    # Notification
    send_notification(
        "Apple Notes Sync Complete",
        f"✓ Synced {saved_count} item(s) to inbox",
        success=True
    )

    # Output JSON summary to stdout for cmd_sync to parse
    output = {
        "source": "Apple Notes",
        "new": saved_count,
        "updated": 0,
        "errors": failed_count,
        "warnings": 0,
        "items": synced_items
    }
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
