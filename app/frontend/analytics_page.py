"""
frontend/analytics_page.py
Analisis de Rendimiento — filtros globales + graficos interactivos
"""

from nicegui import ui
from app.backend import auth, crud
from app.frontend.layout import build_layout
from collections import Counter
import plotly.graph_objects as go

PALETTE = ["#1E3A5F", "#4A9EBF", "#2E7D62", "#8B6914", "#7B4F9E",
           "#C0392B", "#2B7A7A", "#A05C00", "#3A5C8A", "#5A7A3A"]

CARD = (
    "background:white;border:1px solid #DDE3EC;border-radius:0px;"
    "padding:20px 24px;box-shadow:0 1px 3px rgba(0,0,0,0.04);"
)


def _base_layout(height=340):
    return dict(
        plot_bgcolor="white", paper_bgcolor="white",
        margin=dict(t=30, b=48, l=52, r=24),
        font=dict(family="DM Sans, sans-serif", size=12, color="#5A6A80"),
        xaxis=dict(showgrid=False, linecolor="#DDE3EC", tickfont=dict(size=11, color="#5A6A80")),
        yaxis=dict(showgrid=True, gridcolor="#F0F4F8", linecolor="#DDE3EC", tickfont=dict(size=11, color="#5A6A80")),
        height=height,
        hoverlabel=dict(bgcolor="black", bordercolor="black", font=dict(color="white", size=12)),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(size=11)),
    )

def _chart_title(texto):
    return f'<div style="font-size:14px;font-weight:600;color:#1A2535;margin-bottom:16px;">{texto}</div>'


