"""
frontend/crud_page.py — VERSIÓN CORREGIDA
---------------------------------------------
Catálogo de Datos — paginación real + búsqueda server-side.
Dialogs construidos 100% con ui.element("div") — sin ui.card().

Editar y Eliminar siguen la misma estructura que Agregar:
- Paso 1: buscador inline dentro del body del dialog
- Selección dispara evento sel_registro
- Paso 2+: campos/confirmación aparecen tras seleccionar
"""

import asyncio
from nicegui import ui
from app.backend import auth, crud
from app.frontend.layout import build_layout

PAGE_SIZE = crud.PAGE_SIZE

TABLA_LABELS = {
    "fact_reviews":    "Reseñas (Fact Table)",
    "dim_pais":        "Países",
    "dim_variedad":    "Variedades de Uva",
    "dim_bodega":      "Bodegas",
    "dim_catador":     "Catadores",
    "dim_provincia":   "Provincias",
    "dim_region":      "Regiones",
    "dim_designation": "Designaciones",
    "dim_puntos":      "Rangos de Puntos",
    "dim_precio":      "Rangos de Precio",
    "dim_vino":        "Vinos",
}

COL_LABELS = {
    "id_review": "ID Reseña", "id_vino": "ID Vino", "id_pais": "ID País",
    "id_catador": "ID Catador", "id_bodega": "ID Bodega", "id_variedad": "ID Variedad",
    "id_provincia": "ID Provincia", "id_region": "ID Región",
    "id_designation": "ID Designación", "id_precio": "ID Precio", "id_puntos": "ID Puntos",
    "points": "Puntos", "price": "Precio (USD)", "description": "Descripción",
    "country": "País", "variety": "Variedad", "winery": "Bodega",
    "taster_name": "Catador", "taster_twitter_handle": "Twitter",
    "province": "Provincia", "region_1": "Región 1", "region_2": "Región 2",
    "designation": "Designación", "rango": "Rango", "title": "Título", "wine": "Vino",
    "precio_min": "Precio Mín", "precio_max": "Precio Máx",
    "puntos_min": "Puntos Mín", "puntos_max": "Puntos Máx",
    "vino":         "Vino",
    "pais":         "País",
    "provincia":    "Provincia",
    "region":       "Región",
    "catador":      "Catador",
    "bodega":       "Bodega",
    "variedad":     "Variedad",
    "precio_rango": "Rango Precio",
    "puntos_rango": "Rango Puntos",
}

CAMPOS_EDIT = {
    "fact_reviews":    [("points","Puntos","number"), ("price","Precio (USD)","number"), ("description","Descripción","text")],
    "dim_pais":        [("country","País","text")],
    "dim_provincia":   [("province","Provincia","text")],
    "dim_region":      [("region_1","Región 1","text"), ("region_2","Región 2","text")],
    "dim_catador":     [("taster_name","Catador","text"), ("taster_twitter_handle","Twitter","text")],
    "dim_bodega":      [("winery","Bodega","text")],
    "dim_variedad":    [("variety","Variedad","text")],
    "dim_designation": [("designation","Designación","text")],
    "dim_vino":        [("title","Título","text")],
    "dim_precio":      [("rango","Rango","text"), ("precio_min","Precio Mín","number"), ("precio_max","Precio Máx","number")],
    "dim_puntos":      [("rango","Rango","text"), ("puntos_min","Puntos Mín","number"), ("puntos_max","Puntos Máx","number")],
}

TABLAS = ["fact_reviews"] + list(crud.DIMENSIONES.keys())
TABLA_OPTIONS = {t: TABLA_LABELS.get(t, t) for t in TABLAS}

DIMS_REVIEW = [
    ("id_vino",        "dim_vino",        "id_vino",        "title",       "Vino"),
    ("id_pais",        "dim_pais",        "id_pais",        "country",     "País"),
    ("id_provincia",   "dim_provincia",   "id_provincia",   "province",    "Provincia"),
    ("id_region",      "dim_region",      "id_region",      "region_1",    "Región"),
    ("id_catador",     "dim_catador",     "id_catador",     "taster_name", "Catador"),
    ("id_bodega",      "dim_bodega",      "id_bodega",      "winery",      "Bodega"),
    ("id_variedad",    "dim_variedad",    "id_variedad",    "variety",     "Variedad"),
    ("id_designation", "dim_designation", "id_designation", "designation", "Designación"),
]


def _col_label(col: str) -> str:
    return COL_LABELS.get(col, col.replace("_", " ").title())


# ── SVGs toolbar ──────────────────────────────────────────────────────────────
_SVG_PLUS = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" '
    'style="width:15px;height:15px;flex-shrink:0">'
    '<line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>'
)
_SVG_EDIT_TB = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'style="width:15px;height:15px;flex-shrink:0">'
    '<path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/>'
    '<path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>'
)
_SVG_SEARCH = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="#8FA0B5" stroke-width="2" '
    'style="width:15px;height:15px;flex-shrink:0">'
    '<circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>'
)
_SVG_TRASH = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'style="width:15px;height:15px;flex-shrink:0">'
    '<polyline points="3 6 5 6 21 6"/>'
    '<path d="M19 6l-1 14H6L5 6"/>'
    '<path d="M10 11v6M14 11v6"/>'
    '<path d="M9 6V4h6v2"/></svg>'
)


