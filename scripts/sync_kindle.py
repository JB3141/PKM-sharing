#!/usr/bin/env python3
"""
Sync new Kindle highlights from My Clippings.txt to PKM system.

Compares current clippings file against previous version,
parses only NEW highlights, and updates book markdown files.

Usage:
    python scripts/sync_kindle.py [--full]

Options:
    --full  Process all highlights (ignores previous sync state)
"""

import os
import sys
import json
import re
from datetime import datetime
from pathlib import Path
from collections import defaultdict
import hashlib

# Paths
PKM_ROOT = Path(__file__).parent.parent
BOOKS_DIR = PKM_ROOT / "books"
ARTICLES_DIR = PKM_ROOT / "articles"
IMPORTS_DIR = PKM_ROOT / "imports" / "kindle"
METADATA_DIR = PKM_ROOT / ".metadata"
SYNC_STATE_FILE = METADATA_DIR / "kindle-sync-state.json"
LOG_DIR = METADATA_DIR / "sync-logs"

# Constants
SEPARATOR = "=========="

# Ensure directories exist
BOOKS_DIR.mkdir(exist_ok=True)
ARTICLES_DIR.mkdir(exist_ok=True)
LOG_DIR.mkdir(exist_ok=True)
METADATA_DIR.mkdir(exist_ok=True)


class SyncLogger:
    """Handle logging to both file and console."""

    def __init__(self):
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        self.log_file = LOG_DIR / f"kindle-{timestamp}.log"
        self.latest_link = LOG_DIR / "kindle-latest.log"
        self.errors = []
        self.warnings = []
        self.new_highlights = 0
        self.updated_books = 0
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
            "new_highlights": self.new_highlights,
            "updated_books": self.updated_books,
            "errors": len(self.errors),
            "warnings": len(self.warnings),
            "items": self.synced_items
        }


def find_latest_clippings():
    """Find the most recently modified My Clippings file."""
    if not IMPORTS_DIR.exists():
        return None

    clippings_files = list(IMPORTS_DIR.glob("My Clippings*.txt"))
    if not clippings_files:
        return None

    # Return most recently modified
    return max(clippings_files, key=lambda p: p.stat().st_mtime)


def get_file_hash(file_path):
    """Get MD5 hash of file for change detection."""
    hasher = hashlib.md5()
    with open(file_path, 'rb') as f:
        hasher.update(f.read())
    return hasher.hexdigest()


def load_sync_state():
    """Load previous sync state."""
    if not SYNC_STATE_FILE.exists():
        return {
            "last_file": None,
            "last_hash": None,
            "last_sync": None,
            "processed_entries": []
        }

    with open(SYNC_STATE_FILE, 'r') as f:
        return json.load(f)


def save_sync_state(state):
    """Save sync state."""
    with open(SYNC_STATE_FILE, 'w') as f:
        json.dump(state, f, indent=2)


def get_entry_hash(entry_text):
    """Generate unique hash for a clipping entry."""
    return hashlib.md5(entry_text.strip().encode('utf-8')).hexdigest()


def parse_clippings(file_path, skip_hashes=None):
    """Parse the My Clippings.txt file, skipping already-processed entries."""
    skip_hashes = skip_hashes or set()

    with open(file_path, 'r', encoding='utf-8-sig') as f:
        content = f.read()

    # Split by separator
    entries = content.split(SEPARATOR)

    books = defaultdict(lambda: {
        'title': '',
        'author': '',
        'highlights': [],
        'notes': [],
        'bookmarks': []
    })

    processed_hashes = []

    for entry in entries:
        entry = entry.strip()
        if not entry:
            continue

        # Check if we've already processed this entry
        entry_hash = get_entry_hash(entry)
        if entry_hash in skip_hashes:
            continue

        processed_hashes.append(entry_hash)

        lines = entry.split('\n')
        if len(lines) < 2:
            continue

        # Parse title line: "Title (Author)"
        title_line = lines[0].strip()

        # Extract title and author - format: "Title (Author)"
        match = re.match(r'^(.+?)\s*\(([^)]+)\)\s*$', title_line)
        if not match:
            continue

        raw_title_author = match.group(1)
        author = match.group(2).strip().lstrip('\ufeff\u200b\u200c\u200d')

        # Remove " - Author" prefix from title if present
        if ' - ' in raw_title_author:
            title = raw_title_author.split(' - ')[0].strip().lstrip('\ufeff\u200b\u200c\u200d')
        else:
            title = raw_title_author.strip().lstrip('\ufeff\u200b\u200c\u200d')

        # Parse metadata line
        meta_line = lines[1].strip() if len(lines) > 1 else ""

        # Determine type (Highlight, Note, or Bookmark)
        clip_type = None
        if "Your Highlight" in meta_line:
            clip_type = "highlight"
        elif "Your Note" in meta_line:
            clip_type = "note"
        elif "Your Bookmark" in meta_line:
            clip_type = "bookmark"
        else:
            continue

        # Extract page, location, and date
        page = None
        location = None
        date_added = None

        page_match = re.search(r'page (\d+)', meta_line)
        if page_match:
            page = page_match.group(1)

        location_match = re.search(r'[Ll]ocation ([\d-]+)', meta_line)
        if location_match:
            location = location_match.group(1)

        date_match = re.search(r'Added on (.+)$', meta_line)
        if date_match:
            date_added = date_match.group(1).strip()

        # Extract content (skip empty line, get actual content)
        content_text = ""
        if len(lines) > 3:
            content_text = '\n'.join(lines[3:]).strip()

        # Create clip object
        clip = {
            'type': clip_type,
            'content': content_text,
            'page': page,
            'location': location,
            'date_added': date_added,
            'meta_line': meta_line
        }

        # Add to appropriate list
        book_key = f"{title}|||{author}"
        books[book_key]['title'] = title
        books[book_key]['author'] = author

        if clip_type == "highlight":
            books[book_key]['highlights'].append(clip)
        elif clip_type == "note":
            books[book_key]['notes'].append(clip)
        elif clip_type == "bookmark":
            books[book_key]['bookmarks'].append(clip)

    return books, processed_hashes


