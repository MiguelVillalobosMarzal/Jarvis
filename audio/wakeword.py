"""
wakeword.py - Detección local de "Hey Jarvis" con openWakeWord.

Uso:
    from audio.wakeword import esperar_wake_word
    esperar_wake_word()   # bloquea hasta que oye "Hey Jarvis"

Cómo funciona: cada 80 ms el modelo da una puntuación de 0 a 1 (lo seguro que está de
haber oído "Hey Jarvis"). Si pasa de WAKEWORD_UMBRAL, se despierta. Si se queda cerca
sin llegar, muestra "[Casi: 0.22]" para saber si conviene bajar el umbral.
Todo se ajusta en config.py.

El micrófono se abre solo mientras se espera y se cierra al detectar,
así oido.escuchar() puede abrir el suyo sin conflictos.

Instalación de los modelos (una vez, con internet):
    python -c "import openwakeword; openwakeword.utils.download_models()"

Prueba suelta (desde la carpeta principal):  python -m audio.wakeword
"""

import time

import sounddevice as sd
from openwakeword.model import Model

import config
from audio import microfono

BLOQUE = 1280  # 80 ms de audio por lectura (lo que espera el modelo, a 16 kHz)

_modelo = None


def _cargar_modelo():
    global _modelo
    if _modelo is None:
        _modelo = Model(wakeword_models=[config.WAKEWORD_MODELO], inference_framework="onnx")
    return _modelo


def esperar_wake_word(umbral=None, verbose=True):
    """Bloquea hasta detectar la palabra de activación."""
    umbral = umbral or config.WAKEWORD_UMBRAL
    modelo = _cargar_modelo()
    modelo.reset()
    if verbose:
        print("[En espera] Di 'Hey Jarvis'...")

    mejor_casi, momento_casi = 0.0, 0.0
    with sd.InputStream(samplerate=16000, channels=1, dtype="int16", blocksize=BLOQUE,
                        device=microfono.dispositivo()) as stream:
        while True:
            audio, _ = stream.read(BLOQUE)
            # El nombre de la clave puede variar según la versión: nos quedamos con el máximo
            puntuacion = max(modelo.predict(audio[:, 0]).values())
            if puntuacion >= umbral:
                if verbose:
                    print(f"[Wake word detectado] (puntuación {puntuacion:.2f})")
                return

            # Un "casi": se muestra la puntuación más alta de ese intento (una sola vez)
            if puntuacion >= config.WAKEWORD_MOSTRAR_CASI:
                if puntuacion > mejor_casi:
                    mejor_casi, momento_casi = puntuacion, time.time()
            elif mejor_casi and time.time() - momento_casi > 0.5:
                if verbose:
                    print(f"   [Casi: {mejor_casi:.2f} — hace falta {umbral}]")
                mejor_casi = 0.0


if __name__ == "__main__":
    print(f"Micrófono: {microfono.nombre()}  ·  Umbral: {config.WAKEWORD_UMBRAL}")
    while True:
        esperar_wake_word()
