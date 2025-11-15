# Configuration Guide

This guide covers all configurable settings for your PKM system.

## Quick Setup

### 1. Set Your PKM Directory

If you cloned this repo to a location other than `~/Code/PKM`, update these files:

**scripts/pkm_sync_handler.applescript** (line 6):
```applescript
set pkmDirectory to (system attribute "HOME") & "/YOUR/PATH/HERE"
```

**scripts/pkm_sync.sh** (line 5):
```bash
PKM_DIR="$HOME/YOUR/PATH/HERE"
```

### 2. Set Your Bundle ID (for macOS URL handler)

**scripts/rebuild_pkm_sync_app.sh** (line 14):
```bash
BUNDLE_ID="com.yourname.pkmsync"
```

Use reverse domain format: `com.yourname.pkmsync` or `org.yourname.pkm`

### 3. Add API Credentials

See `.metadata/*.template` files for detailed instructions:

#### Readwise (Articles & Podcasts)
```bash
# Get token: https://readwise.io/access_token
echo 'your-token-here' > .metadata/readwise-token.txt
```

#### Raindrop.io (Bookmarks)
```bash
# Get token: https://app.raindrop.io/settings/integrations
# Create app → Copy test token
echo 'your-token-here' > .metadata/raindrop-token.txt
```

#### YouTube (Videos)
```bash
# Get API key: https://console.cloud.google.com
# Enable YouTube Data API v3
echo 'your-api-key-here' > .metadata/youtube-api-key.txt
echo 'your-playlist-id-here' > .metadata/youtube-playlist-id.txt
```

#### OpenAI (Voice Transcription - Optional)
```bash
# Get API key: https://platform.openai.com/api-keys
echo 'your-api-key-here' > .metadata/openai-api-key.txt
```

## Platform-Specific Configuration

### macOS

#### Terminal Application

The default URL launcher uses **iTerm2**. To use a different terminal:

**Option 1: Terminal.app**

Edit `scripts/pkm_sync_handler.applescript`:
```applescript
tell application "Terminal"
    do script "cd " & quoted form of pkmDirectory & "; claude"
end tell
```

**Option 2: Alacritty/kitty/other**

Create a shell script instead:
```bash
#!/bin/bash
alacritty -e bash -c "cd $HOME/Code/PKM && claude"
```

#### Voice Memos (iCloud Drive)

Update iCloud folder path in `scripts/sync_voice_memos.py` (line 32):
```python
VOICE_INBOX = Path.home() / "Library/Mobile Documents/com~apple~CloudDocs/YOUR/PATH"
```

#### Apple Notes

The note name is configurable in `scripts/sync_apple_notes.py` (line 37):
```python
NOTE_NAME = "PKM Inbox"  # Change to your preferred name
```

### Windows/Linux

#### Voice Transcription

Use local Whisper instead of iCloud:
```bash
python scripts/sync_voice_memos.py --service local
```

Configure local file path in the script.

#### Quick Capture

Instead of Apple Notes, use:
- Plain text files in `inbox/`
- Any note-taking app that exports to markdown
- Command-line tools (see `docs/QUICK_CAPTURE_ALTERNATIVES.md`)

## Advanced Configuration

### File Naming

**Hash length** (scripts use first 8 chars of SHA256):

In each sync script, modify:
```python
file_hash = hashlib.sha256(source_url.encode()).hexdigest()[:8]  # Change 8 to desired length
```

**Title slug length** (default 50 chars):

```python
slug = sanitize_filename(title)[:50]  # Change 50 to desired length
```

### Sync Frequency

#### Manual Syncs
```bash
# Run whenever you want
python scripts/sync_readwise.py
```

#### Automated Syncs (macOS)

Create a LaunchAgent (`~/Library/LaunchAgents/com.user.pkm.sync.plist`):
```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.user.pkm.sync</string>
    <key>ProgramArguments</key>
    <array>
        <string>/usr/bin/python3</string>
        <string>/PATH/TO/PKM/scripts/sync_readwise.py</string>
    </array>
    <key>StartCalendarInterval</key>
    <dict>
        <key>Hour</key>
        <integer>2</integer>
        <key>Minute</key>
        <integer>0</integer>
    </dict>
</dict>
</plist>
```

Load it:
```bash
launchctl load ~/Library/LaunchAgents/com.user.pkm.sync.plist
```

#### Automated Syncs (Linux)

Use cron:
```bash
crontab -e
# Add: 0 2 * * * cd /path/to/PKM && python3 scripts/sync_readwise.py
```

### Notification Sounds (macOS)

Each sync script has `send_notification()` function. Customize sounds:

```python
sound = "Glass"  # Change to: Basso, Blow, Bottle, Frog, Funk, Hero, Morse, Ping, Pop, Purr, Sosumi, Submarine, Tink
```

### Directory Structure

Want different folder names? Update in:
1. Scripts (change `ARTICLES_DIR`, `PODCASTS_DIR`, etc.)
2. `.gitignore` (if you change inbox/ or imports/ names)
3. Example files and documentation

## Environment Variables (Alternative)

Instead of hardcoding paths, you can use environment variables:

Create `~/.pkm_config`:
```bash
export PKM_ROOT="$HOME/Code/PKM"
export PKM_BUNDLE_ID="com.yourname.pkmsync"
```

Source in your shell profile:
```bash
# ~/.zshrc or ~/.bashrc
source ~/.pkm_config
```

Update scripts to use `$PKM_ROOT` instead of hardcoded paths.

## Security Best Practices

### API Tokens
- **Never commit** `.metadata/*-token.txt` files to git
- Keep tokens in `.gitignore` (already configured)
- Use read-only tokens when available
- Rotate tokens periodically

### Backups
```bash
# Backup your content (not in git)
tar -czf pkm-backup-$(date +%Y%m%d).tar.gz articles/ books/ podcasts/ bookmarks/ videos/

# Backup sync state
tar -czf pkm-metadata-$(date +%Y%m%d).tar.gz .metadata/
```

### Git Branches
- Keep personal data on `main` branch (private repo)
- Use `public-template` branch for sharing (no personal data)

## Troubleshooting

### "Permission denied" errors
```bash
chmod +x scripts/*.py
chmod +x scripts/*.sh
```

### "Module not found" errors
```bash
pip install -r requirements.txt
```

### URL handler not working
```bash
bash scripts/rebuild_pkm_sync_app.sh
```

## Getting Help

See also:
- `docs/PLATFORM_SUPPORT.md` - Platform compatibility
- `docs/URL_LAUNCHER_SETUP.md` - Custom URL handler setup
- `docs/VOICE_MEMOS_SETUP.md` - iOS voice capture
- `README.md` - Full system documentation
