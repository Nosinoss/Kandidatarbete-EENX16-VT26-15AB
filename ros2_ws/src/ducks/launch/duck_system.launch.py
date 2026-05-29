import launch
import launch_ros.actions


def generate_launch_description():
    return launch.LaunchDescription(
        [
            launch_ros.actions.Node(
                package="ducks", executable="duck_control_listener"
            ),  # udp_broadcaster, subscribes to /navigation, that includes the poses and next two nodes for all AMRs
            launch_ros.actions.Node(
                package="ducks", executable="mocap_talker"
            ),  # connects to qtm and extracts pose information, publishes on topic /duck_poses (includes every object from mocap, not just ducks)
            launch_ros.actions.Node(
                package="ducks", executable="planning_duckiebots"
            ),  # merges poses (from /duck_poses) and next two nodes (from /nextpos) and publishes on /navigation
            launch_ros.actions.Node(
                package="ducks", executable="nextpos_duckiebots"
            ),  # calculates paths for all AMRs based on data from /duck_poses and the intruder pos, publishes the next two nodes on /nextpos
            launch_ros.actions.Node(
                package="ducks", executable="intruder_test"
            ),  # extracts the intruder pos in the case of running tests without the drones (from /duck_poses), publishes on /mocap_intruder
        ]
    )
