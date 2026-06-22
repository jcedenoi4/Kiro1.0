"""
pocketbase.py
-------------
- Arranca PocketBase automáticamente
- Lee todos los registros de la colección WineReviews
"""

import subprocess
import time
import requests
import config


def iniciar_pocketbase():
    """
    Arranca PocketBase en segundo plano si no está corriendo.
    En Docker, PocketBase ya corre como servicio separado — solo verifica conexión.
    """
    # Verificar si ya está disponible (caso Docker o ya iniciado)
    try:
        resp = requests.get(f"{config.POCKETBASE_URL}/api/health", timeout=2)
        if resp.status_code == 200:
            print("✅ PocketBase ya estaba corriendo")
            return None
    except:
        pass

    # En Docker no hay .exe local — si no responde, es un error de red
    import os
    if not os.path.exists(config.POCKETBASE_EXE):
        print("ℹ️  Modo Docker: esperando a que PocketBase esté disponible...")
        for i in range(15):
            time.sleep(3)
            try:
                resp = requests.get(f"{config.POCKETBASE_URL}/api/health", timeout=2)
                if resp.status_code == 200:
                    print("✅ PocketBase disponible")
                    return None
            except:
                print(f"   Esperando PocketBase... ({i+1}/15)")
        raise Exception("❌ No se pudo conectar a PocketBase")

    # Modo local Windows: lanzar el .exe
    print("🚀 Iniciando PocketBase...")
    proceso = subprocess.Popen(
        [config.POCKETBASE_EXE, "serve"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    for i in range(10):
        time.sleep(2)
        try:
            resp = requests.get(f"{config.POCKETBASE_URL}/api/health", timeout=2)
            if resp.status_code == 200:
                print("✅ PocketBase iniciado correctamente")
                return proceso
        except:
            print(f"   Esperando... ({i+1}/10)")

    raise Exception("❌ No se pudo iniciar PocketBase")


def get_token(session):
    """Obtiene el token de admin de PocketBase."""
    resp = session.post(
        f"{config.POCKETBASE_URL}/api/collections/_superusers/auth-with-password",
        json={"identity": config.ADMIN_EMAIL, "password": config.ADMIN_PASSWORD}
    )
    resp.raise_for_status()
    print("✅ Login PocketBase exitoso")
    return resp.json()["token"]


def fetch_all_records(session, token):
    """Lee todos los registros de WineReviews paginando."""
    headers = {"Authorization": token}
    records = []
    page = 1

    print(f"\n📥 Leyendo registros de '{config.COLLECTION}'...")
    while True:
        resp = session.get(
            f"{config.POCKETBASE_URL}/api/collections/{config.COLLECTION}/records",
            headers=headers,
            params={"page": page, "perPage": config.PAGE_SIZE}
        )
        resp.raise_for_status()
        data = resp.json()
        records.extend(data.get("items", []))
        total_pages = data["totalPages"]
        print(f"   Página {page}/{total_pages} — {len(records):,} registros", end="\r")
        if page >= total_pages:
            break
        page += 1

    print(f"\n✅ Total leídos: {len(records):,} registros\n")
    return records
