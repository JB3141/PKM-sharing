# Query Examples

How to search and access your knowledge base from different interfaces.

## Quick Reference

```bash
# Find files (0 tokens, instant)
rg -l "search term" .

# Search with context
rg "search term" . -C 3

# Filter by metadata
rg "^author: Martin Gurri" .

# Combine searches
rg "^author: Martin Gurri" . --files-with-matches | xargs rg "democracy"
```

## Common Queries

### By Content

**Find mentions of a topic:**
```bash
rg "institutional legitimacy" .
```

**Find in specific type:**
```bash
rg "democracy" articles/
rg "democracy" books/
```

**Case-insensitive:**
```bash
rg -i "singapore" .
```

**Whole word only:**
```bash
rg "\bdemocracy\b" .
```

### By Metadata

**Find by author:**
```bash
rg "^author: Martin Gurri" .
```

**Find by publication:**
```bash
rg "^source_publication: The Atlantic" articles/
```

**Find by tag:**
```bash
rg "^tags:.*democracy" .
```

**Find high-rated content:**
```bash
rg "^rating: [45]" .
```

### By Date

**What did I read in March 2024?**
```bash
rg "^date_read: 2024-03" .
```

**What did I read this year?**
```bash
rg "^date_read: 2024" .
```

**Content saved in last 7 days:**
```bash
# Calculate date 7 days ago, then search
DATE_7_DAYS_AGO=$(date -v-7d '+%Y-%m-%d')
rg "^date_saved: (2024-11-(0[5-9]|1[0-2]))" .
```

**When was this first saved?**
```bash
rg "The Revolt of the Public" . | rg "date_saved"
```

### By Access Patterns

**Most referenced sources:**
```bash
rg "^access_count: " . | sort -t: -k2 -rn | head -20
```

**Recently accessed:**
```bash
rg "^last_accessed: 2024-11" . -l
```

**Never accessed:**
```bash
rg "^access_count: 0" . -l
```

## Complex Queries

### Cross-Reference Search

**Find all content mentioning multiple topics:**
```bash
rg "democracy" . --files-with-matches | xargs rg "institutions"
```

**Find by author + topic:**
```bash
rg "^author: Martin Gurri" . -l | xargs rg "public"
```

### Timeline Analysis

**When did I start caring about Singapore?**
```bash
rg -i "singapore" . | rg "date_read" | sort | head -1
```

**Show my reading timeline for a topic:**
```bash
rg "democracy" . -l | xargs rg "^date_read" | sort
```

**What was I reading each month?**
```bash
for month in {01..12}; do
  echo "2024-$month:"
  rg "^date_read: 2024-$month" . -l | wc -l
done
```

### Content Analysis

**Find long articles:**
```bash
rg "^word_count: [0-9]{4,}" articles/
```

**Find articles from specific year:**
```bash
rg "^date_published: 2024" articles/
```

**List all authors:**
```bash
rg "^author: " . | cut -d: -f3 | sort -u
```

**Count content by type:**
```bash
echo "Articles: $(ls articles/ | wc -l)"
echo "Books: $(ls books/ | wc -l)"
echo "Podcasts: $(ls podcasts/ | wc -l)"
```

## Claude Code Queries

When using Claude Code in terminal, ask natural language questions:

### Simple Lookups

```
You: "Show my notes on the Gurri book"
→ Claude finds file, shows highlights + notes

You: "What's in the Singapore Story book?"
→ Claude shows highlights, themes, key passages

You: "Find that quote about elites"
→ Claude searches, shows matching highlights with context
```

### Theme Searches

```
You: "What have I read about democracy?"
→ Claude finds all files mentioning democracy, summarizes themes

You: "Show me everything about institutional legitimacy"
→ Claude finds matches, shows highlights across multiple sources

You: "What connects the Gurri book to Singapore?"
→ Claude finds both, analyzes connections in your notes
```

### Timeline Queries

