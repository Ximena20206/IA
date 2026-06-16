import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
import threading
import time
import random

# IMPORTAMOS NUESTRAS FUNCIONES CREADAS DESDE 0
import a as ia

# Configuración estática del terreno del laberinto
LABERINTO = [
    ['S', 'F', 'F', 'F'],
    ['F', 'H', 'F', 'H'],
    ['F', 'F', 'F', 'H'],
    ['H', 'F', 'F', 'G']
]
META_LABERINTO = (3, 3)
META_SOKOBAN = (2, 2)

class AppSimulador(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Entorno de Simulación con Algoritmos Desacoplados")
        self.geometry("1100x750")
        self.configure(bg="#f4f6f9")
        self.proceso_activo = False
        
        # Diccionarios globales para almacenar costos y heurísticas dinámicas
        self.costos_dinamicos = {}
        self.heuristicas_dinamicas = {}
        
        self.crear_componentes()
        
    def crear_componentes(self):
        panel_controles = tk.Frame(self, bg="#ffffff", bd=1, relief=tk.SOLID)
        panel_controles.pack(side=tk.TOP, fill=tk.X, padx=10, pady=10)
        
        tk.Label(panel_controles, text="Juego:", bg="#ffffff", font=("Arial", 10, "bold")).grid(row=0, column=0, padx=5, pady=5)
        self.combo_juego = ttk.Combobox(panel_controles, values=["Laberinto (Frozen Lake)", "Sokoban", "8 Reinas", "Gato (Tic-Tac-Toe)"], state="readonly", width=25)
        self.combo_juego.grid(row=0, column=1, padx=5, pady=5)
        self.combo_juego.bind("<<ComboboxSelected>>", self.actualizar_algoritmos)
        
        tk.Label(panel_controles, text="Algoritmo:", bg="#ffffff", font=("Arial", 10, "bold")).grid(row=0, column=2, padx=5, pady=5)
        self.combo_algo = ttk.Combobox(panel_controles, state="readonly", width=25)
        self.combo_algo.grid(row=0, column=3, padx=5, pady=5)
        
        self.btn_iniciar = tk.Button(panel_controles, text="Ejecutar Módulo", command=self.lanzar_hilo, bg="#28a745", fg="white", font=("Arial", 10, "bold"), relief=tk.FLAT, padx=10)
        self.btn_iniciar.grid(row=0, column=4, padx=15, pady=5)
        
        panel_central = tk.Frame(self, bg="#f4f6f9")
        panel_central.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.canvas = tk.Canvas(panel_central, bg="#ffffff", bd=1, relief=tk.SOLID)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        panel_derecho = tk.Frame(panel_central, bg="#ffffff", bd=1, relief=tk.SOLID, width=380)
        panel_derecho.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(5, 0))
        panel_derecho.pack_propagate(False)
        
        tk.Label(panel_derecho, text="Monitor de Estructuras e Importaciones", bg="#343a40", fg="white", font=("Arial", 11, "bold"), pady=4).pack(fill=tk.X)
        self.txt_logs = tk.Text(panel_derecho, font=("Consolas", 9), bg="#1e1e1e", fg="#39ff14", wrap=tk.WORD)
        self.txt_logs.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

    def actualizar_algoritmos(self, event):
        juego = self.combo_juego.get()
        if juego == "Laberinto (Frozen Lake)":
            self.combo_algo.config(values=["BFS (Cola)", "DFS (Pila)", "A* (g + h)", "GBFS (Heurística)"])
        elif juego == "Sokoban":
            self.combo_algo.config(values=["BFS (No informado)", "A* (Informado)"])
        elif juego == "8 Reinas":
            self.combo_algo.config(values=["Hill Climbing (Local)", "Recocido Simulado (Local)", "DFS con Backtracking"])
        elif juego == "Gato (Tic-Tac-Toe)":
            self.combo_algo.config(values=["Minimax (Completo hasta tablero lleno)"])
        self.combo_algo.current(0)
        self.canvas.delete("all")
        self.txt_logs.delete("1.0", tk.END)

    def log(self, texto):
        self.txt_logs.insert(tk.END, texto + "\n")
        self.txt_logs.see(tk.END)

    def generar_pesos_aleatorios(self):
        self.costos_dinamicos.clear()
        self.heuristicas_dinamicas.clear()
        for r in range(4):
            for c in range(4):
                if LABERINTO[r][c] != 'H':
                    # MODIFICACIÓN AQUÍ: El nodo de inicio siempre vale 0
                    if (r, c) == (0, 0):
                        self.costos_dinamicos[(r, c)] = 0
                    else:
                        self.costos_dinamicos[(r, c)] = random.randint(1, 8)
                    
                    if LABERINTO[r][c] == 'G':
                        self.heuristicas_dinamicas[(r, c)] = 0
                    else:
                        self.heuristicas_dinamicas[(r, c)] = random.randint(1, 12)

    def lanzar_hilo(self):
        if self.proceso_activo:
            messagebox.showwarning("Aviso", "Hay una simulación activa.")
            return
        if not self.combo_juego.get() or not self.combo_algo.get():
            messagebox.showerror("Error", "Completa la selección.")
            return
        self.canvas.delete("all")
        self.txt_logs.delete("1.0", tk.END)
        self.proceso_activo = True
        
        if self.combo_juego.get() == "Laberinto (Frozen Lake)":
            self.generar_pesos_aleatorios()
            
        t = threading.Thread(target=self.ejecutar_simulacion)
        t.daemon = True
        t.start()

    # =====================================================================
    # RENDERIZADORES GRÁFICOS (INTERFAZ)
    # =====================================================================
    def dibujar_laberinto(self, pos_actual, camino=[], modo_ia="completo"):
        self.canvas.delete("all")
        ancho, alto = self.canvas.winfo_width(), self.canvas.winfo_height()
        sz = min(ancho // 4, alto // 4) - 15
        ox, oy = (ancho - (sz * 4)) // 2, (alto - (sz * 4)) // 2
        for r in range(4):
            for c in range(4):
                x1, y1 = ox + c * sz, oy + r * sz
                x2, y2 = x1 + sz, y1 + sz
                tipo = LABERINTO[r][c]
                color = "#ffffff"
                if tipo == 'S': color = "#007bff"
                elif tipo == 'H': color = "#343a40"
                elif tipo == 'G': color = "#28a745"
                if (r, c) in camino and tipo not in ['S', 'G']: color = "#ffeeba"
                if (r, c) == pos_actual: color = "#dc3545"
                
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="#dee2e6", width=2)
                
                # RENDERIZADO CORREGIDO DE HEURÍSTICAS Y COSTOS
                if tipo != 'H' and modo_ia != "ciego":
                    h = self.heuristicas_dinamicas.get((r, c), 0)
                    g = self.costos_dinamicos.get((r, c), 0)
                    col_texto = "white" if color in ["#343a40", "#dc3545", "#007bff", "#28a745"] else "black"
                    
                    if modo_ia == "completo":  # Para A* (Muestra g y h separados)
                        self.canvas.create_text(x1+22, y1+18, text=f"h:{h}", font=("Arial", 9, "bold"), fill=col_texto)
                        self.canvas.create_text(x2-22, y1+18, text=f"g:{g}", font=("Arial", 9), fill=col_texto)
                    elif modo_ia == "heuristica":  # Para GBFS (Muestra ÚNICAMENTE la h bien visible y centrada)
                        self.canvas.create_text((x1+x2)//2, y1+22, text=f"h:{h}", font=("Arial", 11, "bold"), fill=col_texto)
                
                if tipo == 'S': self.canvas.create_text((x1+x2)//2, (y1+y2)//2+18, text="START", font=("Arial", 8, "bold"), fill="white" if color=="#dc3545" else "black")
                elif tipo == 'G': self.canvas.create_text((x1+x2)//2, (y1+y2)//2, text="GOAL", font=("Arial", 9, "bold"), fill="white")

    def dibujar_sokoban(self, p_j, p_c):
        self.canvas.delete("all")
        ancho, alto = self.canvas.winfo_width(), self.canvas.winfo_height()
        sz = min(ancho // 3, alto // 3) - 20
        ox, oy = (ancho - (sz * 3)) // 2, (alto - (sz * 3)) // 2
        for r in range(3):
            for c in range(3):
                x1, y1 = ox + c * sz, oy + r * sz
                x2, y2 = x1 + sz, y1 + sz
                color = "#d4edda" if (r, c) == META_SOKOBAN else "#f8f9fa"
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="#6c757d", width=2)
                if (r, c) == p_j: self.canvas.create_text((x1+x2)//2, (y1+y2)//2, text="🤖", font=("Arial", 16))
                if (r, c) == p_c: self.canvas.create_text((x1+x2)//2, (y1+y2)//2, text="📦", font=("Arial", 16))

    def dibujar_reinas(self, tab):
        self.canvas.delete("all")
        ancho, alto = self.canvas.winfo_width(), self.canvas.winfo_height()
        sz = min(ancho // 8, alto // 8) - 4
        ox, oy = (ancho - (sz * 8)) // 2, (alto - (sz * 8)) // 2
        for r in range(8):
            for c in range(8):
                x1, y1 = ox + c * sz, oy + r * sz
                x2, y2 = x1 + sz, y1 + sz
                color = "#f0d9b5" if (r + c) % 2 == 0 else "#b58863"
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="")
                if c < len(tab) and tab[c] == r:
                    self.canvas.create_oval(x1+5, y1+5, x2-5, y2-5, fill="#dc3545", outline="white")
                    self.canvas.create_text((x1+x2)//2, (y1+y2)//2, text="♛", font=("Arial", 14), fill="white")

    def dibujar_gato(self, tab):
        self.canvas.delete("all")
        ancho, alto = self.canvas.winfo_width(), self.canvas.winfo_height()
        sz = min(ancho // 3, alto // 3) - 20
        ox, oy = (ancho - (sz * 3)) // 2, (alto - (sz * 3)) // 2
        for i in range(9):
            x1, y1 = ox + (i%3) * sz, oy + (i//3) * sz
            self.canvas.create_rectangle(x1, y1, x1+sz, y1+sz, fill="#ffffff", outline="#212529", width=3)
            if tab[i] != ' ':
                c = "#007bff" if tab[i] == 'X' else "#dc3545"
                self.canvas.create_text(x1+sz//2, y1+sz//2, text=tab[i], font=("Arial", 36, "bold"), fill=c)

    # =====================================================================
    # ORQUESTADOR: CONECTA NUESTRAS FUNCIONES CON LA GRAFICA
    # =====================================================================
    def ejecutar_simulacion(self):
        juego = self.combo_juego.get()
        algo = self.combo_algo.get()
        # --- VARIABLES LOCALES PARA EL SEGUIMIENTO DE TRAZA ---
        cerrados_laberinto = set()

        # --- CALLBACK DE MONITOREO ---
        def step_laberinto(paso, estructura, actual, camino):
            # Agregar el nodo actual a los visitados/cerrados en este paso
            cerrados_laberinto.add(actual)
            
            # Clasificación y formateo inteligente según el algoritmo seleccionado
            
          
        
            if "GBFS" in algo:
                self.log(f"[Paso {paso}] Evaluando Nodo: {actual}")
                
                # 'estructura' es [(coord, "h:X")] enviado desde a.py
                elementos = [f"{coord}[{h_str}]" for coord, h_str in estructura]
                cadena_estructura = ", ".join(elementos)
                
                self.log(f"analizando {actual}")
                self.log(f"Hijos detectados: {hijos}")
                self.log(f"sacamos {actual} de la cola de prioridad")
                self.log(f"Open: [{cadena_estructura}]")
                self.log(f"close: {list(cerrados_laberinto)}\n")
                
                self.dibujar_laberinto(actual, camino, modo_ia="heuristica")
                time.sleep(0.6)
                
            elif "A*" in algo:
                
                
                self.log(f"[Paso {paso}] Evaluando Nodo: {actual}")
                elementos = [f"{nodo_coord}[{f_str}]" for nodo_coord, f_str in estructura]
                cadena_estructura = ", ".join(elementos)
                self.log(f"Estructura actual (Lista Abierta f): [{cadena_estructura}]\n")
                modo_ia = "completo"
                self.dibujar_laberinto(actual, camino, modo_ia=modo_ia)
                time.sleep(0.6)
                
            else:
                # =============================================================
                # TRAZA CORREGIDA PARA BFS Y DFS (BÚSQUEDAS CIEGAS)
                # =============================================================
                modo_ia = "ciego"
                nombre_estructura = "Cola" if "BFS" in algo else "Pila"
                
                # 1. Obtener los hijos del nodo que se está analizando actualmente
                hijos = vecinos_lab(actual)
                cadena_hijos = ",".join([str(h) for h in hijos]) if hijos else "Ninguno"
                
                # 2. Reconstruir la cola/pila simulando la extracción del actual y la inserción de los hijos
                # Eliminamos el 'actual' de la estructura que nos mandó el algoritmo (ya que apenas lo va a sacar)
                nodos_restantes = [str(nodo) for nodo in estructura]
                if "BFS" in algo:
                    # En BFS se saca del inicio (popleft)
                    if nodos_restantes: nodos_restantes.pop(0)
                    # Y los hijos que NO estén en cerrados se meten al final
                    for h in hijos:
                        if h not in cerrados_laberinto and str(h) not in nodos_restantes:
                            nodos_restantes.append(str(h))
                else:
                    # En DFS se saca del final (pop)
                    if nodos_restantes: nodos_restantes.pop()
                    # Y los hijos válidos se meten al final en orden inverso (según tu dfs en a.py)
                    for h in reversed(hijos):
                        if h not in cerrados_laberinto and str(h) not in nodos_restantes:
                            nodos_restantes.append(str(h))
                
                cadena_estructura = "[" + ",".join(nodos_restantes) + "]"
                
                # 3. Formatear la lista de cerrados
                lista_cerrados = sorted(list(cerrados_laberinto))
                cadena_cerrados = "{" + ",".join([str(c) for c in lista_cerrados]) + "}"
                
                # Imprimir el bloque con la sincronización exacta
                if paso == 1:
                    self.log("Inicio")
                    # Al inicio, la cola real solo contiene al nodo inicial
                    self.log(f"{nombre_estructura}: [{actual}]\n")
                
                self.log(f"Analizando {actual}:")
                self.log(f"sacamos {actual} de la {nombre_estructura.lower()}")
                self.log(f"Hijos: {cadena_hijos}")
                self.log(f"{nombre_estructura.lower()}: {cadena_estructura}")
                self.log(f"close: {cadena_cerrados}\n")
                
                self.dibujar_laberinto(actual, camino, modo_ia=modo_ia)
                time.sleep(0.8)

        vecinos_lab = lambda n: [(n[0]+dr, n[1]+dc) for dr, dc in [(1,0), (0,1), (-1,0), (0,-1)] 
                                 if 0 <= n[0]+dr < 4 and 0 <= n[1]+dc < 4 and LABERINTO[n[0]+dr][n[1]+dc] != 'H']

        def step_reinas(paso, tablero, costo, extra=""):
            self.log(f"[Paso {paso}] Tablero: {tablero} | Conflictos: {costo} {extra}")
            self.dibujar_reinas(tablero)
            time.sleep(0.4)

        
        # --- EJECUCIONES DEL LABERINTO ---
        if juego == "Laberinto (Frozen Lake)":
            meta_f = lambda n: LABERINTO[n[0]][n[1]] == 'G'
            
            # Limpiamos el contenedor de cerrados antes de empezar la simulación
            cerrados_laberinto.clear()
            
            if "BFS" in algo:
                res = ia.bfs((0,0), meta_f, vecinos_lab, on_step=step_laberinto)
            elif "DFS" in algo:
                res = ia.dfs((0,0), meta_f, vecinos_lab, on_step=step_laberinto)
            elif "A*" in algo:
                h_f = lambda n: self.heuristicas_dinamicas.get(n, 0)
                
                # --- SOLUCIÓN: Definimos la función de costo real del tablero ---
                # El costo para moverse a una celda 'vecina' es el peso asignado en costos_dinamicos
                costo_camino = lambda nodo, vecino: self.costos_dinamicos.get(vecino, 1)
                
                def obtener_vecinos_con_costo(nodo):
                    return vecinos_lab(nodo)
                
                # --- SOLUCIÓN: Pasamos 'costo_camino' al parámetro costo_paso ---
                res, _ = ia.a_star((0,0), meta_f, obtener_vecinos_con_costo, h_f, costo_paso=costo_camino, on_step=step_laberinto)
            elif "GBFS" in algo:
                # LLAMADA CORRECTA AL ALGORITMO GBFS DE a.py
                h_f = lambda n: self.heuristicas_dinamicas.get(n, 0)
                res = ia.gbfs((0,0), meta_f, vecinos_lab, h_f, on_step=step_laberinto)
            
            if res:
                # --- NUEVO: Log de la ruta encontrada ---
                self.log("--- RESULTADO FINAL ---")
                self.log(f"La ruta realizada es: {res}")
                self.log("-----------------------\n")
                
                
                if "A*" in algo:
                    costo_g_total = sum(self.costos_dinamicos.get(nodo, 0) for nodo in res)
                    heuristica_final = self.heuristicas_dinamicas.get(META_LABERINTO, 0)
                    costo_f_total = costo_g_total + heuristica_final
                    self.log(f"Costo Total de g (Ruta acumulada de pesos): {costo_g_total}")
                elif "GBFS" in algo:
                    costo_g_total = sum(self.costos_dinamicos.get(nodo, 0) for nodo in res)
                    self.log(f"Costo Total real de la ruta voraz (Suma de pesos g): {costo_g_total}")
            else:
                self.log("No se encontró una ruta hacia la meta.")

        # --- EJECUCIONES DE SOKOBAN ---
        elif juego == "Sokoban":
            def vec_sok(e):
                (jr, jc), (cr, cc) = e; r = []
                for dr, dc in [(1,0), (-1,0), (0,1), (0,-1)]:
                    njr, njc = jr+dr, jc+dc
                    if 0 <= njr < 3 and 0 <= njc < 3:
                        if (njr, njc) == (cr, cc):
                            if 0 <= cr+dr < 3 and 0 <= cc+dc < 3: r.append(((njr, njc), (cr+dr, cc+dc)))
                        else: r.append(((njr, njc), (cr, cc)))
                return r
                
            def step_sokoban(paso, estructura, actual, camino):
                if isinstance(estructura[0], tuple) and len(estructura[0]) == 2 and isinstance(estructura[0][0], tuple):
                    cajas_en_cola = [est[1] for est in estructura]
                    self.log(f"[Paso {paso}] Caja en posiciones: {cajas_en_cola}")
                else:
                    self.log(f"[Paso {paso}] Estado: {estructura}")
                self.dibujar_sokoban(actual[0], actual[1])
                time.sleep(0.7)
                
            meta_sok = lambda e: e[1] == META_SOKOBAN
            h_sok = lambda e: abs(e[1][0]-META_SOKOBAN[0]) + abs(e[1][1]-META_SOKOBAN[1]) + abs(e[0][0]-e[1][0]) + abs(e[0][1]-e[1][1])
            
            if "BFS" in algo:
                ia.bfs(((0,0), (1,1)), meta_sok, vec_sok, on_step=step_sokoban)
            else:
                ia.a_star(((0,0), (1,1)), meta_sok, vec_sok, h_sok, on_step=step_sokoban)
            self.log("\n¡Sokoban terminado con éxito!")

        # --- EJECUCIONES DE 8 REINAS ---
        elif juego == "8 Reinas":
            def calcula_ataques(tab):
                at = 0
                for i in range(len(tab)):
                    for j in range(i+1, len(tab)):
                        if tab[i] == tab[j] or abs(tab[i]-tab[j]) == abs(i-j): at += 1
                return at
                
            if "Hill" in algo:
                ia.hill_climbing_reinas(calcula_ataques, on_step=step_reinas)
            elif "Recocido" in algo:
                ia.recocido_simulado_reinas(calcula_ataques, on_step=step_reinas)
            else:
                def vecinos_reinas(tab):
                    if len(tab) >= 8: return []
                    col = len(tab); validos = []
                    for f in range(8):
                        seguro = True
                        for c in range(col):
                            if tab[c] == f or abs(tab[c]-f) == abs(c-col): seguro = False; break
                        if seguro: validos.append(tab + [f])
                    return validos
                ia.dfs([], lambda t: len(t) == 8, vecinos_reinas, 
                       on_step=lambda paso, estructura, actual, camino: step_reinas(paso, actual, calcula_ataques(actual)))

        # --- EJECUCIONES DE GATO ---
        elif juego == "Gato (Tic-Tac-Toe)":
            def eval_gato(t):
                for l in [[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8],[0,4,8],[2,4,6]]:
                    if t[l[0]] == t[l[1]] == t[l[2]] and t[l[0]] != ' ': return 1 if t[l[0]] == 'X' else -1
                return 0
                
            tablero = [' '] * 9
            p_jug = random.choice(['X', 'O'])
            casilla = random.randint(0, 8)
            tablero[casilla] = p_jug
            self.dibujar_gato(tablero)
            self.log(f"Primer tiro aleatorio: '{p_jug}' en la casilla {casilla}")
            time.sleep(1.0)
            
            turno = 'O' if p_jug == 'X' else 'X'
            while ' ' in tablero and eval_gato(tablero) == 0:
                disponibles = [i for i, v in enumerate(tablero) if v == ' ']
                mejor_mov = -1
                if turno == 'X':
                    val_m = -float('inf')
                    for m in disponibles:
                        tablero[m] = 'X'
                        v = ia.minimax(tablero, False, eval_gato, lambda t: [i for i, val in enumerate(t) if val == ' '])
                        tablero[m] = ' '
                        if v > val_m: val_m = v; mejor_mov = m
                else:
                    val_m = float('inf')
                    for m in disponibles:
                        tablero[m] = 'O'
                        v = ia.minimax(tablero, True, eval_gato, lambda t: [i for i, val in enumerate(t) if val == ' '])
                        tablero[m] = ' '
                        if v < val_m: val_m = v; mejor_mov = m
                        
                tablero[mejor_mov] = turno
                self.dibujar_gato(tablero)
                self.log(f"-> Símbolo '{turno}' puesto en la casilla {mejor_mov}")
                turno = 'O' if turno == 'X' else 'X'
                time.sleep(0.9)
            self.log(f"\nPartida Concluida. Estado de utilidad final: {eval_gato(tablero)}")

        self.proceso_activo = False

if __name__ == "__main__":
    app = AppSimulador()
    app.after(500, lambda: app.combo_juego.set("Laberinto (Frozen Lake)"))
    app.after(500, lambda: app.actualizar_algoritmos(None))
    app.mainloop()