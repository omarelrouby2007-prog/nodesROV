import json

import rclpy
from rclpy.node import Node
from std_msgs.msg import String

AXIS_FB, AXIS_RL = 1, 0
AXIS_UP, AXIS_DOWN = 2, 5
AXIS_YAW, AXIS_PITCH = 3, 7
BTN_MODE, BTN_SPEED = 4, 5
DEADZONE = 0.3                     
LEVELS = [0.33, 0.66, 1.0]
NAMES = ['LOW', 'MEDIUM', 'HIGH']


class RovInput(Node):
    def __init__(self):
        super().__init__('rov_input')
        self.index = 1            
        self.continuous = False
        self.prev = []             
        self.up_ready = False
        self.down_ready = False
        self.create_subscription(String, 'joy_raw', self.joy_callback, 10)
        self.pub = self.create_publisher(String, 'joy_processed', 10)
        self.level_pub = self.create_publisher(String, 'speed_level', 10)
        self.get_logger().info('RovInput started')

    def pressed(self, buttons, i):  # لحظة الضغط بس
        return bool(self.prev) and buttons[i] == 1 and self.prev[i] == 0

    def speed(self, value):
        if abs(value) < DEADZONE:
            return 0.0
        if self.continuous:
            return value
        return LEVELS[self.index] if value > 0 else -LEVELS[self.index]

    def joy_callback(self, msg):
        data = json.loads(msg.data)
        axes, buttons = data['axes'], data['buttons']
        if len(axes) <= AXIS_PITCH or len(buttons) <= BTN_SPEED:
            return

        changed = False
        if self.pressed(buttons, BTN_MODE):
            self.continuous = not self.continuous
            changed = True
        if self.pressed(buttons, BTN_SPEED) and not self.continuous:
            self.index = (self.index + 1) % len(LEVELS)
            changed = True
        if changed:
            name = 'HIGH' if self.continuous else NAMES[self.index]
            self.level_pub.publish(String(data=name))
        self.prev = buttons

    
        self.up_ready = self.up_ready or axes[AXIS_UP] != 0.0
        self.down_ready = self.down_ready or axes[AXIS_DOWN] != 0.0
        up = (1 - axes[AXIS_UP]) / 2 if self.up_ready else 0.0
        down = (1 - axes[AXIS_DOWN]) / 2 if self.down_ready else 0.0

        out = {'fb': self.speed(axes[AXIS_FB]),
               'rl': self.speed(axes[AXIS_RL]),
               'ud': self.speed(up if up > 0 else -down),
               'yaw': self.speed(axes[AXIS_YAW]),
               'pitch': self.speed(axes[AXIS_PITCH])}
        self.pub.publish(String(data=json.dumps(out)))


def main(args=None):
    rclpy.init(args=args)
    node = RovInput()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()


if __name__ == '__main__':
    main()