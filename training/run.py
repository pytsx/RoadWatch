"""Treine ou avalie o checkpoint no teste reservado."""
import argparse
import json
from pathlib import Path

DEFAULT_DATA = Path("datasets/roadwatch/dataset.yaml")
DEFAULT_WEIGHTS = Path("runs/train/weights/best.pt")
DEFAULT_DEVICE = "cpu"
DEFAULT_THREADS = 4
DEFAULT_EPOCHS = 15
DEFAULT_BATCH = 8
IMAGE_SIZE = 320
TRAIN_SEED = 42
WORKERS = 0
SAVE_PLOTS = True
RUNS_DIRECTORY = Path("runs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["train", "test"])
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--weights", type=Path, default=DEFAULT_WEIGHTS)
    parser.add_argument("--device", default=DEFAULT_DEVICE)
    parser.add_argument("--threads", type=int, default=DEFAULT_THREADS)
    parser.add_argument("--epochs", type=int, default=DEFAULT_EPOCHS)
    parser.add_argument("--batch", type=int, default=DEFAULT_BATCH)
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
                   imgsz=args.imgsz, workers=WORKERS, plots=SAVE_PLOTS, project=str(RUNS_DIRECTORY.resolve()),
                   name=args.action)
    if args.action == "train":
        model = YOLO("yolo11n.pt")
        model.train(**options, epochs=args.epochs, seed=TRAIN_SEED)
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
