"""Seleção COCO com quota de negativos e cobertura mínima das classes."""

import random

from training.shared.sampling import SamplingContext
from training.shared.types import DatasetImage, DatasetSettings, DatasetSplit, SelectedImage


class COCOSampling:
    """Distribui imagens COCO de forma reproduzível entre as partições.

    Cada partição reserva 10% da quota para imagens sem rótulos e exige pelo
    menos um exemplo de cada classe configurada.
    """

    def select(
        self,
        images: list[DatasetImage],
        settings: DatasetSettings,
        context: SamplingContext,
    ) -> list[DatasetSplit]:
        """Seleciona imagens únicas e constrói os splits na ordem configurada.

        Args:
            images: Candidatas já convertidas pelo adapter.
            settings: Seed, nomes e capacidades das partições.
            context: Validador de imagens e deduplicador compartilhado.

        Returns:
            Partições preenchidas com imagens aceitas pelo contexto.

        Raises:
            ValueError: Se uma classe faltar ou não houver imagens suficientes.
        """
        # Ordenar antes do embaralhamento garante uma seed reproduzível.
        randomizer = random.Random(settings.seed)
        candidates = sorted(images, key=lambda image: image.id)
        randomizer.shuffle(candidates)
        positives = [image for image in candidates if image.labels]
        negatives = [image for image in candidates if not image.labels]
        selected_splits: list[DatasetSplit] = []

        for split, size in zip(settings.split_names, settings.split_sizes, strict=True):
            # A divisão inteira mantém a capacidade total exatamente igual ao alvo.
            selected = self._take(positives, size - size // 10, context, split)
            selected.extend(self._take(negatives, size // 10, context, split))
            # IDs em conjunto contam cobertura por classe, não número de caixas.
            class_ids = {box.class_id for item in selected for box in item.image.labels}
            missing = [name for index, name in enumerate(context.adapter.class_names())
                       if index not in class_ids]
            if missing:
                raise ValueError(f"{split} sem exemplos de {missing}.")
            selected_splits.append(DatasetSplit(split, selected))

        return selected_splits

    @staticmethod
    def _take(
        pool: list[DatasetImage],
        quota: int,
        context: SamplingContext,
        split: str,
    ) -> list[SelectedImage]:
        """Retira candidatos até preencher a quota, ignorando os rejeitados.

        O pool é consumido com ``pop`` para que uma imagem não seja reutilizada
        em outra partição.
        """
        selected: list[SelectedImage] = []
        while pool and len(selected) < quota:
            image = pool.pop()
            accepted = context.select(image)
            if accepted is not None:
                selected.append(accepted)
        if len(selected) != quota:
            raise ValueError(
                f"Imagens únicas insuficientes para {split}. "
                "Reduza os tamanhos configurados."
            )
        return selected
