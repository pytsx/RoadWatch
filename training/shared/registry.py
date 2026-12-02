"""Controle de imagens repetidas entre divisões e dentro de cada dataset."""

import hashlib


class ImageRegistry:
    """Mantém os hashes do conteúdo já aceito durante uma preparação.

    O registro é compartilhado entre todos os splits, portanto uma imagem
    repetida não pode entrar em treino, validação e teste ao mesmo tempo.
    """

    def __init__(self) -> None:
        """Cria um conjunto vazio de hashes SHA-256 já usados."""
        self._hashes: set[str] = set()

    def register(self, content: bytes) -> str | None:
        """Registra conteúdo novo e devolve seu SHA-256; repetidos retornam None."""
        digest = hashlib.sha256(content).hexdigest()
        if digest in self._hashes:
            return None
        self._hashes.add(digest)
        return digest
