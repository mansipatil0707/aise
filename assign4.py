"""
Assignment 4: Greedy Best-First Search and A* Search
Implementation for shortest path finding (user input version)
"""

import heapq
from collections import defaultdict


class Graph:
    def __init__(self):
        self.edges = defaultdict(list)   
        self.heuristics = {}             

    def add_edge(self, u, v, cost):
        self.edges[u].append((v, cost))
        self.edges[v].append((u, cost))  

    def set_heuristic(self, node, value):
        self.heuristics[node] = value

    def get_neighbors(self, node):
        return self.edges.get(node, [])


def greedy_best_first_search(graph, start, goal):
    visited = set()
    frontier = [(graph.heuristics[start], start)]
    parent = {start: None}

    print("\n--- Greedy Best-First Search ---")

    while frontier:
        h, node = heapq.heappop(frontier)

        if node in visited:
            continue
        visited.add(node)
        print(f"Visiting: {node} (h={h})")

        if node == goal:
            print("Goal reached!")
            break

        for neighbor, cost in graph.get_neighbors(node):
            if neighbor not in visited:
                if neighbor not in parent:
                    parent[neighbor] = node
                heapq.heappush(frontier, (graph.heuristics[neighbor], neighbor))

    return reconstruct_path(parent, goal)


def a_star_search(graph, start, goal):
    visited = set()
    frontier = [(graph.heuristics[start], start)]
    g_cost = {start: 0}
    parent = {start: None}

    print("\n--- A* Search ---")

    while frontier:
        f, node = heapq.heappop(frontier)

        if node in visited:
            continue
        visited.add(node)
        print(f"Visiting: {node} (g={g_cost[node]}, h={graph.heuristics[node]}, f={f})")

        if node == goal:
            print("Goal reached!")
            break

        for neighbor, cost in graph.get_neighbors(node):
            new_g = g_cost[node] + cost
            if neighbor not in visited and (neighbor not in g_cost or new_g < g_cost[neighbor]):
                g_cost[neighbor] = new_g
                parent[neighbor] = node
                f_new = new_g + graph.heuristics[neighbor]
                heapq.heappush(frontier, (f_new, neighbor))

    return reconstruct_path(parent, goal), g_cost.get(goal)


def reconstruct_path(parent, goal):
    if goal not in parent:
        return None
    path = []
    node = goal
    while node is not None:
        path.append(node)
        node = parent[node]
    path.reverse()
    return path


def build_graph():
    g = Graph()

    while True:
        try:
            n = int(input("Enter number of edges: "))
            if n < 0:
                print("Please enter a non-negative integer.")
                continue
            break
        except ValueError:
            print("Invalid input. Please enter an integer.")

    print("Enter each edge as: node1 node2 cost   (e.g., A B 4)")
    for i in range(n):
        while True:
            parts = input(f"Edge {i + 1}: ").split()
            if len(parts) != 3:
                print("Please enter exactly: node1 node2 cost")
                continue
            u, v, w = parts
            try:
                w = float(w)
                if w < 0:
                    print("Edge cost cannot be negative.")
                    continue
                w = int(w) if w.is_integer() else w
            except ValueError:
                print("Cost must be a number.")
                continue

            g.add_edge(u, v, w)
            break

    return g


def get_heuristics(graph):
    print("\nEnter heuristic value (estimated cost to goal) for each node:")
    for node in graph.edges:
        while True:
            try:
                h = float(input(f"h({node}) = "))
                h = int(h) if h.is_integer() else h
                graph.set_heuristic(node, h)
                break
            except ValueError:
                print("Please enter a number.")


def main():
    print("---- Greedy Best-First Search & A* Search ----")
    graph = build_graph()
    get_heuristics(graph)

    start = input("\nEnter starting node: ").strip()
    if start not in graph.edges:
        print(f"Node '{start}' not found in the graph.")
        return

    goal = input("Enter destination node: ").strip()
    if goal not in graph.edges:
        print(f"Node '{goal}' not found in the graph.")
        return

    # Run Greedy Best-First Search
    greedy_path = greedy_best_first_search(graph, start, goal)
    if greedy_path:
        print("Path (Greedy BFS):", " -> ".join(greedy_path))
    else:
        print("No path found using Greedy BFS.")

    # Run A* Search
    astar_path, astar_cost = a_star_search(graph, start, goal)
    if astar_path:
        print("Path (A*):", " -> ".join(astar_path))
        print("Total cost (A*):", astar_cost)
    else:
        print("No path found using A*.")


if __name__ == "__main__":
    main()