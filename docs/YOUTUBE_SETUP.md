# YouTube Sync Setup Guide

This guide will help you set up automatic syncing of YouTube videos (with transcripts) from a playlist into your PKM system.

## Overview

The YouTube sync system:
- Fetches video metadata from a YouTube playlist
- Downloads transcripts automatically (when available)
- Creates markdown files in `videos/` directory
- Tracks sync state to avoid re-downloading
- Integrates with your PKM Sync launcher

## Prerequisites

1. **YouTube Data API v3 key** (free, takes 2 minutes)
2. **YouTube playlist ID** (your Watch Later or any public/unlisted playlist)
3. **Python dependencies** installed

## Step 1: Get YouTube Data API Key

### Option A: Using Google Cloud Console (Recommended)

1. **Go to Google Cloud Console:**
   - Visit: https://console.cloud.google.com/

2. **Create a new project** (or select existing):
   - Click project dropdown at top
   - Click "New Project"
   - Name it "PKM YouTube Sync"
   - Click "Create"

3. **Enable YouTube Data API v3:**
   - Go to: https://console.cloud.google.com/apis/library
   - Search for "YouTube Data API v3"
   - Click on it
   - Click "Enable"

4. **Create credentials:**
   - Go to: https://console.cloud.google.com/apis/credentials
   - Click "Create Credentials" → "API Key"
   - Copy the generated API key
   - (Optional) Click "Restrict Key" and select "YouTube Data API v3" for security

5. **Save your API key:**
   ```bash
   cd ~/PKM  # Or wherever you cloned the repository
   echo 'YOUR_API_KEY_HERE' > .metadata/youtube-api-key.txt
   ```

### API Quota

- **Free tier:** 10,000 units/day
- **Cost per video:** ~3-5 units (metadata + duration)
- **Daily limit:** ~2,000-3,000 videos (more than enough)

## Step 2: Find Your Playlist ID

### For "Watch Later" Playlist

Your Watch Later playlist ID is: `WL`

### For Custom Playlists

1. **Go to the playlist** on YouTube
2. **Look at the URL:**
   ```
   https://www.youtube.com/playlist?list=PLxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   ```
3. **Copy the part after `list=`** (starts with `PL`)

### Save Your Playlist ID

```bash
cd ~/Code/PKM  # Or wherever you cloned the repository

# For Watch Later
echo 'WL' > .metadata/youtube-playlist-id.txt

# For custom playlist
echo 'PLxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx' > .metadata/youtube-playlist-id.txt
```

## Step 3: Install Dependencies

```bash
cd ~/Code/PKM  # Or wherever you cloned the repository
pip3 install -r requirements.txt
```

This installs:
- `google-api-python-client` - For YouTube Data API
- `youtube-transcript-api` - For downloading transcripts

## Step 4: Test the Sync

Run your first sync:

```bash
python3 scripts/sync_youtube.py
```

You should see:
```
[2024-11-12 15:30:00] INFO: Starting YouTube playlist sync...
[2024-11-12 15:30:00] INFO: Playlist ID: WL
[2024-11-12 15:30:00] INFO: Previously synced: 0 videos
[2024-11-12 15:30:01] INFO: Fetching videos from playlist WL...
[2024-11-12 15:30:02] INFO: Found 42 videos in playlist
[2024-11-12 15:30:02] INFO: Processing video: How to Use Claude Code
[2024-11-12 15:30:02] INFO: Fetching transcript for video dQw4w9WgXcQ...
[2024-11-12 15:30:03] INFO: Successfully fetched transcript (245 segments)
[2024-11-12 15:30:03] INFO: Created: how-to-use-claude-code-9WgXcQ.md
...
[2024-11-12 15:35:00] INFO: === Sync Complete ===
[2024-11-12 15:35:00] INFO: New videos: 42
[2024-11-12 15:35:00] INFO: Skipped: 0
[2024-11-12 15:35:00] INFO: Errors: 0
[2024-11-12 15:35:00] INFO: Warnings: 5
```

Check the results:
```bash
ls videos/
cat videos/how-to-use-claude-code-9WgXcQ.md
```

## Step 5: Automated Syncing

Your YouTube sync is already integrated with the PKM Sync launcher!

### Using the Launcher

**Option 1: Double-click the app**
- Open Finder → Applications
- Double-click "PKM Sync.app"
- iTerm opens and runs all syncs (articles, podcasts, videos)

**Option 2: Use URL handler**
```bash
open pkmsync://sync
```

**Option 3: Create keyboard shortcut**
- System Settings → Keyboard → Shortcuts
- Add shortcut for `open pkmsync://sync`

The launcher will automatically run:
1. `sync_readwise.py` (articles)
2. `sync_podcasts.py` (podcasts)
3. `sync_youtube.py` (videos) ← NEW!

## File Structure

### Output Location
```
videos/
├── how-to-use-claude-code-9WgXcQ.md
├── python-tutorial-basics-a1b2c3d4.md
└── ...
```

### File Format

Each video creates a markdown file with:

