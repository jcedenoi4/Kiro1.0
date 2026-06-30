"""
frontend/dashboard_page.py
"""

from nicegui import ui
from app.backend import auth, crud
from app.backend import alertas as alrt
from app.frontend.layout import build_layout
import plotly.graph_objects as go

PALETTE_BLUE  = ["#1E3A5F", "#2B5286", "#4A9EBF", "#7BBFD4", "#A8D8E8"]
PALETTE_MULTI = ["#1E3A5F", "#4A9EBF", "#2E7D62", "#8B6914", "#7B4F9E"]

CARD_STYLE = (
    "background:white;border:1px solid #DDE3EC;border-radius:0px;"
    "padding:20px 24px;box-shadow:0 1px 3px rgba(0,0,0,0.04);"
)
ICON_STYLE = (
    "width:40px;height:40px;border-radius:10px;"
    "display:flex;align-items:center;justify-content:center;margin-bottom:12px;"
)
LABEL_STYLE = (
    "font-size:11px;font-weight:600;letter-spacing:0.8px;"
    "text-transform:uppercase;color:#8FA0B5;margin-bottom:6px;"
)


def _base_layout(height=320):
    return dict(
        plot_bgcolor="white", paper_bgcolor="white",
        margin=dict(t=60, b=48, l=52, r=40),
        font=dict(family="DM Sans, sans-serif", size=12, color="#5A6A80"),
        xaxis=dict(showgrid=False, linecolor="#DDE3EC", tickfont=dict(size=11)),
        yaxis=dict(showgrid=True, gridcolor="#F0F4F8", linecolor="#DDE3EC", tickfont=dict(size=11)),
        height=height,
        hoverlabel=dict(bgcolor="white", bordercolor="#DDE3EC", font_size=12),
    )


def _db():
    return __import__("monetdb").conectar_rapido()


