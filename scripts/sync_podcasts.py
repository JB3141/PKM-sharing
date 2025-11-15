#!/usr/bin/env python3
"""
Sync podcast highlights from Readwise to PKM system.

Fetches podcasts from Readwise v2 API (Snipd integration),
creates one markdown file per podcast with all highlights.

Usage:
    python scripts/sync_podcasts.py [--full]

Options:
    --full  Do a full sync of all podcasts (ignores last sync timestamp)
"""

import os
import sys
import json
import hashlib
import re
from datetime import datetime, timezone
from pathlib import Path
import requests
import subprocess

# Paths
PKM_ROOT = Path(__file__).parent.parent
PODCASTS_DIR = PKM_ROOT / "podcasts"
METADATA_DIR = PKM_ROOT / ".metadata"
TOKEN_FILE = METADATA_DIR / "readwise-token.txt"
URL_MAP_FILE = METADATA_DIR / "podcast-url-to-filename.json"
SYNC_STATE_FILE = METADATA_DIR / "podcast-sync-state.json"
LOG_DIR = METADATA_DIR / "sync-logs"

# API Configuration
READWISE_API_BASE = "https://readwise.io/api/v2"
EXPORT_ENDPOINT = f"{READWISE_API_BASE}/export/"

# Ensure directories exist
PODCASTS_DIR.mkdir(exist_ok=True)
LOG_DIR.mkdir(exist_ok=True)


class SyncLogger:
    """Handle logging to both file and console."""

    def __init__(self):
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        self.log_file = LOG_DIR / f"podcasts-{timestamp}.log"
        self.latest_link = LOG_DIR / "podcasts-latest.log"
        self.errors = []
        self.warnings = []
        self.new_podcasts = 0
        self.updated_podcasts = 0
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
            "new_podcasts": self.new_podcasts,
            "updated_podcasts": self.updated_podcasts,
            "errors": len(self.errors),
            "warnings": len(self.warnings),
            "items": self.synced_items
        }


