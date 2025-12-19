"""
Flask UI for Instagram video scraper
Simple web interface for scraping Instagram profiles
"""
from flask import Flask, request, render_template_string
from browser import get_context
from scraper import scrape_profile, scrape_profile_with_clicks
import logging
import os

# Setup logging
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("logs/app.log"),
        logging.StreamHandler()  # This prints to terminal
    ]
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Instagram Scraper</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }
        
        .container {
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            border-radius: 20px;
            padding: 40px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
            max-width: 800px;
            width: 100%;
        }
        
        h1 {
            color: #667eea;
            margin-bottom: 10px;
            font-size: 28px;
            font-weight: 700;
        }
        
        .subtitle {
            color: #666;
            margin-bottom: 30px;
            font-size: 14px;
        }
        
        form {
            margin-bottom: 30px;
        }
        
        .form-group {
            margin-bottom: 20px;
        }
        
        label {
            display: block;
            margin-bottom: 8px;
            color: #333;
            font-weight: 600;
            font-size: 14px;
        }
        
        input[type="text"] {
            width: 100%;
            padding: 12px 16px;
            border: 2px solid #e0e0e0;
            border-radius: 10px;
            font-size: 15px;
            transition: all 0.3s ease;
        }
        
        input[type="text"]:focus {
            outline: none;
            border-color: #667eea;
            box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
        }
        
        select {
            width: 100%;
            padding: 12px 16px;
            border: 2px solid #e0e0e0;
            border-radius: 10px;
            font-size: 15px;
            background: white;
            cursor: pointer;
            transition: all 0.3s ease;
        }
        
        select:focus {
            outline: none;
            border-color: #667eea;
            box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
        }
        
        button {
            width: 100%;
            padding: 14px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 10px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
        }
        
        button:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(102, 126, 234, 0.5);
        }
        
        button:active {
            transform: translateY(0);
        }
        
        .results {
            background: #f8f9fa;
            border-radius: 10px;
            padding: 20px;
            margin-top: 20px;
            max-height: 400px;
            overflow-y: auto;
        }
        
        .results h3 {
            color: #333;
            margin-bottom: 15px;
            font-size: 18px;
        }
        
        .video-link {
            display: block;
            padding: 10px;
            margin-bottom: 10px;
            background: white;
            border-radius: 8px;
            color: #667eea;
            text-decoration: none;
            transition: all 0.2s ease;
            word-break: break-all;
            font-size: 13px;
        }
        
        .video-link:hover {
            background: #667eea;
            color: white;
            transform: translateX(5px);
        }
        
        .no-results {
            color: #999;
            text-align: center;
            padding: 20px;
            font-style: italic;
        }
        
        .warning {
            background: #fff3cd;
            border-left: 4px solid #ffc107;
            padding: 12px;
            margin-bottom: 20px;
            border-radius: 5px;
            font-size: 13px;
            color: #856404;
        }
        
        .info {
            background: #d1ecf1;
            border-left: 4px solid #17a2b8;
            padding: 12px;
            margin-bottom: 20px;
            border-radius: 5px;
            font-size: 13px;
            color: #0c5460;
        }
        .download-btn {
            display: inline-block;
            background-color: #2ecc71;
            color: white;
            padding: 15px 30px;
            text-decoration: none;
            border-radius: 8px;
            font-weight: bold;
            font-size: 1.1em;
            margin: 20px 0;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            transition: transform 0.2s;
        }
        .download-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 8px rgba(0,0,0,0.15);
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>📸 Instagram Video Scraper</h1>
        <p class="subtitle">Extract video URLs from Instagram profiles</p>
        
        <div class="info">
            ℹ️ <strong>Account Mode:</strong> Requires saved session (run manual_login.py first)<br>
            ℹ️ <strong>No Account Mode:</strong> Works for public profiles only
        </div>
        
        {% if error %}
        <div class="warning">
            ⚠️ {{ error }}
        </div>
        {% endif %}
        
        <form method="post">
            <div class="form-group">
                <label for="username">Instagram Username</label>
                <input type="text" id="username" name="username" 
                       placeholder="e.g., nike, natgeo" required>
            </div>
            
            <div class="form-group">
                <label for="mode">Scraping Mode</label>
                <select id="mode" name="mode">
                    <option value="no">No Account (Public Only)</option>
                    <option value="yes">Account Mode (Saved Session)</option>
                </select>
            </div>
            
            <div class="form-group">
                <label for="scrape_mode">Scraping Strategy</label>
                <select id="scrape_mode" name="scrape_mode">
                    <option value="basic">Basic (Fast)</option>
                    <option value="advanced">Advanced (Click through posts)</option>
                </select>
            </div>
            
            <button type="submit">🔍 Start Scraping</button>
        </form>
        
        {% if download_link %}
        <div style="text-align: center; margin-bottom: 20px;">
            <a href="{{ url_for('download_file', filename=download_link) }}" class="download-btn">
                ⬇️ Download All Videos (.zip)
            </a>
        </div>
        {% endif %}
        
        {% if videos %}
        <h2>Scraped Videos</h2>
        <ul class="video-list">
            <h3>Found {{ videos|length }} video(s):</h3>
            {% for video in videos %}
            <a href="{{ video }}" class="video-link" target="_blank">
                📹 {{ video }}
            </a>
            {% endfor %}
        </ul>
        </div>
        {% elif searched %}
        <div class="results">
            <p class="no-results">No videos found. Try using Advanced mode or check if the profile has videos.</p>
        </div>
        {% endif %}
    </div>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def home():
    videos = []
    error = None
    searched = False
    
    if request.method == "POST":
        searched = True
        username = request.form["username"].strip().replace("@", "")
        account_mode = request.form["mode"] == "yes"
        scrape_mode = request.form.get("scrape_mode", "basic")
        
        logger.info(f"Scraping request: {username}, account_mode={account_mode}, scrape_mode={scrape_mode}")
        
        try:
            logger.info(f"Getting context for account_mode={account_mode}")
            browser, context = get_context(account_mode)
            logger.info(f"Context obtained successfully")
            
            # Create a new page
            logger.info("Creating new page...")
            page = context.new_page()
            logger.info(f"Page created. is_closed: {page.is_closed()}")
            
            logger.info(f"Starting scrape with mode: {scrape_mode}")
            
            if scrape_mode == "advanced":
                videos = scrape_profile_with_clicks(page, username)
            else:
                videos = scrape_profile(page, username)
            
            logger.info(f"Scraping completed. Found {len(videos)} videos")
            
            # Download videos
            if videos:
                import requests
                
                download_dir = os.path.join("downloads", username)
                os.makedirs(download_dir, exist_ok=True)
                
                logger.info(f"Downloading {len(videos)} videos to {download_dir}...")
                
                count = 0
                for i, video_url in enumerate(videos):
                    try:
                        filename = f"video_{i+1}.mp4"
                        filepath = os.path.join(download_dir, filename)
                        
                        logger.info(f"Downloading video {i+1} from: {video_url[:80]}...")
                        
                        # Use proper headers to mimic browser request
                        headers = {
                            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                            'Accept': 'video/webm,video/ogg,video/*;q=0.9,application/ogg;q=0.7,audio/*;q=0.6,*/*;q=0.5',
                            'Accept-Language': 'en-US,en;q=0.5',
                            'Range': 'bytes=0-',  # Support partial content
                        }
                        
                        # Download with streaming
                        response = requests.get(video_url, headers=headers, stream=True, timeout=30)
                        response.raise_for_status()
                        
                        # Check if we got actual video content
                        content_type = response.headers.get('content-type', '')
                        if 'video' not in content_type and 'octet-stream' not in content_type:
                            logger.warning(f"Video {i+1}: Unexpected content-type: {content_type}")
                        
                        # Write to file
                        with open(filepath, 'wb') as f:
                            for chunk in response.iter_content(chunk_size=8192):
                                if chunk:
                                    f.write(chunk)
                        
                        # Verify file size
                        file_size = os.path.getsize(filepath)
                        if file_size < 1000:  # Less than 1KB is suspicious
                            logger.warning(f"Video {i+1}: File size is very small ({file_size} bytes), might be corrupted")
                            os.remove(filepath)
                            continue
                        
                        count += 1
                        logger.info(f"Downloaded: {filename} ({file_size / 1024 / 1024:.2f} MB)")
                    except Exception as e:
                        logger.error(f"Failed to download video {i+1}: {e}")
                
                # feedback message
                if count > 0:
                    videos.insert(0, f"✅ Successfully scraped {count} videos!")
                    
                    # Create ZIP file for web download
                    import shutil
                    zip_filename = f"{username}_videos.zip"
                    zip_path = os.path.join("downloads", zip_filename)
                    shutil.make_archive(zip_path.replace('.zip', ''), 'zip', download_dir)
                    
                    # Store zip name to pass to template
                    download_link = zip_filename


            
            if not videos:
                logger.warning("No videos found during scrape session.")
                # Don't sleep on server, just close
                # import time
                # time.sleep(30)
            
            browser.close()
            
        except FileNotFoundError as e:
            error = str(e)
            logger.error(f"File not found error: {e}")
        except Exception as e:
            error = f"An error occurred: {str(e)}"
            logger.error(f"General error: {e}")
            if 'browser' in locals():
                browser.close()
    
    return render_template_string(
        HTML, 
        videos=videos, 
        error=error, 
        searched=searched,
        download_link=download_link
    )

@app.route('/download/<path:filename>')
def download_file(filename):
    return send_from_directory('downloads', filename, as_attachment=True)

if __name__ == "__main__":
    logger.info("Starting Instagram Scraper application")
    print("=" * 50)
    print("Instagram Video Scraper")
    print("=" * 50)
    print("Server starting at http://127.0.0.1:5000")
    print("Press Ctrl+C to quit")
    print("=" * 50)
    app.run(debug=False, port=5000)
