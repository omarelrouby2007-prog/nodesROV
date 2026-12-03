import json
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Joy
from std_msgs.msg import String




class JoyToMove(Node):
    def __init__(self):
        super().__init__('joy_to_move')
        self.create_subscription(Joy, 'joy', self.joy_callback, 10)
        self.pub = self.create_publisher(String, 'joy_raw', 10)
        self.get_logger().info('JoyToMove started')
        
        
        
        
        
    def joy_callback(self, msg):
        data = {'axes': list(msg.axes), 'buttons': list(msg.buttons)}
        self.pub.publish(String(data=json.dumps(data)))
        
        
        

def main(args=None):      
    rclpy.init(args=args)
    node = JoyToMove()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()


if __name__ == '__main__':
    main()
