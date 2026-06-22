"""
backend/auth.py
---------------
Autenticación real contra tabla `usuarios` en MonetDB.
Sesiones por cliente (storage de NiceGUI) para soporte multi-usuario.
Fallback a credenciales hardcodeadas si MonetDB no está disponible.
"""

import hashlib
import time
import sys
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

# ── Sesión por cliente (NiceGUI app.storage.user) ─────────────────
def _storage():
    """Retorna el storage del usuario actual (por cliente)."""
    try:
        from nicegui import app as _app
        return _app.storage.user
    except Exception:
        return _fallback_storage


# Fallback para cuando NiceGUI no está disponible (tests, CLI)
_fallback_storage: dict = {}


def _hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


# ── Operaciones de BD ─────────────────────────────────────────────

def _conectar():
    import monetdb as mdb
    return mdb.conectar()


def _query(sql: str, params=None) -> list:
    try:
        conn = _conectar()
        cur = conn.cursor()
        cur.execute(sql, params or [])
        cols = [d[0] for d in cur.description]
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return [dict(zip(cols, r)) for r in rows]
    except Exception:
        return []


def _ejecutar(sql: str, params=None):
    conn = _conectar()
    cur = conn.cursor()
    try:
        cur.execute(sql, params or [])
    finally:
        cur.close()
        conn.close()


def crear_tablas_auth():
    """Crea las tablas usuarios y sesiones si no existen."""
    try:
        conn = _conectar()
        cur = conn.cursor()

        # Verificar si tabla usuarios existe
        cur.execute("SELECT COUNT(*) FROM sys.tables WHERE name = 'usuarios' AND system = FALSE")
        if cur.fetchone()[0] == 0:
            cur.execute("""
                CREATE TABLE usuarios (
                    id_usuario   INT PRIMARY KEY,
                    username     VARCHAR(100) NOT NULL,
                    password_hash VARCHAR(64) NOT NULL,
                    nombre       VARCHAR(200),
                    email        VARCHAR(200),
                    rol          VARCHAR(20) NOT NULL,
                    activo       BOOLEAN NOT NULL,
                    creado_en    TIMESTAMP
                )
            """)
            # Insertar admin por defecto
            cur.execute("""
                INSERT INTO usuarios (id_usuario, username, password_hash, nombre, email, rol, activo, creado_en)
                VALUES (%s, %s, %s, %s, %s, %s, %s, NOW())
            """, [1, "admin", _hash_password("admin123"), "Administrador", "admin@vinotech.com", "Admin", True])
            cur.execute("""
                INSERT INTO usuarios (id_usuario, username, password_hash, nombre, email, rol, activo, creado_en)
                VALUES (%s, %s, %s, %s, %s, %s, %s, NOW())
            """, [2, "jilmar", _hash_password("kiro2025"), "Jilmar", "jilmar@vinotech.com", "Admin", True])

        # Verificar si tabla sesiones existe
        cur.execute("SELECT COUNT(*) FROM sys.tables WHERE name = 'sesiones' AND system = FALSE")
        if cur.fetchone()[0] == 0:
            cur.execute("""
                CREATE TABLE sesiones (
                    id_sesion    INT PRIMARY KEY,
                    id_usuario   INT NOT NULL,
                    username     VARCHAR(100),
                    ip_address   VARCHAR(50),
                    exitoso      BOOLEAN NOT NULL,
                    creado_en    TIMESTAMP
                )
            """)

        cur.close()
        conn.close()
    except Exception as e:
        print(f"⚠️  No se pudieron crear tablas de auth: {e}")


def _registrar_intento(username: str, exitoso: bool, ip: str = ""):
    """Registra un intento de login en la tabla sesiones."""
    try:
        rows = _query("SELECT COALESCE(MAX(id_sesion), 0) + 1 as next_id FROM sesiones")
        next_id = rows[0]["next_id"] if rows else 1
        usuario_row = _query("SELECT id_usuario FROM usuarios WHERE username = %s", [username])
        id_usuario = usuario_row[0]["id_usuario"] if usuario_row else -1
        _ejecutar(
            "INSERT INTO sesiones (id_sesion, id_usuario, username, ip_address, exitoso, creado_en) "
            "VALUES (%s, %s, %s, %s, %s, NOW())",
            [next_id, id_usuario, username, ip or "", exitoso]
        )
    except Exception:
        pass  # No bloquear el login si falla el registro


# ── Credenciales hardcodeadas (fallback) ──────────────────────────
_USUARIOS_FALLBACK = {
    "admin":  ("admin123",  "Admin"),
    "jilmar": ("kiro2025",  "Admin"),
}


def login(usuario: str, password: str, ip: str = "") -> bool:
    """Valida credenciales contra MonetDB (con fallback hardcodeado)."""
    # Intentar contra BD
    try:
        rows = _query(
            "SELECT id_usuario, username, password_hash, nombre, rol, activo "
            "FROM usuarios WHERE username = %s AND activo = TRUE",
            [usuario]
        )
        if rows:
            row = rows[0]
            if row["password_hash"] == _hash_password(password):
                storage = _storage()
                storage["usuario"]      = row["username"]
                storage["nombre"]       = row.get("nombre") or row["username"]
                storage["rol"]          = row.get("rol", "Viewer")
                storage["autenticado"]  = True
                storage["id_usuario"]   = row["id_usuario"]
                _registrar_intento(usuario, True, ip)
                return True
            else:
                _registrar_intento(usuario, False, ip)
                return False
        # Usuario no encontrado en BD — intentar fallback
    except Exception:
        pass

    # Fallback hardcodeado
    if usuario in _USUARIOS_FALLBACK:
        pwd, rol = _USUARIOS_FALLBACK[usuario]
        if pwd == password:
            storage = _storage()
            storage["usuario"]     = usuario
            storage["nombre"]      = usuario.capitalize()
            storage["rol"]         = rol
            storage["autenticado"] = True
            storage["id_usuario"]  = -1
            return True

    _registrar_intento(usuario, False, ip)
    return False


