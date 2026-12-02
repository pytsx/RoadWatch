"""Dataclasses e aliases usados em comum pelos pipelines de treino."""

from dataclasses import dataclass
from pathlib import Path
from typing import TypeAlias

# IDs externos podem ser numéricos (COCO) ou texto (MIO-TCD).
ImageId: TypeAlias = int | str


@dataclass
class TrainingOptions:
    """Argumentos comuns serializáveis para chamadas do Ultralytics.

    Attributes:
        data: Caminho absoluto para o YAML do dataset.
        device: Dispositivo de execução, por exemplo `cpu` ou `cuda`.
        batch: Número de imagens processadas por batch.
        imgsz: Tamanho quadrado de entrada aplicado pelo modelo.
        workers: Processos usados para carregar dados.
        plots: Indica se o Ultralytics deve gravar gráficos de treino/avaliação.
        project: Diretório raiz dos resultados.
        name: Nome da execução criado dentro de `project`.
        epochs: Número máximo de épocas de treino; ignorado em avaliação.
        seed: Semente para as operações aleatórias do treino.
    """

    data: str
    device: str
    batch: int
    imgsz: int
    workers: int
    plots: bool
    project: str
    name: str
    epochs: int
    seed: int


@dataclass
class Metrics:
    """Métricas normalizadas extraídas do objeto de validação YOLO.

    Attributes:
        precision: Precisão média das caixas detectadas.
        recall: Revocação média das caixas detectadas.
        mAP50: Mean Average Precision com IoU 0,50.
        mAP50_95: mAP média entre IoU 0,50 e 0,95.
    """

    precision: float
    recall: float
    mAP50: float
    mAP50_95: float


@dataclass
class ClassStats:
    """Contagem de imagens e caixas pertencentes a uma classe em um split.

    Attributes:
        name: Nome legível da classe.
        images: Quantidade de imagens distintas com ao menos uma caixa da classe.
        boxes: Quantidade total de caixas da classe.
    """

    name: str
    images: int = 0
    boxes: int = 0


@dataclass(frozen=True)
class NormalizedBox:
    """Caixa YOLO em coordenadas normalizadas entre zero e um.

    Attributes:
        class_id: Índice contíguo da classe, na mesma ordem de `class_names`.
        center_x: Coordenada X do centro relativa à largura da imagem.
        center_y: Coordenada Y do centro relativa à altura da imagem.
        width: Largura da caixa relativa à largura da imagem.
        height: Altura da caixa relativa à altura da imagem.
    """

    class_id: int
    center_x: float
    center_y: float
    width: float
    height: float

    def yolo_line(self) -> str:
        """Serializa a caixa como uma linha YOLO com oito casas decimais."""
        values = (self.center_x, self.center_y, self.width, self.height)
        return f"{self.class_id} " + " ".join(f"{value:.8f}" for value in values)


@dataclass(frozen=True)
class DatasetImage:
    """Representação de uma imagem independente do formato da fonte.

    Attributes:
        id: Identificador usado pelo adapter para reler o conteúdo original.
        filename: Nome final usado para salvar a imagem no split.
        width: Largura original em pixels, antes do redimensionamento do modelo.
        height: Altura original em pixels.
        labels: Caixas já convertidas ao sistema YOLO normalizado.
        source: Referência original, URL ou caminho relativo para o manifesto.
    """

    id: ImageId
    filename: str
    width: int
    height: int
    labels: list[NormalizedBox]
    source: str | None = None


@dataclass(frozen=True)
class DatasetSettings:
    """Configuração comum necessária para montar os artefatos de um dataset.

    Attributes:
        output: Destino final publicado pelo pipeline.
        split_names: Nomes dos splits na ordem em que devem ser produzidos.
        split_sizes: Quantidade exata de imagens desejada em cada split.
        seed: Semente usada pela estratégia específica de amostragem.
        source_name: Descrição da origem incluída no relatório.
        image_size: Tamanho de inferência/treino, usado para estatísticas de caixa.
        source_split: Informação opcional sobre o split original usado como fonte.
        split_strategy: Descrição opcional da lógica de separação.
        include_excluded: Inclui contagens de rejeição no relatório.
        include_image_details: Inclui dimensões e número de caixas no manifesto.
    """

    output: Path
    split_names: tuple[str, ...]
    split_sizes: tuple[int, ...]
    seed: int
    source_name: str
    image_size: int | None = None
    source_split: str | None = None
    split_strategy: str | None = None
    include_excluded: bool = False
    include_image_details: bool = False


