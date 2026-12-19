"""
FUNCIONALIDAD: BUSCAR EN INTERNET

Qué hace Jarvis: abrir en el navegador una búsqueda en Google, YouTube o Wikipedia
(por ejemplo: "Busca recetas de lentejas", "Pon en YouTube música de los 80",
"Busca en Wikipedia quién fue Nikola Tesla").

Gratis: solo abre la página de resultados en tu navegador.
"""

import webbrowser
from urllib.parse import quote_plus

from funcionalidades.base import funcionalidad

SITIOS = {
    "google": "https://www.google.com/search?q={}",
    "youtube": "https://www.youtube.com/results?search_query={}",
    "wikipedia": "https://es.wikipedia.org/w/index.php?search={}",
}


@funcionalidad(
    descripcion=(
        "Abre en el navegador una búsqueda en Google, YouTube o Wikipedia. Úsala cuando el "
        "usuario pida buscar algo en internet o poner algo en YouTube."
    ),
    parametros={
        "consulta": {"type": "string", "description": "Lo que hay que buscar."},
        "sitio": {"type": "string", "enum": list(SITIOS), "description": "Dónde buscar (por defecto google)."},
    },
    requeridos=["consulta"],
)
def buscar_en_internet(consulta="", sitio="google"):
    consulta = str(consulta).strip()
    if not consulta:
        return "Error: necesito saber qué buscar."
    sitio = sitio if sitio in SITIOS else "google"
    webbrowser.open(SITIOS[sitio].format(quote_plus(consulta)))
    return f"He buscado '{consulta}' en {sitio}."
