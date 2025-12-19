"""
Instagram scraper logic
Extracts video URLs from Instagram profiles using Playwright
"""
import time
import logging
from typing import List

logger = logging.getLogger(__name__)


def scrape_profile(page, username: str) -> List[str]:
    """
    Scrape video URLs from an Instagram profile
    
    Args:
        page: Playwright page object
        username: Instagram username to scrape
    
    Returns:
        List of unique video URLs found
    """
    url = f"https://www.instagram.com/{username}/"
    logger.info(f"Opening {url}")
    
    try:
        # Check if page is still valid
        if page.is_closed():
            logger.error("Page was already closed before navigation!")
            return []
        
        logger.info("Navigating to Instagram profile...")
        page.goto(url, timeout=60000, wait_until="domcontentloaded")
        time.sleep(5) # Explicit wait for hydration
        
        # Check if redirected to login
        if "login" in page.url:
            logger.warning("Redirected to login page! Public scraping might be blocked.")
            page.screenshot(path="logs/login_redirect.png")
            return []

        logger.info(f"Page loaded: {page.title()}")
        
    except Exception as e:
        logger.error(f"Failed to load page: {e}")
        logger.error(f"Error type: {type(e).__name__}")
        try:
            page.screenshot(path="logs/load_error.png")
        except:
            logger.error("Could not take screenshot - page may be closed")
        return []
    # Start capturing responses BEFORE we start scrolling
    videos = []
    
    def capture_response(response):
        """Capture video URLs ONLY from API JSON to ensure High Quality + Audio"""
        try:
            url = response.url
            content_type = response.headers.get("content-type", "").lower()
            
            # STRATEGY 1: High-Quality JSON Extraction
            # We look for 'video_versions' which contains the progressive download links (Audio+Video)
            # and pick the highest resolution one.
            if "application/json" in content_type and ("graphql" in url or "feed" in url or "clips" in url):
                try:
                    data = response.json()
                    
                    # Recursively find 'video_versions' lists
                    def find_video_versions(obj):
                        results = []
                        if isinstance(obj, dict):
                            if 'video_versions' in obj and isinstance(obj['video_versions'], list):
                                results.append(obj['video_versions'])
                            
                            for k, v in obj.items():
                                results.extend(find_video_versions(v))
                        elif isinstance(obj, list):
                            for item in obj:
                                results.extend(find_video_versions(item))
                        return results

                    version_lists = find_video_versions(data)
                    
                    for versions in version_lists:
                        if not versions: continue
                        
                        # Sort by width * height (Resolution) Descending
                        best_quality = sorted(versions, key=lambda x: x.get('width', 0) * x.get('height', 0), reverse=True)[0]
                        link = best_quality.get('url')
                        
                        if link:
                            link = link.replace("\\u0026", "&")
                            if link not in videos:
                                videos.append(link)
                                width = best_quality.get('width', '?')
                                height = best_quality.get('height', '?')
                                logger.info(f"🌟 Captured HQ VIDEO ({width}x{height}): {link[:40]}...")
                except:
                    pass

            # STRATEGY 2: RAW STREAMS DISABLED
            # We are disabling raw stream capture because it picks up DASH segments 
            # (separate audio/video) which causes user issues.
            # We rely 100% on the JSON methodology for now.
            
        except Exception as e:
            pass
    
    page.on("response", capture_response)

    # High-capacity scrolling
    logger.info("🚀 Starting deep-profile infinite scroll with Anti-Stuck logic...")
    max_scrolls = 500
    scroll_pause_time = 3.0
    
    last_height = page.evaluate("document.body.scrollHeight")
    last_video_count = 0
    stuck_counter = 0  # How many scrolls have we had same # of videos?

    for i in range(max_scrolls):
        current_videos = len(videos)
        
        # 1. Check if we are "stuck" (scrolls happening, but no new videos found)
        if current_videos == last_video_count:
            stuck_counter += 1
            if stuck_counter >= 3:
                 logger.warning(f"⚠️ Stuck at {current_videos} videos for {stuck_counter} scrolls. Attempting recovery...")
                 
                 # Recovery Maneuver
                 page.mouse.move(500, 500)
                 page.mouse.wheel(0, -2000)
                 time.sleep(1)
                 page.mouse.wheel(0, 3000)
                 time.sleep(1)
                 page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                 
                 # Exit faster if recovery isn't working
                 if stuck_counter >= 4:  # Reduced from 10 to 4
                     logger.info("🛑 No new videos found after recovery. Assuming end of profile.")
                     break
        else:
             stuck_counter = 0
             last_video_count = current_videos

        # 2. Check for "Retry" buttons
        try:
            retry_selectors = ['button:has-text("Try again")', 'button:has-text("Reload")']
            for selector in retry_selectors:
                if page.is_visible(selector, timeout=500):
                    page.click(selector)
                    time.sleep(5)
        except:
             pass

        # 3. Standard Scroll
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        time.sleep(0.5)
        
        # Small random micro-scrolls to mimic human reading
        for _ in range(2):
            page.mouse.wheel(0, 1000)
            time.sleep(1)
            
        time.sleep(scroll_pause_time)
        
        # 4. Terminal Feedback
        if (i + 1) % 2 == 0:
            print(f">>> PROGRESS: Scrolled {i+1} times | Found {len(videos)} videos (Stuck: {stuck_counter})")

        # 5. Success Check (Height-based)
        new_height = page.evaluate("document.body.scrollHeight")
        if new_height == last_height and stuck_counter == 0:
             # Just height stuck, but maybe getting videos? 
             # If height stuck AND video count stuck -> We are done.
             pass 
        last_height = new_height

    logger.info("Finishing capture...")
    time.sleep(5)
    
    # Remove duplicates
    unique_videos = list(dict.fromkeys(videos))
    logger.info(f"Total unique videos found: {len(unique_videos)}")
    
    if not unique_videos:
        logger.warning("No videos found! Taking debug screenshot.")
        page.screenshot(path="logs/empty_scrape_debug.png")
        
    return unique_videos


