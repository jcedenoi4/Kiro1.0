"""
parquet_utils.py
----------------
Zonas Parquet — modelo operativo de tres etapas:

  PocketBase (JSON)
       │
       ▼
  Zona CRUDO          data/stage/crudo/wine_reviews.parquet
       │  (limpieza y normalización)
       ▼
  Zona PROCESAMIENTO  data/stage/procesamiento/wine_reviews.parquet
       │  (validación de calidad)
       ▼
  Zona PROCESADO      data/stage/procesado/wine_reviews.parquet
       │
       ▼
  MonetDB (modelo estrella)

API pública:
  guardar_zona_crudo(records)        → escribe zona crudo
  transformar_zona_procesamiento()   → limpia crudo → procesamiento
  validar_zona_procesado()           → valida procesamiento → procesado
  cargar_parquet(ruta)               → lee cualquier zona → list[dict]
  mostrar_info(ruta)                 → resumen del archivo
  estado_zonas()                     → dict con estado de las tres zonas

Compatibilidad con código previo:
  guardar_parquet(records, ruta)     → alias de guardar_zona_crudo + pipeline completo
"""

import os
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

# ── Rutas de las zonas ────────────────────────────────────────────────────────

def _root() -> str:
    """Raíz del proyecto (dos niveles sobre este archivo)."""
    return os.path.abspath(os.path.dirname(__file__))


def _zona(nombre: str) -> str:
    ruta = os.path.join(_root(), "data", "stage", nombre)
    os.makedirs(ruta, exist_ok=True)
    return os.path.join(ruta, "wine_reviews.parquet")


ZONA_CRUDO          = property(lambda self: _zona("crudo"))
ARCHIVO_CRUDO       = lambda: _zona("crudo")
ARCHIVO_PROCESAMIENTO = lambda: _zona("procesamiento")
ARCHIVO_PROCESADO   = lambda: _zona("procesado")


# Columnas del dataset Wine Reviews
COLUMNAS_ESPERADAS = [
    "country", "description", "designation", "points", "price",
    "province", "region_1", "region_2", "taster_name",
    "taster_twitter_handle", "title", "variety", "winery",
]


# ── Zona CRUDO ────────────────────────────────────────────────────────────────

def guardar_zona_crudo(records: list[dict], log_fn=print) -> str:
    """
    Etapa 1 — Escribe los registros raw de PocketBase en la zona crudo.
    No aplica ninguna transformación: conserva los datos tal como llegaron.
    """
    ruta = ARCHIVO_CRUDO()
    log_fn(f"📥 [Zona Crudo] Guardando {len(records):,} registros raw...")

    df = pd.DataFrame(records)
    for col in COLUMNAS_ESPERADAS:
        if col not in df.columns:
            df[col] = None
    df = df[COLUMNAS_ESPERADAS]

    # Solo forzar tipos mínimos para que Parquet acepte el archivo
    df["points"] = pd.to_numeric(df["points"], errors="coerce").astype("Int64")
    df["price"]  = pd.to_numeric(df["price"],  errors="coerce").astype("float64")

    tabla = pa.Table.from_pandas(df, preserve_index=False)
    pq.write_table(tabla, ruta, compression="snappy")

    tam_kb = os.path.getsize(ruta) / 1024
    log_fn(f"   ✅ Zona Crudo → {ruta}")
    log_fn(f"   📊 Filas: {len(df):,}  |  Tamaño: {tam_kb:,.1f} KB")
    return ruta


# ── Zona PROCESAMIENTO ────────────────────────────────────────────────────────

