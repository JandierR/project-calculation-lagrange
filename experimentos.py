"""
experimentos.py  (Persona 3)

Automatiza los experimentos del proyecto:
  - Define las funciones de prueba f(x), sus límites [a, b] y el valor exacto
    de referencia (calculado a mano con la antiderivada, NO con librerías).
  - Ejecuta el método de Lagrange (lagrange_solver.py, Persona 1) variando el
    grado n del polinomio (n + 1 nodos, paso h = (b - a) / n).
  - Usa metricas_y_errores.py (Persona 2) para medir tiempo, iteraciones y
    errores.
  - Construye la tabla de resultados con las columnas que pide la consigna y la
    exporta a CSV (para los gráficos) y a Markdown (para pegar en el informe).

Contrato con los demás archivos:
  lagrange_integral(f, a, b, n, mostrar_pasos) -> (valor_aproximado, iteraciones)
  evaluar_metodo(funcion, v_exacto, *args, repeticiones=..., **kwargs) -> dict

Cada fila de la tabla (lista de diccionarios) tiene estas claves, que son las
que usa graficador.py (Persona 4):
  n, nodos, h, resultado, valor_exacto, error_absoluto, error_relativo_pct,
  tiempo_s, tiempo_ms, iteraciones
"""

import csv
import math
import os

from lagrange_solver import lagrange_integral
from metricas_y_errores import evaluar_metodo


# ---------------------------------------------------------------------------
# 1. Funciones de prueba
# ---------------------------------------------------------------------------
# Cada caso guarda la función, los límites y el valor exacto de la integral.
# El valor exacto se obtiene con el teorema fundamental del cálculo (parte 2):
#     integral de a a b de f(x) dx = F(b) - F(a)
# donde F es una antiderivada de f calculada a mano.
CASOS_DE_PRUEBA = {
    # Caso principal: es la misma función del ejemplo a mano del avance 1.
    # F(x) = ln(x + 1)  ->  ln(3) - ln(1) = ln(3) ≈ 1.0986122887
    "inversa": {
        "descripcion": "f(x) = 1/(x + 1) en [0, 2]",
        "f": lambda x: 1.0 / (x + 1.0),
        "a": 0.0,
        "b": 2.0,
        "exacto": math.log(3.0),
    },
    # F(x) = -cos(x)  ->  -cos(pi) + cos(0) = 2
    "seno": {
        "descripcion": "f(x) = sen(x) en [0, pi]",
        "f": math.sin,
        "a": 0.0,
        "b": math.pi,
        "exacto": 2.0,
    },
    # F(x) = e^x  ->  e - 1
    "exponencial": {
        "descripcion": "f(x) = e^x en [0, 1]",
        "f": math.exp,
        "a": 0.0,
        "b": 1.0,
        "exacto": math.e - 1.0,
    },
    # Función de Runge. F(x) = arctan(5x)/5  ->  2*arctan(5)/5
    # Sirve para mostrar la inestabilidad de Lagrange con nodos equiespaciados
    # cuando el grado es alto (fenómeno de Runge).
    "runge": {
        "descripcion": "f(x) = 1/(1 + 25x^2) en [-1, 1]",
        "f": lambda x: 1.0 / (1.0 + 25.0 * x * x),
        "a": -1.0,
        "b": 1.0,
        "exacto": 2.0 * math.atan(5.0) / 5.0,
    },
}

# Grados del polinomio que se prueban por defecto (n = número de subintervalos
# entre nodos; se usan n + 1 nodos).
GRADOS_POR_DEFECTO = list(range(1, 21))


def crear_funcion(expresion):
    """
    Convierte un texto como "x**2 + sin(x)" en una función de Python.

    Permite que el usuario cambie la función a integrar sin editar el código.
    Solo se permiten la variable x y las funciones del módulo math
    (sin, cos, exp, log, sqrt, pi, e, ...).
    """
    permitido = {nombre: getattr(math, nombre)
                 for nombre in dir(math) if not nombre.startswith("_")}
    permitido["__builtins__"] = {}
    codigo = compile(expresion, "<funcion>", "eval")

    def f(x):
        return eval(codigo, permitido, {"x": x})

    return f


# ---------------------------------------------------------------------------
# 2. Ejecución de los experimentos
# ---------------------------------------------------------------------------
def ejecutar_experimento(f, a, b, valor_exacto, n, repeticiones=20):
    """
    Corre el método una vez para un grado n y devuelve una fila de la tabla.

    El paso a paso del algoritmo se apaga (mostrar_pasos=False) porque escribir
    en pantalla tarda mucho más que el cálculo y distorsionaría el tiempo.
    Se repite varias veces y se usa el tiempo mínimo, que es la medida más
    estable cuando los tiempos son de microsegundos.
    """
    r = evaluar_metodo(lagrange_integral, valor_exacto, f, a, b, n,
                       mostrar_pasos=False, repeticiones=repeticiones)
    return {
        "n": n,
        "nodos": n + 1,
        "h": (b - a) / n if n > 0 else (b - a),
        "resultado": r["valor"],
        "valor_exacto": valor_exacto,
        "error_absoluto": r["error_absoluto"],
        "error_relativo_pct": r["error_relativo_pct"],
        "tiempo_s": r["tiempo_min_s"],
        "tiempo_ms": r["tiempo_min_s"] * 1000.0,
        "iteraciones": r["iteraciones"],
    }


