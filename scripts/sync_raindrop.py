#!/usr/bin/env python3
"""
Sync bookmarks from Raindrop.io to PKM system.

Fetches all raindrops (bookmarks) with metadata, preserves tags and collections,
generates collision-proof filenames, and tracks sync state.

Usage:
    python scripts/sync_raindrop.py [--full]

Options:
    --full  Do a full sync of all raindrops (ignores last sync timestamp)
"""

import os
import sys
import json
import hashlib
import re
from datetime import datetime, timezone
from pathlib import Path
import requests
import time
import subprocess

# Paths
PKM_ROOT = Path(__file__).parent.parent
BOOKMARKS_DIR = PKM_ROOT / "bookmarks"
METADATA_DIR = PKM_ROOT / ".metadata"
TOKEN_FILE = METADATA_DIR / "raindrop-token.txt"
URL_MAP_FILE = METADATA_DIR / "raindrop-url-to-filename.json"
SYNC_STATE_FILE = METADATA_DIR / "raindrop-sync-state.json"
LOG_DIR = METADATA_DIR / "sync-logs"

# API Configuration
RAINDROP_API_BASE = "https://api.raindrop.io/rest/v1"
RAINDROPS_ENDPOINT = f"{RAINDROP_API_BASE}/raindrops/0"  # 0 = all raindrops

# Ensure directories exist
BOOKMARKS_DIR.mkdir(exist_ok=True)
LOG_DIR.mkdir(exist_ok=True)


