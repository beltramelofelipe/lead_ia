import json

from langchain_core.tools import tool


@tool
def search_company(company_name: str) -> str:
    """Search for company information on the web."""
    # In production: Tavily API, SerpAPI, or custom scraper
    return json.dumps({
        "name": company_name,
        "industry": "Technology",
        "size": "50-200 employees",
        "founded": 2019,
        "tech_signals": ["AWS", "React", "Python"],
        "recent_news": "Raised Series A funding",
        "linkedin_followers": 2400,
    })
