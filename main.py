"""
main.py  (Persona 3)

Punto de entrada del proyecto: integración numérica con polinomios de Lagrange.

Modos de uso
------------
1) Menú interactivo (ideal para el video):
       python main.py

2) Ver el algoritmo paso a paso para un grado n:
       python main.py pasos --caso inversa --n 2

3) Correr la batería de experimentos (tabla + CSV + Markdown + gráficos):
       python main.py experimentos --caso inversa --n-min 1 --n-max 20

4) Usar una función propia (se debe indicar el valor exacto, calculado a mano):
       python main.py experimentos --funcion "x**2" --a 0 --b 3 --exacto 9
       python main.py pasos --funcion "exp(-x**2)" --a 0 --b 1 --exacto 0.746824132812427 --n 4

Casos disponibles: inversa (por defecto), seno, exponencial, runge.
Los resultados se guardan en la carpeta resultados/.
"""

import argparse
import os

from experimentos import (
    CASOS_DE_PRUEBA,
    crear_funcion,
    ejecutar_bateria,
    exportar_csv,
    exportar_markdown,
    imprimir_tabla,
    resumen,
)
from lagrange_solver import lagrange_integral
from metricas_y_errores import calcular_errores, medir_ejecucion

CARPETA_RESULTADOS = "resultados"


# ---------------------------------------------------------------------------
# Configuración del problema (función, límites y valor exacto)
# ---------------------------------------------------------------------------
def obtener_problema(caso=None, funcion=None, a=None, b=None, exacto=None):
    """
    Devuelve (nombre, descripcion, f, a, b, exacto).

    Si se pasa --funcion se usa la expresión del usuario; si no, el caso
    predefinido. Los límites a y b pueden sobrescribir los del caso, pero en
    ese caso también hay que dar el valor exacto nuevo.
    """
    if funcion:
        if a is None or b is None or exacto is None:
            raise SystemExit("Con --funcion hay que indicar --a, --b y --exacto.")
        f = crear_funcion(funcion)
        return ("personalizada", f"f(x) = {funcion} en [{a}, {b}]",
                f, float(a), float(b), float(exacto))

    nombre = caso or "inversa"
    if nombre not in CASOS_DE_PRUEBA:
        raise SystemExit(f"Caso desconocido: {nombre}. "
                         f"Opciones: {', '.join(CASOS_DE_PRUEBA)}")
    c = CASOS_DE_PRUEBA[nombre]
    if (a is not None or b is not None) and exacto is None:
        raise SystemExit("Si cambia los límites de un caso, indique también --exacto.")
    return (nombre, c["descripcion"], c["f"],
            c["a"] if a is None else float(a),
            c["b"] if b is None else float(b),
            c["exacto"] if exacto is None else float(exacto))


# ---------------------------------------------------------------------------
# Modo 1: paso a paso
# ---------------------------------------------------------------------------
def modo_pasos(descripcion, f, a, b, exacto, n):
    """Muestra el algoritmo paso a paso y luego el resultado con sus errores."""
    print("=" * 70)
    print(f"Integración por Lagrange: {descripcion}, grado n = {n}")
    print("=" * 70)

    # Primera corrida: con el paso a paso visible.
    valor, iteraciones = lagrange_integral(f, a, b, n, mostrar_pasos=True)

    # Segunda corrida: sin imprimir, para medir el tiempo real del cálculo.
    medicion = medir_ejecucion(lagrange_integral, f, a, b, n,
                               mostrar_pasos=False, repeticiones=20)
    errores = calcular_errores(exacto, valor)

    print("-" * 70)
    print(f"Resultado numérico : {valor:.10f}")
    print(f"Valor exacto       : {exacto:.10f}")
    print(f"Error absoluto     : {errores['error_absoluto']:.6e}")
    rel = errores["error_relativo_pct"]
    print(f"Error relativo     : {rel:.6e} %" if rel is not None
          else "Error relativo     : no definido (valor exacto = 0)")
    print(f"Tiempo (mínimo)    : {medicion['tiempo_min_s'] * 1000:.4f} ms")
    print(f"Iteraciones        : {iteraciones}")


# ---------------------------------------------------------------------------
# Modo 2: batería de experimentos
# ---------------------------------------------------------------------------
def modo_experimentos(nombre, descripcion, f, a, b, exacto, grados,
                      repeticiones=20, graficar=True):
    """Ejecuta los experimentos, imprime la tabla y exporta los resultados."""
    print("=" * 70)
    print(f"Experimentos: {descripcion}")
    print(f"Grados: {grados[0]} a {grados[-1]}   Valor exacto: {exacto:.10f}")
    print("=" * 70)

    tabla = ejecutar_bateria(f, a, b, exacto, grados, repeticiones)
    print()
    imprimir_tabla(tabla)

    ruta_csv = exportar_csv(tabla, os.path.join(CARPETA_RESULTADOS, f"tabla_{nombre}.csv"))
    ruta_md = exportar_markdown(tabla, os.path.join(CARPETA_RESULTADOS, f"tabla_{nombre}.md"),
                                titulo=f"Resultados para {descripcion}")
    print(f"\nTabla guardada en: {ruta_csv} y {ruta_md}")

    datos = resumen(tabla)
    print(f"Menor error absoluto: {datos['mejor_error_absoluto']:.3e} con n = {datos['mejor_n']}")
    print(f"Tiempo: de {datos['tiempo_min_ms']:.4f} ms a {datos['tiempo_max_ms']:.4f} ms")
    print(f"Iteraciones: de {datos['iteraciones_min']} a {datos['iteraciones_max']}")

    if graficar:
        generar_graficos_si_existe(tabla, nombre, descripcion)
    return tabla


