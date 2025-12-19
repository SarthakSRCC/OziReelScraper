# Quick Setup Guide

## Step 1: Install Dependencies

Open terminal in the `insta_tool` directory and run:

```bash
pip install -r requirements.txt
playwright install chromium
```

## Step 2: Choose Your Mode

### Option A: No-Account Mode (Public Profiles Only)
- No setup needed!
- Just run `python app.py` and use "No Account" mode
- Works for public Instagram profiles

### Option B: Account Mode (Private Profiles + Better Access)
- Run `python manual_login.py`
- Log into Instagram manually in the browser
- Press Enter to save your session
- Now you can use "Account Mode" in the app

## Step 3: Run the App

```bash
python app.py
```

Open http://127.0.0.1:5000 in your browser

## That's It! 🎉

Enter a username, choose your mode, and start scraping!

## Troubleshooting

**"playwright: command not found"**
```bash
pip install playwright
playwright install chromium
```

**"Session file not found" error**
- Run `python manual_login.py` first
- Make sure you press Enter AFTER logging in

**No videos found**
- Try "Advanced" scraping mode
- Check if the profile actually has videos
- Use Account mode for private profiles
