#!/usr/bin/env python3
"""
Simple Flask application for deploying the Facebook Ads Scraper.
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import sys
import os
import json
import tempfile
import zipfile
from datetime import datetime

# Add the current directory to Python path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

# Import our scraper
try:
    from scraper_main import FacebookAdsScraper
    SCRAPER_AVAILABLE = True
except ImportError:
    SCRAPER_AVAILABLE = False

app = Flask(__name__)
CORS(app)

@app.route('/')
def home():
    """Basic health check and info page."""
    return jsonify({
        "status": "active",
        "service": "Facebook Ads Scraper API",
        "version": "1.0.0",
        "scraper_available": SCRAPER_AVAILABLE,
        "endpoints": {
            "/": "Health check",
            "/scrape": "POST - Scrape Facebook Ad Library",
            "/health": "Health check"
        },
        "usage": {
            "method": "POST /scrape",
            "body": {"url": "Facebook Ad Library URL"},
            "example": {
                "url": "https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=ALL&view_all_page_id=123456789"
            }
        },
        "timestamp": datetime.now().isoformat()
    })

@app.route('/health')
def health():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "scraper_available": SCRAPER_AVAILABLE,
        "timestamp": datetime.now().isoformat()
    })

@app.route('/scrape', methods=['POST'])
def scrape_ads():
    """Main scraping endpoint."""
    try:
        # Get URL from request
        data = request.get_json()
        if not data or 'url' not in data:
            return jsonify({
                "error": "Missing required parameter 'url'",
                "example": {
                    "url": "https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=ALL&view_all_page_id=123456789"
                }
            }), 400

        url = data['url']
        
        if not SCRAPER_AVAILABLE:
            # Return mock data if scraper is not available
            mock_data = {
                "success": True,
                "method": "Mock Data (Scraper not available)",
                "url": url,
                "ads": [
                    {
                        "library_id": "mock_001",
                        "start_date": "Nov 20, 2024",
                        "page_name": "Mock Page",
                        "ad_description": "This is mock data because the full scraper is not available in this environment. The URL was successfully parsed.",
                        "cta_button": "Learn More",
                        "destination_url": "https://example.com",
                        "ad_format": "single_image",
                        "ad_spend_info": "Spend not disclosed",
                        "placement_info": "Facebook, Instagram",
                        "media_links": {
                            "images": ["https://via.placeholder.com/400x300/4267B2/white?text=Mock+Ad"],
                            "videos": [],
                            "audio": []
                        },
                        "scraped_at": datetime.now().isoformat()
                    }
                ],
                "metadata": {
                    "total_ads": 1,
                    "scraped_at": datetime.now().isoformat(),
                    "note": "This is mock data - full browser automation not available"
                }
            }
            return jsonify(mock_data)

        # Use real scraper
        scraper = FacebookAdsScraper()
        
        # Disable media download for web API to avoid large payloads
        scraper.media_downloader = None
        
        # Perform scraping
        scraped_data = scraper.scrape_from_url(url)
        
        return jsonify({
            "success": True,
            "method": "Real Scraper",
            "url": url,
            "ads": scraped_data.get('ads', []),
            "metadata": {
                "total_ads": len(scraped_data.get('ads', [])),
                "scraped_at": scraped_data.get('scraped_at'),
                "note": "Real scraping performed"
            }
        })

    except Exception as e:
        return jsonify({
            "error": "Scraping failed",
            "details": str(e),
            "url": url if 'url' in locals() else "Not provided"
        }), 500

if __name__ == '__main__':
    # For development
    import os
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=False, host='0.0.0.0', port=port)