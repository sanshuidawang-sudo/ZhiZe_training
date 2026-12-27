# D1 ROS 2 环境配置、通信机制与基础控制实验报告

## 1. 实验环境

- 系统：Ubuntu 22.04.5 LTS，x86_64 虚拟机
- ROS 2 版本：Humble
- 工作空间：`~/ros2_ws`
- 功能包：`turtle_controller`
- 主要依赖：`rclpy`、`geometry_msgs`、`turtlesim`

## 2. 实验目标

1. 在 Ubuntu 上安装并运行 ROS 2。
2. 使用 `ros2 node`、`ros2 topic`、`ros2 service` 和 `rqt_graph` 检查通信关系。
3. 编写 ROS 2 控制节点，通过 `/turtle1/pose` 获取位姿，通过 `/turtle1/cmd_vel` 发布速度，实现闭环定点控制。

## 3. 节点通信结构

运行 `rqt_graph` 得到的实际通信关系如下：

![rqt_graph 通信结构图](images/rqt_graph.png)

通信关系可表示为：

```text
/turtle_controller
        │  /turtle1/cmd_vel  geometry_msgs/msg/Twist
        ▼
   /turtlesim
        │  /turtle1/pose  turtlesim/msg/Pose
        ▼
/turtle_controller
```

控制器与仿真器形成闭环：控制器发出速度指令，小海龟运动，仿真器再把新位姿反馈给控制器，控制器据此修正下一步指令。

主要通信接口：

| 类型 | 名称 | 消息/服务类型 | 方向与作用 |
|---|---|---|---|
| Topic | `/turtle1/cmd_vel` | `geometry_msgs/msg/Twist` | 控制器 → 仿真器，发送线速度和角速度 |
| Topic | `/turtle1/pose` | `turtlesim/msg/Pose` | 仿真器 → 控制器，反馈位置、朝向和速度 |
| Service | `/clear` | `std_srvs/srv/Empty` | 清除画布轨迹 |
| Service | `/spawn` | `turtlesim/srv/Spawn` | 请求创建一只新小海龟 |
| Service | `/reset` | `std_srvs/srv/Empty` | 重置仿真器 |

## 4. 命令行调试过程

```bash
ros2 node list
ros2 node info /turtlesim
ros2 topic list -t
ros2 topic echo /turtle1/pose --once
ros2 interface show geometry_msgs/msg/Twist
ros2 service list
ros2 service call /clear std_srvs/srv/Empty "{}"
ros2 service call /spawn turtlesim/srv/Spawn "{x: 2.0, y: 2.0, theta: 0.0, name: 'turtle2'}"
```

`Pose` 描述小海龟当前状态，其中 `x、y` 是位置，`theta` 是朝向。`Twist` 描述速度指令；对二维小海龟而言，`linear.x` 控制前进，`angular.z` 控制转向。

## 5. 闭环控制节点

源码位置：`src/turtle_controller/turtle_controller/controller.py`。

控制逻辑：

1. 订阅 `/turtle1/pose`，在回调函数中保存最新位姿。
2. 每 0.05 秒计算当前位置到目标点 `(8, 8)` 的距离：

   \[
   d=\sqrt{(x_t-x)^2+(y_t-y)^2}
   \]

3. 计算目标方向与当前朝向的角度误差，并发布角速度。
4. 当朝向误差较小时，根据距离发布前进速度；方向没对准时只转向、不前进。
5. 当距离小于 `0.1` 时发布零速度，停止运动。

编译和运行：

```bash
cd ~/ros2_ws
colcon build --packages-select turtle_controller
source install/setup.bash
ros2 run turtle_controller controller
```

## 6. 运行结果

![运行结果与通信图](images/run_result.png)

小海龟从初始位置 `(5.54, 5.54)` 出发，自动转向并运动到目标附近。终端输出“已到达目标坐标”，通过 `ros2 topic echo /turtle1/pose --once` 测得：

```text
x: 7.9024
y: 7.9938
linear_velocity: 0.0
angular_velocity: 0.0
```

当前位置距离目标 `(8, 8)` 小于 `0.1`，且速度归零，说明闭环定点控制达到预期。

## 问题回答
1）我看到的一个比较突出的点就是，ROS2的这种结构将各种板块隔离开了，这让调试和控制变得非常的清晰，可以将调试隔离（改动一个节点不影响其他节点），故障隔离，同时节点也可以复用和替换，但是要求节点的话题和接口必须标准统一
2）话题是持续的通知，节点发起，其余节点都可以接收的，而服务是一次性的请求；这种特性也使得，话题适合状态类（包括位置等）的信息通告，服务适合一次性的调整命令

## ROS 2 常用命令速查
 说明：尖括号 <...> 表示需要替换
 ---------- 基础检查 ----------
ros2 -h                         # 查看 ros2 总帮助
ros2 doctor                     # 检查 ROS 2 环境是否有问题
ros2 wtf                        # doctor 的别名，效果一样
ros2 daemon status              # 查看 ros2 后台守护进程状态

 ---------- 功能包 pkg ----------
ros2 pkg list                   # 列出所有已安装功能包
ros2 pkg create --build-type ament_cmake <包名>    # 创建 C++ 功能包
ros2 pkg create --build-type ament_python <包名>   # 创建 Python 功能包
ros2 pkg executables <包名>     # 查看某个包里的可执行程序

 ---------- 运行节点 run ----------
ros2 run <包名> <可执行文件名>   # 运行某个包里的程序
 例子：ros2 run demo_nodes_cpp talker

 ---------- 节点 node ----------
ros2 node list                  # 列出当前所有节点
ros2 node info <节点名>          # 查看某个节点的详细信息

 ---------- 话题 topic ----------
ros2 topic list                 # 列出所有话题
ros2 topic list -t              # 列出话题并显示消息类型
ros2 topic echo <话题名>         # 实时打印某话题内容
ros2 topic info <话题名>         # 查看话题的发布者/订阅者信息
ros2 topic hz <话题名>           # 查看话题发布频率
ros2 topic pub <话题名> <消息类型> "<数据>"  # 手动发布一条消息

 ---------- 服务 service ----------
ros2 service list               # 列出所有服务
ros2 service type <服务名>       # 查看服务类型
ros2 service call <服务名> <服务类型> "<请求数据>"  # 调用服务

 ---------- 动作 action ----------
ros2 action list                # 列出所有动作
ros2 action info <动作名>        # 查看动作详细信息

 ---------- 参数 param ----------
ros2 param list                 # 列出参数
ros2 param get <节点名> <参数名>  # 获取参数值
ros2 param set <节点名> <参数名> <值>  # 设置参数值

 ---------- 接口 interface ----------
ros2 interface list             # 列出所有消息/服务/动作接口
ros2 interface show <接口名>     # 查看接口具体定义

 ---------- 启动 launch ----------
ros2 launch <包名> <launch文件名>  # 启动 launch 文件

 ---------- 数据包 bag ----------
ros2 bag record <话题名>         # 录制指定话题
ros2 bag record -a              # 录制所有话题
ros2 bag play <bag文件名>        # 回放数据包
ros2 bag info <bag文件名>        # 查看数据包信息

 ---------- 生命周期/组件 ----------
ros2 lifecycle list             # 查看生命周期节点
ros2 component list             # 查看组件节点

 ---------- 查看某个子命令详细帮助 ----------
ros2 topic -h                   # 查看 topic 子命令帮助
ros2 node -h                    # 查看 node 子命令帮助
ros2 pkg -h                     # 查看 pkg 子命令帮助
