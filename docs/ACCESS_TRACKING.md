# Access Tracking System

Track which files in your PKM are actually being read to identify your intellectual core over time.

## Overview

The access tracking system logs every file read with:
- **Timestamp** - When the file was accessed
- **File path** - Which file was read
- **Query type** - How it was accessed (search, direct, browse, related)
- **Query** - Search terms that led to this file (optional)
- **Source** - What triggered the access (cli, web, api, voice)

This data reveals:
- **Most valuable content** - What you actually reference
- **Unused content** - What's just taking up space
- **Access patterns** - How you use your PKM
- **Intellectual core** - Your most-consulted ideas

## Architecture

### Append-Only Log

File: `.metadata/access.log`

Format: Newline-delimited JSON (NDJSON)

```json
{"timestamp": "2024-11-12T21:29:42.123456+00:00", "file": "articles/some-article.md", "query_type": "search", "query": "artificial intelligence", "source": "cli"}
{"timestamp": "2024-11-12T21:30:15.789012+00:00", "file": "books/some-book.md", "query_type": "direct", "source": "web"}
```

**Why append-only?**
- Ultra-fast (<1ms overhead)
- No locks needed
- Works with concurrent access
- Easy to backup/rotate
- Simple to parse

### Weekly Aggregation (Phase 5, Task 18)

A weekly script will:
1. Parse `.metadata/access.log`
2. Count accesses per file
3. Find last access timestamp
4. Update each file's frontmatter:
   ```yaml
   access_count: 15
   last_accessed: 2024-11-12T21:30:15Z
   ```

This keeps frontmatter current without slowing down reads.

## Usage

### In Python Scripts

```python
from scripts.access_logger import log_access

# Log a file access
log_access(
    "articles/some-article.md",
    query_type="search",
    query="machine learning",
    source="cli"
)

# Get file statistics
from scripts.access_logger import get_file_access_count, get_file_last_accessed

count = get_file_access_count("articles/some-article.md")
last = get_file_last_accessed("articles/some-article.md")
print(f"Accessed {count} times, last on {last}")

# Get top accessed files
from scripts.access_logger import get_top_accessed_files

top = get_top_accessed_files(limit=20)
for file_path, count in top:
    print(f"{count:4d}  {file_path}")

# Get overall stats
from scripts.access_logger import get_stats

stats = get_stats()
print(f"Total accesses: {stats['total_accesses']}")
print(f"Unique files: {stats['unique_files']}")
```

### Command Line Interface

The access_logger module has a built-in CLI:

```bash
# Log an access
python scripts/access_logger.py log articles/some-article.md search "AI"

# View recent accesses
python scripts/access_logger.py recent 10

# View top accessed files
python scripts/access_logger.py top 20

# View statistics
python scripts/access_logger.py stats
```

## Query Types

**search** - File found via search query
- Example: Searching for "artificial intelligence" and opening a result

**direct** - File accessed by path
- Example: Opening `articles/favorite-essay.md` directly

**browse** - File discovered while browsing
- Example: Clicking through related files in a web interface

**related** - File accessed via relationship
- Example: Following a link from another file

## Sources

**cli** - Accessed via command-line tool
**web** - Accessed via web interface
**api** - Accessed via API (e.g., by another app)
**voice** - Accessed via voice assistant

## Integration Points

### Future CLI Tool (Phase 5, Task 16)

```python
# In pkm CLI tool
from access_logger import log_access

def read_file(file_path):
    # Log the access
    log_access(file_path, query_type="direct", source="cli")

    # Read and return content
    with open(file_path) as f:
        return f.read()

def search(query):
    # Search logic here...
    results = perform_search(query)

    # When user opens a result, log it
    selected_file = results[user_choice]
    log_access(selected_file, query_type="search", query=query, source="cli")

    return read_file(selected_file)
```

### Future Web Interface (Phase 6)

```python
# In Flask/FastAPI app
from access_logger import log_access

@app.get("/api/file/{file_path}")
def get_file(file_path: str, query: str = None):
    # Log the access
    log_access(
        file_path,
        query_type="search" if query else "direct",
        query=query,
        source="web"
    )

    # Return file content
    return read_file_content(file_path)
```

### Future Voice Assistant (Phase 6)

```python
# In voice assistant integration
from access_logger import log_access

def handle_voice_query(query):
    # Find relevant file
    file_path = search_and_select(query)

    # Log the access
    log_access(file_path, query_type="search", query=query, source="voice")

    # Read content aloud
    speak(read_file(file_path))
```

## Performance

**Logging overhead:** <1ms per access
**Log size:** ~150 bytes per entry
**1 year estimate:**
- 100 accesses/day = 36,500 entries
- ~5.5 MB log file
- Negligible performance impact

**Rotation:** If log grows large (>100MB), archive old entries:
```bash
# Keep last 100k entries
tail -n 100000 .metadata/access.log > .metadata/access.log.tmp
mv .metadata/access.log .metadata/access-$(date +%Y%m%d).log
mv .metadata/access.log.tmp .metadata/access.log
```

## Analytics Examples

### Find your intellectual core
```bash
# Top 20 most-accessed files
python scripts/access_logger.py top 20
```

### Find unused content
```python
# Files never accessed (or accessed <2 times)
from pathlib import Path
from access_logger import get_file_access_count

all_files = Path("articles").glob("*.md")
unused = [f for f in all_files if get_file_access_count(f) < 2]
print(f"Unused articles: {len(unused)}")
```

### Access patterns over time
```python
# Group accesses by day/week/month
import json
from datetime import datetime
from collections import defaultdict

with open(".metadata/access.log") as f:
    entries = [json.loads(line) for line in f]

by_date = defaultdict(int)
for entry in entries:
    date = entry["timestamp"][:10]  # YYYY-MM-DD
    by_date[date] += 1

for date, count in sorted(by_date.items()):
    print(f"{date}: {count} accesses")
```

### Most common search queries
```python
# What are you searching for most?
from collections import Counter
import json

with open(".metadata/access.log") as f:
    entries = [json.loads(line) for line in f]

queries = [e["query"] for e in entries if e.get("query")]
common = Counter(queries).most_common(20)

for query, count in common:
    print(f"{count:4d}  {query}")
```

## Privacy

**The access log is local and private:**
- Stored in `.metadata/access.log` (git-tracked)
- Never sent anywhere
- Only you can see it
- Can be deleted anytime

**To disable tracking:**
```bash
# Simply don't call log_access() in your tools
# Or delete the log file:
rm .metadata/access.log
```

## Testing

Run the test script to verify the system works:

```bash
python scripts/test_access_logger.py
```

This simulates various file accesses and displays statistics.

## Future Enhancements

- **Aggregation script** (Phase 5, Task 18) - Update frontmatter weekly
- **Dashboard** (Phase 6) - Visual analytics of access patterns
- **Recommendations** (Phase 6) - Suggest related content based on access patterns
- **Cleanup suggestions** (Phase 6) - Identify files to archive/delete
- **Time-based insights** (Phase 6) - "You've been reading a lot about X lately"

---

**Next step:** Build the PKM CLI tool (Phase 5, Task 16) that actually uses this logging system.
