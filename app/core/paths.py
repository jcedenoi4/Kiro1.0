"""Rutas base compartidas para la aplicación VinoTech."""

from pathlib import Path

APP_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = APP_DIR.parent
DATA_DIR = ROOT_DIR / "data"
STAGE_DIR = DATA_DIR / "stage"
POCKETBASE_DIR = ROOT_DIR / "PocketBase"
MONETDB_DATA_DIR = ROOT_DIR / "monetdb_data"