# ══════════════════════════════════════════════════════════════════
# CSS GLOBAL
# ══════════════════════════════════════════════════════════════════
_GLOBAL_CSS = """
.q-field__label { padding-left: 0 !important; font-size: 11px !important;
                  font-weight: 500 !important; color: #8FA0B5 !important; }
.q-field__native { padding-left: 10px !important; font-size: 13px !important; }

.ng-modal-wrap {
    background: white; border-radius: 20px; width: 640px; max-width: 96vw;
    box-shadow: 0 24px 64px rgba(0,0,0,0.16); border: 1px solid #E2E8F0;
    display: flex; flex-direction: column; overflow: hidden;
}
.q-btn--flat .q-btn__content { color: inherit !important; }
.ng-modal-wrap-sm {
    background: white; border-radius: 20px; width: 520px; max-width: 96vw;
    box-shadow: 0 24px 64px rgba(0,0,0,0.16); border: 1px solid #E2E8F0;
    display: flex; flex-direction: column; overflow: hidden;
}
.ng-modal-header {
    padding: 18px 22px 16px; border-bottom: 1px solid #EEF2F7;
    display: flex; align-items: center; justify-content: space-between; background:#C8D0DC ;
}
.ng-modal-body {
    padding: 22px 24px; display: flex; flex-direction: column; gap: 18px;
    max-height: 65vh; overflow-y: auto;
    background: #EEF2F7;
}
.ng-modal-footer {
    padding: 14px 22px; border-top: 1px solid #EEF2F7;
    display: flex; justify-content: flex-end; align-items: center; gap: 10px; background: #C8D0DC;
}
.ng-step-pill {
    display: inline-flex; align-items: center; gap: 8px;
    padding: 4px 12px 4px 4px; background: #F4F7FB;
    border-radius: 20px; border: 1px solid #E2E8F0; width: fit-content;
}
.ng-step-num {
    width: 22px; height: 22px; border-radius: 50%; background: #EFF6FF;
    color: #3B82F6; font-size: 11px; font-weight: 700;
    display: flex; align-items: center; justify-content: center;
}
.ng-step-txt { font-size: 11px; font-weight: 600; color: #8FA0B5; letter-spacing: 0.6px; text-transform: uppercase; }
.ng-fields-grid   { display: grid; grid-template-columns: 1fr 1fr;     gap: 14px 20px; }
.ng-fields-grid-1 { display: grid; grid-template-columns: 1fr;         gap: 14px; }
.ng-fields-grid-3 { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 14px 16px; }
.ng-field-label { font-size: 11px; font-weight: 600; color: #8FA0B5; letter-spacing: 0.4px; margin-bottom: 5px; display: block; }
.ng-select-wrap { position: relative; }
.ng-select-wrap select {
    width: 100%; appearance: none; -webkit-appearance: none;
    background: #F7F9FC; border: 1px solid #DDE3EC; border-radius: 10px;
    padding: 9px 34px 9px 12px; font-size: 13px; color: #1A2535;
    cursor: pointer; outline: none; transition: border-color 0.15s, box-shadow 0.15s;
}
.ng-select-wrap select:focus { border-color: #3B82F6; box-shadow: 0 0 0 3px rgba(59,130,246,0.1); }
.ng-select-arrow { position: absolute; right: 11px; top: 50%; transform: translateY(-50%); pointer-events: none; color: #8FA0B5; font-size: 14px; }
.ng-divider { height: 1px; background: #EEF2F7; margin: 2px 0; }
.ng-search-box {
    background: #F4F7FB; border: 1.5px dashed #C8D4E0; border-radius: 12px;
    padding: 14px 16px; display: flex; gap: 10px; align-items: flex-end;
}
.q-btn .q-btn__content { color: inherit !important; }
.q-btn .q-btn__content span { color: inherit !important; }
.ng-msg-ok  { background: #E8F5EF; color: #1A6B3A; border: 1px solid #B8DEC9; border-radius: 10px; padding: 10px 14px; font-size: 13px; font-weight: 500; display: flex; align-items: center; gap: 8px; }
.ng-msg-err { background: #FDEEEE; color: #A93030; border: 1px solid #F0BBBB; border-radius: 10px; padding: 10px 14px; font-size: 13px; font-weight: 500; display: flex; align-items: center; gap: 8px; }
.ng-icon-add  { width: 42px; height: 42px; border-radius: 13px; background: #D8F3DC; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.ng-icon-edit { width: 42px; height: 42px; border-radius: 13px; background: #DBEAFE; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.ng-icon-del  { width: 42px; height: 42px; border-radius: 13px; background: #FEE2E2; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.ng-result-item {
    padding: 10px 14px; border-radius: 8px; cursor: pointer;
    border: 1px solid #EEF2F7; background: white; font-size: 13px;
    color: #1A2535; transition: background 0.15s, border-color 0.15s;
    display: flex; align-items: center; justify-content: space-between;
}
.ng-result-item:hover { background: #EFF6FF; border-color: #BFDBFE; }
.ng-results-list {
    display: flex; flex-direction: column; gap: 6px;
    max-height: 220px; overflow-y: auto;
    border: 1px solid #DDE3EC; border-radius: 10px;
    padding: 8px; background: #F7F9FC;
}
.ng-results-list > div:hover {
    background: #EFF6FF !important;
    border-color: #BFDBFE !important;
}
"""

# ── Helpers HTML ──────────────────────────────────────────────────────────────

def _icon_add_header() -> str:
    return (
        '<div class="ng-icon-add">'
        '<svg viewBox="0 0 24 24" fill="none" stroke="#1B4332" stroke-width="2.2" width="20" height="20">'
        '<line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg></div>'
    )

def _icon_edit_header() -> str:
    return (
        '<div class="ng-icon-edit">'
        '<svg viewBox="0 0 24 24" fill="none" stroke="#1E3A5F" stroke-width="2" width="20" height="20">'
        '<path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/>'
        '<path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg></div>'
    )

def _icon_del_header() -> str:
    return (
        '<div class="ng-icon-del">'
        '<svg viewBox="0 0 24 24" fill="none" stroke="#7F1D1D" stroke-width="2" width="20" height="20">'
        '<polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14H6L5 6"/>'
        '<path d="M10 11v6M14 11v6"/><path d="M9 6V4h6v2"/></svg></div>'
    )

def _step_pill(texto: str) -> str:
    return (
        f'<div style="display:inline-flex;align-items:center;'
        f'padding:4px 12px;background:#F4F7FB;'
        f'border-radius:20px;border:1px solid #E2E8F0;width:fit-content;">'
        f'<span style="font-size:11px;font-weight:600;color:#8FA0B5;'
        f'letter-spacing:0.6px;text-transform:uppercase;">{texto}</span></div>'
    )

def _msg_ok(texto: str) -> str:
    return (
        f'<div class="ng-msg-ok">'
        f'<svg viewBox="0 0 24 24" fill="none" stroke="#1A6B3A" stroke-width="2.2" '
        f'width="16" height="16" style="flex-shrink:0">'
        f'<path d="M20 6L9 17l-5-5"/></svg>{texto}</div>'
    )

def _msg_err(texto: str) -> str:
    return (
        f'<div class="ng-msg-err">'
        f'<svg viewBox="0 0 24 24" fill="none" stroke="#A93030" stroke-width="2.2" '
        f'width="16" height="16" style="flex-shrink:0">'
        f'<circle cx="12" cy="12" r="10"/>'
        f'<line x1="15" y1="9" x2="9" y2="15"/>'
        f'<line x1="9" y1="9" x2="15" y2="15"/></svg>{texto}</div>'
    )

def _field_label(texto: str) -> str:
    return f'<span class="ng-field-label">{texto}</span>'

_INP    = "outlined"
_INP_ST = "font-size:13px !important; width:100%;"


# ══════════════════════════════════════════════════════════════════
# PÁGINA PRINCIPAL
# ══════════════════════════════════════════════════════════════════
def crud_page():
    if not auth.esta_autenticado():
        ui.navigate.to("/")
        return

    # Viewer puede ver pero no modificar — se pasa como variable a la UI
    solo_lectura = not auth.es_analista()

    from starlette.requests import Request

    tabla_inicial = "fact_reviews"
    try:
        request: Request = ui.context.client.request
        tabla_inicial = request.query_params.get("table", "fact_reviews")
        if tabla_inicial not in TABLA_OPTIONS:
            tabla_inicial = "fact_reviews"
    except Exception:
        tabla_inicial = "fact_reviews"

    with build_layout("/crud"):
        ui.add_css(_GLOBAL_CSS)
        ui.html(
            '<div style="margin-bottom:20px;">'
            '<h1 style="font-size:clamp(16px,2.5vw,22px);font-weight:700;color:#1A2535;margin:0;">'
            'Catálogo de Datos</h1></div>'
        )
        with ui.column().classes("w-full").style("gap:0;width:100%;"):
            _render_tabla(tabla_inicial, solo_lectura)


