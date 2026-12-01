"""
Assignment 5: Hill Climbing Algorithm
Optimization problem: N-Queens (default 8-Queens)


"""

import random  

def heuristic_cost(state):
    """
    Number of pairs of queens attacking each other.
    Cost = 0 means a perfect solution (goal state).
    """
    n = len(state)
    conflicts = 0
    for i in range(n):
        for j in range(i + 1, n):
            # same row
            if state[i] == state[j]:
                conflicts += 1
            # same diagonal
            if abs(state[i] - state[j]) == abs(i - j):
                conflicts += 1
    return conflicts


def get_neighbors(state):
    """
    Generate all neighbor states by moving one queen to a
    different row within its own column.
    """
    n = len(state)
    neighbors = []
    for col in range(n):
        for row in range(n):
            if row != state[col]:
                new_state = state.copy()
                new_state[col] = row
                neighbors.append(new_state)
    return neighbors


def hill_climbing(n, max_restarts=100, verbose=True):
    """
    Steepest-ascent (steepest-descent, since we minimize conflicts)
    hill climbing with random restarts to escape local optima.
    """
    total_steps = 0

    for restart in range(1, max_restarts + 1):
        current = [random.randint(0, n - 1) for _ in range(n)]
        current_cost = heuristic_cost(current)

        if verbose:
            print(f"\nRestart {restart}: initial state {current}, cost = {current_cost}")

        while True:
            if current_cost == 0:
                if verbose:
                    print(f"Solution found after {total_steps} total steps "
                          f"({restart} restart(s)).")
                return current, total_steps, restart

            neighbors = get_neighbors(current)
            neighbor_costs = [(heuristic_cost(s), s) for s in neighbors]
            best_cost, best_state = min(neighbor_costs, key=lambda x: x[0])

            if best_cost >= current_cost:
                if verbose:
                    print(f"  Stuck at local optimum, cost = {current_cost}. Restarting...")
                break

            current, current_cost = best_state, best_cost
            total_steps += 1
            if verbose:
                print(f"  Step {total_steps}: moved to {current}, cost = {current_cost}")

    if verbose:
        print(f"\nNo solution found in {max_restarts} restarts.")
    return None, total_steps, max_restarts


def print_board(state):
    n = len(state)
    for row in range(n):
        line = ""
        for col in range(n):
            line += " Q " if state[col] == row else " . "
        print(line)


def main():
    print("---- Hill Climbing: N-Queens Problem ----")

    while True:
        try:
            n = int(input("Enter number of queens (board size, e.g. 8): "))
            if n < 4:
                print("Please enter a value of 4 or more (N-Queens has no solution below 4).")
                continue
            break
        except ValueError:
            print("Please enter a valid integer.")

    solution, steps, restarts = hill_climbing(n)

    print("\n---- Result ----")
    if solution:
        print(f"Final state (row of queen in each column): {solution}")
        print(f"Total steps taken: {steps}")
        print(f"Number of restarts needed: {restarts}")
        print("\nBoard:")
        print_board(solution)
    else:
        print("No solution found. Try increasing max_restarts.")


if __name__ == "__main__":
    main()