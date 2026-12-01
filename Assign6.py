def read_positive_int(prompt):
    while True:
        raw = input(prompt).strip()
        try:
            value = int(raw)
        except ValueError:
            print("  Invalid input: please enter a whole number.")
            continue
        if value <= 0:
            print("  Invalid input: the number must be greater than 0.")
            continue
        return value


def read_regions(n):
    regions = []
    while len(regions) < n:
        name = input(f"Enter region {len(regions) + 1} name: ").strip()
        if not name:
            print("  Invalid input: region name cannot be empty.")
        elif " " in name:
            print("  Invalid input: region name cannot contain spaces.")
        elif name in regions:
            print(f"  Invalid input: '{name}' was already entered.")
        else:
            regions.append(name)
    return regions


def read_neighbors(region, regions):
    while True:
        raw = input(
            f"Enter neighbors of {region} separated by spaces "
            f"(leave blank for none): "
        ).split()

        unknown = [r for r in raw if r not in regions]
        if unknown:
            print(f"  Unknown region(s): {', '.join(unknown)}. "
                  f"Valid regions: {', '.join(regions)}")
            continue
        if region in raw:
            print(f"  A region cannot be its own neighbor ('{region}').")
            continue

        # remove duplicates while keeping order
        return list(dict.fromkeys(raw))


def read_colors():
    while True:
        colors = input("Enter available colors separated by spaces: ").split()
        colors = list(dict.fromkeys(colors))  # drop duplicates
        if not colors:
            print("  Invalid input: enter at least one color.")
            continue
        return colors


def make_symmetric(graph):
    """If A lists B as a neighbor, make sure B lists A too."""
    for region in list(graph):
        for neighbor in graph[region]:
            if region not in graph[neighbor]:
                graph[neighbor].append(region)
                print(f"  Note: added '{region}' as a neighbor of '{neighbor}' "
                      f"(adjacency is mutual).")


def solve_map_coloring(regions, graph, colors):
    coloring = {}

    def is_safe(region, color):
        return all(coloring.get(nb) != color for nb in graph[region])

    def solve(index):
        if index == len(regions):
            return True
        region = regions[index]
        for color in colors:
            if is_safe(region, color):
                coloring[region] = color
                if solve(index + 1):
                    return True
                del coloring[region]
        return False

    return coloring if solve(0) else None


def main():
    n = read_positive_int("Enter number of regions: ")
    regions = read_regions(n)

    graph = {region: read_neighbors(region, regions) for region in regions}
    make_symmetric(graph)

    colors = read_colors()

    solution = solve_map_coloring(regions, graph, colors)

    if solution:
        print("\nMap Coloring Solution:")
        for region in regions:
            print(region, ":", solution[region])
    else:
        print(f"\nNo solution exists with {len(colors)} color(s)!")


if __name__ == "__main__":
    main()