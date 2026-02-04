"""
Article Parser Module
Extracts structured data from article HTML
"""
import re
from typing import Dict, Optional, List
from bs4 import BeautifulSoup
from datetime import datetime


class ArticleParser:
    """Parses HTML articles into structured data"""
    
    # Content type patterns
    CONTENT_TYPE_PATTERNS = {
        "How-to Guide": [r"how to", r"how do i", r"getting started", r"step.by.step"],
        "FAQ": [r"what is", r"why", r"can i", r"does", r"will"],
        "Troubleshooting": [r"error", r"issue", r"problem", r"stuck", r"unable", r"can't", r"cannot", r"fix"],
        "Reference": [r"api", r"integration", r"settings", r"configuration"],
    }
    
    def parse_article(self, html_content: str, url: str, lastmod: str = None) -> Optional[Dict]:
        """
        Parse an article HTML page into structured data.
        
        Args:
            html_content: Raw HTML of the article page
            url: The article URL
            lastmod: Last modified date from sitemap (optional)
            
        Returns:
            Dictionary with article data
        """
        soup = BeautifulSoup(html_content, "lxml")
        
        # Extract title
        title = self._extract_title(soup)
        if not title:
            return None
        
        # Extract category from breadcrumbs or URL
        category = self._extract_category(soup, url)
        
        # Extract main content
        content = self._extract_content(soup)
        
        # Calculate word count
        word_count = len(content.split()) if content else 0
        
        # Check for screenshots/images
        has_screenshots = self._has_screenshots(soup)
        
        # Determine content type
        content_type = self._determine_content_type(title, content)
        
        # Extract topics/keywords
        topics = self._extract_topics(title, content)
        
        # Parse last modified date
        last_updated = self._parse_date(lastmod)
        
        return {
            "title": title,
            "url": url,
            "category": category,
            "last_updated": last_updated,
            "topics_covered": ", ".join(topics) if topics else "",
            "content_type": content_type,
            "word_count": word_count,
            "has_screenshots": "Yes" if has_screenshots else "No",
            "content": content,  # Store for LLM analysis
            "gaps_identified": ""  # Will be filled by LLM
        }
    
    def _extract_title(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract article title"""
        # Try h1 first
        h1 = soup.find("h1")
        if h1:
            return h1.get_text(strip=True)
        
        # Try meta title
        title_tag = soup.find("title")
        if title_tag:
            title = title_tag.get_text(strip=True)
            # Remove site name suffix if present
            if " - " in title:
                title = title.split(" - ")[0].strip()
            return title
        
        return None
    
    def _extract_category(self, soup: BeautifulSoup, url: str) -> str:
        """Extract category from breadcrumbs or URL"""
        # Try breadcrumbs
        breadcrumb = soup.find("nav", class_="breadcrumb")
        if breadcrumb:
            links = breadcrumb.find_all("a")
            if len(links) >= 2:
                return links[-1].get_text(strip=True)
        
        # Try to get from article collection/category link
        category_link = soup.find("a", class_="paper__collection")
        if category_link:
            return category_link.get_text(strip=True)
        
        # Fallback: extract from URL path
        # URL format: /article/63-how-do-i-integrate-zipboard-with-jira
        # Try to infer from title keywords
        url_lower = url.lower()
        
        if "jira" in url_lower:
            return "JIRA Integration"
        elif "slack" in url_lower:
            return "Slack Integration"
        elif "wrike" in url_lower:
            return "WRIKE Integration"
        elif "lambdatest" in url_lower:
            return "LambdaTest Integration"
        elif "procore" in url_lower:
            return "Procore Integration"
        elif "microsoft" in url_lower or "outlook" in url_lower or "teams" in url_lower:
            return "Microsoft Integration"
        elif "api" in url_lower:
            return "APIs"
        elif "pdf" in url_lower:
            return "PDF Tools"
        elif "video" in url_lower:
            return "Video Tools"
        elif "image" in url_lower or "screenshot" in url_lower:
            return "Image Tools"
        elif "task" in url_lower:
            return "Task Manager"
        elif "project" in url_lower or "phase" in url_lower:
            return "Projects & Phases"
        elif "share" in url_lower or "collaborator" in url_lower or "client" in url_lower:
            return "Sharing & Collaboration"
        elif "error" in url_lower or "trouble" in url_lower or "issue" in url_lower:
            return "Troubleshooting"
        elif "getting-started" in url_lower or "signup" in url_lower or "login" in url_lower:
            return "Getting Started"
        elif "extension" in url_lower or "zbreviewboard" in url_lower:
            return "Browser Extension"
        elif "enterprise" in url_lower or "plan" in url_lower or "pricing" in url_lower:
            return "Account & Management"
        
        return "General"
    
    def _extract_content(self, soup: BeautifulSoup) -> str:
        """Extract main article content as plain text"""
        # Look for article body
        article_body = soup.find("article") or soup.find("div", class_="paper__body")
        
        if article_body:
            # Remove script and style elements
            for element in article_body(["script", "style", "nav", "header", "footer"]):
                element.decompose()
            
            return article_body.get_text(separator=" ", strip=True)
        
        # Fallback to main content area
        main = soup.find("main") or soup.find("div", class_="content")
        if main:
            for element in main(["script", "style", "nav", "header", "footer"]):
                element.decompose()
            return main.get_text(separator=" ", strip=True)
        
        return ""
    
    def _has_screenshots(self, soup: BeautifulSoup) -> bool:
        """Check if article contains images/screenshots"""
        article_body = soup.find("article") or soup.find("div", class_="paper__body") or soup.find("main")
        
        if article_body:
            images = article_body.find_all("img")
            # Filter out tiny icons (usually less than 50px)
            for img in images:
                width = img.get("width", "100")
                height = img.get("height", "100")
                try:
                    if int(width) > 50 or int(height) > 50:
                        return True
                except (ValueError, TypeError):
                    # If dimensions not specified, assume it's a real image
                    return True
        
        return False
    
    def _determine_content_type(self, title: str, content: str) -> str:
        """Determine the type of article based on title and content"""
        text = (title + " " + content[:500]).lower()  # Use first 500 chars for efficiency
        
        scores = {}
        for content_type, patterns in self.CONTENT_TYPE_PATTERNS.items():
            score = sum(1 for pattern in patterns if re.search(pattern, text))
            scores[content_type] = score
        
        # Get type with highest score
        if max(scores.values()) > 0:
            return max(scores, key=scores.get)
        
        return "General Guide"
    
    def _extract_topics(self, title: str, content: str) -> List[str]:
        """Extract key topics/keywords from article"""
        topics = []
        text = (title + " " + content).lower()
        
        # Define topic keywords to look for
        topic_keywords = {
            "JIRA": ["jira"],
            "Slack": ["slack"],
            "WRIKE": ["wrike"],
            "LambdaTest": ["lambdatest"],
            "Procore": ["procore"],
            "Microsoft Teams": ["microsoft teams", "teams app"],
            "Outlook": ["outlook"],
            "API": ["api", "endpoint", "webhook"],
            "PDF": ["pdf"],
            "Video": ["video", "mp4", "recording"],
            "Audio": ["audio", "mp3"],
            "Image": ["image", "screenshot", "png", "jpg"],
            "SCORM": ["scorm", "e-learning", "elearning"],
            "HTML/ZIP": ["html", "zip file"],
            "Task Management": ["task", "kanban", "status", "priority"],
            "Collaboration": ["collaborator", "reviewer", "feedback"],
            "Sharing": ["share link", "share", "permissions"],
            "Client": ["client", "external"],
            "Annotations": ["annotation", "comment", "markup"],
            "Integration": ["integration", "integrate", "connect"],
            "Authentication": ["login", "sso", "sign in", "password"],
            "Templates": ["template"],
            "Reports": ["report", "export", "download"],
            "Version Control": ["version", "revision"],
        }
        
        for topic, keywords in topic_keywords.items():
            if any(kw in text for kw in keywords):
                topics.append(topic)
        
        return topics[:5]  # Limit to top 5 topics
    
    def _parse_date(self, date_str: str) -> str:
        """Parse ISO date string to readable format"""
        if not date_str:
            return "Unknown"
        
        try:
            # Parse ISO format: 2023-12-28T07:31:39Z
            dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
            return dt.strftime("%Y-%m-%d")
        except (ValueError, TypeError):
            return date_str[:10] if len(date_str) >= 10 else date_str
