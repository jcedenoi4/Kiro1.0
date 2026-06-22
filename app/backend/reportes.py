"""
backend/reportes.py
-------------------
UC-11 — Generación y Exportación de Reportes
Genera reportes analíticos en PDF (con branding VinoTech) y CSV.
Persiste historial en tabla reportes_generados.
"""

import sys
import os
import io
import csv
from datetime import datetime

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import monetdb as mdb

TIPOS_REPORTE = {
    "resumen_ejecutivo":  "Resumen Ejecutivo",
    "analisis_region":    "Análisis por Región",
    "analisis_bodega":    "Análisis por Bodega",
    "price_quality":      "Análisis Precio-Calidad",
    "top_vinos":          "Top Vinos por Puntuación",
    "variedad":           "Análisis por Variedad",
}


def _conectar():
    return mdb.conectar()


def _query(sql: str, params=None) -> list:
    conn = _conectar()
    cur = conn.cursor()
    cur.execute(sql, params or [])
    cols = [d[0] for d in cur.description]
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [dict(zip(cols, r)) for r in rows]


def _ejecutar(sql: str, params=None):
    conn = _conectar()
    cur = conn.cursor()
    try:
        cur.execute(sql, params or [])
    finally:
        cur.close()
        conn.close()


# ── Tabla de historial ────────────────────────────────────────────

def crear_tabla_reportes():
    """Crea la tabla reportes_generados si no existe."""
    try:
        conn = _conectar()
        cur = conn.cursor()
        cur.execute(
            "SELECT COUNT(*) FROM sys.tables WHERE name = 'reportes_generados' AND system = FALSE"
        )
        if cur.fetchone()[0] == 0:
            cur.execute("""
                CREATE TABLE reportes_generados (
                    id_reporte   INT PRIMARY KEY,
                    tipo         VARCHAR(50) NOT NULL,
                    titulo       VARCHAR(300),
                    formato      VARCHAR(10) NOT NULL,
                    filtros      VARCHAR(1000),
                    registros    INT,
                    usuario      VARCHAR(100),
                    nombre_archivo VARCHAR(300),
                    generado_en  TIMESTAMP
                )
            """)
        cur.close()
        conn.close()
    except Exception as e:
        print(f"⚠️  No se pudo crear tabla reportes_generados: {e}")


def registrar_reporte(tipo: str, titulo: str, formato: str, filtros: str,
                      registros: int, usuario: str, nombre_archivo: str):
    try:
        rows = _query("SELECT COALESCE(MAX(id_reporte), 0) + 1 as nxt FROM reportes_generados")
        nxt = rows[0]["nxt"] if rows else 1
        _ejecutar(
            "INSERT INTO reportes_generados "
            "(id_reporte, tipo, titulo, formato, filtros, registros, usuario, nombre_archivo, generado_en) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,NOW())",
            [nxt, tipo, titulo, formato, filtros[:1000], registros, usuario, nombre_archivo]
        )
    except Exception as e:
        print(f"⚠️  Error registrando reporte: {e}")


def get_historial_reportes(limite: int = 100) -> list:
    try:
        return _query(
            "SELECT id_reporte, tipo, titulo, formato, filtros, registros, "
            "usuario, nombre_archivo, generado_en "
            "FROM reportes_generados ORDER BY generado_en DESC LIMIT %s",
            [limite]
        )
    except Exception:
        return []


# ── Consultas analíticas por tipo de reporte ─────────────────────

def _datos_resumen_ejecutivo(filtros: dict) -> list:
    return _query("""
        SELECT
            dp.country                      AS pais,
            COUNT(*)                        AS total_resenas,
            ROUND(AVG(fr.points), 2)        AS puntuacion_promedio,
            ROUND(AVG(fr.price), 2)         AS precio_promedio,
            COUNT(DISTINCT fr.id_vino)      AS vinos_unicos,
            COUNT(DISTINCT fr.id_bodega)    AS bodegas
        FROM fact_reviews fr
        LEFT JOIN dim_pais dp ON fr.id_pais = dp.id_pais
        GROUP BY dp.country
        ORDER BY total_resenas DESC
        LIMIT 20
    """)


