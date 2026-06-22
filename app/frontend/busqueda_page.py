"""
frontend/busqueda_page.py
--------------------------
UC-09 — Búsqueda Avanzada
Paginación real igual que el catálogo + guardar favoritas + exportar CSV.
"""

import io
import csv
import json
from nicegui import ui
from app.backend import auth, crud
from app.frontend.layout import build_layout

CARD = (
    "background:white;border:1px solid #DDE3EC;"
    "padding:20px 24px;box-shadow:0 1px 3px rgba(0,0,0,0.04);"
)
PAGE_SIZE = 50


def _db_ctx():
    return __import__("monetdb").conectar_rapido()


def busqueda_page():
    if not auth.esta_autenticado():
        ui.navigate.to("/")
        return

    crud.crear_tabla_busquedas()

    with build_layout("/busqueda"):

        ui.html("""
        <div style="margin-bottom:24px;">
            <h1 style="font-size:22px;font-weight:700;color:#1A2535;margin:0 0 4px;">
                Búsqueda Avanzada
            </h1>
            <p style="font-size:13px;color:#8FA0B5;margin:0;">
                Filtra reseñas por múltiples dimensiones y exporta los resultados
            </p>
        </div>
        """)

        def _opciones_fallback(tabla, id_col, val_col, limite=300):
            try:
                conn = _db_ctx(); cur = conn.cursor()
                cur.execute(
                    f"SELECT {id_col}, {val_col} FROM {tabla} "
                    f"WHERE {val_col} IS NOT NULL ORDER BY {val_col} LIMIT {limite}"
                )
                rows = cur.fetchall(); cur.close()
                return {str(r[1]): str(r[1]) for r in rows}
            except Exception:
                return {}

        opts_pais     = {"Todos": None, **_opciones_fallback("dim_pais",     "id_pais",     "country")}
        opts_variedad = {"Todas": None, **_opciones_fallback("dim_variedad", "id_variedad", "variety")}
        opts_catador  = {"Todos": None, **_opciones_fallback("dim_catador",  "id_catador",  "taster_name")}
        opts_bodega   = {"Todas": None, **_opciones_fallback("dim_bodega",   "id_bodega",   "winery", 500)}

        # Estado de paginación y filtros activos
        state = {
            "pagina": 0, "total": 0,
            "where": "", "params": [],
            "filtros_snap": {},
        }

        # ── Panel de filtros ──────────────────────────────────────────
        with ui.element("div").style(CARD + "margin-bottom:20px;"):
            ui.html('<div style="font-size:14px;font-weight:600;color:#1A2535;margin-bottom:16px;">Filtros de búsqueda</div>')

            def _lbl(t):
                return ui.html(
                    f'<span style="font-size:11px;font-weight:600;color:#8FA0B5;'
                    f'display:block;margin-bottom:4px;">{t}</span>'
                )

            INP = "outlined dense"
            INP_ST = "font-size:13px;min-width:150px;"

            with ui.element("div").style(
                "display:flex;flex-wrap:wrap;gap:16px;align-items:flex-end;margin-bottom:12px;"
            ):
                with ui.element("div"):
                    _lbl("Texto libre")
                    inp_texto = ui.input(placeholder="Buscar en todos los campos…").props(INP).style(
                        "font-size:13px;min-width:200px;"
                    )
                with ui.element("div"):
                    _lbl("País")
                    sel_pais = ui.select(options=list(opts_pais.keys()), value="Todos").props(INP).style(INP_ST)
                with ui.element("div"):
                    _lbl("Variedad")
                    sel_variedad = ui.select(
                        options=list(opts_variedad.keys()), value="Todas", with_input=True
                    ).props(INP).style(INP_ST)
                with ui.element("div"):
                    _lbl("Catador")
                    sel_catador = ui.select(
                        options=list(opts_catador.keys()), value="Todos", with_input=True
                    ).props(INP).style(INP_ST)
                with ui.element("div"):
                    _lbl("Bodega")
                    sel_bodega = ui.select(
                        options=list(opts_bodega.keys()), value="Todas", with_input=True
                    ).props(INP).style(INP_ST)
                with ui.element("div"):
                    _lbl("Puntos mín")
                    inp_pmin = ui.number(value=80, min=80, max=100).props(INP).style("font-size:13px;width:90px;")
                with ui.element("div"):
                    _lbl("Puntos máx")
                    inp_pmax = ui.number(value=100, min=80, max=100).props(INP).style("font-size:13px;width:90px;")
                with ui.element("div"):
                    _lbl("Precio mín (USD)")
                    inp_prmin = ui.number(value=0, min=0).props(INP).style("font-size:13px;width:110px;")
                with ui.element("div"):
                    _lbl("Precio máx (USD)")
                    inp_prmax = ui.number(value=5000, min=0).props(INP).style("font-size:13px;width:110px;")

            with ui.element("div").style(
                "display:flex;justify-content:space-between;align-items:center;"
                "border-top:1px solid #F0F4F8;padding-top:12px;flex-wrap:wrap;gap:8px;"
            ):
                with ui.element("div").style("display:flex;gap:8px;"):
                    btn_limpiar = ui.button("Limpiar").props("no-caps flat").style(
                        "color:#1A2535;border:1px solid #94A3B8;border-radius:8px;"
                        "padding:8px 16px;font-size:13px;height:40px;"
                    )
                    btn_buscar = ui.button("Buscar").props("no-caps").style(
                        "background:#1E3A5F;color:white;border-radius:8px;"
                        "font-size:13px;font-weight:600;padding:8px 20px;height:40px;"
                    )
                with ui.element("div").style("display:flex;gap:8px;"):
                    btn_guardar_fav = ui.button("Guardar búsqueda").props("no-caps flat").style(
                        "color:#2E7D62;border:1px solid #2E7D62;border-radius:8px;"
                        "padding:8px 16px;font-size:13px;height:40px;"
                    )
                    btn_exportar = ui.button("Exportar CSV").props("no-caps flat").style(
                        "color:#7B4F9E;border:1px solid #7B4F9E;border-radius:8px;"
                        "padding:8px 16px;font-size:13px;height:40px;"
                    )

        # ── Área de resultados ────────────────────────────────────────
        estado_label      = ui.html("")
        resultados_wrap   = ui.element("div").style("width:100%;")

        # ── WHERE builder ─────────────────────────────────────────────
        _BASE_JOIN = """
            FROM fact_reviews fr
            LEFT JOIN dim_vino dv       ON fr.id_vino      = dv.id_vino
            LEFT JOIN dim_pais dp       ON fr.id_pais      = dp.id_pais
            LEFT JOIN dim_variedad dvar ON fr.id_variedad  = dvar.id_variedad
            LEFT JOIN dim_catador dc    ON fr.id_catador   = dc.id_catador
            LEFT JOIN dim_bodega db     ON fr.id_bodega    = db.id_bodega
            LEFT JOIN dim_provincia dprov ON fr.id_provincia = dprov.id_provincia
            LEFT JOIN dim_precio dpr    ON fr.id_precio    = dpr.id_precio
            LEFT JOIN dim_puntos dpu    ON fr.id_puntos    = dpu.id_puntos
        """

        def _build_where(f: dict):
            conds, params = [], []
            if f.get("pais"):
                conds.append("dp.country = %s");       params.append(f["pais"])
            if f.get("variedad"):
                conds.append("dvar.variety = %s");     params.append(f["variedad"])
            if f.get("catador"):
                conds.append("dc.taster_name = %s");   params.append(f["catador"])
            if f.get("bodega"):
                conds.append("db.winery = %s");        params.append(f["bodega"])
            if f.get("puntos_min") is not None:
                conds.append("fr.points >= %s");       params.append(int(f["puntos_min"]))
            if f.get("puntos_max") is not None:
                conds.append("fr.points <= %s");       params.append(int(f["puntos_max"]))
            if f.get("precio_min") is not None:
                conds.append("fr.price >= %s");        params.append(float(f["precio_min"]))
            if f.get("precio_max") is not None:
                conds.append("fr.price <= %s");        params.append(float(f["precio_max"]))
            if f.get("texto"):
                pat = f"%{f['texto'].upper()}%"
                conds.append(
                    "(UPPER(dv.title) LIKE %s OR UPPER(dp.country) LIKE %s "
                    "OR UPPER(dvar.variety) LIKE %s OR UPPER(db.winery) LIKE %s)"
                )
                params.extend([pat, pat, pat, pat])
            where = ("WHERE " + " AND ".join(conds)) if conds else ""
            return where, params

        def _get_filtros_actuales() -> dict:
            return {
                "pais":       opts_pais.get(sel_pais.value),
                "variedad":   opts_variedad.get(sel_variedad.value),
                "catador":    opts_catador.get(sel_catador.value),
                "bodega":     opts_bodega.get(sel_bodega.value),
                "puntos_min": inp_pmin.value,
                "puntos_max": inp_pmax.value,
                "precio_min": inp_prmin.value,
                "precio_max": inp_prmax.value,
                "texto":      (inp_texto.value or "").strip(),
            }

        # ── Renderizar página de resultados ───────────────────────────
        def _renderizar_pagina():
            where  = state["where"]
            params = state["params"]
            offset = state["pagina"] * PAGE_SIZE
            total  = state["total"]
            total_pags = max(1, -(-total // PAGE_SIZE))

            try:
                conn = _db_ctx(); cur = conn.cursor()
                cur.execute(f"""
                    SELECT fr.id_review,
                           dv.title        AS vino,
                           dp.country      AS pais,
                           dvar.variety    AS variedad,
                           db.winery       AS bodega,
                           dc.taster_name  AS catador,
                           dprov.province  AS provincia,
                           dpr.rango       AS precio_rango,
                           dpu.rango       AS puntos_rango,
                           fr.points, fr.price
                    {_BASE_JOIN} {where}
                    ORDER BY fr.id_review
                    LIMIT {PAGE_SIZE} OFFSET {offset}
                """, params)
                cols_desc = [d[0] for d in cur.description]
                filas = [dict(zip(cols_desc, r)) for r in cur.fetchall()]
                cur.close()
            except Exception as ex:
                estado_label.set_content(
                    f'<div style="color:#C0392B;font-size:13px;">Error: {ex}</div>'
                )
                return

            estado_label.set_content(
                f'<div style="font-size:13px;color:#1E3A5F;font-weight:500;margin-bottom:12px;">'
                f'{total:,} resultado(s) — página {state["pagina"]+1} de {total_pags}</div>'
            )

            resultados_wrap.clear()
            with resultados_wrap:
                if not filas:
                    ui.html(
                        '<div style="padding:32px;text-align:center;color:#8FA0B5;font-size:13px;">'
                        'Sin resultados para los filtros aplicados.</div>'
                    )
                    return

                with ui.element("div").style(CARD):
                    # Tabla
                    cols_ui = [
                        {"name": k, "label": k.replace("_", " ").title(), "field": k, "align": "left"}
                        for k in filas[0].keys()
                    ]
                    ui.table(
                        columns=cols_ui, rows=filas, row_key="id_review"
                    ).classes("w-full").props("flat dense")

                    # Paginación
                    with ui.element("div").style(
                        "display:flex;align-items:center;justify-content:space-between;"
                        "margin-top:12px;padding-top:12px;border-top:1px solid #DDE3EC;flex-wrap:wrap;gap:8px;"
                    ):
                        ui.label(f"{total:,} registros").style("font-size:12px;color:#8FA0B5;")

                        with ui.element("div").style("display:flex;align-items:center;gap:6px;"):
                            btn_p = ui.button("← Anterior").props("no-caps flat dense").style(
                                "font-size:12px;color:#1E3A5F;border:1px solid #DDE3EC;"
                                "padding:3px 10px;border-radius:6px;"
                            )
                            ui.label(f"Pág {state['pagina']+1} / {total_pags}").style(
                                "font-size:12px;color:#8FA0B5;min-width:80px;text-align:center;"
                            )
                            btn_n = ui.button("Siguiente →").props("no-caps flat dense").style(
                                "font-size:12px;color:#1E3A5F;border:1px solid #DDE3EC;"
                                "padding:3px 10px;border-radius:6px;"
                            )

                        btn_p.set_enabled(state["pagina"] > 0)
                        btn_n.set_enabled((state["pagina"] + 1) * PAGE_SIZE < total)

                        def ir_prev():
                            if state["pagina"] > 0:
                                state["pagina"] -= 1
                                _renderizar_pagina()

                        def ir_next():
                            if (state["pagina"] + 1) * PAGE_SIZE < state["total"]:
                                state["pagina"] += 1
                                _renderizar_pagina()

                        btn_p.on_click(ir_prev)
                        btn_n.on_click(ir_next)

        # ── Buscar (recalcula WHERE + total, resetea a pág 0) ─────────
        def buscar():
            f = _get_filtros_actuales()
            where, params = _build_where(f)
            state["filtros_snap"] = f
            state["where"]  = where
            state["params"] = params
            state["pagina"] = 0

            try:
                conn = _db_ctx(); cur = conn.cursor()
                cur.execute(f"SELECT COUNT(*) {_BASE_JOIN} {where}", params)
                state["total"] = cur.fetchone()[0]
                cur.close()
            except Exception as ex:
                estado_label.set_content(
                    f'<div style="color:#C0392B;font-size:13px;">Error al contar: {ex}</div>'
                )
                return

            _renderizar_pagina()

        def limpiar():
            sel_pais.set_value("Todos")
            sel_variedad.set_value("Todas")
            sel_catador.set_value("Todos")
            sel_bodega.set_value("Todas")
            inp_pmin.set_value(80)
            inp_pmax.set_value(100)
            inp_prmin.set_value(0)
            inp_prmax.set_value(5000)
            inp_texto.set_value("")
            state["where"] = ""; state["params"] = []; state["total"] = 0; state["pagina"] = 0
            resultados_wrap.clear()
            estado_label.set_content("")

        # ── Exportar CSV (usa los filtros activos, sin límite de 500) ─
        def exportar_csv():
            where  = state.get("where", "")
            params = state.get("params", [])
            if not state.get("total"):
                ui.notify("Primero realiza una búsqueda.", type="warning")
                return

            estado_label.set_content(
                '<div style="font-size:13px;color:#1E3A5F;">Generando CSV completo...</div>'
            )
            try:
                conn = _db_ctx(); cur = conn.cursor()
                cur.execute(f"""
                    SELECT fr.id_review,
                           dv.title AS vino, dp.country AS pais,
                           dvar.variety AS variedad, db.winery AS bodega,
                           dc.taster_name AS catador, dprov.province AS provincia,
                           dpr.rango AS precio_rango, dpu.rango AS puntos_rango,
                           fr.points, fr.price
                    {_BASE_JOIN} {where}
                    ORDER BY fr.id_review
                """, params)
                cols_desc = [d[0] for d in cur.description]
                filas = [dict(zip(cols_desc, r)) for r in cur.fetchall()]
                cur.close()
            except Exception as ex:
                estado_label.set_content(
                    f'<div style="color:#C0392B;font-size:13px;">Error al exportar: {ex}</div>'
                )
                return

            output = io.StringIO()
            writer = csv.DictWriter(output, fieldnames=list(filas[0].keys()) if filas else [])
            writer.writeheader()
            writer.writerows(filas)
            contenido = output.getvalue()
            contenido_escaped = contenido.replace("\\", "\\\\").replace("`", "\\`").replace("$", "\\$")
            ui.run_javascript(f"""
                var blob = new Blob([`{contenido_escaped}`], {{type: 'text/csv;charset=utf-8;'}});
                var url = URL.createObjectURL(blob);
                var a = document.createElement('a');
                a.href = url; a.download = 'busqueda_avanzada.csv';
                document.body.appendChild(a); a.click();
                document.body.removeChild(a); URL.revokeObjectURL(url);
            """)
            crud.registrar_exportacion(
                "busqueda_avanzada.csv", "CSV", "fact_reviews",
                json.dumps(state.get("filtros_snap", {}))[:1000],
                len(filas), auth.usuario_actual()
            )
            ui.notify(f"CSV exportado: {len(filas):,} registros", type="positive")
            estado_label.set_content(
                f'<div style="font-size:13px;color:#1E3A5F;font-weight:500;margin-bottom:12px;">'
                f'{state["total"]:,} resultado(s) — página {state["pagina"]+1} de '
                f'{max(1,-(-state["total"]//PAGE_SIZE))}</div>'
            )

        btn_buscar.on_click(buscar)
        btn_limpiar.on_click(limpiar)
        btn_exportar.on_click(exportar_csv)

        # ── Dialog guardar favorita ───────────────────────────────────
        with ui.dialog().props("persistent") as dlg_guardar:
            with ui.element("div").style(
                "background:white;border-radius:16px;width:400px;max-width:96vw;"
                "box-shadow:0 24px 64px rgba(0,0,0,0.16);overflow:hidden;"
            ):
                with ui.element("div").style(
                    "padding:18px 22px;border-bottom:1px solid #EEF2F7;"
                    "display:flex;align-items:center;justify-content:space-between;background:#C8D0DC;"
                ):
                    ui.html('<div style="font-size:15px;font-weight:700;color:#1A2535;">Guardar búsqueda</div>')
                    ui.button(icon="close").props("flat round dense").style(
                        "color:#8FA0B5;"
                    ).on_click(dlg_guardar.close)

                with ui.element("div").style(
                    "padding:22px 24px;display:flex;flex-direction:column;gap:14px;background:#EEF2F7;"
                ):
                    ui.html(
                        '<span style="font-size:11px;font-weight:600;color:#8FA0B5;'
                        'display:block;margin-bottom:4px;">Nombre de la búsqueda</span>'
                    )
                    inp_nombre_fav = ui.input(
                        placeholder="Ej: Vinos franceses premium"
                    ).props("outlined dense").style("width:100%;font-size:13px;")
                    guardar_msg = ui.html("")

                with ui.element("div").style(
                    "padding:14px 22px;border-top:1px solid #EEF2F7;"
                    "display:flex;justify-content:flex-end;gap:10px;background:#C8D0DC;"
                ):
                    ui.button("Cancelar").props("no-caps flat").style(
                        "color:#1A2535;border:1px solid #94A3B8;border-radius:8px;"
                        "padding:7px 16px;font-size:13px;"
                    ).on_click(dlg_guardar.close)

                    def hacer_guardar():
                        nombre = (inp_nombre_fav.value or "").strip()
                        if not nombre:
                            guardar_msg.set_content(
                                '<div style="color:#C0392B;font-size:13px;">El nombre es obligatorio.</div>'
                            )
                            return
                        f = _get_filtros_actuales()
                        ok, msg = crud.guardar_busqueda(nombre, json.dumps(f), auth.usuario_actual())
                        if ok:
                            _cargar_favoritas()
                            dlg_guardar.close()   # ← cierra al guardar
                            ui.notify(f"Búsqueda '{nombre}' guardada.", type="positive")
                        else:
                            guardar_msg.set_content(
                                f'<div style="color:#A93030;font-size:13px;">{msg}</div>'
                            )

                    ui.button("Guardar").props("no-caps").style(
                        "background:#2E7D62;color:white;border-radius:8px;"
                        "font-size:13px;font-weight:600;padding:8px 20px;"
                    ).on_click(hacer_guardar)

        btn_guardar_fav.on_click(lambda: dlg_guardar.open())

        # ── Búsquedas favoritas ───────────────────────────────────────
        with ui.element("div").style(CARD + "margin-top:20px;"):
            ui.html(
                '<div style="font-size:14px;font-weight:600;color:#1A2535;margin-bottom:16px;">'
                'Búsquedas guardadas</div>'
            )
            favoritas_container = ui.element("div")

            def _cargar_favoritas():
                favoritas_container.clear()
                try:
                    favs = crud.get_busquedas_favoritas(auth.usuario_actual())
                except Exception:
                    favs = []

                with favoritas_container:
                    if not favs:
                        ui.html(
                            '<div style="color:#8FA0B5;font-size:13px;padding:8px 0;">'
                            'Sin búsquedas guardadas.</div>'
                        )
                        return

                    for fav in favs:
                        with ui.element("div").style(
                            "display:flex;align-items:center;justify-content:space-between;"
                            "padding:10px 14px;border:1px solid #DDE3EC;border-radius:8px;"
                            "margin-bottom:8px;background:#F7F9FC;"
                        ):
                            with ui.element("div"):
                                ui.html(
                                    f'<div style="font-size:13px;font-weight:500;color:#1A2535;">'
                                    f'{fav.get("nombre")}</div>'
                                )
                                ui.html(
                                    f'<div style="font-size:11px;color:#8FA0B5;">'
                                    f'{fav.get("creado_en")} — {fav.get("usuario")}</div>'
                                )

                            with ui.element("div").style("display:flex;gap:6px;"):
                                def cargar_fav(f=fav):
                                    try:
                                        datos = json.loads(f.get("filtros_json") or "{}")
                                        for k, v in opts_pais.items():
                                            if v == datos.get("pais"):
                                                sel_pais.set_value(k); break
                                        for k, v in opts_variedad.items():
                                            if v == datos.get("variedad"):
                                                sel_variedad.set_value(k); break
                                        if datos.get("puntos_min") is not None:
                                            inp_pmin.set_value(datos["puntos_min"])
                                        if datos.get("puntos_max") is not None:
                                            inp_pmax.set_value(datos["puntos_max"])
                                        if datos.get("precio_min") is not None:
                                            inp_prmin.set_value(datos["precio_min"])
                                        if datos.get("precio_max") is not None:
                                            inp_prmax.set_value(datos["precio_max"])
                                        if datos.get("texto"):
                                            inp_texto.set_value(datos["texto"])
                                        buscar()
                                    except Exception:
                                        pass

                                ui.button("Cargar").props("no-caps flat dense").style(
                                    "background:#D6EEF8;color:#1E3A5F;border-radius:6px;"
                                    "padding:4px 10px;font-size:12px;"
                                ).on_click(cargar_fav)

                                def eliminar_fav(f=fav):
                                    crud.eliminar_busqueda(f["id_busqueda"])
                                    _cargar_favoritas()

                                ui.button("Eliminar").props("no-caps flat dense").style(
                                    "background:#FDEEEE;color:#C0392B;border-radius:6px;"
                                    "padding:4px 10px;font-size:12px;"
                                ).on_click(eliminar_fav)

            _cargar_favoritas()
