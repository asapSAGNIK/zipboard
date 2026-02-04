# zipBoard Help Article Audit & Gap Detection System

An automated Python system that catalogues zipBoard help articles, detects documentation gaps using Gemini AI, and maintains a live Google Sheets catalog.

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Workflow

**Option A: Quick Test (5 articles)**
```bash
python main.py catalog --limit 5
```

**Option B: Full Catalog (~200 articles, ~6 mins)**
```bash
python main.py catalog
```

**Option C: Complete Workflow with Gap Report**
```bash
python main.py full --report docs/gap_analysis_report.md
```

## 📂 Project Structure

```
d:\zipboard\
├── src/
│   ├── scraper/          # Web scraping modules
│   │   ├── article_scraper.py   # Fetches from sitemap
│   │   └── article_parser.py    # Extracts metadata
│   ├── llm/              # AI analysis modules
│   │   ├── gap_detector.py      # Gemini gap detection
│   │   └── prompts.py           # Prompt templates
│   ├── spreadsheet/      # Google Sheets integration
│   │   └── sheet_manager.py     # Read/write sheets
│   └── workflow/         # Orchestration
│       └── orchestrator.py      # Main workflow
├── docs/                 # Documentation & reports
├── config.py             # API keys & settings
├── main.py               # CLI entry point
└── requirements.txt      # Python dependencies
```

## 🔧 CLI Commands

| Command | Description |
|---------|-------------|
| `python main.py catalog` | Scrape all articles and write to Google Sheets |
| `python main.py catalog --limit N` | Scrape only N articles (for testing) |
| `python main.py catalog --no-analyze` | Skip AI analysis |
| `python main.py analyze-gaps` | Run gap detection on existing catalog |
| `python main.py full --report FILE` | Full workflow with gap report |

## 📊 Spreadsheet Columns

| Column | Description |
|--------|-------------|
| Article ID | Unique identifier (KB-001, KB-002...) |
| Article Title | Title of the help article |
| Category | Parent category (e.g., JIRA Integration) |
| URL | Full article URL |
| Last Updated | Date last modified |
| Topics Covered | Key topics extracted |
| Content Type | How-to / FAQ / Troubleshooting |
| Word Count | Article length |
| Has Screenshots | Yes/No |
| Gaps Identified | AI-detected missing info |

## 🔑 Configuration

API keys are stored in `config.py`:
- **Gemini API Key**: Already configured
- **Google Sheets**: Uses service account from `zipboard-dfddcc2aef17.json`

## 📈 Workflow Diagram

```
┌──────────────────┐
│     TRIGGER      │
│ (CLI Command)    │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  FETCH SITEMAP   │
│  (~200 articles) │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  SCRAPE ARTICLES │
│ (1.5s delay/req) │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  PARSE CONTENT   │
│ (Extract meta)   │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│   LLM ANALYSIS   │
│ (Gemini AI)      │
│ - Extract topics │
│ - Detect gaps    │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ GOOGLE SHEETS    │
│ (Write catalog)  │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  GAP REPORT      │
│  (Markdown)      │
└──────────────────┘
```

## 🤖 LLM Prompt Templates

See `src/llm/prompts.py` for all prompt templates:
- **Topic Extraction**: Extracts key topics from article content
- **Article Gap Analysis**: Identifies missing info in individual articles
- **Documentation Gap Detection**: Finds gaps across all articles
- **Article Outline Generation**: Creates outlines for new articles
