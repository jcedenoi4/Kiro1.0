"""Rutas HTTP de autenticación usadas por la interfaz."""

from fastapi import Request
from fastapi.responses import JSONResponse
from nicegui import app

from app.backend import auth


def register_auth_routes() -> None:
    @app.post("/api/login")
    async def api_login(request: Request):
        try:
            body = await request.json()
            usuario = body.get("usuario", "").strip()
            password = body.get("password", "").strip()
            ip = request.client.host if request.client else ""

            if auth.login(usuario, password, ip):
                return JSONResponse({"ok": True})
            return JSONResponse({"ok": False, "message": "Usuario o contraseña incorrectos."})
        except Exception as exc:
            return JSONResponse({"ok": False, "message": str(exc)}, status_code=500)

    @app.get("/api/logout")
    async def api_logout():
        auth.logout()
        return JSONResponse({"ok": True})

