import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
import numpy as np

from motion_capture_tracking_interfaces.msg import NamedPoseArray  # Needed for position data IRL
from tf2_msgs.msg import TFMessage  # Needed for position data SIM

from search_msgs.msg import IntruderInfo
from geometry_msgs.msg import Pose


class VisionNodeIRL(Node):
    def __init__(self):
        super().__init__("vision_node_irl")

        self.subscription = self.create_subscription(
            NamedPoseArray,  # the msg type of /poses
            "/poses",
            self.listener_callback,  # the function to call when a message arrives
            qos_profile_sensor_data,
        )  # to match reability qos policy
        self.subscription  # prevent unused variable warning

        self.publisher_ = self.create_publisher(
            IntruderInfo,  # the msg type to publish
            "rc_car_pos",  # name of topic to publish to
            10,
        )
        self.rc_car_pos = (0.0, 0.0, 0.0)
        self.is_visible = False
        self.finder = None

    def listener_callback(self, msg):
        r = 0.25  # radius for the vision of the drones, TBD
        rc_pos = None
        drone_poses = {}  # dictionary, names as key, positions as value
        for p in msg.poses:
            if p.name == "rc":
                rc_pos = p.pose
            elif p.name.startswith("cf"):
                drone_poses[p.name] = p.pose.position

        if rc_pos == None:
            self.send_message(False, Pose())
            self.is_visible = False
            return
        foundBy = []

        for d_name, d_pos in drone_poses.items():
            x_dist = d_pos.x - rc_pos.position.x
            y_dist = d_pos.y - rc_pos.position.y
            xy_dist = np.sqrt(x_dist**2 + y_dist**2)
            if xy_dist < r:
                # self.get_logger().info(f"Rc car seen at {rc_pos} by {d_name} at {d_pos}") #use to print in terminal
                foundBy.append(d_name)

        if len(foundBy) != 0:
            x, y, z = rc_pos.position.x, rc_pos.position.y, rc_pos.position.z
            self.rc_car_pos = (x, y, z)
            self.is_visible = True
            self.finder = foundBy[0]
            self.send_message(True, rc_pos)
            
        else:
            self.is_visible = False
            self.send_message(False, Pose())


    def send_message(self, visible, intruder_pose):
        msg = IntruderInfo()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.visible = visible
        msg.intruder_pose = intruder_pose
        self.publisher_.publish(msg)


class VisionNodeSIM(Node):
    def __init__(self):
        super().__init__("vision_node_sim")

        self.subscription = self.create_subscription(
            TFMessage,  # the msg type of /tf
            "/tf",
            self.listener_callback,  # the function to call when a message arrives
            qos_profile_sensor_data,
        )  # to match reability qos policy
        self.subscription  # prevent unused variable warning

        self.publisher_ = self.create_publisher(IntruderInfo, "rc_car_pos_test", 10)
        self.rc_car_pos = (0.0, 0.0, 0.0)
        self.is_visible = False
        self.finder = None

    def listener_callback(self, msg):
        r = 0.25
        rc_pos = None
        drone_poses = {}  # dictionary, names as key, positions as value

        for p in msg.transforms:
            if p.child_frame_id == "rc":
                rc_pos = p.transform
            elif p.child_frame_id.startswith("cf"):
                drone_poses[p.child_frame_id] = p.transform.translation

        if rc_pos == None:
            self.is_visible = False
            self.send_message(False, Pose())
            return
        foundBy = []

        for d_name, d_pos in drone_poses.items():
            x_dist = d_pos.x - rc_pos.translation.x
            y_dist = d_pos.y - rc_pos.translation.y
            xy_dist = np.sqrt(x_dist**2 + y_dist**2)
            if xy_dist < r:
                # self.get_logger().info(f"Rc car seen at {rc_pos} by {d_name} at {d_pos}")
                foundBy.append(d_name)

        if len(foundBy) != 0:  # not empty list means at least one drone sees it
            x, y, z = rc_pos.translation.x, rc_pos.translation.y, rc_pos.translation.z
            self.rc_car_pos = (x, y, z)
            self.is_visible = True
            self.finder = foundBy[0]
            rc_pose = Pose()  # Only giving x,y coords in sim right now
            rc_pose.position.x = rc_pos.translation.x
            rc_pose.position.y = rc_pos.translation.y
            self.send_message(True, rc_pose)
        else:  # empty list means the rc car is currently not seen by any drone
            self.is_visible = False
            self.send_message(False, Pose())


    def send_message(self, visible, intruder_pose):
        msg = IntruderInfo()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.visible = visible
        msg.intruder_pose = intruder_pose
        self.publisher_.publish(msg)


def getNode():
    # rclpy.init(args=args)

    test_node = rclpy.create_node("test")
    nodes_list = test_node.get_node_names()
    for node in nodes_list:
        if node == "motion_capture_tracking":
            vision_node = VisionNodeIRL()
            test_node.destroy_node()
            return vision_node
    vision_node = VisionNodeSIM()
    test_node.destroy_node()
    return vision_node


def main(args=None):
    rclpy.init(args=args)
    node = getNode()
    rclpy.spin(node)
    node.destroy_node()
