"""Inicialización de servicios y tablas base de VinoTech."""

from app.backend.repositories import alertas, crud, reportes
from app.backend.services import monetdb_service as mdb
from app.backend.services import pocketbase_service as pocketbase
from app.backend import auth


def arrancar_servicios() -> None:
    print("=" * 55)
    print("  VinoTech - Wine Analytics Platform  v1.1.0")
    print("=" * 55)
    print("\nIniciando servicios...")

    pocketbase.iniciar_pocketbase()
    mdb.iniciar_monetdb()

    print("Inicializando tablas del sistema...")
    try:
        auth.crear_tablas_auth()
        crud.crear_tabla_auditoria()
        crud.crear_tablas_clientes()
        crud.crear_tabla_exportaciones()
        crud.crear_tabla_busquedas()
        alertas.crear_tablas_alertas()
        reportes.crear_tabla_reportes()
        print("Tablas del sistema listas")
    except Exception as exc:
        print(f"Advertencia al crear tablas auxiliares: {exc}")

    print("Servicios listos\n")

