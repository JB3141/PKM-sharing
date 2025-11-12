#!/usr/bin/env python3
"""
Access tracking for PKM system.

Logs every file read with timestamp and context to build usage analytics.
Append-only log for speed, weekly aggregation updates frontmatter.

Usage:
    from access_logger import log_access

    log_access("articles/some-article.md", query_type="search", query="claude")
    log_access("books/some-book.md", query_type="direct")
"""

import json
from datetime import datetime, timezone
from pathlib import Path

# Paths
PKM_ROOT = Path(__file__).parent.parent
LOG_FILE = PKM_ROOT / ".metadata" / "access.log"

# Ensure log file exists
LOG_FILE.parent.mkdir(exist_ok=True)
LOG_FILE.touch(exist_ok=True)


def log_access(file_path, query_type="direct", query=None, source="cli"):
    """
    Log a file access event.

    Args:
        file_path: Relative path to accessed file (e.g., "articles/foo.md")
        query_type: Type of access - "search", "direct", "browse", "related"
        query: Optional search query that led to this file
        source: What triggered the access - "cli", "web", "api", "voice"

    Returns:
        True if logged successfully, False otherwise
    """
    try:
        # Ensure file_path is relative to PKM root
        file_path = str(file_path)
        if file_path.startswith(str(PKM_ROOT)):
            file_path = str(Path(file_path).relative_to(PKM_ROOT))

        # Create log entry
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "file": file_path,
            "query_type": query_type,
            "source": source
        }

        # Add optional query field
        if query:
            entry["query"] = query

        # Append to log (newline-delimited JSON)
        with open(LOG_FILE, "a") as f:
            f.write(json.dumps(entry) + "\n")

        return True

    except Exception as e:
        # Silent failure - don't break the app if logging fails
        print(f"Warning: Failed to log access: {e}", file=sys.stderr)
        return False


def get_recent_accesses(limit=100):
    """
    Get recent file accesses.

    Args:
        limit: Maximum number of entries to return

    Returns:
        List of access log entries (newest first)
    """
    try:
        if not LOG_FILE.exists():
            return []

        with open(LOG_FILE, "r") as f:
            lines = f.readlines()

        # Parse and return most recent entries
        entries = []
        for line in reversed(lines[-limit:]):
            try:
                entries.append(json.loads(line.strip()))
            except json.JSONDecodeError:
                continue

        return entries

    except Exception as e:
        print(f"Warning: Failed to read access log: {e}", file=sys.stderr)
        return []


def get_file_access_count(file_path):
    """
    Get total access count for a specific file.

    Args:
        file_path: Relative path to file

    Returns:
        Integer count of accesses
    """
    try:
        if not LOG_FILE.exists():
            return 0

        # Normalize path
        file_path = str(file_path)
        if file_path.startswith(str(PKM_ROOT)):
            file_path = str(Path(file_path).relative_to(PKM_ROOT))

        count = 0
        with open(LOG_FILE, "r") as f:
            for line in f:
                try:
                    entry = json.loads(line.strip())
                    if entry.get("file") == file_path:
                        count += 1
                except json.JSONDecodeError:
                    continue

        return count

    except Exception as e:
        print(f"Warning: Failed to count accesses: {e}", file=sys.stderr)
        return 0


def get_file_last_accessed(file_path):
    """
    Get timestamp of last access for a specific file.

    Args:
        file_path: Relative path to file

    Returns:
        ISO timestamp string or None if never accessed
    """
    try:
        if not LOG_FILE.exists():
            return None

        # Normalize path
        file_path = str(file_path)
        if file_path.startswith(str(PKM_ROOT)):
            file_path = str(Path(file_path).relative_to(PKM_ROOT))

        last_access = None
        with open(LOG_FILE, "r") as f:
            for line in f:
                try:
                    entry = json.loads(line.strip())
                    if entry.get("file") == file_path:
                        last_access = entry.get("timestamp")
                except json.JSONDecodeError:
                    continue

        return last_access

    except Exception as e:
        print(f"Warning: Failed to get last access: {e}", file=sys.stderr)
        return None


