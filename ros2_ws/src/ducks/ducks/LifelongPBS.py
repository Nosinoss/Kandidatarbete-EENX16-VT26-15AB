import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import random
import time
from collections import deque
import math
import heapq
from core_types import *

# ================ ROS =======================
try:
    import rclpy
    from rclpy.node import Node
    from std_msgs.msg import String
    import json
    import math
    import numpy as np

    class MyNode(Node):
        def __init__(self):
            super().__init__('my_node')
            self.publisher = self.create_publisher(String, 'oscar', 10)

        def send_one(self, text):
            msg = String()
            msg.data = text
            self.publisher.publish(msg)
            self.get_logger().info(f"Skickade: {text}")

    Reality = True
except:
    Reality = False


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

    def get_node(self) -> dict[NodeID, Node]:
        return self.nodes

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

    def get_neighbors(self, node_id: int) -> list[Position]:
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
        centrering_x = self.x_max_nodes/2 -0.5
        centrering_y = self.y_max_nodes/2 -0.5

        for x in range(self.x_max_nodes):
            for y in range(self.y_max_nodes):
                id = self.y_max_nodes * x + y
                self.graph.add_node(id,x-centrering_x, y-centrering_y)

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
                self.graph.add_edge(j + x * h, j + (1 + x) * h, bidirectional=False)
            else:
                self.graph.add_edge(j + (1 + x) * h, j + x * h, bidirectional=False)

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
                head_width=0.3,         # Bredd pil
                head_length=0.3,        # Längd pil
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

    def aStar(self, start: int, goal: int):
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
                tentative_g = g_score[current] + cost

                if tentative_g < g_score[neighbor]:
                    came_from[neighbor] = current
                    g_score[neighbor] = tentative_g
                    f_score[neighbor] = tentative_g + self.heuristic(neighbor, goal)
                    open_set.add(neighbor)
        # No path found 
        return None
    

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


class AGV:
    def __init__(self, agv_id: int, start_node_id: int, graph: Graph, history_size: int = 5):
        self.graph = graph

        self.id: AGVID = agv_id
        self.current_node: NodeID = start_node_id

        # ============ Nytt ================
        self.past_node: NodeID = None
        # ==================================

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
            self.current_node = next_node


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
        return [agv for agv in self.agvs.values() if not agv.is_busy]
    
    def get_closest_agv(self, target:int) -> AGV:
        idle = self.get_idle_agvs()

        closest_agv = None
        closest_distance = float("inf")

        target_x, target_y = self.graph.get_node_coord(target)

        for agv in idle:
            agv_x, agv_y = self.graph.get_node_coord(agv.current_node)

            distance = abs(agv_x - target_x) + abs(agv_y - target_y)

            if distance < closest_distance:
                closest_agv = agv
                closest_distance = distance

        return closest_agv

    def get(self, agv_id: int) -> AGV:
        return self.agvs[agv_id]
    
    def get_all(self) -> dict[AGVID, AGV]:
        return self.agvs
    
    def spawn_random_agvs(self, total_agv, graph: Graph):
        for agv_id in range(total_agv):
            occupied = [agv.current_node for agv in self.get_all().values()]
            candidates = [ID for ID, node in graph.get_node().items()
                        if node.accessible and ID not in occupied]
            start = sorted(candidates)
            self.add_agv(agv_id, start)
    

class FleetManager:
    def __init__(self, agv_manager: AGVManager, path_finder: PathFinder, graph: Graph, simulation: Simulation):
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
        agv = self.agv_manager.get(agv_id)
        agv.complete_mission()

    def assign_initial_missions(self, total_nodes):
        for _ in self.agv_manager.get_all().keys():
            self.create_mission()


