#!/usr/bin/env python3
"""
Sync articles from Readwise Reader to PKM system.

Fetches articles with full HTML content, converts to markdown,
generates collision-proof filenames, and tracks sync state.

Usage:
    python scripts/sync_readwise.py [--full]

Options:
    --full  Do a full sync of all articles (ignores last sync timestamp)
"""

import os
import sys
import json
import hashlib
import re
from datetime import datetime, timezone
from pathlib import Path
import requests
from html2text import HTML2Text
import time
import subprocess

# Paths
PKM_ROOT = Path(__file__).parent.parent
ARTICLES_DIR = PKM_ROOT / "articles"
METADATA_DIR = PKM_ROOT / ".metadata"
TOKEN_FILE = METADATA_DIR / "readwise-token.txt"
URL_MAP_FILE = METADATA_DIR / "url-to-filename.json"
SYNC_STATE_FILE = METADATA_DIR / "sync-state.json"
LOG_DIR = METADATA_DIR / "sync-logs"

# API Configuration
READWISE_API_BASE = "https://readwise.io/api/v3"
READER_ENDPOINT = f"{READWISE_API_BASE}/list/"

# Ensure directories exist
ARTICLES_DIR.mkdir(exist_ok=True)
LOG_DIR.mkdir(exist_ok=True)


