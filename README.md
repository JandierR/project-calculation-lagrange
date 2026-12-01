# project-calculation-lagrange

Integración numérica con polinomios de interpolación de Lagrange, programada desde cero en Python
(sin `scipy.integrate` ni `scipy.interpolate`).

## Archivos

| Archivo | Responsable | Qué hace |
|---|---|---|
| `lagrange_solver.py` | Persona 1 | `lagrange_integral(f, a, b, n, mostrar_pasos)` → `(valor, iteraciones)` |
| `metricas_y_errores.py` | Persona 2 | Error absoluto/relativo, cronómetro con `perf_counter`, `evaluar_metodo(...)` |
| `experimentos.py` | Persona 3 | Funciones de prueba con valor exacto, batería de experimentos, tabla CSV/Markdown |
| `main.py` | Persona 3 | Menú interactivo y línea de comandos |
| `graficador.py` | Persona 4 | Gráficos error vs. particiones y tiempo vs. particiones |

## Cómo ejecutar

```bash
python main.py                                   # menú interactivo (para el video)
python main.py pasos --caso inversa --n 2        # algoritmo paso a paso + errores
python main.py experimentos --n-min 1 --n-max 20 # tabla + resultados/tabla_inversa.csv y .md
python main.py experimentos --todos              # corre los 4 casos de prueba
python main.py experimentos --funcion "x**2" --a 0 --b 3 --exacto 9
```

Casos: `inversa` (1/(x+1) en [0,2], exacto ln 3, mismo ejemplo del avance 1), `seno`, `exponencial`, `runge`.

## Contrato para `graficador.py` (Persona 4)

`main.py` llama, si existe:

```python
generar_graficos(tabla, carpeta, nombre, titulo) -> list[str]  # rutas de las imágenes
```

`tabla` es una lista de diccionarios con las claves
`n, nodos, h, resultado, valor_exacto, error_absoluto, error_relativo_pct, tiempo_s, tiempo_ms, iteraciones`.
También se puede leer desde `resultados/tabla_<caso>.csv` con `experimentos.leer_csv(ruta)`.
Sugerencia: usar escala logarítmica en el eje Y del gráfico de error.
