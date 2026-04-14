
# In crazyflies.yaml set cf inital pos to e.g [0.0, 0.0, 0.0] and rc initial pos to [0.5, 0.0, 0.0]
# Made to test that vision_test_in_sim.py works in the simulator
# The rc is a drone in the sim

from crazyflie_py import Crazyswarm


TAKEOFF_DURATION = 5.0
HOVER_DURATION = 30.0


def main():
    swarm = Crazyswarm()
    timeHelper = swarm.timeHelper
    
    cf = swarm.allcfs.crazyflies[0]
    #rc = swarm.allcfs.crazyflies[1]

    cf.takeoff(targetHeight=0.5, duration=TAKEOFF_DURATION)

    print('press button to goTo next')
    swarm.input.waitUntilButtonPressed()

    cf.goTo([1.0, 0.0, 0.5], yaw=0.0, duration=10.0)

    print('press button to land')
    swarm.input.waitUntilButtonPressed()

    cf.land(targetHeight=0.02, duration=TAKEOFF_DURATION)
    timeHelper.sleep(TAKEOFF_DURATION)



if __name__ == "__main__":
    main()
