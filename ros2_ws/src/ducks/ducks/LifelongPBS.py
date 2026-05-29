import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import random
import time
from collections import deque
import math
import heapq
try:
    from .core_types import *
except:
    from core_types import *


# ================ ROS =======================
try:
    import rclpy
    from rclpy.node import Node
    from std_msgs.msg import String
    try: #Om kör med drönare eller inte.
        from search_msgs.msg import IntruderInfo
        Drones = True
        topic_type = IntruderInfo
        topic_name = 'rc_car_pos'
    except:
        Drones = False
        topic_type = String
        topic_name = 'mocap_intruder'

    import json
    import math
    import numpy as np

    class next_nodes_pubsub(Node):
        def __init__(self):
            super().__init__('my_node')
            self.publisher = self.create_publisher(String, 'nextpos', 10)
            
            self.subscriber = self.create_subscription(
                String,
                'duck_poses',
                self.mocap_callback,
                10
            )
            self.subscriber_intruder = self.create_subscription(
                topic_type, #drones namn 
                topic_name, #rs_car_ps typ
                self.intruder_callback,
                10
            )


            self.mocap_data = None
            if Drones == True:
                self.intruder_visible = None 
                self.intruder_pos = None
            else:
                self.intruder_data = None 
            


        def send_one(self, text):
            msg = String()
            msg.data = text
            self.publisher.publish(msg)
            #self.get_logger().info(f"Skickade: {text}")

        def mocap_callback(self, msg):
            self.mocap_data = json.loads(msg.data)

        def intruder_callback(self, msg):
            if Drones == True:
                self.intruder_visible =  msg.visible 
                self.intruder_pos =  (msg.intruder_pose.position.x, msg.intruder_pose.position.y) 
            else:
                self.intruder_data = json.loads(msg.data)
            
    Reality = True
except:
    Reality = False
    Drones = False



# ======================================================

class Mission:
    def __init__(self, agv_id: int, path: list[int], priority: int = 1):
        self.agv_id = agv_id
        self.path = path
        self.priority = priority
        self.created_at = time.time()


class Event:
    def __init__(self, type: str, agent_a=None, agent_b=None, node = None, edge=None):
        self.type = type            # t.ex. "COLLISION", "NEW_GOAL", "BLOCKED_EDGE", "DEVIATION"
        self.agent_a = agent_a      # AGV‑id
        self.agent_b = agent_b      # AGV‑id (vid kollision)
        self.edge = edge            # (u, v) vid BLOCKED_EDGE
        self.node = node            # node


class Node:
    def __init__(
            self, 
            node_id: NodeID, 
            x: int, 
            y: int):
        
        self.id = node_id
        self.accessible = True
        self.x = x
        self.y = y

    def pos(self) -> Position:
        return (self.x, self.y)

    def move_x(self, amount: int = 1) -> None:
        self.x += amount

    def move_y(self, amount: int = 1) -> None:
        self.y += amount


class Graph:
    def __init__(self):
        self.nodes: dict[NodeID, Node] = {}
        self.adj:   dict[NodeID, dict[NodeID, Weight]] = {}

    # -------------------- Noder ------------------

    def add_node(self, node_id: NodeID, x: int, y: int) -> None:
        self.nodes[node_id] = Node(node_id, x, y)
        self.adj[node_id]   = {}

    def get_node_coord(self, node_id: NodeID) -> Position:
        return self.nodes[node_id].pos()

    def get_all_nodes_coords(self) -> dict[NodeID, Position]:
        return {nid: node.pos() for nid, node in self.nodes.items()}

    # ---------------------- Kanter ----------------------

    def add_edge(
            self, 
            source_id: NodeID, 
            target_id: NodeID, 
            weight:    Weight = 1,
            bidirectional: bool = False) -> None:

        # 1. Lägg till kant i adjacency-listan
        self.adj[source_id][target_id] = weight

        # 2. Om bidirection edge, lägg till ny kant
        if bidirectional == True:
            self.adj[target_id][source_id] = weight

    # ================= Borde tas bort då det är enkelt att räkna fram ===============
    def get_edges(self) -> list[tuple[NodeID, NodeID, float]]:
        edges = []
        for source_id in self.adj.keys():
            for target_id, weight in self.adj[source_id].items():
                edges.append((source_id, target_id, weight))
        return edges

    def get_weight(self, source_id:NodeID, target_id:NodeID) -> Weight:
        return self.adj[source_id][target_id]

    def has_edges(self) -> bool:
        return len(self.adj) > 0

    def get_neighbors(self, node_id: int) -> dict[NodeID, dict[NodeID, Weight]]:
        return list(self.adj[node_id].items())

    def get_neighbors_id(self, node_id: NodeID) -> list[NodeID]:
        return list(self.adj[node_id].keys())

    # ----------------- koordinatförändring -------------------

    def change_node_coord_depending_on_weight(
        self,
        target_id: int,
        direction: str,
        weight: int = 1,
        x_total_amount: int = 5,
        y_total_amount: int = 5
    ):

        y_id = target_id % y_total_amount
        x_id = target_id // y_total_amount

        if direction == "right":
            for x_change_id in range(x_id, x_total_amount):
                node_id = y_id + x_total_amount * x_change_id
                if node_id in self.nodes:
                    for _ in range(weight - 1):
                        self.nodes[node_id].move_x(1)

        elif direction == "upp":
            start = y_id + x_id * y_total_amount
            end = (x_id + 1) * y_total_amount
            for node_id in range(start, end):
                if node_id in self.nodes:
                    for _ in range(weight - 1):
                        self.nodes[node_id].move_y(1)
    
    # =========================================================================================


