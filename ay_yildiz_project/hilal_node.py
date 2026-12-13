import rclpy
import math

from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from std_msgs.msg import Bool


class HilalNode(Node):

    def __init__(self):
        super().__init__('hilal_node')

        self.pub = self.create_publisher(
            Twist, '/cmd_vel', 10)

        self.done_pub = self.create_publisher(
            Bool, '/hilal_tamamlandi', 10)

        self.create_subscription(
            Odometry, '/odom', self.odom_callback, 10)

        self.x = None
        self.y = None
        self.yaw = 0.0

        self.path = []
        self.index = 0
        self.started = False
        self.completed = False

        self.timer = self.create_timer(0.05, self.move)

    def odom_callback(self, msg):
        self.x = msg.pose.pose.position.x
        self.y = msg.pose.pose.position.y

        q = msg.pose.pose.orientation

        self.yaw = math.atan2(
            2.0 * (q.w * q.z + q.x * q.y),
            1.0 - 2.0 * (q.y * q.y + q.z * q.z)
        )

        if not self.started:
            self.create_path()
            self.started = True

    def create_path(self):
        radius = 1.2
        shift = 0.6
        inner_radius = math.sqrt(radius**2 - shift**2)

        # Dis koordinat sistemi
        for i in range(37):
            angle = math.radians(-60 - i * 10)

            px = radius * math.cos(angle)
            py = radius * math.sin(angle)

            self.path.append((px, py))

        # Ic koordinat sistemi
        for i in range(1, 19):
            angle = math.radians(90 - i * 10)

            px = shift + inner_radius * math.cos(angle)
            py = inner_radius * math.sin(angle)

            self.path.append((px, py))

        # Baslangic konumuna gore koordinatlari donustur
        start_x = self.x
        start_y = self.y
        start_yaw = self.yaw

        transformed = []

        for px, py in self.path:
            wx = start_x + px * math.cos(start_yaw) - py * math.sin(start_yaw)
            wy = start_y + px * math.sin(start_yaw) + py * math.cos(start_yaw)

            transformed.append((wx, wy))

        self.path = transformed

    def move(self):

        if not self.started or self.completed:
            self.pub.publish(Twist())
            return

        if self.index >= len(self.path):
            self.pub.publish(Twist())

            done = Bool()
            done.data = True
            self.done_pub.publish(done)

            self.completed = True

            self.get_logger().info(
                'Hilal hareketi tamamlandi!')

            return

        target_x, target_y = self.path[self.index]

        dx = target_x - self.x
        dy = target_y - self.y

        distance = math.sqrt(dx**2 + dy**2)

        if distance < 0.15:
            self.index += 1
            return

        target_angle = math.atan2(dy, dx)

        error = target_angle - self.yaw
        error = math.atan2(math.sin(error), math.cos(error))

        msg = Twist()

        msg.angular.z = max(-0.6, min(0.6, 2.0 * error))

        if abs(error) < 0.45:
            msg.linear.x = min(0.18, distance * 0.5)

        self.pub.publish(msg)


def main(args=None):

    rclpy.init(args=args)
    node = HilalNode()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
