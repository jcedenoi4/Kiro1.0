"""
backend/alertas.py
------------------
UC-12 — Alertas Personalizadas
Gestión completa de alertas configuradas por clientes.
Evaluación automática post-ETL y notificaciones en dashboard.
"""

import sys
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import monetdb as mdb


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
    condiciones = []
    params = []
    if usuario:
        condiciones.append("usuario = %s")
        params.append(usuario)
    if solo_activas:
        condiciones.append("activa = TRUE")
    where = ("WHERE " + " AND ".join(condiciones)) if condiciones else ""
    return _query(
        f"SELECT id_alerta, id_cliente, nombre, tipo, umbral, activa, usuario, creado_en "
        f"FROM alertas_configuradas {where} ORDER BY id_alerta DESC",
        params
    )


def crear_alerta(nombre: str, tipo: str, umbral: float,
                 usuario: str, id_cliente: int = 0) -> tuple[bool, str]:
    if tipo not in TIPOS_ALERTA:
        return False, f"Tipo de alerta inválido. Use: {list(TIPOS_ALERTA.keys())}"
    try:
        rows = _query("SELECT COALESCE(MAX(id_alerta), 0) + 1 as nxt FROM alertas_configuradas")
        nxt = rows[0]["nxt"] if rows else 1
        _ejecutar(
            "INSERT INTO alertas_configuradas "
            "(id_alerta, id_cliente, nombre, tipo, umbral, activa, usuario, creado_en) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, NOW())",
            [nxt, id_cliente or 0, nombre, tipo, umbral, True, usuario]
        )
        return True, "Alerta creada correctamente."
    except Exception as e:
        return False, str(e)


def editar_alerta(id_alerta: int, nombre: str, tipo: str,
                  umbral: float) -> tuple[bool, str]:
    if tipo not in TIPOS_ALERTA:
        return False, f"Tipo inválido."
    try:
        _ejecutar(
            "UPDATE alertas_configuradas SET nombre=%s, tipo=%s, umbral=%s WHERE id_alerta=%s",
            [nombre, tipo, umbral, id_alerta]
        )
        return True, "Alerta actualizada."
    except Exception as e:
        return False, str(e)


def toggle_alerta(id_alerta: int, activa: bool) -> tuple[bool, str]:
    try:
        _ejecutar(
            "UPDATE alertas_configuradas SET activa=%s WHERE id_alerta=%s",
            [activa, id_alerta]
        )
        estado = "activada" if activa else "desactivada"
        return True, f"Alerta {estado}."
    except Exception as e:
        return False, str(e)


def eliminar_alerta(id_alerta: int) -> tuple[bool, str]:
    try:
        _ejecutar("DELETE FROM alertas_disparadas WHERE id_alerta=%s", [id_alerta])
        _ejecutar("DELETE FROM alertas_configuradas WHERE id_alerta=%s", [id_alerta])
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
                rows = _query(
                    """
                    SELECT COUNT(*) as total, AVG(fr.price) as avg_precio
                    FROM fact_reviews fr
                    WHERE fr.price IS NOT NULL
                      AND fr.price < %s
                      AND fr.points >= 90
                    """,
                    [umbral]
                )
                total = rows[0]["total"] if rows else 0
                valor = rows[0]["avg_precio"] or 0.0
                if total > 0:
                    _registrar_disparo(id_alerta, alerta["nombre"], tipo, umbral, valor, int(total))
                    disparadas += 1
                    log_fn(f"🔔 Alerta '{alerta['nombre']}' disparada: {total} vinos con precio < ${umbral:.0f} y puntos >= 90")

            elif tipo == "puntuacion_mayor":
                # Busca vinos con puntuación > umbral
                rows = _query(
                    """
                    SELECT COUNT(*) as total, AVG(fr.points) as avg_pts
                    FROM fact_reviews fr
                    WHERE fr.points IS NOT NULL
                      AND fr.points > %s
                    """,
                    [umbral]
                )
                total = rows[0]["total"] if rows else 0
                valor = rows[0]["avg_pts"] or 0.0
                if total > 0:
                    _registrar_disparo(id_alerta, alerta["nombre"], tipo, umbral, valor, int(total))
                    disparadas += 1
                    log_fn(f"🔔 Alerta '{alerta['nombre']}' disparada: {total} vinos con puntuación > {umbral:.0f}")

        except Exception as e:
            log_fn(f"⚠️  Error evaluando alerta {alerta.get('id_alerta')}: {e}")

    return disparadas


def _registrar_disparo(id_alerta: int, nombre: str, tipo: str,
                       umbral: float, valor: float, vinos: int):
    try:
        rows = _query("SELECT COALESCE(MAX(id_disparo), 0) + 1 as nxt FROM alertas_disparadas")
        nxt = rows[0]["nxt"] if rows else 1
        _ejecutar(
            "INSERT INTO alertas_disparadas "
            "(id_disparo, id_alerta, nombre_alerta, tipo, umbral, valor_encontrado, vinos_encontrados, disparado_en) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, NOW())",
            [nxt, id_alerta, nombre, tipo, umbral, round(valor, 2), vinos]
        )
    except Exception:
        pass


# ── Historial de disparos ─────────────────────────────────────────

def get_disparos(limite: int = 100, id_alerta: int = 0) -> list:
    try:
        if id_alerta:
            return _query(
                "SELECT id_disparo, id_alerta, nombre_alerta, tipo, umbral, "
                "valor_encontrado, vinos_encontrados, disparado_en "
                "FROM alertas_disparadas WHERE id_alerta=%s "
                "ORDER BY disparado_en DESC LIMIT %s",
                [id_alerta, limite]
            )
        return _query(
            "SELECT id_disparo, id_alerta, nombre_alerta, tipo, umbral, "
            "valor_encontrado, vinos_encontrados, disparado_en "
            "FROM alertas_disparadas ORDER BY disparado_en DESC LIMIT %s",
            [limite]
        )
    except Exception:
        return []


def contar_disparos_recientes(horas: int = 24) -> int:
    """Cuenta alertas disparadas en las últimas N horas."""
    try:
        rows = _query(
            "SELECT COUNT(*) as c FROM alertas_disparadas "
            "WHERE disparado_en >= NOW() - INTERVAL '%s' HOUR",
            [horas]
        )
        return rows[0]["c"] if rows else 0
    except Exception:
        return 0


def get_resumen_alertas(usuario: str = "") -> dict:
    """Retorna un resumen para mostrar en el dashboard."""
    try:
        alertas = get_alertas(usuario=usuario)
        total = len(alertas)
        activas = sum(1 for a in alertas if a.get("activa"))
        recientes = contar_disparos_recientes(24)
        return {
            "total": total,
            "activas": activas,
            "disparadas_hoy": recientes,
        }
    except Exception:
        return {"total": 0, "activas": 0, "disparadas_hoy": 0}
