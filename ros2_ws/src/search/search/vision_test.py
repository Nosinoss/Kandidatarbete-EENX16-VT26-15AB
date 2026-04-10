
#A lot code taken directly from https://docs.ros.org/en/jazzy/Tutorials/Beginner-Client-Libraries/Writing-A-Simple-Py-Publisher-And-Subscriber.html
#A node that subscribes to position data from mocap, checks if the rc is currently seen
#by any drone and publishes information to a topic

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
import numpy as np

from motion_capture_tracking_interfaces.msg import NamedPoseArray
from search_msgs.msg import IntruderInfo
from geometry_msgs.msg import Pose
from geometry_msgs.msg import Point

class VisionNode(Node):

    def __init__(self):
        super().__init__('almas_subscriber') #name of node, to be changed
        self.visible = False
        self.subscription = self.create_subscription(
            NamedPoseArray, #the msg type of /poses
            '/poses',
            self.listener_callback, #the function to call when a message arrives
            qos_profile_sensor_data) #to match reability qos policy
        self.subscription  # prevent unused variable warning

        self.publisher_ = self.create_publisher(
            IntruderInfo, #the msg type to publish, TBD
            'rc_car_pos_test', #name of topic to publish to, TBD
            10
        )
        timer_period = 0.5 #seconds, publishes messages every 0.5 second (I think)
        self.timer = self.create_timer(timer_period, self.timer_callback)

    def timer_callback(self):
        msg = IntruderInfo()
        msg.visible = self.visible
        msg.intruder_pose = self.intruder_pose
        msg.finder_name = self.finder_name
        msg.finder_pose = self.finder_pose
        self.publisher_.publish(msg)
        #self.get_logger().info(f"I published {self.visible}") #use to print in terminal


    def listener_callback(self, msg):
        r = 0.1 #radius for the vision of the drones, TBD
        rc_pos = None
        drone_poses = {} #dictionary, names as key, positions as value

        for p in msg.poses:
            if p.name == "rc":
                rc_pos = p.pose
            elif p.name.startswith("cf"):
                drone_poses[p.name] = p.pose.position

        if rc_pos == None:
            #self.visible = False #maybe have this? in case we have seen the rc and set to true and then mocap loses the position of the rc ?
            return
        foundBy = []

        for d_name, d_pos in drone_poses.items():
            x_dist = d_pos.x - rc_pos.position.x
            y_dist = d_pos.y - rc_pos.position.y
            xy_dist = np.sqrt(x_dist**2 + y_dist**2)
            if xy_dist < r:
                #self.get_logger().info(f"Rc car seen at {rc_pos} by {d_name} at {d_pos}") #use to print in terminal
                foundBy.append(d_name)
        
        if len(foundBy) != 0:
            self.visible = True
            self.intruder_pose = rc_pos #need to test in eventhallen if the types of these match
            self.finder_name = foundBy[0]
            self.finder_pose = drone_poses[self.finder_name] #need to test in eventhallen if the types of these match
        else:
            self.visible = False
            self.intruder_pose = Pose()
            self.finder_name = ""
            self.finder_pose = Point()


def main(args=None):
    rclpy.init(args=args)

    vision_node = VisionNode()

    rclpy.spin(vision_node)

    # Destroy the node explicitly
    # (optional - otherwise it will be done automatically
    # when the garbage collector destroys the node object)
    vision_node.destroy_node()
    # rclpy.shutdown() #handled when shutting down the server (I think)


if __name__ == '__main__':
    main()