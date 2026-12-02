"""Ponto de entrada do pipeline de preparação COCO.

Este módulo reúne o adaptador de leitura, a estratégia de amostragem e a
configuração comum necessária para delegar a execução ao ``DatasetPreparer``.
"""

from zipfile import BadZipFile

from config.coco import COCO, COCOConfig
from training.coco.prepare.adapter import COCOAdapter
from training.coco.config import safe_dataset_config
from training.coco.prepare.sampling import COCOSampling
from training.shared.prepare import DatasetPreparer
from training.shared.types import DatasetReport, DatasetSettings


def prepare(settings: COCOConfig = COCO) -> DatasetReport:
    """Prepara o dataset COCO no formato RoadWatch.

    Valida a configuração e traduz os parâmetros comuns para ``DatasetSettings``;
    leitura, amostragem, validação e escrita ficam no pipeline compartilhado.

    Args:
        settings: Configuração COCO; usa o singleton global por padrão.

    Returns:
        Relatório com os resultados da preparação e os artefatos gravados.
    """
    settings = safe_dataset_config(settings)
    # Metadados de amostragem específicos do provedor ficam na estratégia COCO.
    dataset_settings = DatasetSettings(
        output=settings.output,
        split_names=settings.split_names,
        split_sizes=settings.split_sizes,
        seed=settings.seed,
        source_name=settings.source_name,
    )
    return DatasetPreparer(
        adapter=COCOAdapter(settings),
        settings=dataset_settings,
        sampling=COCOSampling(),
    ).prepare()


def main() -> None:
    """Executa a preparação usando as configurações globais do projeto."""
    prepare()


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, BadZipFile) as exc:
        # Converte erros de dados/arquivos em mensagem clara na execução direta.
        raise SystemExit(f"Falha na preparação COCO: {exc}") from exc
