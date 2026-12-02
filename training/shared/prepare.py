"""Template do pipeline que materializa um dataset YOLO."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

from training.shared.adapter import DatasetAdapter
from training.shared.registry import ImageRegistry
from training.shared.sampling import SamplingContext, SamplingStrategy
from training.shared.stats import build_split_stats
from training.shared.types import (
    DatasetManifestEntry,
    DatasetReport,
    DatasetSettings,
    DatasetSplit,
    DatasetYaml,
    SplitStats,
)
from training.shared.writer import write_selected_image


class DatasetPreparer:
    """Executa o fluxo comum de preparação e publicação de um dataset YOLO.

    O preparador coordena o adapter, a estratégia de amostragem, a escrita de
    imagens/labels e os relatórios. Ele não conhece detalhes de COCO ou MIO-TCD.
    """

    def __init__(
        self,
        adapter: DatasetAdapter,
        settings: DatasetSettings,
        sampling: SamplingStrategy,
    ) -> None:
        """Monta a operação com dependências específicas do provedor.

        Args:
            adapter: Lê e converte dados da fonte para o modelo comum.
            settings: Caminho de saída, splits, seed e metadados de relatório.
            sampling: Algoritmo de seleção próprio do provedor.
        """
        self.adapter = adapter
        self.settings = settings
        self.sampling = sampling

    def prepare(self) -> DatasetReport:
        """Seleciona, escreve e publica o dataset; falhas não deixam saída parcial.

        A saída é construída dentro de um diretório temporário no mesmo volume
        do destino. Só após todos os artefatos estarem prontos o diretório staging
        é renomeado para o destino final. O adapter é fechado em qualquer saída.
        """
        # Resolve uma vez para usar o mesmo destino em validação, YAML e publicação.
        target = self.settings.output.resolve()
        if target.exists():
            raise FileExistsError(f"O destino já existe: {target}")
        target.parent.mkdir(parents=True, exist_ok=True)

        # O registry compartilhado entre splits deduplica conteúdo por SHA-256.
        registry = ImageRegistry()
        context = SamplingContext(self.adapter, registry)
        try:
            # Adapter normaliza fonte; strategy decide alocação; contexto valida unicidade.
            images = self.adapter.load()
            splits = self.sampling.select(images, self.settings, context)
            self._validate_splits(splits)

            # Staging no diretório pai permite publicar com rename no mesmo volume.
            with TemporaryDirectory(prefix=".roadwatch-", dir=target.parent) as temporary:
                staging = Path(temporary) / "dataset"
                staging.mkdir()
                report = self._write_dataset(staging, target, splits)
                staging.rename(target)
        finally:
            self.adapter.close()

        print(json.dumps(report.to_dict(), ensure_ascii=False, indent=2))
        return report

    def _validate_splits(self, splits: list[DatasetSplit]) -> None:
        """Confere ordem e tamanho antes de gravar qualquer arquivo.

        Isso protege o contrato das estratégias: cada split deve estar presente
        uma vez e conter exatamente o tamanho configurado.
        """
        if tuple(split.name for split in splits) != self.settings.split_names:
            raise ValueError("A estratégia deve retornar os splits na ordem configurada.")
        for split, expected_size in zip(splits, self.settings.split_sizes, strict=True):
            if len(split.images) != expected_size:
                raise ValueError(
                    f"{split.name}: a estratégia selecionou {len(split.images)} imagens; "
                    f"eram esperadas {expected_size}."
                )

    def _write_dataset(
        self, staging: Path, target: Path, splits: list[DatasetSplit]
    ) -> DatasetReport:
        """Materializa imagens, labels, YAML, manifesto e estatísticas no staging."""
        # O backend espera diretórios separados para imagens e labels por split.
        image_root, label_root = staging / "images", staging / "labels"
        # Lista preserva ordem no manifesto; dicionário indexa estatísticas pelo split.
        manifest: list[DatasetManifestEntry] = []
        split_stats: dict[str, SplitStats] = {}
        # A ordem dos nomes define os IDs numéricos gravados nos labels YOLO.
        class_names = self.adapter.class_names()

        for split in splits:
            image_directory = image_root / split.name
            label_directory = label_root / split.name
            image_directory.mkdir(parents=True)
            label_directory.mkdir(parents=True)
            for selected in split.images:
                manifest.append(write_selected_image(
                    split=split.name,
                    image_directory=image_directory,
                    label_directory=label_directory,
                    selected=selected,
                    include_image_details=self.settings.include_image_details,
                ))
            split_stats[split.name] = build_split_stats(
                split.images, class_names, self.settings.image_size
            )

        # Consumidores verão o destino final, embora a escrita ocorra em staging.
        dataset_yaml = DatasetYaml(
            path=target,
            splits={split.name: f"images/{split.name}" for split in splits},
            names=class_names,
        )
        report = DatasetReport(
            seed=self.settings.seed,
            source=self.settings.source_name,
            splits=split_stats,
            excluded=self.adapter.excluded_counts if self.settings.include_excluded else None,
            image_size=self.settings.image_size,
            source_split=self.settings.source_split,
            split_strategy=self.settings.split_strategy,
        )
        (staging / "dataset.yaml").write_text(
            json.dumps(dataset_yaml.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8"
        )
        (staging / "stats.json").write_text(
            json.dumps(report.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8"
        )
        (staging / "manifest.json").write_text(
            json.dumps([entry.to_dict() for entry in manifest], ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return report
