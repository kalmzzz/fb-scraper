#!/usr/bin/env python3
"""
Complete Facebook Ads Scraper with browser automation and web interface support.
"""

import sys
import os
import time
import json
from datetime import datetime
from urllib.parse import parse_qs, urlparse
from scrapers.ad_scraper import FacebookAdScraper
from scrapers.browser_controller import BrowserController

class FacebookAdsScraper:
    """Complete Facebook Ads Scraper with browser automation"""
    
    def __init__(self):
        """Initialize the scraper with all required components"""
        self.ad_scraper = FacebookAdScraper()
        self.sb = None  # Will be initialized when needed
        self.browser_controller = None  # Will be initialized when sb is ready
        
    def parse_ad_library_url(self, url):
        """Parse Facebook Ad Library URL to extract page ID and parameters"""
        try:
            parsed_url = urlparse(url)
            query_params = parse_qs(parsed_url.query)
            
            # Extract page ID from view_all_page_id parameter
            page_id = query_params.get('view_all_page_id', [None])[0]
            
            # Extract country
            country = query_params.get('country', ['ALL'])[0]
            
            # Extract other parameters
            ad_type = query_params.get('ad_type', ['all'])[0]
            active_status = query_params.get('active_status', ['active'])[0]
            
            return {
                'page_id': page_id,
                'country': country,
                'ad_type': ad_type,
                'active_status': active_status,
                'is_page_search': page_id is not None
            }
        except Exception as e:
            print(f"Error parsing URL: {str(e)}")
            return None
    
    def scrape_from_url(self, url):
        """Main method to scrape ads from a Facebook Ad Library URL"""
        try:
            print(f"🔗 Starting scrape for URL: {url}")
            
            # Parse the URL to get parameters
            url_info = self.parse_ad_library_url(url)
            if not url_info:
                raise Exception("Failed to parse Facebook Ad Library URL")
            
            print(f"📊 URL Info: {url_info}")
            
            # Start browser and navigate to URL
            # Initialize SeleniumBase
            print("🚀 Starting browser with SeleniumBase...")
            
            from seleniumbase import SB
            
            # Initialize SeleniumBase using the SB() Manager
            with SB() as sb:
                self.sb = sb
                self.browser_controller = BrowserController(self.sb)
                
                print("🌐 Navigating to Facebook Ad Library...")
                self.sb.open(url)            # Initialize browser controller with SeleniumBase
            self.sb = temp_scraper
            self.browser_controller = BrowserController(self.sb)
            
            print("🌐 Navigating to Facebook Ad Library...")
            self.sb.open(url)            
            # Wait for page to load
            print("⏳ Waiting for page to load...")
            time.sleep(5)
            
            # Scroll and get HTML content
            print("📜 Scrolling to load ads...")
            html_content = self.browser_controller.scroll_to_bottom_and_get_html()
            
            # Extract keyword/page name for scraping context
            keyword = url_info.get('page_id', 'facebook_ads')
            
            # Scrape ads from HTML content
            print(f"🔍 Extracting ads from HTML content...")
            scraped_data = self.ad_scraper.scrape_facebook_ads(html_content, keyword)
            
            # Close browser
            self.browser_controller.close_browser()
            
            # Prepare result
            result = {
                'success': True,
                'ads': scraped_data,
                'scraped_at': datetime.now().isoformat(),
                'url': url,
                'url_info': url_info,
                'total_ads': len(scraped_data)
            }
            
            print(f"✅ Successfully scraped {len(scraped_data)} ads")
            return result
            
        except Exception as e:
            print(f"❌ Scraping failed: {str(e)}")
            # Make sure to close browser on error
            try:
                self.browser_controller.close_browser()
            except:
                pass
            
            # Return error result
            return {
                'success': False,
                'error': str(e),
                'ads': [],
                'scraped_at': datetime.now().isoformat(),
                'url': url,
                'total_ads': 0
            }

# Test function for direct execution
def test_scraper():
    """Test the scraper with a sample URL"""
    test_url = "https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=ALL&is_targeted_country=false&media_type=all&search_type=page&source=page-transparency-widget&view_all_page_id=534887769719009"
    
    scraper = FacebookAdsScraper()
    result = scraper.scrape_from_url(test_url)
    
    print("=" * 50)
    print("SCRAPING RESULT:")
    print(json.dumps(result, indent=2, default=str))
    
    return result

if __name__ == "__main__":
    test_scraper()