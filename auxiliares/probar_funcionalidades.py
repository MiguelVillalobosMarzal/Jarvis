"""
probar_funcionalidades.py - Prueba las funcionalidades SIN el modelo de lenguaje y SIN micrófono.

Sirve para comprobar que cada una funciona por sí sola antes de ver si el modelo sabe usarla
(regla de la guía: "cada tool funciona sin LLM").
Solo prueba las que no cambian nada importante: no apaga el ordenador ni toca el volumen.

Uso (con el venv activado, desde la carpeta principal del proyecto):
    python auxiliares/probar_funcionalidades.py
"""

import logging
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from audio import boca  # noqa: E402
from funcionalidades.registro import FUNCIONALIDADES, ejecutar_funcionalidad, usar_confirmacion  # noqa: E402


def main():
    logging.basicConfig(level=logging.INFO, format="   -> %(message)s", stream=sys.stdout)
    boca.activa = False  # que no hable durante las pruebas
    print(f"Funcionalidades registradas ({len(FUNCIONALIDADES)}): {', '.join(FUNCIONALIDADES)}\n")

    print("1) Hora y fecha")
    ejecutar_funcionalidad("hora_y_fecha")

    print("\n2) Calcular sin abrir nada")
    ejecutar_funcionalidad("calcular", {"operacion": "2 + 3 * 4"})

    print("\n3) Aplicación NO permitida (debe rechazarla)")
    ejecutar_funcionalidad("abrir_aplicacion", {"nombre": "powershell"})

    print("\n4) El tiempo (necesita internet)")
    ejecutar_funcionalidad("consultar_tiempo", {"ciudad": "Madrid"})

    print("\n5) Acción delicada: apagar. La confirmación responde NO -> no debe apagar")
    usar_confirmacion(lambda pregunta: (print(f"   Pregunta: {pregunta} -> NO"), False)[1])
    ejecutar_funcionalidad("apagar_ordenador", {"minutos": 10})

    print("\n6) Funcionalidad inexistente (debe dar un error controlado)")
    ejecutar_funcionalidad("borrar_todo")

    print("\n7) Datos mal formados (debe dar un error controlado)")
    ejecutar_funcionalidad("temporizador", {"minutos": "abc"})

    print("\n8) Memoria: no debe guardar secretos")
    ejecutar_funcionalidad("recordar", {"contenido": "Mi contraseña es 1234"})

    print("\nFin de las pruebas.")


if __name__ == "__main__":
    main()
