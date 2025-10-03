#!/usr/bin/env python3
"""
Chromium browser manager for xAuto
Handles Chromium driver creation, profile management, and cookie handling
"""

import os
import pickle
import time
import threading
import subprocess
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from constants import COOKIE_DIR
from account_manager import SeleniumAccount

def setup_chromium_driver():
    """Auto-detect and setup Chromium driver"""
    # Check if chromedriver is in PATH
    try:
        result = subprocess.run(['which', 'chromedriver'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            chromedriver_path = result.stdout.strip()
            print(f"🔍 Found chromedriver using 'which' command: {chromedriver_path}")
            return chromedriver_path
    except Exception as e:
        print(f"⚠️ 'which' command failed: {e}")
    
    # Check common installation paths
    common_paths = [
        "/usr/local/bin/chromedriver",
        "/usr/bin/chromedriver",
        "./chromedriver",
        "chromedriver.exe"  # Windows
    ]
    
    for path in common_paths:
        if os.path.exists(path):
            print(f"🔍 Found chromedriver at: {path}")
            return path
    
    print("❌ ChromeDriver not found!")
    print("💡 Please install chromedriver:")
    print("💡 On Ubuntu/Debian: sudo apt install chromium-chromedriver")
    print("💡 Or download from: https://chromedriver.chromium.org/")
    return None

def create_chromium_profile(profile_path):
    """Create isolated Chromium profile with anti-detection settings"""
    try:
        os.makedirs(profile_path, exist_ok=True)
        
        # Create preferences file for Chromium
        preferences_file = os.path.join(profile_path, 'Default', 'Preferences')
        os.makedirs(os.path.dirname(preferences_file), exist_ok=True)
        
        # Basic profile structure
        profile_dirs = [
            'Default',
            'Default/Cache',
            'Default/Cookies',
            'Default/History',
            'Default/Web Data',
            'Default/Extensions',
            'Default/Storage'
        ]
        
        for dir_name in profile_dirs:
            os.makedirs(os.path.join(profile_path, dir_name), exist_ok=True)
        
        print(f"✅ Chromium profile created successfully at: {profile_path}")
        return profile_path
        
    except Exception as e:
        print(f"❌ Error creating Chromium profile: {e}")
        return None

def load_cookies_safely_chromium(driver, cookie_path, acc_label):
    """Load cookies with better error handling for Chromium"""
    try:
        print(f"🔍 Attempting to load cookies for {acc_label} from: {cookie_path}")
        
        if not os.path.exists(cookie_path):
            print(f"⚠️ No cookies found for {acc_label} at {cookie_path}")
            return
        
        # Check file size
        file_size = os.path.getsize(cookie_path)
        print(f"📁 Cookie file exists: {cookie_path} ({file_size} bytes)")
        
        with open(cookie_path, 'rb') as f:
            cookies = pickle.load(f)
        
        print(f"🍪 Loaded {len(cookies)} cookies for {acc_label}")
        
        # Navigate to Twitter first
        driver.get('https://x.com/')
        time.sleep(2)
        
        # Add cookies with better error handling
        successful_cookies = 0
        for i, cookie in enumerate(cookies):
            try:
                # Clean up cookie domain if needed
                if 'domain' in cookie:
                    # Remove leading dot if present
                    if cookie['domain'].startswith('.'):
                        cookie['domain'] = cookie['domain'][1:]
                    # Ensure domain is valid
                    if not cookie['domain'] or cookie['domain'] == '':
                        print(f"⚠️ Skipping cookie {i}: invalid domain")
                        continue
                
                driver.add_cookie(cookie)
                successful_cookies += 1
                if i < 5:  # Log first 5 cookies for debugging
                    print(f"  ✅ Added cookie {i+1}: {cookie.get('name', 'unknown')} for domain {cookie.get('domain', 'unknown')}")
            except Exception as e:
                print(f"⚠️ Failed to add cookie {i}: {e}")
                continue
        
        if successful_cookies > 0:
            # Refresh to apply cookies
            driver.refresh()
            time.sleep(2)
            print(f"✅ Successfully loaded {successful_cookies}/{len(cookies)} cookies for {acc_label}")
        else:
            print(f"⚠️ No valid cookies loaded for {acc_label}")
            
    except Exception as e:
        print(f"⚠️ Error loading cookies for {acc_label}: {e}")
        import traceback
        traceback.print_exc()

def create_simple_isolated_chromium(acc):
    """Create simple isolated Chromium instance"""
    try:
        # Create isolated profile directory using the account's profile path method
        profile_dir = acc.get_profile_path()
        os.makedirs(profile_dir, exist_ok=True)
        
        # Setup chromedriver
        chromedriver_path = setup_chromium_driver()
        if not chromedriver_path:
            return None
        
        # Create Chromium profile with proper configuration
        profile_path = create_chromium_profile(profile_dir)
        if not profile_path:
            return None
        
        # Create Chromium options
        options = Options()
        
        # ESSENTIAL: Force complete isolation from system Chrome
        options.add_argument('--no-first-run')
        options.add_argument('--no-default-browser-check')
        options.add_argument('--disable-sync')
        options.add_argument('--disable-background-timer-throttling')
        options.add_argument('--disable-backgrounding-occluded-windows')
        options.add_argument('--disable-renderer-backgrounding')
        
        # CRITICAL: Use unique user data directory with absolute path
        options.add_argument(f'--user-data-dir={os.path.abspath(profile_path)}')
        
        # CRITICAL: Prevent connection to existing Chrome
        options.add_argument('--remote-debugging-port=0')
        options.add_argument('--allow-running-insecure-content')
        
        # Extension-friendly flags
        options.add_argument('--enable-extensions')
        options.add_argument('--enable-plugins')
        options.add_argument('--load-extension')
        
        # Performance optimizations
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-gpu')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-blink-features=AutomationControlled')
        
        # CRITICAL: Force new instance and prevent profile selection
        options.add_argument('--new-window')
        options.add_argument('--no-default-browser-check')
        
        # Anti-detection
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        # Set user agent
        options.add_argument('--user-agent=Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36')
        
        # Create service
        service = Service(executable_path=chromedriver_path)
        
        print(f"🚀 Opening ISOLATED CHROMIUM for {acc.label}")
        print(f"📁 Isolated Profile: {profile_dir}")
        print(f"🔧 ChromeDriver: {chromedriver_path}")
        print(f"🖥️ Display: {os.environ.get('DISPLAY', 'Not set')}")
        print(f"🔄 Session Type: {os.environ.get('XDG_SESSION_TYPE', 'Unknown')}")
        
        # Create driver
        from selenium import webdriver
        driver = webdriver.Chrome(
            service=service,
            options=options
        )
        
        # Set window size and position
        driver.set_window_size(1920, 1080)
        driver.set_window_position(0, 0)  # Position at top-left of screen
        
        # Force window to front
        try:
            driver.execute_script("window.focus();")
        except Exception as e:
            print(f"⚠️ Could not focus window: {e}")
        
        # Debug window information
        try:
            window_rect = driver.get_window_rect()
            print(f"🪟 Window rectangle: {window_rect}")
            print(f"🖥️ Window position: ({window_rect['x']}, {window_rect['y']})")
            print(f"📏 Window size: {window_rect['width']}x{window_rect['height']}")
            
            # Check if window is actually visible
            if window_rect['width'] > 0 and window_rect['height'] > 0:
                print("✅ Window dimensions are valid - should be visible")
            else:
                print("❌ Window dimensions are invalid - might be hidden")
                
        except Exception as e:
            print(f"⚠️ Could not get window info: {e}")
        
        # Execute script to remove webdriver property
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        # Load cookies if they exist
        cookie_path = acc.get_cookie_path()
        load_cookies_safely_chromium(driver, cookie_path, acc.label)
        
        # Log the browser opening
        log_browser_close(acc, "opened")
        
        return driver
        
    except Exception as e:
        print(f"❌ Error opening isolated Chromium for {acc.label}: {e}")
        return None

def log_browser_close(acc, action):
    """Log browser actions"""
    print(f"📝 Chromium browser {action} for {acc.label}")

def cleanup_chromium_profile_cache(acc):
    """Clean up Chromium profile cache directories"""
    try:
        profile_dir = acc.get_profile_path()
        if not os.path.exists(profile_dir):
            print(f"📁 No Chromium profile found for {acc.label}")
            return
        
        print(f"🧹 Cleaning up Chromium cache directories for {acc.label}")
        
        # Cache directories to clean
        cache_dirs = [
            'Default/Cache',
            'Default/Cache/Cache_Data',
            'Default/Code Cache',
            'Default/GPUCache',
            'Default/Service Worker',
            'Default/Storage',
            'Default/Web Data',
            'Default/History',
            'Default/History-journal',
            'Default/Web Data-journal',
            'Default/Cookies-journal',
            'Default/Login Data-journal',
            'Default/Shortcuts',
            'Default/Shortcuts-journal',
            'Default/Top Sites',
            'Default/Top Sites-journal',
            'Default/Visited Links',
            'Default/Visited Links-journal'
        ]
        
        cleaned_count = 0
        for cache_dir in cache_dirs:
            cache_path = os.path.join(profile_dir, cache_dir)
            if os.path.exists(cache_path):
                try:
                    if os.path.isfile(cache_path):
                        os.remove(cache_path)
                    else:
                        import shutil
                        shutil.rmtree(cache_path)
                    cleaned_count += 1
                    print(f"  🗑️ Cleaned: {cache_dir}")
                except Exception as e:
                    print(f"  ⚠️ Failed to clean {cache_dir}: {e}")
        
        print(f"✅ Chromium cache cleanup completed for {acc.label} ({cleaned_count} items cleaned)")
        
    except Exception as e:
        print(f"⚠️ Error during Chromium profile cleanup for {acc.label}: {e}")
