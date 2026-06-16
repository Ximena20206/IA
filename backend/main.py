from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import heapq #esta nomas para elsokoban
import random #esta nomas para el de las 8 reinas
app = FastAPI()

# Configuración CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Modelo para recibir los datos desde React
class PeticionBusqueda(BaseModel):
    problema: str
    algoritmo: str

def resolver_frozen_lake(algoritmo: str):
    # Definimos nuestro mapa de 4x4 (puedes hacerlo más grande después)
    grid = [
        ['S', 'F', 'F', 'F'],
        ['F', 'H', 'F', 'H'],
        ['F', 'F', 'F', 'H'],
        ['H', 'F', 'F', 'G']
    ]
    filas, columnas = len(grid), len(grid[0])
    inicio = (0, 0)
    meta = (3, 3)

    # Movimientos: Arriba, Abajo, Izquierda, Derecha
    movimientos = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    # Estructura: guarda tuplas de (estado_actual, camino_para_llegar_aqui)
    estructura = [(inicio, [inicio])] 
    visitados = [] # El historial para la animación

    while estructura:
        # AQUÍ ESTÁ LA MAGIA DE LA DIFERENCIA
        if algoritmo == 'bfs':
            actual, camino = estructura.pop(0) # BFS usa Cola (FIFO: el primero en entrar, sale)
        else: # dfs
            actual, camino = estructura.pop()  # DFS usa Pila (LIFO: el último en entrar, sale)

        if actual not in visitados:
            visitados.append(actual)

            # Si llegamos a la meta, devolvemos toda la información
            if actual == meta:
                return {
                    "grid": grid, 
                    "historial": visitados, 
                    "camino_final": camino
                }

            r, c = actual
            # Explorar vecinos
            for dr, dc in movimientos:
                nr, nc = r + dr, c + dc
                # Verificamos que no nos salgamos del mapa
                if 0 <= nr < filas and 0 <= nc < columnas:
                    # Verificamos que no sea un hoyo ('H') y que no lo hayamos visitado
                    if grid[nr][nc] != 'H' and (nr, nc) not in visitados:
                        estructura.append(((nr, nc), camino + [(nr, nc)]))

    return {"grid": grid, "historial": visitados, "camino_final": []}

