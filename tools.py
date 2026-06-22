"""
tools.py — Herramientas reales que el agente puede ejecutar
"""

import os
import json
import subprocess
import tempfile
from tavily import TavilyClient
import fitz  # PyMuPDF

# ── Cliente Tavily ──────────────────────────────────────────────
tavily = TavilyClient(api_key=os.getenv("TAVILY_KEY"))


def buscar_web(query: str) -> str:
    """Busca información en internet y devuelve resultados resumidos."""
    resultado = tavily.search(query=query, max_results=5)
    salida = []
    for r in resultado["results"]:
        salida.append(f"- {r['title']}\n  {r['url']}\n  {r['content'][:300]}")
    return "\n\n".join(salida)


def ejecutar_python(codigo: str) -> str:
    """Ejecuta código Python en un proceso aislado y devuelve el output."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
        f.write(codigo)
        ruta = f.name
    try:
        resultado = subprocess.run(
            ["python3", ruta],
            capture_output=True,
            text=True,
            timeout=15
        )
        if resultado.returncode == 0:
            return resultado.stdout or "(sin output)"
        else:
            return f"ERROR:\n{resultado.stderr}"
    except subprocess.TimeoutExpired:
        return "ERROR: el código tardó más de 15 segundos y fue cancelado"
    finally:
        os.unlink(ruta)


def guardar_nota(nombre_archivo: str, contenido: str) -> str:
    """Guarda texto en un archivo local dentro de la carpeta notas/."""
    os.makedirs("notas", exist_ok=True)
    ruta = os.path.join("notas", nombre_archivo)
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(contenido)
    return f"Nota guardada en {ruta}"

def leer_pdf(ruta_archivo: str, max_paginas: int = 20) -> str:
    """Lee un archivo PDF y devuelve su texto extraído."""
    if not os.path.exists(ruta_archivo):
        return f"ERROR: No se encontró el archivo en '{ruta_archivo}'"
    
    try:
        doc = fitz.open(ruta_archivo)
        total_paginas = len(doc)
        paginas_a_leer = min(total_paginas, max_paginas)
        
        texto = []
        for i in range(paginas_a_leer):
            pagina = doc[i]
            texto.append(f"--- Página {i + 1} ---\n{pagina.get_text()}")
        
        doc.close()
        
        aviso = ""
        if total_paginas > max_paginas:
            aviso = f"\n\n⚠️ Documento truncado: se leyeron {max_paginas} de {total_paginas} páginas."
        
        return "\n\n".join(texto) + aviso
    
    except Exception as e:
        return f"ERROR al leer el PDF: {str(e)}"


# ── Dispatcher: mapea nombre → función ─────────────────────────
def ejecutar_herramienta(nombre: str, parametros: dict) -> str:
    """Recibe el nombre de la herramienta y sus parámetros, ejecuta y devuelve resultado."""
    if nombre == "buscar_web":
        return buscar_web(**parametros)
    elif nombre == "ejecutar_python":
        return ejecutar_python(**parametros)
    elif nombre == "guardar_nota":
        return guardar_nota(**parametros)
    elif nombre == "leer_pdf":
        return leer_pdf(**parametros)
    else:
        return json.dumps({"error": f"Herramienta desconocida: {nombre}"})
