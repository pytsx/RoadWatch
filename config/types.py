
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

@dataclass(frozen=True)
class TrainingConfig:
    device: Literal["cpu", "cuda"]
    threads: int
    batch: int
    workers: int
    save_plots: bool

@dataclass(frozen=True)
class InferenceConfig:
    image_size: int
    confidence: float
    alert_limit: int
    max_alert_limit: int
    max_upload_bytes: int
    max_image_pixels: int

@dataclass(frozen=True)
class AppConfig:
    weights: Path
    frontend_dist: Path
    static_directory: Path


@dataclass(frozen=True)
class Config:
    training: TrainingConfig
    inference: InferenceConfig
    app: AppConfig
