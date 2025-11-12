# Voice Memos Setup Guide

Quick voice capture for your PKM system using iPhone Action Button.

## Overview

**Flow:** Press Action Button → Record voice note → Auto-saves to iCloud → Weekly transcription → Appears in inbox/

**Cost:** ~$0.006/minute via Whisper API (typically $0.30-0.60/week for moderate use)

---

## Step 1: Create iCloud Folder

1. Open **Files app** on iPhone
2. Navigate to **iCloud Drive**
3. Create folder: `PKM/voice-inbox/`

---

## Step 2: Create iOS Shortcut

### Option A: Action Button (iPhone 15 Pro+)

1. **Open Shortcuts app**
2. Tap **+** (top right) to create new shortcut
3. **Add these actions:**

   ```
   1. Record Audio
      - Stop on Tap: ON
      - Finish Recording With: Tap to stop

   2. Set Variable
      - Name: Recording
      - Value: [Recorded Audio from above]

   3. Format Date
      - Date: Current Date
      - Format: Custom
      - Format String: yyyy-MM-dd-HHmmss

   4. Set Variable
      - Name: Timestamp
      - Value: [Formatted Date from above]

   5. Set Name
      - Input: Recording variable
      - Name: pkm-voice-[Timestamp].m4a
      - [Tip: Use "Insert Variable" for Timestamp]

   6. Save File
      - File: [Recording with new name]
      - Destination: iCloud Drive/PKM/voice-inbox/
      - Overwrite if File Exists: NO

   7. Show Notification
      - Text: "Voice note saved to PKM"
   ```

4. **Name the shortcut:** "PKM Voice Note"
5. Tap shortcut icon → **Rename** → "PKM Voice Note"
6. Done!

### Option B: Back Tap (All iPhones)

If you don't have Action Button:

1. Create shortcut as above
2. Go to **Settings → Accessibility → Touch → Back Tap**
3. Choose **Double Tap** or **Triple Tap**
4. Select **PKM Voice Note** shortcut

---

## Step 3: Assign to Action Button

1. **Settings → Action Button**
2. Swipe to **Shortcut**
3. Select **PKM Voice Note**
4. Done!

**Usage:** Press and hold Action Button → Record → Tap screen to stop

---

## Step 4: Test the Shortcut

1. Press Action Button
2. Say something: "Test voice memo for PKM system"
3. Tap screen to stop
4. Check notification: "Voice note saved to PKM"
5. **Verify:** Open Files app → iCloud Drive/PKM/voice-inbox/ → Should see `pkm-voice-2024-11-12-173045.m4a`

---

## Step 5: Weekly Transcription

Voice memos are transcribed during your weekly sync routine:

```bash
# Part of weekly sync
python scripts/sync_voice_memos.py

# Output:
Found 8 voice notes to transcribe:
  Total duration: 6.2 minutes
  Estimated cost: $0.037 (Whisper API)

Proceed with transcription? [y/N]: y

Transcribing... ✓
Saved 8 transcriptions to inbox/
```

After transcription, use your existing inbox processor:

```bash
python scripts/process_inbox.py
```

---

## Advanced: Book Context

When taking notes while reading, you can add book context:

### Enhanced Shortcut (Optional)

Add before "Record Audio":

```
1. Ask for Input
   - Question: "Which book?"
   - Default: [Leave empty or use "general"]

2. Set Variable
   - Name: BookContext
   - Value: [Provided Input]
```

Then in "Set Name" action:
```
Name: pkm-voice-[BookContext]-[Timestamp].m4a
```

This way, voice notes automatically associate with the book you're reading!

---

## Troubleshooting

### Voice memos not appearing in iCloud

- Check **Settings → [Your Name] → iCloud → iCloud Drive** is ON
- Check **Files** app has permission
- Try recording in Files app directly first

### Action Button not working

- Make sure shortcut has microphone permission
- Settings → Privacy → Microphone → Shortcuts → ON
- Restart Shortcuts app

### Transcription errors

- Check audio file is valid (playable in Files app)
- Check Whisper API key in `.metadata/openai-api-key.txt`
- Check audio isn't too long (Whisper limit: 25MB)

---

## Tips

### Naming Convention

Files are named: `pkm-voice-{timestamp}.m4a`
- Example: `pkm-voice-2024-11-12-143022.m4a`
- With book context: `pkm-voice-{book}-{timestamp}.m4a`

### File Management

Voice files are automatically moved to `.metadata/voice-archive/` after transcription.

### Cost Control

If you want to review before transcribing, run with `--dry-run`:

```bash
python scripts/sync_voice_memos.py --dry-run

# Shows:
Found 15 voice notes (12.3 minutes)
Estimated cost: $0.074
[No transcription performed]
```

---

## Alternative Shortcuts

You can also create variants:

### Lock Screen Widget

1. Long press lock screen → Customize
2. Add widget → Shortcuts
3. Select "PKM Voice Note"
4. Now tap widget from lock screen

### Siri

Just name your shortcut "PKM Voice Note" and say:
```
"Hey Siri, PKM voice note"
```

---

## Next Steps

Once set up:
1. Record voice notes throughout the week
2. Run weekly sync (includes transcription)
3. Process inbox items as usual
4. Voice notes appear in book files or as standalone items
