import cv2
import numpy as np
import sys
import time


# ============================================================
# 1. 加载人脸检测器
# ============================================================
def load_detector():
    """加载 OpenCV 内置的 Haar 级联人脸分类器"""
    cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    detector = cv2.CascadeClassifier(cascade_path)
    if detector.empty():
        raise RuntimeError(f"无法加载分类器文件: {cascade_path}")
    return detector


# ============================================================
# 2. 人脸检测
# ============================================================
def detect_faces(detector, gray_image):
    """
    检测灰度图中的人脸。
    返回 (x, y, w, h) 列表。
    scaleFactor / minNeighbors 是常用可调参数：
      - scaleFactor 越小，检测越细致，但速度越慢、误检可能增加
      - minNeighbors 越大，检测越严格，漏检可能增加
    """
    faces = detector.detectMultiScale(
        gray_image,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(30, 30)
    )
    return faces


# ============================================================
# 3. 模糊 / 像素化处理
# ============================================================
def blur_region(image, x, y, w, h, kernel_size=51):
    """对指定区域应用高斯模糊"""
    # 核大小必须是正奇数
    if kernel_size % 2 == 0:
        kernel_size += 1
    roi = image[y:y + h, x:x + w]
    blurred = cv2.GaussianBlur(roi, (kernel_size, kernel_size), 0)
    image[y:y + h, x:x + w] = blurred


def pixelate_region(image, x, y, w, h, blocks=12):
    """
    对指定区域做像素化（马赛克）。
    原理：先缩小，再用最近邻插值放大回原尺寸。
    blocks 越大，马赛克越粗，匿名化越强。
    """
    roi = image[y:y + h, x:x + w]
    if roi.size == 0:
        return
    h_roi, w_roi = roi.shape[:2]

    # 根据 blocks 计算缩小时的尺寸
    small_w = max(1, w_roi // blocks)
    small_h = max(1, h_roi // blocks)

    # 缩小再放大，形成马赛克
    temp = cv2.resize(roi, (small_w, small_h), interpolation=cv2.INTER_LINEAR)
    pixelated = cv2.resize(temp, (w_roi, h_roi), interpolation=cv2.INTER_NEAREST)

    image[y:y + h, x:x + w] = pixelated


# ============================================================
# 4. 静态图像处理
# ============================================================
def process_image(detector, image_path, mode="blur", output_path=None):
    """
    处理单张静态图像。
    mode: 'blur' 或 'pixelate'
    """
    image = cv2.imread(image_path)
    if image is None:
        print(f"无法读取图像: {image_path}")
        return

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    faces = detect_faces(detector, gray)
    print(f"检测到 {len(faces)} 张人脸")

    for (x, y, w, h) in faces:
        if mode == "pixelate":
            pixelate_region(image, x, y, w, h, blocks=15)
        else:
            blur_region(image, x, y, w, h, kernel_size=51)

    cv2.imshow("Face Anonymized", image)
    if output_path:
        cv2.imwrite(output_path, image)
        print(f"已保存: {output_path}")

    cv2.waitKey(0)
    cv2.destroyAllWindows()


# ============================================================
# 5. 摄像头实时处理
# ============================================================
def process_webcam(detector, camera_index=0, mode="blur"):
    """
    实时处理摄像头画面。
    按 'q' 或 ESC 退出。
    """
    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        print(f"无法打开摄像头 {camera_index}")
        return

    # 降低缓冲区，减少实时画面的延迟感
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 2)

    prev_time = time.time()
    fps = 0.0

    while True:
        ok, frame = cap.read()
        if not ok or frame is None:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = detect_faces(detector, gray)

        for (x, y, w, h) in faces:
            # 防止越界
            x = max(0, x)
            y = max(0, y)
            w = min(w, frame.shape[1] - x)
            h = min(h, frame.shape[0] - y)
            if w <= 0 or h <= 0:
                continue

            if mode == "pixelate":
                pixelate_region(frame, x, y, w, h, blocks=12)
            else:
                blur_region(frame, x, y, w, h, kernel_size=51)

        # 计算并显示 FPS
        now = time.time()
        fps = 1.0 / (now - prev_time + 1e-9)
        prev_time = now
        cv2.putText(frame, f"FPS: {fps:.1f}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

        cv2.imshow("Face Anonymizer - Webcam", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q') or key == 27:  # q 或 ESC
            break

    cap.release()
    cv2.destroyAllWindows()


# ============================================================
# 6. 入口
# ============================================================
if __name__ == "__main__":
    # 加载检测器
    detector = load_detector()

    # 通过命令行参数选择模式：
    #   python face_anonymize.py image  your_image.jpg  [blur|pixelate]
    #   python face_anonymize.py webcam                [blur|pixelate]
    if len(sys.argv) < 2:
        print("用法:")
        print("  静态图像: python face_anonymize.py image <图片路径> [blur|pixelate]")
        print("  摄像头  : python face_anonymize.py webcam [blur|pixelate]")
        sys.exit(1)

    run_mode = sys.argv[1].lower()

    if run_mode == "image":
        if len(sys.argv) < 3:
            print("请提供图片路径")
            sys.exit(1)
        path = sys.argv[2]
        effect = sys.argv[3] if len(sys.argv) > 3 else "blur"
        process_image(detector, path, mode=effect, output_path="output_anonymized.jpg")

    elif run_mode == "webcam":
        effect = sys.argv[2] if len(sys.argv) > 2 else "blur"
        process_webcam(detector, camera_index=0, mode=effect)

    else:
        print("未知模式:", run_mode)