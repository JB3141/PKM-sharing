on open location this_URL
	-- Handler for pkmsync:// URLs
	-- Launches iTerm2 in PKM directory and runs Claude Code sync

	try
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
				write text "cd /Users/jonathan/Code/PKM"
				delay 0.5
				write text "claude"
				delay 5.0
				write text "Please run the following sync scripts sequentially: sync_readwise.py, sync_kindle.py, sync_podcasts.py, sync_youtube.py, sync_twitter_bookmarks.py, sync_raindrop.py, sync_apple_notes.py, and sync_voice_memos.py. The Twitter sync will open Chrome to the bookmarks page and wait for you to export - just follow the on-screen instructions. Show me a summary of what was synced from each source, grouped by source then entry then highlights."
				delay 0.3
				-- Send return key to execute the prompt
				write text ""
			end tell
		end tell
	on error errMsg
		display dialog "PKM Sync Error: " & errMsg buttons {"OK"} default button "OK" with icon caution
	end try

	-- Keep app alive briefly to ensure commands complete
	delay 1
end open location

-- Also handle direct app launch (double-click)
on run
	try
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
				write text "cd /Users/jonathan/Code/PKM"
				delay 0.5
				write text "claude"
				delay 5.0
				write text "Please run the following sync scripts sequentially: sync_readwise.py, sync_kindle.py, sync_podcasts.py, sync_youtube.py, sync_twitter_bookmarks.py, sync_raindrop.py, sync_apple_notes.py, and sync_voice_memos.py. The Twitter sync will open Chrome to the bookmarks page and wait for you to export - just follow the on-screen instructions. Show me a summary of what was synced from each source, grouped by source then entry then highlights."
				delay 0.3
				-- Send return key to execute the prompt
				write text ""
			end tell
		end tell
	on error errMsg
		display dialog "PKM Sync Error: " & errMsg buttons {"OK"} default button "OK" with icon caution
	end try

	delay 1
end run
