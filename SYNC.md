# PKM Sync System

Complete guide to syncing content from external sources into your Personal
Knowledge Management system.

**Last Updated:** 2024-11-12

---

## Overview

The PKM sync system pulls content from four external sources into local
markdown files with rich YAML frontmatter:

| Source | Script | Output Directory | Content Type |
|--------|--------|------------------|--------------|
| Readwise Reader | `sync_readwise.py` | `articles/` | Long-form articles |
| Snipd (via Readwise) | `sync_podcasts.py` | `podcasts/` | Podcast/audiobook transcripts |
| YouTube | `sync_youtube.py` | `videos/` | Video transcripts |
| Raindrop.io | `sync_raindrop.py` | `bookmarks/` | Bookmarks & highlights |

**Key Features:**
- **Incremental sync**: Only new content is downloaded
- **Deduplication**: URL-based tracking prevents duplicates
- **Collision-proof filenames**: `title-slug-hash1234.md` format
- **Rich metadata**: YAML frontmatter with tags, dates, and source info
- **Comprehensive logging**: Timestamped logs in `.metadata/sync-logs/`
- **macOS notifications**: Desktop alerts on completion/errors

---

## Running Syncs

### Manual Sync (Individual)

Run each script individually when needed:

```bash
# Articles from Readwise Reader
python3 scripts/sync_readwise.py

# Podcasts/audiobooks from Snipd
python3 scripts/sync_podcasts.py

# YouTube videos with transcripts
python3 scripts/sync_youtube.py

# Bookmarks from Raindrop.io
python3 scripts/sync_raindrop.py
```

### Manual Sync (All Sources)

Use the PKM CLI to run all syncs sequentially:

```bash
pkm sync
```

This runs: Readwise → Podcasts → YouTube → Raindrop

### URL Launcher (One-Click Sync)

Open this URL from anywhere to launch sync in iTerm2:

```
pkmsync://sync
```

Add this URL to:
- OmniFocus/Things tasks
- Calendar events
- Alfred workflows
- Keyboard shortcuts

The launcher opens iTerm2, navigates to PKM directory, starts Claude Code,
and automatically runs all sync scripts sequentially.

### Automatic Sync (Optional)

Currently **not configured**. Manual sync provides sufficient control given:
- Weekly review cadence already exists
- Content sources don't update frequently enough to need daily sync
- One-click URL launcher makes manual sync frictionless

To add automation later, see Phase 5 Task 17 in `PROGRESS.md`.

---

## Sync Sources

### 1. Readwise Reader (`sync_readwise.py`)

**Purpose:** Import long-form articles saved to Readwise Reader with full text.

**Requirements:**
- Readwise Reader account with API access
- API token stored in `.metadata/readwise-token.txt`

**What It Syncs:**
- Full article text (HTML → Markdown conversion)
- Author, publication date, word count
- Reading progress and status
- Tags from Reader
- Highlights and notes (future enhancement)

**Output Example:**
```markdown
---
title: "How to Build a Second Brain"
type: article
source: readwise
url: https://example.com/article
author: Tiago Forte
publication_date: 2023-05-15
word_count: 2500
reading_progress: 100
status: complete
tags:
  - productivity
  - pkm
imported_date: 2024-11-12T10:30:00+00:00
---

[Full article text in markdown...]
```

**Deduplication:**
- Maps source URL → filename in `.metadata/url-to-filename.json`
- Skips articles already synced (checks URL, not title)
- Filename: `title-slug-hash1234.md` (hash = first 8 chars of SHA256(url))

**Logs:** `.metadata/sync-logs/readwise-YYYY-MM-DD_HH-MM-SS.log`

**First Run:**
```bash
# Get API token from https://readwise.io/access_token
echo 'YOUR_TOKEN_HERE' > .metadata/readwise-token.txt
chmod 600 .metadata/readwise-token.txt

# Run sync
python3 scripts/sync_readwise.py
```

---

### 2. Podcasts/Audiobooks (`sync_podcasts.py`)

**Purpose:** Import podcast episodes and audiobook highlights from Snipd app.

**Requirements:**
- Snipd iOS app with highlights/clips created
- Readwise account (Snipd exports to Readwise)
- Same API token as Readwise Reader (uses v2 API, not v3)

**What It Syncs:**
- Full episode/chapter transcripts
- Timestamps for each highlight (MM:SS format)
- Snipd clip links (sharable audio clips)
- Episode metadata (show name, episode title, duration)
- Publication dates

