"""
FUNCIONALIDAD: MEMORIA (recordar y olvidar)

Qué hace Jarvis: guardar cosas importantes sobre ti para tenerlas en cuenta en el
futuro, decirte qué recuerda y olvidar lo que le pidas
(por ejemplo: "Recuerda que soy alérgico al marisco", "¿Qué sabes de mí?",
"Olvida lo del marisco").

Olvidar PIDE CONFIRMACIÓN y te dice exactamente qué recuerdos va a borrar.
La memoria vive en datos/memoria.db (ver la carpeta memoria/).
"""

from funcionalidades.base import funcionalidad
from memoria import almacen


@funcionalidad(
    descripcion=(
        "Guarda en la memoria a largo plazo un dato útil sobre el usuario (su nombre, dónde vive, "
        "gustos, personas cercanas, proyectos). Úsala cuando el usuario pida que recuerdes algo "
        "o cuente algo personal que cambiará respuestas futuras. Escribe el dato como una frase "
        "corta en tercera persona, por ejemplo 'Vive en Sevilla' o 'Prefiere respuestas cortas'. "
        "Nunca guardes contraseñas ni datos bancarios."
    ),
    parametros={
        "contenido": {"type": "string", "description": "El dato, en una frase corta."},
        "tipo": {"type": "string", "enum": list(almacen.TIPOS), "description": "Qué clase de dato es."},
    },
    requeridos=["contenido"],
)
def recordar(contenido="", tipo="otro"):
    return almacen.guardar(contenido, tipo)


@funcionalidad(
    descripcion=(
        "Dice qué recuerda Jarvis del usuario. Úsala cuando pregunte qué sabes de él o qué "
        "recuerdas. Con 'tema' busca solo los recuerdos sobre ese tema."
    ),
    parametros={"tema": {"type": "string", "description": "Tema concreto (opcional)."}},
)
def que_recuerdas(tema=""):
    recuerdos = almacen.buscar(tema) if tema else almacen.todos()
    if not recuerdos:
        return "No tengo nada guardado" + (f" sobre '{tema}'." if tema else ".")
    return "Recuerdos guardados:\n" + "\n".join(f"- {r['contenido']}" for r in recuerdos)


def _pregunta_olvidar(que=""):
    encontrados = almacen.buscar(que)
    if not encontrados:
        return None  # no hay nada que borrar: no hace falta preguntar
    lista = "; ".join(r["contenido"] for r in encontrados)
    return f"Voy a olvidar esto: {lista}. ¿Lo borro?"


@funcionalidad(
    descripcion="Borra de la memoria los recuerdos sobre un tema. Úsala cuando el usuario pida que olvides algo.",
    parametros={"que": {"type": "string", "description": "Palabras clave de lo que hay que olvidar."}},
    requeridos=["que"],
    confirmar=_pregunta_olvidar,
)
def olvidar(que=""):
    encontrados = almacen.buscar(que)
    if not encontrados:
        return f"No tenía nada guardado sobre '{que}'."
    borrados = almacen.borrar(r["id"] for r in encontrados)
    return f"Olvidado ({borrados} recuerdos borrados)."
