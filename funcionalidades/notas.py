"""
FUNCIONALIDAD: NOTAS

Qué hace Jarvis: apuntar cosas para que no se te olviden y leértelas después
(por ejemplo: "Apunta que tengo que comprar pilas", "Léeme mis notas", "Borra mis notas").

Las notas se guardan en datos/notas.txt (puedes abrirlo tú también).
Borrarlas PIDE CONFIRMACIÓN, porque no se puede deshacer.

Diferencia con la memoria: las notas son cosas que TÚ le pides apuntar (una lista de
la compra, un recado); la memoria es lo que Jarvis aprende de ti para responderte mejor.
"""

from datetime import datetime

import config
from funcionalidades.base import funcionalidad


def _leer():
    if not config.RUTA_NOTAS.exists():
        return []
    return [n for n in config.RUTA_NOTAS.read_text(encoding="utf-8").splitlines() if n.strip()]


@funcionalidad(
    descripcion="Apunta una nota que el usuario pide guardar (recados, ideas, cosas que comprar...).",
    parametros={"texto": {"type": "string", "description": "Lo que hay que apuntar."}},
    requeridos=["texto"],
)
def guardar_nota(texto=""):
    texto = " ".join(str(texto).split())
    if not texto:
        return "Error: la nota está vacía."
    with open(config.RUTA_NOTAS, "a", encoding="utf-8") as archivo:
        archivo.write(f"[{datetime.now():%d/%m/%Y %H:%M}] {texto}\n")
    return f"Apuntado: {texto}"


@funcionalidad(descripcion="Lee todas las notas que el usuario ha pedido apuntar.")
def leer_notas():
    notas = _leer()
    if not notas:
        return "No hay ninguna nota apuntada."
    return f"Hay {len(notas)} notas:\n" + "\n".join(notas)


def _pregunta_borrar():
    cuantas = len(_leer())
    if not cuantas:
        return None  # no hay nada que borrar: no hace falta preguntar
    return f"¿Seguro que quieres borrar tus {cuantas} notas? No se puede deshacer."


@funcionalidad(
    descripcion="Borra TODAS las notas apuntadas. Úsala solo si el usuario lo pide claramente.",
    confirmar=_pregunta_borrar,
)
def borrar_notas():
    cuantas = len(_leer())
    if config.RUTA_NOTAS.exists():
        config.RUTA_NOTAS.unlink()
    return f"He borrado {cuantas} notas."
