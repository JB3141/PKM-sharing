# Custom URL Launcher Pattern for macOS

A reusable pattern for creating custom URL schemes that launch iTerm2 with specific commands, directories, or Claude Code instructions.

## What This Pattern Does

Creates a macOS app that:
1. Registers a custom URL scheme (e.g., `myproject://action`)
2. Launches iTerm2 when the URL is triggered
3. Navigates to a specific directory
4. Executes commands or launches Claude Code with pre-filled instructions
5. Can be triggered from anywhere: browser, OmniFocus, Alfred, Shortcuts, etc.

## Architecture

```
Custom URL (e.g., pkmsync://sync)
    ↓
macOS App Bundle (YourApp.app)
    ├── Info.plist (registers URL scheme)
    ├── Contents/MacOS/YourApp (shell script)
    └── Contents/Resources/AppIcon.icns (optional icon)
        ↓
iTerm2 + Commands/Claude Code
```

## Step-by-Step Template

### 1. Create the Launcher Script

Create `scripts/your_launcher.sh`:

```bash
#!/bin/bash
# Your custom launcher script

osascript <<'EOF'
tell application "iTerm"
    activate
    delay 0.3

    -- Check if there are any windows open
    if (count of windows) > 0 then
        -- Create a new tab in the current window
        tell current window
            create tab with default profile
        end tell
    else
        -- Create a new window if no windows exist
        create window with default profile
    end if

    delay 0.3
    tell current session of current window
        -- Navigate to your project directory
        write text "cd /path/to/your/project"
        delay 0.5

        -- CHOOSE ONE OF THE OPTIONS BELOW:

        -- OPTION A: Launch Claude Code with a specific instruction
        write text "claude"
        delay 3.0
        write text "Your instruction here (e.g., run tests, start dev server, etc.)"
    end tell

    -- Press Enter to submit using System Events
    delay 0.2
    tell application "System Events"
        keystroke return
    end tell
end tell
EOF
```

**Alternative Options for the Script:**

```bash
# OPTION B: Run commands directly (without Claude)
write text "cd /path/to/project && npm run dev"

# OPTION C: Activate a virtual environment and run commands
write text "cd /path/to/project && source venv/bin/activate && python manage.py runserver"

# OPTION D: Run multiple commands sequentially
write text "cd /path/to/project && git pull && npm install && npm start"

# OPTION E: Open a REPL or interactive tool
write text "cd /path/to/project && source venv/bin/activate && ipython"
```

### 2. Make Script Executable

```bash
chmod +x scripts/your_launcher.sh
```

### 3. Create the App Bundle

```bash
# Create app structure
mkdir -p "Your App.app/Contents/MacOS"
mkdir -p "Your App.app/Contents/Resources"

# Copy launcher script as executable
cp scripts/your_launcher.sh "Your App.app/Contents/MacOS/Your App"
chmod +x "Your App.app/Contents/MacOS/Your App"
```

### 4. Create Info.plist

Create `Your App.app/Contents/Info.plist`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleDevelopmentRegion</key>
    <string>en</string>
    <key>CFBundleExecutable</key>
    <string>Your App</string>
    <key>CFBundleIconFile</key>
    <string>AppIcon</string>
    <key>CFBundleIdentifier</key>
    <string>com.yourname.yourapp</string>
    <key>CFBundleInfoDictionaryVersion</key>
    <string>6.0</string>
    <key>CFBundleName</key>
    <string>Your App</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>CFBundleShortVersionString</key>
    <string>1.0</string>
    <key>CFBundleVersion</key>
    <string>1</string>
    <key>LSMinimumSystemVersion</key>
    <string>10.15</string>
    <key>CFBundleURLTypes</key>
    <array>
        <dict>
            <key>CFBundleURLName</key>
            <string>Your App Protocol</string>
            <key>CFBundleURLSchemes</key>
            <array>
                <string>yourscheme</string>
            </array>
            <key>CFBundleTypeRole</key>
            <string>Viewer</string>
        </dict>
    </array>
    <key>LSApplicationCategoryType</key>
    <string>public.app-category.productivity</string>
</dict>
</plist>
```

**Key fields to customize:**
- `CFBundleExecutable`: Name of your executable (matches filename in MacOS/)
- `CFBundleIdentifier`: Unique reverse-domain identifier (e.g., com.yourname.projectname)
- `CFBundleName`: Display name of the app
- `CFBundleURLSchemes`: Your custom URL scheme (e.g., "myproject")

### 5. Register the App

```bash
# Register with macOS Launch Services
/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -f "/path/to/Your App.app"
```

### 6. Test It

```bash
open "yourscheme://action"
```

## Common Use Cases

### 1. Development Server Launcher
```bash
# URL: devserver://start
write text "cd ~/projects/webapp && npm run dev"
```

### 2. Database Console
```bash
# URL: dbconsole://prod
write text "cd ~/projects/api && source venv/bin/activate && python manage.py dbshell --database=prod"
```

### 3. SSH Connection
```bash
# URL: sshto://staging
write text "ssh -i ~/.ssh/staging.pem user@staging.example.com"
```

### 4. Git Workflow
```bash
# URL: gitflow://sync
write text "cd ~/projects/repo && git fetch --all && git status"
```

### 5. Test Runner
```bash
# URL: runtests://unit
write text "cd ~/projects/app && source venv/bin/activate && pytest tests/unit -v"
```

### 6. Claude Code with Context
```bash
# URL: aihelp://debug
write text "cd ~/projects/app"
delay 0.5
write text "claude"
delay 3.0
write text "Please analyze the error logs in logs/latest.log and suggest fixes."
delay 0.2
tell application "System Events"
    keystroke return
