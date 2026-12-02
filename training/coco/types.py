"""Representações tipadas dos documentos JSON do provedor COCO."""

from dataclasses import dataclass
from typing import Any, Mapping

@dataclass(frozen=True)
class CocoImage:
    """Campos de imagem COCO necessários à conversão RoadWatch.

    Attributes:
        id: Identificador inteiro usado pelas anotações COCO.
        file_name: Nome registrado no JSON de origem.
        width: Largura original em pixels.
        height: Altura original em pixels.
        flickr_url: URL de origem opcional gravada no manifesto.
    """

    id: int
    file_name: str
    width: int
    height: int
    flickr_url: str | None = None

    @classmethod
    def from_json(cls, value: Mapping[str, Any]) -> "CocoImage":
        """Converte um objeto `images[]` do JSON COCO para campos tipados."""
        flickr_url = value.get("flickr_url")
        return cls(
            id=int(value["id"]),
            file_name=str(value["file_name"]),
            width=int(value["width"]),
            height=int(value["height"]),
            flickr_url=str(flickr_url) if flickr_url is not None else None,
        )


@dataclass(frozen=True)
class CocoAnnotation:
    """Anotação COCO preservando a caixa original no formato XYWH.

    Attributes:
        image_id: ID da imagem associada.
        category_id: ID COCO da categoria, antes de remapear para RoadWatch.
        iscrowd: Marca caixas crowd, que fazem a imagem ser excluída.
        bbox: Tupla `(x, y, width, height)` em pixels da imagem original.
    """

    image_id: int
    category_id: int
    iscrowd: bool
    bbox: tuple[float, float, float, float]

    @classmethod
    def from_json(cls, value: Mapping[str, Any]) -> "CocoAnnotation":
        """Converte e valida o array bbox de um objeto `annotations[]`."""
        coordinates = tuple(float(coordinate) for coordinate in value["bbox"])
        if len(coordinates) != 4:
            raise ValueError("Uma anotação COCO deve conter quatro coordenadas de caixa.")
        return cls(
            image_id=int(value["image_id"]),
            category_id=int(value["category_id"]),
            iscrowd=bool(value["iscrowd"]),
            bbox=(coordinates[0], coordinates[1], coordinates[2], coordinates[3]),
        )


@dataclass(frozen=True)
class CocoDataset:
    """Coleção tipada das imagens e anotações da partição COCO carregada.

    Attributes:
        images: Registros de imagem referenciáveis por annotation.image_id.
        annotations: Caixas e categorias extraídas do JSON COCO.
    """

    images: tuple[CocoImage, ...]
    annotations: tuple[CocoAnnotation, ...]

    @classmethod
    def from_json(cls, value: Mapping[str, Any]) -> "CocoDataset":
        """Converte as listas `images` e `annotations` de um documento COCO."""
        return cls(
            images=tuple(CocoImage.from_json(image) for image in value["images"]),
            annotations=tuple(
                CocoAnnotation.from_json(annotation)
                for annotation in value["annotations"]
            ),
        )



