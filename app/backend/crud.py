"""
backend/crud.py
---------------
Operaciones CRUD para fact_reviews y las 10 dimensiones.
Paginación real en BD: solo se cargan PAGE_SIZE filas por vez.
Búsqueda server-side con LIKE para no traer todo a memoria.
"""

import sys
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import monetdb as mdb

PAGE_SIZE = 50

import time
_count_cache: dict = {}
_CACHE_TTL = 300

def _conectar():
    return mdb.conectar_rapido()


def _query(sql: str, params=None) -> list[dict]:
    conn = _conectar()
    cur  = conn.cursor()
    cur.execute(sql, params or [])
    cols  = [d[0] for d in cur.description]
    filas = cur.fetchall()
    cur.close()
    return [dict(zip(cols, fila)) for fila in filas]


def _next_id(tabla: str, id_col: str) -> int:
    rows = _query(f"SELECT COALESCE(MAX({id_col}), 0) + 1 as next_id FROM {tabla}")
    return rows[0]["next_id"]


def _ejecutar(sql: str, params=None):
    conn = _conectar()
    cur  = conn.cursor()
    try:
        cur.execute(sql, params or [])
        _count_cache.clear()
    finally:
        cur.close()


def get_opciones_dimension(tabla: str, id_col: str, val_col: str, limite: int = 50, texto: str = "") -> list[tuple]:
    if texto:
        pat = f"%{texto.upper()}%"
        rows = _query(
            f"SELECT {id_col}, {val_col} FROM {tabla} "
            f"WHERE UPPER(CAST({val_col} AS VARCHAR)) LIKE %s "
            f"ORDER BY {val_col} LIMIT %s",
            [pat, limite]
        )
    else:
        rows = _query(
            f"SELECT {id_col}, {val_col} FROM {tabla} ORDER BY {val_col} LIMIT %s",
            [limite]
        )
    return [(r[id_col], r[val_col]) for r in rows]


# ── fact_reviews ─────────────────────────────────────────────────

def get_reviews(limite=PAGE_SIZE, offset=0) -> list[dict]:
    return _query(
        """
        SELECT
            fr.id_review,
            dv.title        AS vino,
            dp.country      AS pais,
            dprov.province  AS provincia,
            dr.region_1     AS region,
            dc.taster_name  AS catador,
            db.winery       AS bodega,
            dvar.variety    AS variedad,
            ddes.designation,
            dpr.rango       AS precio_rango,
            dpu.rango       AS puntos_rango,
            fr.points,
            fr.price,
            fr.description
        FROM fact_reviews fr
        LEFT JOIN dim_vino        dv    ON fr.id_vino        = dv.id_vino
        LEFT JOIN dim_pais        dp    ON fr.id_pais        = dp.id_pais
        LEFT JOIN dim_provincia   dprov ON fr.id_provincia   = dprov.id_provincia
        LEFT JOIN dim_region      dr    ON fr.id_region      = dr.id_region
        LEFT JOIN dim_catador     dc    ON fr.id_catador     = dc.id_catador
        LEFT JOIN dim_bodega      db    ON fr.id_bodega      = db.id_bodega
        LEFT JOIN dim_variedad    dvar  ON fr.id_variedad    = dvar.id_variedad
        LEFT JOIN dim_designation ddes  ON fr.id_designation = ddes.id_designation
        LEFT JOIN dim_precio      dpr   ON fr.id_precio      = dpr.id_precio
        LEFT JOIN dim_puntos      dpu   ON fr.id_puntos      = dpu.id_puntos
        ORDER BY fr.id_review
        LIMIT %s OFFSET %s
        """,
        [limite, offset]
    )


def get_rango_precio(price: float) -> int | None:
    if not price:
        return None
    if price <= 20:   return 1
    elif price <= 50: return 2
    elif price <= 100: return 3
    else:             return 4


def get_rango_puntos(points: int) -> int | None:
    if not points:
        return None
    if points <= 85:  return 1
    elif points <= 90: return 2
    elif points <= 95: return 3
    else:             return 4


