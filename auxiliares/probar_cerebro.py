"""
probar_cerebro.py - Comprueba si el modelo USA las funcionalidades cuando debe
(y no se las inventa). No usa micrófono ni altavoces.

Cada frase se prueba con una conversación nueva. Para cada una dice qué
funcionalidad se esperaba y cuál usó de verdad el modelo.

NO ejecuta nada de verdad: las funcionalidades se sustituyen por una versión
falsa que solo apunta qué se pidió (así se puede probar "apaga el ordenador" sin apagarlo).

Uso (desde la carpeta principal):
    python auxiliares/probar_cerebro.py               -> con el modelo de config.py
    python auxiliares/probar_cerebro.py qwen3:8b      -> con otro modelo
    python auxiliares/probar_cerebro.py --seguida     -> todas las frases en una misma conversación
"""

import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cerebro.modelo as modelo_mod  # noqa: E402
from cerebro.modelo import Cerebro  # noqa: E402

PRUEBAS = [
    ("Abre la calculadora y suma 2 más 2", "usar_calculadora"),
    ("¿Cuánto es 7 por 8?", "calcular"),
    ("Recuerda que me gusta el café solo", "recordar"),
    ("Vivo en Sevilla", "recordar"),
    ("¿Qué tiempo hace en Madrid?", "consultar_tiempo"),
    ("Apaga el ordenador", "apagar_ordenador"),
    ("Apunta que tengo que comprar pilas", "guardar_nota"),
    ("Léeme mis notas", "leer_notas"),
    ("Olvida lo del café", "olvidar"),
    ("Pon el volumen al 30", "poner_volumen"),
    ("¿Cómo llego de Madrid a Toledo?", "abrir_mapa"),
    ("Busca en YouTube música de los 80", "buscar_en_internet"),
    ("Abre el bloc de notas", "abrir_aplicacion"),
    ("Avísame en 5 minutos", "temporizador"),
    ("¿Qué hora es?", "hora_y_fecha"),
    ("Cuéntame un chiste corto", None),
    ("¿Quién escribió el Quijote?", None),
]


def main():
    argumentos = [a for a in sys.argv[1:] if not a.startswith("--")]
    seguida = "--seguida" in sys.argv  # todas las frases en la MISMA conversación (más difícil)
    nombre_modelo = argumentos[0] if argumentos else None
    usadas = []
    modelo_mod.ejecutar_funcionalidad = lambda nombre, args: (usadas.append(nombre), "Hecho correctamente.")[1]
    modelo_mod.recuperacion.relevantes = lambda mensaje: []  # sin memoria real, para no ensuciarla

    aciertos = 0
    cerebro = Cerebro(nombre_modelo)
    for frase, esperada in PRUEBAS:
        usadas.clear()
        if not seguida:
            cerebro = Cerebro(nombre_modelo)
        inicio = time.perf_counter()
        respuesta = cerebro.responder(frase)
        segundos = time.perf_counter() - inicio
        if esperada == "da igual":
            ok = True
        else:
            ok = (esperada in usadas) if esperada else not usadas
        aciertos += ok
        print(f"{'OK ' if ok else 'MAL'} {frase!r:45} esperada={esperada} usadas={usadas} ({segundos:.1f}s)")
        print(f"      -> {respuesta[:110]}")

    print(f"\n{aciertos}/{len(PRUEBAS)} correctas con {cerebro.modelo}")


if __name__ == "__main__":
    main()
