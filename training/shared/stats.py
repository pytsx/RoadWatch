"""Estatísticas comuns dos splits e classes."""

from training.shared.types import ClassStats, DatasetImage, SelectedImage, SplitStats


def build_split_stats(
    images: list[SelectedImage],
    class_names: list[str],
    image_size: int | None,
) -> SplitStats:
    """Conta imagens, caixas e classes e calcula buckets opcionais de área.

    Uma classe incrementa `images` uma vez por imagem, mesmo que existam várias
    caixas dessa classe na mesma imagem. `boxes` conta todas as caixas. Quando
    `image_size` é informado, a área original é escalada para o tamanho de treino
    antes de ser classificada como small (<32²), medium (<96²) ou large.
    """
    # Cada objeto mantém o total por classe sem depender de dicionários anônimos.
    classes = [ClassStats(name) for name in class_names]
    # Imagens sem caixas no escopo do detector contam como negativos.
    positive_images = 0
    negative_images = 0
    # Os três buckets também são inicializados quando um split não possui caixas.
    size_counts = {name: 0 for name in ("small", "medium", "large")}

    for selected in images:
        image: DatasetImage = selected.image
        if image.labels:
            positive_images += 1
        else:
            negative_images += 1
        # Usa IDs distintos para contar imagens por classe, não caixas por classe.
        for class_id in {box.class_id for box in image.labels}:
            classes[class_id].images += 1
        for box in image.labels:
            classes[box.class_id].boxes += 1
            if image_size is not None:
                # O detector ajusta a maior dimensão a image_size, preservando proporção.
                scale = image_size / max(image.width, image.height)
                area = box.width * image.width * box.height * image.height * scale**2
                size_counts[
                    "small" if area < 32**2 else "medium" if area < 96**2 else "large"
                ] += 1

    return SplitStats(
        total=len(images),
        positive_images=positive_images,
        negative_images=negative_images,
        classes=classes,
        sizes=size_counts if image_size is not None else None,
    )
