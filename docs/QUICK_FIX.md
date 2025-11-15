# Quick Fix: "No application set to open pkmsync://sync"

## The Problem
<img src="error-dialog.png" width="300" alt="macOS error: No application set to open the URL pkmsync://sync">

## The Solution
```bash
pkm fix-url-handler
```

**That's it.** Run this command anytime the pkmsync:// URL handler stops working.

## What It Does
1. ✅ Checks PKM Sync.app exists
2. ✅ Verifies URL scheme in Info.plist
3. ✅ Adds URL scheme if missing
4. ✅ Re-registers with macOS
5. ✅ Confirms it's working

## Prevention
A background task now runs weekly to keep the URL handler registered.

**Check it's running:**
```bash
launchctl list | grep pkm
```

## More Help
See [URL_HANDLER_MAINTENANCE.md](URL_HANDLER_MAINTENANCE.md) for advanced troubleshooting.

---

**Bottom line:** If you ever see that error dialog again, just run `pkm fix-url-handler`. Done.
