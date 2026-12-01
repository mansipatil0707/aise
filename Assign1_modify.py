class VacuumCleanerAgent:

    def __init__(self):
        self.n = int(input("Enter the number of rooms: "))

        self.rooms = []

        for i in range(self.n):
            status = int(input(f"Enter status of Room {i+1} (0=Dirty, 1=Clean): "))
            self.rooms.append(status)

        self.actions = []

    def display_rooms(self):
        print("\nRoom Status")
        print("-" * 35)

        for i in range(self.n):
            status = "Clean" if self.rooms[i] == 1 else "Dirty"
            print(f"Room {i+1}: {status}")

        print("-" * 35)

    def start(self):
        self.display_rooms()

        for i in range(self.n):
            print(f"\nCurrent Room       : {i+1}")

            if self.rooms[i] == 0:
                print("Current Percept : Dirty")
                print(f"Planned Sequence : [{i+1}]")
                print("Action Taken    : Suck")

                self.rooms[i] = 1
                self.actions.append(f"Room {i+1} -> Suck")

            else:
                print("Current Percept : Clean")
                print(f"Planned Sequence : [{i+1}]")
                print("Action Taken    : No Action")

                self.actions.append(f"Room {i+1} -> No Action")

            print("-" * 40)

        print("\nALL ROOMS ARE CLEAN")

        print("\nAction History")
        print("-" * 35)

        for i, action in enumerate(self.actions, 1):
            print(f"{i}. {action}")


agent = VacuumCleanerAgent()
agent.start()