def contar_reviews(texto: str = "") -> int:
    if texto:
        pat = f"%{texto.upper()}%"
        rows = _query(
            """
            SELECT COUNT(*) as total
            FROM fact_reviews fr
            LEFT JOIN dim_vino      dv   ON fr.id_vino    = dv.id_vino
            LEFT JOIN dim_pais      dp   ON fr.id_pais    = dp.id_pais
            LEFT JOIN dim_catador   dc   ON fr.id_catador = dc.id_catador
            LEFT JOIN dim_bodega    db   ON fr.id_bodega  = db.id_bodega
            LEFT JOIN dim_variedad  dvar ON fr.id_variedad = dvar.id_variedad
            WHERE
                UPPER(CAST(fr.id_review AS VARCHAR)) LIKE %s
                OR UPPER(dv.title)       LIKE %s
                OR UPPER(dp.country)     LIKE %s
                OR UPPER(dc.taster_name) LIKE %s
                OR UPPER(db.winery)      LIKE %s
                OR UPPER(dvar.variety)   LIKE %s
                OR UPPER(CAST(fr.points AS VARCHAR)) LIKE %s
                OR UPPER(CAST(fr.price  AS VARCHAR)) LIKE %s
            """,
            [pat] * 8
        )
        return rows[0]["total"] if rows else 0
    else:
        clave = "count_fact_reviews"
        now = time.time()
        # Usar cache solo si existe Y no ha expirado
        if clave in _count_cache and (now - _count_cache[clave]["ts"]) < _CACHE_TTL:
            return _count_cache[clave]["val"]
        rows = _query("SELECT COUNT(*) as total FROM fact_reviews")
        val = rows[0]["total"] if rows else 0
        _count_cache[clave] = {"val": val, "ts": now}
        return val


def get_review(id_review: int) -> dict | None:
    rows = _query(
        "SELECT id_review, id_vino, id_pais, id_provincia, id_region, "
        "id_catador, id_bodega, id_variedad, id_designation, "
        "id_puntos, id_precio, points, price, description "
        "FROM fact_reviews WHERE id_review = %s",
        [id_review]
    )
    return rows[0] if rows else None


def actualizar_review(id_review: int, points: int, price: float, description: str):
    _ejecutar(
        "UPDATE fact_reviews SET points=%s, price=%s, description=%s WHERE id_review=%s",
        [points, price, description, id_review]
    )


def eliminar_review(id_review: int):
    _ejecutar("DELETE FROM fact_reviews WHERE id_review = %s", [id_review])


# ── Dimensiones genéricas ─────────────────────────────────────────

DIMENSIONES = {
    "dim_pais":        ("id_pais",        ["country"]),
    "dim_provincia":   ("id_provincia",   ["province"]),
    "dim_region":      ("id_region",      ["region_1", "region_2"]),
    "dim_catador":     ("id_catador",     ["taster_name", "taster_twitter_handle"]),
    "dim_bodega":      ("id_bodega",      ["winery"]),
    "dim_variedad":    ("id_variedad",    ["variety"]),
    "dim_designation": ("id_designation", ["designation"]),
    "dim_vino":        ("id_vino",        ["title"]),
    "dim_precio":      ("id_precio",      ["rango", "precio_min", "precio_max"]),
    "dim_puntos":      ("id_puntos",      ["rango", "puntos_min", "puntos_max"]),
}


def get_dimension(tabla: str, limite=PAGE_SIZE, offset=0) -> list[dict]:
    return _query(
        f"SELECT * FROM {tabla} ORDER BY 1 LIMIT %s OFFSET %s",
        [limite, offset]
    )