def _datos_analisis_region(filtros: dict) -> list:
    pais = filtros.get("pais", "")
    if pais:
        return _query("""
            SELECT
                dp.country                      AS pais,
                dr.region_1                     AS region,
                COUNT(*)                        AS total_resenas,
                ROUND(AVG(fr.points), 2)        AS puntuacion_promedio,
                ROUND(AVG(fr.price), 2)         AS precio_promedio,
                COUNT(DISTINCT fr.id_bodega)    AS bodegas
            FROM fact_reviews fr
            LEFT JOIN dim_pais   dp ON fr.id_pais   = dp.id_pais
            LEFT JOIN dim_region dr ON fr.id_region = dr.id_region
            WHERE UPPER(dp.country) LIKE %s
            GROUP BY dp.country, dr.region_1
            ORDER BY total_resenas DESC
            LIMIT 30
        """, [f"%{pais.upper()}%"])
    return _query("""
        SELECT
            dp.country                      AS pais,
            dr.region_1                     AS region,
            COUNT(*)                        AS total_resenas,
            ROUND(AVG(fr.points), 2)        AS puntuacion_promedio,
            ROUND(AVG(fr.price), 2)         AS precio_promedio,
            COUNT(DISTINCT fr.id_bodega)    AS bodegas
        FROM fact_reviews fr
        LEFT JOIN dim_pais   dp ON fr.id_pais   = dp.id_pais
        LEFT JOIN dim_region dr ON fr.id_region = dr.id_region
        GROUP BY dp.country, dr.region_1
        ORDER BY total_resenas DESC
        LIMIT 30
    """)


def _datos_analisis_bodega(filtros: dict) -> list:
    return _query("""
        SELECT
            db.winery                       AS bodega,
            dp.country                      AS pais,
            COUNT(*)                        AS total_resenas,
            ROUND(AVG(fr.points), 2)        AS puntuacion_promedio,
            ROUND(AVG(fr.price), 2)         AS precio_promedio,
            MAX(fr.points)                  AS puntuacion_maxima
        FROM fact_reviews fr
        LEFT JOIN dim_bodega db ON fr.id_bodega = db.id_bodega
        LEFT JOIN dim_pais   dp ON fr.id_pais   = dp.id_pais
        GROUP BY db.winery, dp.country
        ORDER BY puntuacion_promedio DESC
        LIMIT 30
    """)


def _datos_price_quality(filtros: dict) -> list:
    return _query("""
        SELECT
            dv.title                        AS vino,
            db.winery                       AS bodega,
            dp.country                      AS pais,
            dvar.variety                    AS variedad,
            fr.points                       AS puntuacion,
            fr.price                        AS precio,
            ROUND(CAST(fr.points AS DOUBLE) / NULLIF(fr.price, 0), 3) AS ratio_calidad_precio
        FROM fact_reviews fr
        LEFT JOIN dim_vino     dv   ON fr.id_vino     = dv.id_vino
        LEFT JOIN dim_bodega   db   ON fr.id_bodega   = db.id_bodega
        LEFT JOIN dim_pais     dp   ON fr.id_pais     = dp.id_pais
        LEFT JOIN dim_variedad dvar ON fr.id_variedad = dvar.id_variedad
        WHERE fr.price IS NOT NULL AND fr.price > 0 AND fr.points >= 90
        ORDER BY ratio_calidad_precio DESC
        LIMIT 50
    """)


def _datos_top_vinos(filtros: dict) -> list:
    min_pts = filtros.get("min_puntos", 90)
    return _query("""
        SELECT
            dv.title                    AS vino,
            db.winery                   AS bodega,
            dp.country                  AS pais,
            dvar.variety                AS variedad,
            fr.points                   AS puntuacion,
            fr.price                    AS precio
        FROM fact_reviews fr
        LEFT JOIN dim_vino     dv   ON fr.id_vino     = dv.id_vino
        LEFT JOIN dim_bodega   db   ON fr.id_bodega   = db.id_bodega
        LEFT JOIN dim_pais     dp   ON fr.id_pais     = dp.id_pais
        LEFT JOIN dim_variedad dvar ON fr.id_variedad = dvar.id_variedad
        WHERE fr.points >= %s
        ORDER BY fr.points DESC
        LIMIT 50
    """, [min_pts])


