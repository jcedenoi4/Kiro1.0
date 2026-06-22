"""
frontend/exportaciones_page.py
--------------------------------
UC-06 — Gestionar Exportaciones
Página /exportaciones — exportar a CSV/Excel con filtros y historial.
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

TABLAS_EXPORT = {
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


def _generar_csv(filas: list) -> str:
    """Genera contenido CSV como string."""
    if not filas:
        return ""
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=list(filas[0].keys()))
    writer.writeheader()
    writer.writerows(filas)
    return output.getvalue()


def exportaciones_page():
    if not auth.esta_autenticado():
        ui.navigate.to("/")
        return
    if not auth.es_analista():
        ui.navigate.to("/dashboard")
        ui.notify("Acceso restringido. Se requiere rol Analista o Admin.", type="negative")
        return

    # Asegurar tabla de exportaciones
    crud.crear_tabla_exportaciones()

    with build_layout("/exportaciones"):

        ui.html("""
        <div style="margin-bottom:24px;">
            <h1 style="font-size:22px;font-weight:700;color:#1A2535;margin:0 0 4px;">
                Exportaciones
            </h1>
            <p style="font-size:13px;color:#8FA0B5;margin:0;">
                Exporta datos a CSV o Excel con filtros personalizados
            </p>
        </div>
        """)

        with ui.element("div").style("display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-bottom:20px;"):

            # ── Panel de exportación ──────────────────────────────────
            with ui.element("div").style(CARD):
                ui.html('<div style="font-size:15px;font-weight:600;color:#1A2535;margin-bottom:20px;">Configurar exportación</div>')

                def _lbl(t):
                    return ui.html(f'<span style="font-size:11px;font-weight:600;color:#8FA0B5;display:block;margin-bottom:4px;">{t}</span>')

                with ui.element("div").style("display:flex;flex-direction:column;gap:14px;"):
                    with ui.element("div"):
                        _lbl("Tabla / Dataset")
                        sel_tabla = ui.select(
                            options={k: v for k, v in TABLAS_EXPORT.items()},
                            value="fact_reviews"
                        ).props("outlined dense").style("width:100%;font-size:13px;")

                    with ui.element("div"):
                        _lbl("Formato")
                        sel_formato = ui.select(
                            options={"csv": "CSV (.csv)", "excel": "Excel (.xlsx)"},
                            value="csv"
                        ).props("outlined dense").style("width:100%;font-size:13px;")

                    with ui.element("div"):
                        _lbl("Límite de registros")
                        inp_limite = ui.number(value=10000, min=1, max=200000).props("outlined dense").style("width:100%;font-size:13px;")

                    with ui.element("div"):
                        _lbl("Filtro de búsqueda (opcional)")
                        inp_filtro = ui.input(placeholder="Ej: France, Pinot Noir…").props("outlined dense").style("width:100%;font-size:13px;")

                    with ui.element("div"):
                        _lbl("Nombre del archivo")
                        inp_nombre = ui.input(value="exportacion_vinotech").props("outlined dense").style("width:100%;font-size:13px;")

                    export_msg = ui.html("")

                    def hacer_exportar():
                        tabla = sel_tabla.value or "fact_reviews"
                        formato = sel_formato.value or "csv"
                        limite = int(inp_limite.value or 10000)
                        filtro = (inp_filtro.value or "").strip()
                        nombre = (inp_nombre.value or "exportacion_vinotech").strip()
                        usuario = auth.usuario_actual()

                        export_msg.set_content(
                            '<div style="color:#1E3A5F;font-size:13px;">Generando exportación...</div>'
                        )

                        try:
                            # Obtener datos
                            if tabla == "fact_reviews":
                                filas = crud.buscar_reviews(filtro, limite, 0) if filtro else crud.get_reviews(limite, 0)
                            else:
                                filas = crud.buscar_dimension(tabla, filtro, limite, 0) if filtro else crud.get_dimension(tabla, limite, 0)

                            if not filas:
                                export_msg.set_content(
                                    '<div style="color:#8B6914;font-size:13px;">Sin datos para exportar con los filtros aplicados.</div>'
                                )
                                return

                            nombre_archivo = f"{nombre}.{formato if formato == 'csv' else 'xlsx'}"
                            filtros_desc = f"tabla={tabla}, filtro={filtro or 'ninguno'}, limite={limite}"

                            if formato == "csv":
                                contenido = _generar_csv(filas)
                                # Registrar en historial
                                crud.registrar_exportacion(nombre_archivo, "CSV", tabla, filtros_desc, len(filas), usuario)
                                # Descargar via JS
                                contenido_escaped = contenido.replace("\\", "\\\\").replace("`", "\\`").replace("$", "\\$")
                                ui.run_javascript(f"""
                                    var blob = new Blob([`{contenido_escaped}`], {{type: 'text/csv;charset=utf-8;'}});
                                    var url = URL.createObjectURL(blob);
                                    var a = document.createElement('a');
                                    a.href = url;
                                    a.download = '{nombre_archivo}';
                                    document.body.appendChild(a);
                                    a.click();
                                    document.body.removeChild(a);
                                    URL.revokeObjectURL(url);
                                """)
                                export_msg.set_content(
                                    f'<div style="background:#E8F5EF;color:#1A6B3A;border:1px solid #B8DEC9;'
                                    f'border-radius:8px;padding:10px 14px;font-size:13px;font-weight:500;">'
                                    f'CSV generado: {len(filas):,} registros — {nombre_archivo}</div>'
                                )

                            elif formato == "excel":
                                try:
                                    import openpyxl
                                    wb = openpyxl.Workbook()
                                    ws = wb.active
                                    ws.title = tabla[:31]
                                    if filas:
                                        ws.append(list(filas[0].keys()))
                                        for fila in filas:
                                            ws.append([str(v) if v is not None else "" for v in fila.values()])
                                    buf = io.BytesIO()
                                    wb.save(buf)
                                    buf.seek(0)
                                    import base64
                                    b64 = base64.b64encode(buf.read()).decode()
                                    crud.registrar_exportacion(nombre_archivo, "Excel", tabla, filtros_desc, len(filas), usuario)
                                    ui.run_javascript(f"""
                                        var byteChars = atob('{b64}');
                                        var byteNums = new Array(byteChars.length);
                                        for (var i = 0; i < byteChars.length; i++) {{
                                            byteNums[i] = byteChars.charCodeAt(i);
                                        }}
                                        var byteArray = new Uint8Array(byteNums);
                                        var blob = new Blob([byteArray], {{type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'}});
                                        var url = URL.createObjectURL(blob);
                                        var a = document.createElement('a');
                                        a.href = url;
                                        a.download = '{nombre_archivo}';
                                        document.body.appendChild(a);
                                        a.click();
                                        document.body.removeChild(a);
                                        URL.revokeObjectURL(url);
                                    """)
                                    export_msg.set_content(
                                        f'<div style="background:#E8F5EF;color:#1A6B3A;border:1px solid #B8DEC9;'
                                        f'border-radius:8px;padding:10px 14px;font-size:13px;font-weight:500;">'
                                        f'Excel generado: {len(filas):,} registros — {nombre_archivo}</div>'
                                    )
                                except ImportError:
                                    export_msg.set_content(
                                        '<div style="background:#FFF0D6;color:#8B6914;border:1px solid #FED7AA;'
                                        'border-radius:8px;padding:10px 14px;font-size:13px;">'
                                        'openpyxl no instalado. Instala con: pip install openpyxl</div>'
                                    )

                            _cargar_historial()

                        except Exception as ex:
                            export_msg.set_content(
                                f'<div style="background:#FDEEEE;color:#A93030;border:1px solid #F0BBBB;'
                                f'border-radius:8px;padding:10px 14px;font-size:13px;">Error: {ex}</div>'
                            )

                    ui.button("Exportar datos").props("no-caps").style(
                        "background:#1E3A5F;color:white;border-radius:8px;"
                        "font-size:13px;font-weight:600;padding:10px 20px;width:100%;margin-top:4px;"
                    ).on_click(hacer_exportar)

            # ── Vista previa ──────────────────────────────────────────
            with ui.element("div").style(CARD):
                ui.html('<div style="font-size:15px;font-weight:600;color:#1A2535;margin-bottom:16px;">Vista previa (primeros 10 registros)</div>')
                preview_container = ui.element("div")

                def _actualizar_preview():
                    preview_container.clear()
                    tabla = sel_tabla.value or "fact_reviews"
                    filtro = (inp_filtro.value or "").strip()
                    try:
                        if tabla == "fact_reviews":
                            filas = crud.buscar_reviews(filtro, 10, 0) if filtro else crud.get_reviews(10, 0)
                        else:
                            filas = crud.buscar_dimension(tabla, filtro, 10, 0) if filtro else crud.get_dimension(tabla, 10, 0)
                    except Exception:
                        filas = []

                    with preview_container:
                        if not filas:
                            ui.html('<div style="color:#8FA0B5;font-size:13px;padding:20px 0;">Sin datos.</div>')
                            return
                        cols = [{"name": k, "label": k.replace("_", " ").title(), "field": k, "align": "left"}
                                for k in filas[0].keys()]
                        ui.table(columns=cols, rows=filas[:10], row_key=list(filas[0].keys())[0]).classes("w-full").props("flat dense")

                sel_tabla.on_value_change(lambda e: _actualizar_preview())
                inp_filtro.on_value_change(lambda e: _actualizar_preview())
                _actualizar_preview()

        # ── Historial de exportaciones ────────────────────────────────
        with ui.element("div").style(CARD):
            ui.html('<div style="font-size:15px;font-weight:600;color:#1A2535;margin-bottom:16px;">Historial de exportaciones</div>')
            historial_container = ui.element("div")

            def _cargar_historial():
                historial_container.clear()
                try:
                    historial = crud.get_historial_exportaciones(50)
                except Exception:
                    historial = []

                with historial_container:
                    if not historial:
                        ui.html('<div style="color:#8FA0B5;font-size:13px;padding:16px 0;">Sin exportaciones registradas.</div>')
                        return
                    cols = [
                        {"name": "id_exportacion", "label": "ID",       "field": "id_exportacion", "align": "center"},
                        {"name": "nombre_archivo",  "label": "Archivo",  "field": "nombre_archivo",  "align": "left"},
                        {"name": "formato",         "label": "Formato",  "field": "formato",         "align": "center"},
                        {"name": "tabla_origen",    "label": "Tabla",    "field": "tabla_origen",    "align": "left"},
                        {"name": "registros",       "label": "Registros","field": "registros",       "align": "center"},
                        {"name": "usuario",         "label": "Usuario",  "field": "usuario",         "align": "left"},
                        {"name": "exportado_en",    "label": "Fecha",    "field": "exportado_en",    "align": "center"},
                    ]
                    ui.table(columns=cols, rows=historial, row_key="id_exportacion").classes("w-full").props("flat dense")

            _cargar_historial()
