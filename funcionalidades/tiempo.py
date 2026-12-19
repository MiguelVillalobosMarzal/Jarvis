"""
FUNCIONALIDAD: EL TIEMPO

Qué hace Jarvis: decirte el tiempo que hace o que hará en una ciudad
(por ejemplo: "¿Qué tiempo hace en Sevilla?", "¿Va a llover mañana?").

Usa Open-Meteo (open-meteo.com): gratis, sin registrarse y sin clave.
Si no le dices la ciudad, usa CIUDAD_POR_DEFECTO de config.py o la que recuerde de ti.
"""

import requests

import config
from funcionalidades.base import funcionalidad

# Códigos del tiempo de Open-Meteo (estándar WMO) -> descripción en español
CODIGOS = {
    0: "despejado", 1: "casi despejado", 2: "parcialmente nublado", 3: "nublado",
    45: "niebla", 48: "niebla con escarcha", 51: "llovizna débil", 53: "llovizna",
    55: "llovizna intensa", 61: "lluvia débil", 63: "lluvia", 65: "lluvia fuerte",
    66: "lluvia helada", 67: "lluvia helada fuerte", 71: "nieve débil", 73: "nieve",
    75: "nieve fuerte", 77: "granizo fino", 80: "chubascos débiles", 81: "chubascos",
    82: "chubascos fuertes", 85: "chubascos de nieve", 86: "chubascos de nieve fuertes",
    95: "tormenta", 96: "tormenta con granizo", 99: "tormenta fuerte con granizo",
}
DIAS = {"hoy": 0, "mañana": 1, "pasado mañana": 2}


@funcionalidad(
    descripcion=(
        "Consulta el tiempo (temperatura, lluvia, cielo) de una ciudad para hoy, mañana o "
        "pasado mañana. Úsala cuando el usuario pregunte por el tiempo, la temperatura o si va a llover."
    ),
    parametros={
        "ciudad": {"type": "string", "description": "Ciudad. Vacía si el usuario no la dice."},
        "dia": {"type": "string", "enum": list(DIAS), "description": "Qué día (por defecto hoy)."},
    },
)
def consultar_tiempo(ciudad="", dia="hoy"):
    ciudad = str(ciudad).strip() or config.CIUDAD_POR_DEFECTO
    if not ciudad:
        return "No sé de qué ciudad. Pregúntale al usuario en qué ciudad está."

    lugares = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": ciudad, "count": 1, "language": "es"},
        timeout=10,
    ).json().get("results")
    if not lugares:
        return f"No encuentro la ciudad '{ciudad}'."
    lugar = lugares[0]

    datos = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": lugar["latitude"],
            "longitude": lugar["longitude"],
            "current": "temperature_2m,apparent_temperature,weather_code,wind_speed_10m",
            "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
            "timezone": "auto",
            "forecast_days": 3,
        },
        timeout=10,
    ).json()

    indice = DIAS.get(dia, 0)
    diario = datos["daily"]
    texto = (
        f"{lugar['name']} ({lugar.get('admin1', lugar.get('country', ''))}), {dia}: "
        f"{CODIGOS.get(diario['weather_code'][indice], 'tiempo variable')}, "
        f"mínima de {round(diario['temperature_2m_min'][indice])} y máxima de "
        f"{round(diario['temperature_2m_max'][indice])} grados, "
        f"probabilidad de lluvia del {diario['precipitation_probability_max'][indice]} %."
    )
    if indice == 0:
        ahora = datos["current"]
        texto += (
            f" Ahora mismo: {round(ahora['temperature_2m'])} grados "
            f"(sensación de {round(ahora['apparent_temperature'])}), "
            f"{CODIGOS.get(ahora['weather_code'], '')}, viento de {round(ahora['wind_speed_10m'])} km/h."
        )
    return texto
