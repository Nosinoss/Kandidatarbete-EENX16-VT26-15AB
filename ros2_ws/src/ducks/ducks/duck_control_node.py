# Subscriber node to mocap (from ROS documentation)

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import socket

PORT = 8765

class MinimalSubscriber(Node):

    def __init__(self):
        super().__init__('udp_broadcast')
        
        
        
        self.subscription = self.create_subscription(
            String,
            'planning', #DETTA TOPIC ÄR UNIKT FÖR PUBLISHERN I mocap
            self.listener_callback,
            10)
        self.subscription  # prevent unused variable warning
        
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

    def listener_callback(self, msg):
        self.sock.sendto(msg.data.encode(), ('<broadcast>', PORT))
        
    def destroy_node(self):
        self.sock.close()
        super().destroy_node()

def main(args=None):
    rclpy.init(args=args)
    minimal_subscriber = MinimalSubscriber()
    try:
        rclpy.spin(minimal_subscriber)
    except KeyboardInterrupt:
        pass
    finally:
        minimal_subscriber.destroy_node()
        rclpy.shutdown()

    # Destroy the node explicitly
    # (optional - otherwise it will be done automatically
    # when the garbage collector destroys the node object)
    


if __name__ == '__main__':
    main()
