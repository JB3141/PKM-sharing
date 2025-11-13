#!/usr/bin/env python3
"""
Sync Twitter bookmarks to Raindrop.io with automatic preview images.

Reads local Twitter bookmarks from bookmarks/twitter/*.md and pushes them
to Raindrop. Uses Raindrop's auto-parse feature to fetch preview images.

Usage:
    python scripts/sync_twitter_to_raindrop.py [--full] [--dry-run] [--limit N]

Options:
    --full     Sync all tweets (ignores what's already synced)
    --dry-run  Show what would be synced without actually creating raindrops
    --limit N  Only sync first N tweets (useful for testing)
"""

import os
import sys
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path
import requests
import subprocess

# Paths
PKM_ROOT = Path(__file__).parent.parent
TWITTER_DIR = PKM_ROOT / "bookmarks" / "twitter"
METADATA_DIR = PKM_ROOT / ".metadata"
TOKEN_FILE = METADATA_DIR / "raindrop-token.txt"
SYNC_STATE_FILE = METADATA_DIR / "twitter-raindrop-sync-state.json"
LOG_DIR = METADATA_DIR / "sync-logs"

# API Configuration
RAINDROP_API_BASE = "https://api.raindrop.io/rest/v1"
RAINDROPS_ENDPOINT = f"{RAINDROP_API_BASE}/raindrop"

# Collection ID for Twitter bookmarks (set to None to use "Unsorted")
TWITTER_COLLECTION_ID = None  # Change to a collection ID if you want

# Geographic entity lists for smart tagging
COUNTRIES = {
    'usa', 'united states', 'america', 'uk', 'united kingdom', 'england', 'britain',
    'canada', 'mexico', 'france', 'germany', 'spain', 'italy', 'portugal', 'greece',
    'japan', 'china', 'india', 'korea', 'singapore', 'thailand', 'vietnam', 'philippines',
    'australia', 'new zealand', 'brazil', 'argentina', 'chile', 'colombia', 'peru',
    'russia', 'poland', 'netherlands', 'belgium', 'switzerland', 'austria', 'denmark',
    'sweden', 'norway', 'finland', 'iceland', 'ireland', 'scotland', 'wales',
    'turkey', 'egypt', 'morocco', 'south africa', 'nigeria', 'kenya', 'ethiopia',
    'israel', 'saudi arabia', 'uae', 'iran', 'iraq', 'afghanistan', 'pakistan',
    'bangladesh', 'indonesia', 'malaysia', 'taiwan', 'hong kong'
}

CITIES = {
    # North America
    'new york', 'nyc', 'los angeles', 'chicago', 'houston', 'phoenix', 'philadelphia',
    'san antonio', 'san diego', 'dallas', 'san jose', 'austin', 'seattle', 'denver',
    'washington', 'boston', 'portland', 'las vegas', 'detroit', 'miami', 'atlanta',
    'toronto', 'montreal', 'vancouver', 'calgary', 'mexico city', 'guadalajara',
    # Europe
    'london', 'paris', 'berlin', 'madrid', 'rome', 'barcelona', 'vienna', 'amsterdam',
    'brussels', 'lisbon', 'dublin', 'prague', 'budapest', 'warsaw', 'copenhagen',
    'stockholm', 'oslo', 'helsinki', 'athens', 'istanbul', 'moscow', 'st petersburg',
    'zurich', 'geneva', 'milan', 'venice', 'florence', 'naples', 'edinburgh', 'glasgow',
    'manchester', 'liverpool', 'munich', 'hamburg', 'cologne', 'frankfurt',
    # Asia
    'tokyo', 'beijing', 'shanghai', 'hong kong', 'singapore', 'seoul', 'bangkok',
    'mumbai', 'delhi', 'bangalore', 'hyderabad', 'chennai', 'jakarta', 'manila',
    'taipei', 'kuala lumpur', 'hanoi', 'ho chi minh', 'dubai', 'tel aviv', 'jerusalem',
    # South America
    'são paulo', 'rio de janeiro', 'buenos aires', 'santiago', 'lima', 'bogota',
    # Africa & Middle East
    'cairo', 'lagos', 'nairobi', 'johannesburg', 'cape town', 'casablanca',
    # Oceania
    'sydney', 'melbourne', 'brisbane', 'auckland', 'wellington'
}

# Ensure directories exist
LOG_DIR.mkdir(exist_ok=True)


