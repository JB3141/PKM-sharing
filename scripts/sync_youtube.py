#!/usr/bin/env python3
"""
Sync YouTube videos from a custom playlist to PKM system.

Fetches videos from a YouTube playlist, downloads transcripts via YouTube MCP,
generates collision-proof filenames, and tracks sync state.

Usage:
    python scripts/sync_youtube.py [--full]

Options:
    --full  Do a full sync of all videos (ignores last sync timestamp)
"""

import os
import sys
import json
import hashlib
import re
from datetime import datetime, timezone
from pathlib import Path
import time
import subprocess

# Paths
PKM_ROOT = Path(__file__).parent.parent
VIDEOS_DIR = PKM_ROOT / "videos"
METADATA_DIR = PKM_ROOT / ".metadata"
API_KEY_FILE = METADATA_DIR / "youtube-api-key.txt"
PLAYLIST_ID_FILE = METADATA_DIR / "youtube-playlist-id.txt"
VIDEO_MAP_FILE = METADATA_DIR / "video-id-to-filename.json"
SYNC_STATE_FILE = METADATA_DIR / "youtube-sync-state.json"
LOG_DIR = METADATA_DIR / "sync-logs"

# Ensure directories exist
VIDEOS_DIR.mkdir(exist_ok=True)
LOG_DIR.mkdir(exist_ok=True)


