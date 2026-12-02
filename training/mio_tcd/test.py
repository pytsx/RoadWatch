"""Avalie o checkpoint MIO-TCD no holdout reservado."""
import json
from dataclasses import asdict
from pathlib import Path
from training.mio_tcd.config import safe_config
from training.shared.types import Metrics


def main():
    """Avalia o holdout reservado e grava as métricas junto aos resultados."""
    settings, options = safe_config("test")
    
    from ultralytics import YOLO
    
    # val() não recebe épocas nem seed, que são específicos do treinamento.
    args = asdict(options)
    args.pop("epochs")
    args.pop("seed")
    
    metrics = YOLO(str(settings.weights)).val(**args, split="test")
    
    # Converte valores do backend ao contrato tipado compartilhado Metrics.
    values = Metrics(
        precision=float(metrics.box.mp), 
        recall=float(metrics.box.mr),
        mAP50=float(metrics.box.map50),
        mAP50_95=float(metrics.box.map)
    )
    # Mantém o JSON no diretório criado pelo backend para esta avaliação.
    report = Path(metrics.save_dir) / "test_metrics.json"
    report.write_text(json.dumps(asdict(values), indent=2), encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
