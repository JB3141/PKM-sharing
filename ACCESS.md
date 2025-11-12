# Accessing Your PKM Content

Complete guide to querying, reading, and accessing your Personal Knowledge
Management system from various tools and workflows.

**Last Updated:** 2024-11-12

---

## Overview

Your PKM content is stored as **plain markdown files** with YAML frontmatter,
making it accessible from virtually any tool:

- **Command Line:** `pkm` CLI tool with access tracking
- **Text Editors:** VS Code, Vim, Emacs, Obsidian, etc.
- **Spotlight/mdfind:** macOS system-wide search
- **Grep/Ripgrep:** Fast content search across all files
- **Git:** Full version history and collaboration
- **Claude Code:** AI-powered queries and analysis
- **MCP Servers:** Programmatic access (future)

**Key Principle:**
Plain text files mean **you're never locked in**. Any tool that can read
markdown can access your knowledge base.

---

## Quick Reference

```bash
# Search for content
pkm query "machine learning"
pkm q "neural networks"

# Read specific file
pkm read articles/some-article.md
pkm r articles/some-article.md

# Read without logging (quick checks)
pkm cat articles/some-article.md
pkm c articles/some-article.md

# View access statistics
pkm stats
pkm recent 20
pkm top 10

# List all content by type
pkm list
pkm list articles
pkm ls podcasts

# Sync all sources
pkm sync
```

---

## PKM CLI Tool

The primary interface for daily use with built-in access tracking.

### Installation

Already installed to `~/.local/bin/pkm` (added to PATH).

```bash
# Verify installation
which pkm
# Should output: /Users/jonathan/.local/bin/pkm

# Check version
pkm help
```

### Commands

#### `pkm query <term>` (alias: `q`)

Search for files containing term in filename or frontmatter.

```bash
# Basic search
pkm query productivity

# Multi-word search
pkm query "deep learning"

# Interactive selection
pkm q neural networks
# Shows numbered list:
#  1. Understanding Neural Networks [article] (2024-03-15)
#  2. Deep Neural Networks Explained [video] (2024-04-20)
# Type number to read, or press Enter to exit
```

**What It Searches:**
- Filenames (case-insensitive)
- Title field in frontmatter
- Tags in frontmatter
- Type, source, author fields

**What It Logs:**
If you select a file to read, logs as `query_type: "search"` with the search
term preserved.

**Output:**
Color-coded display showing:
- Title (bold blue)
- Type (yellow badge: [article], [podcast], [video], [bookmark])
- Date (gray)
- Matching highlights

#### `pkm read <file>` (alias: `r`)

Read file content with access logging.

```bash
# Read by full path
pkm read articles/how-to-build-a-second-brain-6f8266d5.md

# Read by partial path (relative to PKM root)
pkm r articles/how-to-build-6f8266d5.md

# Automatically uses pager for long files (>50 lines)
pkm read podcasts/long-episode.md
```

**What It Does:**
1. Logs access to `.metadata/access.log`
2. Displays full file content
3. Uses `less -R` pager for long files (preserves colors)
4. Returns to shell when done

**Access Log Entry:**
```json
{
  "timestamp": "2024-11-12T10:30:00+00:00",
  "file": "articles/how-to-build-a-second-brain-6f8266d5.md",
  "query_type": "direct",
  "source": "cli"
}
```

#### `pkm cat <file>` (alias: `c`)

Read file WITHOUT logging (for quick checks).

```bash
# Quick peek without affecting access stats
pkm cat articles/some-article.md
pkm c podcasts/episode.md

# Use when you don't want to "count" this access
# Good for: debugging, quick reference, checking frontmatter
```

**When To Use:**
- Checking file format
- Quick reference lookup
- Testing/debugging
- You'll immediately read it again with `pkm read`

#### `pkm stats`

View aggregate access statistics.

```bash
pkm stats

# Output:
# ===============================================
# PKM Access Statistics
# ===============================================
#
# Total accesses: 347
# Unique files accessed: 52
# Date range: 2024-11-01 to 2024-11-12
#
# Most accessed types:
#   articles: 189 accesses
#   podcasts: 87 accesses
#   videos: 45 accesses
#   bookmarks: 26 accesses
#
# Most common query types:
#   search: 156 accesses
#   direct: 98 accesses
#   browse: 93 accesses
```

#### `pkm recent [N]`

