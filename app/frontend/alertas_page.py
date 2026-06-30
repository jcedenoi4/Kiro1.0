"""
frontend/alertas_page.py
--------------------------
UC-12 — Configurar Alertas Personalizadas
/alertas — CRUD de alertas, estado en vivo e historial de disparos.
"""

from nicegui import ui
from app.backend import auth
from app.backend import alertas as alrt
from app.frontend.layout import build_layout

CARD = (
    "background:white;border:1px solid #DDE3EC;"
    "padding:20px 24px;box-shadow:0 1px 3px rgba(0,0,0,0.04);"
)

_COLORES_TIPO = {
    "precio_menor":     ("#8B6914", "#FFF0D6"),
    "puntuacion_mayor": ("#2E7D62", "#D4EDDF"),
}

_ETIQUETAS_TIPO = {
    "precio_menor":     "Precio < umbral",
    "puntuacion_mayor": "Puntuación > umbral",
}


def _lbl(texto: str):
    return ui.html(
        f'<span style="font-size:11px;font-weight:600;color:#8FA0B5;'
        f'text-transform:uppercase;letter-spacing:0.7px;display:block;margin-bottom:4px;">'
        f'{texto}</span>'
    )


def alertas_page():
    if not auth.esta_autenticado():
        ui.navigate.to("/")
        return

    alrt.crear_tablas_alertas()
    usuario = auth.usuario_actual()
    es_admin = auth.es_admin()

    with build_layout("/alertas"):

        ui.html("""
        <div style="margin-bottom:24px;">
            <h1 style="font-size:22px;font-weight:700;color:#1A2535;margin:0 0 4px;">
                Alertas Personalizadas
            </h1>
            <p style="font-size:13px;color:#8FA0B5;margin:0;">
                Configura condiciones automáticas sobre el dataset vitivinícola
            </p>
        </div>
        """)

        # ── Tarjetas de resumen ───────────────────────────────────
        resumen_cont = ui.element("div").style(
            "display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-bottom:20px;"
        )

        def _render_resumen():
            resumen_cont.clear()
            res = alrt.get_resumen_alertas(usuario if not es_admin else "")
            datos = [
                ("Total alertas",      res["total"],          "#1E3A5F", "#D6EEF8"),
                ("Activas",            res["activas"],         "#2E7D62", "#D4EDDF"),
                ("En vivo ahora",      res.get("en_vivo", 0), "#C0392B", "#FDEEEE"),
            ]
            with resumen_cont:
                for etq, val, color, bg in datos:
                    with ui.element("div").style(CARD):
                        ui.html(
                            f'<div style="font-size:11px;font-weight:600;color:#8FA0B5;'
                            f'text-transform:uppercase;letter-spacing:0.7px;margin-bottom:6px;">{etq}</div>'
                            f'<div style="font-size:28px;font-weight:700;color:{color};">{val}</div>'
                        )

        _render_resumen()

        with ui.element("div").style(
            "display:grid;grid-template-columns:360px 1fr;gap:20px;margin-bottom:20px;"
        ):
            # ── Formulario para crear alerta ──────────────────────
            with ui.element("div").style(CARD):
                ui.html(
                    '<div style="font-size:15px;font-weight:600;color:#1A2535;margin-bottom:20px;">'
                    'Nueva alerta</div>'
                )

                with ui.element("div").style("display:flex;flex-direction:column;gap:14px;"):

                    with ui.element("div"):
                        _lbl("Nombre descriptivo")
                        inp_nombre = ui.input(
                            placeholder="Ej: Vinos premium baratos"
                        ).props("outlined dense").style("width:100%;font-size:13px;")

                    with ui.element("div"):
                        _lbl("Tipo de condición")
                        sel_tipo = ui.select(
                            options={k: v for k, v in alrt.TIPOS_ALERTA.items()},
                            value="precio_menor"
                        ).props("outlined dense").style("width:100%;font-size:13px;")

                    with ui.element("div"):
                        _lbl("Valor umbral")
                        inp_umbral = ui.number(
                            value=30, min=0, max=10000,
                        ).props("outlined dense").style("width:100%;font-size:13px;")

                    # Ayuda contextual
                    ayuda_cont = ui.element("div")

                    def _actualizar_ayuda(_=None):
                        ayuda_cont.clear()
                        tipo = sel_tipo.value or "precio_menor"
                        umbral = inp_umbral.value or 0
                        with ayuda_cont:
                            if tipo == "precio_menor":
                                ui.html(
                                    f'<div style="background:#FFF8E1;border:1px solid #FFD54F;'
                                    f'border-radius:6px;padding:8px 12px;font-size:12px;color:#8B6914;">'
                                    f'Se disparará cuando existan vinos con precio &lt; ${umbral:.0f} '
                                    f'y puntuación ≥ 90.</div>'
                                )
                            elif tipo == "puntuacion_mayor":
                                ui.html(
                                    f'<div style="background:#E8F5EF;border:1px solid #B8DEC9;'
                                    f'border-radius:6px;padding:8px 12px;font-size:12px;color:#1A6B3A;">'
                                    f'Se disparará cuando existan vinos con puntuación &gt; {umbral:.0f}.</div>'
                                )

                    sel_tipo.on_value_change(_actualizar_ayuda)
                    inp_umbral.on_value_change(_actualizar_ayuda)
                    _actualizar_ayuda()

                    msg_form = ui.html("")

                    def crear_alerta():
                        nombre  = (inp_nombre.value or "").strip()
                        tipo    = sel_tipo.value or "precio_menor"
                        umbral  = float(inp_umbral.value or 0)

                        if not nombre:
                            msg_form.set_content(
                                '<div style="color:#C0392B;font-size:13px;">El nombre es obligatorio.</div>'
                            )
                            return

                        ok, msj = alrt.crear_alerta(nombre, tipo, umbral, usuario)
                        if ok:
                            msg_form.set_content(
                                f'<div style="background:#E8F5EF;color:#1A6B3A;border:1px solid #B8DEC9;'
                                f'border-radius:8px;padding:8px 12px;font-size:13px;">{msj}</div>'
                            )
                            inp_nombre.set_value("")
                            _render_resumen()
                            _cargar_alertas()
                            _cargar_alertas_en_vivo()
                        else:
                            msg_form.set_content(
                                f'<div style="background:#FDEEEE;color:#A93030;border:1px solid #F0BBBB;'
                                f'border-radius:8px;padding:8px 12px;font-size:13px;">{msj}</div>'
                            )

                    ui.button("Crear alerta").props("no-caps").style(
                        "background:#1E3A5F;color:white;border-radius:8px;"
                        "font-size:13px;font-weight:600;padding:10px 20px;"
                        "width:100%;margin-top:4px;"
                    ).on_click(crear_alerta)

                # ── Estado automático ─────────────────────────────
                ui.html('<hr style="border:none;border-top:1px solid #DDE3EC;margin:16px 0;">')
                ui.html(
                    '<div style="font-size:13px;font-weight:600;color:#1A2535;margin-bottom:8px;">'
                    'Evaluación automática</div>'
                    '<div style="font-size:12px;color:#8FA0B5;margin-bottom:12px;">'
                    'Las condiciones se revisan al abrir esta página y se refrescan solas.</div>'
                )
                ui.html(
                    '<div style="background:#F7F9FC;color:#5A6A80;border:1px solid #DDE3EC;'
                    'border-radius:8px;padding:8px 12px;font-size:13px;">'
                    'Modo automático activo. No necesitas presionar evaluar.</div>'
                )

            # ── Lista de alertas configuradas ─────────────────────
            with ui.element("div").style(CARD):
                ui.html(
                    '<div style="font-size:15px;font-weight:600;color:#1A2535;margin-bottom:16px;">'
                    'Alertas configuradas</div>'
                )
                alertas_cont = ui.element("div")

                def _cargar_alertas():
                    alertas_cont.clear()
                    lista = alrt.get_alertas(
                        usuario=usuario if not es_admin else ""
                    )

                    with alertas_cont:
                        if not lista:
                            ui.html(
                                '<div style="color:#8FA0B5;font-size:13px;padding:16px 0;">'
                                'No hay alertas configuradas.</div>'
                            )
                            return

                        for alerta in lista:
                            id_a   = alerta["id_alerta"]
                            tipo   = alerta.get("tipo", "precio_menor")
                            activa = bool(alerta.get("activa", False))
                            color, bg = _COLORES_TIPO.get(tipo, ("#1E3A5F", "#D6EEF8"))
                            tipo_etq = _ETIQUETAS_TIPO.get(tipo, tipo)
                            umbral   = alerta.get("umbral", 0)

                            with ui.element("div").style(
                                "display:flex;align-items:center;justify-content:space-between;"
                                "padding:12px 14px;margin-bottom:8px;"
                                f"background:{'white' if activa else '#F7F9FC'};"
                                "border:1px solid #DDE3EC;border-radius:8px;"
                            ):
                                with ui.element("div").style("display:flex;align-items:center;gap:12px;"):
                                    # Badge tipo
                                    ui.html(
                                        f'<span style="background:{bg};color:{color};'
                                        f'border-radius:100px;padding:3px 10px;'
                                        f'font-size:11px;font-weight:600;">{tipo_etq}</span>'
                                    )
                                    with ui.element("div"):
                                        ui.html(
                                            f'<div style="font-size:13px;font-weight:600;color:#1A2535;">'
                                            f'{alerta["nombre"]}</div>'
                                            f'<div style="font-size:12px;color:#8FA0B5;">Umbral: {umbral}</div>'
                                        )

                                with ui.element("div").style("display:flex;gap:8px;align-items:center;"):
                                    # Toggle activa/inactiva
                                    estado_color = "#2E7D62" if activa else "#8FA0B5"
                                    estado_txt   = "Activa" if activa else "Inactiva"
                                    ui.html(
                                        f'<span style="font-size:11px;color:{estado_color};'
                                        f'font-weight:600;">{estado_txt}</span>'
                                    )

                                    def _toggle(id_=id_a, act=activa):
                                        alrt.toggle_alerta(id_, not act)
                                        _cargar_alertas()
                                        _render_resumen()
                                        _cargar_alertas_en_vivo()

                                    ui.button(
                                        "Desactivar" if activa else "Activar"
                                    ).props("no-caps flat dense").style(
                                        f"color:{'#8FA0B5' if activa else '#2E7D62'};"
                                        "font-size:12px;padding:4px 10px;"
                                    ).on_click(_toggle)

                                    def _eliminar(id_=id_a):
                                        alrt.eliminar_alerta(id_)
                                        _cargar_alertas()
                                        _render_resumen()
                                        _cargar_alertas_en_vivo()

                                    ui.button("Eliminar").props("no-caps flat dense").style(
                                        "color:#C0392B;font-size:12px;padding:4px 10px;"
                                    ).on_click(_eliminar)

                _cargar_alertas()

        # ── Alertas activas en vivo ───────────────────────────────
        with ui.element("div").style(CARD + "margin-bottom:20px;"):
            ui.html(
                '<div style="font-size:15px;font-weight:600;color:#1A2535;margin-bottom:6px;">'
                'Alertas activas ahora</div>'
                '<div style="font-size:12px;color:#8FA0B5;margin-bottom:16px;">'
                'Condiciones que se cumplen con los datos actuales. Se actualiza automáticamente.</div>'
            )
            vivo_cont = ui.element("div")

            def _cargar_alertas_en_vivo():
                vivo_cont.clear()
                actuales = alrt.get_alertas_en_vivo(usuario if not es_admin else "")
                with vivo_cont:
                    if not actuales:
                        ui.html(
                            '<div style="color:#8FA0B5;font-size:13px;padding:16px 0;">'
                            'No hay alertas activas en este momento.</div>'
                        )
                        _render_resumen()
                        return

                    for a in actuales:
                        tipo = a.get("tipo", "precio_menor")
                        color, bg = _COLORES_TIPO.get(tipo, ("#1E3A5F", "#D6EEF8"))
                        tipo_etq = _ETIQUETAS_TIPO.get(tipo, tipo)
                        ui.html(
                            f'<div style="display:flex;justify-content:space-between;align-items:center;'
                            f'background:{bg};border:1px solid #DDE3EC;border-radius:8px;'
                            f'padding:12px 14px;margin-bottom:8px;">'
                            f'<div>'
                            f'<div style="font-size:13px;font-weight:700;color:#1A2535;">{a["nombre"]}</div>'
                            f'<div style="font-size:12px;color:#5A6A80;">{tipo_etq} | '
                            f'Valor encontrado: {a["valor_encontrado"]:.2f}</div>'
                            f'</div>'
                            f'<div style="font-size:16px;font-weight:700;color:{color};">'
                            f'{a["vinos_encontrados"]:,} vinos</div>'
                            f'</div>'
                        )

                _render_resumen()

        # ── Historial de alertas disparadas ───────────────────────
        with ui.element("div").style(CARD):
            ui.html(
                '<div style="font-size:15px;font-weight:600;color:#1A2535;margin-bottom:16px;">'
                'Historial de alertas disparadas</div>'
            )
            disparos_cont = ui.element("div")

            def _cargar_disparos():
                disparos_cont.clear()
                disparos = alrt.get_disparos(50)

                with disparos_cont:
                    if not disparos:
                        ui.html(
                            '<div style="color:#8FA0B5;font-size:13px;padding:16px 0;">'
                            'No hay alertas disparadas aún. '
                            'El historial se llenará cuando el pipeline registre disparos.</div>'
                        )
                        return

                    for d in disparos:
                        tipo    = d.get("tipo", "precio_menor")
                        color, bg = _COLORES_TIPO.get(tipo, ("#1E3A5F", "#D6EEF8"))
                        tipo_etq  = _ETIQUETAS_TIPO.get(tipo, tipo)
                        vinos     = d.get("vinos_encontrados", 0)
                        valor     = d.get("valor_encontrado", 0)
                        fecha     = d.get("disparado_en", "")

                        with ui.element("div").style(
                            "display:flex;align-items:center;justify-content:space-between;"
                            "padding:10px 14px;margin-bottom:6px;"
                            f"background:{bg};border-radius:8px;"
                            "border:1px solid #DDE3EC;"
                        ):
                            with ui.element("div").style("display:flex;align-items:center;gap:12px;"):
                                ui.html(
                                    f'<div style="width:8px;height:8px;border-radius:50%;'
                                    f'background:{color};flex-shrink:0;"></div>'
                                )
                                with ui.element("div"):
                                    ui.html(
                                        f'<div style="font-size:13px;font-weight:600;color:#1A2535;">'
                                        f'{d["nombre_alerta"]}</div>'
                                        f'<div style="font-size:12px;color:#5A6A80;">'
                                        f'{tipo_etq} | Umbral: {d["umbral"]} | '
                                        f'Valor promedio encontrado: {valor:.2f}</div>'
                                    )
                            with ui.element("div").style("text-align:right;"):
                                ui.html(
                                    f'<div style="font-size:13px;font-weight:600;color:{color};">'
                                    f'{vinos:,} vinos</div>'
                                    f'<div style="font-size:11px;color:#8FA0B5;">{str(fecha)[:16]}</div>'
                                )

            _cargar_disparos()
            _cargar_alertas_en_vivo()
            ui.timer(60, _cargar_alertas_en_vivo)
