# Platform Support

Detailed compatibility guide for Windows, macOS, and Linux.

## Feature Matrix

| Feature | Windows | macOS | Linux | Notes |
|---------|---------|-------|-------|-------|
| **Core Syncing** |
| Readwise Reader | ✅ | ✅ | ✅ | Pure Python, works everywhere |
| Podcast sync | ✅ | ✅ | ✅ | Pure Python, works everywhere |
| YouTube sync | ✅ | ✅ | ✅ | Pure Python, works everywhere |
| Raindrop.io | ✅ | ✅ | ✅ | Pure Python, works everywhere |
| Kindle import | ✅ | ✅ | ✅ | Pure Python, works everywhere |
| Twitter bookmarks | ⚠️ | ✅ | ⚠️ | Chrome automation macOS-optimized |
| **Quick Capture** |
| Apple Notes | ❌ | ✅ | ❌ | Requires AppleScript |
| Voice memos | ⚠️ | ✅ | ⚠️ | iCloud Drive, can adapt |
| Local Whisper | ✅ | ✅ | ✅ | Free transcription alternative |
| **Tooling** |
| pkm CLI | ✅ | ✅ | ✅ | Pure Python, works everywhere |
| URL launcher | ❌ | ✅ | ❌ | macOS-specific (AppleScript) |
| Notifications | ⚠️ | ✅ | ⚠️ | Platform-specific, easy to adapt |

**Legend:**
- ✅ Fully supported
- ⚠️ Requires adaptation
- ❌ Not available

## Platform-Specific Setup

### Windows

#### Core Features (Fully Supported)
```powershell
# Install Python 3.8+
# Install dependencies
pip install -r requirements.txt

# Set up API tokens (see CONFIGURATION.md)
echo your-token > .metadata\readwise-token.txt

# Run syncs
python scripts\sync_readwise.py
python scripts\sync_podcasts.py
python scripts\sync_youtube.py
python scripts\sync_raindrop.py
```

#### Quick Capture Alternative
Instead of Apple Notes, use:
1. **Notepad** - Save to `inbox\quick-note-YYYYMMDD.txt`
2. **Obsidian** - Create notes in `inbox/` folder
3. **VS Code** - Edit markdown files directly
4. **PowerShell function**:
```powershell
function capture {
    param([string]$note)
    $date = Get-Date -Format "yyyy-MM-dd-HHmmss"
    $file = "inbox\quick-note-$date.md"
    Add-Content -Path $file -Value "---`ntitle: Quick Note`ndate: $(Get-Date -Format o)`n---`n`n$note"
}
```

#### Voice Transcription
Use local Whisper (free, unlimited):
```powershell
# Install ffmpeg
choco install ffmpeg

# Transcribe audio files
python scripts\sync_voice_memos.py --service local
```

Place audio files in `inbox\audio\` instead of iCloud Drive.

#### Notifications
Use Windows toast notifications:
```python
# Install: pip install win10toast
from win10toast import ToastNotifier
toaster = ToastNotifier()
toaster.show_toast("PKM Sync", "Synced 5 new articles", duration=5)
```

#### Automated Syncs
Use Task Scheduler:
1. Open Task Scheduler
2. Create Basic Task
3. Trigger: Daily at 2 AM
4. Action: Start a program
5. Program: `python`
6. Arguments: `C:\path\to\PKM\scripts\sync_readwise.py`

### macOS (All Features Supported)

Everything works out of the box! See main README for setup.

#### Optional: Use Terminal.app instead of iTerm2

Edit `scripts/pkm_sync_handler.applescript`:
```applescript
tell application "Terminal"
    do script "cd " & quoted form of pkmDirectory & "; claude"
end tell
```

### Linux

#### Core Features (Fully Supported)
```bash
# Install Python 3.8+
sudo apt install python3 python3-pip  # Debian/Ubuntu
# OR
sudo dnf install python3 python3-pip  # Fedora

# Install dependencies
pip3 install -r requirements.txt