def transformar_zona_procesamiento(log_fn=print) -> str:
    """
    Etapa 2 — Lee la zona crudo, aplica limpieza y normalización,
    escribe en la zona procesamiento.

    Transformaciones aplicadas:
    - Valores nulos en columnas de texto → cadena vacía ''
    - Texto en mayúsculas/minúsculas normalizado (strip)
    - Registros con points o price inválidos conservados pero marcados
    """
    origen  = ARCHIVO_CRUDO()
    destino = ARCHIVO_PROCESAMIENTO()

    if not os.path.exists(origen):
        raise FileNotFoundError(
            f"❌ Zona Crudo no encontrada: {origen}\n"
            "   Ejecuta guardar_zona_crudo() primero."
        )

    log_fn(f"🔧 [Zona Procesamiento] Limpiando y normalizando...")
    df = pq.read_table(origen).to_pandas()

    # Normalizar columnas de texto
    cols_texto = [c for c in COLUMNAS_ESPERADAS if c not in ("points", "price")]
    for col in cols_texto:
        df[col] = df[col].fillna("").astype(str).str.strip()

    # Forzar tipos numéricos
    df["points"] = pd.to_numeric(df["points"], errors="coerce").astype("Int64")
    df["price"]  = pd.to_numeric(df["price"],  errors="coerce").astype("float64")

    # Eliminar duplicados exactos
    antes = len(df)
    df = df.drop_duplicates()
    duplicados = antes - len(df)
    if duplicados > 0:
        log_fn(f"   🗑️  {duplicados:,} duplicados eliminados")

    tabla = pa.Table.from_pandas(df, preserve_index=False)
    pq.write_table(tabla, destino, compression="snappy")

    tam_kb = os.path.getsize(destino) / 1024
    log_fn(f"   ✅ Zona Procesamiento → {destino}")
    log_fn(f"   📊 Filas: {len(df):,}  |  Tamaño: {tam_kb:,.1f} KB")
    return destino


# ── Zona PROCESADO ────────────────────────────────────────────────────────────

def validar_zona_procesado(log_fn=print) -> str:
    """
    Etapa 3 — Lee la zona procesamiento, aplica validaciones de calidad
    y escribe en la zona procesado (datos listos para MonetDB).

    Validaciones:
    - points debe estar entre 80 y 100 (fuera de rango → eliminado)
    - price debe ser > 0 o nulo (negativo → nulo)
    - title no puede estar vacío (sin título → eliminado)
    """
    origen  = ARCHIVO_PROCESAMIENTO()
    destino = ARCHIVO_PROCESADO()

    if not os.path.exists(origen):
        raise FileNotFoundError(
            f"❌ Zona Procesamiento no encontrada: {origen}\n"
            "   Ejecuta transformar_zona_procesamiento() primero."
        )

    log_fn(f"✔️  [Zona Procesado] Validando calidad de datos...")
    df = pq.read_table(origen).to_pandas()
    total_antes = len(df)

    # Eliminar registros sin título
    df = df[df["title"].astype(str).str.strip() != ""]

    # Puntuación fuera de rango 80-100 → eliminar
    mask_pts = df["points"].notna() & ((df["points"] < 80) | (df["points"] > 100))
    eliminados_pts = mask_pts.sum()
    df = df[~mask_pts]
    if eliminados_pts > 0:
        log_fn(f"   ⚠️  {eliminados_pts:,} registros con points fuera de rango eliminados")

    # Precio negativo → nulo (conservar el registro)
    mask_precio = df["price"].notna() & (df["price"] <= 0)
    df.loc[mask_precio, "price"] = None
    if mask_precio.sum() > 0:
        log_fn(f"   ⚠️  {mask_precio.sum():,} precios inválidos corregidos a nulo")

    eliminados_total = total_antes - len(df)
    pct_validos = len(df) / total_antes * 100 if total_antes > 0 else 0
    log_fn(f"   📊 Calidad: {pct_validos:.2f}% válidos ({eliminados_total:,} eliminados de {total_antes:,})")

    tabla = pa.Table.from_pandas(df, preserve_index=False)
    pq.write_table(tabla, destino, compression="snappy")

    tam_kb = os.path.getsize(destino) / 1024
    log_fn(f"   ✅ Zona Procesado → {destino}")
    log_fn(f"   📊 Filas: {len(df):,}  |  Tamaño: {tam_kb:,.1f} KB")
    return destino


