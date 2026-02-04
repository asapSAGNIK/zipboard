"""
Google Sheets Manager Module
Handles reading/writing article catalog to Google Sheets
"""
import gspread
from google.oauth2.service_account import Credentials
from typing import List, Dict, Optional
from datetime import datetime

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from config import GOOGLE_SHEETS_CREDENTIALS, SPREADSHEET_NAME


class SheetManager:
    """Manages Google Sheets operations for article catalog"""
    
    # Column headers for the spreadsheet
    HEADERS = [
        "Article ID",
        "Article Title", 
        "Category",
        "URL",
        "Last Updated",
        "Topics Covered",
        "Content Type",
        "Word Count",
        "Has Screenshots",
        "Gaps Identified"
    ]
    
    def __init__(self, spreadsheet_url: str = None):
        """
        Initialize the Google Sheets connection.
        
        Args:
            spreadsheet_url: Optional URL of existing spreadsheet. 
                           If None, will create/find by SPREADSHEET_NAME.
        """
        self.credentials = self._get_credentials()
        self.client = gspread.authorize(self.credentials)
        self.spreadsheet_url = spreadsheet_url
        self.spreadsheet = None
        self.worksheet = None
    
    def _get_credentials(self) -> Credentials:
        """Load Google service account credentials"""
        scopes = [
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive"
        ]
        
        return Credentials.from_service_account_file(
            GOOGLE_SHEETS_CREDENTIALS,
            scopes=scopes
        )
    
    def connect(self) -> bool:
        """
        Connect to the spreadsheet, creating if necessary.
        
        Returns:
            True if connection successful
        """
        try:
            if self.spreadsheet_url:
                # Open by URL
                self.spreadsheet = self.client.open_by_url(self.spreadsheet_url)
                print(f"✅ Connected to spreadsheet: {self.spreadsheet.title}")
            else:
                # Try to open by name, create if doesn't exist
                try:
                    self.spreadsheet = self.client.open(SPREADSHEET_NAME)
                    print(f"✅ Found existing spreadsheet: {SPREADSHEET_NAME}")
                except gspread.SpreadsheetNotFound:
                    self.spreadsheet = self.client.create(SPREADSHEET_NAME)
                    print(f"✅ Created new spreadsheet: {SPREADSHEET_NAME}")
            
            # Get or create the main worksheet
            self.worksheet = self.spreadsheet.sheet1
            self.worksheet.update_title("Articles Catalog")
            
            # Ensure headers exist
            self._ensure_headers()
            
            return True
            
        except Exception as e:
            print(f"❌ Failed to connect to spreadsheet: {e}")
            return False
    
    def _ensure_headers(self):
        """Ensure the header row exists"""
        try:
            first_row = self.worksheet.row_values(1)
            if first_row != self.HEADERS:
                # Clear and set headers
                self.worksheet.update("A1:J1", [self.HEADERS])
                # Format header row (bold)
                self.worksheet.format("A1:J1", {
                    "textFormat": {"bold": True},
                    "backgroundColor": {"red": 0.2, "green": 0.6, "blue": 0.9}
                })
                print("📋 Headers initialized")
        except Exception as e:
            print(f"⚠️ Error setting headers: {e}")
    
    def write_articles(self, articles: List[Dict], clear_existing: bool = True) -> int:
        """
        Write articles to the spreadsheet.
        
        Args:
            articles: List of article dictionaries
            clear_existing: If True, clear existing data before writing
            
        Returns:
            Number of articles written
        """
        if not self.worksheet:
            print("❌ Not connected to spreadsheet")
            return 0
        
        if clear_existing:
            # Clear all data except header
            self.worksheet.batch_clear(["A2:J1000"])
        
        # Prepare rows
        rows = []
        for article in articles:
            row = [
                article.get("article_id", ""),
                article.get("title", ""),
                article.get("category", ""),
                article.get("url", ""),
                article.get("last_updated", ""),
                article.get("topics_covered", ""),
                article.get("content_type", ""),
                str(article.get("word_count", 0)),
                article.get("has_screenshots", "No"),
                article.get("gaps_identified", "")
            ]
            rows.append(row)
        
        if rows:
            # Batch update for efficiency
            start_row = 2
            end_row = start_row + len(rows) - 1
            cell_range = f"A{start_row}:J{end_row}"
            
            self.worksheet.update(cell_range, rows)
            print(f"✅ Written {len(rows)} articles to spreadsheet")
            
            # Auto-resize columns
            try:
                self.worksheet.columns_auto_resize(0, 10)
            except:
                pass  # Some API versions don't support this
        
        return len(rows)
    
    def get_existing_articles(self) -> Dict[str, Dict]:
        """
        Get existing articles from spreadsheet indexed by URL.
        
        Returns:
            Dictionary mapping URL to article data
        """
        if not self.worksheet:
            return {}
        
        try:
            all_values = self.worksheet.get_all_values()
            
            if len(all_values) <= 1:  # Only headers or empty
                return {}
            
            headers = all_values[0]
            articles = {}
            
            for row in all_values[1:]:
                if len(row) >= 4:  # Minimum: ID, Title, Category, URL
                    url = row[3] if len(row) > 3 else ""
                    if url:
                        articles[url] = {
                            "article_id": row[0] if len(row) > 0 else "",
                            "title": row[1] if len(row) > 1 else "",
                            "category": row[2] if len(row) > 2 else "",
                            "url": url,
                            "last_updated": row[4] if len(row) > 4 else "",
                            "topics_covered": row[5] if len(row) > 5 else "",
                            "content_type": row[6] if len(row) > 6 else "",
                            "word_count": row[7] if len(row) > 7 else "0",
                            "has_screenshots": row[8] if len(row) > 8 else "No",
                            "gaps_identified": row[9] if len(row) > 9 else ""
                        }
            
            return articles
            
        except Exception as e:
            print(f"⚠️ Error reading existing articles: {e}")
            return {}
    
    def update_article_gaps(self, url: str, gaps: str) -> bool:
        """
        Update the gaps column for a specific article.
        
        Args:
            url: Article URL to update
            gaps: Gap description to set
            
        Returns:
            True if successful
        """
        try:
            # Find the row with this URL
            cell = self.worksheet.find(url)
            if cell:
                # Update the gaps column (column J = 10)
                self.worksheet.update_cell(cell.row, 10, gaps)
                return True
        except Exception as e:
            print(f"⚠️ Error updating gaps: {e}")
        
        return False
    
    def get_spreadsheet_url(self) -> str:
        """Get the URL of the spreadsheet"""
        if self.spreadsheet:
            return self.spreadsheet.url
        return ""
    
    def add_gap_analysis_sheet(self, gaps: List[Dict]) -> bool:
        """
        Add a separate sheet for gap analysis results.
        
        Args:
            gaps: List of gap dictionaries
            
        Returns:
            True if successful
        """
        try:
            # Create or get gap analysis worksheet
            try:
                gap_sheet = self.spreadsheet.worksheet("Gap Analysis")
                gap_sheet.clear()
            except gspread.WorksheetNotFound:
                gap_sheet = self.spreadsheet.add_worksheet("Gap Analysis", 100, 10)
            
            # Set headers
            gap_headers = ["Gap ID", "Category", "Gap Description", "Priority", 
                          "Suggested Article Title", "Rationale"]
            gap_sheet.update("A1:F1", [gap_headers])
            gap_sheet.format("A1:F1", {
                "textFormat": {"bold": True},
                "backgroundColor": {"red": 0.9, "green": 0.3, "blue": 0.3}
            })
            
            # Add gap data
            rows = []
            for gap in gaps:
                rows.append([
                    gap.get("gap_id", ""),
                    gap.get("category", ""),
                    gap.get("description", ""),
                    gap.get("priority", ""),
                    gap.get("suggested_title", ""),
                    gap.get("rationale", "")
                ])
            
            if rows:
                gap_sheet.update(f"A2:F{len(rows) + 1}", rows)
                print(f"✅ Added {len(rows)} gaps to 'Gap Analysis' sheet")
            
            return True
            
        except Exception as e:
            print(f"⚠️ Error creating gap analysis sheet: {e}")
            return False


# Quick test
if __name__ == "__main__":
    manager = SheetManager()
    if manager.connect():
        print(f"\n📊 Spreadsheet URL: {manager.get_spreadsheet_url()}")
        
        # Test with sample data
        test_articles = [
            {
                "article_id": "KB-001",
                "title": "Test Article",
                "category": "Testing",
                "url": "https://example.com/test",
                "last_updated": "2024-01-01",
                "topics_covered": "testing, sample",
                "content_type": "How-to Guide",
                "word_count": 100,
                "has_screenshots": "Yes",
                "gaps_identified": ""
            }
        ]
        
        manager.write_articles(test_articles)
