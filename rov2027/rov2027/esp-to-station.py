import json
import socket

import rclpy
from rclpy.node import Node
from std_msgs.msg import String

PORT = 8888                            
NAMES = ['roll', 'pitch', 'yaw', 'depth']


class EspToRos(Node):
    def __init__(self):
        super().__init__('esp_to_ros')
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.bind(('0.0.0.0', PORT))    
        self.sock.setblocking(False)         
        self.pub = self.create_publisher(String, 'rov_telemetry', 10)
        self.create_timer(0.01, self.read)
        self.get_logger().info('EspToRos started')

    def read(self):
        try:
            data, _ = self.sock.recvfrom(1024)
        except BlockingIOError:              
            return
        try:
            values = [float(v) for v in data.decode().strip().split(',')]
        except ValueError:
            self.get_logger().warn(f'bad data: {data}')
            return
        if len(values) != len(NAMES):
            self.get_logger().warn(f'expected 4 values, got {len(values)}')
            return
        text = json.dumps(dict(zip(NAMES, values)))
        self.pub.publish(String(data=text))


def main(args=None):
    rclpy.init(args=args)
    node = EspToRos()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.sock.close()
        node.destroy_node()


if __name__ == '__main__':
    main()