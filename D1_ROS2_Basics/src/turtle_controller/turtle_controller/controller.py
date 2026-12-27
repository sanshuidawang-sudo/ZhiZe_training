import math

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from turtlesim.msg import Pose


class TurtleController(Node):
    """Read /turtle1/pose and publish /turtle1/cmd_vel until reaching (8, 8)."""

    def __init__(self):
        super().__init__("turtle_controller")

        self.target_x = 8.0
        self.target_y = 8.0
        self.current_pose = None
        self.reached = False

        # 发布速度指令，控制小海龟运动
        self.publisher = self.create_publisher(Twist, "/turtle1/cmd_vel", 10)

        # 订阅小海龟位姿，收到消息后调用 pose_callback
        self.subscription = self.create_subscription(
            Pose, "/turtle1/pose", self.pose_callback, 10
        )

        # 每 0.05 秒执行一次控制计算
        self.timer = self.create_timer(0.05, self.control_callback)
        self.get_logger().info(f"目标坐标: ({self.target_x}, {self.target_y})")

    def pose_callback(self, msg):
        # 保存最新位姿，供控制循环使用
        self.current_pose = msg

    def control_callback(self):
        if self.current_pose is None:
            return

        cmd = Twist()

        # 当前位置到目标位置的距离
        dx = self.target_x - self.current_pose.x
        dy = self.target_y - self.current_pose.y
        distance = math.hypot(dx, dy)

        # 距离足够小，发布零速度并停止
        if distance < 0.1:
            self.publisher.publish(cmd)

            if not self.reached:
                self.get_logger().info("已到达目标坐标")
                self.reached = True
            return

        self.reached = False

        # 计算目标方向和当前朝向之间的夹角
        desired_theta = math.atan2(dy, dx)
        angle_error = desired_theta - self.current_pose.theta
        angle_error = math.atan2(math.sin(angle_error), math.cos(angle_error))

        # 角度误差越大，转向速度越大
        cmd.angular.z = max(-1.5, min(1.5, 1.5 * angle_error))

        # 大致对准目标方向后，再按距离比例前进
        if abs(angle_error) < 0.4:
            cmd.linear.x = max(0.0, min(1.0, 0.6 * distance))

        self.publisher.publish(cmd)


def main(args=None):
    rclpy.init(args=args)
    node = TurtleController()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        # 退出前发送零速度，避免小海龟继续运动
        node.publisher.publish(Twist())
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
