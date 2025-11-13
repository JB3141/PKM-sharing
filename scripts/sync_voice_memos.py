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
        print(f"Error saving transcription: {e}")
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
    print("=== Voice Memos Transcription ===")

    # Parse arguments
    dry_run = "--dry-run" in sys.argv
    service = "local"  # Default to free local transcription

    for arg in sys.argv:
        if arg.startswith("--service="):
            service = arg.split("=")[1]

    # Check if voice inbox exists
    if not VOICE_INBOX.exists():
        error_msg = f"Voice inbox not found: {VOICE_INBOX}"
        print(f"\nError: {error_msg}")
        print("\nCreate the folder:")
        print(f"  mkdir -p '{VOICE_INBOX}'")
        print("\nOr see: docs/VOICE_MEMOS_SETUP.md")
        send_notification("Voice Memos Sync Failed", "Voice inbox folder not found", success=False)
        sys.exit(1)

    # Find audio files
    audio_files = list(VOICE_INBOX.glob("*.m4a")) + list(VOICE_INBOX.glob("*.wav"))

    if not audio_files:
        print("No voice memos found")
        send_notification("Voice Memos Sync", "No voice memos to transcribe", success=True)
        return

    print(f"Found {len(audio_files)} voice memo(s)\n")

    # Estimate costs
    total_minutes, estimated_cost, durations = estimate_costs(audio_files, service)

    print(f"Total duration: {total_minutes:.1f} minutes")
    print(f"Estimated cost: ${estimated_cost:.3f} ({service} API)")

    if dry_run:
        print("\n[DRY RUN] No transcription performed")
        print("\nFiles to transcribe:")
        for audio_file in audio_files:
            duration = durations.get(audio_file, 0)
            print(f"  - {audio_file.name} ({duration:.1f}s)")
        return

    # Ask for confirmation
    print(f"\nProceed with transcription? [y/N]: ", end="", flush=True)
    response = input().strip().lower()

    if response != 'y':
        print("Transcription cancelled")
        return

    print("\nTranscribing...")

    # Transcribe each file
    transcribed_count = 0
    failed_count = 0
    total_cost = 0

    for i, audio_file in enumerate(audio_files, 1):
        print(f"\n[{i}/{len(audio_files)}] {audio_file.name}")

        # Extract context from filename
        context_type, context_value = parse_filename_context(audio_file)
        if context_type:
            print(f"  Context: {context_type}={context_value}")

        # Transcribe
        print("  Transcribing...", end="", flush=True)
        transcription = transcribe_audio(audio_file, service)

        if transcription:
            print(" ✓")
            print(f"  Preview: {transcription[:100]}...")

            # Save to inbox
            if save_transcription_to_inbox(transcription, audio_file, context_type, context_value):
                print("  Saved to inbox/ ✓")

                # Archive audio
                if archive_audio_file(audio_file):
                    print("  Archived ✓")

                # Log transcription
                duration = durations.get(audio_file, 0)
                cost = (duration / 60) * TRANSCRIPTION_RATES[service]
                log_transcription(audio_file, duration, cost, service)
                total_cost += cost

                transcribed_count += 1
            else:
                print("  Failed to save ✗")
                failed_count += 1
        else:
            print(" ✗ Failed")
            failed_count += 1

    # Summary
    print("\n=== Transcription Complete ===")
    print(f"Transcribed: {transcribed_count} voice memo(s)")
    print(f"Failed: {failed_count}")
    print(f"Actual cost: ${total_cost:.3f}")
    print(f"\nTranscriptions saved to: {INBOX_DIR}/")
    print(f"Audio files archived to: {VOICE_ARCHIVE}/")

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


if __name__ == "__main__":
    main()
