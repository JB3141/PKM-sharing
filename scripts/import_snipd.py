#!/usr/bin/env python3
"""
SNIPD Importer
Imports podcast highlights from SNIPD markdown exports
"""

import os
import re
from datetime import datetime
from pathlib import Path
import json

BOOKS_DIR = Path(__file__).parent.parent / "books"
IMPORTS_DIR = Path(__file__).parent.parent / "imports" / "snipd" / "exports"


def sanitize_filename(name):
    """Convert podcast title to safe filename"""
    name = re.sub(r'[<>:"/\\|?*]', '', name)
    name = re.sub(r'[\s_]+', '-', name)
    name = name.strip('-')
    if len(name) > 100:
        name = name[:100]
    return name.lower()


def parse_snipd_markdown(file_path):
    """Parse a SNIPD markdown export file"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Extract frontmatter if present
    frontmatter = {}
    if content.startswith('---'):
        parts = content.split('---', 2)
        if len(parts) >= 3:
            frontmatter_text = parts[1]
            content = parts[2]

            # Parse YAML-like frontmatter
            for line in frontmatter_text.strip().split('\n'):
                if ':' in line:
                    key, value = line.split(':', 1)
                    frontmatter[key.strip()] = value.strip().strip('"')

    # Extract title and metadata from content
    lines = content.strip().split('\n')

    podcast_title = frontmatter.get('show_name', 'Unknown Podcast')
    episode_title = frontmatter.get('title', 'Unknown Episode')
    host = frontmatter.get('host', '')

    # Split into snips (clips)
    snips = []
    current_snip = []

    for line in lines:
        if line.strip().startswith('##') and current_snip:
            # New snip starting
            snips.append('\n'.join(current_snip))
            current_snip = [line]
        else:
            current_snip.append(line)

    if current_snip:
        snips.append('\n'.join(current_snip))

    return {
        'podcast_title': podcast_title,
        'episode_title': episode_title,
        'host': host,
        'frontmatter': frontmatter,
        'snips': snips,
        'raw_content': content
    }


def create_podcast_markdown(data):
    """Create markdown file for podcast"""
    podcast_title = data['podcast_title']
    episode_title = data['episode_title']
    host = data['host']

    md = f"""---
title: "{podcast_title}"
episode: "{episode_title}"
host: "{host}"
source: snipd
type: podcast
date_imported: {datetime.now().strftime('%Y-%m-%d')}
---

# {podcast_title}
**Episode:** {episode_title}
{f"**Host:** {host}" if host else ""}

## Highlights from SNIPD

"""

    # Add all snips
    for snip in data['snips']:
        md += snip.strip() + "\n\n"

    md += """
---

## Voice Notes

*Voice notes about this podcast will appear here*

"""

    return md


def main():
    """Main import process"""
    print("🎧 Looking for SNIPD exports...")

    if not IMPORTS_DIR.exists():
        print(f"📁 Creating SNIPD imports directory: {IMPORTS_DIR}")
        IMPORTS_DIR.mkdir(parents=True, exist_ok=True)

    # Find all markdown files in imports directory
    md_files = list(IMPORTS_DIR.glob("*.md"))

    if not md_files:
        print(f"❌ No SNIPD markdown files found in {IMPORTS_DIR}")
        print("   Export your highlights from SNIPD as markdown and place them here")
        return

    print(f"✅ Found {len(md_files)} SNIPD export file(s)")

    BOOKS_DIR.mkdir(exist_ok=True)

    for md_file in md_files:
        print(f"\n📄 Processing: {md_file.name}")

        data = parse_snipd_markdown(md_file)

        print(f"  Podcast: {data['podcast_title']}")
        print(f"  Episode: {data['episode_title']}")
        print(f"  Snips: {len(data['snips'])}")

        # Create filename - use podcast name as base
        filename = f"podcast-{sanitize_filename(data['podcast_title'])}.md"
        file_path = BOOKS_DIR / filename

        # Create markdown
        md_content = create_podcast_markdown(data)

        # Check if file exists
        if file_path.exists():
            print(f"  ⚠️  File already exists: {filename}")
            print("  Appending new highlights...")

            with open(file_path, 'r', encoding='utf-8') as f:
                existing = f.read()

            # Append new snips before Voice Notes section
            if "## Voice Notes" in existing:
                parts = existing.split("## Voice Notes")
                new_snips = "\n\n### " + data['episode_title'] + "\n\n"
                for snip in data['snips']:
                    new_snips += snip.strip() + "\n\n"

                md_content = parts[0] + new_snips + "\n---\n\n## Voice Notes" + parts[1]
            else:
                md_content = existing + "\n\n" + md_content
        else:
            print(f"  Creating new file: {filename}")

        # Write file
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(md_content)

        print(f"  ✅ Saved to: {file_path}")

    print("\n✨ SNIPD import complete!")
    print(f"📁 Check your podcasts in: {BOOKS_DIR}/")


if __name__ == "__main__":
    main()
