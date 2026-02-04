"""
Workflow Orchestrator
Coordinates the full article auditing and gap detection workflow
"""
from typing import List, Dict, Optional
from datetime import datetime
from tqdm import tqdm

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from src.scraper import ArticleScraper
from src.llm import GapDetector
from src.spreadsheet import SheetManager


class WorkflowOrchestrator:
    """Orchestrates the full article audit workflow"""
    
    def __init__(self, spreadsheet_url: str = None):
        """
        Initialize the workflow orchestrator.
        
        Args:
            spreadsheet_url: Optional URL of existing Google Sheet
        """
        self.scraper = ArticleScraper()
        self.gap_detector = GapDetector()
        self.sheet_manager = SheetManager(spreadsheet_url)
        self.articles = []
        self.gaps = []
    
    def run_catalog_workflow(self, limit: Optional[int] = None, analyze_gaps: bool = True) -> Dict:
        """
        Run the full cataloging workflow.
        
        Args:
            limit: Optional limit on articles to scrape
            analyze_gaps: Whether to run AI gap analysis on each article
            
        Returns:
            Summary of the workflow results
        """
        start_time = datetime.now()
        print("\n" + "="*60)
        print("📚 zipBoard Help Article Audit System")
        print("="*60)
        
        # Step 1: Connect to Google Sheets
        print("\n[1/4] Connecting to Google Sheets...")
        if not self.sheet_manager.connect():
            return {"error": "Failed to connect to Google Sheets"}
        
        # Step 2: Scrape articles
        print("\n[2/4] Scraping articles from help center...")
        self.articles = self.scraper.scrape_all_articles(limit=limit)
        
        if not self.articles:
            return {"error": "No articles were scraped"}
        
        # Step 3: Analyze each article with AI (optional)
        if analyze_gaps:
            print("\n[3/4] Analyzing articles with AI...")
            self._analyze_articles_with_ai()
        else:
            print("\n[3/4] Skipping AI analysis (--no-analyze flag)")
        
        # Step 4: Write to Google Sheets
        print("\n[4/4] Writing to Google Sheets...")
        articles_written = self.sheet_manager.write_articles(self.articles)
        
        # Calculate summary
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        summary = {
            "articles_scraped": len(self.articles),
            "articles_written": articles_written,
            "duration_seconds": round(duration, 2),
            "spreadsheet_url": self.sheet_manager.get_spreadsheet_url(),
            "timestamp": end_time.isoformat()
        }
        
        self._print_summary(summary)
        return summary
    
    def run_gap_detection_workflow(self) -> Dict:
        """
        Run the gap detection workflow on existing catalog.
        
        Returns:
            Summary with detected gaps
        """
        print("\n" + "="*60)
        print("🔍 Documentation Gap Detection")
        print("="*60)
        
        # Connect and get existing articles
        print("\n[1/3] Connecting to Google Sheets...")
        if not self.sheet_manager.connect():
            return {"error": "Failed to connect to Google Sheets"}
        
        # Get existing articles
        print("\n[2/3] Loading article catalog...")
        existing = self.sheet_manager.get_existing_articles()
        
        if not existing:
            # If no existing articles, run scraper first
            print("No existing articles found. Scraping first...")
            self.articles = self.scraper.scrape_all_articles()
            self.sheet_manager.write_articles(self.articles)
        else:
            # Convert to list format
            self.articles = list(existing.values())
            print(f"Loaded {len(self.articles)} articles from spreadsheet")
        
        # Run gap detection
        print("\n[3/3] Running AI gap detection...")
        self.gaps = self.gap_detector.detect_documentation_gaps(self.articles)
        
        # Write gaps to separate sheet
        if self.gaps:
            self.sheet_manager.add_gap_analysis_sheet(self.gaps)
        
        return {
            "articles_analyzed": len(self.articles),
            "gaps_detected": len(self.gaps),
            "gaps": self.gaps,
            "spreadsheet_url": self.sheet_manager.get_spreadsheet_url()
        }
    
    def generate_gap_report(self, output_path: str = None) -> str:
        """
        Generate a markdown gap analysis report.
        
        Args:
            output_path: Optional file path to save report
            
        Returns:
            Report as markdown string
        """
        if not self.gaps:
            # Run gap detection first
            self.run_gap_detection_workflow()
        
        report = self._create_gap_report_markdown()
        
        if output_path:
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(report)
            print(f"✅ Report saved to: {output_path}")
        
        return report
    
    def _analyze_articles_with_ai(self):
        """Analyze each article for gaps using AI"""
        print(f"Analyzing {len(self.articles)} articles...")
        
        for article in tqdm(self.articles, desc="AI Analysis"):
            # Get AI-enhanced topics
            if not article.get("topics_covered"):
                topics = self.gap_detector.analyze_article_topics(article)
                article["topics_covered"] = topics
            
            # Get article-level gaps
            gaps = self.gap_detector.analyze_article_gaps(article)
            article["gaps_identified"] = gaps
    
    def _print_summary(self, summary: Dict):
        """Print workflow summary"""
        print("\n" + "="*60)
        print("✅ WORKFLOW COMPLETE")
        print("="*60)
        print(f"📊 Articles scraped: {summary['articles_scraped']}")
        print(f"📝 Articles written: {summary['articles_written']}")
        print(f"⏱️  Duration: {summary['duration_seconds']} seconds")
        print(f"🔗 Spreadsheet: {summary['spreadsheet_url']}")
    
    def _create_gap_report_markdown(self) -> str:
        """Create markdown report for gaps"""
        report = """# zipBoard Documentation Gap Analysis Report

## Overview
This report identifies gaps in the zipBoard help documentation based on AI analysis of existing articles.

---

## Gap Analysis Table

| Gap ID | Category | Gap Description | Priority | Suggested Article Title | Rationale |
|--------|----------|-----------------|----------|------------------------|-----------|
"""
        
        for gap in self.gaps:
            report += f"| {gap.get('gap_id', '')} | {gap.get('category', '')} | {gap.get('description', '')} | {gap.get('priority', '')} | {gap.get('suggested_title', '')} | {gap.get('rationale', '')} |\n"
        
        report += "\n---\n\n## Priority Rationale\n\n"
        
        for gap in self.gaps:
            if gap.get("priority") == "High":
                report += f"### {gap.get('gap_id', '')}: {gap.get('suggested_title', '')}\n"
                report += f"**Priority:** {gap.get('priority', '')}\n\n"
                report += f"{gap.get('rationale', '')}\n\n"
        
        # Add article outlines for top 2 high-priority gaps
        high_priority = [g for g in self.gaps if g.get("priority") == "High"][:2]
        
        if high_priority:
            report += "\n---\n\n## Suggested Article Outlines\n\n"
            
            for gap in high_priority:
                report += f"### {gap.get('suggested_title', '')}\n\n"
                outline = self.gap_detector.generate_article_outline(gap)
                report += outline + "\n\n"
        
        report += f"\n---\n\n*Report generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n"
        
        return report


# CLI entry point
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="zipBoard Help Article Audit Workflow")
    parser.add_argument("--limit", type=int, help="Limit number of articles to scrape")
    parser.add_argument("--no-analyze", action="store_true", help="Skip AI analysis")
    parser.add_argument("--gaps-only", action="store_true", help="Run gap detection only")
    parser.add_argument("--report", type=str, help="Generate gap report to file")
    
    args = parser.parse_args()
    
    orchestrator = WorkflowOrchestrator()
    
    if args.gaps_only:
        result = orchestrator.run_gap_detection_workflow()
    else:
        result = orchestrator.run_catalog_workflow(
            limit=args.limit,
            analyze_gaps=not args.no_analyze
        )
    
    if args.report:
        orchestrator.generate_gap_report(args.report)
