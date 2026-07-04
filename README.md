[![MseeP.ai Security Assessment Badge](https://mseep.net/pr/wdabliu-mcpdeepwiki-badge.png)](https://mseep.ai/app/wdabliu-mcpdeepwiki)

# 🔍 DeepWiki MCP Server

Servidor MCP (Model Context Protocol) que permite consultar repositorios de GitHub usando [DeepWiki](https://deepwiki.com). Extrae respuestas estructuradas con texto explicativo y bloques de código fuente referenciados.

## ✨ Características

- **3 modos de investigación:**
  - 🚀 **Fast** — Respuestas rápidas y concisas
  - 🔬 **Deep Research** — Investigación profunda con múltiples fuentes
  - 🗺️ **Codemap** — Explicaciones ancladas directamente al código fuente
- **Extracción inteligente de código** con detección de archivos, rangos de líneas y lenguaje
- **Deduplicación automática** de bloques de código
- **Formato Markdown** para respuestas legibles
- **Compatible con cualquier cliente MCP** (Claude Desktop, Gemini CLI, etc.)

## 📦 Instalación

### Requisitos previos
- Python >= 3.10
- Playwright (se instala automáticamente)

### Instalación

```bash
# Clonar el repositorio
git clone https://github.com/wdabliu/mcpdeepwiki.git
cd mcpdeepwiki

# Instalar el paquete
pip install -e .

# Instalar navegadores para Playwright
playwright install chromium
```

## 🚀 Uso

### Como servidor MCP

Ejecuta el servidor directamente:

```bash
deepwiki-mcp
```

### Configuración en Gemini CLI / Claude Desktop

Agrega en tu configuración MCP:

```json
{
  "mcpServers": {
    "deepwiki": {
      "command": "deepwiki-mcp"
    }
  }
}
```

### Uso desde Python

```python
from deepwiki_mcp.client import DeepWikiClient
import asyncio

client = DeepWikiClient(headless=True)

result = asyncio.run(client.query_repo(
    'grblHAL/core',
    'What are the kinematics transformations in corexy?',
    mode='fast'  # 'fast', 'deep', o 'codemap'
))

print(result)
```

## 🛠️ Herramienta MCP: `ask_deepwiki`

| Parámetro   | Tipo   | Descripción                                      |
|-------------|--------|--------------------------------------------------|
| `repo_path` | string | Ruta del repositorio (ej: `"fastapi/fastapi"`)    |
| `question`  | string | Pregunta sobre el repositorio                    |
| `mode`      | string | Modo: `"fast"`, `"deep"`, o `"codemap"` (default: `"fast"`) |

## 📁 Estructura del Proyecto

```
mcpdeepwiki/
├── deepwiki_mcp/
│   ├── __init__.py
│   ├── server.py          # Servidor MCP con FastMCP
│   └── client.py          # Cliente Playwright para DeepWiki
├── check_deepwiki.py      # Script de verificación de conexión
├── verify_manual.py       # Verificación manual del protocolo MCP
├── test_fix.py            # Tests de extracción de código
├── USAGE_EXAMPLE.md       # Ejemplos de uso detallados
├── pyproject.toml         # Configuración del paquete
└── README.md
```

## 📄 Licencia

MIT