class SyncLogger:
    """Handle logging to both file and console."""

    def __init__(self):
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        self.log_file = LOG_DIR / f"readwise-{timestamp}.log"
        self.latest_link = LOG_DIR / "readwise-latest.log"
        self.errors = []
        self.warnings = []
        self.new_articles = 0
        self.updated_articles = 0

    def log(self, message, level="INFO"):
        """Log message to file and console."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_line = f"[{timestamp}] {level}: {message}"

        # Write to file
        with open(self.log_file, "a") as f:
            f.write(log_line + "\n")

        # Print to console
        print(log_line)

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
            "new_articles": self.new_articles,
            "updated_articles": self.updated_articles,
            "errors": len(self.errors),
            "warnings": len(self.warnings)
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


def generate_filename(title, source_url):
    """Generate collision-proof filename: title-slug-hash.md"""
    slug = make_slug(title)
    # Use first 8 chars of SHA256 hash of URL
    url_hash = hashlib.sha256(source_url.encode()).hexdigest()[:8]
    return f"{slug}-{url_hash}.md"


def html_to_markdown(html_content):
    """Convert HTML to clean markdown."""
    h = HTML2Text()
    h.ignore_links = False
    h.ignore_images = True  # Strip images for clean text
    h.ignore_emphasis = False
    h.body_width = 80  # Wrap lines at 80 characters for readability
    h.single_line_break = True

    markdown = h.handle(html_content).strip()

    # Remove redundant bold formatting from headings (# **text** → # text)
    markdown = re.sub(r'^(#{1,6})\s+\*\*(.*?)\*\*\s*$', r'\1 \2', markdown, flags=re.MULTILINE)

    # Remove any standalone image links that might have slipped through
    markdown = re.sub(r'!\[.*?\]\(.*?\)', '', markdown)

    # Remove empty link brackets from ignored images []()
    markdown = re.sub(r'\[\]\([^\)]*\)', '', markdown)

    # Clean up multiple blank lines that might result from removed images
    markdown = re.sub(r'\n{3,}', '\n\n', markdown)

    return markdown.strip()


def fetch_articles(token, updated_after=None, logger=None):
    """Fetch articles from Readwise Reader API."""
    headers = {"Authorization": f"Token {token}"}
    all_documents = []
    next_page_cursor = None
    page_count = 0

    while True:
        page_count += 1
        params = {
            "location": "archive",    # Get archived (read) articles
            "category": "article",    # Only articles, not tweets/PDFs/etc
            "withHtmlContent": "true" # Include full HTML content
        }

        if updated_after:
            params["updatedAfter"] = updated_after

        if next_page_cursor:
            params["pageCursor"] = next_page_cursor

        if logger:
            logger.log(f"Fetching page {page_count}...")

        response = requests.get(READER_ENDPOINT, headers=headers, params=params)

        if response.status_code != 200:
            error_msg = f"API error: {response.status_code} - {response.text}"
            if logger:
                logger.log(error_msg, "ERROR")
            raise Exception(error_msg)

        data = response.json()
        documents = data.get("results", [])
        all_documents.extend(documents)

        if logger:
            logger.log(f"Retrieved {len(documents)} articles from page {page_count}")

        next_page_cursor = data.get("nextPageCursor")
        if not next_page_cursor:
            break

        # Rate limiting - be nice to the API
        time.sleep(0.5)

    if logger:
        logger.log(f"Total articles fetched: {len(all_documents)}")

    return all_documents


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


def create_article_frontmatter(doc):
    """Create YAML frontmatter from Readwise document."""
    # Extract metadata
    title = doc.get("title", "Untitled")
    author = doc.get("author")
    source_url = doc.get("source_url", "")  # Original article URL
    readwise_url = doc.get("url", "")  # Readwise Reader URL
    published_date = doc.get("published_date")
    saved_date = doc.get("saved_at")  # When added to Reader
    read_date = doc.get("last_moved_at")  # When moved to archive (marked read)
    tags = doc.get("tags", [])
    summary = doc.get("summary", "")
    notes = doc.get("notes", "")

    # Build frontmatter
    fm = ["---"]
    fm.append(f'title: "{title.replace('"', '\\"')}"')
    fm.append("type: article")

    if author:
        fm.append(f'author: "{author.replace('"', '\\"')}"')

    if source_url:
        fm.append(f"source_url: {source_url}")

    if readwise_url:
        fm.append(f"readwise_url: {readwise_url}")

    if published_date:
        fm.append(f"published_date: {published_date}")

    if saved_date:
        fm.append(f"saved_date: {saved_date}")

    if read_date:
        fm.append(f"read_date: {read_date}")

    fm.append(f"imported_date: {datetime.now(timezone.utc).isoformat()}")

    if summary:
        # Use YAML folded scalar style (>) for readable wrapping
        fm.append("summary: >")
        fm.append(wrap_text(summary))

    if tags:
        fm.append("tags:")
        for tag in tags:
            fm.append(f"  - {tag}")

    if notes:
        # Use YAML folded scalar style (>) for readable wrapping
        fm.append("notes: >")
        fm.append(wrap_text(notes))

    fm.append("---")
    fm.append("")  # Blank line after frontmatter

    return "\n".join(fm)


def sync_article(doc, url_map, logger):
    """Sync a single article."""
    # Use Readwise URL as deduplication key (stable and unique)
    readwise_url = doc.get("url", "")
    if not readwise_url:
        logger.log("Skipping document with no URL", "WARNING")
        return False

    title = doc.get("title", "Untitled")

    # Check if already synced (using Readwise URL as key)
    if readwise_url in url_map:
        existing_file = ARTICLES_DIR / url_map[readwise_url]
        if existing_file.exists():
            logger.log(f"Already synced: {title}", "INFO")
            return False

    # Get HTML content (field name is 'html_content' when using withHtmlContent=true)
    html_content = doc.get("html_content") or doc.get("content")
    if not html_content:
        logger.log(f"No content for: {title}", "WARNING")
        logger.warnings.append(f"No content: {title}")
        return False

    # Convert to markdown
    try:
        markdown_content = html_to_markdown(html_content)
    except Exception as e:
        logger.log(f"Failed to convert HTML for '{title}': {e}", "ERROR")
        return False

    # Generate filename (using Readwise URL for hash stability)
    filename = generate_filename(title, readwise_url)
    filepath = ARTICLES_DIR / filename

    # Create full content
    frontmatter = create_article_frontmatter(doc)
    full_content = f"{frontmatter}\n{markdown_content}\n"

    # Write file
    try:
        filepath.write_text(full_content)
        url_map[readwise_url] = filename
        logger.log(f"✓ Synced: {title}", "INFO")
        logger.new_articles += 1
        return True
    except Exception as e:
        logger.log(f"Failed to write '{filename}': {e}", "ERROR")
        return False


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
    logger.log("=== Readwise Reader Sync Started ===")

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
        logger.log(f"Previously synced: {sync_state['total_synced']} articles")

        # Determine sync start point
        updated_after = None
        if not full_sync and sync_state["last_sync"]:
            updated_after = sync_state["last_sync"]
            logger.log(f"Syncing articles updated after: {updated_after}")
        else:
            logger.log("Syncing all articles")

        # Fetch articles
        logger.log("Fetching articles from Readwise Reader...")
        documents = fetch_articles(token, updated_after=updated_after, logger=logger)

        if not documents:
            logger.log("No new articles to sync")
            summary = logger.finalize()
            send_notification("Readwise Sync", "No new articles", success=True)
            return

        # Sync each article
        logger.log(f"Processing {len(documents)} articles...")
        for doc in documents:
            sync_article(doc, url_map, logger)

        # Save state
        save_url_map(url_map)
        sync_state["last_sync"] = datetime.now(timezone.utc).isoformat()
        sync_state["total_synced"] = len(url_map)
        save_sync_state(sync_state)

        # Finalize
        summary = logger.finalize()
        logger.log("=== Sync Complete ===")
        logger.log(f"New articles: {summary['new_articles']}")
        logger.log(f"Warnings: {summary['warnings']}")
        logger.log(f"Errors: {summary['errors']}")

        # Send notification
        if summary['errors'] > 0:
            send_notification(
                "Readwise Sync Failed",
                f"{summary['errors']} errors occurred. Check logs.",
                success=False
            )
        else:
            send_notification(
                "Readwise Sync Complete",
                f"✓ Synced {summary['new_articles']} new articles",
                success=True
            )

    except Exception as e:
        logger.log(f"Fatal error: {e}", "ERROR")
        logger.finalize()
        send_notification("Readwise Sync Failed", str(e), success=False)
        sys.exit(1)


if __name__ == "__main__":
    main()
