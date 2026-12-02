"""Estruturas tipadas específicas das anotações MIO-TCD."""

from dataclasses import dataclass


@dataclass(frozen=True)
class MIOAnnotation:
    """Linha MIO-TCD normalizada para uso pelo adapter.

    Attributes:
        label: Nome canônico da classe lida no CSV.
        box: Coordenadas XYXY em pixels na imagem original.
    """

    label: str
    box: tuple[float, float, float, float]


