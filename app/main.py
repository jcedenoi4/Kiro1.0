"""Punto de entrada principal de VinoTech."""

import os

from nicegui import ui

from app.backend.api import register_auth_routes
from app.core.bootstrap import arrancar_servicios
from app.frontend.pages import (
    alertas_page,
    analytics_page,
    busqueda_page,
    catadores_page,
    clientes_page,
    config_page,
    crud_page,
    dashboard_page,
    exportaciones_page,
    login_page,
    perfil_page,
    pipeline_page,
    reportes_page,
    top_vinos_page,
    usuarios_page,
)


register_auth_routes()


@ui.page("/")
def pagina_login():
    login_page()


@ui.page("/dashboard")
def pagina_dashboard():
    dashboard_page()


@ui.page("/analytics")
def pagina_analytics():
    analytics_page()


@ui.page("/busqueda")
def pagina_busqueda():
    busqueda_page()


@ui.page("/pipeline")
def pagina_pipeline():
    pipeline_page()


@ui.page("/crud")
def pagina_crud():
    crud_page()


@ui.page("/exportaciones")
def pagina_exportaciones():
    exportaciones_page()


@ui.page("/admin/usuarios")
def pagina_usuarios():
    usuarios_page()


@ui.page("/admin/clientes")
def pagina_clientes():
    clientes_page()


@ui.page("/config")
def pagina_config():
    config_page()


@ui.page("/reportes")
def pagina_reportes():
    reportes_page()


@ui.page("/alertas")
def pagina_alertas():
    alertas_page()


@ui.page("/top-vinos")
def pagina_top_vinos():
    top_vinos_page()


@ui.page("/catadores")
def pagina_catadores():
    catadores_page()


@ui.page("/perfil")
def pagina_perfil():
    perfil_page()


def main() -> None:
    arrancar_servicios()
    en_docker = os.environ.get("MONETDB_HOST") is not None

    print("Abriendo aplicacion web...")
    print("   -> http://localhost:8080")
    print("   usuario: admin  |  contrasena: admin123")
    print("=" * 55)

    try:
        ui.run(
            title="VinoTech - Wine Analytics",
            port=8080,
            reload=False,
            favicon="V",
            show=not en_docker,
            host="0.0.0.0",
        )
    except KeyboardInterrupt:
        print("\nVinoTech cerrado correctamente.")


if __name__ in {"__main__", "__mp_main__"}:
    main()

