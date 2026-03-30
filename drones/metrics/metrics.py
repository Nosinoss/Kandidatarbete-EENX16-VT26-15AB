import time
import numpy as np

"""
Ett försök till att implementera måttstockar för att jämföra algoritmer, definitioner hittas i rapporten under (2.3 Mått)
Koden är ChatGPT:ad som fan men jag har inte satt mig in i vad vi faktiskt kan mäta från simuleringar/IRL
"""

log = {
	"timestamps": [],
	"positions": [],
	"velocities": [],
	"battery": [],
	"coverage": [],
	"detections": []
}

def detection_time(log) -> float:
	return log["detections"][0]-log["timestamps"][0]	

def coverage(covered_cells: int, total_cells: int) -> float:
	return covered_cells/total_cells

def coverage_time(log, total_cells: int) -> float:
	for t, c in zip(log["timestamps"], log["coverage"]):
		if len(c) == total_cells:
			return t
	return None

def overlap_aversion(log) -> float:
	pass

def battery_efficiency(log) -> float:
	pass

def flight_time(log) -> float:
	pass

def graciosity(log) -> float:
	pass
