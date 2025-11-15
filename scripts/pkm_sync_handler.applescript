on open location this_URL
	-- Handler for pkmsync:// URLs
	-- Launches iTerm2 in PKM directory and runs Claude Code sync

	-- CONFIGURATION: Update this path to your PKM directory
	set pkmDirectory to (system attribute "HOME") & "/Code/PKM"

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
				write text "cd " & quoted form of pkmDirectory
				delay 0.5
				write text "claude"
				delay 5.0
				write text "Run sync scripts in TWO PHASES: PHASE 1 - Start ALL in PARALLEL (background): python3 scripts/sync_readwise.py, python3 scripts/sync_kindle.py, python3 scripts/sync_podcasts.py, python3 scripts/sync_youtube.py, python3 scripts/sync_apple_notes.py, python3 scripts/sync_voice_memos.py, python3 scripts/sync_twitter_bookmarks.py (opens Chrome for manual export). Wait for ALL Phase 1 to complete. PHASE 2 - Run after Phase 1: python3 scripts/sync_raindrop.py (depends on Twitter completion). Show consolidated summary grouped by source → entry → highlights."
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
	-- CONFIGURATION: Update this path to your PKM directory
	set pkmDirectory to (system attribute "HOME") & "/Code/PKM"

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
				write text "cd " & quoted form of pkmDirectory
				delay 0.5
				write text "claude"
				delay 5.0
				write text "Run sync scripts in TWO PHASES: PHASE 1 - Start ALL in PARALLEL (background): python3 scripts/sync_readwise.py, python3 scripts/sync_kindle.py, python3 scripts/sync_podcasts.py, python3 scripts/sync_youtube.py, python3 scripts/sync_apple_notes.py, python3 scripts/sync_voice_memos.py, python3 scripts/sync_twitter_bookmarks.py (opens Chrome for manual export). Wait for ALL Phase 1 to complete. PHASE 2 - Run after Phase 1: python3 scripts/sync_raindrop.py (depends on Twitter completion). Show consolidated summary grouped by source → entry → highlights."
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
