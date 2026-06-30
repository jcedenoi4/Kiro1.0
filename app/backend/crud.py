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
_analytics_cache: dict = {}
_CACHE_TTL = 300
_ANALYTICS_CACHE_TTL = 120
_rutinas_reviews_instaladas = False
_rutinas_clientes_instaladas = False
_rutinas_analitica_instaladas = False

def _conectar():
    return mdb.conectar_rapido()


def _asegurar_rutinas_reviews():
    global _rutinas_reviews_instaladas
    if _rutinas_reviews_instaladas:
        return
    conn = _conectar()
    cur = conn.cursor()
    try:
        from app.backend.monetdb_routines import instalar_rutinas_reviews
        instalar_rutinas_reviews(cur)
        _rutinas_reviews_instaladas = True
    finally:
        cur.close()


def _asegurar_rutinas_clientes():
    global _rutinas_clientes_instaladas
    if _rutinas_clientes_instaladas:
        return
    conn = _conectar()
    cur = conn.cursor()
    try:
        from app.backend.monetdb_routines import CLIENTE_ROUTINES
        for sql in CLIENTE_ROUTINES:
            cur.execute(sql)
        _rutinas_clientes_instaladas = True
    finally:
        cur.close()


def _asegurar_rutinas_analitica():
    global _rutinas_analitica_instaladas
    if _rutinas_analitica_instaladas:
        return
    conn = _conectar()
    cur = conn.cursor()
    try:
        from app.backend.monetdb_routines import ANALYTICS_ROUTINES
        for sql in ANALYTICS_ROUTINES:
            cur.execute(sql)
        _rutinas_analitica_instaladas = True
    finally:
        cur.close()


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


def dashboard_puntos() -> list[tuple]:
    _asegurar_rutinas_analitica()
    rows = _query("SELECT * FROM vt_dashboard_puntos()")
    return [(r["rango"], r["total"]) for r in rows]


def dashboard_precio() -> list[tuple]:
    _asegurar_rutinas_analitica()
    rows = _query("SELECT * FROM vt_dashboard_precio()")
    return [(r["rango"], r["total"]) for r in rows]


def dashboard_paises() -> list[tuple]:
    _asegurar_rutinas_analitica()
    rows = _query("SELECT * FROM vt_dashboard_paises()")
    return [(r["country"], r["total"]) for r in rows]


def dashboard_variedades() -> list[tuple]:
    _asegurar_rutinas_analitica()
    rows = _query("SELECT * FROM vt_dashboard_variedades()")
    return [(r["variety"], r["total"]) for r in rows]


def top_vinos_kpis(pais: str = "", variedad: str = "", puntos_min: int = 90) -> dict:
    _asegurar_rutinas_analitica()
    rows = _query(
        "SELECT * FROM vt_top_vinos_kpis(%s, %s, %s)",
        [pais or "", variedad or "", int(puntos_min or 0)]
    )
    return rows[0] if rows else {"total": 0, "avg_pts": 0, "avg_price": 0, "max_pts": 0}


def top_vinos(pais: str = "", variedad: str = "", puntos_min: int = 90,
              orden: str = "points", limite: int = 20) -> list[dict]:
    _asegurar_rutinas_analitica()
    rows = _query(
        "SELECT * FROM vt_top_vinos(%s, %s, %s, %s, %s)",
        [pais or "", variedad or "", int(puntos_min or 0), orden or "points", int(limite or 20)]
    )
    return rows[:int(limite or 20)]


def analytics_metric(metric: str, filtros: dict) -> list[dict]:
    _asegurar_rutinas_analitica()
    return _query(
        "SELECT * FROM vt_analytics_metric(%s, %s, %s, %s, %s, %s, %s, %s, %s)",
        [
            metric,
            filtros.get("pais") or "",
            filtros.get("variedad") or "",
            filtros.get("catador") or "",
            filtros.get("bodega") or "",
            int(filtros.get("puntos_min") if filtros.get("puntos_min") is not None else 80),
            int(filtros.get("puntos_max") if filtros.get("puntos_max") is not None else 100),
            float(filtros.get("precio_min") if filtros.get("precio_min") is not None else 0),
            float(filtros.get("precio_max") if filtros.get("precio_max") is not None else 5000),
        ],
    )


def _busqueda_params(filtros: dict) -> list:
    texto = (filtros.get("texto") or "").strip()
    return [
        f"%{texto.upper()}%" if texto else "",
        filtros.get("pais") or "",
        filtros.get("variedad") or "",
        filtros.get("catador") or "",
        filtros.get("bodega") or "",
        int(filtros.get("puntos_min") if filtros.get("puntos_min") is not None else 80),
        int(filtros.get("puntos_max") if filtros.get("puntos_max") is not None else 100),
        float(filtros.get("precio_min") if filtros.get("precio_min") is not None else 0),
        float(filtros.get("precio_max") if filtros.get("precio_max") is not None else 5000),
    ]


