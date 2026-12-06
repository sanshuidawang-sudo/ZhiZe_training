"""PrivacyFace - 人脸检测与自动局部匿名化（OpenCV 5 + YuNet）"""

import os
import sys
import time

import cv2
from dotenv import load_dotenv


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)

load_dotenv(os.path.join(PROJECT_ROOT, ".env"))


def resolve_path(path):
    """相对路径按项目根目录解析"""
    if not path or os.path.isabs(path):
        return path
    return os.path.join(PROJECT_ROOT, path)


def load_detector():
    """加载 YuNet 检测器"""
    model_path = resolve_path(
        os.getenv("YUNET_MODEL_PATH", "scr/face_detection_yunet_2026may.onnx")
    )
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"找不到模型文件: {model_path}")

    return cv2.FaceDetectorYN.create(
        model_path,
        "",
        (320, 320),
        score_threshold=float(os.getenv("YUNET_SCORE_THRESHOLD", "0.9")),
        nms_threshold=float(os.getenv("YUNET_NMS_THRESHOLD", "0.3")),
        top_k=5000,
    )


def detect_faces(detector, frame):
    """YuNet 检测人脸，输入 BGR 原图，返回 (x, y, w, h) 列表"""
    h, w = frame.shape[:2]
    detector.setInputSize((w, h))          # 每帧同步输入尺寸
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


def blur_region(image, x, y, w, h, kernel_size=51):
    if kernel_size % 2 == 0:
        kernel_size += 1
    roi = image[y:y + h, x:x + w]
    if roi.size:
        image[y:y + h, x:x + w] = cv2.GaussianBlur(roi, (kernel_size, kernel_size), 0)


def pixelate_region(image, x, y, w, h, blocks=12):
    roi = image[y:y + h, x:x + w]
    if not roi.size:
        return
    h_roi, w_roi = roi.shape[:2]
    small = cv2.resize(roi, (max(1, w_roi // blocks), max(1, h_roi // blocks)))
    image[y:y + h, x:x + w] = cv2.resize(small, (w_roi, h_roi), interpolation=cv2.INTER_NEAREST)


def anonymize(image, faces, mode="blur"):
    for (x, y, w, h) in faces:
        if mode == "pixelate":
            pixelate_region(image, x, y, w, h)
        else:
            blur_region(image, x, y, w, h)
    return image


def process_image(detector, image_path, mode="blur", output_path=None):
    image = cv2.imread(image_path)
    if image is None:
        print(f"无法读取图像: {image_path}")
        return

    faces = detect_faces(detector, image)
    print(f"检测到 {len(faces)} 张人脸")
    anonymize(image, faces, mode)

    if output_path:
        cv2.imwrite(output_path, image)
        print(f"已保存: {output_path}")

    cv2.imshow("PrivacyFace - Image", image)
    cv2.waitKey(0)
    cv2.destroyAllWindows()


def process_webcam(detector, camera_index=0, mode="blur"):
    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        print(f"无法打开摄像头 {camera_index}")
        return

    cap.set(cv2.CAP_PROP_BUFFERSIZE, 2)
    prev = time.time()

    while True:
        ok, frame = cap.read()
        if not ok or frame is None:
            break

        anonymize(frame, detect_faces(detector, frame), mode)

        now = time.time()
        fps = 1.0 / (now - prev + 1e-9)
        prev = now
        cv2.putText(frame, f"FPS: {fps:.1f}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

        cv2.imshow("PrivacyFace - Webcam", frame)
        if cv2.waitKey(1) & 0xFF in (ord("q"), 27):
            break

    cap.release()
    cv2.destroyAllWindows()


def main():
    detector = load_detector()

    # 1. 如果没有任何参数，默认启动摄像头（blur 模式）
    if len(sys.argv) < 2:
        print("未检测到参数，默认启动摄像头 (模糊模式)...")
        process_webcam(detector, camera_index=0, mode="pixelate")
        return

    run_mode = sys.argv[1].lower()

    # 2. 图像处理模式
    if run_mode == "image":
        if len(sys.argv) < 3:
            print("请提供图片路径")
            return
        effect = sys.argv[3] if len(sys.argv) > 3 else "blur"
        process_image(detector, sys.argv[2], effect,
                      output_path=os.path.join(PROJECT_ROOT, "output_anonymized.jpg"))
    
    # 3. 摄像头模式（允许指定 blur 或 pixelate）
    elif run_mode == "webcam":
        effect = sys.argv[2] if len(sys.argv) > 2 else "blur"
        process_webcam(detector, mode=effect)
    
    # 4. 如果直接拖了一张图片路径进来，也自动按图片模式处理
    elif os.path.isfile(run_mode):
        effect = sys.argv[2] if len(sys.argv) > 2 else "blur"
        process_image(detector, run_mode, effect,
                      output_path=os.path.join(PROJECT_ROOT, "output_anonymized.jpg"))
    
    # 5. 其他未知参数
    else:
        print("未知模式，默认启动摄像头...")
        process_webcam(detector, camera_index=0, mode="blur")


if __name__ == "__main__":
    main()