"""
config.py - TODOS los ajustes de Jarvis en un solo sitio.

Si quieres cambiar algo (el modelo, la voz, la sensibilidad del micrófono...)
se cambia AQUÍ y no hace falta tocar el resto del código.
Las rutas se calculan a partir de esta carpeta, así que el proyecto se puede
mover a otro sitio sin romper nada.
"""

from pathlib import Path

# ── Carpetas ────────────────────────────────────────────────────────────────
CARPETA_PROYECTO = Path(__file__).resolve().parent
CARPETA_DATOS = CARPETA_PROYECTO / "datos"      # memoria, notas y registros (no se sube a GitHub)
CARPETA_DATOS.mkdir(exist_ok=True)

# ── Cerebro (modelo de lenguaje en Ollama, gratis y local) ─────────────────
OLLAMA_URL = "http://localhost:11434/api/chat"
MODELO = "qwen3:8b"            # el que mejor usa las funcionalidades en las pruebas (17/17). Otros: "qwen2.5:7b", "llama3.2"
RAZONAR = False                # modelos como qwen3 pueden "pensar" antes de contestar: más listo pero mucho más lento
MANTENER_CARGADO = "30m"       # cuánto tiempo deja Ollama el modelo en memoria tras usarlo (respuestas más rápidas)
TAMANO_CONTEXTO = 8192        # cuánto texto "ve" el modelo de golpe (instrucciones + funcionalidades + conversación).
                               # Ollama usa 4096 por defecto y se quedaba corto: recortaba las instrucciones.
TIMEOUT_SEGUNDOS = 120
MAX_MENSAJES_HISTORIAL = 20    # mensajes recientes que se le mandan (más = más lento)
MAX_RONDAS_FUNCIONALIDADES = 4 # veces seguidas que puede usar funcionalidades en una misma petición

# ── Oído (micrófono + Whisper) ─────────────────────────────────────────────
WHISPER_MODELO = "small"       # tiny / base / small / medium (más grande = más preciso y más lento)
SAMPLE_RATE = 16000
BLOQUE_SEGUNDOS = 0.5          # tamaño de cada "trocito" de audio
SEGUNDOS_SILENCIO_PARA_PARAR = 2.0   # cuánto silencio hace falta para entender que has terminado
MAX_SEGUNDOS_GRABACION = 30    # límite de seguridad
ESPERA_MAX_SEGUNDOS = 6        # si no empiezas a hablar en este tiempo, "no te ha oído"
UMBRAL_SILENCIO = 0.003        # medido con auxiliares/diagnostico_microfono.py

# ── Wake word ("Hey Jarvis") ───────────────────────────────────────────────
WAKEWORD_MODELO = "hey_jarvis"
WAKEWORD_UMBRAL = 0.3          # de 0 a 1. Súbelo si se activa solo; bájalo si no te oye (antes 0.5: había que hablar alto)
WAKEWORD_MOSTRAR_CASI = 0.1    # si la puntuación pasa de aquí sin llegar al umbral, se muestra "[Casi: 0.22]"

# ── Micrófono ──────────────────────────────────────────────────────────────
# None = el que Windows tenga como predeterminado. Para fijar uno, pon parte de su nombre,
# por ejemplo "Realtek" (así no cambia solo si se conectan los AirPods).
# Para ver los nombres: python -m sounddevice
MICROFONO = None

# ── Voz (boca) ─────────────────────────────────────────────────────────────
# "edge"  -> voces neuronales de Microsoft: muy naturales, gratis, necesitan internet.
# "piper" -> 100 % local y sin internet, más robótica.
# Si "edge" falla (por ejemplo, sin internet), Jarvis usa Piper automáticamente.
VOZ_MOTOR = "edge"
VOZ_EDGE = "es-ES-AlvaroNeural"   # otras: es-ES-ElviraNeural, es-ES-XimenaNeural (prueba auxiliares/probar_voces.py)
VOZ_EDGE_VELOCIDAD = "+8%"        # "+0%" normal, "+15%" más rápido, "-10%" más lento
PIPER_EXE = Path(r"C:\Users\villa\piper\piper.exe")
PIPER_MODELO = Path(r"C:\Users\villa\piper\es_ES-davefx-medium.onnx")

# ── Memoria ────────────────────────────────────────────────────────────────
RUTA_MEMORIA = CARPETA_DATOS / "memoria.db"
MAX_RECUERDOS_POR_RESPUESTA = 6   # recuerdos que se le pasan al modelo antes de cada respuesta

# ── Funcionalidades ────────────────────────────────────────────────────────
CIUDAD_POR_DEFECTO = ""           # para el tiempo; si está vacía, usa la que tenga en memoria o te la pregunta
RUTA_NOTAS = CARPETA_DATOS / "notas.txt"
RUTA_REGISTRO = CARPETA_DATOS / "jarvis.log"  # qué funcionalidades usó, con qué datos y cuánto tardó

# ── Frases de control ──────────────────────────────────────────────────────
FRASES_SALIR = ("salir", "salid", "exit", "quit", "apagate jarvis", "apágate jarvis")
FRASES_DORMIR = ("bye jarvis", "adios jarvis", "adiós jarvis", "hasta luego jarvis")
FALLOS_PARA_DORMIR = 2            # veces seguidas sin oírte antes de volver a la espera
