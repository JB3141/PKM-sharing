# Personal Knowledge Management System

A comprehensive PKM system that syncs content from Readwise Reader, Snipd podcasts, YouTube, Raindrop.io bookmarks, Twitter, Apple Notes, voice memos, and Kindle into organized markdown files.

## 🚀 New Here? Start Here!

**[📖 QUICKSTART.md](QUICKSTART.md)** - Get running in 10 minutes
Choose what you want to sync (articles, videos, bookmarks, etc.) and follow the step-by-step guide.

**[📚 SETUP_GUIDE.md](SETUP_GUIDE.md)** - Detailed setup for all integrations
Complete reference for every sync source with troubleshooting.

**[⚙️ docs/CONFIGURATION.md](docs/CONFIGURATION.md)** - Customize paths and settings
Platform-specific configuration and advanced options.

## Platform Support

### Cross-Platform (Windows, macOS, Linux)
✅ **Readwise Reader sync** - Articles with full HTML → markdown conversion
✅ **Podcast sync** - Snipd highlights via Readwise API
✅ **YouTube sync** - Video transcripts from playlists
✅ **Raindrop.io sync** - Bookmark management
✅ **Kindle import** - Highlights from My Clippings.txt
✅ **pkm CLI tool** - Search and access your knowledge base

### macOS-Only Features
🍎 **Apple Notes sync** - Quick capture from Apple Notes (uses AppleScript)
🍎 **Voice memos** - iOS Action Button → iCloud Drive → Whisper transcription
🍎 **PKM Sync.app** - URL launcher with iTerm2 integration
🍎 **Desktop notifications** - Native macOS notifications

### Platform Alternatives
- **Windows/Linux quick capture**: Use text files in `inbox/` or any markdown editor
- **Windows/Linux voice transcription**: Use local Whisper CLI (free & unlimited)
- **Windows/Linux sync launcher**: Create shell alias or batch script
- **Windows/Linux notifications**: Use platform-specific notification tools

See [docs/CONFIGURATION.md](docs/CONFIGURATION.md) for platform-specific setup instructions.

## Directory Structure

