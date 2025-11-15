# URL Handler Best Practices - PERMANENT SOLUTION

This guide ensures URL scheme handlers **never break** by following macOS best practices.

## The Problem with Traditional Approaches

Most URL handler tutorials create handlers that break because they:
1. Don't include a unique `CFBundleIdentifier`
2. Store the app in non-standard locations (like project folders)
3. Don't properly register with macOS Launch Services
4. Get overwritten by conflicting apps or system updates

## The Permanent Solution: 5 Critical Requirements

### 1. **Unique Bundle Identifier** (REQUIRED)
Every URL handler app MUST have a unique `CFBundleIdentifier`:

```xml
<key>CFBundleIdentifier</key>
<string>com.yourname.uniquescheme</string>
<key>CFBundleVersion</key>
<string>1.0</string>
```

**Why:** macOS uses the bundle ID to track which app handles which URL scheme. Without it, registrations get lost or conflict with other apps.

**Format:** Use reverse-domain notation: `com.username.appname`

### 2. **System-Level Location** (REQUIRED)
Install the app in `/Applications`, not in your project folder:

```bash
cp -R "Your App.app" /Applications/
```

**Why:** macOS prioritizes apps in standard locations. Apps in `/Applications` are:
- More stable across system updates
- Less likely to be unregistered
- Properly indexed by Spotlight and Launch Services

### 3. **Proper URL Scheme Declaration** (REQUIRED)
Include complete `CFBundleURLTypes` configuration:

```xml
<key>CFBundleURLTypes</key>
<array>
    <dict>
        <key>CFBundleURLName</key>
        <string>Descriptive Name</string>
        <key>CFBundleURLSchemes</key>
        <array>
            <string>yourscheme</string>
        </array>
    </dict>
</array>
```

**Why:** This tells macOS which URL schemes your app handles.

### 4. **Force Registration with Launch Services** (REQUIRED)
After installation, always force-register:

```bash
/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -f "/Applications/Your App.app"
```

**Why:** macOS maintains a database of URL handlers. Force registration ensures your app is the authoritative handler.

### 5. **Verify Registration** (RECOMMENDED)
Confirm the registration succeeded:

```bash
/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -dump | grep -A 5 "yourscheme:"
```

**Why:** Catches registration failures immediately rather than discovering them later.

---

## Complete Template for AppleScript URL Handlers

### Step 1: Create AppleScript Handler

```applescript
-- your_handler.applescript
on open location this_URL
    -- Parse the URL
    set scheme to "yourscheme://"
    set command to text ((length of scheme) + 1) thru -1 of this_URL

    -- Handle the command
    tell application "iTerm"
        activate
        create window with default profile
        tell current session of current window
            write text "cd /path/to/your/project"
            write text "your-command " & command
        end tell
    end tell
end open location
```

### Step 2: Create Build Script

Save as `build_url_handler.sh`:

```bash
#!/bin/bash
# Build and install URL handler with permanent registration

set -e

# Configuration
HANDLER_NAME="Your Handler"
APP_NAME="${HANDLER_NAME}.app"
APPLESCRIPT="your_handler.applescript"
BUNDLE_ID="com.yourname.yourscheme"  # CHANGE THIS
URL_SCHEME="yourscheme"               # CHANGE THIS
TEMP_APP_PATH="./${APP_NAME}"
FINAL_APP_PATH="/Applications/${APP_NAME}"

echo "Building ${APP_NAME}..."

# Clean temp build
[ -d "$TEMP_APP_PATH" ] && rm -rf "$TEMP_APP_PATH"

# Compile AppleScript
echo "  Compiling AppleScript..."
osacompile -o "$TEMP_APP_PATH" "$APPLESCRIPT"

# Configure Info.plist
echo "  Configuring bundle identifier and URL scheme..."
INFO_PLIST="$TEMP_APP_PATH/Contents/Info.plist"

# Add CFBundleIdentifier (CRITICAL!)
if ! grep -q "CFBundleIdentifier" "$INFO_PLIST"; then
    perl -i -pe 's|<key>CFBundleDevelopmentRegion</key>\n\t<string>en</string>|<key>CFBundleDevelopmentRegion</key>\n\t<string>en</string>\n\t<key>CFBundleIdentifier</key>\n\t<string>'"$BUNDLE_ID"'</string>\n\t<key>CFBundleVersion</key>\n\t<string>1.0</string>|' "$INFO_PLIST"
    echo "  ✓ Added bundle identifier: $BUNDLE_ID"
fi

# Add URL scheme configuration
if ! grep -q "CFBundleURLTypes" "$INFO_PLIST"; then
    perl -i -pe 's|</dict>\n</plist>|\t<key>CFBundleURLTypes</key>\n\t<array>\n\t\t<dict>\n\t\t\t<key>CFBundleURLName</key>\n\t\t\t<string>'"${HANDLER_NAME} URL"'</string>\n\t\t\t<key>CFBundleURLSchemes</key>\n\t\t\t<array>\n\t\t\t\t<string>'"$URL_SCHEME"'</string>\n\t\t\t</array>\n\t\t</dict>\n\t</array>\n</dict>\n</plist>|' "$INFO_PLIST"
    echo "  ✓ Added URL scheme: ${URL_SCHEME}://"
fi

# Install to /Applications (CRITICAL!)
echo "  Installing to /Applications..."
[ -d "$FINAL_APP_PATH" ] && rm -rf "$FINAL_APP_PATH"
cp -R "$TEMP_APP_PATH" "$FINAL_APP_PATH"
echo "  ✓ Installed to $FINAL_APP_PATH"

# Force register with Launch Services (CRITICAL!)
echo "  Registering with macOS Launch Services..."
/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -f "$FINAL_APP_PATH"
echo "  ✓ Registered bundle ID: $BUNDLE_ID"

# Verify registration
echo ""
echo "  Verifying registration..."
if /System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -dump | grep -q "$BUNDLE_ID"; then
    echo "  ✓ Registration verified"
else
    echo "  ⚠ Warning: Could not verify registration"
fi

echo ""
echo "✅ ${APP_NAME} installed successfully!"
echo ""
echo "Test it:"
echo "  open '${URL_SCHEME}://test'"
echo ""
```

