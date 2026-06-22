"""
frontend/top_vinos_page.py
--------------------------
Ranking de los mejores vinos por puntuación y precio.
Filtrable por país, variedad y rango de puntos.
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


def top_vinos_page():
    if not auth.esta_autenticado():
        ui.navigate.to("/")
        return

    with build_layout("/top-vinos"):

        ui.html("""
        <div style="margin-bottom:24px;">
            <h1 style="font-size:22px;font-weight:700;color:#1A2535;margin:0 0 4px;">
                Top Vinos
            </h1>
            <p style="font-size:13px;color:#8FA0B5;margin:0;">
                Ranking de mejores vinos por puntuación, precio y bodega
            </p>
        </div>
        """)

        # ── Filtros ───────────────────────────────────────────────────
        def _opts(tabla, id_col, val_col, lim=200):
            try:
                conn = _db(); cur = conn.cursor()
                cur.execute(f"SELECT {val_col} FROM {tabla} WHERE {val_col} IS NOT NULL ORDER BY {val_col} LIMIT {lim}")
                rows = [r[0] for r in cur.fetchall()]
                cur.close()
                return ["Todos"] + rows
            except Exception:
                return ["Todos"]

        opts_pais = _opts("dim_pais", "id_pais", "country")
        opts_var  = _opts("dim_variedad", "id_variedad", "variety")

        with ui.element("div").style(CARD + "margin-bottom:20px;"):
            with ui.element("div").style("display:flex;flex-wrap:wrap;gap:16px;align-items:flex-end;"):
                def _lbl(t):
                    return ui.html(f'<span style="font-size:11px;font-weight:600;color:#8FA0B5;display:block;margin-bottom:4px;">{t}</span>')

                INP = "outlined dense"
                with ui.element("div"):
                    _lbl("País"); sel_pais = ui.select(options=opts_pais, value="Todos").props(INP).style("font-size:13px;min-width:160px;")
                with ui.element("div"):
                    _lbl("Variedad"); sel_var = ui.select(options=opts_var, value="Todos", with_input=True).props(INP).style("font-size:13px;min-width:160px;")
                with ui.element("div"):
                    _lbl("Puntos mín"); inp_pts = ui.number(value=90, min=80, max=100).props(INP).style("font-size:13px;width:90px;")
                with ui.element("div"):
                    _lbl("Top N vinos"); inp_top = ui.number(value=20, min=5, max=100).props(INP).style("font-size:13px;width:90px;")
                with ui.element("div"):
                    _lbl("Ordenar por")
                    sel_orden = ui.select(
                        options={"points": "Puntuación", "price": "Precio (mayor)", "rel": "Mejor relación pts/precio"},
                        value="points"
                    ).props(INP).style("font-size:13px;min-width:200px;")

            with ui.element("div").style("margin-top:12px;padding-top:12px;border-top:1px solid #F0F4F8;display:flex;justify-content:flex-end;"):
                btn = ui.button("Actualizar ranking").props("no-caps").style(
                    "background:#1E3A5F;color:white;border-radius:8px;font-size:13px;font-weight:600;padding:8px 20px;"
                )

        # ── Contenedores ──────────────────────────────────────────────
        kpi_row   = ui.element("div").style("display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-bottom:20px;")
        tabla_cont = ui.element("div").style("width:100%;margin-bottom:20px;")
        chart_cont = ui.element("div").style("display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-bottom:20px;")

        def _where_extra(pais, variedad, pts_min):
            conds, params = [], []
            if pais and pais != "Todos":
                conds.append("dp.country = %s"); params.append(pais)
            if variedad and variedad != "Todos":
                conds.append("dvar.variety = %s"); params.append(variedad)
            if pts_min:
                conds.append("fr.points >= %s"); params.append(int(pts_min))
            conds.append("fr.points IS NOT NULL")
            conds.append("fr.price IS NOT NULL AND fr.price > 0")
            return " AND ".join(conds), params

        _JOIN = """
            FROM fact_reviews fr
            LEFT JOIN dim_vino dv      ON fr.id_vino     = dv.id_vino
            LEFT JOIN dim_pais dp      ON fr.id_pais     = dp.id_pais
            LEFT JOIN dim_variedad dvar ON fr.id_variedad = dvar.id_variedad
            LEFT JOIN dim_bodega db    ON fr.id_bodega   = db.id_bodega
            LEFT JOIN dim_catador dc   ON fr.id_catador  = dc.id_catador
        """

        def cargar():
            pais    = sel_pais.value
            variedad = sel_var.value
            pts_min = inp_pts.value
            top_n   = int(inp_top.value or 20)
            orden   = sel_orden.value

            where_str, params = _where_extra(pais, variedad, pts_min)

            order_sql = {
                "points": "fr.points DESC, fr.price ASC",
                "price":  "fr.price DESC",
                "rel":    "(CAST(fr.points AS DOUBLE) / NULLIF(fr.price, 0)) DESC",
            }.get(orden, "fr.points DESC")

            try:
                conn = _db(); cur = conn.cursor()

                # KPIs
                cur.execute(f"SELECT COUNT(*), AVG(fr.points), AVG(fr.price), MAX(fr.points) {_JOIN} WHERE {where_str}", params)
                r = cur.fetchone()
                total, avg_pts, avg_price, max_pts = r[0], r[1], r[2], r[3]

                # Top vinos
                cur.execute(f"""
                    SELECT dv.title, dp.country, dvar.variety, db.winery, dc.taster_name,
                           fr.points, fr.price,
                           CAST(fr.points AS DOUBLE) / NULLIF(fr.price, 0) AS rel,
                           fr.description
                    {_JOIN} WHERE {where_str}
                    ORDER BY {order_sql}
                    LIMIT {top_n}
                """, params)
                cols = [d[0] for d in cur.description]
                filas = [dict(zip(cols, row)) for row in cur.fetchall()]

                # Distribución de puntos
                cur.execute(f"SELECT fr.points {_JOIN} WHERE {where_str} LIMIT 10000", params)
                puntos_list = [r[0] for r in cur.fetchall()]

                # Top bodegas
                cur.execute(f"""
                    SELECT db.winery, AVG(fr.points) as avg_p, COUNT(*) as cnt
                    {_JOIN} WHERE {where_str} AND db.winery IS NOT NULL
                    GROUP BY db.winery HAVING COUNT(*) >= 5
                    ORDER BY avg_p DESC LIMIT 10
                """, params)
                bodegas = cur.fetchall()
                cur.close()

            except Exception as ex:
                ui.notify(f"Error: {ex}", type="negative"); return

            # ── KPIs ──────────────────────────────────────────────────
            kpi_row.clear()
            with kpi_row:
                for label, val, color in [
                    ("Vinos filtrados",     f"{total:,}",                    "#1E3A5F"),
                    ("Puntuación promedio", f"{avg_pts:.1f}" if avg_pts else "—", "#2E7D62"),
                    ("Precio promedio USD", f"${avg_price:.0f}" if avg_price else "—", "#8B6914"),
                    ("Puntuación máxima",   str(max_pts) if max_pts else "—", "#7B4F9E"),
                ]:
                    ui.html(f"""
                    <div style="background:white;border:1px solid #DDE3EC;padding:18px 20px;">
                        <div style="font-size:10px;font-weight:700;letter-spacing:1px;text-transform:uppercase;
                                    color:#8FA0B5;margin-bottom:6px;">{label}</div>
                        <div style="font-size:26px;font-weight:700;color:{color};">{val}</div>
                    </div>
                    """)

            # ── Tabla de resultados ────────────────────────────────────
            tabla_cont.clear()
            with tabla_cont:
                with ui.element("div").style(CARD):
                    ui.html(f'<div style="font-size:14px;font-weight:600;color:#1A2535;margin-bottom:14px;">Top {top_n} vinos</div>')
                    if not filas:
                        ui.html('<div style="color:#8FA0B5;font-size:13px;">Sin resultados con los filtros aplicados.</div>')
                    else:
                        cols_ui = [
                            {"name": "title",      "label": "Vino",           "field": "title",      "align": "left"},
                            {"name": "country",    "label": "País",           "field": "country",    "align": "left"},
                            {"name": "variety",    "label": "Variedad",       "field": "variety",    "align": "left"},
                            {"name": "winery",     "label": "Bodega",         "field": "winery",     "align": "left"},
                            {"name": "points",     "label": "Pts",            "field": "points",     "align": "center"},
                            {"name": "price",      "label": "Precio USD",     "field": "price",      "align": "center"},
                            {"name": "rel",        "label": "Pts/USD",        "field": "rel",        "align": "center"},
                            {"name": "taster_name","label": "Catador",        "field": "taster_name","align": "left"},
                        ]
                        # Formatear rel
                        for f in filas:
                            f["rel"] = f"{f['rel']:.2f}" if f.get("rel") else "—"
                            if f.get("price"):
                                f["price"] = f"${f['price']:.0f}"
                        t = ui.table(columns=cols_ui, rows=filas, row_key="title").classes("w-full").props("flat dense")
                        t.add_slot("body-cell-points", """
                            <q-td :props="props">
                                <span :style="'display:inline-flex;padding:3px 10px;border-radius:100px;font-size:12px;font-weight:700;' + (props.value>=95?'background:#D4EDDF;color:#2E7D62;':props.value>=90?'background:#D6EEF8;color:#1E3A5F;':'background:#FFF0D6;color:#8B6914;')">
                                    {{props.value}}
                                </span>
                            </q-td>
                        """)

            # ── Gráficos ───────────────────────────────────────────────
            chart_cont.clear()
            with chart_cont:
                # Histograma de puntuaciones
                with ui.element("div").style(CARD):
                    ui.html('<div style="font-size:14px;font-weight:600;color:#1A2535;margin-bottom:14px;">Distribución de puntuaciones</div>')
                    if puntos_list:
                        fig = go.Figure(go.Histogram(
                            x=puntos_list, nbinsx=21,
                            marker_color="#1E3A5F", marker_line_color="white",
                            marker_line_width=1.5, opacity=0.85,
                            hovertemplate="Pts: %{x}<br>Freq: %{y}<extra></extra>",
                        ))
                        fig.update_layout(
                            plot_bgcolor="white", paper_bgcolor="white",
                            margin=dict(t=10,b=40,l=50,r=20), height=280,
                            font=dict(family="DM Sans, sans-serif", size=12, color="#5A6A80"),
                            xaxis=dict(title="Puntuación", showgrid=False, linecolor="#DDE3EC"),
                            yaxis=dict(title="Frecuencia", showgrid=True, gridcolor="#F0F4F8"),
                            bargap=0.08,
                        )
                        ui.plotly(fig).classes("w-full")
                    else:
                        ui.label("Sin datos").style("color:#8FA0B5;font-size:13px;")

                # Top bodegas por puntuación media
                with ui.element("div").style(CARD):
                    ui.html('<div style="font-size:14px;font-weight:600;color:#1A2535;margin-bottom:14px;">Top 10 bodegas por puntuación media</div>')
                    if bodegas:
                        names = [b[0][:25] + "…" if len(b[0]) > 25 else b[0] for b in reversed(bodegas)]
                        avgs  = [round(float(b[1]), 1) for b in reversed(bodegas)]
                        cnts  = [b[2] for b in reversed(bodegas)]
                        fig2 = go.Figure(go.Bar(
                            y=names, x=avgs, orientation="h",
                            marker_color=[PALETTE[i % len(PALETTE)] for i in range(len(names))],
                            marker_line_width=0,
                            text=[f"{v} ({cnts[i]} reseñas)" for i, v in enumerate(avgs)],
                            textposition="outside",
                            textfont=dict(size=11, color="#5A6A80"),
                            hovertemplate="%{y}<br>%{x:.1f} pts<extra></extra>",
                        ))
                        fig2.update_layout(
                            plot_bgcolor="white", paper_bgcolor="white",
                            margin=dict(t=10,b=10,l=160,r=80), height=300,
                            font=dict(family="DM Sans, sans-serif", size=11, color="#5A6A80"),
                            xaxis=dict(
                                title="Puntuación media",
                                range=[min(avgs)-1, max(avgs)+1],
                                showgrid=True, gridcolor="#F0F4F8"
                            ),
                            yaxis=dict(showgrid=False),
                        )
                        ui.plotly(fig2).classes("w-full")
                    else:
                        ui.label("Sin datos").style("color:#8FA0B5;font-size:13px;")

        btn.on_click(cargar)
        cargar()
