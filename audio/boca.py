"""
boca.py - Único punto por el que Jarvis habla (antes: tts.py + voz.py).

Hay dos "motores" de voz y se elige en config.py (VOZ_MOTOR):
- "edge":  voces neuronales de Microsoft (las del navegador Edge). Suenan muy naturales,
           son gratis y no necesitan cuenta, pero sí internet.
- "piper": 100 % local y sin internet. Más robótica, pero siempre funciona.
Si "edge" falla (por ejemplo, sin internet), se usa Piper automáticamente.

Un candado evita que dos cosas hablen a la vez (por ejemplo, el aviso de un temporizador
mientras Jarvis responde): la segunda espera a que termine la primera.

Prueba suelta (desde la carpeta principal):  python -m audio.boca
"""

import asyncio
import os
import re
import subprocess
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor

import sounddevice as sd
import soundfile as sf

import config

_candado = threading.Lock()
activa = True  # en modo texto (jarvis.py --texto) se pone a False y Jarvis no suena


def limpiar_para_voz(texto):
    """Quita cosas que no tiene sentido leer en voz alta (asteriscos, almohadillas, emojis...)."""
    texto = re.sub(r"[*_#`>|]", " ", texto)
    texto = re.sub(r"[\U0001F000-\U0001FAFF☀-➿]", "", texto)  # emojis
    return re.sub(r"\s+", " ", texto).strip()


def _generar_con_edge(texto, ruta):
    import edge_tts  # se importa aquí para que Piper funcione aunque edge-tts no esté instalado

    comunicador = edge_tts.Communicate(texto, config.VOZ_EDGE, rate=config.VOZ_EDGE_VELOCIDAD)
    asyncio.run(comunicador.save(ruta))


def _generar_con_piper(texto, ruta):
    subprocess.run(
        [str(config.PIPER_EXE), "--model", str(config.PIPER_MODELO), "--output_file", ruta],
        input=texto,
        text=True,
        encoding="utf-8",
        capture_output=True,
        check=True,
    )


def _reproducir(ruta):
    datos, frecuencia = sf.read(ruta)
    sd.play(datos, frecuencia)
    sd.wait()  # espera a que termine antes de seguir


def generar_audio(texto, ruta, motor=None):
    """Crea el archivo de audio con el motor elegido. Devuelve el motor que se usó al final."""
    motor = motor or config.VOZ_MOTOR
    if motor == "edge":
        try:
            _generar_con_edge(texto, ruta)
            return "edge"
        except Exception as e:
            print(f"[Voz] La voz de Edge ha fallado ({e}). Uso Piper.")
    _generar_con_piper(texto, ruta)
    return "piper"


def partir_en_frases(texto, minimo=40):
    """Divide el texto en frases (juntando las muy cortas) para ir diciéndolas una a una."""
    trozos = re.split(r"(?<=[.!?;:])\s+", texto)
    frases = []
    for trozo in trozos:
        if frases and len(frases[-1]) < minimo:
            frases[-1] += " " + trozo
        else:
            frases.append(trozo)
    return [f for f in frases if f.strip()]


def _generar_temporal(frase):
    """Genera el audio de una frase en un archivo temporal. Devuelve la ruta (o None si falla)."""
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
        ruta = tmp.name
    try:
        generar_audio(frase, ruta)
        return ruta
    except FileNotFoundError:
        print(f"\n[Error] No encuentro piper.exe en '{config.PIPER_EXE}'. Revisa config.py.\n")
    except subprocess.CalledProcessError as e:
        print(f"\n[Error de Piper] {e.stderr}\n")
    except Exception as e:
        print(f"\n[Error de voz] {e}\n")
    os.remove(ruta)
    return None


_frases_preparadas = {}  # texto -> (audio, frecuencia) de frases fijas, ya generadas


def preparar_frases(frases):
    """Genera de antemano frases que se dicen mucho ("Dime.", "Hasta luego.").

    Con la voz de Edge, generar una frase tarda 1-4 segundos por internet; así suenan al instante.
    """
    for frase in frases:
        ruta = _generar_temporal(limpiar_para_voz(frase))
        if ruta:
            _frases_preparadas[limpiar_para_voz(frase)] = sf.read(ruta)
            os.remove(ruta)


def decir(texto):
    """Convierte el texto en voz y lo reproduce por los altavoces.

    Para que empiece a hablar antes, mientras suena una frase ya se está
    generando la siguiente (en un "hilo" aparte).
    """
    texto = limpiar_para_voz(texto or "")
    if not texto or not activa:
        return

    if texto in _frases_preparadas:
        with _candado:
            datos, frecuencia = _frases_preparadas[texto]
            sd.play(datos, frecuencia)
            sd.wait()
        return

    frases = partir_en_frases(texto)
    with _candado, ThreadPoolExecutor(max_workers=1) as ayudante:
        siguiente = ayudante.submit(_generar_temporal, frases[0])
        for i in range(len(frases)):
            ruta = siguiente.result()
            if i + 1 < len(frases):
                siguiente = ayudante.submit(_generar_temporal, frases[i + 1])
            if ruta is None:
                continue
            try:
                _reproducir(ruta)
            except Exception as e:
                print(f"\n[Error al reproducir] {e}\n")
            finally:
                os.remove(ruta)


if __name__ == "__main__":
    decir("Hola, soy Jarvis. Esta es mi nueva voz. ¿Qué te parece?")
