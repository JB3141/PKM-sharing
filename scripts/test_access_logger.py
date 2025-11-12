#!/usr/bin/env python3
"""
Test script for access logging system.

Simulates various file accesses and displays statistics.
"""

import sys
from pathlib import Path

# Add scripts directory to path
sys.path.insert(0, str(Path(__file__).parent))

from access_logger import (
    log_access,
    get_recent_accesses,
    get_file_access_count,
    get_file_last_accessed,
    get_top_accessed_files,
    get_stats
)


def test_logging():
    """Test basic logging functionality."""
    print("=" * 70)
    print("Testing Access Logger")
    print("=" * 70)
    print()

    # Simulate various file accesses
    test_accesses = [
        ("articles/test-article-1.md", "search", "artificial intelligence", "cli"),
        ("articles/test-article-2.md", "direct", None, "cli"),
        ("books/test-book-1.md", "browse", None, "web"),
        ("articles/test-article-1.md", "search", "machine learning", "cli"),
        ("podcasts/test-podcast-1.md", "related", None, "api"),
        ("articles/test-article-1.md", "direct", None, "cli"),
    ]

    print("1. Logging test accesses...")
    print("-" * 70)
    for file_path, query_type, query, source in test_accesses:
        success = log_access(file_path, query_type=query_type, query=query, source=source)
        status = "✓" if success else "✗"
        query_str = f" (query: '{query}')" if query else ""
        print(f"  {status} {file_path} [{query_type}]{query_str}")
    print()

    # Test get_recent_accesses
    print("2. Recent accesses (last 5):")
    print("-" * 70)
    recent = get_recent_accesses(limit=5)
    for entry in recent:
        timestamp = entry.get("timestamp", "")[:19]
        file_path = entry.get("file", "")
        query_type = entry.get("query_type", "")
        query = entry.get("query")
        query_str = f" | query: '{query}'" if query else ""
        print(f"  {timestamp} | [{query_type:8s}] | {file_path}{query_str}")
    print()

    # Test get_file_access_count
    print("3. Access counts for specific files:")
    print("-" * 70)
    test_file = "articles/test-article-1.md"
    count = get_file_access_count(test_file)
    print(f"  {test_file}: {count} accesses")
    print()

    # Test get_file_last_accessed
    print("4. Last accessed timestamp:")
    print("-" * 70)
    last_access = get_file_last_accessed(test_file)
    if last_access:
        print(f"  {test_file}: {last_access[:19]}")
    else:
        print(f"  {test_file}: Never accessed")
    print()

    # Test get_top_accessed_files
    print("5. Top accessed files:")
    print("-" * 70)
    top_files = get_top_accessed_files(limit=5)
    for file_path, count in top_files:
        print(f"  {count:4d} accesses | {file_path}")
    print()

    # Test get_stats
    print("6. Overall statistics:")
    print("-" * 70)
    stats = get_stats()
    print(f"  Total accesses: {stats.get('total_accesses', 0)}")
    print(f"  Unique files: {stats.get('unique_files', 0)}")
    print(f"\n  By query type:")
    for qtype, count in stats.get('by_type', {}).items():
        print(f"    {qtype:12s}: {count}")
    print(f"\n  By source:")
    for source, count in stats.get('by_source', {}).items():
        print(f"    {source:12s}: {count}")
    print()

    print("=" * 70)
    print("✓ Access logging system is working!")
    print("=" * 70)


if __name__ == "__main__":
    test_logging()
