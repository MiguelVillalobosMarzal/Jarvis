"""
recuperacion.py - Elegir QUÉ recuerdos se le pasan al modelo antes de cada respuesta.

No se le pasa toda la memoria (sería lento y le confundiría): solo los más relevantes,
como máximo config.MAX_RECUERDOS_POR_RESPUESTA. Por ahora se hace "por reglas":
1. Lo que sabe del usuario y sus preferencias se incluye casi siempre.
2. El resto, solo si comparte palabras con lo que acabas de decir.
En la terminal se muestra por qué se ha elegido cada recuerdo.

Más adelante, si hay muchísimos recuerdos o notas, aquí se podría cambiar este
sistema por búsqueda semántica (embeddings) sin tocar el resto de Jarvis.
"""

import config
from memoria import almacen

PALABRAS_VACIAS = set(
    """que de la el en y a los las un una por con para del al lo se mi me te tu su sus
    es son ser esta este esto estos estas eso esa ese hay como mas pero sin sobre muy ya
    yo tu ella ellos nos les le si no o u ni cual cuando donde quien hoy dime dame puedes
    jarvis hola gracias vale bien quiero tengo hace hacer""".split()
)
TIPOS_SIEMPRE = ("sobre_el_usuario", "preferencia")


def _raices(texto):
    """Palabras importantes del texto, recortadas a 5 letras (así 'perro' y 'perros' coinciden)."""
    return {p[:5] for p in almacen._normalizar(texto).split() if len(p) > 2 and p not in PALABRAS_VACIAS}


def relevantes(mensaje, maximo=None):
    """Devuelve [(recuerdo, motivo), ...] ordenados de más a menos relevante."""
    maximo = maximo or config.MAX_RECUERDOS_POR_RESPUESTA
    raices_mensaje = _raices(mensaje)
    candidatos = []

    for recuerdo in almacen.todos():
        comunes = raices_mensaje & _raices(recuerdo["contenido"])
        puntos = 2 * len(comunes) + recuerdo["confianza"]
        if comunes:
            motivo = f"coincide en: {', '.join(sorted(comunes))}"
        elif recuerdo["tipo"] in TIPOS_SIEMPRE:
            motivo = f"es {recuerdo['tipo'].replace('_', ' ')}"
        else:
            continue
        if recuerdo["tipo"] in TIPOS_SIEMPRE:
            puntos += 1
        candidatos.append((puntos, recuerdo, motivo))

    candidatos.sort(key=lambda c: c[0], reverse=True)
    elegidos = [(r, m) for _, r, m in candidatos[:maximo]]
    almacen.marcar_usados(r["id"] for r, _ in elegidos)
    return elegidos


def texto_para_el_modelo(elegidos):
    """Convierte los recuerdos elegidos en un texto que se añade a las instrucciones del modelo."""
    if not elegidos:
        return ""
    lineas = [f"- {r['contenido']}" for r, _ in elegidos]
    return (
        "\n\nCosas que recuerdas del usuario de otras conversaciones "
        "(úsalas solo si vienen al caso, no las repitas porque sí):\n" + "\n".join(lineas)
    )
