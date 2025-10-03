from account_manager import SeleniumAccount

class BrowserFactory:
    """Factory class for creating browser drivers based on account configuration"""
    
    @staticmethod
    def create_driver(account: SeleniumAccount):
        """
        Create a browser driver based on the account's browser preference
        
        Args:
            account: SeleniumAccount instance with browser preference
            
        Returns:
            WebDriver instance (Chrome or Firefox)
        """
        browser_type = getattr(account, 'browser', 'chrome').lower()
        
        try:
            if browser_type == 'firefox':
                print(f"🦊 Creating Firefox driver for {account.label}")
                from firefox_manager import create_simple_isolated_firefox
                driver = create_simple_isolated_firefox(account)
                if driver:
                    # Test if driver is working
                    try:
                        driver.current_url
                        print(f"✅ Firefox driver created successfully for {account.label}")
                        return driver
                    except Exception as e:
                        print(f"❌ Firefox driver created but not responsive: {e}")
                        try:
                            driver.quit()
                        except:
                            pass
                        return None
                return None
            elif browser_type == 'chromium':
                print(f"🔵 Creating Chromium driver for {account.label}")
                from chromium_manager import create_simple_isolated_chromium
                driver = create_simple_isolated_chromium(account)
                if driver:
                    # Test if driver is working
                    try:
                        driver.current_url
                        print(f"✅ Chromium driver created successfully for {account.label}")
                        return driver
                    except Exception as e:
                        print(f"❌ Chromium driver created but not responsive: {e}")
                        try:
                            driver.quit()
                        except:
                            pass
                        return None
                return None
            elif browser_type == 'chrome':
                print(f"🌐 Creating Chrome driver for {account.label}")
                from selenium_manager import create_simple_isolated_chrome
                driver = create_simple_isolated_chrome(account)
                if driver:
                    # Test if driver is working
                    try:
                        driver.current_url
                        print(f"✅ Chrome driver created successfully for {account.label}")
                        return driver
                    except Exception as e:
                        print(f"❌ Chrome driver created but not responsive: {e}")
                        try:
                            driver.quit()
                        except:
                            pass
                        return None
                return None
            else:
                print(f"⚠️ Unknown browser type '{browser_type}' for {account.label}, defaulting to Chrome")
                from selenium_manager import create_simple_isolated_chrome
                return create_simple_isolated_chrome(account)
        except Exception as e:
            print(f"❌ Error creating {browser_type} driver for {account.label}: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    @staticmethod
    def get_profile_path(account: SeleniumAccount):
        """
        Get the profile path for the account based on browser type
        
        Args:
            account: SeleniumAccount instance
            
        Returns:
            str: Profile path for the browser
        """
        return account.get_profile_path()
    
    @staticmethod
    def cleanup_profile_cache(account: SeleniumAccount):
        """
        Clean up profile cache based on browser type
        
        Args:
            account: SeleniumAccount instance
        """
        browser_type = getattr(account, 'browser', 'chrome').lower()
        
        if browser_type == 'firefox':
            from firefox_manager import cleanup_firefox_profile_cache
            cleanup_firefox_profile_cache(account)
        elif browser_type == 'chromium':
            from chromium_manager import cleanup_chromium_profile_cache
            cleanup_chromium_profile_cache(account)
        else:
            from selenium_manager import cleanup_chrome_profile_cache
            cleanup_chrome_profile_cache(account)
    
    @staticmethod
    def get_browser_display_name(browser_type: str) -> str:
        """
        Get a human-readable browser name
        
        Args:
            browser_type: Browser type string
            
        Returns:
            str: Human-readable browser name
        """
        browser_map = {
            'chrome': 'Chrome',
            'chromium': 'Chromium',
            'firefox': 'Firefox',
            'auto': 'Auto-detect'
        }
        return browser_map.get(browser_type.lower(), browser_type.capitalize())
    
    @staticmethod
    def get_supported_browsers() -> list:
        """
        Get list of supported browser types
        
        Returns:
            list: List of supported browser types
        """
        return ['chrome', 'chromium', 'firefox']
