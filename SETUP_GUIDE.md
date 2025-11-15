# PKM System Setup Guide

Step-by-step setup guide for new users. Choose your path based on what you want to sync.

## Prerequisites

- **Python 3.8+** ([Download](https://www.python.org/downloads/))
- **Git** (optional, for version control)
- At least one content source (Readwise, YouTube, Raindrop, etc.)

## Quick Start (10 minutes)

### 1. Clone or Download

```bash
# Option A: Git clone
git clone https://github.com/yourusername/PKM.git
cd PKM

# Option B: Download ZIP
# Extract to your preferred location
cd /path/to/PKM
```

### 2. Install Dependencies

```bash
# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install packages
pip install -r requirements.txt
```

### 3. Configure Paths

**If you're NOT using `~/Code/PKM`:**

Edit these files:
- `scripts/pkm_sync_handler.applescript` line 6
- `scripts/pkm_sync.sh` line 5

Change to your actual path. See [docs/CONFIGURATION.md](docs/CONFIGURATION.md) for details.

### 4. Choose Your Integrations

Pick at least one to start. You can add more later.

## Integration Setup

### Readwise Reader (Articles & Podcasts)

**What you get:** Full-text articles + podcast highlights from Snipd

**Setup:**
1. Get your token: https://readwise.io/access_token
2. Save it:
   ```bash
   echo 'YOUR_TOKEN_HERE' > .metadata/readwise-token.txt
   ```
3. Run first sync:
   ```bash
   python scripts/sync_readwise.py
   python scripts/sync_podcasts.py
   ```

**Time:** 2 minutes | **Cost:** Free with Readwise subscription

---

### YouTube (Video Transcripts)

**What you get:** Full transcripts of videos from your playlists

**Setup:**
1. Get YouTube API key:
   - Go to https://console.cloud.google.com
   - Create project → Enable YouTube Data API v3
   - Create credentials → API key

2. Create a YouTube playlist and get its ID:
   - Create playlist on YouTube
   - Copy ID from URL: `youtube.com/playlist?list=PLAYLIST_ID_HERE`

3. Save credentials:
   ```bash
   echo 'YOUR_API_KEY' > .metadata/youtube-api-key.txt
   echo 'YOUR_PLAYLIST_ID' > .metadata/youtube-playlist-id.txt
   ```

4. Run first sync:
   ```bash
   python scripts/sync_youtube.py
   ```

**Time:** 5 minutes | **Cost:** Free (within API limits)
**See:** [docs/YOUTUBE_SETUP.md](docs/YOUTUBE_SETUP.md) for detailed guide

---

### Raindrop.io (Bookmarks)

**What you get:** All your bookmarks with tags, collections, and notes

**Setup:**
1. Get your token:
   - Go to https://app.raindrop.io/settings/integrations
   - "For Developers" section
   - Create app → Copy test token

2. Save token:
   ```bash
   echo 'YOUR_TOKEN_HERE' > .metadata/raindrop-token.txt
   ```

3. Run first sync:
   ```bash
   python scripts/sync_raindrop.py
   ```

**Time:** 2 minutes | **Cost:** Free

---

### Kindle (Highlights)

**What you get:** All your Kindle highlights and notes

**Setup:**
1. Connect Kindle via USB
2. Copy highlights file:
   ```bash
   cp /Volumes/Kindle/documents/My\ Clippings.txt imports/kindle/
   # Windows: copy E:\documents\My Clippings.txt imports\kindle\
   ```
3. Run import:
   ```bash
   python scripts/import_kindle.py
   ```

**Time:** 2 minutes | **Cost:** Free
**Frequency:** Weekly when you connect Kindle

---

### Twitter Bookmarks (macOS/Chrome)

**What you get:** All your bookmarked tweets

**Setup:**
1. Install Chrome extension: [Twitter Bookmark Exporter](https://chromewebstore.google.com/detail/twitter-bookmark-exporter/aggiedibmjnhcjlngcffegdhfdmfjodc)
2. Run automated sync:
   ```bash
   python scripts/sync_twitter_bookmarks.py
   ```
   This opens Chrome, waits for you to export, then auto-imports.

**Time:** 3 minutes first time | **Cost:** Free

---

### Apple Notes (macOS only)

**What you get:** Quick capture from any Apple device

**Setup:**
1. Create note in Apple Notes named "PKM Inbox"
2. Add this structure:
   ```
   === YOUR NOTE (add above this line) ===


   === SYNCED (don't edit below) ===
   ```
3. Run sync:
   ```bash
   python scripts/sync_apple_notes.py
   ```

**Time:** 1 minute | **Cost:** Free

---

### Voice Memos (iOS/macOS)

**What you get:** Transcribed voice notes from your iPhone

**Setup:**
1. Set up iOS Shortcut for recording
2. Configure iCloud folder path
3. Add OpenAI API key (or use local Whisper)

See [docs/VOICE_MEMOS_SETUP.md](docs/VOICE_MEMOS_SETUP.md) for detailed guide.

**Time:** 10 minutes | **Cost:** $0.006/min (or free with local Whisper)

## Daily Usage

### Manual Sync (Any Integration)

```bash
# Activate virtual environment
source venv/bin/activate  # Windows: venv\Scripts\activate

# Run any sync
python scripts/sync_readwise.py
python scripts/sync_youtube.py
python scripts/sync_raindrop.py
```

### Automated Sync (macOS - Optional)

```bash
# One command to sync everything
open "pkmsync://sync"
```

**Setup:** Rebuild the URL launcher:
```bash
bash scripts/rebuild_pkm_sync_app.sh
```

### Search Your Content

```bash
# Use pkm CLI
./scripts/pkm query "artificial intelligence"
./scripts/pkm read articles/some-article.md
./scripts/pkm stats

# Or use grep
grep -r "knowledge management" articles/
```

## Platform-Specific Notes

### Windows Users
- Use `python` instead of `python3`
- Use backslashes in paths: `scripts\sync_readwise.py`
- See [docs/PLATFORM_SUPPORT.md](docs/PLATFORM_SUPPORT.md) for details

### Linux Users
- Install `python3-pip`: `sudo apt install python3-pip`
- All core features work out of the box
- See [docs/PLATFORM_SUPPORT.md](docs/PLATFORM_SUPPORT.md) for voice/notifications

### macOS Users
- Grant automation permissions when prompted
- All features supported natively

## Next Steps

### Explore Your Content

All content is in markdown format. Open in any editor:
- **VS Code** - Great for searching
- **Obsidian** - Powerful linking and graph view
- **Typora** - Beautiful reading experience
- **Vim/Neovim** - Terminal-based

### Set Up Automation

**Option 1: Cron/Task Scheduler**
```bash
# Linux/macOS
crontab -e
# Add: 0 2 * * * cd /path/to/PKM && python3 scripts/sync_readwise.py
```

**Option 2: LaunchAgent (macOS)**
See [docs/CONFIGURATION.md](docs/CONFIGURATION.md) for launchd setup.

### Customize

- Edit sync scripts to change behavior
- Modify frontmatter fields
- Change directory structure
- Add new integrations

See [docs/CONFIGURATION.md](docs/CONFIGURATION.md) for all options.

## Troubleshooting

### "No module named 'requests'"
```bash
pip install -r requirements.txt
```

### "Permission denied"
```bash
chmod +x scripts/*.py
chmod +x scripts/*.sh
```

### "API token not found"
Check that you created the token file:
```bash
ls -la .metadata/*-token.txt
```

### Sync returns no results
- Verify your API token is correct
- Check you have content in the source
- Try with `--full` flag for full sync

### More Help
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md) - All configuration options
- [docs/PLATFORM_SUPPORT.md](docs/PLATFORM_SUPPORT.md) - Platform-specific guides
- [README.md](README.md) - Complete documentation

## Getting Help

1. Check existing documentation
2. Search closed issues
3. Open a new issue with:
   - Your platform (OS, Python version)
   - Steps to reproduce
   - Error messages
   - What you expected to happen

## What's Next?

- Add more integrations
- Set up automated syncs
- Explore the pkm CLI tool
- Customize to your workflow
- Share your setup with others!

**Happy knowledge managing! 📚**
