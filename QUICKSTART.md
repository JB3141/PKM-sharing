# Quick Start Guide

## Your Kindle highlights are already imported!

You have **21 books** with highlights in the `books/` directory.

## Setup (5 minutes)

### 1. Install Dependencies

```bash
pip3 install Flask flask-cors
```

### 2. Start the Web Server

```bash
./setup_service.sh
```

This will:
- Install required packages
- Configure the web server to auto-start on boot
- Start the server immediately

You should see:
```
✅ Web server is running!
🌐 Access your PKM system at:
   • Local: http://localhost:5000
   • Reading Session: http://localhost:5000/session
```

### 3. Test on Your iPhone

1. **Find your Mac's IP address** (shown by setup script, or run `ifconfig | grep "inet "`)
2. **Open Safari on your iPhone**
3. Go to: `http://YOUR-MAC-IP:5000`
4. You should see your list of books!
5. Tap a book to set it as current
6. Tap **"Start Reading Session"**
7. **Allow microphone access** when prompted
8. You should see "LISTENING" with a pulsing mic icon

### 4. Set Up Action Button (iPhone 15 Pro+) or Shortcut

See **IOS_SHORTCUT_SETUP.md** for detailed instructions.

**Quick version:**
1. Open **Shortcuts** app
2. Create new shortcut
3. Add **URL** action: `http://YOUR-MAC-IP:5000/session`
4. Add **Open URLs** action
5. Assign to Action Button in Settings

## Daily Usage

### Start a Reading Session

**Option 1: Action Button** (fastest)
- Press Action Button → Browser opens → Starts listening

**Option 2: Shortcut/Widget**
- Tap shortcut icon → Starts listening

**Option 3: Siri**
- "Hey Siri, start reading" → Starts listening

### During Your Reading Session

1. Phone shows "LISTENING - [Your Book]"
2. As you read, speak your notes naturally:
   - "Page 47: This idea about democracy is interesting"
   - "Underlining: The public has no program, only negation"
   - "Chapter 3 really connects to what I read in Shantaram"
3. System automatically saves each note (after 2 seconds of silence)
4. Green checkmark confirms save
5. Continue reading and speaking as needed
6. Tap "End Session" when done

### Your Notes

All voice notes are saved to `inbox/YYYY-MM-DD/` with:
- Timestamp
- Book reference
- Full transcription

Process them into your book files:
```bash
python3 scripts/process_inbox.py
```

This merges inbox notes into the "Voice Notes" section of each book.

## Weekly Kindle Sync

```bash
# 1. Connect Kindle
# 2. Copy clippings file
cp /Volumes/Kindle/documents/My\ Clippings.txt imports/kindle/

# 3. Import (merges new highlights automatically)
python3 scripts/import_kindle.py
```

## SNIPD Import (Podcasts)

```bash
# 1. Export from SNIPD app as markdown
# 2. Place in imports/snipd/exports/
# 3. Import:
python3 scripts/import_snipd.py
```

## Tips

### Voice Notes Best Practices

- **Speak clearly** but naturally - no need to shout
- **Include page numbers**: "Page 47" or "Chapter 3"
- **Pause between thoughts** - system auto-saves after 2 seconds
- **Place phone nearby** - within 1-2 feet works best
- **Keep screen on** - set Auto-Lock to "Never" while reading

### Search Your Notes

```bash
# Search all books
grep -r "democracy" books/

# Search specific book
grep "consciousness" books/shantaram.md

# Use ripgrep (faster)
rg "habit stacking" books/
```

### Manage Current Book

```bash
# Show books and current book
python3 scripts/set_current_book.py

# Set by number
python3 scripts/set_current_book.py 5

# Set by name
python3 scripts/set_current_book.py "shantaram"

# Clear current
python3 scripts/set_current_book.py clear
```

## Your Books

Check out these files in `books/`:

- **the-revolt-of-the-public-and-the-crisis-o.md** (142 highlights!)
- the-habsburg-empire--a-new-history... (15 highlights)
- monsoon--the-indian-ocean... (10 highlights)
- shantaram.md (8 highlights)
- the-honourable-company... (7 highlights)
- adriatic--a-concert-of-civilizations... (7 highlights)
- ...and 15 more!

Open any in your favorite markdown editor (VS Code, Obsidian, Typora, etc.)

## Troubleshooting

### Can't connect from iPhone

1. Check both devices on same WiFi
2. Try: `http://YOUR-MAC-IP:5000` in Safari first
3. Check Mac firewall (System Preferences > Security > Firewall)

### Microphone not working

1. Safari should prompt for microphone access - tap Allow
2. If missed: Settings > Safari > Microphone > Allow
3. Must use Safari (not Chrome/Firefox)

### Server not starting

```bash
# Check if running
curl http://localhost:5000

# View logs
tail -f logs/webserver.error.log

# Restart service
launchctl unload ~/Library/LaunchAgents/com.pkm.webserver.plist
launchctl load ~/Library/LaunchAgents/com.pkm.webserver.plist

# Or run manually for testing
python3 scripts/web_server.py
```

### Notes not saving

1. Check you set a current book first
2. Check inbox folder: `ls inbox/*/`
3. Check server logs: `tail -f logs/webserver.log`

## Advanced

### Work From Anywhere (Cloudflare Tunnel)

```bash
# Install
brew install cloudflared

# Run tunnel
cloudflared tunnel --url http://localhost:5000

# Use provided URL in your shortcut
```

Now works from anywhere with internet!

### Auto-Process Inbox

Add to crontab to auto-merge notes every hour:

```bash
crontab -e

# Add:
0 * * * * cd /Users/jonathan/Code/PKM && python3 scripts/process_inbox.py
```

## Full Documentation

- **IOS_SHORTCUT_SETUP.md** - Detailed iOS shortcut setup
- **README.md** - Complete system documentation
- **templates/** - Web interface files (can customize!)

## Questions?

Read the full `README.md` for detailed instructions and advanced features.
