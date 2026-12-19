"""
base.py - La "ficha" de cada funcionalidad y la forma de apuntarla en la lista.

Para crear una funcionalidad nueva basta con escribir una función normal de Python
y ponerle encima @funcionalidad(...). Ejemplo:

    @funcionalidad(
        descripcion="Dice hola a alguien.",
        parametros={"nombre": {"type": "string", "description": "A quién saludar."}},
        requeridos=["nombre"],
    )
    def saludar(nombre=""):
        return f"Hola, {nombre}"

- descripcion: lo que lee el modelo para decidir si la usa. Es lo MÁS importante:
  cuanto más clara, mejor la usa.
- parametros: qué datos necesita (formato "JSON Schema", el que entiende Ollama).
- confirmar: si la acción es delicada (apagar, borrar...), la pregunta que Jarvis
  te hará ANTES de hacerla. Puede ser un texto o una función que reciba los mismos
  datos y devuelva la pregunta (o None si en ese caso no hace falta preguntar).

Lo que devuelva la función (un texto) es lo que el modelo recibe como resultado.
"""

from dataclasses import dataclass, field
from typing import Callable, Optional, Union

FUNCIONALIDADES = {}  # nombre -> Funcionalidad (se rellena sola con @funcionalidad)


@dataclass
class Funcionalidad:
    nombre: str
    descripcion: str
    ejecutar: Callable
    parametros: dict = field(default_factory=dict)
    requeridos: list = field(default_factory=list)
    confirmar: Optional[Union[str, Callable]] = None

    def definicion(self):
        """La ficha en el formato que entiende Ollama ("tool calling")."""
        return {
            "type": "function",
            "function": {
                "name": self.nombre,
                "description": self.descripcion,
                "parameters": {
                    "type": "object",
                    "properties": self.parametros,
                    "required": self.requeridos,
                },
            },
        }


def funcionalidad(descripcion, parametros=None, requeridos=None, confirmar=None):
    def apuntar(funcion):
        FUNCIONALIDADES[funcion.__name__] = Funcionalidad(
            nombre=funcion.__name__,
            descripcion=descripcion,
            ejecutar=funcion,
            parametros=parametros or {},
            requeridos=requeridos or [],
            confirmar=confirmar,
        )
        return funcion

    return apuntar
