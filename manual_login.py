"""
Manual login script for Instagram
Run this once to save your session cookies
NO PASSWORDS IN CODE - you log in manually in the browser
"""
from playwright.sync_api import sync_playwright
import os

def save_instagram_session():
    """
    Opens Instagram in a browser for manual login
    Saves the session state to browser_profile/state.json
    """
    print("=" * 60)
    print("Instagram Manual Login - Session Saver")
    print("=" * 60)
    print()
    print("Instructions:")
    print("1. A browser window will open")
    print("2. Log into your Instagram account manually")
    print("3. Wait until you're fully logged in (see your feed)")
    print("4. Come back to this terminal and press Enter")
    print("5. Your session will be saved to browser_profile/state.json")
    print()
    print("=" * 60)
    print()
    
    profile_dir = "browser_profile"
    os.makedirs(profile_dir, exist_ok=True)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=False,
            args=['--disable-blink-features=AutomationControlled']
        )
        
        context = browser.new_context(
            viewport={'width': 1280, 'height': 720},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        
        page = context.new_page()
        
        print("Opening Instagram...")
        page.goto("https://www.instagram.com/")
        
        print()
        print(">>> Log in manually in the browser window <<<")
        print(">>> Then press Enter here <<<")
        print()
        
        input("Press Enter after logging in...")
        
        # Save the session state
        session_file = os.path.join(profile_dir, "state.json")
        context.storage_state(path=session_file)
        
        # Show proof that cookies are saved
        cookies = context.cookies()
        print()
        print("✓ Session saved successfully!")
        print(f"✓ Location: {session_file}")
        print(f"✓ Saved {len(cookies)} cookies")
        print()
        
        # Show some Instagram-specific cookies as proof
        ig_cookies = [c['name'] for c in cookies if 'instagram' in c.get('domain', '').lower()]
        if ig_cookies:
            print(f"✓ Instagram cookies found: {', '.join(ig_cookies[:5])}")
            print()
        
        print("You can now use 'Account Mode' in the scraper app")
        print("Your session will persist until you log out or Instagram expires it")
        print()
        
        browser.close()
        
    print("Done! You can close this window.")


if __name__ == "__main__":
    try:
        save_instagram_session()
    except KeyboardInterrupt:
        print("\n\nCancelled by user")
    except Exception as e:
        print(f"\n\nError: {e}")
        print("Please try again or check your internet connection")