class CollisionManager:
    def __init__(self, graph: Graph, agv_manager: AGVManager, min_distance: float = 1.0):
        self.graph = graph
        self.agv_manager = agv_manager
        self.min_distance = min_distance

        # Reservationstabeller
        self.reserved_nodes = {}      # nxt_node_id -> agv_id
        self.reserved_edges = {}      # (curr_node_id, nxt_node_id) -> agv_id
        self.occupied_nodes = {}      # curr_node_id -> agv_id
        self.visited_nodes = set()    # node-ID som varit upptagna denna frame

    # ============================================================
    #   HUVUDLOGIKEN - ENDA STÄLLET SOM STOPPAR AGV:ER
    # ============================================================
    def resolve(self, agvs: dict[int, AGV]) -> dict[int, bool]:
        """
        AGV får INTE gå till:
            - en nod som någon står på (node-ID)
            - en nod som någon tidigare stått på denna frame (node-ID)
            - en nod som någon reserverat (node-ID)
            - en kant som är reserverad i motsatt riktning
        """

        # Reset för denna frame
        self.reserved_nodes = {}      # nxt_node_id -> agv_id
        self.reserved_edges = {}      # (curr_node_id, nxt_node_id) -> agv_id
        self.occupied_nodes = {}      # curr_node_id -> agv_id
        self.visited_nodes = set()    # node-ID som varit upptagna denna frame

        allowed = {agv_id: False for agv_id in agvs}


        PO_temporary: list[AGVID, dict[NodeID, NodeID]] = {}

        PO_agv: dict[AGVID, AGVID] = {}
        # ---------------------------------------------------------
        # 1. BLOCK: Markera alla nuvarande node-ID som förbjudna
        # ---------------------------------------------------------
        for agv_id, agv in agvs.items():
            curr = agv.current_node
            self.occupied_nodes[curr] = agv_id
            self.visited_nodes.add(curr)

            if len(agvs[agv_id].path) > 1:
                blocker_node_id = agvs[agv_id].path[1]
                blocker_agv_id = None
                for other_agv_id, agv_obj in agvs.items():
                    if agv_obj.current_node == blocker_node_id:
                        blocker_agv_id = other_agv_id
                current_node_id = agvs[other_agv_id].current_node

                if blocker_agv_id == None:
                    continue
                # Hitta om någon AGV redan claimat blockern
                claimed_by = None
                for other_id, node_dict in PO_temporary.items():
                    if blocker_node_id in node_dict:
                        claimed_by = other_id
                        break

                # Ingen har claimat blockern -> vi claimar den
                if claimed_by is None:
                    PO_temporary[agv_id] = {blocker_node_id: current_node_id}
                    PO_agv[blocker_agv_id] = agv_id

                # Någon har claimat -> jämför ID
                else:
                    if agv_id < claimed_by:
                        # Vi vinner -> ta bort den andra
                        del PO_temporary[claimed_by]
                        PO_temporary[agv_id] = {blocker_node_id: current_node_id}
                        PO_agv[blocker_agv_id] = agv_id
        
        PO_agv = dict(sorted(PO_agv.items()))


        # ---------------------------------------------------------
        # 2. Prioritet: lägre ID först
        # ---------------------------------------------------------
        for agv_id in sorted(agvs.keys()):
            passed_tests = 0
            agv = agvs[agv_id]

            curr = agv.current_node
            nxt = agv.path[1] if len(agv.path) > 1 else curr

            # -----------------------------
            # REGEL 1: Noden är upptagen
            # -----------------------------
            if nxt in self.occupied_nodes:
                # allowed[agv_id] = False
                passed_tests += 1
                continue

            # -----------------------------
            # REGEL 2: Noden är reserverad
            # -----------------------------
            if nxt in self.reserved_nodes:
                # allowed[agv_id] = False
                continue

            # -----------------------------
            # REGEL 3: Noden har besökts tidigare i denna frame
            # -----------------------------
            if nxt in self.visited_nodes:
                # allowed[agv_id] = False
                passed_tests += 1
                continue

            # -----------------------------
            # REGEL 4: Kanten är reserverad i motsatt riktning
            # -----------------------------
            if (nxt, curr) in self.reserved_edges:
                # allowed[agv_id] = False
                passed_tests += 1
                continue
    
            # -----------------------------
            # REGEL 5: Reservera nod och kant
            # -----------------------------
            allowed[agv_id] = True
            self.reserved_nodes[nxt] = agv_id
            self.reserved_edges[(curr, nxt)] = agv_id
            self.visited_nodes.add(nxt)
            allowed = self.child_can_go(
                allowed=allowed,
                PO_agv=PO_agv,
                agv_id=agv_id
            )
            
        allowed = self.cycle_check(allowed, agvs)

        return allowed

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
                agv = self.agv_manager.get(agv_id=agv_id)
                agv_current_node = agv.current_node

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
            if agv_obj.current_node == target:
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
        for agv_id, agv in agvs.items():
            node = agv.current_node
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

        for agv_id, agv in self.agv_manager.get_all().items():
            path = agv.path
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
        for agv_id, agv in self.agv_manager.get_all().items():
            if agv.path and agv.path[0] == node:
                users.add(agv_id)
        return users

    # -----------------------------
    # Kolla om någon vill använda en nod i användning
    # -----------------------------
    def agents_using_node(self, node: NodeID) -> set[AGVID]:
        """Returnerar alla agenter vars path använder noden."""
        users = set()

        for agv_id, path in [(agvid, agv.path) for agvid, agv in self.agv_manager.get_all().items()]:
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


        # ===================== Problem med huvudlogiken =========================
        self._pbs_replan(affected)
        self._update_reservation_table()

    # ---------------------------------------------------------
    # INITIAL PLAN
    # ---------------------------------------------------------
    def _initial_plan(self):
        self.paths = self._pp(self.agents)
        self._update_reservation_table()

        for agv in self.agents:
            self.PO[agv] = set()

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
            paths_key = tuple(sorted((agv, tuple(path)) for agv, path in paths.items()))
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


