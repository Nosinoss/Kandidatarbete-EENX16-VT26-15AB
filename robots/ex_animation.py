#Exemple taget som insperation från chattgbt
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import heapq 

# --- A* algoritm med logg för visualisering ---
def astar(grid, start, goal):
    rows, cols = len(grid), len(grid[0])

    def heuristic(a, b):
        return abs(a[0] - b[0]) + abs(a[1] - b[1])  # Manhattan-avstånd

    open_set = []
    heapq.heappush(open_set, (0, start))
    came_from = {}
    g_score = {start: 0}

    # lista för visualisering (steg-för-steg)
    visit_order = []

    while open_set:
        _, current = heapq.heappop(open_set)
        visit_order.append(current)  # spara noden som besöks

        if current == goal:
            # återuppbygg vägen
            path = []
            while current in came_from:
                path.append(current)
                current = came_from[current]
            path.append(start)
            path.reverse()
            return path, visit_order

        neighbors = [
            (current[0]+1, current[1]),
            (current[0]-1, current[1]),
            (current[0], current[1]+1),
            (current[0], current[1]-1)
        ]

        for neighbor in neighbors:
            r, c = neighbor
            if 0 <= r < rows and 0 <= c < cols and grid[r][c] != 1:
                tentative_g = g_score[current] + 1
                if neighbor not in g_score or tentative_g < g_score[neighbor]:
                    came_from[neighbor] = current
                    g_score[neighbor] = tentative_g
                    f_score = tentative_g + heuristic(neighbor, goal)
                    heapq.heappush(open_set, (f_score, neighbor))

    return None, visit_order

# --- Griddefinition ---
grid = [
    [0,0,0,0,0,0],
    [0,1,1,0,0,0],
    [0,0,0,1,0,0],
    [0,1,0,0,0,1],
    [0,0,0,0,0,0]
]

start = (0,0)
goal = (4,4) #(kolumn,rad)

# Kör A* och hämta besökta noder + väg
path, visit_order = astar(grid, start, goal)

# --- Visualisering med matplotlib ---
fig, ax = plt.subplots()
im = ax.imshow(grid, cmap='Greys')

# färger:
# 0 = vitt (tom ruta)
# 1 = svart (hinder)
# visit_order = blå
# path = röd

def update(frame):
    ax.clear()
    display_grid = [row[:] for row in grid]  # kopiera original
    # färga besökta noder
    for i in range(frame+1):
        r,c = visit_order[i]
        display_grid[r][c] = 0.5  # grå/blå

    # färga slutvägen om färdigt
    if frame >= len(visit_order)-1 and path:
        for r,c in path:
            display_grid[r][c] = 0.8  # rödaktig

    ax.imshow(display_grid, cmap='cool', vmin=0, vmax=1)
    ax.set_xticks([])
    ax.set_yticks([])

ani = animation.FuncAnimation(fig, update, frames=len(visit_order), interval=300, repeat=False)
plt.show()