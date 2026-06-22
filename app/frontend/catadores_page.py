"""
frontend/catadores_page.py
--------------------------
Análisis de catadores (tasters): estadísticas individuales,
comparativa entre catadores, distribución de puntuaciones por catador.
"""

from nicegui import ui
from app.backend import auth
from app.frontend.layout import build_layout
import plotly.graph_objects as go

CARD = (
    "background:white;border:1px solid #DDE3EC;"
    "padding:20px 24px;box-shadow:0 1px 3px rgba(0,0,0,0.04);"
)
PALETTE = ["#1E3A5F", "#4A9EBF", "#2E7D62", "#8B6914", "#7B4F9E",
           "#C0392B", "#2B7A7A", "#A05C00", "#3A5C8A", "#5A7A3A"]


def _db():
    return __import__("monetdb").conectar_rapido()


def catadores_page():
    if not auth.esta_autenticado():
        ui.navigate.to("/")
        return

    with build_layout("/catadores"):

        ui.html("""
        <div style="margin-bottom:24px;">
            <h1 style="font-size:22px;font-weight:700;color:#1A2535;margin:0 0 4px;">
                Análisis de Catadores
            </h1>
            <p style="font-size:13px;color:#8FA0B5;margin:0;">
                Perfil, estadísticas y comparativa de cada taster
            </p>
        </div>
        """)

        # ── Cargar catadores disponibles ──────────────────────────────
        try:
            conn = _db(); cur = conn.cursor()
            cur.execute("""
                SELECT dc.taster_name, COUNT(*) as total,
                       AVG(fr.points) as avg_pts,
                       MIN(fr.points) as min_pts,
                       MAX(fr.points) as max_pts,
                       AVG(fr.price)  as avg_price,
                       COUNT(DISTINCT fr.id_variedad) as variedades,
                       COUNT(DISTINCT fr.id_pais)     as paises
                FROM fact_reviews fr
                JOIN dim_catador dc ON fr.id_catador = dc.id_catador
                WHERE dc.taster_name IS NOT NULL AND fr.points IS NOT NULL
                GROUP BY dc.taster_name
                HAVING COUNT(*) >= 10
                ORDER BY total DESC
            """)
            cols = [d[0] for d in cur.description]
            catadores_data = [dict(zip(cols, r)) for r in cur.fetchall()]
            cur.close()
        except Exception as ex:
            ui.notify(f"Error cargando catadores: {ex}", type="negative")
            catadores_data = []

        if not catadores_data:
            ui.html('<div style="color:#8FA0B5;font-size:13px;padding:32px;text-align:center;">Sin datos de catadores disponibles.</div>')
            return

        # ── KPIs globales ─────────────────────────────────────────────
        with ui.element("div").style(
            "display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-bottom:20px;"
        ):
            total_reviews = sum(c["total"] for c in catadores_data)
            avg_global    = sum(c["avg_pts"] * c["total"] for c in catadores_data) / max(total_reviews, 1)
            for label, val, color in [
                ("Catadores activos",    str(len(catadores_data)), "#1E3A5F"),
                ("Total reseñas",        f"{total_reviews:,}",     "#2E7D62"),
                ("Puntuación media global", f"{avg_global:.1f}",   "#8B6914"),
                ("Más prolífico",        catadores_data[0]["taster_name"][:18] if catadores_data else "—", "#7B4F9E"),
            ]:
                ui.html(f"""
                <div style="background:white;border:1px solid #DDE3EC;padding:18px 20px;">
                    <div style="font-size:10px;font-weight:700;letter-spacing:1px;text-transform:uppercase;
                                color:#8FA0B5;margin-bottom:6px;">{label}</div>
                    <div style="font-size:22px;font-weight:700;color:{color};line-height:1.2;">{val}</div>
                </div>
                """)

        # ── Tabla de catadores ────────────────────────────────────────
        with ui.element("div").style(CARD + "margin-bottom:20px;"):
            ui.html('<div style="font-size:14px;font-weight:600;color:#1A2535;margin-bottom:14px;">Estadísticas por catador</div>')
            cols_ui = [
                {"name": "taster_name", "label": "Catador",          "field": "taster_name", "align": "left",   "sortable": True},
                {"name": "total",       "label": "Reseñas",          "field": "total",       "align": "center", "sortable": True},
                {"name": "avg_pts",     "label": "Pts Promedio",     "field": "avg_pts",     "align": "center", "sortable": True},
                {"name": "min_pts",     "label": "Pts Mín",          "field": "min_pts",     "align": "center"},
                {"name": "max_pts",     "label": "Pts Máx",          "field": "max_pts",     "align": "center"},
                {"name": "avg_price",   "label": "Precio Prom USD",  "field": "avg_price",   "align": "center", "sortable": True},
                {"name": "variedades",  "label": "Variedades",       "field": "variedades",  "align": "center", "sortable": True},
                {"name": "paises",      "label": "Países",           "field": "paises",      "align": "center", "sortable": True},
            ]
            filas_fmt = []
            for c in catadores_data:
                filas_fmt.append({
                    "taster_name": c["taster_name"],
                    "total":       c["total"],
                    "avg_pts":     f"{c['avg_pts']:.1f}" if c["avg_pts"] else "—",
                    "min_pts":     c["min_pts"],
                    "max_pts":     c["max_pts"],
                    "avg_price":   f"${c['avg_price']:.0f}" if c["avg_price"] else "—",
                    "variedades":  c["variedades"],
                    "paises":      c["paises"],
                })
            ui.table(columns=cols_ui, rows=filas_fmt, row_key="taster_name").classes("w-full").props("flat dense")

        # ── Gráficos ───────────────────────────────────────────────────
        with ui.element("div").style("display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-bottom:20px;"):

            # Barras: reseñas por catador
            with ui.element("div").style(CARD):
                ui.html('<div style="font-size:14px;font-weight:600;color:#1A2535;margin-bottom:14px;">Reseñas por catador</div>')
                top15 = catadores_data[:15]
                names = [c["taster_name"].split()[-1] if c["taster_name"] else "—" for c in reversed(top15)]
                vals  = [c["total"] for c in reversed(top15)]
                fig = go.Figure(go.Bar(
                    y=names, x=vals, orientation="h",
                    marker_color=PALETTE[0], marker_line_width=0,
                    text=vals, textposition="outside",
                    textfont=dict(size=11, color="#5A6A80"),
                ))
                fig.update_layout(
                    plot_bgcolor="white", paper_bgcolor="white",
                    margin=dict(t=10,b=10,l=100,r=60), height=360,
                    font=dict(family="DM Sans, sans-serif", size=11, color="#5A6A80"),
                    xaxis=dict(title="Reseñas", showgrid=True, gridcolor="#F0F4F8"),
                    yaxis=dict(showgrid=False),
                )
                ui.plotly(fig).classes("w-full")

            # Scatter: reseñas vs puntuación media
            with ui.element("div").style(CARD):
                ui.html('<div style="font-size:14px;font-weight:600;color:#1A2535;margin-bottom:14px;">Volumen vs Puntuación media</div>')
                xs = [c["total"] for c in catadores_data]
                ys = [float(c["avg_pts"]) if c["avg_pts"] else 0 for c in catadores_data]
                labels = [c["taster_name"] for c in catadores_data]
                fig2 = go.Figure(go.Scatter(
                    x=xs, y=ys, mode="markers+text",
                    text=[n.split()[-1] for n in labels],
                    textposition="top center",
                    textfont=dict(size=10, color="#5A6A80"),
                    marker=dict(
                        size=[max(10, min(35, v // 100)) for v in xs],
                        color=ys,
                        colorscale=[[0, "#D6EEF8"], [1, "#1E3A5F"]],
                        line=dict(color="white", width=1.5),
                        colorbar=dict(title=dict(text="Pts", font=dict(size=10)), thickness=8, tickfont=dict(size=10)),
                    ),
                    hovertemplate="<b>%{text}</b><br>%{x:,} reseñas<br>%{y:.1f} pts<extra></extra>",
                    customdata=labels,
                ))
                fig2.update_layout(
                    plot_bgcolor="white", paper_bgcolor="white",
                    margin=dict(t=10,b=50,l=50,r=30), height=360,
                    font=dict(family="DM Sans, sans-serif", size=12, color="#5A6A80"),
                    xaxis=dict(title="Número de reseñas", showgrid=True, gridcolor="#F0F4F8"),
                    yaxis=dict(title="Puntuación media", showgrid=True, gridcolor="#F0F4F8"),
                )
                ui.plotly(fig2).classes("w-full")

        # ── Comparativa de distribuciones (boxplot) ────────────────────
        with ui.element("div").style(CARD + "margin-bottom:20px;"):
            ui.html('<div style="font-size:14px;font-weight:600;color:#1A2535;margin-bottom:14px;">Distribución de puntuaciones por catador (Top 10)</div>')
            try:
                top10 = catadores_data[:10]
                conn = _db(); cur = conn.cursor()
                fig3 = go.Figure()
                for i, c in enumerate(top10):
                    cur.execute("""
                        SELECT fr.points FROM fact_reviews fr
                        JOIN dim_catador dc ON fr.id_catador = dc.id_catador
                        WHERE dc.taster_name = %s AND fr.points IS NOT NULL
                        LIMIT 3000
                    """, [c["taster_name"]])
                    pts = [r[0] for r in cur.fetchall()]
                    if pts:
                        nombre_corto = c["taster_name"].split()[-1]
                        fig3.add_trace(go.Box(
                            y=pts, name=nombre_corto,
                            marker_color=PALETTE[i % len(PALETTE)],
                            line=dict(width=1.5),
                            boxmean="sd",
                            hovertemplate=f"<b>{c['taster_name']}</b><br>%{{y}} pts<extra></extra>",
                        ))
                cur.close()
                fig3.update_layout(
                    plot_bgcolor="white", paper_bgcolor="white",
                    margin=dict(t=10,b=40,l=50,r=20), height=320,
                    font=dict(family="DM Sans, sans-serif", size=12, color="#5A6A80"),
                    yaxis=dict(title="Puntuación", showgrid=True, gridcolor="#F0F4F8"),
                    showlegend=False,
                    hoverlabel=dict(bgcolor="black", font=dict(color="white")),
                )
                ui.plotly(fig3).classes("w-full")
            except Exception as ex:
                ui.label(f"Error: {ex}").style("color:#C0392B;font-size:13px;")

        # ── Comparativa precio promedio por catador ───────────────────
        with ui.element("div").style("display:grid;grid-template-columns:1fr 1fr;gap:20px;"):

            with ui.element("div").style(CARD):
                ui.html('<div style="font-size:14px;font-weight:600;color:#1A2535;margin-bottom:14px;">Precio promedio por catador</div>')
                data_precio = sorted(
                    [(c["taster_name"], float(c["avg_price"])) for c in catadores_data if c["avg_price"]],
                    key=lambda x: x[1], reverse=True
                )[:12]
                if data_precio:
                    names_p = [d[0].split()[-1] for d in data_precio]
                    vals_p  = [d[1] for d in data_precio]
                    fig4 = go.Figure(go.Bar(
                        x=names_p, y=vals_p,
                        marker_color=[PALETTE[i % len(PALETTE)] for i in range(len(names_p))],
                        marker_line_width=0,
                        text=[f"${v:.0f}" for v in vals_p],
                        textposition="outside",
                        textfont=dict(size=11, color="#5A6A80"),
                        hovertemplate="%{x}<br>$%{y:.0f} promedio<extra></extra>",
                    ))
                    fig4.update_layout(
                        plot_bgcolor="white", paper_bgcolor="white",
                        margin=dict(t=10,b=60,l=50,r=20), height=280,
                        font=dict(family="DM Sans, sans-serif", size=11, color="#5A6A80"),
                        xaxis=dict(tickangle=-30, showgrid=False),
                        yaxis=dict(title="USD promedio", showgrid=True, gridcolor="#F0F4F8"),
                    )
                    ui.plotly(fig4).classes("w-full")

            with ui.element("div").style(CARD):
                ui.html('<div style="font-size:14px;font-weight:600;color:#1A2535;margin-bottom:14px;">Diversidad de variedades por catador</div>')
                data_var = sorted(catadores_data, key=lambda c: c["variedades"], reverse=True)[:12]
                names_v = [c["taster_name"].split()[-1] for c in data_var]
                vals_v  = [c["variedades"] for c in data_var]
                fig5 = go.Figure(go.Bar(
                    x=names_v, y=vals_v,
                    marker_color=PALETTE[2], marker_line_width=0,
                    text=vals_v, textposition="outside",
                    textfont=dict(size=11, color="#5A6A80"),
                    hovertemplate="%{x}<br>%{y} variedades<extra></extra>",
                ))
                fig5.update_layout(
                    plot_bgcolor="white", paper_bgcolor="white",
                    margin=dict(t=10,b=60,l=50,r=20), height=280,
                    font=dict(family="DM Sans, sans-serif", size=11, color="#5A6A80"),
                    xaxis=dict(tickangle=-30, showgrid=False),
                    yaxis=dict(title="Variedades distintas", showgrid=True, gridcolor="#F0F4F8"),
                )
                ui.plotly(fig5).classes("w-full")