Show N most recently accessed files (default: 20).

```bash
# Last 20 accesses
pkm recent

# Last 50 accesses
pkm recent 50

# Output:
# Recent Accesses:
# ───────────────────────────────────────────────
# 2024-11-12 10:30  [article]  How to Build a Second Brain
# 2024-11-12 09:15  [podcast]  Huberman Lab Ep 50
# 2024-11-12 08:45  [video]    Lex Fridman - Josh Waitzkin
# ...
```

**Use Cases:**
- Resume reading from where you left off
- Review what you accessed during a work session
- Find that article you read yesterday but forgot to bookmark

#### `pkm top [N]`

Show N most frequently accessed files (default: 20).

```bash
# Top 20 most accessed
pkm top

# Top 50 most accessed
pkm top 50

# Output:
# Top Accessed Files:
# ───────────────────────────────────────────────
# 47 accesses  [article]  How to Take Smart Notes
# 32 accesses  [article]  Building a Second Brain
# 28 accesses  [podcast]  Huberman Lab - Sleep
# 19 accesses  [video]    Lex Fridman - Naval Ravikant
# ...
```

**Use Cases:**
- Identify your "intellectual core" - what you reference most
- Find canonical resources on topics
- Discover patterns in your knowledge work
- Prioritize content for review/refinement

#### `pkm list [type]` (alias: `ls`)

List all files, optionally filtered by type.

```bash
# List everything
pkm list

# List by type
pkm list articles
pkm ls podcasts
pkm ls videos
pkm ls bookmarks

# Output shows:
# - Filename
# - Title from frontmatter
# - Date (published or imported)
# - Access count (if any)
```

#### `pkm sync`

Run all sync scripts sequentially.

```bash
pkm sync

# Runs:
# 1. sync_readwise.py (articles)
# 2. sync_podcasts.py (podcasts/audiobooks)
# 3. sync_youtube.py (videos)
# 4. sync_raindrop.py (bookmarks)

# Shows progress and summary for each source
# Sends macOS notification on completion
```

**Equivalent to:**
```bash
python3 scripts/sync_readwise.py && \
python3 scripts/sync_podcasts.py && \
python3 scripts/sync_youtube.py && \
python3 scripts/sync_raindrop.py
```

---

## Direct File Access

### File System Structure

```
/Users/jonathan/Code/PKM/
├── articles/       # Readwise Reader articles
├── podcasts/       # Snipd transcripts
├── videos/         # YouTube transcripts
├── bookmarks/      # Raindrop.io bookmarks
├── books/          # Kindle highlights (manual)
├── papers/         # Academic papers (future)
└── .metadata/      # Sync state, logs, access tracking
```

### Reading Files Directly

```bash
# Navigate to PKM directory
cd ~/Code/PKM

# List files
ls articles/
ls -lt articles/  # Sort by modification time

# Read with cat
cat articles/how-to-build-a-second-brain-6f8266d5.md

# Read with less (scrolling)
less articles/long-article.md

# Open in editor
vim articles/some-article.md
code articles/some-article.md
open -a "Obsidian" articles/some-article.md
```

**Note:** Direct reading doesn't log access. Use `pkm read` if you want
tracking.

---

## Grep / Ripgrep Search

Fast content search across all markdown files.

### Using Ripgrep (rg)

```bash
# Install ripgrep (if not already installed)
brew install ripgrep

# Search all files for term
rg "neural networks" ~/Code/PKM

# Search specific directory
rg "machine learning" ~/Code/PKM/articles/

# Case-insensitive search
rg -i "PRODUCTIVITY" ~/Code/PKM

# Search only in frontmatter
rg "^author:" ~/Code/PKM/articles/

# Show filenames only (no content)
rg -l "deep learning" ~/Code/PKM

# Show context (3 lines before/after match)
rg -C 3 "zettelkasten" ~/Code/PKM
```

### Using Standard Grep

```bash
# Search all markdown files
grep -r "machine learning" ~/Code/PKM/*.md

# Case-insensitive
grep -ri "productivity" ~/Code/PKM/

# Show filenames only
grep -rl "neural networks" ~/Code/PKM/

# Search with context
grep -C 5 "zettelkasten" ~/Code/PKM/articles/*.md
```

### Advanced Patterns

