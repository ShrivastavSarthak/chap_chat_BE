import json
import os
from dotenv import load_dotenv
from langchain_core.tools import tool
from tavily import AsyncTavilyClient

load_dotenv()

tavily_api_key = os.getenv("TAVILY_API_KEY")
if not tavily_api_key:
    raise ValueError("TAVILY_API_KEY not found in environment")

tavily_client = AsyncTavilyClient(api_key=tavily_api_key)


@tool
async def web_search(query: str) -> str:
    """Search the web for current events, real-time facts, or up-to-date information."""
    response = await tavily_client.search(
        query=query,
        max_results=5,
        topic="general",
        search_depth="basic",
        include_answer=True,
        include_raw_content=False,
    )
    return json.dumps(response)