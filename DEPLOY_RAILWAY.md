# Deploying to Railway

This guide will help you deploy the Instagram Video Scraper to Railway.

## Prerequisites
1. A GitHub account.
2. A Railway account (railway.app).
3. Git installed and configured locally.

## Step 1: Prepare Your Session
Since Railway servers cannot solve CAPTCHAs or log you in manually, you MUST upload your local login session.

1. Run the manual login script locally:
   ```bash
   python manual_login.py
   ```
2. Log in to Instagram in the popup window.
3. Close the window when asked. This saves your session to `browser_profile/state.json`.

## Step 2: Push Code to GitHub
Open your terminal in the project folder (`insta_tool`) and run:

```bash
# Initialize git repo
git init

# Add all files (including your session file)
git add .

# Commit changes
git commit -m "Initial deploy with session"

# Create a new repository on GitHub.com and copy the URL
# Then replace YOUR_REPO_URL below:
git remote add origin YOUR_REPO_URL
git branch -M main
git push -u origin main
```

## Step 3: Deploy on Railway
1. Go to [Railway.app](https://railway.app/).
2. Click **"New Project"** -> **"Deploy from GitHub repo"**.
3. Select the repository you just created.
4. Railway will automatically detect the Python app.
5. Click **"Deploy Now"**.

## Step 4: Configuration (Important!)
Railway will start building. The first build takes a few minutes because it installs the browser.

Once deployed, Railway will give you a public URL (e.g., `https://insta-tool-production.up.railway.app`).
Open that URL to use your scraper!

## ⚠️ Important Warnings
1. **IP Blocking**: Instagram detects data center IPs (like Railway's). Your request might get blocked or require a login challenge. If this happens, you will see errors in the logs.
   - *Solution*: Use a residential proxy (advanced) or stick to running it locally.
2. **Session Expiry**: Your uploaded `state.json` might expire after a few days/weeks. You will need to re-run Step 1 and push the new file to GitHub to update the session.
