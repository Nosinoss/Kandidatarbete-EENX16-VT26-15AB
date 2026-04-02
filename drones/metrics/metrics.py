import time
import numpy as np

"""
Ett försök till att implementera måttstockar för att jämföra algoritmer, definitioner hittas i rapporten under (2.3 Mått)
Koden är ChatGPT:ad som fan men jag har inte satt mig in i vad vi faktiskt kan mäta från simuleringar/IRL
"""

log = {
	"timestamps": [],		# (float) Tid [s]
	"positions": [],		# (tuple -> float) Avstånd från origo [m], ordning (x, y, z)
	"velocities": [],		# (tuple -> float) Hastighetsvektor [m/s], ordning (x, y, z)
	"battery": [],			# (float) Volt [V]
	"coverage": [],			# (set -> tuple -> float) Mängd över täckta diskreta positioner, ordning (x,y)
	"detections": []		# (float) Tid för upptäckt [s]
}

def detection_time(log) -> float:
	"""
	Tid från start tills första detektion.
	
	Parametrar:
		log(dict):
			- timestamps: list[float]
			- detections: list[float]

	Returnerar:
		float: tid i sekunder till första detektion.
		Nonetype: om detektion aldrig sker.
	"""
	if not log["detections"]:
		return None
	return log["detections"][0]-log["timestamps"][0]	

def coverage(log, total_cells: int) -> float:
	"""
	Andel täckt area.

	Parametrar:
		log(dict):
			- coverage: list[set[(float, float)]]
		total_cells: antal celler i området.

	Returnerar:
		float: andel celler i totalarean som täcktes av drönarnas synfält under körning.
	"""
	return len(log["coverage"])/total_cells

def coverage_time(log, total_cells: int) -> float:
	"""
	Tid tills full täckning endast om coverage() ger full täckning, annars None.

	Parametrar:
		log(dict):
			- timestamps: list[float]
			- coverage: list[set[(float, float)]]
		total_cells: antal celler i området.

	Returnerar:
		float: tid i sekunder till full täckning av området åstadkommit.
		Nonetype: om full täckning aldrig sker.
	"""
	for t, c in zip(log["timestamps"], log["coverage"]):
		if len(c) == total_cells:
			return t
	return None

def overlap_aversion(log) -> float:
	"""
	Andel tid då drönarnas synfält ej överlappade.

	Parametrar:
		log(dict):
			- timestamps: list[float]
	
	Returnerar:
		float: andel tid då drönarnas synfält ej överlappade. Notera att även låg överlappning behandlas lika som en perfekt överlappning.
	"""
	pass

def battery_efficiency(log) -> float:
	"""
	Returnerar den spänning som förbrukats under körning

	Parametrar:
		log(dict):
			- battery: list[float]

	Returnerar:
		float: spänning i volt som förbrukades under körning
	"""
	return log["battery"][0]-log["battery"][-1]

def flight_time(log) -> float:
	"""
	Returnerar total flygtid, huruvida flygningen avslutades på grund av manuellt avbrott eller tomt batteri.

	Parametrar:
		log(dict):
			- timestamps: list[float]

	Returnerar:
		float: total flygtid efter körning.
	"""
	pass

def grace(log) -> float:
	"""
	Ett mått på hur mjukt drönaren flyger, högre poäng är snällare mot hårdvaran och batteriet.

	Parametrar:
		log(dict):
			- velocities: list[tuple]
			- timestamps: list[float]

	Returnerar:
		float: mått på mjukhet, 1 motsvarar perfekt likformig flygning, 0 helt stillastående, mellanvärden är ryckiga.
	"""
	pass