class Simulation:
    def __init__(self, x_max_nodes, y_max_nodes, total_agv, total_frames, interval_time, Reality, steps = 20):
        # -------------------- ROS -----------------------
        self.Reality = Reality
        if self.Reality == True:
            rclpy.init()
            self.node = MyNode()

            self.executor = rclpy.executors.SingleThreadedExecutor()
            self.executor.add_node(self.node)

        self.curr_pos = {}
        self.past_pos = {}
        self.next_pos = {}
        self.steps = steps
        self.last_frame = total_frames

        self.x_max_nodes = x_max_nodes
        self.y_max_nodes = y_max_nodes
        self.total_agv = total_agv
        self.total_frames = total_frames
        self.interval_time = interval_time
        self.total_nodes = x_max_nodes * y_max_nodes

        # --- Skapa fig och ax ---
        self.fig, self.ax = plt.subplots()

        # --- Skapa alla managers ---
        self.graph = Graph()
        self.graph_builder = GraphBuilder(self.graph)
        self.graph_plotter = GraphPlotter(self.graph)
        self.path_finder = PathFinder(self.graph)
        self.agv_manager = AGVManager(self.graph)
        self.fleet_manager = FleetManager(self.agv_manager, self.path_finder, self.graph, self)
        self.collision_manager = CollisionManager(
            graph=self.graph,
            agv_manager=self.agv_manager,
            min_distance=0.001
        )

        self.animators = []
        self.pbs = None     # Uppdateras för varje frame

    # ---------------------------------------------------------
    # Setup
    # ---------------------------------------------------------
    def setup_graph(self):
        self.graph_builder.generate(self.x_max_nodes, self.y_max_nodes)

    def spawn_agvs(self):
        for agv_id in range(self.total_agv):
            occupied = [agv.current_node for agv in self.agv_manager.get_all().values()]
            candidates = [
                ID for ID, node in self.graph.get_node().items()
                if node.accessible and ID not in occupied
            ]
            start_node = random.choice(candidates)
            self.agv_manager.add_agv(agv_id, start_node)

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
            self.animators.append(PathAnimator(self.ax, start_coord, agv_id))

    # ---------------------------------------------------------
    # Update loop (kärnan)
    # ---------------------------------------------------------
    
    def update(self, frame):
        
        artists = []
        agvs = self.agv_manager.get_all()

        # ========= Nytt =============
        if frame != (self.last_frame + 1) % self.total_frames and frame < self.total_frames:
            for agv_id, agv in agvs.items():
                curr = self.graph.get_node_coord(agv.current_node)
                self.animators[agv_id].update_path([curr])

                artists.extend(self.animators[agv_id].update(frame))
            
            if self.Reality != True:
                return artists
            else:
                return
        
        if frame % self.steps == 1 or self.steps == 1:
            # 1. Nya missions

            self.allowed = {agv_id: True for agv_id in agvs.keys()}
            for agv_id, agv in agvs.items():
                if len(agv.path) <= 1:
                    agv.complete_mission()
                    mission = self.fleet_manager.create_mission()

                    start = agv.current_node
                    goal = mission.path[-1]

                    new_path = self.path_finder.aStar(start, goal)
                    agv.path = new_path
                    self.pbs.paths[agv_id] = new_path

            # 2. Collision resolve
            self.allowed = self.collision_manager.resolve(agvs)

            # 3. Hämta nästa nod AGV ska till
            for agv_id, agv in agvs.items():
                if self.allowed[agv_id] and len(agv.path) > 1:
                    
                    # =============== Nytt ===================

                    agv.past_node = agv.current_node
                    agv.current_node = agv.path.pop(1)
                    self.past_pos[agv_id] = self.graph.get_node_coord(agv.past_node)
                    self.next_pos[agv_id] = self.graph.get_node_coord(agv.current_node)

                    # =======================================

            # 4. Diagnostik
            events = self.collision_manager.get_events(agvs)
            collisions = [(event.agent_a, event.agent_b) for event in events if event.type == "COLLISION"]
            if collisions:
                print("Kollision upptäckt mellan:")
                for a, b in collisions:
                    print(f" - {a} och {b} på nod {agvs[a].next_node}")

            # 5. PBS-event
            events = self.collision_manager.get_events(agvs)
            self.pbs.step(events)

        # 6. Uppdatera paths + animation
        for agv_id, agv in agvs.items():
            # print(self.pbs.paths[agv_id])
            agv.path = self.pbs.paths[agv_id]

            if self.allowed[agv_id] and len(agv.path) >= 1:       # AGV kör

                # ============= Nytt ==============
                curr_coord = {}
                curr_coord[agv_id] = agv.current_position
                if frame % self.steps == 0:
                    curr_coord[agv_id] = self.next_pos[agv_id]
                else:
                    curr_coord[agv_id] = ((self.next_pos[agv_id][0]-self.past_pos[agv_id][0])/self.steps + curr_coord[agv_id][0], 
                                            (self.next_pos[agv_id][1]-self.past_pos[agv_id][1])/self.steps + curr_coord[agv_id][1])
                agv.current_position = curr_coord[agv_id]

                self.animators[agv_id].update_path([curr_coord[agv_id], self.next_pos[agv_id]])

            else:                                           # AGV står stilla
                curr = self.graph.get_node_coord(agv.current_node)
                self.animators[agv_id].update_path([curr])

            artists.extend(self.animators[agv_id].update(frame))

            # ============= ROS ==================
            if self.Reality == True:
                # ----------- Hämta nuvarande position ----------------
                # x, y = 0,0 # Hämta nuvarande position 
                # agv.update_node(x, y)
                # ------------ Skicka nästa nod -----------------

                (x1, y1) = self.next_pos[agv_id]
                self.node.send_one("duck{},{},{}".format(agv_id + 3, x1, y1))   # duck_name, x1, y1 = msg.split(",")
                self.executor.spin_once(timeout_sec=0.1)
                
        self.last_frame += 1

        if self.Reality != True:
            return artists
        else:
            return 

    # ---------------------------------------------------------
    # Kör simuleringen
    # ---------------------------------------------------------
    def run(self):
        self.setup_graph()              # Skapar graf
        self.spawn_agvs()               # Skapar AGV
        self.assign_initial_missions()  # Skapar första mission
        self.setup_pbs()                # Gör så att AGV inte krockar
        self.setup_animation()          # Startar animation
        self.graph_plotter.plot_graph() # Ritar grafen och fordon
        
        

        
        if self.Reality == True:
            frame = 0
            while True:
                self.update(frame)
                time.sleep(0.1)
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
        x_max_nodes=12,  # Multiple of 3
        y_max_nodes=5,
        total_agv=48,
        total_frames=5,
        interval_time=1,
        Reality=Reality,
        steps = 5
    )

    sim.run()
if __name__ == "__main__":
    main()