```yaml
---
title: "How to Use Claude Code"
type: video
author: "Anthropic"
source_publication: "Anthropic"
source_url: https://youtube.com/watch?v=dQw4w9WgXcQ
date_published: 2024-11-10T12:00:00Z
imported_date: 2024-11-12T15:30:00Z
transcript_available: true
duration_minutes: 15.5
---

## Video Info

**Channel:** Anthropic
**Published:** 2024-11-10T12:00:00Z
**Duration:** 15m
**URL:** https://youtube.com/watch?v=dQw4w9WgXcQ

## Description

This video shows you how to use Claude Code for...

## Transcript

Hello everyone, today I'm going to show you how to use Claude Code. First, you'll want to install it...
```

### Filename Convention

Format: `title-slug-videoid.md`

Examples:
- `how-to-use-claude-code-9WgXcQ.md`
- `python-tutorial-basics-a1b2c3d4.md`

The last 8 characters of the video ID ensure uniqueness.

## Usage

### Manual Sync

```bash
# Sync all new videos
python3 scripts/sync_youtube.py

# Full re-sync (ignores previous state)
python3 scripts/sync_youtube.py --full
```

### Incremental Syncing

The script tracks which videos have been synced in `.metadata/youtube-sync-state.json`

Each run only processes new videos, making it fast and efficient.

### Logs

Logs are saved to `.metadata/sync-logs/youtube-YYYY-MM-DD_HH-MM-SS.log`

View the latest log:
```bash
cat .metadata/sync-logs/youtube-latest.log
```

## Transcript Availability

**Videos with transcripts:**
- Auto-generated captions
- Manual captions
- Any language (script attempts English first)

**Videos without transcripts:**
- Still imported with metadata
- `transcript_available: false` in frontmatter
- Description and metadata still captured

## Troubleshooting

### "API key not found"

```bash
# Check if file exists
ls -la .metadata/youtube-api-key.txt

# Create it if missing
echo 'YOUR_API_KEY_HERE' > .metadata/youtube-api-key.txt
```

### "Playlist ID not found"

```bash
# Check if file exists
ls -la .metadata/youtube-playlist-id.txt

# Create it if missing (Watch Later)
echo 'WL' > .metadata/youtube-playlist-id.txt
```

### "Missing google-api-python-client"

```bash
pip3 install google-api-python-client youtube-transcript-api
```

### "API quota exceeded"

You hit the 10,000 units/day limit. Solutions:

1. **Wait until tomorrow** (quota resets at midnight Pacific Time)
2. **Request quota increase** (Google Cloud Console → Quotas)
3. **Use multiple API keys** (switch between projects)

### Transcripts not downloading

Some videos don't have transcripts available. This is normal.

Check the log:
```bash
cat .metadata/sync-logs/youtube-latest.log | grep "No transcript"
```

The video will still be imported with metadata and description.

## Advanced Usage

### Custom Playlists

You can sync multiple playlists by creating additional config files:

```bash
# Tech playlist
echo 'PLxxxxxxxxxxxTech' > .metadata/youtube-playlist-tech.txt

# Business playlist
echo 'PLxxxxxxxxxxxBiz' > .metadata/youtube-playlist-business.txt
```

Then modify the script to accept a playlist argument.

### Filtering Videos

Edit `sync_youtube.py` to add filters:

```python
# Skip videos shorter than 5 minutes
if duration_minutes and duration_minutes < 5:
    logger.log(f"Skipping short video: {title}")
    continue

# Skip specific channels
if channel in ['ClickbaitChannel', 'SpamChannel']:
    logger.log(f"Skipping blacklisted channel: {channel}")
    continue
```

### Custom Metadata

Add custom fields to the frontmatter in `create_video_markdown()`:

```python
frontmatter += f"tags: [tech, tutorial]\n"
frontmatter += f"priority: high\n"
```

## Privacy & Security

**What's stored locally:**
- Video metadata (title, channel, description, duration)
- Transcripts (if available)
- All data in plain markdown files

**Not stored:**
- Video files (too large)
- Comments
- View counts or statistics

**API key security:**
- Stored in `.metadata/youtube-api-key.txt` (gitignored)
- Never committed to git
- Restrict key to YouTube Data API v3 only

## Integration with PKM System

### Searching Videos

```bash
# Search all videos
grep -r "machine learning" videos/

# Search specific video
grep "neural network" videos/python-tutorial-basics-a1b2c3d4.md

# Use ripgrep (faster)
rg "artificial intelligence" videos/
```

### Accessing from Claude Code

Your videos are now part of your PKM system! Use Claude Code to:

- Search transcripts
- Summarize videos
- Extract key points
- Cross-reference with articles and podcasts

### Daily Workflow

1. **Add videos to Watch Later** (as you browse)
2. **Run sync** (manually or automated)
3. **Browse markdown files** (searchable, portable)
4. **Query with Claude Code** (intelligent access)

## Next Steps

✅ **You're all set!** Your YouTube sync is configured and ready.

**Optional enhancements:**
- Set up automatic daily sync (launchd/cron)
- Create multiple playlist syncs for different topics
- Add custom filtering logic
- Build a web interface to browse videos

## Questions?

Check the main `README.md` for system overview and architecture.

Check `PROGRESS.md` to see what's been completed and what's next.
