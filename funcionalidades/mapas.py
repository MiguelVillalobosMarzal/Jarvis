"""
FUNCIONALIDAD: MAPAS

Qué hace Jarvis: abrir Google Maps en el navegador con un sitio o una ruta
(por ejemplo: "Enséñame dónde está el Museo del Prado",
"¿Cómo llego de Madrid a Toledo en coche?", "Busca gasolineras cerca").

Gratis: solo abre la web de Google Maps, no usa ninguna API de pago.
"""

import webbrowser
from urllib.parse import urlencode

from funcionalidades.base import funcionalidad

MODOS = {"coche": "driving", "andando": "walking", "transporte publico": "transit", "bici": "bicycling"}


@funcionalidad(
    descripcion=(
        "Abre Google Maps en el navegador. Con solo 'destino' muestra ese sitio "
        "(o busca cosas como 'gasolineras cerca'). Con 'origen' y 'destino' muestra la ruta."
    ),
    parametros={
        "destino": {"type": "string", "description": "Sitio, dirección o búsqueda (obligatorio)."},
        "origen": {"type": "string", "description": "Punto de salida, si se pide una ruta."},
        "modo": {"type": "string", "enum": list(MODOS), "description": "Cómo se viaja en la ruta."},
    },
    requeridos=["destino"],
)
def abrir_mapa(destino="", origen="", modo=""):
    destino = str(destino).strip()
    if not destino:
        return "Error: necesito saber qué sitio buscar."

    if origen:
        datos = {"api": 1, "origin": origen, "destination": destino}
        if modo in MODOS:
            datos["travelmode"] = MODOS[modo]
        webbrowser.open("https://www.google.com/maps/dir/?" + urlencode(datos))
        return f"He abierto la ruta de {origen} a {destino} en Google Maps."

    webbrowser.open("https://www.google.com/maps/search/?" + urlencode({"api": 1, "query": destino}))
    return f"He abierto {destino} en Google Maps."
