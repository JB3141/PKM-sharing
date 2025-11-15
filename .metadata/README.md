# Metadata Directory

This directory stores sync state, API credentials, and operational data for the PKM system.

## API Credentials

Before running sync scripts, you need to add your API credentials. See the `.template` files for instructions:

- **Readwise:** `.metadata/readwise-token.txt` (required for articles & podcasts)
- **Raindrop:** `.metadata/raindrop-token.txt` (required for bookmarks)
- **OpenAI:** `.metadata/openai-api-key.txt` (optional, for voice transcription)
- **YouTube:** `.metadata/youtube-api-key.txt` and `.metadata/youtube-playlist-id.txt` (optional, for videos)

## Auto-Generated Files

The following files are created automatically during syncs:

### Sync State Files
- `sync-state.json` - Last sync timestamp for Readwise articles
- `podcast-sync-state.json` - Last sync timestamp for podcasts
- `raindrop-sync-state.json` - Last sync timestamp for Raindrop bookmarks
- `youtube-sync-state.json` - Last sync timestamp for YouTube videos
- `kindle-sync-state.json` - Kindle import tracking
- `twitter-raindrop-sync-state.json` - Twitter → Raindrop sync state

### URL Mapping Files
- `url-to-filename.json` - Maps article URLs to filenames (deduplication)
- `podcast-url-to-filename.json` - Maps podcast URLs to filenames
- `raindrop-url-to-filename.json` - Maps bookmark URLs to filenames
- `video-id-to-filename.json` - Maps YouTube video IDs to filenames
- `twitter-id-to-filename.json` - Maps tweet IDs to filenames

### Logs and Archives
- `access.log` - File access tracking (NDJSON format)
- `transcription-log.json` - Voice memo transcription costs
- `sync-logs/` - Timestamped logs from each sync operation
- `voice-archive/` - Archived audio files after transcription

## Privacy Note

All files in this directory (except `.template` files) are gitignored to protect your API credentials and personal sync data.
