#!/usr/bin/env python3.13
"""
Sync and transcribe voice memos from iCloud Drive to PKM system.

Watches for voice memos in iCloud Drive, transcribes them with Whisper API,
and saves transcriptions to inbox/. Includes cost estimation and confirmation.

Usage:
    python scripts/sync_voice_memos.py [--dry-run] [--service whisper|local]

Options:
    --dry-run       Show what would be transcribed without doing it
    --service NAME  Transcription service to use (default: local)
                    - local: Free, runs on your Mac (recommended)
                    - whisper: OpenAI API ($0.006/min)
"""

import os
import sys
import json
import hashlib
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import wave
import contextlib

# Paths
PKM_ROOT = Path(__file__).parent.parent
INBOX_DIR = PKM_ROOT / "inbox"
METADATA_DIR = PKM_ROOT / ".metadata"
VOICE_INBOX = Path.home() / "Library/Mobile Documents/com~apple~CloudDocs/PKM/voice-inbox"
VOICE_ARCHIVE = METADATA_DIR / "voice-archive"
API_KEY_FILE = METADATA_DIR / "openai-api-key.txt"
TRANSCRIPTION_LOG = METADATA_DIR / "transcription-log.json"

# Ensure directories exist
INBOX_DIR.mkdir(exist_ok=True)
VOICE_ARCHIVE.mkdir(exist_ok=True)

# Transcription service rates ($/minute)
TRANSCRIPTION_RATES = {
    "local": 0.0,  # Free - runs on your Mac
    "whisper": 0.006,  # OpenAI API
    "groq": 0.0,  # Free tier (for future)
    "assembly": 0.015,  # For future
}


def load_api_key(required=True):
    """Load OpenAI API key (only needed for whisper service)."""
    if not API_KEY_FILE.exists():
        if required:
            raise FileNotFoundError(
                f"No API key found at {API_KEY_FILE}\n"
                "Get your OpenAI API key from: https://platform.openai.com/api-keys\n"
                "Then: echo 'YOUR_KEY' > .metadata/openai-api-key.txt"
            )
        return None
    return API_KEY_FILE.read_text().strip()


def get_audio_duration(audio_path):
    """Get duration of audio file in seconds."""
    try:
        # Try with ffprobe first (more reliable for m4a)
        result = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", str(audio_path)],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            return float(result.stdout.strip())
    except FileNotFoundError:
        pass  # ffprobe not installed, try other methods

    # Fallback for wav files
    if audio_path.suffix.lower() == '.wav':
        try:
            with contextlib.closing(wave.open(str(audio_path), 'r')) as f:
                frames = f.getnframes()
                rate = f.getframerate()
                return frames / float(rate)
        except:
            pass

    # Last resort: use file size estimation (very rough)
    # m4a: ~1MB per minute at typical bitrate
    size_mb = audio_path.stat().st_size / (1024 * 1024)
    return size_mb * 60  # Rough estimate


def estimate_costs(audio_files, service="whisper"):
    """Calculate total duration and estimated cost."""
    total_seconds = 0
    durations = {}

    for audio_file in audio_files:
        try:
            duration = get_audio_duration(audio_file)
            total_seconds += duration
            durations[audio_file] = duration
        except Exception as e:
            print(f"Warning: Could not get duration for {audio_file.name}: {e}")
            durations[audio_file] = 0

    total_minutes = total_seconds / 60
    rate = TRANSCRIPTION_RATES.get(service, 0.006)
    estimated_cost = total_minutes * rate

    return total_minutes, estimated_cost, durations


def transcribe_with_local_whisper(audio_path):
    """Transcribe audio with local Whisper model (FREE)."""
    try:
        import whisper
    except ImportError:
        print("\n❌ Local Whisper not installed!")
        print("   Install with: pip install openai-whisper")
        print("   Or use OpenAI API: --service whisper")
        sys.exit(1)

    print(f"  Transcribing with local Whisper...")

    # Load model (base is good balance of speed/accuracy)
    # First time will download ~150MB model
    try:
        model = whisper.load_model("base")
        result = model.transcribe(str(audio_path))
        return result["text"].strip()
    except Exception as e:
        print(f"Error transcribing with local Whisper: {e}")
        return None


