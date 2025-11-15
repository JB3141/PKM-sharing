#!/bin/bash
# PKM Sync launcher - handles pkmsync:// URLs

# CONFIGURATION: Update this path to your PKM directory
PKM_DIR="$HOME/Code/PKM"

# Launch iTerm2 and run sync scripts
osascript <<EOF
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
        write text "cd $PKM_DIR"
        delay 0.5
        write text "claude"
        delay 3.0
        -- Send the sync request to Claude
        write text "Please run sync_readwise.py, sync_podcasts.py, sync_youtube.py, and sync_twitter_bookmarks.py sequentially using python3. Show me a summary of what was synced from each source."
    end tell
    -- Press Enter to submit using System Events
    delay 0.2
    tell application "System Events"
        keystroke return
    end tell
end tell
EOF