def _datos_variedad(filtros: dict) -> list:
    return _query("""
        SELECT
            dvar.variety                    AS variedad,
            COUNT(*)                        AS total_resenas,
            ROUND(AVG(fr.points), 2)        AS puntuacion_promedio,
            ROUND(AVG(fr.price), 2)         AS precio_promedio,
            COUNT(DISTINCT fr.id_pais)      AS paises,
            COUNT(DISTINCT fr.id_bodega)    AS bodegas
        FROM fact_reviews fr
        LEFT JOIN dim_variedad dvar ON fr.id_variedad = dvar.id_variedad
        WHERE dvar.variety IS NOT NULL
        GROUP BY dvar.variety
        ORDER BY total_resenas DESC
        LIMIT 30
    """)


_CONSULTAS = {
    "resumen_ejecutivo": _datos_resumen_ejecutivo,
    "analisis_region":   _datos_analisis_region,
    "analisis_bodega":   _datos_analisis_bodega,
    "price_quality":     _datos_price_quality,
    "top_vinos":         _datos_top_vinos,
    "variedad":          _datos_variedad,
}


def obtener_datos_reporte(tipo: str, filtros: dict) -> list:
    fn = _consultas = _CONSULTAS.get(tipo)
    if not fn:
        return []
    return fn(filtros)


# ── Generación CSV ────────────────────────────────────────────────

def generar_csv(filas: list) -> bytes:
    if not filas:
        return b""
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(filas[0].keys()))
    writer.writeheader()
    writer.writerows(filas)
    return buf.getvalue().encode("utf-8-sig")  # BOM para Excel


# ── Generación PDF con branding VinoTech ─────────────────────────

