"""
Drone Multi-Zone Lawnmower Simulation
- En stor rektangel uppdelad i N zoner
- En drönare per zon, rör sig mjukt
"""
import tkinter as tk
import math

AREA_X     = 0
AREA_Y     = 0
AREA_W     = 100
AREA_H     = 80
NUM_DRONES = 5      # <-- ändra antal drönare/zoner här
SPACING    = 5
MARGIN     = 2
SCALE      = 5
PAD        = 50
ANIM_MS    = 16

COLORS = ["#e63946", "#2a9d8f", "#e9c46a", "#8338ec", "#3a86ff",
          "#fb8500", "#06d6a0", "#f72585"]

def split_zones(n, ax, ay, aw, ah, margin):
    total_margin = margin * (n - 1)
    zone_w = (aw - total_margin) / n
    zones = []
    for i in range(n):
        x = ax + i * (zone_w + margin)
        zones.append({"id": i, "x": x, "y": ay, "width": zone_w, "height": ah})
    return zones

def lawnmower_waypoints(zone, spacing):
    x0, y0 = zone["x"], zone["y"]
    w, h   = zone["width"], zone["height"]
    pts    = []
    y      = y0 + spacing / 2
    col    = 0
    while y <= y0 + h + 0.01:
        if col % 2 == 0:
            pts.append((x0,     y))
            pts.append((x0 + w, y))
        else:
            pts.append((x0 + w, y))
            pts.append((x0,     y))
        y   += spacing
        col += 1
    return pts

def interpolate(waypoints, step_m=0.3):
    result = [waypoints[0]]
    for i in range(len(waypoints) - 1):
        x0, y0 = waypoints[i]
        x1, y1 = waypoints[i + 1]
        dx = x1 - x0
        dy = y1 - y0
        dist = math.hypot(dx, dy)
        n_steps = max(1, int(dist / step_m))
        for t in range(1, n_steps + 1):
            f = t / n_steps
            result.append((x0 + dx * f, y0 + dy * f))
    return result

def to_px(v):
    return int(v * SCALE + PAD)

def path_length_m(pts):
    total = 0
    for i in range(1, len(pts)):
        total += math.hypot(pts[i][0]-pts[i-1][0], pts[i][1]-pts[i-1][1])
    return total

zones     = split_zones(NUM_DRONES, AREA_X, AREA_Y, AREA_W, AREA_H, MARGIN)
waypoints = [lawnmower_waypoints(z, SPACING) for z in zones]
dense     = [interpolate(wp, step_m=0.3) for wp in waypoints]

def draw_frame(canvas, indices):
    canvas.delete("all")
    cw = AREA_W * SCALE + PAD * 2
    ch = AREA_H * SCALE + PAD * 2

    # Bakgrund
    canvas.create_rectangle(0, 0, cw, ch, fill="#0d1117", outline="")

    # Rutnät
    for gx in range(0, AREA_W + 1, 10):
        canvas.create_line(to_px(gx), PAD, to_px(gx), PAD + AREA_H*SCALE,
                           fill="#1a2030", dash=(2, 8))
    for gy in range(0, AREA_H + 1, 10):
        canvas.create_line(PAD, to_px(gy), PAD + AREA_W*SCALE, to_px(gy),
                           fill="#1a2030", dash=(2, 8))

    # ── ZONER: bakgrundsfärg + streckad zonlinje ──
    for i, zone in enumerate(zones):
        color = COLORS[i % len(COLORS)]
        zx  = to_px(zone["x"])
        zy  = to_px(zone["y"])
        zx2 = to_px(zone["x"] + zone["width"])
        zy2 = to_px(zone["y"] + zone["height"])

        # Zonbakgrund (stipple = genomskinlig effekt)
        canvas.create_rectangle(zx, zy, zx2, zy2,
                                 fill=color, outline="", stipple="gray12")

        # Vertikal zonlinje (höger kant, ej sista zon)
        if i < NUM_DRONES - 1:
            # Rita marginalområde som mörk vertikal stripe
            mx  = to_px(zone["x"] + zone["width"])
            mx2 = to_px(zone["x"] + zone["width"] + MARGIN)
            canvas.create_rectangle(mx, zy, mx2, zy2,
                                     fill="#0d1117", outline="")
            # Mittlinje i marginalen
            mid = (mx + mx2) // 2
            canvas.create_line(mid, zy, mid, zy2,
                                fill="#333d4d", dash=(4, 6), width=1)

        # Zonlabel överst i mitten
        canvas.create_text((zx+zx2)//2, zy + 16,
                            text=f"Z{i+1}",
                            fill=color, font=("Courier", 10, "bold"))

    # ── YTTRE RAM (en stor rektangel runt allt) ──
    canvas.create_rectangle(to_px(AREA_X), to_px(AREA_Y),
                             to_px(AREA_X + AREA_W), to_px(AREA_Y + AREA_H),
                             outline="#aabbcc", width=2)

    # ── BANOR OCH DRÖNARE ──
    for i, (zone, wp, dp) in enumerate(zip(zones, waypoints, dense)):
        color = COLORS[i % len(COLORS)]

        # Hel bana (mörk kontur)
        if len(wp) >= 2:
            wcoords = []
            for (px, py) in wp:
                wcoords += [to_px(px), to_px(py)]
            canvas.create_line(*wcoords, fill="#2a3040", width=1)

        # Avverkad spår
        idx = min(indices[i], len(dp) - 1) if indices else len(dp) - 1
        trail = dp[:idx + 1]
        if len(trail) >= 2:
            tcoords = []

            for (px, py) in trail:
                tcoords += [to_px(px), to_px(py)]
            canvas.create_line(*tcoords, fill=color, width=2)

        # Drönare
        if trail:
            cx = to_px(trail[-1][0])
            cy = to_px(trail[-1][1])
            r  = 8
            # Skugga
            canvas.create_oval(cx-r+2, cy-r+2, cx+r+2, cy+r+2,
                                fill="#000000", outline="", stipple="gray50")
            # Kropp
            canvas.create_oval(cx-r, cy-r, cx+r, cy+r,
                                fill="#0d1117", outline=color, width=2)
            # Kärna
            canvas.create_oval(cx-3, cy-3, cx+3, cy+3,
                                fill=color, outline="")
            # Drönarnummer
            canvas.create_text(cx, cy+r+8, text=f"D{i+1}",
                                fill=color, font=("Courier", 7, "bold"))

    # Axlar
    canvas.create_text(PAD + AREA_W*SCALE//2, ch - 14,
                       text="X (meter)", fill="#8b949e", font=("Courier", 9))
    canvas.create_text(16, PAD + AREA_H*SCALE//2,
                       text="Y", fill="#8b949e", font=("Courier", 9), angle=90)

