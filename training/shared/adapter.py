"""Contrato para adaptar uma fonte à representação comum RoadWatch."""

from abc import ABC, abstractmethod

from training.shared.types import DatasetImage, ImageId


class DatasetAdapter(ABC):
    """Converte uma fonte específica para imagens no contrato RoadWatch.

    Subclasses leem o formato original (por exemplo COCO JSON ou MIO-TCD CSV)
    e devolvem IDs, metadados e caixas que o restante do pipeline entende.
    """

    @abstractmethod
    def load(self) -> list[DatasetImage]:
        """Converte metadados e anotações da fonte em registros comuns.

        O adapter pode manter a leitura dos bytes preguiçosa; neste caso,
        `read_image` será chamado mais tarde pelo contexto de amostragem.
        """

    @abstractmethod
    def read_image(self, image_id: ImageId) -> bytes:
        """Lê os bytes originais de uma imagem usando seu ID normalizado."""

    @abstractmethod
    def class_names(self) -> list[str]:
        """Devolve nomes na ordem correspondente a `NormalizedBox.class_id`."""

    @property
    def excluded_counts(self) -> dict[str, int]:
        """Contagens de itens rejeitados, quando a fonte as disponibiliza.

        A implementação base não mantém estatísticas de exclusão. Um adapter
        pode substituir a propriedade para adicionar seus próprios motivos.
        """
        return {}

    def record_exclusion(self, reason: str) -> None:
        """Registra uma rejeição descoberta durante a leitura para amostragem.

        A implementação padrão é vazia porque nem todo pipeline inclui essas
        contagens no relatório final.
        """

    def close(self) -> None:
        """Libera arquivos ou handles abertos por `load`; o padrão nada mantém."""