def buscar_dimension(tabla: str, texto: str, limite=PAGE_SIZE, offset=0) -> list[dict]:
    if tabla not in DIMENSIONES:
        return []
    id_col, campos = DIMENSIONES[tabla]
    columnas = [id_col] + campos
    pat = f"%{texto.upper()}%"
    condiciones = " OR ".join([f"UPPER(CAST({c} AS VARCHAR)) LIKE %s" for c in columnas])
    params = [pat] * len(columnas) + [limite, offset]
    return _query(
        f"SELECT * FROM {tabla} WHERE {condiciones} ORDER BY 1 LIMIT %s OFFSET %s",
        params
    )


def contar_dimension(tabla: str, texto: str = "") -> int:
    if texto:
        if tabla not in DIMENSIONES:
            return 0
        id_col, campos = DIMENSIONES[tabla]
        columnas = [id_col] + campos
        pat = f"%{texto.upper()}%"
        condiciones = " OR ".join([f"UPPER(CAST({c} AS VARCHAR)) LIKE %s" for c in columnas])
        rows = _query(
            f"SELECT COUNT(*) as total FROM {tabla} WHERE {condiciones}",
            [pat] * len(columnas)
        )
        return rows[0]["total"] if rows else 0
    else:
        clave = f"count_{tabla}"
        now = time.time()
        # Usar cache solo si existe Y no ha expirado
        if clave in _count_cache and (now - _count_cache[clave]["ts"]) < _CACHE_TTL:
            return _count_cache[clave]["val"]
        rows = _query(f"SELECT COUNT(*) as total FROM {tabla}")
        val = rows[0]["total"] if rows else 0
        _count_cache[clave] = {"val": val, "ts": now}
        return val


def buscar_reviews(texto: str, limite=PAGE_SIZE, offset=0) -> list[dict]:
    pat = f"%{texto.upper()}%"
    return _query(
        """
        SELECT
            fr.id_review,
            dv.title        AS vino,
            dp.country      AS pais,
            dprov.province  AS provincia,
            dr.region_1     AS region,
            dc.taster_name  AS catador,
            db.winery       AS bodega,
            dvar.variety    AS variedad,
            ddes.designation,
            dpr.rango       AS precio_rango,
            dpu.rango       AS puntos_rango,
            fr.points,
            fr.price,
            fr.description
        FROM fact_reviews fr
        LEFT JOIN dim_vino        dv    ON fr.id_vino        = dv.id_vino
        LEFT JOIN dim_pais        dp    ON fr.id_pais        = dp.id_pais
        LEFT JOIN dim_provincia   dprov ON fr.id_provincia   = dprov.id_provincia
        LEFT JOIN dim_region      dr    ON fr.id_region      = dr.id_region
        LEFT JOIN dim_catador     dc    ON fr.id_catador     = dc.id_catador
        LEFT JOIN dim_bodega      db    ON fr.id_bodega      = db.id_bodega
        LEFT JOIN dim_variedad    dvar  ON fr.id_variedad    = dvar.id_variedad
        LEFT JOIN dim_designation ddes  ON fr.id_designation = ddes.id_designation
        LEFT JOIN dim_precio      dpr   ON fr.id_precio      = dpr.id_precio
        LEFT JOIN dim_puntos      dpu   ON fr.id_puntos      = dpu.id_puntos
        WHERE
            UPPER(CAST(fr.id_review AS VARCHAR)) LIKE %s
            OR UPPER(dv.title)        LIKE %s
            OR UPPER(dp.country)      LIKE %s
            OR UPPER(dc.taster_name)  LIKE %s
            OR UPPER(db.winery)       LIKE %s
            OR UPPER(dvar.variety)    LIKE %s
            OR UPPER(CAST(fr.points AS VARCHAR)) LIKE %s
            OR UPPER(CAST(fr.price  AS VARCHAR)) LIKE %s
        ORDER BY fr.id_review
        LIMIT %s OFFSET %s
        """,
        [pat] * 8 + [limite, offset]
    )


def get_dimension_row(tabla: str, id_col: str, id_val: int) -> dict | None:
    rows = _query(f"SELECT * FROM {tabla} WHERE {id_col} = %s", [id_val])
    return rows[0] if rows else None


