# Fix iTerm Automation Permissions

## The Error
```
PKM Sync Error: Not authorized to send Apple events to iTerm
```

## The Fix (One-Time Setup)

macOS blocks apps from controlling other apps until you explicitly grant permission.

### Method 1: Grant Permission via System Settings

1. **Open System Settings** (System Preferences on older macOS)
2. **Go to Privacy & Security** → **Automation**
3. **Find "PKM Sync"** in the list on the left
4. **Check the box next to "iTerm"** to allow PKM Sync to control iTerm

### Method 2: Trigger Permission Prompt

1. **Run the app directly:**
   ```bash
   open "/Applications/PKM Sync.app"
   ```

2. **When the error appears**, macOS should show a permission prompt

3. **Click "OK"** on the error, then:
   - Go to System Settings → Privacy & Security → Automation
   - Enable iTerm for PKM Sync

### Method 3: Command Line (Advanced)

```bash
# This may work on some macOS versions:
osascript -e 'tell application "System Events" to tell process "System Preferences" to set frontmost to true'

# Then navigate to Privacy & Security → Automation manually
```

## Verify It's Fixed

After granting permission:

```bash
open "pkmsync://sync"
```

Should now open iTerm and start the sync process without errors.

## Why This Happens

- macOS requires explicit user consent for apps to control other apps
- This is a security feature to prevent malicious automation
- You only need to grant this permission **once**
- The permission persists across app updates (as long as bundle ID stays the same)

## Troubleshooting

### "PKM Sync" doesn't appear in Automation settings

1. Try running the app first to trigger registration:
   ```bash
   open "/Applications/PKM Sync.app"
   ```

2. Wait for the error dialog

3. Refresh System Settings (close and reopen)

4. Check Automation section again

### Permission is checked but still getting error

1. Uncheck the iTerm permission
2. Close System Settings
3. Run the app again: `open "pkmsync://sync"`
4. Re-grant permission when prompted

### Still not working

Reset the TCC (Transparency, Consent, and Control) database entry:

```bash
tccutil reset AppleEvents com.jonathan.pkmsync
```

Then grant permission again from scratch.

---

**This is a one-time setup.** Once you grant permission, the app will work permanently.