def get_top_accessed_files(limit=20):
    """
    Get most frequently accessed files.

    Args:
        limit: Maximum number of files to return

    Returns:
        List of tuples: (file_path, access_count)
    """
    try:
        if not LOG_FILE.exists():
            return []

        # Count accesses per file
        counts = {}
        with open(LOG_FILE, "r") as f:
            for line in f:
                try:
                    entry = json.loads(line.strip())
                    file_path = entry.get("file")
                    if file_path:
                        counts[file_path] = counts.get(file_path, 0) + 1
                except json.JSONDecodeError:
                    continue

        # Sort by count and return top N
        sorted_files = sorted(counts.items(), key=lambda x: x[1], reverse=True)
        return sorted_files[:limit]

    except Exception as e:
        print(f"Warning: Failed to get top accessed files: {e}", file=sys.stderr)
        return []


def get_stats():
    """
    Get overall access statistics.

    Returns:
        Dictionary with stats: total_accesses, unique_files, etc.
    """
    try:
        if not LOG_FILE.exists():
            return {
                "total_accesses": 0,
                "unique_files": 0,
                "by_type": {},
                "by_source": {}
            }

        total = 0
        files = set()
        by_type = {}
        by_source = {}

        with open(LOG_FILE, "r") as f:
            for line in f:
                try:
                    entry = json.loads(line.strip())
                    total += 1

                    file_path = entry.get("file")
                    if file_path:
                        files.add(file_path)

                    query_type = entry.get("query_type", "unknown")
                    by_type[query_type] = by_type.get(query_type, 0) + 1

                    source = entry.get("source", "unknown")
                    by_source[source] = by_source.get(source, 0) + 1

                except json.JSONDecodeError:
                    continue

        return {
            "total_accesses": total,
            "unique_files": len(files),
            "by_type": by_type,
            "by_source": by_source
        }

    except Exception as e:
        print(f"Warning: Failed to get stats: {e}", file=sys.stderr)
        return {}


if __name__ == "__main__":
    import sys

    # Simple CLI for testing
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python access_logger.py log <file> [query_type] [query]")
        print("  python access_logger.py stats")
        print("  python access_logger.py top [limit]")
        print("  python access_logger.py recent [limit]")
        sys.exit(1)

    command = sys.argv[1]

    if command == "log":
        file_path = sys.argv[2] if len(sys.argv) > 2 else None
        query_type = sys.argv[3] if len(sys.argv) > 3 else "direct"
        query = sys.argv[4] if len(sys.argv) > 4 else None

        if file_path:
            log_access(file_path, query_type=query_type, query=query)
            print(f"Logged access to: {file_path}")
        else:
            print("Error: file path required")
            sys.exit(1)

    elif command == "stats":
        stats = get_stats()
        print(json.dumps(stats, indent=2))

    elif command == "top":
        limit = int(sys.argv[2]) if len(sys.argv) > 2 else 20
        top_files = get_top_accessed_files(limit)

        print(f"\nTop {limit} most accessed files:")
        print("-" * 60)
        for file_path, count in top_files:
            print(f"{count:4d}  {file_path}")

    elif command == "recent":
        limit = int(sys.argv[2]) if len(sys.argv) > 2 else 10
        recent = get_recent_accesses(limit)

        print(f"\nRecent {limit} accesses:")
        print("-" * 60)
        for entry in recent:
            timestamp = entry.get("timestamp", "")[:19]  # Trim to readable format
            file_path = entry.get("file", "")
            query_type = entry.get("query_type", "")
            print(f"{timestamp}  [{query_type:8s}]  {file_path}")

    else:
        print(f"Unknown command: {command}")
        sys.exit(1)
