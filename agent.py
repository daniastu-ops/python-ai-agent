"""
agent.py — El bucle del agente (loop ReAct)
"""

import os
import anthropic
from dotenv import load_dotenv
from tools import ejecutar_herramienta

load_dotenv()

# ── Definición de herramientas para Claude ──────────────────────
# Esto es lo que el modelo "ve": nombre, descripción y parámetros.
# La implementación real está en tools.py.

TOOLS = [
    {
        "name": "buscar_web",
        "description": "Busca información actualizada en internet. Úsala cuando necesites datos recientes, noticias, precios, o cualquier cosa que pueda haber cambiado.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "La búsqueda a realizar. Sé específico para obtener mejores resultados."
                }
            },
            "required": ["query"]
        }
    },
    {
        "name": "ejecutar_python",
        "description": "Ejecuta código Python y devuelve el output. Úsala para cálculos, procesar datos, generar estadísticas o cualquier tarea que requiera lógica computacional.",
        "input_schema": {
            "type": "object",
            "properties": {
                "codigo": {
                    "type": "string",
                    "description": "Código Python válido a ejecutar. Usa print() para mostrar resultados."
                }
            },
            "required": ["codigo"]
        }
    },
    {
        "name": "guardar_nota",
        "description": "Guarda texto en un archivo local. Úsala para persistir resultados, resúmenes o cualquier información que el usuario quiera conservar.",
        "input_schema": {
            "type": "object",
            "properties": {
                "nombre_archivo": {
                    "type": "string",
                    "description": "Nombre del archivo incluyendo extensión. Ejemplo: resumen.md"
                },
                "contenido": {
                    "type": "string",
                    "description": "Contenido completo a guardar en el archivo."
                }
            },
            "required": ["nombre_archivo", "contenido"]
        }
    },
    {
        "name": "leer_pdf",
        "description": "Lee y extrae el texto de un archivo PDF local. Úsala cuando el usuario quiera analizar, resumir o extraer información de un PDF. La ruta debe ser relativa a la carpeta del proyecto o absoluta.",
        "input_schema": {
            "type": "object",
            "properties": {
                "ruta_archivo": {
                    "type": "string",
                    "description": "Ruta al archivo PDF. Ejemplo: 'documentos/informe.pdf' o '/Users/daniel/Downloads/contrato.pdf'"
                },
                "max_paginas": {
                    "type": "integer",
                    "description": "Número máximo de páginas a leer. Por defecto 20. Auméntalo si el documento es largo."
                }
            },
            "required": ["ruta_archivo"]
        }
    },
]

# ── Sistema prompt ──────────────────────────────────────────────
SYSTEM_PROMPT = """Eres un agente de propósito general inteligente y proactivo.
Tienes acceso a tres herramientas: buscar en internet, ejecutar código Python, y guardar notas.

Principios que sigues:
- Piensa antes de actuar: decide qué herramientas necesitas y en qué orden.
- Si una tarea requiere varios pasos, los encadenas tú solo sin pedir permiso.
- Cuando terminas, das una respuesta clara y concisa con los resultados.
- Si algo falla, lo intentas de otra forma antes de rendirte.
"""

# ── El bucle del agente ─────────────────────────────────────────
def run_agent(pregunta: str, verbose: bool = True) -> str:
    """
    Ejecuta el agente para responder una pregunta.
    Devuelve la respuesta final en texto.
    """
    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
    mensajes = [{"role": "user", "content": pregunta}]
    vuelta = 0

    while True:
        vuelta += 1
        if verbose:
            print(f"\n🔄 Vuelta {vuelta}...")

        # ── Llamar al modelo ────────────────────────────────────
        respuesta = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=4096,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=mensajes
        )

        if verbose:
            print(f"   stop_reason: {respuesta.stop_reason}")

        # ── ¿Respuesta final? ───────────────────────────────────
        if respuesta.stop_reason == "end_turn":
            texto_final = next(
                (b.text for b in respuesta.content if hasattr(b, "text")), ""
            )
            if verbose:
                print(f"\n✅ Respuesta final obtenida.\n")
            return texto_final

        # ── ¿Quiere usar herramientas? ──────────────────────────
        if respuesta.stop_reason == "tool_use":

            # Añadir la respuesta del modelo al historial
            mensajes.append({"role": "assistant", "content": respuesta.content})

            # Procesar cada tool_use en la respuesta
            tool_results = []
            for bloque in respuesta.content:
                if bloque.type == "tool_use":
                    nombre = bloque.name
                    parametros = bloque.input

                    if verbose:
                        print(f"   🔧 Usando herramienta: {nombre}")
                        print(f"      Parámetros: {parametros}")

                    # Ejecutar la herramienta real
                    resultado = ejecutar_herramienta(nombre, parametros)

                    if verbose:
                        preview = resultado[:200] + "..." if len(resultado) > 200 else resultado
                        print(f"      Resultado: {preview}")

                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": bloque.id,
                        "content": resultado
                    })

            # Devolver los resultados al modelo
            mensajes.append({"role": "user", "content": tool_results})

        else:
            # stop_reason inesperado
            print(f"⚠️  stop_reason inesperado: {respuesta.stop_reason}")
            break

    return ""
