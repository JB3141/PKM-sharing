#!/usr/bin/env python3
"""
EPUB Metadata Extractor
Extracts metadata from EPUB files to help with book tracking

Install ebooklib: pip install ebooklib
"""

import sys
from pathlib import Path

try:
    from ebooklib import epub
except ImportError:
    print("❌ ebooklib not installed")
    print("   Install it with: pip install ebooklib")
    sys.exit(1)


def extract_metadata(epub_path):
    """Extract metadata from EPUB file"""
    try:
        book = epub.read_epub(epub_path)

        metadata = {
            'title': book.get_metadata('DC', 'title'),
            'author': book.get_metadata('DC', 'creator'),
            'language': book.get_metadata('DC', 'language'),
            'publisher': book.get_metadata('DC', 'publisher'),
            'date': book.get_metadata('DC', 'date'),
            'identifier': book.get_metadata('DC', 'identifier'),
            'description': book.get_metadata('DC', 'description'),
        }

        # Clean up metadata (returns list of tuples)
        cleaned = {}
        for key, value in metadata.items():
            if value:
                # Extract first value if it's a list of tuples
                if isinstance(value, list) and len(value) > 0:
                    cleaned[key] = value[0][0] if isinstance(value[0], tuple) else value[0]
                else:
                    cleaned[key] = value

        return cleaned

    except Exception as e:
        print(f"❌ Error reading EPUB: {e}")
        return None


def main():
    """Main function"""
    if len(sys.argv) < 2:
        print("EPUB Metadata Extractor")
        print(f"Usage: python {sys.argv[0]} <epub-file>")
        return

    epub_path = Path(sys.argv[1])

    if not epub_path.exists():
        print(f"❌ File not found: {epub_path}")
        return

    if not epub_path.suffix.lower() == '.epub':
        print(f"❌ Not an EPUB file: {epub_path}")
        return

    print(f"📖 Reading: {epub_path.name}\n")

    metadata = extract_metadata(epub_path)

    if metadata:
        print("Metadata:")
        for key, value in metadata.items():
            if value:
                print(f"  {key.title()}: {value}")

        # Suggest filename
        if 'title' in metadata and 'author' in metadata:
            title = metadata['title']
            author = metadata['author']
            print(f"\n💡 Suggested book entry:")
            print(f"   Title: {title}")
            print(f"   Author: {author}")


if __name__ == "__main__":
    main()
