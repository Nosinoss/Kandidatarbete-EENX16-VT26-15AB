import launch
import launch_ros.actions


def generate_launch_description():
    return launch.LaunchDescription(
        [
            launch_ros.actions.Node(
                package="ducks", executable="duck_control_listener"
            ),  # Subscriber till mocap_publisher
            launch_ros.actions.Node(
                package="ducks", executable="mocap_talker"
            ),  # Publisher, tar emot data från MoCap
            launch_ros.actions.Node(
                package="ducks", executable="planning_duckiebots"
            ),  # Publisher och subscriber
            launch_ros.actions.Node(
                package="ducks", executable="nextpos_duckiebots"
            ),  # Publisher till nextpos
            launch_ros.actions.Node(
                package="ducks", executable="intruder_test"
            ),  # Publisher till nextpos
        ]
    )