def logout():
    """Cierra la sesión del cliente actual."""
    storage = _storage()
    storage["usuario"]     = None
    storage["nombre"]      = None
    storage["rol"]         = None
    storage["autenticado"] = False
    storage["id_usuario"]  = None


def esta_autenticado() -> bool:
    return bool(_storage().get("autenticado"))


def usuario_actual() -> str:
    return _storage().get("usuario", "") or ""


def nombre_actual() -> str:
    return _storage().get("nombre", "") or usuario_actual()


def rol_actual() -> str:
    return _storage().get("rol", "Viewer") or "Viewer"


def es_admin() -> bool:
    return rol_actual() == "Admin"


def es_analista() -> bool:
    return rol_actual() in ("Admin", "Analista")


def es_viewer() -> bool:
    return rol_actual() in ("Admin", "Analista", "Viewer")


def puede_acceder(ruta: str) -> bool:
    """Verifica si el usuario actual puede acceder a una ruta."""
    rol = rol_actual()

    # Rutas solo Admin
    _solo_admin = {"/pipeline", "/admin/usuarios", "/admin/clientes", "/config"}
    # Rutas Admin + Analista
    _admin_analista = {"/exportaciones", "/reportes", "/crud"}

    if ruta in _solo_admin:
        return rol == "Admin"
    if ruta in _admin_analista:
        return rol in ("Admin", "Analista")
    # Resto (dashboard, analytics, busqueda, top-vinos, catadores, alertas) — todos
    return True


def id_usuario_actual() -> int:
    return _storage().get("id_usuario", -1) or -1


# ── CRUD de usuarios ──────────────────────────────────────────────

def get_usuarios() -> list:
    return _query(
        "SELECT id_usuario, username, nombre, email, rol, activo, creado_en "
        "FROM usuarios ORDER BY id_usuario"
    )


def crear_usuario(username: str, password: str, nombre: str, email: str, rol: str) -> tuple[bool, str]:
    """Crea un usuario. Retorna (ok, mensaje)."""
    # Validar username único
    existe = _query("SELECT COUNT(*) as c FROM usuarios WHERE username = %s", [username])
    if existe and existe[0]["c"] > 0:
        return False, f"El username '{username}' ya existe."
    try:
        rows = _query("SELECT COALESCE(MAX(id_usuario), 0) + 1 as next_id FROM usuarios")
        next_id = rows[0]["next_id"] if rows else 1
        _ejecutar(
            "INSERT INTO usuarios (id_usuario, username, password_hash, nombre, email, rol, activo, creado_en) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, NOW())",
            [next_id, username, _hash_password(password), nombre, email, rol, True]
        )
        return True, "Usuario creado correctamente."
    except Exception as e:
        return False, str(e)


def editar_usuario(id_usuario: int, nombre: str, email: str, rol: str, nueva_password: str = "") -> tuple[bool, str]:
    try:
        if nueva_password:
            _ejecutar(
                "UPDATE usuarios SET nombre=%s, email=%s, rol=%s, password_hash=%s WHERE id_usuario=%s",
                [nombre, email, rol, _hash_password(nueva_password), id_usuario]
            )
        else:
            _ejecutar(
                "UPDATE usuarios SET nombre=%s, email=%s, rol=%s WHERE id_usuario=%s",
                [nombre, email, rol, id_usuario]
            )
        return True, "Usuario actualizado."
    except Exception as e:
        return False, str(e)


def desactivar_usuario(id_usuario: int) -> tuple[bool, str]:
    # Proteger: no desactivar el último admin activo
    admins = _query("SELECT COUNT(*) as c FROM usuarios WHERE rol='Admin' AND activo=TRUE")
    if admins and admins[0]["c"] <= 1:
        row = _query("SELECT rol FROM usuarios WHERE id_usuario=%s", [id_usuario])
        if row and row[0]["rol"] == "Admin":
            return False, "No se puede desactivar el último administrador activo."
    try:
        _ejecutar("UPDATE usuarios SET activo=FALSE WHERE id_usuario=%s", [id_usuario])
        return True, "Usuario desactivado."
    except Exception as e:
        return False, str(e)


def activar_usuario(id_usuario: int) -> tuple[bool, str]:
    try:
        _ejecutar("UPDATE usuarios SET activo=TRUE WHERE id_usuario=%s", [id_usuario])
        return True, "Usuario activado."
    except Exception as e:
        return False, str(e)


def eliminar_usuario(id_usuario: int) -> tuple[bool, str]:
    # Proteger: no eliminar el último admin
    admins = _query("SELECT COUNT(*) as c FROM usuarios WHERE rol='Admin' AND activo=TRUE")
    if admins and admins[0]["c"] <= 1:
        row = _query("SELECT rol FROM usuarios WHERE id_usuario=%s", [id_usuario])
        if row and row[0]["rol"] == "Admin":
            return False, "No se puede eliminar el último administrador."
    try:
        _ejecutar("DELETE FROM usuarios WHERE id_usuario=%s", [id_usuario])
        return True, "Usuario eliminado."
    except Exception as e:
        return False, str(e)


def get_sesiones(limite: int = 100) -> list:
    return _query(
        "SELECT id_sesion, username, ip_address, exitoso, creado_en "
        "FROM sesiones ORDER BY creado_en DESC LIMIT %s",
        [limite]
    )