def load_article_title_map():
    """Load mapping of article titles to filenames for cross-referencing."""
    article_map = {}

    if not ARTICLES_DIR.exists():
        return article_map

    for article_file in ARTICLES_DIR.glob("*.md"):
        try:
            with open(article_file, 'r', encoding='utf-8') as f:
                content = f.read()
                # Extract title from frontmatter
                match = re.search(r'^title: ["\']?(.+?)["\']?\s*$', content, re.MULTILINE)
                if match:
                    title = match.group(1).strip()
                    # Normalize for comparison (lowercase, strip punctuation)
                    normalized_title = re.sub(r'[^\w\s]', '', title.lower()).strip()
                    article_map[normalized_title] = article_file
        except Exception:
            continue

    return article_map


def normalize_title_for_matching(title):
    """Normalize a title for fuzzy matching."""
    # Remove punctuation, lowercase, strip whitespace
    return re.sub(r'[^\w\s]', '', title.lower()).strip()


def sanitize_filename(name):
    """Convert book title to safe filename."""
    # Strip BOM and other invisible Unicode characters
    name = name.lstrip('\ufeff\u200b\u200c\u200d')
    # Remove or replace unsafe characters
    name = re.sub(r'[<>:"/\\|?*]', '', name)
    # Replace spaces and multiple underscores
    name = re.sub(r'[\s_]+', '-', name)
    # Remove leading/trailing dashes
    name = name.strip('-')
    # Limit length
    if len(name) > 100:
        name = name[:100]
    return name.lower()


