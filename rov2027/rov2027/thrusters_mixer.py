import json

import rclpy
from rclpy.node import Node
from std_msgs.msg import Int32MultiArray, String

AXES = ['fb', 'rl', 'yaw', 'ud', 'pitch']

# كل سطر موتور، وكل عمود حركة بترتيب AXES
MIX = [
    [-1, -1, -1,  0,  0],   # قدام يمين
    [-1,  1,  1,  0,  0],   # قدام شمال
    [-1, -1,  1,  0,  0],   # ورا شمال
    [-1,  1, -1,  0,  0],   # ورا يمين
    [ 0,  0,  0,  1, -1],   # رأسي قدام
    [ 0,  0,  0, -1, -1],   # رأسي ورا
]


class ThrustersMixer(Node):
    def __init__(self):
        super().__init__('thrusters_mixer')
        self.create_subscription(String, 'rov_commands', self.callback, 10)
        self.pub = self.create_publisher(Int32MultiArray, 'thruster_cmd', 10)
        self.get_logger().info('ThrustersMixer started')

    def callback(self, msg):
        cmd = json.loads(msg.data)

        out = []
        for row in MIX:                      # لكل موتور
            total = 0.0
            for axis, k in zip(AXES, row):   # لكل حركة
                total += cmd[axis] * k
            out.append(total)

        # لو أي موتور عدى 1، صغّر الكل بنفس النسبة
        biggest = max(1.0, max(abs(o) for o in out))

        # 1500 = واقف، والمدى من 1150 لـ 1850
        pwm = [int(1500 + o / biggest * 350) for o in out]
        self.pub.publish(Int32MultiArray(data=pwm))


def main(args=None):
    rclpy.init(args=args)
    node = ThrustersMixer()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()


if __name__ == '__main__':
    main()