def transcribe_with_whisper(audio_path, api_key):
    """Transcribe audio using OpenAI Whisper API."""
    try:
        import openai
        client = openai.OpenAI(api_key=api_key)

        with open(audio_path, "rb") as audio_file:
            transcript = client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                response_format="text"
            )

        return transcript.strip()
    except ImportError:
        print("Error: openai package not installed")
        print("Install with: pip install openai")
        sys.exit(1)
    except Exception as e:
        print(f"Error transcribing with Whisper: {e}")
        return None


def transcribe_audio(audio_path, service="local"):
    """Transcribe audio file - abstracted for future services."""
    if service == "local":
        return transcribe_with_local_whisper(audio_path)

    elif service == "whisper":
        api_key = load_api_key(required=True)
        return transcribe_with_whisper(audio_path, api_key)

    # Future: add other services
    # elif service == "groq":
    #     return transcribe_with_groq(audio_path, api_key)
    # elif service == "assembly":
    #     return transcribe_with_assembly(audio_path, api_key)
    else:
        raise ValueError(f"Unknown transcription service: {service}")


def load_books_and_articles_index():
    """Load index of existing books and articles for matching."""
    index = {
        'books': {},
        'articles': {}
    }

    # Load books
    books_dir = PKM_ROOT / "books"
    if books_dir.exists():
        for book_file in books_dir.glob("*.md"):
            try:
                with open(book_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    # Extract title and author from frontmatter
                    title_match = re.search(r'^title: ["\']?(.+?)["\']?\s*$', content, re.MULTILINE)
                    author_match = re.search(r'^author: ["\']?(.+?)["\']?\s*$', content, re.MULTILINE)

                    if title_match:
                        title = title_match.group(1).strip()
                        author = author_match.group(1).strip() if author_match else None

                        # Normalize for matching
                        normalized_title = re.sub(r'[^\w\s]', '', title.lower()).strip()

                        index['books'][normalized_title] = {
                            'file': book_file,
                            'title': title,
                            'author': author
                        }
            except Exception:
                continue

    # Load articles
    articles_dir = PKM_ROOT / "articles"
    if articles_dir.exists():
        for article_file in articles_dir.glob("*.md"):
            try:
                with open(article_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    title_match = re.search(r'^title: ["\']?(.+?)["\']?\s*$', content, re.MULTILINE)
                    author_match = re.search(r'^author: ["\']?(.+?)["\']?\s*$', content, re.MULTILINE)

                    if title_match:
                        title = title_match.group(1).strip()
                        author = author_match.group(1).strip() if author_match else None

                        normalized_title = re.sub(r'[^\w\s]', '', title.lower()).strip()

                        index['articles'][normalized_title] = {
                            'file': article_file,
                            'title': title,
                            'author': author
                        }
            except Exception:
                continue

    return index


def detect_book_or_article_reference(transcription, index):
    """Detect if transcription is about a book or article.

    Returns: (type, match_info, confidence) where:
    - type: 'book', 'article', or None
    - match_info: dict with 'file', 'title', 'author', 'detected_phrase'
    - confidence: 'high', 'medium', 'low'
    """
    text_lower = transcription.lower()

    # Keywords that indicate book/article notes
    book_indicators = [
        'voice note for',
        'notes on',
        'reading',
        'book',
        'highlights from',
        'thoughts on',
        'introduction to'
    ]

    # Check if this looks like book/article notes
    has_indicator = any(indicator in text_lower for indicator in book_indicators)

    if not has_indicator:
        return None, None, None

    # Try to match against existing books
    best_match = None
    best_score = 0
    match_type = None

    for normalized_title, book_info in index['books'].items():
        # Check if normalized title appears in text
        if normalized_title in text_lower:
            score = len(normalized_title)  # Longer matches are better
            if score > best_score:
                best_score = score
                best_match = book_info
                match_type = 'book'

        # Check author name
        if book_info['author']:
            author_lower = book_info['author'].lower()
            if author_lower in text_lower and len(author_lower) > 3:
                score = len(author_lower) + 5  # Bonus for author match
                if score > best_score:
                    best_score = score
                    best_match = book_info
                    match_type = 'book'

    # Try to match against existing articles
    for normalized_title, article_info in index['articles'].items():
        if normalized_title in text_lower:
            score = len(normalized_title)
            if score > best_score:
                best_score = score
                best_match = article_info
                match_type = 'article'

        if article_info['author']:
            author_lower = article_info['author'].lower()
            if author_lower in text_lower and len(author_lower) > 3:
                score = len(author_lower) + 5
                if score > best_score:
                    best_score = score
                    best_match = article_info
                    match_type = 'article'

    if best_match:
        # Determine confidence based on match quality
        if best_score > 20:
            confidence = 'high'
        elif best_score > 10:
            confidence = 'medium'
        else:
            confidence = 'low'

        # Find the detected phrase for logging
        detected_phrase = None
        for indicator in book_indicators:
            if indicator in text_lower:
                # Extract ~50 chars around the indicator
                idx = text_lower.index(indicator)
                start = max(0, idx - 10)
                end = min(len(transcription), idx + 60)
                detected_phrase = transcription[start:end].strip()
                break

        match_info = {
            'file': best_match['file'],
            'title': best_match['title'],
            'author': best_match['author'],
            'detected_phrase': detected_phrase or transcription[:100]
        }

        return match_type, match_info, confidence

    return None, None, None


def parse_filename_context(filename):
    """Extract context from filename (e.g., book name)."""
    # Format: pkm-voice-{context}-{timestamp}.m4a
    # Or: pkm-voice-{timestamp}.m4a

    stem = filename.stem  # Remove extension
    parts = stem.split('-')

    # pkm-voice-timestamp format
    if len(parts) == 3:
        return None, None

    # pkm-voice-context-timestamp format
    if len(parts) >= 4:
        context = '-'.join(parts[2:-1])  # Everything between "voice" and timestamp
        return "book", context

    return None, None


def add_voice_note_to_book_or_article(transcription, audio_file, target_file, title):
    """Add voice note to existing book or article file."""
    try:
        with open(target_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # Format timestamp
        now = datetime.now()
        timestamp_str = now.strftime("%Y-%m-%d %I:%M %p")

        # Create voice note entry
        voice_note = f"\n**{timestamp_str}** - Voice note\n\n{transcription}\n\n---\n"

        # Find Voice Notes section or add it
        if "## Voice Notes" in content:
            # Add to existing section
            # Find the section and append
            voice_notes_match = re.search(r'(## Voice Notes.*?)(?=\n##|\Z)', content, re.DOTALL)
            if voice_notes_match:
                voice_notes_section = voice_notes_match.group(1)

                # Remove placeholder text if present
                if "*Voice notes will appear here" in voice_notes_section:
                    voice_notes_section = re.sub(
                        r'\*Voice notes will appear here.*?\n\n',
                        '',
                        voice_notes_section,
                        flags=re.DOTALL
                    )

                updated_section = voice_notes_section + voice_note
                content = content.replace(voice_notes_match.group(1), updated_section)
        else:
            # Add Voice Notes section before any existing content sections
            # Try to add after frontmatter and title
            frontmatter_end = content.find('---', 3)
            if frontmatter_end != -1:
                # Find where to insert (after title/header)
                insert_pos = content.find('\n## ', frontmatter_end)
                if insert_pos == -1:
                    # No sections yet, add at end
                    content += f"\n\n## Voice Notes\n{voice_note}"
                else:
                    # Insert before first section
                    content = content[:insert_pos] + f"\n\n## Voice Notes\n{voice_note}" + content[insert_pos:]

        # Write updated content
        with open(target_file, 'w', encoding='utf-8') as f:
            f.write(content)

        return True
    except Exception as e:
        print(f"Error adding voice note to {target_file}: {e}", file=sys.stderr)
        return False


def save_transcription_to_inbox(transcription, audio_file, context_type=None, context_value=None):
    """Save transcription to inbox/ as markdown file."""
    timestamp = datetime.now().strftime("%Y-%m-%d-%H%M%S")

    # Generate unique filename
    content_hash = hashlib.sha256(transcription.encode()).hexdigest()[:6]
    filename = f"voice-memo-{timestamp}-{content_hash}.md"
    filepath = INBOX_DIR / filename

    # Create frontmatter
    frontmatter_lines = [
        "---",
        "source: voice-memo",
        f"audio_file: {audio_file.name}",
        f"imported_date: {datetime.now(timezone.utc).isoformat()}",
    ]

    if context_type and context_value:
        frontmatter_lines.append(f"{context_type}: {context_value}")

    frontmatter_lines.append("---")
    frontmatter_lines.append("")

    frontmatter = "\n".join(frontmatter_lines)

    # Full content
    full_content = f"{frontmatter}\n{transcription}\n"

    try:
        filepath.write_text(full_content)
        return True
    except Exception as e:
        print(f"Error saving transcription: {e}", file=sys.stderr)
        return False


def archive_audio_file(audio_file):
    """Move audio file to archive after successful transcription."""
    try:
        archive_path = VOICE_ARCHIVE / audio_file.name
        audio_file.rename(archive_path)
        return True
    except Exception as e:
        print(f"Error archiving {audio_file.name}: {e}")
        return False


def log_transcription(audio_file, duration, cost, service):
    """Log transcription for cost tracking."""
    log_entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "file": audio_file.name,
        "duration_seconds": duration,
        "cost": cost,
        "service": service
    }

    logs = []
    if TRANSCRIPTION_LOG.exists():
        try:
            logs = json.loads(TRANSCRIPTION_LOG.read_text())
        except:
            logs = []

    logs.append(log_entry)
    TRANSCRIPTION_LOG.write_text(json.dumps(logs, indent=2))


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
    """Main transcription function."""
    print("=== Voice Memos Transcription ===", file=sys.stderr)

    # Track synced items for summary
    synced_items = []

    # Parse arguments
    dry_run = "--dry-run" in sys.argv
    auto_yes = "--yes" in sys.argv or "-y" in sys.argv or not sys.stdin.isatty()
    service = "local"  # Default to free local transcription

    for arg in sys.argv:
        if arg.startswith("--service="):
            service = arg.split("=")[1]

    # Check if voice inbox exists
    if not VOICE_INBOX.exists():
        error_msg = f"Voice inbox not found: {VOICE_INBOX}"
        print(f"\nError: {error_msg}", file=sys.stderr)
        print("\nCreate the folder:", file=sys.stderr)
        print(f"  mkdir -p '{VOICE_INBOX}'", file=sys.stderr)
        print("\nOr see: docs/VOICE_MEMOS_SETUP.md", file=sys.stderr)
        send_notification("Voice Memos Sync Failed", "Voice inbox folder not found", success=False)
        # Output error JSON
        output = {"source": "Voice Memos", "new": 0, "updated": 0, "errors": 1, "warnings": 0, "items": []}
        print(json.dumps(output, indent=2))
        sys.exit(1)

    # Find audio files
    audio_files = list(VOICE_INBOX.glob("*.m4a")) + list(VOICE_INBOX.glob("*.wav"))

    if not audio_files:
        print("No voice memos found", file=sys.stderr)
        send_notification("Voice Memos Sync", "No voice memos to transcribe", success=True)
        # Output JSON summary
        output = {"source": "Voice Memos", "new": 0, "updated": 0, "errors": 0, "warnings": 0, "items": []}
        print(json.dumps(output, indent=2))
        return

    print(f"Found {len(audio_files)} voice memo(s)\n", file=sys.stderr)

    # Estimate costs
    total_minutes, estimated_cost, durations = estimate_costs(audio_files, service)

    print(f"Total duration: {total_minutes:.1f} minutes", file=sys.stderr)
    print(f"Estimated cost: ${estimated_cost:.3f} ({service} API)", file=sys.stderr)

    if dry_run:
        print("\n[DRY RUN] No transcription performed", file=sys.stderr)
        print("\nFiles to transcribe:", file=sys.stderr)
        for audio_file in audio_files:
            duration = durations.get(audio_file, 0)
            print(f"  - {audio_file.name} ({duration:.1f}s)", file=sys.stderr)
        # Output JSON for dry run
        output = {"source": "Voice Memos", "new": 0, "updated": 0, "errors": 0, "warnings": 0, "items": []}
        print(json.dumps(output, indent=2))
        return

    # Ask for confirmation (unless auto-confirmed)
    if not auto_yes:
        print(f"\nProceed with transcription? [y/N]: ", end="", flush=True, file=sys.stderr)
        response = input().strip().lower()

        if response != 'y':
            print("Transcription cancelled", file=sys.stderr)
            # Output JSON for cancelled
            output = {"source": "Voice Memos", "new": 0, "updated": 0, "errors": 0, "warnings": 0, "items": []}
            print(json.dumps(output, indent=2))
            return
    else:
        print("\nAuto-confirmed, proceeding with transcription...", file=sys.stderr)

    print("\nTranscribing...", file=sys.stderr)

    # Load book/article index for intelligent routing
    print("Loading book/article index for content detection...", file=sys.stderr)
    index = load_books_and_articles_index()
    print(f"Loaded {len(index['books'])} books, {len(index['articles'])} articles\n", file=sys.stderr)

    # Transcribe each file
    transcribed_count = 0
    failed_count = 0
    total_cost = 0
    routed_to_books = []
    routed_to_articles = []

    for i, audio_file in enumerate(audio_files, 1):
        print(f"\n[{i}/{len(audio_files)}] {audio_file.name}", file=sys.stderr)

        # Extract context from filename
        context_type, context_value = parse_filename_context(audio_file)
        if context_type:
            print(f"  Context: {context_type}={context_value}", file=sys.stderr)

        # Transcribe
        print("  Transcribing...", end="", flush=True, file=sys.stderr)
        transcription = transcribe_audio(audio_file, service)

        if transcription:
            print(" ✓", file=sys.stderr)
            print(f"  Preview: {transcription[:100]}...", file=sys.stderr)

            # Detect if this is about a book or article
            ref_type, match_info, confidence = detect_book_or_article_reference(transcription, index)

            saved = False
            destination = "inbox"

            if ref_type and match_info:
                # Route to book or article
                print(f"  Detected {ref_type}: '{match_info['title']}' (confidence: {confidence})", file=sys.stderr)
                if add_voice_note_to_book_or_article(transcription, audio_file, match_info['file'], match_info['title']):
                    print(f"  Added to {ref_type}: {match_info['file'].name} ✓", file=sys.stderr)
                    saved = True
                    destination = ref_type

                    # Track routing
                    routing_info = {
                        "filename": audio_file.name,
                        "transcription": transcription,
                        "detected_type": ref_type,
                        "detected_title": match_info['title'],
                        "detected_author": match_info['author'],
                        "detected_phrase": match_info['detected_phrase'],
                        "confidence": confidence,
                        "routed_to": str(match_info['file'])
                    }

                    if ref_type == 'book':
                        routed_to_books.append(routing_info)
                    else:
                        routed_to_articles.append(routing_info)
                else:
                    print(f"  Failed to add to {ref_type}, falling back to inbox", file=sys.stderr)

            # Fallback to inbox if not routed or failed
            if not saved:
                if save_transcription_to_inbox(transcription, audio_file, context_type, context_value):
                    print("  Saved to inbox/ ✓", file=sys.stderr)
                    saved = True
                    destination = "inbox"

                    # Add to synced items
                    synced_items.append({
                        "filename": audio_file.name,
                        "transcription": transcription,
                        "destination": "inbox"
                    })

            if saved:
                # Archive audio
                if archive_audio_file(audio_file):
                    print("  Archived ✓", file=sys.stderr)

                # Log transcription
                duration = durations.get(audio_file, 0)
                cost = (duration / 60) * TRANSCRIPTION_RATES[service]
                log_transcription(audio_file, duration, cost, service)
                total_cost += cost

                transcribed_count += 1
            else:
                print("  Failed to save ✗", file=sys.stderr)
                failed_count += 1
        else:
            print(" ✗ Failed", file=sys.stderr)
            failed_count += 1

    # Summary
    print("\n=== Transcription Complete ===", file=sys.stderr)
    print(f"Transcribed: {transcribed_count} voice memo(s)", file=sys.stderr)
    print(f"Failed: {failed_count}", file=sys.stderr)
    print(f"Actual cost: ${total_cost:.3f}", file=sys.stderr)
    print(f"\nTranscriptions saved to: {INBOX_DIR}/", file=sys.stderr)
    print(f"Audio files archived to: {VOICE_ARCHIVE}/", file=sys.stderr)

    # Notification
    if transcribed_count > 0:
        send_notification(
            "Voice Memos Transcription Complete",
            f"✓ Transcribed {transcribed_count} memo(s) (${total_cost:.2f})",
            success=True
        )
    else:
        send_notification(
            "Voice Memos Transcription",
            "No memos transcribed",
            success=False
        )

    # Output JSON summary to stdout for cmd_sync to parse
    output = {
        "source": "Voice Memos",
        "new": transcribed_count,
        "updated": 0,
        "errors": failed_count,
        "warnings": 0,
        "items": synced_items,
        "routed_to_books": routed_to_books,
        "routed_to_articles": routed_to_articles
    }
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