def update_article_file(article_file, highlights, title, logger):
    """Add Kindle highlights to an existing article file."""
    if not highlights:
        return None

    with open(article_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # Check if Kindle Highlights section already exists
    new_highlights = highlights
    if "## Kindle Highlights" in content:
        # Find existing locations to avoid duplicates
        existing_locations = set()
        for match in re.finditer(r'\*\*Location ([\d-]+)', content):
            existing_locations.add(match.group(1))

        # Filter out existing highlights
        new_highlights = [h for h in highlights if h['location'] not in existing_locations]

        if not new_highlights:
            logger.log(f"  No new highlights for article '{title}' (all already exist)")
            return None

        # Add new highlights to Kindle Highlights section
        # Insert before the article content (after frontmatter)
        frontmatter_end = content.find('---', 3)  # Find second ---
        if frontmatter_end == -1:
            logger.log(f"  Could not find frontmatter end in '{title}'", "WARNING")
            return None

        # Find Kindle Highlights section
        kindle_section_match = re.search(r'(## Kindle Highlights.*?)(?=\n##|\Z)', content, re.DOTALL)
        if kindle_section_match:
            kindle_section = kindle_section_match.group(1)

            # Build new highlights markdown
            new_highlights_md = ""
            for h in new_highlights:
                location_str = f"Location {h['location']}" if h['location'] else "Unknown location"
                page_str = f" | Page {h['page']}" if h['page'] else ""
                date_str = f" | {h['date_added']}" if h['date_added'] else ""

                new_highlights_md += f"**{location_str}{page_str}**{date_str}\n"
                new_highlights_md += f"> {h['content']}\n\n"

            # Replace the Kindle Highlights section with updated content
            updated_section = kindle_section + new_highlights_md
            content = content.replace(kindle_section, updated_section)

        logger.log(f"  Added {len(new_highlights)} new Kindle highlights to article '{title}'")
    else:
        # No Kindle Highlights section yet, add it after frontmatter
        frontmatter_end = content.find('---', 3)
        if frontmatter_end == -1:
            logger.log(f"  Could not find frontmatter end in '{title}'", "WARNING")
            return None

        # Build highlights markdown
        highlights_md = "\n\n## Kindle Highlights\n\n"
        for h in new_highlights:
            location_str = f"Location {h['location']}" if h['location'] else "Unknown location"
            page_str = f" | Page {h['page']}" if h['page'] else ""
            date_str = f" | {h['date_added']}" if h['date_added'] else ""

            highlights_md += f"**{location_str}{page_str}**{date_str}\n"
            highlights_md += f"> {h['content']}\n\n"

        # Insert after frontmatter
        content = content[:frontmatter_end + 3] + highlights_md + content[frontmatter_end + 3:]
        logger.log(f"  Added {len(new_highlights)} Kindle highlights to article '{title}'")

    # Write updated content
    with open(article_file, 'w', encoding='utf-8') as f:
        f.write(content)

    # Format highlights for JSON output
    formatted_highlights = [
        {
            'content': h['content'],
            'location': h['location'],
            'page': h['page'],
            'date_added': h['date_added']
        }
        for h in new_highlights
    ]

    return {
        'title': title,
        'highlights': len(new_highlights),
        'highlights_detail': formatted_highlights,
        'file': str(article_file),
        'type': 'article'
    }


def update_book_file(book_data, article_map, logger):
    """Update or create markdown file for a book with new highlights.
    If the title matches an article, update the article instead."""
    title = book_data['title']
    author = book_data['author']
    highlights = book_data['highlights']
    notes = book_data['notes']

    if not highlights and not notes:
        return None

    # Check if this is actually an article from Readwise
    normalized_title = normalize_title_for_matching(title)
    if normalized_title in article_map:
        logger.log(f"  Detected article (not book): '{title}'")
        return update_article_file(article_map[normalized_title], highlights, title, logger)

    # Generate filename
    filename = sanitize_filename(title) + ".md"
    file_path = BOOKS_DIR / filename

    # Check if file exists
    if file_path.exists():
        # Merge with existing
        with open(file_path, 'r', encoding='utf-8') as f:
            existing = f.read()

        # Extract existing highlight locations to detect duplicates
        existing_locations = set()
        for match in re.finditer(r'\*\*Location ([\d-]+)', existing):
            existing_locations.add(match.group(1))

        # Filter out existing highlights
        new_highlights = [h for h in highlights if h['location'] not in existing_locations]

        if not new_highlights:
            logger.log(f"  No new highlights for '{title}' (all already exist)")
            return None

        logger.log(f"  Adding {len(new_highlights)} new highlights to '{title}'")

        # Keep track that this is an update for later
        is_update = True
        highlights_to_save = new_highlights

        # Add new highlights before Voice Notes section
        voice_notes_marker = "## Voice Notes"
        if voice_notes_marker in existing:
            parts = existing.split(voice_notes_marker)

            # Build new highlights markdown
            new_highlights_md = ""
            for h in new_highlights:
                location_str = f"Location {h['location']}" if h['location'] else "Unknown location"
                page_str = f" | Page {h['page']}" if h['page'] else ""
                date_str = f" | {h['date_added']}" if h['date_added'] else ""

                new_highlights_md += f"**{location_str}{page_str}**{date_str}\n"
                new_highlights_md += f"> {h['content']}\n\n"

            content = parts[0] + new_highlights_md + "\n---\n\n" + voice_notes_marker + parts[1]

            # Update frontmatter count
            total_highlights = len(existing_locations) + len(new_highlights)
            content = re.sub(
                r'total_highlights: \d+',
                f'total_highlights: {total_highlights}',
                content
            )
        else:
            # No voice notes section, append to end
            new_highlights_md = "## Kindle Highlights\n\n"
            for h in new_highlights:
                location_str = f"Location {h['location']}" if h['location'] else "Unknown location"
                page_str = f" | Page {h['page']}" if h['page'] else ""
                date_str = f" | {h['date_added']}" if h['date_added'] else ""

                new_highlights_md += f"**{location_str}{page_str}**{date_str}\n"
                new_highlights_md += f"> {h['content']}\n\n"

            content = existing + "\n\n" + new_highlights_md

    else:
        # Create new file
        is_update = False
        highlights_to_save = highlights
        new_highlights = highlights

        logger.log(f"  Creating new book file: '{title}'")
        logger.log(f"    Author: {author}")
        logger.log(f"    Highlights: {len(highlights)}")

        content = f"""---
title: "{title}"
author: "{author}"
source: kindle
date_imported: {datetime.now().strftime('%Y-%m-%d')}
total_highlights: {len(highlights)}
total_notes: {len(notes)}
---

# {title}
**Author:** {author}

## Kindle Highlights

"""

        # Sort by location if available
        highlights_sorted = sorted(
            highlights,
            key=lambda x: int(x['location'].split('-')[0]) if x['location'] and x['location'].split('-')[0].isdigit() else 0
        )

        for h in highlights_sorted:
            location_str = f"Location {h['location']}" if h['location'] else "Unknown location"
            page_str = f" | Page {h['page']}" if h['page'] else ""
            date_str = f" | {h['date_added']}" if h['date_added'] else ""

            content += f"**{location_str}{page_str}**{date_str}\n"
            content += f"> {h['content']}\n\n"

        # Add voice notes section
        content += "---\n\n## Voice Notes\n\n"
        content += "*Voice notes will appear here when you record them via Telegram bot or voice input*\n\n"

    # Write file
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)

    # Format highlights for JSON output (use new_highlights which was set in both paths)
    formatted_highlights = [
        {
            'content': h['content'],
            'location': h['location'],
            'page': h['page'],
            'date_added': h['date_added']
        }
        for h in new_highlights
    ]

    return {
        'title': title,
        'author': author,
        'highlights': len(new_highlights),
        'highlights_detail': formatted_highlights,
        'file': str(file_path),
        'type': 'book'
    }


