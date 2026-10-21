import re

import requests

from grabar_y_transcribir import escuchar
from tts import hablar
from wakeword import esperar_wake_word

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "llama3.2"

SYSTEM_PROMPT = (
    "Eres Jarvis, un asistente personal inteligente, cercano y con un "
    "toque de humor seco. Respondes de forma breve y directa, como un "
    "buen ayudante que conoce bien a su usuario."
)

# "salir" cierra el programa; "bye Jarvis" solo lo manda a dormir (vuelve a esperar el wake word)
FRASES_SALIR = ("salir", "salid", "exit", "quit")
FRASES_DORMIR = ("bye jarvis", "adios jarvis", "adiós jarvis", "hasta luego jarvis")
FALLOS_PARA_DORMIR = 3  # veces seguidas sin oírte antes de volver a la espera


def normalizar(texto):
    """Minúsculas y sin signos de puntuación, para comparar frases."""
    return re.sub(r"[^\w\s]", "", texto.lower()).strip()


def conversar(historial):
    """Conversa hasta que digas 'bye Jarvis' o 'salir'.

    Devuelve "dormir" (volver a esperar el wake word) o "salir" (cerrar).
    """
    fallos = 0

    while True:
        mensaje = escuchar()

        if not mensaje:
            fallos += 1
            if fallos >= FALLOS_PARA_DORMIR:
                print("Jarvis: No te oigo, vuelvo a la espera.\n")
                return "dormir"
            print("No te he oído bien, prueba otra vez.\n")
            continue
        fallos = 0

        frase = normalizar(mensaje)

        if frase in FRASES_SALIR:
            print("Jarvis: Hasta luego.")
            hablar("Hasta luego.")
            return "salir"

        if any(f in frase for f in FRASES_DORMIR):
            print("Jarvis: Hasta luego, avísame cuando me necesites.\n")
            hablar("Hasta luego.")
            return "dormir"

        historial.append({"role": "user", "content": mensaje})

        try:
            respuesta = requests.post(
                OLLAMA_URL,
                json={"model": MODEL, "messages": historial, "stream": False},
                timeout=60,
            )
            respuesta.raise_for_status()
            texto = respuesta.json()["message"]["content"]
        except requests.exceptions.ConnectionError:
            print(
                "\n[Error] No puedo conectar con Ollama. "
                "Asegúrate de que está abierto y corriendo.\n"
            )
            continue
        except Exception as e:
            print(f"\n[Error inesperado] {e}\n")
            continue

        print(f"Jarvis: {texto}\n")
        hablar(texto)
        historial.append({"role": "assistant", "content": texto})


def chat_voz():
    print(
        "Jarvis listo. Di 'Hey Jarvis' para despertarlo, "
        "'Bye Jarvis' para dormirlo o 'salir' para cerrar.\n"
    )
    historial = [{"role": "system", "content": SYSTEM_PROMPT}]

    while True:
        esperar_wake_word()
        hablar("Dime.")
        if conversar(historial) == "salir":
            break


if __name__ == "__main__":
    try:
        chat_voz()
    except KeyboardInterrupt:
        print("\nJarvis apagado.")
