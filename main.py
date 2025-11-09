import tkinter as tk
from tkinter import ttk, messagebox
import math
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import heapq

city_coords = {
    'Delhi': (28.61, 77.23), 'Jaipur': (26.91, 75.79), 'Agra': (27.18, 78.01),
    'Lucknow': (26.85, 80.95), 'Kanpur': (26.45, 80.33), 'Chandigarh': (30.74, 76.79),
    'Amritsar': (31.63, 74.87), 'Shimla': (31.10, 77.17), 'Mumbai': (19.07, 72.87),
    'Pune': (18.52, 73.85), 'Nagpur': (21.15, 79.08), 'Bhopal': (23.25, 77.41),
    'Indore': (22.72, 75.86), 'Ahmedabad': (23.02, 72.57), 'Surat': (21.17, 72.83),
    'Kolkata': (22.57, 88.36), 'Patna': (25.61, 85.14), 'Ranchi': (23.36, 85.33),
    'Bhubaneswar': (20.27, 85.84), 'Hyderabad': (17.38, 78.49), 'Chennai': (13.08, 80.27),
    'Bangalore': (12.97, 77.59), 'Mysore': (12.30, 76.65), 'Cochin': (9.97, 76.28),
    'Goa': (15.49, 73.82)
}
graph = {
    'Delhi': {'Jaipur': 270, 'Agra': 210, 'Chandigarh': 250, 'Lucknow': 500},
    'Jaipur': {'Delhi': 270, 'Ahmedabad': 650, 'Indore': 600},
    'Agra': {'Delhi': 210, 'Lucknow': 330, 'Bhopal': 500},
    'Lucknow': {'Kanpur': 90, 'Patna': 530, 'Delhi': 500},
    'Kanpur': {'Lucknow': 90, 'Bhopal': 580},
    'Chandigarh': {'Shimla': 115, 'Amritsar': 230, 'Delhi': 250},
    'Amritsar': {'Chandigarh': 230},
    'Shimla': {'Chandigarh': 115},
    'Mumbai': {'Pune': 150, 'Goa': 590, 'Surat': 280},
    'Pune': {'Mumbai': 150, 'Hyderabad': 560, 'Goa': 450},
    'Nagpur': {'Bhopal': 360, 'Hyderabad': 500},
    'Bhopal': {'Indore': 190, 'Agra': 500, 'Nagpur': 360},
    'Indore': {'Jaipur': 600, 'Bhopal': 190, 'Ahmedabad': 400},
    'Ahmedabad': {'Jaipur': 650, 'Surat': 270},
    'Surat': {'Mumbai': 280, 'Ahmedabad': 270},
    'Kolkata': {'Patna': 580, 'Bhubaneswar': 440},
    'Patna': {'Lucknow': 530, 'Kolkata': 580, 'Ranchi': 320},
    'Ranchi': {'Patna': 320, 'Bhubaneswar': 470},
    'Bhubaneswar': {'Ranchi': 470, 'Hyderabad': 1000, 'Kolkata': 440},
    'Hyderabad': {'Pune': 560, 'Nagpur': 500, 'Chennai': 630, 'Bhubaneswar': 1000},
    'Chennai': {'Bangalore': 340, 'Hyderabad': 630, 'Cochin': 690},
    'Bangalore': {'Mysore': 150, 'Chennai': 340, 'Goa': 560},
    'Mysore': {'Bangalore': 150, 'Cochin': 420},
    'Cochin': {'Mysore': 420, 'Chennai': 690},
    'Goa': {'Mumbai': 590, 'Bangalore': 560, 'Pune': 450}
}
def heuristic(a, b):
    lat1, lon1 = city_coords[a]
    lat2, lon2 = city_coords[b]
    return math.sqrt((lat1 - lat2)**2 + (lon1 - lon2)**2) * 111

def bfs_paths(start, goal):
    queue = [(0, start, [start])]  # (total_distance, city, path)
    paths = []
    visited = set()

    while queue:
        dist, node, path = heapq.heappop(queue)
        if node == goal:
            paths.append((path, dist))
            if len(paths) >= 5:
                break
        if node in visited:
            continue
        visited.add(node)
        for nxt, cost in graph[node].items():
            if nxt not in path:
                heapq.heappush(queue, (dist + cost, nxt, path + [nxt]))

    return sorted(paths, key=lambda x: x[1])[:5]

def a_star_all_paths(start, goal):
    paths = []
    open_set = [(start, [start], 0)]
    while open_set:
        current, path, g_cost = open_set.pop(0)
        if current == goal:
            paths.append((path, g_cost))
            continue
        for neighbor, dist in graph.get(current, {}).items():
            if neighbor not in path:
                open_set.append((neighbor, path + [neighbor], g_cost + dist))
        open_set.sort(key=lambda x: x[2] + heuristic(x[0], goal))
    return paths

