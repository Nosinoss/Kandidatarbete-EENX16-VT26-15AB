import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import json
import math
import numpy as np
  
class PubSub1(Node):

    def __init__(self):
        super().__init__('pubsub')
        self.mocap_data = None
        self.duck_data = None
        self.publisher_ = self.create_publisher(String, 'planning', 10)
        timer_period = 0.2  # seconds
        self.timer = self.create_timer(timer_period, self.timer_callback)

        self.next_pos = {}
        #self.next_pos['duck3'] = (1,1)
        #self.next_pos['duck4'] = (2,2)
        
        self.subscription = self.create_subscription(
            String,
            'mocap', 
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
        #time.sleep(0.5)
        #self.get_logger().info('Publishing: "%s"' % msg.data)
        #self.i += 1
    
    def listener_callback(self, msg):
        self.mocap_data = json.loads(msg.data)

    def next_pos_listener(self, msg):
        self.next_pos = json.loads(msg.data)
        
    def algoritm(self):
        duck_list = []
        if self.mocap_data is not None:
            body_index = self.mocap_data['names']
            bodies = self.mocap_data['bodies']
            
            ################test#################

            #self.next_pos['rc'] = (1,1)

            for name, index in body_index.items():
                if bodies[index] is not None and name[0:2] == 'du':
                    position, rotation = bodies[index]
                    rotation = rotation[0]
                    z_sign = 1 if rotation[3] < 0 else -1
                    phi = math.asin(rotation[6])
                    rot = np.round(math.acos(np.clip(rotation[0]/(math.cos(phi)),-1.0, 1.0))*z_sign,4)
                    if name in self.next_pos:
                        duck_list.append("{},{},{},{},{},{},{},{}nd".format(name, np.round(position[0]/1000,4), np.round(position[1]/1000,4), rot, self.next_pos[name][0], self.next_pos[name][1], self.next_pos[name][2], self.next_pos[name][3]))
                    
                    """if name =='duck3':                
                        duck_list.append("{},{},{},{},{},{},{},{}nd".format(name, np.round(position[0]/1000,4), np.round(position[1]/1000,4), rot, self.next_pos[name][0], self.next_pos[name][1], self.next_pos[name][0], self.next_pos[name][1]))
                    elif name =='duck4':
                        duck_list.append("{},{},{},{},{},{},{},{}nd".format(name, np.round(position[0]/1000,4), np.round(position[1]/1000,4), rot, self.next_pos[name][0], self.next_pos[name][1], self.next_pos[name][0], self.next_pos[name][1]))"""
       
        return ','.join(duck_list)


    def get_new_pos(self, duck_id,new_pos=(2,2)):
        self.next_pos={duck_id:new_pos}

        
def main(args=None):
    rclpy.init(args=args)
    node = PubSub1()
    rclpy.spin(node)
    rclpy.shutdown()