class SyncLogger:
    """Handle logging to both file and console."""

    def __init__(self):
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        self.log_file = LOG_DIR / f"twitter-raindrop-{timestamp}.log"
        self.latest_link = LOG_DIR / "twitter-raindrop-latest.log"
        self.errors = []
        self.warnings = []
        self.synced_count = 0
        self.skipped_count = 0

    def log(self, message, level="INFO"):
        """Log message to file and console."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_line = f"[{timestamp}] {level}: {message}"

        # Write to file
        with open(self.log_file, "a") as f:
            f.write(log_line + "\n")

        # Print to console
        print(log_line)

        # Track errors/warnings
        if level == "ERROR":
            self.errors.append(message)
        elif level == "WARNING":
            self.warnings.append(message)

    def finalize(self):
        """Create symlink to latest log and return summary."""
        # Update latest symlink
        if self.latest_link.exists():
            self.latest_link.unlink()
        self.latest_link.symlink_to(self.log_file.name)

        return {
            "synced": self.synced_count,
            "skipped": self.skipped_count,
            "errors": len(self.errors),
            "warnings": len(self.warnings)
        }


def load_token():
    """Load Raindrop API token."""
    if not TOKEN_FILE.exists():
        raise FileNotFoundError(
            f"No API token found at {TOKEN_FILE}\n"
            "Get your test token from: https://app.raindrop.io/settings/integrations\n"
            "Then: echo 'YOUR_TOKEN' > .metadata/raindrop-token.txt"
        )
    return TOKEN_FILE.read_text().strip()


def load_sync_state():
    """Load sync state (which tweets have been synced)."""
    if SYNC_STATE_FILE.exists():
        return json.loads(SYNC_STATE_FILE.read_text())
    return {"synced_tweet_ids": [], "last_sync": None}


def save_sync_state(state):
    """Save sync state."""
    SYNC_STATE_FILE.write_text(json.dumps(state, indent=2))


def parse_frontmatter(content):
    """Extract YAML frontmatter from markdown file."""
    if not content.startswith("---"):
        return {}

    parts = content.split("---", 2)
    if len(parts) < 3:
        return {}

    frontmatter = parts[1].strip()
    metadata = {}

    for line in frontmatter.split("\n"):
        if ":" in line:
            key, value = line.split(":", 1)
            key = key.strip()
            value = value.strip().strip('"')
            metadata[key] = value

    return metadata


def detect_locations(text):
    """Detect cities and countries mentioned in text."""
    if not text:
        return []

    text_lower = text.lower()
    locations = []

    # Check for countries
    for country in COUNTRIES:
        if country in text_lower:
            # Normalize country name for tag
            tag = country.replace(' ', '-')
            if tag not in locations:
                locations.append(tag)

    # Check for cities
    for city in CITIES:
        if city in text_lower:
            # Normalize city name for tag
            tag = city.replace(' ', '-')
            if tag not in locations:
                locations.append(tag)

    return locations


def read_twitter_bookmark(filepath):
    """Read and parse a Twitter bookmark markdown file."""
    content = filepath.read_text()
    metadata = parse_frontmatter(content)

    # Extract tweet text from body
    tweet_text = ""
    if "## Tweet" in content:
        parts = content.split("## Tweet", 1)
        if len(parts) > 1:
            # Get text up to next ## header or end
            body = parts[1].strip()
            tweet_text = body.split("\n##")[0].strip()

    return {
        "tweet_id": metadata.get("tweet_id", ""),
        "author": metadata.get("author", ""),
        "author_name": metadata.get("author_name", ""),
        "tweet_url": metadata.get("tweet_url", ""),
        "created": metadata.get("created", ""),
        "text": tweet_text,
        "filepath": str(filepath)
    }


def create_raindrop(token, tweet_data, logger, dry_run=False):
    """Create a raindrop from tweet data."""
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    # Build smart tags
    tags = ["twitter"]  # Always include twitter tag

    # Detect and add location tags (cities/countries)
    locations = detect_locations(tweet_data["text"])
    if locations:
        tags.extend(locations)

    # Prepare raindrop data
    raindrop = {
        "link": tweet_data["tweet_url"],
        "title": f"Tweet by {tweet_data['author']}",
        "excerpt": tweet_data["text"][:250] if tweet_data["text"] else "",
        "tags": tags,
        "pleaseParse": {}  # Tell Raindrop to fetch preview image automatically
    }

    # Add to collection if specified
    if TWITTER_COLLECTION_ID:
        raindrop["collection"] = {"$id": TWITTER_COLLECTION_ID}

    # Add created date if available
    if tweet_data["created"]:
        raindrop["created"] = tweet_data["created"]

    # Dry run - just show what would be created
    if dry_run:
        tags_str = ", ".join(tags)
        logger.log(f"[DRY RUN] Would sync: {tweet_data['author']} - {tweet_data['text'][:50]}...")
        logger.log(f"           Tags: {tags_str}")
        logger.synced_count += 1
        return True

    # Make API request
    try:
        response = requests.post(RAINDROPS_ENDPOINT, headers=headers, json=raindrop)

        if response.status_code == 200:
            logger.log(f"✓ Synced: {tweet_data['author']} - {tweet_data['text'][:50]}...")
            logger.synced_count += 1
            return True
        elif response.status_code == 409:
            # Duplicate - already exists
            logger.log(f"Already in Raindrop: {tweet_data['tweet_url']}", "INFO")
            logger.skipped_count += 1
            return True
        else:
            error_msg = f"API error: {response.status_code} - {response.text}"
            logger.log(error_msg, "ERROR")
            return False

    except Exception as e:
        logger.log(f"Failed to create raindrop: {e}", "ERROR")
        return False


def send_notification(title, message, success=True):
    """Send macOS notification."""
    sound = "Glass" if success else "Basso"
    try:
        subprocess.run([
            "osascript", "-e",
            f'display notification "{message}" with title "{title}" sound name "{sound}"'
        ], check=True, capture_output=True)
    except Exception as e:
        print(f"Failed to send notification: {e}")


def main():
    """Main sync function."""
    logger = SyncLogger()
    logger.log("=== Twitter → Raindrop Sync Started ===")

    # Parse arguments
    full_sync = "--full" in sys.argv
    dry_run = "--dry-run" in sys.argv

    # Parse --limit flag
    limit = None
    if "--limit" in sys.argv:
        try:
            idx = sys.argv.index("--limit")
            limit = int(sys.argv[idx + 1])
        except (IndexError, ValueError):
            logger.log("Invalid --limit value, ignoring", "WARNING")

    if full_sync:
        logger.log("Running FULL sync (ignoring previous syncs)")
    if dry_run:
        logger.log("DRY RUN mode - no raindrops will be created")
    if limit:
        logger.log(f"Limited to first {limit} tweets")

    try:
        # Load token
        token = load_token()
        logger.log("API token loaded")

        # Check if Twitter bookmarks directory exists
        if not TWITTER_DIR.exists():
            logger.log(f"Twitter bookmarks directory not found: {TWITTER_DIR}", "ERROR")
            sys.exit(1)

        # Load sync state
        sync_state = load_sync_state()
        synced_tweet_ids = set() if full_sync else set(sync_state.get("synced_tweet_ids", []))
        logger.log(f"Previously synced: {len(synced_tweet_ids)} tweets")

        # Get all Twitter bookmark files
        tweet_files = list(TWITTER_DIR.glob("*.md"))
        logger.log(f"Found {len(tweet_files)} local Twitter bookmarks")

        if not tweet_files:
            logger.log("No Twitter bookmarks to sync")
            logger.finalize()
            return

        # Apply limit if specified
        if limit:
            tweet_files = tweet_files[:limit]

        # Process each tweet
        for filepath in tweet_files:
            try:
                tweet_data = read_twitter_bookmark(filepath)
                tweet_id = tweet_data["tweet_id"]

                if not tweet_id:
                    logger.log(f"Skipping {filepath.name} - no tweet_id", "WARNING")
                    continue

                # Skip if already synced (unless --full)
                if tweet_id in synced_tweet_ids:
                    logger.log(f"Already synced: {tweet_id}")
                    logger.skipped_count += 1
                    continue

                # Sync to Raindrop
                if create_raindrop(token, tweet_data, logger, dry_run=dry_run):
                    synced_tweet_ids.add(tweet_id)

                # Rate limiting - be nice to the API
                time.sleep(0.5)

            except Exception as e:
                logger.log(f"Error processing {filepath.name}: {e}", "ERROR")
                continue

        # Save state
        sync_state["synced_tweet_ids"] = list(synced_tweet_ids)
        sync_state["last_sync"] = datetime.now(timezone.utc).isoformat()
        save_sync_state(sync_state)

        # Finalize
        summary = logger.finalize()
        logger.log("=== Sync Complete ===")
        logger.log(f"Synced to Raindrop: {summary['synced']}")
        logger.log(f"Skipped (duplicates): {summary['skipped']}")
        logger.log(f"Warnings: {summary['warnings']}")
        logger.log(f"Errors: {summary['errors']}")

        # Send notification
        if summary['errors'] > 0:
            send_notification(
                "Twitter → Raindrop Failed",
                f"{summary['errors']} errors occurred. Check logs.",
                success=False
            )
        else:
            send_notification(
                "Twitter → Raindrop Complete",
                f"✓ Synced {summary['synced']} tweets to Raindrop",
                success=True
            )

    except Exception as e:
        logger.log(f"Fatal error: {e}", "ERROR")
        logger.finalize()
        send_notification("Twitter → Raindrop Failed", str(e), success=False)
        sys.exit(1)


if __name__ == "__main__":
    main()
