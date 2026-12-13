import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import Bool, Float32
from std_srvs.srv import Trigger


class StarNode(Node):
    def __init__(self):
        super().__init__('star_node')

        self.pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.distance_pub = self.create_publisher(
            Float32, '/remaining_distance', 10)

        self.create_subscription(
            Bool, '/hilal_tamamlandi', self.hilal_callback, 10)

        self.create_service(
            Trigger, '/continue_star', self.continue_callback)

        self.started = False
        self.waiting = False
        self.segment = 0
        self.progress = 0.0
        self.turn_progress = 0.0

        self.length = 2.0
        self.turn_angle = 2.513

        self.timer = self.create_timer(0.1, self.move)

        self.get_logger().info('Hilal bekleniyor...')

    def hilal_callback(self, msg):
        if msg.data and not self.started:
            self.started = True
            self.get_logger().info('Yildiz basliyor!')

    def continue_callback(self, request, response):
        if self.waiting:
            self.waiting = False
            self.turn_progress = 0.0
            response.success = True
            response.message = 'Devam ediliyor.'
        else:
            response.success = False
            response.message = 'Bekleme durumunda degil.'
        return response

    def move(self):
        if not self.started or self.waiting:
            self.pub.publish(Twist())
            return

        if self.segment >= 5:
            self.pub.publish(Twist())
            distance = Float32()
            distance.data = 0.0
            self.distance_pub.publish(distance)
            self.get_logger().info('Yildiz tamamlandi!')
            self.timer.cancel()
            return

        msg = Twist()

        if self.progress < self.length:
            msg.linear.x = 0.3
            self.progress += 0.03
        else:
            msg.angular.z = 0.5
            self.turn_progress += 0.05

            if self.turn_progress >= self.turn_angle:
                self.pub.publish(Twist())
                self.progress = 0.0
                self.turn_progress = 0.0
                self.segment += 1

                if self.segment < 5:
                    self.waiting = True
                    self.get_logger().info(
                        f'Kose {self.segment}: servis bekleniyor.')
                return

        self.pub.publish(msg)

        remaining = (5 - self.segment) * self.length - self.progress
        distance = Float32()
        distance.data = max(0.0, remaining)
        self.distance_pub.publish(distance)


def main(args=None):
    rclpy.init(args=args)
    node = StarNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
