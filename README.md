# Personal Knowledge Management System

A comprehensive PKM system that syncs highlights and content from Readwise Reader, Snipd podcasts, and Kindle into organized markdown files.

## Directory Structure

```
PKM/
├── articles/          # Full-text articles from Readwise Reader
├── podcasts/          # Podcast highlights from Snipd (via Readwise)
├── videos/            # YouTube videos with transcripts
├── books/             # Kindle highlights from My Clippings.txt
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

## Quick Start

### Initial Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Add your Readwise API token
echo 'your-token-here' > .metadata/readwise-token.txt

# Run initial syncs
python scripts/sync_readwise.py
python scripts/sync_podcasts.py
python scripts/sync_youtube.py  # After YouTube API setup
```

### Weekly Routine
```bash
# 1. Sync articles, podcasts, and videos
python scripts/sync_readwise.py
python scripts/sync_podcasts.py
python scripts/sync_youtube.py

# 2. Connect Kindle and copy clippings
cp /Volumes/Kindle/documents/My\ Clippings.txt imports/kindle/My\ Clippings.txt

# 3. Import Kindle highlights
python scripts/import_kindle.py

# 4. Commit changes
git add .
git commit -m "Weekly sync: articles, podcasts, videos, kindle highlights"
git push
```

### Quick Sync with URL Launcher

For instant syncing from anywhere, use the PKM Sync URL launcher:
```bash
open "pkmsync://sync"
```

This opens iTerm2 and runs Claude Code to sync all sources (Readwise, podcasts,
YouTube) automatically. Perfect for:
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
- `sync-logs/` - Timestamped logs of all sync operations

## Future Features

See `PROGRESS.md` for implementation roadmap:
- Phase 3: Calibre MCP server (skipped - storage constraints)
- Phase 5: Automation & CLI tool
- Phase 6: Web interface, voice assistant, etc.

## Troubleshooting

### Kindle Import Issues
- **Encoding errors:** Script now strips BOM characters automatically
- **Duplicate files:** Fixed in latest version - run import again to clean up
- **Missing highlights:** Ensure you copied the latest My Clippings.txt

### Readwise Sync Issues
- **No podcasts syncing:** Check Snipd → Readwise integration in apps
- **API errors:** Verify token in `.metadata/readwise-token.txt`
- **Rate limiting:** Scripts include automatic rate limiting (20 req/min)

## Contributing

This is a personal system, but feel free to adapt for your own use. Key principles:
- One file per media item (book/article/podcast)
- Markdown format for universal compatibility
- Git-tracked for version history
- Incremental sync to avoid re-downloading
- Collision-proof filenames for stability

## Links

- Readwise: https://readwise.io
- Readwise API: https://readwise.io/api_deets
- Snipd: https://www.snipd.com
