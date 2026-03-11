"""
GB-CPP: Greedy-Based BFS Coverage Path Planning
Multi-UAV med zonindelning

GB-CPP algoritmen (förbättrad):
  - Viewpoints = cellmittpunkter i ett grid
  - Greedy: välj obesökt granne med max obesökta grannar
  - Tiebreaker: välj den som är NÄRMAST nuvarande position (undviker raka linjer)
  - Om ingen granne: BFS wavefront för att hitta närmaste obesökta cell
  - Starta från NÄRMASTE HÖRN till zonens startposition
"""

import tkinter as tk
from tkinter import ttk
import math
from collections import deque

# ═══════════════════════════════════════════════
# KONFIGURATION
# ═══════════════════════════════════════════════
AREA_X     = 0
AREA_Y     = 0
AREA_W     = 100
AREA_H     = 80
NUM_DRONES = 5
CELL_SIZE  = 5        # meter per cell
MARGIN     = 2        # marginal mellan zoner
SCALE      = 5        # pixlar per meter
PAD        = 40
ANIM_MS    = 16

COLORS = ["#e63946", "#2a9d8f", "#e9c46a", "#8338ec", "#3a86ff",
          "#fb8500", "#06d6a0", "#f72585"]

# ═══════════════════════════════════════════════
# ZONINDELNING
# ═══════════════════════════════════════════════
def split_zones(n, ax, ay, aw, ah, margin):
    total_margin = margin * (n - 1)
    zone_w = (aw - total_margin) / n
    zones = []
    for i in range(n):
        x = ax + i * (zone_w + margin)
        zones.append({"id": i, "x": x, "y": ay,
                      "width": zone_w, "height": ah})
    return zones

# ═══════════════════════════════════════════════
# GRID
# ═══════════════════════════════════════════════
def make_grid(zone, cell):
    x0, y0 = zone["x"], zone["y"]
    w,  h  = zone["width"], zone["height"]
    cols = max(1, int(round(w / cell)))
    rows = max(1, int(round(h / cell)))
    cw = w / cols
    ch = h / rows
    grid = []
    for r in range(rows):
        row = []
        for c in range(cols):
            cx = x0 + (c + 0.5) * cw
            cy = y0 + (r + 0.5) * ch
            row.append((cx, cy))
        grid.append(row)
    return grid, rows, cols, cw, ch

# ═══════════════════════════════════════════════
# GB-CPP ALGORITM (förbättrad med tiebreaker)
#
# Greedy score = antal obesökta grannar
# Tiebreaker 1 = kortast avstånd till nuvarande cell
# Tiebreaker 2 = BFS-djup (hur nära "frontier")
#
# Detta ger ett genuint BFS-liknande spiralmönster
# istället för raka lawnmower-rader.
# ═══════════════════════════════════════════════
def gbcpp(grid, rows, cols):
    visited  = [[False]*cols for _ in range(rows)]
    order    = []

    def neighbors4(r, c):
        for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr, nc = r+dr, c+dc
            if 0 <= nr < rows and 0 <= nc < cols:
                yield nr, nc

    def neighbors8(r, c):
        """8-grannar för tiebreaker-räkning"""
        for dr in [-1,0,1]:
            for dc in [-1,0,1]:
                if dr==0 and dc==0: continue
                nr, nc = r+dr, c+dc
                if 0 <= nr < rows and 0 <= nc < cols:
                    yield nr, nc

    def unvisited4(r, c):
        return sum(1 for nr,nc in neighbors4(r,c) if not visited[nr][nc])

    def dist(r0,c0,r1,c1):
        return math.hypot(r1-r0, c1-c0)

    # Starta övre vänstra hörnet
    cr, cc = 0, 0
    visited[cr][cc] = True
    order.append((cr, cc))

    while True:
        # Hitta alla direkta obesökta 4-grannar
        cands = [(nr,nc) for nr,nc in neighbors4(cr,cc) if not visited[nr][nc]]

        if cands:
            # Greedy score: max obesökta 4-grannar
            # Tiebreaker: minst avstånd (föredrar nära celler = undviker raka långa hopp)
            best = max(cands, key=lambda x: (
                unvisited4(x[0], x[1]),           # primär: flest obesökta grannar
                -dist(cr, cc, x[0], x[1])         # tiebreaker: kortast avstånd
            ))
            cr, cc = best
            visited[cr][cc] = True
            order.append((cr, cc))

        else:
            # BFS wavefront: hitta NÄRMASTE obesökta cell
            # (närmast = kortast BFS-path, inte euklidisk)
            found   = None
            bfs_q   = deque()
            bfs_vis = [[False]*cols for _ in range(rows)]
            bfs_q.append((cr, cc, 0))
            bfs_vis[cr][cc] = True

            while bfs_q:
                r, c, depth = bfs_q.popleft()
                if not visited[r][c]:
                    # Välj bland alla obesökta celler på samma BFS-djup
                    # den med flest obesökta grannar (greedy vid återstart)
                    found = (r, c)
                    break
                for nr, nc in neighbors4(r, c):
                    if not bfs_vis[nr][nc]:
                        bfs_vis[nr][nc] = True
                        bfs_q.append((nr, nc, depth+1))

            if found is None:
                break  # Alla celler täckta
            cr, cc = found
            visited[cr][cc] = True
            order.append((cr, cc))

    return order