def scrape_profile_with_clicks(page, username: str, num_posts: int = 12) -> List[str]:
    """
    Advanced scraping: Click on posts to trigger video loading
    Use this if basic scraping doesn't capture videos
    
    Args:
        page: Playwright page object
        username: Instagram username to scrape
        num_posts: Number of posts to click through
    
    Returns:
        List of unique video URLs found
    """
    url = f"https://www.instagram.com/{username}/"
    logger.info(f"Opening {url} (advanced mode)")
    
    try:
        page.goto(url, timeout=60000, wait_until="networkidle")
        logger.info(f"Page loaded successfully")
    except Exception as e:
        logger.error(f"Failed to load page: {e}")
        return []
    
    time.sleep(5)
    
    videos = []
    
    def capture_response(response):
        """Capture .mp4 URLs from network responses"""
        try:
            if ".mp4" in response.url and response.status == 200:
                videos.append(response.url)
                logger.info(f"Captured video URL: {response.url[:80]}...")
        except Exception as e:
            pass
    
    page.on("response", capture_response)
    
    # Find and click on posts
    try:
        # Wait for posts to load
        page.wait_for_selector('article div div div a', timeout=10000)
        posts = page.query_selector_all('article div div div a')
        
        logger.info(f"Found {len(posts)} posts on page")
        
        for i, post in enumerate(posts[:num_posts]):
            try:
                logger.info(f"Clicking post {i+1}/{min(num_posts, len(posts))}")
                post.click()
                time.sleep(5)  # Wait for video to load
                
                # Close the post modal
                page.keyboard.press('Escape')
                time.sleep(2)
            except Exception as e:
                logger.warning(f"Error clicking post {i+1}: {e}")
                continue
                
    except Exception as e:
        logger.error(f"Error in advanced scraping: {e}")
    
    # Remove duplicates and return
    unique_videos = list(set(videos))
    logger.info(f"Found {len(unique_videos)} unique video(s)")
    
    return unique_videos
