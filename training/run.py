"""Treine ou avalie o checkpoint no teste reservado."""
import argparse
import json
from pathlib import Path

from app.settings import IMAGE_SIZE


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["train", "test"])
    parser.add_argument("--data", type=Path, default=Path("datasets/roadwatch/dataset.yaml"))
    parser.add_argument("--weights", type=Path, default=Path("runs/train/weights/best.pt"))
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--epochs", type=int, default=15)
    parser.add_argument("--batch", type=int, default=8)
    parser.add_argument("--imgsz", type=int, default=IMAGE_SIZE)
    args = parser.parse_args()
    if not args.data.is_file():
        parser.error(f"Dataset ausente: {args.data}. Execute training.prepare.")
    if args.action == "test" and not args.weights.is_file():
        parser.error(f"Checkpoint ausente: {args.weights}. Execute o treino.")
    import torch
    from ultralytics import YOLO

    if args.threads < 1:
        parser.error("--threads exige um inteiro positivo")
    torch.set_num_threads(args.threads)

    options = dict(data=str(args.data.resolve()), device=args.device, batch=args.batch,
                   imgsz=args.imgsz, workers=0, plots=True, project=str(Path("runs").resolve()),
                   name=args.action)
    if args.action == "train":
        model = YOLO("yolo11n.pt")
        model.train(**options, epochs=args.epochs, seed=42)
        print(f"Checkpoint: {model.trainer.best}")
    else:
        metrics = YOLO(str(args.weights)).val(**options, split="test")
        values = {"precision": float(metrics.box.mp), "recall": float(metrics.box.mr),
                  "mAP50": float(metrics.box.map50), "mAP50-95": float(metrics.box.map)}
        report = Path(metrics.save_dir) / "test_metrics.json"
        report.write_text(json.dumps(values, indent=2), encoding="utf-8")
        print(report)


if __name__ == "__main__":
    main()