class GraphBuilder:
    def __init__(self, graph:Graph):
        self.graph = graph
        self.x_max_nodes = 0
        self.y_max_nodes = 0

    def generate(self, x_max_nodes:int, y_max_nodes:int) -> None:
        # Sätter maximala noder i x och y
        self.x_max_nodes = x_max_nodes
        self.y_max_nodes = y_max_nodes

        # Skapar noderna
        self.create_nodes()
        for idx in range(y_max_nodes + 1, 2 * y_max_nodes - 1):
            self.graph.nodes[idx].accessible = False
        for i in range(1, x_max_nodes//3):
            self.create_lane(3 * i - 1)
            for idx in range((1 + 3 * i) * y_max_nodes + 1, (2 + 3 * i) * y_max_nodes - 1):
                self.graph.nodes[idx].accessible = False
        self.create_outer_loop()

        # self.block_random_nodes(count = self.x_max_nodes*self.y_max_nodes//4)
        # self.create_edges()

        # -------- Kontroll vilka noder som är accessible -----------
        # for idx, node in self.graph.nodes.items():
        #     print(f"node_{idx} accessible {node.accessible}")

    def create_nodes(self) -> None:
        centrering_x = self.x_max_nodes/2 -0.5 + 0.5
        centrering_y = self.y_max_nodes/2 -0.5
        for x in range(self.x_max_nodes):
            for y in range(self.y_max_nodes):
                id = self.y_max_nodes * x + y

                self.graph.add_node(id, (x-centrering_x)*0.5,(y-centrering_y)*0.5) #för centering eller andra snabba ändringar

    def create_edges(self) -> None:
        for x in range(self.x_max_nodes):
            for y in range(self.y_max_nodes):
                id = self.y_max_nodes * x + y
                if self.graph.nodes[id].accessible:
                    if x > 0 and y != 0:
                        bellow =  self.y_max_nodes*(x - 1) + y
                        if self.graph.nodes[bellow].accessible:
                            self.graph.add_edge(bellow, id, random.randint(1,1), bidirectional = False)

                    if y > 0 and x != self.x_max_nodes-1:
                        left = self.y_max_nodes*(x) + (y - 1)
                        if self.graph.nodes[left].accessible:
                            self.graph.add_edge(left, id, random.randint(1,1), bidirectional = False)
        return None
    
    def create_outer_loop(self) -> None:
        # 0. Determine outer restrictions
        w, h = self.x_max_nodes, self.y_max_nodes

        # 1. Determine all nodes in the outer loop
        top    = [x for x in range(0, h)]
        right  = [row * h + (h - 1) for row in range(1, w)]
        bottom = [(w - 1) * h + x for x in range(h - 2, -1, -1)]
        left   = [row * h for row in range(w - 2, 0, -1)]

        # 2. Combine into one loop
        ring_nodes = top + right + bottom + left

        # 3. Add edges around the ring
        for i in range(len(ring_nodes) - 1):
            self.graph.add_edge(ring_nodes[i], ring_nodes[i + 1], bidirectional=False)

        # 4. Close the loop
        if ring_nodes:
            self.graph.add_edge(ring_nodes[-1], ring_nodes[0], bidirectional=False)

        self.ring_nodes = ring_nodes

    def create_lane(self, x: int = 0) -> None:
        w, h = self.x_max_nodes, self.y_max_nodes
        line_up = [y + x * h for y in range(0, h)]
        line_down = [- y + (x + 2) * h for y in range(1, h+1)]
        for i in range(len(line_up) - 1):
            self.graph.add_edge(line_up[i], line_up[i + 1], bidirectional=False)
            self.graph.add_edge(line_down[i], line_down[i + 1], bidirectional=False)
        

        for j in range(1, h-1):
            if j % 2 != 0:
                self.graph.add_edge(j + x * h, j + (1 + x) * h, bidirectional=True)
            else:
                self.graph.add_edge(j + (1 + x) * h, j + x * h, bidirectional=True)

    #----------------- Påverkar utseendet av grafen -----------------------
    def remove_random_edges(self, count: int = 10) -> None:
        removed = random.sample(self.get_edges(), count)

        for node_1, node_2, _ in removed:
            if node_2 in self.adj[node_1]:
                del self.adj[node_1][node_2]
            if node_1 in self.adj[node_2]:
                del self.adj[node_2][node_1]
    
    def block_random_nodes(self, count: int = 10):
        w, h = self.x_max_nodes, self.y_max_nodes

        # 1. Compute border nodes locally
        top = [x for x in range(0, w)]
        right = [row * w + (w - 1) for row in range(1, h)]
        bottom = [(h - 1) * w + x for x in range(w - 2, -1, -1)]
        left = [row * w for row in range(h - 2, 0, -1)]

        allowed = set(top + right + bottom + left)

        # 2. List all nodes that are NOT on the border
        Not_border = [k for k in self.graph.nodes.keys() if k not in allowed]

        # 3. Pick n random nodes not in border to block
        to_block = random.sample(Not_border, count)

        for key in to_block:
            self.graph.nodes[key].accessible = False

    def block_node(self, id_to_block: int):
        self.graph.nodes[id_to_block].accessible = False


class GraphPlotter:     
    def __init__(self, graph: Graph):
        self.graph = graph

    def plot_graph(self):
        if not self.graph.has_edges():
            raise ValueError("No edges")
        
        nodes_dict = self.graph.get_all_nodes_coords()
        self._plot_nodes(nodes_dict)
        self._plot_edges(nodes_dict)

        plt.xlabel("X")
        plt.ylabel("Y")
        plt.title("Graph")

    def _plot_nodes(self, nodes_dict):
        node_x_coords = [coords[0] for coords in nodes_dict.values()]
        node_y_coords = [coords[1] for coords in nodes_dict.values()]
        plt.scatter(node_x_coords, node_y_coords, s = 50, zorder=2)
        return None
    
    def _plot_edges(self, nodes_dict):
        edges = []
        node_ids = list(nodes_dict.keys())

        for source_id in node_ids:
            target_ids = self.graph.get_neighbors_id(source_id)
            (x_start, y_start) = self.graph.get_node_coord(source_id)

            for target_id in target_ids:
                (x_end, y_end) = self.graph.get_node_coord(target_id)
                weight = self.graph.get_weight(source_id, target_id)
                edges.append((source_id, target_id, weight))

        x_start_list,    y_start_list = zip(*(self.graph.get_node_coord(source_id) for source_id, target_id, weight in edges))
        x_end_list,      y_end_list   = zip(*(self.graph.get_node_coord(target_id) for source_id, target_id, weight in edges))
        weight_list                   = [weight                                     for source_id, target_id, weight in edges]

        for x_start, y_start, x_end, y_end, weight in zip(x_start_list, y_start_list, x_end_list, y_end_list, weight_list):
            plt.arrow(
                x_start, y_start,       # Start
                (x_end - x_start),      # Avstånd x
                (y_end - y_start),      # Avstånd y
                length_includes_head=True,
                head_width=0.15,         # Bredd pil
                head_length=0.15,        # Längd pil
                fc='black',
                ec='black'
            )
            plt.scatter(x_start, y_start, s = 50, zorder=2, c ="black")
            plt.scatter(x_end, y_end, s = 50, zorder=2, c ="black")


class PathFinder:
    def __init__(self, graph: Graph):
        self.graph = graph
    
    def heuristic(self, node_id, goal_id):
        nodes_coords = self.graph.get_all_nodes_coords()
        x1, y1 = nodes_coords[node_id]
        x2, y2 = nodes_coords[goal_id]
        return ((x1 - x2) ** 2 + (y1 - y2) ** 2) ** 0.5
    
    def reconstruct_path(self, came_from, current):
        path = [current]
        while current in came_from:
            current = came_from[current]
            path.append(current)
        path.reverse()
        return path

    def aStar(self, start: int, goal: int, blocked = None):
        if blocked is None:
            blocked = []
        open_set = {start}
        came_from = {}

        g_score = {node: float("inf") for node in self.graph.get_all_nodes_coords()}
        g_score[start] = 0

        f_score = {node: float("inf") for node in self.graph.get_all_nodes_coords()}
        f_score[start] = self.heuristic(start, goal)

        while open_set:
            current = min(open_set, key=lambda n: f_score[n])

            if current == goal:
                return self.reconstruct_path(came_from, current)

            open_set.remove(current)

            for neighbor, cost in self.graph.get_neighbors(current):
                if neighbor not in blocked:
                    tentative_g = g_score[current] + cost

                    if tentative_g < g_score[neighbor]:
                        came_from[neighbor] = current
                        g_score[neighbor] = tentative_g
                        f_score[neighbor] = tentative_g + self.heuristic(neighbor, goal)
                        open_set.add(neighbor)
        # No path found 
        return []
    

class PathAnimator:
    def __init__(self, ax, start_coord, agv_id, color="red", marker="o", speed = 0.01):
        self.ax = ax
        self.current_pos = start_coord
        self.target_pos = start_coord
        self.t = 1.0                    # start as "finished"
        self.speed = speed

        # AGV point
        self.point, = ax.plot([], [], 
                              marker=marker, 
                              color=color, 
                              markersize = 20, 
                              zorder = 10
                              )


        # AGV label
        self.label = ax.text(start_coord[0], start_coord[1],
                             str(agv_id),
                             color="blue",
                             fontsize=10,
                             weight="bold",
                             ha="center",
                             va="center", 
                             zorder = 11
                             )


    def update_path(self, coords):
        """
        coords = [coord] or [coord1, coord2]
        """
        if len(coords) == 1:
            # freeze
            self.current_pos = coords[0]
            self.target_pos = coords[0]
            self.t = 1.0
            self.point.set_data([coords[0][0]], [coords[0][1]])
            self.label.set_position((coords[0][0], coords[0][1]))
        else:
            # animate one frame
            self.current_pos = coords[0]
            self.target_pos = coords[1]
            self.t = 0.0

    def update(self, frame):
        # If no movement
        if self.t >= 1.0 or self.current_pos == self.target_pos:
            x, y = self.target_pos
            self.point.set_data([x], [y])
            self.label.set_position((x, y))
            return [self.point, self.label]

        self.t += self.speed
        if self.t > 1.0:
            self.t = 1.0

        x = self.current_pos[0] + (self.target_pos[0] - self.current_pos[0]) * self.t
        y = self.current_pos[1] + (self.target_pos[1] - self.current_pos[1]) * self.t

        self.point.set_data([x], [y])
        self.label.set_position((x, y))

        return [self.point, self.label]


class IntruderAnimator:
    def __init__(self, ax, start_coord, agv_id, color="green", marker="o", speed = 0.2):
        self.ax = ax
        self.current_pos = start_coord
        self.target_pos = start_coord
        self.t = 1.0                    # start as "finished"
        self.speed = speed

        # AGV point
        self.point, = ax.plot([], [], 
                              marker=marker, 
                              color=color, 
                              markersize = 20, 
                              zorder = 10
                              )


        # AGV label
        self.label = ax.text(start_coord[0], start_coord[1],
                             str(agv_id),
                             color="blue",
                             fontsize=10,
                             weight="bold",
                             ha="center",
                             va="center", 
                             zorder = 11
                             )


    def update_path(self, coords):
        """
        coords = [coord] or [coord1, coord2]
        """
        if len(coords) == 1:
            # freeze
            self.current_pos = coords[0]
            self.target_pos = coords[0]
            self.t = 1.0
            self.point.set_data([coords[0][0]], [coords[0][1]])
            self.label.set_position((coords[0][0], coords[0][1]))
        else:
            # animate one frame
            self.current_pos = coords[0]
            self.target_pos = coords[1]
            self.t = 0.0

    def update(self, frame):
        # If no movement
        if self.t >= 1.0 or self.current_pos == self.target_pos:
            x, y = self.target_pos
            self.point.set_data([x], [y])
            self.label.set_position((x, y))
            return [self.point, self.label]

        self.t += self.speed
        if self.t > 1.0:
            self.t = 1.0

        x = self.current_pos[0] + (self.target_pos[0] - self.current_pos[0]) * self.t
        y = self.current_pos[1] + (self.target_pos[1] - self.current_pos[1]) * self.t

        self.point.set_data([x], [y])
        self.label.set_position((x, y))

        return [self.point, self.label]


class intruder:
    def __init__(self, start_node_id: int, graph: Graph, history_size: int = 5):
        self.graph = graph

        self.id = "intruder"
        self.current_node: NodeID = start_node_id
       
        self.past_node: NodeID = None

        self.next_node: NodeID = None   

        self.current_position = self.graph.get_node_coord(start_node_id)
        self.mission_priority = 0

        self.position_history_intruder = deque([self.current_position], maxlen=history_size)

#tror inte detta används, behövs nog inte häller.
    def update_node(self, coord: tuple[float, float]): 
        # Ingen path -> stå kvar
        if self.next_node == []:
            return

        # Nästa nod i pathen
        next_node = self.next_node

        # Hämta koordinaten för nästa nod
        next_coord = self.graph.get_node_coord(next_node)

        # Om vi är tillräckligt nära nästa nod -> uppdatera current_node
        if self._distance(coord, next_coord) < 0.1:
            self.current_node = next_node

    def update_position(self, xy):
        self.current_position = xy
        self.position_history.append(xy)   


class AGV:
    def __init__(self, agv_id: int, start_node_id: int, graph: Graph, history_size: int = 5):
        self.graph = graph

        self.id: AGVID = agv_id
        self.current_node: NodeID = start_node_id
        self.next_node_id: NodeID = None
        self.previous_node_id: NodeID = start_node_id

        self.goal: NodeID = None   

        self.current_position = self.graph.get_node_coord(start_node_id)
        self.is_busy = False
        self.mission_priority = 0
        self.last_mission_time = 0
        self.path: list[NodeID] = [start_node_id]

        self.position_history = deque([self.current_position], maxlen=history_size)
        self.status = "IDLE"

    def _distance(self, a, b): 
        if a is None or b is None:
            return float("inf")
        if len(a) < 2 or len(b) < 2:
            return float("inf")
        return ((a[0] - b[0])**2 + (a[1] - b[1])**2)**0.5

    def update_node(self, coord: tuple[float, float]):

        #om vi har kordinater, men ingen path, updatera nedx pos till nuvarande.
        #if coord is not None and (len(self.path) == 0 or not self.path):
        #    return coord
        
        # Ingen path -> stå kvar
        if not self.path or len(self.path) == 0:
            return 

        # Om path bara innehåller current_node -> ingen rörelse
        if len(self.path) == 1:
            # säkerställ att current_node är path[0]
            self.current_node = self.path[0]
            return 

        # Nästa nod i pathen
        next_node = self.path[1]

        # Hämta koordinaten för nästa nod
        next_coord = self.graph.get_node_coord(next_node)

        # Om vi är tillräckligt nära nästa nod -> uppdatera current_node
        if self._distance(coord, next_coord) < 0.1:
            self.past_node = self.current_node 
            self.current_node = self.path.pop(1)
            try:
                next_node = self.path[1]
            except:
                next_node = self.current_node
            #next_coord = self.graph.get_node_coord(next_node)
            return self.graph.get_node_coord(next_node) #testade detta
        #else: #om ny mission
        #    return self.graph.get_node_coord(self.current_node) #(100,100)


    def update_position(self, xy):
        self.current_position = xy
        self.position_history.append(xy)
    
    def assign_mission(self, mission: Mission):
        self.path = mission.path
        self.is_busy = True
        self.mission_priority = mission.priority
        self.last_mission_time = time.time()

    def complete_mission(self):
        self.path = []
        self.is_busy = False
        self.mission_priority = 0

    def next_node(self):
        if len(self.path) > 1:
            return self.path[1]
        return self.current_node

    def advance(self):
        if len(self.path) > 1:
            self.current_node = self.path.pop(1)


class AGVManager:
    def __init__(self, graph: Graph):
        self.graph: Graph = graph
        self.agvs: dict[int, AGV] = {}

    def add_agv(self, agv_id: int, start_node_id: int) -> None:
        self.agvs[agv_id] = AGV(agv_id, start_node_id, self.graph)

    def get_idle_agvs(self) -> list[AGV]:
        return [agv_obj for agv_obj in self.agvs.values() if not agv_obj.is_busy]
    
    def get_closest_agv(self, target:int) -> AGV:
        idle = self.get_idle_agvs()

        closest_agv = None
        closest_distance = float("inf")

        target_x, target_y = self.graph.get_node_coord(target)

        for agv_obj in idle:
            agv_x, agv_y = self.graph.get_node_coord(agv_obj.current_node)

            distance = abs(agv_x - target_x) + abs(agv_y - target_y)

            if distance < closest_distance:
                closest_agv = agv_obj
                closest_distance = distance

        return closest_agv

    def get(self, agv_id: int) -> AGV:
        return self.agvs[agv_id]
    
    def get_all(self) -> dict[AGVID, AGV]:
        return self.agvs
    
    def spawn_random_agvs(self, total_agv, graph: Graph):
        for agv_id in range(total_agv):
            occupied = [agv_obj.current_node for agv_obj in self.get_all().values()]
            candidates = [ID for ID, node in graph.nodes.items()
                        if node.accessible and ID not in occupied]
            start = sorted(candidates)
            self.add_agv(agv_id, start)
    

class FleetManager:
    def __init__(self, agv_manager: AGVManager, path_finder: PathFinder, graph: Graph, simulation):
        self.graph = graph
        self.agv_manager = agv_manager
        self.path_finder = path_finder
        self.simulation = simulation

    def create_mission(self, retries=0):
        idle = self.agv_manager.get_idle_agvs()
        if not idle:
            raise RuntimeError("No available AGV")

        accessible_nodes = [node_id for node_id in self.graph.nodes.keys() if self.graph.nodes[node_id].accessible]

        target = random.choice(accessible_nodes)
        #target = random.randint(0, total_nodes - 1)

        amount_accessible_nodes = [True for node_id in range(self.simulation.total_nodes) if self.graph.nodes[node_id].accessible]

        if self.simulation.total_agv != len(amount_accessible_nodes):
            agv_obj = self.agv_manager.get_closest_agv(target)
        else:
            agv_obj = idle[0]

        path = self.path_finder.aStar(agv_obj.current_node, target)

        if path is None or len(path) < 2:
            if retries > 10:
                print(f"path: {path}\ncurrent_node: {agv_obj.current_node} \nagv_id: {agv_obj.id}")
            if retries < 100:
                return self.create_mission(retries=retries + 1)
            raise RuntimeError(f"AGV {agv_obj.id} not reachable")
        
        mission = Mission(agv_obj.id, path, priority=agv_obj.id + 1)

        agv_obj.assign_mission(mission)        
        agv_obj = self.agv_manager.get(agv_obj.id)
        agv_obj.goal = mission.path[-1]
        agv_obj.is_busy = True

        return mission

    def complete_mission(self, agv_id):
        agv_obj = self.agv_manager.get(agv_id)
        agv_obj.complete_mission()

    def assign_initial_missions(self, total_nodes):
        for _ in self.agv_manager.get_all().keys():
            self.create_mission()


class CollisionManager:
    def __init__(self, graph: Graph, agv_manager: AGVManager, min_distance: float = 1.0):
        self.graph = graph
        self.path_finder = PathFinder(self.graph)
        self.agv_manager = agv_manager
        self.min_distance = min_distance

        # Reservationstabeller
        self.reserved_nodes = {}      # nxt_node_id -> agv_id
        self.reserved_edges = {}      # (curr_node_id, nxt_node_id) -> agv_id
        self.occupied_nodes: dict[NodeID, AGVID] = {}      # curr_node_id -> agv_id
        self.visited_nodes = set()    # node-ID som varit upptagna denna frame

    def _reset_frame_state(self):
        self.reserved_nodes = {}
        self.reserved_edges = {}
        self.occupied_nodes = {}
        self.visited_nodes = set()

    def _mark_occupied_nodes(self, pursuit, intruder, agvs):
        if pursuit:
            node_id = intruder.current_node
            self.occupied_nodes[node_id] = "intruder"
            self.visited_nodes.add(node_id)

        for agv_id, agv_obj in agvs.items():
            node_id = agv_obj.current_node
            self.occupied_nodes[node_id] = agv_id
            self.visited_nodes.add(node_id)

    def _compute_blockers(self, agvs):
        PO_temp = {}
        PO_agv = {}

        # Identifiera blockeringar
        for agv_id, agv_obj in agvs.items():
            if len(agv_obj.path) <= 1:
                continue

            blocker_node = agv_obj.path[1]
            blocker_agv = next(
                (other_id for other_id, other in agvs.items()
                if other.current_node == blocker_node),
                None
            )

            if blocker_agv is None:
                continue

            # Har någon claimat blockern?
            claimed_by = next(
                (other_id for other_id, d in PO_temp.items()
                if blocker_node in d),
                None
            )

            if claimed_by is None or agv_id < claimed_by:
                PO_temp[agv_id] = {blocker_node: agv_obj.current_node}
                PO_agv[blocker_agv] = agv_id

                if claimed_by:
                    del PO_temp[claimed_by]

        return dict(sorted(PO_agv.items()))

    def _rule_node_occupied(self, nxt):
        return nxt not in self.occupied_nodes

    def _rule_node_reserved(self, nxt):
        return nxt not in self.reserved_nodes

    def _rule_node_visited(self, nxt):
        return nxt not in self.visited_nodes

    def _rule_edge_reserved(self, curr, nxt):   # Stop för bidirectional graph
        return (
            (nxt, curr) not in self.reserved_edges 
            or (curr, nxt) not in self.reserved_edges
        )
    def _passes_all_rules(self, agv_obj):
        curr = agv_obj.current_node
        nxt  = agv_obj.path[1] if len(agv_obj.path) > 1 else curr
        return (
            self._rule_node_occupied(nxt) and
            self._rule_node_reserved(nxt) and
            self._rule_node_visited(nxt)  and
            self._rule_edge_reserved(curr, nxt)
        )

    def _reserve(self, agv_id, agv_obj):
        curr = agv_obj.current_node
        nxt = agv_obj.path[1] if len(agv_obj.path) > 1 else curr
        self.reserved_nodes[nxt] = agv_id
        self.reserved_edges[(curr, nxt)] = agv_id
        self.reserved_edges[(nxt, curr)] = agv_id
        self.visited_nodes.add(nxt)
        
    # ============================================================
    #   HUVUDLOGIKEN - ENDA STÄLLET SOM STOPPAR AGV:ER
    # ============================================================
    def resolve(self, pursuit, intruder, agvs: dict[AGVID, AGV]) -> dict[AGVID, bool]:
        self._reset_frame_state()
        allowed = {agv_id: False for agv_id in agvs}
        
        # ---------------------------------------------------------
        # 1. BLOCK: Markera alla nuvarande node-ID som förbjudna
        # ---------------------------------------------------------
        self._mark_occupied_nodes(pursuit, intruder, agvs)
        PO_agv = self._compute_blockers(agvs=agvs)

        # ---------------------------------------------------------
        # 2. GO: Bestäm vilka agv som kan åka
        # ---------------------------------------------------------
        for agv_id, agv_obj in sorted(agvs.items()):
            curr = agv_obj.current_node
            nxt  = agv_obj.path[1] if len(agv_obj.path) > 1 else curr

            # A. Edge collision (A mot B och B mot A)
            edge_conflict = False
            for other_id, other in agvs.items():
                if other_id == agv_id:
                    continue

                other_curr = other.current_node
                other_nxt  = other.path[1] if len(other.path) > 1 else other_curr

                # A mot B och B mot A
                if curr == other_nxt and nxt == other_curr:
                    print(f"AGV{agv_id} och AGV{other_id} möts på kant")
                    edge_conflict = True

                    # Bestäm vilken AGV som ska ge vika
                    if agv_id > other_id:
                        non_priority_agv = agv_obj
                    else:
                        non_priority_agv = other

                    non_priority_goal = non_priority_agv.path[-1]
                    non_priority_start = non_priority_agv.current_node
                    blocked_node = non_priority_agv.path[1]

                    non_priority_agv.path = self.path_finder.aStar(
                        start=non_priority_start,
                        goal=non_priority_goal, 
                        blocked=[blocked_node]
                    )
                    break

            if edge_conflict:
                continue

            # B. Regler (nod/edge/blockering)
            if not self._passes_all_rules(agv_obj):
                continue

            # C. Reservera nod och kant
            allowed[agv_id] = True
            self._reserve(agv_id, agv_obj)

            # Hantera PO-kedjor
            allowed = self.child_can_go(
                allowed=allowed,
                PO_agv=PO_agv,
                agv_id=agv_id
            )

        return self.cycle_check(allowed, agvs)

    
    def resolve_pos(self, pursuit, intruder, agv_id, agv_obj, agvs: dict[AGVID, AGV]) -> dict[AGVID, bool]:
        allowed = {}
        self._reset_frame_state()

        # ---------------------------------------------------------
        # 1. BLOCK: Markera alla nuvarande node-ID som förbjudna
        # ---------------------------------------------------------
        self._mark_occupied_nodes(pursuit, intruder, agvs)
        PO_agv = self._compute_blockers(agvs=agvs)

        # ---------------------------------------------------------
        # 2. Prioritet: lägre ID först
        # ---------------------------------------------------------
        for other_agv_id, other_agv_obj in sorted(agvs.items()):
            if other_agv_obj.status == "MOVING":
                allowed[other_agv_id] = True
                self._reserve(other_agv_id, other_agv_obj)
            else:
                allowed[other_agv_id] = False

        # ----------------------------------------------------------
        # 3. Försök flytta den viktiga AGVn
        # ----------------------------------------------------------
        if self._passes_all_rules(agv_obj):
            allowed[agv_id] = True
            agv_obj.status = "MOVING"
            
            # Hantera PO-kedjor
            allowed = self.child_can_go(
                allowed=allowed,
                PO_agv=PO_agv,
                agv_id=agv_id
            )

        return self.cycle_check(allowed, agvs)

    def child_can_go(self, allowed, PO_agv:dict, agv_id, visited=None):
        if visited is None:
            visited = set()
        # Stop cycles
        if agv_id in visited:
            return allowed

        visited.add(agv_id)

        # Mark this AGV as allowed
        allowed[agv_id] = True

        # If this AGV blocks another, recurse
        if agv_id in PO_agv.keys():
            next_to_move = PO_agv[agv_id]
            return self.child_can_go(allowed, PO_agv, next_to_move, visited)
        return allowed

    def cycle_check(self, allowed, agvs):
        # Hämtar alla nod_id för alla AGV som står stilla. 
        self.PO_collision: dict[NodeID, NodeID] = {}
        cycle_agv: list[AGVID] = []

        # --------- Skapar prioritet i vilka stoppade som måste åka först ------------
        for agv_id in allowed.keys():
            if allowed[agv_id] == False:

                # --------------- Lägger till nod_id inte tillåtna AGV står på --------------
                agv_obj = self.agv_manager.get(agv_id=agv_id)
                agv_current_node = agv_obj.current_node

                # --------------- Bestämmer prioritet i när AGV ska åka -----------------
                if len(agvs[agv_id].path) > 1:
                    self.PO_collision[agv_current_node] = agvs[agv_id].path[1]    # curr_node_id → next_node_id
                    cycle_agv.append(agv_id)

        if len(self.PO_collision.items()) > 0:
            source_ids, target_ids = zip(*self.PO_collision.items())

            for start_id, target_id, agv_id in zip(source_ids, target_ids, cycle_agv):
                cycle = self.dfs_cycle_check(start_id, target_id, [agv_id])

                if cycle != None:
                    for agv_id in cycle:
                        agvs[agv_id].status = "MOVING"
                        allowed[agv_id] = True
        return allowed


    def dfs_cycle_check(self, start: NodeID, target: NodeID, cycle: list[AGVID], visited=None):
        if visited is None:
            visited = set()

        # Om vi är tillbaka vid start -> loop hittad
        if target == start:
            return cycle

        # Om vi redan varit här -> loop utan att nå start
        if target in visited:
            return None

        visited.add(target)

        # Leta efter AGV på denna nod
        for agv_id, agv_obj in self.agv_manager.get_all().items():
            if agv_obj.current_node == target and len(agv_obj.path) > 1:
                next_node = agv_obj.path[1]
                cycle.append(agv_id)
                return self.dfs_cycle_check(
                    target=next_node,
                    start=start,
                    cycle=cycle,
                    visited=visited
                )

        # Om det inte är någon loop
        return None
    
    # ============================================================
    #   PBS-EVENTS - DIAGNOSTIK - INTE LOGIK
    # ============================================================
    def get_events(self, agvs: dict[int, "AGV"]) -> list[Event]:
        events: list[Event] = []

        # Node‑kollisioner (diagnostik)
        events.extend(self._detect_node_collisions(agvs))

        # Framtida node-kollisioner (diagnostik)
        events.extend(self._generate_blocked_node_events())

        # Edge‑kollisioner (diagnostik)
        events.extend(self._detect_edge_collisions(agvs))

        return events

    # -----------------------------
    # Node‑kollisioner (diagnostik)
    # -----------------------------
    def _detect_node_collisions(self, agvs: dict[int, AGV]) -> list[Event]:
        events: list[Event] = []
        node_to_agvs: dict[int, list[int]] = {}

        # Hämta alla noder AGV:er står på
        for agv_id, agv_obj in agvs.items():
            node = agv_obj.current_node
            node_to_agvs.setdefault(node, []).append(agv_id)

        # Kolla om 2 AGV står på samma nod
        for node, ids in node_to_agvs.items():
            if len(ids) > 1:
                for i in range(len(ids)):
                    for j in range(i + 1, len(ids)):
                        a = ids[i]
                        b = ids[j]
                        print(f"NODE COLLISION på nod {node} mellan AGV {a} och {b}")
                        events.append(Event("COLLISION", agent_a=a, agent_b=b))

        return events

    # -----------------------------
    # Framtida-node‑kollisioner (diagnostik) -- kollar om 2 AGV vill åka på samma edge
    # -----------------------------
    def _generate_blocked_node_events(self) -> list[Event]:
        events: list[Event] = []

        for agv_id, agv_obj in self.agv_manager.get_all().items():
            path = agv_obj.path
            if not path or len(path) < 2:
                continue

            nxt = path[1]

            # vilka AGV:er står på noden just nu?
            occupying = self.agents_currently_on_node(nxt)
            occupying.discard(agv_id)

            # Skapa ett event per blockerande AGV
            for blocker in occupying:
                events.append(Event(
                    type="BLOCKED_NODE",
                    node=nxt,
                    agent_a=agv_id,
                    agent_b=blocker
                ))

        return events

    # -----------------------------
    # Kolla om någon står på nod
    # -----------------------------
    def agents_currently_on_node(self, node: int) -> set[int]:
        users = set()
        for agv_id, agv_obj in self.agv_manager.get_all().items():
            if agv_obj.path and agv_obj.path[0] == node:
                users.add(agv_id)
        return users

    # -----------------------------
    # Kolla om någon vill använda en nod i användning
    # -----------------------------
    def agents_using_node(self, node: NodeID) -> set[AGVID]:
        """Returnerar alla agenter vars path använder noden."""
        users = set()

        for agv_id, path in [(agvid, agv_obj.path) for agvid, agv_obj in self.agv_manager.get_all().items()]:
            if not path:
                continue

            # Om noden är nästa i pathen
            if len(path) > 1 and node in path[0:2]:
                users.add(agv_id)

        return users

    # -----------------------------
    # Edge‑kollisioner (diagnostik) -- kollar om 2 AGV vill åka på samma edge
    # -----------------------------
    def _detect_edge_collisions(self, agvs: dict[int, AGV]) -> list[Event]:
        events: list[Event] = []

        ids: list[AGVID] = list(agvs.keys())
        for i in range(len(ids)):
            for j in range(i + 1, len(ids)):
                # Hämta 2 AGV att jänföra om de har samma edge
                id_a = ids[i]
                id_b = ids[j]
                agv_a = agvs[id_a]
                agv_b = agvs[id_b]

                if self._edge_collision_pair(agv_a, agv_b):
                    print(f"EDGE COLLISION mellan AGV {id_a} och {id_b}")
                    events.append(Event("COLLISION", agent_a=id_a, agent_b=id_b))

        return events

    # -----------------------------
    # Hjälp: kolla om två AGV möts på kant
    # -----------------------------
    def _edge_collision_pair(self, agv_a: AGV, agv_b: AGV) -> bool:
        a_curr = agv_a.current_node
        a_next = agv_a.path[1] if len(agv_a.path) > 1 else a_curr

        b_curr = agv_b.current_node
        b_next = agv_b.path[1] if len(agv_b.path) > 1 else b_curr

        return a_curr == b_next and b_curr == a_next


class PriorityQueue:
    def __init__(self):
        self._items = []
        self._counter = 0  # för att undvika jämförelseproblem

    def push(self, item, priority=0):
        # Lägg till tuple (priority, counter, item)
        self._items.append((priority, self._counter, item))
        self._counter += 1
        # Sortera så att lägsta prioritet kommer först
        self._items.sort(key=lambda x: (x[0], x[1]))

    def pop(self) -> dict:
        # Ta ut första elementet (lägst prioritet)
        _, _, item = self._items.pop(0)
        return item

    def empty(self) -> bool:
        return len(self._items) == 0


class LifelongPBS:
    def __init__(self, agents: list[AGVID], graph: Graph, agv_manager:AGVManager, collision_manager: CollisionManager):
        self.agents = agents
        self.graph = graph
        self.agv_manager = agv_manager
        self.collision_manager = collision_manager

        self.PO: dict[AGVID, set[AGVID]] = {}   # partial order
        self.paths: dict[AGVID, list[NodeID]] = {}                     # agent -> path
        self.reservation_table : dict[int, dict[str, dict[NodeID, AGVID] | 
                                                     set[tuple[NodeID, NodeID]]]] = {}         # time  -> reservations
        self.initialized = False

    # ---------------------------------------------------------
    # PUBLIC: Körs en gång per animation-frame
    # ---------------------------------------------------------
    def step(self, events: list[Event]):
        if not self.initialized:
            self._initial_plan()
            self.initialized = True
            return

        affected = self._detect_affected_agents(events)

        if not affected:
            return

        self._pbs_replan(affected)
        self._update_reservation_table()

    # ---------------------------------------------------------
    # INITIAL PLAN
    # ---------------------------------------------------------
    def _initial_plan(self):
        self.paths = self._pp(self.agents)
        self._update_reservation_table()

        for agv_obj in self.agents:
            self.PO[agv_obj] = set()

    # ---------------------------------------------------------
    # DETECT AFFECTED AGENTS
    # ---------------------------------------------------------
    def _detect_affected_agents(self, events: list[Event]):
        affected = set()

        for event in events:
            # Om grafen är bidirectional kan detta behövas
            if event.type == "BLOCKED_EDGE":
                # alla som använder kanten påverkas
                affected.update(self._agents_using_edge(event.edge))

            if event.type == "DEVIATION":
                affected.add(event.agent_a)

            if event.type == "BLOCKED_NODE":
                blocker = event.agent_b   # står på noden
                blocked = event.agent_a   # vill in

                # BÅDA måste vara affected, annars ser PBS aldrig konflikten
                affected.add(blocker)
                affected.add(blocked)

        return affected
    
    def _agents_using_edge(self, edge: tuple[int, int]) -> set[int]:
        """
        Returnerar alla agenter vars path använder kanten (u, v)
        i någon riktning.
        """
        u, v = edge
        users = set()

        for agent_id, path in self.paths.items():
            # Gå igenom path som sekvens av kanter
            for i in range(len(path) - 1):
                a = path[i]
                b = path[i + 1]

                # Om agenten använder kanten i någon riktning
                if (a == u and b == v) or (a == v and b == u):
                    users.add(agent_id)
                    break  # räcker att hitta en gång

        return users

    # ---------------------------------------------------------
    # PBS REPLAN
    # ---------------------------------------------------------
    def _pbs_replan(self, affected: set):
        def state_key(PO, paths):
            PO_key = tuple(sorted((k, tuple(sorted(v))) for k, v in PO.items()))
            paths_key = tuple(sorted((agv_obj, tuple(path)) for agv_obj, path in paths.items()))
            return (PO_key, paths_key)

        root = {
            "PO": {parent_agv: child_agvs.copy() for parent_agv, child_agvs in self.PO.items()},
            "paths": self._clone_paths(self.paths)
        }

        OPEN = PriorityQueue()
        OPEN.push(root)

        CLOSED = set()

        while not OPEN.empty():
            # print("POP NODE")
            node = OPEN.pop()

            # --- NYTT: kolla om vi redan sett detta state ---
            key = state_key(node["PO"], node["paths"])
            if key in CLOSED:
                continue
            CLOSED.add(key)
            # -------------------------------------------------

            # print("CHECK CONFLICT")
            conflict = self._find_conflict(node["paths"], affected)
            # print("CONFLICT:", conflict)

            if conflict is None:
                print("NO CONFLICT – DONE")
                self.PO = node["PO"]
                self.paths = node["paths"]
                return

            AGV1, AGV2, time = conflict
            # print("BRANCHING ON:", AGV1, AGV2, "at time", time)

            for higher, lower in [(AGV1, AGV2), (AGV2, AGV1)]:
                # print("TRY ORDER:", higher, ">", lower)

                # print("COPY PO")
                child_PO = {k: v.copy() for k, v in node["PO"].items()}

                # print("COPY PATHS")
                child_paths = self._clone_paths(node["paths"])

                if higher not in child_PO:
                    child_PO[higher] = set()
                child_PO[higher].add(lower)

                # print("  CHECK CYCLE")
                if self._has_cycle(child_PO):
                    # print("CYCLE DETECTED – SKIP")
                    continue

                # print("  REPLAN", lower)
                replanned_paths = self._pp([lower], child_PO, child_paths)
                # print("REPLAN RESULT:", replanned_paths is not None)

                if replanned_paths is not None:
                    child = {
                        "PO": child_PO,
                        "paths": replanned_paths
                    }

                    # --- NYTT: kolla om barnet redan är besökt ---
                    child_key = state_key(child_PO, replanned_paths)
                    if child_key in CLOSED:
                        # print("CHILD ALREADY VISITED – SKIP")
                        continue
                    # ------------------------------------------------

                    # print("PUSH CHILD")
                    OPEN.push(child)

    def _has_cycle(self, PO: dict[AGVID, set[AGVID]]):
        # samla alla noder som förekommer som keys eller values
        nodes = set(PO.keys())
        for children in PO.values():
            nodes.update(children)

        # räkna inkommande kanter
        incoming = {n: 0 for n in nodes}
        for a in PO:
            for b in PO[a]:
                incoming[b] += 1

        # starta med noder utan inkommande kanter
        queue = [n for n in nodes if incoming[n] == 0]
        visited = 0

        while queue:
            n = queue.pop(0)
            visited += 1
            for m in PO.get(n, []):
                incoming[m] -= 1
                if incoming[m] == 0:
                    queue.append(m)

        # cykel om vi inte kunde besöka alla
        return visited != len(nodes)
    
    def _clone_paths(self, paths: list[NodeID]):
        new = {}
        for agent, path in paths.items():
            if isinstance(path, list):
                new[agent] = [step.copy() if isinstance(step, dict) else step for step in path]
            else:
                new[agent] = path
        return new


    # ---------------------------------------------------------
    # PRIORITIZED PLANNING (PP)
    # ---------------------------------------------------------
    def _pp(self, agents_subset, PO=None, existing_paths=None):
        if PO is None:
            PO = self.PO

        # Gör en djup kopia av paths 
        if existing_paths is None:
            existing_paths = {id: path[:] for id, path in self.paths.items()}

        order = self.topological_sort(PO)

        for agent in order:
            if agent not in agents_subset:
                continue

            path = self._astar_with_reservations(agent, existing_paths)
            if path is None:
                return None

            # Viktigt: skriv in en kopia, inte en referens
            existing_paths[agent] = path[:]  

        return existing_paths


    # ---------------------------------------------------------
    # FIND CONFLICT
    # ---------------------------------------------------------
    def _find_conflict(self, paths: list[NodeID], affected: set) -> tuple[AGVID, AGVID, int]:
        for source_agv in affected:
            for target_agv in self.agents:
                if source_agv == target_agv:
                    continue
                conflict = self._detect_conflict(source_agv, target_agv, paths[source_agv], paths[target_agv])
                if conflict:
                    return conflict
        return None
    
    def _detect_conflict(self, source_agv, target_agv, path_a, path_b):
        for t in range(min(len(path_a), len(path_b))):
            if path_a[t] == path_b[t]:
                return (source_agv, target_agv, t)
        return None


    # ---------------------------------------------------------
    # UPDATE RESERVATION TABLE
    # ---------------------------------------------------------
    def _update_reservation_table(self) -> None:
        # Nollställ tabellen
        self.reservation_table = {}

        for agent_id, path in self.paths.items():
            for t, node_id in enumerate(path):
                if t not in self.reservation_table:
                    self.reservation_table[t] = {
                        "nodes": {},   # node_id -> agent_id
                        "edges": set() # (from_node, to_node)
                    }

                # Reservera noden
                self.reservation_table[t]["nodes"][node_id] = agent_id

                # Reservera kant (från föregående nod)
                if t > 0:
                    prev_node = path[t - 1]
                    self.reservation_table[t - 1]["edges"].add((prev_node, node_id))



    def _update_reservation_table(self) -> None:
        # Nollställ tabellen
        self.reservation_table = {}


        for agent_id, path in self.paths.items():
            for t, node_id in enumerate(path):
                if t not in self.reservation_table:
                    self.reservation_table[t] = {
                        "nodes": {},   # node_id -> agent_id
                        "edges": set() # (from_node, to_node)
                    }

                # Reservera noden
                self.reservation_table[t]["nodes"][node_id] = agent_id

                # Reservera kant (från föregående nod)
                if t > 0:
                    prev_node = path[t - 1]
                    self.reservation_table[t - 1]["edges"].add((prev_node, node_id))


    # ---------------------------------------------------------
    # TOPOLOGICAL SORT
    # ---------------------------------------------------------
    def topological_sort(self, PO: dict[NodeID, set[int]]) -> list[int]:
        # If PO is empty, return agents in natural order
        if not PO:
            return self.agents.copy()

        # Otherwise do normal topological sort

        # 1. Samla alla noder
        nodes = set(PO.keys())
        for s in PO.values():
            nodes.update(s)

        # 2. Räkna inkommande kanter
        incoming = {n: 0 for n in nodes}
        for a in PO:
            for b in PO[a]:
                incoming[b] += 1

        # 3. Starta med noder utan inkommande kanter
        queue = [n for n in nodes if incoming[n] == 0]
        order = []

        while queue:
            n = queue.pop(0)
            order.append(n)

            # Minska inkommande kanter för n:s barn
            if n in PO:
                for m in PO[n]:
                    incoming[m] -= 1
                    if incoming[m] == 0:
                        queue.append(m)

        # 4. Kontrollera cykler
        if len(order) != len(nodes):
            print("Cycle detected in partial order")
            raise ValueError("Cycle detected in partial order")

        return order
    
    # ---------------------------------------------------------
    # AStar with reservations
    # ---------------------------------------------------------
    def _heuristic(self, node: NodeID, goal: NodeID) -> int:
        x1, y1 = self.graph.get_node_coord(node)
        x2, y2 = self.graph.get_node_coord(goal)
        return abs(x1 - x2) + abs(y1 - y2)
    
    def _reconstruct_path(
        self,
        came_from: dict[tuple[NodeID, Time], tuple[NodeID, Time]],
        node: NodeID,
        t: Time
    ) -> Path:
        path: Path = []
        current: tuple[NodeID, Time] = (node, t)

        while current in came_from:
            n, _ = current
            path.append(n)
            current = came_from[current]

        # Add start node
        path.append(current[0])
        path.reverse()
        return path
    
    def _astar_with_reservations(
        self,
        agent_id: AGVID,
        existing_paths: dict[int, Path]
    ) -> Path:
        """
        A* search in a time-expanded graph with reservation constraints.
        Returns a list of node IDs representing the path, or None if no path exists.
        """

        # --- Fetch start and goal ---
        start: NodeID = self.agv_manager.get(agent_id).current_node
        goal: NodeID = self.agv_manager.get(agent_id).goal

        # Priority queue: (f_score, node, time)
        open_set: list[tuple[int, NodeID, Time]] = [(0, start, 0)]

        # Came-from structure for path reconstruction
        came_from: dict[tuple[NodeID, Time], tuple[NodeID, Time]] = {}

        # g-score: cost from start to (node, time)
        g_score: dict[tuple[NodeID, Time], int] = {(start, 0): 0}

        while open_set:
            _, node, t = heapq.heappop(open_set)

            # Goal reached
            if node == goal:
                return self._reconstruct_path(came_from, node, t)

            # Explore neighbors
            for neighbor in self.graph.get_neighbors_id(node):
                nt: Time = t + 1

                # --- Reservation check: node ---
                if nt in self.reservation_table:
                    if neighbor in self.reservation_table[nt]["nodes"]:
                        continue

                # --- Reservation check: edge ---
                if t in self.reservation_table:
                    if (node, neighbor) in self.reservation_table[t]["edges"]:
                        continue

                # --- Cost update ---
                new_g: int = g_score[(node, t)] + 1

                if (neighbor, nt) not in g_score or new_g < g_score[(neighbor, nt)]:
                    g_score[(neighbor, nt)] = new_g
                    f_score: int = new_g + self._heuristic(neighbor, goal)
                    heapq.heappush(open_set, (f_score, neighbor, nt))
                    came_from[(neighbor, nt)] = (node, t)

        # No path found
        return None

class IntruderTrapManager:
    def __init__(self, agv_manager: AGVManager, path_finder: PathFinder, graph: Graph, simulation, total_agv,total_nodes):
        self.intruder_mode_alg = 1
        self.count = 0
        
        self.graph = graph
        self.agv_manager = agv_manager
        self.path_finder = path_finder
        self.simulation = simulation
        self.total_agv = total_agv
        self.total_nodes = total_nodes
        self.intruder = None

    def intruder_catsh(self,intruder_objs):
        
        self.intruder = intruder_objs
        agvs = self.agv_manager.get_all()
    
        if self.intruder_mode_alg == 0:
            intruder, amount_of_movment,pbs_info = self._pursuit_greedy(agvs)
            if amount_of_movment == 0:
                self.intruder_mode_alg = 1
                self.count = 0
            print("Greedy: ",amount_of_movment )
        if self.intruder_mode_alg == 1:
            print("Inportenet nodes", self.count)
            intruder,pbs_info = self._pursuit_inportante_nodes(agvs)
            self.count += 1
            
            if (self.count >= 3) and (Reality == False): #testa lite, 3 verkar vara bra
                self.intruder_mode_alg = 0
            elif (self.count >= 300) and (Reality == True): #har inte hunnit testa om 300 är bra
                self.intruder_mode_alg = 0
                
        node_current = intruder.current_node
        possible_next = list(self.graph.adj[node_current].keys())
        agv_node_ids = [agv_obj.current_node for agv_obj in agvs.values()]
        possible_next = [node_id for node_id in possible_next if node_id not in agv_node_ids]
        
        if len(possible_next) == 0: 
            print("intruder locked in")
            #self.captured = True
            return True,pbs_info
        return False,pbs_info
                    
         
    def _pursuit_inportante_nodes(self, agvs):
        intruder = self.intruder
        intruder_node_current = intruder.current_node
        possible_next = self._bfs_from_intruder(start_node_id=intruder_node_current)
        pbs_info = []
        
        # 1. Mark all AGVs as free
        for agv_obj in agvs.values():
            agv_obj.is_busy = False

        # 2. Assign AGVs to targets
        for target in possible_next:
            # A. Find closest free AGV
            agv_obj = self.agv_manager.get_closest_agv(target)
            agv_obj.is_busy = True

            # B. Compute path
            new_path = self.path_finder.aStar(agv_obj.current_node, target)
            
            # C. Handle no-path case
            if len(new_path) <= 1:
                agv_obj.path = []
                pbs_info.append([agv_obj.id,[]])
                #self.pbs.paths[agv_obj.id] = []
                continue
            
            # D. Assign path
            agv_obj.path = new_path 
            pbs_info.append([agv_obj.id,new_path])
            #self.pbs.paths[agv_obj.id] = new_path
        return intruder,pbs_info
    
    def _pursuit_greedy(self, agvs):
        # 1 skapa väg. greedy tänk
        intruder = self.intruder
        intruder_node_current = intruder.current_node

        #skapa en lista med alla agv noder i ordning av id.
        current_ocupied_nodes=[None]*self.total_agv
        for agv_id, agv_obj in agvs.items():
            current_ocupied_nodes[agv_id] = agv_obj.current_node

        #antal noder som intruder kan komma åt
        possible_next_amount = len(self._bfs_from_intruder_counter(start_node_id=intruder_node_current,ocupiedNodes=current_ocupied_nodes)) 
        movment_this_iteration = []
        relationship_neighbors = [] #[agv_obj2]

        for agv_id, agv_obj in agvs.items(): # obs! kan hända att man skickar agv till samma nod, förhopninsvis löser resole det.
            best_movment = None
            Not_inportant = 0
            agv_adj = self.graph.adj[agv_obj.current_node] 
            best_possible_next_amount = possible_next_amount 

            for neighbor in agv_adj.keys(): 

                if neighbor in current_ocupied_nodes: #om det redan finns en agv på naber, hoppa över
                    agv_id_neighbor = current_ocupied_nodes.index(neighbor)
                    agv_obj_neighbor = self.agv_manager.get(agv_id_neighbor)
                    agv_adj_neighbor = self.graph.adj[agv_obj_neighbor.current_node] 
                    for neighbor_2 in agv_adj_neighbor: # se om finns utrymme att gå från naber nod
                        if neighbor_2 not in current_ocupied_nodes:
                            relationship_neighbors.append([agv_obj_neighbor])
                    continue

                current_ocupied_nodes_copy = current_ocupied_nodes.copy()
                current_ocupied_nodes_copy[agv_id] = neighbor #byt ut element [agv_id] till grannonde vi vill testa
                new_possible_next_amount = len(self._bfs_from_intruder_counter(start_node_id=intruder_node_current,ocupiedNodes=current_ocupied_nodes_copy)) #kör bfs
                
                if (best_possible_next_amount > new_possible_next_amount) and (neighbor not in current_ocupied_nodes): #om bfs har färre möjliga noder 
                    best_movment = [agv_obj,neighbor] #lägg till granne i best_movment (agv_id,ny_nod)
                    best_possible_next_amount = new_possible_next_amount
                elif (best_possible_next_amount == new_possible_next_amount) and (neighbor not in current_ocupied_nodes): #om bfs har lika många noder
                    Not_inportant = 1 

            #förflyttningar denna inetartion    
            if (best_movment is not None): 
                movment_this_iteration.append(best_movment) # [[agv_id,ny_nod]]
            elif (Not_inportant != 0): # om det inte spelar någon roll om rörelse
                pass #eventuellt ta bort detta, vi kombinerar ändå
                #choice = random.choice(list(agv_adj.keys())) #välj att flytta till random granne
                #movment_this_iteration.append([agv_obj,choice])
                
        pbs_info = []
        if len(movment_this_iteration) != 0:
            #updatera agv path
            for move in movment_this_iteration:
                moving_agv = move[0]
                start = moving_agv.current_node
                goal = move[1]
                new_path = self.path_finder.aStar(start, goal) #kanske överflödigt, men häller säkert(testa om kan ta bort när det fungerar)

                moving_agv.path = new_path
                pbs_info.append([moving_agv.id,new_path])
                #self.pbs.paths[moving_agv.id] = new_path

        elif relationship_neighbors is not None: # ifall agv står effter varann så åker den främsta ett steg
            for relationship_neighbor in relationship_neighbors:
                neighbor_obj = relationship_neighbor[0]
                start = neighbor_obj.current_node
                agv_adj = self.graph.adj[neighbor_obj.current_node]
                goal = random.choice(list(agv_adj.keys()))

                new_path = self.path_finder.aStar(start, goal) 

                neighbor_obj.path = new_path
                pbs_info.append([neighbor_obj.id,new_path])
                #self.pbs.paths[neighbor_obj.id] = new_path
                movment_this_iteration.append([neighbor_obj,goal])

        
        return intruder, len(movment_this_iteration),pbs_info
        
    def _bfs_from_intruder_counter(self, start_node_id, ocupiedNodes, accessible_nodes=None, queue=None):
        if accessible_nodes is None:
            accessible_nodes = []

        # Initiera kön
        if queue is None:
            queue = [start_node_id]
            accessible_nodes.append(start_node_id)

        # Stoppa om vi hittat tillräckligt många noder
        if len(accessible_nodes) >= self.total_nodes-self.total_agv-1:
            return accessible_nodes

        # Om kön är tom, avsluta
        if not queue:
            return accessible_nodes

        # FIFO: hämta första elementet utan pop()
        current = queue[0]
        new_queue = queue[1:]   # resten av kön

        # Lägg till grannar
        for neighbor in self.graph.adj[current].keys():
            if (neighbor not in accessible_nodes) and (neighbor not in ocupiedNodes):
                accessible_nodes.append(neighbor)
                new_queue.append(neighbor)

                # Stoppa tidigt om vi nått målet
                if len(accessible_nodes) >= self.total_nodes-self.total_agv-1:
                    return accessible_nodes

        # Fortsätt BFS
        return self._bfs_from_intruder_counter(None, ocupiedNodes, accessible_nodes, new_queue)

    def _bfs_from_intruder(self, start_node_id, accessible_nodes=None, queue=None):
        if accessible_nodes is None:
            accessible_nodes = []

        # Initiera kön
        if queue is None:
            queue = [start_node_id]

        # Stoppa om vi hittat tillräckligt många noder
        if len(accessible_nodes) >= self.total_agv:
            return accessible_nodes

        # Om kön är tom, avsluta
        if not queue:
            return accessible_nodes

        # FIFO: hämta första elementet utan pop()
        current = queue[0]
        new_queue = queue[1:]   # resten av kön

        # Lägg till grannar
        min_neighbors = 2
        for neighbor in self.graph.adj[current].keys():
            if neighbor not in accessible_nodes:
                if current in self.graph.adj[neighbor].keys():
                    min_neighbors += 1
                if len(self.graph.adj[neighbor]) >= min_neighbors:
                    accessible_nodes.append(neighbor)
                new_queue.append(neighbor)

                # Stoppa tidigt om vi nått mål antalet
                if len(accessible_nodes) >= self.total_agv:
                    return accessible_nodes

        # Fortsätt BFS
        return self._bfs_from_intruder(None, accessible_nodes, new_queue)
      

class Simulation:
    def __init__(self, x_max_nodes, y_max_nodes, total_agv,agv_names, total_frames, interval_time, Reality, Drones, steps = 20):
        # -------------------- ROS -----------------------
        self.Reality = Reality
        self.Drones = Drones
        if self.Reality == True:
            rclpy.init()
            self.node = next_nodes_pubsub()

            self.executor = rclpy.executors.SingleThreadedExecutor()
            self.executor.add_node(self.node)

        self.curr_pos   = {}
        self.past_pos   = {}
        self.next_pos   = {}
        self.steps      = steps
        self.last_frame = total_frames
        self.agvs = {}

        self.x_max_nodes    = x_max_nodes
        self.y_max_nodes    = y_max_nodes
        self.total_agv      = total_agv
        self.agv_names      = agv_names
        self.total_frames   = total_frames
        self.interval_time  = interval_time
        self.total_nodes    = x_max_nodes * y_max_nodes

        # --- Skapa fig och ax ---
        self.fig, self.ax = plt.subplots()

        # --- Skapa alla managers ---
        self.graph          = Graph()
        self.graph_builder  = GraphBuilder(self.graph)
        self.graph_plotter  = GraphPlotter(self.graph)
        self.path_finder    = PathFinder(self.graph)
        self.agv_manager    = AGVManager(self.graph)
        self.fleet_manager  = FleetManager(self.agv_manager, self.path_finder, self.graph, self)
        self.collision_manager = CollisionManager(
            graph=self.graph,
            agv_manager=self.agv_manager,
            min_distance=0.001
        )
        self.intruder_trap_manager = IntruderTrapManager(self.agv_manager, self.path_finder, self.graph,self, total_agv,self.total_nodes)

        self.animators: dict[str, list | str, list] = {"agv": [], "intruder": []}
        self.pbs = None     # Uppdateras för varje frame

        # --- presut mode variabler ---
        self.pursuit = False
        self.captured = False
        self.intruder_objs = None
        

    # ---------------------------------------------------------
    # Setup
    # ---------------------------------------------------------
    def setup(self):
        time.sleep(1)
        self.setup_graph()              # Skapar graf

        if self.Reality == True:
            self.spawn_agvs_realety()
        else:
            self.spawn_agvs()           # Skapar AGV

        self.assign_initial_missions()  # Skapar första mission
        self.setup_pbs()                # Gör så att AGV inte krockar
        self.setup_animation()          # Startar animation
        self.graph_plotter.plot_graph() # Ritar grafen och fordon

    def setup_graph(self):
        self.graph_builder.generate(self.x_max_nodes, self.y_max_nodes)

    def spawn_agvs(self):
        for agv_id in range(self.total_agv):
            occupied = [agv_obj.current_node for agv_obj in self.agv_manager.get_all().values()]
            candidates = [
                ID for ID, node in self.graph.nodes.items()
                if node.accessible and ID not in occupied
            ]
            start_node = random.choice(candidates)
            self.agv_manager.add_agv(agv_id, start_node)
            self.next_pos[agv_id] = self.graph.nodes[start_node].pos()
            self.past_pos[agv_id] = self.graph.nodes[start_node].pos()
    
    def spawn_agvs_realety(self):   
            start_nodes = [0, 4, 59]    #(-2.75,-1.0)   #(-2.75,1.0)    #(2.75,1.0)
            if self.total_agv > 3:
                for agv_id in range(self.total_agv): #startar alla agv på nod_id = agv_id
                    start_node = agv_id
                    self.agv_manager.add_agv(agv_id, start_node)
            else:
                for idx in range(self.total_agv):
                    self.agv_manager.add_agv(idx, start_nodes[idx]) 


    def assign_initial_missions(self):
        for _ in range(self.total_agv):
            self.fleet_manager.create_mission()

    def setup_pbs(self):
        agent_ids = list(self.agv_manager.get_all().keys())
        self.pbs = LifelongPBS(agent_ids, self.graph, self.agv_manager, collision_manager = self.collision_manager)

    def setup_animation(self):
        for agv_id in range(self.total_agv):
            start_node = self.agv_manager.get(agv_id).current_node
            start_coord = self.graph.get_node_coord(start_node)
            self.animators["agv"].append(PathAnimator(self.ax, start_coord, agv_id))

    def setup_intruder_closest_node(self): 
        value = 0
        start_node_id = None
        while value == 0:
            self.executor.spin_once(timeout_sec=0.1) #{x:...,y:...}
            self.intruder_data = self.node.intruder_data 
            if self.intruder_data is not None:
                x = self.intruder_data.get('x',None)
                y = self.intruder_data.get('y',None)
                if x is not None and y is not None:
                    x = x/1000
                    y = y/1000
                    
                    current_position_cord = (x,y)

                    #om vi fott position, se vilken nod som är närmast och retunera närmaste nods id.
                    node_cordinates = self.graph.get_all_nodes_coords() 

                    distan_best = float('inf')
                    node_id_best = float('inf')
                    for node_id, distin_node in node_cordinates.items():
                        distan = ((distin_node[0] - x)**2 + (distin_node[1] - y)**2)**0.5
                        if distan < distan_best:
                            distan_best = distan
                            node_id_best = node_id

                    if node_id_best != float('inf'):
                        start_node_id = node_id_best
                        value +=1

        return start_node_id, current_position_cord


    def setup_intruder_closest_node_Drones(self): 
        value = 0
        start_node_id = None
        while value == 0:
            self.executor.spin_once(timeout_sec=0.1) #{x:...,y:...}
            intruder_data_drone = self.node.intruder_pos
            if (intruder_data_drone is not None) and (self.node.intruder_visible == True):
                x = intruder_data_drone[0]
                y = intruder_data_drone[1]
                if x is not None and y is not None:
                    x = x#/1000
                    y = y#/1000
                    
                    current_position_cord = (x,y)

                    #om vi fott position, se vilken nod som är närmast och retunera närmaste nods id.
                    node_cordinates = self.graph.get_all_nodes_coords() 

                    distan_best = float('inf')
                    node_id_best = float('inf')
                    for node_id, distin_node in node_cordinates.items():
                        distan = ((distin_node[0] - x)**2 + (distin_node[1] - y)**2)**0.5
                        if distan < distan_best:
                            distan_best = distan
                            node_id_best = node_id

                    if node_id_best != float('inf'):
                        start_node_id = node_id_best
                        value +=1

        return start_node_id, current_position_cord


    def setup_pursuit(self, agvs):
        # skapa inkräktaren ------------------------------
        if Reality is not True:
            occupied = [agv_obj.current_node for agv_obj in self.agv_manager.get_all().values()]
            candidates = [ID for ID, node in self.graph.nodes.items()
                        if node.accessible and ID not in occupied]
            start_node = random.choice(candidates)
            self.intruder_objs = [intruder(start_node, self.graph)]
            start_node_obj = self.graph.nodes[start_node]

            start_coord = self.graph.get_node_coord(start_node)
            self.animators["intruder"].append(IntruderAnimator(self.ax, start_coord, 10))
        else:
            # se vilke nod den är närmast.
            if self.Drones == True:
                start_node_id,current_position_cord = self.setup_intruder_closest_node_Drones()
            else:
                start_node_id,current_position_cord = self.setup_intruder_closest_node()
            
            self.intruder_objs = [intruder(start_node_id, self.graph)]
            self.intruder_objs[0].current_position = current_position_cord
        return

    # ---------------------------------------------------------
    # Update loop (kärnan)
    # ---------------------------------------------------------
    def update(self, frame):
        if not self.pursuit:
            if not Reality:
                self._start_digital_pursuit(frame)
            else:
                self._start_reality_pursuit()
           
        if not self.pursuit:
            self.update_transport(frame)
        elif self.pursuit:
            self.update_pursuit(frame)

    def _start_digital_pursuit(self, frame):
        if frame > 6 * self.steps - 1:# startar pursuit ungifär 30 + iterationer in. 
            print("Pursuit setting")
            agvs = self.agv_manager.get_all()
            self.pursuit = True
            self.setup_pursuit(agvs)  #skapa en intruder och nollställ path för agvs
        pass

    def _start_reality_pursuit(self):
        # kolla om fått info från mocap om att intruder hittad
        if self.Drones == True:
            intruder_found = self._update_check_pursuit_Drones()
        else:
            intruder_found = self._update_check_pursuit() # info, kollare.
        if intruder_found == True:
            print("Pursuit setting")
            agvs = self.agv_manager.get_all()
            self.pursuit = True
            self.setup_pursuit(agvs) #redegerad
    
    def update_pursuit(self, frame): # mode för inkräktare ska fångas            
        artists = []
        agvs = self.agv_manager.get_all()

        # 1. Get stable frame
        if self._needs_stabilization(frame):
            return self._stabilize_initial_frame(
                frame=frame, 
                artists=artists
            )

        # 2. Determine next step
        if frame % self.steps == 1 or self.steps == 1: #Om frame 0 (notera inte total_frames)

            #huvudogik för intruder fångst + colla om fångst uppnåts
            intruder = self.intruder_objs[0]
            if not self.captured:
                captured,pbs_info = self.intruder_trap_manager.intruder_catsh(intruder)
                #Om intruder captured stanna alla agv
                if captured == True:
                    self.captured = True
                    for agv_id, agv_obj in agvs.items():
                        self.fleet_manager.complete_mission(agv_id)

                for pbs_in in pbs_info: #för pbs (pbs_in = [agv_id,new_path])
                    self.pbs.paths[pbs_in[0]] = pbs_in[1]


            self._resolve_collisions(intruder = intruder)
            self._update_next_nodes()
            # self._run_diagnostics()
            # self._run_pbs_events()

        # 3. Uppdatera paths + animation
        pub_hold = {}
        for agv_id, agv_obj in agvs.items():
            self.update_agv_animation(agv_id, agv_obj, frame)

            # 4. Verkliga positioner
            if self.Reality == True:
                self.mocap_data = self._get_agv_real_positions()
                if self.mocap_data is not None:
                    pub_hold = self._prepare_agv_payload(
                        pub_hold=pub_hold,
                        agv_id=agv_id
                        )
        if self.Reality == True:
            self.node.send_one(json.dumps(pub_hold))
        
        # 4. Animera intruder
        if self.Reality:
            # Ta emot intruder position i verkligheten
            if self.Drones == True:
                self._update_next_intruder_Drones()
            else:
                self._update_next_intruder()
        else:
            artists.extend(self.decide_intuder_action(frame, agvs=agvs))

        return self._end_of_frame(artists=artists)
    

    def decide_intuder_action(self, frame: int, agvs: dict[AGVID, AGV]):
        animator = self.animators["intruder"][0]
        if frame % self.steps == 0:
            intruder = self.intruder_objs[0]

            # Hämtar alla upptagna nod_id
            agv_node_ids = [agv_obj.current_node for agv_obj in self.agvs.values()]

            # Nuvarande position och nod
            node_current = intruder.current_node
            coord_current = intruder.current_position

            # Välj nästa nod slumpmässigt
            possible_next = list(self.graph.adj[node_current].keys())
            possible_next = [node_id for node_id in possible_next if node_id not in agv_node_ids]
            
            if len(possible_next) > 0:
                node_next = random.choice(possible_next)
            else: 
                print("intruder locked in")  
                node_next = node_current #kanske ska ta bort detta då jag kollar detta på annat ställe och kan skapa problem
                #self.captured = True
            coord_next = self.graph.get_node_coord(node_next)

            # Uppdatera animatorns path
            animator.update_path([coord_current, coord_next])

            # Spara ny nod och position
            intruder.current_node = node_next
            intruder.current_position = coord_next
        return animator.update(frame)
        
    def update_transport(self, frame, allowed = None):
        artists = []
        self.agvs = self.agv_manager.get_all()

        if self._needs_stabilization(frame):
            return self._stabilize_initial_frame(
                frame=frame, 
                artists=artists
            )
        #print(self.graph.get_all_nodes_coords()) #---------------------------ta bort nog----
        # TODO: Uppdaterar på position istället för frame (Funkar typ inte än)
        # for agv_id, agv_obj in self.agvs.items():
        #     if self._should_update_missions_pos(agv_obj=agv_obj):
        #         self._update_transport_missions_pos(agv_id=agv_id, agv_obj=agv_obj)
        #         self._resolve_collisions_pos(agv_id=agv_id, agv_obj=agv_obj)
        #         self._update_next_nodes_pos(agv_id=agv_id, agv_obj=agv_obj)
                # self._run_diagnostics()
                # self._run_pbs_events()

        # TODO: Detta fungerar
        if self._should_update_missions_frames(frame=frame):
            self._update_transport_missions()
            self._resolve_collisions()
            self._update_next_nodes()
            self._run_diagnostics()
            self._run_pbs_events()

        # 6. Uppdatera paths + animation
        pub_hold = {}
        for agv_id, agv_obj in self.agvs.items():
            artists.extend(self.update_agv_animation_pos(agv_id, frame))

            # 7. Verkliga positioner
            if self.Reality:
                self.mocap_data = self._get_agv_real_positions()
                if self.mocap_data is not None:
                    pub_hold = self._prepare_agv_payload(
                        pub_hold=pub_hold,
                        agv_id=agv_id
                    )

        if self.Reality:
            self.node.send_one(json.dumps(pub_hold))
        
        return self._end_of_frame(artists)

    def _needs_stabilization(self, frame):
        return (
            frame != (self.last_frame + 1) % self.total_frames
            and frame < self.total_frames
        )
    
    def _stabilize_initial_frame(self, frame, artists):
        for agv_id, agv_obj in self.agvs.items():
            curr = self.graph.get_node_coord(agv_obj.current_node)
            self.animators["agv"][agv_id].update_path([curr])
            artists.extend(self.animators["agv"][agv_id].update(frame))
        if self.Reality is not True:
            return artists
        else:
            return
    
    def _should_update_missions_frames(self, frame):
        return (
            frame % self.steps == 1 
            or self.steps == 1
        )

    def _should_update_missions_pos(self, agv_obj: AGV, min_distance_from_node: float = 0.02):
        x_curr, y_curr = agv_obj.current_position
        x_nxt, y_nxt = self.graph.nodes[agv_obj.current_node].pos()
        x_past, y_past = self.graph.nodes[agv_obj.previous_node_id].pos()

        total_dist = ((x_nxt - x_past)**2 + (y_nxt - y_past)**2)**0.5
        traveled_dist = ((x_curr - x_past)**2 + (y_curr - y_past)**2)**0.5
        remaining_dist = ((x_curr - x_nxt)**2 + (y_curr - y_nxt)**2)**0.5

        return (
            remaining_dist < min_distance_from_node or
            traveled_dist > total_dist
        )
    
    def _update_transport_missions(self):
        for agv_id, agv_obj in self.agvs.items():
            self._update_transport_missions_pos(
                agv_id=agv_id, 
                agv_obj=agv_obj
                )

    def _update_transport_missions_pos(self, agv_id, agv_obj):
        if len(agv_obj.path) <= 1:
            agv_obj.complete_mission()
            mission = self.fleet_manager.create_mission()
            start = agv_obj.current_node
            goal = mission.path[-1]
            new_path = self.path_finder.aStar(start, goal)
            agv_obj.path = new_path
            self.pbs.paths[agv_id] = new_path
        agv_obj.status = "IDLE"
    
    def _resolve_collisions(self, intruder = None):
        self.allowed = self.collision_manager.resolve(self.pursuit, intruder, self.agvs)

    def _resolve_collisions_pos(self, agv_id, agv_obj):
        self.allowed = self.collision_manager.resolve_pos(
            pursuit=self.pursuit,
            intruder=None,
            agv_id=agv_id,
            agv_obj=agv_obj,
            agvs=self.agvs
        )

    def _get_nxt_agv_pos_cord(self, agv_id, agv_obj):
        # 1. Hitta AGVs
        self.executor.spin_once(timeout_sec=0.1)
        self.mocap_data = self.node.mocap_data

        # 2. Fortästt om AGV är hittad
        if self.mocap_data is not None:
            # A. Allmän information om duck från mocap
           
            agv_name = self.agv_names[agv_id]

            wanted_duck = "duck{}".format(agv_name)

            body_index = self.mocap_data['names']
            bodies = self.mocap_data['bodies']
            index = body_index[wanted_duck]

            # B. Bestäm nästa position AGV ska till
            if bodies[index] is None:
                try:
                    next_node = agv_obj.path[1]
                except:
                    next_node = self.graph.get_node_coord(agv_obj.current_node)
                next_coord = self.graph.get_node_coord(next_node)
                self.next_pos[agv_id] = next_coord 

    def _update_next_nodes(self):
        for agv_id, agv_obj in self.agvs.items():
            if self.allowed[agv_id]:
                if self.Reality:
                    self._get_nxt_agv_pos_cord(
                        agv_id=agv_id, 
                        agv_obj=agv_obj
                        )
                else:
                    agv_obj.previous_node_id = agv_obj.current_node
                    agv_obj.current_node = agv_obj.path.pop(1)
                    self.past_pos[agv_id] = self.graph.get_node_coord(agv_obj.previous_node_id)
                    self.next_pos[agv_id] = self.graph.get_node_coord(agv_obj.current_node)

    def _update_next_intruder(self):
        intruder = self.intruder_objs[0]

        if self.Reality:
            self.executor.spin_once(timeout_sec=0.1) #{x:...,y:...}
            self.intruder_data = self.node.intruder_data 
            if self.intruder_data is not None: 
                x = self.intruder_data.get('x',None)
                y = self.intruder_data.get('y',None)
                if x is not None and y is not None:
                    x = x/1000
                    y = y/1000
                    
                    intruder.current_position = (x,y)

                    intr_curr_node = intruder.current_node #Ta fram senaste nod den var på 
                    possible_next = list(self.graph.adj[intr_curr_node].keys()) #grannar till denna nod
                    for adj in possible_next: 
                        next_cord = self.graph.get_node_coord(adj)
                        distan = ((x - next_cord[0])**2 + (y - next_cord[1])**2)**0.5
                        if distan < 0.1: #updatera intruder current_nod om den är nära en granne.
                            intruder.past_node = intr_curr_node # osäker om detta behövs. Kanske kan ta bort i intruder def.
                            intruder.current_node = adj

                    #uppdatera den kontinueligt.
                        #ska nog göra en destansbaserad i stället för startnod och kolla grannar den är nära. 
                        #Tror grannar nog är bäst ändå då det minskar tiden/Ordo O().
    def _update_next_intruder_Drones(self):
        intruder = self.intruder_objs[0]

        if self.Reality:
            self.executor.spin_once(timeout_sec=0.1) #(x,y)
            intruder_data_drone = self.node.intruder_pos

            if self.node.intruder_visible == True:
                #self.node.get_logger().info("Vissible är true häääääär") 
                x = intruder_data_drone[0]
                y = intruder_data_drone[1]
                #self.node.get_logger().info(f"kordinaterna vi fått: x: {x}  y: {y}")
                if x is not None and y is not None:
                    x = x#/1000
                    y = y#/1000

                    
                    intruder.current_position = (x,y)

                    intr_curr_node = intruder.current_node #Ta fram senaste nod den var på 
                    possible_next = list(self.graph.adj[intr_curr_node].keys()) #grannar till denna nod
                    for adj in possible_next: 
                        next_cord = self.graph.get_node_coord(adj)
                        distan = ((x - next_cord[0])**2 + (y - next_cord[1])**2)**0.5
                        if distan < 0.2: #updatera intruder current_nod om den är nära en granne.
                            intruder.past_node = intr_curr_node # osäker om detta behövs. Kanske kan ta bort i intruder def.
                            intruder.current_node = adj
                            self.node.get_logger().info(f"Vi är på nästa nod: {next_cord}")

                    #uppdatera den kontinueligt.
                        #ska nog göra en destansbaserad i stället för startnod och kolla grannar den är nära. 
                        #Tror grannar nog är bäst ändå då det minskar tiden/Ordo O().


    def _update_check_pursuit(self): 
        intruder_found = False

        if self.Reality is True:
            self.executor.spin_once(timeout_sec=0.1) #{x:...,y:...}
            self.intruder_data = self.node.intruder_data  
            if self.intruder_data is not None:
                x = self.intruder_data.get('x',None)
                y = self.intruder_data.get('y',None)
                if x is not None and y is not None:
                    intruder_found = True
        return intruder_found
    
    def _update_check_pursuit_Drones(self): 
        intruder_found = False

        if self.Reality is True:
            self.executor.spin_once(timeout_sec=0.1) #(x,y)
            #self.intruder_data = self.node.intruder_visible  
            if self.node.intruder_visible == True:
                    intruder_found = True
        return intruder_found
                    

    def _update_next_nodes_pos(self, agv_id, agv_obj):
        if self.allowed[agv_id] and len(agv_obj.path) > 1:
            if self.Reality:
                self._get_nxt_agv_pos_cord(
                    agv_id=agv_id, 
                    agv_obj=agv_obj
                    )
            else:
                agv_obj.previous_node_id = agv_obj.current_node
                agv_obj.current_node = agv_obj.path.pop(1)
                self.past_pos[agv_id] = self.graph.get_node_coord(agv_obj.previous_node_id)
                self.next_pos[agv_id] = self.graph.get_node_coord(agv_obj.current_node)

    def _run_diagnostics(self):
        events = self.collision_manager.get_events(self.agvs)
        collisions = [(event.agent_a, event.agent_b) for event in events if event.type == "COLLISION"]
        if collisions:
            print("Kollision upptäckt mellan:")
            for a, b in collisions:
                print(f" - {a} och {b} på nod {self.agvs[a].next_node_id}")

    def _run_pbs_events(self):
        events = self.collision_manager.get_events(self.agvs)
        self.pbs.step(events)

    def update_agv_animation(self, agv_id, agv_obj, frame):
        animator = self.animators["agv"][agv_id]

        # AGV står still
        if not self.allowed[agv_id] or len(agv_obj.path) == 0:
            curr = self.graph.get_node_coord(agv_obj.current_node)
            animator.update_path([curr])
            return animator.update(frame)

        # AGV rör sig (simulerad)
        if not self.Reality:
            if frame % self.steps == 0:
                agv_obj.current_position = self.next_pos[agv_id]
            else:
                dx = (self.next_pos[agv_id][0] - self.past_pos[agv_id][0]) / self.steps
                dy = (self.next_pos[agv_id][1] - self.past_pos[agv_id][1]) / self.steps
                agv_obj.current_position = (
                    agv_obj.current_position[0] + dx,
                    agv_obj.current_position[1] + dy
                )
            animator.update_path([agv_obj.current_position, self.next_pos[agv_id]])
        return animator.update(frame)
    
    def update_agv_animation_pos(self, agv_id, frame):
        agv_obj = self.agv_manager.agvs[agv_id]
        animator = self.animators["agv"][agv_id]

        # AGV står still
        if not self.allowed[agv_id] or len(agv_obj.path) == 0:
            curr = self.graph.get_node_coord(agv_obj.current_node)
            animator.update_path([curr])
            return animator.update(frame)

        # AGV rör sig (simulerad)
        if not self.Reality:
            dx = (self.next_pos[agv_id][0] - self.past_pos[agv_id][0]) / self.steps
            dy = (self.next_pos[agv_id][1] - self.past_pos[agv_id][1]) / self.steps
            agv_obj.current_position = (
                agv_obj.current_position[0] + dx,
                agv_obj.current_position[1] + dy
            )
            animator.update_path([agv_obj.current_position, self.next_pos[agv_id]])
        return animator.update(frame)

    def _get_agv_real_positions(self):
        self.executor.spin_once(timeout_sec=0.1)
        return self.node.mocap_data
    
    def _prepare_agv_payload(self, pub_hold: dict, agv_id: AGVID):
        agv_obj = self.agv_manager.agvs[agv_id]

        agv_name = self.agv_names[agv_id]
        
        wanted_duck = "duck{}".format(agv_name)

        body_index = self.mocap_data['names']
        bodies = self.mocap_data['bodies']
        index = body_index[wanted_duck]

        if bodies[index] is not None:
            position, _ = bodies[index]
            x, y = position[0]/1000, position[1]/1000
            if x is not None or y is not None:
                agv_obj.update_node((x, y))

        # ------------ Skicka nästa nod -----------------
        try:
            nextnext_node_id = agv_obj.path[1] 
            (x1, y1) = self.graph.get_node_coord(nextnext_node_id)

            nextnext_node_id = agv_obj.path[2]
            (x2, y2) = self.graph.get_node_coord(nextnext_node_id)
            pub_hold[wanted_duck] = (x1,y1,x2,y2)
        except:
            try:
                nextnext_node_id = agv_obj.path[1] 
                (x1, y1) = self.graph.get_node_coord(nextnext_node_id)

                pub_hold[wanted_duck] = (x1,y1, x1,y1)
            except:
                (x0, y0) = self.next_pos[agv_id]
                pub_hold[wanted_duck] = (x0,y0,x0,y0)
        return pub_hold

    def _end_of_frame(self, artists):
        self.last_frame += 1
        if self.Reality is not True:
            return artists
        else:
            return 
        
    # ---------------------------------------------------------
    # Kör simuleringen
    # ---------------------------------------------------------
    def run(self):
        self.setup()
        
        if self.Reality == True:
            frame = 0
            while True:
                self.update(frame)
                time.sleep(0.2)
                frame += 1
        else:
            self.ani = FuncAnimation(
                self.fig,
                self.update,
                frames=self.total_frames,
                interval=self.interval_time,
                blit=False
            )
            plt.show()


def main():
    sim = Simulation(
        x_max_nodes=6,  # Multiple of 3
        y_max_nodes=5,
        total_agv=1,
        agv_names = {0:3},
        total_frames=5000,
        interval_time=1,
        Reality=Reality,
        Drones=Drones,
        steps = 5
    )

    sim.run()
if __name__ == "__main__":
    main()