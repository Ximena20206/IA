from collections import deque
import heapq
import random
import math

def bfs(inicio, es_meta, obtener_vecinos, on_step=None):

    cola = deque([[inicio]])
    visitados = {inicio}
    paso = 1

    while cola:
        if on_step:
            cola_limpia = [camino[-1] for camino in cola]
            on_step(
                paso=paso,
                estructura=cola_limpia,
                actual=cola[0][-1],
                camino=cola[0]
            )

        camino = cola.popleft()
        nodo = camino[-1]

        if es_meta(nodo):
            return camino

        for vecino in obtener_vecinos(nodo):
            if vecino not in visitados:
                visitados.add(vecino)
                cola.append(camino + [vecino])

        paso += 1

    return None

def dfs(inicio, es_meta, obtener_vecinos, on_step=None):
    pila = [[inicio]]
    visitados = {inicio}
    paso = 1

    while pila:

        if on_step:
            pila_limpia = [camino[-1] for camino in pila]
            on_step(
                paso=paso,
                estructura=pila_limpia,
                actual=pila[-1][-1],
                camino=pila[-1]
            )

        camino = pila.pop()
        nodo = camino[-1]

        if es_meta(nodo):
            return camino

        for vecino in reversed(obtener_vecinos(nodo)):
            if vecino not in visitados:
                visitados.add(vecino)
                pila.append(camino + [vecino])

        paso += 1

    return None

def gbfs(inicio, es_meta, obtener_vecinos, heuristica, on_step=None):
    abiertos = []
    # Usamos (h, nodo, camino) para que heapq priorice por 'h'
    heapq.heappush(abiertos, (heuristica(inicio), inicio, [inicio]))
    
    visitados = set()
    paso = 1

    while abiertos:
        h, nodo, camino = heapq.heappop(abiertos)

        if nodo in visitados:
            continue
        visitados.add(nodo)

        if on_step:
            # PREPARAMOS EL FORMATO PARA EL MONITOR
            # Creamos la lista que espera p2.py: [(nodo, "h:X"), ...]
            estructura_log = [(n, f"h:{h_val}") for h_val, n, c in sorted(abiertos)]
            on_step(paso, estructura_log, nodo, camino)

        if es_meta(nodo):
            return camino

        for vecino in obtener_vecinos(nodo):
            if vecino not in visitados:
                h_vecino = heuristica(vecino)
                heapq.heappush(abiertos, (h_vecino, vecino, camino + [vecino]))
        
        paso += 1
    return None

def a_star(
    inicio,
    es_meta,
    obtener_vecinos,
    heuristica,
    costo_paso=None,
    on_step=None
):
    abiertos = []

    h_ini = heuristica(inicio)

    heapq.heappush(
        abiertos,
        (h_ini, 0, h_ini, inicio, [inicio])
    )

    g_score = {inicio: 0}

    paso = 1

    while abiertos:

        if on_step:
            estructura_log = [
                (elem[3], f"f:{elem[0]}")
                for elem in sorted(abiertos)
            ]

            actual_preview = min(abiertos)

            on_step(
                paso=paso,
                estructura=estructura_log,
                actual=actual_preview[3],
                camino=actual_preview[4]
            )

        f, g, h, nodo, camino = heapq.heappop(abiertos)

        if es_meta(nodo):
            return camino, g

        if g > g_score.get(nodo, float("inf")):
            continue

        for vecino in obtener_vecinos(nodo):

            costo = (
                costo_paso(nodo, vecino)
                if callable(costo_paso)
                else 1
            )

            nuevo_g = g + costo

            if nuevo_g < g_score.get(vecino, float("inf")):

                g_score[vecino] = nuevo_g

                h_v = heuristica(vecino)
                f_v = nuevo_g + h_v

                heapq.heappush(
                    abiertos,
                    (
                        f_v,
                        nuevo_g,
                        h_v,
                        vecino,
                        camino + [vecino]
                    )
                )

        paso += 1

    return None, None


