"""
FUNCIONALIDAD: MÚSICA Y VOLUMEN

Qué hace Jarvis: controlar lo que esté sonando (Spotify, YouTube...) y el volumen
(por ejemplo: "Pausa la música", "Siguiente canción", "Sube el volumen",
"Pon el volumen al 40", "Silencia").

Cómo funciona: "pulsa" las teclas multimedia del teclado (las de play/pausa y
volumen) a través de Windows. No hace falta instalar nada y funciona con
cualquier reproductor que responda a esas teclas.
"""

import ctypes
import time

from funcionalidades.base import funcionalidad

# Códigos de las teclas multimedia de Windows
TECLAS = {
    "pausar_o_reanudar": 0xB3,
    "siguiente": 0xB0,
    "anterior": 0xB1,
    "subir_volumen": 0xAF,
    "bajar_volumen": 0xAE,
    "silenciar": 0xAD,
}
SOLTAR = 0x0002


def _pulsar(tecla, veces=1):
    for _ in range(veces):
        ctypes.windll.user32.keybd_event(tecla, 0, 0, 0)
        ctypes.windll.user32.keybd_event(tecla, 0, SOLTAR, 0)
        time.sleep(0.01)


@funcionalidad(
    descripcion=(
        "Controla la música y el volumen del ordenador: pausar o reanudar, canción siguiente "
        "o anterior, subir o bajar el volumen un poco, o silenciar."
    ),
    parametros={"accion": {"type": "string", "enum": list(TECLAS), "description": "Qué hacer."}},
    requeridos=["accion"],
)
def controlar_multimedia(accion=""):
    if accion not in TECLAS:
        return f"Error: acción '{accion}' no válida."
    # Cada pulsación de volumen cambia un 2 %, así que se pulsan 5 (un 10 %)
    _pulsar(TECLAS[accion], 5 if "volumen" in accion else 1)
    return f"Hecho: {accion.replace('_', ' ')}."


@funcionalidad(
    descripcion="Pone el volumen del ordenador en un porcentaje exacto (de 0 a 100).",
    parametros={"porcentaje": {"type": "number", "description": "Volumen deseado, de 0 a 100."}},
    requeridos=["porcentaje"],
)
def poner_volumen(porcentaje=50):
    try:
        porcentaje = max(0, min(100, int(float(porcentaje))))
    except (TypeError, ValueError):
        return "Error: el volumen tiene que ser un número de 0 a 100."
    # Truco sin librerías: bajarlo del todo (50 pulsaciones x 2 %) y subir lo justo
    _pulsar(TECLAS["bajar_volumen"], 50)
    _pulsar(TECLAS["subir_volumen"], round(porcentaje / 2))
    return f"Volumen al {porcentaje} %."
