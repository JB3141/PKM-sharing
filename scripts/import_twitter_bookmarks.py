#!/usr/bin/env python3
"""
Import Twitter/X bookmarks from browser extension JSON export.

Parses tweet content, handles media, extracts links, and saves to bookmarks/twitter/

Usage:
    python scripts/import_twitter_bookmarks.py path/to/bookmarks.json

Recommended browser extensions:
    - Twitter Web Exporter (github.com/prinsss/twitter-web-exporter)
    - BookmarkSave (Chrome extension)
    - Export Twitter Bookmarks (Chrome extension)
"""

import os
import sys
import json
import hashlib
import re
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import urllib.request
import urllib.error

# Paths
PKM_ROOT = Path(__file__).parent.parent
TWITTER_DIR = PKM_ROOT / "bookmarks" / "twitter"
TWITTER_MEDIA_DIR = PKM_ROOT / "media" / "twitter"
METADATA_DIR = PKM_ROOT / ".metadata"
TWEET_ID_MAP_FILE = METADATA_DIR / "twitter-id-to-filename.json"

# Ensure directories exist
TWITTER_DIR.mkdir(parents=True, exist_ok=True)
TWITTER_MEDIA_DIR.mkdir(parents=True, exist_ok=True)


def load_tweet_id_map():
    """Load tweet ID to filename mapping."""
    if TWEET_ID_MAP_FILE.exists():
        return json.loads(TWEET_ID_MAP_FILE.read_text())
    return {}


def save_tweet_id_map(tweet_map):
    """Save tweet ID to filename mapping."""
    TWEET_ID_MAP_FILE.write_text(json.dumps(tweet_map, indent=2))


def make_slug(text, max_length=50):
    """Create URL-safe slug from text."""
    # Lowercase and replace spaces with hyphens
    slug = text.lower().strip()
    # Remove non-alphanumeric chars (except hyphens)
    slug = re.sub(r'[^a-z0-9-]+', '-', slug)
    # Remove multiple consecutive hyphens
    slug = re.sub(r'-+', '-', slug)
    # Trim hyphens from ends
    slug = slug.strip('-')
    # Truncate to max length
    return slug[:max_length]


def generate_filename(tweet_text, tweet_id):
    """Generate filename: text-slug-tweetid.md"""
    # Use first 50 chars of tweet for slug
    slug = make_slug(tweet_text[:50])
    if not slug:
        slug = "tweet"
    return f"{slug}-{tweet_id}.md"


def extract_username_from_author(author_str):
    """Extract username from author string like 'Name@username·Date'."""
    if '@' in author_str:
        # Split by @ and take the part after it
        parts = author_str.split('@', 1)[1]
        # Remove date part (everything after ·)
        username = parts.split('·')[0].strip()
        return username
    return author_str.strip()


def extract_tweet_data(tweet_obj):
    """Extract relevant data from different JSON formats."""
    # Different extensions use different formats, try to handle them all

    # Try Twitter Web Exporter format
    if "full_text" in tweet_obj:
        return {
            "id": tweet_obj.get("id_str") or str(tweet_obj.get("id", "")),
            "text": tweet_obj.get("full_text", ""),
            "author": tweet_obj.get("user", {}).get("screen_name", ""),
            "author_name": tweet_obj.get("user", {}).get("name", ""),
            "created_at": tweet_obj.get("created_at", ""),
            "urls": [u.get("expanded_url", "") for u in tweet_obj.get("entities", {}).get("urls", [])],
            "media": [m.get("media_url_https", "") for m in tweet_obj.get("entities", {}).get("media", [])],
            "retweet_count": tweet_obj.get("retweet_count", 0),
            "favorite_count": tweet_obj.get("favorite_count", 0),
        }

    # Try simpler format (some extensions) - includes Twitter Bookmark Exporter
    elif "text" in tweet_obj:
        # Twitter Bookmark Exporter format: {"text": "...", "author": "Name@username·Date", ...}
        raw_author = tweet_obj.get("author", "")
        username = extract_username_from_author(raw_author) if raw_author else (
            tweet_obj.get("username", "unknown")
        )

        return {
            "id": tweet_obj.get("id") or tweet_obj.get("tweet_id", ""),
            "text": tweet_obj.get("text", ""),
            "author": username,
            "author_name": raw_author.split('@')[0].strip() if '@' in raw_author else raw_author,
            "created_at": tweet_obj.get("timestamp", "") or tweet_obj.get("created_at", "") or tweet_obj.get("date", ""),
            "urls": tweet_obj.get("urls", []),
            "media": tweet_obj.get("media", []),
            "retweet_count": tweet_obj.get("retweets", 0),
            "favorite_count": tweet_obj.get("likes", 0),
        }

    # Generic fallback
    else:
        tweet_id = (tweet_obj.get("id_str") or tweet_obj.get("id") or
                   tweet_obj.get("tweet_id") or "unknown")
        return {
            "id": str(tweet_id),
            "text": str(tweet_obj.get("content", tweet_obj.get("tweet", ""))),
            "author": str(tweet_obj.get("user", tweet_obj.get("username", "unknown"))),
            "author_name": str(tweet_obj.get("name", "")),
            "created_at": str(tweet_obj.get("timestamp", tweet_obj.get("date", ""))),
            "urls": [],
            "media": [],
            "retweet_count": 0,
            "favorite_count": 0,
        }


