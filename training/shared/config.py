"""Lógica comum de validação e montagem de parâmetros Ultralytics."""

from pathlib import Path
from typing import Literal

from config.types import TrainingConfig
from training.shared.types import TrainingOptions


def build_training_options(
    action: Literal["train", "test"],
    training: TrainingConfig,
    *,
    data: Path,
    weights: Path,
    runs_directory: Path,
    image_size: int,
    epochs: int,
    seed: int,
    train_run_name: str,
    test_run_name: str,
) -> TrainingOptions:
    """Valida entradas comuns e monta os argumentos esperados pelo Ultralytics.

    Args:
        action: Seleciona o comportamento de treino ou avaliação.
        training: Opções globais compartilhadas, como dispositivo e batch.
        data: YAML do dataset específico do provedor.
        weights: Checkpoint do provedor, obrigatório para avaliação.
        runs_directory: Diretório no qual o Ultralytics gravará resultados.
        image_size: Lado de entrada usado pelo modelo.
        epochs: Número de épocas de treino configurado pelo provedor.
        seed: Semente usada para tornar o treino reprodutível.
        train_run_name: Nome do diretório para o treino.
        test_run_name: Nome do diretório para a avaliação.

    Returns:
        Dataclass serializável para `YOLO.train()` ou `YOLO.val()`.

    Raises:
        FileNotFoundError: Se o dataset não existir ou faltar o checkpoint no teste.
        ValueError: Se threads, batch, workers, imagem, épocas ou seed forem inválidos.

    Também cria o diretório de resultados e configura o número de threads do PyTorch.
    """
    # Verifica artefatos antes de importar e inicializar componentes de treinamento.
    if not data.is_file():
        raise FileNotFoundError(f"Dataset ausente: {data}.")
    if action == "test" and not weights.is_file():
        raise FileNotFoundError(f"Checkpoint ausente: {weights}.")
    if training.threads < 1:
        raise ValueError(f"threads deve ser >= 1, mas é {training.threads}.")
    if training.batch < 1 or training.workers < 0:
        raise ValueError("batch deve ser positivo e workers não pode ser negativo.")
    if image_size < 1 or epochs < 1 or seed < 0:
        raise ValueError("image_size e epochs devem ser positivos; seed não pode ser negativa.")

    # Garante o destino dos resultados e aplica a opção global ao runtime do PyTorch.
    runs_directory.mkdir(parents=True, exist_ok=True)
    import torch

    torch.set_num_threads(training.threads)
    # Converte caminhos para absolutos para independência do diretório de execução.
    return TrainingOptions(
        data=str(data.resolve()),
        device=training.device,
        batch=training.batch,
        imgsz=image_size,
        workers=training.workers,
        plots=training.save_plots,
        project=str(runs_directory.resolve()),
        name=train_run_name if action == "train" else test_run_name,
        epochs=epochs,
        seed=seed,
    )