```
PKM/
├── articles/          # Full-text articles from Readwise Reader
├── podcasts/          # Podcast highlights from Snipd (via Readwise)
├── videos/            # YouTube videos with transcripts
├── bookmarks/         # Bookmarks from Raindrop.io
│   └── twitter/       # Twitter bookmarks
├── books/             # Kindle highlights from My Clippings.txt
├── inbox/             # Quick capture from Apple Notes and voice memos
├── papers/            # Research papers (future)
├── library/           # eBooks and documents (future)
├── imports/           # Raw import files
│   └── kindle/        # Put your My Clippings.txt here
├── scripts/           # Sync and import scripts
├── docs/              # Documentation and setup guides
├── .metadata/         # Sync state, logs, and mappings
└── PKM Sync.app/      # URL launcher for quick syncing

## Content Sources

### 1. Articles (Readwise Reader)
**Source:** Full-text web articles saved in Readwise Reader
**Frequency:** Run manually or set up automation
**Command:** `python scripts/sync_readwise.py`

Syncs archived articles with:
- Full HTML → markdown conversion
- Rich YAML frontmatter (author, dates, tags, summary)
- Deduplication by URL
- Incremental sync support

### 2. Podcasts (Snipd via Readwise)
**Source:** Podcast highlights from Snipd app synced to Readwise
**Frequency:** Run manually or set up automation
**Command:** `python scripts/sync_podcasts.py`

Creates one file per podcast with:
- Timestamped highlights (MM:SS format)
- Links to Snipd clip shares
- Full transcript excerpts
- Episode metadata

**Note:** Only syncs highlights with `source=snipd` to avoid importing audiobook highlights you didn't create.

### 3. Videos (YouTube)
**Source:** Custom YouTube playlist
**Frequency:** Run manually or set up automation
**Command:** `python scripts/sync_youtube.py`

Syncs videos from your YouTube playlist with:
- Full video transcripts (when available)
- Video metadata (title, channel, duration)
- Publication dates and descriptions
- Collision-proof filenames based on video ID
- Incremental sync support

**Setup:** See [docs/YOUTUBE_SETUP.md](docs/YOUTUBE_SETUP.md) for YouTube Data API configuration.

### 4. Books (Kindle)
**Source:** My Clippings.txt from Kindle device
**Frequency:** Weekly via USB connection
**Command:** `python scripts/import_kindle.py`

#### Workflow:
1. **Connect Kindle via USB**
2. **Copy clippings file:**
   ```bash
   cp /Volumes/Kindle/documents/My\ Clippings.txt imports/kindle/My\ Clippings.txt
   ```
3. **Run import:**
   ```bash
   python scripts/import_kindle.py
   ```
4. **Results:** One markdown file per book in `books/` directory

**What it does:**
- Parses My Clippings.txt for highlights, notes, and bookmarks
- Creates/updates individual book files
- Merges new highlights with existing files (deduplication)
- Sorts by location for reading order
- Strips BOM characters and handles encoding issues

**File structure:**
- YAML frontmatter: title, author, source, dates, counts
- Highlights sorted by location
- Notes section
- Voice notes placeholder

### 5. Bookmarks (Raindrop.io)
**Source:** Raindrop.io bookmark collection
**Frequency:** Weekly sync
**Command:** `python scripts/sync_raindrop.py`

Syncs all your Raindrop bookmarks with:
- Full URL and title
- Tags and collections preserved
- Excerpts and notes
- Cover images
- Created/updated timestamps
- Perfect for travel planning with city/country tags

**Setup:** Get test token from https://app.raindrop.io/settings/integrations → Create app → Copy test token → Save to `.metadata/raindrop-token.txt`

### 6. Twitter Bookmarks
**Source:** Twitter bookmarks via Chrome extension export
**Frequency:** Weekly automated sync
**Command:** `python scripts/sync_twitter_bookmarks.py`

Automated workflow that:
- Opens Chrome to Twitter bookmarks page
- Waits for you to export bookmarks via extension
- Auto-detects export file in Downloads
- Automatically imports to `bookmarks/twitter/`

Imports Twitter bookmarks with:
- Tweet text and author
- Links and media URLs
- Timestamps and engagement stats
- Deduplication by tweet ID

**Setup:** Install Chrome extension "Twitter Bookmark Exporter" from Chrome Web Store: https://chromewebstore.google.com/detail/twitter-bookmark-exporter/aggiedibmjnhcjlngcffegdhfdmfjodc

### 7. Apple Notes Quick Capture
**Source:** Single "PKM Inbox" note in Apple Notes
**Frequency:** Weekly sync
**Command:** `python scripts/sync_apple_notes.py`

Captures quick thoughts from Apple Notes:
- Add items above separator line
- Synced items moved to archive section
- Never lose data - maintains history
- Works across all Apple devices

**Setup:** Create note named "PKM Inbox" in Apple Notes with structure:
```
=== YOUR NOTE (add above this line) ===
[Your items here, separated by ---]

