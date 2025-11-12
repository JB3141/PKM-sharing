#!/bin/bash
# URL Launcher Template
# Copy this file and customize for your needs

# CUSTOMIZE THESE:
# URL_SCHEME="myproject"          # Will create myproject://action URLs
# PROJECT_DIR="/path/to/project"  # Where to navigate
# ACTION="what to do"             # What command to run

osascript <<'EOF'
tell application "iTerm"
    activate
    delay 0.3

    -- Open new tab if window exists, otherwise new window
    if (count of windows) > 0 then
        tell current window
            create tab with default profile
        end tell
    else
        create window with default profile
    end if

    delay 0.3
    tell current session of current window
        -- STEP 1: Navigate to your project
        write text "cd /path/to/your/project"
        delay 0.5

        -- STEP 2: Choose ONE of these options:

        -- OPTION A: Run shell commands directly
        -- write text "npm run dev"

        -- OPTION B: Activate venv and run Python
        -- write text "source venv/bin/activate && python manage.py runserver"

        -- OPTION C: Launch Claude Code with instructions
        write text "claude"
        delay 3.0
        write text "Your instruction for Claude here"
    end tell

    -- STEP 3: Auto-submit (if using Claude)
    delay 0.2
    tell application "System Events"
        keystroke return
    end tell
end tell
EOF