**Output Example:**
```markdown
---
title: "How to Take Smart Notes - Huberman Lab"
type: podcast
source: snipd
url: https://snipd.com/episode/xyz
show_name: Huberman Lab
episode_date: 2023-08-15
duration: 3600
highlights_count: 5
imported_date: 2024-11-12T10:30:00+00:00
---

## Highlight 1 (05:23)
> The Zettelkasten method isn't about collecting information,
> it's about having conversations with your notes.

🎧 [Listen to this clip](https://share.snipd.com/clip/xyz)

---

[Additional highlights and full transcript...]
```

**Deduplication:**
- Groups highlights by podcast/audiobook (one file per show/book)
- Maps source URL → filename in `.metadata/podcast-url-to-filename.json`
- Filename: `show-title-slug-hash1234.md`

**Logs:** `.metadata/sync-logs/podcast-YYYY-MM-DD_HH-MM-SS.log`

**Notes:**
- Only syncs content from Snipd (filters by source)
- Preserves timestamp-based navigation for audio reference
- Clips remain accessible even if Snipd account changes

---

### 3. YouTube Videos (`sync_youtube.py`)

**Purpose:** Download video transcripts from YouTube playlists.

**Requirements:**
- YouTube Data API v3 key
- Playlist ID(s) you want to sync
- `youtube-transcript-api` Python package

**Setup:**
1. Get API key: https://console.cloud.google.com/apis/credentials
2. Save to `.metadata/youtube-api-key.txt`
3. Save playlist ID to `.metadata/youtube-playlist-id.txt`

See `YOUTUBE_SETUP.md` for detailed instructions.

**What It Syncs:**
- Full video transcripts (auto-generated or manual)
- Video metadata (title, channel, description)
- Publication date, duration, view count
- Playlist membership
- Thumbnail URLs

**Output Example:**
```markdown
---
title: "The Art of Learning - Lex Fridman Podcast"
type: video
source: youtube
url: https://www.youtube.com/watch?v=abc123
video_id: abc123
channel: Lex Fridman
published: 2023-07-20T12:00:00Z
duration: 7200
views: 500000
playlist: Deep Learning Interviews
imported_date: 2024-11-12T10:30:00+00:00
---

## Transcript

[00:00:00] Welcome to the Lex Fridman podcast...

[00:01:30] Today my guest is Josh Waitzkin...

[Full timestamped transcript...]
```

**Deduplication:**
- Maps video ID → filename in `.metadata/youtube-sync-state.json`
- Skips videos already synced
- Filename: `title-slug-videoid.md` (videoid = YouTube video ID)

**Logs:** `.metadata/sync-logs/youtube-YYYY-MM-DD_HH-MM-SS.log`

**Limitations:**
- Only syncs videos with available transcripts
- Skips videos without transcripts (logs warning)
- Transcript quality depends on YouTube's auto-generation

**Multiple Playlists:**
Create `.metadata/youtube-playlists.txt` with one playlist ID per line.

---

### 4. Raindrop.io Bookmarks (`sync_raindrop.py`)

**Purpose:** Import bookmarks, web clips, and highlights from Raindrop.io.

**Requirements:**
- Raindrop.io account
- Test token from app settings

**Setup:**
```bash
# Get test token:
# 1. Go to https://app.raindrop.io/settings/integrations
# 2. Click "Create new app" (or use existing)
# 3. Copy the "Test token"
echo 'YOUR_TOKEN_HERE' > .metadata/raindrop-token.txt
chmod 600 .metadata/raindrop-token.txt

# Run sync
python3 scripts/sync_raindrop.py
```

See `.metadata/raindrop-token.txt.template` for detailed instructions.

**What It Syncs:**
- Bookmark URLs with metadata
- Excerpts/descriptions
- Tags and collections
- Cover images
- Highlights (if any)
- Personal notes
- Created and last updated dates

**Output Example:**
```markdown
---
title: "The Compounding Value of Knowledge Work"
type: bookmark
source: raindrop
url: https://example.com/article
domain: example.com
raindrop_type: article
collection: PKM Resources
created: 2023-05-10T08:00:00.000Z
last_update: 2023-06-15T14:30:00.000Z
imported_date: 2024-11-12T10:30:00+00:00
excerpt: >
  Long-form content about building knowledge systems over time...
tags:
  - pkm
  - productivity
  - learning
cover: https://example.com/cover.jpg
notes: >
  Read this during morning review. Key insight: compound interest applies
  to knowledge work.
---

## Highlights

> Knowledge work benefits from the same compounding effects as financial
> investments, but requires consistent practice.

> The secret is linking new ideas to existing knowledge structures.
```

