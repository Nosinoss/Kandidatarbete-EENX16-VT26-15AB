#subscriber node that broadcasts pose and next two nodes to all AMRs

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import socket

PORT = 8765

class udp_broadcast(Node):

    def __init__(self):
        super().__init__('udp_broadcast')
        
        
        
        self.subscription = self.create_subscription(
            String,
            'navigation',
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
    node = udp_broadcast()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()



if __name__ == '__main__':
    main()
