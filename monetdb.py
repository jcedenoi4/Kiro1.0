"""
monetdb.py  —  carga masiva con COPY INTO
"""

import math
import time
import os
import tempfile
import csv
import pymonetdb
import config


# ── Conexión ──────────────────────────────────────────────────────────────────

def iniciar_monetdb():
    """
    Inicia MonetDB si no está corriendo.
    En Docker, MonetDB ya corre como servicio separado — solo verifica conexión.
    En Windows local, lanza el .exe directamente.
    """
    import socket, subprocess, os
    # Verificar si ya está disponible
    try:
        s = socket.create_connection((config.MONETDB_HOST, config.MONETDB_PORT), timeout=2)
        s.close()
        print("✅ MonetDB ya estaba corriendo")
        return None
    except:
        pass

    # En Docker no hay .exe local — esperar a que el servicio esté listo
    if not os.path.exists(config.MONETDB_EXE):
        print("ℹ️  Modo Docker: esperando a que MonetDB esté disponible...")
        for i in range(20):
            time.sleep(3)
            try:
                s = socket.create_connection((config.MONETDB_HOST, config.MONETDB_PORT), timeout=2)
                s.close()
                print("✅ MonetDB disponible")
                return None
            except:
                print(f"   Esperando MonetDB... ({i+1}/20)")
        raise Exception("❌ No se pudo conectar a MonetDB")

    # Modo local Windows: lanzar el .exe
    print("🚀 Iniciando MonetDB...")
    proceso = subprocess.Popen(
        [config.MONETDB_EXE, f"--dbpath={config.MONETDB_DBPATH}",
         "--set", f"mapi_port={config.MONETDB_PORT}"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    for i in range(10):
        time.sleep(2)
        try:
            s = socket.create_connection((config.MONETDB_HOST, config.MONETDB_PORT), timeout=2)
            s.close()
            print("✅ MonetDB iniciado correctamente")
            return proceso
        except:
            print(f"   Esperando... ({i+1}/10)")
    raise Exception("❌ No se pudo iniciar MonetDB")


def conectar():
    conn = pymonetdb.connect(
        hostname=config.MONETDB_HOST,
        port=config.MONETDB_PORT,
        database=config.MONETDB_DB,
        username=config.MONETDB_USER,
        password=config.MONETDB_PASS,
        autocommit=True,
    )
    return conn


# ── Conexión persistente (singleton) ─────────────────────────────────────────
# En lugar de abrir/cerrar una conexión por cada query (150-200ms cada vez),
# reutilizamos una sola conexión persistente con reconexión automática.

_conn_persistente = None
_conn_lock = None


def _get_lock():
    global _conn_lock
    if _conn_lock is None:
        import threading
        _conn_lock = threading.Lock()
    return _conn_lock


def conectar_rapido():
    """
    Retorna la conexión persistente, reconectando si fue cerrada.
    Es ~100x más rápido que conectar() porque no negocia la conexión cada vez.
    """
    global _conn_persistente
    with _get_lock():
        if _conn_persistente is None:
            _conn_persistente = conectar()
            return _conn_persistente
        # Verificar que sigue viva
        try:
            cur = _conn_persistente.cursor()
            cur.execute("SELECT 1")
            cur.close()
            return _conn_persistente
        except Exception:
            try:
                _conn_persistente.close()
            except Exception:
                pass
            _conn_persistente = conectar()
            return _conn_persistente


# ── Utilidades ────────────────────────────────────────────────────────────────

_NULOS = {"", "nan", "none", "na", "<na>", "nat", "null", "n/a"}

def safe(value):
    """
    Limpia valores del Parquet que vienen con comillas envolventes.
    Casos reales:
      'Vulka Bianco'  -> Vulka Bianco
      "Vintner Reserve" -> Vintner Reserve
      '' o "" -> None
    """
    if value is None:
        return None
    try:
        if isinstance(value, float) and math.isnan(value):
            return None
    except Exception:
        pass
    try:
        s = str(value).strip()
    except Exception:
        return None
    if len(s) >= 2 and s[0] == "'" and s[-1] == "'":
        s = s[1:-1].strip()
    elif len(s) >= 2 and s[0] == '"' and s[-1] == '"':
        s = s[1:-1].strip()
    if s.lower() in _NULOS:
        return None
    return s if s else None


def _fmt(s: float) -> str:
    if s >= 60:
        m = int(s // 60)
        return f"{m}m {s % 60:.1f}s"
    return f"{s:.2f}s"


def get_rango_precio(price):
    # Devuelve -1 cuando no hay precio (centinela para MonetDB COPY INTO)
    if price is None: return -1
    if price <= 20:   return 1
    if price <= 50:   return 2
    if price <= 100:  return 3
    return 4


def get_rango_puntos(points):
    # Devuelve -1 cuando no hay puntos (centinela para MonetDB COPY INTO)
    if points is None: return -1
    if points <= 85:   return 1
    if points <= 90:   return 2
    if points <= 95:   return 3
    return 4


def tabla_existe(cur, nombre):
    cur.execute(
        "SELECT COUNT(*) FROM sys.tables WHERE name = %s AND system = FALSE",
        (nombre,)
    )
    return cur.fetchone()[0] > 0


# ── COPY INTO helper ──────────────────────────────────────────────────────────
# MonetDB no acepta \N ni vacío como NULL en columnas INT via COPY INTO.
# Solución: todos los None en columnas INT se convierten a -1 antes de llegar
# aquí. Las columnas VARCHAR aceptan "" como vacío sin problema.

def _copy_into(cur, tabla, columnas: list, filas: list) -> float:
    if not filas:
        return 0.0

    tmp = tempfile.NamedTemporaryFile(
        mode="w", suffix=".csv", delete=False,
        newline="", encoding="utf-8"
    )
    writer = csv.writer(tmp, delimiter="|", quotechar='"', quoting=csv.QUOTE_MINIMAL)
    for fila in filas:
        writer.writerow(["" if v is None else v for v in fila])
    tmp.close()

    ruta = tmp.name.replace("\\", "/")

    t = time.perf_counter()
    cur.execute(
        f"COPY INTO {tabla} ({', '.join(columnas)}) "
        f"FROM '{ruta}' "
        f"USING DELIMITERS '|','\\n','\"' "
        f"NULL AS ''"
    )
    elapsed = time.perf_counter() - t

    try:
        os.unlink(tmp.name)
    except Exception:
        pass

    return elapsed


# ── Tablas ────────────────────────────────────────────────────────────────────

def crear_tablas(cur):
    print("🏗️  Verificando tablas en MonetDB...")
    definiciones = [
        ("dim_pais",
         "CREATE TABLE dim_pais (id_pais INT PRIMARY KEY, country VARCHAR(100) NOT NULL)"),
        ("dim_provincia",
         "CREATE TABLE dim_provincia (id_provincia INT PRIMARY KEY, province VARCHAR(100) NOT NULL)"),
        ("dim_region",
         # region_2 puede ser vacío → sin NOT NULL
         "CREATE TABLE dim_region (id_region INT PRIMARY KEY, region_1 VARCHAR(100) NOT NULL, region_2 VARCHAR(100))"),
        ("dim_catador",
         # taster_twitter_handle puede ser vacío → sin NOT NULL
         "CREATE TABLE dim_catador (id_catador INT PRIMARY KEY, taster_name VARCHAR(100) NOT NULL, taster_twitter_handle VARCHAR(100))"),
        ("dim_bodega",
         "CREATE TABLE dim_bodega (id_bodega INT PRIMARY KEY, winery VARCHAR(200) NOT NULL)"),
        ("dim_variedad",
         "CREATE TABLE dim_variedad (id_variedad INT PRIMARY KEY, variety VARCHAR(100) NOT NULL)"),
        ("dim_designation",
         # designation puede ser vacío → sin NOT NULL
         "CREATE TABLE dim_designation (id_designation INT PRIMARY KEY, designation VARCHAR(300))"),
        ("dim_vino",
         "CREATE TABLE dim_vino (id_vino INT PRIMARY KEY, title VARCHAR(500) NOT NULL)"),
        ("dim_precio",
         "CREATE TABLE dim_precio (id_precio INT PRIMARY KEY, rango VARCHAR(50), precio_min DOUBLE, precio_max DOUBLE)"),
        ("dim_puntos",
         "CREATE TABLE dim_puntos (id_puntos INT PRIMARY KEY, rango VARCHAR(50), puntos_min INT, puntos_max INT)"),
        ("fact_reviews",
         """CREATE TABLE fact_reviews (
            id_review      INT PRIMARY KEY,
            id_vino        INT,
            id_pais        INT,
            id_provincia   INT,
            id_region      INT,
            id_catador     INT,
            id_bodega      INT,
            id_variedad    INT,
            id_designation INT,
            id_precio      INT,
            id_puntos      INT,
            points         INT,
            price          DOUBLE,
            description    VARCHAR(5000)
         )"""),
    ]
    creadas = existentes = 0
    for nombre, sql in definiciones:
        if tabla_existe(cur, nombre):
            print(f"   ✔ {nombre} ya existe")
            existentes += 1
        else:
            cur.execute(sql)
            print(f"   ✚ {nombre} creada")
            creadas += 1
    try:
        from app.backend.monetdb_routines import instalar_rutinas_app
        instalar_rutinas_app(cur, print)
    except Exception as e:
        print(f"   ⚠ No se pudieron instalar rutinas almacenadas: {e}")
    print(f"\n   {creadas} tabla(s) nueva(s), {existentes} ya existían\n")


# ── Dimensiones ───────────────────────────────────────────────────────────────

def llenar_dimensiones(cur, records, log_fn=print):
    cur.execute("SELECT COUNT(*) FROM dim_pais")
    ya_llenas = cur.fetchone()[0] > 0
    if ya_llenas:
        log_fn("ℹ️  Dimensiones ya tienen datos — cargando mapas...")
        return _cargar_mapas(cur)

    t0 = time.perf_counter()
    log_fn("📦 Construyendo dimensiones en RAM...")

    # dim_precio / dim_puntos — id -1 es el centinela "desconocido"
    _copy_into(cur, "dim_precio",
               ["id_precio", "rango", "precio_min", "precio_max"],
               [(-1, "Desconocido", -1, -1),
                (1, "Bajo", 0, 20), (2, "Medio", 21, 50),
                (3, "Alto", 51, 100), (4, "Premium", 101, 9999)])
    _copy_into(cur, "dim_puntos",
               ["id_puntos", "rango", "puntos_min", "puntos_max"],
               [(-1, "Desconocido", -1, -1),
                (1, "80-85", 80, 85), (2, "86-90", 86, 90),
                (3, "91-95", 91, 95), (4, "96-100", 96, 100)])

    pais_map        = {}; pais_rows        = []
    provincia_map   = {}; provincia_rows   = []
    region_map      = {}; region_rows      = []
    catador_map     = {}; catador_rows     = []
    bodega_map      = {}; bodega_rows      = []
    variedad_map    = {}; variedad_rows    = []
    designation_map = {}; designation_rows = []
    vino_map        = {}; vino_rows        = []

    for r in records:
        country  = safe(r.get("country"))
        province = safe(r.get("province"))
        region_1 = safe(r.get("region_1"))
        region_2 = safe(r.get("region_2"))
        taster   = safe(r.get("taster_name"))
        twitter  = safe(r.get("taster_twitter_handle"))
        winery   = safe(r.get("winery"))
        variety  = safe(r.get("variety"))
        desig    = safe(r.get("designation"))
        title    = safe(r.get("title"))

        if country and country not in pais_map:
            pais_map[country] = len(pais_map) + 1
            pais_rows.append((pais_map[country], country))

        if province and province not in provincia_map:
            provincia_map[province] = len(provincia_map) + 1
            provincia_rows.append((provincia_map[province], province))

        if region_1 and region_1 not in region_map:
            region_map[region_1] = len(region_map) + 1
            # region_2 puede ser None → _copy_into lo convierte a ""
            region_rows.append((region_map[region_1], region_1, region_2))

        if taster and taster not in catador_map:
            catador_map[taster] = len(catador_map) + 1
            # twitter puede ser None → _copy_into lo convierte a ""
            catador_rows.append((catador_map[taster], taster, twitter))

        if winery and winery not in bodega_map:
            bodega_map[winery] = len(bodega_map) + 1
            bodega_rows.append((bodega_map[winery], winery))

        if variety and variety not in variedad_map:
            variedad_map[variety] = len(variedad_map) + 1
            variedad_rows.append((variedad_map[variety], variety))

        if desig and desig not in designation_map:
            designation_map[desig] = len(designation_map) + 1
            designation_rows.append((designation_map[desig], desig))

        if title and title not in vino_map:
            vino_map[title] = len(vino_map) + 1
            vino_rows.append((vino_map[title], title))

    dims = [
        ("dim_pais",        ["id_pais", "country"],                                pais_rows),
        ("dim_provincia",   ["id_provincia", "province"],                          provincia_rows),
        ("dim_region",      ["id_region", "region_1", "region_2"],                 region_rows),
        ("dim_catador",     ["id_catador", "taster_name", "taster_twitter_handle"], catador_rows),
        ("dim_bodega",      ["id_bodega", "winery"],                               bodega_rows),
        ("dim_variedad",    ["id_variedad", "variety"],                            variedad_rows),
        ("dim_designation", ["id_designation", "designation"],                     designation_rows),
        ("dim_vino",        ["id_vino", "title"],                                  vino_rows),
    ]

    for tabla, cols, rows in dims:
        t = time.perf_counter()
        _copy_into(cur, tabla, cols, rows)
        log_fn(f"   ✅ {tabla}: {len(rows):,} filas en {_fmt(time.perf_counter()-t)}")

    log_fn(f"\n✅ Dimensiones llenadas en {_fmt(time.perf_counter()-t0)} total\n")

    return {
        "pais": pais_map, "provincia": provincia_map, "region": region_map,
        "catador": catador_map, "bodega": bodega_map, "variedad": variedad_map,
        "designation": designation_map, "vino": vino_map,
    }


def _cargar_mapas(cur):
    def cargar(tabla, id_col, val_col):
        cur.execute(f"SELECT {val_col}, {id_col} FROM {tabla}")
        return dict(cur.fetchall())
    return {
        "pais":        cargar("dim_pais",        "id_pais",        "country"),
        "provincia":   cargar("dim_provincia",   "id_provincia",   "province"),
        "region":      cargar("dim_region",      "id_region",      "region_1"),
        "catador":     cargar("dim_catador",     "id_catador",     "taster_name"),
        "bodega":      cargar("dim_bodega",      "id_bodega",      "winery"),
        "variedad":    cargar("dim_variedad",    "id_variedad",    "variety"),
        "designation": cargar("dim_designation", "id_designation", "designation"),
        "vino":        cargar("dim_vino",        "id_vino",        "title"),
    }


# ── Fact table ────────────────────────────────────────────────────────────────

def llenar_fact_reviews(cur, records, mapas, log_fn=print):
    cur.execute("SELECT COUNT(*) FROM fact_reviews")
    if cur.fetchone()[0] > 0:
        log_fn("ℹ️  fact_reviews ya tiene datos — no se vuelve a llenar")
        return

    log_fn("⭐ Construyendo fact_reviews en RAM...")
    t0 = time.perf_counter()

    filas = []
    for i, r in enumerate(records, start=1):
        points      = safe(r.get("points"))
        price       = safe(r.get("price"))
        description = safe(r.get("description"))

        filas.append((
            i,
            mapas["vino"].get(safe(r.get("title")), -1),
            mapas["pais"].get(safe(r.get("country")), -1),
            mapas["provincia"].get(safe(r.get("province")), -1),
            mapas["region"].get(safe(r.get("region_1")), -1),
            mapas["catador"].get(safe(r.get("taster_name")), -1),
            mapas["bodega"].get(safe(r.get("winery")), -1),
            mapas["variedad"].get(safe(r.get("variety")), -1),
            mapas["designation"].get(safe(r.get("designation")), -1),
            get_rango_precio(float(price) if price is not None else None),
            get_rango_puntos(int(points) if points is not None else None),
            int(points) if points is not None else -1,
            float(price) if price is not None else -1.0,
            description or "",
        ))

    log_fn(f"   {len(filas):,} filas listas — ejecutando COPY INTO...")

    cols = [
        "id_review", "id_vino", "id_pais", "id_provincia", "id_region",
        "id_catador", "id_bodega", "id_variedad", "id_designation",
        "id_precio", "id_puntos", "points", "price", "description",
    ]
    dt  = _copy_into(cur, "fact_reviews", cols, filas)
    vel = len(filas) / dt if dt > 0 else 0

    log_fn(f"✅ {len(records):,} filas insertadas — COPY INTO: {_fmt(dt)} · {vel:,.0f} reg/s")
    log_fn(f"   tiempo total (RAM + carga): {_fmt(time.perf_counter()-t0)}")