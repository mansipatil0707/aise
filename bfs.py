from collections import deque, defaultdict


def bfs(graph, start):
    visited = set()
    queue = deque([start])
    visited.add(start)

    traversal_order = []

    while queue:
        node = queue.popleft()
        traversal_order.append(node)

        for neighbor in sorted(graph[node]):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)

    return traversal_order


def build_graph():
    graph = defaultdict(list)

    while True:
        try:
            n = int(input("Enter number of edges: "))

            if n < 0:
                print("Please enter a non-negative integer.")
                continue

            break

        except ValueError:
            print("Invalid input. Please enter an integer.")

    print("Enter each edge as two space-separated nodes (e.g., A B):")

    for i in range(n):
        while True:
            edge = input(f"Edge {i + 1}: ").split()

            if len(edge) != 2:
                print("Please enter exactly two nodes separated by a space.")
                continue

            u, v = edge

            # Undirected graph
            graph[u].append(v)
            graph[v].append(u)

            break

    return graph


def main():
    print("---- BFS Graph Traversal ----")

    graph = build_graph()

    start_node = input("Enter starting node: ").strip()

    if start_node not in graph:
        print(f"Node '{start_node}' not found in the graph.")
        return

    traversal_order = bfs(graph, start_node)

    print("\nBFS Traversal Order:", " -> ".join(traversal_order))


if __name__ == "__main__":
    main()