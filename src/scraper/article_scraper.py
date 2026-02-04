"""
Article Scraper Module
Fetches articles from zipBoard help center using sitemap.xml
"""
import requests
import time
import xml.etree.ElementTree as ET
from typing import List, Dict, Optional
from datetime import datetime
from tqdm import tqdm

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from config import (
    SITEMAP_URL, 
    REQUEST_DELAY, 
    REQUEST_TIMEOUT, 
    USER_AGENT
)
from src.scraper.article_parser import ArticleParser


class ArticleScraper:
    """Scrapes articles from zipBoard help center"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": USER_AGENT})
        self.parser = ArticleParser()
        
    def fetch_sitemap(self) -> List[Dict]:
        """
        Parse sitemap.xml to get all article URLs with last modified dates.
        
        Returns:
            List of dicts with 'url' and 'lastmod' keys
        """
        print("📥 Fetching sitemap...")
        response = self.session.get(SITEMAP_URL, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        
        # Parse XML
        root = ET.fromstring(response.content)
        
        # Handle XML namespace
        namespace = {"ns": "https://www.sitemaps.org/schemas/sitemap/0.9"}
        
        articles = []
        for url_elem in root.findall("ns:url", namespace):
            loc = url_elem.find("ns:loc", namespace)
            lastmod = url_elem.find("ns:lastmod", namespace)
            
            if loc is not None:
                url = loc.text
                # Only include actual articles (not category/collection pages)
                if "/article/" in url:
                    articles.append({
                        "url": url,
                        "lastmod": lastmod.text if lastmod is not None else None
                    })
        
        print(f"✅ Found {len(articles)} articles in sitemap")
        return articles
    
    def fetch_article_content(self, url: str) -> Optional[str]:
        """
        Fetch the HTML content of a single article.
        
        Args:
            url: The article URL
            
        Returns:
            HTML content as string, or None if failed
        """
        try:
            response = self.session.get(url, timeout=REQUEST_TIMEOUT)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            print(f"⚠️ Failed to fetch {url}: {e}")
            return None
    
    def scrape_all_articles(self, limit: Optional[int] = None) -> List[Dict]:
        """
        Scrape all articles from the help center.
        
        Args:
            limit: Optional limit on number of articles to scrape (for testing)
            
        Returns:
            List of parsed article data dictionaries
        """
        # Get all article URLs from sitemap
        sitemap_entries = self.fetch_sitemap()
        
        if limit:
            sitemap_entries = sitemap_entries[:limit]
            print(f"🔢 Limiting to {limit} articles for this run")
        
        articles = []
        print(f"\n🔄 Scraping {len(sitemap_entries)} articles (with {REQUEST_DELAY}s delay between requests)...")
        
        for i, entry in enumerate(tqdm(sitemap_entries, desc="Scraping")):
            url = entry["url"]
            lastmod = entry["lastmod"]
            
            # Fetch article HTML
            html_content = self.fetch_article_content(url)
            
            if html_content:
                # Parse the article
                article_data = self.parser.parse_article(html_content, url, lastmod)
                
                if article_data:
                    # Generate article ID
                    article_data["article_id"] = f"KB-{str(i + 1).zfill(3)}"
                    articles.append(article_data)
            
            # Polite delay between requests
            if i < len(sitemap_entries) - 1:
                time.sleep(REQUEST_DELAY)
        
        print(f"\n✅ Successfully scraped {len(articles)} articles")
        return articles
    
    def scrape_single_article(self, url: str) -> Optional[Dict]:
        """
        Scrape a single article by URL.
        
        Args:
            url: The article URL
            
        Returns:
            Parsed article data dictionary, or None if failed
        """
        html_content = self.fetch_article_content(url)
        
        if html_content:
            return self.parser.parse_article(html_content, url)
        
        return None


# Quick test
if __name__ == "__main__":
    scraper = ArticleScraper()
    
    # Test fetching sitemap
    entries = scraper.fetch_sitemap()
    print(f"\nFirst 5 articles:")
    for entry in entries[:5]:
        print(f"  - {entry['url']}")
        print(f"    Last modified: {entry['lastmod']}")
