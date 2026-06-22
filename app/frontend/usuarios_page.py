"""
frontend/usuarios_page.py — UC-02 Gestionar Usuarios
Mismo patrón exacto que crud_page:
  toolbar → buscador + Agregar (verde) + Editar (azul) + Desactivar (ámbar) + Eliminar (rojo)
  Editar/Desactivar/Eliminar usan buscador inline igual que el catálogo.
"""

from nicegui import ui
from app.backend import auth
from app.frontend.layout import build_layout

ROLES = ["Admin", "Analista", "Viewer"]

# ── CSS idéntico al catálogo ──────────────────────────────────────
_CSS = """
.ng-modal-wrap-u {
    background: white; border-radius: 20px; width: 560px; max-width: 96vw;
    box-shadow: 0 24px 64px rgba(0,0,0,0.16); border: 1px solid #E2E8F0;
    display: flex; flex-direction: column; overflow: hidden;
}
.ng-modal-wrap-u-sm {
    background: white; border-radius: 20px; width: 480px; max-width: 96vw;
    box-shadow: 0 24px 64px rgba(0,0,0,0.16); border: 1px solid #E2E8F0;
    display: flex; flex-direction: column; overflow: hidden;
}
.ng-modal-hdr-u {
    padding: 18px 22px 16px; border-bottom: 1px solid #EEF2F7;
    display: flex; align-items: center; justify-content: space-between;
    background: #C8D0DC;
}
.ng-modal-bdy-u {
    padding: 22px 24px; display: flex; flex-direction: column; gap: 16px;
    max-height: 65vh; overflow-y: auto; background: #EEF2F7;
}
.ng-modal-ftr-u {
    padding: 14px 22px; border-top: 1px solid #EEF2F7;
    display: flex; justify-content: flex-end; align-items: center;
    gap: 10px; background: #C8D0DC;
}
.ng-result-u {
    padding: 8px 14px; border-radius: 8px; cursor: pointer;
    border: 1px solid #EEF2F7; background: white; font-size: 13px;
    color: #1A2535; display: flex; align-items: center;
    justify-content: space-between; transition: background 0.15s;
}
.ng-result-u:hover { background: #EFF6FF; border-color: #BFDBFE; }
.ng-results-box-u {
    display: flex; flex-direction: column; gap: 6px;
    max-height: 220px; overflow-y: auto;
    border: 1px solid #DDE3EC; border-radius: 10px;
    padding: 8px; background: #F7F9FC;
}
.ng-pill-u {
    display: inline-flex; padding: 4px 12px; background: #F4F7FB;
    border-radius: 20px; border: 1px solid #E2E8F0; width: fit-content;
    font-size: 11px; font-weight: 600; color: #8FA0B5;
    letter-spacing: 0.6px; text-transform: uppercase;
}
.ng-msg-ok-u  { background:#E8F5EF; color:#1A6B3A; border:1px solid #B8DEC9; border-radius:10px; padding:10px 14px; font-size:13px; }
.ng-msg-err-u { background:#FDEEEE; color:#A93030; border:1px solid #F0BBBB; border-radius:10px; padding:10px 14px; font-size:13px; }
.ng-flabel { font-size:11px; font-weight:600; color:#8FA0B5; display:block; margin-bottom:5px; }
"""

_SVG_PLUS = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" '
    'style="width:15px;height:15px;flex-shrink:0">'
    '<line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>'
)
_SVG_EDIT = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'style="width:15px;height:15px;flex-shrink:0">'
    '<path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/>'
    '<path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>'
)
_SVG_TOGGLE = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'style="width:15px;height:15px;flex-shrink:0">'
    '<path d="M12 22C6.48 22 2 17.52 2 12S6.48 2 12 2s10 4.48 10 10-4.48 10-10 10z"/>'
    '<path d="M15 9l-6 6m0-6l6 6"/></svg>'
)
_SVG_TRASH = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'style="width:15px;height:15px;flex-shrink:0">'
    '<polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14H6L5 6"/>'
    '<path d="M10 11v6M14 11v6"/><path d="M9 6V4h6v2"/></svg>'
)
_SVG_SEARCH = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="#8FA0B5" stroke-width="2" '
    'style="width:15px;height:15px;flex-shrink:0">'
    '<circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>'
)


