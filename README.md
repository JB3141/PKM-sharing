# Personal Knowledge Management System

A comprehensive, future-proof system for capturing and accessing everything you read: articles, books, podcasts, papers. Built on plain markdown files with full-text storage, designed for AI-first querying while remaining completely tool-agnostic and portable.

## Philosophy

**Data-first, tool-agnostic.** Your knowledge lives in plain markdown files under git version control. Access it through Claude Code, Claude Desktop, any AI tool, or any text editor. The files are the system - tools are just windows into your data.

**Full text, not summaries.** Every article, book highlight, podcast transcript stored with complete text. No dependency on URLs that die or services that shut down. Everything searchable, everything greppable, everything yours.

**Effortless capture.** Auto-sync from Readwise Reader (articles), Kindle (books), Snipd (podcasts). Read naturally, highlights flow into your system automatically.

## What This Captures

- **Articles**: Full text + highlights from Readwise Reader
- **Books**: Highlights from Kindle + full text (EPUB/MOBI/PDF) in library
- **Podcasts**: Transcripts with timestamps + clips from Snipd
- **Papers**: PDFs + your annotations
- **Voice notes**: Real-time thoughts while reading (via iOS shortcut)

## Directory Structure

```
PKM/
├── articles/           # Web articles (full text + highlights)
│   └── title-slug-hash1234.md
├── books/              # Book highlights + notes (.md files)
│   └── book-title-hash5678.md
├── library/            # Full book files (EPUB, MOBI, PDF, any format)
│   └── book-title-hash5678.epub
├── podcasts/           # Podcast transcripts + clips
│   └── episode-title-hash9abc.md
├── papers/             # Academic papers + notes
│   ├── paper-title-hashdef0.md
│   └── paper-title-hashdef0.pdf
├── inbox/              # Temporary incoming notes
├── imports/            # Source files for import
│   ├── kindle/         # My Clippings.txt
│   └── snipd/exports/
├── scripts/            # Automation
├── .metadata/          # System files
│   ├── access.log      # Query tracking
│   ├── sync-state.json # Last sync timestamps
│   └── url-to-filename.json  # Deduplication
└── .git/               # Version control
```

## File Format

Every file is markdown with YAML frontmatter:

```markdown
---
title: "The Revolt of the Public"
author: "Martin Gurri"
type: article              # article|book|podcast|paper
source_publication: "Stripe Press"
source_url: "https://..."
date_published: 2014-01-01
date_saved: 2024-03-20
date_read: 2024-03-21
tags: [democracy, institutions, public-opinion]
word_count: 3500
rating: 5
full_text_file: "library/revolt-public-a3f2b1c8.epub"  # for books
access_count: 47           # auto-tracked
last_accessed: 2024-11-12
---

# The Revolt of the Public

**Author:** Martin Gurri
**Source:** Stripe Press

## Full Text

[Complete article text here...]

## My Highlights

**Highlighted: 2024-03-21 10:30**
> The actual highlighted text

My note: This connects to [[singapore-story-1a2b3c4d.md]]

---

## Related
- [[in-europes-shadow-5e6f7g8h.md]] - Similar themes
```

See [SCHEMA.md](SCHEMA.md) for complete metadata specification.

## How to Query

### From Claude Code (Terminal)
```bash
cd ~/Code/PKM
claude

You: "What did I read about Singapore?"
You: "Show my notes on the Gurri book"
You: "What have I been thinking about lately?"
You: "What are my most referenced sources?"
```

Claude uses ripgrep to find matching files (instant, 0 tokens), then reads only those files to answer.

### From Claude Desktop
```
File → Open Project → ~/Code/PKM
```

Full context available for deep analysis, cross-referencing, pattern discovery.

### From Command Line
```bash
# Search everything
rg "institutional legitimacy" .

# Find by author
rg "^author: Martin Gurri" .

# What did I read in March?
rg "^date_read: 2024-03" .

# List high-rated content
rg "^rating: [45]" .
```

See [QUERIES.md](QUERIES.md) for more examples.

## Setup

### Prerequisites
- Python 3
- Git
- Readwise Reader account (for article sync)
- Optional: Kindle, Snipd, Calibre

### Initial Setup

