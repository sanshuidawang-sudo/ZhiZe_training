我打算用report文件记录我在学习过程中的一些思考和值得记录并学习的东西

这部分任务中有一项，要求实现实时人脸检测和自动局部模糊。没开始前，我有几个疑问：
1.如何实现程序和摄像头的连接
2.怎样处理实时逐帧截取的图像，保存再处理、不保存直接处理再呈现？
3.如何对特定物体进行识别框选
我想带着疑问去学习

1.cv2.VideoCapture()这个函数会直接调用设备的摄像头，输入是摄像头编号，我一开始没想到的是，摄像头会被这样轻易地调用，而且摄像头竟然会用简单的0、1、2来区分
2.cv2.VideoCapture()可以直接创建视频捕获，，无需保存，直接处理呈现
3.这里我使用的是YuNet，是机器学习的模型

下面是代码关键函数的解读
 ## 人脸检测函数 
 有两个输入，detector是load_detector()加载出的检测器，相当于一个可以识别面部的“人”，frame是.read读出来的图像帧，记录了每一帧的图像
 detector.setInputSize((w, h))声明即将检测的图像的宽高，faces = detector.detect(frame)将检测到的人脸传给faces
 输出是result[],记录人脸的坐标宽高，for循环是越界保护
def detect_faces(detector, frame):         
    h, w = frame.shape[:2]
    detector.setInputSize((w, h))         
    _, faces = detector.detect(frame)
    if faces is None:
        return []

    result = []
    for face in faces:
        x, y, bw, bh = face[:4].astype(int)
        x, y = max(0, x), max(0, y)
        bw, bh = min(bw, w - x), min(bh, h - y)
        if bw > 0 and bh > 0:
            result.append((x, y, bw, bh))
    return result

## 模糊化函数
输入图片，人脸坐标宽高，进行模糊化处理
def blur_region(image, x, y, w, h, kernel_size=51):
    if kernel_size % 2 == 0:
        kernel_size += 1
    roi = image[y:y + h, x:x + w]
    if roi.size:
        image[y:y + h, x:x + w] = cv2.GaussianBlur(roi, (kernel_size, kernel_size), 0)

