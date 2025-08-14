import os
import requests
from urllib.parse import urlparse
from pathlib import Path
import time

class MediaDownloader:
    def __init__(self, download_dir="downloaded_media"):
        self.download_dir = Path(download_dir)
        self.download_dir.mkdir(exist_ok=True)
        
        # Set up session with proper headers to mimic browser
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
    
    def get_safe_filename(self, url, ad_id, media_type):
        """Generate a safe filename from URL and ad data"""
        try:
            parsed = urlparse(url)
            filename = Path(parsed.path).name
            
            # Extract file extension
            if '.' in filename:
                name, ext = filename.rsplit('.', 1)
                # Clean up parameters from extension
                ext = ext.split('?')[0].split('&')[0]
            else:
                ext = 'jpg' if media_type == 'image' else 'mp4'
                
            # Create safe filename
            safe_name = f"{ad_id}_{media_type}_{int(time.time())}.{ext}"
            return safe_name
            
        except Exception:
            ext = 'jpg' if media_type == 'image' else 'mp4'
            return f"{ad_id}_{media_type}_{int(time.time())}.{ext}"
    
    def download_file(self, url, filename, max_retries=3):
        """Download a single file with retry logic"""
        filepath = self.download_dir / filename
        
        for attempt in range(max_retries):
            try:
                print(f"📥 Downloading: {filename} (attempt {attempt + 1})")
                
                response = self.session.get(url, timeout=30, stream=True)
                response.raise_for_status()
                
                # Get file size if available
                file_size = int(response.headers.get('content-length', 0))
                
                with open(filepath, 'wb') as f:
                    downloaded = 0
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                            downloaded += len(chunk)
                            
                            # Simple progress indicator
                            if file_size > 0:
                                progress = (downloaded / file_size) * 100
                                print(f"\r   Progress: {progress:.1f}%", end='', flush=True)
                
                print(f"\n✅ Downloaded: {filename} ({downloaded} bytes)")
                return True, filepath
                
            except Exception as e:
                print(f"❌ Attempt {attempt + 1} failed: {e}")
                if attempt < max_retries - 1:
                    print(f"🔄 Retrying in 2 seconds...")
                    time.sleep(2)
                else:
                    print(f"❌ Failed to download {filename} after {max_retries} attempts")
                    return False, None
    
    def download_media_from_ad(self, ad_data, download_images=True, download_videos=True, limit_per_type=None):
        """Download media files from a single ad"""
        ad_id = ad_data.get('library_id', 'unknown')
        media_links = ad_data.get('media_links', {})
        
        results = {'images': [], 'videos': [], 'failed': []}
        
        # Download images
        if download_images and media_links.get('images'):
            images = media_links['images'][:limit_per_type] if limit_per_type else media_links['images']
            
            for i, url in enumerate(images):
                filename = self.get_safe_filename(url, f"{ad_id}_img{i+1}", 'image')
                success, filepath = self.download_file(url, filename)
                
                if success:
                    results['images'].append(str(filepath))
                else:
                    results['failed'].append(url)
        
        # Download videos  
        if download_videos and media_links.get('videos'):
            videos = media_links['videos'][:limit_per_type] if limit_per_type else media_links['videos']
            
            for i, url in enumerate(videos):
                filename = self.get_safe_filename(url, f"{ad_id}_vid{i+1}", 'video')
                success, filepath = self.download_file(url, filename)
                
                if success:
                    results['videos'].append(str(filepath))
                else:
                    results['failed'].append(url)
        
        return results
    
    def download_sample_media(self, scraped_data, num_samples=1):
        """Download sample media from scraped data for testing"""
        print(f"🎯 Testing media downloader with {num_samples} sample(s)")
        print(f"📁 Download directory: {self.download_dir}")
        
        sample_count = 0
        total_results = {'images': [], 'videos': [], 'failed': []}
        
        for ad_data in scraped_data:
            if sample_count >= num_samples:
                break
                
            media_links = ad_data.get('media_links', {})
            
            # Check if this ad has both images and videos
            has_images = len(media_links.get('images', [])) > 0
            has_videos = len(media_links.get('videos', [])) > 0
            
            if has_images or has_videos:
                print(f"\n📦 Processing ad: {ad_data.get('library_id', 'unknown')}")
                
                # Download only 1 image and 1 video for testing
                results = self.download_media_from_ad(
                    ad_data, 
                    download_images=has_images,
                    download_videos=has_videos,
                    limit_per_type=1
                )
                
                # Combine results
                for key in total_results:
                    total_results[key].extend(results[key])
                
                sample_count += 1
        
        return total_results 