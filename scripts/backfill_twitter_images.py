#!/usr/bin/env python3
"""
Download images for already-imported Twitter bookmarks.

Reads existing tweet markdown files, downloads their media, and updates files.
"""

import sys
import re
import urllib.request
import urllib.error
from pathlib import Path

# Paths
PKM_ROOT = Path(__file__).parent.parent
TWITTER_DIR = PKM_ROOT / "bookmarks" / "twitter"
TWITTER_MEDIA_DIR = PKM_ROOT / "media" / "twitter"

# Ensure media directory exists
TWITTER_MEDIA_DIR.mkdir(parents=True, exist_ok=True)


def download_media(media_url, tweet_id, media_index):
    """Download media file and return local path."""
    try:
        # Get file extension from URL
        ext = media_url.split('.')[-1].split('?')[0]
        if ext not in ['jpg', 'jpeg', 'png', 'gif', 'webp']:
            ext = 'jpg'

        filename = f"{tweet_id}-{media_index}.{ext}"
        filepath = TWITTER_MEDIA_DIR / filename

        # Skip if already downloaded
        if filepath.exists():
            return str(filepath.relative_to(PKM_ROOT))

        # Download
        headers = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'}
        req = urllib.request.Request(media_url, headers=headers)

        with urllib.request.urlopen(req, timeout=10) as response:
            filepath.write_bytes(response.read())

        return str(filepath.relative_to(PKM_ROOT))

    except Exception as e:
        print(f"  ⚠️  Failed to download: {e}")
        return None


def process_tweet_file(filepath):
    """Download images for a tweet and update the markdown file."""
    try:
        content = filepath.read_text()

        # Extract tweet_id from frontmatter
        tweet_id_match = re.search(r'^tweet_id:\s*(\d+)', content, re.MULTILINE)
        if not tweet_id_match:
            return 0

        tweet_id = tweet_id_match.group(1)

        # Check if already has local_media
        if 'local_media:' in content:
            return 0

        # Extract media URLs from frontmatter
        media_section = re.search(r'^media:\n((?:  - .+\n)+)', content, re.MULTILINE)
        if not media_section:
            return 0

        media_urls = re.findall(r'  - (.+)', media_section.group(1))
        if not media_urls:
            return 0

        print(f"\n{filepath.name}")
        print(f"  📸 Found {len(media_urls)} image(s) to download...")

        # Download each media file
        local_media_paths = []
        for i, media_url in enumerate(media_urls):
            local_path = download_media(media_url.strip(), tweet_id, i)
            if local_path:
                local_media_paths.append(local_path)
                print(f"  ✓ Downloaded image {i + 1}")

        if not local_media_paths:
            return 0

        # Update frontmatter to add local_media
        local_media_yaml = "local_media:\n" + "\n".join(f"  - {path}" for path in local_media_paths)

        # Insert local_media after media section
        updated_content = content.replace(
            media_section.group(0).rstrip(),
            media_section.group(0).rstrip() + "\n" + local_media_yaml
        )

        # Add media section to markdown if not present
        if "## Media" not in updated_content:
            # Find where to insert (after ## Tweet section)
            tweet_section_end = re.search(r'(## Tweet\n.+?)(?=\n##|\Z)', updated_content, re.DOTALL)
            if tweet_section_end:
                media_markdown = "\n## Media\n\n" + "\n".join(
                    f"![Image {i}](../../{path})" for i, path in enumerate(local_media_paths, 1)
                ) + "\n"

                insert_pos = tweet_section_end.end()
                updated_content = updated_content[:insert_pos] + media_markdown + updated_content[insert_pos:]

        # Write updated content
        filepath.write_text(updated_content)

        return len(local_media_paths)

    except Exception as e:
        print(f"  ❌ Error: {e}")
        return 0


def main():
    """Process all tweet files."""
    print("=== Backfilling Twitter Images ===\n")

    tweet_files = list(TWITTER_DIR.glob("*.md"))
    print(f"Found {len(tweet_files)} tweet files\n")

    total_downloaded = 0
    files_updated = 0

    for filepath in sorted(tweet_files):
        images_downloaded = process_tweet_file(filepath)
        if images_downloaded > 0:
            total_downloaded += images_downloaded
            files_updated += 1

    print(f"\n=== Complete ===")
    print(f"Files updated: {files_updated}")
    print(f"Images downloaded: {total_downloaded}")
    print(f"Media directory: {TWITTER_MEDIA_DIR}/")


if __name__ == "__main__":
    main()
