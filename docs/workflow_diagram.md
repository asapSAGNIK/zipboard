# Workflow Documentation: zipBoard Help Article Audit System

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         zipBoard Help Center                            │
│                    https://help.zipboard.co                             │
└────────────────────────────────┬────────────────────────────────────────┘
                                 │
                                 │ sitemap.xml
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                        ARTICLE SCRAPER                                  │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐                 │
│  │  Sitemap    │───▶│   HTTP      │───▶│   Parser    │                 │
│  │  Parser     │    │   Fetcher   │    │  (BS4+lxml) │                 │
│  └─────────────┘    └─────────────┘    └─────────────┘                 │
│                     (1.5s polite delay)                                 │
└────────────────────────────────┬────────────────────────────────────────┘
                                 │
                                 │ Article Data
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         LLM ANALYZER (Gemini)                           │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐                 │
│  │   Topic     │    │  Article    │    │ Doc-wide    │                 │
│  │ Extraction  │    │ Gap Check   │    │ Gap Detect  │                 │
│  └─────────────┘    └─────────────┘    └─────────────┘                 │
└────────────────────────────────┬────────────────────────────────────────┘
                                 │
                                 │ Enriched Data + Gaps
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                        GOOGLE SHEETS                                    │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │ Sheet 1: Articles Catalog                                       │   │
│  │ ┌─────┬──────────┬──────────┬─────┬───────┬────────┬──────────┐ │   │
│  │ │ ID  │ Title    │ Category │ URL │ Date  │ Topics │ Gaps     │ │   │
│  │ ├─────┼──────────┼──────────┼─────┼───────┼────────┼──────────┤ │   │
│  │ │KB001│ How to...│ JIRA     │ ... │ ...   │ ...    │ ...      │ │   │
│  │ └─────┴──────────┴──────────┴─────┴───────┴────────┴──────────┘ │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │ Sheet 2: Gap Analysis                                           │   │
│  │ ┌────────┬──────────┬─────────┬──────────┬────────┬───────────┐ │   │
│  │ │ Gap ID │ Category │ Descrip │ Priority │ Title  │ Rationale │ │   │
│  │ └────────┴──────────┴─────────┴──────────┴────────┴───────────┘ │   │
│  └─────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Workflow Sequence Diagram

```
User              CLI               Scraper            Gemini            Sheets
 │                 │                   │                  │                 │
 │  python main.py │                   │                  │                 │
 │────────────────▶│                   │                  │                 │
 │                 │  fetch_sitemap()  │                  │                 │
 │                 │──────────────────▶│                  │                 │
 │                 │   200 article URLs│                  │                 │
 │                 │◀──────────────────│                  │                 │
 │                 │                   │                  │                 │
 │                 │  For each article:│                  │                 │
 │                 │──────────────────▶│                  │                 │
 │                 │      HTML content │                  │                 │
 │                 │◀──────────────────│                  │                 │
 │                 │                   │                  │                 │
 │                 │  analyze_topics()                    │                 │
 │                 │─────────────────────────────────────▶│                 │
 │                 │                    topics extracted  │                 │
 │                 │◀─────────────────────────────────────│                 │
 │                 │                   │                  │                 │
 │                 │  detect_gaps()    │                  │                 │
 │                 │─────────────────────────────────────▶│                 │
 │                 │                         gaps found   │                 │
 │                 │◀─────────────────────────────────────│                 │
 │                 │                   │                  │                 │
 │                 │  write_articles() │                  │                 │
 │                 │───────────────────────────────────────────────────────▶│
 │                 │                   │                  │         success │
 │                 │◀───────────────────────────────────────────────────────│
 │                 │                   │                  │                 │
 │  ✅ Complete    │                   │                  │                 │
 │◀────────────────│                   │                  │                 │
```

---

## Trigger Mechanisms

### 1. Manual Trigger (Current Implementation)
```bash
python main.py catalog
python main.py analyze-gaps
python main.py full
```

### 2. Scheduled Trigger (Future Enhancement)
Using Windows Task Scheduler or cron:
```bash
# Run daily at 9 AM
schtasks /create /tn "zipBoard Audit" /tr "python d:\zipboard\main.py catalog" /sc daily /st 09:00
```

### 3. Webhook Trigger (Future Enhancement)
Could be extended to trigger on:
- RSS feed updates from help center
- GitHub workflow dispatch
- API endpoint via Flask/FastAPI

---

## LLM Prompt Templates

### 1. Topic Extraction Prompt
```
Analyze this help article and extract the key topics covered.

ARTICLE TITLE: {title}

ARTICLE CONTENT (first 2000 chars):
{content}

Return a comma-separated list of specific topics covered.
Focus on: Features, Workflows, Integrations, User roles, Technical concepts
```

### 2. Article Gap Detection Prompt
```
Analyze this help article and identify missing content.

ARTICLE TITLE: {title}
CATEGORY: {category}
CONTENT: {content}

Identify what's MISSING:
- Error scenarios not covered?
- Prerequisites not mentioned?
- Related features not linked?
- Edge cases not addressed?
```

### 3. Documentation-Wide Gap Detection Prompt
```
You are a documentation analyst for zipBoard.

EXISTING CATEGORIES: {categories}
ARTICLE SUMMARIES: {summaries}

Identify 5-7 documentation gaps considering:
1. Missing Integration Guides
2. User Role Gaps
3. Workflow Gaps
4. Error Handling
5. Advanced Features
6. API Documentation
7. Onboarding Gaps

For each gap provide:
- Gap ID, Category, Description, Priority, Suggested Title, Rationale
```

### 4. Article Outline Generation Prompt
```
Create a detailed article outline to address this gap:

GAP: {description}
SUGGESTED TITLE: {title}

Include:
1. Introduction
2. Prerequisites
3. Main sections with subsections
4. Step-by-step instructions
5. Common issues/FAQ
6. Related articles
```

---

## Error Handling

| Scenario | Handler |
|----------|---------|
| HTTP timeout | Retry up to 3 times with exponential backoff |
| Sitemap parse error | Log error. continue with cached URLs |
| LLM API error | Skip AI analysis, use rule-based extraction |
| Sheets API error | Retry with fresh auth token |
| Rate limiting | Automatic 1.5s delay between requests |

---

## Data Flow

1. **Input**: zipBoard Help Center sitemap.xml
2. **Processing**: 
   - Parse URLs and last-modified dates
   - Fetch HTML content per article
   - Extract: title, category, content, word count, screenshots
   - AI-enhance: topics, gaps
3. **Output**:
   - Google Sheets: Articles Catalog + Gap Analysis sheets
   - Markdown: Gap Analysis Report with article outlines
