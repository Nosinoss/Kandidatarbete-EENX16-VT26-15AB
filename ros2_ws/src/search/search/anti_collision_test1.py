from crazyflie_py import Crazyswarm
import numpy as np

Z = 0.8
TAKEOFF_DURATION = 2.0
LAND_DURATION = 2.0

DT = 0.25          # hur ofta vi uppdaterar
STEP_GAIN = 0.35   # hur långt ett steg blir mot målet
SAFE_DIST = 0.35   # säkerhetsavstånd mellan drönare
SIDE_GAIN = 0.25   # hur stark sidestep ska vara
GOAL_TOL = 0.08    # när vi räknar målet som nått


def get_pos(cf):
    pos_attr = cf.position
    if isinstance(pos_attr, (list, tuple, np.ndarray)):
        return np.array(pos_attr, dtype=float)
    return np.array(pos_attr(), dtype=float)


def normalize(v):
    n = np.linalg.norm(v)
    if n < 1e-9:
        return np.zeros(3)
    return v / n


def limit_xy_step(v, max_step):
    xy = v[:2]
    n = np.linalg.norm(xy)
    if n > max_step:
        xy = xy / n * max_step
    return np.array([xy[0], xy[1], 0.0])


def main():
    swarm = Crazyswarm()
    timeHelper = swarm.timeHelper
    cfs = swarm.allcfs.crazyflies

    if len(cfs) < 2:
        print("Behöver minst 2 aktiva drönare.")
        return

    cf1 = cfs[0]
    cf2 = cfs[1]

    # Startmål: byt plats med varandra
    goal1 = np.array([0.8, 0.5, Z])
    goal2 = np.array([0.2, 0.5, Z])

    swarm.allcfs.takeoff(targetHeight=Z, duration=TAKEOFF_DURATION)
    timeHelper.sleep(TAKEOFF_DURATION + 1.0)

    # Gå först till stabil hover nära initial position
    p1 = get_pos(cf1)
    p2 = get_pos(cf2)

    cf1.goTo([p1[0], p1[1], Z], yaw=0.0, duration=2.0)
    cf2.goTo([p2[0], p2[1], Z], yaw=0.0, duration=2.0)
    timeHelper.sleep(2.5)

    for _ in range(200):
        p1 = get_pos(cf1)
        p2 = get_pos(cf2)

        # klart?
        if np.linalg.norm(goal1[:2] - p1[:2]) < GOAL_TOL and np.linalg.norm(goal2[:2] - p2[:2]) < GOAL_TOL:
            break

        # målvektorer
        v1_goal = np.array([goal1[0] - p1[0], goal1[1] - p1[1], 0.0])
        v2_goal = np.array([goal2[0] - p2[0], goal2[1] - p2[1], 0.0])

        # grundsteg mot målet
        step1 = limit_xy_step(STEP_GAIN * v1_goal, STEP_GAIN * DT)
        step2 = limit_xy_step(STEP_GAIN * v2_goal, STEP_GAIN * DT)

        # central antikollision
        diff = p1 - p2
        dist = np.linalg.norm(diff[:2])

        if dist < SAFE_DIST:
            away = normalize(np.array([diff[0], diff[1], 0.0]))

            # tangentiell komponent -> rondellbeteende
            tangent = np.array([-away[1], away[0], 0.0])

            side = SIDE_GAIN * (SAFE_DIST - dist) * tangent

            step1 = step1 + side
            step2 = step2 - side

            # begränsa igen efter sidestep
            step1 = limit_xy_step(step1, STEP_GAIN * DT)
            step2 = limit_xy_step(step2, STEP_GAIN * DT)

        next1 = np.array([p1[0] + step1[0], p1[1] + step1[1], Z])
        next2 = np.array([p2[0] + step2[0], p2[1] + step2[1], Z])

        cf1.goTo(next1, yaw=0.0, duration=DT)
        cf2.goTo(next2, yaw=0.0, duration=DT)

        timeHelper.sleep(DT)

    # landa separat så de inte landar på varandra
    cf1.land(targetHeight=0.04, duration=LAND_DURATION)
    timeHelper.sleep(0.8)
    cf2.goTo([0.5, 1.0, Z], yaw=0.0, duration=1.5)
    timeHelper.sleep(1.7)
    cf2.land(targetHeight=0.04, duration=LAND_DURATION)
    timeHelper.sleep(LAND_DURATION + 0.5)


if __name__ == "__main__":
    main()
    