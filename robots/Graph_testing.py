class Graph: 
    def __init__(self, directed = False):
        self.direction = directed
        self.adj_list = dict()
    
    def __repr__(self):
        graph_str = ""
        for node, neighbours in self.adj_list.items():
            graph_str += f"{node} -> {neighbours}\n"
        return graph_str
    
    def to_adj_matrix(self):
        # Sortera noderna så matrisen får stabil ordning
        nodes = sorted(self.adj_list.keys())
        index = {node: i for i, node in enumerate(nodes)}

        # Skapa tom NxN-matris
        size = len(nodes)
        matrix = [[0] * size for _ in range(size)]

        # Fyll i matrisen
        for from_node, neighbors in self.adj_list.items():
            i = index[from_node]
            for edge in neighbors:
                if isinstance(edge, tuple):
                    to_node, weight = edge
                else:
                    to_node, weight = edge, 1  # oviktad kant = 1

                j = index[to_node]
                matrix[i][j] = weight
        return matrix

    def add_node(self, node):
        if node not in self.adj_list:
            self.adj_list[node] = set()
        else:
            raise ValueError("Node exists already")

    
    def remove_node(self, node):
        if node not in self.adj_list:
            raise ValueError("Node does not exist")
        
        for neighbours in self.adj_list.values():
            neighbours.discard(node)

        del self.adj_list[node]


    def add_edge(self, from_node, to_node, weight=None):
        # Se till att båda noderna finns
        if from_node not in self.adj_list:
            self.add_node(from_node)
        if to_node not in self.adj_list:
            self.add_node(to_node)

        # Skapa tuple om vikt finns, annars bara noden
        edge = to_node if weight is None else (to_node, weight)
        self.adj_list[from_node].add(edge)

        # Om grafen är odirected, lägg till motsatt kant
        if not self.direction:
            reverse_edge = from_node if weight is None else (from_node, weight)
            self.adj_list[to_node].add(reverse_edge)

    def remove_edge(self, from_node, to_node):
        if from_node in self.adj_list:
            if to_node in self.adj_list[from_node]:
                self.adj_list[from_node].remove(to_node)
            else:
                raise ValueError('Edge does not exist')
            
            if not self.direction:
                if from_node in self.adj_list[to_node]:
                    self.adj_list[to_node].remove(from_node)
        else:
            raise ValueError("Edge does not exist")

    def get_neighbors(self, node):
        return self.adj_list.get(node, set())

    def has_node(self, node):
        return node in self.adj_list

    def has_edge(self, from_node, to_node):
        if from_node in self.adj_list:
            return to_node in self.adj_list[from_node]
        return False

    def get_node(self):
        return list(self.adj_list.keys())

    def get_edge(self):
        edges = []
        for from_node, neighbors in self.adj_list.items():
            for to_node in neighbors:
                edges.append((from_node, to_node))
        return edges

    def bfs(self, start):
        visited = set()
        queue = [start]
        order = []

        while queue:
            node = queue.pop(0)
            if node not in visited:
                visited.add(node)
                order.append(node)
                neighbors = self.get_neighbors(node)
                for neighbor in neighbors:
                    if isinstance(neighbor, tuple):
                        neighbor = neighbor[0]
                    if neighbor not in visited:
                        queue.append(neighbor)
        return order

    def dfs(self, start):
        visited = set()
        stack = [start]
        order = []

        while stack:
            node = stack.pop()
            if node not in visited:
                visited.add(node)
                order.append(node)
                neighbors = self.get_neighbors(node)
                for neighbor in sorted(neighbors, reverse=True):
                    if isinstance(neighbor, tuple):
                        neighbor = neighbor[0]
                    if neighbor not in visited:
                        stack.append(neighbor)
        return order
    
def dijkstra(self, start):
    import heapq

    # Avstånd till alla noder: start på 0, övriga på oändligt
    distances = {node: float('inf') for node in self.adj_list}
    distances[start] = 0

    # Prioritetskö (heap) där minsta avstånd alltid ligger först
    heap = [(0, start)]

    # Kör så länge det finns noder att bearbeta
    while heap:

        # Ta ut noden med lägst känt avstånd
        current_distance, current_node = heapq.heappop(heap)

        # Hoppa över om detta är en gammal, sämre väg
        if current_distance > distances[current_node]:
            continue

        # Gå igenom alla grannar
        neighbors = self.adj_list.get(current_node, set())
        for neighbor in neighbors:

            # Hantera både viktade och oviktade kanter
            if isinstance(neighbor, tuple):
                to, weight = neighbor
            else:
                to, weight = neighbor, 1

            # Räkna ut nytt avstånd
            distance = current_distance + weight

            # Om detta är en bättre väg, uppdatera och lägg i heapen
            if distance < distances[to]:
                distances[to] = distance
                heapq.heappush(heap, (distance, to))

    return distances
    
if __name__ == '__main__':
    g = Graph(directed=True)

    g.add_edge('A', 'B', 1)
    g.add_edge('A', 'C', 10)
    g.add_edge('B', 'C', 1)
    g.add_edge('B', 'D', 1)
    g.add_edge('C', 'D', 1)
    g.add_edge('C', 'E', 1)
    g.add_edge('D', 'F', 1)
    g.add_edge('E', 'F', 1)
    g.add_edge('F', 'H', 1)
    g.add_edge('H', 'I', 1)
    g.add_edge('G', 'I', 100)

    print(g)

    import numpy as np
    print(np.array(g.to_adj_matrix()))

    print("BFS from A:", g.bfs('A'))
    print("DFS from A:", g.dfs('A'))
    print("Dijkstra from A:", g.dijkstra('A'))

