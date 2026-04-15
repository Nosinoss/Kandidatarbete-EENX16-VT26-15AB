# mocap publisher node som skall skicka topic till duck_control (det finns en subscriber där)
# ROS documentation

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import asyncio
import xml.etree.ElementTree as ET
import qtm
import math
import numpy as np
import json


def create_body_index(xml_string):
    """Extract a name to index dictionary from 6dof settings xml"""
    xml = ET.fromstring(xml_string)
    body_to_index = {}
    for index, body in enumerate(xml.findall("*/Body/Name")):
        body_to_index[body.text.strip()] = index
    return body_to_index


class MinimalPublisher(Node):
    def __init__(self):
        super().__init__("minimal_publisher")
        self.publisher_ = self.create_publisher(String, "mocap", 10)
        timer_period = 0.5  # seconds
        # self.timer = self.create_timer(timer_period, self.timer_callback)
        self.i = 0

    def timer_callback(self, coord):
        msg = String()
        msg.data = coord
        self.publisher_.publish(msg)
        # time.sleep(0.5)
        # self.get_logger().info('Publishing: "%s"' % msg.data)
        # self.i += 1


def on_packet(packet, wanted_body, body_index, minimal_publisher):
    info, bodies = packet.get_6d()
    if wanted_body is not None and wanted_body in body_index:
        wanted_index = body_index[wanted_body]
        position, rotation = bodies[wanted_index]
        rotation = rotation[0]
        z_sign = 1 if rotation[3] < 0 else -1
        phi = math.asin(rotation[6])
        rot = math.acos(np.clip(rotation[0] / (math.cos(phi)), -1.0, 1.0)) * z_sign
        # print("{} - Pos: {} - Rot: {}".format(wanted_body, position, rot))
        # print(f"x: {x*180/math.pi}, y: {y*180/math.pi}, z: {z*180/math.pi}")
        minimal_publisher.timer_callback(
            "{},{},{},{},0,0,0,0nd".format(
                wanted_body, position[0] / 1000, position[1] / 1000, rot
            )
        )
    else:
        msg = json.dumps(
            {
                "bodies": [
                    None
                    if any(map(math.isnan, [p.x, p.y, p.z]))
                    else ([p.x, p.y, p.z], list(m))
                    for p, m in bodies
                ],
                "names": body_index,
            }
        )
        minimal_publisher.timer_callback(msg)

        """for body_name, index in body_index.items():
            position, rotation = bodies[index]
            rotation = rotation[0]
            z_sign = 1 if rotation[3] < 0 else -1
            phi = math.asin(rotation[6])
            rot = math.acos(np.clip(rotation[0]/(math.cos(phi)),-1.0, 1.0))*z_sign
            #print("{} - Pos: {} - Rot: {}".format(wanted_body, position, rot))
            #print(f"x: {x*180/math.pi}, y: {y*180/math.pi}, z: {z*180/math.pi}")
            minimal_publisher.timer_callback("{},{},{},{},0,0,0,0nd".format(wanted_body, position[0]/1000, position[1]/1000, rot))
        
            #print(f"  {body_name} - X: {position[0]} - Rot: {rotation}")
"""


async def main(args=None):
    rclpy.init(args=args)

    minimal_publisher = MinimalPublisher()

    # Connect to qtm
    connection = await qtm.connect("192.168.10.233")

    if connection is None:
        print("Failed to connect")
        return

    async with qtm.TakeControl(connection, "password"):
        await connection.new()

    # Get 6dof settings from qtm
    xml_string = await connection.get_parameters(parameters=["6d"])
    body_index = create_body_index(xml_string)

    # rclpy.spin(minimal_publisher)

    wanted_body = None

    await connection.stream_frames(
        components=["6d"],
        on_packet=lambda p: on_packet(p, wanted_body, body_index, minimal_publisher),
    )

    try:
        while True:
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping stream...")

    await connection.stream_frames_stop()
    print("Stream stopped.")

    # Destroy the node explicitly
    # (optional - otherwise it will be done automatically
    # when the garbage collector destroys the node object)
    minimal_publisher.destroy_node()
    rclpy.shutdown()


def main_ros(args=None):
    asyncio.run(main(args))


if __name__ == "__main__":
    asyncio.run(main())
