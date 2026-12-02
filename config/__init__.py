"""Singleton de configuração do projeto."""

import os
from pathlib import Path

from config.coco import COCO
from config.miotcd import MIOTCD
from config.types import AppConfig, Config, InferenceConfig, TrainingConfig

PROJECT_ROOT = Path(__file__).resolve().parents[1]


DEFAULT_WEIGHTS = Path(os.getenv(
    "ROADWATCH_WEIGHTS", str(MIOTCD.weights)
))

CONFIG = Config(
    training=TrainingConfig(
        device="cpu",
        threads=4,
        batch=8,
        workers=0,
        save_plots=True,
    ),
    inference=InferenceConfig(
        image_size=640,
        confidence=0.35,
        alert_limit=5,
        max_alert_limit=300,
        max_upload_bytes=8 * 1024 * 1024,
        max_image_pixels=16_000_000,
    ),
    app=AppConfig(
        weights=DEFAULT_WEIGHTS,
        frontend_dist=PROJECT_ROOT / "frontend" / "dist",
        static_directory=PROJECT_ROOT / "app" / "static",
    ),
)
