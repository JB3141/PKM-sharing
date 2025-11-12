#!/usr/bin/env python3
"""
Set Current Book
Simple CLI to set which book you're currently reading
"""

import sys
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
CURRENT_BOOK_FILE = BASE_DIR / ".current_book"
BOOKS_DIR = BASE_DIR / "books"


def get_book_list():
    """Get list of all books"""
    books = []
    for book_file in BOOKS_DIR.glob("*.md"):
        title = book_file.stem.replace('-', ' ').title()
        books.append({
            'filename': book_file.name,
            'title': title,
            'stem': book_file.stem
        })
    return sorted(books, key=lambda x: x['title'])


def get_current_book():
    """Get currently set book"""
    if CURRENT_BOOK_FILE.exists():
        with open(CURRENT_BOOK_FILE, 'r') as f:
            return f.read().strip()
    return None


def set_current_book(book_name):
    """Set currently reading book"""
    with open(CURRENT_BOOK_FILE, 'w') as f:
        f.write(book_name)


def main():
    """Main function"""
    if len(sys.argv) < 2:
        # Show current book and list
        current = get_current_book()

        print("📚 Personal Knowledge Management\n")

        if current:
            print(f"📖 Currently reading: {current}\n")
        else:
            print("📖 No book currently set\n")

        books = get_book_list()

        if not books:
            print("No books found. Import your Kindle highlights first!")
            print("Run: python scripts/import_kindle.py")
            return

        print(f"Your books ({len(books)}):")
        for i, book in enumerate(books, 1):
            marker = "→" if current == book['filename'] else " "
            print(f"{marker} {i}. {book['title']}")

        print(f"\nUsage:")
        print(f"  python {sys.argv[0]} <book-number>")
        print(f"  python {sys.argv[0]} <book-title>")
        print(f"  python {sys.argv[0]} clear")

    elif sys.argv[1] == "clear":
        # Clear current book
        if CURRENT_BOOK_FILE.exists():
            CURRENT_BOOK_FILE.unlink()
        print("✅ Current book cleared")

    elif sys.argv[1].isdigit():
        # Set by number
        books = get_book_list()
        num = int(sys.argv[1])

        if 1 <= num <= len(books):
            book = books[num - 1]
            set_current_book(book['filename'])
            print(f"✅ Current book set to: {book['title']}")
        else:
            print(f"❌ Invalid book number. Choose 1-{len(books)}")

    else:
        # Set by name
        search_term = ' '.join(sys.argv[1:]).lower()
        books = get_book_list()

        # Find matching book
        matches = [b for b in books if search_term in b['title'].lower() or search_term in b['stem'].lower()]

        if len(matches) == 1:
            set_current_book(matches[0]['filename'])
            print(f"✅ Current book set to: {matches[0]['title']}")
        elif len(matches) > 1:
            print(f"❌ Multiple matches found. Please be more specific:")
            for i, book in enumerate(matches, 1):
                print(f"  {i}. {book['title']}")
        else:
            print(f"❌ No book found matching: {search_term}")


if __name__ == "__main__":
    main()