**Deduplication:**
- Maps URL → filename in `.metadata/raindrop-url-to-filename.json`
- Skips bookmarks already synced
- Filename: `title-slug-hash1234.md` (hash = first 8 chars of SHA256(url))

**Logs:** `.metadata/sync-logs/raindrop-YYYY-MM-DD_HH-MM-SS.log`

**Full Sync:**
```bash
# Re-sync all bookmarks (ignores last sync timestamp)
python3 scripts/sync_raindrop.py --full
```

---

## Deduplication Strategy

All sync scripts use **URL-based deduplication** to prevent duplicates:

1. **URL Mapping Files:**
   - `.metadata/url-to-filename.json` (Readwise articles)
   - `.metadata/podcast-url-to-filename.json` (Podcasts)
   - `.metadata/raindrop-url-to-filename.json` (Raindrop bookmarks)
   - `.metadata/youtube-sync-state.json` (YouTube videos)

2. **Collision-Proof Filenames:**
   - Format: `title-slug-hash.md`
   - Hash: First 8 characters of SHA256(source_url)
   - Same URL always generates same filename
   - Different URLs never collide (astronomically unlikely)

3. **Incremental Sync:**
   - Check URL map before downloading
   - Skip if file already exists
   - Update sync state with timestamp
   - Only fetch new content since last sync

4. **Idempotent Operations:**
   - Running sync multiple times is safe
   - No duplicates created
   - Existing files not overwritten (by default)
   - State files track what's synced

**Example:**

URL: `https://example.com/article`
→ Hash: `sha256("https://example.com/article")[:8]` = `6f8266d5`
→ Filename: `how-to-build-a-second-brain-6f8266d5.md`

Same article saved from different sources (Twitter, email, etc.) all map to
same filename because URL is identical.

---

## Logging System

Every sync operation creates a timestamped log file:

```
.metadata/sync-logs/
├── readwise-2024-11-12_09-30-00.log
├── readwise-latest.log -> readwise-2024-11-12_09-30-00.log
├── podcast-2024-11-12_09-35-00.log
├── podcast-latest.log -> podcast-2024-11-12_09-35-00.log
├── youtube-2024-11-12_09-40-00.log
├── youtube-latest.log -> youtube-2024-11-12_09-40-00.log
├── raindrop-2024-11-12_09-45-00.log
└── raindrop-latest.log -> raindrop-2024-11-12_09-45-00.log
```

**Log Contents:**
- Timestamp for each operation
- Success/failure for each item
- Error messages with details
- Summary statistics
- API rate limiting info

**Quick Access:**
```bash
# View latest Readwise sync log
cat .metadata/sync-logs/readwise-latest.log

# View all YouTube sync logs
ls -lt .metadata/sync-logs/youtube-*.log

# Search logs for errors
grep ERROR .metadata/sync-logs/*.log
```

---

## macOS Notifications

All sync scripts send desktop notifications on completion:

**Success:**
- Sound: Glass
- Title: "[Source] Sync Complete"
- Message: "✓ Synced N new items"

**Failure:**
- Sound: Basso
- Title: "[Source] Sync Failed"
- Message: Error description + "Check logs"

**Disable Notifications:**
Comment out the `send_notification()` calls in each script.

---

## Troubleshooting

### API Token Issues

**Symptom:** "No API token found" error

**Fix:**
```bash
# Readwise/Podcasts
echo 'YOUR_TOKEN' > .metadata/readwise-token.txt
chmod 600 .metadata/readwise-token.txt

# YouTube
echo 'YOUR_API_KEY' > .metadata/youtube-api-key.txt

# Raindrop
echo 'YOUR_TOKEN' > .metadata/raindrop-token.txt
```

Get tokens from:
- Readwise: https://readwise.io/access_token
- YouTube: https://console.cloud.google.com/apis/credentials
- Raindrop: https://app.raindrop.io/settings/integrations

### Rate Limiting

**Symptom:** 429 errors or slow sync

**Fix:**
- Scripts include built-in delays (0.3-0.5s between requests)
- For large libraries, run sync during off-peak hours
- YouTube API has daily quota limits (check Google Cloud Console)

### Missing Content

**Symptom:** Expected articles/videos don't sync

