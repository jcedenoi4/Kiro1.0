"""
frontend/clientes_page.py — UC-03 Gestionar Clientes
Mismo patrón exacto que crud_page:
  toolbar → buscador + Agregar (verde) + Editar (azul) + Eliminar (rojo)
  Editar/Eliminar usan buscador inline de dos pasos igual que el catálogo.
"""

from nicegui import ui
from app.backend import auth, crud
from app.frontend.layout import build_layout
import datetime

PLANES  = ["Basic", "Pro", "Enterprise"]
ESTADOS = ["Activo", "Suspendido", "Cancelado", "Vencido"]

_CSS = """
.ng-modal-wrap-c {
    background:white; border-radius:20px; width:600px; max-width:96vw;
    box-shadow:0 24px 64px rgba(0,0,0,0.16); border:1px solid #E2E8F0;
    display:flex; flex-direction:column; overflow:hidden;
}
.ng-modal-wrap-c-sm {
    background:white; border-radius:20px; width:500px; max-width:96vw;
    box-shadow:0 24px 64px rgba(0,0,0,0.16); border:1px solid #E2E8F0;
    display:flex; flex-direction:column; overflow:hidden;
}
.ng-modal-hdr-c { padding:18px 22px 16px; border-bottom:1px solid #EEF2F7; display:flex; align-items:center; justify-content:space-between; background:#C8D0DC; }
.ng-modal-bdy-c { padding:22px 24px; display:flex; flex-direction:column; gap:16px; max-height:65vh; overflow-y:auto; background:#EEF2F7; }
.ng-modal-ftr-c { padding:14px 22px; border-top:1px solid #EEF2F7; display:flex; justify-content:flex-end; align-items:center; gap:10px; background:#C8D0DC; }
.ng-result-c { padding:8px 14px; border-radius:8px; cursor:pointer; border:1px solid #EEF2F7; background:white; font-size:13px; color:#1A2535; display:flex; align-items:center; justify-content:space-between; transition:background 0.15s; }
.ng-result-c:hover { background:#EFF6FF; border-color:#BFDBFE; }
.ng-results-box-c { display:flex; flex-direction:column; gap:6px; max-height:220px; overflow-y:auto; border:1px solid #DDE3EC; border-radius:10px; padding:8px; background:#F7F9FC; }
.ng-pill-c { display:inline-flex; padding:4px 12px; background:#F4F7FB; border-radius:20px; border:1px solid #E2E8F0; width:fit-content; font-size:11px; font-weight:600; color:#8FA0B5; letter-spacing:0.6px; text-transform:uppercase; }
.ng-msg-err-c { background:#FDEEEE; color:#A93030; border:1px solid #F0BBBB; border-radius:10px; padding:10px 14px; font-size:13px; }
.ng-flabel-c { font-size:11px; font-weight:600; color:#8FA0B5; display:block; margin-bottom:5px; }
"""

_SVG_PLUS   = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" style="width:15px;height:15px;flex-shrink:0"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>'
_SVG_EDIT   = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="width:15px;height:15px;flex-shrink:0"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>'
_SVG_TRASH  = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="width:15px;height:15px;flex-shrink:0"><polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14H6L5 6"/><path d="M10 11v6M14 11v6"/><path d="M9 6V4h6v2"/></svg>'
_SVG_SEARCH = '<svg viewBox="0 0 24 24" fill="none" stroke="#8FA0B5" stroke-width="2" style="width:15px;height:15px;flex-shrink:0"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>'


def _fl(t): return f'<span class="ng-flabel-c">{t}</span>'
def _pill(t): return f'<div class="ng-pill-c">{t}</div>'


