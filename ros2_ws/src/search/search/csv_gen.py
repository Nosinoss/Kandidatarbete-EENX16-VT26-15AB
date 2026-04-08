import os
import csv
import math
import shutil

def test_sine_x(t, params):
	A = params["width"]/2
	center = A						# Lite onödig just här men bra för scaling
	omega = 2*math.pi/params["total_time"]

	x = A*math.sin(omega*t)+center
	y = params["y"]
	z = params["z"]
	yaw = 0

	return x, y, z, yaw

def generate_csv(filename, src, dst, traj_fct, params):
	total_time = params["total_time"]
	steps = params["steps"]
	dt = total_time / steps

	with open(filename, "w", newline="") as f:
		writer = csv.writer(f)
		writer.writerow(["time", "x", "y", "z", "yaw"])

		for i in range(steps+1):
			t = i*dt
			result = traj_fct(t, params)
			if len(result) != 4:
				raise ValueError("Den givna funktionen gav ej tillbaka alla nödvändiga parametrar (x, y, z, yaw) här!")

			writer.writerow([t, *result])

	shutil.move(src, dst)

def main():
	source = 'test.csv'

	destination = 'data/test.csv'
	
	params = {
		"width": 1.0,
		"depth": 1.0,
		"z": 1.0,
		"y": 0.0,
		"total_time": 10.0,
		"steps": 100,

		# Nedanstående främst för trig-algoritmer som Lissajous
		"freq_x": 2.0,
		"freq_y": 3.0,
		"delta": math.pi/2
	}

	generate_csv("test.csv", source, destination, test_sine_x, params)

if __name__ == "__main__":
	main()

