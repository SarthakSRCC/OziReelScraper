"""
Browser manager for Instagram scraping
Handles both account mode (with saved session) and no-account mode
"""
from playwright.sync_api import sync_playwright
import os
import logging

logger = logging.getLogger(__name__)


def get_context(account_mode: bool):
    """
    Get browser context based on mode
    
    Args:
        account_mode: If True, load saved session from browser profile
                     If False, use fresh context
    
    Returns:
        tuple: (browser, context)
    """
    p = sync_playwright().start()
    
    # Launch regular browser (more stable than persistent context)
    browser = p.chromium.launch(
        headless=False,
        args=[
            '--disable-blink-features=AutomationControlled',
            '--no-sandbox',
            '--disable-web-security',  # Help with Instagram
            '--disable-features=IsolateOrigins,site-per-process'  # Better compatibility
        ]
    )
    
    if account_mode:
        # Load session from browser profile if it exists
        profile_dir = "browser_profile"
        session_file = os.path.join(profile_dir, "state.json")
        
        if os.path.exists(session_file):
            logger.info(f"Loading session from {session_file}")
            context = browser.new_context(
                storage_state=session_file,
                viewport={'width': 1280, 'height': 720},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            )
        else:
            logger.warning(f"No session file found at {session_file}. Run manual_login.py first!")
            logger.info("Creating fresh context for now...")
            context = browser.new_context(
                viewport={'width': 1280, 'height': 720},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            )
    else:
        # No account mode - fresh context
        logger.info("Creating fresh browser context (no account)")
        context = browser.new_context(
            viewport={'width': 1280, 'height': 720},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
    
    return browser, context