def resolver_sokoban(algoritmo: str):
   # Mapa estático reducido (6x6)
    # E = Exterior, W = Pared, F = Piso, G = Meta
    grid_estatico = [
        ['E', 'W', 'W', 'W', 'W', 'E'],
        ['W', 'W', 'F', 'F', 'W', 'W'],
        ['W', 'F', 'F', 'F', 'F', 'W'],
        ['W', 'F', 'F', 'F', 'F', 'W'],
        ['W', 'F', 'G', 'G', 'F', 'W'],
        ['E', 'W', 'W', 'W', 'W', 'E']
    ]
    
    # Coordenadas iniciales para una resolución rápida
    inicio_jugador = (2, 2)
    inicio_cajas = ((3, 2), (3, 3))
    metas = [(4, 2), (4, 3)]
    
    estado_inicial = (inicio_jugador, inicio_cajas)

    def heuristica(cajas):
        total = 0
        for caja in cajas:
            distancias = [abs(caja[0] - m[0]) + abs(caja[1] - m[1]) for m in metas]
            if distancias:
                total += min(distancias)
        return total

    frontera = []
    contador = 0
    g_inicial = 0
    h_inicial = heuristica(inicio_cajas)
    f_inicial = h_inicial if algoritmo == 'gbfs' else g_inicial + h_inicial
    
    heapq.heappush(frontera, (f_inicial, g_inicial, contador, estado_inicial, [estado_inicial]))
    visitados = set([estado_inicial])
    historial_exploracion = []
    movimientos = [(-1, 0), (1, 0), (0, -1), (0, 1)] 

    while frontera:
        # Mecanismo de seguridad: Si evalúa más de 50,000 estados, cortamos para no trabar el servidor
        if contador > 50000:
            break

        f, g, _, actual, camino = heapq.heappop(frontera)
        jugador, cajas = actual
        
        historial_exploracion.append({
            "jugador": [jugador[0], jugador[1]],
            "cajas": [[c[0], c[1]] for c in cajas]
        })

        if all(c in metas for c in cajas):
            camino_formateado = [
                {"jugador": [est[0][0], est[0][1]], "cajas": [[c[0], c[1]] for c in est[1]]} 
                for est in camino
            ]
            return {"grid": grid_estatico, "historial": historial_exploracion, "camino_final": camino_formateado}

        r, c = jugador
        for dr, dc in movimientos:
            nr, nc = r + dr, c + dc
            
            if grid_estatico[nr][nc] == 'W' or grid_estatico[nr][nc] == 'E':
                continue
            
            nueva_pos_cajas = list(cajas)
            movimiento_valido = True
            
            if (nr, nc) in cajas:
                nnr, nnc = nr + dr, nc + dc
                
                if grid_estatico[nnr][nnc] == 'W' or grid_estatico[nnr][nnc] == 'E' or (nnr, nnc) in cajas:
                    movimiento_valido = False
                else:
                    indice_caja = nueva_pos_cajas.index((nr, nc))
                    nueva_pos_cajas[indice_caja] = (nnr, nnc)
            
            if movimiento_valido:
                # --- NUEVA LÓGICA: DETECCIÓN DE DEADLOCK ---
                es_esquina_muerta = False
                for cr, cc in nueva_pos_cajas:
                    if (cr, cc) not in metas:
                        # Revisamos si la caja tiene paredes bloqueando ejes ortogonales
                        arr = grid_estatico[cr-1][cc] in ['W', 'E']
                        aba = grid_estatico[cr+1][cc] in ['W', 'E']
                        izq = grid_estatico[cr][cc-1] in ['W', 'E']
                        der = grid_estatico[cr][cc+1] in ['W', 'E']
                        
                        # Si está bloqueada vertical Y horizontalmente, es un deadlock (esquina)
                        if (arr or aba) and (izq or der):
                            es_esquina_muerta = True
                            break
                
                # Si generamos un deadlock, podamos esta rama del árbol ignorando el estado
                if es_esquina_muerta:
                    continue
                # -------------------------------------------

                nuevo_estado = ((nr, nc), tuple(nueva_pos_cajas))
                if nuevo_estado not in visitados:
                    visitados.add(nuevo_estado)
                    contador += 1
                    
                    nuevo_g = g + 1
                    nuevo_h = heuristica(nuevo_estado[1])
                    nuevo_f = nuevo_h if algoritmo == 'gbfs' else nuevo_g + nuevo_h
                    
                    heapq.heappush(frontera, (nuevo_f, nuevo_g, contador, nuevo_estado, camino + [nuevo_estado]))
                    
    return {"grid": grid_estatico, "historial": historial_exploracion, "camino_final": []}


def resolver_8_reinas():
    # Función Heurística: Cuenta cuántos pares de reinas se están atacando
    def calcular_ataques(tablero):
        ataques = 0
        for i in range(len(tablero)):
            for j in range(i + 1, len(tablero)):
                # Se atacan si están en la misma fila o en la misma diagonal
                if tablero[i] == tablero[j] or abs(tablero[i] - tablero[j]) == abs(i - j):
                    ataques += 1
        return ataques

    historial_exploracion = []
    
    # Bucle de Reinicio Aleatorio (sigue intentando hasta que los ataques sean 0)
    while True:
        # Estado inicial: 8 reinas en filas aleatorias (una por columna)
        actual = [random.randint(0, 7) for _ in range(8)]
        costo_actual = calcular_ataques(actual)
        
        historial_exploracion.append({
            "tablero": list(actual), 
            "ataques": costo_actual, 
            "reinicio": True # Bandera para que React sepa que empezamos de nuevo
        })

        # Hill Climbing: Búsqueda del óptimo local
        while True:
            vecinos = []
            # Generamos todos los movimientos posibles (mover cada reina en su propia columna)
            for col in range(8):
                for fila in range(8):
                    if actual[col] != fila:
                        vecino = list(actual)
                        vecino[col] = fila
                        vecinos.append((vecino, calcular_ataques(vecino)))

            # Hill Climbing de máxima pendiente: escogemos al mejor de TODOS los vecinos
            mejor_vecino, mejor_costo = min(vecinos, key=lambda x: x[1])

            # Si ningún vecino mejora nuestro estado actual, estamos en un pico
            if mejor_costo >= costo_actual:
                break 
            
            # Si hay mejora, nos movemos a ese vecino
            actual = mejor_vecino
            costo_actual = mejor_costo
            historial_exploracion.append({
                "tablero": list(actual), 
                "ataques": costo_actual, 
                "reinicio": False
            })

        # Si llegamos a un pico y el costo es 0, encontramos el Óptimo Global
        if costo_actual == 0:
            break

    # Para este problema no mandamos un "grid" fijo, el frontend armará el tablero
    return {
        "grid": [], 
        "historial": historial_exploracion, 
        "camino_final": [{"tablero": list(actual), "ataques": 0}]
    }