def ejecutar_bateria(f, a, b, valor_exacto, grados=None, repeticiones=20,
                     mostrar_progreso=True):
    """
    Ejecuta el experimento para cada grado de la lista y devuelve la tabla
    completa (lista de filas).
    """
    if grados is None:
        grados = GRADOS_POR_DEFECTO

    tabla = []
    for n in grados:
        fila = ejecutar_experimento(f, a, b, valor_exacto, n, repeticiones)
        tabla.append(fila)
        if mostrar_progreso:
            print(f"  n = {n:>3}  ->  aprox = {fila['resultado']:.10f}   "
                  f"E_abs = {fila['error_absoluto']:.3e}")
    return tabla


# ---------------------------------------------------------------------------
# 3. Presentación y exportación de la tabla
# ---------------------------------------------------------------------------
ENCABEZADOS = [
    ("n", "n (grado)"),
    ("nodos", "Nodos"),
    ("h", "Paso h"),
    ("resultado", "Resultado numérico"),
    ("valor_exacto", "Valor exacto"),
    ("error_absoluto", "Error absoluto"),
    ("error_relativo_pct", "Error relativo (%)"),
    ("tiempo_ms", "Tiempo (ms)"),
    ("iteraciones", "Iteraciones"),
]


def _formatear(clave, valor):
    """Da formato legible a cada celda según la columna."""
    if valor is None:
        return "N/D"
    if clave in ("n", "nodos", "iteraciones"):
        return str(valor)
    if clave in ("resultado", "valor_exacto"):
        return f"{valor:.10f}"
    if clave == "h":
        return f"{valor:.6f}"
    if clave in ("error_absoluto", "error_relativo_pct"):
        return f"{valor:.6e}"
    if clave == "tiempo_ms":
        return f"{valor:.4f}"
    return str(valor)


def imprimir_tabla(tabla):
    """Muestra la tabla alineada en la consola."""
    anchos = []
    for clave, titulo in ENCABEZADOS:
        ancho = max(len(titulo), *(len(_formatear(clave, f[clave])) for f in tabla))
        anchos.append(ancho)

    linea = " | ".join(t.rjust(w) for (_, t), w in zip(ENCABEZADOS, anchos))
    print(linea)
    print("-" * len(linea))
    for fila in tabla:
        print(" | ".join(_formatear(c, fila[c]).rjust(w)
                         for (c, _), w in zip(ENCABEZADOS, anchos)))


def exportar_csv(tabla, ruta):
    """Guarda la tabla con valores sin redondear (para graficador.py)."""
    os.makedirs(os.path.dirname(ruta) or ".", exist_ok=True)
    with open(ruta, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(tabla[0].keys()))
        escritor.writeheader()
        escritor.writerows(tabla)
    return ruta


def exportar_markdown(tabla, ruta, titulo=""):
    """Guarda la tabla formateada en Markdown para copiarla al informe."""
    os.makedirs(os.path.dirname(ruta) or ".", exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as archivo:
        if titulo:
            archivo.write(f"**{titulo}**\n\n")
        archivo.write("| " + " | ".join(t for _, t in ENCABEZADOS) + " |\n")
        archivo.write("|" + "|".join(":-:" for _ in ENCABEZADOS) + "|\n")
        for fila in tabla:
            archivo.write("| " + " | ".join(_formatear(c, fila[c])
                                            for c, _ in ENCABEZADOS) + " |\n")
    return ruta


def leer_csv(ruta):
    """Lee una tabla exportada (útil para graficar sin volver a calcular)."""
    tabla = []
    with open(ruta, encoding="utf-8") as archivo:
        for fila in csv.DictReader(archivo):
            convertida = {}
            for clave, valor in fila.items():
                if valor in ("", "None"):
                    convertida[clave] = None
                elif clave in ("n", "nodos", "iteraciones"):
                    convertida[clave] = int(valor)
                else:
                    convertida[clave] = float(valor)
            tabla.append(convertida)
    return tabla


def resumen(tabla):
    """
    Datos clave para la discusión técnica: dónde el error es mínimo y desde qué
    grado empieza a crecer (inestabilidad).
    """
    mejor = min(tabla, key=lambda fila: fila["error_absoluto"])
    return {
        "mejor_n": mejor["n"],
        "mejor_error_absoluto": mejor["error_absoluto"],
        "tiempo_min_ms": tabla[0]["tiempo_ms"],
        "tiempo_max_ms": tabla[-1]["tiempo_ms"],
        "iteraciones_min": tabla[0]["iteraciones"],
        "iteraciones_max": tabla[-1]["iteraciones"],
    }


if __name__ == "__main__":
    caso = CASOS_DE_PRUEBA["inversa"]
    print(caso["descripcion"])
    t = ejecutar_bateria(caso["f"], caso["a"], caso["b"], caso["exacto"])
    print()
    imprimir_tabla(t)
