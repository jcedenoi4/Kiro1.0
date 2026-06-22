"""
frontend/pipeline_page.py
-------------------------
Pipeline ELT — VinoTech.
Incluye tab de Auditoría ETL (UC-05).
"""
import asyncio
from nicegui import ui
from app.backend import auth, pipeline, crud
from app.frontend.layout import build_layout


def pipeline_page():
    if not auth.esta_autenticado():
        ui.navigate.to("/")
        return
    if not auth.es_admin():
        ui.navigate.to("/dashboard")
        ui.notify("Acceso restringido a administradores.", type="negative")
        return

    # Asegurar tabla de auditoría
    crud.crear_tabla_auditoria()

    with build_layout("/pipeline"):

        # ── Header ───────────────────────────────────────────────────
        ui.html("""
        <div style="margin-bottom:32px;">
            <h1 style="font-size:22px;font-weight:700;color:#1A2535;margin:0 0 4px;">
                Pipeline ELT
            </h1>
            <p style="font-size:13px;color:#8FA0B5;margin:0;">
                Extraccion, transformacion y carga de datos de reseñas vinicolas
            </p>
        </div>
        """)

        # ── Estado servicios ─────────────────────────────────────────
        estado_pq  = pipeline.estado_parquet()
        estado_mdb = pipeline.estado_monetdb()

        zonas      = estado_pq.get("zonas", {})
        monetdb_ok = estado_mdb.get("corriendo", False)
        mdb_rows   = estado_mdb.get("registros", 0)

        def _zona_html(etiqueta: str, clave: str, color: str) -> str:
            info = zonas.get(clave, {})
            ok   = info.get("existe", False)
            kb   = info.get("tam_kb", 0)
            rows = info.get("filas", 0)
            dot_color  = "#22C55E" if ok else "#EF4444"
            dot_shadow = "rgba(34,197,94,0.2)" if ok else "rgba(239,68,68,0.2)"
            detalle    = f"{rows:,} filas · {kb:,.1f} KB" if ok else "Pendiente"
            return f"""
            <div style="background:white;border:1px solid #DDE3EC;padding:18px 20px;
                        border-left:4px solid {color};">
                <div style="font-size:10px;font-weight:700;letter-spacing:1.2px;text-transform:uppercase;
                            color:#8FA0B5;margin-bottom:10px;">Zona {etiqueta}</div>
                <div style="display:flex;align-items:center;gap:8px;margin-bottom:6px;">
                    <div style="width:9px;height:9px;border-radius:50%;background:{dot_color};
                                box-shadow:0 0 0 3px {dot_shadow};flex-shrink:0;"></div>
                    <span style="font-size:14px;font-weight:700;color:#1A2535;">
                        {'Lista' if ok else 'No generada'}
                    </span>
                </div>
                <div style="font-size:11.5px;color:#8FA0B5;padding-left:17px;">{detalle}</div>
            </div>
            """

        # Grid: 3 zonas Parquet + 1 MonetDB = 4 columnas
        with ui.element("div").style("display:grid;grid-template-columns:1fr 1fr 1fr 1fr;gap:14px;margin-bottom:32px;"):
            ui.html(_zona_html("Crudo",         "crudo",         "#B45309"))
            ui.html(_zona_html("Procesamiento", "procesamiento", "#4A9EBF"))
            ui.html(_zona_html("Procesado",     "procesado",     "#2E7D62"))
            # Card MonetDB
            ui.html(f"""
            <div style="background:white;border:1px solid #DDE3EC;padding:18px 20px;
                        border-left:4px solid {'#2E7D62' if monetdb_ok else '#C0392B'};">
                <div style="font-size:10px;font-weight:700;letter-spacing:1.2px;text-transform:uppercase;
                            color:#8FA0B5;margin-bottom:10px;">MonetDB</div>
                <div style="display:flex;align-items:center;gap:8px;margin-bottom:6px;">
                    <div style="width:9px;height:9px;border-radius:50%;
                                background:{'#22C55E' if monetdb_ok else '#EF4444'};
                                box-shadow:0 0 0 3px {'rgba(34,197,94,0.2)' if monetdb_ok else 'rgba(239,68,68,0.2)'};
                                flex-shrink:0;"></div>
                    <span style="font-size:14px;font-weight:700;color:#1A2535;">
                        {'Operativo' if monetdb_ok else 'No disponible'}
                    </span>
                </div>
                <div style="font-size:11.5px;color:#8FA0B5;padding-left:17px;">
                    {'fact_reviews: ' + f'{mdb_rows:,}' if monetdb_ok else 'Sin conexion activa'}
                </div>
            </div>
            """)

        # ── Pasos del pipeline ────────────────────────────────────────
        ui.html('<div style="font-size:13px;font-weight:700;letter-spacing:0.8px;text-transform:uppercase;color:#8FA0B5;margin-bottom:16px;">Pasos del Pipeline</div>')

        steps = [
            ("01", "Extraccion",      "PocketBase → Memoria",  "#1E3A5F", "#D6EEF8",
             "Descarga todos los registros de wine reviews desde la API REST de PocketBase y los mantiene en memoria para el siguiente paso.",
             '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/>'),
            ("02", "Transformacion",  "Memoria → Parquet",     "#4A9EBF", "#D6EEF8",
             "Normaliza y convierte los registros al formato columnar Parquet, construyendo el modelo estrella con fact table y 10 dimensiones.",
             '<polyline points="16 3 21 3 21 8"/><line x1="4" y1="20" x2="21" y2="3"/><polyline points="21 16 21 21 16 21"/><line x1="15" y1="15" x2="21" y2="21"/>'),
            ("03", "Carga",           "Parquet → MonetDB",     "#2E7D62", "#D4EDDF",
             "Lee el archivo Parquet y ejecuta la insercion masiva en MonetDB: crea tablas, carga dimensiones y la tabla de hechos fact_reviews.",
             '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/>'),
        ]

        with ui.element("div").style("display:grid;grid-template-columns:1fr 1fr 1fr;gap:16px;margin-bottom:32px;"):
            for num, name, target, c_text, c_bg, desc, icon_path in steps:
                ui.html(f"""
                <div style="background:white;border:1px solid #DDE3EC;padding:24px;position:relative;overflow:hidden;">
                    <div style="position:absolute;top:0;left:0;width:4px;height:100%;background:{c_text};"></div>
                    <div style="padding-left:8px;">
                        <div style="display:flex;align-items:center;gap:12px;margin-bottom:16px;">
                            <div style="width:38px;height:38px;border-radius:50%;background:{c_bg};
                                        display:flex;align-items:center;justify-content:center;flex-shrink:0;">
                                <svg viewBox="0 0 24 24" fill="none" stroke="{c_text}" stroke-width="1.8"
                                     style="width:18px;height:18px;">{icon_path}</svg>
                            </div>
                            <div>
                                <div style="font-size:10px;font-weight:700;letter-spacing:1px;
                                            text-transform:uppercase;color:{c_text};margin-bottom:2px;">Paso {num}</div>
                                <div style="font-size:15px;font-weight:700;color:#1A2535;">{name}</div>
                            </div>
                        </div>
                        <div style="font-size:11px;font-weight:600;color:{c_text};background:{c_bg};
                                    display:inline-block;padding:3px 10px;margin-bottom:12px;letter-spacing:0.5px;">
                            {target}
                        </div>
                        <div style="font-size:12.5px;color:#5A6A80;line-height:1.7;">{desc}</div>
                    </div>
                </div>
                """)

       # ── Botones de acción ─────────────────────────────────────────
        ui.html('<div style="font-size:13px;font-weight:700;letter-spacing:0.8px;text-transform:uppercase;color:#8FA0B5;margin-bottom:16px;">Acciones</div>')

        with ui.element("div").style("display:flex;gap:12px;flex-wrap:wrap;align-items:flex-end;margin-bottom:24px;"):

            btn_parquet = ui.button().props("no-caps").style(
                "background:#4A9EBF;color:white;border-radius:0px;font-size:13px;"
                "font-weight:600;padding:10px 18px;display:flex;align-items:center;gap:8px;"
            )
            with btn_parquet:
                ui.html('<svg viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="1.8" style="width:15px;height:15px;flex-shrink:0;"><ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/></svg>')
                ui.label("Cargar desde Parquet")

            btn_all = ui.button().props("no-caps").style(
                "background:#7B4F9E;color:white;border-radius:0px;font-size:13px;"
                "font-weight:600;padding:10px 18px;display:flex;align-items:center;gap:8px;"
            )
            with btn_all:
                ui.html('<svg viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="1.8" style="width:15px;height:15px;flex-shrink:0;"><polygon points="5 3 19 12 5 21 5 3"/></svg>')
                ui.label("Pipeline Completo")

            btn_reset = ui.button().props("no-caps").style(
                "background:#C0392B;color:white;border-radius:0px;font-size:13px;"
                "font-weight:600;padding:10px 18px;display:flex;align-items:center;gap:8px;"
            )
            with btn_reset:
                ui.html('<svg viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="1.8" style="width:15px;height:15px;flex-shrink:0;"><polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14H6L5 6"/><path d="M10 11v6"/><path d="M14 11v6"/></svg>')
                ui.label("Resetear BD")

            with ui.element("div").style("display:flex;flex-direction:column;gap:4px;"):
                ui.html('<span style="font-size:11px;font-weight:600;color:#8FA0B5;letter-spacing:0.4px;">Registros a generar</span>')
                inp_n = ui.number(value=100000, min=1000, step=10000).props("outlined dense").style(
                    "font-size:13px;width:180px;"
                )

            btn_gen = ui.button().props("no-caps").style(
                "background:#B45309;color:white;border-radius:0px;font-size:13px;"
                "font-weight:600;padding:10px 18px;display:flex;align-items:center;gap:8px;"
            )
            with btn_gen:
                ui.html('<svg viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="1.8" style="width:15px;height:15px;flex-shrink:0;"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>')
                ui.label("Generar Sintéticos")

        # ── Terminal de log ───────────────────────────────────────────
        ui.html('<div style="font-size:13px;font-weight:700;letter-spacing:0.8px;text-transform:uppercase;color:#8FA0B5;margin-bottom:12px;">Log de Ejecucion</div>')

        with ui.element("div").style(
            "background:#0F172A;border:1px solid #1E293B;padding:0;overflow:hidden;"
        ):
            ui.html("""
            <div style="background:#1E293B;padding:10px 16px;display:flex;align-items:center;gap:8px;border-bottom:1px solid #334155;">
                <div style="width:10px;height:10px;border-radius:50%;background:#EF4444;"></div>
                <div style="width:10px;height:10px;border-radius:50%;background:#F59E0B;"></div>
                <div style="width:10px;height:10px;border-radius:50%;background:#22C55E;"></div>
                <span style="margin-left:8px;font-size:11px;color:#64748B;font-family:'DM Mono',monospace;">
                    vinotech — pipeline log
                </span>
            </div>
            """)
            log_area = ui.log(max_lines=60).style(
                "width:100%;height:280px;background:#0F172A;"
                "padding:16px 20px;font-family:'DM Mono',monospace;font-size:12.5px;"
                "color:#94A3B8;line-height:1.7;overflow-y:auto;border:none;"
            )

        def log(msg: str):
            log_area.push(msg)

        # ── Handlers ─────────────────────────────────────────────────

        async def cargar_desde_parquet():
            btn_parquet.disable()
            log("═════ CARGANDO DESDE PARQUET ═════")
            try:
                loop = asyncio.get_event_loop()
                await loop.run_in_executor(None, lambda: pipeline.cargar_monetdb(log))
                log("═════ CARGA COMPLETADA ═════")
            except Exception as e:
                log(f"ERROR: {e}")
            finally:
                btn_parquet.enable()

        async def pipeline_completo():
            btn_all.disable()
            log("═════ INICIANDO PIPELINE COMPLETO ═════")
            try:
                loop = asyncio.get_event_loop()
                await loop.run_in_executor(None, lambda: pipeline.ejecutar_pipeline_completo(log))
                log("═════ PIPELINE FINALIZADO CORRECTAMENTE ═════")
            except Exception as e:
                log(f"ERROR: {e}")
            finally:
                btn_all.enable()

        async def resetear():
            btn_reset.disable()
            log("═════ RESETEANDO BASE DE DATOS ═════")
            try:
                loop = asyncio.get_event_loop()
                await loop.run_in_executor(None, lambda: pipeline.resetear_monetdb(log))
                log("═════ RESET COMPLETADO ═════")
            except Exception as e:
                log(f"ERROR: {e}")
            finally:
                btn_reset.enable()

        async def generar_sinteticos():
            btn_gen.disable()
            n = int(inp_n.value or 100000)
            log(f"═════ GENERANDO {n:,} REGISTROS SINTÉTICOS ═════")
            try:
                loop = asyncio.get_event_loop()
                await loop.run_in_executor(None, lambda: pipeline.generar_registros_sinteticos(n, log))
                log("═════ GENERACIÓN COMPLETADA ═════")
            except Exception as e:
                log(f"ERROR: {e}")
            finally:
                btn_gen.enable()


        btn_parquet.on_click(cargar_desde_parquet)
        btn_all.on_click(pipeline_completo)
        btn_reset.on_click(resetear)
        btn_gen.on_click(generar_sinteticos)

        # ── Tab Auditoría ETL ─────────────────────────────────────────
        ui.html('<div style="font-size:13px;font-weight:700;letter-spacing:0.8px;text-transform:uppercase;color:#8FA0B5;margin-top:32px;margin-bottom:12px;">Auditoría ETL</div>')

        auditoria_container = ui.element("div").style("width:100%;")

        def _cargar_auditoria():
            auditoria_container.clear()
            try:
                registros = crud.get_auditoria(100)
            except Exception:
                registros = []

            with auditoria_container:
                with ui.element("div").style(
                    "background:white;border:1px solid #DDE3EC;padding:20px 24px;"
                    "box-shadow:0 1px 3px rgba(0,0,0,0.04);"
                ):
                    with ui.element("div").style(
                        "display:flex;align-items:center;justify-content:space-between;margin-bottom:16px;"
                    ):
                        ui.html(f'<span style="font-size:14px;font-weight:600;color:#1A2535;">'
                                f'{len(registros)} registro(s) de auditoría</span>')

                        with ui.element("div").style("display:flex;gap:8px;"):
                            ui.button("Actualizar").props("no-caps flat").style(
                                "color:#1E3A5F;border:1px solid #DDE3EC;border-radius:6px;"
                                "font-size:12px;padding:5px 12px;"
                            ).on_click(_cargar_auditoria)

                            def exportar_auditoria():
                                import io, csv
                                if not registros:
                                    ui.notify("Sin datos para exportar.", type="warning")
                                    return
                                output = io.StringIO()
                                writer = csv.DictWriter(output, fieldnames=list(registros[0].keys()))
                                writer.writeheader()
                                writer.writerows(registros)
                                contenido = output.getvalue()
                                contenido_escaped = contenido.replace("\\", "\\\\").replace("`", "\\`").replace("$", "\\$")
                                ui.run_javascript(f"""
                                    var blob = new Blob([`{contenido_escaped}`], {{type: 'text/csv;charset=utf-8;'}});
                                    var url = URL.createObjectURL(blob);
                                    var a = document.createElement('a');
                                    a.href = url;
                                    a.download = 'auditoria_etl.csv';
                                    document.body.appendChild(a);
                                    a.click();
                                    document.body.removeChild(a);
                                    URL.revokeObjectURL(url);
                                """)
                                ui.notify("CSV de auditoría exportado.", type="positive")

                            ui.button("Exportar CSV").props("no-caps flat").style(
                                "color:#2E7D62;border:1px solid #2E7D62;border-radius:6px;"
                                "font-size:12px;padding:5px 12px;"
                            ).on_click(exportar_auditoria)

                    if not registros:
                        ui.html('<div style="padding:24px;text-align:center;color:#8FA0B5;font-size:13px;">Sin registros de auditoría. Ejecuta el pipeline para generar entradas.</div>')
                        return

                    cols = [
                        {"name": "id_auditoria",         "label": "ID",          "field": "id_auditoria",         "align": "center"},
                        {"name": "tipo_operacion",        "label": "Operación",   "field": "tipo_operacion",        "align": "left"},
                        {"name": "estado",                "label": "Estado",      "field": "estado",                "align": "center"},
                        {"name": "registros_procesados",  "label": "Registros",   "field": "registros_procesados",  "align": "center"},
                        {"name": "duracion_seg",          "label": "Duración (s)","field": "duracion_seg",          "align": "center"},
                        {"name": "usuario",               "label": "Usuario",     "field": "usuario",               "align": "left"},
                        {"name": "ejecutado_en",          "label": "Fecha",       "field": "ejecutado_en",          "align": "center"},
                        {"name": "mensaje",               "label": "Mensaje",     "field": "mensaje",               "align": "left"},
                    ]
                    t = ui.table(columns=cols, rows=registros, row_key="id_auditoria").classes("w-full").props("flat dense")
                    t.add_slot("body-cell-estado", """
                        <q-td :props="props">
                            <span :style="'display:inline-flex;align-items:center;padding:3px 10px;border-radius:100px;font-size:11.5px;font-weight:500;' + (props.value === 'OK' ? 'background:#D4EDDF;color:#2E7D62;' : 'background:#FDEEEE;color:#C0392B;')">
                                {{ props.value }}
                            </span>
                        </q-td>
                    """)

        _cargar_auditoria()