def buscar_avanzado(filtros: dict, limite: int = PAGE_SIZE, offset: int = 0) -> list[dict]:
    _asegurar_rutinas_analitica()
    rows = _query(
        "SELECT * FROM vt_busqueda_avanzada(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
        _busqueda_params(filtros) + [limite, offset],
    )
    return rows[int(offset):int(offset) + int(limite)]


def contar_busqueda_avanzada(filtros: dict) -> int:
    _asegurar_rutinas_analitica()
    rows = _query(
        "SELECT total FROM vt_count_busqueda_avanzada(%s, %s, %s, %s, %s, %s, %s, %s, %s)",
        _busqueda_params(filtros),
    )
    return rows[0]["total"] if rows else 0


def catadores_resumen() -> list[dict]:
    _asegurar_rutinas_analitica()
    return _query("SELECT * FROM vt_catadores_resumen()")


def catador_points(taster_name: str) -> list[int]:
    _asegurar_rutinas_analitica()
    rows = _query("SELECT points FROM vt_catador_points(%s)", [taster_name])
    return [r["points"] for r in rows]


def analytics_data(filtros: dict) -> dict:
    key = tuple(
        filtros.get(k)
        for k in ("pais", "variedad", "catador", "bodega", "puntos_min", "puntos_max", "precio_min", "precio_max")
    )
    now = time.time()
    cached = _analytics_cache.get(key)
    if cached and (now - cached["ts"]) < _ANALYTICS_CACHE_TTL:
        return cached["val"]

    hist = analytics_metric("hist_points", filtros)
    scatter = analytics_metric("scatter_price_points", filtros)
    precio_rango = analytics_metric("price_range", filtros)
    pts_variedad = analytics_metric("avg_points_variety", filtros)
    country_points = analytics_metric("top_country_points", filtros)
    variety_prices = analytics_metric("top_variety_price", filtros)
    heatmap = analytics_metric("heatmap_country_variety", filtros)

    boxplot = {}
    for row in country_points:
        boxplot.setdefault(row["label1"], []).append(row["value1"])

    violin = {}
    for row in variety_prices:
        violin.setdefault(row["label1"], []).append(row["value1"])

    val = {
        "pts_hist": [r["value1"] for r in hist],
        "scatter_data": [(r["value1"], r["value2"]) for r in scatter],
        "precio_rango": [(r["label1"], r["value1"], r["total"]) for r in precio_rango],
        "pts_variedad": [(r["label1"], r["value1"]) for r in pts_variedad],
        "top_paises": list(boxplot.keys())[:6],
        "boxplot_data": boxplot,
        "top_vars": list(violin.keys())[:6],
        "violin_data": violin,
        "precio_pais": [(r["label1"], r["value1"]) for r in analytics_metric("avg_price_country", filtros)],
        "pts_bodega": [(r["label1"], r["value1"], r["total"]) for r in analytics_metric("avg_points_winery", filtros)],
        "precio_catador": [(r["label1"], r["value1"], r["total"]) for r in analytics_metric("avg_price_taster", filtros)],
        "provincias": [(r["label1"], r["total"]) for r in analytics_metric("province_counts", filtros)],
        "treemap_vars": [(r["label1"], r["total"]) for r in analytics_metric("variety_counts", filtros)],
        "heatmap_raw": [(r["label1"], r["label2"], r["value1"]) for r in heatmap],
    }
    _analytics_cache[key] = {"ts": now, "val": val}
    return val


# ── fact_reviews ─────────────────────────────────────────────────

def get_reviews(limite=PAGE_SIZE, offset=0) -> list[dict]:
    _asegurar_rutinas_reviews()
    rows = _query(
        "SELECT * FROM vt_reviews(%s, %s)",
        [limite, offset]
    )
    return rows[int(offset):int(offset) + int(limite)]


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
    _asegurar_rutinas_reviews()
    if texto:
        pat = f"%{texto.upper()}%"
        rows = _query("SELECT total FROM vt_count_reviews(%s)", [pat])
        return rows[0]["total"] if rows else 0
    else:
        clave = "count_fact_reviews"
        now = time.time()
        # Usar cache solo si existe Y no ha expirado
        if clave in _count_cache and (now - _count_cache[clave]["ts"]) < _CACHE_TTL:
            return _count_cache[clave]["val"]
        rows = _query("SELECT total FROM vt_count_reviews('')")
        val = rows[0]["total"] if rows else 0
        _count_cache[clave] = {"val": val, "ts": now}
        return val


