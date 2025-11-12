#!/usr/bin/env python3
"""
Kindle Clippings Importer
Parses My Clippings.txt and creates/updates markdown files for each book
"""

import re
import os
from datetime import datetime
from pathlib import Path
from collections import defaultdict
import json

# Constants
SEPARATOR = "=========="
BOOKS_DIR = Path(__file__).parent.parent / "books"
IMPORTS_DIR = Path(__file__).parent.parent / "imports" / "kindle"


def parse_clippings(file_path):
    """Parse the My Clippings.txt file into structured data"""
    with open(file_path, 'r', encoding='utf-8-sig') as f:  # utf-8-sig handles BOM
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

    for entry in entries:
        entry = entry.strip()
        if not entry:
            continue

        lines = entry.split('\n')
        if len(lines) < 2:
            continue

        # Parse title line: "Title (Author)"
        title_line = lines[0].strip()

        # Extract title and author - format: "Title (Author)"
        # Sometimes author is repeated, e.g., "Title - Author (Author)"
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

    return books


def create_markdown(book_data):
    """Create markdown content for a book"""
    title = book_data['title']
    author = book_data['author']
    highlights = book_data['highlights']
    notes = book_data['notes']

    # YAML frontmatter
    md = f"""---
title: "{title}"
author: "{author}"
source: kindle
date_imported: {datetime.now().strftime('%Y-%m-%d')}
total_highlights: {len(highlights)}
total_notes: {len(notes)}
---

# {title}
**Author:** {author}

"""

    # Add highlights
    if highlights:
        md += "## Kindle Highlights\n\n"

        # Sort by location if available
        highlights_sorted = sorted(
            highlights,
            key=lambda x: int(x['location'].split('-')[0]) if x['location'] and x['location'].split('-')[0].isdigit() else 0
        )

        for h in highlights_sorted:
            location_str = f"Location {h['location']}" if h['location'] else "Unknown location"
            page_str = f" | Page {h['page']}" if h['page'] else ""
            date_str = f" | {h['date_added']}" if h['date_added'] else ""

            md += f"**{location_str}{page_str}**{date_str}\n"
            md += f"> {h['content']}\n\n"

    # Add notes
    if notes:
        md += "## My Notes\n\n"
        for n in notes:
            location_str = f"Location {n['location']}" if n['location'] else "Unknown location"
            page_str = f" | Page {n['page']}" if n['page'] else ""
            date_str = f" | {n['date_added']}" if n['date_added'] else ""

            md += f"**{location_str}{page_str}**{date_str}\n"
            md += f"{n['content']}\n\n"

    # Add voice notes section (empty for now)
    md += "---\n\n## Voice Notes\n\n"
    md += "*Voice notes will appear here when you record them via Telegram bot or voice input*\n\n"

    return md


def sanitize_filename(name):
    """Convert book title to safe filename"""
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


def merge_with_existing(existing_path, new_content, highlights):
    """Merge new highlights with existing file, avoiding duplicates"""
    if not os.path.exists(existing_path):
        return new_content

    with open(existing_path, 'r', encoding='utf-8') as f:
        existing = f.read()

    # Extract existing highlight locations to detect duplicates
    existing_locations = set()
    for match in re.finditer(r'\*\*Location ([\d-]+)', existing):
        existing_locations.add(match.group(1))

    # Check if new highlights already exist
    new_highlights = [h for h in highlights if h['location'] not in existing_locations]

    if not new_highlights:
        print("  No new highlights to add (all already exist)")
        return existing

    print(f"  Adding {len(new_highlights)} new highlights")

    # Find where to insert new highlights (before Voice Notes section)
    voice_notes_marker = "## Voice Notes"
    if voice_notes_marker in existing:
        parts = existing.split(voice_notes_marker)

        # Add new highlights before voice notes
        new_highlights_md = ""
        for h in new_highlights:
            location_str = f"Location {h['location']}" if h['location'] else "Unknown location"
            page_str = f" | Page {h['page']}" if h['page'] else ""
            date_str = f" | {h['date_added']}" if h['date_added'] else ""

            new_highlights_md += f"**{location_str}{page_str}**{date_str}\n"
            new_highlights_md += f"> {h['content']}\n\n"

        result = parts[0] + new_highlights_md + "\n---\n\n" + voice_notes_marker + parts[1]

        # Update frontmatter count
        total_highlights = len(existing_locations) + len(new_highlights)
        result = re.sub(
            r'total_highlights: \d+',
            f'total_highlights: {total_highlights}',
            result
        )

        return result
    else:
        # No voice notes section, just append
        return existing + "\n\n" + new_content


def main():
    """Main import process"""
    print("🔍 Looking for Kindle clippings files...")

    # Find clippings file
    clippings_file = IMPORTS_DIR / "My Clippings.txt"

    if not clippings_file.exists():
        print(f"❌ No clippings file found at {clippings_file}")
        print(f"   Please place your 'My Clippings.txt' file in {IMPORTS_DIR}/")
        return

    print(f"✅ Found clippings file: {clippings_file}")
    print("📖 Parsing clippings...")

    books = parse_clippings(clippings_file)

    print(f"📚 Found {len(books)} books with highlights")
    print()

    # Create books directory if needed
    BOOKS_DIR.mkdir(exist_ok=True)

    # Create markdown files
    for book_key, book_data in books.items():
        title = book_data['title']
        author = book_data['author']

        print(f"Processing: {title}")
        print(f"  Author: {author}")
        print(f"  Highlights: {len(book_data['highlights'])}")
        print(f"  Notes: {len(book_data['notes'])}")

        # Generate filename
        filename = sanitize_filename(title) + ".md"
        file_path = BOOKS_DIR / filename

        # Create markdown
        md_content = create_markdown(book_data)

        # Merge with existing or create new
        if file_path.exists():
            print(f"  Updating existing file: {filename}")
            md_content = merge_with_existing(file_path, md_content, book_data['highlights'])
        else:
            print(f"  Creating new file: {filename}")

        # Write file
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(md_content)

        print(f"  ✅ Saved to: {file_path}")
        print()

    print("✨ Import complete!")
    print(f"📁 Check your books in: {BOOKS_DIR}/")


if __name__ == "__main__":
    main()
