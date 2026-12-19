"""
FUNCIONALIDAD: CONTROL DEL ORDENADOR

Qué hace Jarvis: bloquear la pantalla, apagar o reiniciar el ordenador, y cancelar
un apagado (por ejemplo: "Bloquea el ordenador", "Apaga el ordenador en 5 minutos").

SEGURIDAD: apagar y reiniciar PIDEN CONFIRMACIÓN antes de hacer nada. Además se
programan con un margen (mínimo 1 minuto), así que siempre se pueden cancelar
diciendo "cancela el apagado".
"""

import subprocess

from funcionalidades.base import funcionalidad


@funcionalidad(descripcion="Bloquea la pantalla del ordenador (como pulsar Windows + L).")
def bloquear_pantalla():
    subprocess.Popen(["rundll32.exe", "user32.dll,LockWorkStation"])
    return "Pantalla bloqueada."


def _minutos(minutos):
    try:
        return max(1, min(240, int(float(minutos))))
    except (TypeError, ValueError):
        return 1


@funcionalidad(
    descripcion="Apaga o reinicia el ordenador pasados unos minutos. Úsala solo si el usuario lo pide claramente.",
    parametros={
        "reiniciar": {"type": "boolean", "description": "true para reiniciar en vez de apagar."},
        "minutos": {"type": "number", "description": "Dentro de cuántos minutos (mínimo 1)."},
    },
    confirmar=lambda reiniciar=False, minutos=1: (
        f"¿Seguro que quieres {'reiniciar' if reiniciar else 'apagar'} el ordenador "
        f"dentro de {_minutos(minutos)} minutos?"
    ),
)
def apagar_ordenador(reiniciar=False, minutos=1):
    minutos = _minutos(minutos)
    opcion = "/r" if reiniciar else "/s"
    subprocess.run(["shutdown", opcion, "/t", str(minutos * 60)], check=True)
    accion = "reiniciará" if reiniciar else "se apagará"
    return f"El ordenador {accion} dentro de {minutos} minutos. Se puede cancelar diciendo 'cancela el apagado'."


@funcionalidad(descripcion="Cancela un apagado o reinicio programado.")
def cancelar_apagado():
    proceso = subprocess.run(["shutdown", "/a"], capture_output=True)
    if proceso.returncode != 0:
        return "No había ningún apagado programado."
    return "Apagado cancelado."
