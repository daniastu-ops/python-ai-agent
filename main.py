"""
main.py — Punto de entrada del agente
"""

from agent import run_agent

print("🤖 Agente de propósito general listo.")
print("   Escribe tu pregunta o tarea.")
print("   Escribe 'salir' para terminar.\n")

while True:
    pregunta = input("Tú: ").strip()

    if not pregunta:
        continue

    if pregunta.lower() == "salir":
        print("👋 Hasta luego.")
        break

    respuesta = run_agent(pregunta, verbose=True)
    print(f"\n🤖 Agente: {respuesta}\n")
    print("─" * 60)