import sys
import select
import termios
import tty
import time
from pymavlink import mavutil

CONNECTION_STRING = 'udp:127.0.0.1:14550'
VELOCITY = 5.0
YAW_RATE = 0.3
CLIMB_RATE = 1.0

def getKey(settings):
    tty.setraw(sys.stdin.fileno())
    rlist, _, _ = select.select([sys.stdin], [], [], 0.1)
    if rlist:
        key = sys.stdin.read(1)
        if key == '\x1b':
            additional = sys.stdin.read(2)
            key += additional
    else:
        key = ''
    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)
    return key

def send_velocity(master, vx, vy, vz, yaw_rate):
    master.mav.set_position_target_local_ned_send(
        0, 0, 0,
        mavutil.mavlink.MAV_FRAME_BODY_NED,
        0b0000111111000111,
        0, 0, 0,
        vx, vy, vz,
        0, 0, 0,
        0, yaw_rate
    )

def main():
    settings = termios.tcgetattr(sys.stdin)
    print(f"Connecting to {CONNECTION_STRING}...")
    master = mavutil.mavlink_connection(CONNECTION_STRING)
    master.wait_heartbeat()
    print("Connected! Initializing...")
    print("Sending Warm-up commands...")
    for _ in range(20):
        send_velocity(master, 0, 0, 0, 0)
        time.sleep(0.1)
    print("Switching to OFFBOARD mode...")
    master.mav.command_long_send(
        master.target_system, master.target_component,
        mavutil.mavlink.MAV_CMD_DO_SET_MODE, 0,
        mavutil.mavlink.MAV_MODE_FLAG_CUSTOM_MODE_ENABLED, 6, 0, 0, 0, 0, 0)
    time.sleep(0.2)
    print("Arming...")
    master.mav.command_long_send(
        master.target_system, master.target_component,
        mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM, 0, 1, 0, 0, 0, 0, 0, 0)
    
    print("\n" + "="*40)
    print("DRONE FLIGHT CONTROLLER")
    print("="*40)
    print(" [UP ARROW]    : TAKEOFF / ASCEND")
    print(" [DOWN ARROW]  : LAND / DESCEND")
    print(" [W] / [S]     : Forward / Backward")
    print(" [A] / [D]     : Left / Right")
    print(" [Q] / [E]     : Rotate Left / Right")
    print(" [SPACE]       : HOVER (Stop)")
    print(" Ctrl+C        : LAND & QUIT")
    print("="*40)
    vx, vy, vz, yaw = 0.0, 0.0, 0.0, 0.0

    try:
        while True:
            key = getKey(settings)
            if key == 'w':   vx = VELOCITY
            elif key == 's': vx = -VELOCITY
            elif key == 'a': vy = -VELOCITY
            elif key == 'd': vy = VELOCITY
            elif key == 'q': yaw = -YAW_RATE
            elif key == 'e': yaw = YAW_RATE
            elif key == '\x1b[A': vz = -CLIMB_RATE
            elif key == '\x1b[B': vz = CLIMB_RATE
            elif key == ' ':
                vx, vy, vz, yaw = 0, 0, 0, 0
            send_velocity(master, vx, vy, vz, yaw)
            sys.stdout.write(f"\r[STATUS] Fwd:{vx:.1f} Right:{vy:.1f} Up/Down:{vz:.1f} Yaw:{yaw:.1f}   ")
            sys.stdout.flush()
    except KeyboardInterrupt:
        print("\n\nLanding and Disarming...")
        master.mav.command_long_send(
            master.target_system, master.target_component,
            mavutil.mavlink.MAV_CMD_NAV_LAND, 0, 0, 0, 0, 0, 0, 0, 0)
    finally:
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)
if __name__ == '__main__':
    main()