def draw_graph(canvas_frame, highlight_path=None):
    for widget in canvas_frame.winfo_children():
        widget.destroy()

    G = nx.Graph()
    for city, connections in graph.items():
        for connected, dist in connections.items():
            G.add_edge(city, connected, weight=dist)

    pos = {city: (lon, lat) for city, (lat, lon) in city_coords.items()}
    fig, ax = plt.subplots(figsize=(8, 6))
    nx.draw(G, pos, with_labels=True, node_color='lightblue', node_size=600, font_size=8, ax=ax)
    nx.draw_networkx_edge_labels(G, pos, edge_labels=nx.get_edge_attributes(G, 'weight'), font_size=7)

    if highlight_path:
        path_edges = list(zip(highlight_path, highlight_path[1:]))
        nx.draw_networkx_edges(G, pos, edgelist=path_edges, edge_color='red', width=3, ax=ax)

    canvas = FigureCanvasTkAgg(fig, master=canvas_frame)
    canvas.draw()
    canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

def find_paths():
    start = source_var.get()
    goal = dest_var.get()

    if not start or not goal:
        messagebox.showwarning("Input Error", "Please select both source and destination cities.")
        return
    if start == goal:
        messagebox.showwarning("Invalid", "Source and Destination cannot be the same.")
        return

    bfs_result = bfs_paths(start, goal)
    a_star_result = a_star_all_paths(start, goal)

    if not bfs_result:
        messagebox.showerror("No Path", f"No route found between {start} and {goal}.")
        return

    bfs_result.sort(key=lambda x: x[1])
    a_star_result.sort(key=lambda x: x[1])

    bfs_top5 = bfs_result[:5]
    a_star_top5 = a_star_result[:5]

    bfs_best_path, bfs_best_dist = bfs_top5[0]
    a_star_best_path, a_star_best_dist = a_star_top5[0]
    better_path, better_dist = (bfs_best_path, bfs_best_dist) if bfs_best_dist < a_star_best_dist else (a_star_best_path, a_star_best_dist)

    result_text.config(state="normal")
    result_text.delete("1.0", tk.END)

    result_text.insert(tk.END, "📘 BFS: Top 5 Paths\n-------------------------------\n")
    for i, (path, dist) in enumerate(bfs_top5, 1):
        result_text.insert(tk.END, f"{i}. {' -> '.join(path)}  |  Distance: {dist} km\n")

    result_text.insert(tk.END, "\n📗 A*: Top 5 Paths\n-------------------------------\n")
    for i, (path, dist) in enumerate(a_star_top5, 1):
        result_text.insert(tk.END, f"{i}. {' -> '.join(path)}  |  Distance: {dist:.2f} km\n")

    result_text.insert(tk.END, "\n✅ Optimal Path\n-------------------------------\n")
    result_text.insert(tk.END, f"{' -> '.join(better_path)}  |  Distance: {better_dist:.2f} km\n")

    result_text.config(state="disabled")

    draw_graph(graph_frame, better_path)

root = tk.Tk()
root.title("City Route Finder - BFS vs A* (Top 5 Paths)")
root.geometry("1100x700")
root.configure(bg="#EAF0F1")

top_frame = tk.Frame(root, bg="#EAF0F1")
top_frame.pack(pady=10)

tk.Label(top_frame, text="Source City:", bg="#EAF0F1", font=("Arial", 11, "bold")).grid(row=0, column=0, padx=5)
source_var = tk.StringVar()
source_menu = ttk.Combobox(top_frame, textvariable=source_var, values=list(graph.keys()), state="readonly", width=20)
source_menu.grid(row=0, column=1, padx=10)

tk.Label(top_frame, text="Destination City:", bg="#EAF0F1", font=("Arial", 11, "bold")).grid(row=0, column=2, padx=5)
dest_var = tk.StringVar()
dest_menu = ttk.Combobox(top_frame, textvariable=dest_var, values=list(graph.keys()), state="readonly", width=20)
dest_menu.grid(row=0, column=3, padx=10)

tk.Button(top_frame, text="Find Paths", command=find_paths, bg="#3498DB", fg="white", font=("Arial", 11, "bold")).grid(row=0, column=4, padx=15)

graph_frame = tk.Frame(root, bg="#FFFFFF", relief="ridge", borderwidth=2)
graph_frame.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)

result_text = tk.Text(root, height=10, font=("Consolas", 11), bg="#F8F9F9", relief="sunken", wrap="word")
result_text.pack(padx=20, pady=10, fill=tk.X)
result_text.config(state="disabled")

draw_graph(graph_frame)
root.mainloop()
