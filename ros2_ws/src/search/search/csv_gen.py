import os
import csv
import math
import shutil
import numpy as np
import argparse


def acc_limiter(t, params, max_acc):
    A = params["width"]
    B = params["depth"]
    a = params.get("freq_x", 1.0)
    b = params.get("freq_y", 1.0)

    amax = max(A * a**2, B * b**2)

    scale = min(1.0, math.sqrt(max_acc / amax))

    return t * scale


def spiral_time_from_acc(params):
    a = params["width"] / 2
    b = params["depth"] / 2

    spacing = params.get("line_spacing", 0.1)

    r_min = params["r_min"]
    r_max = math.sqrt(a**2 + b**2)

    turns = max(1, int((r_max * (1 - r_min)) / spacing))

    max_acc = params["max_acc"]

    # Den effektiva radien / RMS ska vara bättre enligt Google
    r_eff = math.sqrt(a**2 + b**2)

    r_min = params["r_min"] * r_eff
    r_avg = (r_eff + r_min) / 2

    safety = params[
        "safety"
    ]  # Kan behövas ställas in ytterligare oklart, en hittepå variabel

    T = 2 * math.pi * turns * math.sqrt((r_avg * safety) / max_acc)
    return T


def rectilinear_search(t, params):
    A = params["width"]
    B = params["depth"]
    T = params["total_time"]

    spacing = params["line_spacing"]
    lines = max(2, int(B / spacing) + 1)

    # total path length (approx)
    L_total = lines * A

    # progress along path (this replaces time scaling)
    s = t / T
    d = s * L_total

    # which line are we on
    line_idx = int(d // A)
    line_idx = min(line_idx, lines - 1)

    # progress along current line
    line_d = d % A
    line_s = line_d / A

    # zig-zag direction
    if line_idx % 2 == 0:
        x = -A / 2 + A * line_s
    else:
        x = A / 2 - A * line_s

    # vertical position
    y = -B / 2 + spacing * line_idx
    y = min(y, B / 2)

    return x, y, params["z"], 0


def spiral_search(t, params):
    A = params["width"]
    B = params["depth"]
    T = params["total_time"]
    s = t / T  # normaliserad tid [0,1]

    a = A / 2
    b = B / 2

    r_min = params[
        "r_min"
    ]  # Hur långt från centrum är tillräckligt bra, dvs slipper skarpa svängar i slutet.

    spacing = params.get("line_spacing", 0.1)

    r_max = math.sqrt(a**2 + b**2)

    turns = max(1, int((r_max * (1 - r_min)) / spacing))

    r_scale = (
        r_min + (1 - r_min) * s
    )  # Bestämmer skal enligt hur snabbt vi rör oss mot centrum eller från.
    # r_scale = 1 - (1 - r_min) * s					# Detta börjar utifrån och rör sig inåt

    theta = 2 * math.pi * turns * s  # Bestämmer hur snabbt vi roterar

    x = (a * r_scale) * math.cos(theta)
    y = (b * r_scale) * math.sin(theta)

    return x, y, params["z"], 0


def lissajous_curve(t, params):
    t = acc_limiter(t, params, params["max_acc"])
    A = params["width"]
    B = params["depth"]
    a = params["freq_x"]
    b = params["freq_y"]
    delta = params["delta"]

    x = A * math.sin(a * t + delta)
    y = B * math.sin(b * t)
    z = params["z"]
    yaw = 0

    return x, y, z, yaw


def generate_csv(filename, traj_fct, params):
    total_time = params["total_time"]
    segment_duration = params.get("segment_duration", 1.0)
    points_per_segment = params.get("points_per_segment", 50)

    if traj_fct == spiral_search:
        params["total_time"] = spiral_time_from_acc(params)
        total_time = params["total_time"]

    print("Optimala T:", total_time)
    # Skapa CSV-filen
    rows = []

    t0 = 0.0
    while t0 < total_time:
        t1 = min(t0 + segment_duration, total_time)
        ts = np.linspace(t0, t1, points_per_segment)
        x_points, y_points, z_points, yaw_points = [], [], [], []

        for t in ts:
            x, y, z, yaw = traj_fct(t, params)
            x_points.append(x)
            y_points.append(y)
            z_points.append(z)
            yaw_points.append(yaw)
            # params["global_t"] = params["global_t"] + (t+1)

        x_coeffs = np.polyfit(np.linspace(0, 1, points_per_segment), x_points, 7)[::-1]
        y_coeffs = np.polyfit(np.linspace(0, 1, points_per_segment), y_points, 7)[::-1]
        z_coeffs = np.polyfit(np.linspace(0, 1, points_per_segment), z_points, 7)[::-1]
        yaw_coeffs = np.polyfit(np.linspace(0, 1, points_per_segment), yaw_points, 7)[
            ::-1
        ]

        row = [t1 - t0]
        row.extend(x_coeffs)
        row.extend(y_coeffs)
        row.extend(z_coeffs)
        row.extend(yaw_coeffs)
        rows.append(row)

        t0 = t1

    # Hantera skapande och förflyttning av fil
    with open(filename, "w", newline="") as f:
        writer = csv.writer(f)

        header = ["duration"]
        for axis in ["x", "y", "z", "yaw"]:
            for i in range(8):
                header.append(f"{axis}^{i}")

        writer.writerow(header)

        for row in rows:
            writer.writerow(row)

    size_bytes = os.path.getsize(filename)
    size_kb = size_bytes / 1024

    print(f"CSV saved to: {filename}")
    print(f"File size: {size_bytes} bytes ({size_kb:.2f} KB)")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--traj", type=str,default="lissajous")
    parser.add_argument("--out",type=str, default="data/lissajous.csv")
    parser.add_argument("--w",type=float, default=1.0)						# Justera Default här ifall ni vill justera manuellt width
    parser.add_argument("--d",type=float, default=1.0)						# Justera Default här ifall ni vill justera manuellt depth
    parser.add_argument("--line_space",type=float, default=0.15)			# Justera Default här ifall ni vill justera manuellt line_spacing rectilinear
    parser.add_argument("--acc",type=float, default=0.2)
    parser.add_argument("--time",type=float, default=90)
    args = parser.parse_args()
    
    
    params = {
		"width": args.w,
		"depth": args.d,
		"z": 1.0,
		"y": 0.0,
		"total_time": args.time,
		"steps": 100,
		"max_acc": args.acc,
		"points_per_segment": 20,

		# Nedanstående främst för trig-algoritmer som Lissajous
		"freq_x": 3,
		"freq_y": 1,
		"delta": math.pi/2,
		"points_per_segment": 20,
  
		# Nedanstående tillhör främst spiral search
		"r_min": 0.1,
		"safety": 1.5,				# För att inte få för hög acc
  
		# Nedanståend tillhör rectilinear
		"line_spacing": args.line_space
	}
    
    params["total_time"] = 2*np.pi* (params["freq_y"]/np.gcd(params["freq_x"],params["freq_y"]))
    
    if args.traj == "spiral":
        traj_fct = spiral_search
    elif args.traj == "lissajous":
        traj_fct = lissajous_curve
    elif args.traj == "rectilinear":
        traj_fct = rectilinear_search
    else:
        raise ValueError(f"Unknow trajectory type: {args.traj}")
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    generate_csv(args.out, traj_fct, params)


if __name__ == "__main__":
    main()
