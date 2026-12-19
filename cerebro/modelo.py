"""
modelo.py - Hablar con el modelo de lenguaje (Ollama) y dejarle usar funcionalidades.

Qué pasa cada vez que le dices algo a Jarvis:
1. Se buscan en la memoria los recuerdos relevantes para lo que has dicho.
2. Se le manda al modelo: instrucciones + recuerdos + últimos mensajes + lista de funcionalidades.
3. Si el modelo pide usar una funcionalidad, se ejecuta NUESTRO código (registro.py),
   se le devuelve el resultado y se le vuelve a preguntar.
4. Cuando contesta con texto normal, esa es la respuesta.

El historial de la conversación vive aquí (self.historial) mientras Jarvis esté abierto.
"""

import json
import logging
import re

import requests

import config
from cerebro.prompts import instrucciones
from funcionalidades.registro import definiciones, ejecutar_funcionalidad
from memoria import recuperacion

registro = logging.getLogger("jarvis.cerebro")

# Frases con las que el modelo dice que ha HECHO algo ("he apuntado", "recordado", "se apagará"...)
AFIRMA_ACCION = re.compile(
    r"\b(he|has|ha|hemos|est[aá]n?|queda|quedan?)\s+(sido\s+)?"
    r"(apuntad|anotad|guardad|abiert|buscad|puest|borrad|olvidad|recordad|apagad|programad|"
    r"bloquead|cancelad|subid|bajad|silenciad|pausad)\w*"
    r"|\b(recordado|apuntado|anotado|guardado|olvidado|borrado|silenciado|programado)\b"
    r"|\bse (apagar|reiniciar|abrir)[aá]\b|\bte avisar[eé]\b|\bya (s[eé]|recuerdo|lo tengo)\b",
    re.IGNORECASE,
)

# Coletillas que el modelo añade aunque se le pida que no (se quitan por código)
COLETILLA = re.compile(
    r"\s*¿\s*(necesitas?|quieres|hay|puedo|te puedo|en qu[eé]) [^?]{0,40}(algo m[aá]s|ayudar)[^?]*\?\s*$",
    re.IGNORECASE,
)

CORRECCION = (
    "ATENCIÓN: en tu última respuesta has dicho que has hecho algo, pero NO has usado ninguna "
    "funcionalidad, así que en realidad no se ha hecho nada. Si el usuario ha pedido una acción, "
    "usa AHORA la funcionalidad adecuada. Si no ha pedido ninguna acción, responde sin decir que has hecho nada."
)


class Cerebro:
    def __init__(self, modelo=None):
        self.modelo = modelo or config.MODELO
        self.historial = []  # solo mensajes de la conversación (las instrucciones se añaden en cada petición)

    def _recortar_historial(self):
        """Se queda con los últimos mensajes, empezando siempre en un mensaje tuyo."""
        if len(self.historial) <= config.MAX_MENSAJES_HISTORIAL:
            return
        recorte = self.historial[-config.MAX_MENSAJES_HISTORIAL:]
        while recorte and recorte[0]["role"] != "user":
            recorte.pop(0)
        self.historial = recorte

    def _preguntar(self, sistema):
        respuesta = requests.post(
            config.OLLAMA_URL,
            json={
                "model": self.modelo,
                "messages": [{"role": "system", "content": sistema}] + self.historial,
                "tools": definiciones(),
                "stream": False,
                "keep_alive": config.MANTENER_CARGADO,
                "think": config.RAZONAR,
                "options": {"temperature": 0.4, "num_ctx": config.TAMANO_CONTEXTO},
            },
            timeout=config.TIMEOUT_SEGUNDOS,
        )
        respuesta.raise_for_status()
        return respuesta.json()["message"]

    def responder(self, mensaje):
        """Devuelve la respuesta de Jarvis a tu mensaje (texto)."""
        elegidos = recuperacion.relevantes(mensaje)
        for recuerdo, motivo in elegidos:
            registro.info("Recuerdo usado: '%s' (%s)", recuerdo["contenido"], motivo)
        sistema = instrucciones(recuperacion.texto_para_el_modelo(elegidos))

        largo_antes = len(self.historial)
        self.historial.append({"role": "user", "content": mensaje})

        uso_funcionalidades = False
        ya_corregido = False
        try:
            for _ in range(config.MAX_RONDAS_FUNCIONALIDADES + 2):
                respuesta = self._preguntar(sistema)

                llamadas = respuesta.get("tool_calls")
                if not llamadas:
                    texto = (respuesta.get("content") or "").strip()

                    # Verificador de honestidad: dice que ha hecho algo sin haber usado nada
                    if not uso_funcionalidades and not ya_corregido and AFIRMA_ACCION.search(texto):
                        registro.warning("Afirma una acción sin hacerla ('%s'). Se le corrige.", texto[:80])
                        ya_corregido = True
                        self.historial.append({"role": "system", "content": CORRECCION})
                        continue
                    # Respuesta vacía sin haber hecho nada: se le vuelve a preguntar una vez
                    if not texto and not uso_funcionalidades and not ya_corregido:
                        registro.warning("Respuesta vacía. Se le vuelve a preguntar.")
                        ya_corregido = True
                        continue

                    self.historial = [m for m in self.historial if m.get("content") != CORRECCION]
                    texto = COLETILLA.sub("", texto).strip()
                    respuesta["content"] = texto
                    self.historial.append(respuesta)
                    self._recortar_historial()
                    return texto or "Hecho."

                uso_funcionalidades = True
                self.historial.append(respuesta)

                for llamada in llamadas:
                    funcion = llamada["function"]
                    argumentos = funcion.get("arguments")
                    if isinstance(argumentos, str):
                        try:
                            argumentos = json.loads(argumentos)
                        except ValueError:
                            argumentos = {}
                    resultado = ejecutar_funcionalidad(funcion["name"], argumentos)
                    self.historial.append(
                        {"role": "tool", "tool_name": funcion["name"], "content": resultado}
                    )
        except Exception:
            del self.historial[largo_antes:]  # deshace este turno para no dejar el historial a medias
            raise

        self.historial = [m for m in self.historial if m.get("content") != CORRECCION]
        self._recortar_historial()
        return "Me he liado usando mis funcionalidades. ¿Puedes repetírmelo?"
