"""Configuração exclusiva da preparação do dataset COCO para o RoadWatch."""

from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class COCOConfig:
    annotations_archive: Path = ROOT / "datasets/raw/annotations_trainval2017.zip"
    images_archive: Path = ROOT / "datasets/raw/val2017.zip"
    annotations_member: str = "annotations/instances_val2017.json"
    images_member_prefix: str = "val2017"
    output: Path = ROOT / "datasets/roadwatch"
    split_names: tuple[str, ...] = ("train", "val", "test")
    split_sizes: tuple[int, ...] = (500, 100, 100)
    seed: int = 42
    source_name: str = "COCO val2017"
    runs_directory: Path = ROOT / "runs"
    run_name: str = "train"
    base_model: str = "yolo11n.pt"
    epochs: int = 15
    image_size: int = 640

    @property
    def data(self) -> Path:
        return self.output / "dataset.yaml"

    @property
    def weights(self) -> Path:
        return self.runs_directory / self.run_name / "weights" / "best.pt"


COCO = COCOConfig()
