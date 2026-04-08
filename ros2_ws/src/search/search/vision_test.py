
#Subscriber taken directly from https://docs.ros.org/en/jazzy/Tutorials/Beginner-Client-Libraries/Writing-A-Simple-Py-Publisher-And-Subscriber.html

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
import numpy as np

from motion_capture_tracking_interfaces.msg import NamedPoseArray

class MinimalSubscriber(Node):

    def __init__(self):
        super().__init__('almas_subscriber')
        self.subscription = self.create_subscription(
            NamedPoseArray, # double check the msg type of /poses
            '/poses',
            self.listener_callback, #the function to call when a message arrives
            qos_profile_sensor_data) #to match reability qos policy
        self.subscription  # prevent unused variable warning

    def listener_callback(self, msg):
        r = 0.1
        rc_pos = None
        drone_poses = {} #dictionary, names as key, positions as value

        for p in msg.poses:
            if p.name == "rc":
                rc_pos = p.pose.position
            elif p.name.startswith("cf"):
                drone_poses[p.name] = p.pose.position

        for d_name, d_pos in drone_poses.items():
            x_dist = d_pos.x - rc_pos.x
            y_dist = d_pos.y - rc_pos.y
            xy_dist = np.sqrt(x_dist**2 + y_dist**2)
            if xy_dist < r:
                self.get_logger().info(f"Rc car seen at {rc_pos} by {d_name} at {d_pos}")

            #self.get_logger().info(f"See {pose.name}: x={pose.position.x}, y={pose.position.y}, z={pose.position.z}")


def main(args=None):
    rclpy.init(args=args)

    minimal_subscriber = MinimalSubscriber()

    rclpy.spin(minimal_subscriber)

    # Destroy the node explicitly
    # (optional - otherwise it will be done automatically
    # when the garbage collector destroys the node object)
    minimal_subscriber.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()