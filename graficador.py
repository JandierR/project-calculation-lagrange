"""
graficador.py

Genera las gráficas requeridas para el análisis del método de integración
por interpolación de Lagrange (Persona 4):
  1. Error absoluto vs. Grado del polinomio / particiones (n)
  2. Tiempo de ejecución (ms) vs. Grado del polinomio / particiones (n)

Contrato con main.py:
  generar_graficos(tabla, carpeta, nombre, titulo) -> list[str]
"""

import os
import matplotlib.pyplot as plt


def _configurar_estilo():
    """Configura un estilo limpio y legible para el informe."""
    plt.rcParams.update({
        "font.size": 10,
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
        "axes.grid": True,
        "grid.linestyle": "--",
        "grid.alpha": 0.5,
        "figure.dpi": 150,
    })


def graficar_error_vs_particiones(tabla, ruta_salida, titulo=""):
    """
    Genera y guarda el gráfico de Error Absoluto vs. Grado n (particiones).
    Usa escala logarítmica en el eje Y para apreciar tanto la convergencia
    como la aparición de inestabilidad numérica (fenómeno de Runge).
    """
    grados = [fila["n"] for fila in tabla]
    errores = [fila["error_absoluto"] for fila in tabla]

    # Filtrar posibles ceros exactos para evitar problemas con escala logarítmica
    pares_validos = [(n, err) for n, err in zip(grados, errores) if err > 0]

    fig, ax = plt.subplots(figsize=(8, 4.8))

    if pares_validos:
        x_vals, y_vals = zip(*pares_validos)
        ax.semilogy(
            x_vals,
            y_vals,
            marker="o",
            markersize=5,
            linewidth=1.8,
            color="#1f77b4",
            label="Error absoluto $|V_{exacto} - V_{aprox}|$",
        )

        # Marcar el punto de mínimo error
        idx_min = min(range(len(y_vals)), key=lambda i: y_vals[i])
        n_mejor = x_vals[idx_min]
        err_mejor = y_vals[idx_min]
        ax.scatter([n_mejor], [err_mejor], color="#d62728", zorder=5, s=55)
        ax.annotate(
            f"Mínimo: n={n_mejor}\n({err_mejor:.2e})",
            xy=(n_mejor, err_mejor),
            xytext=(10, 12),
            textcoords="offset points",
            fontsize=8.5,
            bbox=dict(boxstyle="round,pad=0.3", fc="#fff8dc", ec="#d62728", lw=0.8),
            arrowprops=dict(arrowstyle="->", color="#d62728", lw=0.8),
        )
    else:
        ax.plot(grados, errores, marker="o", color="#1f77b4")

    subtitulo = f" — {titulo}" if titulo else ""
    ax.set_title(f"Error Absoluto vs. Grado del Polinomio (n){subtitulo}")
    ax.set_xlabel("Grado n (número de subintervalos / particiones)")
    ax.set_ylabel("Error absoluto (escala logarítmica)")
    ax.set_xticks(grados if len(grados) <= 25 else grados[::2])
    ax.legend(loc="best")

    fig.tight_layout()
    fig.savefig(ruta_salida, dpi=300)
    plt.close(fig)
    return ruta_salida


def graficar_tiempo_vs_particiones(tabla, ruta_salida, titulo=""):
    """
    Genera y guarda el gráfico de Tiempo de Ejecución (ms) vs. Grado n.
    Incluye un eje secundario opcional o anotación con el crecimiento de
    iteraciones para respaldar el análisis de complejidad O(n^3).
    """
    grados = [fila["n"] for fila in tabla]
    tiempos_ms = [fila["tiempo_ms"] for fila in tabla]

    fig, ax = plt.subplots(figsize=(8, 4.8))

    ax.plot(
        grados,
        tiempos_ms,
        marker="s",
        markersize=5,
        linewidth=1.8,
        color="#2ca02c",
        label="Tiempo mínimo de ejecución (ms)",
    )

    subtitulo = f" — {titulo}" if titulo else ""
    ax.set_title(f"Tiempo de Ejecución vs. Grado del Polinomio (n){subtitulo}")
    ax.set_xlabel("Grado n (número de subintervalos / particiones)")
    ax.set_ylabel("Tiempo de ejecución (ms)")
    ax.set_xticks(grados if len(grados) <= 25 else grados[::2])
    ax.set_ylim(bottom=0)
    ax.legend(loc="upper left")

    fig.tight_layout()
    fig.savefig(ruta_salida, dpi=300)
    plt.close(fig)
    return ruta_salida


def generar_graficos(tabla, carpeta="resultados", nombre="experimento", titulo=""):
    """
    Función principal invocada por main.py.
    Genera las dos gráficas obligatorias en alta resolución (300 DPI)
    y retorna la lista de rutas creadas.
    """
    if not tabla:
        return []

    os.makedirs(carpeta, exist_ok=True)
    _configurar_estilo()

    ruta_error = os.path.join(carpeta, f"grafico_error_{nombre}.png")
    ruta_tiempo = os.path.join(carpeta, f"grafico_tiempo_{nombre}.png")

    graficar_error_vs_particiones(tabla, ruta_error, titulo)
    graficar_tiempo_vs_particiones(tabla, ruta_tiempo, titulo)

    return [ruta_error, ruta_tiempo]


# ---------------------------------------------------------------------------
# Prueba independiente (permite al Integrante 4 probar sin ejecutar cálculos)
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    from experimentos import CASOS_DE_PRUEBA, ejecutar_bateria, leer_csv

    csv_ejemplo = os.path.join("resultados", "tabla_inversa.csv")
    if os.path.exists(csv_ejemplo):
        datos = leer_csv(csv_ejemplo)
        desc = CASOS_DE_PRUEBA["inversa"]["descripcion"]
    else:
        caso = CASOS_DE_PRUEBA["inversa"]
        desc = caso["descripcion"]
        datos = ejecutar_bateria(
            caso["f"], caso["a"], caso["b"], caso["exacto"], mostrar_progreso=False
        )

    rutas = generar_graficos(datos, carpeta="resultados", nombre="inversa", titulo=desc)
    for r in rutas:
        print(f"Generado: {r}")