def dashboard_page():
    if not auth.esta_autenticado():
        ui.navigate.to("/")
        return

    with build_layout("/dashboard"):

        # Header
        with ui.element("div").style("margin-bottom:28px;"):
            ui.label("Panel de Control").style(
                "font-size:22px;font-weight:700;color:#1A2535;display:block;margin-bottom:4px;"
            )
            ui.label("Resumen del dataset Wine Reviews").style("font-size:13px;color:#8FA0B5;")

        # KPI Cards
        kpi_labels = {}

        def cargar_kpis():
            try:
                total         = crud.contar_reviews()
                paises        = crud.contar_dimension("dim_pais")
                variedades    = crud.contar_dimension("dim_variedad")
                bodegas       = crud.contar_dimension("dim_bodega")
                catadores     = crud.contar_dimension("dim_catador")
                provincias    = crud.contar_dimension("dim_provincia")
                regiones      = crud.contar_dimension("dim_region")
                designaciones = crud.contar_dimension("dim_designation")
                rangos_puntos = crud.contar_dimension("dim_puntos")
                rangos_precio = crud.contar_dimension("dim_precio")
                vinos         = crud.contar_dimension("dim_vino")
            except Exception as e:
                ui.notify(f"Error KPIs: {e}", type="negative")
                return
            for i, val in enumerate([total, paises, variedades, bodegas, catadores,
                                      provincias, regiones, designaciones, rangos_puntos, rangos_precio, vinos]):
                kpi_labels[i].set_text(str(val))

        kpis = [
            ("Resenas",         "#1E3A5F", "#D6EEF8", '<path d="M2 20h20v2H2zm2-4h2v4H4zm4-6h2v10H8zm4-4h2v14h-2zm4 2h2v12h-2z"/>'),
            ("Paises",          "#2E7D62", "#D4EDDF", '<circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>'),
            ("Variedades",      "#7B4F9E", "#EDE0F8", '<path d="M8 22h8"/><path d="M12 11v11"/><path d="M7 3h10l1 7a5 5 0 0 1-5 5h0a5 5 0 0 1-5-5z"/>'),
            ("Bodegas",         "#8B6914", "#FFF0D6", '<path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/>'),
            ("Catadores",       "#4A9EBF", "#D6EEF8", '<path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>'),
            ("Provincias",      "#C0392B", "#FDEEEE", '<path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/>'),
            ("Regiones",        "#1A6B3A", "#E8F5EF", '<path d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 0 0 1 1h3m10-11l2 2m-2-2v10a1 1 0 0 0-1 1h-3m-6 0h6"/>'),
            ("Designaciones",   "#5A6A80", "#EEF2F7", '<path d="M20.59 13.41l-7.17 7.17a2 2 0 0 1-2.83 0L2 12V2h10l8.59 8.59a2 2 0 0 1 0 2.82z"/><line x1="7" y1="7" x2="7.01" y2="7"/>'),
            ("Rangos Puntos",   "#B45309", "#FEF3C7", '<circle cx="12" cy="12" r="10"/><path d="M12 8v4l3 3"/>'),
            ("Rangos Precio",   "#065F46", "#D1FAE5", '<path d="M12 1v22M17 5H9.5a3.5 3.5 0 1 0 0 7h5a3.5 3.5 0 1 1 0 7H6"/>'),
            ("Vinos",           "#9B2335", "#FDE8EB", '<path d="M8 22h8"/><path d="M7 10h10"/><path d="M12 15v7"/><path d="M12 15a5 5 0 0 0 5-5c0-2-.5-4-2-8H7c-1.5 4-2 6-2 8a5 5 0 0 0 5 5z"/>'),
        ]

        with ui.row().style("width:100%;gap:16px;margin-bottom:28px;flex-wrap:wrap;"):
            for i, (label, color, bg, path) in enumerate(kpis):
                with ui.element("div").style(CARD_STYLE + "flex:1;min-width:160px;max-width:200px;"):
                    with ui.element("div").style(ICON_STYLE + "background:" + bg + ";"):
                        ui.html(
                            '<svg viewBox="0 0 24 24" fill="none" stroke="' + color + '" '
                            'stroke-width="1.8" width="20" height="20">' + path + '</svg>'
                        )
                    ui.label(label).style(LABEL_STYLE)
                    val_label = ui.label("...").style(
                        "font-size:26px;font-weight:700;line-height:1.1;color:" + color + ";"
                    )
                    kpi_labels[i] = val_label

        cargar_kpis()
        ui.timer(60, cargar_kpis)

        try:
            alertas_vivas = alrt.get_alertas_en_vivo("" if auth.es_admin() else auth.usuario_actual())
        except Exception:
            alertas_vivas = []
        if alertas_vivas:
            with ui.element("div").style(CARD_STYLE + "margin-bottom:20px;border-left:4px solid #C0392B;"):
                ui.html(
                    '<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:12px;">'
                    '<div style="font-size:14px;font-weight:700;color:#1A2535;">Alertas activas ahora</div>'
                    '<a href="/alertas" style="font-size:12px;color:#C0392B;font-weight:700;text-decoration:none;">Ver alertas</a>'
                    '</div>'
                )
                with ui.element("div").style("display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px;"):
                    for alerta in alertas_vivas[:4]:
                        ui.html(
                            f'<div style="background:#FDEEEE;border:1px solid #F0BBBB;border-radius:8px;'
                            f'padding:10px 12px;">'
                            f'<div style="font-size:13px;font-weight:700;color:#1A2535;">{alerta["nombre"]}</div>'
                            f'<div style="font-size:12px;color:#5A6A80;">'
                            f'{alerta["vinos_encontrados"]:,} vinos encontrados | '
                            f'valor: {alerta["valor_encontrado"]:.2f}</div>'
                            f'</div>'
                        )

        # Row 1
        with ui.element("div").style("display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-bottom:20px;width:100%;"):

            with ui.element("div").style(CARD_STYLE):
                ui.label("Resenas por rango de puntos").style(
                    "font-size:14px;font-weight:600;color:#1A2535;margin-bottom:16px;display:block;"
                )
                try:
                    filas = crud.dashboard_puntos()
                    fig = go.Figure(go.Bar(
                        x=[f[0] for f in filas], y=[f[1] for f in filas],
                        marker_color=PALETTE_BLUE[:len(filas)], marker_line_width=0,
                        text=[f[1] for f in filas], textposition="outside",
                        textfont=dict(size=11, color="#5A6A80")
                    ))
                    layout = _base_layout()
                    layout["xaxis"]["title"] = "Rango de Puntos"
                    layout["yaxis"]["title"] = "Cantidad"
                    fig.update_layout(**layout)
                    ui.plotly(fig).classes("w-full")
                except Exception as e:
                    ui.label("Error: " + str(e)).style("color:#C0392B;font-size:13px;")

            with ui.element("div").style(CARD_STYLE):
                ui.label("Tendencia por rango de precio").style(
                    "font-size:14px;font-weight:600;color:#1A2535;margin-bottom:16px;display:block;"
                )
                try:
                    filas = crud.dashboard_precio()
                    fig2 = go.Figure()
                    fig2.add_trace(go.Scatter(
                        x=[f[0] for f in filas], y=[f[1] for f in filas],
                        mode="lines+markers",
                        line=dict(color="#4A9EBF", width=2.5),
                        marker=dict(size=7, color="#1E3A5F"),
                        fill="tozeroy", fillcolor="rgba(74,158,191,0.1)",
                    ))
                    layout2 = _base_layout()
                    layout2["xaxis"]["title"] = "Rango de Precio"
                    layout2["yaxis"]["title"] = "Cantidad"
                    fig2.update_layout(**layout2)
                    ui.plotly(fig2).classes("w-full")
                except Exception as e:
                    ui.label("Error: " + str(e)).style("color:#C0392B;font-size:13px;")

        # Row 2
        with ui.element("div").style("display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-bottom:20px;width:100%;"):

            with ui.element("div").style(CARD_STYLE):
                ui.label("Top 10 Paises con mas resenas").style(
                    "font-size:14px;font-weight:600;color:#1A2535;margin-bottom:16px;display:block;"
                )
                try:
                    filas = crud.dashboard_paises()
                    pais_list  = [f[0] for f in reversed(filas)]
                    count_list = [f[1] for f in reversed(filas)]
                    fig3 = go.Figure(go.Bar(
                        y=pais_list, x=count_list, orientation="h",
                        marker_color=PALETTE_BLUE[0], marker_line_width=0,
                        text=count_list, textposition="outside",
                        textfont=dict(size=11, color="#5A6A80")
                    ))
                    layout3 = _base_layout(height=380)
                    layout3["xaxis"]["title"] = "Cantidad"
                    layout3["xaxis"]["showgrid"] = True
                    layout3["xaxis"]["gridcolor"] = "#F0F4F8"
                    layout3["yaxis"]["showgrid"] = False
                    layout3["margin"]["l"] = 120
                    fig3.update_layout(**layout3)
                    ui.plotly(fig3).classes("w-full")
                except Exception as e:
                    ui.label("Error: " + str(e)).style("color:#C0392B;font-size:13px;")

            with ui.element("div").style(CARD_STYLE):
                ui.label("Top 15 Variedades (Treemap)").style(
                    "font-size:14px;font-weight:600;color:#1A2535;margin-bottom:16px;display:block;"
                )
                try:
                    filas = crud.dashboard_variedades()
                    labels = [f[0] for f in filas]
                    values = [f[1] for f in filas]
                    fig4 = go.Figure(go.Treemap(
                        labels=labels, parents=[""] * len(labels), values=values,
                        marker=dict(
                            colors=values,
                            colorscale=[[0, "#D6EEF8"], [1, "#1E3A5F"]],
                            showscale=False,
                        ),
                        textfont=dict(size=12),
                    ))
                    fig4.update_layout(
                        plot_bgcolor="white", paper_bgcolor="white",
                        margin=dict(t=10, b=10, l=10, r=10), height=380,
                    )
                    ui.plotly(fig4).classes("w-full")
                except Exception as e:
                    ui.label("Error: " + str(e)).style("color:#C0392B;font-size:13px;")