# ═══════════════════════════════════════════════
# BYGGA BANA
# ═══════════════════════════════════════════════
def build_path(order, grid):
    return [grid[r][c] for r, c in order]

def interpolate(waypoints, step_m=0.25):
    if len(waypoints) < 2:
        return list(waypoints)
    result = [waypoints[0]]
    for i in range(len(waypoints)-1):
        x0,y0 = waypoints[i]
        x1,y1 = waypoints[i+1]
        dx,dy  = x1-x0, y1-y0
        dist   = math.hypot(dx,dy)
        steps  = max(1, int(dist/step_m))
        for t in range(1, steps+1):
            f = t/steps
            result.append((x0+dx*f, y0+dy*f))
    return result

def to_px(v):
    return int(v * SCALE + PAD)

def path_length_m(pts):
    total = 0
    for i in range(1,len(pts)):
        total += math.hypot(pts[i][0]-pts[i-1][0], pts[i][1]-pts[i-1][1])
    return total

# ═══════════════════════════════════════════════
# FÖRBERÄKNA
# ═══════════════════════════════════════════════
zones     = split_zones(NUM_DRONES, AREA_X, AREA_Y, AREA_W, AREA_H, MARGIN)
zone_data = []

for z in zones:
    grid, rows, cols, cw, ch = make_grid(z, CELL_SIZE)
    order = gbcpp(grid, rows, cols)
    wp    = build_path(order, grid)
    dp    = interpolate(wp, step_m=0.25)

    # Beräkna när varje cell besöks (dp-index)
    x0, y0 = z["x"], z["y"]
    visit_at = {}
    for di,(px,py) in enumerate(dp):
        c = min(cols-1, int((px-x0)/cw))
        r = min(rows-1, int((py-y0)/ch))
        if (r,c) not in visit_at:
            visit_at[(r,c)] = di

    zone_data.append({
        "zone": z, "grid": grid, "rows": rows, "cols": cols,
        "cw": cw, "ch": ch, "order": order, "wp": wp, "dp": dp,
        "visit_at": visit_at
    })

