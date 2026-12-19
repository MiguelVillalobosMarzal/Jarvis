# Jarvis: proyecto personal

Asistente de voz construido paso a paso, **gratis** y casi todo en local: se despierta con "Hey Jarvis", entiende lo que dices, hace cosas en el ordenador, recuerda lo importante y contesta con una voz natural.

La documentación completa (diario de desarrollo, problemas y soluciones) está en `documentación/Proyecto_Jarvis_Documentacion.docx`.

## Cómo arrancarlo

- **Con doble clic:** `iniciador/iniciar_jarvis.bat` (voz) o `iniciador/iniciar_jarvis_texto.bat` (escribiendo).
- **Desde la terminal** (con el venv activado):
  ```bash
  python jarvis.py           # modo voz: "Hey Jarvis"
  python jarvis.py --texto   # modo texto, sin micrófono
  ```

Hace falta tener **Ollama** abierto con el modelo descargado: `ollama pull qwen3:8b`.

## Qué sabe hacer

| Pídele...                                   | Funcionalidad                        |
|---------------------------------------------|--------------------------------------|
| "Abre la calculadora y suma 2 más 2"        | abre la Calculadora y lo teclea      |
| "¿Cuánto es 15 por 3?"                      | calcula sin equivocarse              |
| "Abre Spotify / el bloc de notas..."        | abre aplicaciones de una lista permitida |
| "¿Cómo llego de Madrid a Toledo?"           | abre la ruta en Google Maps          |
| "Busca en YouTube música de los 80"         | búsqueda en Google, YouTube o Wikipedia |
| "¿Va a llover mañana en Sevilla?"           | el tiempo (Open-Meteo, gratis)       |
| "Pausa la música", "Pon el volumen al 40"   | música y volumen                     |
| "Avísame en 10 minutos"                     | temporizador                         |
| "Apunta que tengo que comprar pilas"        | notas                                |
| "Recuerda que soy alérgico al marisco"      | memoria a largo plazo                |
| "Apaga el ordenador en 5 minutos"           | **pide confirmación** antes          |

## Estructura

```
jarvis.py            ← el que se ejecuta (modo voz o --texto)
config.py            ← TODOS los ajustes (modelo, voz, micrófono...)
audio/               ← oído (Whisper), boca (voz) y wake word
cerebro/             ← el modelo de lenguaje (Ollama) y sus instrucciones
funcionalidades/     ← cada archivo es algo que Jarvis sabe hacer
memoria/             ← memoria a largo plazo (SQLite)
auxiliares/          ← pruebas y diagnósticos
iniciador/           ← lanzadores .bat
datos/               ← memoria, notas y registro (no se sube a GitHub)
documentación/       ← el Word con todo el proceso
```

## Instalar en otro ordenador

1. Python 3.12, Git y [Ollama](https://ollama.com/download). Luego `ollama pull qwen3:8b`.
2. `py -3.12 -m venv venv` y `venv\Scripts\activate`.
3. `pip install -r requirements.txt`.
4. Modelos del wake word: `python -c "import openwakeword; openwakeword.utils.download_models()"`.
5. Piper (voz sin internet): descargar `piper.exe` y la voz `es_ES-davefx-medium` y poner sus rutas en `config.py`.

## Pruebas

```bash
python auxiliares/probar_funcionalidades.py   # cada funcionalidad, sin modelo ni micrófono
python auxiliares/probar_cerebro.py --seguida # ¿usa el modelo las funcionalidades cuando debe?
python auxiliares/probar_voces.py             # muestras de voces para elegir
python -m memoria.almacen                     # ver qué recuerda Jarvis
```

## Hoja de ruta

- [x] Fase 0-1: setup y chat de texto con Ollama
- [x] Fase 2: oído (Whisper) con detección de silencio
- [x] Fase 3: voz (Edge con Piper de respaldo)
- [x] Fase 4: wake word "Hey Jarvis"
- [x] Fase 5: funcionalidades con confirmación para lo delicado
- [x] Fase 6: memoria persistente (SQLite)
- [ ] Fase 7: cerebro híbrido (local para lo sencillo, nube solo si compensa)
- [ ] Fase 8: arranque automático con Windows / portabilidad
- [ ] Fase 9: interfaz visual estilo HUD