# ── Lectura genérica ──────────────────────────────────────────────────────────

def cargar_parquet(ruta: str | None = None) -> list[dict]:
    """
    Lee un archivo .parquet y devuelve lista de dicts.
    Si no se indica ruta, usa la zona procesado (lista para MonetDB).
    """
    if ruta is None:
        ruta = ARCHIVO_PROCESADO()

    if not os.path.exists(ruta):
        raise FileNotFoundError(
            f"❌ No se encontró el archivo Parquet en: {ruta}\n"
            "   Asegúrate de completar las tres zonas del pipeline."
        )

    print(f"📂 Cargando datos desde Parquet: {ruta}")
    tabla = pq.read_table(ruta)
    df    = tabla.to_pandas()

    # Convertir Int64 nullable a int/None que MonetDB entiende
    if "points" in df.columns:
        df["points"] = df["points"].where(df["points"].notna(), other=None)
        df["points"] = df["points"].apply(lambda x: int(x) if x is not None else None)

    records = df.where(pd.notna(df), other=None).to_dict(orient="records")
    print(f"   ✅ {len(records):,} registros cargados\n")
    return records


# ── Estado de zonas ───────────────────────────────────────────────────────────

def estado_zonas() -> dict:
    """Devuelve el estado de las tres zonas Parquet."""
    def _info(ruta: str) -> dict:
        if not os.path.exists(ruta):
            return {"existe": False, "ruta": ruta}
        tam_kb = os.path.getsize(ruta) / 1024
        try:
            meta = pq.read_metadata(ruta)
            filas = meta.num_rows
        except Exception:
            filas = 0
        return {"existe": True, "ruta": ruta, "tam_kb": round(tam_kb, 1), "filas": filas}

    return {
        "crudo":          _info(ARCHIVO_CRUDO()),
        "procesamiento":  _info(ARCHIVO_PROCESAMIENTO()),
        "procesado":      _info(ARCHIVO_PROCESADO()),
    }


# ── Compatibilidad con código previo ──────────────────────────────────────────

def guardar_parquet(records: list[dict], ruta: str | None = None, log_fn=print) -> str:
    """
    Alias de compatibilidad: ejecuta las tres zonas completas y retorna
    la ruta de la zona procesado (o la ruta indicada si se especifica).

    Código antiguo que llamaba guardar_parquet(records, PARQUET_FILE) sigue
    funcionando; ahora además genera las tres zonas intermedias.
    """
    guardar_zona_crudo(records, log_fn)
    transformar_zona_procesamiento(log_fn)
    validar_zona_procesado(log_fn)

    # Si el código externo pidió una ruta específica, copiar el procesado ahí
    if ruta is not None and ruta != ARCHIVO_PROCESADO():
        import shutil
        shutil.copy2(ARCHIVO_PROCESADO(), ruta)
        return os.path.abspath(ruta)

    return ARCHIVO_PROCESADO()


# ── Mostrar info ──────────────────────────────────────────────────────────────

def mostrar_info(ruta: str | None = None) -> None:
    """Muestra un resumen del archivo .parquet indicado (por defecto zona procesado)."""
    if ruta is None:
        ruta = ARCHIVO_PROCESADO()

    if not os.path.exists(ruta):
        print(f"⚠️  Archivo no encontrado: {ruta}")
        return

    meta   = pq.read_metadata(ruta)
    schema = pq.read_schema(ruta)
    tam_kb = os.path.getsize(ruta) / 1024

    print("\n" + "─" * 50)
    print(f"  📄 Archivo  : {os.path.abspath(ruta)}")
    print(f"  📏 Tamaño   : {tam_kb:,.1f} KB")
    print(f"  📊 Filas    : {meta.num_rows:,}")
    print(f"  🗂️  Columnas : {len(schema.names)}")
    print("─" * 50)
    print("  Esquema:")
    for campo in schema:
        print(f"    {campo.name:<30} {str(campo.type)}")
    print("─" * 50 + "\n")
