#!/usr/bin/env python3
"""Decide where bezels and caches live (render.py and fetch_bezels.sh both use this).

The data folder (holds bezels/ and cache/) is, in order:
    1. the environment variable APP_STORE_ASSETS_HOME
    2. ~/Library/Application Support/app-store-assets

Run directly, it prints the data folder on one line (fetch_bezels.sh reads it).

Uses the standard library only, so fetch_bezels.sh works without Pillow.
"""
from __future__ import annotations

import os
from pathlib import Path

ENV_NAME = "APP_STORE_ASSETS_HOME"
DEFAULT_HOME = Path.home() / "Library/Application Support/app-store-assets"


def data_home() -> Path:
    """Where bezels and caches are kept"""
    value = os.environ.get(ENV_NAME)
    if value:  # an empty string counts as unset
        return Path(value).expanduser()
    return DEFAULT_HOME


def bezel_dirs() -> list[Path]:
    """Folders searched for bezels, in order"""
    return [data_home() / "bezels"]


if __name__ == "__main__":
    print(data_home())
