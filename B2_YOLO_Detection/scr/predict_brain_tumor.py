"""使用 Brain Tumor 训练权重对图片进行检测。"""

from __future__ import annotations

import argparse
import os
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("YOLO_CONFIG_DIR", str(ROOT / ".ultralytics"))

from ultralytics import YOLO  # noqa: E402


def resolve_from_project(value: str) -> Path:
    path = Path(value)
    return path if path.is_absolute() else ROOT / path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="运行 Brain Tumor 检测")
    parser.add_argument(
        "--model",
        default="runs/brain_tumor/yolo26n_brain_tumor/weights/best.pt",
        help="训练后得到的权重路径",
    )
    parser.add_argument(
        "--source",
        default="datasets/brain-tumor/images/val",
        help="待检测图片、图片目录或视频",
    )
    parser.add_argument("--conf", type=float, default=0.25, help="置信度阈值")
    parser.add_argument("--imgsz", type=int, default=640, help="推理图片尺寸")
    parser.add_argument("--device", default="0", help="GPU 编号；CPU 填 cpu")
    parser.add_argument("--name", default="yolo26n_brain_tumor", help="结果名称")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    model_path = resolve_from_project(args.model)
    source_path = resolve_from_project(args.source)

    if not model_path.is_file():
        raise FileNotFoundError(f"找不到模型权重：{model_path}")
    if not source_path.exists():
        raise FileNotFoundError(f"找不到检测来源：{source_path}")

    model = YOLO(str(model_path))
    model.predict(
        source=str(source_path),
        conf=args.conf,
        imgsz=args.imgsz,
        device=args.device,
        save=True,
        project=str(ROOT / "runs" / "brain_tumor"),
        name=args.name,
    )


if __name__ == "__main__":
    main()
