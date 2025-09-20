#!/usr/bin/env python3
"""
Leboncoin Scraper
================

A professional web scraper for extracting listing data from Leboncoin.fr
using cloud scraping APIs to avoid IP blocking and handle large-scale scraping.

Author: Leboncoin Scraper Project
Date: September 2025
"""

import os
import time
import requests
import pandas as pd
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from datetime import datetime
import logging

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scraper.log'),
        logging.StreamHandler()
    ]
)

class LeboncoinScraper:
    def __init__(self):
        """Initialize the scraper with API configuration"""
        self.api_key = os.getenv('SCRAPINGBEE_API_KEY')
        self.api_service = os.getenv('API_SERVICE', 'scrapingbee')
        self.max_retries = int(os.getenv('MAX_RETRIES', 3))
        self.delay = float(os.getenv('DELAY_BETWEEN_REQUESTS', 1))
        self.enable_js = os.getenv('ENABLE_JAVASCRIPT', 'true').lower() == 'true'
        
        # Performance tracking
        self.consecutive_failures = 0
        self.max_consecutive_failures = 10  # Stop after 10 consecutive failures
        self.api_exhausted = False
        
        if not self.api_key or self.api_key == 'your_api_key_here':
            raise ValueError("Please set your API key in the .env file")
        
        self.scraped_data = []
        logging.info(f"Initialized scraper with {self.api_service} API")
    
    def make_api_request(self, url):
        """Make a request through the scraping API with improved error handling"""
        # Early exit if API is exhausted
        if self.api_exhausted:
            logging.warning("API credits exhausted, skipping request")
            return None
            
        if self.api_service == 'scrapingbee':
            api_url = 'https://app.scrapingbee.com/api/v1/'
            params = {
                'api_key': self.api_key,
                'url': url,
                'render_js': str(self.enable_js).lower()
            }
        else:
            raise ValueError(f"Unsupported API service: {self.api_service}")
        
        for attempt in range(self.max_retries):
            try:
                response = requests.get(api_url, params=params, timeout=30)
                
                if response.status_code == 200:
                    self.consecutive_failures = 0  # Reset failure counter
                    return response.text
                elif response.status_code == 401:
                    # API credits exhausted
                    logging.error("API credits exhausted (401 error)")
                    self.api_exhausted = True
                    return None
                elif response.status_code == 422:
                    logging.error(f"Invalid URL or blocked: {url}")
                    return None
                else:
                    logging.warning(f"API returned status {response.status_code} for {url}")
                    
            except requests.exceptions.RequestException as e:
                logging.warning(f"Request failed (attempt {attempt + 1}): {e}")
                
            # Only retry if not API exhausted and not last attempt
            if not self.api_exhausted and attempt < self.max_retries - 1:
                time.sleep(self.delay * (attempt + 1))
        
        # Track consecutive failures
        self.consecutive_failures += 1
        logging.error(f"Failed to fetch {url} after {self.max_retries} attempts")
        
        # Check if we should stop scraping due to too many failures
        if self.consecutive_failures >= self.max_consecutive_failures:
            logging.error(f"Too many consecutive failures ({self.consecutive_failures}), likely API issue")
            self.api_exhausted = True
        
        return None
    
    def is_search_page(self, url):
        """Check if URL is a search results page"""
        return '/recherche' in url or 'text=' in url
    
    def extract_listing_urls_from_search(self, html, base_url):
        """Extract individual listing URLs from search results page"""
        if not html:
            return []
        
        try:
            soup = BeautifulSoup(html, 'html.parser')
            listing_urls = []
            
            # Find all listing links in search results
            # Leboncoin uses specific selectors for listing links
            link_selectors = [
                'a[data-qa-id="aditem_container"]',  # Primary selector
                'a[href*="/ad/"]',  # Backup selector
                'div[data-qa-id="aditem_container"] a',  # Alternative
                '.cardContent a'  # Another possible selector
            ]
            
            for selector in link_selectors:
                links = soup.select(selector)
                if links:
                    break
            
            for link in links:
                href = link.get('href')
                if href:
                    # Convert relative URLs to absolute
                    if href.startswith('/'):
                        full_url = 'https://www.leboncoin.fr' + href
                    elif href.startswith('http'):
                        full_url = href
                    else:
                        continue
                    
                    # Only include individual listing URLs
                    if '/ad/' in full_url and full_url not in listing_urls:
                        listing_urls.append(full_url)
            
            logging.info(f"Found {len(listing_urls)} listing URLs on search page")
            return listing_urls
            
        except Exception as e:
            logging.error(f"Error extracting listing URLs from search page: {e}")
            return []
    
    def get_next_page_url(self, html, current_url):
        """Extract next page URL from search results"""
        if not html:
            return None
        
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            # Look for next page link
            next_selectors = [
                'a[data-qa-id="pagination_next"]',
                'a[aria-label="Page suivante"]',
                '.pagination a:contains("Suivant")',
                'a[href*="page="]'
            ]
            
            for selector in next_selectors:
                next_link = soup.select_one(selector)
                if next_link:
                    href = next_link.get('href')
                    if href:
                        if href.startswith('/'):
                            return 'https://www.leboncoin.fr' + href
                        elif href.startswith('http'):
                            return href
            
            return None
            
        except Exception as e:
            logging.error(f"Error finding next page URL: {e}")
            return None

    def extract_listing_data(self, html, url):
        """Extract listing data from HTML"""
        if not html:
            return None
        
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            # Initialize data dictionary with only required fields
            data = {
                'url': url,
                'title': 'N/A',
                'price': 'N/A',
                'description': 'N/A',
                'images_count': 0,
                'image_urls': [],
                'scraped_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
            # Extract title
            title_elem = soup.find('h1', {'data-qa-id': 'adview_title'})
            if title_elem:
                data['title'] = title_elem.get_text(strip=True)
            
            # Extract price - Updated selectors for current Leboncoin structure
            price_selectors = [
                'span[data-qa-id="adview_price"]',
                '.ad-price span',
                '[data-testid="price"]',
                '.price span',
                'span:contains("€")'
            ]
            
            for selector in price_selectors:
                try:
                    price_elem = soup.select_one(selector)
                    if price_elem and price_elem.get_text(strip=True):
                        data['price'] = price_elem.get_text(strip=True)
                        break
                except:
                    continue
            
            # Extract description
            desc_elem = soup.find('div', {'data-qa-id': 'adview_description_container'})
            if desc_elem:
                data['description'] = desc_elem.get_text(strip=True)
            
            # Remove all unnecessary extractions (location, seller, category, etc.)
            # Keep only: title, price, description, images
            
            # Extract image URLs
            image_urls = []
            # Look for images in various containers
            img_selectors = [
                'img[src*="leboncoin"]',
                '.gallery img',
                '[data-qa-id*="image"] img',
                '.carousel img',
                'picture img'
            ]
            
            for selector in img_selectors:
                images = soup.select(selector)
                for img in images:
                    src = img.get('src') or img.get('data-src')
                    if src and 'leboncoin' in src and src not in image_urls:
                        # Convert to high-res URL if possible
                        if 'ad-thumb' in src:
                            src = src.replace('ad-thumb', 'ad-large')
                        image_urls.append(src)
            
            data['image_urls'] = image_urls
            data['images_count'] = len(image_urls)
            
            return data
            
        except Exception as e:
            logging.error(f"Error extracting data from {url}: {e}")
            return None
    
    def scrape_search_page(self, search_url, max_pages=100):
        """Scrape all listings from search results with pagination"""
        all_listing_urls = []
        current_url = search_url
        page_count = 0
        
        logging.info(f"Starting search page scraping from: {search_url}")
        logging.info(f"Maximum pages to scrape: {max_pages}")
        
        while current_url and page_count < max_pages:
            page_count += 1
            logging.info(f"Scraping search page {page_count}/{max_pages}")
            
            # Get the search page HTML
            html = self.make_api_request(current_url)
            if not html:
                logging.error(f"Failed to fetch search page {page_count}")
                break
            
            # Extract listing URLs from this page
            page_listing_urls = self.extract_listing_urls_from_search(html, current_url)
            if not page_listing_urls:
                logging.warning(f"No listing URLs found on page {page_count}")
                break
            
            all_listing_urls.extend(page_listing_urls)
            logging.info(f"Found {len(page_listing_urls)} listings on page {page_count}")
            
            # Get next page URL
            next_url = self.get_next_page_url(html, current_url)
            if next_url and next_url != current_url:
                current_url = next_url
                # Add delay between page requests
                time.sleep(self.delay)
            else:
                logging.info("No more pages found or reached end of pagination")
                break
        
        # Remove duplicates while preserving order
        unique_urls = []
        seen = set()
        for url in all_listing_urls:
            if url not in seen:
                unique_urls.append(url)
                seen.add(url)
        
        logging.info(f"Search completed: Found {len(unique_urls)} unique listings across {page_count} pages")
        return unique_urls

    def scrape_url(self, url):
        """Scrape a single URL (handles both individual listings and search pages)"""
        logging.info(f"Scraping: {url}")
        
        # Check if this is a search page
        if self.is_search_page(url):
            logging.info("Detected search page - extracting individual listings")
            listing_urls = self.scrape_search_page(url)
            
            if not listing_urls:
                logging.error("No listings found in search results")
                return False
            
            # Scrape each individual listing with improved error handling
            successful = 0
            total = len(listing_urls)
            
            for i, listing_url in enumerate(listing_urls, 1):
                # Early exit if API is exhausted
                if self.api_exhausted:
                    logging.info(f"API exhausted, stopping at listing {i}/{total}")
                    break
                    
                logging.info(f"Scraping listing {i}/{total}: {listing_url[:80]}...")
                
                html = self.make_api_request(listing_url)
                if html:
                    data = self.extract_listing_data(html, listing_url)
                    if data:
                        self.scraped_data.append(data)
                        successful += 1
                        logging.info(f"Success: {data['title'][:50]}...")
                
                # Add delay between individual listing requests (only if continuing)
                if i < total and not self.api_exhausted:
                    time.sleep(self.delay)
            
            final_message = f"Search scraping completed: {successful}/{total} listings scraped successfully"
            if self.api_exhausted:
                final_message += " (stopped due to API exhaustion)"
            
            logging.info(final_message)
            return successful > 0
        
        else:
            # Handle individual listing URL (original functionality)
            html = self.make_api_request(url)
            if html:
                data = self.extract_listing_data(html, url)
                if data:
                    self.scraped_data.append(data)
                    logging.info(f"Successfully scraped: {data['title']}")
                    return True
        
        logging.error(f"Failed to scrape: {url}")
        return False
    
    def scrape_from_file(self, file_path):
        """Scrape URLs from a file"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Input file not found: {file_path}")
        
        with open(file_path, 'r', encoding='utf-8') as f:
            urls = [line.strip() for line in f if line.strip()]
        
        total_urls = len(urls)
        logging.info(f"Found {total_urls} URLs to scrape")
        
        successful = 0
        for i, url in enumerate(urls, 1):
            logging.info(f"Progress: {i}/{total_urls}")
            
            if self.scrape_url(url):
                successful += 1
            
            # Delay between requests
            if i < total_urls:
                time.sleep(self.delay)
        
        logging.info(f"Scraping completed: {successful}/{total_urls} successful")
        return successful
    
    def save_to_excel(self, filename=None):
        """Save scraped data to Excel file"""
        if not self.scraped_data:
            logging.warning("No data to save")
            return
        
        if filename is None:
            filename = f"output/{os.getenv('OUTPUT_FILENAME', 'leboncoin_data')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        # Create DataFrame
        df = pd.DataFrame(self.scraped_data)
        
        # Save to Excel with formatting
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Leboncoin_Data', index=False)
            
            # Auto-adjust column widths
            worksheet = writer.sheets['Leboncoin_Data']
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[column_letter].width = adjusted_width
        
        logging.info(f"Data saved to: {filename}")
        logging.info(f"Total records: {len(self.scraped_data)}")


def main():
    """Main function"""
    print("Leboncoin Scraper v2.1 - Optimized Performance")
    print("=" * 60)
    print("Fields extracted: Title, Price, Description, Image URLs")
    print()
    
    try:
        scraper = LeboncoinScraper()
        
        # Check if input file exists
        input_file = "input/urls.txt"
        if not os.path.exists(input_file):
            print(f"Input file not found: {input_file}")
            print("Please create the file and add your URLs (one per line)")
            print("Supports both individual listing URLs and search page URLs")
            return
        
        # Start scraping
        successful = scraper.scrape_from_file(input_file)
        
        # Save results
        if successful > 0:
            scraper.save_to_excel()
            print(f"Scraping completed!")
            print(f"Records scraped: {len(scraper.scraped_data)}")
            print(f"Data fields: Title, Price, Description, Images ({len(scraper.scraped_data[0]['image_urls'])} avg per listing)")
            
            if scraper.api_exhausted:
                print("Note: Scraping stopped due to API credit exhaustion")
                print("Consider upgrading API plan for larger datasets")
        else:
            print("No data was scraped")
            if scraper.api_exhausted:
                print("Reason: API credits exhausted")
    
    except Exception as e:
        logging.error(f"Fatal error: {e}")
        print(f"Error: {e}")


if __name__ == "__main__":
    main()