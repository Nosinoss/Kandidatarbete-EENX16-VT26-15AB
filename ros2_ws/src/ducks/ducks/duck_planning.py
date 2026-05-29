import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import json
import math
import numpy as np
  
class data_merge(Node):

    def __init__(self):
        super().__init__('pubsub')
        self.mocap_data = None
        self.duck_data = None
        self.publisher_ = self.create_publisher(String, 'navigation', 10)
        timer_period = 0.2  # seconds
        self.timer = self.create_timer(timer_period, self.timer_callback)

        self.next_pos = {}
        
        self.subscription = self.create_subscription(
            String,
            'duck_poses', 
            self.listener_callback,
            10)
        self.subscription  # prevent unused variable warning

        self.next_pos_listener_sub = self.create_subscription(
            String,
            'nextpos', 
            self.next_pos_listener,
            10
        )
        
    def timer_callback(self):
        coord = self.algoritm()
        
        msg = String()
        msg.data = str(coord)
        self.publisher_.publish(msg)
    
    def listener_callback(self, msg):
        self.mocap_data = json.loads(msg.data)

    def next_pos_listener(self, msg):
        self.next_pos = json.loads(msg.data)
        
    def algoritm(self):
        duck_list = []
        if self.mocap_data is not None:
            body_index = self.mocap_data['names']
            bodies = self.mocap_data['bodies']


            for name, index in body_index.items():
                if bodies[index] is not None and name[0:2] == 'du': #extracts all objects from motion capture named duckx
                    position, rotation = bodies[index]
                    rotation = rotation[0]
                    z_sign = 1 if rotation[3] < 0 else -1
                    phi = math.asin(rotation[6])
                    rot = np.round(math.acos(np.clip(rotation[0]/(math.cos(phi)),-1.0, 1.0))*z_sign,4)
                    if name in self.next_pos:
                        duck_list.append("{},{},{},{},{},{},{},{}nd".format(name, np.round(position[0]/1000,4), np.round(position[1]/1000,4), rot, self.next_pos[name][0], self.next_pos[name][1], self.next_pos[name][2], self.next_pos[name][3]))
                    
        return ','.join(duck_list)

        
def main(args=None):
    rclpy.init(args=args)
    node = data_merge()
    rclpy.spin(node)
    rclpy.shutdown()