"""
frontend/perfil_page.py
-----------------------
Página "Mi Perfil" — permite a cualquier usuario autenticado
editar su nombre completo, email y contraseña.
"""

from nicegui import ui
from app.backend import auth
from app.frontend.layout import build_layout


_CSS = """
.perfil-card {
    background: white;
    border-radius: 16px;
    border: 1px solid #DDE3EC;
    box-shadow: 0 1px 4px rgba(0,0,0,0.05);
    overflow: hidden;
}
.perfil-card-header {
    padding: 18px 24px 16px;
    border-bottom: 1px solid #EEF2F7;
    background: #C8D0DC;
    display: flex;
    align-items: center;
    gap: 14px;
}
.perfil-card-body {
    padding: 24px;
    display: flex;
    flex-direction: column;
    gap: 18px;
    background: #EEF2F7;
}
.perfil-avatar-circle {
    width: 64px;
    height: 64px;
    border-radius: 50%;
    background: #1E3A5F;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 22px;
    font-weight: 700;
    color: white;
    flex-shrink: 0;
    letter-spacing: -1px;
}
.perfil-flabel {
    font-size: 11px;
    font-weight: 600;
    color: #8FA0B5;
    display: block;
    margin-bottom: 5px;
    letter-spacing: 0.5px;
    text-transform: uppercase;
}
.perfil-pill {
    display: inline-flex;
    padding: 4px 12px;
    background: #F4F7FB;
    border-radius: 20px;
    border: 1px solid #E2E8F0;
    font-size: 11px;
    font-weight: 600;
    color: #8FA0B5;
    letter-spacing: 0.6px;
    text-transform: uppercase;
    width: fit-content;
}
.perfil-msg-ok  { background:#E8F5EF; color:#1A6B3A; border:1px solid #B8DEC9; border-radius:10px; padding:10px 14px; font-size:13px; }
.perfil-msg-err { background:#FDEEEE; color:#A93030; border:1px solid #F0BBBB; border-radius:10px; padding:10px 14px; font-size:13px; }
.perfil-divider { height: 1px; background: #EEF2F7; margin: 4px 0; }
.perfil-info-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 10px 0;
    border-bottom: 1px solid #F0F4F8;
    font-size: 13px;
}
"""

_SVG_PERSON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
    'style="width:22px;height:22px">'
    '<path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>'
    '<circle cx="12" cy="7" r="4"/></svg>'
)
_SVG_LOCK = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
    'style="width:22px;height:22px">'
    '<rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>'
    '<path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>'
)
_SVG_SHIELD = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="#1E3A5F" stroke-width="1.8" '
    'style="width:20px;height:20px">'
    '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>'
)


def _flabel(txt: str) -> str:
    return f'<span class="perfil-flabel">{txt}</span>'


def _pill(txt: str) -> str:
    return f'<div class="perfil-pill">{txt}</div>'


