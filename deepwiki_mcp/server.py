from mcp.server.fastmcp import FastMCP
from .client import DeepWikiClient
import asyncio

mcp = FastMCP("DeepWiki")

@mcp.tool()
async def ask_deepwiki(repo_path: str, question: str, mode: str = 'fast') -> str:
    """
    Ask a question about a GitHub repository using DeepWiki.
    
    Args:
        repo_path: The GitHub repository path (e.g., "fastapi/fastapi"). This should be the owner/repo format.
        question: The question to ask about the repository.
        mode: Research mode - 'fast' (quick answers), 'deep' (thorough investigation), or 'codemap' (code-grounded explanation). Default is 'fast'.
    """
    # Initialize client (headless by default for server use)
    client = DeepWikiClient(headless=True)
    try:
        return await client.query_repo(repo_path, question, mode)
    except Exception as e:
        return f"Error querying DeepWiki: {str(e)}"

def main():
    mcp.run()

if __name__ == "__main__":
    main()
