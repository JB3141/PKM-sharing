# PKM Sync URL Handler - Maintenance Guide

## Problem
The `pkmsync://` URL scheme can occasionally lose its registration with macOS, resulting in the error:
```
There is no application set to open the URL pkmsync://sync
```

This happens when:
- The PKM Sync.app is rebuilt without the URL scheme config
- macOS updates clear Launch Services database
- The app is moved or modified
- The system's Launch Services database gets corrupted

## Solutions

### Instant Fix
Run this command anytime the URL handler stops working:
```bash
pkm fix-url-handler
```

This will:
- ✅ Verify PKM Sync.app exists
- ✅ Check Info.plist for URL scheme configuration
- ✅ Add URL scheme if missing
- ✅ Re-register with Launch Services
- ✅ Verify registration succeeded

### Automatic Maintenance
A LaunchAgent runs weekly to ensure the URL scheme stays registered:
```
/Users/jonathan/Library/LaunchAgents/com.pkm.url-handler-maintenance.plist
```

**Check status:**
```bash
launchctl list | grep pkm
```

**View logs:**
```bash
tail -f /tmp/pkm-url-handler-maintenance.log
```

**Manually trigger:**
```bash
launchctl start com.pkm.url-handler-maintenance
```

**Stop/disable:**
```bash
launchctl unload ~/Library/LaunchAgents/com.pkm.url-handler-maintenance.plist
```

**Re-enable:**
```bash
launchctl load ~/Library/LaunchAgents/com.pkm.url-handler-maintenance.plist
```

### Rebuilding the App
If you need to rebuild PKM Sync.app from scratch:
```bash
cd /Users/jonathan/Code/PKM
./scripts/rebuild_pkm_sync_app.sh
```

This script automatically:
1. Compiles the AppleScript
2. Adds the URL scheme to Info.plist
3. Registers with Launch Services

### Manual Fix (Advanced)
If automated tools fail, manually fix it:

1. **Check app exists:**
   ```bash
   ls -la "/Users/jonathan/Code/PKM/PKM Sync.app"
   ```

2. **Add URL scheme to Info.plist:**
   Edit `/Users/jonathan/Code/PKM/PKM Sync.app/Contents/Info.plist`

   Add before `</dict></plist>`:
   ```xml
   <key>CFBundleURLTypes</key>
   <array>
       <dict>
           <key>CFBundleURLName</key>
           <string>PKM Sync URL</string>
           <key>CFBundleURLSchemes</key>
           <array>
               <string>pkmsync</string>
           </array>
       </dict>
   </array>
   ```

3. **Register with Launch Services:**
   ```bash
   /System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -f "/Users/jonathan/Code/PKM/PKM Sync.app"
   ```

4. **Verify registration:**
   ```bash
   /System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -dump | grep -A 5 pkmsync
   ```

## Prevention

### Best Practices
1. ✅ Always rebuild using `./scripts/rebuild_pkm_sync_app.sh`
2. ✅ Keep LaunchAgent enabled for automatic maintenance
3. ✅ After macOS updates, run `pkm fix-url-handler`
4. ✅ If moving the app, re-run `pkm fix-url-handler` after

### Quick Tests
Verify it's working:
```bash
# Test from terminal
open "pkmsync://sync"

# Check registration
pkm fix-url-handler
```

## Troubleshooting

### URL Handler Not Found
```bash
# Fix immediately
pkm fix-url-handler
```

### App Missing
```bash
# Rebuild from scratch
./scripts/rebuild_pkm_sync_app.sh
```

### LaunchAgent Not Running
```bash
# Check status
launchctl list | grep pkm

# Reload if needed
launchctl unload ~/Library/LaunchAgents/com.pkm.url-handler-maintenance.plist
launchctl load ~/Library/LaunchAgents/com.pkm.url-handler-maintenance.plist
```

### Still Not Working
```bash
# Nuclear option - rebuild everything
cd /Users/jonathan/Code/PKM
./scripts/rebuild_pkm_sync_app.sh
pkm fix-url-handler

# Test
open "pkmsync://sync"
```

## System Integration

The PKM Sync URL handler is now a **core operating skill** integrated into:

1. **PKM CLI** (`pkm fix-url-handler`)
   - Fast, interactive verification and repair
   - Color-coded status indicators
   - Automatic fixes when possible

2. **LaunchAgent** (weekly automatic checks)
   - Runs in background every 7 days
   - Logs to `/tmp/pkm-url-handler-maintenance.log`
   - Ensures long-term reliability

3. **Rebuild Script** (clean reinstall)
   - Compiles + configures + registers in one command
   - Safe to run anytime
   - Idempotent (can run multiple times safely)

## Architecture

```
User triggers: open "pkmsync://sync"
       ↓
macOS Launch Services
       ↓
Checks: CFBundleURLTypes in PKM Sync.app/Contents/Info.plist
       ↓
Launches: PKM Sync.app
       ↓
AppleScript Handler (pkm_sync_handler.applescript)
       ↓
Opens iTerm2 → cd PKM → claude -m "run sync scripts"
```

## Maintenance Schedule

| Task | Frequency | Method |
|------|-----------|--------|
| Auto-check | Weekly | LaunchAgent |
| After macOS update | Manual | `pkm fix-url-handler` |
| After app rebuild | Manual | `pkm fix-url-handler` |
| When error occurs | Immediate | `pkm fix-url-handler` |

---

**Remember:** The URL handler should "just work" now, but if it doesn't:
```bash
pkm fix-url-handler
```

That's it. One command. Problem solved. 🎯
