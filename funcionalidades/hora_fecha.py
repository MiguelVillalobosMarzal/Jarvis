"""
FUNCIONALIDAD: HORA Y FECHA

Qué hace Jarvis: decirte qué hora es y qué día es hoy
(por ejemplo: "¿Qué hora es?", "¿A qué día estamos?").
"""

from datetime import datetime

from funcionalidades.base import funcionalidad

DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
MESES = [
    "enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
    "agosto", "septiembre", "octubre", "noviembre", "diciembre",
]


def fecha_en_texto(momento=None):
    momento = momento or datetime.now()
    return f"{DIAS[momento.weekday()]} {momento.day} de {MESES[momento.month - 1]} de {momento.year}"


@funcionalidad(
    descripcion=(
        "Devuelve la hora actual y la fecha de hoy. Úsala cuando el usuario pregunte "
        "qué hora es, qué día es o a qué fecha estamos."
    ),
)
def hora_y_fecha():
    ahora = datetime.now()
    return f"Son las {ahora.hour}:{ahora.minute:02d}. Hoy es {fecha_en_texto(ahora)}."
