import heapq
from collections import defaultdict


def ucs(graph, start, goal):
    frontier = [(0, start)]
    visited = set()
    parent = {start: None}
    cost_so_far = {start: 0}
    traversal_order = []

    while frontier:
        cost, node = heapq.heappop(frontier)

        if node in visited:
            continue
        visited.add(node)
        traversal_order.append((node, cost))

        if node == goal:
            break

        for neighbor, weight in sorted(graph[node]):
            new_cost = cost + weight
            if neighbor not in visited and (neighbor not in cost_so_far or new_cost < cost_so_far[neighbor]):
                cost_so_far[neighbor] = new_cost
                parent[neighbor] = node
                heapq.heappush(frontier, (new_cost, neighbor))

    path = None
    total_cost = None
    if goal in cost_so_far:
        path = []
        node = goal
        while node is not None:
            path.append(node)
            node = parent[node]
        path.reverse()
        total_cost = cost_so_far[goal]

    return traversal_order, path, total_cost


def build_graph():
    graph = defaultdict(list)

    directed_input = input("Is the graph directed? (y/n): ").strip().lower()
    directed = directed_input == 'y'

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
                    print("Edge cost cannot be negative for UCS.")
                    continue
                w = int(w) if w.is_integer() else w
            except ValueError:
                print("Cost must be a number.")
                continue

            graph[u].append((v, w))
            if not directed:
                graph[v].append((u, w))
            else:
                graph[v] 
            break

    return graph


def main():
    print("---- Uniform Cost Search (UCS) ----")
    graph = build_graph()

    start_node = input("Enter starting node: ").strip()
    if start_node not in graph:
        print(f"Node '{start_node}' not found in the graph.")
        return

    goal_node = input("Enter destination node: ").strip()
    if goal_node not in graph:
        print(f"Node '{goal_node}' not found in the graph.")
        return

    traversal_order, path, total_cost = ucs(graph, start_node, goal_node)

    print("\nUCS Traversal Order (node, cumulative cost):")
    print(" -> ".join(f"{node}({cost})" for node, cost in traversal_order))

    if path:
        print(f"\nLowest-cost path from {start_node} to {goal_node}:", " -> ".join(path))
        print(f"Total cost: {total_cost}")
    else:
        print(f"\nNo path found from {start_node} to {goal_node}.")


if __name__ == "__main__":
    main()