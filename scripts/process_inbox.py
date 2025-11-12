#!/usr/bin/env python3
"""
Process Inbox Notes
Merges notes from inbox/ into appropriate book files
"""

import re
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).parent.parent
INBOX_DIR = BASE_DIR / "inbox"
BOOKS_DIR = BASE_DIR / "books"


def parse_note_file(filepath):
    """Parse a note file from inbox"""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # Extract frontmatter
    metadata = {
        'date': None,
        'type': None,
        'book': None
    }

    if content.startswith('---'):
        parts = content.split('---', 2)
        if len(parts) >= 3:
            frontmatter = parts[1]
            note_content = parts[2].strip()

            # Parse frontmatter
            for line in frontmatter.strip().split('\n'):
                if ':' in line:
                    key, value = line.split(':', 1)
                    metadata[key.strip()] = value.strip()
        else:
            note_content = content
    else:
        note_content = content

    return metadata, note_content


def append_to_book(book_filename, note_content, metadata):
    """Append note to book file"""
    book_path = BOOKS_DIR / book_filename

    if not book_path.exists():
        print(f"  ⚠️  Book file not found: {book_filename}")
        return False

    with open(book_path, 'r', encoding='utf-8') as f:
        book_content = f.read()

    # Find Voice Notes section
    if "## Voice Notes" not in book_content:
        # Add Voice Notes section
        book_content += "\n\n---\n\n## Voice Notes\n\n"

    # Format note entry
    note_date = metadata.get('date', 'Unknown date')
    note_type = metadata.get('type', 'note')

    note_entry = f"""
### {note_date} ({note_type})

{note_content}

"""

    # Insert before the end of Voice Notes section or at the end
    if "---" in book_content.split("## Voice Notes")[1]:
        # There's a section after Voice Notes
        parts = book_content.split("## Voice Notes")
        voice_section = parts[1]

        # Find next section
        if "\n## " in voice_section:
            voice_parts = voice_section.split("\n## ", 1)
            updated = parts[0] + "## Voice Notes" + voice_parts[0] + note_entry + "\n## " + voice_parts[1]
        else:
            updated = book_content + note_entry
    else:
        # Voice Notes is the last section
        updated = book_content + note_entry

    # Write updated content
    with open(book_path, 'w', encoding='utf-8') as f:
        f.write(updated)

    return True


def main():
    """Main processing function"""
    print("📥 Processing inbox notes...\n")

    if not INBOX_DIR.exists():
        print("No inbox directory found")
        return

    # Find all note files in inbox
    note_files = list(INBOX_DIR.glob("**/*.md"))

    if not note_files:
        print("✨ Inbox is empty - nothing to process")
        return

    print(f"Found {len(note_files)} note(s) to process\n")

    processed = 0
    unassigned = 0

    for note_file in note_files:
        print(f"Processing: {note_file.name}")

        metadata, content = parse_note_file(note_file)

        book_filename = metadata.get('book')

        if not book_filename or book_filename == 'unassigned':
            print(f"  ⚠️  Unassigned - skipping")
            unassigned += 1
            continue

        if append_to_book(book_filename, content, metadata):
            print(f"  ✅ Added to {book_filename}")

            # Archive processed note (move to processed folder or delete)
            # For now, we'll just mark it as processed by moving to a subfolder
            archive_dir = INBOX_DIR / "_processed"
            archive_dir.mkdir(exist_ok=True)

            archive_path = archive_dir / f"{note_file.parent.name}_{note_file.name}"
            note_file.rename(archive_path)

            processed += 1
        else:
            print(f"  ❌ Failed to process")

    print(f"\n✨ Processing complete!")
    print(f"   Processed: {processed}")
    print(f"   Unassigned: {unassigned}")

    if unassigned > 0:
        print(f"\n💡 Tip: Set a current book with /book command before sending notes")


if __name__ == "__main__":
    main()
