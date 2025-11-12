#!/usr/bin/env python3
"""
PKM Reading Session Web Server
Provides web interface for continuous voice note capture during reading sessions
"""

import os
import json
from datetime import datetime
from pathlib import Path
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS

# Paths
BASE_DIR = Path(__file__).parent.parent
INBOX_DIR = BASE_DIR / "inbox"
BOOKS_DIR = BASE_DIR / "books"
CURRENT_BOOK_FILE = BASE_DIR / ".current_book"
TEMPLATES_DIR = BASE_DIR / "templates"

app = Flask(__name__, template_folder=str(TEMPLATES_DIR))
CORS(app)  # Enable CORS for local network access

# Store active sessions
active_sessions = {}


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


def get_book_list():
    """Get list of all books"""
    books = []
    for book_file in BOOKS_DIR.glob("*.md"):
        # Try to extract title from frontmatter
        title = None
        try:
            with open(book_file, 'r', encoding='utf-8') as f:
                content = f.read()
                if content.startswith('---'):
                    parts = content.split('---', 2)
                    if len(parts) >= 2:
                        for line in parts[1].split('\n'):
                            if line.startswith('title:'):
                                title = line.split(':', 1)[1].strip().strip('"')
                                break
        except:
            pass

        if not title:
            title = book_file.stem.replace('-', ' ').title()

        books.append({
            'filename': book_file.name,
            'title': title,
            'stem': book_file.stem
        })
    return sorted(books, key=lambda x: x['title'])


def save_note(text, book_filename, note_type="voice"):
    """Save note to inbox"""
    today = datetime.now().strftime('%Y-%m-%d')
    time = datetime.now().strftime('%H-%M-%S')

    # Create daily folder
    daily_folder = INBOX_DIR / today
    daily_folder.mkdir(parents=True, exist_ok=True)

    # Create note file
    filename = f"{time}-{note_type}.md"
    filepath = daily_folder / filename

    # Create note content
    content = f"""---
date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
type: {note_type}
book: {book_filename if book_filename else 'unassigned'}
---

{text}
"""

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)

    return str(filepath)


@app.route('/')
def index():
    """Home page"""
    current = get_current_book()
    books = get_book_list()

    return render_template('index.html',
                          current_book=current,
                          books=books,
                          total_books=len(books))


@app.route('/session')
def session():
    """Reading session page"""
    current = get_current_book()

    # Get book title for display
    book_title = "No Book Set"
    if current:
        books = get_book_list()
        for book in books:
            if book['filename'] == current:
                book_title = book['title']
                break

    return render_template('session.html',
                          current_book=current,
                          book_title=book_title)


@app.route('/api/current-book', methods=['GET'])
def api_get_current_book():
    """API: Get current book"""
    current = get_current_book()

    if not current:
        return jsonify({'error': 'No book set'}), 404

    # Get book details
    books = get_book_list()
    book_details = None
    for book in books:
        if book['filename'] == current:
            book_details = book
            break

    return jsonify({
        'filename': current,
        'title': book_details['title'] if book_details else current
    })


@app.route('/api/set-book', methods=['POST'])
def api_set_book():
    """API: Set current book"""
    data = request.json
    book_filename = data.get('book')

    if not book_filename:
        return jsonify({'error': 'No book specified'}), 400

    set_current_book(book_filename)

    return jsonify({'success': True, 'book': book_filename})


@app.route('/api/books', methods=['GET'])
def api_books():
    """API: Get all books"""
    books = get_book_list()
    return jsonify({'books': books})


@app.route('/api/save-note', methods=['POST'])
def api_save_note():
    """API: Save a voice note"""
    data = request.json
    text = data.get('text', '').strip()

    if not text:
        return jsonify({'error': 'No text provided'}), 400

    current = get_current_book()

    if not current:
        return jsonify({'error': 'No book set', 'saved': False}), 400

    try:
        filepath = save_note(text, current, note_type="voice")
        return jsonify({
            'success': True,
            'saved': True,
            'filepath': filepath,
            'book': current
        })
    except Exception as e:
        return jsonify({'error': str(e), 'saved': False}), 500


@app.route('/api/session/start', methods=['POST'])
def api_start_session():
    """API: Start a reading session"""
    data = request.json
    book = data.get('book')

    if book:
        set_current_book(book)

    current = get_current_book()

    if not current:
        return jsonify({'error': 'No book set'}), 400

    session_id = datetime.now().strftime('%Y%m%d-%H%M%S')
    active_sessions[session_id] = {
        'book': current,
        'started': datetime.now().isoformat(),
        'notes_count': 0
    }

    return jsonify({
        'success': True,
        'session_id': session_id,
        'book': current
    })


@app.route('/api/session/end', methods=['POST'])
def api_end_session():
    """API: End a reading session"""
    data = request.json
    session_id = data.get('session_id')

    if session_id in active_sessions:
        session_info = active_sessions[session_id]
        del active_sessions[session_id]

        return jsonify({
            'success': True,
            'notes_saved': session_info['notes_count']
        })

    return jsonify({'success': True})


def main():
    """Start the web server"""
    # Create necessary directories
    INBOX_DIR.mkdir(exist_ok=True)
    TEMPLATES_DIR.mkdir(exist_ok=True)

    print("=" * 50)
    print("📚 PKM Reading Session Server")
    print("=" * 50)
    print(f"\n📁 Books: {BOOKS_DIR}")
    print(f"📥 Inbox: {INBOX_DIR}")

    current = get_current_book()
    if current:
        print(f"📖 Current book: {current}")
    else:
        print("📖 No current book set")

    print(f"\n🌐 Server starting...")
    print(f"   Local: http://localhost:5000")
    print(f"   Network: http://{get_local_ip()}:5000")
    print(f"\n   Reading Session: http://localhost:5000/session")
    print(f"\n🛑 Press Ctrl+C to stop\n")

    app.run(host='0.0.0.0', port=5000, debug=False)


def get_local_ip():
    """Get local IP address"""
    import socket
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "your-mac.local"


if __name__ == "__main__":
    main()