=== SYNCED (don't edit below) ===
```

### 8. Voice Memos
**Source:** Voice recordings from iPhone Action Button
**Frequency:** Weekly transcription
**Command:** `python scripts/sync_voice_memos.py`

Transcribes voice notes with Whisper API:
- Action Button → Record → Auto-save to iCloud
- Weekly batch transcription with cost estimate
- Book context support for reading notes
- Transcriptions saved to `inbox/`

**Setup:** See [docs/VOICE_MEMOS_SETUP.md](docs/VOICE_MEMOS_SETUP.md) for iOS Shortcut and iCloud folder setup.

**Cost:** ~$0.006/minute (~$0.30-0.60/week typical use)

## Quick Start

### Initial Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Add API tokens
echo 'your-readwise-token' > .metadata/readwise-token.txt
echo 'your-raindrop-token' > .metadata/raindrop-token.txt
echo 'your-openai-key' > .metadata/openai-api-key.txt
echo 'your-youtube-key' > .metadata/youtube-api-key.txt
echo 'your-playlist-id' > .metadata/youtube-playlist-id.txt

# Run initial syncs
python scripts/sync_readwise.py
python scripts/sync_podcasts.py
python scripts/sync_youtube.py
python scripts/sync_raindrop.py

# Set up Apple Notes
# 1. Create "PKM Inbox" note in Apple Notes
# 2. Add separator structure (see docs above)

# Set up voice memos
# See docs/VOICE_MEMOS_SETUP.md for iOS Shortcut setup
```

### Weekly Routine

**Option A: Automated Sync (Recommended)**
```bash
# One command to sync everything!
open "pkmsync://sync"
```
This runs ALL syncs automatically: Readwise, podcasts, YouTube, Raindrop, Apple Notes, voice memos, and Twitter bookmarks. The Twitter sync will open Chrome and wait for you to export (takes ~2 minutes).

**Option B: Manual Sync**
```bash
# 1. Sync digital sources
python scripts/sync_readwise.py
python scripts/sync_podcasts.py
python scripts/sync_youtube.py
python scripts/sync_raindrop.py
python scripts/sync_apple_notes.py
python scripts/sync_voice_memos.py  # Transcribes voice notes with cost confirmation
python scripts/sync_twitter_bookmarks.py  # Opens Chrome, waits for export, auto-imports

# 2. Connect Kindle and copy clippings (if available)
cp /Volumes/Kindle/documents/My\ Clippings.txt imports/kindle/My\ Clippings.txt
python scripts/import_kindle.py

# 4. Process inbox items
python scripts/process_inbox.py

# 5. Commit changes
git add .
git commit -m "Weekly sync: all sources"
git push
```

### Quick Sync with URL Launcher

For instant syncing from anywhere, use the PKM Sync URL launcher:
```bash
open "pkmsync://sync"
```

This opens iTerm2 and runs Claude Code to sync all sources (Readwise, podcasts,
YouTube, Raindrop, Apple Notes, voice memos, Twitter bookmarks) automatically. Perfect for:
- Browser bookmarks
- Alfred/Raycast shortcuts
- Siri Shortcuts
- Menu bar apps

See [URL_LAUNCHER_SETUP.md](docs/URL_LAUNCHER_SETUP.md) for full setup and usage.

## File Naming Convention

All files use collision-proof naming:
- **Format:** `title-slug-hash.md`
- **Slug:** First 50 chars of sanitized title
- **Hash:** First 8 chars of SHA256(source_url)
- **Example:** `the-revolt-of-the-public-and-the-crisis-o-f5631be5.md`

## Metadata Files

Located in `.metadata/` (git-tracked for sync state):
- `url-to-filename.json` - Article URL → filename mapping
- `sync-state.json` - Last sync timestamp for articles
- `podcast-url-to-filename.json` - Podcast URL → filename mapping
- `podcast-sync-state.json` - Last sync timestamp for podcasts
- `raindrop-url-to-filename.json` - Raindrop bookmark → filename mapping
- `raindrop-sync-state.json` - Last sync timestamp for Raindrop
- `twitter-id-to-filename.json` - Tweet ID → filename mapping
- `apple-notes-sync-state.json` - Apple Notes sync state
- `transcription-log.json` - Voice memo transcription costs
- `sync-logs/` - Timestamped logs of all sync operations
- `voice-archive/` - Archived audio files after transcription

## Future Features

See `PROGRESS.md` for implementation roadmap:
- Phase 3: Calibre MCP server (skipped - storage constraints)
- Phase 5: Automation & CLI tool
- Phase 6: Web interface, voice assistant, etc.

## Troubleshooting

### URL Handler Not Working
If you see: "There is no application set to open the URL pkmsync://sync"

**Quick fix:**
```bash
pkm fix-url-handler
```

This command:
- ✅ Verifies PKM Sync.app configuration
- ✅ Repairs URL scheme registration
- ✅ Re-registers with macOS
- ✅ Confirms it's working

A LaunchAgent runs weekly to prevent this issue. See [docs/QUICK_FIX.md](docs/QUICK_FIX.md) or [docs/URL_HANDLER_MAINTENANCE.md](docs/URL_HANDLER_MAINTENANCE.md) for details.

### Kindle Import Issues
- **Encoding errors:** Script now strips BOM characters automatically
- **Duplicate files:** Fixed in latest version - run import again to clean up
- **Missing highlights:** Ensure you copied the latest My Clippings.txt

### Readwise Sync Issues
- **No podcasts syncing:** Check Snipd → Readwise integration in apps
- **API errors:** Verify token in `.metadata/readwise-token.txt`
- **Rate limiting:** Scripts include automatic rate limiting (20 req/min)

## Contributing

Contributions are welcome! This system is designed to be flexible and adaptable. Key principles:
- One file per media item (book/article/podcast)
- Markdown format for universal compatibility
- Git-tracked for version history
- Incremental sync to avoid re-downloading
- Collision-proof filenames for stability

See [docs/PLATFORM_SUPPORT.md](docs/PLATFORM_SUPPORT.md) and [docs/CONFIGURATION.md](docs/CONFIGURATION.md) for customization options.

## Links

- Readwise: https://readwise.io
- Readwise API: https://readwise.io/api_deets
- Snipd: https://www.snipd.com
