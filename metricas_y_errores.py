"""
metricas_y_errores.py  (Persona 2)

Funciones para:
  - Calcular el error absoluto y el error relativo (%) respecto al valor exacto.
  - Medir el tiempo de ejecución con time.perf_counter(), sin contar los print()
    del algoritmo.
  - Obtener la cantidad de iteraciones reportada por el algoritmo de la Persona 1.

Contrato con lagrange_solver.py (Persona 1):
  La función del método puede devolver cualquiera de estas formas:
    1) un número                          -> valor aproximado (iteraciones = None)
    2) una tupla (valor, iteraciones)
    3) un diccionario {"valor": ..., "iteraciones": ...}
"""

import io
import time
from contextlib import redirect_stdout


# ---------------------------------------------------------------------------
# Errores
# ---------------------------------------------------------------------------
def error_absoluto(v_exacto, v_aprox):
    """E_abs = |V_exacto - V_aprox|"""
    return abs(v_exacto - v_aprox)


def error_relativo(v_exacto, v_aprox):
    """
    E_rel (%) = E_abs / |V_exacto| * 100
    Si V_exacto == 0 el error relativo no está definido y se devuelve None.
    """
    if v_exacto == 0:
        return None
    return error_absoluto(v_exacto, v_aprox) / abs(v_exacto) * 100


def calcular_errores(v_exacto, v_aprox):
    """Devuelve ambos errores en un diccionario."""
    return {
        "error_absoluto": error_absoluto(v_exacto, v_aprox),
        "error_relativo_pct": error_relativo(v_exacto, v_aprox),
    }


# ---------------------------------------------------------------------------
# Cronómetro de alta precisión
# ---------------------------------------------------------------------------
class Cronometro:
    """
    Cronómetro basado en time.perf_counter().
    Uso:
        with Cronometro() as c:
            ...codigo a medir...
        print(c.tiempo)   # segundos
    """

    def __enter__(self):
        self._inicio = time.perf_counter()
        return self

    def __exit__(self, *exc):
        self.tiempo = time.perf_counter() - self._inicio
        return False


class _SalidaNula(io.TextIOBase):
    """Descarta todo lo que se escribe (evita el costo de dibujar en pantalla)."""

    def write(self, texto):
        return len(texto)


def _normalizar_resultado(resultado):
    """Separa (valor, iteraciones) según el formato devuelto por el algoritmo."""
    if isinstance(resultado, dict):
        return resultado.get("valor"), resultado.get("iteraciones")
    if isinstance(resultado, tuple) and len(resultado) == 2:
        return resultado
    return resultado, None


def medir_ejecucion(funcion, *args, repeticiones=1, silenciar_salida=True, **kwargs):
    """
    Ejecuta funcion(*args, **kwargs) y mide su tiempo con perf_counter().

    - Los print() del algoritmo se descartan durante la medición, de modo que el
      tiempo medido corresponde al cálculo y no a la escritura en pantalla.
    - repeticiones > 1 ejecuta varias veces y reporta promedio y mínimo
      (útil porque con pocos subintervalos el tiempo es muy pequeño).

    Devuelve un diccionario con:
      valor, iteraciones, tiempo_promedio_s, tiempo_min_s, repeticiones
    """
    tiempos = []
    resultado = None

    for _ in range(repeticiones):
        if silenciar_salida:
            with redirect_stdout(_SalidaNula()):
                with Cronometro() as c:
                    resultado = funcion(*args, **kwargs)
        else:
            with Cronometro() as c:
                resultado = funcion(*args, **kwargs)
        tiempos.append(c.tiempo)

    valor, iteraciones = _normalizar_resultado(resultado)
    return {
        "valor": valor,
        "iteraciones": iteraciones,
        "tiempo_promedio_s": sum(tiempos) / len(tiempos),
        "tiempo_min_s": min(tiempos),
        "repeticiones": repeticiones,
    }


def evaluar_metodo(funcion, v_exacto, *args, repeticiones=1, **kwargs):
    """
    Función de conveniencia para la Persona 3: mide el tiempo, obtiene las
    iteraciones y calcula ambos errores en una sola llamada.

    Devuelve: valor, valor_exacto, error_absoluto, error_relativo_pct,
              tiempo_promedio_s, tiempo_min_s, iteraciones, repeticiones
    """
    medicion = medir_ejecucion(funcion, *args, repeticiones=repeticiones, **kwargs)
    errores = calcular_errores(v_exacto, medicion["valor"])
    return {
        "valor": medicion["valor"],
        "valor_exacto": v_exacto,
        **errores,
        "tiempo_promedio_s": medicion["tiempo_promedio_s"],
        "tiempo_min_s": medicion["tiempo_min_s"],
        "iteraciones": medicion["iteraciones"],
        "repeticiones": medicion["repeticiones"],
    }


# ---------------------------------------------------------------------------
# Prueba rápida (solo se ejecuta si corren este archivo directamente)
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    def algoritmo_de_prueba(n):
        total = 0.0
        for i in range(n):
            total += 1.0 / (i + 1) ** 2
            print(f"paso {i}")  # este print NO se cuenta en el tiempo
        return total, n

    r = evaluar_metodo(algoritmo_de_prueba, 1.6449340668, 1000, repeticiones=5)
    for clave, valor in r.items():
        print(f"{clave}: {valor}")
