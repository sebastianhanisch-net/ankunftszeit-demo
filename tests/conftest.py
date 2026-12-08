"""Gemeinsame Einstellungen: der Wurzelordner der Demo steht im Importpfad; die Tests laufen auf einem Rechenkern."""

import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
