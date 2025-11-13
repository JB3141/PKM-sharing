# New Integrations Setup Guide

Quick setup guide for the new Raindrop.io, Twitter, Apple Notes, and Voice Memos integrations.

## Overview

**What's New:**
- ✅ Raindrop.io bookmarks (perfect for travel planning with tags)
- ✅ Twitter bookmarks (via browser extension export)
- ✅ Apple Notes inbox (quick capture on all devices)
- ✅ Voice memos (Action Button → transcription)

---

## 1. Raindrop.io Setup (5 minutes)

### Get API Token

1. Go to https://app.raindrop.io/settings/integrations
2. Scroll to "For Developers" section
3. Click "Create new app" (name it "PKM Sync")
4. Copy the **Test token** (not the client ID/secret)
5. Save it:
   ```bash
   echo 'YOUR_TOKEN_HERE' > .metadata/raindrop-token.txt
   ```

### Test Sync

```bash
python3 scripts/sync_raindrop.py
```

**Result:** All your Raindrop bookmarks synced to `bookmarks/` with tags, collections, and metadata preserved!

**Query Example:**
```bash
pkm query "tag:Vienna"  # All bookmarks tagged with Vienna
```

---

## 2. Twitter Bookmarks Setup (5 minutes)

### Install Chrome Extension

**Recommended Extension:**
- **Twitter Bookmark Exporter**: https://chromewebstore.google.com/detail/twitter-bookmark-exporter/aggiedibmjnhcjlngcffegdhfdmfjodc
  - Exports bookmarks to JSON format
  - Simple one-click export
  - Install from Chrome Web Store

**How to install:**
1. Click the link above in Chrome
2. Click "Add to Chrome"
3. Pin the extension (click puzzle icon → pin Twitter Bookmark Exporter)

### Automated Export Workflow

The sync is now fully automated! During your weekly `pkmsync://sync`:

1. **Chrome opens automatically** to Twitter bookmarks page
2. **Notification appears**: "Scroll bookmarks → Click extension → Export JSON"
3. **You perform these manual steps:**
   - Scroll through bookmarks (extension captures automatically)
   - Click extension icon in toolbar
   - Click "Export Bookmarks"
   - Choose JSON format
   - Save to Downloads folder
4. **Script auto-detects** the export file and imports it
5. **Done!** Tweets saved to `bookmarks/twitter/`

**Manual Import (if needed):**
```bash
python3 scripts/import_twitter_bookmarks.py ~/Downloads/twitter-bookmarks.json
```

**Result:** Tweets saved to `bookmarks/twitter/` with author, links, media URLs, and engagement stats!

**Frequency:** Weekly export during automated sync (takes 2 minutes)

---

## 3. Apple Notes Setup (2 minutes)

### Create Inbox Note

1. **Open Apple Notes app** (on Mac or iPhone)
2. **Create new note** named exactly: `PKM Inbox`
3. **Paste this structure:**

```
=== YOUR NOTE (add above this line) ===

=== SYNCED (don't edit below) ===
```

### Usage

Just add items above the top line, separated by `---`:

```
=== YOUR NOTE (add above this line) ===
Check out Café Central in Vienna
---
Research Rome hotel options
---
Book idea: productivity systems

=== SYNCED (don't edit below) ===
```

### Sync

```bash
python3 scripts/sync_apple_notes.py
```

**Result:**
- Items saved to `inbox/` as markdown files
- Items moved below separator line (archived)
- Top section cleared for new items
- Never lose data - keeps history!

**Frequency:** Weekly sync (automatic with `pkmsync://sync`)

---

## 4. Voice Memos Setup (10 minutes)

### Prerequisites

- iPhone 15 Pro or later (for Action Button)
- iCloud Drive enabled
- OpenAI API key

### Step 1: Get OpenAI API Key

1. Go to https://platform.openai.com/api-keys
2. Click "Create new secret key"
3. Copy the key
4. Save it:
   ```bash
   echo 'YOUR_KEY_HERE' > .metadata/openai-api-key.txt
   ```

**Cost:** ~$0.006/minute of audio (~$0.30-0.60 per week for typical use)

### Step 2: Create iCloud Folder

1. Open **Files app** on iPhone
2. Navigate to **iCloud Drive**
3. Create folder: `PKM/voice-inbox/`

### Step 3: Create iOS Shortcut

See **[docs/VOICE_MEMOS_SETUP.md](VOICE_MEMOS_SETUP.md)** for detailed step-by-step shortcut creation.

**Quick Summary:**
1. Open Shortcuts app
2. Create new shortcut: Record Audio → Save to iCloud Drive/PKM/voice-inbox/
3. Assign to Action Button in Settings

### Step 4: Test

1. Press Action Button → Record something
2. Tap screen to stop
3. Check Files app → Should see `pkm-voice-{timestamp}.m4a`

### Step 5: Weekly Transcription

```bash
python3 scripts/sync_voice_memos.py

# Output:
Found 8 voice notes to transcribe:
  Total duration: 6.2 minutes
  Estimated cost: $0.037 (Whisper API)

Proceed with transcription? [y/N]: y
```

**Result:** Transcriptions saved to `inbox/`, audio files archived!

---

## 5. Updated Weekly Workflow

### Automated (Recommended)

```bash
open "pkmsync://sync"
```