def resolver_gato():
    # Función para revisar si alguien ya ganó
    def evaluar_ganador(t):
        lineas = [(0,1,2), (3,4,5), (6,7,8), (0,3,6), (1,4,7), (2,5,8), (0,4,8), (2,4,6)]
        for a, b, c in lineas:
            if t[a] == t[b] == t[c] and t[a] != ' ':
                return t[a]
        return None

    # Algoritmo Minimax recursivo puro
    def minimax(tablero, es_maximizador):
        ganador = evaluar_ganador(tablero)
        if ganador == 'X': return 10   # X es la IA, busca maximizar (+10)
        if ganador == 'O': return -10  # O es el rival, busca minimizar (-10)
        if ' ' not in tablero: return 0 # Empate

        if es_maximizador:
            mejor_puntaje = -float('inf')
            for i in range(9):
                if tablero[i] == ' ':
                    tablero[i] = 'X'
                    puntaje = minimax(tablero, False)
                    tablero[i] = ' '
                    mejor_puntaje = max(mejor_puntaje, puntaje)
            return mejor_puntaje
        else:
            mejor_puntaje = float('inf')
            for i in range(9):
                if tablero[i] == ' ':
                    tablero[i] = 'O'
                    puntaje = minimax(tablero, True)
                    tablero[i] = ' '
                    mejor_puntaje = min(mejor_puntaje, puntaje)
            return mejor_puntaje

    # Función para elegir la mejor jugada usando Minimax
    def mejor_movimiento(tablero, jugador):
        mejor_puntaje = -float('inf') if jugador == 'X' else float('inf')
        movimiento = -1
        
        for i in range(9):
            if tablero[i] == ' ':
                tablero[i] = jugador
                # Si yo soy X, el siguiente turno es O (minimizador) y viceversa
                es_siguiente_max = (jugador == 'O')
                puntaje = minimax(tablero, es_siguiente_max)
                tablero[i] = ' '
                
                if jugador == 'X':
                    if puntaje > mejor_puntaje:
                        mejor_puntaje, movimiento = puntaje, i
                else:
                    if puntaje < mejor_puntaje:
                        mejor_puntaje, movimiento = puntaje, i
                        
        return movimiento

    
    tablero = [' '] * 9
    turno_actual = 'X'
    historial = [{"tablero": list(tablero), "turno": turno_actual, "ganador": None}]

    # El primer movimiento lo hacemos aleatorio para que cada simulación sea distinta
    primer_movimiento = random.choice([0, 1, 2, 3, 4, 5, 6, 7, 8])
    tablero[primer_movimiento] = turno_actual
    turno_actual = 'O'
    historial.append({"tablero": list(tablero), "turno": turno_actual, "ganador": None})

    # El resto de la partida es Minimax perfecto contra Minimax perfecto
    while ' ' in tablero and evaluar_ganador(tablero) is None:
        mov = mejor_movimiento(tablero, turno_actual)
        tablero[mov] = turno_actual
        
        estado_ganador = evaluar_ganador(tablero)
        if estado_ganador is None and ' ' not in tablero:
            estado_ganador = "Empate"
            
        turno_actual = 'O' if turno_actual == 'X' else 'X'
        historial.append({"tablero": list(tablero), "turno": turno_actual, "ganador": estado_ganador})

    return {
        "grid": [],
        "historial": historial,
        "camino_final": [historial[-1]]
    }

@app.post("/resolver")
def resolver_problema(peticion: PeticionBusqueda):
    if peticion.problema == "frozen_lake":
        return resolver_frozen_lake(peticion.algoritmo)
    elif peticion.problema == "sokoban":
        return resolver_sokoban(peticion.algoritmo)
    elif peticion.problema == "8_reinas":
        return resolver_8_reinas()
    elif peticion.problema == "gato":
        return resolver_gato() # <--- NUEVA RUTA
    
    return {"error": "Problema aún no implementado"}