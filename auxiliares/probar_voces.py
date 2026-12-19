"""
probar_voces.py - Genera la misma frase con varias voces para elegir la que más te guste.

Crea los archivos en datos/muestras_voz/ (ábrelos con doble clic para escucharlos)
y dice cuánto tarda cada voz en generarse. Cuando elijas una, cámbiala en config.py:
    VOZ_MOTOR = "edge"   y   VOZ_EDGE = "es-ES-AlvaroNeural"   (por ejemplo)

Uso (desde la carpeta principal):
    python auxiliares/probar_voces.py            -> solo genera los archivos
    python auxiliares/probar_voces.py --oir      -> además las reproduce una tras otra
"""

import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config  # noqa: E402
from audio import boca  # noqa: E402

FRASE = (
    "Hola, soy Jarvis. Son las ocho y veinte y en Sevilla hay dieciséis grados con lluvia débil. "
    "¿Quieres que te apunte algo para mañana?"
)

VOCES_EDGE = [
    "es-ES-AlvaroNeural",
    "es-ES-ElviraNeural",
    "es-ES-XimenaNeural",
    "es-MX-JorgeNeural",
    "en-US-BrianMultilingualNeural",   # voz "multilingüe": habla español con algo de acento
]
VOCES_PIPER = ["es_ES-davefx-medium", "es_ES-sharvard-medium"]


def main():
    carpeta = config.CARPETA_DATOS / "muestras_voz"
    carpeta.mkdir(exist_ok=True)
    oir = "--oir" in sys.argv
    archivos = []

    for voz in VOCES_EDGE:
        config.VOZ_EDGE = voz
        ruta = str(carpeta / f"edge_{voz}.mp3")
        inicio = time.perf_counter()
        usado = boca.generar_audio(FRASE, ruta, motor="edge")
        print(f"{voz:35} {time.perf_counter() - inicio:4.1f} s  ({usado})")
        archivos.append(ruta)

    for voz in VOCES_PIPER:
        config.PIPER_MODELO = config.PIPER_EXE.parent / f"{voz}.onnx"
        if not config.PIPER_MODELO.exists():
            print(f"{voz:35} no está descargada en {config.PIPER_EXE.parent}")
            continue
        ruta = str(carpeta / f"piper_{voz}.wav")
        inicio = time.perf_counter()
        boca.generar_audio(FRASE, ruta, motor="piper")
        print(f"{voz:35} {time.perf_counter() - inicio:4.1f} s  (piper)")
        archivos.append(ruta)

    print(f"\nMuestras guardadas en: {carpeta}")
    if oir:
        for ruta in archivos:
            print("Sonando:", os.path.basename(ruta))
            boca._reproducir(ruta)


if __name__ == "__main__":
    main()
