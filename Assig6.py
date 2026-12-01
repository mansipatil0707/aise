# CSP using Backtracking - Map Coloring

def is_safe(graph, colors, node, color):
    # Check whether any neighbor has the same color
    for neighbor in graph[node]:
        if colors.get(neighbor) == color:
            return False
    return True


def backtracking(graph, colors, color_list):
    # If all nodes are colored
    if len(colors) == len(graph):
        return True

    # Find an uncolored node
    for node in graph:
        if node not in colors:
            break

    # Try every available color
    for color in color_list:

        if is_safe(graph, colors, node, color):
            colors[node] = color

            # Recursively color remaining nodes
            if backtracking(graph, colors, color_list):
                return True

            # Backtrack
            del colors[node]

    return False


def main():

    print("---- CSP MAP COLORING USING BACKTRACKING ----")

    # Number of regions
    while True:
        try:
            n = int(input("Enter number of regions: "))
            if n <= 0:
                print("Please enter a positive integer.")
                continue
            break
        except ValueError:
            print("Please enter a valid integer.")

    graph = {}

    # Enter region names
    print("\nEnter region names:")
    for i in range(n):
        while True:
            region = input(f"Region {i + 1}: ").strip()
            if region == "":
                print("Region name cannot be empty.")
                continue
            if region in graph:
                print(f"'{region}' already entered. Please enter a different name.")
                continue
            graph[region] = []
            break

    # Number of connections
    while True:
        try:
            e = int(input("\nEnter number of neighboring connections: "))
            if e < 0:
                print("Please enter a non-negative integer.")
                continue
            break
        except ValueError:
            print("Please enter a valid integer.")

    print("\nEnter connections (e.g., A B):")

    for i in range(e):
        while True:
            edge = input(f"Connection {i + 1}: ").split()

            if len(edge) != 2:
                print("Please enter exactly two region names.")
                continue

            u, v = edge

            if u not in graph or v not in graph:
                print("Region not found. Please enter valid region names.")
                continue

            if u == v:
                print("A region cannot be connected to itself.")
                continue

            if v in graph[u]:
                print(f"Connection between {u} and {v} already entered.")
                continue

            graph[u].append(v)
            graph[v].append(u)

            break

    # Number of colors
    while True:
        try:
            c = int(input("\nEnter number of colors: "))
            if c <= 0:
                print("Please enter a positive integer.")
                continue
            break
        except ValueError:
            print("Please enter a valid integer.")

    color_list = []

    print("\nEnter color names:")

    for i in range(c):
        while True:
            color = input(f"Color {i + 1}: ").strip()
            if color == "":
                print("Color name cannot be empty.")
                continue
            if color in color_list:
                print(f"'{color}' already entered. Please enter a different color.")
                continue
            color_list.append(color)
            break

    # Solve CSP
    colors = {}

    if backtracking(graph, colors, color_list):

        print("\n--- Map Coloring Solution ---")

        for region in sorted(colors):
            print(region, "->", colors[region])

    else:
        print("\nNo solution exists with the given colors.")


if __name__ == "__main__":
    main()