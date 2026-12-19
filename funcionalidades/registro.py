"""
registro.py - Lista de funcionalidades de Jarvis y forma SEGURA de ejecutarlas.

El modelo de lenguaje solo PROPONE ("quiero usar X con estos datos").
Aquí se comprueba que X exista, se pide confirmación si es delicada y se ejecuta
NUESTRO código. El modelo nunca ejecuta código propio: solo lo registrado aquí.

Cada uso queda apuntado en datos/jarvis.log (qué, con qué datos, resultado y tiempo),
para poder saber siempre qué hizo Jarvis y por qué.
"""

import logging
import time

# Al importar cada archivo, sus funcionalidades se apuntan solas en la lista.
# Para añadir un archivo nuevo de funcionalidades, añádelo a esta línea.
from funcionalidades import (  # noqa: F401
    abrir_aplicacion,
    calculadora,
    hora_fecha,
    internet,
    mapas,
    multimedia,
    notas,
    recuerdos,
    sistema,
    temporizador,
    tiempo,
)
from funcionalidades.base import FUNCIONALIDADES

registro = logging.getLogger("jarvis.funcionalidades")


def _no_confirmar(pregunta):
    """Por defecto, si nadie ha dicho cómo preguntar, la respuesta es NO (lo más seguro)."""
    return False


_preguntar_confirmacion = _no_confirmar


def usar_confirmacion(funcion):
    """jarvis.py indica aquí cómo se pregunta: por voz o por teclado.

    'funcion' recibe la pregunta y devuelve True (sí) o False (no).
    """
    global _preguntar_confirmacion
    _preguntar_confirmacion = funcion


def definiciones():
    """Lista que se le envía al modelo para que sepa qué puede usar."""
    return [f.definicion() for f in FUNCIONALIDADES.values()]


def ejecutar_funcionalidad(nombre, argumentos=None):
    """Ejecuta una funcionalidad por su nombre y devuelve el resultado como texto."""
    argumentos = argumentos if isinstance(argumentos, dict) else {}
    argumentos = {k: v for k, v in argumentos.items() if v is not None}
    inicio = time.perf_counter()

    f = FUNCIONALIDADES.get(nombre)
    if f is None:
        resultado = f"Error: la funcionalidad '{nombre}' no existe."
    else:
        try:
            pregunta = f.confirmar(**argumentos) if callable(f.confirmar) else f.confirmar
            if pregunta and not _preguntar_confirmacion(pregunta):
                resultado = "CANCELADO: el usuario ha dicho que no. No se ha hecho nada."
            else:
                resultado = str(f.ejecutar(**argumentos))
        except TypeError as e:
            resultado = f"Error: datos no válidos ({e})."
        except Exception as e:
            resultado = f"Error al ejecutar '{nombre}': {e}"

    milisegundos = (time.perf_counter() - inicio) * 1000
    registro.info("%s(%s) -> %s (%.0f ms)", nombre, argumentos, resultado, milisegundos)
    return resultado
