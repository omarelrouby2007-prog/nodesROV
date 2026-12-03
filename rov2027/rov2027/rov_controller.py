import json

import rclpy
from rclpy.node import Node
from std_msgs.msg import String

WINDOW = 0.1 
DELAY = 0.2    


class RovController(Node):
    def __init__(self):
        super().__init__('rov_controller')
        self.h_was_idle = True      
        self.v_was_idle = True      
        self.h_start = -10.0        
        self.hold_until = 0.0       
        self.create_subscription(String, 'joy_processed', self.callback, 10)
        self.pub = self.create_publisher(String, 'rov_commands', 10)
        self.get_logger().info('RovController started')

    def callback(self, msg):
        cmd = json.loads(msg.data)
        now = self.get_clock().now().nanoseconds / 1e9   
        h_idle = not (cmd['fb'] or cmd['rl'] or cmd['yaw'])
        v_idle = not (cmd['ud'] or cmd['pitch'])

        if self.h_was_idle and not h_idle:      
            self.h_start = now
        if self.v_was_idle and not v_idle:      
            if now - self.h_start < WINDOW:
                self.hold_until = now + DELAY
        self.h_was_idle, self.v_was_idle = h_idle, v_idle

        if now < self.hold_until:
            cmd['ud'] = 0.0
            cmd['pitch'] = 0.0
        self.pub.publish(String(data=json.dumps(cmd)))


def main(args=None):
    rclpy.init(args=args)
    node = RovController()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()


if __name__ == '__main__':
    main()