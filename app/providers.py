"""Contratos de câmeras e adapter para o catálogo público da Caltrans."""
import json
from dataclasses import dataclass
from hashlib import sha256
from threading import Lock
from time import monotonic
from typing import Protocol
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, build_opener


@dataclass(frozen=True)
class Camera:
    id: str
    name: str


class CameraProvider(Protocol):
    name: str
    groups: dict[str, str]

    def cameras(self, group: str) -> list[Camera]: ...
    def snapshot(self, group: str, camera_id: str) -> bytes: ...

    # O NoRedirect é usado para evitar redirecionamentos HTTP, que podem indicar que a imagem não está mais disponível.

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def download(url: str, limit: int) -> bytes:
    
    # o bloco build_opener.open() é usado para abrir a URL e ler os dados, com um limite de bytes para evitar downloads excessivos.
    with build_opener(NoRedirect()).open(url, timeout=12) as response:
        data = response.read(limit + 1)
    if len(data) > limit:
        raise ValueError("Resposta do provedor excedeu o limite.")
    return data


class Caltrans:
    name = "Caltrans"
    groups = {str(i): f"Distrito {i}" for i in range(1, 13)}

    def __init__(self):
        self.cache = {}
        self.lock = Lock()

    def _catalog(self, group: str):
        if group not in self.groups:
            raise KeyError(group)
        with self.lock:
            cached = self.cache.get(group)
            if cached and monotonic() < cached[0]:
                return cached[1]
            
        url = f"https://cwwp2.dot.ca.gov/data/d{group}/cctv/cctvStatusD{int(group):02}.json"
        records = json.loads(download(url, 16 << 20)).get("data")
        if not isinstance(records, list):
            raise ValueError("Catálogo inválido.")
        catalog = {}
        for record in records:
            camera = record.get("cctv", {})
            if str(camera.get("inService")).lower() != "true":
                continue
            image = camera.get("imageData", {}).get("static", {}).get("currentImageURL", "")
            parts = urlsplit(image)
            if parts.scheme != "https" or parts.netloc != "cwwp2.dot.ca.gov":
                continue
            name = camera.get("location", {}).get("locationName") or camera.get("index")
            # a key serve como identificador único da câmera, derivado do hash SHA-256 da URL da imagem, truncado para 24 caracteres.
            key = sha256(image.encode()).hexdigest()[:24] 
            catalog[key] = (Camera(key, str(name)), image)
        with self.lock:
            self.cache[group] = monotonic() + 300, catalog
        return catalog

    def cameras(self, group: str) -> list[Camera]:
        return [camera for camera, _ in self._catalog(group).values()]

    def snapshot(self, group: str, camera_id: str) -> bytes:
        _, url = self._catalog(group)[camera_id]
        data = download(url, 8 << 20)
        if not data.startswith(b"\xff\xd8\xff"):
            raise ValueError("Imagem indisponível.")
        return data


providers: dict[str, CameraProvider] = {"caltrans": Caltrans()}