```bash
# Find all articles by specific author
rg "^author: Tiago Forte" ~/Code/PKM/articles/

# Find all podcasts from specific show
rg "^show_name: Huberman Lab" ~/Code/PKM/podcasts/

# Find all content with specific tag
rg "tags:.*productivity" ~/Code/PKM/

# Find articles imported in last 7 days
rg "imported_date: 2024-11-0[5-9]" ~/Code/PKM/

# Find all highlights (blockquotes)
rg "^> " ~/Code/PKM/

# Find files with reading_progress < 100
rg "reading_progress: [0-9]{1,2}$" ~/Code/PKM/articles/
```

---

## macOS Spotlight / mdfind

System-wide search using macOS indexing.

### Using Spotlight GUI

1. Press `⌘ + Space`
2. Type: `kind:markdown "your search term"`
3. Filter results to show only files in PKM directory

### Using mdfind (Spotlight CLI)

```bash
# Search PKM content via Spotlight
mdfind -onlyin ~/Code/PKM "machine learning"

# Search only markdown files
mdfind -onlyin ~/Code/PKM 'kMDItemFSName == "*.md" && kMDItemTextContent == "*neural*"'

# Find files modified in last week
mdfind -onlyin ~/Code/PKM 'kMDItemFSContentChangeDate >= $time.now(-7d)'

# Find large files (>100KB)
mdfind -onlyin ~/Code/PKM 'kMDItemFSSize > 100000'
```

**Limitations:**
- Spotlight only indexes file content, not frontmatter structure
- May have slight delay before new files appear
- Less precise than grep for YAML field queries

---

## Text Editors

### VS Code

**Open PKM as Workspace:**
```bash
code ~/Code/PKM
```

**Search:**
- `⌘ + Shift + F` - Search all files
- Supports regex, case-sensitive, whole word matching
- Shows results grouped by file with preview

**Recommended Extensions:**
- **Markdown All in One** - Preview, TOC, shortcuts
- **YAML** - Syntax highlighting for frontmatter
- **Foam** - Backlinks and graph view (if desired)

**Settings:**
```json
// .vscode/settings.json
{
  "files.exclude": {
    ".metadata/sync-logs/": true,
    "venv/": true
  },
  "search.exclude": {
    ".metadata/": true,
    "venv/": true
  }
}
```

### Vim

**Open Files:**
```bash
vim ~/Code/PKM/articles/some-article.md
```

**Search Within File:**
- `/search term` - Forward search
- `?search term` - Backward search
- `n` - Next match
- `N` - Previous match

**Search Across Files:**
```vim
:vimgrep /neural networks/ ~/Code/PKM/**/*.md
:copen  " Open quickfix list with results
```

**Recommended Plugins:**
- **vim-markdown** - Syntax highlighting and folding
- **fzf.vim** - Fuzzy file and content search
- **vim-wiki** - Wiki-style navigation (optional)

### Obsidian

Obsidian can open the PKM directory as a vault:

1. Open Obsidian
2. "Open folder as vault"
3. Select `/Users/jonathan/Code/PKM`

**Benefits:**
- Graph view of connections
- Backlinks panel
- Tag explorer
- Quick switcher (`⌘ + O`)

**Limitations:**
- Doesn't understand access tracking
- May create `.obsidian/` folder (add to `.gitignore`)
- Not required for daily use - PKM works fine without it

---

## Claude Code Queries

Use Claude Code for AI-powered analysis and queries.

### Starting Claude Code

```bash
cd ~/Code/PKM
claude
```

### Example Queries

```
"Find all articles about machine learning and summarize the key themes"

"What podcasts mention the Zettelkasten method?"

"Show me my top 10 most accessed articles and explain why they might be important"

"Find videos about productivity that I haven't accessed yet"

"Compare the key ideas in these two articles: [article1] and [article2]"

"Create a reading list of articles tagged 'deep-learning' sorted by word count"

"What are the common themes across my most-accessed content?"
```

### Access Pattern Analysis

```
"Analyze my access.log and tell me:
- What times of day I read most
- What content types I prefer
- What topics I revisit most often"

"Show me articles I accessed once but never returned to - might be candidates for archiving"

"Find content I saved but never read (access_count = 0 or missing)"
```

---

## Access Tracking System

Every time you read content via `pkm read` or `pkm query`, an access event
is logged to `.metadata/access.log`.

### Why Track Access?

1. **Discover Your Intellectual Core**
   The content you reference most reveals what truly matters to you, not
   what you think should matter.

