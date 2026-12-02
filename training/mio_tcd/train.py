"""Treine o detector exclusivamente com o MIO-TCD preparado."""
from dataclasses import asdict
from training.mio_tcd.config import safe_config


def main():
    """Carrega opções MIO-TCD e inicia treinamento com limites do provedor."""
    settings, options = safe_config("train")
    
    from ultralytics import YOLO
    
    # Import tardio deixa configuração acessível sem carregar o backend YOLO.
    model = YOLO(settings.base_model)
    model.train(**asdict(options), patience=15, close_mosaic=10, exist_ok=False)
    
    print(f"Checkpoint: {model.trainer.best}") # type: ignore


if __name__ == "__main__":
    main()
