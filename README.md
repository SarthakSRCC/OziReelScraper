# Instagram Video Scraper

A clean, ethical Instagram video scraper built with Playwright and Flask.

## 🎯 Features

✅ **Account Mode** - Use saved session cookies (logged in)  
✅ **No-Account Mode** - Scrape public profiles without login  
✅ **Two Scraping Strategies** - Basic (fast) and Advanced (click-through)  
✅ **Web UI** - Simple Flask interface for easy usage  
✅ **No Credential Leakage** - Manual login, no passwords in code  
✅ **Logging** - Full logging to `logs/app.log`  

## 📁 Project Structure

```
insta_tool/
├── app.py              # Flask UI + controller
├── scraper.py          # Playwright scraping logic
├── browser.py          # Browser/session handling
├── manual_login.py     # One-time login script
├── requirements.txt    # Python dependencies
├── logs/
│   └── app.log        # Application logs
└── sessions/
    └── ig.json        # Saved cookies (after manual login)
```

## 🚀 Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
playwright install chromium
```

### 2. (Optional) Save Your Instagram Session

If you want to use **Account Mode** (for private profiles or better access):

```bash
python manual_login.py
```

- Browser will open
- Log into Instagram manually
- Press Enter in terminal
- Session saved to `sessions/ig.json`

### 3. Run the Application

```bash
python app.py
```

Open http://127.0.0.1:5000 in your browser

## 🎮 Usage

### Web UI

1. Enter an Instagram username (without @)
2. Select mode:
   - **No Account**: Public profiles only
   - **Account**: Use saved session
3. Select strategy:
   - **Basic**: Fast, passive scraping
   - **Advanced**: Clicks through posts (slower but more thorough)
4. Click "Start Scraping"
5. Video URLs will appear (click to open)

### Programmatic Usage

```python
from browser import get_context
from scraper import scrape_profile

# Use account mode
browser, context = get_context(account_mode=True)
page = context.new_page()

videos = scrape_profile(page, "username")
print(f"Found {len(videos)} videos")

for url in videos:
    print(url)

browser.close()
```

## ⚙️ How It Works

1. **Browser Manager** (`browser.py`)
   - Launches Chromium with anti-detection settings
   - Loads saved session if in account mode
   - Creates fresh context for no-account mode

2. **Scraper** (`scraper.py`)
   - Opens Instagram profile
   - Scrolls to load content
   - Captures `.mp4` URLs from network responses
   - Advanced mode clicks posts to trigger video loading

3. **Web UI** (`app.py`)
   - Flask server with simple HTML interface
   - Handles mode selection
   - Displays results with clickable links

## 🛡️ Ethical Design

- **No credential storage** - Manual login only
- **Rate limiting friendly** - Slow scrolling, delays built-in
- **Public-first** - Works without login for public profiles
- **User-controlled** - You decide what to scrape
- **No automation** - Manual interaction required for login

## 📝 Logs

All activity is logged to `logs/app.log`:

```
2025-12-18 19:40:00 - Opening https://www.instagram.com/username/
2025-12-18 19:40:05 - Scroll 1/5 completed
2025-12-18 19:40:15 - Captured video URL: https://...
2025-12-18 19:40:25 - Found 3 unique video(s)
```

## 🚨 Important Notes

### Lower Ban Risk
- Uses realistic user agent
- Slow, human-like scrolling
- No mass automation
- Session-based (if using account mode)

### Limitations
- Only captures videos in feed/grid
- Private profiles need account mode
- Instagram may rate limit if overused
- Session expires if you log out

### What This Won't Do
- Mass scraping hundreds of profiles
- Download videos automatically (just gives URLs)
- Work with ad-heavy or sponsored content
- Bypass Instagram's rate limits

## 🔧 Advanced Configuration

### Add Rate Limiting

Edit `scraper.py` and increase sleep times:

```python
time.sleep(10)  # Increase delays
```

### Add Proxy Support

Edit `browser.py`:

```python
context = browser.new_context(
    proxy={
        "server": "http://proxy-server:port",
        "username": "user",
        "password": "pass"
    }
)
```

### Save Videos Automatically

Add download logic in `app.py`:

```python
import requests

for video_url in videos:
    r = requests.get(video_url)
    with open(f"downloads/{username}_{i}.mp4", "wb") as f:
        f.write(r.content)
```

## 🤝 Next Steps (If You Want)

- [ ] Add metadata extraction (likes, comments)
- [ ] Add queueing for multiple profiles
- [ ] Add download functionality
- [ ] Add progress bars
- [ ] Add export to CSV/JSON

## ❓ Troubleshooting

### "Session file not found"
Run `python manual_login.py` first

### "No videos found"
- Try Advanced mode
- Check if profile has videos
- Use Account mode for private profiles

### Browser doesn't open
```bash
playwright install chromium
```

### Rate limited by Instagram
- Reduce scraping frequency
- Add longer delays
- Use account mode with valid session

## 📜 License

For internal/personal use. Don't abuse Instagram's Terms of Service.

---

**Built with:** Playwright + Flask  
**Philosophy:** Ethical scraping, no credential leakage, user control
