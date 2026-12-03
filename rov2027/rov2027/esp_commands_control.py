import rclpy
from rclpy.node import Node
from std_msgs.msg import Int32MultiArray, String


class EspCommandsControl(Node):
    def __init__(self):
        super().__init__('esp_commands_control')
        self.create_subscription(Int32MultiArray, 'thruster_cmd', self.thrusters_cb, 10)
        self.pub = self.create_publisher(String, 'esp_commands', 10)
        self.get_logger().info('EspCommandsControl started')

    def thrusters_cb(self, msg):
        text = ','.join(str(v) for v in msg.data)
        self.pub.publish(String(data=text))


def main(args=None):
    rclpy.init(args=args)
    node = EspCommandsControl()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()


if __name__ == '__main__':
    main()