**Fix:**
1. Check source platform (is content actually saved?)
2. Check logs for errors: `cat .metadata/sync-logs/*-latest.log`
3. Verify content meets sync criteria:
   - Readwise: Article must have content (not just URL)
   - Podcasts: Must have highlights in Snipd
   - YouTube: Video must have transcript available
   - Raindrop: Bookmark must have URL

### Duplicate Files

**Symptom:** Same content in multiple files

**Cause:** Usually means URL changed or content came from different source

**Fix:**
```bash
# Find duplicates by title similarity
ls articles/ | sort

# Check URL mappings
cat .metadata/url-to-filename.json | jq .

# Remove duplicate and let sync recreate from canonical URL
rm articles/duplicate-file.md
python3 scripts/sync_readwise.py
```

### Corrupted State

**Symptom:** Sync re-downloads everything

**Fix:**
```bash
# Backup state files first
cp .metadata/url-to-filename.json .metadata/url-to-filename.json.backup

# Rebuild URL mapping from existing files
# (Would need custom script - file a GitHub issue if this happens)
```

### Python Dependencies

**Symptom:** Import errors

**Fix:**
```bash
cd /Users/jonathan/Code/PKM
source venv/bin/activate
pip install -r requirements.txt
```

---

## File Organization

After syncing, your PKM directory looks like:

```
PKM/
├── articles/           # Long-form articles (Readwise)
│   ├── how-to-build-a-second-brain-6f8266d5.md
│   └── ...
├── podcasts/           # Podcast transcripts (Snipd)
│   ├── huberman-lab-episode-50-abc123de.md
│   └── ...
├── videos/             # YouTube transcripts
│   ├── lex-fridman-josh-waitzkin-dQw4w9WgXcQ.md
│   └── ...
├── bookmarks/          # Raindrop bookmarks
│   ├── useful-article-12345678.md
│   └── ...
└── .metadata/
    ├── sync-logs/      # All sync logs
    ├── url-to-filename.json
    ├── podcast-url-to-filename.json
    ├── raindrop-url-to-filename.json
    ├── youtube-sync-state.json
    └── ...
```

All files follow the same schema defined in `SCHEMA.md`.

---

## Git Integration

Sync scripts **do not** automatically commit to git. This is intentional:

**Why:**
- Gives you chance to review changes
- Prevents noisy commits from failed syncs
- Allows manual cleanup before committing

**Recommended Workflow:**
1. Run sync: `pkm sync` or click `pkmsync://sync`
2. Review changes: `git status` and `git diff`
3. Commit if satisfied: `git add -A && git commit -m "Sync: YYYY-MM-DD"`
4. Push to remote: `git push`

**Batch Commits:**
If you sync frequently, consider weekly batch commits:
```bash
# After weekly review
git add articles/ podcasts/ videos/ bookmarks/
git commit -m "Weekly sync: $(date +%Y-%m-%d)"
git push
```

---

## Advanced Usage

### Selective Sync

Run only specific sources:
```bash
# Just articles
python3 scripts/sync_readwise.py

# Just podcasts
python3 scripts/sync_podcasts.py

# Multiple sources in parallel
python3 scripts/sync_readwise.py &
python3 scripts/sync_podcasts.py &
wait
```

### Sync on Demand

Create keyboard shortcuts or aliases:
```bash
# In ~/.zshrc or ~/.bashrc
alias pkm-sync='cd ~/Code/PKM && python3 scripts/sync_readwise.py && python3 scripts/sync_podcasts.py && python3 scripts/sync_youtube.py && python3 scripts/sync_raindrop.py'
```

### Scripted Workflows

Chain sync with other operations:
```bash
#!/bin/bash
# Weekly PKM maintenance

cd ~/Code/PKM

# Sync all sources
pkm sync

# Aggregate access stats
python3 scripts/aggregate_access.py

# Git commit
git add -A
git commit -m "Weekly sync and access aggregation: $(date +%Y-%m-%d)"
git push

echo "✅ PKM maintenance complete!"
```

---

## Related Documentation

- **SCHEMA.md** - Frontmatter specification for all content types
- **QUERIES.md** - How to search and query synced content
- **ACCESS_TRACKING.md** - How access logging works
- **YOUTUBE_SETUP.md** - Detailed YouTube API setup
- **PROGRESS.md** - Implementation roadmap and status

---

## Feedback & Issues

Found a bug or want a new feature?

1. Check logs: `.metadata/sync-logs/`
2. Verify tokens are valid
3. Check `PROGRESS.md` for known issues
4. File issue on GitHub with:
   - Error message from log
   - Steps to reproduce
   - Expected vs actual behavior