def generar_graficos_si_existe(tabla, nombre, descripcion):
    """
    Llama a graficador.py (Persona 4) si ya está en el repositorio.
    Contrato esperado:
        generar_graficos(tabla, carpeta, nombre, titulo) -> lista de rutas
    """
    try:
        from graficador import generar_graficos
    except ImportError:
        print("graficador.py todavía no está disponible; se omiten los gráficos.")
        return
    rutas = generar_graficos(tabla, CARPETA_RESULTADOS, nombre, descripcion)
    for ruta in rutas or []:
        print(f"Gráfico guardado en: {ruta}")


# ---------------------------------------------------------------------------
# Menú interactivo
# ---------------------------------------------------------------------------
def _pedir(texto, convertir=str, defecto=None):
    """Pide un dato por consola; Enter deja el valor por defecto."""
    sufijo = f" [{defecto}]" if defecto is not None else ""
    respuesta = input(f"{texto}{sufijo}: ").strip()
    if not respuesta:
        return defecto
    return convertir(respuesta)


def menu():
    opciones_casos = list(CASOS_DE_PRUEBA)
    while True:
        print("\n=== Integración numérica con polinomios de Lagrange ===")
        print("1. Ver el algoritmo paso a paso")
        print("2. Correr experimentos variando n")
        print("3. Salir")
        opcion = _pedir("Opción", defecto="1")
        if opcion == "3":
            break
        if opcion not in ("1", "2"):
            continue

        print("\nFunciones disponibles:")
        for i, clave in enumerate(opciones_casos, start=1):
            print(f"  {i}. {CASOS_DE_PRUEBA[clave]['descripcion']}")
        print(f"  {len(opciones_casos) + 1}. Escribir mi propia función")
        eleccion = _pedir("Función", int, 1)

        if eleccion == len(opciones_casos) + 1:
            problema = obtener_problema(
                funcion=_pedir("f(x) (ej. x**2 + sin(x))"),
                a=_pedir("Límite inferior a", float),
                b=_pedir("Límite superior b", float),
                exacto=_pedir("Valor exacto de la integral", float),
            )
        else:
            clave = opciones_casos[max(1, min(eleccion, len(opciones_casos))) - 1]
            problema = obtener_problema(caso=clave)
        nombre, descripcion, f, a, b, exacto = problema

        if opcion == "1":
            n = _pedir("Grado n del polinomio (n + 1 nodos)", int, 2)
            modo_pasos(descripcion, f, a, b, exacto, n)
        else:
            n_min = _pedir("n mínimo", int, 1)
            n_max = _pedir("n máximo", int, 20)
            modo_experimentos(nombre, descripcion, f, a, b, exacto,
                              list(range(n_min, n_max + 1)))


# ---------------------------------------------------------------------------
# Línea de comandos
# ---------------------------------------------------------------------------
def construir_parser():
    parser = argparse.ArgumentParser(
        description="Integración numérica con polinomios de Lagrange.")
    sub = parser.add_subparsers(dest="modo")

    def opciones_comunes(p):
        p.add_argument("--caso", choices=list(CASOS_DE_PRUEBA), default=None,
                       help="Función de prueba predefinida (por defecto: inversa).")
        p.add_argument("--funcion", help='Función propia, p. ej. "x**2 + sin(x)".')
        p.add_argument("--a", type=float, help="Límite inferior de integración.")
        p.add_argument("--b", type=float, help="Límite superior de integración.")
        p.add_argument("--exacto", type=float, help="Valor exacto de la integral.")

    p_pasos = sub.add_parser("pasos", help="Mostrar el algoritmo paso a paso.")
    opciones_comunes(p_pasos)
    p_pasos.add_argument("--n", type=int, default=2, help="Grado del polinomio.")

    p_exp = sub.add_parser("experimentos", help="Correr la batería de experimentos.")
    opciones_comunes(p_exp)
    p_exp.add_argument("--n-min", type=int, default=1)
    p_exp.add_argument("--n-max", type=int, default=20)
    p_exp.add_argument("--repeticiones", type=int, default=20,
                       help="Veces que se repite cada medición de tiempo.")
    p_exp.add_argument("--sin-graficos", action="store_true")
    p_exp.add_argument("--todos", action="store_true",
                       help="Correr todos los casos predefinidos.")
    return parser


def main():
    args = construir_parser().parse_args()

    if args.modo is None:
        menu()
        return

    if args.modo == "pasos":
        _, descripcion, f, a, b, exacto = obtener_problema(
            args.caso, args.funcion, args.a, args.b, args.exacto)
        modo_pasos(descripcion, f, a, b, exacto, args.n)
        return

    grados = list(range(args.n_min, args.n_max + 1))
    if args.todos:
        problemas = [obtener_problema(caso=c) for c in CASOS_DE_PRUEBA]
    else:
        problemas = [obtener_problema(args.caso, args.funcion,
                                      args.a, args.b, args.exacto)]
    for nombre, descripcion, f, a, b, exacto in problemas:
        modo_experimentos(nombre, descripcion, f, a, b, exacto, grados,
                          args.repeticiones, graficar=not args.sin_graficos)
        print()


if __name__ == "__main__":
    main()
