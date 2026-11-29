from pydantic import BaseModel

CLASSES = {2: "bicicleta", 3: "carro", 4: "motocicleta", 6: "ônibus", 8: "caminhão"}


class Detection(BaseModel):
    label: str
    confidence: float
    box: tuple[float, float, float, float]


def summarize(detections: list[Detection], zone: tuple[float, ...], limit: int) -> dict:
    left, top, right, bottom = zone
    counts = dict.fromkeys(CLASSES.values(), 0)
    objects = []
    for detection in detections:
        x1, _, x2, y2 = detection.box
        inside = left <= (x1 + x2) / 2 <= right and top <= y2 <= bottom
        if inside:
            counts[detection.label] += 1
        objects.append({**detection.model_dump(), "inside_zone": inside})
    total = sum(counts.values())
    return {"objects": objects, "counts": counts, "total": total, "alert": total >= limit}