class SyncLogger:
    """Handle logging to both file and console."""

    def __init__(self):
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        self.log_file = LOG_DIR / f"youtube-{timestamp}.log"
        self.latest_link = LOG_DIR / "youtube-latest.log"
        self.errors = []
        self.warnings = []
        self.new_videos = 0
        self.updated_videos = 0
        self.skipped_videos = 0
        self.synced_items = []  # Track detailed item info for summary

    def log(self, message, level="INFO"):
        """Log message to file and console."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_line = f"[{timestamp}] {level}: {message}"

        # Write to file
        with open(self.log_file, "a") as f:
            f.write(log_line + "\n")

        # Print to console (stderr to keep stdout clean for JSON)
        print(log_line, file=sys.stderr)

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
            "new_videos": self.new_videos,
            "updated_videos": self.updated_videos,
            "skipped_videos": self.skipped_videos,
            "errors": len(self.errors),
            "warnings": len(self.warnings),
            "items": self.synced_items
        }


def load_api_key():
    """Load YouTube Data API key."""
    if not API_KEY_FILE.exists():
        raise FileNotFoundError(
            f"No API key found at {API_KEY_FILE}\n"
            "Follow setup instructions in YOUTUBE_SETUP.md"
        )
    return API_KEY_FILE.read_text().strip()


def load_playlist_id():
    """Load YouTube playlist ID."""
    if not PLAYLIST_ID_FILE.exists():
        raise FileNotFoundError(
            f"No playlist ID found at {PLAYLIST_ID_FILE}\n"
            "Follow setup instructions in YOUTUBE_SETUP.md"
        )
    return PLAYLIST_ID_FILE.read_text().strip()


def load_video_map():
    """Load video ID to filename mapping."""
    if VIDEO_MAP_FILE.exists():
        return json.loads(VIDEO_MAP_FILE.read_text())
    return {}


def save_video_map(video_map):
    """Save video ID to filename mapping."""
    VIDEO_MAP_FILE.write_text(json.dumps(video_map, indent=2))


def load_sync_state():
    """Load last sync state."""
    if SYNC_STATE_FILE.exists():
        return json.loads(SYNC_STATE_FILE.read_text())
    return {"last_sync": None, "total_synced": 0}


def save_sync_state(state):
    """Save sync state."""
    SYNC_STATE_FILE.write_text(json.dumps(state, indent=2))


def make_slug(text, max_length=50):
    """Create URL-safe slug from text."""
    slug = text.lower().strip()
    slug = re.sub(r'[^a-z0-9-]+', '-', slug)
    slug = re.sub(r'-+', '-', slug)
    slug = slug.strip('-')
    return slug[:max_length]


def generate_filename(title, video_id):
    """Generate collision-proof filename: title-slug-videoid.md"""
    slug = make_slug(title)
    # Use last 8 chars of video ID (already unique)
    return f"{slug}-{video_id[-8:]}.md"


def fetch_playlist_videos(api_key, playlist_id, logger):
    """Fetch all videos from a YouTube playlist using YouTube Data API."""
    try:
        from googleapiclient.discovery import build
        from googleapiclient.errors import HttpError
    except ImportError:
        logger.log("Missing google-api-python-client. Run: pip install google-api-python-client", "ERROR")
        raise

    youtube = build('youtube', 'v3', developerKey=api_key)
    videos = []
    next_page_token = None

    logger.log(f"Fetching videos from playlist {playlist_id}...")

    while True:
        try:
            request = youtube.playlistItems().list(
                part='snippet,contentDetails',
                playlistId=playlist_id,
                maxResults=50,
                pageToken=next_page_token
            )
            response = request.execute()

            for item in response['items']:
                snippet = item['snippet']
                video_id = item['contentDetails']['videoId']

                # Skip deleted/private videos
                if snippet['title'] == 'Deleted video' or snippet['title'] == 'Private video':
                    logger.log(f"Skipping deleted/private video: {video_id}", "WARNING")
                    continue

                video_info = {
                    'video_id': video_id,
                    'title': snippet['title'],
                    'channel': snippet['channelTitle'],
                    'description': snippet.get('description', ''),
                    'published_at': snippet['publishedAt'],
                    'thumbnail': snippet['thumbnails'].get('high', {}).get('url', '')
                }
                videos.append(video_info)

            next_page_token = response.get('nextPageToken')
            if not next_page_token:
                break

            # Rate limiting - be nice to the API
            time.sleep(0.1)

        except HttpError as e:
            logger.log(f"YouTube API error: {e}", "ERROR")
            raise

    logger.log(f"Found {len(videos)} videos in playlist")
    return videos


def get_transcript_via_mcp(video_id, logger):
    """Get transcript using youtube-transcript-api package."""
    logger.log(f"Fetching transcript for video {video_id}...")

    try:
        from youtube_transcript_api import YouTubeTranscriptApi
        from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound

        # Fetch the transcript using the correct API
        transcript_list = YouTubeTranscriptApi().fetch(video_id)

        # Combine all transcript segments into full text
        full_transcript = ' '.join([entry.text for entry in transcript_list])

        logger.log(f"Successfully fetched transcript ({len(transcript_list)} segments)")
        return full_transcript

    except TranscriptsDisabled:
        logger.log(f"Transcripts disabled for video {video_id}", "WARNING")
        return None
    except NoTranscriptFound:
        logger.log(f"No transcript found for video {video_id}", "WARNING")
        return None
    except ImportError:
        logger.log("youtube-transcript-api not installed. Run: pip install youtube-transcript-api", "ERROR")
        return None
    except Exception as e:
        logger.log(f"Error fetching transcript for {video_id}: {e}", "WARNING")
        return None


def wrap_text(text, width=80):
    """Wrap text at specified width, preserving paragraphs."""
    if not text:
        return ""

    paragraphs = text.split('\n')
    wrapped_paragraphs = []

    for para in paragraphs:
        if not para.strip():
            wrapped_paragraphs.append('')
            continue

        words = para.split()
        lines = []
        current_line = []
        current_length = 0

        for word in words:
            word_length = len(word)
            if current_length + word_length + len(current_line) <= width:
                current_line.append(word)
                current_length += word_length
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
                current_length = word_length

        if current_line:
            lines.append(' '.join(current_line))

        wrapped_paragraphs.append('\n'.join(lines))

    return '\n\n'.join(wrapped_paragraphs)


def parse_duration(duration_str):
    """Parse ISO 8601 duration to minutes (PT15M30S -> 15.5)."""
    if not duration_str:
        return None

    match = re.match(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', duration_str)
    if not match:
        return None

    hours = int(match.group(1) or 0)
    minutes = int(match.group(2) or 0)
    seconds = int(match.group(3) or 0)

    return hours * 60 + minutes + seconds / 60


def get_video_duration(api_key, video_id, logger):
    """Get video duration using YouTube Data API."""
    try:
        from googleapiclient.discovery import build

        youtube = build('youtube', 'v3', developerKey=api_key)
        request = youtube.videos().list(
            part='contentDetails',
            id=video_id
        )
        response = request.execute()

        if response['items']:
            duration_str = response['items'][0]['contentDetails']['duration']
            return parse_duration(duration_str)
    except Exception as e:
        logger.log(f"Could not fetch duration for {video_id}: {e}", "WARNING")

    return None


def create_video_markdown(video_info, transcript, duration_minutes, logger):
    """Create markdown file content for a video."""
    video_id = video_info['video_id']
    title = video_info['title']
    channel = video_info['channel']
    description = video_info['description']
    published_at = video_info['published_at']
    source_url = f"https://youtube.com/watch?v={video_id}"

    # Parse published date
    try:
        pub_date = datetime.fromisoformat(published_at.replace('Z', '+00:00'))
        date_published = pub_date.strftime("%Y-%m-%dT%H:%M:%SZ")
    except:
        date_published = published_at

    imported_date = datetime.now(timezone.utc).isoformat()

    # Build frontmatter
    frontmatter = f"""---