def clientes_page():
    if not auth.esta_autenticado():
        ui.navigate.to("/")
        return
    if not auth.es_admin():
        ui.navigate.to("/dashboard")
        ui.notify("Acceso restringido a administradores.", type="negative")
        return

    crud.crear_tablas_clientes()

    with build_layout("/admin/clientes"):
        ui.add_css(_CSS)

        ui.html("""
        <div style="margin-bottom:20px;">
            <h1 style="font-size:22px;font-weight:700;color:#1A2535;margin:0;">
                Clientes y Suscripciones
            </h1>
        </div>
        """)

        # ── KPIs ──────────────────────────────────────────────────────
        kpi_cont = ui.element("div").style(
            "display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-bottom:20px;"
        )

        def _kpis():
            kpi_cont.clear()
            try:
                total      = crud.contar_clientes()
                todos      = crud.get_clientes(9999)
                activos    = len([c for c in todos if c.get("estado") == "Activo"])
                por_vencer = len(crud.get_clientes_por_vencer(30))
                enterprise = len([c for c in todos if c.get("plan") == "Enterprise"])
            except Exception:
                total = activos = por_vencer = enterprise = 0
            for label, val, color in [
                ("Total",           total,      "#1E3A5F"),
                ("Activos",         activos,    "#2E7D62"),
                ("Vencen 30 días",  por_vencer, "#8B6914"),
                ("Enterprise",      enterprise, "#7B4F9E"),
            ]:
                with kpi_cont:
                    ui.html(f"""
                    <div style="background:white;border:1px solid #DDE3EC;padding:16px 20px;">
                        <div style="font-size:10px;font-weight:700;letter-spacing:1px;text-transform:uppercase;
                                    color:#8FA0B5;margin-bottom:6px;">{label}</div>
                        <div style="font-size:26px;font-weight:700;color:{color};">{val}</div>
                    </div>
                    """)

        _kpis()

        # ── Alerta vencimientos ───────────────────────────────────────
        try:
            pv = crud.get_clientes_por_vencer(30)
        except Exception:
            pv = []
        if pv:
            with ui.element("div").style(
                "background:#FFF7ED;border:1px solid #FED7AA;border-radius:8px;"
                "padding:12px 16px;margin-bottom:16px;"
            ):
                ui.html(f'<div style="font-size:13px;font-weight:600;color:#9A3412;margin-bottom:6px;">'
                        f'⚠️  {len(pv)} cliente(s) vencen en 30 días</div>')
                for c in pv[:5]:
                    ui.html(f'<div style="font-size:12px;color:#9A3412;">• {c.get("nombre")} — {c.get("plan")} — {c.get("fecha_vence")}</div>')

        # ── Estado ────────────────────────────────────────────────────
        st = {"pagina": 0, "busqueda": "", "total": 0}
        _st = {"t": None}; _pt = {"t": None}; _ep = {"val": None}
        PAGE = 50

        _sel_edit = {"id": None, "row": None}
        _sel_del  = {"id": None, "row": None}

        hoy   = datetime.date.today().isoformat()
        vence = (datetime.date.today() + datetime.timedelta(days=365)).isoformat()

        def _fetch():
            txt = st["busqueda"]; off = st["pagina"] * PAGE
            try:
                filas = crud.get_clientes(PAGE, off, txt)
                total = crud.contar_clientes(txt)
                return filas, total, None
            except Exception as ex:
                return [], 0, str(ex)

        # ── Tabla ─────────────────────────────────────────────────────
        with ui.element("div").style(
            "width:100%;overflow:hidden;border:1px solid #DDE3EC;"
            "background:white;box-shadow:0 1px 3px rgba(0,0,0,0.04);"
        ):
            # Toolbar idéntica al catálogo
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
                    search_inp = ui.input(placeholder="Buscar clientes…").props("borderless dense").style(
                        "flex:1;font-size:13px;background:transparent;"
                    )

                with ui.element("div").style("display:flex;gap:8px;flex-shrink:0;"):
                    btn_add = ui.button().props("no-caps flat dense").style(
                        "background:#1B4332;color:#FFFFFF;border:none;padding:5px 14px;"
                        "font-size:12.5px;font-weight:600;display:flex;align-items:center;"
                        "gap:6px;height:34px;border-radius:6px;"
                    )
                    with btn_add:
                        ui.html(_SVG_PLUS)
                        ui.label("Agregar").style("color:white !important;")

                    btn_edit = ui.button().props("no-caps flat dense").style(
                        "background:#1E3A5F;color:#FFFFFF;border:none;padding:5px 14px;"
                        "font-size:12.5px;font-weight:600;display:flex;align-items:center;"
                        "gap:6px;height:34px;border-radius:6px;"
                    )
                    with btn_edit:
                        ui.html(_SVG_EDIT)
                        ui.label("Editar").style("color:white !important;")

                    btn_del = ui.button().props("no-caps flat dense").style(
                        "background:#7F1D1D;color:#FFFFFF;border:none;padding:5px 14px;"
                        "font-size:12.5px;font-weight:600;display:flex;align-items:center;"
                        "gap:6px;height:34px;border-radius:6px;"
                    )
                    with btn_del:
                        ui.html(_SVG_TRASH)
                        ui.label("Eliminar").style("color:white !important;")

            # Tabla
            filas0, total0, err0 = _fetch()
            st["total"] = total0
            tp0 = max(1, -(-total0 // PAGE))

            if err0:
                ui.html(f'<div style="padding:20px;color:#C0392B;font-size:13px;">{err0}</div>')

            cols_def = [
                {"name":"id_cliente",  "label":"ID",      "field":"id_cliente",  "align":"center","sortable":True},
                {"name":"nombre",      "label":"Nombre",  "field":"nombre",      "align":"left",  "sortable":True},
                {"name":"empresa",     "label":"Empresa", "field":"empresa",     "align":"left"},
                {"name":"email",       "label":"Email",   "field":"email",       "align":"left"},
                {"name":"plan",        "label":"Plan",    "field":"plan",        "align":"center","sortable":True},
                {"name":"estado",      "label":"Estado",  "field":"estado",      "align":"center","sortable":True},
                {"name":"fecha_vence", "label":"Vence",   "field":"fecha_vence", "align":"center"},
            ]
            tabla_ui = ui.table(columns=cols_def, rows=filas0, row_key="id_cliente").classes("w-full").style("font-size:13px;").props("flat")

            tabla_ui.add_slot("body-cell-plan", """
                <q-td :props="props">
                    <span :style="'display:inline-flex;padding:3px 10px;border-radius:100px;font-size:11.5px;font-weight:500;'+(props.value==='Enterprise'?'background:#D4EDDF;color:#2E7D62;':props.value==='Pro'?'background:#D6EEF8;color:#1E3A5F;':'background:#EEF2F7;color:#5A6A80;')">
                        {{props.value}}
                    </span>
                </q-td>
            """)
            tabla_ui.add_slot("body-cell-estado", """
                <q-td :props="props">
                    <span :style="'display:inline-flex;padding:3px 10px;border-radius:100px;font-size:11.5px;font-weight:500;'+(props.value==='Activo'?'background:#D4EDDF;color:#2E7D62;':props.value==='Suspendido'?'background:#FFF0D6;color:#8B6914;':props.value==='Vencido'?'background:#F3E8FF;color:#7B4F9E;':'background:#FDEEEE;color:#C0392B;')">
                        {{props.value}}
                    </span>
                </q-td>
            """)

            # Paginación
            with ui.element("div").style(
                "padding:10px 16px;border-top:1px solid #DDE3EC;"
                "display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;"
            ):
                page_lbl = ui.label(f"{total0} clientes").style("font-size:12px;color:#8FA0B5;")
                with ui.element("div").style("display:flex;align-items:center;gap:6px;"):
                    btn_prev = ui.button("← Anterior").props("no-caps flat dense").style(
                        "font-size:12px;color:#1E3A5F;border:1px solid #DDE3EC;padding:3px 10px;border-radius:6px;"
                    )
                    page_inp = ui.number(value=1, min=1, max=tp0).props("borderless dense").style(
                        "width:56px;font-size:12px;border:1px solid #DDE3EC;background:white;padding:2px 6px;"
                    )
                    ui.label(f"/ {tp0}").style("font-size:12px;color:#8FA0B5;")
                    btn_next = ui.button("Siguiente →").props("no-caps flat dense").style(
                        "font-size:12px;color:#1E3A5F;border:1px solid #DDE3EC;padding:3px 10px;border-radius:6px;"
                    )

        # ── Actualizar ────────────────────────────────────────────────
        def _actualizar():
            f2, t2, _ = _fetch(); st["total"] = t2
            tp = max(1, -(-t2//PAGE))
            tabla_ui.rows = f2; tabla_ui.update()
            page_lbl.set_text(f"{t2} clientes")
            page_inp.max = tp
            nv = st["pagina"]+1; _ep["val"] = nv; page_inp.set_value(nv)
            btn_prev.set_enabled(st["pagina"] > 0)
            btn_next.set_enabled((st["pagina"]+1)*PAGE < t2)
            _kpis()

        def on_search(e):
            if _st["t"]: _st["t"].cancel()
            val = (e.value or "").strip()
            def _d(): _st["t"]=None; st["busqueda"]=val; st["pagina"]=0; _actualizar()
            _st["t"] = ui.timer(0.5, _d, once=True)

        def on_prev():
            if st["pagina"]>0: st["pagina"]-=1; _actualizar()

        def on_next():
            if (st["pagina"]+1)*PAGE < st["total"]: st["pagina"]+=1; _actualizar()

        def on_page_inp(e):
            if not e.value: return
            try: nueva = int(e.value)
            except: return
            if nueva == _ep["val"]: _ep["val"]=None; return
            _ep["val"] = None
            if _pt["t"]: _pt["t"].cancel()
            def _nav():
                _pt["t"]=None; tp=max(1,-(-st["total"]//PAGE))
                np=max(0,min(nueva-1,tp-1))
                if np!=st["pagina"]: st["pagina"]=np; _actualizar()
            _pt["t"] = ui.timer(0.6, _nav, once=True)

        search_inp.on_value_change(on_search)
        btn_prev.on_click(on_prev); btn_next.on_click(on_next)
        page_inp.on_value_change(on_page_inp)
        btn_prev.set_enabled(False); btn_next.set_enabled(total0 > PAGE)

        # ── Helper buscador inline ────────────────────────────────────
        def _build_buscador(sel_st, on_sel_fn):
            bt = {"t": None}
            with ui.element("div").style(
                "display:flex;align-items:center;gap:8px;border:1px solid #DDE3EC;"
                "padding:0 10px;background:#F7F9FC;height:38px;border-radius:8px;margin-bottom:8px;"
            ):
                ui.html(_SVG_SEARCH)
                binp = ui.input(placeholder="Escribe para buscar…").props("borderless dense").style(
                    "flex:1;font-size:13px;background:transparent;"
                )
            rw = ui.element("div").style("display:none;")
            with rw:
                ui.html(f'<span class="ng-flabel-c">Resultados — haz clic para seleccionar</span>')
                lista = ui.element("div").classes("ng-results-box-c")
            sel_info = ui.html("")

            def _buscar(txt):
                if len(txt) < 2: rw.style("display:none;"); return
                try:
                    res = crud.get_clientes(10, 0, txt)
                except Exception:
                    res = []
                lista.clear(); rw.style("display:block;")
                if not res:
                    with lista: ui.html('<div style="padding:12px;color:#8FA0B5;font-size:13px;text-align:center;">Sin resultados</div>')
                    return
                with lista:
                    for row in res:
                        resumen = f"{row.get('nombre')} — {row.get('empresa') or ''} ({row.get('plan')})"
                        def _click(r=row):
                            sel_st["id"]=r["id_cliente"]; sel_st["row"]=r
                            sel_info.set_content(""); rw.style("display:none;")
                            binp.set_value(""); lista.clear()
                            on_sel_fn(r["id_cliente"], r)
                        with ui.element("div").classes("ng-result-c").on("click", _click):
                            ui.label(resumen).style("font-size:13px;color:#1A2535;flex:1;")
                            ui.label(f"ID {row['id_cliente']}").style(
                                "font-size:11px;color:#8FA0B5;background:#F1F5F9;"
                                "padding:2px 8px;border-radius:20px;flex-shrink:0;"
                            )

            def on_bi(e):
                if bt["t"]: bt["t"].cancel()
                val = (e.value or "").strip()
                bt["t"] = ui.timer(0.4, lambda: _buscar(val), once=True)

            binp.on_value_change(on_bi)
            return sel_info

        INP = "outlined dense"; ST = "width:100%;font-size:13px;"

        # ══════════════════════════════════════════════════════════════
        # DIALOG AGREGAR
        # ══════════════════════════════════════════════════════════════
        with ui.dialog().props("persistent") as dlg_add:
            with ui.element("div").classes("ng-modal-wrap-c"):
                with ui.element("div").classes("ng-modal-hdr-c"):
                    with ui.element("div").style("display:flex;align-items:center;gap:12px;"):
                        ui.html('<div style="width:42px;height:42px;border-radius:13px;background:#D8F3DC;display:flex;align-items:center;justify-content:center;"><svg viewBox="0 0 24 24" fill="none" stroke="#1B4332" stroke-width="2.2" width="20" height="20"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg></div>')
                        ui.html('<div style="font-size:15px;font-weight:700;color:#1A2535;">Agregar Cliente</div>')
                    ui.button(icon="close").props("flat round dense").style("color:#8FA0B5;").on_click(dlg_add.close)

                with ui.element("div").classes("ng-modal-bdy-c"):
                    ui.html(_pill("Datos del cliente"))
                    with ui.element("div").style("display:grid;grid-template-columns:1fr 1fr;gap:14px;"):
                        with ui.element("div"):
                            ui.html(_fl("Nombre *")); add_nombre = ui.input().props(INP).style(ST)
                        with ui.element("div"):
                            ui.html(_fl("Empresa")); add_empresa = ui.input().props(INP).style(ST)
                    with ui.element("div").style("display:grid;grid-template-columns:1fr 1fr;gap:14px;"):
                        with ui.element("div"):
                            ui.html(_fl("Email")); add_email = ui.input().props(INP).style(ST)
                        with ui.element("div"):
                            ui.html(_fl("Teléfono")); add_tel = ui.input().props(INP).style(ST)
                    with ui.element("div").style("display:grid;grid-template-columns:1fr 1fr 1fr;gap:14px;"):
                        with ui.element("div"):
                            ui.html(_fl("Plan *")); add_plan = ui.select(options=PLANES, value="Basic").props(INP).style(ST)
                        with ui.element("div"):
                            ui.html(_fl("Fecha inicio")); add_inicio = ui.input(value=hoy).props(INP).style(ST)
                        with ui.element("div"):
                            ui.html(_fl("Fecha vence")); add_vence = ui.input(value=vence).props(INP).style(ST)
                    add_msg = ui.html("")

                with ui.element("div").classes("ng-modal-ftr-c"):
                    ui.button("Cancelar").props("no-caps flat").style(
                        "color:#1A2535;border:1px solid #94A3B8;border-radius:9px;padding:7px 18px;font-size:13px;"
                    ).on_click(dlg_add.close)

                    def hacer_agregar():
                        n = (add_nombre.value or "").strip()
                        if not n:
                            add_msg.set_content('<div class="ng-msg-err-c">El nombre es obligatorio.</div>'); return
                        ok, msg = crud.crear_cliente(
                            n, (add_email.value or "").strip(), (add_empresa.value or "").strip(),
                            (add_tel.value or "").strip(), add_plan.value or "Basic",
                            (add_inicio.value or hoy).strip(), (add_vence.value or vence).strip()
                        )
                        if ok:
                            for w in [add_nombre, add_empresa, add_email, add_tel]:
                                w.set_value("")
                            add_plan.set_value("Basic"); add_msg.set_content("")
                            _actualizar(); dlg_add.close()
                            ui.notify(msg, type="positive")
                        else:
                            add_msg.set_content(f'<div class="ng-msg-err-c">{msg}</div>')

                    ui.button("Agregar cliente").props("no-caps").style(
                        "background:#1B4332;color:white;border:none;border-radius:9px;"
                        "font-size:13px;font-weight:600;padding:8px 22px;"
                    ).on_click(hacer_agregar)

        # ══════════════════════════════════════════════════════════════
        # DIALOG EDITAR
        # ══════════════════════════════════════════════════════════════
        with ui.dialog().props("persistent") as dlg_edit:
            with ui.element("div").classes("ng-modal-wrap-c"):
                with ui.element("div").classes("ng-modal-hdr-c"):
                    with ui.element("div").style("display:flex;align-items:center;gap:12px;"):
                        ui.html('<div style="width:42px;height:42px;border-radius:13px;background:#DBEAFE;display:flex;align-items:center;justify-content:center;"><svg viewBox="0 0 24 24" fill="none" stroke="#1E3A5F" stroke-width="2" width="20" height="20"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg></div>')
                        ui.html('<div style="font-size:15px;font-weight:700;color:#1A2535;">Editar Cliente</div>')
                    ui.button(icon="close").props("flat round dense").style("color:#8FA0B5;").on_click(dlg_edit.close)

                with ui.element("div").classes("ng-modal-bdy-c"):
                    ui.html(_pill("Buscar y seleccionar cliente"))
                    edit_si = _build_buscador(_sel_edit, lambda _id, row: _on_sel_edit(_id, row))

                    edit_sec = ui.element("div").style("display:flex;flex-direction:column;gap:14px;")
                    edit_sec.set_visibility(False)
                    with edit_sec:
                        ui.html('<div style="height:1px;background:#EEF2F7;margin:2px 0;"></div>')
                        ui.html(_pill("Modificar datos"))
                        with ui.element("div").style("display:grid;grid-template-columns:1fr 1fr;gap:14px;"):
                            with ui.element("div"):
                                ui.html(_fl("Nombre *")); e_nombre = ui.input().props(INP).style(ST)
                            with ui.element("div"):
                                ui.html(_fl("Empresa")); e_empresa = ui.input().props(INP).style(ST)
                        with ui.element("div").style("display:grid;grid-template-columns:1fr 1fr;gap:14px;"):
                            with ui.element("div"):
                                ui.html(_fl("Email")); e_email = ui.input().props(INP).style(ST)
                            with ui.element("div"):
                                ui.html(_fl("Teléfono")); e_tel = ui.input().props(INP).style(ST)
                        with ui.element("div").style("display:grid;grid-template-columns:1fr 1fr 1fr;gap:14px;"):
                            with ui.element("div"):
                                ui.html(_fl("Plan")); e_plan = ui.select(options=PLANES, value="Basic").props(INP).style(ST)
                            with ui.element("div"):
                                ui.html(_fl("Estado")); e_estado = ui.select(options=ESTADOS, value="Activo").props(INP).style(ST)
                            with ui.element("div"):
                                ui.html(_fl("Fecha vence")); e_vence = ui.input().props(INP).style(ST)
                        with ui.element("div"):
                            ui.html(_fl("Fecha inicio")); e_inicio = ui.input().props(INP).style(ST)
                    edit_msg = ui.html("")

                with ui.element("div").classes("ng-modal-ftr-c"):
                    ui.button("Cancelar").props("no-caps flat").style(
                        "color:#1A2535;border:1px solid #94A3B8;border-radius:9px;padding:7px 18px;font-size:13px;"
                    ).on_click(dlg_edit.close)
                    btn_guardar = ui.button("Guardar cambios").props("no-caps").style(
                        "background:#1E3A5F;color:white;border:none;border-radius:9px;"
                        "font-size:13px;font-weight:600;padding:8px 22px;"
                    )
                    btn_guardar.set_visibility(False)

                    def hacer_editar():
                        row = _sel_edit.get("row")
                        if not row: return
                        ok, msg = crud.editar_cliente(
                            row["id_cliente"],
                            (e_nombre.value or "").strip(), (e_email.value or "").strip(),
                            (e_empresa.value or "").strip(), (e_tel.value or "").strip(),
                            e_plan.value or "Basic", e_estado.value or "Activo",
                            (e_inicio.value or "").strip(), (e_vence.value or "").strip()
                        )
                        if ok:
                            edit_msg.set_content(""); _actualizar(); dlg_edit.close()
                            ui.notify(msg, type="positive")
                        else:
                            edit_msg.set_content(f'<div class="ng-msg-err-c">{msg}</div>')

                    btn_guardar.on_click(hacer_editar)

        def _on_sel_edit(_id, row):
            _sel_edit["id"]=_id; _sel_edit["row"]=row
            e_nombre.set_value(row.get("nombre") or "")
            e_empresa.set_value(row.get("empresa") or "")
            e_email.set_value(row.get("email") or "")
            e_tel.set_value(row.get("telefono") or "")
            e_plan.set_value(row.get("plan") or "Basic")
            e_estado.set_value(row.get("estado") or "Activo")
            e_inicio.set_value(str(row.get("fecha_inicio") or ""))
            e_vence.set_value(str(row.get("fecha_vence") or ""))
            edit_msg.set_content(""); edit_sec.set_visibility(True); btn_guardar.set_visibility(True)

        # ══════════════════════════════════════════════════════════════
        # DIALOG ELIMINAR
        # ══════════════════════════════════════════════════════════════
        with ui.dialog().props("persistent") as dlg_del:
            with ui.element("div").classes("ng-modal-wrap-c-sm"):
                with ui.element("div").classes("ng-modal-hdr-c"):
                    with ui.element("div").style("display:flex;align-items:center;gap:12px;"):
                        ui.html('<div style="width:42px;height:42px;border-radius:13px;background:#FEE2E2;display:flex;align-items:center;justify-content:center;"><svg viewBox="0 0 24 24" fill="none" stroke="#7F1D1D" stroke-width="2" width="20" height="20"><polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14H6L5 6"/><path d="M10 11v6M14 11v6"/><path d="M9 6V4h6v2"/></svg></div>')
                        ui.html('<div style="font-size:15px;font-weight:700;color:#1A2535;">Eliminar Cliente</div>')
                    ui.button(icon="close").props("flat round dense").style("color:#8FA0B5;").on_click(dlg_del.close)

                with ui.element("div").classes("ng-modal-bdy-c"):
                    ui.html(_pill("Buscar y seleccionar cliente"))
                    del_si = _build_buscador(_sel_del, lambda _id, row: _on_sel_del(_id, row))

                    del_sec = ui.element("div").style("display:flex;flex-direction:column;gap:12px;")
                    del_sec.set_visibility(False)
                    with del_sec:
                        ui.html('<div style="height:1px;background:#EEF2F7;margin:2px 0;"></div>')
                        ui.html(_pill("Confirmar eliminación"))
                        del_res = ui.html("")
                        ui.html('<div style="background:#FFF7ED;border:1px solid #FED7AA;border-radius:8px;padding:12px 14px;font-size:13px;color:#9A3412;"><b>Advertencia:</b> Esta acción es permanente.</div>')
                    del_msg = ui.html("")

                with ui.element("div").classes("ng-modal-ftr-c"):
                    ui.button("Cancelar").props("no-caps flat").style(
                        "color:#1A2535;border:1px solid #94A3B8;border-radius:9px;padding:7px 18px;font-size:13px;"
                    ).on_click(dlg_del.close)
                    btn_cdel = ui.button("Confirmar eliminación").props("no-caps").style(
                        "background:#7F1D1D;color:white;border:none;border-radius:9px;"
                        "font-size:13px;font-weight:600;padding:8px 22px;"
                    )
                    btn_cdel.set_visibility(False)

                    def hacer_eliminar():
                        row = _sel_del.get("row")
                        if not row: return
                        ok, msg = crud.eliminar_cliente(row["id_cliente"])
                        if ok:
                            del_msg.set_content(""); _actualizar(); dlg_del.close()
                            ui.notify(msg, type="positive")
                        else:
                            del_msg.set_content(f'<div class="ng-msg-err-c">{msg}</div>')

                    btn_cdel.on_click(hacer_eliminar)

        def _on_sel_del(_id, row):
            _sel_del["id"]=_id; _sel_del["row"]=row
            del_res.set_content(
                f'<div style="background:#FEF2F2;border:1px solid #FECACA;border-radius:8px;'
                f'padding:12px 14px;color:#7F1D1D;font-size:13px;">'
                f'<b>{row.get("nombre")}</b> — {row.get("empresa") or ""}<br>'
                f'Plan: {row.get("plan")} | Estado: {row.get("estado")}</div>'
            )
            del_msg.set_content(""); del_sec.set_visibility(True); btn_cdel.set_visibility(True)

        # ── Conectar toolbar → dialogs ────────────────────────────────
        def abrir_add():
            add_msg.set_content(""); dlg_add.open()

        def abrir_edit():
            _sel_edit["id"]=None; _sel_edit["row"]=None
            edit_msg.set_content(""); edit_sec.set_visibility(False)
            btn_guardar.set_visibility(False); dlg_edit.open()

        def abrir_del():
            _sel_del["id"]=None; _sel_del["row"]=None
            del_msg.set_content(""); del_sec.set_visibility(False)
            btn_cdel.set_visibility(False); dlg_del.open()

        btn_add.on_click(abrir_add)
        btn_edit.on_click(abrir_edit)
        btn_del.on_click(abrir_del)
