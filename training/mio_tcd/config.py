"""Validação das configurações e integração com o CONFIG existente."""
from typing import Literal
from config.miotcd import MIOTCD, MIOTCDConfig
from training.shared.config import build_training_options
from training.shared.types import TrainingOptions


def safe_dataset_config(settings: MIOTCDConfig = MIOTCD) -> MIOTCDConfig:
    """Valida diretórios, partições e limites antes de preparar o dataset.

    Args:
        settings: Configuração MIO-TCD; usa o singleton global por padrão.

    Returns:
        A configuração validada para o pipeline de preparação.

    Raises:
        FileNotFoundError: Se a pasta de origem não existir.
        FileExistsError: Se o destino já existir.
        ValueError: Se partições, quotas, mínimos ou seed forem inválidos.
    """
    if not settings.raw.is_dir():
        raise FileNotFoundError(f"Extraia o MIO-TCD Localization em {settings.raw}")
    if settings.output.exists():
        raise FileExistsError(f"O destino já existe: {settings.output}. Preserve-o ou altere output.")
    if settings.split_names != ("train", "val", "test"):
        raise ValueError("As divisões devem ser train, val, test.")
    if len(settings.split_sizes) != 3 or len(settings.min_class_images) != 3:
        raise ValueError("Configure três tamanhos e três mínimos por classe.")
    if any(n < 1 or m < 1 or m > n for n, m in zip(settings.split_sizes, settings.min_class_images, strict=True)):
        raise ValueError("Tamanhos/mínimos por classe inválidos.")
    if settings.seed < 0 or settings.image_size < 1:
        raise ValueError("Seed ou tamanho de imagem inválido.")
    return settings


def safe_config(action: Literal["train", "test"]) -> tuple[MIOTCDConfig, TrainingOptions]:
    """Monta opções comuns de treino com caminhos e parâmetros MIO-TCD.

    Args:
        action: Seleciona os valores adequados para treino ou avaliação.

    Returns:
        Configuração específica do provedor e opções compartilhadas tipadas.

    Raises:
        FileExistsError: Se o nome da execução de treino já estiver ocupado.
    """
    # Mantém dispositivo, batch, threads, workers e plots da configuração original.
    from config import CONFIG
    settings = CONFIG.training  # Parâmetros comuns, como dispositivo e workers.
    if action == "train" and (MIOTCD.runs_directory / MIOTCD.run_name).exists():
        raise FileExistsError("Treino já existente. Altere run_name em config/miotcd.py para uma nova experiência.")
    options = build_training_options(
        action=action,
        training=settings,
        data=MIOTCD.data,
        weights=MIOTCD.weights,
        runs_directory=MIOTCD.runs_directory,
        image_size=MIOTCD.image_size,
        epochs=MIOTCD.epochs,
        seed=MIOTCD.seed,
        train_run_name=MIOTCD.run_name,
        test_run_name=f"{MIOTCD.run_name}_test",
    )
    return MIOTCD, options
