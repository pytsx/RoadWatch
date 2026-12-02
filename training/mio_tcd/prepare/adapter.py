"""Adapter do CSV e diretório MIO-TCD para imagens normalizadas RoadWatch."""

import csv
import io
import re
from pathlib import Path

from PIL import Image, UnidentifiedImageError

from config.miotcd import (
    AMBIGUOUS_CLASSES,
    CLASS_MAP,
    CLASS_NAMES,
    IGNORE_CLASSES,
    MIOTCD,
    MIOTCDConfig,
)
from training.mio_tcd.types import MIOAnnotation
from training.shared.adapter import DatasetAdapter
from training.shared.geometry import normalize_box
from training.shared.types import DatasetImage, ImageId


def canonical_label(value: str) -> str:
    """Normaliza espaços, hífens e underscores para comparar nomes de classe."""
    return re.sub(r"[\s_-]+", " ", value.strip().lower())


def normalize_image_id(value: str) -> str:
    """Normaliza caminhos ao ID do arquivo, removendo zeros à esquerda quando numérico."""
    stem = Path(value.strip().replace("\\", "/")).stem
    return str(int(stem)) if stem.isdecimal() else stem


class MIOTCDAdapter(DatasetAdapter):
    """Adapta CSV e imagens MIO-TCD à representação compartilhada.

    Indexa caminhos e dimensões sem manter imagens inteiras em memória; os bytes
    são lidos e decodificados quando a amostragem os solicita.
    """

    def __init__(self, settings: MIOTCDConfig = MIOTCD) -> None:
        """Guarda configurações e inicializa índices e contadores de exclusão."""
        self.settings = settings
        self._paths: dict[str, Path] = {}
        self._dimensions: dict[str, tuple[int, int]] = {}
        self._excluded: dict[str, int] = {}

    @property
    def excluded_counts(self) -> dict[str, int]:
        """Retorna uma cópia dos contadores para proteger o estado interno."""
        return dict(self._excluded)

    def record_exclusion(self, reason: str) -> None:
        """Incrementa a causa de exclusão usando o nome padronizado do relatório."""
        if reason == "invalid_image":
            reason = "invalid_image_or_box"
        self._excluded[reason] = self._excluded.get(reason, 0) + 1

    def class_names(self) -> list[str]:
        """Retorna a taxonomia na ordem usada pelos IDs RoadWatch."""
        return list(CLASS_NAMES)

    def load(self) -> list[DatasetImage]:
        """Valida fonte, anotações e imagens e constrói registros elegíveis.

        Imagens com classe ambígua são excluídas; categorias de ignore não viram
        caixas e podem resultar em imagem negativa. Arquivos e caixas inválidos
        são contabilizados como exclusões.
        """
        annotation_file, image_root = self._locate_source(self.settings.raw)
        annotations = self._load_annotations(annotation_file)
        paths = self._index_images(image_root)
        # Anotação sem arquivo correspondente indica extração ou fonte inconsistente.
        missing = set(annotations) - set(paths)
        if missing:
            raise ValueError(
                f"{len(missing)} IDs anotados sem imagem. Exemplos: {sorted(missing)[:5]}"
            )
        # Imagens sem linha no CSV são contabilizadas, mas não entram na amostragem.
        self._excluded["unannotated"] = len(set(paths) - set(annotations))

        images: list[DatasetImage] = []
        for key, rows in annotations.items():
            # Ambiguidade invalida a imagem inteira em vez de produzir rótulos parciais.
            if any(row.label in AMBIGUOUS_CLASSES for row in rows):
                self.record_exclusion("ambiguous_image")
                continue
            path = paths[key]
            try:
                with Image.open(path) as source:
                    width, height = source.size
                    if source.format not in {"JPEG", "PNG"}:
                        raise ValueError("Formato inesperado")
                labels = [
                    normalize_box(
                        CLASS_MAP[row.label],
                        *row.box,
                        width,
                        height,
                    )
                    for row in rows
                    if row.label in CLASS_MAP
                ]
            except (OSError, ValueError, Image.DecompressionBombError,
                    UnidentifiedImageError):
                self.record_exclusion("invalid_image_or_box")
                continue
            self._paths[key] = path
            self._dimensions[key] = (width, height)
            images.append(DatasetImage(
                id=key,
                filename=path.name,
                width=width,
                height=height,
                labels=labels,
                source=str(path.relative_to(self.settings.raw)),
            ))
        return images

    def read_image(self, image_id: ImageId) -> bytes:
        """Lê e decodifica bytes, detectando truncamento ou alteração pós-indexação."""
        key = str(image_id)
        content = self._paths[key].read_bytes()
        try:
            with Image.open(io.BytesIO(content)) as source:
                if source.format not in {"JPEG", "PNG"}:
                    raise ValueError("Formato inesperado")
                if source.size != self._dimensions[key]:
                    raise ValueError("As dimensões da imagem mudaram após a indexação.")
                source.load()
        except Image.DecompressionBombError as exc:
            raise ValueError("Imagem excede o limite de decodificação do Pillow.") from exc
        return content

    @staticmethod
    def _locate_source(root: Path) -> tuple[Path, Path]:
        """Localiza o único CSV ``gt_train`` e a pasta ``train`` associada."""
        # A busca recursiva aceita diferenças na estrutura após a extração do arquivo.
        csv_files = sorted(
            path for path in root.rglob("*.csv")
            if path.stem.lower().replace("-", "_") == "gt_train"
        )
        if len(csv_files) != 1:
            raise ValueError(
                f"Esperado exatamente um gt_train.csv em {root}, encontrados: {len(csv_files)}"
            )
        base = csv_files[0].parent
        train_directories = [
            path for path in base.iterdir()
            if path.is_dir() and path.name.lower() == "train"
        ]
        if len(train_directories) != 1:
            raise ValueError(f"Esperada a pasta train junto de {csv_files[0]}. Confira a extração.")
        return csv_files[0], train_directories[0]

    @classmethod
    def _load_annotations(cls, path: Path) -> dict[str, list[MIOAnnotation]]:
        """Valida colunas, rótulos e coordenadas do CSV e agrupa por imagem."""
        annotations: dict[str, list[MIOAnnotation]] = {}
        # Cabeçalhos conhecidos são ignorados; linhas de dados precisam de seis campos.
        header_labels = {
            "image", "image id", "image name", "img name", "filename", "file name",
            "id", "image filename",
        }
        with path.open(encoding="utf-8-sig", newline="") as handle:
            for number, row in enumerate(csv.reader(handle), 1):
                if not row or all(not value.strip() for value in row):
                    continue
                if number == 1 and canonical_label(row[0]) in header_labels:
                    continue
                if len(row) != 6:
                    raise ValueError(
                        f"{path}:{number}: esperadas seis colunas, obtidas {len(row)}"
                    )
                key, label = normalize_image_id(row[0]), canonical_label(row[1])
                if not key:
                    raise ValueError(f"{path}:{number}: ID vazio")
                if label not in CLASS_MAP and label not in IGNORE_CLASSES and label not in AMBIGUOUS_CLASSES:
                    raise ValueError(f"{path}:{number}: classe desconhecida {label!r}; revise o mapeamento.")
                try:
                    coordinates = tuple(float(value) for value in row[2:])
                except ValueError as exc:
                    raise ValueError(f"{path}:{number}: coordenadas inválidas") from exc
                annotations.setdefault(key, []).append(
                    MIOAnnotation(label, (
                        coordinates[0], coordinates[1], coordinates[2], coordinates[3]
                    ))
                )
        if not annotations:
            raise ValueError("CSV sem anotações.")
        return annotations

    @staticmethod
    def _index_images(root: Path) -> dict[str, Path]:
        """Indexa imagens suportadas por ID e rejeita IDs repetidos."""
        result: dict[str, Path] = {}
        for path in sorted(root.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
                continue
            key = normalize_image_id(path.name)
            if key in result:
                raise ValueError(f"ID de imagem duplicado: {result[key]} e {path}")
            result[key] = path
        return result
