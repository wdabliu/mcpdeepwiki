# Ejemplo de Uso: MCP DeepWiki con Extracción de Código

## Uso desde Python

```python
from deepwiki_mcp.client import DeepWikiClient
import asyncio

# Crear cliente
client = DeepWikiClient(headless=True)

# Hacer consulta
result = asyncio.run(client.query_repo(
    'grblHAL/core', 
    'What are the kinematics transformations in corexy?'
))

# La respuesta ahora incluye tanto texto como código
print(result)
```

## Resultado Esperado

La respuesta incluirá:

### 1. Texto Explicativo
Explicación en lenguaje natural de las transformaciones cinemáticas

### 2. Bloques de Código
Fragmentos de código fuente relevantes con:
- Nombre del archivo fuente
- Rango de líneas
- Código formateado con sintaxis highlighting

## Ejemplo de Respuesta

```markdown
## Respuesta

Las transformaciones cinemáticas en CoreXY convierten entre coordenadas cartesianas (X, Y) 
y coordenadas de motor (A, B)...

## Código Referenciado

### Archivo: grblHAL/core: kinematics/corexy.c
**Líneas 68-79**

```c
static inline float *transform_from_cartesian (float *target, float *position)
{
    uint_fast8_t idx;
    target[X_AXIS] = position[X_AXIS] + position[Y_AXIS];
    target[Y_AXIS] = position[X_AXIS] - position[Y_AXIS];
    // ...
}
```

```

## Ventajas

- ✅ Sin cambios en la API existente
- ✅ Extracción automática de código relevante  
- ✅ Metadata completa (archivo, líneas)
- ✅ Formato markdown legible
