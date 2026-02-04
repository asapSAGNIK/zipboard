"""
LLM Prompt Templates for Gap Detection
Centralized prompts for consistent AI analysis
"""


class PromptTemplates:
    """Centralized prompt templates for Gemini AI"""
    
    @staticmethod
    def topic_extraction_prompt(article_title: str, article_content: str) -> str:
        """Prompt to extract detailed topics from an article"""
        return f"""Analyze this help article and extract the key topics covered.

ARTICLE TITLE: {article_title}

ARTICLE CONTENT (first 2000 chars):
{article_content[:2000]}

Return a comma-separated list of specific topics covered in this article.
Focus on:
- Features explained
- Workflows described
- Integration details
- User roles mentioned
- Technical concepts

Return ONLY the comma-separated topics, nothing else.
Example: "JIRA Cloud setup, API token configuration, task sync, webhook setup, status mapping"
"""

    @staticmethod
    def gap_detection_prompt(article_summaries: str, categories: str) -> str:
        """Prompt to detect documentation gaps across all articles"""
        return f"""You are a documentation analyst for zipBoard, a Design Review & Task Management tool.

EXISTING DOCUMENTATION CATEGORIES:
{categories}

ARTICLE SUMMARIES:
{article_summaries}

Based on the existing documentation, identify 5-7 documentation gaps. Consider:

1. **Missing Integration Guides**: Are there integrations mentioned but not fully documented?
2. **User Role Gaps**: Are there guides for all user types (Admin, Manager, Collaborator, Client)?
3. **Workflow Gaps**: Are common workflows fully documented end-to-end?
4. **Error Handling**: Are troubleshooting guides comprehensive?
5. **Advanced Features**: Are power-user features documented?
6. **API Documentation**: Is the API fully documented with examples?
7. **Onboarding Gaps**: Are there clear getting started guides for each user type?

For each gap, provide:
- Gap ID (GAP-001, GAP-002, etc.)
- Category
- Gap Description
- Priority (High/Medium/Low)
- Suggested Article Title
- Rationale (why this matters for users)

Format your response as a structured list with clear labels for each field.
"""

    @staticmethod
    def article_gap_prompt(article_title: str, article_content: str, category: str) -> str:
        """Prompt to identify gaps in a specific article"""
        return f"""Analyze this help article and identify missing information.

TITLE: {article_title}
CATEGORY: {category}

CONTENT (excerpt):
{article_content[:2000]}

List 2-4 specific gaps as SHORT bullet points. Each gap should be max 8 words.
If article is complete, return only: "Complete"

Format example:
• Missing error handling steps
• No prerequisites listed
• Lacks troubleshooting section

Return ONLY the bullet points, nothing else."""

    @staticmethod
    def article_outline_prompt(gap_description: str, suggested_title: str) -> str:
        """Prompt to generate an article outline for a gap"""
        return f"""Create a detailed article outline for a new help documentation article.

GAP TO ADDRESS: {gap_description}
SUGGESTED TITLE: {suggested_title}

Create an outline that includes:
1. Introduction (what users will learn)
2. Prerequisites (what they need before starting)
3. Main sections with subsections
4. Step-by-step instructions structure
5. Common issues/FAQ section
6. Related articles to link

Format as a markdown outline with proper heading levels.
Make it practical and user-focused.
"""

    @staticmethod
    def categorize_articles_prompt(articles_list: str) -> str:
        """Prompt to help categorize and organize articles"""
        return f"""Review these article titles and suggest better categorization.

CURRENT ARTICLES:
{articles_list}

For each category, list which articles belong and suggest any that might need recategorization.
Also identify any articles that seem redundant or could be merged.
"""
