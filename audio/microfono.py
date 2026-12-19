"""
microfono.py - Qué micrófono usa Jarvis (lo comparten el oído y el wake word).

Se elige en config.py (MICROFONO). Con None usa el predeterminado de Windows.
"""

import sounddevice as sd

import config


def dispositivo():
    """Número del micrófono a usar (o None para el predeterminado de Windows)."""
    if config.MICROFONO is None:
        return None
    if isinstance(config.MICROFONO, int):
        return config.MICROFONO
    for i, d in enumerate(sd.query_devices()):
        if d["max_input_channels"] > 0 and str(config.MICROFONO).lower() in d["name"].lower():
            return i
    print(f"[Micrófono] No encuentro ninguno que se llame '{config.MICROFONO}'. Uso el predeterminado.")
    return None


def nombre():
    return sd.query_devices(dispositivo(), kind="input")["name"]
