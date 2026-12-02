"""Avalie o checkpoint no teste reservado."""
import json
from pathlib import Path

from training.coco.config import safe_config
from training.shared.types import Metrics

def main():
    """Avalia os pesos configurados no split de teste e grava métricas JSON."""
    settings, options = safe_config("test")
    
    from ultralytics import YOLO

    metrics = YOLO(str(settings.weights)).val(**options.__dict__, split="test")
    
    # Converte resultados do Ultralytics ao contrato tipado compartilhado.
    values = Metrics(
        precision=float(metrics.box.mp),
        recall=float(metrics.box.mr),
        mAP50=float(metrics.box.map50),
        mAP50_95=float(metrics.box.map)
    )
    # Agrupa o relatório com os demais artefatos desta avaliação.
    report = Path(metrics.save_dir) / "test_metrics.json"
    report.write_text(json.dumps(values.__dict__, indent=2), encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
