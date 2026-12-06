"""STILI DEI VIDEO: styles/v1.json (predefinito, tutto il lavoro originale) e styles/v2.json ("illustrazione").
Nel JSON del video: "style": "v2". Senza "style" resta v1 e nulla cambia."""
import json
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


@lru_cache(maxsize=None)
def load(name: str = "v1") -> dict:
    return json.loads((ROOT / "styles" / f"{name}.json").read_text())


def of(spec: dict) -> dict:
    return load(spec.get("style", "v1"))
