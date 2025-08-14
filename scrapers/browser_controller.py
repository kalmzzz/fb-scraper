# scrapers/browser_controller.py
"""Browser control and scrolling functionality"""

import time
import threading
from typing import Optional

class BrowserController:
    def __init__(self, sb):
        self.sb = sb
        from config import Config
        self.config = Config()
    
    def count_ad_elements(self):
        """Count elements matching the ad selector"""
        try:
            elements = self.sb.find_elements(self.config.AD_WRAPPER_SELECTOR)
            return len(elements)
        except Exception as e:
            print(f"Error counting elements: {e}")
            return 0
    
    def try_load_more_content(self):
        """Try various methods to trigger loading more content"""
        try:
            # Check for loading indicators
            if self.sb.is_element_present("div[role='progressbar']"):
                print("Found loading indicator, waiting...")
                time.sleep(self.config.LOAD_WAIT_TIME)
            
            # Try to find and click load more buttons
            load_more_selectors = [
                "[data-testid='more-items-button']",
                "button:contains('See more')",
                "button:contains('Load more')",
                "[aria-label*='more']"
            ]
            
            for selector in load_more_selectors:
                if self.sb.is_element_present(selector):
                    print(f"Found load more button: {selector}")
                    self.sb.click(selector)
                    time.sleep(3)
                    break
                    
        except Exception as e:
            print(f"Error trying load more: {e}")
    
    def simulate_user_interaction(self):
        """Simulate user interactions to trigger content loading"""
        self.sb.execute_script("""
            // Trigger scroll events
            window.dispatchEvent(new Event('scroll'));
            window.dispatchEvent(new Event('resize'));
            
            // Simulate mouse movement
            const event = new MouseEvent('mousemove', {
                view: window,
                bubbles: true,
                cancelable: true,
                clientX: window.innerWidth / 2,
                clientY: window.innerHeight / 2
            });
            document.dispatchEvent(event);
        """)
    
    def set_freshness_sorting(self):
        """Set up sorting by freshness (newest first) on Facebook Ads Library"""
        try:
            print("🔄 Setting up freshness sorting...")
            
            # Wait for page to load
            self.sb.sleep(3)
            
            # Try to find and click sort dropdown - multiple selectors to try
            sort_selectors = [
                "div[role='button'][aria-label*='Sort']",
                "div[role='button'][aria-label*='sort']",
                "button[aria-label*='Sort']", 
                "button[aria-label*='sort']",
                "[data-testid='sort-dropdown']",
                "div:contains('Sort')",
                "span:contains('Sort')",
                "div[aria-haspopup='menu']",
            ]
            
            sort_clicked = False
            for selector in sort_selectors:
                try:
                    elements = self.sb.find_elements(selector)
                    for element in elements:
                        text = element.text.lower()
                        if 'sort' in text or element.get_attribute('aria-label'):
                            aria_label = element.get_attribute('aria-label')
                            if aria_label and 'sort' in aria_label.lower():
                                self.sb.click(element)
                                print(f"✅ Clicked sort button: {aria_label}")
                                sort_clicked = True
                                break
                    if sort_clicked:
                        break
                except:
                    continue
            
            if sort_clicked:
                self.sb.sleep(2)
                
                # Try to find and click "Newest" or "Most recent" option
                freshness_selectors = [
                    "div[role='option'][aria-label*='recent']",
                    "div[role='option'][aria-label*='newest']", 
                    "div[role='option'][aria-label*='latest']",
                    "div[role='menuitem']:contains('recent')",
                    "div[role='menuitem']:contains('newest')",
                    "div[role='menuitem']:contains('latest')",
                    "span:contains('Most recent')",
                    "span:contains('Newest')",
                    "span:contains('Latest')",
                ]
                
                for selector in freshness_selectors:
                    try:
                        elements = self.sb.find_elements(selector)
                        for element in elements:
                            text = element.text.lower()
                            aria_label = element.get_attribute('aria-label') or ""
                            if any(keyword in text or keyword in aria_label.lower() 
                                  for keyword in ['recent', 'newest', 'latest', 'fresh']):
                                self.sb.click(element)
                                print(f"✅ Selected freshness sort: {text or aria_label}")
                                self.sb.sleep(2)
                                return True
                    except:
                        continue
                        
            # Alternative approach: use keyboard shortcuts
            try:
                print("🔄 Trying keyboard shortcut approach...")
                self.sb.send_keys("body", "s")  # Common shortcut for sort
                self.sb.sleep(1)
                self.sb.send_keys("body", "r")  # For "recent"
                self.sb.sleep(2)
            except:
                pass
                
            print("⚠️  Could not find freshness sort option - will proceed with default sorting")
            return False
            
        except Exception as e:
            print(f"⚠️  Error setting up freshness sorting: {e}")
            return False
    
    def scroll_to_bottom_and_get_html(self, enable_freshness_sort=True):
        """Improved infinite scrolling function for Facebook Ads Library with freshness sorting"""
        print("Starting infinite scroll...")
        
        # Set up freshness sorting first
        if enable_freshness_sort:
            self.set_freshness_sorting()
        
        print("Press Ctrl+C to stop scrolling, or close the browser window")
        
        scroll_count = 0
        stop_scrolling = False
        last_height = 0
        stall_count = 0
        
        # Element count stability tracking
        last_element_count = 0
        consecutive_no_change = 0
        max_no_change_attempts = 5  # Stop after 5 consecutive attempts with no new elements
        max_total_attempts = 50     # Absolute maximum attempts
        
        def check_for_stop():
            nonlocal stop_scrolling
            try:
                input("Press Enter to stop scrolling...\n")
                stop_scrolling = True
            except:
                pass
        
        # Start a thread to listen for user input
        stop_thread = threading.Thread(target=check_for_stop, daemon=True)
        stop_thread.start()
        
        try:
            # Wait for initial page load
            self.sb.sleep(2)
            print("Page loaded, starting scroll...")
            
            # Count initial elements
            initial_count = self.count_ad_elements()
            last_element_count = initial_count
            print(f"📊 Initial element count: {initial_count}")
            
            while not stop_scrolling and scroll_count < max_total_attempts:
                scroll_count += 1
                
                # Multiple scroll methods
                self.sb.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)
                
                try:
                    self.sb.scroll_to_bottom()
                except:
                    pass
                
                # Incremental scrolls
                current_position = self.sb.execute_script("return window.pageYOffset;")
                page_height = self.sb.execute_script("return document.body.scrollHeight")
                
                if current_position < page_height - 1000:
                    for i in range(3):
                        self.sb.execute_script(f"window.scrollBy(0, {page_height // 4});")
                        time.sleep(1)
                
                # Final scroll to bottom
                self.sb.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(self.config.LOAD_WAIT_TIME)
                
                # Count elements and check for new content
                current_element_count = self.count_ad_elements()
                print(f"📊 Current element count: {current_element_count}")
                
                # Check if element count has changed
                if current_element_count == last_element_count:
                    consecutive_no_change += 1
                    print(f"⏸️  No new elements loaded (attempt {consecutive_no_change}/{max_no_change_attempts})")
                    
                    if consecutive_no_change >= max_no_change_attempts:
                        print(f"🛑 Stopping: No new ads loaded for {max_no_change_attempts} consecutive attempts")
                        break
                else:
                    # New elements found, reset counter
                    consecutive_no_change = 0
                    last_element_count = current_element_count
                    print(f"✅ New ads loaded! (+{current_element_count - last_element_count})")
                
                new_height = self.sb.execute_script("return document.body.scrollHeight")
                
                if new_height > last_height:
                    last_height = new_height
                    stall_count = 0
                else:
                    stall_count += 1
                    
                    if stall_count < self.config.MAX_STALLS:
                        print("🔄 Trying alternative scroll methods...")
                        
                        # Alternative loading methods
                        self.sb.execute_script("window.scrollBy(0, -500);")
                        time.sleep(1)
                        self.sb.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                        time.sleep(3)
                        
                        self.try_load_more_content()
                        self.simulate_user_interaction()
                        time.sleep(3)
                        
                        # Check again after alternative methods
                        final_height = self.sb.execute_script("return document.body.scrollHeight")
                        final_element_count = self.count_ad_elements()
                        print(f"📊 After alternative methods - Element count: {final_element_count}")
                        
                        if final_element_count > current_element_count:
                            # Found new elements with alternative methods
                            current_element_count = final_element_count
                            consecutive_no_change = 0
                            last_element_count = current_element_count
                            print(f"✅ Alternative methods found new ads!")
                        
                        if final_height > last_height:
                            last_height = final_height
                            stall_count = 0
                    else:
                        # Reset stall count but don't continue infinitely
                        stall_count = 0
                        print("⚠️  Page height stalled, but checking for element count changes...")
                
                time.sleep(self.config.SCROLL_WAIT_TIME)
                
        except KeyboardInterrupt:
            print("\n🛑 Scrolling stopped by user (Ctrl+C)")
        except Exception as e:
            print(f"❌ Error during scrolling: {e}")
            import traceback
            traceback.print_exc()
        
        final_element_count = self.count_ad_elements()
        print(f"\n📊 SCROLLING COMPLETE")
        print(f"📈 Total scroll attempts: {scroll_count}")
        print(f"📊 Final element count: {final_element_count}")
        print(f"📏 Final page height: {last_height}")
        print(f"🎯 Elements gained: {final_element_count - initial_count}")
        
        return self.sb.get_page_source()