马赛克的原理是将图片原有的像素压缩（ w_roi // blocks），再放大，达到模糊细节的效果
def pixelate_region(image, x, y, w, h, blocks=12):
    roi = image[y:y + h, x:x + w]
    if not roi.size:
        return
    h_roi, w_roi = roi.shape[:2]
    small = cv2.resize(roi, (max(1, w_roi // blocks), max(1, h_roi // blocks)))
    image[y:y + h, x:x + w] = cv2.resize(small, (w_roi, h_roi), interpolation=cv2.INTER_NEAREST)    ##放大

process_webcam，process_image，anonymize，三个函数整合了核心的函数，功能是根据选择的模式处理图像

图像存储的形式是多维数组，包含宽高，通道数（RGB）等属性
区域的的截取，我理解中其实就是image[y:y + h, x:x + w]，只选择这部分区域进行操作
而模糊就是对人脸区域进行截取，处理，然后覆盖到原图的过程

过程中我发现我对运行环境、虚拟环境、依赖环境、环境变量理解不清晰
运行环境一般就是指编译器软件
依赖环境，在我理解中，就是一组含有大量函数的包，代码的运行依赖这些包里的函数
虚拟环境，一个文件夹，里面放着一个解释器和依赖环境
（关于.venv文件的一些理解：
.venv 是项目级隔离环境：命令自动生成文件，用目标 Python 版本创建，激活后 pip 把包装进该环境里；VS Code 按工作区选择解释器，终端靠 activate 切换；不激活默认用全局环境；.venv 不提交，提交 requirements.txt 并在 README 声明 Python 版本
）
环境变量，操作系统层面的一组键值对，程序运行时可以读取，这是为了适配不同的机器，只需更换适配的环境变量，不用改代码
机器 + 操作系统
  └─ 系统运行环境
       ├─ 运行时/解释器（如 Python、JVM）
       ├─ 系统库/标准库
       ├─ 全局依赖（可选）
       └─ 虚拟环境（项目级隔离运行环境实例）
            ├─ 解释器入口（可能是链接/副本）
            ├─ 隔离依赖目录
            └─ 激活脚本/配置

进程运行环境
  ├─ 继承自 OS/父进程的环境变量
  ├─ PATH、HOME 等键值对
  └─ 决定实际调用哪个解释器、加载哪些依赖

*canny算法四步*：去噪，求梯度，取局部最大值，滞后阈值

*轮廓检测和边缘检测*:轮廓是闭合的曲线，对于物体的检测更加精准，而边缘只关心局部的变化，任何突变都会被识别
只想知道哪里有线条/突变 → **边缘检测**（粗线索、底层特征）
已经做好二值分割，要数物体、测尺寸、判断形状 → **轮廓检测**（物体级分析）

---

## opencv入门函数
cv2.imread()：读入图片
cv2.imshow()：显示图片
cv2.imwrite()：保存图片
cv2.VideoCapture()：创建视频捕获对象（传数字打开摄像头，传路径读取本地视频）
capture.read()：逐帧读取画面，返回读取状态 ret 和图像帧 frame
capture.isOpened()：检查摄像头或视频是否成功打开
capture.get()：获取分辨率、帧率等视频属性
capture.set()：修改分辨率等视频属性
cv2.VideoWriter_fourcc()：指定视频保存的编码格式（FourCC 码）
cv2.VideoWriter()：创建视频写入对象，用于录制并保存视频
outfile.write()：将单帧画面写入视频文件
cv2.cvtColor()：转换图像颜色空间（如转为灰度图）
cv2.imshow()：在指定窗口显示图像帧
cv2.waitKey()：控制画面刷新延迟时间，并监听键盘按键
cv2.imwrite()：保存单张图片到本地
cv2.imread()：读取本地图片（如 'lena.jpg'）
img.item()：高效获取指定坐标和通道的单个像素值
img.itemset()：高效修改指定坐标和通道的单个像素值
img.shape：获取图像形状（彩色图返回行、列、通道数；灰度图返回行、列）
img.dtype：获取图像数据类型（如 uint8）
img.size：获取图像总像素数
cv2.split()：将多通道图像拆分为独立单通道（较耗时）
cv2.merge()：将多个单通道合并为一幅图像
cv2.inRange()：按上下限阈值生成二值掩码（范围内为白，其余为黑）
cv2.bitwise_and()：结合掩码按位“与”运算，提取目标区域画面
cv2.threshold()：按设定阈值和方式对图像进行固定阈值分割
cv2.adaptiveThreshold()：按局部小区域动态计算阈值进行自适应阈值分割（适合明暗不均的图像）
cv2.resize()：按指定宽高或缩放比例调整图片大小（支持指定插值方式）
cv2.flip()：按指定轴方向翻转图片（0 垂直翻转，正数水平翻转，负数水平垂直翻转）
cv2.warpAffine()：根据 2×3 变换矩阵执行仿射变换（如平移、旋转等）
cv2.getRotationMatrix2D()：根据旋转中心、旋转角度和缩放比例生成 2×3 旋转变换矩阵
cv2.line()：根据起点和终点坐标绘制直线
cv2.rectangle()：根据左上角和右下角坐标绘制矩形（线宽设为 -1 时填充）
cv2.circle()：根据圆心坐标和半径绘制圆（线宽设为 -1 时填充）
cv2.ellipse()：根据中心点、轴长、旋转角度以及起止角度绘制椭圆或圆弧
cv2.polylines()：根据顶点坐标矩阵绘制多边形或多条线段（支持设置是否闭合，绘制多条直线时比 cv2.line() 更高效）
cv2.putText()：在图像指定位置添加文本，可设置字体、缩放比例、颜色、线宽及线型

## opencv基础
cv2.add()：对两幅形状相同的图像进行饱和加法叠加（超出 255 截断为 255）
cv2.addWeighted()：按权重系数 α、𝛽与修正值𝛾混合两幅图像（常用于透明度融合）
cv2.bitwise_not()：对图像执行按位“非”运算（常用于反转掩膜）
cv2.bitwise_or()：执行按位“或”运算（文末小结中提及，常用于掩膜组合）
cv2.bitwise_xor()：执行按位“异或”运算
cv2.blur()：使用均值滤波器模糊图像，取卷积核区域内像素均值（线性滤波，适合快速平滑与初步降噪）
cv2.boxFilter()：执行方框滤波；normalize=True 时等同均值滤波，normalize=False 时计算区域像素和（可参考 接口文档）
cv2.GaussianBlur()：使用二维高斯核进行高斯滤波，中心权重高、边缘权重低，适合消除高斯噪声并保留较多细节
cv2.medianBlur()：使用中值滤波器，取区域像素中位数替换当前像素值（非线性滤波，尤其适合去除椒盐噪声和斑点噪声）
cv2.bilateralFilter()：执行双边滤波，同时考虑空间距离与像素灰度/颜色差异（非线性滤波，去噪同时能较好保留边缘）
cv2.getGaussianKernel()：生成一维高斯滤波卷积核（二维高斯滤波可拆分为水平和垂直方向的一维卷积）
cv2.Canny()：使用 Canny 算法提取图像边缘，传入最低和最高阈值筛选真实边缘
cv2.erode()：腐蚀图像，使白色区域“变瘦”，用于消除细小噪点或分离相连物体
cv2.getStructuringElement()：生成指定形状（矩形、椭圆、十字形等）和大小的结构元素（核）
cv2.dilate()：膨胀图像，使白色区域“变胖”，用于连接相邻元素或填补小空隙
cv2.morphologyEx()：执行高级形态学运算（开运算、闭运算、形态学梯度、顶帽、黑帽等）
 先腐蚀后膨胀会分离物体，所以叫开运算，常用来去除小区域物体
 先膨胀后腐蚀会消除物体内的小洞，所以叫闭运算
 cv2.findContours()：在二值化图像中查找物体轮廓（通常针对白色前景、黑色背景），返回轮廓点坐标集合及层级关系
cv2.drawContours()：在图像上绘制检测到的轮廓线（支持指定单条或全部轮廓、颜色和线宽；绘制彩色线条需确保目标图像为彩色图）
cv2.contourArea()：计算轮廓包围区域的几何面积（非单纯像素计数，可能带小数）
cv2.countNonZero()：高效统计二值图像中非零像素点的个数（文中建议替代循环统计像素）
cv2.arcLength()：计算轮廓的周长或曲线长度（可指定轮廓是否封闭）
cv2.moments()：计算轮廓或图像的各类矩特征（如面积 m00、质心坐标等）
cv2.boundingRect()：计算不考虑旋转的轴对齐外接矩形（返回左上角坐标及宽高）
cv2.minAreaRect()：计算考虑旋转角度的最小外接矩形
cv2.boxPoints()：将旋转矩形结构体转换为四个角点坐标（常用于配合 cv2.drawContours() 绘制最小外接矩形）
cv2.minEnclosingCircle()：计算能包围轮廓的最小外接圆（返回圆心坐标和半径）
cv2.fitEllipse()：根据轮廓拟合出一个椭圆
cv2.matchShapes()：比较两个轮廓形状的相似度（返回值越小越相似，对旋转和缩放有一定不变性）
