"""Integración numérica mediante interpolación global de Lagrange."""


def lagrange_integral(f, a, b, n, mostrar_pasos=False):
    """Aproxima la integral de ``f`` en ``[a, b]`` con un polinomio de grado n.

    Se generan ``n + 1`` nodos equiespaciados en el intervalo. En cada nodo
    se construye su polinomio base de Lagrange, se integra ese polinomio
    término a término y se pondera por el valor de ``f`` en el nodo.

    Args:
        f: Función real evaluable en los nodos de interpolación.
        a: Límite inferior de integración.
        b: Límite superior de integración.
        n: Grado entero no negativo del polinomio interpolador.
        mostrar_pasos: Si es True, imprime nodos, bases y áreas parciales.

    Returns:
        Una tupla ``(valor_aproximado, iteraciones)``. El conteo incluye cada
        iteración de los ciclos usados para generar nodos y construir e
        integrar las bases de Lagrange.

    Raises:
        TypeError: Si ``f`` no es callable o ``n`` no es un entero.
        ValueError: Si ``n`` es negativo o los límites no son reales finitos.
    """
    from math import isfinite

    if not callable(f):
        raise TypeError("f debe ser una función (callable).")
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("n debe ser un entero no negativo.")
    if n < 0:
        raise ValueError("n debe ser un entero no negativo.")
    if (isinstance(a, bool) or not isinstance(a, (int, float))
            or isinstance(b, bool) or not isinstance(b, (int, float))):
        raise TypeError("a y b deben ser números reales.")
    if not isfinite(a) or not isfinite(b):
        raise ValueError("a y b deben ser números reales finitos.")

    a = float(a)
    b = float(b)
    if a == b:
        if mostrar_pasos:
            print("Los límites son iguales; la integral es 0.")
            print("Iteraciones ejecutadas: 0")
        return 0.0, 0

    iteraciones = 0
    nodos = []
    for i in range(n + 1):
        iteraciones += 1
        if n == 0:
            # Un nodo en el punto medio define el polinomio constante.
            nodo = (a + b) / 2.0
        else:
            nodo = a + (b - a) * i / n
        nodos.append(nodo)

    if mostrar_pasos:
        print(f"Grado del polinomio: {n}")
        print(f"Nodos de interpolación: {nodos}")

    valor_aproximado = 0.0
    for i, xi in enumerate(nodos):
        iteraciones += 1
        # Los coeficientes se guardan en orden ascendente de potencias.
        coeficientes = [1.0]
        denominador = 1.0

        # Se expande el numerador de L_i(x) = prod((x - x_j)/(x_i - x_j)).
        for j, xj in enumerate(nodos):
            iteraciones += 1
            if i == j:
                continue

            denominador *= xi - xj
            nuevos_coeficientes = [0.0] * (len(coeficientes) + 1)
            for k, coeficiente in enumerate(coeficientes):
                iteraciones += 1
                nuevos_coeficientes[k] -= xj * coeficiente
                nuevos_coeficientes[k + 1] += coeficiente
            coeficientes = nuevos_coeficientes

        # Cada término c_k*x^k se integra como c_k*x^(k+1)/(k+1).
        integral_base = 0.0
        coeficientes_base = []
        for grado, coeficiente in enumerate(coeficientes):
            iteraciones += 1
            coeficiente_base = coeficiente / denominador
            coeficientes_base.append(coeficiente_base)
            integral_base += (
                coeficiente_base
                * (b ** (grado + 1) - a ** (grado + 1))
                / (grado + 1)
            )

        valor_nodo = float(f(xi))
        area_parcial = valor_nodo * integral_base
        valor_aproximado += area_parcial

        if mostrar_pasos:
            print(
                f"L_{i}(x), coeficientes desde x^0: "
                f"{coeficientes_base}"
            )
            print(
                f"Área parcial {i + 1}: f({xi}) * integral(L_{i}) "
                f"= {valor_nodo} * {integral_base} = {area_parcial}"
            )

    if mostrar_pasos:
        print(f"Integral aproximada: {valor_aproximado}")
        print(f"Iteraciones ejecutadas: {iteraciones}")

    return float(valor_aproximado), iteraciones