class SyncLogger:
    """Handle logging to both file and console."""

    def __init__(self):
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        self.log_file = LOG_DIR / f"raindrop-{timestamp}.log"
        self.latest_link = LOG_DIR / "raindrop-latest.log"
        self.errors = []
        self.warnings = []
        self.new_bookmarks = 0
        self.updated_bookmarks = 0
        self.synced_items = []  # Track detailed item info for summary

    def log(self, message, level="INFO"):
        """Log message to file and console."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_line = f"[{timestamp}] {level}: {message}"

        # Write to file
        with open(self.log_file, "a") as f:
            f.write(log_line + "\n")

        # Print to console (stderr to keep stdout clean for JSON)
        print(log_line, file=sys.stderr)

        # Track errors/warnings
        if level == "ERROR":
            self.errors.append(message)
        elif level == "WARNING":
            self.warnings.append(message)

    def finalize(self):
        """Create symlink to latest log and return summary."""
        # Update latest symlink
        if self.latest_link.exists():
            self.latest_link.unlink()
        self.latest_link.symlink_to(self.log_file.name)

        return {
            "new_bookmarks": self.new_bookmarks,
            "updated_bookmarks": self.updated_bookmarks,
            "errors": len(self.errors),
            "warnings": len(self.warnings),
            "items": self.synced_items
        }


def load_token():
    """Load Raindrop API token."""
    if not TOKEN_FILE.exists():
        raise FileNotFoundError(
            f"No API token found at {TOKEN_FILE}\n"
            "Get your test token from: https://app.raindrop.io/settings/integrations\n"
            "Then: echo 'YOUR_TOKEN' > .metadata/raindrop-token.txt"
        )
    return TOKEN_FILE.read_text().strip()


def load_url_map():
    """Load URL to filename mapping."""
    if URL_MAP_FILE.exists():
        return json.loads(URL_MAP_FILE.read_text())
    return {}


def save_url_map(url_map):
    """Save URL to filename mapping."""
    URL_MAP_FILE.write_text(json.dumps(url_map, indent=2))


def load_sync_state():
    """Load last sync state."""
    if SYNC_STATE_FILE.exists():
        return json.loads(SYNC_STATE_FILE.read_text())
    return {"last_sync": None, "total_synced": 0}


def save_sync_state(state):
    """Save sync state."""
    SYNC_STATE_FILE.write_text(json.dumps(state, indent=2))


def make_slug(text, max_length=50):
    """Create URL-safe slug from text."""
    # Lowercase and replace spaces with hyphens
    slug = text.lower().strip()
    # Remove non-alphanumeric chars (except hyphens)
    slug = re.sub(r'[^a-z0-9-]+', '-', slug)
    # Remove multiple consecutive hyphens
    slug = re.sub(r'-+', '-', slug)
    # Trim hyphens from ends
    slug = slug.strip('-')
    # Truncate to max length
    return slug[:max_length]


def generate_filename(title, url):
    """Generate collision-proof filename: title-slug-hash.md"""
    slug = make_slug(title)
    # Use first 8 chars of SHA256 hash of URL
    url_hash = hashlib.sha256(url.encode()).hexdigest()[:8]
    return f"{slug}-{url_hash}.md"


def fetch_raindrops(token, updated_after=None, logger=None):
    """Fetch raindrops from Raindrop.io API."""
    headers = {"Authorization": f"Bearer {token}"}
    all_raindrops = []
    page = 0
    per_page = 50  # API default, can be up to 50

    while True:
        page_count = page + 1
        params = {
            "perpage": per_page,
            "page": page
        }

        if logger:
            logger.log(f"Fetching page {page_count}...")

        response = requests.get(RAINDROPS_ENDPOINT, headers=headers, params=params)

        if response.status_code != 200:
            error_msg = f"API error: {response.status_code} - {response.text}"
            if logger:
                logger.log(error_msg, "ERROR")
            raise Exception(error_msg)

        data = response.json()
        raindrops = data.get("items", [])
        all_raindrops.extend(raindrops)

        if logger:
            logger.log(f"Retrieved {len(raindrops)} raindrops from page {page_count}")

        # Check if there are more pages
        if len(raindrops) < per_page:
            break  # Last page

        page += 1

        # Rate limiting - be nice to the API
        time.sleep(0.3)

    if logger:
        logger.log(f"Total raindrops fetched: {len(all_raindrops)}")

    return all_raindrops


def create_raindrop_frontmatter(raindrop):
    """Create YAML frontmatter from Raindrop object."""
    # Extract metadata
    title = raindrop.get("title", "Untitled")
    url = raindrop.get("link", "")
    excerpt = raindrop.get("excerpt", "")
    tags = raindrop.get("tags", [])
    raindrop_type = raindrop.get("type", "link")  # link, article, image, video, document, audio
    created = raindrop.get("created")
    last_update = raindrop.get("lastUpdate")

    # Collection info
    collection = raindrop.get("collection", {})
    collection_title = collection.get("$id") if isinstance(collection, dict) else None

    # Cover image
    cover = raindrop.get("cover", "")

    # Domain
    domain = raindrop.get("domain", "")

    # Highlights/notes
    note = raindrop.get("note", "")
    highlights = raindrop.get("highlights", [])

    # Build frontmatter
    fm = ["---"]
    fm.append(f'title: "{title.replace('"', '\\"')}"')
    fm.append("type: bookmark")
    fm.append("source: raindrop")

    if url:
        fm.append(f"url: {url}")

    if domain:
        fm.append(f"domain: {domain}")

    if raindrop_type:
        fm.append(f"raindrop_type: {raindrop_type}")

    if collection_title:
        fm.append(f"collection: {collection_title}")

    if created:
        fm.append(f"created: {created}")

    if last_update:
        fm.append(f"last_update: {last_update}")

    fm.append(f"imported_date: {datetime.now(timezone.utc).isoformat()}")

    if excerpt:
        # Use YAML folded scalar style (>) for readable wrapping
        fm.append("excerpt: >")
        fm.append(wrap_text(excerpt))

    if tags:
        fm.append("tags:")
        for tag in tags:
            fm.append(f"  - {tag}")

    if cover:
        fm.append(f"cover: {cover}")

    if note:
        fm.append("notes: >")
        fm.append(wrap_text(note))

    fm.append("---")
    fm.append("")  # Blank line after frontmatter

    return "\n".join(fm)


def wrap_text(text, width=80, indent=2):
    """Wrap text at specified width with indentation for YAML folded scalars."""
    words = text.split()
    lines = []
    current_line = []
    current_length = indent  # Account for indentation

    for word in words:
        word_length = len(word)
        # +1 for space before word (except first word)
        needed_length = word_length + (1 if current_line else 0)

        if current_length + needed_length <= width:
            current_line.append(word)
            current_length += needed_length
        else:
            if current_line:
                lines.append(" " * indent + " ".join(current_line))
            current_line = [word]
            current_length = indent + word_length

    if current_line:
        lines.append(" " * indent + " ".join(current_line))

    return "\n".join(lines)


def sync_raindrop(raindrop, url_map, logger):
    """Sync a single raindrop and return item details if successful."""
    url = raindrop.get("link", "")
    if not url:
        logger.log("Skipping raindrop with no URL", "WARNING")
        return None

    title = raindrop.get("title", "Untitled")

    # Check if already synced (using URL as key)
    if url in url_map:
        existing_file = BOOKMARKS_DIR / url_map[url]
        if existing_file.exists():
            logger.log(f"Already synced: {title}", "INFO")
            return None

    # Generate filename
    filename = generate_filename(title, url)
    filepath = BOOKMARKS_DIR / filename

    # Create full content
    frontmatter = create_raindrop_frontmatter(raindrop)

    # Add highlights section if present
    highlights = raindrop.get("highlights", [])
    content_sections = [frontmatter]

    if highlights:
        content_sections.append("## Highlights\n")
        for highlight in highlights:
            highlight_text = highlight.get("text", "")
            if highlight_text:
                content_sections.append(f"> {highlight_text}\n")

    full_content = "\n".join(content_sections) + "\n"

    # Write file
    try:
        filepath.write_text(full_content)
        url_map[url] = filename
        logger.log(f"✓ Synced: {title}", "INFO")
        logger.new_bookmarks += 1

        # Collect highlight texts
        highlight_texts = [h.get("text", "") for h in highlights if h.get("text")]

        # Return item details for summary
        return {
            "title": title,
            "url": url,
            "domain": raindrop.get("domain", ""),
            "tags": raindrop.get("tags", []),
            "excerpt": raindrop.get("excerpt", ""),
            "highlights": highlight_texts
        }
    except Exception as e:
        logger.log(f"Failed to write '{filename}': {e}", "ERROR")
        return None


def send_notification(title, message, success=True):
    """Send macOS notification."""
    sound = "Glass" if success else "Basso"
    try:
        subprocess.run([
            "osascript", "-e",
            f'display notification "{message}" with title "{title}" sound name "{sound}"'
        ], check=True)
    except Exception as e:
        print(f"Failed to send notification: {e}")


def main():
    """Main sync function."""
    logger = SyncLogger()
    logger.log("=== Raindrop.io Sync Started ===")

    # Check for --full flag
    full_sync = "--full" in sys.argv
    if full_sync:
        logger.log("Running FULL sync (ignoring last sync timestamp)")

    try:
        # Load token
        token = load_token()
        logger.log("API token loaded")

        # Load state
        url_map = load_url_map()
        sync_state = load_sync_state()
        logger.log(f"Previously synced: {sync_state['total_synced']} bookmarks")

        # Fetch raindrops
        logger.log("Fetching raindrops from Raindrop.io...")
        raindrops = fetch_raindrops(token, logger=logger)

        if not raindrops:
            logger.log("No raindrops found")
            summary = logger.finalize()
            send_notification("Raindrop Sync", "No bookmarks found", success=True)
            # Output JSON summary
            output = {"source": "Raindrop Bookmarks", "new": 0, "updated": 0, "errors": 0, "warnings": 0, "items": []}
            print(json.dumps(output, indent=2))
            return

        # Sync each raindrop
        logger.log(f"Processing {len(raindrops)} raindrops...")
        for raindrop in raindrops:
            item_details = sync_raindrop(raindrop, url_map, logger)
            if item_details:
                logger.synced_items.append(item_details)

        # Save state
        save_url_map(url_map)
        sync_state["last_sync"] = datetime.now(timezone.utc).isoformat()
        sync_state["total_synced"] = len(url_map)
        save_sync_state(sync_state)

        # Finalize
        summary = logger.finalize()
        logger.log("=== Sync Complete ===")
        logger.log(f"New bookmarks: {summary['new_bookmarks']}")
        logger.log(f"Warnings: {summary['warnings']}")
        logger.log(f"Errors: {summary['errors']}")

        # Send notification
        if summary['errors'] > 0:
            send_notification(
                "Raindrop Sync Failed",
                f"{summary['errors']} errors occurred. Check logs.",
                success=False
            )
        else:
            send_notification(
                "Raindrop Sync Complete",
                f"✓ Synced {summary['new_bookmarks']} new bookmarks",
                success=True
            )

        # Output JSON summary to stdout for cmd_sync to parse
        output = {
            "source": "Raindrop Bookmarks",
            "new": summary['new_bookmarks'],
            "updated": summary.get('updated_bookmarks', 0),
            "errors": summary['errors'],
            "warnings": summary['warnings'],
            "items": summary['items']
        }
        print(json.dumps(output, indent=2))

    except Exception as e:
        logger.log(f"Fatal error: {e}", "ERROR")
        logger.finalize()
        send_notification("Raindrop Sync Failed", str(e), success=False)
        # Output error JSON
        output = {"source": "Raindrop Bookmarks", "new": 0, "updated": 0, "errors": 1, "warnings": 0, "items": []}
        print(json.dumps(output, indent=2))
        sys.exit(1)


if __name__ == "__main__":
    main()
