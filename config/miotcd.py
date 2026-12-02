"""Configuração exclusiva da nova fonte de dados RoadWatch."""
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Ordem exigida pelo detector e pela interface existentes.
CLASS_NAMES = ("bicicleta", "carro", "motocicleta", "ônibus", "caminhão")
CLASS_MAP = {
    "bicycle": 0,
    "car": 1,
    "motorcycle": 2,
    "bus": 3,
    "articulated truck": 4,
    "single unit truck": 4,
    "pickup truck": 1,  # veículos leves, decisão de taxonomia
    "work van": 1,
}
IGNORE_CLASSES = frozenset({"pedestrian"})
AMBIGUOUS_CLASSES = frozenset({"motorized vehicle", "non motorized vehicle"})


@dataclass(frozen=True)
class MIOTCDConfig:
    raw: Path = Path("C:/Users/pytsx/Downloads/MIO-TCD-Localization/MIO-TCD-Localization")
    output: Path = ROOT / "datasets/roadwatch_miotcd_v2"
    split_names: tuple[str, ...] = ("train", "val", "test")
    split_sizes: tuple[int, ...] = (1000, 300, 300)
    min_class_images: tuple[int, ...] = (20, 5, 5)
    seed: int = 42
    runs_directory: Path = ROOT / "runs/miotcd"
    run_name: str = "train_v2"
    base_model: str = "yolo11n.pt"
    epochs: int = 20
    image_size: int = 640

    @property
    def data(self) -> Path:
        return self.output / "dataset.yaml"

    @property
    def weights(self) -> Path:
        return self.runs_directory / self.run_name / "weights/best.pt"


MIOTCD = MIOTCDConfig()
