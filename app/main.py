import io
import math
import os
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, File, HTTPException, Query, Request, UploadFile
from fastapi.staticfiles import StaticFiles
from PIL import Image, UnidentifiedImageError

from app.cameras import router as cameras_router
from app.domain import summarize
from app.model import RoadDetector

ANALYSIS_IMAGE_SIZE = 640
MAX_BYTES = 8 * 1024 * 1024
MAX_PIXELS = 16_000_000
DEFAULT_WEIGHTS = Path(__file__).resolve().parents[1] / "runs/train/weights/best.pt"


@asynccontextmanager
async def lifespan(app: FastAPI):
    weights = Path(os.getenv("ROADWATCH_WEIGHTS", str(DEFAULT_WEIGHTS)))
    app.state.detector = RoadDetector(weights) if weights.is_file() else None
    yield


app = FastAPI(title="RoadWatch", lifespan=lifespan)


app.include_router(cameras_router)


@app.get("/api/health")
def health(request: Request):
    return {"model_ready": request.app.state.detector is not None}


Coordinate = Annotated[float, Query(ge=0, le=1)]


@app.post("/api/analyze")
def analyze(
    request: Request,
    file: Annotated[UploadFile, File()],
    left: Coordinate = 0,
    top: Coordinate = 0,
    right: Coordinate = 1,
    bottom: Coordinate = 1,
    limit: Annotated[int, Query(ge=1, le=300)] = 5,
    confidence: Annotated[float, Query(gt=0, le=1)] = 0.35,
):
    if left >= right or top >= bottom:
        raise HTTPException(422, "A zona deve ter largura e altura positivas.")
    detector = request.app.state.detector
    if detector is None:
        raise HTTPException(503, "Treine o modelo e reinicie o servidor com o best.pt.")
    data = file.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "A imagem pode ter até 8 MiB.")
    try:
        with Image.open(io.BytesIO(data), formats=["JPEG", "PNG", "WEBP"]) as source:
            if source.width * source.height > MAX_PIXELS:
                raise HTTPException(413, "A imagem pode ter até 16 megapixels.")
            image = source.convert("RGB")
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as exc:
        raise HTTPException(422, "Envie uma imagem JPEG, PNG ou WebP válida.") from exc
    zone = (left, top, right, bottom)
    w, h = image.size
    x, y = math.floor(left * w), math.floor(top * h)
    crop = image.crop((x, y, math.ceil(right * w), math.ceil(bottom * h)))

    start_time = time.perf_counter()

    detections = detector.predict(
        crop,
        confidence,
        image_size=ANALYSIS_IMAGE_SIZE
    )

    inference_time_ms = (time.perf_counter() - start_time) * 1000

    for detection in detections:
        x1, y1, x2, y2 = detection.box
        detection.box = (
            (x + x1 * crop.width) / w,
            (y + y1 * crop.height) / h,
            (x + x2 * crop.width) / w,
            (y + y2 * crop.height) / h
        )

    result = summarize(detections, zone, limit)

    result["inference_time_ms"] = round(inference_time_ms, 2)
    result["image_width"] = w
    result["image_height"] = h
    result["confidence_threshold"] = confidence
    result["alert_limit"] = limit

    return result


FRONTEND_DIST = Path(__file__).resolve().parents[1] / "frontend" / "dist"
STATIC_DIR = FRONTEND_DIST if (FRONTEND_DIST / "index.html").is_file() else Path(__file__).with_name("static")
app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="web")
