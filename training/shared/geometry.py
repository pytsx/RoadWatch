"""Geometria comum para caixas de qualquer formato de origem."""

import math

from training.shared.types import NormalizedBox


def normalize_box(
    class_id: int,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    image_width: int,
    image_height: int,
) -> NormalizedBox:
    """Recorta uma caixa XYXY aos limites da imagem e converte-a para YOLO.

    `class_id` é o índice contíguo da classe usado no arquivo de labels; as
    coordenadas de entrada estão em pixels e as dimensões são em pixels.
    Coordenadas inválidas ou uma caixa sem área após o recorte são rejeitadas.
    """
    if image_width < 1 or image_height < 1:
        raise ValueError("As dimensões da imagem devem ser positivas.")
    coordinates = (x1, y1, x2, y2)
    if not all(math.isfinite(value) for value in coordinates):
        raise ValueError("As coordenadas da caixa devem ser finitas.")

    # Limita cada canto à área visível da imagem antes de normalizar.
    left, top = max(0.0, x1), max(0.0, y1)
    right, bottom = min(float(image_width), x2), min(float(image_height), y2)
    if right <= left or bottom <= top:
        raise ValueError("A caixa não possui área positiva após o recorte.")

    return NormalizedBox(
        class_id=class_id,
        center_x=(left + right) / (2 * image_width),
        center_y=(top + bottom) / (2 * image_height),
        width=(right - left) / image_width,
        height=(bottom - top) / image_height,
    )