def eliminar_dimension_row(tabla: str, id_col: str, id_val: int):
    _ejecutar(f"DELETE FROM {tabla} WHERE {id_col} = %s", [id_val])


def crear_review(datos: dict) -> int:
    """
    Crea una nueva reseña en fact_reviews.
    datos debe contener: id_vino, id_pais, id_provincia, id_region,
    id_catador, id_bodega, id_variedad, id_designation,
    id_puntos, id_precio, points, price, description
    Retorna el id_review generado.
    """
    next_id = _next_id("fact_reviews", "id_review")
    datos_con_id = {"id_review": next_id, **datos}
    cols = ", ".join(datos_con_id.keys())
    placeholders = ", ".join(["%s"] * len(datos_con_id))
    _ejecutar(
        f"INSERT INTO fact_reviews ({cols}) VALUES ({placeholders})",
        list(datos_con_id.values())
    )
    return next_id


# ── Auditoría ETL ─────────────────────────────────────────────────

def crear_tabla_auditoria():
    """Crea la tabla auditoria_etl si no existe."""
    try:
        conn = _conectar()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM sys.tables WHERE name = 'auditoria_etl' AND system = FALSE")
        if cur.fetchone()[0] == 0:
            cur.execute("""
                CREATE TABLE auditoria_etl (
                    id_auditoria  INT PRIMARY KEY,
                    tipo_operacion VARCHAR(50),
                    estado        VARCHAR(20),
                    registros_procesados INT,
                    duracion_seg  DOUBLE,
                    mensaje       VARCHAR(2000),
                    usuario       VARCHAR(100),
                    ejecutado_en  TIMESTAMP
                )
            """)
        cur.close()
        conn.close()
    except Exception as e:
        print(f"⚠️  No se pudo crear tabla auditoria_etl: {e}")


def registrar_auditoria(tipo: str, estado: str, registros: int, duracion: float,
                        mensaje: str, usuario: str = "sistema"):
    """Inserta un registro en auditoria_etl."""
    try:
        rows = _query("SELECT COALESCE(MAX(id_auditoria), 0) + 1 as next_id FROM auditoria_etl")
        next_id = rows[0]["next_id"] if rows else 1
        _ejecutar(
            "INSERT INTO auditoria_etl "
            "(id_auditoria, tipo_operacion, estado, registros_procesados, duracion_seg, mensaje, usuario, ejecutado_en) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, NOW())",
            [next_id, tipo, estado, registros, duracion, mensaje[:2000], usuario]
        )
    except Exception as e:
        print(f"⚠️  No se pudo registrar auditoría: {e}")


def get_auditoria(limite: int = 200) -> list:
    try:
        return _query(
            "SELECT id_auditoria, tipo_operacion, estado, registros_procesados, "
            "duracion_seg, mensaje, usuario, ejecutado_en "
            "FROM auditoria_etl ORDER BY ejecutado_en DESC LIMIT %s",
            [limite]
        )
    except Exception:
        return []


# ── Clientes y Suscripciones ──────────────────────────────────────

def crear_tablas_clientes():
    """Crea las tablas clientes y suscripciones si no existen."""
    try:
        conn = _conectar()
        cur = conn.cursor()

        cur.execute("SELECT COUNT(*) FROM sys.tables WHERE name = 'clientes' AND system = FALSE")
        if cur.fetchone()[0] == 0:
            cur.execute("""
                CREATE TABLE clientes (
                    id_cliente   INT PRIMARY KEY,
                    nombre       VARCHAR(200) NOT NULL,
                    email        VARCHAR(200),
                    empresa      VARCHAR(200),
                    telefono     VARCHAR(50),
                    plan         VARCHAR(20) NOT NULL,
                    estado       VARCHAR(20) NOT NULL,
                    fecha_inicio DATE,
                    fecha_vence  DATE,
                    creado_en    TIMESTAMP
                )
            """)

        cur.close()
        conn.close()
    except Exception as e:
        print(f"⚠️  No se pudieron crear tablas de clientes: {e}")


