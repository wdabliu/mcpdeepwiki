import asyncio
import sys
import logging
from deepwiki_mcp.client import DeepWikiClient

# Configure logging to see what's happening
logging.basicConfig(level=logging.INFO)

async def check_connection():
    print("Iniciando prueba de conexion a DeepWiki...")
    
    # Initialize client (headless=True is safer for scripts, change to False if needed to see)
    client = DeepWikiClient(headless=True)
    repo = "sickn33/antigravity-awesome-skills"
    question = "para que es la skill clean code"
    
    print(f"Navegando a repos: {repo}")
    
    try:
        # We reuse the existing logic. It will try to navigate and find the textarea.
        response = await client.query_repo(repo, question)
        
        print("\nResultados:")
        if "Error" in response:
            print(f"Hubo un problema: {response}")
            if "not found" in response:
               print("Sugerencia: El selector del textarea podria ser incorrecto o la pagina cambio.")
        else:
            print(f"Exito! Se recibio respuesta de {len(response)} caracteres.")
            # Print a snippet
            print(f"Snippet: {response[:100]}...")
            
    except Exception as e:
        print(f"❌ Error crítico ejecutando el cliente: {e}")

if __name__ == "__main__":
    asyncio.run(check_connection())
