"""
jarvis.py - El archivo que arranca a Jarvis (antes: chat.py y chat_voz.py).

Dos formas de usarlo (con el venv activado, desde la carpeta del proyecto):
    python jarvis.py            -> modo voz: "Hey Jarvis", hablas y te contesta hablando
    python jarvis.py --texto    -> modo texto: escribes y te contesta por escrito (sin micrófono)

Estados del modo voz (una "máquina de estados" sencilla):
    EN ESPERA  --"Hey Jarvis"-->  CONVERSANDO  --"Bye Jarvis" o no te oye-->  EN ESPERA
                                  CONVERSANDO  --"salir"-->  se cierra

En cada respuesta se muestra cuánto ha tardado cada parte (oír, pensar, hablar),
para saber qué es lo que hace lento a Jarvis. Todo queda apuntado en datos/jarvis.log.
"""

import argparse
import logging
import re
import threading
import time
import unicodedata

import requests

import config
from audio import boca
from cerebro.modelo import Cerebro
from funcionalidades import registro as funcionalidades

FRASES_FIJAS = ("Dime.", "Hasta luego.")  # se preparan al arrancar para que suenen al instante

PALABRAS_SI = ("si", "vale", "claro", "confirmo", "adelante", "hazlo", "correcto", "por supuesto", "venga")


def normalizar(texto):
    """Minúsculas, sin tildes y sin signos de puntuación, para comparar frases."""
    texto = unicodedata.normalize("NFD", texto.lower())
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    return re.sub(r"[^\w\s]", "", texto).strip()


def es_si(respuesta):
    palabras = normalizar(respuesta)
    return any(palabras == p or palabras.startswith(p + " ") for p in PALABRAS_SI)


def configurar_registro():
    """Los avisos importantes salen por pantalla y TODO se guarda en datos/jarvis.log."""
    archivo = logging.FileHandler(config.RUTA_REGISTRO, encoding="utf-8")
    archivo.setFormatter(logging.Formatter("%(asctime)s [%(name)s] %(message)s"))
    pantalla = logging.StreamHandler()
    pantalla.setFormatter(logging.Formatter("   [%(name)s] %(message)s"))
    raiz = logging.getLogger("jarvis")
    raiz.setLevel(logging.INFO)
    raiz.addHandler(archivo)
    raiz.addHandler(pantalla)


def pensar(cerebro, mensaje):
    """Pregunta al cerebro y devuelve la respuesta, o un mensaje de error entendible."""
    try:
        return cerebro.responder(mensaje)
    except requests.exceptions.ConnectionError:
        return "No puedo conectar con Ollama. Asegúrate de que está abierto."
    except requests.exceptions.HTTPError as e:
        if e.response is not None and e.response.status_code == 404:
            return f"Ollama no tiene el modelo {cerebro.modelo}. Descárgalo con: ollama pull {cerebro.modelo}"
        return f"Ollama ha dado un error: {e}"
    except requests.exceptions.Timeout:
        return "El modelo está tardando demasiado en contestar."
    except Exception as e:
        logging.getLogger("jarvis").exception("Error inesperado")
        return f"Ha habido un error inesperado: {e}"


# ── Modo texto ──────────────────────────────────────────────────────────────

def modo_texto(cerebro):
    boca.activa = False
    funcionalidades.usar_confirmacion(lambda pregunta: es_si(input(f"Jarvis: {pregunta} (sí/no): ")))
    print("Jarvis (modo texto) listo. Escribe 'salir' para terminar.\n")

    while True:
        try:
            mensaje = input("Tú: ").strip()
        except EOFError:
            break
        if not mensaje:
            continue
        if normalizar(mensaje) in config.FRASES_SALIR:
            print("Jarvis: Hasta luego.")
            break
        inicio = time.perf_counter()
        texto = pensar(cerebro, mensaje)
        print(f"Jarvis: {texto}   ({time.perf_counter() - inicio:.1f} s)\n")


# ── Modo voz ────────────────────────────────────────────────────────────────

def modo_voz(cerebro):
    # Se importan aquí porque cargan el micrófono y Whisper (tardan unos segundos)
    from audio import microfono
    from audio.oido import cargar_modelo as cargar_whisper
    from audio.oido import escuchar
    from audio.wakeword import esperar_wake_word

    def confirmar_por_voz(pregunta):
        print(f"Jarvis: {pregunta}")
        boca.decir(pregunta + " Di sí o no.")
        respuesta = escuchar()
        confirmado = es_si(respuesta)
        print(f"   [Confirmación] {'SÍ' if confirmado else 'NO'} ('{respuesta}')")
        return confirmado

    funcionalidades.usar_confirmacion(confirmar_por_voz)

    # Whisper y las frases fijas se preparan EN SEGUNDO PLANO: así "Hey Jarvis" funciona
    # unos 10 segundos antes (antes había que esperar a que cargara todo).
    threading.Thread(target=cargar_whisper, daemon=True).start()
    threading.Thread(target=boca.preparar_frases, args=(FRASES_FIJAS,), daemon=True).start()

    print(f"Micrófono: {microfono.nombre()}  ·  Sensibilidad del 'Hey Jarvis': {config.WAKEWORD_UMBRAL}")
    print("Jarvis listo. Di 'Hey Jarvis' para despertarlo, 'Bye Jarvis' para dormirlo o 'salir' para cerrar.\n")

    while True:
        esperar_wake_word()
        boca.decir("Dime.")
        if conversar(cerebro, escuchar) == "salir":
            break


def conversar(cerebro, escuchar):
    """Conversa hasta que digas 'bye Jarvis' o 'salir'. Devuelve "dormir" o "salir"."""
    fallos = 0
    while True:
        t0 = time.perf_counter()
        mensaje = escuchar()
        t1 = time.perf_counter()

        if not mensaje:
            fallos += 1
            if fallos >= config.FALLOS_PARA_DORMIR:
                print("Jarvis: No te oigo, vuelvo a la espera.\n")
                return "dormir"
            continue
        fallos = 0

        frase = normalizar(mensaje)
        if frase in config.FRASES_SALIR:
            print("Jarvis: Hasta luego.")
            boca.decir("Hasta luego.")
            return "salir"
        if any(normalizar(f) in frase for f in config.FRASES_DORMIR):
            print("Jarvis: Hasta luego, avísame cuando me necesites.\n")
            boca.decir("Hasta luego.")
            return "dormir"

        texto = pensar(cerebro, mensaje)
        t2 = time.perf_counter()
        print(f"Jarvis: {texto}")
        boca.decir(texto)
        t3 = time.perf_counter()
        print(f"   [Tiempos] oír {t1 - t0:.1f} s · pensar {t2 - t1:.1f} s · hablar {t3 - t2:.1f} s\n")


def main():
    parser = argparse.ArgumentParser(description="Jarvis, asistente personal.")
    parser.add_argument("--texto", action="store_true", help="escribir en vez de hablar")
    parser.add_argument("--modelo", help=f"modelo de Ollama (por defecto {config.MODELO})")
    argumentos = parser.parse_args()

    configurar_registro()
    cerebro = Cerebro(argumentos.modelo)
    try:
        if argumentos.texto:
            modo_texto(cerebro)
        else:
            modo_voz(cerebro)
    except KeyboardInterrupt:
        print("\nJarvis apagado.")


if __name__ == "__main__":
    main()