# Run syncs
python3 scripts/sync_readwise.py
python3 scripts/sync_podcasts.py
python3 scripts/sync_youtube.py
python3 scripts/sync_raindrop.py
```

#### Quick Capture Alternatives
1. **Command line**:
```bash
alias capture='date=$(date +%Y-%m-%d-%H%M%S); vim ~/PKM/inbox/quick-note-$date.md'
```

2. **Obsidian** - Works great on Linux
3. **Joplin** - Export to `inbox/` as markdown
4. **Shell function**:
```bash
capture() {
    date=$(date +%Y-%m-%d-%H%M%S)
    cat > ~/PKM/inbox/quick-note-$date.md <<EOF
---
title: Quick Note
date: $(date -Iseconds)
---

$@
EOF
}
```

#### Voice Transcription
Use local Whisper (recommended):
```bash
# Install ffmpeg
sudo apt install ffmpeg  # Debian/Ubuntu
sudo dnf install ffmpeg  # Fedora

# Install whisper
pip3 install openai-whisper

# Transcribe
python3 scripts/sync_voice_memos.py --service local
```

#### Notifications
Use `notify-send`:
```python
import subprocess
subprocess.run(['notify-send', 'PKM Sync', 'Synced 5 new articles'])
```

Already works in most Python scripts if `osascript` is replaced with `notify-send`.

#### Automated Syncs
Use cron:
```bash
crontab -e

# Add this line (runs daily at 2 AM):
0 2 * * * cd /home/user/PKM && /usr/bin/python3 scripts/sync_readwise.py
```

## Cross-Platform Best Practices

### Use Git
Works identically on all platforms:
```bash
git add .
git commit -m "Weekly sync"
git push
```

### Markdown Editors
Choose any cross-platform editor:
- **VS Code** - Works everywhere, great markdown support
- **Obsidian** - Cross-platform, powerful linking
- **Typora** - Beautiful WYSIWYG markdown
- **Vim/Neovim** - Ultimate cross-platform compatibility

### File Paths
Scripts use `Path.home()` and relative paths for cross-platform compatibility:
```python
from pathlib import Path
PKM_ROOT = Path(__file__).parent.parent  # Works everywhere
```

### Python Version
Requires Python 3.8+. Check with:
```bash
python3 --version
```

## Adapting macOS-Only Scripts

### Apple Notes (macOS only)
**Windows/Linux alternative:**
Create `scripts/sync_text_files.py`:
```python
#!/usr/bin/env python3
"""Sync text files from inbox/drafts/ to inbox/"""
import shutil
from pathlib import Path

DRAFTS = Path.home() / "PKM" / "inbox" / "drafts"
INBOX = Path.home() / "PKM" / "inbox"

for file in DRAFTS.glob("*.txt"):
    shutil.move(file, INBOX / file.name)
    print(f"Moved {file.name}")
```

### Voice Memos (iCloud Drive)
**Windows/Linux alternative:**
1. Record audio on phone
2. Transfer to `inbox/audio/` via:
   - Email attachment
   - Cloud service (Dropbox, Google Drive)
   - USB cable
   - Syncthing
3. Run: `python3 scripts/sync_voice_memos.py --service local`

### URL Launcher
**Windows alternative:** Create `pkm-sync.bat`:
```batch
@echo off
cd C:\path\to\PKM
start cmd /k "claude"
```

**Linux alternative:** Create `pkm-sync.sh`:
```bash
#!/bin/bash
cd ~/PKM
gnome-terminal -- bash -c "claude; exec bash"
```

## Testing Your Setup

### Verify Core Functionality
```bash
# 1. Test imports
python3 -c "import requests, html2text; print('OK')"

# 2. Test pkm CLI
./scripts/pkm help

# 3. Test sync (dry run)
python3 scripts/sync_readwise.py --help

# 4. Check file access
ls articles/ bookmarks/ books/ podcasts/
```

### Verify Platform-Specific Features
```bash
# macOS only
osascript -e 'display notification "Test"'

# Linux
notify-send "Test" "Notification"

# Windows (PowerShell)
[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime]
```

## Getting Help

**Platform-specific issues:**
- Windows: Check Python is in PATH, use `python` not `python3`
- macOS: Grant automation permissions in System Settings
- Linux: Check `python3-pip` is installed

**General issues:**
- See `docs/CONFIGURATION.md` for setup details
- See `README.md` for full documentation
- Check `requirements.txt` for dependencies

## Contributing

Help us improve cross-platform support!
- Test on your platform
- Submit platform-specific fixes
- Document platform quirks
- Share your adaptations