def hill_climbing_reinas(calcular_ataques, on_step=None):
    """Algoritmo de Ascenso de Colinas (Hill Climbing) aplicado a las 8 Reinas."""
    tablero = [random.randint(0, 7) for _ in range(8)]
    costo_actual = calcular_ataques(tablero)
    paso = 1
    
    while True:
        if on_step: 
            on_step(paso=paso, tablero=tablero, costo=costo_actual, extra="")
            
        if costo_actual == 0:
            return tablero, True # Encontró óptimo global
            
        mejor_vecino = list(tablero)
        mejor_costo = costo_actual
        
        for col in range(8):
            for fil in range(8):
                if tablero[col] != fil:
                    aux = list(tablero)
                    aux[col] = fil
                    c_v = calcular_ataques(aux)
                    if c_v < mejor_costo:
                        mejor_costo = c_v
                        mejor_vecino = aux
                        
        if mejor_costo >= costo_actual:
            return tablero, False # Atrapado en mínimo local
            
        tablero = mejor_vecino
        costo_actual = mejor_costo
        paso += 1


def recocido_simulado_reinas(calcular_ataques, on_step=None):
    """
    Algoritmo de Recocido Simulado (Simulated Annealing)
    aplicado al problema de las 8 Reinas.

    Parámetros:
        calcular_ataques(tablero):
            Función que devuelve el número de conflictos.

        on_step:
            Callback opcional para mostrar el proceso visualmente.

    Retorna:
        (tablero, exito)
    """

    # Estado inicial aleatorio
    tablero = [random.randint(0, 7) for _ in range(8)]

    costo_actual = calcular_ataques(tablero)

    # Parámetros del recocido
    temperatura = 12.0
    temperatura_min = 0.1
    alfa = 0.88

    paso = 1

    while temperatura > temperatura_min:

        if on_step:
            on_step(
                paso=paso,
                tablero=tablero,
                costo=costo_actual,
                extra=f"Temp: {temperatura:.2f}"
            )

        # Solución encontrada
        if costo_actual == 0:
            return tablero, True

        # ==========================
        # Generar vecino aleatorio
        # ==========================

        columna = random.randint(0, 7)

        fila_actual = tablero[columna]

        # Elegir una fila diferente
        fila_nueva = random.choice(
            [f for f in range(8) if f != fila_actual]
        )

        vecino = list(tablero)
        vecino[columna] = fila_nueva

        costo_vecino = calcular_ataques(vecino)

        # ==========================
        # Evaluación del movimiento
        # ==========================

        delta = costo_vecino - costo_actual

        # Mejor solución
        if delta < 0:

            tablero = vecino
            costo_actual = costo_vecino

        else:

            probabilidad = math.exp(-delta / temperatura)

            if random.random() < probabilidad:

                tablero = vecino
                costo_actual = costo_vecino

                if on_step:
                    on_step(
                        paso=paso,
                        tablero=tablero,
                        costo=costo_actual,
                        extra=(
                            f"Temp: {temperatura:.2f} "
                            "[Peor Estado Aceptado]"
                        )
                    )

        # Enfriamiento
        temperatura *= alfa
        paso += 1

    return tablero, (costo_actual == 0)

def minimax(tablero, es_max, evaluar, obtener_disponibles):

    """Algoritmo puro Minimax para árboles de decisión adversaria."""
    score = evaluar(tablero)
    if score != 0: 
        return score
    if not obtener_disponibles(tablero): 
        return 0
        
    if es_max:
        mejor = -float('inf')
        for m in obtener_disponibles(tablero):
            tablero[m] = 'X'
            mejor = max(mejor, minimax(tablero, False, evaluar, obtener_disponibles))
            tablero[m] = ' '
        return mejor
    else:
        mejor = float('inf')
        for m in obtener_disponibles(tablero):
            tablero[m] = 'O'
            mejor = min(mejor, minimax(tablero, True, evaluar, obtener_disponibles))
            tablero[m] = ' '
        return mejor