def get_clientes(limite: int = 200, offset: int = 0, texto: str = "") -> list:
    if texto:
        pat = f"%{texto.upper()}%"
        return _query(
            "SELECT id_cliente, nombre, email, empresa, telefono, plan, estado, "
            "fecha_inicio, fecha_vence, creado_en FROM clientes "
            "WHERE UPPER(nombre) LIKE %s OR UPPER(email) LIKE %s OR UPPER(empresa) LIKE %s "
            "ORDER BY id_cliente LIMIT %s OFFSET %s",
            [pat, pat, pat, limite, offset]
        )
    return _query(
        "SELECT id_cliente, nombre, email, empresa, telefono, plan, estado, "
        "fecha_inicio, fecha_vence, creado_en FROM clientes "
        "ORDER BY id_cliente LIMIT %s OFFSET %s",
        [limite, offset]
    )


def contar_clientes(texto: str = "") -> int:
    if texto:
        pat = f"%{texto.upper()}%"
        rows = _query(
            "SELECT COUNT(*) as c FROM clientes "
            "WHERE UPPER(nombre) LIKE %s OR UPPER(email) LIKE %s OR UPPER(empresa) LIKE %s",
            [pat, pat, pat]
        )
    else:
        rows = _query("SELECT COUNT(*) as c FROM clientes")
    return rows[0]["c"] if rows else 0


def crear_cliente(nombre: str, email: str, empresa: str, telefono: str,
                  plan: str, fecha_inicio: str, fecha_vence: str) -> tuple[bool, str]:
    try:
        rows = _query("SELECT COALESCE(MAX(id_cliente), 0) + 1 as next_id FROM clientes")
        next_id = rows[0]["next_id"] if rows else 1
        _ejecutar(
            "INSERT INTO clientes (id_cliente, nombre, email, empresa, telefono, plan, estado, "
            "fecha_inicio, fecha_vence, creado_en) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,NOW())",
            [next_id, nombre, email, empresa, telefono, plan, "Activo", fecha_inicio, fecha_vence]
        )
        return True, "Cliente creado correctamente."
    except Exception as e:
        return False, str(e)


def editar_cliente(id_cliente: int, nombre: str, email: str, empresa: str,
                   telefono: str, plan: str, estado: str,
                   fecha_inicio: str, fecha_vence: str) -> tuple[bool, str]:
    try:
        _ejecutar(
            "UPDATE clientes SET nombre=%s, email=%s, empresa=%s, telefono=%s, "
            "plan=%s, estado=%s, fecha_inicio=%s, fecha_vence=%s WHERE id_cliente=%s",
            [nombre, email, empresa, telefono, plan, estado, fecha_inicio, fecha_vence, id_cliente]
        )
        return True, "Cliente actualizado."
    except Exception as e:
        return False, str(e)


def eliminar_cliente(id_cliente: int) -> tuple[bool, str]:
    try:
        _ejecutar("DELETE FROM clientes WHERE id_cliente=%s", [id_cliente])
        return True, "Cliente eliminado."
    except Exception as e:
        return False, str(e)


def get_clientes_por_vencer(dias: int = 30) -> list:
    """Retorna clientes cuya suscripción vence en los próximos `dias` días."""
    try:
        return _query(
            "SELECT id_cliente, nombre, email, empresa, plan, estado, fecha_vence "
            "FROM clientes WHERE estado = 'Activo' "
            "AND fecha_vence IS NOT NULL "
            "AND fecha_vence <= CURRENT_DATE + INTERVAL '%s' DAY "
            "AND fecha_vence >= CURRENT_DATE "
            "ORDER BY fecha_vence",
            [dias]
        )
    except Exception:
        return []


# ── Exportaciones ─────────────────────────────────────────────────

