"""
almacen.py - Dónde y cómo se guardan los recuerdos de Jarvis.

Se usa SQLite: una base de datos que es un único archivo (datos/memoria.db), viene
incluida en Python y no hay que instalar nada. Cada recuerdo es una fila con:
    id          número único
    tipo        sobre_el_usuario / preferencia / persona / proyecto / otro
    contenido   el recuerdo en sí, en una frase ("Vive en Badajoz")
    creado      cuándo se guardó
    actualizado cuándo se cambió por última vez
    origen      de dónde viene (por ahora siempre "conversacion")
    confianza   de 0 a 1, lo seguro que está de que es verdad
    usos        cuántas veces se ha usado para responder

Reglas importantes (de la guía):
- Nunca se guardan secretos (contraseñas, tarjetas, IBAN...).
- Si el usuario dice "olvida esto", se borra de verdad.

Para ver lo que hay guardado:  python -m memoria.almacen
"""

import re
import sqlite3
import unicodedata
from datetime import datetime

import config

TIPOS = ("sobre_el_usuario", "preferencia", "persona", "proyecto", "otro")

# Si un recuerdo contiene algo de esto, no se guarda
PATRON_SECRETO = re.compile(
    r"contrase|password|clave|\bpin\b|tarjeta|\biban\b|\bcvv\b|token|\b(?:\d[ -]?){12,}\b",
    re.IGNORECASE,
)


def _ahora():
    return datetime.now().isoformat(timespec="seconds")


def _normalizar(texto):
    sin_tildes = unicodedata.normalize("NFD", texto.lower())
    sin_tildes = "".join(c for c in sin_tildes if unicodedata.category(c) != "Mn")
    return re.sub(r"[^\w\s]", "", sin_tildes).strip()


def _conexion():
    conexion = sqlite3.connect(config.RUTA_MEMORIA)
    conexion.row_factory = sqlite3.Row
    conexion.execute(
        """CREATE TABLE IF NOT EXISTS recuerdos (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            tipo        TEXT NOT NULL,
            contenido   TEXT NOT NULL,
            creado      TEXT NOT NULL,
            actualizado TEXT NOT NULL,
            origen      TEXT NOT NULL DEFAULT 'conversacion',
            confianza   REAL NOT NULL DEFAULT 0.9,
            usos        INTEGER NOT NULL DEFAULT 0
        )"""
    )
    return conexion


def guardar(contenido, tipo="otro", origen="conversacion", confianza=0.9):
    """Guarda un recuerdo. Devuelve un texto explicando qué ha pasado."""
    contenido = str(contenido).strip()
    if not contenido:
        return "No hay nada que recordar."
    if PATRON_SECRETO.search(contenido):
        return "No guardo contraseñas, claves, tarjetas ni datos bancarios. No lo he recordado."
    if tipo not in TIPOS:
        tipo = "otro"

    with _conexion() as conexion:
        for fila in conexion.execute("SELECT id, contenido FROM recuerdos"):
            if _normalizar(fila["contenido"]) == _normalizar(contenido):
                conexion.execute(
                    "UPDATE recuerdos SET actualizado = ? WHERE id = ?", (_ahora(), fila["id"])
                )
                return "Eso ya lo tenía guardado."
        conexion.execute(
            "INSERT INTO recuerdos (tipo, contenido, creado, actualizado, origen, confianza) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (tipo, contenido, _ahora(), _ahora(), origen, confianza),
        )
    return f"Guardado en memoria: {contenido}"


def todos():
    """Lista de todos los recuerdos (cada uno es un diccionario)."""
    with _conexion() as conexion:
        filas = conexion.execute("SELECT * FROM recuerdos ORDER BY actualizado DESC").fetchall()
    return [dict(f) for f in filas]


def buscar(texto):
    """Recuerdos que contienen alguna palabra del texto (ignorando tildes y mayúsculas)."""
    palabras = [p for p in _normalizar(texto).split() if len(p) > 2]
    if not palabras:
        return []
    return [r for r in todos() if any(p in _normalizar(r["contenido"]) for p in palabras)]


def actualizar(id_recuerdo, contenido):
    with _conexion() as conexion:
        conexion.execute(
            "UPDATE recuerdos SET contenido = ?, actualizado = ? WHERE id = ?",
            (contenido, _ahora(), id_recuerdo),
        )


def borrar(ids):
    """Borra de verdad los recuerdos con esos id. Devuelve cuántos ha borrado."""
    ids = list(ids)
    if not ids:
        return 0
    with _conexion() as conexion:
        marcas = ",".join("?" * len(ids))
        return conexion.execute(f"DELETE FROM recuerdos WHERE id IN ({marcas})", ids).rowcount


def marcar_usados(ids):
    ids = list(ids)
    if not ids:
        return
    with _conexion() as conexion:
        marcas = ",".join("?" * len(ids))
        conexion.execute(f"UPDATE recuerdos SET usos = usos + 1 WHERE id IN ({marcas})", ids)


if __name__ == "__main__":
    recuerdos = todos()
    print(f"{len(recuerdos)} recuerdos en {config.RUTA_MEMORIA}\n")
    for r in recuerdos:
        print(f"#{r['id']:<3} [{r['tipo']}] {r['contenido']}  (usado {r['usos']} veces, {r['actualizado']})")
