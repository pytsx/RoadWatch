"""Contrato e contexto compartilhado para estratégias de amostragem por fonte."""

from typing import Protocol

from training.shared.adapter import DatasetAdapter
from training.shared.registry import ImageRegistry
from training.shared.types import DatasetImage, DatasetSettings, DatasetSplit, SelectedImage


class SamplingStrategy(Protocol):
    """Interface que define como candidatos são distribuídos entre os splits."""

    def select(
        self,
        images: list[DatasetImage],
        settings: DatasetSettings,
        context: "SamplingContext",
    ) -> list[DatasetSplit]:
        """Seleciona imagens únicas na ordem especificada pela configuração.

        Cada provedor implementa aqui suas regras, como quota de negativos no
        COCO ou mínimo configurável por classe no MIO-TCD.
        """
        ...


class SamplingContext:
    """Centraliza leitura e deduplicação compartilhadas pelos samplers."""

    def __init__(self, adapter: DatasetAdapter, registry: ImageRegistry) -> None:
        """Armazena a fonte de bytes e o registro comum aos três splits.

        Args:
            adapter: Fonte capaz de ler uma imagem a partir do ID normalizado.
            registry: Controle global dos hashes já aceitos.
        """
        self.adapter = adapter
        self.registry = registry

    def select(self, image: DatasetImage) -> SelectedImage | None:
        """Carrega uma imagem e devolve None se for ilegível ou duplicada.

        Quando aceita, o conteúdo em bytes e o hash são mantidos juntos para
        evitar reler a imagem quando o writer materializar o split.
        """
        try:
            content = self.adapter.read_image(image.id)
        except (OSError, ValueError):
            self.adapter.record_exclusion("invalid_image")
            return None

        digest = self.registry.register(content)
        if digest is None:
            self.adapter.record_exclusion("duplicate_sha256")
            return None
        return SelectedImage(image=image, content=content, sha256=digest)