@dataclass(frozen=True)
class SelectedImage:
    """Imagem aceita pela estratégia, já carregada e registrada como única.

    Attributes:
        image: Metadados e anotações independentes da fonte.
        content: Bytes que serão gravados no diretório `images`.
        sha256: Hash reservado pelo `ImageRegistry` para impedir duplicatas.
    """

    image: DatasetImage
    content: bytes
    sha256: str


@dataclass
class DatasetSplit:
    """Lista ordenada de imagens selecionadas para um split.

    Attributes:
        name: Nome do split, normalmente `train`, `val` ou `test`.
        images: Imagens já lidas e aprovadas para esse split.
    """

    name: str
    images: list[SelectedImage]


@dataclass(frozen=True)
class DatasetManifestEntry:
    """Linha comum do manifesto, com campos extras opcionais por provedor.

    Attributes:
        split: Destino da imagem no dataset.
        id: ID original, preservando inteiro COCO ou texto MIO-TCD.
        image: Nome do arquivo salvo.
        sha256: Hash dos bytes gravados.
        source: URL ou caminho da imagem na fonte original.
        width: Largura original; incluída quando habilitada pelo provedor.
        height: Altura original; incluída quando habilitada pelo provedor.
        objects: Número de caixas; incluído quando habilitado pelo provedor.
    """

    split: str
    id: ImageId
    image: str
    sha256: str
    source: str | None
    width: int | None = None
    height: int | None = None
    objects: int | None = None

    def to_dict(self) -> dict[str, object]:
        """Converte a entrada para JSON, omitindo dimensões opcionais vazias."""
        result: dict[str, object] = {
            "split": self.split,
            "id": self.id,
            "image": self.image,
            "sha256": self.sha256,
            "source": self.source,
        }
        for name in ("width", "height", "objects"):
            value = getattr(self, name)
            if value is not None:
                result[name] = value
        return result


@dataclass
class SplitStats:
    """Resumo do total de imagens, positivos, negativos e classes de um split.

    Attributes:
        total: Número de imagens publicadas no split.
        positive_images: Imagens com uma ou mais caixas no escopo do detector.
        negative_images: Imagens publicadas sem caixas no escopo.
        classes: Contagens individuais por classe.
        sizes: Contagem opcional de caixas pequenas, médias e grandes.
    """

    total: int
    positive_images: int
    negative_images: int
    classes: list[ClassStats]
    sizes: dict[str, int] | None = None

    def to_dict(self) -> dict[str, object]:
        """Serializa o resumo para os nomes de campos usados em stats.json."""
        result: dict[str, object] = {
            "total": self.total,
            "positivas": self.positive_images,
            "negativas": self.negative_images,
            "imagens_por_classe": {item.name: item.images for item in self.classes},
            "caixas_por_classe": {item.name: item.boxes for item in self.classes},
        }
        if self.sizes is not None:
            result["tamanho_caixas_entrada"] = self.sizes
        return result


@dataclass
class DatasetReport:
    """Relatório geral do dataset com metadados opcionais específicos.

    Attributes:
        seed: Semente usada para produzir a seleção determinística.
        source: Nome da fonte de dados.
        splits: Estatísticas indexadas pelo nome de cada split.
        excluded: Motivos e quantidades de itens rejeitados, se aplicável.
        image_size: Tamanho de referência usado nas estatísticas do MIO-TCD.
        source_split: Descrição da divisão original que forneceu as imagens.
        split_strategy: Resumo de como treino, validação e teste foram formados.
    """

    seed: int
    source: str
    splits: dict[str, SplitStats]
    excluded: dict[str, int] | None = None
    image_size: int | None = None
    source_split: str | None = None
    split_strategy: str | None = None

    def to_dict(self) -> dict[str, object]:
        """Serializa campos compartilhados e inclui apenas metadados definidos."""
        result: dict[str, object] = {
            "seed": self.seed,
            "source": self.source,
            "splits": {name: stats.to_dict() for name, stats in self.splits.items()},
        }
        if self.source_split is not None:
            result["source_split"] = self.source_split
        if self.split_strategy is not None:
            result["split_strategy"] = self.split_strategy
        if self.image_size is not None:
            result["image_size_reference"] = self.image_size
        if self.excluded is not None:
            result["excluded"] = self.excluded
        return result


@dataclass(frozen=True)
class DatasetYaml:
    """Representação do YAML de dataset esperado pelo Ultralytics.

    Attributes:
        path: Caminho raiz publicado pelo preparador.
        splits: Mapeia cada split para seu diretório relativo de imagens.
        names: Nomes das classes na ordem dos IDs presentes nos labels.
    """

    path: Path
    splits: dict[str, str]
    names: list[str]

    def to_dict(self) -> dict[str, str | list[str]]:
        """Converte para a estrutura YAML/JSON consumida pelo modelo YOLO."""
        return {"path": str(self.path), **self.splits, "names": self.names}