def main():
    """Main sync process."""
    full_sync = '--full' in sys.argv

    logger = SyncLogger()
    logger.log("Starting Kindle highlights sync")

    # Find latest clippings file
    clippings_file = find_latest_clippings()
    if not clippings_file:
        logger.log("No My Clippings.txt file found", "ERROR")
        logger.log(f"Please place your Kindle clippings file in {IMPORTS_DIR}/", "ERROR")
        output = {
            "source": "Kindle",
            "new": 0,
            "updated": 0,
            "errors": 1,
            "warnings": 0,
            "items": []
        }
        print(json.dumps(output, indent=2))
        return 1

    logger.log(f"Found clippings file: {clippings_file.name}")

    # Load sync state
    state = load_sync_state()
    current_hash = get_file_hash(clippings_file)

    # Check if file has changed
    if not full_sync and state.get('last_hash') == current_hash:
        logger.log("No changes detected in clippings file")
        output = {
            "source": "Kindle",
            "new": 0,
            "updated": 0,
            "errors": 0,
            "warnings": 0,
            "items": []
        }
        print(json.dumps(output, indent=2))
        return 0

    # Parse clippings, skipping already-processed entries
    skip_hashes = set(state.get('processed_entries', [])) if not full_sync else set()

    logger.log(f"Parsing clippings (full_sync={full_sync})...")
    books, new_entry_hashes = parse_clippings(clippings_file, skip_hashes)

    if not books:
        logger.log("No new highlights found")
        output = {
            "source": "Kindle",
            "new": 0,
            "updated": 0,
            "errors": 0,
            "warnings": 0,
            "items": []
        }
        print(json.dumps(output, indent=2))
        return 0

    logger.log(f"Found new highlights in {len(books)} books/articles")

    # Load article titles for cross-referencing
    logger.log("Loading article titles for cross-referencing...")
    article_map = load_article_title_map()
    logger.log(f"Found {len(article_map)} articles in database")

    # Update book files (or article files if they match)
    for book_key, book_data in books.items():
        result = update_book_file(book_data, article_map, logger)
        if result:
            logger.new_highlights += result['highlights']
            logger.updated_books += 1

            # Determine type (book or article)
            item_type = result.get('type', 'book')
            logger.synced_items.append({
                'type': f'kindle_{item_type}',
                'title': result['title'],
                'author': result.get('author', 'Unknown'),
                'new_highlights': result['highlights'],
                'highlights': result.get('highlights_detail', []),
                'synced_at': datetime.now().isoformat()
            })

    # Update sync state
    state['last_file'] = str(clippings_file)
    state['last_hash'] = current_hash
    state['last_sync'] = datetime.now().isoformat()
    state['processed_entries'] = list(set(state.get('processed_entries', []) + new_entry_hashes))
    save_sync_state(state)

    logger.log(f"✅ Sync complete: {logger.new_highlights} new highlights in {logger.updated_books} books/articles")

    # Output JSON summary (matching format from other sync scripts)
    summary = logger.finalize()
    output = {
        "source": "Kindle",
        "new": summary['new_highlights'],
        "updated": summary['updated_books'],
        "errors": summary['errors'],
        "warnings": summary['warnings'],
        "items": summary['items']
    }
    print(json.dumps(output, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
