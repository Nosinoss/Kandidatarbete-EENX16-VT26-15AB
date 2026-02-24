import time

class AGV:
    def __init__(self, robot_name, x_pos, y_pos, movement_vector, path, state, priority):
        # state: Används (1) Används inte (0)
        self.pos = {robot_name: (x_pos, y_pos)}
        self.uppdrag = {robot_name: (state, priority)}
        self.last_mission = {robot_name: 0}
        self.path = {robot_name: path}

    def get_time(self, robot_name):
        if self.last_mission[robot_name]:
            return time.time - self.last_mission[robot_name]
        print(f"\nfrom get_time \nAGV Has Never Been Used\n")
        return None 
        

if __name__ == "__main__":
    A=AGV(1, 1, 1, 1, 1, 1, 1)

    A.get_time(1)