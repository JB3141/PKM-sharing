# Quick Start - Get Running in 10 Minutes

Welcome! This guide will help you pick what you want to sync and get your first content flowing into your PKM system.

## What Do You Want to Capture?

Pick ONE to start with (you can add more later):

### 📚 I read articles online
→ **[Readwise Reader](#readwise-2-minutes)** - Sync highlighted articles
→ **[Raindrop.io](#raindrop-2-minutes)** - Sync bookmarked links

### 🎥 I watch YouTube videos
→ **[YouTube](#youtube-5-minutes)** - Get full transcripts of videos

### 📖 I read books on Kindle
→ **[Kindle](#kindle-2-minutes)** - Import your highlights

### 🐦 I bookmark tweets
→ **[Twitter](#twitter-3-minutes)** - Save bookmarked tweets

### 📝 I want quick capture from my phone
→ **[Apple Notes](#apple-notes-1-minute)** (macOS only) - Quick inbox

### 🎙️ I prefer voice notes
→ **[Voice Memos](#voice-memos-10-minutes)** (iOS/macOS) - Transcribed voice notes

---

## Step 1: Install (2 minutes)

```bash
# Clone the repository
git clone https://github.com/yourusername/PKM.git
cd PKM

# Install Python dependencies
pip3 install -r requirements.txt
```

**That's it!** Python 3.8+ is the only requirement.

---

## Step 2: Choose Your First Integration

### Readwise (2 minutes)

**You'll need:** Readwise account (free trial available)

**What you get:** Full-text articles + podcast highlights

**Setup:**
```bash
# 1. Get your token from: https://readwise.io/access_token
# 2. Save it:
echo 'YOUR_TOKEN_HERE' > .metadata/readwise-token.txt

# 3. Run your first sync:
python3 scripts/sync_readwise.py
```

**What happens:** Articles appear in `articles/` with full text and highlights

---

### YouTube (5 minutes)

**You'll need:** Google account (free)

**What you get:** Full transcripts of videos from your playlists

**Setup:**
```bash
# 1. Get YouTube API key:
#    • Go to: https://console.cloud.google.com
#    • Create new project
#    • Enable "YouTube Data API v3"
#    • Create API key

# 2. Get your playlist ID:
#    • Create a playlist on YouTube (or use Watch Later = "WL")
#    • Copy the ID from the URL: youtube.com/playlist?list=YOUR_ID_HERE

# 3. Save credentials:
echo 'YOUR_API_KEY' > .metadata/youtube-api-key.txt
echo 'YOUR_PLAYLIST_ID' > .metadata/youtube-playlist-id.txt

# 4. Run your first sync:
python3 scripts/sync_youtube.py
```

**What happens:** Video transcripts appear in `videos/` with timestamps

**Need detailed help?** See [docs/YOUTUBE_SETUP.md](docs/YOUTUBE_SETUP.md)

---

### Raindrop (2 minutes)

**You'll need:** Raindrop.io account (free)

**What you get:** All bookmarks with tags and notes

**Setup:**
```bash
# 1. Get your token:
#    • Go to: https://app.raindrop.io/settings/integrations
#    • Click "Create new app"
#    • Copy the "Test token"

# 2. Save it:
echo 'YOUR_TOKEN_HERE' > .metadata/raindrop-token.txt

# 3. Run your first sync:
python3 scripts/sync_raindrop.py
```

**What happens:** Bookmarks appear in `bookmarks/` organized by collection

---

### Kindle (2 minutes)

**You'll need:** Kindle device or app

**What you get:** All your highlights and notes

**Setup:**
```bash
# 1. Connect your Kindle via USB

# 2. Copy the highlights file:
cp /Volumes/Kindle/documents/My\ Clippings.txt imports/kindle/
# On Windows: copy E:\documents\My Clippings.txt imports\kindle\

# 3. Run the import:
python3 scripts/import_kindle.py
```

**What happens:** Books appear in `books/` with all your highlights

**Repeat:** Weekly when you connect your Kindle

---

### Twitter (3 minutes)

**You'll need:** Chrome browser, Twitter bookmarks

**What you get:** All your bookmarked tweets

**Setup:**
```bash
# 1. Install Chrome extension:
#    https://chromewebstore.google.com/detail/twitter-bookmark-exporter/aggiedibmjnhcjlngcffegdhfdmfjodc

# 2. Run the sync (it opens Chrome automatically):
python3 scripts/sync_twitter_bookmarks.py

# 3. Click "Export" button when Chrome opens
# 4. Wait for import to complete
```

**What happens:** Tweets appear in `bookmarks/twitter/` with full text

---

### Apple Notes (1 minute)

**You'll need:** macOS + Apple Notes app

**What you get:** Quick capture from any Apple device (iPhone, iPad, Mac)

**Setup:**
```bash
# 1. Open Apple Notes and create a note named "PKM Inbox"

# 2. Add this structure to the note:
#    === YOUR NOTE (add above this line) ===
#
#
#    === SYNCED (don't edit below) ===

# 3. Run the sync:
python3 scripts/sync_apple_notes.py
```

**What happens:** Items from the note appear in `inbox/`

**Daily use:** Add notes on any device, run sync to import

---

### Voice Memos (10 minutes)

**You'll need:** iPhone + OpenAI API key (or local Whisper)

**What you get:** Transcribed voice notes

**Setup:** See [docs/VOICE_MEMOS_SETUP.md](docs/VOICE_MEMOS_SETUP.md)

**Cost:** $0.006/minute (or free with local Whisper)

---

## Step 3: Browse Your Content

```bash
# See what you imported
ls articles/
ls videos/
ls bookmarks/
ls books/

# Read a file
cat articles/your-first-article.md

# Search all content
grep -r "interesting topic" .
```

---

## What Just Happened?

You now have:
- ✅ **Markdown files** for every piece of content
- ✅ **Full text** (not just links)
- ✅ **Metadata** (dates, sources, tags)
- ✅ **Highlights** preserved
- ✅ **Searchable** with any tool

## Next Steps

### Run Syncs Regularly

```bash
# Manual sync anytime
python3 scripts/sync_readwise.py
python3 scripts/sync_youtube.py
```

### Automate It (Optional)

**macOS users:** Set up one-click sync
```bash
bash scripts/rebuild_pkm_sync_app.sh
# Then use: open "pkmsync://sync"
```

### Add More Integrations

Go back to [Step 2](#step-2-choose-your-first-integration) and pick another source.

### Explore Advanced Features

- **Search across everything:** [docs/QUERIES.md](docs/QUERIES.md)
- **Configure paths:** [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- **Platform support:** [docs/PLATFORM_SUPPORT.md](docs/PLATFORM_SUPPORT.md)
- **Add new sources:** [CONTRIBUTING.md](CONTRIBUTING.md)

---

## Troubleshooting

### "ModuleNotFoundError"
```bash
pip3 install -r requirements.txt
```

### "Permission denied"
```bash
chmod +x scripts/*.py scripts/*.sh
```

### "Token not found"
Make sure you saved it to the right location:
```bash
ls -la .metadata/*-token.txt
```

### Still stuck?
Check [SETUP_GUIDE.md](SETUP_GUIDE.md) for detailed instructions.

---

## Platform Notes

### Windows Users
- Use `python` instead of `python3`
- Use backslashes: `scripts\sync_readwise.py`
- Some features (Apple Notes, Voice Memos) are macOS-only

### Linux Users
- Install pip: `sudo apt install python3-pip`
- All core features work
- See [docs/PLATFORM_SUPPORT.md](docs/PLATFORM_SUPPORT.md)

---

**Questions?** Check out the full [SETUP_GUIDE.md](SETUP_GUIDE.md) or [README.md](README.md)
