import os
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("MPLBACKEND", "Agg")

PLOT_DIR = Path(__file__).resolve().parent.parent / "out" / "test-plots"


@pytest.fixture
def plot_dir() -> Path:
    """Where validation tests save their reference plots (gitignored)."""
    PLOT_DIR.mkdir(parents=True, exist_ok=True)
    return PLOT_DIR