**This runs everything:**
- ✅ Readwise articles
- ✅ Snipd podcasts
- ✅ YouTube videos
- ✅ Raindrop bookmarks
- ✅ Apple Notes
- ✅ Voice memos (with confirmation)
- ✅ Twitter bookmarks (opens Chrome, waits for export, auto-imports)

**What happens during Twitter sync:**
- Chrome opens to bookmarks page
- You scroll, click extension, export JSON
- Script auto-detects and imports
- Takes ~2 minutes

### Manual Workflow

```bash
# 1. Digital sources (automatic)
python3 scripts/sync_readwise.py
python3 scripts/sync_podcasts.py
python3 scripts/sync_youtube.py
python3 scripts/sync_raindrop.py
python3 scripts/sync_apple_notes.py
python3 scripts/sync_voice_memos.py
python3 scripts/sync_twitter_bookmarks.py

# 2. Kindle (if connected)
cp /Volumes/Kindle/documents/My\ Clippings.txt imports/kindle/My\ Clippings.txt
python3 scripts/import_kindle.py

# 3. Process inbox
python3 scripts/process_inbox.py

# 4. Commit
git add .
git commit -m "Weekly sync: all sources"
git push
```

---

## Quick Reference

### File Locations

| Source | Directory | Example File |
|--------|-----------|--------------|
| Raindrop | `bookmarks/` | `classical-concerts-in-vienna-1d3d64ce.md` |
| Twitter | `bookmarks/twitter/` | `tweet-by-user-1234567890.md` |
| Apple Notes | `inbox/` | `apple-notes-2024-11-12-143022.md` |
| Voice Memos | `inbox/` | `voice-memo-2024-11-12-143022.md` |

### API Token Locations

| Service | File | Get From |
|---------|------|----------|
| Raindrop | `.metadata/raindrop-token.txt` | https://app.raindrop.io/settings/integrations |
| OpenAI | `.metadata/openai-api-key.txt` | https://platform.openai.com/api-keys |

### Query Examples

```bash
# Find all Vienna bookmarks
pkm query "tag:Vienna"

# Find all travel-related content
pkm query "Vienna OR Rome OR Paris"

# Read a specific bookmark
pkm read bookmarks/classical-concerts-in-vienna-1d3d64ce.md

# See recent accesses
pkm recent

# See most accessed files
pkm top
```

---

## Troubleshooting

### Raindrop Sync Issues

**Problem:** "No API token found"
- **Solution:** Make sure you saved the token to `.metadata/raindrop-token.txt`
- Check file exists: `cat .metadata/raindrop-token.txt`

**Problem:** "API error: 401"
- **Solution:** Token expired or invalid. Get a new test token from Raindrop settings

### Apple Notes Sync Issues

**Problem:** "Note 'PKM Inbox' not found"
- **Solution:** Create the note in Apple Notes app with exact name "PKM Inbox"
- Make sure Notes app has permission (System Settings → Privacy → Automation → Terminal/iTerm)

**Problem:** "No new items to sync"
- **Solution:** Add items above the separator line `=== YOUR NOTE (add above this line) ===`

### Voice Memo Issues

**Problem:** "Voice inbox not found"
- **Solution:** Create folder in Files app: iCloud Drive → PKM → voice-inbox

**Problem:** "openai package not installed"
- **Solution:** Run `pip install openai`

**Problem:** Transcription costs too much
- **Solution:** Use `--dry-run` flag to see cost estimate without transcribing
- Consider reducing recording length or frequency

### Twitter Import Issues

**Problem:** "Invalid JSON file"
- **Solution:** Make sure you exported in JSON format (not CSV)
- Try a different browser extension

**Problem:** "No tweets imported"
- **Solution:** Check that the JSON file contains tweets (open in text editor)
- Different extensions use different formats - script handles most common ones

---

## Next Steps

1. ✅ Set up Raindrop sync (test with your existing bookmarks)
2. ✅ Install Twitter export extension (export once to test)
3. ✅ Create "PKM Inbox" note in Apple Notes
4. ✅ Set up voice memo shortcut (if you want this feature)
5. ✅ Run `open "pkmsync://sync"` to test everything!

---

## Tips

### Raindrop Organization

- Use **tags** for locations: `Vienna`, `Austria`, `Europe`
- Use **collections** for categories: "Travel", "Restaurants", "Museums"
- Tags are preserved in markdown frontmatter for easy querying

### Twitter Export Workflow

- Export weekly (Sunday evening)
- Takes 2 minutes: Click extension → Export → Run import script
- Delete export file after importing

### Apple Notes Tips

- Access from iPhone, iPad, or Mac
- Items sync instantly via iCloud
- Use `---` separator to create multiple items in one session
- Works great for quick thoughts while mobile

### Voice Memo Tips

- Press and hold Action Button to start
- Tap screen anywhere to stop
- Perfect for:
  - Reading notes (while holding a book)
  - Walking thoughts
  - Quick ideas (faster than typing)
- Cost tracking in `.metadata/transcription-log.json`

---

## Summary

You now have **8 content sources** feeding into your PKM:

1. **Readwise Reader** - Articles
2. **Snipd** - Podcast highlights
3. **YouTube** - Video transcripts
4. **Raindrop.io** - Bookmarks (NEW!)
5. **Twitter** - Bookmarked tweets (NEW!)
6. **Apple Notes** - Quick capture (NEW!)
7. **Voice Memos** - Audio transcription (NEW!)
8. **Kindle** - Book highlights

All synced with one command: `open "pkmsync://sync"`

Happy knowledge management! 🚀