def parse_twitter_date(date_str):
    """Parse Twitter date format to ISO format."""
    if not date_str:
        return None

    try:
        # Try Twitter's standard format: "Wed Oct 10 20:19:24 +0000 2018"
        dt = datetime.strptime(date_str, "%a %b %d %H:%M:%S %z %Y")
        return dt.isoformat()
    except:
        try:
            # Try ISO format
            dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
            return dt.isoformat()
        except:
            # Return as-is if can't parse
            return date_str


def download_media(media_url, tweet_id, media_index):
    """Download media file and return local path."""
    try:
        # Get file extension from URL
        ext = media_url.split('.')[-1].split('?')[0]  # Remove query params
        if ext not in ['jpg', 'jpeg', 'png', 'gif', 'webp']:
            ext = 'jpg'  # Default to jpg

        # Create filename: tweet-id-index.ext
        filename = f"{tweet_id}-{media_index}.{ext}"
        filepath = TWITTER_MEDIA_DIR / filename

        # Skip if already downloaded
        if filepath.exists():
            return str(filepath.relative_to(PKM_ROOT))

        # Download with user agent (Twitter might block without it)
        headers = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'}
        req = urllib.request.Request(media_url, headers=headers)

        with urllib.request.urlopen(req, timeout=10) as response:
            filepath.write_bytes(response.read())

        print(f"  📥 Downloaded image {media_index + 1}")
        return str(filepath.relative_to(PKM_ROOT))

    except Exception as e:
        print(f"  ⚠️  Failed to download media: {e}")
        return None


def create_tweet_frontmatter(tweet_data, local_media_paths=None):
    """Create YAML frontmatter from tweet data."""
    tweet_id = tweet_data["id"]
    author = tweet_data["author"]

    fm = ["---"]
    fm.append(f'title: "Tweet by @{author}"')
    fm.append("type: bookmark")
    fm.append("source: twitter")
    fm.append(f"tweet_id: {tweet_id}")
    fm.append(f"author: @{author}")

    if tweet_data["author_name"]:
        fm.append(f'author_name: "{tweet_data["author_name"].replace('"', '\\"')}"')

    fm.append(f"tweet_url: https://twitter.com/{author}/status/{tweet_id}")

    created_at = parse_twitter_date(tweet_data["created_at"])
    if created_at:
        fm.append(f"created: {created_at}")

    fm.append(f"imported_date: {datetime.now(timezone.utc).isoformat()}")

    if tweet_data["retweet_count"]:
        fm.append(f"retweets: {tweet_data['retweet_count']}")

    if tweet_data["favorite_count"]:
        fm.append(f"likes: {tweet_data['favorite_count']}")

    if tweet_data["urls"]:
        fm.append("urls:")
        for url in tweet_data["urls"]:
            if url:
                fm.append(f"  - {url}")

    if tweet_data["media"]:
        fm.append("media:")
        for media_url in tweet_data["media"]:
            if media_url:
                fm.append(f"  - {media_url}")

    if local_media_paths:
        fm.append("local_media:")
        for path in local_media_paths:
            if path:
                fm.append(f"  - {path}")

    fm.append("---")
    fm.append("")

    return "\n".join(fm)


