"""
backend/pipeline.py
-------------------
Pipeline operativo de tres zonas Parquet:

  PocketBase → Zona Crudo → Zona Procesamiento → Zona Procesado → MonetDB

Cada zona se guarda en data/stage/<zona>/wine_reviews.parquet para
trazabilidad operativa completa entre origen, transformación y destino.

OPTIMIZACIONES:
- Generación sintética con COPY INTO (igual que carga principal)
- COPY INTO es 10-50x más rápido que executemany en MonetDB
"""

import sys
import os
import time
import requests
from contextlib import contextmanager

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import pocketbase as pb
import parquet_utils as pq_utils
import monetdb as mdb
import config

# Crear todas las carpetas de zonas al importar
for _zona in ("crudo", "procesamiento", "procesado"):
    os.makedirs(os.path.join(ROOT, "data", "stage", _zona), exist_ok=True)

# Ruta de compatibilidad (apunta a la zona procesado)
DATA_DIR     = os.path.join(ROOT, "data", "stage")
PARQUET_FILE = pq_utils.ARCHIVO_PROCESADO()


# ── Utilidad de timing ────────────────────────────────────────────────────────

@contextmanager
def _timer(nombre: str, log_fn):
    inicio = time.perf_counter()
    log_fn(f"⏱  [{nombre}] iniciado...")
    try:
        yield
    finally:
        elapsed = time.perf_counter() - inicio
        log_fn(f"🕐 [{nombre}] completado en {_fmt(elapsed)}")