# ══════════════════════════════════════════════════════════════════
# HELPER: resumen legible de un registro
# ══════════════════════════════════════════════════════════════════
def _resumen_fila(row: dict, tabla: str) -> str:
    if tabla == "fact_reviews":
        partes = []
        if row.get("vino"):   partes.append(str(row["vino"])[:40])
        if row.get("pais"):   partes.append(str(row["pais"]))
        if row.get("points"): partes.append(f"{row['points']} pts")
        if row.get("price"):  partes.append(f"${row['price']}")
        return " · ".join(partes) if partes else f"ID {row.get('id_review','?')}"
    else:
        vals = [str(v) for k, v in row.items() if not k.startswith("id_") and v is not None]
        return " · ".join(vals[:3]) if vals else str(list(row.values())[0])


# ══════════════════════════════════════════════════════════════════
# TABLA + DIALOGS
# ══════════════════════════════════════════════════════════════════
def _render_tabla(tabla: str, solo_lectura: bool = False):
    nombre_legible = TABLA_LABELS.get(tabla, tabla)
    campos = CAMPOS_EDIT.get(tabla, [])

    pk_col = "id_review" if tabla == "fact_reviews" else crud.DIMENSIONES.get(tabla, (None,))[0]

    state = {"pagina": 0, "busqueda": "", "total": 0}

    _expected_page = {"val": None}
    _page_timer    = {"t": None}
    _search_timer  = {"t": None}

    _cache_opciones:    dict = {}
    _cache_puntos_full: dict = {}
    _cache_precio_full: dict = {}
    _cache_listo = {"ok": False}

    # IDs seleccionados para editar / eliminar
    _sel_edit = {"id": None, "row": None}
    _sel_del  = {"id": None, "row": None}

    # ── Cargar caché de dimensiones (sólo para fact_reviews) ─────
    if tabla == "fact_reviews":
        async def _cargar_cache():
            loop = asyncio.get_event_loop()
            def _trabajo():
                co = {}
                for fk, dim_tabla, dim_id, dim_val, _ in DIMS_REVIEW:
                    filas_op = crud.get_opciones_dimension(dim_tabla, dim_id, dim_val, 200)
                    co[fk] = {str(lbl): id_ for id_, lbl in filas_op}
                cp = {}
                for r in crud._query("SELECT id_puntos, rango, puntos_min, puntos_max FROM dim_puntos ORDER BY puntos_min"):
                    k = f"{r['rango']} ({r['puntos_min']}–{r['puntos_max']})"
                    cp[k] = (r["id_puntos"], r["puntos_min"], r["puntos_max"])
                cpr = {}
                for r in crud._query("SELECT id_precio, rango, precio_min, precio_max FROM dim_precio ORDER BY precio_min"):
                    k = f"{r['rango']} (${r['precio_min']}–${r['precio_max']})"
                    cpr[k] = (r["id_precio"], r["precio_min"], r["precio_max"])
                return co, cp, cpr
            co, cp, cpr = await loop.run_in_executor(None, _trabajo)
            _cache_opciones.update(co)
            _cache_puntos_full.update(cp)
            _cache_precio_full.update(cpr)
            _cache_listo["ok"] = True
        ui.timer(0, _cargar_cache, once=True)

    # ── Fetch de datos ────────────────────────────────────────────
    def _fetch():
        off = state["pagina"] * PAGE_SIZE
        txt = state["busqueda"]
        try:
            if tabla == "fact_reviews":
                filas = crud.buscar_reviews(txt, PAGE_SIZE, off) if txt else crud.get_reviews(PAGE_SIZE, off)
                total = crud.contar_reviews(txt)
            else:
                filas = crud.buscar_dimension(tabla, txt, PAGE_SIZE, off) if txt else crud.get_dimension(tabla, PAGE_SIZE, off)
                total = crud.contar_dimension(tabla, txt)
        except Exception as ex:
            return [], 0, str(ex)
        return filas, total, None

    filas, total, err = _fetch()
    state["total"] = total
    total_paginas = max(1, -(-total // PAGE_SIZE))

    # ── Tabla principal ───────────────────────────────────────────
    with ui.element("div").style(
        "width:100%;overflow:hidden;border:1px solid #DDE3EC;"
        "background:white;box-shadow:0 1px 3px rgba(0,0,0,0.04);"
    ):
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
                    ui.input(placeholder="Buscar en todos los campos…")
                    .props("borderless dense")
                    .style("flex:1;font-size:13px;background:transparent;")
                )

            with ui.element("div").style("display:flex;gap:8px;flex-shrink:0;"):
                btn_add = ui.button().props("no-caps flat dense").style(
                    "background:#1B4332;color:#FFFFFF;border:none;"
                    "padding:5px 14px;font-size:12.5px;font-weight:600;"
                    "display:flex;align-items:center;gap:6px;height:34px;border-radius:6px;"
                )
                with btn_add:
                    ui.html(_SVG_PLUS)
                    ui.label("Agregar").style("color:white !important;")

                btn_edit = ui.button().props("no-caps flat dense").style(
                    "background:#1E3A5F;color:#FFFFFF;border:none;"
                    "padding:5px 14px;font-size:12.5px;font-weight:600;"
                    "display:flex;align-items:center;gap:6px;height:34px;border-radius:6px;"
                )
                with btn_edit:
                    ui.html(_SVG_EDIT_TB)
                    ui.label("Editar").style("color:white !important;")

                btn_del = ui.button().props("no-caps flat dense").style(
                    "background:#7F1D1D;color:#FFFFFF;border:none;"
                    "padding:5px 14px;font-size:12.5px;font-weight:600;"
                    "display:flex;align-items:center;gap:6px;height:34px;border-radius:6px;"
                )
                with btn_del:
                    ui.html(_SVG_TRASH)
                    ui.label("Eliminar").style("color:white !important;")

                # Solo lectura para Viewer
                if solo_lectura:
                    btn_add.set_visibility(False)
                    btn_edit.set_visibility(False)
                    btn_del.set_visibility(False)
                    ui.html(
                        '<span style="font-size:12px;color:#8FA0B5;padding:0 8px;'
                        'align-self:center;">Solo lectura</span>'
                    )

        if err:
            ui.html(f'<div style="padding:20px;color:#C0392B;font-size:13px;"><b>Error:</b> {err}</div>')
            return
        if not filas:
            ui.html('<div style="padding:32px;text-align:center;color:#8FA0B5;font-size:13px;">Sin registros.</div>')
            return

        columnas = list(filas[0].keys())
        cols_ui = []
        for c in columnas:
                if c.startswith("id_") or c in ("points", "price", "puntos_min", "puntos_max", "precio_min", "precio_max"):
                    align = "center"
                else:
                    align = "left"
                cols_ui.append({"name": c, "label": _col_label(c), "field": c, "sortable": True, "align": align})
        tabla_ui = (
            ui.table(columns=cols_ui, rows=filas, row_key=columnas[0])
            .classes("w-full")
            .style("font-size:13px;")
            .props("flat")
        )

        with ui.element("div").style(
            "padding:10px 16px;border-top:1px solid #DDE3EC;"
            "display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;"
        ):
            page_lbl = ui.label(f"{total} registros").style("font-size:12px;color:#8FA0B5;")
            with ui.element("div").style("display:flex;align-items:center;gap:6px;"):
                btn_prev = ui.button("← Anterior").props("no-caps flat dense").style(
                    "font-size:12px;color:#1E3A5F;border:1px solid #DDE3EC;padding:3px 10px;border-radius:6px;"
                )
                page_inp = ui.number(value=1, min=1, max=total_paginas).props("borderless dense").style(
                    "width:56px;font-size:12px;border:1px solid #DDE3EC;background:white;padding:2px 6px;"
                )
                ui.label(f"/ {total_paginas}").style("font-size:12px;color:#8FA0B5;")
                btn_next = ui.button("Siguiente →").props("no-caps flat dense").style(
                    "font-size:12px;color:#1E3A5F;border:1px solid #DDE3EC;padding:3px 10px;border-radius:6px;"
                )

    # ── Callbacks paginación / búsqueda ──────────────────────────
    def _actualizar():
        filas2, total2, err2 = _fetch()
        state["total"] = total2
        tp = max(1, -(-total2 // PAGE_SIZE))
        tabla_ui.rows = filas2 if not err2 else []
        tabla_ui.update()
        page_lbl.set_text(f"{total2} registros")
        page_inp.max = tp
        nueva_val = state["pagina"] + 1
        _expected_page["val"] = nueva_val
        page_inp.set_value(nueva_val)
        btn_prev.set_enabled(state["pagina"] > 0)
        btn_next.set_enabled((state["pagina"] + 1) * PAGE_SIZE < total2)

    def on_search(e):
        if _search_timer["t"] is not None:
            _search_timer["t"].cancel()
        try:
            val = e.value if e.value is not None else e.sender.value
        except Exception:
            val = ""
        def buscar():
            _search_timer["t"] = None
            state["busqueda"] = (val or "").strip()
            state["pagina"]   = 0
            _actualizar()
        _search_timer["t"] = ui.timer(0.5, buscar, once=True)

    def on_prev():
        if state["pagina"] > 0:
            state["pagina"] -= 1
            _actualizar()

    def on_next():
        if (state["pagina"] + 1) * PAGE_SIZE < state["total"]:
            state["pagina"] += 1
            _actualizar()

    def on_page_inp(e):
        if not e.value:
            return
        try:
            nueva = int(e.value)
        except Exception:
            return
        if nueva == _expected_page["val"]:
            _expected_page["val"] = None
            return
        _expected_page["val"] = None
        if _page_timer["t"] is not None:
            _page_timer["t"].cancel()
        def navegar():
            _page_timer["t"] = None
            tp        = max(1, -(-state["total"] // PAGE_SIZE))
            nueva_pag = max(0, min(nueva - 1, tp - 1))
            if nueva_pag != state["pagina"]:
                state["pagina"] = nueva_pag
                _actualizar()
        _page_timer["t"] = ui.timer(0.6, navegar, once=True)

    btn_prev.on_click(on_prev)
    btn_next.on_click(on_next)
    page_inp.on_value_change(on_page_inp)
    search_inp.on_value_change(on_search)
    btn_prev.set_enabled(False)
    btn_next.set_enabled(total > PAGE_SIZE)


    # ══════════════════════════════════════════════════════════════════
    # HELPER INTERNO: buscador inline (igual al de Agregar)
    # Busca en la tabla actual y llama on_seleccion(id_val, row)
    # cuando el usuario hace clic en un resultado.
    # Cada dialog usa un nombre de evento único para evitar colisiones.
    # ══════════════════════════════════════════════════════════════════
    def _build_buscador_inline(sel_state: dict, on_seleccion):
        """
        Buscador de registros con botones reales de NiceGUI (no CustomEvent JS).
        - sel_state: dict {'id': None, 'row': None}
        - on_seleccion: función(id_val, row) llamada al seleccionar
        """
        busq_timer = {"t": None}

        with ui.element("div").style(
            "display:flex;align-items:center;gap:8px;"
            "border:1px solid #DDE3EC;padding:0 10px;background:#F7F9FC;"
            "height:38px;border-radius:8px;margin-bottom:8px;"
        ):
            ui.html(_SVG_SEARCH)
            busq_inp = (
                ui.input(placeholder="Escribe para buscar…")
                .props("borderless dense")
                .style("flex:1;font-size:13px;background:transparent;")
            )

        resultados_wrap = ui.element("div").style("display:none;")
        with resultados_wrap:
            ui.html(_field_label("Resultados — haz clic para seleccionar"))
            lista_container = ui.element("div").style(
                "display:flex;flex-direction:column;gap:6px;"
                "max-height:220px;overflow-y:auto;"
                "border:1px solid #DDE3EC;border-radius:10px;"
                "padding:8px;background:#F7F9FC;"
            )

        sel_info = ui.html("")

        def buscar_registros(texto):
            texto = texto.strip()
            if len(texto) < 2:
                resultados_wrap.style("display:none;")
                return
            try:
                if tabla == "fact_reviews":
                    filas_b = crud.buscar_reviews(texto, 10, 0)
                else:
                    filas_b = crud.buscar_dimension(tabla, texto, 10, 0)
            except Exception:
                filas_b = []

            lista_container.clear()
            resultados_wrap.style("display:block;")

            if not filas_b:
                with lista_container:
                    ui.html('<div style="padding:12px;color:#8FA0B5;font-size:13px;text-align:center;">Sin resultados</div>')
                return

            with lista_container:
                for row in filas_b:
                    id_val  = row.get(pk_col)
                    resumen = _resumen_fila(row, tabla)

                    def hacer_click(r=row, iv=id_val):
                        sel_state["id"]  = iv
                        sel_state["row"] = r
                        res = _resumen_fila(r, tabla)
                        sel_info.set_content( ""
                        )
                        resultados_wrap.style("display:none;")
                        busq_inp.set_value("")
                        lista_container.clear()
                        on_seleccion(iv, r)

                    with ui.element("div").style(
                        "width:100%;padding:8px 14px;border-radius:8px;cursor:pointer;"
                        "border:1px solid #EEF2F7;background:white;"
                        "display:flex;align-items:center;justify-content:space-between;"
                        "transition:background 0.15s,border-color 0.15s;box-sizing:border-box;"
                    ).on("click", hacer_click).on("mouseover", lambda e, el=None: None):
                        ui.label(resumen).style(
                            "font-size:13px;color:#1A2535;flex:1;text-align:left;"
                        )
                        ui.label(f"ID {id_val}").style(
                            "font-size:11px;color:#8FA0B5;background:#F1F5F9;"
                            "padding:2px 8px;border-radius:20px;flex-shrink:0;"
                        )

        def on_busq(e):
            if busq_timer["t"] is not None:
                busq_timer["t"].cancel()
            val = (e.value or "").strip()
            busq_timer["t"] = ui.timer(0.4, lambda: buscar_registros(val), once=True)

        busq_inp.on_value_change(on_busq)
        return sel_info  


    # ══════════════════════════════════════════════════════════════════
    # HELPER: construir selectores de dimensiones (fact_reviews)
    # Espera a que la caché esté lista antes de renderizar.
    # prefix distingue instancias (add_ / edit_)
    # ══════════════════════════════════════════════════════════════════
    async def _esperar_cache():
        """Espera hasta que _cache_listo['ok'] sea True (máx 3 s)."""
        for _ in range(30):
            if _cache_listo["ok"]:
                return True
            await asyncio.sleep(0.1)
        return False

    def _build_selectores_dims(contenedor, inputs_dict: dict, loading_label=None):
        """
        Construye los ui.select de dimensiones dentro de `contenedor`.
        inputs_dict: se rellena con {fk: (select_widget, opciones_dict)}
        loading_label: ui.label opcional para mostrar estado de carga
        """
        async def _construir():
            ok = await _esperar_cache()
            if loading_label:
                loading_label.set_text("")
            if not ok:
                if loading_label:
                    loading_label.set_text("⚠️ Error cargando opciones")
                return

            contenedor.clear()
            with contenedor:
                with ui.element("div").classes("ng-fields-grid"):
                    for fk, dim_tabla, dim_id, dim_val, dim_label in DIMS_REVIEW:
                        opciones_dict = dict(_cache_opciones.get(fk, {}))
                        with ui.element("div"):
                            ui.html(_field_label(dim_label))
                            sel = (
                                ui.select(options=list(opciones_dict.keys()), with_input=True)
                                .props(_INP)
                                .style(_INP_ST)
                            )
                            inputs_dict[fk] = (sel, opciones_dict)

                            def make_updater(s=sel, od=opciones_dict, dt=dim_tabla, di=dim_id, dv=dim_val):
                                def on_filter(e):
                                    try:
                                        texto = (e.args if isinstance(e.args, str) else (e.args or {}).get("value", "") or "").strip()
                                    except Exception:
                                        texto = ""
                                    if len(texto) < 2:
                                        return
                                    nuevas = crud.get_opciones_dimension(dt, di, dv, 50, texto)
                                    od.clear()
                                    od.update({str(lbl): id_ for id_, lbl in nuevas})
                                    s.options = list(od.keys())
                                    s.update()
                                return on_filter
                            sel.on("filter", make_updater())

        ui.timer(0, _construir, once=True)

    def _build_selectores_puntos_precio(
        cont_puntos, cont_precio, cont_hints, cont_exactos,
        inputs_dict: dict
    ):
        """Construye los selectores de rango puntos/precio y campos exactos."""
        async def _construir():
            ok = await _esperar_cache()
            if not ok:
                return

            opts_p  = dict(_cache_puntos_full)
            opts_pr = dict(_cache_precio_full)

            cont_puntos.clear()
            cont_precio.clear()
            cont_hints.clear()
            cont_exactos.clear()

            with cont_puntos:
                ui.html(_field_label("Rango de puntos"))
                sel_puntos = (
                    ui.select(options=list(opts_p.keys()), with_input=False)
                    .props(_INP).style(_INP_ST)
                )
                inputs_dict["id_puntos_sel"] = (sel_puntos, {k: v[0] for k, v in opts_p.items()})

            with cont_precio:
                ui.html(_field_label("Rango de precio"))
                sel_precio = (
                    ui.select(options=list(opts_pr.keys()), with_input=False)
                    .props(_INP).style(_INP_ST)
                )
                inputs_dict["id_precio_sel"] = (sel_precio, {k: v[0] for k, v in opts_pr.items()})

            with cont_hints:
                with ui.element("div").classes("ng-fields-grid").style("margin-top:-8px;"):
                    with ui.element("div"):
                        hint_puntos = ui.html("")
                    with ui.element("div"):
                        hint_precio = ui.html("")

            with cont_exactos:
                with ui.element("div").classes("ng-fields-grid"):
                    with ui.element("div"):
                        ui.html(_field_label("Puntos exactos"))
                        inp_points = ui.number(min=80, max=100).props(_INP).style(_INP_ST)
                        inputs_dict["points"] = inp_points
                    with ui.element("div"):
                        ui.html(_field_label("Precio exacto (USD)"))
                        inp_price = ui.number(min=0).props(_INP).style(_INP_ST)
                        inputs_dict["price"] = inp_price

            def on_rango_p(e):
                lbl = e.value or ""
                if lbl in opts_p:
                    _, pmin, pmax = opts_p[lbl]
                    hint_puntos.set_content(f'<span style="font-size:11px;color:#0369A1;font-weight:500;">Válido: {pmin}–{pmax}</span>')
                    inp_points.min = pmin
                    inp_points.max = pmax
                    inp_points.set_value(pmin)

            def on_rango_pr(e):
                lbl = e.value or ""
                if lbl in opts_pr:
                    _, prmin, prmax = opts_pr[lbl]
                    hint_precio.set_content(f'<span style="font-size:11px;color:#0369A1;font-weight:500;">Válido: ${prmin}–${prmax}</span>')
                    inp_price.min  = prmin
                    inp_price.max  = prmax
                    inp_price.set_value(prmin)

            sel_puntos.on_value_change(on_rango_p)
            sel_precio.on_value_change(on_rango_pr)

        ui.timer(0, _construir, once=True)


    # ══════════════════════════════════════════════════════════════════
    # DIALOG AGREGAR
    # ══════════════════════════════════════════════════════════════════
    with ui.dialog().props("persistent") as dlg_add:
        with ui.element("div").classes("ng-modal-wrap"):

            with ui.element("div").classes("ng-modal-header"):
                with ui.element("div").style("display:flex;align-items:center;gap:14px;"):
                    ui.html(_icon_add_header())
                    with ui.element("div").style("display:flex;flex-direction:column;gap:3px;"):
                        ui.html('<div style="font-size:15px;font-weight:700;color:#1A2535;">Agregar registro</div>')
                        ui.html(f'<div style="font-size:12px;color:#8FA0B5;">{nombre_legible}</div>')
                ui.button(icon="close").props("flat round dense").style(
                    "color:#8FA0B5;width:32px;height:32px;"
                ).on_click(dlg_add.close)

            with ui.element("div").classes("ng-modal-body"):
                add_inputs: dict = {}
                add_loading = ui.label("").style("font-size:12px;color:#8FA0B5;")
                

                if tabla == "fact_reviews":
                    ui.html(_step_pill("Dimensiones de la reseña"))
                    add_loading.set_text("Cargando opciones...")
                    add_dim_container = ui.element("div")
                    _build_selectores_dims(add_dim_container, add_inputs, add_loading)

                    ui.html('<div class="ng-divider"></div>')
                    ui.html(_step_pill("Datos de la reseña"))

                    add_puntos_container  = ui.element("div")
                    add_precio_container  = ui.element("div")
                    add_hints_container   = ui.element("div")
                    add_exactos_container = ui.element("div")
                    _build_selectores_puntos_precio(
                        add_puntos_container, add_precio_container,
                        add_hints_container, add_exactos_container,
                        add_inputs
                    )

                    with ui.element("div").style("display:grid;grid-template-columns:1fr;gap:4px;"):
                        with ui.element("div"):
                            ui.html(_field_label("Descripción"))
                            add_inputs["description"] = (
                                ui.textarea(placeholder="Notas de cata…")
                                .props(_INP)
                                .style("width:100%;min-width:0;")
                            )

                else:
                    ui.html(_step_pill("Campos del registro"))
                    n = len(campos)
                    campos_normales = [c for c in campos if c[0] not in ("description", "title")]
                    campos_full     = [c for c in campos if c[0] in ("description", "title")]
                    grid_cls = "ng-fields-grid-1" if n == 1 else ("ng-fields-grid" if n <= 2 else "ng-fields-grid-3")

                    with ui.element("div").classes(grid_cls):
                        for field, label, ftype in campos_normales:
                            with ui.element("div"):
                                ui.html(_field_label(label))
                                add_inputs[field] = ui.number().props(_INP).style(_INP_ST) if ftype == "number" else ui.input().props(_INP).style(_INP_ST)
                        for field, label, ftype in campos_full:
                            with ui.element("div").style("grid-column:1/-1;"):
                                ui.html(_field_label(label))
                                add_inputs[field] = ui.input().props(_INP).style(_INP_ST)

                add_msg = ui.html("")

            with ui.element("div").classes("ng-modal-footer"):
                ui.button("Cancelar").props("no-caps flat").style(
                    "color:#1A2535 !important;font-size:13px;border:1px solid #94A3B8;border-radius:9px;padding:7px 18px;"
                ).on_click(dlg_add.close)

                def hacer_agregar():
                    if tabla == "fact_reviews" and not _cache_listo["ok"]:
                        add_msg.set_content(_msg_err("Cargando opciones, intenta en un momento…"))
                        return
                    try:
                        if tabla == "fact_reviews":
                            datos = {}
                            for fk, _, _, _, _ in DIMS_REVIEW:
                                if fk not in add_inputs:
                                    add_msg.set_content(_msg_err(f"Campo {fk} no está listo. Espera un momento."))
                                    return
                                sel, opciones_dict = add_inputs[fk]
                                datos[fk] = opciones_dict.get(sel.value)
                            sel_p,  od_p  = add_inputs["id_puntos_sel"]
                            sel_pr, od_pr = add_inputs["id_precio_sel"]
                            datos["id_puntos"]   = od_p.get(sel_p.value)
                            datos["id_precio"]   = od_pr.get(sel_pr.value)
                            datos["points"]      = int(add_inputs["points"].value or 0)
                            datos["price"]       = float(add_inputs["price"].value or 0)
                            datos["description"] = str(
                                add_inputs["description"].value
                                if not isinstance(add_inputs["description"], tuple)
                                else add_inputs["description"][0].value or ""
                            )
                            next_id      = crud._next_id("fact_reviews", "id_review")
                            datos_con_id = {"id_review": next_id, **datos}
                            crud._ejecutar(
                                f"INSERT INTO fact_reviews ({','.join(datos_con_id.keys())}) VALUES ({','.join(['%s']*len(datos_con_id))})",
                                list(datos_con_id.values())
                            )
                        else:
                            datos = {}
                            for field, _, ftype in campos:
                                inp = add_inputs[field]
                                val = inp.value if not isinstance(inp, tuple) else inp[0].value
                                datos[field] = float(val or 0) if ftype == "number" else str(val or "")
                            id_col       = crud.DIMENSIONES[tabla][0]
                            next_id      = crud._next_id(tabla, id_col)
                            datos_con_id = {id_col: next_id, **datos}
                            crud._ejecutar(
                                f"INSERT INTO {tabla} ({','.join(datos_con_id.keys())}) VALUES ({','.join(['%s']*len(datos_con_id))})",
                                list(datos_con_id.values())
                            )
                        # Limpiar campos
                        for v in add_inputs.values():
                            inp = v[0] if isinstance(v, tuple) else v
                            inp.set_value(None)
                        _actualizar()
                        dlg_add.close()
                        ui.notify("Registro agregado correctamente.", type="positive")
                    except Exception as ex:
                        add_msg.set_content(_msg_err(str(ex)))

                ui.button("Agregar registro").props("no-caps").style(
                    "background:#1B4332;color:white !important;border:none;border-radius:9px;"
                    "font-size:13px;font-weight:600;padding:8px 22px;"
                ).on_click(hacer_agregar)


    # ══════════════════════════════════════════════════════════════════
    # DIALOG EDITAR
    # Misma estructura que Agregar:
    #   Paso 1 → buscador inline
    #   Paso 2 → campos (ocultos hasta que se seleccione un registro)
    # ══════════════════════════════════════════════════════════════════
    edit_inputs: dict = {}

    with ui.dialog().props("persistent") as dlg_edit:
        with ui.element("div").classes("ng-modal-wrap"):

            with ui.element("div").classes("ng-modal-header"):
                with ui.element("div").style("display:flex;align-items:center;gap:14px;"):
                    ui.html(_icon_edit_header())
                    with ui.element("div").style("display:flex;flex-direction:column;gap:3px;"):
                        ui.html('<div style="font-size:15px;font-weight:700;color:#1A2535;">Editar registro</div>')
                        ui.html(f'<div style="font-size:12px;color:#8FA0B5;">{nombre_legible}</div>')
                ui.button(icon="close").props("flat round dense").style(
                    "color:#8FA0B5;width:32px;height:32px;"
                ).on_click(dlg_edit.close)

            with ui.element("div").classes("ng-modal-body"):

                # ── Paso 1: buscador ──────────────────────────────
                ui.html(_step_pill("Buscar y seleccionar registro"))
                edit_sel_info = _build_buscador_inline(_sel_edit, lambda id_val, row: _on_sel_edit(id_val, row))

                # ── Paso 2: campos (oculto al inicio) ────────────
                edit_section = ui.element("div").style("display:flex;flex-direction:column;gap:14px;")
                edit_section.set_visibility(False)
                with edit_section:
                    ui.html('<div class="ng-divider"></div>')

                    if tabla == "fact_reviews":
                        ui.html(_step_pill("Dimensiones de la reseña"))
                        edit_dim_container = ui.element("div")
                        _build_selectores_dims(edit_dim_container, edit_inputs)

                        ui.html('<div class="ng-divider"></div>')
                        ui.html(_step_pill("Datos de la reseña"))

                        edit_puntos_container  = ui.element("div")
                        edit_precio_container  = ui.element("div")
                        edit_hints_container   = ui.element("div")
                        edit_exactos_container = ui.element("div")
                        _build_selectores_puntos_precio(
                            edit_puntos_container, edit_precio_container,
                            edit_hints_container, edit_exactos_container,
                            edit_inputs
                        )

                        with ui.element("div").style("display:grid;grid-template-columns:1fr;gap:4px;"):
                            with ui.element("div"):
                                ui.html(_field_label("Descripción"))
                                edit_inputs["description"] = (
                                    ui.textarea()
                                    .props(_INP)
                                    .style("width:100%;min-width:0;")
                                )

                    else:
                        ui.html(_step_pill("Modificar campos"))
                        n_edit = len(campos)
                        campos_norm_e = [c for c in campos if c[0] not in ("description", "title")]
                        campos_full_e = [c for c in campos if c[0] in ("description", "title")]
                        grid_cls_e = "ng-fields-grid-1" if n_edit == 1 else ("ng-fields-grid" if n_edit <= 2 else "ng-fields-grid-3")

                        with ui.element("div").classes(grid_cls_e):
                            for field, label, ftype in campos_norm_e:
                                with ui.element("div"):
                                    ui.html(_field_label(label))
                                    edit_inputs[field] = ui.number().props(_INP).style(_INP_ST) if ftype == "number" else ui.input().props(_INP).style(_INP_ST)
                            for field, label, ftype in campos_full_e:
                                with ui.element("div").style("grid-column:1/-1;"):
                                    ui.html(_field_label(label))
                                    edit_inputs[field] = ui.textarea().props(_INP).style(_INP_ST)

                edit_msg = ui.html("")

            with ui.element("div").classes("ng-modal-footer"):
                ui.button("Cancelar").props("no-caps flat").style(
                    "color:#1A2535 !important;font-size:13px;border:1px solid #94A3B8;border-radius:9px;padding:7px 18px;"
                ).on_click(dlg_edit.close)

                btn_guardar = ui.button("Guardar cambios").props("no-caps").style(
                    "background:#1E3A5F;color:#DBEAFE;border:none;border-radius:9px;"
                    "font-size:13px;font-weight:600;padding:8px 22px;"
                )
                btn_guardar.set_visibility(False)

                def hacer_editar():
                    id_val = _sel_edit.get("id")
                    if not id_val:
                        edit_msg.set_content(_msg_err("Selecciona un registro primero."))
                        return
                    try:
                        if tabla == "fact_reviews":
                            datos = {}
                            for fk, _, _, _, _ in DIMS_REVIEW:
                                if fk not in edit_inputs:
                                    edit_msg.set_content(_msg_err(f"Campo {fk} no está listo."))
                                    return
                                sel, od = edit_inputs[fk]
                                datos[fk] = od.get(sel.value)
                            sel_p,  od_p  = edit_inputs["id_puntos_sel"]
                            sel_pr, od_pr = edit_inputs["id_precio_sel"]
                            datos["id_puntos"]   = od_p.get(sel_p.value)
                            datos["id_precio"]   = od_pr.get(sel_pr.value)
                            datos["points"]      = int(edit_inputs["points"].value or 0)
                            datos["price"]       = float(edit_inputs["price"].value or 0)
                            datos["description"] = str(edit_inputs["description"].value or "")
                            sets = ", ".join([f"{k}=%s" for k in datos])
                            crud._ejecutar(
                                f"UPDATE fact_reviews SET {sets} WHERE id_review=%s",
                                list(datos.values()) + [id_val]
                            )
                        else:
                            id_col = crud.DIMENSIONES[tabla][0]
                            sets   = ", ".join([f"{f}=%s" for f, _, _ in campos])
                            vals   = [
                                float(edit_inputs[f].value or 0) if t == "number"
                                else str(edit_inputs[f].value or "")
                                for f, _, t in campos
                            ]
                            crud._ejecutar(
                                f"UPDATE {tabla} SET {sets} WHERE {id_col}=%s",
                                vals + [id_val]
                            )
                        _actualizar()
                        dlg_edit.close()
                        ui.notify("Registro actualizado correctamente.", type="positive")
                    except Exception as ex:
                        edit_msg.set_content(_msg_err(str(ex)))

                btn_guardar.on_click(hacer_editar)

    def _on_sel_edit(id_val, row):
        """Callback al seleccionar un registro en el dialog Editar."""
        _sel_edit["id"]  = id_val
        _sel_edit["row"] = row
        edit_msg.set_content("")

        # Mostrar sección de campos y botón guardar
        edit_section.set_visibility(True)
        btn_guardar.set_visibility(True)

        async def _rellenar():
            if tabla == "fact_reviews":
                # Esperar más tiempo y más iteraciones
                for _ in range(100):  # era 50
                    if _cache_listo["ok"] and len(edit_inputs) >= len(DIMS_REVIEW) + 4:
                        break
                    await asyncio.sleep(0.1)

                # Si el row no trae los FK directamente, recargar desde BD
                row_completo = row
                if "id_vino" not in row or row.get("id_vino") is None:
                    filas_bd = crud._query(
                        "SELECT * FROM fact_reviews WHERE id_review=%s", [id_val]
                    )
                    if filas_bd:
                        row_completo = filas_bd[0]

                # Dimensiones
                for fk, dim_tabla, dim_id, dim_val, _ in DIMS_REVIEW:
                    if fk not in edit_inputs:
                        continue
                    sel, od = edit_inputs[fk]
                    id_actual = row_completo.get(fk)
                    if id_actual:
                        filas_dim = crud._query(
                            f"SELECT {dim_id}, {dim_val} FROM {dim_tabla} WHERE {dim_id}=%s",
                            [id_actual]
                        )
                        if filas_dim:
                            lbl = str(filas_dim[0][dim_val])
                            if lbl not in od:
                                od[lbl] = id_actual
                            if lbl not in sel.options:
                                sel.options = [lbl] + sel.options
                                sel.update()
                            sel.set_value(lbl)

                # Puntos
                if "id_puntos_sel" in edit_inputs:
                    sel_p, od_p = edit_inputs["id_puntos_sel"]
                    for lbl, id_ in od_p.items():
                        if id_ == row_completo.get("id_puntos"):
                            sel_p.set_value(lbl)
                            break

                # Precio
                if "id_precio_sel" in edit_inputs:
                    sel_pr, od_pr = edit_inputs["id_precio_sel"]
                    for lbl, id_ in od_pr.items():
                        if id_ == row_completo.get("id_precio"):
                            sel_pr.set_value(lbl)
                            break

                if "points" in edit_inputs:
                    edit_inputs["points"].set_value(row_completo.get("points"))
                if "price" in edit_inputs:
                    edit_inputs["price"].set_value(row_completo.get("price"))
                if "description" in edit_inputs:
                    inp = edit_inputs["description"]
                    val = inp[0].value if isinstance(inp, tuple) else None
                    target = inp[0] if isinstance(inp, tuple) else inp
                    target.set_value(row_completo.get("description") or "")
            else:
                for field, _, _ in campos:
                    if field in edit_inputs:
                        edit_inputs[field].set_value(row.get(field))

        ui.timer(0, _rellenar, once=True)


    # ══════════════════════════════════════════════════════════════════
    # DIALOG ELIMINAR
    # Misma estructura que Agregar:
    #   Paso 1 → buscador inline
    #   Paso 2 → confirmación (oculta hasta que se seleccione)
    # ══════════════════════════════════════════════════════════════════
    with ui.dialog().props("persistent") as dlg_del:
        with ui.element("div").classes("ng-modal-wrap-sm"):

            with ui.element("div").classes("ng-modal-header"):
                with ui.element("div").style("display:flex;align-items:center;gap:14px;"):
                    ui.html(_icon_del_header())
                    with ui.element("div").style("display:flex;flex-direction:column;gap:3px;"):
                        ui.html('<div style="font-size:15px;font-weight:700;color:#1A2535;">Eliminar registro</div>')
                        ui.html(f'<div style="font-size:12px;color:#8FA0B5;">{nombre_legible}</div>')
                ui.button(icon="close").props("flat round dense").style(
                    "color:#8FA0B5;width:32px;height:32px;"
                ).on_click(dlg_del.close)

            with ui.element("div").classes("ng-modal-body"):

                # ── Paso 1: buscador ──────────────────────────────
                ui.html(_step_pill("Buscar y seleccionar registro"))
                del_sel_info = _build_buscador_inline(_sel_del, lambda id_val, row: _on_sel_del(id_val, row))

                # ── Paso 2: confirmación (oculta al inicio) ───────
                del_confirm_section = ui.element("div").style("display:flex;flex-direction:column;gap:12px;")
                del_confirm_section.set_visibility(False)
                with del_confirm_section:
                    ui.html('<div class="ng-divider"></div>')
                    ui.html(_step_pill("Confirmar eliminación"))
                    del_resumen = ui.html("")
                    ui.html(
                        '<div style="background:#FFF7ED;border:1px solid #FED7AA;'
                        'border-radius:10px;padding:12px 14px;font-size:13px;color:#9A3412;">'
                        '<b>Advertencia:</b> Esta acción es permanente y no se puede deshacer.</div>'
                    )

                del_msg = ui.html("")

            with ui.element("div").classes("ng-modal-footer"):
                ui.button("Cancelar").props("no-caps flat").style(
                    "color:#1A2535 !important;font-size:13px;border:1px solid #94A3B8;border-radius:9px;padding:7px 18px;"
                ).on_click(dlg_add.close)

                btn_confirmar_del = ui.button("Confirmar eliminación").props("no-caps").style(
                    "background:#7F1D1D;color:#FFFFFF;border:none;border-radius:9px;"
                    "font-size:13px;font-weight:600;padding:8px 22px;"
                )
                btn_confirmar_del.set_visibility(False)

                def hacer_eliminar():
                    id_val = _sel_del["id"]
                    if not id_val:
                        del_msg.set_content(_msg_err("Selecciona un registro primero."))
                        return
                    try:
                        if tabla == "fact_reviews":
                            crud.eliminar_review(id_val)
                        else:
                            id_col = crud.DIMENSIONES[tabla][0]
                            crud.eliminar_dimension_row(tabla, id_col, id_val)
                        _sel_del["id"]  = None
                        _sel_del["row"] = None
                        _actualizar()
                        dlg_del.close()
                        ui.notify(f"Registro #{id_val} eliminado correctamente.", type="positive")
                    except Exception as ex:
                        del_msg.set_content(_msg_err(str(ex)))

                btn_confirmar_del.on_click(hacer_eliminar)

    def _on_sel_del(id_val, row):
        _sel_del["id"]  = id_val
        _sel_del["row"] = row
        del_msg.set_content("")

        async def _mostrar_detalle():
            # Recargar fila completa desde BD
            row_completo = row
            if tabla == "fact_reviews":
                filas_bd = crud._query(
                    """SELECT fr.id_review, dv.title as vino, dp.country as pais,
                            dprov.province as provincia, dr.region_1 as region,
                            dc.taster_name as catador, db.winery as bodega,
                            dvar.variety as variedad, dd.designation as designacion,
                            fr.points, fr.price, fr.description
                    FROM fact_reviews fr
                    LEFT JOIN dim_vino dv ON fr.id_vino = dv.id_vino
                    LEFT JOIN dim_pais dp ON fr.id_pais = dp.id_pais
                    LEFT JOIN dim_provincia dprov ON fr.id_provincia = dprov.id_provincia
                    LEFT JOIN dim_region dr ON fr.id_region = dr.id_region
                    LEFT JOIN dim_catador dc ON fr.id_catador = dc.id_catador
                    LEFT JOIN dim_bodega db ON fr.id_bodega = db.id_bodega
                    LEFT JOIN dim_variedad dvar ON fr.id_variedad = dvar.id_variedad
                    LEFT JOIN dim_designation dd ON fr.id_designation = dd.id_designation
                    WHERE fr.id_review=%s""",
                    [id_val]
                )
                if filas_bd:
                    row_completo = filas_bd[0]

            # Construir tabla HTML con los campos
            campos_mostrar = {
                "id_review":   "ID Reseña",
                "vino":        "Vino",
                "pais":        "País",
                "provincia":   "Provincia",
                "region":      "Región",
                "catador":     "Catador",
                "bodega":      "Bodega",
                "variedad":    "Variedad",
                "designacion": "Designación",
                "points":      "Puntos",
                "price":       "Precio (USD)",
                "description": "Descripción",
            } if tabla == "fact_reviews" else {
                k: _col_label(k) for k in row_completo.keys()
            }

            filas_html = ""
            for key, label in campos_mostrar.items():
                val = row_completo.get(key, "—") or "—"
                # Truncar descripción larga
                if key == "description" and len(str(val)) > 120:
                    val = str(val)[:120] + "…"
                filas_html += (
                    f'<tr>'
                    f'<td style="padding:5px 10px;font-size:12px;color:#8FA0B5;'
                    f'font-weight:600;white-space:nowrap;vertical-align:top;">{label}</td>'
                    f'<td style="padding:5px 10px;font-size:13px;color:#1A2535;">{val}</td>'
                    f'</tr>'
                )

            del_resumen.set_content(
                f'<div style="background:#FEF2F2;border:1px solid #FECACA;border-radius:10px;'
                f'padding:12px 14px;color:#7F1D1D;">'
                f'<div style="font-size:12px;font-weight:700;margin-bottom:8px;">'
                f'Registro a eliminar — '
                f'<span style="background:#FFFFFF;padding:2px 8px;border-radius:20px;'
                f'font-size:11px;">ID {id_val}</span></div>'
                f'<table style="width:100%;border-collapse:collapse;">{filas_html}</table>'
                f'</div>'
            )
            del_confirm_section.set_visibility(True)
            btn_confirmar_del.set_visibility(True)

        ui.timer(0, _mostrar_detalle, once=True)


    # ── Abrir dialogs ─────────────────────────────────────────────
    def abrir_dlg_add():
        add_msg.set_content("")
        dlg_add.open()

    def abrir_dlg_edit():
        _sel_edit["id"]  = None
        _sel_edit["row"] = None
        edit_msg.set_content("")
        edit_section.set_visibility(False)
        btn_guardar.set_visibility(False)
        edit_sel_info.set_content("")
        # Limpiar campos de edición
        for v in edit_inputs.values():
            inp = v[0] if isinstance(v, tuple) else v
            try:
                inp.set_value(None)
            except Exception:
                pass
        dlg_edit.open()

    def abrir_dlg_del():
        _sel_del["id"]  = None
        _sel_del["row"] = None
        del_msg.set_content("")
        del_resumen.set_content("")
        del_confirm_section.set_visibility(False)
        btn_confirmar_del.set_visibility(False)
        del_sel_info.set_content("")
        dlg_del.open()

    btn_add.on_click(abrir_dlg_add)
    btn_edit.on_click(abrir_dlg_edit)
    btn_del.on_click(abrir_dlg_del)