def run_gui():
    root = tk.Tk()
    root.title("Drone Zone Lawnmower Simulation")
    root.configure(bg="#0d1117")
    root.resizable(False, False)

    cw = AREA_W * SCALE + PAD * 2
    ch = AREA_H * SCALE + PAD * 2

    tk.Label(root, text="DRONE ZONE SIMULATION",
             bg="#0d1117", fg="#58a6ff",
             font=("Courier", 14, "bold"), pady=8).pack()

    canvas = tk.Canvas(root, width=cw, height=ch,
                       bg="#0d1117", highlightthickness=0)
    canvas.pack(padx=10)

    # Stats
    stats_frame = tk.Frame(root, bg="#161b22", pady=5)
    stats_frame.pack(fill="x", padx=10, pady=4)
    for i in range(NUM_DRONES):
        color = COLORS[i % len(COLORS)]
        L = path_length_m(waypoints[i])
        tk.Label(stats_frame, text=f"  D{i+1}: {L:.0f}m  ",
                 bg="#161b22", fg=color,
                 font=("Courier", 9, "bold")).pack(side="left", padx=2)

    # Hastighets-slider
    sf = tk.Frame(root, bg="#0d1117")
    sf.pack(pady=4)
    tk.Label(sf, text="Hastighet:", bg="#0d1117", fg="#8b949e",
             font=("Courier", 10)).pack(side="left", padx=6)
    speed_var = tk.IntVar(value=1)
    tk.Scale(sf, from_=1, to=20, orient="horizontal",
             variable=speed_var, bg="#0d1117", fg="#c9d1d9",
             highlightthickness=0, troughcolor="#21262d",
             length=220, showvalue=True).pack(side="left")

    ctrl = tk.Frame(root, bg="#0d1117", pady=6)
    ctrl.pack()

    state = {"indices": [0]*NUM_DRONES, "running": False, "job": None}

    def show_all():
        state["running"] = False
        if state["job"]:
            root.after_cancel(state["job"])
        draw_frame(canvas, None)

    def animate():
        if not state["running"]:
            return
        step = speed_var.get()
        all_done = True
        for i in range(NUM_DRONES):
            max_idx = len(dense[i]) - 1
            if state["indices"][i] < max_idx:
                state["indices"][i] = min(state["indices"][i] + step, max_idx)
                all_done = False
        draw_frame(canvas, state["indices"])
        if not all_done:
            state["job"] = root.after(ANIM_MS, animate)
        else:
            state["running"] = False

    def start():
        state["indices"] = [0] * NUM_DRONES
        state["running"] = True
        animate()

    def stop():
        state["running"] = False
        if state["job"]:
            root.after_cancel(state["job"])

    btn = {"bg": "#21262d", "fg": "#c9d1d9",
           "font": ("Courier", 9, "bold"),
           "relief": "flat", "padx": 14, "pady": 5, "cursor": "hand2"}

    tk.Button(ctrl, text="Starta",    command=start,    **btn).pack(side="left", padx=4)
    tk.Button(ctrl, text="Stopp",     command=stop,     **btn).pack(side="left", padx=4)
    tk.Button(ctrl, text="Visa allt", command=show_all, **btn).pack(side="left", padx=4)

    tk.Label(root,
             text=f"  {NUM_DRONES} dronare  |  {AREA_W}x{AREA_H} m  |  "
                  f"Radavst. {SPACING} m  |  Marginal {MARGIN} m",
             bg="#0d1117", fg="#484f58",
             font=("Courier", 8)).pack(pady=(0, 8))

    draw_frame(canvas, None)
    root.mainloop()


run_gui()
