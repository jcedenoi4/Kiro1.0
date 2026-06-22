"""
frontend/config_page.py
-----------------------
Pagina de Configuracion del sistema — VinoTech.
Muestra parametros de conexion, informacion del sistema y estado.
"""

from nicegui import ui
from app.backend import auth
from app.frontend.layout import build_layout
import sys, os


def config_page():
    if not auth.esta_autenticado():
        ui.navigate.to("/")
        return
    if not auth.es_admin():
        ui.navigate.to("/dashboard")
        ui.notify("Acceso restringido a administradores.", type="negative")
        return

    with build_layout("/config"):
        ui.html("""
        <div style="margin-bottom:28px;">
            <h1 style="font-size:22px;font-weight:700;color:#1A2535;margin:0 0 4px;">
                Configuracion del Sistema
            </h1>
            <p style="font-size:13px;color:#8FA0B5;margin:0;">
                Parametros de conexion e informacion del entorno
            </p>
        </div>
        """)

        # ── Informacion del sistema ──────────────────────────────────
        try:
            import platform
            py_version = sys.version.split()[0]
            os_info    = platform.system() + " " + platform.release()
        except Exception:
            py_version = "N/D"
            os_info    = "N/D"

        with ui.element("div").style("display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-bottom:20px;"):

            with ui.element("div").classes("vt-card"):
                ui.html('<div style="font-size:15px;font-weight:600;color:#1A2535;margin-bottom:20px;">Entorno de ejecucion</div>')
                rows = [
                    ("Plataforma",    "VinoTech Wine Analytics"),
                    ("Version",       "1.0.0"),
                    ("Python",        py_version),
                    ("Sistema operativo", os_info),
                    ("Puerto web",    "8080"),
                    ("Framework UI",  "NiceGUI"),
                ]
                for label, val in rows:
                    ui.html(f"""
                    <div style="display:flex;justify-content:space-between;
                                padding:10px 0;border-bottom:1px solid #F0F4F8;font-size:13px;">
                        <span style="color:#8FA0B5;">{label}</span>
                        <span style="color:#1A2535;font-weight:500;">{val}</span>
                    </div>
                    """)

            with ui.element("div").classes("vt-card"):
                ui.html('<div style="font-size:15px;font-weight:600;color:#1A2535;margin-bottom:20px;">Conexiones configuradas</div>')
                try:
                    import config as cfg
                    pb_url = getattr(cfg, "POCKETBASE_URL", "http://127.0.0.1:8090")
                    mdb_host = getattr(cfg, "MONETDB_HOST", "localhost")
                    mdb_port = getattr(cfg, "MONETDB_PORT", 50000)
                    mdb_db   = getattr(cfg, "MONETDB_DB",   "wine_db")
                except Exception:
                    pb_url   = "http://127.0.0.1:8090"
                    mdb_host = "localhost"
                    mdb_port = 50000
                    mdb_db   = "wine_db"

                conns = [
                    ("PocketBase URL",    pb_url),
                    ("MonetDB Host",      mdb_host),
                    ("MonetDB Puerto",    str(mdb_port)),
                    ("MonetDB Base",      mdb_db),
                    ("Parquet Path",      "wine_reviews.parquet"),
                    ("Auth mode",         "Local (admin/admin123)"),
                ]
                for label, val in conns:
                    ui.html(f"""
                    <div style="display:flex;justify-content:space-between;
                                padding:10px 0;border-bottom:1px solid #F0F4F8;font-size:13px;">
                        <span style="color:#8FA0B5;">{label}</span>
                        <code style="color:#4A9EBF;font-family:'DM Mono',monospace;font-size:12px;">{val}</code>
                    </div>
                    """)

        # ── Acerca de ───────────────────────────────────────────────
        with ui.element("div").classes("vt-card"):
            ui.html("""
            <div style="font-size:15px;font-weight:600;color:#1A2535;margin-bottom:16px;">Acerca de VinoTech</div>
            <p style="font-size:13.5px;color:#5A6A80;line-height:1.8;max-width:700px;margin:0;">
                <strong>VinoTech</strong> es una plataforma de analisis y gestion de datos
                para la industria vinicola. Integra un pipeline ELT completo desde
                <strong>PocketBase</strong> como fuente transaccional, transformacion en formato
                <strong>Parquet</strong> y carga en <strong>MonetDB</strong> bajo un modelo
                estrella con tabla de hechos y diez dimensiones.<br><br>
                El dataset base proviene de <em>Wine Reviews (Kaggle)</em> con mas de 130,000
                resenas de vinos de todo el mundo, catalogadas por puntuacion, precio, pais,
                variedad, bodega y catador.
            </p>
            <div style="margin-top:20px;padding-top:20px;border-top:1px solid #DDE3EC;
                        font-size:12px;color:#B0BEC5;">
                &copy; 2025 VinoTech &mdash; Wine Analytics Platform &mdash; v1.0.0
            </div>
            """)