def generar_pdf(tipo: str, titulo: str, filas: list, filtros: dict) -> bytes:
    """
    Genera un PDF profesional con el branding de VinoTech.
    Usa reportlab para la generación.
    """
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib import colors
    from reportlab.lib.units import mm
    from reportlab.platypus import (
        SimpleDocTemplate, Table, TableStyle, Paragraph,
        Spacer, HRFlowable
    )
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

    buf = io.BytesIO()

    # Usar orientación horizontal para tablas anchas
    usar_landscape = len(filas[0].keys()) > 5 if filas else False
    pagesize = landscape(A4) if usar_landscape else A4

    doc = SimpleDocTemplate(
        buf,
        pagesize=pagesize,
        leftMargin=20 * mm,
        rightMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm,
    )

    # ── Paleta de colores VinoTech ────────────────────────────────
    AZUL_MARINO   = colors.HexColor("#1E3A5F")
    CELESTE       = colors.HexColor("#4A9EBF")
    GRIS_CLARO    = colors.HexColor("#F7F9FC")
    BORDE         = colors.HexColor("#DDE3EC")
    TEXTO_MUTED   = colors.HexColor("#8FA0B5")
    BLANCO        = colors.white

    estilos = getSampleStyleSheet()

    st_titulo = ParagraphStyle(
        "VTTitulo",
        parent=estilos["Heading1"],
        fontSize=20,
        fontName="Helvetica-Bold",
        textColor=AZUL_MARINO,
        spaceAfter=4,
        alignment=TA_LEFT,
    )
    st_subtitulo = ParagraphStyle(
        "VTSubtitulo",
        parent=estilos["Normal"],
        fontSize=10,
        fontName="Helvetica",
        textColor=TEXTO_MUTED,
        spaceAfter=2,
    )
    st_meta = ParagraphStyle(
        "VTMeta",
        parent=estilos["Normal"],
        fontSize=9,
        fontName="Helvetica",
        textColor=TEXTO_MUTED,
    )
    st_footer = ParagraphStyle(
        "VTFooter",
        parent=estilos["Normal"],
        fontSize=8,
        fontName="Helvetica",
        textColor=TEXTO_MUTED,
        alignment=TA_CENTER,
    )

    story = []

    # ── Encabezado con branding ───────────────────────────────────
    story.append(Paragraph("VinoTech", ParagraphStyle(
        "VTBrand",
        parent=estilos["Normal"],
        fontSize=11,
        fontName="Helvetica-Bold",
        textColor=CELESTE,
        spaceAfter=2,
    )))
    story.append(Paragraph("Wine Analytics Platform", st_meta))
    story.append(Spacer(1, 6 * mm))
    story.append(HRFlowable(width="100%", thickness=2, color=AZUL_MARINO, spaceAfter=4 * mm))

    story.append(Paragraph(titulo, st_titulo))
    story.append(Paragraph(
        f"Tipo: {TIPOS_REPORTE.get(tipo, tipo)}", st_subtitulo
    ))

    fecha = datetime.now().strftime("%d/%m/%Y %H:%M")
    filtro_desc = ", ".join(f"{k}: {v}" for k, v in filtros.items() if v) or "Sin filtros aplicados"
    story.append(Paragraph(f"Generado: {fecha}  |  Filtros: {filtro_desc}", st_meta))
    story.append(Spacer(1, 6 * mm))

    if not filas:
        story.append(Paragraph("No se encontraron datos para los filtros aplicados.", st_meta))
    else:
        # ── Tabla de datos ────────────────────────────────────────
        columnas = list(filas[0].keys())

        # Encabezados formateados
        headers = [col.replace("_", " ").title() for col in columnas]

        # Calcular ancho de página disponible
        page_w = pagesize[0] - 40 * mm
        col_w = page_w / len(columnas)
        col_widths = [col_w] * len(columnas)

        tabla_data = [headers]
        for fila in filas:
            row = []
            for col in columnas:
                val = fila.get(col)
                if val is None:
                    row.append("-")
                elif isinstance(val, float):
                    row.append(f"{val:,.2f}")
                elif isinstance(val, int):
                    row.append(f"{val:,}")
                else:
                    texto = str(val)
                    # Truncar textos muy largos
                    row.append(texto[:40] + "…" if len(texto) > 40 else texto)
            tabla_data.append(row)

        tabla = Table(tabla_data, colWidths=col_widths, repeatRows=1)
        tabla.setStyle(TableStyle([
            # Encabezado
            ("BACKGROUND",    (0, 0), (-1, 0), AZUL_MARINO),
            ("TEXTCOLOR",     (0, 0), (-1, 0), BLANCO),
            ("FONTNAME",      (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE",      (0, 0), (-1, 0), 8),
            ("ALIGN",         (0, 0), (-1, 0), "CENTER"),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
            ("TOPPADDING",    (0, 0), (-1, 0), 8),
            # Filas de datos
            ("FONTNAME",      (0, 1), (-1, -1), "Helvetica"),
            ("FONTSIZE",      (0, 1), (-1, -1), 8),
            ("ALIGN",         (0, 1), (-1, -1), "LEFT"),
            ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING",    (0, 1), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 1), (-1, -1), 5),
            # Filas alternadas
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [BLANCO, GRIS_CLARO]),
            # Bordes
            ("GRID",          (0, 0), (-1, -1), 0.5, BORDE),
            ("LINEBELOW",     (0, 0), (-1, 0), 1.5, AZUL_MARINO),
        ]))
        story.append(tabla)
        story.append(Spacer(1, 6 * mm))
        story.append(Paragraph(f"Total de registros: {len(filas):,}", st_meta))

    # ── Pie de página ─────────────────────────────────────────────
    story.append(Spacer(1, 10 * mm))
    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDE))
    story.append(Spacer(1, 2 * mm))
    story.append(Paragraph(
        f"VinoTech Wine Analytics Platform  ·  {fecha}  ·  Documento generado automáticamente",
        st_footer
    ))

    doc.build(story)
    buf.seek(0)
    return buf.read()