2. **Surface Forgotten Gems**
   Files with high access counts are your canonical resources worth
   refining and expanding.

3. **Identify Dead Weight**
   Content saved but never accessed may be safe to archive or delete.

4. **Enable Smart Queries**
   Access patterns enable queries like "show me what I was reading when I
   worked on project X" or "resurface content related to my current work."

5. **Compound Knowledge Work**
   Like compound interest, repeatedly engaging with core ideas creates
   exponential returns. Access tracking reveals which ideas are
   compounding.

### Log Format

Append-only NDJSON (Newline Delimited JSON) for speed (<1ms overhead):

```json
{"timestamp": "2024-11-12T10:30:00+00:00", "file": "articles/some-article.md", "query_type": "direct", "source": "cli"}
{"timestamp": "2024-11-12T10:35:00+00:00", "file": "podcasts/episode.md", "query_type": "search", "source": "cli", "query": "neural networks"}
```

**Fields:**
- `timestamp` - ISO 8601 UTC timestamp
- `file` - Relative path from PKM root
- `query_type` - How file was accessed:
  - `direct` - Opened by path
  - `search` - Found via search query
  - `browse` - Browsing file list
  - `related` - Via related content suggestions
- `source` - Tool that logged access (currently `cli`)
- `query` - Search term (only for query_type="search")

### Querying Access Logs

**Via PKM CLI:**
```bash
pkm stats           # Aggregate statistics
pkm recent 20       # Recent accesses
pkm top 10          # Most accessed files
```

**Via Python Module:**
```python
# In scripts or notebooks
from scripts.access_logger import (
    get_recent_accesses,
    get_top_accessed_files,
    get_access_stats,
    get_file_access_count,
    get_file_last_accessed
)

# Get recent accesses
recent = get_recent_accesses(limit=10)
for entry in recent:
    print(f"{entry['timestamp']}: {entry['file']}")

# Get most accessed
top = get_top_accessed_files(limit=5)
for file_path, count in top:
    print(f"{count:3d} accesses: {file_path}")

# Get stats for specific file
count = get_file_access_count("articles/some-article.md")
last = get_file_last_accessed("articles/some-article.md")
print(f"Accessed {count} times, last on {last}")
```

**Direct Log Parsing:**
```bash
# Count total accesses
wc -l .metadata/access.log

# Show recent accesses (last 10)
tail -10 .metadata/access.log | jq .

# Find all accesses for specific file
grep "some-article.md" .metadata/access.log | jq .

# Count accesses by type
jq -r '.query_type' .metadata/access.log | sort | uniq -c

# Most accessed files
jq -r '.file' .metadata/access.log | sort | uniq -c | sort -rn | head -20
```

### Aggregating to Frontmatter

Run weekly to update file metadata:

```bash
# Show what would change
python3 scripts/aggregate_access.py --dry-run

# Show summary stats only
python3 scripts/aggregate_access.py --stats

# Actually update files
python3 scripts/aggregate_access.py
```

This adds/updates these fields in frontmatter:
```yaml
access_count: 5
last_accessed: 2024-11-12T10:30:00+00:00
```

**Benefits:**
- Access stats visible in file itself
- Can query files by access_count: `rg "^access_count: [0-9]{2,}" ~/Code/PKM`
- Survives log rotation/archival
- No need to parse log for basic stats

---

## Programmatic Access (Future)

### MCP Servers

**Planned (Phase 6):**
- MCP server exposing PKM content to Claude and other tools
- RESTful API for external applications
- WebSocket interface for real-time queries

**Possible Use Cases:**
- Voice assistant integration ("What did I learn about X?")
- Browser extension (highlight text → find related PKM content)
- Mobile app for on-the-go access
- Roam/Notion-style graph view

### Python API

Create a Python package for programmatic access:

```python
# Future API (not yet implemented)
from pkm import PKM

pkm = PKM("/Users/jonathan/Code/PKM")

# Query
results = pkm.search("machine learning", types=["article", "video"])
for result in results:
    print(f"{result.title} ({result.type})")

# Access tracking
article = pkm.get("articles/some-article.md")
article.log_access(query_type="api", source="python-script")

# Access stats
stats = article.get_access_stats()
print(f"Accessed {stats.count} times, last on {stats.last_accessed}")

# Relationships
related = article.find_related(limit=5)
for rel in related:
    print(f"Related: {rel.title} (similarity: {rel.score})")
```

