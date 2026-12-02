"""Ponto de entrada do pipeline de preparação MIO-TCD.

Combina o adapter e a amostragem do provedor com o preparador compartilhado;
os metadados adicionais registram a origem e a política do holdout.
"""

from config.miotcd import MIOTCD, MIOTCDConfig
from training.mio_tcd.prepare.adapter import MIOTCDAdapter
from training.mio_tcd.config import safe_dataset_config
from training.mio_tcd.prepare.sampling import MIOTCDSampling
from training.shared.prepare import DatasetPreparer
from training.shared.types import DatasetReport, DatasetSettings


def prepare(settings: MIOTCDConfig = MIOTCD) -> DatasetReport:
    """Prepara MIO-TCD e inclui proveniência no relatório do dataset.

    Args:
        settings: Configuração do provedor; usa o singleton global por padrão.

    Returns:
        Relatório das partições, imagens, exclusões e artefatos criados.
    """
    settings = safe_dataset_config(settings)
    # Estes campos de proveniência são gravados no manifesto do dataset.
    dataset_settings = DatasetSettings(
        output=settings.output,
        split_names=settings.split_names,
        split_sizes=settings.split_sizes,
        seed=settings.seed,
        source_name="MIO-TCD Localization / gt_train.csv",
        image_size=settings.image_size,
        source_split="official annotated train (custom holdout)",
        split_strategy=(
            "image-level seeded sampling; exact SHA-256 deduplication; "
            "no camera grouping"
        ),
        include_excluded=True,
        include_image_details=True,
    )
    return DatasetPreparer(
        adapter=MIOTCDAdapter(settings),
        settings=dataset_settings,
        sampling=MIOTCDSampling(settings),
    ).prepare()


def main() -> None:
    """Executa a preparação com a configuração MIO-TCD global."""
    prepare()


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as exc:
        # Apresenta problemas de dados e arquivos como falha explícita do processo.
        raise SystemExit(f"Falha na preparação MIO-TCD: {exc}") from exc
