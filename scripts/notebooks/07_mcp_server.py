from typing import Any, Dict

from mcp.server import MCPServer
from tavily import TavilyClient
from dotenv import load_dotenv
from requests import get

load_dotenv()

mcp = MCPServer("mcp_server_trial")
tavily_client = TavilyClient()


# Tool in the MCP Server
@mcp.tool()
def search_web(query: str) -> Dict[str, Any]:
    """Search the web for the information"""
    result = tavily_client.search(query)
    
    return result


# Resource (DB, File, Links etc) in the MCP 
@mcp.resource(uri="https://en.wikipedia.org/wiki/Adolf_Hitler")
def wiki_page():
    """
    Resource for accessing the detail about Adolf Hitler through Wikipedia
    """
    try:
        result = get("https://en.wikipedia.org/wiki/Adolf_Hitler")
        return result.text
    except Exception as e:
        return f"Error: {str(e)}"
    
    
# Giving a pre-written prompt template
@mcp.prompt(name="AboutPeople", title="Gives Information for Famous People", description="This prompt will guide the AI to get the proper information from where and how to present it to the user")
def prompt() -> str:
    return """
You are an teacher who try to explain the student about the Adolf Hitler

You can use the tools/resource to get the information and to answer the query:
    - search_web: To search any kind of information on the internet
    - wiki_page: Wikipedia Page of Adolf Hitler
    
Make sure do not create any kind of information about Adolf Hitler on your own. Always search or check the wikipedia page.
"""


if __name__ == "__main__":
    mcp.run(transport="stdio")