def analytics_page():
    if not auth.esta_autenticado():
        ui.navigate.to("/")
        return

    with build_layout("/analytics"):

        ui.html("""
        <div style="margin-bottom:24px;">
            <h1 style="font-size:22px;font-weight:700;color:#1A2535;margin:0 0 4px;">
                Analisis de Rendimiento
            </h1>
            <p style="font-size:13px;color:#8FA0B5;margin:0;">
                Filtra por cualquier dimension y todos los graficos se actualizan
            </p>
        </div>
        """)

        filtros = {
            "pais": None, "variedad": None, "catador": None, "bodega": None,
            "puntos_min": None, "puntos_max": None, "precio_min": None, "precio_max": None,
        }

        def _opciones(tabla, id_col, val_col, limite=300):
            try:
                rows = crud.get_opciones_dimension(tabla, id_col, val_col, limite)
                return {str(r[1]): str(r[1]) for r in rows}
            except Exception:
                return {}

        opts_pais     = {"Todos": None, **_opciones("dim_pais",     "id_pais",     "country")}
        opts_variedad = {"Todas": None, **_opciones("dim_variedad", "id_variedad", "variety")}
        opts_catador  = {"Todos": None, **_opciones("dim_catador",  "id_catador",  "taster_name")}
        opts_bodega   = {"Todas": None, **_opciones("dim_bodega",   "id_bodega",   "winery", 500)}

        with ui.element("div").style("background:white;border:1px solid #DDE3EC;padding:16px 20px;margin-bottom:20px;"):
            with ui.element("div").style("display:flex;flex-wrap:wrap;gap:16px;align-items:flex-end;margin-bottom:12px;"):
                def _lbl(t):
                    return ui.html(f'<div style="font-size:11px;font-weight:600;color:#8FA0B5;margin-bottom:4px;">{t}</div>')
                INP = "outlined dense"
                INP_ST = "font-size:13px;min-width:160px;max-width:200px;"
                with ui.element("div"):
                    _lbl("Pais"); sel_pais = ui.select(options=list(opts_pais.keys()), value="Todos").props(INP).style(INP_ST)
                with ui.element("div"):
                    _lbl("Variedad"); sel_variedad = ui.select(options=list(opts_variedad.keys()), value="Todas", with_input=True).props(INP).style(INP_ST)
                with ui.element("div"):
                    _lbl("Catador"); sel_catador = ui.select(options=list(opts_catador.keys()), value="Todos", with_input=True).props(INP).style(INP_ST)
                with ui.element("div"):
                    _lbl("Bodega"); sel_bodega = ui.select(options=list(opts_bodega.keys()), value="Todas", with_input=True).props(INP).style(INP_ST)
                with ui.element("div"):
                    _lbl("Puntos min"); inp_pmin = ui.number(value=80, min=80, max=100).props(INP).style("font-size:13px;width:90px;")
                with ui.element("div"):
                    _lbl("Puntos max"); inp_pmax = ui.number(value=100, min=80, max=100).props(INP).style("font-size:13px;width:90px;")
                with ui.element("div"):
                    _lbl("Precio min (USD)"); inp_prmin = ui.number(value=0, min=0).props(INP).style("font-size:13px;width:110px;")
                with ui.element("div"):
                    _lbl("Precio max (USD)"); inp_prmax = ui.number(value=5000, min=0).props(INP).style("font-size:13px;width:110px;")
            with ui.element("div").style("display:flex;justify-content:flex-end;gap:8px;border-top:1px solid #F0F4F8;padding-top:12px;"):
                btn_limpiar = ui.button("Limpiar").props("no-caps flat").style("color:#1A2535 !important;font-size:13px;border:1px solid #94A3B8;border-radius:8px;padding:8px 16px;height:40px;")
                btn_aplicar = ui.button("Aplicar filtros").props("no-caps").style("background:#1E3A5F;color:white !important;border:none;border-radius:8px;font-size:13px;font-weight:600;padding:8px 20px;height:40px;")

        with ui.element("div").style("display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-bottom:20px;"):
            with ui.element("div").style(CARD):
                ui.html(_chart_title("Distribucion de puntuaciones")); cont_hist = ui.element("div").classes("w-full")
            with ui.element("div").style(CARD):
                ui.html(_chart_title("Precio vs Puntuacion")); cont_scatter = ui.element("div").classes("w-full")

        with ui.element("div").style("display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-bottom:20px;"):
            with ui.element("div").style(CARD):
                ui.html(_chart_title("Resenas por rango de precio")); cont_precio = ui.element("div").classes("w-full")
            with ui.element("div").style(CARD):
                ui.html(_chart_title("Puntuacion promedio por variedad (Top 10)")); cont_pts_variedad = ui.element("div").classes("w-full")

        with ui.element("div").style("display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-bottom:20px;"):
            with ui.element("div").style(CARD):
                ui.html(_chart_title("Distribucion de puntos por pais (Top 6)")); cont_box_pais = ui.element("div").classes("w-full")
            with ui.element("div").style(CARD):
                ui.html(_chart_title("Distribucion de precio por variedad (Top 6)")); cont_violin = ui.element("div").classes("w-full")

        with ui.element("div").style("display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-bottom:20px;"):
            with ui.element("div").style(CARD):
                ui.html(_chart_title("Precio promedio por pais (Top 8)")); cont_precio_pais = ui.element("div").classes("w-full")
            with ui.element("div").style(CARD):
                ui.html(_chart_title("Puntuacion promedio por bodega (Top 10)")); cont_pts_bodega = ui.element("div").classes("w-full")

        with ui.element("div").style("display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-bottom:20px;"):
            with ui.element("div").style(CARD):
                ui.html(_chart_title("Precio promedio por catador (Top 8)")); cont_precio_catador = ui.element("div").classes("w-full")
            with ui.element("div").style(CARD):
                ui.html(_chart_title("Resenas por provincia (Top 10)")); cont_provincias = ui.element("div").classes("w-full")

        with ui.element("div").style("display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-bottom:20px;"):
            with ui.element("div").style(CARD):
                ui.html(_chart_title("Top 15 Variedades (Treemap)")); cont_treemap = ui.element("div").classes("w-full")
            with ui.element("div").style(CARD):
                ui.html(_chart_title("Heatmap: Puntuacion media pais x variedad")); cont_heatmap = ui.element("div").classes("w-full")

        chart_containers = [
            cont_hist, cont_scatter, cont_precio, cont_pts_variedad,
            cont_box_pais, cont_violin, cont_precio_pais, cont_pts_bodega,
            cont_precio_catador, cont_provincias, cont_treemap, cont_heatmap,
        ]

        def _mostrar_estado_graficos(texto: str):
            html = f'<div style="color:#8FA0B5;font-size:13px;padding:12px;">{texto}</div>'
            for cont in chart_containers:
                cont.clear()
                with cont:
                    ui.html(html)

        def _renderizar_resumen_inicial():
            try:
                _mostrar_estado_graficos("Resumen inicial cargando...")

                top_vinos = crud.top_vinos("", "", 90, "points", 10)
                paises = crud.dashboard_paises()
                precio = crud.dashboard_precio()
                puntos = crud.dashboard_puntos()
                variedades = crud.dashboard_variedades()
                filtros_base = {
                    "pais": None,
                    "variedad": None,
                    "catador": None,
                    "bodega": None,
                    "puntos_min": 80,
                    "puntos_max": 100,
                    "precio_min": 0,
                    "precio_max": 5000,
                }
                precio_pais = crud.analytics_metric("avg_price_country", filtros_base)[:10]
                pts_bodega = crud.analytics_metric("avg_points_winery", filtros_base)[:10]
                precio_catador = crud.analytics_metric("avg_price_taster", filtros_base)[:10]
                provincias = crud.analytics_metric("province_counts", filtros_base)[:10]
                heatmap_raw = crud.analytics_metric("heatmap_country_variety", filtros_base)

                cont_hist.clear()
                with cont_hist:
                    if top_vinos:
                        filas = []
                        for vino in top_vinos:
                            filas.append({
                                "vino": (vino.get("title") or "")[:70],
                                "pais": vino.get("country") or "",
                                "variedad": vino.get("variety") or "",
                                "pts": vino.get("points"),
                                "precio": f"${vino.get('price'):.0f}" if vino.get("price") else "",
                            })
                        ui.table(
                            columns=[
                                {"name": "vino", "label": "Vino", "field": "vino", "align": "left"},
                                {"name": "pais", "label": "Pais", "field": "pais", "align": "left"},
                                {"name": "variedad", "label": "Variedad", "field": "variedad", "align": "left"},
                                {"name": "pts", "label": "Pts", "field": "pts", "align": "center"},
                                {"name": "precio", "label": "Precio", "field": "precio", "align": "center"},
                            ],
                            rows=filas,
                            row_key="vino",
                        ).classes("w-full").props("flat dense")
                    else:
                        ui.html('<div style="color:#8FA0B5;font-size:13px;padding:12px;">Sin datos</div>')

                cont_scatter.clear()
                with cont_scatter:
                    if paises:
                        fig = go.Figure(go.Bar(
                            x=[f[1] for f in reversed(paises)],
                            y=[f[0] for f in reversed(paises)],
                            orientation="h",
                            marker_color="#1E3A5F",
                        ))
                        lay = _base_layout(height=340); lay["xaxis"]["title"] = "Resenas"; lay["margin"]["l"] = 120
                        fig.update_layout(**lay); ui.plotly(fig).classes("w-full")
                    else:
                        ui.html('<div style="color:#8FA0B5;font-size:13px;padding:12px;">Sin datos</div>')

                cont_precio.clear()
                with cont_precio:
                    if precio:
                        fig = go.Figure(go.Scatter(
                            x=[f[0] for f in precio], y=[f[1] for f in precio],
                            mode="lines+markers", line=dict(color="#4A9EBF", width=2.5),
                            marker=dict(size=7, color="#1E3A5F"), fill="tozeroy",
                            fillcolor="rgba(74,158,191,0.08)",
                        ))
                        lay = _base_layout(); lay["xaxis"]["title"] = "Rango precio"; lay["yaxis"]["title"] = "Resenas"
                        fig.update_layout(**lay); ui.plotly(fig).classes("w-full")
                    else:
                        ui.html('<div style="color:#8FA0B5;font-size:13px;padding:12px;">Sin datos</div>')

                cont_pts_variedad.clear()
                with cont_pts_variedad:
                    if puntos:
                        fig = go.Figure(go.Bar(
                            x=[f[0] for f in puntos], y=[f[1] for f in puntos],
                            marker_color=PALETTE[:len(puntos)],
                        ))
                        lay = _base_layout(); lay["xaxis"]["title"] = "Rango puntos"; lay["yaxis"]["title"] = "Resenas"
                        fig.update_layout(**lay); ui.plotly(fig).classes("w-full")
                    else:
                        ui.html('<div style="color:#8FA0B5;font-size:13px;padding:12px;">Sin datos</div>')

                cont_box_pais.clear()
                with cont_box_pais:
                    if paises:
                        fig = go.Figure(go.Scatter(
                            x=[f[0] for f in paises[:10]],
                            y=[f[1] for f in paises[:10]],
                            mode="lines+markers+text",
                            line=dict(color="#2E7D62", width=2.5, shape="spline"),
                            marker=dict(size=8, color="#1E3A5F"),
                            text=[f"{f[1]:,}" for f in paises[:10]],
                            textposition="top center",
                        ))
                        lay = _base_layout(); lay["xaxis"]["title"] = "Pais"; lay["yaxis"]["title"] = "Resenas"; lay["xaxis"]["tickangle"] = -25
                        fig.update_layout(**lay); ui.plotly(fig).classes("w-full")
                    else:
                        ui.html('<div style="color:#8FA0B5;font-size:13px;padding:12px;">Sin datos</div>')

                cont_violin.clear()
                with cont_violin:
                    if variedades:
                        top_vars = variedades[:10]
                        fig = go.Figure(go.Bar(
                            x=[f[0] for f in top_vars],
                            y=[f[1] for f in top_vars],
                            marker_color=[PALETTE[i % len(PALETTE)] for i in range(len(top_vars))],
                            text=[f"{f[1]:,}" for f in top_vars],
                            textposition="outside",
                        ))
                        lay = _base_layout(height=360); lay["xaxis"]["title"] = "Variedad"; lay["yaxis"]["title"] = "Resenas"; lay["xaxis"]["tickangle"] = -30
                        fig.update_layout(**lay); ui.plotly(fig).classes("w-full")
                    else:
                        ui.html('<div style="color:#8FA0B5;font-size:13px;padding:12px;">Sin datos</div>')

                cont_precio_pais.clear()
                with cont_precio_pais:
                    if precio_pais:
                        names = [r["label1"] for r in precio_pais]
                        avgs = [round(float(r["value1"]), 1) for r in precio_pais]
                        fig = go.Figure(go.Scatter(
                            x=names, y=avgs, mode="lines+markers+text",
                            line=dict(color="#2E7D62", width=2.5, shape="spline"),
                            marker=dict(size=8, color=avgs, colorscale=[[0, "#a8d5c2"], [1, "#2E7D62"]]),
                            text=[f"${v:.0f}" for v in avgs], textposition="top center",
                        ))
                        lay = _base_layout(); lay["yaxis"]["title"] = "USD prom"; lay["xaxis"]["tickangle"] = -25
                        fig.update_layout(**lay); ui.plotly(fig).classes("w-full")
                    else:
                        ui.html('<div style="color:#8FA0B5;font-size:13px;padding:12px;">Sin datos</div>')

                cont_pts_bodega.clear()
                with cont_pts_bodega:
                    if pts_bodega:
                        names = [r["label1"] for r in pts_bodega]
                        avgs = [round(float(r["value1"]), 2) for r in pts_bodega]
                        totals = [r["total"] for r in pts_bodega]
                        fig = go.Figure(go.Scatter(
                            x=list(range(len(names))), y=avgs, mode="markers+text",
                            marker=dict(size=[max(10, min(38, int(t)//30)) for t in totals], color=avgs, colorscale=[[0, "#a8d5c2"], [1, "#2E7D62"]]),
                            text=[f"{v:.1f}" for v in avgs], textposition="top center",
                            customdata=names, hovertemplate="<b>%{customdata}</b><br>%{y:.2f} pts<extra></extra>",
                        ))
                        lay = _base_layout(); lay["xaxis"]["tickvals"] = list(range(len(names))); lay["xaxis"]["ticktext"] = [n[:14] + "..." if len(n) > 14 else n for n in names]; lay["xaxis"]["tickangle"] = -30; lay["yaxis"]["title"] = "Pts prom"
                        fig.update_layout(**lay); ui.plotly(fig).classes("w-full")
                    else:
                        ui.html('<div style="color:#8FA0B5;font-size:13px;padding:12px;">Sin datos</div>')

                cont_precio_catador.clear()
                with cont_precio_catador:
                    if precio_catador:
                        names = [r["label1"] for r in precio_catador]
                        avgs = [round(float(r["value1"]), 1) for r in precio_catador]
                        fig = go.Figure(go.Bar(
                            x=names, y=avgs,
                            marker_color="#8B6914",
                            text=[f"${v:.0f}" for v in avgs],
                            textposition="outside",
                        ))
                        lay = _base_layout(); lay["xaxis"]["tickangle"] = -25; lay["yaxis"]["title"] = "USD prom"
                        fig.update_layout(**lay); ui.plotly(fig).classes("w-full")
                    else:
                        ui.html('<div style="color:#8FA0B5;font-size:13px;padding:12px;">Sin datos</div>')

                cont_provincias.clear()
                with cont_provincias:
                    if provincias:
                        fig = go.Figure(go.Scatter(
                            x=[r["label1"] for r in provincias],
                            y=[r["total"] for r in provincias],
                            mode="lines+markers",
                            line=dict(color="#7B4F9E", width=2.5, shape="spline"),
                            marker=dict(size=8, color="#7B4F9E"),
                            fill="tozeroy",
                            fillcolor="rgba(123,79,158,0.07)",
                        ))
                        lay = _base_layout(); lay["xaxis"]["tickangle"] = -30; lay["yaxis"]["title"] = "Resenas"
                        fig.update_layout(**lay); ui.plotly(fig).classes("w-full")
                    else:
                        ui.html('<div style="color:#8FA0B5;font-size:13px;padding:12px;">Sin datos</div>')

                cont_treemap.clear()
                with cont_treemap:
                    if variedades:
                        labels = [f[0] for f in variedades]
                        values = [f[1] for f in variedades]
                        fig = go.Figure(go.Treemap(
                            labels=labels, parents=[""] * len(labels), values=values,
                            marker=dict(colors=values, colorscale=[[0, "#D6EEF8"], [1, "#1E3A5F"]], showscale=False),
                        ))
                        fig.update_layout(plot_bgcolor="white", paper_bgcolor="white", margin=dict(t=10, b=10, l=10, r=10), height=340)
                        ui.plotly(fig).classes("w-full")
                    else:
                        ui.html('<div style="color:#8FA0B5;font-size:13px;padding:12px;">Sin datos</div>')

                cont_heatmap.clear()
                with cont_heatmap:
                    if heatmap_raw:
                        _pc = Counter(r["label1"] for r in heatmap_raw)
                        _vc = Counter(r["label2"] for r in heatmap_raw)
                        top_p = [x for x, _ in _pc.most_common(8)]
                        top_v = [x for x, _ in _vc.most_common(8)]
                        heatmap_dict = {(r["label1"], r["label2"]): round(float(r["value1"]), 1) for r in heatmap_raw}
                        matrix = [[heatmap_dict.get((p, v)) for v in top_v] for p in top_p]
                        fig = go.Figure(go.Heatmap(
                            z=matrix, x=top_v, y=top_p,
                            colorscale=[[0, "#D6EEF8"], [0.5, "#4A9EBF"], [1, "#1E3A5F"]],
                            text=[[f"{v:.1f}" if v else "" for v in row] for row in matrix],
                            texttemplate="%{text}", textfont=dict(size=10), colorbar=dict(thickness=8),
                        ))
                        lay = _base_layout(height=340); lay["xaxis"]["tickangle"] = -30; lay["margin"]["l"] = 80; lay["margin"]["b"] = 80
                        fig.update_layout(**lay); ui.plotly(fig).classes("w-full")
                    else:
                        ui.html('<div style="color:#8FA0B5;font-size:13px;padding:12px;">Sin datos</div>')
            except Exception as e:
                ui.notify(f"Error cargando resumen inicial: {e}", type="negative")
                _mostrar_estado_graficos("Usa Aplicar filtros para cargar los graficos.")

        def _renderizar():
            try:
                _mostrar_estado_graficos("Cargando graficos...")
                data = crud.analytics_data(filtros)
                pts_hist = data["pts_hist"]
                scatter_data = data["scatter_data"]
                precio_rango = data["precio_rango"]
                pts_variedad = data["pts_variedad"]
                top_paises = data["top_paises"]
                boxplot_data = data["boxplot_data"]
                top_vars = data["top_vars"]
                violin_data = data["violin_data"]
                precio_pais = data["precio_pais"]
                pts_bodega = data["pts_bodega"]
                precio_catador = data["precio_catador"]
                provincias = data["provincias"]
                treemap_vars = data["treemap_vars"]
                heatmap_raw = data["heatmap_raw"]
                _pc = Counter(r[0] for r in heatmap_raw)
                _vc = Counter(r[1] for r in heatmap_raw)
                top_p = [x for x, _ in _pc.most_common(8)]
                top_v = [x for x, _ in _vc.most_common(8)]
                heatmap_dict = {(r[0], r[1]): round(float(r[2]), 1) for r in heatmap_raw}

                # Renderizar con datos ya en memoria
                NO = '<div style="color:#8FA0B5;font-size:13px;padding:12px;">Sin datos</div>'

                cont_hist.clear()
                with cont_hist:
                    if pts_hist:
                        fig = go.Figure(go.Histogram(x=pts_hist, nbinsx=21, marker_color=PALETTE[0], marker_line_color="white", marker_line_width=1.5, opacity=0.85))
                        lay = _base_layout(); lay["xaxis"]["title"] = "Puntuacion"; lay["yaxis"]["title"] = "Frecuencia"; lay["bargap"] = 0.08
                        fig.update_layout(**lay); ui.plotly(fig).classes("w-full")
                    else: ui.html(NO)

                cont_scatter.clear()
                with cont_scatter:
                    if scatter_data:
                        fig = go.Figure(go.Scatter(x=[f[0] for f in scatter_data], y=[f[1] for f in scatter_data], mode="markers", marker=dict(color=[f[1] for f in scatter_data], colorscale=[[0,"#D6EEF8"],[0.5,"#4A9EBF"],[1,"#1E3A5F"]], size=5, opacity=0.55, colorbar=dict(title=dict(text="Pts"), thickness=8))))
                        lay = _base_layout(); lay["xaxis"]["title"] = "Precio (USD)"; lay["yaxis"]["title"] = "Puntuacion"
                        fig.update_layout(**lay); ui.plotly(fig).classes("w-full")
                    else: ui.html(NO)

                cont_precio.clear()
                with cont_precio:
                    if precio_rango:
                        fig = go.Figure(go.Scatter(x=[f[0] for f in precio_rango], y=[f[2] for f in precio_rango], mode="lines+markers", line=dict(color="#4A9EBF",width=2.5,shape="spline"), marker=dict(size=7,color="#1E3A5F"), fill="tozeroy", fillcolor="rgba(74,158,191,0.08)"))
                        lay = _base_layout(); lay["xaxis"]["title"] = "Rango precio"; lay["yaxis"]["title"] = "Resenas"
                        fig.update_layout(**lay); ui.plotly(fig).classes("w-full")
                    else: ui.html(NO)

                cont_pts_variedad.clear()
                with cont_pts_variedad:
                    if pts_variedad:
                        names = [f[0] for f in pts_variedad]; avgs = [round(float(f[1]),2) for f in pts_variedad]
                        fig = go.Figure(go.Scatter(x=names, y=avgs, mode="lines+markers+text", line=dict(color="#2E7D62",width=2.5,shape="spline"), marker=dict(size=9,color=avgs,colorscale=[[0,"#a8d5c2"],[1,"#2E7D62"]]), text=[f"{v:.1f}" for v in avgs], textposition="top center", textfont=dict(size=10,color="#5A6A80")))
                        lay = _base_layout(); lay["xaxis"]["tickangle"] = -30; lay["yaxis"]["title"] = "Pts prom"; lay["yaxis"]["range"] = [min(avgs)-0.5, max(avgs)+0.5]
                        fig.update_layout(**lay); ui.plotly(fig).classes("w-full")
                    else: ui.html(NO)

                cont_box_pais.clear()
                with cont_box_pais:
                    if boxplot_data:
                        fig = go.Figure()
                        for i, pais in enumerate(top_paises):
                            pts_p = boxplot_data.get(pais, [])
                            if pts_p: fig.add_trace(go.Box(y=pts_p, name=pais, marker_color=PALETTE[i%len(PALETTE)], line=dict(width=1.5), boxmean="sd"))
                        lay = _base_layout(height=360); lay["yaxis"]["title"] = "Puntuacion"; lay["showlegend"] = False
                        fig.update_layout(**lay); ui.plotly(fig).classes("w-full")
                    else: ui.html(NO)

                cont_violin.clear()
                with cont_violin:
                    if violin_data:
                        fig = go.Figure()
                        for i, var in enumerate(top_vars):
                            prs = violin_data.get(var, [])
                            if prs: fig.add_trace(go.Violin(y=prs, name=var, box_visible=True, meanline_visible=True, fillcolor=PALETTE[i%len(PALETTE)], opacity=0.7, line_color=PALETTE[i%len(PALETTE)]))
                        lay = _base_layout(height=360); lay["yaxis"]["title"] = "Precio (USD)"; lay["showlegend"] = False
                        fig.update_layout(**lay); ui.plotly(fig).classes("w-full")
                    else: ui.html(NO)

                cont_precio_pais.clear()
                with cont_precio_pais:
                    if precio_pais:
                        names = [f[0] for f in precio_pais]; avgs = [round(float(f[1]),1) for f in precio_pais]
                        fig = go.Figure(go.Scatter(x=names, y=avgs, mode="lines+markers+text", line=dict(color="#2E7D62",width=2.5,shape="spline"), marker=dict(size=9,color=avgs,colorscale=[[0,"#a8d5c2"],[1,"#2E7D62"]]), fill="tozeroy", fillcolor="rgba(46,125,98,0.07)", text=[f"${v:.0f}" for v in avgs], textposition="top center", textfont=dict(size=10,color="#5A6A80")))
                        lay = _base_layout(); lay["yaxis"]["title"] = "USD prom"
                        fig.update_layout(**lay); ui.plotly(fig).classes("w-full")
                    else: ui.html(NO)

                cont_pts_bodega.clear()
                with cont_pts_bodega:
                    if pts_bodega:
                        names = [f[0] for f in pts_bodega]; avgs = [round(float(f[1]),2) for f in pts_bodega]; totals = [f[2] for f in pts_bodega]
                        fig = go.Figure(go.Scatter(x=list(range(len(names))), y=avgs, mode="markers+text", marker=dict(size=[max(10,min(40,t//30)) for t in totals], color=avgs, colorscale=[[0,"#a8d5c2"],[1,"#2E7D62"]], colorbar=dict(title=dict(text="Pts"), thickness=8)), text=[f"{v:.1f}" for v in avgs], textposition="top center", textfont=dict(size=10,color="#5A6A80"), customdata=names, hovertemplate="<b>%{customdata}</b><br>%{y:.2f} pts<extra></extra>"))
                        lay = _base_layout(); lay["xaxis"]["tickvals"] = list(range(len(names))); lay["xaxis"]["ticktext"] = [n[:14]+"..." if len(n)>14 else n for n in names]; lay["xaxis"]["tickangle"] = -30; lay["yaxis"]["title"] = "Pts prom"; lay["yaxis"]["range"] = [min(avgs)-0.5, max(avgs)+0.5]
                        fig.update_layout(**lay); ui.plotly(fig).classes("w-full")
                    else: ui.html(NO)

                cont_precio_catador.clear()
                with cont_precio_catador:
                    if precio_catador:
                        names = [f[0] for f in precio_catador]; avgs = [round(float(f[1]),1) for f in precio_catador]; totals = [f[2] for f in precio_catador]
                        fig = go.Figure(go.Scatter(x=names, y=avgs, mode="lines+markers", line=dict(color="#8B6914",width=2.5,shape="spline"), marker=dict(size=[max(7,min(20,t//100)) for t in totals], color=avgs, colorscale=[[0,"#f5dfa0"],[1,"#8B6914"]]), fill="tozeroy", fillcolor="rgba(139,105,20,0.07)"))
                        lay = _base_layout(); lay["xaxis"]["tickangle"] = -25; lay["yaxis"]["title"] = "USD prom"
                        fig.update_layout(**lay); ui.plotly(fig).classes("w-full")
                    else: ui.html(NO)

                cont_provincias.clear()
                with cont_provincias:
                    if provincias:
                        names = [f[0] for f in provincias]; counts = [f[1] for f in provincias]
                        fig = go.Figure(go.Scatter(x=names, y=counts, mode="lines+markers", line=dict(color="#7B4F9E",width=2.5,shape="spline"), marker=dict(size=8,color=counts,colorscale=[[0,"#ddd0f0"],[1,"#7B4F9E"]]), fill="tozeroy", fillcolor="rgba(123,79,158,0.07)"))
                        lay = _base_layout(); lay["xaxis"]["tickangle"] = -30; lay["yaxis"]["title"] = "Resenas"
                        fig.update_layout(**lay); ui.plotly(fig).classes("w-full")
                    else: ui.html(NO)

                cont_treemap.clear()
                with cont_treemap:
                    if treemap_vars:
                        labels = [f[0] for f in treemap_vars]; values = [f[1] for f in treemap_vars]
                        fig = go.Figure(go.Treemap(labels=labels, parents=[""]*len(labels), values=values, marker=dict(colors=values, colorscale=[[0,"#D6EEF8"],[1,"#1E3A5F"]], showscale=False), textfont=dict(size=12)))
                        fig.update_layout(plot_bgcolor="white", paper_bgcolor="white", margin=dict(t=10,b=10,l=10,r=10), height=360)
                        ui.plotly(fig).classes("w-full")
                    else: ui.html(NO)

                cont_heatmap.clear()
                with cont_heatmap:
                    if top_p and top_v:
                        matrix = [[heatmap_dict.get((p,v)) for v in top_v] for p in top_p]
                        fig = go.Figure(go.Heatmap(z=matrix, x=top_v, y=top_p, colorscale=[[0,"#D6EEF8"],[0.5,"#4A9EBF"],[1,"#1E3A5F"]], text=[[f"{v:.1f}" if v else "" for v in row] for row in matrix], texttemplate="%{text}", textfont=dict(size=10), colorbar=dict(thickness=8)))
                        lay = _base_layout(height=340); lay["xaxis"]["tickangle"] = -30; lay["margin"]["l"] = 80; lay["margin"]["b"] = 80
                        fig.update_layout(**lay); ui.plotly(fig).classes("w-full")
                    else: ui.html(NO)

            except Exception as e:
                ui.notify(f"Error: {e}", type="negative")

        def aplicar():
            filtros["pais"]       = opts_pais.get(sel_pais.value)
            filtros["variedad"]   = opts_variedad.get(sel_variedad.value)
            filtros["catador"]    = opts_catador.get(sel_catador.value)
            filtros["bodega"]     = opts_bodega.get(sel_bodega.value)
            filtros["puntos_min"] = inp_pmin.value
            filtros["puntos_max"] = inp_pmax.value
            filtros["precio_min"] = inp_prmin.value
            filtros["precio_max"] = inp_prmax.value
            _renderizar()

        def limpiar():
            sel_pais.set_value("Todos"); sel_variedad.set_value("Todas")
            sel_catador.set_value("Todos"); sel_bodega.set_value("Todas")
            inp_pmin.set_value(80); inp_pmax.set_value(100)
            inp_prmin.set_value(0); inp_prmax.set_value(5000)
            for k in filtros: filtros[k] = None
            _renderizar_resumen_inicial()

        btn_aplicar.on_click(aplicar)
        btn_limpiar.on_click(limpiar)
        _renderizar_resumen_inicial()