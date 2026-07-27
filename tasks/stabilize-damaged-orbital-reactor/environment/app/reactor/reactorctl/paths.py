from __future__ import annotations

import os
from pathlib import Path


def home() -> Path:
    return Path(os.environ.get("REACTOR_HOME", "/app/reactor"))


def config_dir() -> Path:
    return home() / "config"


def docs_dir() -> Path:
    return home() / "docs"


def seed_dir() -> Path:
    return home() / "seed"


def runtime_dir() -> Path:
    return home() / "runtime"


def logs_dir() -> Path:
    return home() / "logs"
