import asyncio
import logging
import sys
from deepwiki_mcp.client import DeepWikiClient

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stderr)]
)
logger = logging.getLogger("DeepWikiVerify")

async def verify():
    # Use headless=False to see what's happening if needed, but True for automated check
    client = DeepWikiClient(headless=True) 
    
    # Using the repo and question that caused the issue for the user
    repo = "grblHAL/RP2040"
    question = "Muestra el contenido de CMakeLists.txt (o el archivo de build principal) en grblHAL/RP2040. Necesito ver cómo se agregan fuentes. También muestra el inicio de driver.c para ver los includes y dónde está."
    
    logger.info(f"Asking about {repo}...")
    try:
        result = await client.query_repo(repo, question)
        logger.info("Response received.")
        print("-" * 20)
        print(f"Response Length: {len(result)}")
        # Print first 2000 chars to see if we caught the "Scanning" phase
        print(result[:2000] + "..." if len(result) > 2000 else result)
        print("-" * 20)
        
        # Check if we primarily have "Scanning" lines
        lines = result.split('\n')
        scanning_lines = [l for l in lines if "Scanning" in l]
        if len(scanning_lines) > 0 and len(result) < 1000:
             logger.warning(f"POTENTIAL FAILURE: Found {len(scanning_lines)} 'Scanning' lines and short response.")

    except Exception as e:
        logger.error(f"Error during verification: {e}")

if __name__ == "__main__":
    asyncio.run(verify())