def crear_tabla_exportaciones():
    """Crea la tabla historial_exportaciones si no existe."""
    try:
        conn = _conectar()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM sys.tables WHERE name = 'historial_exportaciones' AND system = FALSE")
        if cur.fetchone()[0] == 0:
            cur.execute("""
                CREATE TABLE historial_exportaciones (
                    id_exportacion INT PRIMARY KEY,
                    nombre_archivo VARCHAR(300),
                    formato        VARCHAR(10),
                    tabla_origen   VARCHAR(100),
                    filtros        VARCHAR(1000),
                    registros      INT,
                    usuario        VARCHAR(100),
                    exportado_en   TIMESTAMP
                )
            """)
        cur.close()
        conn.close()
    except Exception as e:
        print(f"⚠️  No se pudo crear tabla exportaciones: {e}")


def registrar_exportacion(nombre_archivo: str, formato: str, tabla_origen: str,
                          filtros: str, registros: int, usuario: str):
    try:
        rows = _query("SELECT COALESCE(MAX(id_exportacion), 0) + 1 as next_id FROM historial_exportaciones")
        next_id = rows[0]["next_id"] if rows else 1
        _ejecutar(
            "INSERT INTO historial_exportaciones "
            "(id_exportacion, nombre_archivo, formato, tabla_origen, filtros, registros, usuario, exportado_en) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s,NOW())",
            [next_id, nombre_archivo, formato, tabla_origen, filtros[:1000], registros, usuario]
        )
    except Exception as e:
        print(f"⚠️  No se pudo registrar exportación: {e}")


def get_historial_exportaciones(limite: int = 100) -> list:
    try:
        return _query(
            "SELECT id_exportacion, nombre_archivo, formato, tabla_origen, "
            "filtros, registros, usuario, exportado_en "
            "FROM historial_exportaciones ORDER BY exportado_en DESC LIMIT %s",
            [limite]
        )
    except Exception:
        return []


# ── Búsquedas favoritas ───────────────────────────────────────────

def crear_tabla_busquedas():
    """Crea la tabla busquedas_favoritas si no existe."""
    try:
        conn = _conectar()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM sys.tables WHERE name = 'busquedas_favoritas' AND system = FALSE")
        if cur.fetchone()[0] == 0:
            cur.execute("""
                CREATE TABLE busquedas_favoritas (
                    id_busqueda  INT PRIMARY KEY,
                    nombre       VARCHAR(200) NOT NULL,
                    filtros_json VARCHAR(2000),
                    usuario      VARCHAR(100),
                    creado_en    TIMESTAMP
                )
            """)
        cur.close()
        conn.close()
    except Exception as e:
        print(f"⚠️  No se pudo crear tabla busquedas_favoritas: {e}")


def guardar_busqueda(nombre: str, filtros_json: str, usuario: str) -> tuple[bool, str]:
    try:
        rows = _query("SELECT COALESCE(MAX(id_busqueda), 0) + 1 as next_id FROM busquedas_favoritas")
        next_id = rows[0]["next_id"] if rows else 1
        _ejecutar(
            "INSERT INTO busquedas_favoritas (id_busqueda, nombre, filtros_json, usuario, creado_en) "
            "VALUES (%s,%s,%s,%s,NOW())",
            [next_id, nombre, filtros_json[:2000], usuario]
        )
        return True, "Búsqueda guardada."
    except Exception as e:
        return False, str(e)


def get_busquedas_favoritas(usuario: str = "") -> list:
    try:
        if usuario:
            return _query(
                "SELECT id_busqueda, nombre, filtros_json, usuario, creado_en "
                "FROM busquedas_favoritas WHERE usuario=%s ORDER BY creado_en DESC",
                [usuario]
            )
        return _query(
            "SELECT id_busqueda, nombre, filtros_json, usuario, creado_en "
            "FROM busquedas_favoritas ORDER BY creado_en DESC LIMIT 50"
        )
    except Exception:
        return []


def eliminar_busqueda(id_busqueda: int) -> tuple[bool, str]:
    try:
        _ejecutar("DELETE FROM busquedas_favoritas WHERE id_busqueda=%s", [id_busqueda])
        return True, "Búsqueda eliminada."
    except Exception as e:
        return False, str(e)