def load_token():
    """Load Readwise API token."""
    if not TOKEN_FILE.exists():
        raise FileNotFoundError(
            f"No API token found at {TOKEN_FILE}\n"
            "Add your token: echo 'YOUR_TOKEN' > .metadata/readwise-token.txt"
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
    slug = text.lower().strip()
    slug = re.sub(r'[^a-z0-9-]+', '-', slug)
    slug = re.sub(r'-+', '-', slug)
    slug = slug.strip('-')
    return slug[:max_length]


def generate_filename(title, source_url):
    """Generate collision-proof filename: title-slug-hash.md"""
    slug = make_slug(title)
    url_hash = hashlib.sha256(source_url.encode()).hexdigest()[:8]
    return f"{slug}-{url_hash}.md"


def format_timestamp(seconds):
    """Convert seconds to MM:SS or HH:MM:SS format."""
    if not seconds or seconds == 0:
        return "00:00"

    seconds = int(seconds)
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60

    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    else:
        return f"{minutes:02d}:{secs:02d}"


def fetch_podcasts(token, updated_after=None, logger=None):
    """Fetch podcasts from Readwise v2 API."""
    headers = {"Authorization": f"Token {token}"}
    all_podcasts = []
    next_page_cursor = None
    page_count = 0

    while True:
        page_count += 1
        params = {"category": "podcasts"}

        if updated_after:
            params["updatedAfter"] = updated_after

        if next_page_cursor:
            params["pageCursor"] = next_page_cursor

        if logger:
            logger.log(f"Fetching page {page_count}...")

        response = requests.get(EXPORT_ENDPOINT, headers=headers, params=params)

        if response.status_code != 200:
            error_msg = f"API error: {response.status_code} - {response.text}"
            if logger:
                logger.log(error_msg, "ERROR")
            raise Exception(error_msg)

        data = response.json()
        podcasts = data.get("results", [])
        all_podcasts.extend(podcasts)

        if logger:
            logger.log(f"Retrieved {len(podcasts)} podcasts from page {page_count}")

        next_page_cursor = data.get("nextPageCursor")
        if not next_page_cursor:
            break

    if logger:
        logger.log(f"Total podcasts fetched: {len(all_podcasts)}")

    return all_podcasts


def create_podcast_frontmatter(podcast):
    """Create YAML frontmatter from podcast data."""
    title = podcast.get("title", "Untitled Podcast")
    author = podcast.get("author", "Unknown")
    source_url = podcast.get("source_url", "")
    readwise_url = podcast.get("readwise_url", "")
    cover_image = podcast.get("cover_image_url", "")
    summary = podcast.get("summary", "")
    book_tags = podcast.get("book_tags", [])
    num_highlights = len(podcast.get("highlights", []))

    fm = ["---"]
    fm.append(f'title: "{title.replace('"', '\\"')}"')
    fm.append("type: podcast")
    fm.append(f'author: "{author.replace('"', '\\"')}"')
    fm.append(f"num_highlights: {num_highlights}")

    if source_url:
        fm.append(f"source_url: {source_url}")

    if readwise_url:
        fm.append(f"readwise_url: {readwise_url}")

    if cover_image:
        fm.append(f"cover_image_url: {cover_image}")

    fm.append(f"imported_date: {datetime.now(timezone.utc).isoformat()}")

    if summary:
        fm.append(f'summary: "{summary.replace('"', '\\"')}"')

    if book_tags:
        fm.append("tags:")
        for tag in book_tags:
            tag_name = tag.get("name") if isinstance(tag, dict) else tag
            fm.append(f"  - {tag_name}")

    fm.append("---")
    fm.append("")

    return "\n".join(fm)


def format_highlights(highlights):
    """Format highlights as markdown."""
    if not highlights:
        return "No highlights yet.\n"

    # Sort by location (timestamp)
    sorted_highlights = sorted(
        highlights,
        key=lambda h: h.get("location", 0) or 0
    )

    lines = ["## Highlights\n"]

    for h in sorted_highlights:
        text = h.get("text", "").strip()
        note = h.get("note", "").strip()
        location = h.get("location", 0)
        url = h.get("url", "")
        timestamp = format_timestamp(location)
        highlighted_at = h.get("highlighted_at", "")
        tags = h.get("tags", [])

        # Highlight header with timestamp
        lines.append(f"### [{timestamp}]({url})")
        lines.append("")

        # Highlight text
        lines.append(f"> {text}")
        lines.append("")

        # Note if present
        if note:
            lines.append(f"**Note:** {note}")
            lines.append("")

        # Tags if present
        if tags:
            tag_names = [t.get("name") if isinstance(t, dict) else t for t in tags]
            lines.append(f"**Tags:** {', '.join(tag_names)}")
            lines.append("")

        # Metadata
        if highlighted_at:
            lines.append(f"*Highlighted: {highlighted_at}*")
            lines.append("")

        lines.append("---")
        lines.append("")

    return "\n".join(lines)


def sync_podcast(podcast, url_map, logger):
    """Sync a single podcast with all its highlights and return item details if successful."""
    # Only sync podcasts from Snipd (not supplemental books or other sources)
    source = podcast.get("source", "")
    if source != "snipd":
        title = podcast.get("title", "Untitled")
        logger.log(f"Skipping non-Snipd source '{source}': {title}", "INFO")
        return None

    readwise_url = podcast.get("readwise_url", "")
    source_url = podcast.get("source_url", "")

    # Use readwise_url as primary key, fallback to source_url
    dedup_key = readwise_url or source_url

    if not dedup_key:
        logger.log("Skipping podcast with no URL", "WARNING")
        return None

    title = podcast.get("title", "Untitled Podcast")
    highlights = podcast.get("highlights", [])

    # Check if already synced
    if dedup_key in url_map:
        existing_file = PODCASTS_DIR / url_map[dedup_key]
        if existing_file.exists():
            logger.log(f"Already synced: {title}", "INFO")
            return None

    # Generate filename
    filename = generate_filename(title, dedup_key)
    filepath = PODCASTS_DIR / filename

    # Create content
    frontmatter = create_podcast_frontmatter(podcast)
    highlights_content = format_highlights(highlights)
    full_content = f"{frontmatter}\n{highlights_content}"

    # Write file
    try:
        filepath.write_text(full_content)
        url_map[dedup_key] = filename
        logger.log(f"✓ Synced: {title} ({len(highlights)} highlights)", "INFO")
        logger.new_podcasts += 1

        # Format highlights for summary
        formatted_highlights = []
        sorted_highlights = sorted(highlights, key=lambda h: h.get("location", 0) or 0)
        for h in sorted_highlights:
            text = h.get("text", "").strip()
            location = h.get("location", 0)
            timestamp = format_timestamp(location)
            formatted_highlights.append(f"[{timestamp}] {text}")

        # Return item details for summary
        return {
            "title": title,
            "show": podcast.get("author", "Unknown Show"),
            "url": source_url or readwise_url,
            "num_highlights": len(highlights),
            "highlights": formatted_highlights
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
    logger.log("=== Readwise Podcast Sync Started ===")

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
        logger.log(f"Previously synced: {sync_state['total_synced']} podcasts")

        # Determine sync start point
        updated_after = None
        if not full_sync and sync_state["last_sync"]:
            updated_after = sync_state["last_sync"]
            logger.log(f"Syncing podcasts updated after: {updated_after}")
        else:
            logger.log("Syncing all podcasts")

        # Fetch podcasts
        logger.log("Fetching podcasts from Readwise...")
        podcasts = fetch_podcasts(token, updated_after=updated_after, logger=logger)

        if not podcasts:
            logger.log("No new podcasts to sync")
            summary = logger.finalize()
            send_notification("Podcast Sync", "No new podcasts", success=True)
            # Output JSON summary to stdout
            output = {
                "source": "Snipd Podcasts",
                "new": 0,
                "updated": 0,
                "errors": 0,
                "warnings": 0,
                "items": []
            }
            print(json.dumps(output, indent=2))
            return

        # Sync each podcast
        logger.log(f"Processing {len(podcasts)} podcasts...")
        for podcast in podcasts:
            item_details = sync_podcast(podcast, url_map, logger)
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
        logger.log(f"New podcasts: {summary['new_podcasts']}")
        logger.log(f"Warnings: {summary['warnings']}")
        logger.log(f"Errors: {summary['errors']}")

        # Send notification
        if summary['errors'] > 0:
            send_notification(
                "Podcast Sync Failed",
                f"{summary['errors']} errors occurred. Check logs.",
                success=False
            )
        else:
            send_notification(
                "Podcast Sync Complete",
                f"✓ Synced {summary['new_podcasts']} new podcasts",
                success=True
            )

        # Output JSON summary to stdout for cmd_sync to parse
        output = {
            "source": "Snipd Podcasts",
            "new": summary['new_podcasts'],
            "updated": summary.get('updated_podcasts', 0),
            "errors": summary['errors'],
            "warnings": summary['warnings'],
            "items": summary['items']
        }
        print(json.dumps(output, indent=2))

    except Exception as e:
        logger.log(f"Fatal error: {e}", "ERROR")
        logger.finalize()
        send_notification("Podcast Sync Failed", str(e), success=False)
        # Output error JSON
        output = {
            "source": "Snipd Podcasts",
            "new": 0,
            "updated": 0,
            "errors": 1,
            "warnings": 0,
            "items": []
        }
        print(json.dumps(output, indent=2))
        sys.exit(1)


if __name__ == "__main__":
    main()
