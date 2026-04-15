import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import json
import math
import numpy as np
import time




class PubSub_test(Node):

    def __init__(self):
        super().__init__('pubsub_test')
        self.mocap_data = None
        self.publisher_ = self.create_publisher(String, 'mocap_intruder', 10)
        timer_period = 0.2  # seconds
        self.timer = self.create_timer(timer_period, self.timer_callback)
        self.i = 0
    
        self.subscription = self.create_subscription(
            String,
            'mocap', 
            self.listener_callback,
            10)
        self.subscription  # prevent unused variable warning


    def timer_callback(self):
        coord = self.algoritm()
        
        msg = String()
        msg.data = str(coord)
        self.publisher_.publish(msg)

        self.i += 1

    def listener_callback(self, msg):
        self.mocap_data = json.loads(msg.data)



    def algoritm(self):
        duck_dict = {'x': None, 'y': None}
        if self.i > 150:
            if self.mocap_data is not None:
                body_index = self.mocap_data['names']
                bodies = self.mocap_data['bodies']

                for name, index in body_index.items():
                    if bodies[index] is not None and name == 'rc':
                        position, rotation = bodies[index]
                        rotation = rotation[0]
                        z_sign = 1 if rotation[3] < 0 else -1
                        phi = math.asin(rotation[6])
                        rot = np.round(math.acos(np.clip(rotation[0]/(math.cos(phi)),-1.0, 1.0))*z_sign,4)
                        duck_dict['x'] = position[0]
                        duck_dict['y'] = position[1]

                        """if name =='duck3':                
                    duck_dict.append("{},{},{},{},{},{},{},{}nd".format(name, np.round(position[0]/1000,4), np.round(position[1]/1000,4), rot, self.next_pos[name][0], self.next_pos[name][1], self.next_pos[name][0], self.next_pos[name][1]))
                        elif name =='duck4':
                    duck_dict.append("{},{},{},{},{},{},{},{}nd".format(name, np.round(position[0]/1000,4), np.round(position[1]/1000,4), rot, self.next_pos[name][0], self.next_pos[name][1], self.next_pos[name][0], self.next_pos[name][1]))"""
        
        return json.dumps(duck_dict)
    

def main(args=None):
    rclpy.init(args=args)
    node = PubSub_test()
    rclpy.spin(node)
    rclpy.shutdown()







    {'duck3': {'next': (x1,y1), 'nextnext': (x2,y2)}, 'duck4': {'next': (x1,y1), 'nextnext': (x2,y2)}}

    {'duck3': (x1, y1, x2, y2)}