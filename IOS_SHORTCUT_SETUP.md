# iOS Shortcut Setup for Reading Sessions

This guide shows you how to set up an iPhone shortcut to start reading sessions with a single tap or action button press.

## Prerequisites

1. Mac web server running (see main README for setup)
2. iPhone on same WiFi network as Mac
3. iOS Shortcuts app (pre-installed on all iPhones)

## Method 1: Action Button Shortcut (iPhone 15 Pro and newer)

### Step 1: Find Your Mac's IP Address

On your Mac, the web server shows the IP address when it starts. Or run:

```bash
ifconfig | grep "inet " | grep -v 127.0.0.1
```

Look for something like `192.168.1.XXX`

### Step 2: Create the Shortcut

1. Open **Shortcuts** app on iPhone
2. Tap **+** to create new shortcut
3. Tap **Add Action**
4. Search for **"URL"** and add the **URL** action
5. Enter: `http://YOUR-MAC-IP:5000/session`
   - Example: `http://192.168.1.100:5000/session`
6. Search for **"Open URLs"** and add it
7. Tap the settings icon (3 dots) at top
8. Name it: **"Reading Session"**
9. Tap **Done**

### Step 3: Assign to Action Button

1. Go to **Settings** > **Action Button**
2. Scroll to **Shortcut**
3. Select your **Reading Session** shortcut
4. Done!

Now press your Action Button to instantly start a reading session!

---

## Method 2: Home Screen Shortcut (All iPhones)

### Option A: Simple Shortcut

Same as above, but instead of Action Button:

1. On the shortcut's settings page, tap **Add to Home Screen**
2. Choose an icon and name
3. Tap **Add**

Now tap the home screen icon to start a session!

### Option B: Interactive Shortcut (More features)

Create a more advanced shortcut:

1. **Get Current Book**
   ```
   URL: http://YOUR-MAC-IP:5000/api/current-book
   Get Contents of URL (GET request)
   ```

2. **Check if Book is Set**
   ```
   If [Get Contents of URL] contains "error"
   Then:
     - Show Alert: "No book set. Please set a book first."
     - URL: http://YOUR-MAC-IP:5000
     - Open URLs
     - Stop Shortcut
   End If
   ```

3. **Open Session**
   ```
   URL: http://YOUR-MAC-IP:5000/session
   Open URLs
   ```

4. **Keep Screen Awake (Optional)**
   ```
   Set Screen Brightness to 50%
   ```

---

## Method 3: Siri Voice Command

After creating your shortcut:

1. Open the shortcut
2. Tap settings (3 dots)
3. Tap **Add to Siri**
4. Record phrase: **"Start reading"** or **"Book note"**

Now say: **"Hey Siri, start reading"** to launch!

---

## Method 4: Widget (Quick Access)

1. Create your shortcut as above
2. Long-press empty area on Home Screen
3. Tap **+** in top corner
4. Search for **Shortcuts**
5. Choose widget size
6. Add to home screen
7. Long-press widget > **Edit Widget**
8. Select your **Reading Session** shortcut

---

## Method 5: Back Tap (Accessibility Feature)

1. Go to **Settings** > **Accessibility** > **Touch**
2. Scroll to **Back Tap**
3. Choose **Double Tap** or **Triple Tap**
4. Select **Shortcuts** > **Reading Session**

Now double/triple tap the back of your iPhone to start!

---

## Advanced: Bookmark to Home Screen (No Shortcuts App)

If you prefer not to use Shortcuts:

1. Open Safari on iPhone
2. Go to `http://YOUR-MAC-IP:5000/session`
3. Tap the **Share** button
4. Scroll down and tap **Add to Home Screen**
5. Name it **"Reading"**
6. Tap **Add**

Now tap the icon to open directly in Safari!

---

## Troubleshooting

### Can't connect to Mac

**Check WiFi:**
- Ensure iPhone and Mac are on same WiFi network
- Try opening `http://YOUR-MAC-IP:5000` in Safari first

**Check Server:**
- On Mac, run: `curl http://localhost:5000`
- Should see HTML output
- If not, restart server: `./setup_service.sh`

**Firewall:**
- Go to **System Preferences** > **Security & Privacy** > **Firewall**
- If enabled, add Python to allowed apps

### Microphone Not Working

1. When prompted, tap **Allow** for microphone access
2. If missed, go to **Settings** > **Safari** > **Microphone**
3. Set to **Ask** or **Allow**

### Speech Recognition Not Starting

- **Use Safari** (Web Speech API works best in Safari on iOS)
- Chrome/Firefox may not support continuous recognition
- Check microphone permissions in Settings

### Session Keeps Stopping

- Prevent phone from sleeping: go to **Settings** > **Display & Brightness** > **Auto-Lock** > **Never** (while reading)
- Or keep phone plugged in
- The web page requests "wake lock" but iOS may not honor it

---

## Tips for Best Experience

1. **Test First**: Open the URL in Safari manually to grant microphone permissions before using shortcut
2. **Keep Screen On**: Set Auto-Lock to "Never" during reading sessions
3. **Place Phone Nearby**: Within 1-2 feet for best voice recognition
4. **Speak Clearly**: Pause briefly between notes (2 seconds triggers auto-save)
5. **Use Page Numbers**: Say "Page 47" or "Chapter 3" in your notes for context
6. **End Session**: Tap "End Session" button or just close the browser tab when done

---

## Sample Workflow

1. Sit down to read
2. Press Action Button (or tap shortcut)
3. Safari opens showing "LISTENING - [Your Book]"
4. Place phone on table nearby
5. Read your book
6. When you want to note something, speak:
   - "Page 47: This quote about consciousness is fascinating"
   - *System automatically saves after you stop speaking*
7. Continue reading and speaking notes
8. When done, tap "End Session"
9. All notes are in `inbox/` folder, linked to your book

---

## Going Further

### Make It Work Anywhere (Not Just Home WiFi)

Use Cloudflare Tunnel (free):

1. Install: `brew install cloudflare/cloudflare/cloudflared`
2. Run: `cloudflared tunnel --url http://localhost:5000`
3. Use the provided URL (e.g., `https://random-name.trycloudflare.com`) in your shortcut

Now works from anywhere with internet!

### Auto-Process Notes

Add to your Mac's crontab to auto-process inbox:

```bash
# Edit crontab
crontab -e

# Add line to process notes every hour:
0 * * * * cd /path/to/PKM && python3 scripts/process_inbox.py
```

---

## Questions?

Check the main README.md for full documentation and troubleshooting.
