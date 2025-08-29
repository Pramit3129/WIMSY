import os
from dotenv import load_dotenv
import config

load_dotenv()

try:
    from tavily import TavilyClient
except ImportError:
    TavilyClient = None

def webSearch(query: str) -> list[dict]:
    """Search the web for information using Tavily API
    
    Args:
        query (str): The search query
        
    Returns:
        list[dict]: A list of search results with title, content, and url
    """
    # Try to get API key from global store first, then fall back to env var
    TavilyAPIKey = config.get_api_key("tavily") or os.getenv('TAVILY_API_KEY')
    if not TavilyAPIKey:
        print("Tavily API key not found")
        return [{"error": "Tavily API key not found"}]
    
    if TavilyClient is None:
        print("Tavily package not available")
        return [{"error": "Tavily package not available"}]
    
    print(f"--- Tool Executed: webSearch(query='{query}') ---")
    
    try:
        client = TavilyClient(TavilyAPIKey)
        # TavilyClient.search is synchronous, not async
        response = client.search(query=query, max_results=5)
        
        searchResults = []
        for result in response.get('results', []):
            searchResults.append({
                "title": result.get('title', 'No title'),
                "content": result.get('content', 'No content'),
                "url": result.get('url', 'No URL')
            })
        
        print(f"Web search completed. Found {len(searchResults)} results for query: {query}")
        return searchResults
        
    except Exception as e:
        print(f"Error in webSearch: {e}")
        return [{"error": f"Search failed: {str(e)}"}]
