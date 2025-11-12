#!/usr/bin/env python3
"""
Aggregate access logs and update file frontmatter.

Reads .metadata/access.log and updates each file's YAML frontmatter with:
- access_count: Total number of accesses
- last_accessed: ISO timestamp of most recent access

This should be run weekly (or on-demand) to keep metadata current.

Usage:
    python scripts/aggregate_access.py           # Update all files
    python scripts/aggregate_access.py --dry-run # Show what would change
    python scripts/aggregate_access.py --stats   # Show summary stats only
"""

import sys
import json
import re
from pathlib import Path
from datetime import datetime
from collections import defaultdict

# Paths
PKM_ROOT = Path(__file__).parent.parent
LOG_FILE = PKM_ROOT / ".metadata" / "access.log"

# Add scripts to path for imports
sys.path.insert(0, str(Path(__file__).parent))
from access_logger import get_file_access_count, get_file_last_accessed


def parse_frontmatter(content):
    """
    Parse YAML frontmatter from markdown content.

    Returns:
        tuple: (frontmatter_dict, body_content, original_frontmatter_text)
    """
    if not content.startswith('---'):
        return {}, content, None

    # Find the end of frontmatter
    lines = content.split('\n')
    end_idx = None
    for i, line in enumerate(lines[1:], 1):
        if line.strip() == '---':
            end_idx = i
            break

    if end_idx is None:
        return {}, content, None

    # Extract frontmatter and body
    frontmatter_lines = lines[1:end_idx]
    body_lines = lines[end_idx + 1:]

    frontmatter_text = '\n'.join(lines[:end_idx + 1])
    body = '\n'.join(body_lines)

    # Parse frontmatter (simple key: value parsing)
    frontmatter = {}
    current_key = None
    current_value = []

    for line in frontmatter_lines:
        # Check if it's a key: value line
        if ':' in line and not line.startswith(' '):
            # Save previous key if exists
            if current_key:
                frontmatter[current_key] = '\n'.join(current_value).strip()

            # Parse new key
            key, value = line.split(':', 1)
            current_key = key.strip()
            current_value = [value.strip()] if value.strip() else []
        elif current_key and line.startswith(' '):
            # Continuation of multi-line value
            current_value.append(line)
        elif current_key and not line.strip():
            # Empty line in multi-line value
            current_value.append(line)

    # Save last key
    if current_key:
        frontmatter[current_key] = '\n'.join(current_value).strip()

    return frontmatter, body, frontmatter_text


def update_frontmatter(frontmatter, access_count, last_accessed):
    """
    Update frontmatter dict with access stats.

    Args:
        frontmatter: Dict of frontmatter fields
        access_count: Number of accesses
        last_accessed: ISO timestamp string

    Returns:
        Updated frontmatter dict
    """
    updated = frontmatter.copy()
    updated['access_count'] = str(access_count)
    updated['last_accessed'] = last_accessed
    return updated


def serialize_frontmatter(frontmatter):
    """
    Convert frontmatter dict back to YAML string.

    Args:
        frontmatter: Dict of frontmatter fields

    Returns:
        YAML frontmatter string with --- delimiters
    """
    lines = ['---']

    for key, value in frontmatter.items():
        if '\n' in str(value):
            # Multi-line value (like summary)
            lines.append(f"{key}: >")
            for line in value.split('\n'):
                lines.append(f"  {line}")
        else:
            # Single-line value
            lines.append(f"{key}: {value}")

    lines.append('---')
    return '\n'.join(lines)


def aggregate_access_stats():
    """
    Parse access log and return stats for each file.

    Returns:
        dict: {file_path: {'count': int, 'last_accessed': str}}
    """
    if not LOG_FILE.exists():
        return {}

    stats = defaultdict(lambda: {'count': 0, 'last_accessed': None})

    with open(LOG_FILE, 'r') as f:
        for line in f:
            try:
                entry = json.loads(line.strip())
                file_path = entry.get('file')
                timestamp = entry.get('timestamp')

                if file_path:
                    stats[file_path]['count'] += 1
                    stats[file_path]['last_accessed'] = timestamp

            except json.JSONDecodeError:
                continue

    return dict(stats)


def update_file(file_path, access_count, last_accessed, dry_run=False):
    """
    Update a file's frontmatter with access stats.

    Args:
        file_path: Path to file
        access_count: Number of accesses
        last_accessed: ISO timestamp
        dry_run: If True, don't actually write files

    Returns:
        bool: True if file was updated, False otherwise
    """
    abs_path = PKM_ROOT / file_path

    if not abs_path.exists():
        return False

    try:
        content = abs_path.read_text(encoding='utf-8')
        frontmatter, body, original_fm = parse_frontmatter(content)

        if not frontmatter:
            # No frontmatter, skip
            return False

        # Check if update needed
        current_count = frontmatter.get('access_count', '0')
        current_last = frontmatter.get('last_accessed', '')

        if str(current_count) == str(access_count) and current_last == last_accessed:
            # Already up to date
            return False

        # Update frontmatter
        updated_fm = update_frontmatter(frontmatter, access_count, last_accessed)
        new_fm_text = serialize_frontmatter(updated_fm)

        # Reconstruct file
        new_content = new_fm_text + '\n' + body

        if not dry_run:
            abs_path.write_text(new_content, encoding='utf-8')

        return True

    except Exception as e:
        print(f"Error updating {file_path}: {e}", file=sys.stderr)
        return False


def main():
    """Main aggregation function."""
    # Parse arguments
    dry_run = '--dry-run' in sys.argv
    stats_only = '--stats' in sys.argv

    print("=" * 70)
    print("PKM Access Aggregation")
    print("=" * 70)

    if dry_run:
        print("\n⚠️  DRY RUN MODE - No files will be modified\n")

    # Get access stats from log
    print("\n1. Parsing access log...")
    stats = aggregate_access_stats()

    if not stats:
        print("   No access data found. Run 'pkm query' or 'pkm read' to generate data.")
        return 0

    print(f"   Found access data for {len(stats)} files")

    if stats_only:
        # Just show stats, don't update files
        print("\n2. Top 20 accessed files:")
        print("   " + "-" * 66)
        sorted_files = sorted(stats.items(), key=lambda x: x[1]['count'], reverse=True)
        for file_path, data in sorted_files[:20]:
            count = data['count']
            last = data['last_accessed'][:19] if data['last_accessed'] else 'Never'
            print(f"   {count:4d} accesses | {last} | {file_path}")
        return 0

    # Update files
    print("\n2. Updating file frontmatter...")
    updated_count = 0
    skipped_count = 0

    for file_path, data in stats.items():
        access_count = data['count']
        last_accessed = data['last_accessed']

        was_updated = update_file(file_path, access_count, last_accessed, dry_run)

        if was_updated:
            updated_count += 1
            if dry_run:
                print(f"   [DRY RUN] Would update: {file_path}")
                print(f"             access_count: {access_count}, last_accessed: {last_accessed[:19]}")
        else:
            skipped_count += 1

    # Summary
    print("\n" + "=" * 70)
    print("Summary:")
    print("-" * 70)
    print(f"Files with access data:  {len(stats)}")
    print(f"Files updated:           {updated_count}")
    print(f"Files skipped:           {skipped_count}")

    if dry_run:
        print("\n⚠️  This was a dry run. Re-run without --dry-run to apply changes.")
    else:
        print("\n✅ Aggregation complete!")

    print("=" * 70)

    return 0


if __name__ == "__main__":
    sys.exit(main())