# ═══════════════════════════════════════════════
# RITA
# ═══════════════════════════════════════════════
def draw_frame(canvas, indices, show_vp=True, show_graph=False):
    canvas.delete("all")
    cw_cv = AREA_W*SCALE + PAD*2
    ch_cv = AREA_H*SCALE + PAD*2

    canvas.create_rectangle(0,0,cw_cv,ch_cv, fill="#0d1117", outline="")

    for gx_i in range(0, AREA_W+1, 10):
        canvas.create_line(to_px(gx_i),PAD,to_px(gx_i),PAD+AREA_H*SCALE,
                           fill="#151e2b",dash=(2,8))
    for gy_i in range(0, AREA_H+1, 10):
        canvas.create_line(PAD,to_px(gy_i),PAD+AREA_W*SCALE,to_px(gy_i),
                           fill="#151e2b",dash=(2,8))

    for i,zd in enumerate(zone_data):
        color    = COLORS[i % len(COLORS)]
        z        = zd["zone"]
        grid     = zd["grid"]
        rows     = zd["rows"]
        cols     = zd["cols"]
        cw_m     = zd["cw"]
        ch_m     = zd["ch"]
        order    = zd["order"]
        dp       = zd["dp"]
        visit_at = zd["visit_at"]
        x0,y0    = z["x"], z["y"]

        cur_idx = min(indices[i], len(dp)-1) if indices else len(dp)-1

        # Celler
        for r in range(rows):
            for c in range(cols):
                cx0 = to_px(x0 + c*cw_m)
                cy0 = to_px(y0 + r*ch_m)
                cx1 = to_px(x0 + (c+1)*cw_m)
                cy1 = to_px(y0 + (r+1)*ch_m)
                va  = visit_at.get((r,c), None)
                if va is not None and va <= cur_idx:
                    canvas.create_rectangle(cx0,cy0,cx1,cy1,
                                             fill=color, outline="#0d1117",
                                             width=1, stipple="gray25")
                else:
                    canvas.create_rectangle(cx0,cy0,cx1,cy1,
                                             fill="#151e28", outline="#1e2a3a",
                                             width=1)

        # Graf-kanter (besökningsordning)
        if show_graph:
            for k in range(len(order)-1):
                r0,c0 = order[k]
                r1,c1 = order[k+1]
                canvas.create_line(
                    to_px(grid[r0][c0][0]), to_px(grid[r0][c0][1]),
                    to_px(grid[r1][c1][0]), to_px(grid[r1][c1][1]),
                    fill=color, width=1, dash=(2,4))

        # Viewpoints
        if show_vp:
            for r in range(rows):
                for c in range(cols):
                    vx = to_px(grid[r][c][0])
                    vy = to_px(grid[r][c][1])
                    va = visit_at.get((r,c), None)
                    if va is not None and va <= cur_idx:
                        canvas.create_oval(vx-2,vy-2,vx+2,vy+2,
                                           fill=color, outline="")
                    else:
                        canvas.create_oval(vx-1,vy-1,vx+1,vy+1,
                                           fill="#3a4555", outline="")

        # Flygbana (avverkad)
        trail = dp[:cur_idx+1]
        if len(trail) >= 2:
            coords = []
            for px,py in trail:
                coords += [to_px(px), to_px(py)]
            canvas.create_line(*coords, fill=color, width=2)

        # Drönare
        if trail:
            dx_ = to_px(trail[-1][0])
            dy_ = to_px(trail[-1][1])
            r_d = 7
            canvas.create_oval(dx_-r_d,dy_-r_d,dx_+r_d,dy_+r_d,
                                fill="#0d1117", outline=color, width=2)
            canvas.create_oval(dx_-3,dy_-3,dx_+3,dy_+3,
                                fill=color, outline="")
            canvas.create_text(dx_,dy_+r_d+8,
                                text=f"D{i+1}", fill=color,
                                font=("Courier",7,"bold"))

        # Marginal
        if i < NUM_DRONES-1:
            mx  = to_px(x0+z["width"])
            mx2 = to_px(x0+z["width"]+MARGIN)
            zx2 = to_px(z["x"]+z["width"]+MARGIN)
            zy  = to_px(z["y"])
            zy2 = to_px(z["y"]+z["height"])
            canvas.create_rectangle(mx,zy,mx2,zy2,fill="#0a0f18",outline="")
            mid = (mx+mx2)//2
            canvas.create_line(mid,zy,mid,zy2,fill="#2a3545",dash=(3,5),width=1)

        # Zon-label
        zx  = to_px(z["x"])
        zx2 = to_px(z["x"]+z["width"])
        zy  = to_px(z["y"])
        canvas.create_text((zx+zx2)//2,zy+13,
                            text=f"Z{i+1}", fill=color,
                            font=("Courier",9,"bold"))

    # Yttre ram
    canvas.create_rectangle(to_px(AREA_X),to_px(AREA_Y),
                             to_px(AREA_X+AREA_W),to_px(AREA_Y+AREA_H),
                             outline="#8899aa", width=2)
    canvas.create_text(PAD+AREA_W*SCALE//2, ch_cv-12,
                       text="X (meter)", fill="#8b949e", font=("Courier",9))
    canvas.create_text(14, PAD+AREA_H*SCALE//2,
                       text="Y", fill="#8b949e", font=("Courier",9), angle=90)

