from metrics.metrics import log		# drones/metrics/metrics.py

"""
	Ska subscribea till drönargrejs och göra loggar av relevant data
"""

class Logger(Node):

	def __init__(self):
		super().__init__('logger')
		self.start_time = time.time()

		self.create_subscription(object, '/cf1/pose', self.callback, 10)

	def callback(self, msg):
		t = time.time()-self.start_time

		# För test, bara för att se om det funkar
		log["timestamps"].append(t)
		log["positions"].append((msg.x, msg.y, msg.z))
