import io
import math
import time
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import FastAPI, File, HTTPException, Query, Request, UploadFile
from fastapi.staticfiles import StaticFiles
from PIL import Image, UnidentifiedImageError

from app.cameras import router as cameras_router
from app.domain import summarize
from app.model import RoadDetector
from config import CONFIG


@asynccontextmanager
async def lifespan(app: FastAPI):
    weights = CONFIG.app.weights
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
    limit: Annotated[int, Query(ge=1, le=CONFIG.inference.max_alert_limit)] = CONFIG.inference.alert_limit,
    confidence: Annotated[float, Query(gt=0, le=1)] = CONFIG.inference.confidence,
):
    if left >= right or top >= bottom:
        raise HTTPException(422, "A zona deve ter largura e altura positivas.")
    detector = request.app.state.detector
    if detector is None:
        raise HTTPException(503, "Treine o modelo e reinicie o servidor com o best.pt.")

    data = file.file.read(CONFIG.inference.max_upload_bytes + 1)
    if len(data) > CONFIG.inference.max_upload_bytes:
        raise HTTPException(413, "A imagem pode ter até 8 MiB.")
    try:
        with Image.open(io.BytesIO(data), formats=["JPEG", "PNG", "WEBP"]) as source:
            if source.width * source.height > CONFIG.inference.max_image_pixels:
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
        image_size=CONFIG.inference.image_size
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


app.mount(
    "/",
    StaticFiles(
        directory=(CONFIG.app.frontend_dist
                   if (CONFIG.app.frontend_dist / "index.html").is_file()
                   else CONFIG.app.static_directory),
        html=True,
    ),
    name="web",
)