end tell
```

## Advanced: Multiple Actions with URL Parameters

You can create a more sophisticated launcher that handles different actions:

```bash
#!/bin/bash
# Advanced launcher with URL parsing

# Get the URL (passed as first argument)
URL="$1"

# Extract action from URL (e.g., myproject://test -> "test")
ACTION="${URL##*://}"

osascript - "$ACTION" <<'EOF'
on run argv
    set actionName to item 1 of argv

    tell application "iTerm"
        activate
        delay 0.3

        if (count of windows) > 0 then
            tell current window
                create tab with default profile
            end tell
        else
            create window with default profile
        end if

        delay 0.3
        tell current session of current window
            write text "cd /path/to/project"
            delay 0.5

            -- Different actions based on URL
            if actionName is "test" then
                write text "npm test"
            else if actionName is "build" then
                write text "npm run build"
            else if actionName is "deploy" then
                write text "npm run deploy"
            else
                write text "echo 'Unknown action: " & actionName & "'"
            end if
        end tell
    end tell
end run
EOF
```

## Icon Creation (Optional)

Create a simple icon with Python/PIL:

```python
from PIL import Image, ImageDraw, ImageFont

# Create 1024x1024 image
size = 1024
img = Image.new('RGB', (size, size), color='#2E7D32')

# Add rounded corners
mask = Image.new('L', (size, size), 0)
draw = ImageDraw.Draw(mask)
draw.rounded_rectangle([0, 0, size, size], 180, fill=255)

output = Image.new('RGB', (size, size), color='#2E7D32')
output.paste(img, (0, 0), mask)

# Add text/symbol
draw = ImageDraw.Draw(output)
font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 240)
text = "YA"  # Your App initials
bbox = draw.textbbox((0, 0), text, font=font)
text_width = bbox[2] - bbox[0]
text_x = (size - text_width) // 2
text_y = (size - 300) // 2
draw.text((text_x, text_y), text, fill='white', font=font)

output.save("icon_1024.png")
```

Then convert to icns:
```bash
# Create iconset
mkdir AppIcon.iconset
sips -z 16 16 icon_1024.png --out AppIcon.iconset/icon_16x16.png
sips -z 32 32 icon_1024.png --out AppIcon.iconset/icon_16x16@2x.png
# ... (more sizes)

# Convert to icns
iconutil -c icns AppIcon.iconset -o "Your App.app/Contents/Resources/AppIcon.icns"
```

## Integration Ideas

### Browser Bookmarks
Create a bookmark with URL: `yourscheme://action`

### Alfred/Raycast
- Alfred: Create custom workflow with URL action
- Raycast: Create script command that opens URL

### Keyboard Maestro
Create macro that opens `yourscheme://action` with hotkey

### Shortcuts (macOS/iOS)
1. New Shortcut → Add "Open URL" action
2. Set URL to `yourscheme://action`
3. Add Siri phrase: "Launch my project"

### OmniFocus/Task Managers
Add custom URL as note or link in tasks

### Menu Bar App (BitBar/SwiftBar)
```bash
#!/bin/bash
echo "🚀 Quick Launch"
echo "---"
echo "Dev Server | href=devserver://start"
echo "Run Tests | href=runtests://all"
echo "Deploy | href=deploy://production"
```

## Troubleshooting

### URL Handler Not Working
```bash
# Re-register the app
/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -f "/path/to/Your App.app"

# Verify registration
/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -dump | grep -A 5 "yourscheme"
```

### Permissions Issues
- **Automation**: System Settings → Privacy & Security → Automation → Enable "Your App" to control iTerm
- **System Events**: Needed if using keystroke commands

### iTerm Not Activating
- Ensure iTerm2 is installed at `/Applications/iTerm.app`
- Try adding longer delays if commands execute too fast

### Commands Not Running
- Check your shell's PATH in iTerm preferences
- Use absolute paths for executables
- Source your shell profile if needed: `source ~/.zshrc`

### Claude Code Not Submitting
- Increase delay before keystroke (currently 3.0 seconds)
- Ensure System Events has accessibility permissions
- Try different delay values based on your system speed

## Quick Reference: Creating a New Launcher

**Tell Claude:**

```
Please create a custom URL launcher for my project:
- URL scheme: [yourscheme]
- Project directory: [/path/to/project]
- Action: [description of what it should do]

Use the pattern from CUSTOM_URL_LAUNCHER_GUIDE.md in this codebase.
```

**Claude will:**
1. Create the launcher script
2. Create the app bundle structure
3. Generate Info.plist with your URL scheme
4. Register the app
5. Provide test command

## Example Prompts for Claude

**"Create a URL launcher that opens my Django project's admin panel in development"**

**"I need a URL scheme that SSH's into my production server and tails the error logs"**

**"Make a launcher that opens Claude Code in my project directory and asks it to review uncommitted git changes"**

**"Create a URL that activates my Python venv, runs migrations, and starts the dev server"**

## Security Considerations

- URL handlers run shell commands - only create them for trusted purposes
- Be careful with credentials or sensitive paths in scripts
- Consider adding confirmation dialogs for destructive actions
- Keep URL schemes unique to avoid conflicts

## Maintenance

When you update the launcher:
```bash
# 1. Edit the script
vim scripts/your_launcher.sh

# 2. Copy to app bundle
cp scripts/your_launcher.sh "Your App.app/Contents/MacOS/Your App"
chmod +x "Your App.app/Contents/MacOS/Your App"

# 3. Re-register (only needed if Info.plist changed)
/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -f "/path/to/Your App.app"
```

---

This pattern gives you instant access to any project workflow from anywhere on your Mac. Just click a link!
