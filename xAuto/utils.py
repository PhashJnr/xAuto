import random
import re
import os
from datetime import datetime
import time

def spin_text(template):
    # Simple text spinner using {a|b|c} syntax
    def _spin(match):
        options = match.group(1).split('|')
        return random.choice(options)
    pattern = re.compile(r'\{([^{}]+)\}')
    while pattern.search(template):
        template = pattern.sub(_spin, template)
    return template

def log(message, acc=None):
    label = f"[{acc.label}] " if acc else ""
    print(label + message)

def log_to_file(panel_name, message):
    os.makedirs('logs', exist_ok=True)
    log_path = os.path.join('logs', f'{panel_name}.log')
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    with open(log_path, 'a', encoding='utf-8') as f:
        f.write(f'[{timestamp}] {message}\n')

def safe_element_interaction(driver, selectors, action="click", max_retries=3, timeout=5):
    """
    Safely interact with elements, handling stale references and retrying
    
    Args:
        driver: Selenium WebDriver instance
        selectors: List of CSS selectors to try
        action: Action to perform ("click", "find", "type", "clear")
        max_retries: Maximum number of retry attempts
        timeout: Timeout for element location in seconds
    
    Returns:
        True if action successful, element if action is "find", False otherwise
    """
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.common.by import By
    from selenium.common.exceptions import StaleElementReferenceException, TimeoutException
    
    for attempt in range(max_retries):
        try:
            for selector in selectors:
                try:
                    if action == "click":
                        element = WebDriverWait(driver, timeout).until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                        )
                        # Scroll into view first
                        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
                        time.sleep(1)
                        element.click()
                        return True
                    elif action == "find":
                        element = WebDriverWait(driver, timeout).until(
                            EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                        )
                        return element
                    elif action == "type":
                        element = WebDriverWait(driver, timeout).until(
                            EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                        )
                        return element
                    elif action == "clear":
                        element = WebDriverWait(driver, timeout).until(
                            EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                        )
                        element.clear()
                        return True
                        
                except (StaleElementReferenceException, TimeoutException):
                    continue
                except Exception as e:
                    print(f"⚠️ Error with selector {selector}: {e}")
                    continue
            
            if attempt < max_retries - 1:
                print(f"⚠️ Attempt {attempt + 1} failed, retrying...")
                time.sleep(2)
                # Refresh the page context
                driver.refresh()
                time.sleep(3)
            
        except Exception as e:
            if attempt < max_retries - 1:
                print(f"⚠️ Error on attempt {attempt + 1}: {e}, retrying...")
                time.sleep(2)
            else:
                print(f"❌ All attempts failed: {e}")
    
    return False if action in ["click", "clear"] else None

def robust_text_input(driver, element, text, max_attempts=3):
    """
    Robustly input text into an element with multiple fallback methods
    
    Args:
        driver: Selenium WebDriver instance
        element: Element to input text into
        text: Text to input
        max_attempts: Maximum number of input attempts
    
    Returns:
        True if text was successfully input, False otherwise
    """
    from selenium.common.exceptions import StaleElementReferenceException
    
    for attempt in range(max_attempts):
        try:
            # Clear the element first
            element.clear()
            time.sleep(1)
            
            # Try multiple input methods
            try:
                # Method 1: Direct send_keys
                element.send_keys(text)
                return True
            except Exception as e1:
                print(f"⚠️ Direct send_keys failed: {e1}")
                
                try:
                    # Method 2: JavaScript
                    driver.execute_script("arguments[0].innerHTML = arguments[1];", element, text)
                    return True
                except Exception as e2:
                    print(f"⚠️ JavaScript failed: {e2}")
                    
                    try:
                        # Method 3: Click to focus, then send_keys
                        element.click()
                        time.sleep(1)
                        element.send_keys(text)
                        return True
                    except Exception as e3:
                        print(f"⚠️ Click + send_keys failed: {e3}")
                        
                        if attempt < max_attempts - 1:
                            print(f"🔄 Attempt {attempt + 1} failed, retrying...")
                            time.sleep(2)
                        else:
                            print(f"❌ All text input methods failed after {attempt + 1} attempts")
            
        except StaleElementReferenceException:
            if attempt < max_attempts - 1:
                print(f"⚠️ Element became stale on attempt {attempt + 1}, retrying...")
                time.sleep(2)
            else:
                print("❌ Element remained stale after all attempts")
                return False
        except Exception as e:
            if attempt < max_attempts - 1:
                print(f"⚠️ Error on attempt {attempt + 1}: {e}, retrying...")
                time.sleep(2)
            else:
                print(f"❌ Failed to input text after all attempts: {e}")
                return False
    
    return False

def wait_for_element_stable(driver, selector, timeout=10, stability_time=2):
    """
    Wait for an element to become stable (not changing)
    
    Args:
        driver: Selenium WebDriver instance
        selector: CSS selector for the element
        timeout: Maximum time to wait in seconds
        stability_time: Time the element must remain stable
    
    Returns:
        Stable element or None if timeout
    """
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.common.by import By
    import time
    
    start_time = time.time()
    last_element = None
    stable_start = None
    
    while time.time() - start_time < timeout:
        try:
            current_element = driver.find_element(By.CSS_SELECTOR, selector)
            
            if last_element is None:
                last_element = current_element
                stable_start = time.time()
            elif current_element == last_element:
                if stable_start and (time.time() - stable_start) >= stability_time:
                    return current_element
            else:
                last_element = current_element
                stable_start = time.time()
                
        except Exception:
            pass
        
        time.sleep(0.5)
    
    return None 