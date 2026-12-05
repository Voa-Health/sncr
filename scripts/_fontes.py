"""Download de fontes com tamanho e integridade verificados."""

from __future__ import annotations

import hashlib
import json
import urllib.request
from pathlib import Path
from typing import BinaryIO

MANIFESTO = Path(__file__).resolve().parent / "fontes" / "manifesto.json"
_BLOCO = 64 * 1024


def baixar(url: str, temporario: BinaryIO) -> str:
    """Grave a resposta em fluxo e retorne o hash somente se corresponder ao manifesto."""
    fontes = json.loads(MANIFESTO.read_text(encoding="utf-8"))
    if url not in fontes:
        raise ValueError("URL ausente no manifesto de fontes.")
    esperado = fontes[url]["sha256"]
    limite = fontes[url]["max_bytes"]
    restante = limite
    digest = hashlib.sha256()
    with urllib.request.urlopen(url, timeout=120) as resposta:
        while bloco := resposta.read(min(_BLOCO, restante + 1)):
            restante -= len(bloco)
            if restante < 0:
                raise ValueError(f"Fonte excede o limite de {limite} bytes.")
            digest.update(bloco)
            temporario.write(bloco)
    obtido = digest.hexdigest()
    if obtido != esperado:
        raise ValueError("SHA-256 da fonte divergente do manifesto.")
    return obtido
