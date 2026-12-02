from pathlib import Path
from threading import Lock

from PIL import Image

from app.domain import CLASSES, Detection
from config import CONFIG


class RoadDetector:
    def __init__(self, weights: Path):
        from ultralytics import YOLO

        self.model = YOLO(str(weights), task="detect")
        if list(self.model.names.values()) != list(CLASSES.values()):
            raise ValueError("O checkpoint precisa usar as cinco classes do RoadWatch.")
        self.lock = Lock()

    def predict(
        self,
        image: Image.Image,
        confidence: float,
        image_size: int = CONFIG.inference.image_size,
    ) -> list[Detection]:
        with self.lock:
            result = self.model.predict(image, conf=confidence, imgsz=image_size, verbose=False)[0]
        return [
            Detection(label=result.names[int(class_id)], confidence=score, box=tuple(coords))
            for coords, score, class_id in zip(
                result.boxes.xyxyn.cpu().tolist(),
                result.boxes.conf.cpu().tolist(),
                result.boxes.cls.cpu().tolist(),
                strict=True,
            )
        ]
