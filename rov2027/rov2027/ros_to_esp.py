import socket

import rclpy
from rclpy.node import Node
from std_msgs.msg import String

ESP_IP = '192.168.1.44'    # غيّره لـIP الـESP بتاعك
ESP_PORT = 9000            # نفس الـport اللي في كود الـESP
STOP = '1500,1500,1500,1500,1500,1500'


class RosToEsp(Node):
    def __init__(self):
        super().__init__('ros_to_esp')
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.command = STOP
        self.last = self.get_clock().now()
        self.create_subscription(String, 'esp_commands', self.callback, 10)
        self.create_timer(0.1, self.send)
        self.get_logger().info('RosToEsp started')

    def callback(self, msg):
        self.command = msg.data
        self.last = self.get_clock().now()

    def send(self):
        age = (self.get_clock().now() - self.last).nanoseconds / 1e9
        if age > 0.5:              # أمان: مفيش أوامر جديدة = وقف
            self.command = STOP
        try:
            self.sock.sendto(self.command.encode(), (ESP_IP, ESP_PORT))
        except OSError as e:
            self.get_logger().error(f'UDP error: {e}')


def main(args=None):
    rclpy.init(args=args)
    node = RosToEsp()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.sock.close()
        node.destroy_node()


if __name__ == '__main__':
    main()