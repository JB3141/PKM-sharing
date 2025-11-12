# Quick Prompt for Claude

Copy and paste this into any Claude conversation to create a custom URL launcher:

---

**I want to create a macOS URL launcher that opens iTerm2 with specific commands.**

**Pattern:**
- Custom URL scheme (e.g., `myproject://action`) that I can click from anywhere
- Opens iTerm2 in a new tab (or new window if none open)
- Navigates to a specific directory
- Either runs shell commands OR launches Claude Code with pre-filled instructions

**For this project:**
- URL scheme: `[YOUR_SCHEME_NAME]` (e.g., "deploy", "devserver", "aihelp")
- Project directory: `[ABSOLUTE_PATH]` (e.g., "/Users/me/projects/myapp")
- Action: `[WHAT_IT_SHOULD_DO]`
  - Examples:
    - "Run npm run dev"
    - "Activate Python venv and run tests"
    - "Launch Claude and ask it to review git diff"
    - "SSH into production and tail logs"

**Please create:**
1. Shell script (`scripts/[name]_launcher.sh`) with iTerm2 automation
2. App bundle (`[Name].app/`) with proper structure
3. Info.plist with URL scheme registration
4. Instructions to register and test

**Requirements:**
- Use `System Events` keystroke for auto-submitting Claude prompts
- Check for existing iTerm windows (new tab vs new window)
- Add appropriate delays for Claude to load (3 seconds)
- Make all files executable

**Example from my PKM project:**
```bash
# URL: pkmsync://sync
# Opens iTerm → cd to PKM dir → launches Claude → auto-submits:
# "Please run sync_readwise.py, sync_podcasts.py, and sync_youtube.py
#  sequentially using python3. Show me a summary of what was synced."
```

---

**Optional additions:**
- Create app icon (specify color and text/symbol)
- Handle multiple actions with URL parameters
- Add confirmation dialogs for destructive actions

