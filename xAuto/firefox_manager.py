import os
import pickle
import time
import threading
import subprocess
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.firefox.firefox_profile import FirefoxProfile
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from constants import COOKIE_DIR
from account_manager import SeleniumAccount

def setup_geckodriver():
    """Auto-detect and setup geckodriver"""
    # Check if geckodriver is in PATH
    try:
        result = subprocess.run(['which', 'geckodriver'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            gecko_path = result.stdout.strip()
            print(f"🔍 Found geckodriver using 'which' command: {gecko_path}")
            return gecko_path
    except Exception as e:
        print(f"⚠️ 'which' command failed: {e}")
    
    # Check common installation paths
    common_paths = [
        "/usr/local/bin/geckodriver",
        "/usr/bin/geckodriver",
        "./geckodriver",
        "geckodriver.exe"  # Windows
    ]
    
    for path in common_paths:
        if os.path.exists(path):
            print(f"🔍 Found geckodriver at: {path}")
            return path
    
    print("❌ GeckoDriver not found!")
    print("💡 Please install geckodriver:")
    print("💡 On Ubuntu/Debian: sudo apt install firefox-geckodriver")
    print("💡 Or download from: https://github.com/mozilla/geckodriver/releases")
    return None

def create_user_js_file(profile_path):
    """Create a user.js file with all Firefox preferences"""
    try:
        user_js_path = os.path.join(profile_path, 'user.js')
        
        # All the preferences we want to set
        preferences = [
            # Anti-detection
            'user_pref("dom.webdriver.enabled", false);',
            'user_pref("useAutomationExtension", false);',
            'user_pref("general.useragent.override", "Mozilla/5.0 (X11; Linux x86_64; rv:120.0) Gecko/20100101 Firefox/120.0");',
            
            # Visible mode
            'user_pref("browser.display.background_media", true);',
            'user_pref("browser.display.background_media.audio", true);',
            'user_pref("browser.display.background_media.video", true);',
            'user_pref("media.autoplay.enabled", true);',
            'user_pref("media.autoplay.default", 0);',
            
            # Window management
            'user_pref("browser.startup.page", 0);',
            'user_pref("browser.startup.homepage_welcome_url", "");',
            'user_pref("browser.startup.homepage_welcome_url.additional", "");',
            'user_pref("browser.shell.checkDefaultBrowser", false);',
            'user_pref("browser.newtabpage.enabled", false);',
            'user_pref("browser.window.rect", "0,0,1920,1080");',
            'user_pref("browser.window.startup_rect", "0,0,1920,1080");',
            'user_pref("browser.window.startup_rect_override", true);',
            
            # Disable headless
            'user_pref("browser.headless", false);',
            'user_pref("browser.headless.mode", false);',
            
            # URL loading
            'user_pref("browser.urlbar.autoFill", false);',
            'user_pref("browser.urlbar.suggest.history", false);',
            'user_pref("browser.urlbar.suggest.bookmark", false);',
            'user_pref("browser.urlbar.suggest.openpage", false);',
            'user_pref("browser.urlbar.suggest.topsites", false);',
            'user_pref("browser.urlbar.suggest.searches", false);',
            'user_pref("browser.urlbar.suggest.engines", false);',
            'user_pref("browser.urlbar.suggest.remotetab", false);',
            'user_pref("browser.urlbar.suggest.calculator", false);',
            'user_pref("browser.urlbar.suggest.weather", false);',
            
            # Navigation
            'user_pref("browser.navigation.requireUserInteraction", false);',
            'user_pref("browser.navigation.requireUserInteractionForMedia", false);',
            
            # Privacy and security
            'user_pref("privacy.resistFingerprinting", false);',
            'user_pref("privacy.trackingprotection.enabled", false);',
            'user_pref("network.http.referer.spoofSource", false);',
            
            # Performance
            'user_pref("browser.cache.disk.enable", true);',
            'user_pref("browser.cache.memory.enable", true);',
            'user_pref("browser.cache.offline.enable", true);',
            'user_pref("browser.cache.disk.capacity", 1048576);',
            
            # Telemetry
            'user_pref("browser.newtabpage.activity-stream.feeds.telemetry", false);',
            'user_pref("browser.newtabpage.activity-stream.telemetry", false);',
            'user_pref("browser.ping-centre.telemetry", false);',
            'user_pref("toolkit.telemetry.archive.enabled", false);',
            'user_pref("toolkit.telemetry.bhrPing.enabled", false);',
            'user_pref("toolkit.telemetry.enabled", false);',
            'user_pref("toolkit.telemetry.firstShutdownPing.enabled", false);',
            'user_pref("toolkit.telemetry.hybridContent.enabled", false);',
            'user_pref("toolkit.telemetry.newProfilePing.enabled", false);',
            'user_pref("toolkit.telemetry.reportingpolicy.firstRun", false);',
            'user_pref("toolkit.telemetry.shutdownPingSender.enabled", false);',
            'user_pref("toolkit.telemetry.unified", false);',
            'user_pref("toolkit.telemetry.updatePing.enabled", false);',
            
            # Safe browsing
            'user_pref("browser.safebrowsing.enabled", false);',
            'user_pref("browser.safebrowsing.malware.enabled", false);',
            'user_pref("browser.safebrowsing.phishing.enabled", false);',
            
            # Password manager
            'user_pref("signon.rememberSignons", false);',
            'user_pref("signon.autofillForms", false);',
            
            # Sync
            'user_pref("identity.fxaccounts.enabled", false);',
        ]
        
        # Write preferences to user.js file
        with open(user_js_path, 'w') as f:
            for pref in preferences:
                f.write(pref + '\n')
        
        print(f"✅ Created user.js with {len(preferences)} preferences")
        
    except Exception as e:
        print(f"❌ Error creating user.js file: {e}")

def create_firefox_profile(profile_path):
    """Create isolated Firefox profile with anti-detection settings"""
    try:
        os.makedirs(profile_path, exist_ok=True)
        
        # Create Firefox profile
        profile = FirefoxProfile(profile_path)
        
        # Anti-detection preferences
        profile.set_preference("dom.webdriver.enabled", False)
        profile.set_preference("useAutomationExtension", False)
        profile.set_preference("general.useragent.override", 
                              "Mozilla/5.0 (X11; Linux x86_64; rv:120.0) Gecko/20100101 Firefox/120.0")
        
        # Ensure visible mode (not headless)
        profile.set_preference("browser.display.background_media", True)
        profile.set_preference("browser.display.background_media.audio", True)
        profile.set_preference("browser.display.background_media.video", True)
        profile.set_preference("media.autoplay.enabled", True)
        profile.set_preference("media.autoplay.default", 0)
        
        # Force visible window
        profile.set_preference("browser.startup.page", 0)  # Start with blank page
        profile.set_preference("browser.startup.homepage_welcome_url", "")
        profile.set_preference("browser.startup.homepage_welcome_url.additional", "")
        profile.set_preference("browser.shell.checkDefaultBrowser", False)
        profile.set_preference("browser.newtabpage.enabled", False)
        
        # Window management - simple and clean
        profile.set_preference("browser.window.rect", "0,0,1920,1080")
        profile.set_preference("browser.window.startup_rect", "0,0,1920,1080")
        profile.set_preference("browser.window.startup_rect_override", True)
        
        # Disable headless mode explicitly
        profile.set_preference("browser.headless", False)
        profile.set_preference("browser.headless.mode", False)
        
        # Privacy and security
        profile.set_preference("privacy.resistFingerprinting", False)  # Disable for automation
        profile.set_preference("privacy.trackingprotection.enabled", False)
        profile.set_preference("network.http.referer.spoofSource", False)
        
        # Performance optimizations
        profile.set_preference("browser.cache.disk.enable", True)
        profile.set_preference("browser.cache.memory.enable", True)
        profile.set_preference("browser.cache.offline.enable", True)
        profile.set_preference("browser.cache.disk.capacity", 1048576)  # 1GB cache
        
        # Disable unnecessary features
        profile.set_preference("browser.newtabpage.enabled", False)
        profile.set_preference("browser.startup.homepage_welcome_url", "")
        profile.set_preference("browser.startup.homepage_welcome_url.additional", "")
        profile.set_preference("browser.shell.checkDefaultBrowser", False)
        profile.set_preference("browser.startup.page", 0)
        
        # Critical preferences for proper URL loading
        profile.set_preference("browser.urlbar.autoFill", False)
        profile.set_preference("browser.urlbar.suggest.history", False)
        profile.set_preference("browser.urlbar.suggest.bookmark", False)
        profile.set_preference("browser.urlbar.suggest.openpage", False)
        profile.set_preference("browser.urlbar.suggest.topsites", False)
        profile.set_preference("browser.urlbar.suggest.searches", False)
        profile.set_preference("browser.urlbar.suggest.engines", False)
        profile.set_preference("browser.urlbar.suggest.remotetab", False)
        profile.set_preference("browser.urlbar.suggest.calculator", False)
        profile.set_preference("browser.urlbar.suggest.weather", False)
        
        # Enable proper navigation
        profile.set_preference("browser.navigation.requireUserInteraction", False)
        profile.set_preference("browser.navigation.requireUserInteractionForMedia", False)
        
        # Disable telemetry and updates
        profile.set_preference("browser.newtabpage.activity-stream.feeds.telemetry", False)
        profile.set_preference("browser.newtabpage.activity-stream.telemetry", False)
        profile.set_preference("browser.ping-centre.telemetry", False)
        profile.set_preference("toolkit.telemetry.archive.enabled", False)
        profile.set_preference("toolkit.telemetry.bhrPing.enabled", False)
        profile.set_preference("toolkit.telemetry.enabled", False)
        profile.set_preference("toolkit.telemetry.firstShutdownPing.enabled", False)
        profile.set_preference("toolkit.telemetry.hybridContent.enabled", False)
        profile.set_preference("toolkit.telemetry.newProfilePing.enabled", False)
        profile.set_preference("toolkit.telemetry.reportingpolicy.firstRun", False)
        profile.set_preference("toolkit.telemetry.shutdownPingSender.enabled", False)
        profile.set_preference("toolkit.telemetry.unified", False)
        profile.set_preference("toolkit.telemetry.updatePing.enabled", False)
        
        # Disable safe browsing
        profile.set_preference("browser.safebrowsing.enabled", False)
        profile.set_preference("browser.safebrowsing.malware.enabled", False)
        profile.set_preference("browser.safebrowsing.phishing.enabled", False)
        
        # Disable password manager
        profile.set_preference("signon.rememberSignons", False)
        profile.set_preference("signon.autofillForms", False)
        
        # Disable sync
        profile.set_preference("identity.fxaccounts.enabled", False)
        
        # CRITICAL: Save all preferences to user.js file
        try:
            profile.update_preferences()
            print(f"✅ Firefox profile preferences saved to user.js")
        except Exception as e:
            print(f"⚠️ Could not save preferences to user.js: {e}")
        
        print(f"✅ Firefox profile created successfully at: {profile_path}")
        
        # CRITICAL: Also manually create user.js file as backup
        try:
            create_user_js_file(profile_path)
            print(f"✅ Manual user.js file created as backup")
        except Exception as e:
            print(f"⚠️ Could not create manual user.js: {e}")
        
        return profile
        
    except Exception as e:
        print(f"❌ Error creating Firefox profile: {e}")
        return None

def load_cookies_safely_firefox(driver, cookie_path, acc_label):
    """Load cookies with better error handling for Firefox"""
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

def create_simple_isolated_firefox(acc):
    """Create simple isolated Firefox instance"""
    try:
        # Create isolated profile directory using the account's profile path method
        profile_dir = acc.get_profile_path()
        os.makedirs(profile_dir, exist_ok=True)
        
        # Setup geckodriver
        gecko_path = setup_geckodriver()
        if not gecko_path:
            return None
        
        # Create Firefox profile with proper configuration
        profile = create_firefox_profile(profile_dir)
        if not profile:
            return None
        
        # Create Firefox options - simple and clean
        options = Options()
        options.add_argument('--headless=false')  # Explicitly disable headless
        options.add_argument('--no-sandbox')      # Disable sandbox for better compatibility
        options.add_argument('--new-instance')    # Force new instance
        options.add_argument('--no-first-run')   # Skip first run setup
        
        # Create service
        service = Service(executable_path=gecko_path)
        
        print(f"🚀 Opening ISOLATED FIREFOX for {acc.label}")
        print(f"📁 Isolated Profile: {profile_dir}")
        print(f"🔧 GeckoDriver: {gecko_path}")
        print(f"🖥️ Display: {os.environ.get('DISPLAY', 'Not set')}")
        print(f"🔄 Session Type: {os.environ.get('XDG_SESSION_TYPE', 'Unknown')}")
        
        # Create driver with profile using modern approach
        from selenium import webdriver
        
        # Set environment variables for visible mode
        os.environ['MOZ_HEADLESS'] = '0'
        os.environ['MOZ_DISABLE_RDD_SANDBOX'] = '1'  # Disable RDD sandbox for Wayland
        
        # Create driver without deprecated firefox_profile parameter
        driver = webdriver.Firefox(
            service=service,
            options=options
        )
        
        # Set window size and position
        driver.set_window_size(1920, 1080)
        driver.set_window_position(0, 0)  # Position at top-left of screen
        
        # Simple window focus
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
        
        # Note: Firefox should be visible by default with our settings
        
        # Load cookies if they exist
        cookie_path = acc.get_cookie_path()
        load_cookies_safely_firefox(driver, cookie_path, acc.label)
        
        # Log the browser opening
        log_browser_close(acc, "opened")
        
        return driver
        
    except Exception as e:
        print(f"❌ Error opening isolated Firefox for {acc.label}: {e}")
        return None

def log_browser_close(acc, action):
    """Log browser actions"""
    print(f"📝 Firefox browser {action} for {acc.label}")

def force_firefox_visibility(driver, acc_label):
    """Force Firefox window to be visible using system commands"""
    try:
        print(f"🔧 Attempting to force Firefox visibility for {acc_label}...")
        
        # Get the Firefox process ID
        import subprocess
        import time
        
        # Wait a moment for Firefox to fully start
        time.sleep(2)
        
        # Try to find Firefox window and bring it to front
        try:
            # Method 1: Use xdotool if available
            result = subprocess.run(['xdotool', 'search', '--name', 'Firefox'], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0 and result.stdout.strip():
                window_id = result.stdout.strip().split('\n')[0]
                print(f"🪟 Found Firefox window ID: {window_id}")
                
                # Bring window to front
                subprocess.run(['xdotool', 'windowactivate', window_id], timeout=5)
                subprocess.run(['xdotool', 'windowmove', window_id, '0', '0'], timeout=5)
                subprocess.run(['xdotool', 'windowsize', window_id, '1920', '1080'], timeout=5)
                print("✅ Used xdotool to force Firefox visibility")
                return True
        except (subprocess.TimeoutExpired, FileNotFoundError, subprocess.CalledProcessError):
            pass
        
        # Method 2: Use wmctrl if available
        try:
            result = subprocess.run(['wmctrl', '-l'], capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                for line in result.stdout.split('\n'):
                    if 'Firefox' in line or 'firefox' in line.lower():
                        parts = line.split()
                        if len(parts) >= 2:
                            window_id = parts[0]
                            print(f"🪟 Found Firefox window ID: {window_id}")
                            
                            # Bring window to front
                            subprocess.run(['wmctrl', '-ia', window_id], timeout=5)
                            subprocess.run(['wmctrl', '-ir', window_id, '-e', '0,0,0,1920,1080'], timeout=5)
                            print("✅ Used wmctrl to force Firefox visibility")
                            return True
        except (subprocess.TimeoutExpired, FileNotFoundError, subprocess.CalledProcessError):
            pass
        
        # Method 3: Use xprop to check window properties
        try:
            result = subprocess.run(['xprop', '-root', '_NET_ACTIVE_WINDOW'], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                print("✅ xprop available - checking window properties")
        except (subprocess.TimeoutExpired, FileNotFoundError, subprocess.CalledProcessError):
            pass
        
        print("⚠️ Could not force visibility with system tools - Firefox should still be visible")
        return False
        
    except Exception as e:
        print(f"⚠️ Error forcing Firefox visibility: {e}")
        return False

def cleanup_firefox_profile_cache(acc):
    """Clean up Firefox profile cache directories"""
    try:
        profile_dir = acc.get_profile_path()
        if not os.path.exists(profile_dir):
            print(f"📁 No Firefox profile found for {acc.label}")
            return
        
        print(f"🧹 Cleaning up Firefox cache directories for {acc.label}")
        
        # Cache directories to clean
        cache_dirs = [
            'cache2',
            'startupCache',
            'thumbnails',
            'webappsstore.sqlite',
            'places.sqlite',
            'favicons.sqlite',
            'cookies.sqlite',
            'permissions.sqlite',
            'formhistory.sqlite',
            'signons.sqlite',
            'key4.db',
            'key3.db',
            'cert9.db',
            'secmod.db'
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
        
        print(f"✅ Firefox cache cleanup completed for {acc.label} ({cleaned_count} items cleaned)")
        
    except Exception as e:
        print(f"⚠️ Error during Firefox profile cleanup for {acc.label}: {e}")
