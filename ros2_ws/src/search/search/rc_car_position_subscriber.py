import rclpy
from rclpy.node import Node
import numpy as np
from rclpy.qos import qos_profile_sensor_data
from motion_capture_tracking_interfaces.msg import NamedPoseArray
from geometry_msgs.msg import PointStamped


class MinimalSubscriber(Node):
    def __init__(self):
        super().__init__("almas_subscriber")
        self.rc_pos = None  # NY  sparar bilens position så main() kan läsa den
        self.subscription = self.create_subscription(
            NamedPoseArray, "/poses", self.listener_callback, qos_profile_sensor_data
        )  # NY - bättre QoS för snabb data som positioner
        self.publisher = self.create_publisher(
            PointStamped, "/rc_pos", qos_profile_sensor_data
        )
        self.create_timer(2.5, self.timer_callback)

    def listener_callback(self, msg):
        for p in msg.poses:
            if p.name == "rc":
                self.rc_pos = p.pose.position  # NY - spara positionen

        # Din gamla kod - skriver ut om bilen är nära drönaren
        r = 0.1
        rc_pos = self.rc_pos
        drone_poses = {}

        for p in msg.poses:
            if p.name.startswith("cf"):
                drone_poses[p.name] = p.pose.position

        if rc_pos is not None:
            for d_name, d_pos in drone_poses.items():
                x_dist = d_pos.x - rc_pos.x
                y_dist = d_pos.y - rc_pos.y
                xy_dist = np.sqrt(x_dist**2 + y_dist**2)
                if xy_dist < r:
                    self.get_logger().info(
                        f"Rc car seen at {rc_pos} by {d_name} at {d_pos}"
                    )

            msg_out = PointStamped()
            msg_out.header.stamp = self.get_clock().now().to_msg()
            msg_out.header.frame_id = "world"
            msg_out.point = self.rc_pos

            self.publisher.publish(msg_out)
        else:
            msg_out = PointStamped()
            msg_out.header.stamp = self.get_clock().now().to_msg()
            msg_out.header.frame_id = "world"

            # Haha funny numbers hatar ros2 nodes
            msg_out.point.x = 69.69
            msg_out.point.y = 1337.13137
            msg_out.point.z = 67.67

            self.publisher.publish(msg_out)

    def timer_callback(self):
        msg_out = PointStamped()
        msg_out.header.stamp = self.get_clock().now().to_msg()
        msg_out.header.frame_id = "world"

        if self.rc_pos is not None:
            msg_out.point = self.rc_pos
        else:
            # Dummy test data haha funny ;)
            msg_out.point.x = 69.69
            msg_out.point.y = 1337.13137
            msg_out.point.z = 67.67

        self.publisher.publish(msg_out)


def main(args=None):
    rclpy.init(args=args)
    node = MinimalSubscriber()

    rclpy.spin(node)

    rclpy.destroy_node()
    rclpy.shutdown()
