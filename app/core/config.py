"""Configuración central de VinoTech.

Usa variables de entorno cuando existen y valores locales relativos al proyecto
para desarrollo en Windows.
"""

import os

from app.core.paths import MONETDB_DATA_DIR, POCKETBASE_DIR

# PocketBase
POCKETBASE_EXE = os.environ.get("POCKETBASE_EXE", str(POCKETBASE_DIR / "pocketbase.exe"))
POCKETBASE_URL = os.environ.get("POCKETBASE_URL", "http://127.0.0.1:8090")
ADMIN_EMAIL = os.environ.get("ADMIN_EMAIL", "jcedenoi4@uteq.edu.ec")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "Ji7marJesus@@##")
COLLECTION = os.environ.get("COLLECTION", "WineReviews")
PAGE_SIZE = int(os.environ.get("PAGE_SIZE", "200"))

# MonetDB
MONETDB_EXE = os.environ.get("MONETDB_EXE", r"C:\Program Files\MonetDB\MonetDB\bin\mserver5.exe")
MONETDB_DBPATH = os.environ.get("MONETDB_DBPATH", str(MONETDB_DATA_DIR))
MONETDB_HOST = os.environ.get("MONETDB_HOST", "localhost")
MONETDB_PORT = int(os.environ.get("MONETDB_PORT", "50000"))
MONETDB_DB = os.environ.get("MONETDB_DB", "monetdb_data")
MONETDB_USER = os.environ.get("MONETDB_USER", "monetdb")
MONETDB_PASS = os.environ.get("MONETDB_PASS", "monetdb")

