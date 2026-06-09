import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import math
import heapq
from collections import deque

# 1. COORDENADAS Y CONEXIONES (GRAFO REAL)
capitales = {
    "Amazonas": (420, 180), "Áncash": (320, 310), "Apurímac": (470, 470),
    "Arequipa": (480, 560), "Ayacucho": (430, 440), "Cajamarca": (280, 230),
    "Callao": (275, 410), "Cusco": (550, 460), "Huancavelica": (390, 430),
    "Huánuco": (400, 310), "Ica": (350, 490), "Junín": (420, 380),
    "La Libertad": (270, 280), "Lambayeque": (220, 240), "Lima": (300, 410),
    "Loreto": (550, 150), "Madre de Dios": (700, 430), "Moquegua": (530, 620),
    "Pasco": (410, 350), "Piura": (190, 190), "Puno": (630, 560),
    "San Martín": (430, 240), "Tacna": (580, 670), "Tumbes": (170, 120),
    "Ucayali": (550, 330)
}

# Definimos qué regiones están conectadas (Aristas del grafo)
conexiones = [
    ("Tumbes", "Piura"), ("Piura", "Lambayeque"), ("Lambayeque", "Cajamarca"),
    ("Lambayeque", "La Libertad"), ("La Libertad", "Áncash"), ("Áncash", "Lima"),
    ("Lima", "Callao"), ("Lima", "Ica"), ("Ica", "Arequipa"), ("Arequipa", "Moquegua"),
    ("Moquegua", "Tacna"), ("Cajamarca", "Amazonas"), ("Amazonas", "San Martín"),
    ("San Martín", "Loreto"), ("San Martín", "Huánuco"), ("Huánuco", "Pasco"),
    ("Pasco", "Junín"), ("Junín", "Huancavelica"), ("Huancavelica", "Ayacucho"),
    ("Ayacucho", "Apurímac"), ("Apurímac", "Cusco"), ("Cusco", "Puno"),
    ("Puno", "Arequipa"), ("Cusco", "Madre de Dios"), ("Junín", "Ucayali"),
    ("Áncash", "Huánuco"), ("Ayacucho", "Ica")
]

# Crear el grafo con pesos (distancia Euclidiana como base)
grafo = {c: {} for c in capitales}
for c1, c2 in conexiones:
    d = math.sqrt((capitales[c1][0]-capitales[c2][0])**2 + (capitales[c1][1]-capitales[c2][1])**2)
    grafo[c1][c2] = d
    grafo[c2][c1] = d

# 2. ALGORITMOS
def dijkstra(inicio, fin):
    distancias = {nodo: float('inf') for nodo in grafo}
    distancias[inicio] = 0
    padres = {inicio: None}
    cola = [(0, inicio)]
    while cola:
        (d, nodo) = heapq.heappop(cola)
        if nodo == fin: break
        for vecino, peso in grafo[nodo].items():
            nueva_dist = d + peso
            if nueva_dist < distancias[vecino]:
                distancias[vecino] = nueva_dist
                padres[vecino] = nodo
                heapq.heappush(cola, (nueva_dist, vecino))
    return reconstruir_camino(padres, fin)

def bfs(inicio, fin): # Busca ruta con menos paradas
    cola = deque([[inicio]])
    visitados = {inicio}
    while cola:
        camino = cola.popleft()
        nodo = camino[-1]
        if nodo == fin: return camino
        for vecino in grafo[nodo]:
            if vecino not in visitados:
                visitados.add(vecino)
                cola.append(camino + [vecino])
    return None

def a_star(inicio, fin):
    def heuristica(n): # Distancia al objetivo
        return math.sqrt((capitales[n][0]-capitales[fin][0])**2 + (capitales[n][1]-capitales[fin][1])**2)
    cola = [(0, inicio)]
    padres = {inicio: None}
    g_score = {nodo: float('inf') for nodo in grafo}; g_score[inicio] = 0
    while cola:
        _, nodo = heapq.heappop(cola)
        if nodo == fin: break
        for vecino, peso in grafo[nodo].items():
            tentative_g = g_score[nodo] + peso
            if tentative_g < g_score[vecino]:
                padres[vecino] = nodo
                g_score[vecino] = tentative_g
                f_score = tentative_g + heuristica(vecino)
                heapq.heappush(cola, (f_score, vecino))
    return reconstruir_camino(padres, fin)

def reconstruir_camino(padres, fin):
    camino = []
    actual = fin
    while actual:
        camino.append(actual)
        actual = padres.get(actual)
    return camino[::-1]

# 3. INTERFAZ
root = tk.Tk()
root.title("Rutas Pro Perú - Multi-Algoritmo")
root.geometry("1100x850")

panel = tk.Frame(root); panel.pack(pady=10)
origen_cb = ttk.Combobox(panel, values=list(capitales.keys()), width=15); origen_cb.grid(row=0, column=1, padx=5)
destino_cb = ttk.Combobox(panel, values=list(capitales.keys()), width=15); destino_cb.grid(row=0, column=3, padx=5)
algo_cb = ttk.Combobox(panel, values=["Dijkstra (KM)", "A* (Rápido)", "BFS (Menos Escalas)"], width=20)
algo_cb.grid(row=0, column=5, padx=5); algo_cb.current(0)

canvas = tk.Canvas(root, width=900, height=700, bg="white"); canvas.pack()

try:
    img = Image.open("assets/peru.png").resize((900, 700))
    mapa_img = ImageTk.PhotoImage(img)
    canvas.create_image(450, 350, image=mapa_img)
except: canvas.create_rectangle(0,0,900,700, fill="#eee")

def dibujar():
    canvas.delete("ruta")
    o, d, modo = origen_cb.get(), destino_cb.get(), algo_cb.get()
    if o not in capitales or d not in capitales: return
    
    if "Dijkstra" in modo: camino = dijkstra(o, d)
    elif "A*" in modo: camino = a_star(o, d)
    else: camino = bfs(o, d)

    dist_total = 0
    for i in range(len(camino)-1):
        p1, p2 = camino[i], camino[i+1]
        x1, y1 = capitales[p1]; x2, y2 = capitales[p2]
        dist_total += math.sqrt((x2-x1)**2 + (y2-y1)**2)
        canvas.create_line(x1, y1, x2, y2, fill="blue", width=4, tags="ruta")
        # Puntos de escala
        canvas.create_oval(x1-3, y1-3, x1+3, y1+3, fill="yellow", tags="ruta")

    # Mostrar info final
    mx, my = capitales[camino[len(camino)//2]]
    canvas.create_text(mx, my-20, text=f"Ruta: {int(dist_total*2.2)} km", font=("Arial", 12, "bold"), fill="red", tags="ruta")

for n, (x, y) in capitales.items():
    canvas.create_oval(x-4, y-4, x+4, y+4, fill="red")
    canvas.create_text(x, y+12, text=n, font=("Arial", 7, "bold"), anchor="n")

tk.Button(panel, text="CALCULAR", command=dibujar, bg="black", fg="white").grid(row=0, column=6, padx=10)
root.mainloop()
