"""Registro delle scene: il campo "builder" del JSON è il nome di un modulo in scenes/."""
from __future__ import annotations

import importlib


def load(builder: str):
    """Restituisce il modulo scenes.<builder>; deve esporre build(params, camera)."""
    return importlib.import_module(f"scenes.{builder}")
