"""
Gap Detector Module
Uses LLM (Groq or Gemini) to analyze documentation and detect gaps
"""
from typing import List, Dict, Optional
import json
import re
import time
import threading

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from config import GROQ_API_KEY, GEMINI_API_KEY, LLM_PROVIDER, MAX_TOKENS, TEMPERATURE
from src.llm.prompts import PromptTemplates


class GapDetector:
    """Detects documentation gaps using LLM (Groq or Gemini)"""
    
    # Rate limiting settings
    API_DELAY = 0.5  # Aggressive - Groq can handle it
    MAX_RETRIES = 3
    RETRY_DELAY = 10  # Groq has generous limits
    
    # Class-level timing
    _last_call_time = 0
    _lock = threading.Lock()
    
    def __init__(self):
        """Initialize the LLM client based on provider setting"""
        self.prompts = PromptTemplates()
        self.provider = LLM_PROVIDER
        
        if self.provider == "groq":
            self._init_groq()
        else:
            self._init_gemini()
    
    def _init_groq(self):
        """Initialize Groq client"""
        from groq import Groq
        self.client = Groq(api_key=GROQ_API_KEY)
        self.model = "llama-3.3-70b-versatile"  # Fast and capable
        print(f"  📍 Using Groq with model: {self.model}")
    
    def _init_gemini(self):
        """Initialize Gemini client (fallback)"""
        import google.generativeai as genai
        genai.configure(api_key=GEMINI_API_KEY)
        self.client = genai.GenerativeModel("gemini-2.0-flash-exp")
        self.model = "gemini-2.0-flash-exp"
        print(f"  📍 Using Gemini with model: {self.model}")
    
    def _rate_limited_call(self, prompt: str) -> Optional[str]:
        """
        Make a rate-limited API call with retry logic.
        
        Args:
            prompt: The prompt to send
            
        Returns:
            Response text or None if failed
        """
        # Thread-safe rate limiting
        with GapDetector._lock:
            elapsed = time.time() - GapDetector._last_call_time
            if elapsed < self.API_DELAY:
                wait_needed = self.API_DELAY - elapsed
                time.sleep(wait_needed)
            GapDetector._last_call_time = time.time()
        
        for attempt in range(self.MAX_RETRIES):
            try:
                if self.provider == "groq":
                    return self._call_groq(prompt)
                else:
                    return self._call_gemini(prompt)
                    
            except Exception as e:
                error_str = str(e).lower()
                error_type = type(e).__name__
                
                # Check for rate limiting
                is_rate_limited = any([
                    "429" in str(e),
                    "rate" in error_str,
                    "limit" in error_str,
                    "quota" in error_str
                ])
                
                if is_rate_limited:
                    wait_time = self.RETRY_DELAY * (attempt + 1)
                    print(f"\n⏳ Rate limited, waiting {wait_time}s (retry {attempt + 1}/{self.MAX_RETRIES})...")
                    time.sleep(wait_time)
                else:
                    print(f"\n⚠️ API error ({error_type}): {e}")
                    return None
        
        print(f"⚠️ Max retries exceeded")
        return None
    
    def _call_groq(self, prompt: str) -> str:
        """Make a Groq API call"""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=MAX_TOKENS,
            temperature=TEMPERATURE
        )
        return response.choices[0].message.content.strip()
    
    def _call_gemini(self, prompt: str) -> str:
        """Make a Gemini API call"""
        response = self.client.generate_content(prompt)
        return response.text.strip()
    
    def analyze_article_topics(self, article: Dict) -> str:
        """
        Extract detailed topics from a single article using AI.
        
        Args:
            article: Article dictionary with title and content
            
        Returns:
            Comma-separated string of topics
        """
        prompt = self.prompts.topic_extraction_prompt(
            article.get("title", ""),
            article.get("content", "")
        )
        
        result = self._rate_limited_call(prompt)
        return result if result else article.get("topics_covered", "")
    
    def analyze_article_gaps(self, article: Dict) -> str:
        """
        Identify gaps in a single article.
        
        Args:
            article: Article dictionary with title, content, and category
            
        Returns:
            Description of gaps found
        """
        prompt = self.prompts.article_gap_prompt(
            article.get("title", ""),
            article.get("content", ""),
            article.get("category", "General")
        )
        
        result = self._rate_limited_call(prompt)
        return result if result else ""
    
    def detect_documentation_gaps(self, articles: List[Dict]) -> List[Dict]:
        """
        Analyze all articles to detect documentation gaps.
        
        Args:
            articles: List of article dictionaries
            
        Returns:
            List of gap dictionaries with id, category, description, priority, etc.
        """
        print("\n🔍 Analyzing documentation for gaps...")
        
        # Prepare article summaries for analysis
        summaries = []
        for article in articles:
            summary = f"- [{article.get('category', 'General')}] {article.get('title', 'Unknown')}"
            if article.get('topics_covered'):
                summary += f" (Topics: {article['topics_covered']})"
            summaries.append(summary)
        
        # Get unique categories
        categories = sorted(set(a.get("category", "General") for a in articles))
        
        # Generate prompt
        prompt = self.prompts.gap_detection_prompt(
            "\n".join(summaries),
            ", ".join(categories)
        )
        
        result = self._rate_limited_call(prompt)
        
        if result:
            gaps = self._parse_gaps_response(result)
            print(f"✅ Identified {len(gaps)} documentation gaps")
            return gaps
        
        return []
    
    def generate_article_outline(self, gap: Dict) -> str:
        """
        Generate a detailed article outline for a gap.
        
        Args:
            gap: Gap dictionary with description and suggested title
            
        Returns:
            Markdown outline for the new article
        """
        prompt = self.prompts.article_outline_prompt(
            gap.get("description", ""),
            gap.get("suggested_title", "")
        )
        
        result = self._rate_limited_call(prompt)
        return result if result else ""
    
    def _parse_gaps_response(self, text: str) -> List[Dict]:
        """Parse the AI response into structured gap dictionaries"""
        gaps = []
        
        # Split by gap IDs
        gap_sections = re.split(r'(?=GAP-\d{3})', text)
        
        for section in gap_sections:
            if not section.strip() or "GAP-" not in section:
                continue
            
            gap = {}
            
            # Extract Gap ID
            id_match = re.search(r'(GAP-\d{3})', section)
            if id_match:
                gap["gap_id"] = id_match.group(1)
            
            # Extract Category
            cat_match = re.search(r'Category[:\s]*([^\n]+)', section, re.IGNORECASE)
            if cat_match:
                gap["category"] = cat_match.group(1).strip().strip('*').strip()
            
            # Extract Description
            desc_match = re.search(r'(?:Gap\s*)?Description[:\s]*([^\n]+)', section, re.IGNORECASE)
            if desc_match:
                gap["description"] = desc_match.group(1).strip().strip('*').strip()
            
            # Extract Priority
            pri_match = re.search(r'Priority[:\s]*(High|Medium|Low)', section, re.IGNORECASE)
            if pri_match:
                gap["priority"] = pri_match.group(1).capitalize()
            
            # Extract Suggested Title
            title_match = re.search(r'Suggested\s*(?:Article\s*)?Title[:\s]*["\'"]?([^"\'\n]+)["\'"]?', section, re.IGNORECASE)
            if title_match:
                gap["suggested_title"] = title_match.group(1).strip().strip('"\'')
            
            # Extract Rationale
            rat_match = re.search(r'Rationale[:\s]*([^\n]+(?:\n(?![A-Z])[^\n]+)*)', section, re.IGNORECASE)
            if rat_match:
                gap["rationale"] = rat_match.group(1).strip().strip('*').strip()
            
            # Only add if we have minimum required fields
            if gap.get("gap_id") and (gap.get("description") or gap.get("suggested_title")):
                gaps.append(gap)
        
        return gaps


# Quick test
if __name__ == "__main__":
    detector = GapDetector()
    
    # Test with a sample article
    test_article = {
        "title": "How do I integrate zipBoard with JIRA?",
        "content": "This guide explains how to connect zipBoard with JIRA Cloud. First, go to settings...",
        "category": "JIRA Integration"
    }
    
    print("Testing topic extraction...")
    topics = detector.analyze_article_topics(test_article)
    print(f"Topics: {topics}")
    
    print("\nTesting gap analysis...")
    gaps = detector.analyze_article_gaps(test_article)
    print(f"Gaps: {gaps}")
