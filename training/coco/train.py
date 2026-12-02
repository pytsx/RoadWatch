"""Ponto de entrada do treinamento de um modelo com o dataset COCO preparado."""
from training.coco.config import safe_config

def main():
    """Carrega a configuração validada e inicia o treinamento YOLO."""
    settings, options = safe_config("train")
    
    from ultralytics import YOLO

    # Import tardio evita carregar o backend ao importar apenas a configuração.
    model = YOLO(settings.base_model)
    model.train(**options.__dict__)
    print(f"Checkpoint: {model.trainer.best}") # type: ignore

if __name__ == "__main__":
    main()
