"""Amostragem MIO-TCD que reserva primeiro exemplos das classes raras."""

import random

from config.miotcd import MIOTCD, MIOTCDConfig
from training.shared.sampling import SamplingContext
from training.shared.types import DatasetImage, DatasetSettings, DatasetSplit, SelectedImage


class MIOTCDSampling:
    """Seleciona partições priorizando classes raras e evitando vazamento.

    Reserva primeiro os mínimos por classe para teste, validação e treino e
    depois preenche as quotas. IDs e hashes já considerados não são reutilizados.
    """

    def __init__(self, settings: MIOTCDConfig = MIOTCD) -> None:
        """Guarda os mínimos por classe definidos para cada partição."""
        self.settings = settings

    def select(
        self,
        images: list[DatasetImage],
        settings: DatasetSettings,
        context: SamplingContext,
    ) -> list[DatasetSplit]:
        """Cria partições determinísticas respeitando quotas e mínimos por classe.

        Args:
            images: Imagens elegíveis fornecidas pelo adapter.
            settings: Seed, ordem e tamanho das partições.
            context: Validador de bytes e deduplicador global por SHA-256.

        Returns:
            Partições na ordem configurada, sem reutilizar IDs.

        Raises:
            ValueError: Se faltarem exemplos mínimos ou imagens elegíveis.
        """
        # Estabiliza a entrada antes de aplicar a seed para obter resultado repetível.
        order = sorted(images, key=lambda image: str(image.id))
        random.Random(settings.seed).shuffle(order)
        class_count = len(context.adapter.class_names())
        by_class = {
            class_id: [image for image in order
                       if any(box.class_id == class_id for box in image.labels)]
            for class_id in range(class_count)
        }
        # Reservar primeiro as classes com menos candidatos reduz a falta de cobertura.
        class_order = sorted(by_class, key=lambda class_id: len(by_class[class_id]))
        selected: dict[str, list[SelectedImage]] = {
            split: [] for split in settings.split_names
        }
        class_counts = {
            split: [0] * class_count for split in settings.split_names
        }
        # IDs rejeitados também são marcados para não serem reavaliados em outro split.
        considered_ids: set[str | int] = set()
        split_plan = dict(zip(
            settings.split_names,
            zip(settings.split_sizes, self.settings.min_class_images, strict=True),
            strict=True,
        ))

        # Holdouts são reservados antes do treino para evitar vazamento entre partições.
        for split in ("test", "val", "train"):
            size, minimum = split_plan[split]
            for class_id in class_order:
                for image in by_class[class_id]:
                    if class_counts[split][class_id] >= minimum:
                        break
                    if len(selected[split]) >= size or image.id in considered_ids:
                        continue
                    considered_ids.add(image.id)
                    accepted = context.select(image)
                    if accepted is None:
                        continue
                    self._add(accepted, selected[split], class_counts[split])
                if class_counts[split][class_id] < minimum:
                    class_name = context.adapter.class_names()[class_id]
                    raise ValueError(
                        f"{split}: exemplos insuficientes de {class_name} "
                        f"(mínimo {minimum})."
                    )

        for split in ("test", "val", "train"):
            size, _ = split_plan[split]
            for image in order:
                if len(selected[split]) >= size:
                    break
                if image.id in considered_ids:
                    continue
                considered_ids.add(image.id)
                accepted = context.select(image)
                if accepted is not None:
                    self._add(accepted, selected[split], class_counts[split])
            if len(selected[split]) != size:
                raise ValueError(f"{split}: imagens elegíveis insuficientes para {size}.")

        return [DatasetSplit(split, selected[split]) for split in settings.split_names]

    @staticmethod
    def _add(
        selected_image: SelectedImage,
        selected: list[SelectedImage],
        class_counts: list[int],
    ) -> None:
        """Adiciona uma imagem e incrementa uma vez cada classe presente nela."""
        selected.append(selected_image)
        for class_id in {box.class_id for box in selected_image.image.labels}:
            class_counts[class_id] += 1