def import_tweet(tweet_obj, tweet_map):
    """Import a single tweet and return tweet details if successful."""
    try:
        tweet_data = extract_tweet_data(tweet_obj)
        tweet_id = tweet_data["id"]

        if not tweet_id or tweet_id == "unknown":
            print(f"⚠️  Skipping tweet with no ID", file=sys.stderr)
            return None

        # Check if already imported
        if tweet_id in tweet_map:
            existing_file = TWITTER_DIR / tweet_map[tweet_id]
            if existing_file.exists():
                print(f"Already imported: {tweet_id}", file=sys.stderr)
                return None

        # Download media files
        local_media_paths = []
        if tweet_data["media"]:
            print(f"📸 Downloading {len(tweet_data['media'])} image(s)...")
            for i, media_url in enumerate(tweet_data["media"]):
                if media_url:
                    local_path = download_media(media_url, tweet_id, i)
                    if local_path:
                        local_media_paths.append(local_path)

        # Generate filename
        filename = generate_filename(tweet_data["text"], tweet_id)
        filepath = TWITTER_DIR / filename

        # Create content
        frontmatter = create_tweet_frontmatter(tweet_data, local_media_paths)
        tweet_text = tweet_data["text"]

        # Build full content
        content_parts = [frontmatter]
        content_parts.append("## Tweet\n")
        content_parts.append(f"{tweet_text}\n")

        # Add media images
        if local_media_paths:
            content_parts.append("\n## Media\n")
            for i, media_path in enumerate(local_media_paths, 1):
                content_parts.append(f"![Image {i}](../../{media_path})\n")

        # Add linked content section if URLs present
        if tweet_data["urls"]:
            content_parts.append("\n## Linked Content\n")
            for url in tweet_data["urls"]:
                if url:
                    content_parts.append(f"- {url}\n")

        full_content = "\n".join(content_parts)

        # Write file
        filepath.write_text(full_content)
        tweet_map[tweet_id] = filename
        print(f"✓ Imported: @{tweet_data['author']} - {tweet_data['text'][:50]}...", file=sys.stderr)

        # Return tweet details for summary
        return {
            "author": tweet_data["author"],
            "author_name": tweet_data["author_name"],
            "text": tweet_data["text"],
            "tweet_id": tweet_id,
            "tweet_url": f"https://twitter.com/{tweet_data['author']}/status/{tweet_id}",
            "created_at": tweet_data["created_at"]
        }

    except Exception as e:
        print(f"❌ Error importing tweet: {e}", file=sys.stderr)
        return None


def send_notification(title, message, success=True):
    """Send macOS notification."""
    sound = "Glass" if success else "Basso"
    try:
        subprocess.run([
            "osascript", "-e",
            f'display notification "{message}" with title "{title}" sound name "{sound}"'
        ], check=True)
    except Exception as e:
        print(f"Failed to send notification: {e}")


def main():
    """Main import function."""
    if len(sys.argv) < 2:
        print("Usage: python scripts/import_twitter_bookmarks.py path/to/bookmarks.json")
        print("\nFirst, export your Twitter bookmarks using a browser extension:")
        print("  - Twitter Web Exporter: https://github.com/prinsss/twitter-web-exporter")
        print("  - BookmarkSave (Chrome)")
        print("  - Export Twitter Bookmarks (Chrome)")
        sys.exit(1)

    json_file = Path(sys.argv[1])

    if not json_file.exists():
        print(f"Error: File not found: {json_file}")
        sys.exit(1)

    print("=== Twitter Bookmarks Import ===")
    print(f"Reading from: {json_file}")

    try:
        # Load JSON
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # Handle different JSON structures
        if isinstance(data, list):
            tweets = data
        elif isinstance(data, dict):
            # Try common keys
            tweets = (data.get("bookmarks") or
                     data.get("tweets") or
                     data.get("data") or
                     data.get("items") or
                     [data])  # Single tweet object
        else:
            print(f"Error: Unexpected JSON structure")
            sys.exit(1)

        print(f"Found {len(tweets)} tweets to import", file=sys.stderr)

        # Load existing map
        tweet_map = load_tweet_id_map()

        # Import each tweet
        imported_tweets = []

        for tweet_obj in tweets:
            result = import_tweet(tweet_obj, tweet_map)
            if result:
                imported_tweets.append(result)

        # Save map
        save_tweet_id_map(tweet_map)

        imported_count = len(imported_tweets)
        skipped_count = len(tweets) - imported_count

        # Summary to stderr
        print("\n=== Import Complete ===", file=sys.stderr)
        print(f"Imported: {imported_count} new tweets", file=sys.stderr)
        print(f"Skipped: {skipped_count} (already imported or errors)", file=sys.stderr)
        print(f"Total tweets in collection: {len(tweet_map)}", file=sys.stderr)

        # Notification
        if imported_count > 0:
            send_notification(
                "Twitter Import Complete",
                f"✓ Imported {imported_count} tweets",
                success=True
            )
        else:
            send_notification(
                "Twitter Import",
                "No new tweets to import",
                success=True
            )

        # Output JSON summary to stdout
        output = {
            "source": "Twitter Bookmarks",
            "new": imported_count,
            "updated": 0,
            "errors": 0,
            "warnings": 0,
            "items": imported_tweets
        }
        print(json.dumps(output, indent=2))

    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON file: {e}", file=sys.stderr)
        output = {"source": "Twitter Bookmarks", "new": 0, "updated": 0, "errors": 1, "warnings": 0, "items": []}
        print(json.dumps(output, indent=2))
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        send_notification("Twitter Import Failed", str(e), success=False)
        output = {"source": "Twitter Bookmarks", "new": 0, "updated": 0, "errors": 1, "warnings": 0, "items": []}
        print(json.dumps(output, indent=2))
        sys.exit(1)


if __name__ == "__main__":
    main()
