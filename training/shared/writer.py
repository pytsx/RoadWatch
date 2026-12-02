"""Escrita compartilhada do formato YOLO."""

from pathlib import Path
from typing import Iterable

from training.shared.types import DatasetManifestEntry, NormalizedBox, SelectedImage


def write_labels(path: Path, boxes: Iterable[NormalizedBox]) -> None:
    """Grava caixas YOLO, uma por linha, e termina labels não vazios com newline."""
    content = "\n".join(box.yolo_line() for box in boxes)
    if content:
        content += "\n"
    path.write_text(content, encoding="utf-8")


def write_selected_image(
    split: str,
    image_directory: Path,
    label_directory: Path,
    selected: SelectedImage,
    *,
    include_image_details: bool,
) -> DatasetManifestEntry:
    """Grava bytes e labels de uma imagem e retorna a linha do manifesto.

    `image_directory` e `label_directory` já devem existir. Dimensões e número
    de objetos são anexados ao manifesto apenas quando o provedor os solicita.
    """
    image = selected.image
    # O nome da imagem também determina o nome do arquivo de labels `.txt`.
    (image_directory / image.filename).write_bytes(selected.content)
    write_labels(label_directory / Path(image.filename).with_suffix(".txt"), image.labels)
    return DatasetManifestEntry(
        split=split,
        id=image.id,
        image=image.filename,
        sha256=selected.sha256,
        source=image.source,
        width=image.width if include_image_details else None,
        height=image.height if include_image_details else None,
        objects=len(image.labels) if include_image_details else None,
    )