```bash
# Clone if from GitHub, or initialize locally
cd ~/Code/PKM

# Install dependencies
pip3 install -r requirements.txt

# Run initial sync (manual)
python3 scripts/sync_readwise.py

# Copy Kindle highlights if available
cp /Volumes/Kindle/documents/My\ Clippings.txt imports/kindle/
python3 scripts/import_kindle.py
```

### GitHub Backup

1. Install [GitHub Desktop](https://desktop.github.com)
2. File → New Repository from existing folder
3. Choose ~/Code/PKM
4. Make private
5. Publish

Your entire library now backed up and version controlled.

## How It Works

### Article Collection (Readwise Reader)
1. Save articles in Readwise Reader as you browse
2. Daily auto-sync pulls full text via Reader API
3. Stored as markdown with highlights in `articles/`

### Book Collection (Kindle + Calibre)
1. Read on Kindle, highlights auto-synced
2. Weekly: plug in Kindle, copy My Clippings.txt
3. Import script matches to books in your Calibre library
4. Full EPUB stored in `library/`, highlights in `books/`

### Podcast Collection (Snipd)
1. Create clips in Snipd while listening
2. Snipd → Readwise integration syncs clips
3. Daily auto-sync pulls transcripts with timestamps

### Voice Notes (Reading Sessions)
1. Press iPhone Action Button → opens web interface
2. Speak thoughts while reading, auto-transcribed
3. Notes saved to inbox, merged into book files

## Automation

All syncing happens automatically via scheduled script:

```bash
# Daily at 2am (launchd/cron)
- Sync Readwise Reader (new articles)
- Sync Snipd clips (new podcasts)
- Import Kindle highlights (if present)
- Git commit changes
- Update access statistics
```

See [SYNC.md](SYNC.md) for details.

## Access Tracking

Every time Claude reads a file to answer your query, it's logged:
```
2024-11-12T10:30:15Z | revolt-of-the-public-a3f2b1c8.md | theme-search:democracy
```

Weekly aggregation updates frontmatter:
```yaml
access_count: 47
last_accessed: 2024-11-12T10:30:15Z
access_by_month:
  2024-11: 12
  2024-10: 15
```

Ask: "What are my most referenced sources?" to see your intellectual core.

## Why This Design?

**Markdown + Git:**
- Readable forever, any tool, any AI
- Version controlled - see your evolution
- Portable - clone anywhere
- No vendor lock-in

**Full text storage:**
- Links die, paywalls change
- Context matters for highlights
- Greppable across everything
- Storage is tiny (~1-2GB lifetime)

**Collision-proof naming:**
- `title-slug-hash1234.md` format
- Hash from URL/ISBN (same article = same filename)
- No duplicates, stable names

**Tool-agnostic querying:**
- Claude Code (quick queries)
- Claude Desktop (deep analysis)
- OpenAI/Gemini/future tools (same files)
- Any text editor or grep

**Auto-sync:**
- Read naturally, system captures automatically
- No manual steps, no friction
- Git commits track your timeline

## Storage Reality

- 1,000 books (full EPUB): ~600MB
- 5,000 articles (full text): ~150MB
- 500 podcasts (transcripts): ~50MB
- **Total: ~1GB** for a lifetime of reading

Completely feasible, forever.

## Voice Notes (Legacy Feature)

The original voice notes system is still available:

```bash
# Start Flask server
python3 scripts/web_server.py

# Open on iPhone: http://mac-ip:5000/session
# Speak while reading, notes auto-saved
```

See original README sections in git history for full docs.

## Documentation

- [README.md](README.md) - This file (system overview)
- [SCHEMA.md](SCHEMA.md) - Metadata fields specification
- [QUERIES.md](QUERIES.md) - Example queries and usage
- [SYNC.md](SYNC.md) - How syncing works, troubleshooting
- [ACCESS.md](ACCESS.md) - How to access from different tools
- [PROGRESS.md](PROGRESS.md) - Implementation progress tracker

## Progress

See [PROGRESS.md](PROGRESS.md) for current implementation status.

## Future Enhancements

- Web interface for visual browsing
- Voice assistant integration
- Enhanced cross-referencing
- Semantic search with embeddings
- Spaced repetition flashcards

## License

MIT - Your knowledge, your tools, your way.
