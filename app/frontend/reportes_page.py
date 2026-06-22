"""
frontend/reportes_page.py
--------------------------
UC-11 — Generar y Exportar Reportes
/reportes — Generación de reportes PDF y CSV con branding VinoTech.
"""

import base64
import json
from datetime import datetime
from nicegui import ui
from app.backend import auth
from app.backend import reportes as rpt
from app.frontend.layout import build_layout

CARD = (
    "background:white;border:1px solid #DDE3EC;"
    "padding:20px 24px;box-shadow:0 1px 3px rgba(0,0,0,0.04);"
)


def _lbl(texto: str):
    return ui.html(
        f'<span style="font-size:11px;font-weight:600;color:#8FA0B5;'
        f'text-transform:uppercase;letter-spacing:0.7px;display:block;margin-bottom:4px;">'
        f'{texto}</span>'
    )


def reportes_page():
    if not auth.esta_autenticado():
        ui.navigate.to("/")
        return
    if not auth.es_analista():
        ui.navigate.to("/dashboard")
        ui.notify("Acceso restringido. Se requiere rol Analista o Admin.", type="negative")
        return

    rpt.crear_tabla_reportes()

    with build_layout("/reportes"):

        ui.html("""
        <div style="margin-bottom:24px;">
            <h1 style="font-size:22px;font-weight:700;color:#1A2535;margin:0 0 4px;">
                Reportes
            </h1>
            <p style="font-size:13px;color:#8FA0B5;margin:0;">
                Genera reportes analíticos en PDF o CSV con branding VinoTech
            </p>
        </div>
        """)

        with ui.element("div").style(
            "display:grid;grid-template-columns:380px 1fr;gap:20px;margin-bottom:20px;"
        ):
            # ── Panel de configuración ────────────────────────────
            with ui.element("div").style(CARD):
                ui.html('<div style="font-size:15px;font-weight:600;color:#1A2535;margin-bottom:20px;">Configurar reporte</div>')

                with ui.element("div").style("display:flex;flex-direction:column;gap:14px;"):

                    with ui.element("div"):
                        _lbl("Tipo de reporte")
                        sel_tipo = ui.select(
                            options={k: v for k, v in rpt.TIPOS_REPORTE.items()},
                            value="resumen_ejecutivo"
                        ).props("outlined dense").style("width:100%;font-size:13px;")

                    with ui.element("div"):
                        _lbl("Formato de salida")
                        sel_formato = ui.select(
                            options={"pdf": "PDF con branding VinoTech", "csv": "CSV (.csv)"},
                            value="pdf"
                        ).props("outlined dense").style("width:100%;font-size:13px;")

                    ui.html('<div style="font-size:12px;font-weight:600;color:#5A6A80;margin-top:4px;">Filtros opcionales</div>')

                    with ui.element("div"):
                        _lbl("País")
                        inp_pais = ui.input(placeholder="Ej: France, Italy…").props("outlined dense").style("width:100%;font-size:13px;")

                    with ui.element("div"):
                        _lbl("Puntuación mínima")
                        inp_min_pts = ui.number(value=90, min=80, max=100).props("outlined dense").style("width:100%;font-size:13px;")

                    with ui.element("div"):
                        _lbl("Nombre del archivo")
                        inp_nombre = ui.input(value="reporte_vinotech").props("outlined dense").style("width:100%;font-size:13px;")

                    msg_reporte = ui.html("")

                    def generar():
                        tipo    = sel_tipo.value or "resumen_ejecutivo"
                        formato = sel_formato.value or "pdf"
                        pais    = (inp_pais.value or "").strip()
                        min_pts = int(inp_min_pts.value or 90)
                        nombre  = (inp_nombre.value or "reporte_vinotech").strip()
                        usuario = auth.usuario_actual()

                        filtros = {
                            "pais":        pais,
                            "min_puntos":  min_pts,
                        }

                        msg_reporte.set_content(
                            '<div style="color:#1E3A5F;font-size:13px;padding:8px 0;">Generando reporte...</div>'
                        )

                        try:
                            filas = rpt.obtener_datos_reporte(tipo, filtros)

                            if not filas:
                                msg_reporte.set_content(
                                    '<div style="background:#FFF8E1;color:#8B6914;border:1px solid #FFD54F;'
                                    'border-radius:8px;padding:10px 14px;font-size:13px;">'
                                    'No hay datos para los filtros aplicados.</div>'
                                )
                                return

                            titulo   = rpt.TIPOS_REPORTE.get(tipo, tipo)
                            ts       = datetime.now().strftime("%Y%m%d_%H%M%S")
                            filtros_desc = f"tipo={tipo}, pais={pais or 'todos'}, min_pts={min_pts}"

                            if formato == "csv":
                                contenido = rpt.generar_csv(filas)
                                nombre_archivo = f"{nombre}_{ts}.csv"
                                rpt.registrar_reporte(tipo, titulo, "CSV", filtros_desc,
                                                      len(filas), usuario, nombre_archivo)
                                b64 = base64.b64encode(contenido).decode()
                                ui.run_javascript(f"""
                                    var byteChars = atob('{b64}');
                                    var byteNums = new Array(byteChars.length);
                                    for (var i = 0; i < byteChars.length; i++) {{
                                        byteNums[i] = byteChars.charCodeAt(i);
                                    }}
                                    var byteArray = new Uint8Array(byteNums);
                                    var blob = new Blob([byteArray], {{type:'text/csv;charset=utf-8;'}});
                                    var url = URL.createObjectURL(blob);
                                    var a = document.createElement('a');
                                    a.href = url;
                                    a.download = '{nombre_archivo}';
                                    document.body.appendChild(a);
                                    a.click();
                                    document.body.removeChild(a);
                                    URL.revokeObjectURL(url);
                                """)
                                msg_reporte.set_content(
                                    f'<div style="background:#E8F5EF;color:#1A6B3A;border:1px solid #B8DEC9;'
                                    f'border-radius:8px;padding:10px 14px;font-size:13px;font-weight:500;">'
                                    f'CSV generado: {len(filas):,} registros — {nombre_archivo}</div>'
                                )

                            elif formato == "pdf":
                                pdf_bytes = rpt.generar_pdf(tipo, titulo, filas, filtros)
                                nombre_archivo = f"{nombre}_{ts}.pdf"
                                rpt.registrar_reporte(tipo, titulo, "PDF", filtros_desc,
                                                      len(filas), usuario, nombre_archivo)
                                b64 = base64.b64encode(pdf_bytes).decode()
                                ui.run_javascript(f"""
                                    var byteChars = atob('{b64}');
                                    var byteNums = new Array(byteChars.length);
                                    for (var i = 0; i < byteChars.length; i++) {{
                                        byteNums[i] = byteChars.charCodeAt(i);
                                    }}
                                    var byteArray = new Uint8Array(byteNums);
                                    var blob = new Blob([byteArray], {{type:'application/pdf'}});
                                    var url = URL.createObjectURL(blob);
                                    var a = document.createElement('a');
                                    a.href = url;
                                    a.download = '{nombre_archivo}';
                                    document.body.appendChild(a);
                                    a.click();
                                    document.body.removeChild(a);
                                    URL.revokeObjectURL(url);
                                """)
                                msg_reporte.set_content(
                                    f'<div style="background:#E8F5EF;color:#1A6B3A;border:1px solid #B8DEC9;'
                                    f'border-radius:8px;padding:10px 14px;font-size:13px;font-weight:500;">'
                                    f'PDF generado con branding VinoTech: {len(filas):,} registros — {nombre_archivo}</div>'
                                )

                            _cargar_historial()

                        except Exception as ex:
                            msg_reporte.set_content(
                                f'<div style="background:#FDEEEE;color:#A93030;border:1px solid #F0BBBB;'
                                f'border-radius:8px;padding:10px 14px;font-size:13px;">Error: {ex}</div>'
                            )

                    ui.button("Generar reporte").props("no-caps").style(
                        "background:#1E3A5F;color:white;border-radius:8px;"
                        "font-size:13px;font-weight:600;padding:10px 20px;"
                        "width:100%;margin-top:8px;"
                    ).on_click(generar)

            # ── Descripción de tipos ──────────────────────────────
            with ui.element("div").style(CARD):
                ui.html('<div style="font-size:15px;font-weight:600;color:#1A2535;margin-bottom:16px;">Tipos de reporte disponibles</div>')

                descripciones = [
                    ("resumen_ejecutivo",  "#1E3A5F", "#D6EEF8",
                     "Resumen Ejecutivo",
                     "Vista global por país: total de reseñas, puntuación y precio promedio, vinos y bodegas únicos."),
                    ("analisis_region",    "#2E7D62", "#D4EDDF",
                     "Análisis por Región",
                     "Desglose por región geográfica con métricas de calidad. Filtrable por país."),
                    ("analisis_bodega",    "#8B6914", "#FFF0D6",
                     "Análisis por Bodega",
                     "Ranking de bodegas por puntuación promedio, precio y total de reseñas."),
                    ("price_quality",      "#7B4F9E", "#EDE0F8",
                     "Precio-Calidad",
                     "Top 50 vinos con mejor ratio calidad/precio (puntuación ≥ 90)."),
                    ("top_vinos",          "#C0392B", "#FDEEEE",
                     "Top Vinos",
                     "Ranking de vinos por puntuación. Filtrable por puntuación mínima."),
                    ("variedad",           "#4A9EBF", "#D6EEF8",
                     "Análisis por Variedad",
                     "Comparativa de variedades de uva: reseñas, calidad y cobertura geográfica."),
                ]

                for key, color, bg, titulo_d, desc in descripciones:
                    with ui.element("div").style(
                        f"display:flex;gap:12px;padding:12px;margin-bottom:8px;"
                        f"background:{bg};border-radius:8px;cursor:pointer;"
                    ).on("click", lambda e, k=key: sel_tipo.set_value(k)):
                        ui.html(
                            f'<div style="width:36px;height:36px;border-radius:8px;'
                            f'background:{color};display:flex;align-items:center;'
                            f'justify-content:center;flex-shrink:0;">'
                            f'<svg viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="1.8" '
                            f'style="width:18px;height:18px;">'
                            f'<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>'
                            f'<polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/>'
                            f'<line x1="16" y1="17" x2="8" y2="17"/><polyline points="10 9 9 9 8 9"/>'
                            f'</svg></div>'
                        )
                        with ui.element("div"):
                            ui.html(
                                f'<div style="font-size:13px;font-weight:600;color:#1A2535;">{titulo_d}</div>'
                                f'<div style="font-size:12px;color:#5A6A80;margin-top:2px;">{desc}</div>'
                            )

        # ── Historial de reportes ─────────────────────────────────
        with ui.element("div").style(CARD):
            with ui.element("div").style(
                "display:flex;justify-content:space-between;align-items:center;margin-bottom:16px;"
            ):
                ui.html('<div style="font-size:15px;font-weight:600;color:#1A2535;">Historial de reportes</div>')

            historial_cont = ui.element("div")

            def _cargar_historial():
                historial_cont.clear()
                try:
                    historial = rpt.get_historial_reportes(50)
                except Exception:
                    historial = []

                with historial_cont:
                    if not historial:
                        ui.html(
                            '<div style="color:#8FA0B5;font-size:13px;padding:16px 0;">'
                            'No hay reportes generados aún.</div>'
                        )
                        return
                    cols = [
                        {"name": "id_reporte",     "label": "ID",        "field": "id_reporte",     "align": "center"},
                        {"name": "titulo",         "label": "Reporte",   "field": "titulo",         "align": "left"},
                        {"name": "formato",        "label": "Formato",   "field": "formato",        "align": "center"},
                        {"name": "registros",      "label": "Registros", "field": "registros",      "align": "center"},
                        {"name": "usuario",        "label": "Usuario",   "field": "usuario",        "align": "left"},
                        {"name": "nombre_archivo", "label": "Archivo",   "field": "nombre_archivo", "align": "left"},
                        {"name": "generado_en",    "label": "Generado",  "field": "generado_en",    "align": "center"},
                    ]
                    ui.table(
                        columns=cols, rows=historial, row_key="id_reporte"
                    ).classes("w-full").props("flat dense")

            _cargar_historial()
