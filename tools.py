import os, json, subprocess, tempfile, fitz
from tavily import TavilyClient

tavily = TavilyClient(api_key=os.getenv("TAVILY_KEY"))

def buscar_web(query):
    r = tavily.search(query=query, max_results=5)
    return "\n\n".join(f"- {x['title']}\n  {x['url']}\n  {x['content'][:300]}" for x in r["results"])

def ejecutar_python(codigo):
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
        f.write(codigo); ruta = f.name
    try:
        r = subprocess.run(["python3", ruta], capture_output=True, text=True, timeout=15)
        return r.stdout or "(sin output)" if r.returncode == 0 else f"ERROR:\n{r.stderr}"
    except subprocess.TimeoutExpired:
        return "ERROR: timeout"
    finally:
        os.unlink(ruta)

def guardar_nota(nombre_archivo, contenido):
    os.makedirs("notas", exist_ok=True)
    ruta = os.path.join("notas", nombre_archivo)
    open(ruta, "w", encoding="utf-8").write(contenido)
    return f"Nota guardada en {ruta}"

def leer_pdf(ruta_archivo, max_paginas=20):
    if not os.path.exists(ruta_archivo):
        return f"ERROR: No se encontró el archivo en '{ruta_archivo}'"
    try:
        doc = fitz.open(ruta_archivo)
        total = len(doc)
        paginas = min(total, max_paginas)
        texto = [f"--- Página {i+1} ---\n{doc[i].get_text()}" for i in range(paginas)]
        doc.close()
        aviso = f"\n\n⚠️ Truncado: {max_paginas} de {total} páginas." if total > max_paginas else ""
        return "\n\n".join(texto) + aviso
    except Exception as e:
        return f"ERROR al leer el PDF: {str(e)}"

def ejecutar_herramienta(nombre, parametros):
    if nombre == "buscar_web": return buscar_web(**parametros)
    elif nombre == "ejecutar_python": return ejecutar_python(**parametros)
    elif nombre == "guardar_nota": return guardar_nota(**parametros)
    elif nombre == "leer_pdf": return leer_pdf(**parametros)
    else: return json.dumps({"error": f"Herramienta desconocida: {nombre}"})
