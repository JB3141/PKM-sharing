#!/usr/bin/env python3
"""
Telegram Bot for PKM Voice Notes
Receives voice messages and text notes, saves to inbox for processing

Setup:
1. Talk to @BotFather on Telegram
2. Create a new bot with /newbot
3. Copy the token to config.json
4. Run this script: python telegram_bot.py
"""

import os
import json
import sys
from datetime import datetime
from pathlib import Path

try:
    from telegram import Update
    from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
except ImportError:
    print("❌ python-telegram-bot not installed")
    print("   Install it with: pip install python-telegram-bot")
    sys.exit(1)


# Paths
BASE_DIR = Path(__file__).parent.parent
CONFIG_FILE = BASE_DIR / "config.json"
INBOX_DIR = BASE_DIR / "inbox"
BOOKS_DIR = BASE_DIR / "books"
CURRENT_BOOK_FILE = BASE_DIR / ".current_book"


def load_config():
    """Load configuration"""
    if not CONFIG_FILE.exists():
        print(f"❌ Config file not found: {CONFIG_FILE}")
        print("   Please create config.json with your Telegram bot token")
        print('   Example: {"telegram_bot_token": "YOUR_TOKEN_HERE"}')
        sys.exit(1)

    with open(CONFIG_FILE, 'r') as f:
        config = json.load(f)

    if 'telegram_bot_token' not in config:
        print("❌ telegram_bot_token not found in config.json")
        sys.exit(1)

    return config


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
        # Extract title from filename
        title = book_file.stem.replace('-', ' ').title()
        books.append({
            'filename': book_file.name,
            'title': title
        })
    return sorted(books, key=lambda x: x['title'])


def save_to_inbox(note_text, note_type="text", current_book=None):
    """Save note to inbox with timestamp"""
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
book: {current_book if current_book else 'unassigned'}
---

{note_text}
"""

    with open(filepath, 'w') as f:
        f.write(content)

    return filepath


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command"""
    await update.message.reply_text(
        "📚 Welcome to your Personal Knowledge Management bot!\n\n"
        "I can help you capture notes while reading.\n\n"
        "Commands:\n"
        "/book <name> - Set current book\n"
        "/list - Show all your books\n"
        "/current - Show currently set book\n"
        "/help - Show this help\n\n"
        "Just send me a voice message or text note, and I'll save it!"
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /help command"""
    await start(update, context)


async def list_books(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /list command - show all books"""
    books = get_book_list()

    if not books:
        await update.message.reply_text("📚 No books found yet. Import your Kindle highlights first!")
        return

    response = "📚 Your books:\n\n"
    for i, book in enumerate(books[:20], 1):  # Show first 20
        response += f"{i}. {book['title']}\n"

    if len(books) > 20:
        response += f"\n... and {len(books) - 20} more"

    await update.message.reply_text(response)


async def current_book(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /current command - show current book"""
    current = get_current_book()

    if current:
        await update.message.reply_text(f"📖 Currently reading: {current}")
    else:
        await update.message.reply_text("📖 No book currently set. Use /book <name> to set one.")


async def set_book(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /book command - set current book"""
    if not context.args:
        await update.message.reply_text("Please specify a book name: /book <name>")
        return

    book_name = ' '.join(context.args)
    set_current_book(book_name)

    await update.message.reply_text(f"✅ Current book set to: {book_name}")


async def handle_voice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle voice messages"""
    # Telegram provides automatic transcription for voice messages
    # Check if transcription is available
    voice = update.message.voice

    current = get_current_book()

    # Download voice file (optional - for backup)
    # voice_file = await voice.get_file()
    # await voice_file.download_to_drive('voice.ogg')

    # Try to get transcription
    transcription = None
    if hasattr(update.message, 'text') and update.message.text:
        transcription = update.message.text
    elif hasattr(voice, 'caption') and voice.caption:
        transcription = voice.caption

    if transcription:
        # Save transcribed note
        filepath = save_to_inbox(transcription, "voice", current)

        response = f"🎤 Voice note saved!"
        if current:
            response += f"\n📖 Linked to: {current}"
        else:
            response += "\n💡 Tip: Use /book <name> to link notes to a book"

        await update.message.reply_text(response)
    else:
        # No transcription available - ask user to send text
        await update.message.reply_text(
            "🎤 Voice received, but transcription not available.\n"
            "Please send the text of what you said, or I can save it to inbox for manual processing."
        )


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle text messages"""
    text = update.message.text
    current = get_current_book()

    # Save to inbox
    filepath = save_to_inbox(text, "text", current)

    response = f"💬 Note saved!"
    if current:
        response += f"\n📖 Linked to: {current}"
    else:
        response += "\n💡 Tip: Use /book <name> to link notes to a book"

    await update.message.reply_text(response)


def main():
    """Start the bot"""
    print("🤖 Starting PKM Telegram Bot...")

    # Load config
    config = load_config()
    token = config['telegram_bot_token']

    # Create inbox directory
    INBOX_DIR.mkdir(exist_ok=True)

    print(f"📁 Inbox: {INBOX_DIR}")
    print(f"📚 Books: {BOOKS_DIR}")

    # Create application
    application = Application.builder().token(token).build()

    # Add handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("list", list_books))
    application.add_handler(CommandHandler("current", current_book))
    application.add_handler(CommandHandler("book", set_book))
    application.add_handler(MessageHandler(filters.VOICE, handle_voice))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    print("✅ Bot is running!")
    print("📱 Find your bot on Telegram and send /start")
    print("🛑 Press Ctrl+C to stop")

    # Start the bot
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
