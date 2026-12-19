"""
FUNCIONALIDAD: ABRIR APLICACIONES

Qué hace Jarvis: abrir programas del ordenador cuando se lo pides
(por ejemplo: "Abre el bloc de notas", "Abre Spotify", "Abre la configuración").

SEGURIDAD: Jarvis solo puede abrir lo que aparece en APLICACIONES_PERMITIDAS.
Para permitir una aplicación nueva, añade una línea a ese diccionario.
Si una aplicación no está instalada, Jarvis lo dirá en vez de fallar.

Nota: para hacer cuentas en la calculadora existe una funcionalidad aparte
(calculadora.py), que además escribe la operación.
"""

import os
import subprocess

from funcionalidades.base import funcionalidad

# nombre que entiende Jarvis -> qué se ejecuta
#   lista  -> un programa (sin "shell": no se puede colar ningún comando extra)
#   texto  -> una dirección web o un enlace de Windows (ms-settings:, spotify:...)
APLICACIONES_PERMITIDAS = {
    "calculadora": ["calc.exe"],
    "bloc de notas": ["notepad.exe"],
    "explorador de archivos": ["explorer.exe"],
    "paint": ["mspaint.exe"],
    "administrador de tareas": ["taskmgr.exe"],
    "configuracion": "ms-settings:",
    "navegador": "https://www.google.com",
    "spotify": "spotify:",
    "word": "winword",
    "excel": "excel",
    "visual studio code": os.path.expandvars(r"%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe"),
    "correo": "https://mail.google.com",
    "youtube": "https://www.youtube.com",
}


@funcionalidad(
    descripcion=(
        "Abre una aplicación del ordenador de la lista permitida. Úsala solo cuando el "
        "usuario pida abrir un programa. Si además quiere hacer una cuenta en la "
        "calculadora, usa 'usar_calculadora' en su lugar."
    ),
    parametros={
        "nombre": {
            "type": "string",
            "enum": list(APLICACIONES_PERMITIDAS),
            "description": "Nombre de la aplicación que se quiere abrir.",
        }
    },
    requeridos=["nombre"],
)
def abrir_aplicacion(nombre=""):
    clave = str(nombre).lower().strip().replace("ó", "o")
    destino = APLICACIONES_PERMITIDAS.get(clave)

    if destino is None:
        permitidas = ", ".join(APLICACIONES_PERMITIDAS)
        return f"No tengo permiso para abrir '{nombre}'. Solo puedo abrir: {permitidas}."

    try:
        if isinstance(destino, list):
            subprocess.Popen(destino)
        else:
            os.startfile(destino)  # Windows decide con qué programa abrirlo
    except Exception as e:
        return f"No he podido abrir {clave} (puede que no esté instalado): {e}"

    return f"He abierto {clave}."
