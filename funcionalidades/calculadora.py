"""
FUNCIONALIDAD: USAR LA CALCULADORA DE WINDOWS

Qué hace Jarvis: abre la Calculadora y ESCRIBE la operación en ella, como si la
tecleases tú, para que veas el resultado en pantalla
(por ejemplo: "Abre la calculadora y suma 2 más 2", "Calcula 15 por 3 en la calculadora").

Problema que resuelve: antes, al pedirle "abre la calculadora y suma 2 más 2",
el modelo abría la calculadora y hacía la cuenta de cabeza. Ahora hay una
funcionalidad específica que hace las dos cosas.

Cómo "teclea": el script calculadora.ps1 usa UI Automation (la tecnología de
accesibilidad de Windows) para pulsar los botones de la Calculadora uno a uno, y
devuelve lo que muestra su pantalla. Solo se permiten números y + - * / ( ) ,
así que no se puede colar ningún otro comando.
"""

import ast
import operator
import re
import subprocess
from pathlib import Path

from funcionalidades.base import funcionalidad

PERMITIDOS = re.compile(r"^[0-9+\-*/().\s]+$")

# Palabras que el modelo (o tú) podría usar en vez de símbolos
PALABRAS = [
    (r"dividido entre|dividido por|entre", "/"),
    (r"multiplicado por|por|x|×", "*"),
    (r"más|mas", "+"),
    (r"menos", "-"),
    (r"÷|:", "/"),
]

_OPERADORES = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.USub: operator.neg, ast.UAdd: operator.pos,
}


def normalizar(operacion):
    """'2 más 2' -> '2+2' ; '3,5 x 2' -> '3.5*2'."""
    texto = str(operacion).lower().strip().rstrip("=")
    texto = re.sub(r"(\d),(\d)", r"\1.\2", texto)  # coma decimal española
    for patron, simbolo in PALABRAS:
        texto = re.sub(rf"(?<![a-z]){patron}(?![a-z])", simbolo, texto)
    return re.sub(r"\s+", "", texto)


def evaluar(operacion):
    """Calcula la operación de forma segura (sin eval: solo números y + - * /)."""
    def calcular(nodo):
        if isinstance(nodo, ast.Expression):
            return calcular(nodo.body)
        if isinstance(nodo, ast.Constant) and isinstance(nodo.value, (int, float)):
            return nodo.value
        if isinstance(nodo, ast.BinOp) and type(nodo.op) in _OPERADORES:
            return _OPERADORES[type(nodo.op)](calcular(nodo.left), calcular(nodo.right))
        if isinstance(nodo, ast.UnaryOp) and type(nodo.op) in _OPERADORES:
            return _OPERADORES[type(nodo.op)](calcular(nodo.operand))
        raise ValueError("operación no permitida")

    resultado = calcular(ast.parse(operacion, mode="eval"))
    if isinstance(resultado, float) and resultado.is_integer():
        resultado = int(resultado)
    if isinstance(resultado, float):
        resultado = round(resultado, 6)
    return str(resultado).replace(".", ",")


SCRIPT = Path(__file__).with_name("calculadora.ps1")

# Cada símbolo -> identificador del botón en la Calculadora de Windows
BOTONES = {
    **{str(n): f"num{n}Button" for n in range(10)},
    "+": "plusButton", "-": "minusButton", "*": "multiplyButton", "/": "divideButton",
    ".": "decimalSeparatorButton", "(": "openParenthesisButton", ")": "closeParenthesisButton",
}


def escribir_en_calculadora(operacion):
    """Abre la Calculadora y pulsa sus botones. Devuelve lo que muestra su pantalla (o None)."""
    botones = " ".join(BOTONES[c] for c in operacion) + " equalButton"
    orden = ["powershell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
             "-File", str(SCRIPT), "-Botones", botones]
    # El modo Estándar no tiene paréntesis y calcula de izquierda a derecha (2+3*4 = 20).
    # Si la cuenta mezcla sumas/restas con multiplicaciones/divisiones, o lleva
    # paréntesis, se pasa a modo Científica, que sí respeta el orden de las operaciones.
    if "(" in operacion or (re.search(r"[*/]", operacion) and re.search(r"\d[+\-]", operacion)):
        orden.append("-Cientifica")
    subprocess.Popen(["calc.exe"])
    try:
        proceso = subprocess.run(
            orden,
            capture_output=True, text=True, timeout=30,
        )
    except subprocess.TimeoutExpired:
        return None
    if proceso.returncode != 0:
        return None
    return proceso.stdout.strip() or None


@funcionalidad(
    descripcion=(
        "Hace una cuenta y devuelve el resultado exacto, sin abrir ninguna aplicación. Úsala "
        "SIEMPRE que el usuario pregunte una cuenta ('cuánto es 7 por 8') y no mencione la "
        "calculadora. No hagas las cuentas de cabeza: te puedes equivocar."
    ),
    parametros={
        "operacion": {"type": "string", "description": "La operación con números y + - * / ( ). Ejemplo: '7*8'."}
    },
    requeridos=["operacion"],
)
def calcular(operacion=""):
    op = normalizar(operacion)
    if not op or not PERMITIDOS.match(op):
        return f"Error: '{operacion}' no es una operación que sepa calcular."
    try:
        return f"{op} = {evaluar(op)}"
    except ZeroDivisionError:
        return "No se puede dividir entre cero."
    except Exception:
        return f"Error: no entiendo la operación '{operacion}'."


@funcionalidad(
    descripcion=(
        "Abre la Calculadora de Windows y escribe en ella una operación para que el "
        "usuario vea el resultado en pantalla. Úsala SIEMPRE que el usuario mencione la "
        "calculadora junto con una cuenta (por ejemplo 'abre la calculadora y suma 2 más 2'). "
        "No hagas tú la cuenta en ese caso: usa esta funcionalidad."
    ),
    parametros={
        "operacion": {
            "type": "string",
            "description": "La operación con números y símbolos + - * / ( ). Ejemplo: '2+2' o '(15*3)/2'.",
        }
    },
    requeridos=["operacion"],
)
def usar_calculadora(operacion=""):
    op = normalizar(operacion)
    if not op or not PERMITIDOS.match(op):
        return f"Error: '{operacion}' no es una operación que pueda escribir en la calculadora."
    try:
        resultado = evaluar(op)
    except ZeroDivisionError:
        resultado = "error (división entre cero)"
    except Exception:
        return f"Error: no entiendo la operación '{operacion}'."

    pantalla = escribir_en_calculadora(op)
    if pantalla:
        return f"He abierto la calculadora y he escrito {op}. {pantalla}. El resultado es {resultado}."
    return (
        f"He abierto la calculadora pero no he podido escribir en ella. "
        f"El resultado de {op} es {resultado}."
    )
