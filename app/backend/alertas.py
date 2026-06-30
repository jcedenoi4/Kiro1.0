"""
backend/alertas.py
------------------
UC-12 — Alertas Personalizadas
Gestión completa de alertas configuradas por clientes.
Evaluación automática post-ETL y notificaciones en dashboard.
"""

import sys
import os
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import monetdb as mdb

_live_cache: dict = {}
_LIVE_CACHE_TTL = 30


def _conectar():
    return mdb.conectar()


def _query(sql: str, params=None) -> list:
    conn = _conectar()
    cur = conn.cursor()
    cur.execute(sql, params or [])
    cols = [d[0] for d in cur.description]
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [dict(zip(cols, r)) for r in rows]


def _ejecutar(sql: str, params=None):
    conn = _conectar()
    cur = conn.cursor()
    try:
        cur.execute(sql, params or [])
    finally:
        cur.close()
        conn.close()


def _asegurar_rutinas_alertas():
    try:
        conn = _conectar()
        cur = conn.cursor()
        from app.backend.monetdb_routines import ALERTA_ROUTINES
        for sql in ALERTA_ROUTINES:
            cur.execute(sql)
        cur.close()
        conn.close()
    except Exception:
        pass


# ── Creación de tablas ────────────────────────────────────────────

def crear_tablas_alertas():
    """Crea las tablas alertas_configuradas y alertas_disparadas si no existen."""
    try:
        conn = _conectar()
        cur = conn.cursor()

        cur.execute(
            "SELECT COUNT(*) FROM sys.tables WHERE name = 'alertas_configuradas' AND system = FALSE"
        )
        if cur.fetchone()[0] == 0:
            cur.execute("""
                CREATE TABLE alertas_configuradas (
                    id_alerta     INT PRIMARY KEY,
                    id_cliente    INT,
                    nombre        VARCHAR(200) NOT NULL,
                    tipo          VARCHAR(50) NOT NULL,
                    umbral        DOUBLE NOT NULL,
                    activa        BOOLEAN NOT NULL,
                    usuario       VARCHAR(100),
                    creado_en     TIMESTAMP
                )
            """)

        cur.execute(
            "SELECT COUNT(*) FROM sys.tables WHERE name = 'alertas_disparadas' AND system = FALSE"
        )
        if cur.fetchone()[0] == 0:
            cur.execute("""
                CREATE TABLE alertas_disparadas (
                    id_disparo    INT PRIMARY KEY,
                    id_alerta     INT NOT NULL,
                    nombre_alerta VARCHAR(200),
                    tipo          VARCHAR(50),
                    umbral        DOUBLE,
                    valor_encontrado DOUBLE,
                    vinos_encontrados INT,
                    disparado_en  TIMESTAMP
                )
            """)

        cur.close()
        conn.close()
    except Exception as e:
        print(f"⚠️  No se pudieron crear tablas de alertas: {e}")


# ── CRUD de alertas configuradas ──────────────────────────────────

TIPOS_ALERTA = {
    "precio_menor":     "Precio < umbral (vinos baratos premium)",
    "puntuacion_mayor": "Puntuación > umbral (vinos de alta calidad)",
}


def get_alertas(usuario: str = "", solo_activas: bool = False) -> list:
    _asegurar_rutinas_alertas()
    return _query(
        "SELECT * FROM vt_alertas(%s, %s)",
        [usuario or "", solo_activas]
    )


def crear_alerta(nombre: str, tipo: str, umbral: float,
                 usuario: str, id_cliente: int = 0) -> tuple[bool, str]:
    if tipo not in TIPOS_ALERTA:
        return False, f"Tipo de alerta inválido. Use: {list(TIPOS_ALERTA.keys())}"
    try:
        _asegurar_rutinas_alertas()
        rows = _query("SELECT COALESCE(MAX(id_alerta), 0) + 1 as nxt FROM alertas_configuradas")
        nxt = rows[0]["nxt"] if rows else 1
        _ejecutar(
            "CALL vt_insert_alerta(%s, %s, %s, %s, %s, %s)",
            [nxt, id_cliente or 0, nombre, tipo, umbral, usuario]
        )
        _live_cache.clear()
        return True, "Alerta creada correctamente."
    except Exception as e:
        return False, str(e)


def editar_alerta(id_alerta: int, nombre: str, tipo: str,
                  umbral: float) -> tuple[bool, str]:
    if tipo not in TIPOS_ALERTA:
        return False, f"Tipo inválido."
    try:
        _asegurar_rutinas_alertas()
        _ejecutar(
            "CALL vt_update_alerta(%s, %s, %s, %s)",
            [id_alerta, nombre, tipo, umbral]
        )
        _live_cache.clear()
        return True, "Alerta actualizada."
    except Exception as e:
        return False, str(e)


def toggle_alerta(id_alerta: int, activa: bool) -> tuple[bool, str]:
    try:
        _asegurar_rutinas_alertas()
        _ejecutar(
            "CALL vt_set_alerta_activa(%s, %s)",
            [id_alerta, activa]
        )
        _live_cache.clear()
        estado = "activada" if activa else "desactivada"
        return True, f"Alerta {estado}."
    except Exception as e:
        return False, str(e)


def eliminar_alerta(id_alerta: int) -> tuple[bool, str]:
    try:
        _asegurar_rutinas_alertas()
        _ejecutar("CALL vt_delete_alerta(%s)", [id_alerta])
        _live_cache.clear()
        return True, "Alerta eliminada."
    except Exception as e:
        return False, str(e)