def _fmt(s: float) -> str:
    if s >= 60:
        m = int(s // 60)
        return f"{m}m {s % 60:.1f}s"
    return f"{s:.2f}s"


# ── Estado ────────────────────────────────────────────────────────────────────

def estado_parquet() -> dict:
    """
    Retorna el estado de las tres zonas Parquet.
    La clave 'existe' refleja si la zona procesado está lista (usable por MonetDB).
    """
    zonas = pq_utils.estado_zonas()
    procesado = zonas.get("procesado", {})
    return {
        "existe":  procesado.get("existe", False),
        "ruta":    procesado.get("ruta", PARQUET_FILE),
        "tam_kb":  procesado.get("tam_kb", 0),
        "zonas":   zonas,          # detalle completo de las tres zonas
    }


def estado_monetdb() -> dict:
    try:
        conn = mdb.conectar()
        cur  = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM fact_reviews")
        total = cur.fetchone()[0]
        cur.close()
        conn.close()
        return {"corriendo": True, "registros": total}
    except Exception as e:
        return {"corriendo": False, "error": str(e)}


# ── Pasos individuales ────────────────────────────────────────────────────────

def extraer_pocketbase(log_fn=print) -> list:
    with _timer("Paso 1 · Extracción", log_fn):
        log_fn("🚀 Iniciando PocketBase...")
        pb.iniciar_pocketbase()
        session = requests.Session()
        token   = pb.get_token(session)
        log_fn("✅ Conectado a PocketBase")
        records = pb.fetch_all_records(session, token)
        log_fn(f"✅ {len(records):,} registros extraídos")
    return records


def convertir_parquet(records: list, log_fn=print) -> str:
    """
    Paso 2 — Tres etapas de zona Parquet:
      2a. Zona Crudo       → datos raw de PocketBase sin tocar
      2b. Zona Procesamiento → limpieza, normalización y deduplicación
      2c. Zona Procesado    → validación de calidad (rango puntos, precios)
    Retorna la ruta de la zona procesado (input de MonetDB).
    """
    with _timer("Paso 2 · Transformación (3 zonas)", log_fn):
        log_fn("── 2a. Zona Crudo: guardando datos raw...")
        pq_utils.guardar_zona_crudo(records, log_fn)

        log_fn("── 2b. Zona Procesamiento: limpiando y normalizando...")
        pq_utils.transformar_zona_procesamiento(log_fn)

        log_fn("── 2c. Zona Procesado: validando calidad...")
        ruta = pq_utils.validar_zona_procesado(log_fn)

        log_fn(f"✅ Tres zonas Parquet completadas → {ruta}")
    return ruta


def cargar_monetdb(log_fn=print):
    inicio = time.perf_counter()
    with _timer("Paso 3 · Carga", log_fn):
        ruta_procesado = pq_utils.ARCHIVO_PROCESADO()
        log_fn(f"📂 Leyendo desde Zona Procesado: {ruta_procesado}")
        records = pq_utils.cargar_parquet(ruta_procesado)

        log_fn("🗄️  Iniciando MonetDB...")
        mdb.iniciar_monetdb()
        conn = mdb.conectar()
        cur  = conn.cursor()

        log_fn("🏗️  Creando tablas...")
        mdb.crear_tablas(cur)

        log_fn("📦 Llenando dimensiones...")
        mapas = mdb.llenar_dimensiones(cur, records)

        mdb.llenar_fact_reviews(cur, records, mapas, log_fn)

        cur.close()
        conn.close()
        log_fn("✅ MonetDB cargado correctamente")

    duracion = time.perf_counter() - inicio
    try:
        from app.backend.crud import registrar_auditoria, crear_tabla_auditoria
        crear_tabla_auditoria()
        registrar_auditoria("Carga Parquet→MonetDB", "OK", len(records),
                            round(duracion, 2), f"Carga completada: {len(records):,} registros")
    except Exception:
        pass


def ejecutar_pipeline_completo(log_fn=print):
    inicio_total = time.perf_counter()
    log_fn("══════════════════════════════════")

    records = extraer_pocketbase(log_fn)
    log_fn("──────────────────────────────────")
    convertir_parquet(records, log_fn)
    log_fn("──────────────────────────────────")
    cargar_monetdb(log_fn)

    total = time.perf_counter() - inicio_total
    log_fn("══════════════════════════════════")
    log_fn(f"⏱  TIEMPO TOTAL DEL PIPELINE: {_fmt(total)}")
    log_fn("══════════════════════════════════")

    try:
        from app.backend.crud import registrar_auditoria, crear_tabla_auditoria
        crear_tabla_auditoria()
        registrar_auditoria("Pipeline Completo", "OK", len(records),
                            round(total, 2), f"Pipeline completo: {len(records):,} registros en {_fmt(total)}")
    except Exception:
        pass

    # Evaluación automática de alertas post-ETL (UC-12)
    try:
        from app.backend.alertas import evaluar_alertas, crear_tablas_alertas
        crear_tablas_alertas()
        log_fn("── Evaluando alertas personalizadas...")
        disparadas = evaluar_alertas(log_fn)
        if disparadas > 0:
            log_fn(f"🔔 {disparadas} alerta(s) disparada(s)")
        else:
            log_fn("✅ Ninguna alerta activada")
    except Exception as e:
        log_fn(f"⚠️  No se pudo evaluar alertas: {e}")


def resetear_monetdb(log_fn=print):
    inicio = time.perf_counter()
    with _timer("Reset BD", log_fn):
        try:
            conn = mdb.conectar()
            cur  = conn.cursor()
            tablas = [
                "fact_reviews",
                "dim_vino", "dim_pais", "dim_provincia", "dim_region",
                "dim_catador", "dim_bodega", "dim_variedad", "dim_designation",
                "dim_precio", "dim_puntos",
            ]
            log_fn("🗑️  Borrando datos de todas las tablas...")
            for t in tablas:
                t_ini = time.perf_counter()
                cur.execute(f"DELETE FROM {t}")
                log_fn(f"   ✓ {t} vaciada ({_fmt(time.perf_counter() - t_ini)})")
            cur.close()
            conn.close()
            log_fn("✅ Base de datos reseteada (tablas conservadas)")
        except Exception as e:
            log_fn(f"ERROR al resetear: {e}")
            raise

    try:
        from app.backend.crud import registrar_auditoria, crear_tabla_auditoria
        crear_tabla_auditoria()
        registrar_auditoria("Reset BD", "OK", 0, round(time.perf_counter() - inicio, 2),
                            "Base de datos reseteada correctamente")
    except Exception:
        pass


# ── Generación sintética optimizada con COPY INTO ─────────────────────────────

def generar_registros_sinteticos(n: int, log_fn=print):
    """
    Usa COPY INTO (igual que la carga principal) en vez de executemany.
    COPY INTO es 10-50x más rápido que INSERT/executemany en MonetDB.
    """
    import random

    BATCH = 50_000  # lotes grandes, COPY INTO lo maneja sin problema

    with _timer(f"Generación de {n:,} sintéticos", log_fn):
        try:
            conn = mdb.conectar()
            cur  = conn.cursor()

            log_fn("🔍 Cargando IDs de dimensiones...")

            def ids(tabla, col):
                cur.execute(f"SELECT {col} FROM {tabla}")
                return [r[0] for r in cur.fetchall()]

            id_vinos        = ids("dim_vino",        "id_vino")
            id_paises       = ids("dim_pais",         "id_pais")
            id_provincias   = ids("dim_provincia",    "id_provincia")
            id_regiones     = ids("dim_region",       "id_region")
            id_catadores    = ids("dim_catador",      "id_catador")
            id_bodegas      = ids("dim_bodega",       "id_bodega")
            id_variedades   = ids("dim_variedad",     "id_variedad")
            id_designations = ids("dim_designation",  "id_designation")

            if not id_vinos:
                log_fn("ERROR: No hay dimensiones cargadas. Ejecuta el pipeline primero.")
                return

            cur.execute("SELECT COALESCE(MAX(id_review), 0) FROM fact_reviews")
            base_id = cur.fetchone()[0]
            log_fn(f"📊 ID base: {base_id:,} — lotes de {BATCH:,} filas")

            COLS = [
                "id_review", "id_vino", "id_pais", "id_provincia", "id_region",
                "id_catador", "id_bodega", "id_variedad", "id_designation",
                "id_precio", "id_puntos", "points", "price", "description",
            ]
            DESC       = "Registro sintetico generado automaticamente."
            insertados = 0
            t_inicio   = time.perf_counter()

            while insertados < n:
                tam_lote = min(BATCH, n - insertados)

                lote = []
                for i in range(tam_lote):
                    points = random.randint(80, 100)
                    price  = round(random.uniform(5, 500), 2)
                    lote.append((
                        base_id + insertados + i + 1,
                        random.choice(id_vinos),
                        random.choice(id_paises),
                        random.choice(id_provincias),
                        random.choice(id_regiones),
                        random.choice(id_catadores),
                        random.choice(id_bodegas),
                        random.choice(id_variedades),
                        random.choice(id_designations),
                        mdb.get_rango_precio(price),
                        mdb.get_rango_puntos(points),
                        points,
                        price,
                        DESC,
                    ))

                t_lote  = time.perf_counter()
                mdb._copy_into(cur, "fact_reviews", COLS, lote)
                dt_lote = time.perf_counter() - t_lote

                insertados += tam_lote
                vel        = tam_lote / dt_lote if dt_lote > 0 else 0
                pct        = insertados / n * 100
                elapsed    = time.perf_counter() - t_inicio

                log_fn(
                    f"   ✓ {insertados:,}/{n:,} ({pct:.0f}%)  "
                    f"lote: {_fmt(dt_lote)} · {vel:,.0f} reg/s  "
                    f"total acumulado: {_fmt(elapsed)}"
                )

            cur.close()
            conn.close()

            total = time.perf_counter() - t_inicio
            log_fn(f"✅ {n:,} registros — velocidad media: {n/total:,.0f} reg/s")

            try:
                from app.backend.crud import registrar_auditoria, crear_tabla_auditoria
                crear_tabla_auditoria()
                registrar_auditoria("Generación Sintética", "OK", n,
                                    round(total, 2), f"{n:,} registros sintéticos generados")
            except Exception:
                pass

        except Exception as e:
            log_fn(f"ERROR al generar: {e}")
            raise