"""
wakeword.py - Detección local de "Hey Jarvis" con openWakeWord.

Uso:
    from wakeword import esperar_wake_word
    esperar_wake_word()   # bloquea hasta que oye "Hey Jarvis"

El micrófono se abre solo mientras se espera y se cierra al detectar,
así escuchar() de grabar_y_transcribir.py puede abrir el suyo sin conflictos.

Instalación (una vez, con el venv activado):
    pip install openwakeword sounddevice
    python -c "import openwakeword; openwakeword.utils.download_models()"
"""

import sounddevice as sd
from openwakeword.model import Model

SAMPLE_RATE = 16000   # openWakeWord trabaja a 16 kHz mono
BLOQUE = 1280         # 80 ms de audio por lectura (lo que espera el modelo)
MODELO = "hey_jarvis"
UMBRAL = 0.5          # súbelo si se activa solo; bájalo si no te oye

_modelo = None


def _cargar_modelo():
    global _modelo
    if _modelo is None:
        _modelo = Model(wakeword_models=[MODELO], inference_framework="onnx")
    return _modelo


def esperar_wake_word(umbral=UMBRAL, verbose=True):
    """Bloquea hasta detectar la palabra de activación."""
    modelo = _cargar_modelo()
    modelo.reset()
    if verbose:
        print("[En espera] Di 'Hey Jarvis'...")

    with sd.InputStream(
        samplerate=SAMPLE_RATE, channels=1, dtype="int16", blocksize=BLOQUE
    ) as stream:
        while True:
            audio, _ = stream.read(BLOQUE)
            predicciones = modelo.predict(audio[:, 0])
            # El nombre de la clave puede variar según la versión: nos quedamos con el máximo
            if max(predicciones.values()) >= umbral:
                if verbose:
                    print("[Wake word detectado]")
                return


if __name__ == "__main__":
    # Prueba suelta: python wakeword.py
    while True:
        esperar_wake_word()