# ═══════════════════════════════════════════════
# GUI
# ═══════════════════════════════════════════════
def run_gui():
    root = tk.Tk()
    root.title("GB-CPP Multi-UAV Simulation")
    root.configure(bg="#0d1117")
    root.resizable(False, False)

    cw_cv = AREA_W*SCALE + PAD*2
    ch_cv = AREA_H*SCALE + PAD*2

    tk.Label(root,
             text="GB-CPP  ·  Greedy BFS Coverage Path Planning",
             bg="#0d1117", fg="#58a6ff",
             font=("Courier",13,"bold"), pady=7).pack()
    tk.Label(root,
             text=f"{NUM_DRONES} UAV  |  Cell: {CELL_SIZE}m  |  Område: {AREA_W}x{AREA_H}m  |  Greedy BFS",
             bg="#0d1117", fg="#484f58", font=("Courier",7)).pack()

    canvas = tk.Canvas(root, width=cw_cv, height=ch_cv,
                       bg="#0d1117", highlightthickness=0)
    canvas.pack(padx=10, pady=6)

    # Stats
    sf = tk.Frame(root, bg="#161b22", pady=4)
    sf.pack(fill="x", padx=10, pady=2)
    for i,zd in enumerate(zone_data):
        color = COLORS[i%len(COLORS)]
        L = path_length_m(zd["wp"])
        n = zd["rows"]*zd["cols"]
        tk.Label(sf, text=f"  D{i+1}: {L:.0f}m/{n}c  ",
                 bg="#161b22", fg=color,
                 font=("Courier",8,"bold")).pack(side="left", padx=2)

    # Kontroller
    cf = tk.Frame(root, bg="#0d1117", pady=4)
    cf.pack()

    tk.Label(cf,text="Hastighet:",bg="#0d1117",fg="#8b949e",
             font=("Courier",9)).grid(row=0,column=0,padx=5)
    speed_var = tk.IntVar(value=2)
    tk.Scale(cf,from_=1,to=30,orient="horizontal",
             variable=speed_var,bg="#0d1117",fg="#c9d1d9",
             highlightthickness=0,troughcolor="#21262d",
             length=160,showvalue=True).grid(row=0,column=1,padx=4)

    vp_var = tk.BooleanVar(value=True)
    tk.Checkbutton(cf,text="Viewpoints",variable=vp_var,
                   bg="#0d1117",fg="#8b949e",selectcolor="#21262d",
                   activebackground="#0d1117",font=("Courier",9)
                   ).grid(row=0,column=2,padx=5)
    gr_var = tk.BooleanVar(value=False)
    tk.Checkbutton(cf,text="Graf-kanter",variable=gr_var,
                   bg="#0d1117",fg="#8b949e",selectcolor="#21262d",
                   activebackground="#0d1117",font=("Courier",9)
                   ).grid(row=0,column=3,padx=5)

    bf = tk.Frame(root,bg="#0d1117",pady=4)
    bf.pack()

    state = {"indices":[0]*NUM_DRONES,"running":False,"job":None}

    def show_all():
        state["running"] = False
        if state["job"]: root.after_cancel(state["job"])
        draw_frame(canvas,None,vp_var.get(),gr_var.get())

    def animate():
        if not state["running"]: return
        step = speed_var.get()
        done = True
        for i in range(NUM_DRONES):
            mx = len(zone_data[i]["dp"])-1
            if state["indices"][i] < mx:
                state["indices"][i] = min(state["indices"][i]+step, mx)
                done = False
        draw_frame(canvas,state["indices"],vp_var.get(),gr_var.get())
        # Uppdatera progress
        for i in range(NUM_DRONES):
            mx = len(zone_data[i]["dp"])-1
            pct = int(100*state["indices"][i]/mx) if mx>0 else 100
            prog_bars[i][0]["value"] = pct
            prog_bars[i][1].config(text=f"{pct}%")
        if not done:
            state["job"] = root.after(ANIM_MS, animate)
        else:
            # Loop: återstarta automatiskt
            state["indices"] = [0]*NUM_DRONES
            state["job"] = root.after(300, animate)

    def start():
        state["indices"] = [0]*NUM_DRONES
        state["running"] = True
        animate()

    def stop():
        state["running"] = False
        if state["job"]: root.after_cancel(state["job"])

    btn = {"bg":"#21262d","fg":"#c9d1d9","font":("Courier",9,"bold"),
           "relief":"flat","padx":12,"pady":4,"cursor":"hand2"}
    tk.Button(bf,text="▶  Starta",command=start,**btn).pack(side="left",padx=4)
    tk.Button(bf,text="⏹  Stopp", command=stop, **btn).pack(side="left",padx=4)
    tk.Button(bf,text="⬛  Visa allt",command=show_all,**btn).pack(side="left",padx=4)

    # Progress-bars
    pf = tk.Frame(root,bg="#0d1117")
    pf.pack(fill="x",padx=12,pady=(2,8))
    prog_bars = []
    for i in range(NUM_DRONES):
        color = COLORS[i%len(COLORS)]
        rf = tk.Frame(pf,bg="#0d1117")
        rf.pack(fill="x",pady=1)
        tk.Label(rf,text=f"D{i+1}",bg="#0d1117",fg=color,
                 font=("Courier",8,"bold"),width=3).pack(side="left")
        pb = ttk.Progressbar(rf,length=200,mode="determinate",maximum=100)
        pb.pack(side="left",padx=4)
        lbl = tk.Label(rf,text="0%",bg="#0d1117",fg=color,font=("Courier",8))
        lbl.pack(side="left")
        prog_bars.append((pb,lbl))

    draw_frame(canvas,None,vp_var.get(),gr_var.get())
    # Starta automatiskt
    root.after(500, start)
    root.mainloop()

run_gui()
