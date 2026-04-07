#===================================================
#Starta övervakning och följningen av föremålet
#===================================================

#Alla importer vi behvöer
from crazyflie_py import Crazyswarm
import sys
import math
sys.path.append('/ws/src/uav_trajectories/scripts')
import uav_trajectory as ut


Z_LOW = 0.75                #Drönaren som kör test_1 vi har haft tidgare 
Z_HIGH = 1.25                #Drönaren som kör test_3 och ska följa efter den låga drönaren 
TAKEOFF_DURATION = 3.0
LAND_DURATION = 3.0
MOVE_DURATION_X = 2.5
MOVE_DURATION_Y = 1.5
PAUSE = 2.0

#FOLLOW_THRESHOLD = 0.12
#FOLLOW_THRESHOLD = 0.15
FOLLOW_THRESHOLD = 0.20
FOLLOW_DURATION = 1.0

#Är de över varandra?
def dist_xy(p1, p2):
    return math.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)

def main():
    swarm = Crazyswarm()
    timeHelper = swarm.timeHelper
    cfs = swarm.allcfs.crazyflies
    cf_low = cfs[0]  # Drönaren som kör test_1
    cf_high = cfs[1]  # Drönaren som kör test_3 och ska följa efter den låga drönaren
    low_path = [
        (0.9, 0.9),
        (0.1, 0.9),
        (0.1, 0.7),
        (0.9, 0.7),
        (0.9, 0.5),
        (0.1, 0.5),
        (0.1, 0.3),
        (0.9, 0.3),
        (0.9, 0.1),
        (0.1, 0.1),
    ]
    # trajectory för hög drönare
    traj = ut.Trajectory()
    traj.loadcsv("/ws/src/search/search/data/u_turn_traj_relative.csv")

    #laddar våra mjuka bana U-sväng
    cf_high.uploadTrajectory(0, 0, traj) 

    # takeoff
    cf_low.takeoff(targetHeight=Z_LOW, duration=TAKEOFF_DURATION)
    timeHelper.sleep(1.0)
    cf_high.takeoff(targetHeight=Z_HIGH, duration=TAKEOFF_DURATION)
    timeHelper.sleep(TAKEOFF_DURATION + 1.0)

    # gå till startpunkter
    low_pos = low_path[0]
    cf_low.goTo([low_pos[0], low_pos[1], Z_LOW], yaw=0.0, duration=3.0)

    cf_high.goTo([0.10, 0.10, Z_HIGH], yaw=0.0, duration=3.0)
    timeHelper.sleep(2.0)

    #starta trajectory
    print("Starting trajectory...")
    cf_high.startTrajectory(0, timescale=1.0, reverse=False, relative=True)

    i_low = 1
    follow_mode = False

    # ungefärlig tidstakt för trajectory-kontroll
    t = 0.0
    #dt = 0.3
    dt = 0.2
    

    while t <= traj.duration and i_low < len(low_path):
        next_low = low_path[i_low]
        prev_low = low_path[i_low - 1]

        if next_low[0] != prev_low[0]:
            dur_low = MOVE_DURATION_X
        else:
            dur_low = MOVE_DURATION_Y

        # low flyger nästa steg
        cf_low.goTo([next_low[0], next_low[1], Z_LOW], yaw=0.0, duration=dur_low)

        # under tiden läser vi av high ungefär vid slutet av low-steget
        sample_t = min(t + dur_low, traj.duration)
        traj_state = traj.eval(sample_t)
        high_pos = (traj_state.pos[0], traj_state.pos[1])

        timeHelper.sleep(dur_low + PAUSE)

        low_pos = next_low
        i_low += 1
        t += dur_low

        # starta follow först efter lite tid, så den inte triggar direkt
        if t > 4.0 and dist_xy(low_pos, high_pos) < FOLLOW_THRESHOLD:
            print("Follow mode activated")
            follow_mode = True
            break

    # follow mode: high kopierar low:s steg och samma tider
    while follow_mode and i_low < len(low_path):
        next_low = low_path[i_low]
        prev_low = low_path[i_low - 1]

        if next_low[0] != prev_low[0]:
            dur_low = MOVE_DURATION_X
        else:
            dur_low = MOVE_DURATION_Y

        # low fortsätter sin bana
        cf_low.goTo([next_low[0], next_low[1], Z_LOW], yaw=0.0, duration=dur_low)

        # high följer exakt samma x,y men på högre höjd
        cf_high.goTo([next_low[0], next_low[1], Z_HIGH], yaw=0.0, duration=dur_low)

        timeHelper.sleep(dur_low + PAUSE)
        i_low += 1

    timeHelper.sleep(2.0)

    # low landar på sin plats
    cf_low.land(targetHeight=0.04, duration=LAND_DURATION)
    timeHelper.sleep(LAND_DURATION + 3.0)

    # high flyttar sig först till annan landningsplats
    cf_high.goTo([0.5, 0.5, Z_HIGH], yaw=0.0, duration=2.5)
    timeHelper.sleep(3.0)

    # sedan landar high där
    cf_high.land(targetHeight=0.04, duration=LAND_DURATION)
    timeHelper.sleep(LAND_DURATION + 3.0)


if __name__ == "__main__":
    main()