### Step 3: Make Script Executable

```bash
chmod +x build_url_handler.sh
```

### Step 4: Run Build Script

```bash
./build_url_handler.sh
```

---

## Checklist for Every URL Handler

Before deploying any URL handler, verify:

- [ ] Has unique `CFBundleIdentifier` in Info.plist
- [ ] Has `CFBundleVersion` in Info.plist
- [ ] Has complete `CFBundleURLTypes` configuration
- [ ] Installed to `/Applications` (not project folder)
- [ ] Registered with `lsregister -f`
- [ ] Registration verified with `lsregister -dump | grep`
- [ ] Tested with `open "yourscheme://test"`

---

## Why This Prevents Breakage

### Problem 1: Handler disappears after macOS update
**Solution:** `/Applications` location + unique bundle ID ensures persistence

### Problem 2: Other apps claim your URL scheme
**Solution:** Unique bundle ID prevents conflicts; force registration takes priority

### Problem 3: App gets unregistered randomly
**Solution:** Proper bundle configuration prevents Launch Services from losing track

### Problem 4: Handler works initially but breaks later
**Solution:** System-level location + proper registration = stable, long-term handler

---

## Maintenance Commands

### Check if handler is still registered:
```bash
/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -dump | grep -A 5 "yourscheme:"
```

### Re-register if needed:
```bash
/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -f "/Applications/Your App.app"
```

### View bundle identifier:
```bash
defaults read "/Applications/Your App.app/Contents/Info.plist" CFBundleIdentifier
```

### Test handler:
```bash
open "yourscheme://test"
```

---

## Common Mistakes to Avoid

### ❌ NO Bundle Identifier
```xml
<!-- WRONG - will lose registration -->
<key>CFBundleName</key>
<string>My App</string>
<!-- Missing CFBundleIdentifier! -->
```

### ✅ WITH Bundle Identifier
```xml
<!-- CORRECT - permanent registration -->
<key>CFBundleIdentifier</key>
<string>com.yourname.myapp</string>
<key>CFBundleVersion</key>
<string>1.0</string>
<key>CFBundleName</key>
<string>My App</string>
```

---

### ❌ Project Folder Location
```bash
# WRONG - unstable
osacompile -o "$HOME/Code/MyProject/Handler.app" handler.applescript
lsregister -f "$HOME/Code/MyProject/Handler.app"
```

### ✅ /Applications Location
```bash
# CORRECT - stable
osacompile -o "Handler.app" handler.applescript
cp -R "Handler.app" /Applications/
lsregister -f "/Applications/Handler.app"
```

---

## Real-World Example: PKM Sync Handler

See `/Users/jonathan/Code/PKM/scripts/rebuild_pkm_sync_app.sh` for a complete working example that:

1. Builds AppleScript app with unique bundle ID `com.jonathan.pkmsync`
2. Installs to `/Applications/PKM Sync.app`
3. Registers `pkmsync://` URL scheme
4. Keeps local dev copy for development
5. Verifies registration

This handler has been running reliably with **zero deregistrations** since implementing these practices.

---

## Quick Reference Card

```bash
# ALWAYS include in Info.plist:
CFBundleIdentifier    = "com.username.appname"
CFBundleVersion       = "1.0"
CFBundleURLTypes      = [array with your URL scheme]

# ALWAYS install to:
/Applications/Your App.app

# ALWAYS register with:
lsregister -f "/Applications/Your App.app"

# ALWAYS verify with:
lsregister -dump | grep "yourscheme:"
```

---

**The Golden Rule:** If your URL handler breaks, you skipped one of the 5 critical requirements above. Go back and fix it permanently rather than band-aiding with maintenance scripts.