def _flabel(txt):
    return f'<span class="ng-flabel">{txt}</span>'


def _pill(txt):
    return f'<div class="ng-pill-u">{txt}</div>'


def usuarios_page():
    if not auth.esta_autenticado():
        ui.navigate.to("/")
        return
    if not auth.es_admin():
        ui.navigate.to("/dashboard")
        ui.notify("Acceso restringido a administradores.", type="negative")
        return

    with build_layout("/admin/usuarios"):
        ui.add_css(_CSS)

        ui.html("""
        <div style="margin-bottom:20px;">
            <h1 style="font-size:22px;font-weight:700;color:#1A2535;margin:0;">
                Gestión de Usuarios
            </h1>
        </div>
        """)

        # ── Estado ────────────────────────────────────────────────────
        st = {"pagina": 0, "busqueda": "", "total": 0}
        _search_timer = {"t": None}
        _page_timer   = {"t": None}
        _expected_pg  = {"val": None}
        PAGE = 20

        _sel_edit   = {"id": None, "row": None}
        _sel_toggle = {"id": None, "row": None}
        _sel_del    = {"id": None, "row": None}

        # ── Fetch ─────────────────────────────────────────────────────
        def _fetch():
            txt = st["busqueda"]
            try:
                todos = auth.get_usuarios()
                if txt:
                    tl = txt.lower()
                    todos = [r for r in todos if
                             tl in str(r.get("username","")).lower() or
                             tl in str(r.get("nombre","")).lower() or
                             tl in str(r.get("email","")).lower() or
                             tl in str(r.get("rol","")).lower()]
                total = len(todos)
                off   = st["pagina"] * PAGE
                filas = todos[off:off+PAGE]
                return filas, total, None
            except Exception as ex:
                return [], 0, str(ex)

        # ── Tabla principal ───────────────────────────────────────────
        with ui.element("div").style(
            "width:100%;overflow:hidden;border:1px solid #DDE3EC;"
            "background:white;box-shadow:0 1px 3px rgba(0,0,0,0.04);"
        ):
            # Toolbar (idéntica al catálogo)
            with ui.element("div").style(
                "padding:10px 14px;border-bottom:1px solid #DDE3EC;"
                "display:flex;align-items:center;gap:10px;"
            ):
                with ui.element("div").style(
                    "flex:1 1 0;min-width:0;display:flex;align-items:center;gap:8px;"
                    "border:1px solid #DDE3EC;padding:0 10px;background:#F7F9FC;"
                    "height:34px;border-radius:6px;"
                ):
                    ui.html(_SVG_SEARCH)
                    search_inp = (
                        ui.input(placeholder="Buscar usuarios…")
                        .props("borderless dense")
                        .style("flex:1;font-size:13px;background:transparent;")
                    )

                with ui.element("div").style("display:flex;gap:8px;flex-shrink:0;"):
                    # Verde — Agregar
                    btn_add = ui.button().props("no-caps flat dense").style(
                        "background:#1B4332;color:#FFFFFF;border:none;"
                        "padding:5px 14px;font-size:12.5px;font-weight:600;"
                        "display:flex;align-items:center;gap:6px;height:34px;border-radius:6px;"
                    )
                    with btn_add:
                        ui.html(_SVG_PLUS)
                        ui.label("Agregar").style("color:white !important;")

                    # Azul — Editar
                    btn_edit = ui.button().props("no-caps flat dense").style(
                        "background:#1E3A5F;color:#FFFFFF;border:none;"
                        "padding:5px 14px;font-size:12.5px;font-weight:600;"
                        "display:flex;align-items:center;gap:6px;height:34px;border-radius:6px;"
                    )
                    with btn_edit:
                        ui.html(_SVG_EDIT)
                        ui.label("Editar").style("color:white !important;")

                    # Ámbar — Desactivar/Activar
                    btn_toggle = ui.button().props("no-caps flat dense").style(
                        "background:#78350F;color:#FFFFFF;border:none;"
                        "padding:5px 14px;font-size:12.5px;font-weight:600;"
                        "display:flex;align-items:center;gap:6px;height:34px;border-radius:6px;"
                    )
                    with btn_toggle:
                        ui.html(_SVG_TOGGLE)
                        ui.label("Activar/Desact.").style("color:white !important;")

                    # Rojo — Eliminar
                    btn_del = ui.button().props("no-caps flat dense").style(
                        "background:#7F1D1D;color:#FFFFFF;border:none;"
                        "padding:5px 14px;font-size:12.5px;font-weight:600;"
                        "display:flex;align-items:center;gap:6px;height:34px;border-radius:6px;"
                    )
                    with btn_del:
                        ui.html(_SVG_TRASH)
                        ui.label("Eliminar").style("color:white !important;")

            # Tabla
            filas0, total0, err0 = _fetch()
            st["total"] = total0
            total_pags0 = max(1, -(-total0 // PAGE))

            if err0:
                ui.html(f'<div style="padding:20px;color:#C0392B;font-size:13px;">{err0}</div>')
            elif not filas0:
                placeholder = ui.html(
                    '<div style="padding:32px;text-align:center;color:#8FA0B5;font-size:13px;">'
                    'Sin usuarios.</div>'
                )

            cols_def = [
                {"name":"id_usuario","label":"ID",     "field":"id_usuario","align":"center","sortable":True},
                {"name":"username",  "label":"Usuario","field":"username",  "align":"left",  "sortable":True},
                {"name":"nombre",    "label":"Nombre", "field":"nombre",    "align":"left",  "sortable":True},
                {"name":"email",     "label":"Email",  "field":"email",     "align":"left"},
                {"name":"rol",       "label":"Rol",    "field":"rol",       "align":"center","sortable":True},
                {"name":"activo",    "label":"Estado", "field":"activo",    "align":"center"},
                {"name":"creado_en", "label":"Creado", "field":"creado_en", "align":"center"},
            ]
            tabla_ui = (
                ui.table(columns=cols_def, rows=filas0, row_key="id_usuario")
                .classes("w-full").style("font-size:13px;").props("flat")
            )
            tabla_ui.add_slot("body-cell-rol", """
                <q-td :props="props">
                    <span :style="'display:inline-flex;padding:3px 10px;border-radius:100px;font-size:11.5px;font-weight:500;'+(props.value==='Admin'?'background:#D6EEF8;color:#1E3A5F;':props.value==='Analista'?'background:#D4EDDF;color:#2E7D62;':'background:#FFF0D6;color:#8B6914;')">
                        {{props.value}}
                    </span>
                </q-td>
            """)
            tabla_ui.add_slot("body-cell-activo", """
                <q-td :props="props">
                    <span :style="'display:inline-flex;padding:3px 10px;border-radius:100px;font-size:11.5px;font-weight:500;'+(props.value?'background:#D4EDDF;color:#2E7D62;':'background:#FDEEEE;color:#C0392B;')">
                        {{props.value?'Activo':'Inactivo'}}
                    </span>
                </q-td>
            """)

            # Paginación
            with ui.element("div").style(
                "padding:10px 16px;border-top:1px solid #DDE3EC;"
                "display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;"
            ):
                page_lbl = ui.label(f"{total0} usuarios").style("font-size:12px;color:#8FA0B5;")
                with ui.element("div").style("display:flex;align-items:center;gap:6px;"):
                    btn_prev = ui.button("← Anterior").props("no-caps flat dense").style(
                        "font-size:12px;color:#1E3A5F;border:1px solid #DDE3EC;padding:3px 10px;border-radius:6px;"
                    )
                    page_inp = ui.number(value=1, min=1, max=total_pags0).props("borderless dense").style(
                        "width:56px;font-size:12px;border:1px solid #DDE3EC;background:white;padding:2px 6px;"
                    )
                    ui.label(f"/ {total_pags0}").style("font-size:12px;color:#8FA0B5;")
                    btn_next = ui.button("Siguiente →").props("no-caps flat dense").style(
                        "font-size:12px;color:#1E3A5F;border:1px solid #DDE3EC;padding:3px 10px;border-radius:6px;"
                    )

        # ── Actualizar tabla ──────────────────────────────────────────
        def _actualizar():
            filas2, total2, _err = _fetch()
            st["total"] = total2
            tp = max(1, -(-total2 // PAGE))
            tabla_ui.rows = filas2 if not _err else []
            tabla_ui.update()
            page_lbl.set_text(f"{total2} usuarios")
            page_inp.max = tp
            nv = st["pagina"] + 1
            _expected_pg["val"] = nv
            page_inp.set_value(nv)
            btn_prev.set_enabled(st["pagina"] > 0)
            btn_next.set_enabled((st["pagina"] + 1) * PAGE < total2)

        def on_search(e):
            if _search_timer["t"]: _search_timer["t"].cancel()
            val = (e.value or "").strip()
            def _do(): _search_timer["t"] = None; st["busqueda"] = val; st["pagina"] = 0; _actualizar()
            _search_timer["t"] = ui.timer(0.5, _do, once=True)

        def on_prev():
            if st["pagina"] > 0: st["pagina"] -= 1; _actualizar()

        def on_next():
            if (st["pagina"]+1)*PAGE < st["total"]: st["pagina"] += 1; _actualizar()

        def on_page_inp(e):
            if not e.value: return
            try: nueva = int(e.value)
            except: return
            if nueva == _expected_pg["val"]: _expected_pg["val"] = None; return
            _expected_pg["val"] = None
            if _page_timer["t"]: _page_timer["t"].cancel()
            def _nav():
                _page_timer["t"] = None
                tp = max(1, -(-st["total"]//PAGE))
                np = max(0, min(nueva-1, tp-1))
                if np != st["pagina"]: st["pagina"] = np; _actualizar()
            _page_timer["t"] = ui.timer(0.6, _nav, once=True)

        search_inp.on_value_change(on_search)
        btn_prev.on_click(on_prev);  btn_next.on_click(on_next)
        page_inp.on_value_change(on_page_inp)
        btn_prev.set_enabled(False); btn_next.set_enabled(total0 > PAGE)

        # ── Helper buscador inline (igual al catálogo) ────────────────
        def _build_buscador(sel_state: dict, on_sel_fn):
            busq_timer = {"t": None}
            with ui.element("div").style(
                "display:flex;align-items:center;gap:8px;border:1px solid #DDE3EC;"
                "padding:0 10px;background:#F7F9FC;height:38px;border-radius:8px;margin-bottom:8px;"
            ):
                ui.html(_SVG_SEARCH)
                binp = (
                    ui.input(placeholder="Escribe para buscar…")
                    .props("borderless dense")
                    .style("flex:1;font-size:13px;background:transparent;")
                )
            res_wrap = ui.element("div").style("display:none;")
            with res_wrap:
                ui.html(_flabel("Resultados — haz clic para seleccionar"))
                lista = ui.element("div").classes("ng-results-box-u")

            sel_info = ui.html("")

            def _buscar(txt):
                if len(txt) < 2:
                    res_wrap.style("display:none;"); return
                todos = auth.get_usuarios()
                tl = txt.lower()
                resultados = [r for r in todos if
                              tl in str(r.get("username","")).lower() or
                              tl in str(r.get("nombre","")).lower() or
                              tl in str(r.get("email","")).lower()][:10]
                lista.clear(); res_wrap.style("display:block;")
                if not resultados:
                    with lista:
                        ui.html('<div style="padding:12px;color:#8FA0B5;font-size:13px;text-align:center;">Sin resultados</div>')
                    return
                with lista:
                    for row in resultados:
                        resumen = f"{row.get('username')} — {row.get('nombre') or ''} ({row.get('rol')})"
                        def _click(r=row):
                            sel_state["id"]  = r["id_usuario"]
                            sel_state["row"] = r
                            sel_info.set_content("")
                            res_wrap.style("display:none;")
                            binp.set_value(""); lista.clear()
                            on_sel_fn(r["id_usuario"], r)
                        with ui.element("div").classes("ng-result-u").on("click", _click):
                            ui.label(resumen).style("font-size:13px;color:#1A2535;flex:1;")
                            ui.label(f"ID {row['id_usuario']}").style(
                                "font-size:11px;color:#8FA0B5;background:#F1F5F9;"
                                "padding:2px 8px;border-radius:20px;flex-shrink:0;"
                            )

            def on_binp(e):
                if busq_timer["t"]: busq_timer["t"].cancel()
                val = (e.value or "").strip()
                busq_timer["t"] = ui.timer(0.4, lambda: _buscar(val), once=True)

            binp.on_value_change(on_binp)
            return sel_info

        # ══════════════════════════════════════════════════════════════
        # DIALOG AGREGAR
        # ══════════════════════════════════════════════════════════════
        with ui.dialog().props("persistent") as dlg_add:
            with ui.element("div").classes("ng-modal-wrap-u-sm"):
                with ui.element("div").classes("ng-modal-hdr-u"):
                    with ui.element("div").style("display:flex;align-items:center;gap:12px;"):
                        ui.html(
                            '<div style="width:42px;height:42px;border-radius:13px;background:#D8F3DC;'
                            'display:flex;align-items:center;justify-content:center;">'
                            '<svg viewBox="0 0 24 24" fill="none" stroke="#1B4332" stroke-width="2.2" width="20" height="20">'
                            '<line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg></div>'
                        )
                        ui.html('<div style="font-size:15px;font-weight:700;color:#1A2535;">Agregar Usuario</div>')
                    ui.button(icon="close").props("flat round dense").style("color:#8FA0B5;").on_click(dlg_add.close)

                with ui.element("div").classes("ng-modal-bdy-u"):
                    ui.html(_pill("Datos del usuario"))
                    INP = "outlined dense"
                    ST  = "width:100%;font-size:13px;"
                    with ui.element("div").style("display:grid;grid-template-columns:1fr 1fr;gap:14px;"):
                        with ui.element("div"):
                            ui.html(_flabel("Username *"))
                            add_user = ui.input().props(INP).style(ST)
                        with ui.element("div"):
                            ui.html(_flabel("Contraseña *"))
                            add_pass = ui.input(password=True).props(INP).style(ST)
                    with ui.element("div"):
                        ui.html(_flabel("Nombre completo"))
                        add_nombre = ui.input().props(INP).style(ST)
                    with ui.element("div"):
                        ui.html(_flabel("Email"))
                        add_email = ui.input().props(INP).style(ST)
                    with ui.element("div"):
                        ui.html(_flabel("Rol *"))
                        add_rol = ui.select(options=ROLES, value="Viewer").props(INP).style(ST)
                    add_msg = ui.html("")

                with ui.element("div").classes("ng-modal-ftr-u"):
                    ui.button("Cancelar").props("no-caps flat").style(
                        "color:#1A2535;border:1px solid #94A3B8;border-radius:9px;padding:7px 18px;font-size:13px;"
                    ).on_click(dlg_add.close)

                    def hacer_agregar():
                        u = (add_user.value or "").strip()
                        p = (add_pass.value or "").strip()
                        if not u or not p:
                            add_msg.set_content('<div class="ng-msg-err-u">Username y contraseña son obligatorios.</div>')
                            return
                        ok, msg = auth.crear_usuario(
                            u, p,
                            (add_nombre.value or "").strip(),
                            (add_email.value or "").strip(),
                            add_rol.value or "Viewer"
                        )
                        if ok:
                            for w in [add_user, add_pass, add_nombre, add_email]:
                                w.set_value("")
                            add_rol.set_value("Viewer")
                            add_msg.set_content("")
                            _actualizar()
                            dlg_add.close()
                            ui.notify(msg, type="positive")
                        else:
                            add_msg.set_content(f'<div class="ng-msg-err-u">{msg}</div>')

                    ui.button("Agregar usuario").props("no-caps").style(
                        "background:#1B4332;color:white;border:none;border-radius:9px;"
                        "font-size:13px;font-weight:600;padding:8px 22px;"
                    ).on_click(hacer_agregar)

        # ══════════════════════════════════════════════════════════════
        # DIALOG EDITAR
        # ══════════════════════════════════════════════════════════════
        with ui.dialog().props("persistent") as dlg_edit:
            with ui.element("div").classes("ng-modal-wrap-u"):
                with ui.element("div").classes("ng-modal-hdr-u"):
                    with ui.element("div").style("display:flex;align-items:center;gap:12px;"):
                        ui.html(
                            '<div style="width:42px;height:42px;border-radius:13px;background:#DBEAFE;'
                            'display:flex;align-items:center;justify-content:center;">'
                            '<svg viewBox="0 0 24 24" fill="none" stroke="#1E3A5F" stroke-width="2" width="20" height="20">'
                            '<path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/>'
                            '<path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg></div>'
                        )
                        ui.html('<div style="font-size:15px;font-weight:700;color:#1A2535;">Editar Usuario</div>')
                    ui.button(icon="close").props("flat round dense").style("color:#8FA0B5;").on_click(dlg_edit.close)

                with ui.element("div").classes("ng-modal-bdy-u"):
                    # Paso 1: buscador
                    ui.html(_pill("Buscar y seleccionar usuario"))
                    edit_sel_info = _build_buscador(_sel_edit, lambda _id, row: _on_sel_edit(_id, row))

                    # Paso 2: campos (oculto hasta seleccionar)
                    edit_section = ui.element("div").style("display:flex;flex-direction:column;gap:14px;")
                    edit_section.set_visibility(False)
                    with edit_section:
                        ui.html('<div style="height:1px;background:#EEF2F7;margin:2px 0;"></div>')
                        ui.html(_pill("Modificar datos"))
                        INP = "outlined dense"; ST = "width:100%;font-size:13px;"
                        with ui.element("div"):
                            ui.html(_flabel("Nombre completo"))
                            edit_nombre = ui.input().props(INP).style(ST)
                        with ui.element("div"):
                            ui.html(_flabel("Email"))
                            edit_email = ui.input().props(INP).style(ST)
                        with ui.element("div"):
                            ui.html(_flabel("Rol"))
                            edit_rol = ui.select(options=ROLES, value="Viewer").props(INP).style(ST)
                        with ui.element("div"):
                            ui.html(_flabel("Nueva contraseña (vacío = sin cambio)"))
                            edit_pass = ui.input(password=True).props(INP).style(ST)
                    edit_msg = ui.html("")

                with ui.element("div").classes("ng-modal-ftr-u"):
                    ui.button("Cancelar").props("no-caps flat").style(
                        "color:#1A2535;border:1px solid #94A3B8;border-radius:9px;padding:7px 18px;font-size:13px;"
                    ).on_click(dlg_edit.close)
                    btn_guardar_edit = ui.button("Guardar cambios").props("no-caps").style(
                        "background:#1E3A5F;color:white;border:none;border-radius:9px;"
                        "font-size:13px;font-weight:600;padding:8px 22px;"
                    )
                    btn_guardar_edit.set_visibility(False)

                    def hacer_editar():
                        row = _sel_edit.get("row")
                        if not row: return
                        ok, msg = auth.editar_usuario(
                            row["id_usuario"],
                            (edit_nombre.value or "").strip(),
                            (edit_email.value or "").strip(),
                            edit_rol.value or "Viewer",
                            (edit_pass.value or "").strip()
                        )
                        if ok:
                            edit_msg.set_content("")
                            _actualizar(); dlg_edit.close()
                            ui.notify(msg, type="positive")
                        else:
                            edit_msg.set_content(f'<div class="ng-msg-err-u">{msg}</div>')

                    btn_guardar_edit.on_click(hacer_editar)

        def _on_sel_edit(_id, row):
            _sel_edit["id"] = _id; _sel_edit["row"] = row
            edit_nombre.set_value(row.get("nombre") or "")
            edit_email.set_value(row.get("email") or "")
            edit_rol.set_value(row.get("rol") or "Viewer")
            edit_pass.set_value("")
            edit_msg.set_content("")
            edit_section.set_visibility(True)
            btn_guardar_edit.set_visibility(True)

        # ══════════════════════════════════════════════════════════════
        # DIALOG ACTIVAR / DESACTIVAR
        # ══════════════════════════════════════════════════════════════
        with ui.dialog().props("persistent") as dlg_toggle:
            with ui.element("div").classes("ng-modal-wrap-u-sm"):
                with ui.element("div").classes("ng-modal-hdr-u"):
                    with ui.element("div").style("display:flex;align-items:center;gap:12px;"):
                        ui.html(
                            '<div style="width:42px;height:42px;border-radius:13px;background:#FEF3C7;'
                            'display:flex;align-items:center;justify-content:center;">'
                            '<svg viewBox="0 0 24 24" fill="none" stroke="#78350F" stroke-width="2" width="20" height="20">'
                            '<path d="M12 22C6.48 22 2 17.52 2 12S6.48 2 12 2s10 4.48 10 10-4.48 10-10 10z"/>'
                            '<path d="M15 9l-6 6m0-6l6 6"/></svg></div>'
                        )
                        ui.html('<div style="font-size:15px;font-weight:700;color:#1A2535;">Activar / Desactivar</div>')
                    ui.button(icon="close").props("flat round dense").style("color:#8FA0B5;").on_click(dlg_toggle.close)

                with ui.element("div").classes("ng-modal-bdy-u"):
                    ui.html(_pill("Buscar y seleccionar usuario"))
                    toggle_sel_info = _build_buscador(_sel_toggle, lambda _id, row: _on_sel_toggle(_id, row))

                    toggle_section = ui.element("div").style("display:flex;flex-direction:column;gap:10px;")
                    toggle_section.set_visibility(False)
                    with toggle_section:
                        ui.html('<div style="height:1px;background:#EEF2F7;margin:2px 0;"></div>')
                        toggle_info = ui.html("")
                    toggle_msg = ui.html("")

                with ui.element("div").classes("ng-modal-ftr-u"):
                    ui.button("Cancelar").props("no-caps flat").style(
                        "color:#1A2535;border:1px solid #94A3B8;border-radius:9px;padding:7px 18px;font-size:13px;"
                    ).on_click(dlg_toggle.close)
                    btn_confirmar_toggle = ui.button("Confirmar").props("no-caps").style(
                        "background:#78350F;color:white;border:none;border-radius:9px;"
                        "font-size:13px;font-weight:600;padding:8px 22px;"
                    )
                    btn_confirmar_toggle.set_visibility(False)

                    def hacer_toggle():
                        row = _sel_toggle.get("row")
                        if not row: return
                        if row.get("activo"):
                            ok, msg = auth.desactivar_usuario(row["id_usuario"])
                        else:
                            ok, msg = auth.activar_usuario(row["id_usuario"])
                        if ok:
                            toggle_msg.set_content("")
                            _actualizar(); dlg_toggle.close()
                            ui.notify(msg, type="positive")
                        else:
                            toggle_msg.set_content(f'<div class="ng-msg-err-u">{msg}</div>')

                    btn_confirmar_toggle.on_click(hacer_toggle)

        def _on_sel_toggle(_id, row):
            _sel_toggle["id"] = _id; _sel_toggle["row"] = row
            activo = row.get("activo")
            accion = "desactivar" if activo else "activar"
            toggle_info.set_content(
                f'<div style="background:{"#FFF7ED" if activo else "#F0FDF4"};'
                f'border:1px solid {"#FED7AA" if activo else "#BBF7D0"};'
                f'border-radius:8px;padding:12px 14px;font-size:13px;color:{"#9A3412" if activo else "#166534"};">'
                f'¿Confirmas <b>{accion}</b> al usuario <b>{row.get("username")}</b>?</div>'
            )
            toggle_msg.set_content("")
            toggle_section.set_visibility(True)
            btn_confirmar_toggle.set_visibility(True)
            btn_confirmar_toggle.set_text("Desactivar" if activo else "Activar")

        # ══════════════════════════════════════════════════════════════
        # DIALOG ELIMINAR
        # ══════════════════════════════════════════════════════════════
        with ui.dialog().props("persistent") as dlg_del:
            with ui.element("div").classes("ng-modal-wrap-u-sm"):
                with ui.element("div").classes("ng-modal-hdr-u"):
                    with ui.element("div").style("display:flex;align-items:center;gap:12px;"):
                        ui.html(
                            '<div style="width:42px;height:42px;border-radius:13px;background:#FEE2E2;'
                            'display:flex;align-items:center;justify-content:center;">'
                            '<svg viewBox="0 0 24 24" fill="none" stroke="#7F1D1D" stroke-width="2" width="20" height="20">'
                            '<polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14H6L5 6"/>'
                            '<path d="M10 11v6M14 11v6"/><path d="M9 6V4h6v2"/></svg></div>'
                        )
                        ui.html('<div style="font-size:15px;font-weight:700;color:#1A2535;">Eliminar Usuario</div>')
                    ui.button(icon="close").props("flat round dense").style("color:#8FA0B5;").on_click(dlg_del.close)

                with ui.element("div").classes("ng-modal-bdy-u"):
                    ui.html(_pill("Buscar y seleccionar usuario"))
                    del_sel_info = _build_buscador(_sel_del, lambda _id, row: _on_sel_del(_id, row))

                    del_section = ui.element("div").style("display:flex;flex-direction:column;gap:12px;")
                    del_section.set_visibility(False)
                    with del_section:
                        ui.html('<div style="height:1px;background:#EEF2F7;margin:2px 0;"></div>')
                        ui.html(_pill("Confirmar eliminación"))
                        del_resumen = ui.html("")
                        ui.html(
                            '<div style="background:#FFF7ED;border:1px solid #FED7AA;border-radius:8px;'
                            'padding:12px 14px;font-size:13px;color:#9A3412;">'
                            '<b>Advertencia:</b> Esta acción es permanente y no se puede deshacer.</div>'
                        )
                    del_msg = ui.html("")

                with ui.element("div").classes("ng-modal-ftr-u"):
                    ui.button("Cancelar").props("no-caps flat").style(
                        "color:#1A2535;border:1px solid #94A3B8;border-radius:9px;padding:7px 18px;font-size:13px;"
                    ).on_click(dlg_del.close)
                    btn_confirmar_del = ui.button("Confirmar eliminación").props("no-caps").style(
                        "background:#7F1D1D;color:white;border:none;border-radius:9px;"
                        "font-size:13px;font-weight:600;padding:8px 22px;"
                    )
                    btn_confirmar_del.set_visibility(False)

                    def hacer_eliminar():
                        row = _sel_del.get("row")
                        if not row: return
                        ok, msg = auth.eliminar_usuario(row["id_usuario"])
                        if ok:
                            del_msg.set_content("")
                            _actualizar(); dlg_del.close()
                            ui.notify(msg, type="positive")
                        else:
                            del_msg.set_content(f'<div class="ng-msg-err-u">{msg}</div>')

                    btn_confirmar_del.on_click(hacer_eliminar)

        def _on_sel_del(_id, row):
            _sel_del["id"] = _id; _sel_del["row"] = row
            del_resumen.set_content(
                f'<div style="background:#FEF2F2;border:1px solid #FECACA;border-radius:8px;'
                f'padding:12px 14px;color:#7F1D1D;font-size:13px;">'
                f'<b>Usuario:</b> {row.get("username")} — {row.get("nombre") or ""}<br>'
                f'<b>Rol:</b> {row.get("rol")} | '
                f'<b>Estado:</b> {"Activo" if row.get("activo") else "Inactivo"}</div>'
            )
            del_msg.set_content("")
            del_section.set_visibility(True)
            btn_confirmar_del.set_visibility(True)

        # ── Conectar botones toolbar → dialogs ────────────────────────
        def abrir_add():
            add_msg.set_content("")
            dlg_add.open()

        def abrir_edit():
            _sel_edit["id"] = None; _sel_edit["row"] = None
            edit_msg.set_content("")
            edit_section.set_visibility(False)
            btn_guardar_edit.set_visibility(False)
            dlg_edit.open()

        def abrir_toggle():
            _sel_toggle["id"] = None; _sel_toggle["row"] = None
            toggle_msg.set_content("")
            toggle_section.set_visibility(False)
            btn_confirmar_toggle.set_visibility(False)
            dlg_toggle.open()

        def abrir_del():
            _sel_del["id"] = None; _sel_del["row"] = None
            del_msg.set_content("")
            del_section.set_visibility(False)
            btn_confirmar_del.set_visibility(False)
            dlg_del.open()

        btn_add.on_click(abrir_add)
        btn_edit.on_click(abrir_edit)
        btn_toggle.on_click(abrir_toggle)
        btn_del.on_click(abrir_del)