---

## Best Practices

### Daily Workflow

1. **Morning Review:**
   ```bash
   pkm recent 10    # What did I read yesterday?
   pkm sync         # Get new content
   ```

2. **During Work:**
   ```bash
   pkm query "topic I'm working on"
   pkm read articles/relevant-article.md
   ```

3. **Weekly Review:**
   ```bash
   pkm top 20       # What are my core resources?
   pkm stats        # Am I engaging with my knowledge base?
   python3 scripts/aggregate_access.py  # Update metadata
   ```

### Search Strategies

**Broad → Narrow:**
1. Start with `pkm query broad-topic`
2. Scan numbered list for relevant files
3. Read selected file with `pkm read`

**Recent First:**
1. Check `pkm recent` - might have already found it
2. If not, search with `pkm query`

**By Type:**
1. Know what format you want? `pkm list articles`
2. Or combine: `pkm query term` + filter by [type] badge

**Follow Rabbit Holes:**
- Read article → note interesting author
- Search: `rg "^author: Author Name" ~/Code/PKM`
- Discover more content by same author

### Access Tracking Hygiene

**Do Log:**
- Reading for work/research
- Reference lookups during projects
- Reviewing during weekly process

**Don't Log (use `pkm cat`):**
- Checking file format
- Quick syntax verification
- Testing scripts
- Debugging

**Why?**
Access logs should reflect genuine intellectual engagement, not technical
operations. This keeps stats meaningful.

---

## Troubleshooting

### "Command not found: pkm"

**Fix:**
```bash
# Check if ~/.local/bin is in PATH
echo $PATH | grep ".local/bin"

# If not, add to ~/.zshrc (or ~/.bashrc):
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc

# Verify installation
ls -la ~/.local/bin/pkm
```

### Slow Search Performance

**Symptom:** `pkm query` takes >1 second

**Causes:**
- Large number of files (>10,000)
- Very long files (>100,000 lines)
- Slow disk (network drive, encrypted volume)

**Fixes:**
```bash
# Use ripgrep directly (faster)
rg "search term" ~/Code/PKM

# Index with Spotlight for instant results
mdfind -onlyin ~/Code/PKM "search term"

# Consider splitting into multiple PKM directories by year
```

### Access Log Growing Large

**Symptom:** `.metadata/access.log` is >10MB

**Fix:**
```bash
# Aggregate to frontmatter
python3 scripts/aggregate_access.py

# Archive old logs
cd .metadata
mkdir -p access-archive
mv access.log access-archive/access-$(date +%Y-%m).log
touch access.log

# (Access counts preserved in frontmatter)
```

### Files Not Showing in Search

**Causes:**
1. File not yet synced
2. Search term doesn't match filename/frontmatter
3. File in wrong directory

**Debug:**
```bash
# Check file exists
ls ~/Code/PKM/articles/ | grep "search-term"

# Check frontmatter
head -20 ~/Code/PKM/articles/suspected-file.md

# Search full content (not just frontmatter)
rg "search term" ~/Code/PKM/articles/suspected-file.md
```

---

## Related Documentation

- **SYNC.md** - How to sync content from external sources
- **SCHEMA.md** - Frontmatter field specifications
- **QUERIES.md** - Example queries and search patterns
- **ACCESS_TRACKING.md** - Deep dive on access logging system
- **PROGRESS.md** - Project roadmap and status

---

## Integration Ideas (Future)

### Alfred Workflow

```
Trigger: pkm {query}
→ Search PKM files
→ Show results in Alfred
→ Action: Open in editor, log access, or preview
```

### Keyboard Maestro

```
Hotkey: ⌃⌥⌘K
→ Get selected text
→ Run: pkm query "{selected text}"
→ Display results in floating window
```

### Raycast Extension

```
Command: Search PKM
→ Interactive search with preview
→ Actions: Read, Copy Path, Open in Editor
```

### iOS Shortcuts

```
Shortcut: PKM Search
→ Prompt for search term
→ SSH to Mac and run: pkm query "term"
→ Parse results and display
→ Option to view full file
```

---

## Questions?

For detailed technical documentation:
- **Access tracking implementation:** `ACCESS_TRACKING.md`
- **Search patterns and examples:** `QUERIES.md`
- **File format specification:** `SCHEMA.md`

For usage help:
```bash
pkm help
```