def get_review(id_review: int) -> dict | None:
    _asegurar_rutinas_reviews()
    rows = _query(
        "SELECT * FROM vt_get_review(%s)",
        [id_review]
    )
    return rows[0] if rows else None


def actualizar_review(id_review: int, points: int, price: float, description: str):
    _asegurar_rutinas_reviews()
    _ejecutar(
        "CALL vt_update_review(%s, %s, %s, %s)",
        [id_review, points, price, description]
    )


def actualizar_review_full(id_review: int, datos: dict):
    _asegurar_rutinas_reviews()
    _ejecutar(
        "CALL vt_update_review_full(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
        [
            id_review,
            datos.get("id_vino"),
            datos.get("id_pais"),
            datos.get("id_provincia"),
            datos.get("id_region"),
            datos.get("id_catador"),
            datos.get("id_bodega"),
            datos.get("id_variedad"),
            datos.get("id_designation"),
            datos.get("id_puntos"),
            datos.get("id_precio"),
            datos.get("points"),
            datos.get("price"),
            datos.get("description", ""),
        ]
    )


def eliminar_review(id_review: int):
    _asegurar_rutinas_reviews()
    _ejecutar("CALL vt_delete_review(%s)", [id_review])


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
    _asegurar_rutinas_reviews()
    pat = f"%{texto.upper()}%"
    rows = _query(
        "SELECT * FROM vt_search_reviews(%s, %s, %s)",
        [pat, limite, offset]
    )
    return rows[int(offset):int(offset) + int(limite)]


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
    _asegurar_rutinas_reviews()
    next_id = _next_id("fact_reviews", "id_review")
    _ejecutar(
        "CALL vt_insert_review(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
        [
            next_id,
            datos.get("id_vino"),
            datos.get("id_pais"),
            datos.get("id_provincia"),
            datos.get("id_region"),
            datos.get("id_catador"),
            datos.get("id_bodega"),
            datos.get("id_variedad"),
            datos.get("id_designation"),
            datos.get("id_puntos"),
            datos.get("id_precio"),
            datos.get("points"),
            datos.get("price"),
            datos.get("description", ""),
        ]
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
    _asegurar_rutinas_clientes()
    pat = f"%{texto.upper()}%" if texto else ""
    rows = _query(
        "SELECT * FROM vt_clientes(%s, %s, %s)",
        [pat, limite, offset]
    )
    return rows[int(offset):int(offset) + int(limite)]


def contar_clientes(texto: str = "") -> int:
    _asegurar_rutinas_clientes()
    pat = f"%{texto.upper()}%" if texto else ""
    rows = _query("SELECT total FROM vt_count_clientes(%s)", [pat])
    return rows[0]["total"] if rows else 0


def crear_cliente(nombre: str, email: str, empresa: str, telefono: str,
                  plan: str, fecha_inicio: str, fecha_vence: str) -> tuple[bool, str]:
    try:
        _asegurar_rutinas_clientes()
        rows = _query("SELECT COALESCE(MAX(id_cliente), 0) + 1 as next_id FROM clientes")
        next_id = rows[0]["next_id"] if rows else 1
        _ejecutar(
            "CALL vt_insert_cliente(%s, %s, %s, %s, %s, %s, %s, %s)",
            [next_id, nombre, email, empresa, telefono, plan, fecha_inicio, fecha_vence]
        )
        return True, "Cliente creado correctamente."
    except Exception as e:
        return False, str(e)


def editar_cliente(id_cliente: int, nombre: str, email: str, empresa: str,
                   telefono: str, plan: str, estado: str,
                   fecha_inicio: str, fecha_vence: str) -> tuple[bool, str]:
    try:
        _asegurar_rutinas_clientes()
        _ejecutar(
            "CALL vt_update_cliente(%s, %s, %s, %s, %s, %s, %s, %s, %s)",
            [id_cliente, nombre, email, empresa, telefono, plan, estado, fecha_inicio, fecha_vence]
        )
        return True, "Cliente actualizado."
    except Exception as e:
        return False, str(e)


def eliminar_cliente(id_cliente: int) -> tuple[bool, str]:
    try:
        _asegurar_rutinas_clientes()
        _ejecutar("CALL vt_delete_cliente(%s)", [id_cliente])
        return True, "Cliente eliminado."
    except Exception as e:
        return False, str(e)


def get_clientes_por_vencer(dias: int = 30) -> list:
    """Retorna clientes cuya suscripción vence en los próximos `dias` días."""
    try:
        _asegurar_rutinas_clientes()
        return _query(
            "SELECT * FROM vt_clientes_por_vencer(%s)",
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