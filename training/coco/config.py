"""Validação da configuração e montagem das opções de treino COCO."""

from typing import Literal

from config import CONFIG
from config.coco import COCO, COCOConfig
from training.shared.config import build_training_options
from training.shared.types import TrainingOptions


def safe_config(action: Literal["train", "test"]) -> tuple[COCOConfig, TrainingOptions]:
    """Retorna a configuração COCO e opções de treino já validadas.

    Args:
        action: Define se as opções serão montadas para treino ou avaliação.

    Returns:
        O singleton COCO e as opções compartilhadas do modelo.

    Raises:
        ValueError: Se faltarem nomes do experimento ou valores forem inválidos.
    """
    # A configuração geral fornece parâmetros comuns, como dispositivo e workers.
    training = CONFIG.training
    settings = COCO
    if not settings.run_name or not settings.base_model:
        raise ValueError("run_name e base_model devem estar configurados para COCO.")
    options = build_training_options(
        action=action,
        training=training,
        data=settings.data,
        weights=settings.weights,
        runs_directory=settings.runs_directory,
        image_size=settings.image_size,
        epochs=settings.epochs,
        seed=settings.seed,
        train_run_name=settings.run_name,
        test_run_name="test",
    )
    return settings, options


def safe_dataset_config(settings: COCOConfig = COCO) -> COCOConfig:
    """Valida entradas e opções do dataset antes de iniciar a preparação.

    Args:
        settings: Configuração COCO; usa o singleton global por padrão.

    Returns:
        A mesma configuração, pronta para ser consumida pelo pipeline.

    Raises:
        FileNotFoundError: Se o arquivo ZIP de anotações ou imagens não existir.
        FileExistsError: Se o diretório de saída já existir.
        ValueError: Se partições, tamanhos, seed ou caminhos internos forem inválidos.
    """
    """Valida arquivos de entrada e parâmetros antes de preparar o COCO."""
    for label, path in (
        ("anotações", settings.annotations_archive),
        ("imagens", settings.images_archive),
    ):
        if not path.is_file():
            raise FileNotFoundError(f"Arquivo de {label} ausente: {path}")
    if settings.output.exists():
        raise FileExistsError(f"O destino já existe: {settings.output}")
    if settings.split_names != ("train", "val", "test"):
        raise ValueError("As divisões COCO devem ser train, val e test, nessa ordem.")
    if len(settings.split_sizes) != len(settings.split_names):
        raise ValueError("Cada divisão precisa ter um tamanho configurado.")
    if any(type(size) is not int or size < 1 for size in settings.split_sizes):
        raise ValueError("Os tamanhos das divisões devem ser positivos.")
    if type(settings.seed) is not int or settings.seed < 0:
        raise ValueError("A seed do dataset não pode ser negativa.")
    if not settings.annotations_member or not settings.images_member_prefix or not settings.source_name:
        raise ValueError("Os nomes internos e a fonte do COCO devem estar configurados.")
    return settings
