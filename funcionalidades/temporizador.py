"""
FUNCIONALIDAD: TEMPORIZADOR

Qué hace Jarvis: ponerte un temporizador y avisarte en voz alta cuando termine
(por ejemplo: "Avísame en 10 minutos", "Ponme un temporizador de 30 segundos para la pasta").

Nota: si cierras Jarvis, los temporizadores pendientes se cancelan.
"""

import threading

from audio.boca import decir
from funcionalidades.base import funcionalidad

MAX_SEGUNDOS = 2 * 60 * 60  # tope de seguridad: 2 horas


def _describir(total_segundos):
    minutos, segundos = divmod(int(total_segundos), 60)
    partes = []
    if minutos:
        partes.append(f"{minutos} minuto{'s' if minutos != 1 else ''}")
    if segundos:
        partes.append(f"{segundos} segundo{'s' if segundos != 1 else ''}")
    return " y ".join(partes)


def _avisar(duracion, motivo):
    mensaje = f"El temporizador de {duracion} ha terminado."
    if motivo:
        mensaje += f" Era para: {motivo}."
    print(f"\n[Temporizador] {mensaje}\n")
    decir(mensaje)


@funcionalidad(
    descripcion=(
        "Pone un temporizador que avisa en voz alta cuando termina. Úsala cuando el "
        "usuario pida que le avises pasado un tiempo. Indica la duración en minutos y/o segundos."
    ),
    parametros={
        "minutos": {"type": "number", "description": "Minutos de duración."},
        "segundos": {"type": "number", "description": "Segundos de duración."},
        "motivo": {"type": "string", "description": "Para qué es el temporizador (opcional)."},
    },
)
def temporizador(minutos=0, segundos=0, motivo=""):
    try:
        total = float(minutos or 0) * 60 + float(segundos or 0)
    except (TypeError, ValueError):
        return "Error: los minutos y los segundos tienen que ser números."

    if total < 1:
        return "Error: indica una duración de al menos 1 segundo."
    if total > MAX_SEGUNDOS:
        return "Error: el temporizador máximo es de 2 horas."

    duracion = _describir(total)
    aviso = threading.Timer(total, _avisar, args=(duracion, str(motivo).strip()))
    aviso.daemon = True  # no impide cerrar Jarvis
    aviso.start()
    return f"Temporizador de {duracion} puesto."
