"""Monte um recorte anotado sem baixar arquivos individuais."""
import argparse
import hashlib
import json
import random
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import BadZipFile, ZipFile

from app.domain import CLASSES

DEFAULT_OUTPUT = Path("datasets/roadwatch")
SPLIT_NAMES = ("train", "val", "test")
DEFAULT_SPLIT_SIZES = (500, 100, 100)
DEFAULT_SEED = 42


def labels_by_image(coco):
    images = {image["id"]: image for image in coco["images"]}
    class_ids = {category: index for index, category in enumerate(CLASSES)}
    labels = defaultdict(list)
    excluded = set()
    for annotation in coco["annotations"]:
        category = annotation["category_id"]
        if category not in class_ids:
            continue
        image_id = annotation["image_id"]
        if annotation["iscrowd"]:
            excluded.add(image_id)
            continue
        image = images[image_id]
        width, height = image["width"], image["height"]
        x, y, w, h = annotation["bbox"]
        left, top = max(x, 0), max(y, 0)
        right, bottom = min(x + w, width), min(y + h, height)
        if right <= left or bottom <= top:
            excluded.add(image_id)
            continue
        box = ((left + right) / (2 * width), (top + bottom) / (2 * height),
               (right - left) / width, (bottom - top) / height)
        labels[image_id].append((class_ids[category], box))
    return images, labels, excluded


def build_dataset(options, staging, target):
    with ZipFile(options.annotations) as archive:
        coco = json.loads(archive.read("annotations/instances_val2017.json"))
    images, labels, excluded = labels_by_image(coco)
    rng = random.Random(options.seed)
    candidates = sorted(images.keys() - excluded)
    rng.shuffle(candidates)
    positives = [i for i in candidates if labels.get(i)]
    negatives = [i for i in candidates if not labels.get(i)]
    names = list(CLASSES.values())
    manifest = []
    stats = {}
    seen = set()
    with ZipFile(options.images) as archive:
        for split, size in zip(SPLIT_NAMES, options.sizes, strict=True):
            image_dir, label_dir = (staging / folder / split for folder in ("images", "labels"))
            image_dir.mkdir(parents=True)
            label_dir.mkdir(parents=True)
            counts, boxes = Counter(), Counter()
            actual = Counter()
            for pool, quota in ((positives, size - size // 10), (negatives, size // 10)):
                for _ in range(quota):
                    while pool:
                        image_id = pool.pop()
                        image = images[image_id]
                        filename = Path(image["file_name"]).name
                        content = archive.read(f"val2017/{filename}")
                        digest = hashlib.sha256(content).hexdigest()
                        if digest not in seen:
                            break
                    else:
                        raise ValueError(f"Imagens únicas insuficientes para {split}. Reduza --sizes.")
                    seen.add(digest)
                    rows = labels.get(image_id, [])
                    counts.update({names[class_id] for class_id, _ in rows})
                    boxes.update(names[class_id] for class_id, _ in rows)
                    actual["positivas" if rows else "negativas"] += 1
                    (image_dir / filename).write_bytes(content)
                    lines = [f"{class_id} " + " ".join(f"{value:.8f}" for value in box)
                             for class_id, box in rows]
                    (label_dir / filename).with_suffix(".txt").write_text(
                        "\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
                    manifest.append({"split": split, "id": image_id, "image": filename,
                                     "sha256": digest, "source": image.get("flickr_url")})
            missing = [name for name in names if counts[name] == 0]
            if missing:
                raise ValueError(f"{split} sem exemplos de {missing}. Amplie --sizes ou altere --seed.")
            stats[split] = {"total": size, **actual, "imagens_por_classe": dict(counts),
                            "caixas_por_classe": dict(boxes)}
    # JSON é um subconjunto válido de YAML e evita ambiguidades com caminhos Windows.
    config = {"path": str(target), **{split: f"images/{split}" for split in stats}, "names": names}
    (staging / "dataset.yaml").write_text(json.dumps(config, ensure_ascii=False, indent=2),
                                         encoding="utf-8")
    report = {"seed": options.seed, "source": "COCO val2017", "splits": stats}
    (staging / "stats.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    (staging / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return report


def prepare(options):
    target = options.output.resolve()
    if target.exists():
        raise ValueError(f"O destino já existe: {target}. Escolha outro --output.")
    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".roadwatch-", dir=target.parent) as temporary:
        staging = Path(temporary) / "dataset"
        report = build_dataset(options, staging, target)
        staging.rename(target)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--annotations", required=True, type=Path)
    parser.add_argument("--images", required=True, type=Path)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--sizes", nargs=3, type=int, default=DEFAULT_SPLIT_SIZES,
                        metavar=("TREINO", "VAL", "TESTE"))
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    options = parser.parse_args()
    if min(options.sizes) < 1:
        parser.error("--sizes exige três inteiros positivos")
    try:
        prepare(options)
    except (OSError, ValueError, KeyError, BadZipFile) as exc:
        parser.exit(1, f"Falha na preparação: {exc}\n")
