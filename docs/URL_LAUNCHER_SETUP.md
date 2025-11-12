# PKM Sync URL Launcher

A custom macOS URL handler that allows you to trigger PKM sync operations from
anywhere using the `pkmsync://` URL scheme.

## What It Does

The PKM Sync launcher:
1. Registers the `pkmsync://` URL scheme with macOS
2. Opens iTerm2 when triggered
3. Navigates to your PKM directory
4. Launches Claude Code with instructions to run all sync scripts:
   - `sync_readwise.py` - Articles from Readwise Reader
   - `sync_podcasts.py` - Podcast highlights from Snipd
   - `sync_youtube.py` - YouTube videos from your playlist

## Installation

The app is already built and located at:
```
/Users/jonathan/Code/PKM/PKM Sync.app
```

### Optional: Add to Applications
```bash
cp -r "/Users/jonathan/Code/PKM/PKM Sync.app" ~/Applications/
```

### Optional: Add to Dock
Drag `PKM Sync.app` from Finder to your Dock for quick access.

## Usage

### From Terminal
```bash
open "pkmsync://sync"
```

### From Safari/Browser
Create a bookmark with URL: `pkmsync://sync`

### From Alfred/Raycast
Set up a custom trigger or keyword to open `pkmsync://sync`

### From Shortcuts App
1. Create a new Shortcut
2. Add "Open URL" action
3. Set URL to: `pkmsync://sync`
4. Name it "Sync PKM"
5. Optional: Add Siri phrase "Sync my knowledge base"

### Direct Launch
Double-click `PKM Sync.app` from Finder or Applications folder.

## How It Works

The launcher is built from an AppleScript that:
1. Listens for `pkmsync://` URLs
2. Triggers iTerm2 to create a new window
3. Runs Claude Code with a prompt to execute all sync scripts sequentially
4. Shows you a summary of what was synced from each source

### Source Files
- **AppleScript:** `scripts/pkm_sync_handler.applescript`
- **Icon Script:** `scripts/create_icon.sh`
- **App Bundle:** `PKM Sync.app/`

## Customization

### Change Which Scripts Run
Edit `scripts/pkm_sync_handler.applescript`:
```applescript
write text "claude -m 'Please run sync_readwise.py, sync_podcasts.py, and sync_youtube.py sequentially. Show me a summary of what was synced from each source.'"
```

### Rebuild the App
After making changes:
```bash
cd /Users/jonathan/Code/PKM
osacompile -o "PKM Sync.app" scripts/pkm_sync_handler.applescript

# Re-add URL scheme registration
# (Edit PKM Sync.app/Contents/Info.plist to add CFBundleURLTypes)

# Recreate icon
bash scripts/create_icon.sh

# Re-register with system
/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -f "/Users/jonathan/Code/PKM/PKM Sync.app"
```

## Integration Ideas

### Keyboard Maestro
Create a macro that opens `pkmsync://sync` with a hotkey.

### Hazel
Trigger sync when files are added to a specific folder.

### Cron/LaunchAgent
Schedule automatic syncs (though consider API rate limits).

### Menu Bar App
Use tools like BitBar/SwiftBar to add a menu bar button.

## Troubleshooting

### URL Handler Not Working
```bash
# Re-register the app
/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -f "/Users/jonathan/Code/PKM/PKM Sync.app"

# Verify registration
/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -dump | grep -A 5 "pkmsync"
```

### iTerm2 Not Opening
- Ensure iTerm2 is installed
- Check iTerm2 is at `/Applications/iTerm.app`
- Grant iTerm2 automation permissions in System Settings → Privacy & Security

### Claude Code Not Running
- Verify Claude Code is installed: `which claude`
- Ensure you're in the correct directory structure
- Check PATH is set correctly in your shell profile

## Security Notes

- The app requires automation permissions to control iTerm2
- It will request permissions on first run
- All sync scripts run locally with your credentials
- No data is sent to third parties (except API calls to Readwise, YouTube, etc.)

## Future Enhancements

- [ ] Add parameters to URL scheme (e.g., `pkmsync://sync?source=readwise`)
- [ ] Support different sync modes (full vs incremental)
- [ ] Add desktop notifications when sync completes
- [ ] Create iOS companion using Shortcuts
- [ ] Add sync status indicator
