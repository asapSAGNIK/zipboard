## **Test Case: zipBoard Help Article Audit & Gap Detection Workflow (100%)**

### **Background**

zipBoard is a Design Review & task management tool that helps teams collaborate on digital content. The help documentation covers topics including: Getting Started, Product Features, General Tutorials and Guides, Projects & Phases, Image/Video/Audio Tools, PDF Tools, URL & ZIP Tools, Sharing Files with External Collaborators, Client Feedback, Tags & Task Manager, Account & Management, Microsoft Integration, JIRA Integration, WRIKE Integration, Slack Integration, LambdaTest Integration, Troubleshooting and Errors, and the zBreviewboard Extension.

### **Scenario**

You are tasked with:

1. **Cataloging all existing help articles** from [https://help.zipboard.co](https://help.zipboard.co/) into a structured spreadsheet.  
2. **Creating an automation workflow** that:  
   * Automatically **updates the spreadsheet** when new articles are published or existing ones are modified.  
   * Uses an **AI agent (LLM)** to **detect documentation gaps** by analyzing:  
     * Topics covered vs. topics missing (e.g., "Zapier x zipBoard Integration" exists, but is there a guide on API authentication best practices?)  
     * Common user questions that aren't addressed (infer from existing article titles)  
     * Competitor documentation benchmarks (optional: compare to similar tools)

### **Part 1: Help Article Cataloging** 

**Task:**  
Manually (or via scraping) extract help articles from [https://help.zipboard.co](https://help.zipboard.co/) and organize them into a spreadsheet.

**Example:**

| Column | Description | Example |
| :---- | :---- | :---- |
| **Article ID** | Unique identifier | KB-001 |
| **Article Title** | Title of the help article | "How do I Integrate zipBoard with JIRA?" |
| **Category** | Parent category | "JIRA Integration" |
| **URL** | Full article URL | https://help.zipboard.co/article/63-how-do-i-integrate-zipboard-with-jira |
| **Last Updated** | Date last modified (if available) | 2023-12-28 |
| **Topics Covered** | Key topics/keywords extracted | "JIRA Cloud, JIRA Server, API Token, Webhooks, Mapping" |
| **Content Type** | Article format | "How-to Guide" / "FAQ" / "Troubleshooting" |
| **Word Count** | Approximate length | 450 |
| **Has Screenshots** | Yes/No | Yes |
| **Gaps Identified** | Missing info or improvements needed | "Missing: Error handling for failed syncs" |

### 

### 

### 

### 

### 

### 

### 

### 

### **Part 2: Create a Workflow**

Create a workflow (using n8n, Make, Zapier, or Python) that:

* **Automatically updates** the spreadsheet when articles change  
* **Uses AI (LLM)** to detect gaps in the documentation

Here's a sample workflow to get you started:  
`┌──────────────────┐`

`│     TRIGGER      │`

`│ (Schedule/RSS/   │`

`│    Webhook)      │`

`└────────┬─────────┘`

        `│`

        `▼`

`┌──────────────────┐`

`│  FETCH ARTICLES  │`

`│ (Scrape or API)  │`

`└────────┬─────────┘`

        `│`

        `▼`

`┌──────────────────┐`

`│   LLM ANALYSIS   │`

`│ (Extract topics, │`

`│  detect gaps)    │`

`└────────┬─────────┘`

        `│`

        `▼`

`┌──────────────────┐`

`│    UPDATE        │`

`│  SPREADSHEET     │`

`└──────────────────┘`

### **Part 3: Gap Detection & Analysis** 

**Task:**  
Using your spreadsheet and workflow, identify **5 documentation gaps** in zipBoard's current help center.

**Example:**

| Gap ID | Category | Gap Description | Priority | Suggested Article Title | Rationale |
| ----- | ----- | ----- | ----- | ----- | ----- |
| GAP-001 | Integrations | APIs are available on-demand for enterprise plans, but no public API documentation exists | High | "Getting Started with zipBoard API" | Users need API docs to build custom integrations |
| GAP-002 | JIRA Integration | To integrate JIRA with zipBoard you need to be a Project Owner and JIRA Administrator, but there's no guide for non-admins | Medium | "JIRA Integration for Team Members (Non-Admin)" | Many users aren't admins but need to use the integration |

**Deliverables:**

1. **Gap analysis table** with at least 5 gaps identified  
2. **Prioritization rationale** (why each gap matters for users)  
3. **Suggested article outlines** for top 2 priority gaps

### 

### 

### 

### 

### 

### 

### 

### **Evaluation Criteria**

| Criteria | Weight | What We're Looking For |
| :---- | :---- | :---- |
| **Spreadsheet Quality** | 25% | Complete, accurate, well-organized with all required columns |
| **Workflow Design** | 30% | Practical, scalable, includes error handling and edge cases |
| **LLM Integration** | 20% | Effective prompts, structured outputs, handles ambiguity |
| **Gap Analysis** | 15% | Insightful, prioritized, actionable recommendations |
| **Documentation** | 10% | Clear explanations, well-commented code, professional presentation |

### 

### **Submission Checklist**

1. **Spreadsheet** (Google Sheets link or Excel file) with 20+ articles cataloged  
2. **Workflow documentation** (PDF or Markdown) including:  
   * Workflow diagram  
   * LLM prompt templates  
3. **Gap analysis report** (1-2 pages) with:  
   * Gap identification table  
   * Priority rationale  
   * Suggested article outlines for top 2 gaps

