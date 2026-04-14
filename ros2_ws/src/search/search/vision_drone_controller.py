
#A first try of controlling drones and being able to switch between a search state and a follow state.
#OBS hard-coded in many ways


import rclpy
from rclpy.node import Node
from crazyflie_py import Crazyswarm

from search_msgs.msg import IntruderInfo

class DroneControllerNode(Node):

    def __init__(self, swarm, timeHelper):
        super().__init__('almas_drone_controller') #name of node, to be changed
        self.state = 0 # State 0 means search, state 1 means follow
        self.swarm = swarm
        #self.drones = swarm.allcfs.crazyflies
        self.drone1 = swarm.allcfs.crazyflies[0] #only 1 drone for now
        self.timeHelper = timeHelper
        self.first_move = True
        self.first_follow = True
        self.subscription = self.create_subscription(
            IntruderInfo,
            'rc_car_pos_test',
            self.callback,
            10
        )
        timer_period = 0.5 #seconds
        self.timer = self.create_timer(timer_period, self.control_function)

    def callback(self,msg):
        if not msg.visible:
            self.state = 0
        else:
            self.rc_pos = (0.5, 0.0) #obs get from the message instead
            self.state = 1

    def control_function(self):
        if self.state == 0:
            self.search()
        elif self.state == 1:
            self.follow()

    def search(self): #obs function not done, only gives one goTo position, also maybe want to move takeoff-steps to control_function & have a variable self.takeoff_done
        if self.first_move:
            self.drone1.takeoff(targetHeight=0.5, duration=5.0)
            eta = self.timeHelper.time() + 130.0
            while self.timeHelper.time() < eta:
                i = 0
            self.drone1.goTo(goal=[1.0,0.0,0.5], yaw=0, duration=5.0)
            self.first_move = False
        #else
    
    def follow(self): #obs function not done, only works if intruder isnt moving and only gives one goTo
        x,y = self.rc_pos
        if self.first_follow:
            self.drone1.goTo(goal=[x,y,0.5], yaw=0, duration=0.3) #how to calculate reasonable duration?
            self.first_follow = False


def main(args=None):
    swarm = Crazyswarm()
    timeHelper = swarm.timeHelper

    drone_controller_node = DroneControllerNode(swarm=swarm, timeHelper=timeHelper)

    rclpy.spin(drone_controller_node)
    drone_controller_node.destroy_node()
    #rclpy.shutdown() #handled when shutting down the server (I think)

if __name__ == '__main__':
    main()