# ── Evaluación de alertas ─────────────────────────────────────────

def evaluar_alertas(log_fn=print) -> int:
    """
    Evalúa todas las alertas activas contra los datos actuales en MonetDB.
    Se llama automáticamente al finalizar el pipeline ETL.
    Retorna el número de alertas disparadas.
    """
    try:
        alertas = get_alertas(solo_activas=True)
    except Exception as e:
        log_fn(f"⚠️  No se pudieron cargar alertas: {e}")
        return 0

    if not alertas:
        return 0

    disparadas = 0
    for alerta in alertas:
        try:
            tipo    = alerta["tipo"]
            umbral  = float(alerta["umbral"])
            id_alerta = alerta["id_alerta"]

            if tipo == "precio_menor":
                # Busca vinos con precio < umbral Y puntuación >= 90 (premium baratos)
                _asegurar_rutinas_alertas()
                rows = _query("SELECT * FROM vt_evaluar_alerta(%s, %s)", [tipo, umbral])
                total = rows[0]["total"] if rows else 0
                valor = rows[0]["valor"] or 0.0
                if total > 0:
                    _registrar_disparo(id_alerta, alerta["nombre"], tipo, umbral, valor, int(total))
                    disparadas += 1
                    log_fn(f"🔔 Alerta '{alerta['nombre']}' disparada: {total} vinos con precio < ${umbral:.0f} y puntos >= 90")

            elif tipo == "puntuacion_mayor":
                # Busca vinos con puntuación > umbral
                _asegurar_rutinas_alertas()
                rows = _query("SELECT * FROM vt_evaluar_alerta(%s, %s)", [tipo, umbral])
                total = rows[0]["total"] if rows else 0
                valor = rows[0]["valor"] or 0.0
                if total > 0:
                    _registrar_disparo(id_alerta, alerta["nombre"], tipo, umbral, valor, int(total))
                    disparadas += 1
                    log_fn(f"🔔 Alerta '{alerta['nombre']}' disparada: {total} vinos con puntuación > {umbral:.0f}")

        except Exception as e:
            log_fn(f"⚠️  Error evaluando alerta {alerta.get('id_alerta')}: {e}")

    return disparadas


def get_alertas_en_vivo(usuario: str = "") -> list:
    """Evalúa alertas activas sin registrar disparos repetidos en el historial."""
    now = time.time()
    cache_key = usuario or "__all__"
    cached = _live_cache.get(cache_key)
    if cached and (now - cached["ts"]) < _LIVE_CACHE_TTL:
        return cached["val"]

    try:
        alertas = get_alertas(usuario=usuario, solo_activas=True)
    except Exception:
        return []

    resultado = []
    for alerta in alertas:
        try:
            tipo = alerta.get("tipo", "")
            umbral = float(alerta.get("umbral") or 0)
            rows = _query("SELECT * FROM vt_evaluar_alerta(%s, %s)", [tipo, umbral])
            total = rows[0]["total"] if rows else 0
            valor = rows[0]["valor"] if rows else 0
            if total and total > 0:
                resultado.append({
                    **alerta,
                    "vinos_encontrados": int(total),
                    "valor_encontrado": round(float(valor or 0), 2),
                })
        except Exception:
            continue
    _live_cache[cache_key] = {"ts": now, "val": resultado}
    return resultado


def _registrar_disparo(id_alerta: int, nombre: str, tipo: str,
                       umbral: float, valor: float, vinos: int):
    try:
        _asegurar_rutinas_alertas()
        rows = _query("SELECT COALESCE(MAX(id_disparo), 0) + 1 as nxt FROM alertas_disparadas")
        nxt = rows[0]["nxt"] if rows else 1
        _ejecutar(
            "CALL vt_insert_disparo_alerta(%s, %s, %s, %s, %s, %s, %s)",
            [nxt, id_alerta, nombre, tipo, umbral, round(valor, 2), vinos]
        )
    except Exception:
        pass


# ── Historial de disparos ─────────────────────────────────────────

def get_disparos(limite: int = 100, id_alerta: int = 0) -> list:
    try:
        _asegurar_rutinas_alertas()
        return _query(
            "SELECT * FROM vt_disparos(%s, %s)",
            [id_alerta or 0, limite]
        )
    except Exception:
        return []


def contar_disparos_recientes(horas: int = 24) -> int:
    """Cuenta alertas disparadas en las últimas N horas."""
    try:
        _asegurar_rutinas_alertas()
        rows = _query("SELECT total FROM vt_count_disparos_recientes(%s)", [horas])
        return rows[0]["total"] if rows else 0
    except Exception:
        return 0


def get_resumen_alertas(usuario: str = "") -> dict:
    """Retorna un resumen para mostrar en el dashboard."""
    try:
        alertas = get_alertas(usuario=usuario)
        total = len(alertas)
        activas = sum(1 for a in alertas if a.get("activa"))
        recientes = contar_disparos_recientes(24)
        en_vivo = len(get_alertas_en_vivo(usuario))
        return {
            "total": total,
            "activas": activas,
            "disparadas_hoy": recientes,
            "en_vivo": en_vivo,
        }
    except Exception:
        return {"total": 0, "activas": 0, "disparadas_hoy": 0, "en_vivo": 0}