title: "{title}"
type: video
author: "{channel}"
source_publication: "{channel}"
source_url: {source_url}
date_published: {date_published}
imported_date: {imported_date}
transcript_available: {transcript is not None}
"""

    if duration_minutes:
        frontmatter += f"duration_minutes: {duration_minutes:.1f}\n"

    frontmatter += "---\n"

    # Build body
    body = f"\n## Video Info\n\n"
    body += f"**Channel:** {channel}\n"
    body += f"**Published:** {date_published}\n"
    if duration_minutes:
        hours = int(duration_minutes // 60)
        mins = int(duration_minutes % 60)
        if hours > 0:
            body += f"**Duration:** {hours}h {mins}m\n"
        else:
            body += f"**Duration:** {mins}m\n"
    body += f"**URL:** {source_url}\n"

    # Add description if present
    if description and description.strip():
        body += f"\n## Description\n\n{wrap_text(description)}\n"

    # Add transcript if available
    if transcript:
        body += f"\n## Transcript\n\n{wrap_text(transcript)}\n"
    else:
        body += f"\n## Transcript\n\n*Transcript not available or could not be fetched*\n"

    return frontmatter + body


def process_video(video_info, video_map, api_key, logger):
    """Process a single video: get transcript and create markdown file."""
    video_id = video_info['video_id']
    title = video_info['title']

    # Check if already synced
    if video_id in video_map:
        logger.log(f"Skipping already synced video: {title}", "INFO")
        return None, True, None

    logger.log(f"Processing video: {title}")

    # Get duration
    duration_minutes = get_video_duration(api_key, video_id, logger)

    # Get transcript (MCP integration - placeholder for now)
    transcript = get_transcript_via_mcp(video_id, logger)

    # Generate filename
    filename = generate_filename(title, video_id)
    filepath = VIDEOS_DIR / filename

    # Create markdown content
    markdown_content = create_video_markdown(video_info, transcript, duration_minutes, logger)

    # Write file
    filepath.write_text(markdown_content, encoding='utf-8')

    logger.log(f"Created: {filename}")

    # Return video details for summary
    video_details = {
        "title": title,
        "video_id": video_id,
        "url": f"https://www.youtube.com/watch?v={video_id}",
        "duration_minutes": duration_minutes
    }
    return filename, False, video_details


def send_notification(title, message):
    """Send macOS notification."""
    try:
        subprocess.run([
            'osascript', '-e',
            f'display notification "{message}" with title "{title}"'
        ], check=False)
    except:
        pass


def main():
    """Main sync function."""
    logger = SyncLogger()
    logger.log("Starting YouTube playlist sync...")

    # Check for --full flag
    full_sync = "--full" in sys.argv
    if full_sync:
        logger.log("Running FULL sync (ignoring last sync timestamp)")

    try:
        # Load configuration
        api_key = load_api_key()
        playlist_id = load_playlist_id()
        video_map = load_video_map()
        sync_state = load_sync_state()

        logger.log(f"Playlist ID: {playlist_id}")
        logger.log(f"Previously synced: {len(video_map)} videos")

        # Fetch videos from playlist
        videos = fetch_playlist_videos(api_key, playlist_id, logger)

        # Process each video
        for video_info in videos:
            try:
                filename, skipped, video_details = process_video(video_info, video_map, api_key, logger)

                if skipped:
                    logger.skipped_videos += 1
                elif filename:
                    # Update video map
                    video_map[video_info['video_id']] = filename
                    logger.new_videos += 1
                    # Add to synced items if we have details
                    if video_details:
                        logger.synced_items.append(video_details)

                # Rate limiting
                time.sleep(0.5)

            except Exception as e:
                logger.log(f"Error processing video {video_info['title']}: {e}", "ERROR")
                continue

        # Save state
        save_video_map(video_map)
        sync_state['last_sync'] = datetime.now(timezone.utc).isoformat()
        sync_state['total_synced'] = len(video_map)
        save_sync_state(sync_state)

        # Finalize
        summary = logger.finalize()
        logger.log("=== Sync Complete ===")
        logger.log(f"New videos: {summary['new_videos']}")
        logger.log(f"Skipped: {summary['skipped_videos']}")
        logger.log(f"Errors: {summary['errors']}")
        logger.log(f"Warnings: {summary['warnings']}")

        # Send notification
        if summary['errors'] > 0:
            send_notification(
                "YouTube Sync Error",
                f"Completed with {summary['errors']} errors"
            )
        else:
            send_notification(
                "YouTube Sync Complete",
                f"Added {summary['new_videos']} videos, skipped {summary['skipped_videos']}"
            )

        # Output JSON summary to stdout for cmd_sync to parse
        output = {
            "source": "YouTube Videos",
            "new": summary['new_videos'],
            "updated": summary.get('updated_videos', 0),
            "errors": summary['errors'],
            "warnings": summary['warnings'],
            "items": summary['items']
        }
        print(json.dumps(output, indent=2))

        return 0 if summary['errors'] == 0 else 1

    except Exception as e:
        logger.log(f"Fatal error: {e}", "ERROR")
        logger.finalize()
        send_notification("YouTube Sync Failed", str(e))
        # Output error JSON
        output = {"source": "YouTube Videos", "new": 0, "updated": 0, "errors": 1, "warnings": 0, "items": []}
        print(json.dumps(output, indent=2))
        return 1


if __name__ == "__main__":
    sys.exit(main())