```
You: "What was I reading in March?"
→ Claude shows timeline of March reads with summaries

You: "When did I first read about Singapore?"
→ Claude finds earliest date_read, shows that content

You: "Show my reading evolution on democracy"
→ Claude analyzes chronologically, shows theme development
```

### Analysis Queries

```
You: "What are my most referenced sources?"
→ Claude sorts by access_count, shows top 10 with stats

You: "What have I been thinking about lately?"
→ Claude shows recent access patterns, identifies themes

You: "What books cite Gurri?"
→ Claude searches for cross-references in other files

You: "Compare what Gurri and Lee Kuan Yew say about institutions"
→ Claude reads both files, synthesizes comparison
```

### Meta Queries

```
You: "How many articles do I have?"
→ Claude counts, shows breakdown by year/source

You: "What's my average rating by author?"
→ Claude aggregates ratings, shows analysis

You: "Show my reading stats"
→ Claude analyzes: total count, by type, recent trends
```

## Command Line Tools

### Using ripgrep (rg)

```bash
# Basic search
rg "search term" .

# Case insensitive
rg -i "search term" .

# Files only (no content)
rg -l "search term" .

# With context (3 lines before/after)
rg "search term" . -C 3

# Count matches
rg "search term" . -c

# Search specific file types
rg "search term" . -t md

# Exclude directories
rg "search term" . --glob '!library/*'
```

### Using grep

```bash
# Search all markdown files
grep -r "search term" . --include="*.md"

# Case insensitive
grep -ri "search term" .

# Count matches
grep -rc "search term" .
```

### Using find + grep

```bash
# Find files modified recently
find . -name "*.md" -mtime -7

# Find and search
find . -name "*.md" -exec grep -l "democracy" {} \;
```

### Using git log

**When did I add this content?**
```bash
git log --all -p -S "search term"
```

**Show my reading timeline via commits:**
```bash
git log --all --oneline --since="2024-01-01"
```

**What changed this month?**
```bash
git log --since="1 month ago" --oneline
```

**Show file history:**
```bash
git log -p -- articles/article-name-hash1234.md
```

## Obsidian/Logseq Queries

If you open this folder in Obsidian/Logseq:

**Dataview queries (Obsidian):**
```dataview
TABLE author, date_read, rating
FROM "articles"
WHERE rating >= 4
SORT date_read DESC
```

```dataview
LIST
FROM "books"
WHERE contains(tags, "democracy")
SORT date_read ASC
```

**Graph view:**
- Shows connections between `[[wikilinks]]` in your notes
- Visual map of your intellectual network

## Future: pkm CLI Tool

Once implemented (Phase 5), you'll have:

```bash
# Query interface
pkm query "democracy"
→ Returns JSON list of matching files

# Read specific file
pkm read articles/article-hash1234.md
→ Returns content

# Statistics
pkm stats
→ Shows counts, access patterns, trends

# Most referenced
pkm top 10
→ Shows top 10 by access_count

# Recent activity
pkm recent 7
→ Shows files accessed in last 7 days
```

## Tips

**Start broad, narrow down:**
```bash
# 1. Find files
rg -l "singapore" .

# 2. Read specific one
cat articles/singapore-governance-hash1234.md

# 3. Or let Claude analyze all matches
# (via natural language query in Claude Code)
```

**Combine tools:**
```bash
# Find files, count highlights
rg "^date_read: 2024-03" . -l | xargs grep -c "^>"
```

**Use aliases:**
```bash
# Add to ~/.zshrc or ~/.bashrc
alias pkm-search="rg --color=always . | less -R"
alias pkm-files="rg -l . | wc -l"
alias pkm-recent="rg '^last_accessed: $(date +%Y-%m)' . -l"
```

**Performance:**
- ripgrep (rg) is 10-100x faster than grep
- Searching your entire library (<1GB) takes <1 second
- Use `-l` flag when you only need filenames
- Use `--files-with-matches` for piping to other commands

## See Also

- [SCHEMA.md](SCHEMA.md) - Metadata fields for filtering
- [README.md](README.md#how-to-query) - High-level query overview
- [ACCESS.md](ACCESS.md) - Different ways to access your library
