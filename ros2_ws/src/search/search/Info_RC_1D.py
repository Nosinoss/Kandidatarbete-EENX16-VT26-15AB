# # Subscriber taken directly from https://docs.ros.org/en/jazzy/Tutorials/Beginner-Client-Libraries/Writing-A-Simple-Py-Publisher-And-Subscriber.html
# # =====================
# # -------IMPORTS-------
# # import rclpy
# # from rclpy.node import Node
# # import numpy as np
# # from motion_capture_tracking_interfaces.msg import NamedPoseArray
# # =====================

# # class MinimalSubscriber(Node):
# #     def __init__(self):
# #         super().__init__('almas_subscriber')
# #         self.subscription = self.create_subscription(
# #             NamedPoseArray, # double check the msg type of /poses
# #             '/poses',
# #             self.listener_callback, #the function to call when a message arrives
# #             1) #queue size 1 aka drop old messages to avoid falling behind (might work, might not)
# #         self.subscription  # prevent unused variable warning
# #     def listener_callback(self, msg):
# #         r = 0.1
# #         rc_pos = None
# #         drone_poses = {} #dictionary, names as key, positions as value

# #         for p in msg.poses:
# #             if p.name == "rc":
# #                 rc_pos = p.pose.position
# #             elif p.name.startswith("cf"):
# #                 drone_poses[p.name] = p.pose.position

# #         for d_name, d_pos in drone_poses.items():
# #             x_dist = d_pos.x - rc_pos.x
# #             y_dist = d_pos.y - rc_pos.y
# #             xy_dist = np.sqrt(x_dist**2 + y_dist**2)
# #             if xy_dist < r:
# #                 self.get_logger().info(f"Rc car seen at {rc_pos} by {d_name} at {d_pos}")

# #             self.get_logger().info(f"See {pose.name}: x={pose.position.x}, y={pose.position.y}, z={pose.position.z}")

# # def main(args=None):
# #     rclpy.init(args=args)

# #     minimal_subscriber = MinimalSubscriber()

# #     rclpy.spin(minimal_subscriber)

# #     Destroy the node explicitly
# #     (optional - otherwise it will be done automatically
# #     when the garbage collector destroys the node object)
# #     minimal_subscriber.destroy_node()
# #     rclpy.shutdown()


# # if __name__ == '__main__':
# #     main()

import rclpy
from rclpy.node import Node
import numpy as np
import threading  # NY  behövs för att köra ROS och drönaren samtidigt
from rclpy.qos import qos_profile_sensor_data 
from motion_capture_tracking_interfaces.msg import NamedPoseArray
from crazyflie_py import Crazyswarm  # NY - för att styra drönaren

class MinimalSubscriber(Node):

    def __init__(self):
        super().__init__('almas_subscriber')
        self.rc_pos = None  # NY  sparar bilens position så main() kan läsa den
        self.subscription = self.create_subscription(
            NamedPoseArray,
            '/poses',
            self.listener_callback,
            qos_profile_sensor_data)  # NY - bättre QoS för snabb data som positioner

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
                    self.get_logger().info(f"Rc car seen at {rc_pos} by {d_name} at {d_pos}")


def main(args=None):
    # NY - starta drönaren
    swarm = Crazyswarm()
    timeHelper = swarm.timeHelper
    cf = swarm.allcfs.crazyflies[0]
    
    #rclpy.init(args=args)
    minimal_subscriber = MinimalSubscriber()

    # NY - kör ROS i bakgrunden så drönarkoden kan köras samtidigt
    thread = threading.Thread(target=rclpy.spin, args=(minimal_subscriber,), daemon=True)
    thread.start()

    

    # NY - lyft
    cf.takeoff(targetHeight=1.0, duration=3.0)
    timeHelper.sleep(20.0)

    # NY - hovra och skriv ut bilens position i 20 sekunder
    print("Hovrar, letar efter bilen...")
    for _ in range(40):
        if minimal_subscriber.rc_pos is not None:
            print(f"Bil: x={minimal_subscriber.rc_pos.x:.2f}  y={minimal_subscriber.rc_pos.y:.2f}")
        else:
            print("Ingen bil synlig ännu...")
        timeHelper.sleep(0.5)

    # NY - landa
    cf.land(targetHeight=0.04, duration=3.0)
    timeHelper.sleep(4.0)

    #rclpy.shutdown()


if __name__ == '__main__':
    main()