"""Adapter de leitura COCO para a representação intermediária RoadWatch."""

import json
from pathlib import Path
from zipfile import ZipFile

from app.domain import CLASSES
from config.coco import COCOConfig
from training.coco.types import CocoDataset
from training.shared.adapter import DatasetAdapter
from training.shared.geometry import normalize_box
from training.shared.types import DatasetImage, ImageId, NormalizedBox


class COCOAdapter(DatasetAdapter):
    """Adapta os arquivos COCO compactados à interface compartilhada.

    O JSON é lido do ZIP de anotações durante ``load``. O ZIP de imagens fica
    aberto para leituras sob demanda e é liberado por ``close``.
    """

    def __init__(self, settings: COCOConfig) -> None:
        """Guarda a configuração e inicializa os índices locais do dataset."""
        self.settings = settings
        self._images: dict[int, DatasetImage] = {}
        self._excluded_ids: set[int] = set()
        self._image_archive: ZipFile | None = None

    def load(self) -> list[DatasetImage]:
        """Converte imagens e anotações COCO para a representação compartilhada.

        Categorias não mapeadas são ignoradas. Uma imagem é excluída se possuir
        anotação crowd ou qualquer caixa inválida. As caixas COCO XYWH viram
        XYXY antes da normalização.
        """
        # O arquivo de anotações é necessário apenas durante esta leitura.
        with ZipFile(self.settings.annotations_archive) as archive:
            payload = json.loads(archive.read(self.settings.annotations_member))
        coco = CocoDataset.from_json(payload)
        # Índice por ID evita percorrer todas as imagens para cada anotação.
        source_images = {image.id: image for image in coco.images}
        class_ids = {category_id: index for index, category_id in enumerate(CLASSES)}
        labels: dict[int, list[NormalizedBox]] = {}

        # Agrupa caixas por imagem e registra IDs que invalidam a imagem inteira.
        for annotation in coco.annotations:
            class_id = class_ids.get(annotation.category_id)
            if class_id is None:
                continue
            if annotation.iscrowd:
                self._excluded_ids.add(annotation.image_id)
                continue
            image = source_images[annotation.image_id]
            x, y, width, height = annotation.bbox
            try:
                box = normalize_box(
                    class_id, x, y, x + width, y + height, image.width, image.height
                )
            except ValueError:
                self._excluded_ids.add(annotation.image_id)
                continue
            labels.setdefault(image.id, []).append(box)

        self._images = {
            image.id: DatasetImage(
                id=image.id,
                filename=Path(image.file_name).name,
                width=image.width,
                height=image.height,
                labels=labels.get(image.id, []),
                source=image.flickr_url,
            )
            for image in coco.images
            if image.id not in self._excluded_ids
        }
        self.close()
        self._image_archive = ZipFile(self.settings.images_archive)
        return list(self._images.values())

    def read_image(self, image_id: ImageId) -> bytes:
        """Lê os bytes originais da imagem identificada pelo ID normalizado."""
        if self._image_archive is None:
            raise RuntimeError("O adapter COCO precisa ser carregado antes da leitura de imagens.")
        image = self._images[int(image_id)]
        return self._image_archive.read(
            f"{self.settings.images_member_prefix}/{image.filename}"
        )

    def class_names(self) -> list[str]:
        """Retorna os nomes de classe na ordem dos IDs RoadWatch."""
        return list(CLASSES.values())

    def close(self) -> None:
        """Fecha o ZIP de imagens e limpa a referência para encerramento seguro."""
        if self._image_archive is not None:
            self._image_archive.close()
            self._image_archive = None
