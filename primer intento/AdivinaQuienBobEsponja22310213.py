import json
import os

ARCHIVO = "arbol_bob.json"

# Árbol inicial (el que ya usabas)
arbol_inicial = {
    "pregunta": "¿Vive en Fondo de Bikini?",
    "si": {
        "pregunta": "¿Trabaja en el Crustáceo Cascarudo?",
        "si": {"personaje": "Bob Esponja"},
        "no": {
            "pregunta": "¿Es una ardilla?",
            "si": {"personaje": "Arenita"},
            "no": {
                "pregunta": "¿Vive bajo una roca?",
                "si": {"personaje": "Patricio"},
                "no": {
                    "pregunta": "¿Es una computadora?",
                    "si": {"personaje": "Karen"},
                    "no": {
                        "pregunta": "¿Es muy pequeño?",
                        "si": {"personaje": "Plankton"},
                        "no": {
                            "pregunta": "¿Es un villano?",
                            "si": {"personaje": "Man Ray"},
                            "no": {"personaje": "Calamardo"}
                        }
                    }
                }
            }
        }
    },
    "no": {"personaje": "No pertenece al universo de Bob Esponja"}
}

# Cargar árbol existente
def cargar_arbol():
    if os.path.exists(ARCHIVO):
        with open(ARCHIVO, "r", encoding="utf-8") as file:
            return json.load(file)
    else:
        return arbol_inicial

# Guardar árbol actualizado
def guardar_arbol(arbol):
    with open(ARCHIVO, "w", encoding="utf-8") as file:
        json.dump(arbol, file, indent=4, ensure_ascii=False)

# Preguntar sí/no de forma controlada
def preguntar(pregunta):
    respuesta = input(pregunta + " (sí/no): ").strip().lower()
    while respuesta not in ["si", "sí", "no"]:
        respuesta = input("Por favor responde con 'sí' o 'no': ").strip().lower()
    return respuesta.startswith("s")

# Lógica principal de juego
def adivinar(nodo):
    if "personaje" in nodo:
        respuesta = preguntar(f"¿Estás pensando en {nodo['personaje']}?")
        if respuesta:
            print(f"🎉 ¡Adiviné! Estás pensando en {nodo['personaje']} 🧠")
        else:
            aprender(nodo)
    else:
        if preguntar(nodo["pregunta"]):
            adivinar(nodo["si"])
        else:
            adivinar(nodo["no"])

# Cuando el sistema falla, aprende un nuevo personaje
def aprender(nodo):
    personaje_correcto = input("😅 No lo adiviné. ¿En quién estabas pensando? ").strip()
    nueva_pregunta = input(f"Escribe una pregunta que distinga a {personaje_correcto} de {nodo['personaje']}: ").strip()
    respuesta_correcta = preguntar(f"Para {personaje_correcto}, ¿la respuesta a esa pregunta sería 'sí'?")

    if respuesta_correcta:
        nodo["pregunta"] = nueva_pregunta
        nodo["si"] = {"personaje": personaje_correcto}
        nodo["no"] = {"personaje": nodo["personaje"]}
    else:
        nodo["pregunta"] = nueva_pregunta
        nodo["si"] = {"personaje": nodo["personaje"]}
        nodo["no"] = {"personaje": personaje_correcto}

    nodo.pop("personaje", None)
    guardar_arbol(arbol)
    print("✨ He aprendido un nuevo personaje y lo recordaré para la próxima partida.")

# Bucle principal
def jugar():
    print("\n🧽 Bienvenido al juego 'Adivina Quién: Bob Esponja'")
    print("Responde solo con 'sí' o 'no'.\n")

    while True:
        adivinar(arbol)
        if not preguntar("\n¿Quieres jugar otra vez?"):
            print("Gracias por jugar. ¡Hasta pronto! 👋")
            break

# Cargar conocimiento previo
arbol = cargar_arbol()

# Iniciar juego
if __name__ == "__main__":
    jugar()

