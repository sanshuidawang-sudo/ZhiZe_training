"""使用 YOLO26 在 Brain Tumor 数据集上训练目标检测模型。"""

from __future__ import annotations

import argparse
import os
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

# 让 Ultralytics 的设置文件保存在项目目录内，避免写入用户配置目录失败。
os.environ.setdefault("YOLO_CONFIG_DIR", str(ROOT / ".ultralytics"))

from ultralytics import YOLO  # noqa: E402


def resolve_from_project(value: str) -> Path:
    """把命令行中的相对路径解释为相对项目根目录。"""
    path = Path(value)
    return path if path.is_absolute() else ROOT / path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="训练 Brain Tumor 检测模型")
    parser.add_argument(
        "--model",
        default="weights/yolo26n.pt",
        help="初始权重路径（默认：weights/yolo26n.pt）",
    )
    parser.add_argument(
        "--data",
        default="configs/brain-tumor.yaml",
        help="数据集 YAML 路径",
    )
    parser.add_argument("--epochs", type=int, default=50, help="训练轮数")
    parser.add_argument("--imgsz", type=int, default=640, help="输入图片尺寸")
    parser.add_argument("--batch", type=int, default=16, help="每批图片数量")
    parser.add_argument(
        "--device",
        default="0",
        help="GPU 编号；使用 CPU 时填写 cpu",
    )
    parser.add_argument("--workers", type=int, default=4, help="数据加载线程数")
    parser.add_argument("--seed", type=int, default=42, help="随机种子")
    parser.add_argument(
        "--name",
        default="yolo26n_brain_tumor",
        help="本次实验名称",
    )
    parser.add_argument(
        "--exist_ok",
        action="store_true",
        help="允许复用同名实验目录",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    model_path = resolve_from_project(args.model)
    data_path = resolve_from_project(args.data)

    if not model_path.is_file():
        raise FileNotFoundError(f"找不到初始权重：{model_path}")
    if not data_path.is_file():
        raise FileNotFoundError(f"找不到数据集配置：{data_path}")

    model = YOLO(str(model_path))
    model.train(
        data=str(data_path),
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        device=args.device,
        workers=args.workers,
        seed=args.seed,
        project=str(ROOT / "runs" / "brain_tumor"),
        name=args.name,
        exist_ok=args.exist_ok,
        pretrained=True,
        amp=True,
    )

    save_dir = getattr(model.trainer, "save_dir", None)
    if save_dir is not None:
        print(f"\n训练完成，输出目录：{save_dir}")
        print(f"最佳权重：{Path(save_dir) / 'weights' / 'best.pt'}")


if __name__ == "__main__":
    main()
