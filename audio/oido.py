"""
oido.py - Grabar tu voz y pasarla a texto con Whisper (antes: grabar_y_transcribir.py).

Cómo funciona:
1. Escucha el micrófono en trocitos de 0,5 s y mide el volumen de cada uno.
2. Espera a que empieces a hablar (si no hablas en ESPERA_MAX_SEGUNDOS, se rinde).
3. Cuando llevas SEGUNDOS_SILENCIO_PARA_PARAR callado, deja de grabar.
4. Manda a Whisper solo el trozo en el que hablaste y devuelve el texto.

Todos los números se ajustan en config.py. Si cambias de micrófono o de sala y deja
de funcionar bien, ejecuta auxiliares/diagnostico_microfono.py y ajusta UMBRAL_SILENCIO.

Prueba suelta (desde la carpeta principal):  python -m audio.oido
"""

import threading

import numpy as np
import sounddevice as sd
from faster_whisper import WhisperModel

import config
from audio import microfono

BLOQUES_PREVIOS = 1   # trocitos de antes de hablar que se conservan (para no cortar la primera sílaba)

_modelo = None
_candado = threading.Lock()  # por si se pide a la vez desde el arranque en segundo plano y desde escuchar()


def cargar_modelo(verbose=True):
    """Carga Whisper solo la primera vez que hace falta (tarda unos segundos)."""
    global _modelo
    with _candado:
        if _modelo is None:
            if verbose:
                print("   [Cargando Whisper en segundo plano...]")
            _modelo = WhisperModel(config.WHISPER_MODELO, device="cpu", compute_type="int8")
            if verbose:
                print("   [Whisper listo]")
    return _modelo


def volumen(bloque_audio):
    return np.sqrt(np.mean(bloque_audio ** 2))


def escuchar(pedir_enter=False):
    """Graba hasta que te callas y devuelve el texto ("" si no ha oído nada).

    pedir_enter=True recupera el modo antiguo (pulsar Enter antes de hablar).
    """
    modelo = cargar_modelo()
    if pedir_enter:
        input("Pulsa Enter y habla...")
    print("🎙️  Escuchando...")

    muestras_por_bloque = int(config.SAMPLE_RATE * config.BLOQUE_SEGUNDOS)
    max_bloques = int(config.MAX_SEGUNDOS_GRABACION / config.BLOQUE_SEGUNDOS)
    max_bloques_espera = int(config.ESPERA_MAX_SEGUNDOS / config.BLOQUE_SEGUNDOS)
    bloques_silencio_para_parar = int(config.SEGUNDOS_SILENCIO_PARA_PARAR / config.BLOQUE_SEGUNDOS)

    bloques_grabados = []
    bloques_en_silencio = 0
    bloques_totales = 0
    hubo_voz = False

    with sd.InputStream(samplerate=config.SAMPLE_RATE, channels=1, dtype="float32",
                        device=microfono.dispositivo()) as stream:
        while bloques_totales < max_bloques:
            bloque, _ = stream.read(muestras_por_bloque)
            bloques_totales += 1
            hay_voz = volumen(bloque) >= config.UMBRAL_SILENCIO

            if not hubo_voz:
                # Aún no has empezado a hablar: guardamos solo los últimos trocitos
                bloques_grabados = (bloques_grabados + [bloque])[-(BLOQUES_PREVIOS + 1):]
                if hay_voz:
                    hubo_voz = True
                elif bloques_totales >= max_bloques_espera:
                    return ""  # no has dicho nada
                continue

            bloques_grabados.append(bloque)
            bloques_en_silencio = 0 if hay_voz else bloques_en_silencio + 1
            if bloques_en_silencio >= bloques_silencio_para_parar:
                break

    print("Transcribiendo...")
    audio_completo = np.concatenate(bloques_grabados).flatten()

    # vad_filter: Whisper ignora los trozos sin voz y así no se "inventa" frases con el ruido
    segmentos, _ = modelo.transcribe(audio_completo, language="es", vad_filter=True)
    texto = " ".join(seg.text for seg in segmentos).strip()

    if texto:
        print(f"Tú (voz): {texto}\n")
    return texto


if __name__ == "__main__":
    print("Transcripción final:", escuchar(pedir_enter=True))