def perfil_page():
    if not auth.esta_autenticado():
        ui.navigate.to("/")
        return

    usuario   = auth.usuario_actual()
    nombre    = auth.nombre_actual()
    rol       = auth.rol_actual()
    id_user   = auth.id_usuario_actual()
    initials  = (nombre or usuario)[:2].upper()

    # Badge de rol
    rol_colors = {
        "Admin":    ("background:#D6EEF8;color:#1E3A5F;",   "Admin"),
        "Analista": ("background:#D4EDDF;color:#2E7D62;",   "Analista"),
        "Viewer":   ("background:#FFF0D6;color:#8B6914;",   "Viewer"),
    }
    rol_style, rol_label = rol_colors.get(rol, ("background:#EEF2F7;color:#8FA0B5;", rol))

    with build_layout("/perfil"):
        ui.add_css(_CSS)

        ui.html("""
        <div style="margin-bottom:24px;">
            <h1 style="font-size:22px;font-weight:700;color:#1A2535;margin:0 0 4px;">
                Mi Perfil
            </h1>
            <p style="font-size:13px;color:#8FA0B5;margin:0;">
                Administra tu información personal y credenciales de acceso
            </p>
        </div>
        """)

        # Layout de dos columnas
        with ui.element("div").style(
            "display:grid;grid-template-columns:300px 1fr;gap:20px;align-items:start;"
            "@media(max-width:900px){grid-template-columns:1fr;}"
        ):

            # ── Columna izquierda: tarjeta de identidad ──────────────
            with ui.element("div").style("display:flex;flex-direction:column;gap:16px;"):

                with ui.element("div").classes("perfil-card"):
                    with ui.element("div").style(
                        "padding:28px 24px;display:flex;flex-direction:column;"
                        "align-items:center;gap:12px;background:white;"
                    ):
                        # Avatar
                        ui.html(f'<div class="perfil-avatar-circle">{initials}</div>')
                        # Nombre + username
                        ui.html(
                            f'<div style="text-align:center;">'
                            f'<div style="font-size:16px;font-weight:700;color:#1A2535;">{nombre or usuario}</div>'
                            f'<div style="font-size:12px;color:#8FA0B5;margin-top:2px;">@{usuario}</div>'
                            f'</div>'
                        )
                        # Badge de rol
                        ui.html(
                            f'<span style="display:inline-flex;padding:4px 14px;border-radius:100px;'
                            f'font-size:12px;font-weight:600;{rol_style}">{rol_label}</span>'
                        )

                    with ui.element("div").style(
                        "padding:0 24px 20px;border-top:1px solid #EEF2F7;background:white;"
                    ):
                        ui.html(
                            f'<div class="perfil-info-row">'
                            f'<span style="color:#8FA0B5;">ID de usuario</span>'
                            f'<code style="color:#4A9EBF;font-size:12px;">#{id_user}</code>'
                            f'</div>'
                            f'<div class="perfil-info-row" style="border-bottom:none;">'
                            f'<span style="color:#8FA0B5;">Tipo de cuenta</span>'
                            f'<span style="color:#1A2535;font-weight:500;">{rol}</span>'
                            f'</div>'
                        )

                # Tarjeta de permisos
                with ui.element("div").classes("perfil-card"):
                    with ui.element("div").style(
                        "padding:16px 20px;background:white;"
                    ):
                        with ui.element("div").style("display:flex;align-items:center;gap:10px;margin-bottom:14px;"):
                            ui.html(
                                '<div style="width:36px;height:36px;border-radius:10px;'
                                'background:#DBEAFE;display:flex;align-items:center;justify-content:center;">'
                                + _SVG_SHIELD + '</div>'
                            )
                            ui.html('<div style="font-size:14px;font-weight:600;color:#1A2535;">Permisos</div>')

                        permisos = {
                            "Admin":    ["Dashboard", "Analítica", "Catálogo", "Pipeline", "Exportaciones",
                                         "Usuarios", "Clientes", "Reportes", "Alertas", "Configuración"],
                            "Analista": ["Dashboard", "Analítica", "Catálogo", "Exportaciones",
                                         "Reportes", "Alertas"],
                            "Viewer":   ["Dashboard", "Analítica", "Alertas"],
                        }
                        for p in permisos.get(rol, []):
                            ui.html(
                                f'<div style="display:flex;align-items:center;gap:8px;'
                                f'padding:5px 0;font-size:12.5px;color:#1A2535;">'
                                f'<span style="width:6px;height:6px;border-radius:50%;'
                                f'background:#4A9EBF;flex-shrink:0;display:inline-block;"></span>'
                                f'{p}</div>'
                            )

            # ── Columna derecha: formularios de edición ──────────────
            with ui.element("div").style("display:flex;flex-direction:column;gap:20px;"):

                # ── Sección: datos personales ────────────────────────
                with ui.element("div").classes("perfil-card"):
                    with ui.element("div").classes("perfil-card-header"):
                        ui.html(
                            '<div style="width:40px;height:40px;border-radius:12px;background:#DBEAFE;'
                            'display:flex;align-items:center;justify-content:center;color:#1E3A5F;">'
                            + _SVG_PERSON + '</div>'
                        )
                        with ui.element("div"):
                            ui.html('<div style="font-size:14px;font-weight:700;color:#1A2535;">Datos personales</div>')
                            ui.html('<div style="font-size:12px;color:#5A6A80;margin-top:2px;">Nombre completo y correo electrónico</div>')

                    with ui.element("div").classes("perfil-card-body"):
                        ui.html(_pill("Información de la cuenta"))

                        INP = "outlined dense"
                        ST  = "width:100%;font-size:13px;"

                        # Campos no editables (referencia)
                        with ui.element("div").style(
                            "display:grid;grid-template-columns:1fr 1fr;gap:14px;"
                        ):
                            with ui.element("div"):
                                ui.html(_flabel("Username (no editable)"))
                                ui.input(value=usuario).props(INP + " readonly").style(ST).style(
                                    "opacity:0.6;cursor:not-allowed;"
                                )
                            with ui.element("div"):
                                ui.html(_flabel("Rol (no editable)"))
                                ui.input(value=rol).props(INP + " readonly").style(ST).style(
                                    "opacity:0.6;cursor:not-allowed;"
                                )

                        ui.html('<div class="perfil-divider"></div>')
                        ui.html(_pill("Campos editables"))

                        with ui.element("div"):
                            ui.html(_flabel("Nombre completo *"))
                            inp_nombre = ui.input(
                                placeholder="Tu nombre completo",
                                value=nombre or ""
                            ).props(INP).style(ST)

                        with ui.element("div"):
                            ui.html(_flabel("Correo electrónico"))

                            # Obtener email actual del usuario desde BD
                            try:
                                usuarios_bd = auth.get_usuarios()
                                email_actual = next(
                                    (u.get("email", "") for u in usuarios_bd if u.get("id_usuario") == id_user),
                                    ""
                                ) or ""
                            except Exception:
                                email_actual = ""

                            inp_email = ui.input(
                                placeholder="tu@correo.com",
                                value=email_actual
                            ).props(INP).style(ST)

                        msg_datos = ui.html("")

                        with ui.element("div").style("display:flex;justify-content:flex-end;"):
                            def guardar_datos():
                                nuevo_nombre = (inp_nombre.value or "").strip()
                                nuevo_email  = (inp_email.value  or "").strip()
                                if not nuevo_nombre:
                                    msg_datos.set_content(
                                        '<div class="perfil-msg-err">El nombre no puede estar vacío.</div>'
                                    )
                                    return
                                if id_user == -1:
                                    msg_datos.set_content(
                                        '<div class="perfil-msg-err">'
                                        'No se puede editar el perfil en modo fallback (sin BD).'
                                        '</div>'
                                    )
                                    return
                                ok, msg = auth.editar_usuario(
                                    id_user, nuevo_nombre, nuevo_email, rol, ""
                                )
                                if ok:
                                    # Actualizar nombre en sesión
                                    try:
                                        from nicegui import app as _app
                                        _app.storage.user["nombre"] = nuevo_nombre
                                    except Exception:
                                        pass
                                    msg_datos.set_content(
                                        '<div class="perfil-msg-ok">✓ Datos actualizados correctamente.</div>'
                                    )
                                    ui.notify("Perfil actualizado.", type="positive")
                                else:
                                    msg_datos.set_content(
                                        f'<div class="perfil-msg-err">{msg}</div>'
                                    )

                            ui.button("Guardar datos").props("no-caps").style(
                                "background:#1E3A5F;color:white;border:none;border-radius:9px;"
                                "font-size:13px;font-weight:600;padding:9px 24px;"
                            ).on_click(guardar_datos)

                # ── Sección: cambiar contraseña ──────────────────────
                with ui.element("div").classes("perfil-card"):
                    with ui.element("div").classes("perfil-card-header"):
                        ui.html(
                            '<div style="width:40px;height:40px;border-radius:12px;background:#FEF3C7;'
                            'display:flex;align-items:center;justify-content:center;color:#78350F;">'
                            + _SVG_LOCK + '</div>'
                        )
                        with ui.element("div"):
                            ui.html('<div style="font-size:14px;font-weight:700;color:#1A2535;">Cambiar contraseña</div>')
                            ui.html('<div style="font-size:12px;color:#5A6A80;margin-top:2px;">Actualiza tus credenciales de acceso</div>')

                    with ui.element("div").classes("perfil-card-body"):
                        ui.html(_pill("Nueva contraseña"))

                        ui.html(
                            '<div style="background:#FFFBEB;border:1px solid #FDE68A;border-radius:8px;'
                            'padding:10px 14px;font-size:12.5px;color:#92400E;">'
                            'Por seguridad, ingresa y confirma tu nueva contraseña antes de guardar.</div>'
                        )

                        with ui.element("div").style(
                            "display:grid;grid-template-columns:1fr 1fr;gap:14px;"
                        ):
                            with ui.element("div"):
                                ui.html(_flabel("Nueva contraseña *"))
                                inp_pass1 = ui.input(
                                    placeholder="Mínimo 6 caracteres",
                                    password=True
                                ).props(INP).style(ST)

                            with ui.element("div"):
                                ui.html(_flabel("Confirmar contraseña *"))
                                inp_pass2 = ui.input(
                                    placeholder="Repite la contraseña",
                                    password=True
                                ).props(INP).style(ST)

                        msg_pass = ui.html("")

                        with ui.element("div").style("display:flex;justify-content:flex-end;"):
                            def cambiar_password():
                                p1 = (inp_pass1.value or "").strip()
                                p2 = (inp_pass2.value or "").strip()

                                if not p1 or not p2:
                                    msg_pass.set_content(
                                        '<div class="perfil-msg-err">Ambos campos son obligatorios.</div>'
                                    )
                                    return
                                if len(p1) < 6:
                                    msg_pass.set_content(
                                        '<div class="perfil-msg-err">La contraseña debe tener al menos 6 caracteres.</div>'
                                    )
                                    return
                                if p1 != p2:
                                    msg_pass.set_content(
                                        '<div class="perfil-msg-err">Las contraseñas no coinciden.</div>'
                                    )
                                    return
                                if id_user == -1:
                                    msg_pass.set_content(
                                        '<div class="perfil-msg-err">'
                                        'No se puede cambiar contraseña en modo fallback (sin BD).'
                                        '</div>'
                                    )
                                    return

                                # Obtener datos actuales para no perderlos
                                try:
                                    usuarios_bd = auth.get_usuarios()
                                    fila = next(
                                        (u for u in usuarios_bd if u.get("id_usuario") == id_user),
                                        None
                                    )
                                    nombre_bd = fila.get("nombre", "") if fila else ""
                                    email_bd  = fila.get("email",  "") if fila else ""
                                    rol_bd    = fila.get("rol", rol)   if fila else rol
                                except Exception:
                                    nombre_bd = nombre or ""
                                    email_bd  = ""
                                    rol_bd    = rol

                                ok, msg = auth.editar_usuario(
                                    id_user, nombre_bd, email_bd, rol_bd, p1
                                )
                                if ok:
                                    inp_pass1.set_value("")
                                    inp_pass2.set_value("")
                                    msg_pass.set_content(
                                        '<div class="perfil-msg-ok">✓ Contraseña actualizada correctamente.</div>'
                                    )
                                    ui.notify("Contraseña actualizada.", type="positive")
                                else:
                                    msg_pass.set_content(
                                        f'<div class="perfil-msg-err">{msg}</div>'
                                    )

                            ui.button("Actualizar contraseña").props("no-caps").style(
                                "background:#78350F;color:white;border:none;border-radius:9px;"
                                "font-size:13px;font-weight:600;padding:9px 24px;"
                            ).on_click(cambiar_password)
