"""Pipeline operativo PocketBase -> Parquet -> MonetDB."""

import importlib.util
from pathlib import Path

_LEGACY_PATH = Path(__file__).resolve().parents[1] / "pipeline.py"
_SPEC = importlib.util.spec_from_file_location("_vinotech_legacy_pipeline", _LEGACY_PATH)
_MODULE = importlib.util.module_from_spec(_SPEC)
assert _SPEC and _SPEC.loader
_SPEC.loader.exec_module(_MODULE)

for _name in dir(_MODULE):
    if not _name.startswith("_"):
        globals()[_name] = getattr(_MODULE, _name)


