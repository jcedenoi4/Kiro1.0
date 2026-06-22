"""Entrada alternativa para ejecutar VinoTech como paquete."""

import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from app.main import main


if __name__ in {"__main__", "__mp_main__"}:
    main()
