from crazyflie_py import Crazyswarm

Z = 0.8
TAKEOFF_DURATION = 2.0
LAND_DURATION = 2.0
MOVE_DURATION_X = 2.5
MOVE_DURATION_Y = 1.5
PAUSE = 0.4


def get_duration(path, i):
    """Räkna ut hur lång tid rörelsen tar baserat på riktning."""
    x, y = path[i]
    px, py = path[i - 1]
    return MOVE_DURATION_X if x != px else MOVE_DURATION_Y


def main():
    swarm = Crazyswarm()
    timeHelper = swarm.timeHelper
    #==========================
    #PGA krash i sim använd sedan
    #==========================
    #D1 = swarm.allcfs.crazyflies[1]
    #D2 = swarm.allcfs.crazyflies[0]
    #===============================
    #PGA krash i verkligheten
    D1 = swarm.allcfs.crazyflies[0]
    D2 = swarm.allcfs.crazyflies[1]
    D3 = swarm.allcfs.crazyflies[2]
    # D1 övervakar ruta 1: y = 0.1 .. 0.9
    path_1 = [
        (0.1, 0.1), (0.9, 0.1),
        (0.9, 0.3), (0.1, 0.3),
        (0.1, 0.5), (0.9, 0.5),
        (0.9, 0.7), (0.1, 0.7),
        (0.1, 0.9), (0.9, 0.9),
    ]

    # D2 övervakar ruta 2: y = 1.1 .. 1.9
    path_2 = [
        (-0.9, 0.1), (-0.1, 0.1),
        (-0.1, 0.3), (-0.9, 0.3),
        (-0.9, 0.5), (-0.1, 0.5),
        (-0.1, 0.7), (-0.9, 0.7),
        (-0.9, 0.9), (-0.1, 0.9),
    ]
    path_3 = [
        (-1.9, 0.1), (-1.1, 0.1),
        (-1.1, 0.3), (-1.9, 0.3),
        (-1.9, 0.5), (-1.1, 0.5),
        (-1.1, 0.7), (-1.9, 0.7),
        (-1.9, 0.9), (-1.1, 0.9),
    ]
    

    # -------------------------------------------------------
    # TAKEOFF – båda samtidigt, vänta tills båda är uppe
    # -------------------------------------------------------
    D1.takeoff(targetHeight=Z, duration=TAKEOFF_DURATION)
    D2.takeoff(targetHeight=Z, duration=TAKEOFF_DURATION)
    D3.takeoff(targetHeight=Z, duration=TAKEOFF_DURATION)
    timeHelper.sleep(TAKEOFF_DURATION + 1.0)  # EN gemensam väntetid

    # -------------------------------------------------------
    # Flyg till startpunkt – båda samtidigt
    # -------------------------------------------------------
    x0_start, y0_start = path_1[0]
    x1_start, y1_start = path_2[0]
    x2_start, y2_start = path_3[0]
    

    D1.goTo([x0_start, y0_start, Z], yaw=0.0, duration=3.0)
    D2.goTo([x1_start, y1_start, Z], yaw=0.0, duration=3.0)
    D3.goTo([x2_start, y2_start, Z], yaw=0.0, duration=3.0)
    timeHelper.sleep(3.0 + PAUSE)

    # -------------------------------------------------------
    # Huvudloop – BÅDA drönarna rör sig steg för steg SYNKRONT
    # -------------------------------------------------------
    max_steps = max(len(path_1), len(path_2),len(path_3) )

    for i in range(1, max_steps):
        step_duration = 0.0

        # Skicka kommando till D1 om den har fler punkter
        if i < len(path_1):
            dur1 = get_duration(path_1, i)
            x, y = path_1[i]
            D1.goTo([x, y, Z], yaw=0.0, duration=dur1)
            step_duration = max(step_duration, dur1)

        # Skicka kommando till D2 om den har fler punkter
        if i < len(path_2):
            dur2 = get_duration(path_2, i)
            x, y = path_2[i]
            D2.goTo([x, y, Z], yaw=0.0, duration=dur2)
            step_duration = max(step_duration, dur2)

        if i < len(path_3):
            dur3 = get_duration(path_3, i)
            x, y = path_3[i]
            D3.goTo([x, y, Z], yaw=0.0, duration=dur3)
            step_duration = max(step_duration, dur3)
        # Vänta på det längsta steget innan nästa kommando
        timeHelper.sleep(step_duration + PAUSE)

    # -------------------------------------------------------
    # LANDNING – båda samtidigt
    # -------------------------------------------------------
    D1.land(targetHeight=0.04, duration=LAND_DURATION)
    D2.land(targetHeight=0.04, duration=LAND_DURATION)
    D3.land(targetHeight=0.04, duration=LAND_DURATION)
    timeHelper.sleep(LAND_DURATION + 1.0)


if __name__ == "__main__":
    main()