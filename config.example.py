"""
Configuration settings for zipBoard Help Article Audit System

IMPORTANT: Copy this file to config.py and fill in your API keys.
Do NOT commit config.py with real API keys!
"""
import os

# =============================================================================
# API KEYS - Replace with your actual keys
# =============================================================================
GEMINI_API_KEY = "your-gemini-api-key-here"
GROQ_API_KEY = "your-groq-api-key-here"

# Which LLM provider to use: "groq" or "gemini"
LLM_PROVIDER = "groq"

# =============================================================================
# GOOGLE SHEETS CONFIG
# =============================================================================
# Path to your service account JSON key file
GOOGLE_SHEETS_CREDENTIALS = os.path.join(os.path.dirname(__file__), "your-service-account.json")

# The name of the spreadsheet (will be created if doesn't exist)
SPREADSHEET_NAME = "zipBoard Help Articles Catalog"

# =============================================================================
# SCRAPING CONFIG
# =============================================================================
ZIPBOARD_HELP_URL = "https://help.zipboard.co"
SITEMAP_URL = "https://help.zipboard.co/sitemap.xml"

# Polite delay between requests (seconds)
REQUEST_DELAY = 0.1

# Request timeout (seconds)
REQUEST_TIMEOUT = 30

# User agent for requests
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

# =============================================================================
# LLM CONFIG
# =============================================================================
# Maximum tokens for LLM responses
MAX_TOKENS = 4096

# Temperature for creative vs deterministic responses
TEMPERATURE = 0.3
