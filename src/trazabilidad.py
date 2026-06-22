"""
src/trazabilidad.py
-------------------
Genera docs/trazabilidad.xlsx con tres hojas:
  (a) OKR-a-Requisito
  (b) Requisito-a-Componente
  (c) Requisito-a-Prueba
"""

import os
import openpyxl
from openpyxl.styles import (
    PatternFill, Font, Alignment, Border, Side
)
from openpyxl.utils import get_column_letter

# ── Paleta de colores ─────────────────────────────────────────────
COLOR_HEADER   = "1A252F"   # fondo oscuro encabezados
COLOR_OKR      = "154360"   # azul oscuro OKR
COLOR_REQ_F    = "1A5276"   # azul funcional
COLOR_REQ_NF   = "145A32"   # verde no funcional
COLOR_COMP     = "6E2F73"   # morado componente
COLOR_TEST     = "784212"   # marrón prueba
COLOR_WHITE    = "FFFFFF"
COLOR_LIGHT    = "EBF5FB"
COLOR_ALT      = "D6EAF8"


def _header_fill(hex_color: str) -> PatternFill:
    return PatternFill("solid", fgColor=hex_color)


def _thin_border() -> Border:
    side = Side(style="thin", color="AAAAAA")
    return Border(left=side, right=side, top=side, bottom=side)


def _style_header(cell, bg_color: str, font_size: int = 10):
    cell.fill = _header_fill(bg_color)
    cell.font = Font(bold=True, color=COLOR_WHITE, size=font_size)
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    cell.border = _thin_border()


def _style_cell(cell, bg_color: str = None, bold: bool = False, wrap: bool = True):
    if bg_color:
        cell.fill = _header_fill(bg_color)
    cell.font = Font(bold=bold, size=9)
    cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=wrap)
    cell.border = _thin_border()


def _set_col_widths(ws, widths: list[int]):
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


# ── Datos ─────────────────────────────────────────────────────────

OKRs = [
    ("OBJ-1", "Reducir pérdidas por fraude transaccional manteniendo la experiencia del cliente"),
    ("KR-1",  "Detectar ≥85% de fraudes con precisión ≥90% en producción al cierre del Q3-2026"),
    ("KR-2",  "Mantener tasa de falsos positivos <2% de transacciones totales"),
    ("KR-3",  "Latencia p99 del servicio de scoring <200ms"),
]

REQ_F = [
    ("REQ-F-001", "Scoring en Tiempo Real",
     "El sistema debe puntuar transacciones con etiqueta fraude/legítimo en <500ms",
     "KR-1, KR-3"),
    ("REQ-F-002", "API REST Autenticada",
     "Exponer endpoint POST /v1/score protegido con JWT",
     "KR-1"),
    ("REQ-F-003", "Ingesta de Transacciones",
     "Consumir eventos de Transaction Gateway vía Kafka topic fraud.raw",
     "KR-1"),
    ("REQ-F-004", "Feature Engineering en Línea",
     "Calcular features de velocidad, monto y geolocalización en el Feature Service",
     "KR-1"),
    ("REQ-F-005", "Registro de Predicciones",
     "Persistir cada score con timestamp, features y versión de modelo en PostgreSQL",
     "KR-1, KR-2"),
    ("REQ-F-006", "Explicabilidad SHAP",
     "Retornar los top-5 SHAP values para cada decisión de fraude",
     "KR-1"),
    ("REQ-F-007", "Gestión de Modelos",
     "Registrar y versionar modelos en MLflow con métricas F1, AUC y DP-ratio",
     "KR-1, KR-2"),
    ("REQ-F-008", "Dashboard de Monitoreo",
     "Mostrar KPIs en tiempo real: tasa de fraude, falsos positivos, latencia p99",
     "KR-2, KR-3"),
    ("REQ-F-009", "Motor de Reglas de Negocio",
     "Integrar con Automated Rules Engine para aplicar reglas pre-ML",
     "KR-2"),
    ("REQ-F-010", "Alertas Automáticas",
     "Enviar notificación vía webhook cuando score > umbral configurable",
     "KR-1"),
    ("REQ-F-011", "Retro-alimentación de Analistas",
     "Permitir a Fraud Analysts etiquetar manualmente transacciones para re-entrenamiento",
     "KR-1, KR-2"),
    ("REQ-F-012", "Auditoría de Decisiones",
     "Mantener log inmutable de todas las decisiones para cumplimiento regulatorio",
     "KR-1"),
]

REQ_NF = [
    ("REQ-NF-001", "Rendimiento",
     "Latencia p99 del endpoint /v1/score <200ms bajo carga de 1000 TPS",
     "KR-3"),
    ("REQ-NF-002", "Disponibilidad",
     "SLA de 99.9% (≤8.7h downtime/año) con health-check cada 30s",
     "KR-1"),
    ("REQ-NF-003", "Seguridad - Cifrado",
     "Todo tráfico externo sobre TLS 1.3; datos en reposo cifrados con AES-256",
     "KR-2"),
    ("REQ-NF-004", "Seguridad - Autenticación",
     "JWT firmados con RS256, expiración 15min, refresh token con rotación",
     "KR-2"),
    ("REQ-NF-005", "Mantenibilidad",
     "Cobertura de tests unitarios ≥80%; pipelines CI/CD con gate de calidad",
     "KR-1"),
    ("REQ-NF-006", "Fairness / Equidad",
     "Demographic Parity Ratio ≥0.80 entre grupos protegidos evaluado en cada release",
     "KR-2"),
    ("REQ-NF-007", "Explicabilidad",
     "Cada decisión devuelve top-5 SHAP values; tiempo de cálculo <50ms adicionales",
     "KR-1"),
    ("REQ-NF-008", "Escalabilidad",
     "Arquitectura stateless; autoescalado horizontal hasta 5000 TPS sin degradación",
     "KR-3"),
    ("REQ-NF-009", "Observabilidad",
     "Métricas Prometheus, trazas OpenTelemetry y logs estructurados JSON en ELK",
     "KR-3"),
    ("REQ-NF-010", "Recuperabilidad",
     "RTO ≤15min y RPO ≤5min con backups automatizados cada hora",
     "KR-1"),
]

# Requisito → Componente arquitectónico
REQ_TO_COMP = {
    "REQ-F-001": ("FastAPI Score Service", "Orquesta el flujo de scoring completo"),
    "REQ-F-002": ("FastAPI Score Service", "Implementa el endpoint POST /v1/score con JWT"),
    "REQ-F-003": ("Kafka Consumer", "Consume topic fraud.raw y enruta a Feature Service"),
    "REQ-F-004": ("Feature Service (Redis)", "Calcula y cachea features en tiempo real"),
    "REQ-F-005": ("Prediction Log DB (PostgreSQL)", "Persiste scores, features y metadatos"),
    "REQ-F-006": ("Model Inference Service", "Ejecuta SHAP explainer junto al modelo"),
    "REQ-F-007": ("MLflow Model Registry", "Versiona, registra y sirve modelos"),
    "REQ-F-008": ("Monitoring Dashboard", "Consume métricas de Prometheus/Grafana"),
    "REQ-F-009": ("Rules Engine Adapter", "Wrapper sobre Automated Rules Engine externo"),
    "REQ-F-010": ("Alert Service", "Publica eventos a webhook tras superar umbral"),
    "REQ-F-011": ("Feedback API", "Endpoint para etiquetado manual de analistas"),
    "REQ-F-012": ("Audit Log (Append-only)", "Almacena decisiones en tabla inmutable"),
    "REQ-NF-001": ("FastAPI Score Service + Infra", "Load balancer + autoescalado horizontal"),
    "REQ-NF-002": ("Kubernetes / Health Checks", "Liveness + readiness probes con HPA"),
    "REQ-NF-003": ("API Gateway / Ingress", "Termina TLS 1.3; cifrado at-rest en PG"),
    "REQ-NF-004": ("Auth Middleware", "JWT RS256 en FastAPI middleware global"),
    "REQ-NF-005": ("CI/CD Pipeline (GitHub Actions)", "Gate de cobertura ≥80% en PR"),
    "REQ-NF-006": ("Model Evaluation Module", "Computa DP-ratio en cada ciclo de eval"),
    "REQ-NF-007": ("Model Inference Service", "SHAP TreeExplainer integrado"),
    "REQ-NF-008": ("Kubernetes HPA", "Autoescala pods según CPU/RPS"),
    "REQ-NF-009": ("Observability Stack (OTel/ELK)", "Instrumentación de trazas y métricas"),
    "REQ-NF-010": ("Backup Service", "CronJob de backup PG + WAL shipping"),
}

# Requisito → Caso de prueba
REQ_TO_TEST = {
    "REQ-F-001": ("TC-F-001", "Unit", "Enviar transacción válida al endpoint; verificar respuesta con score en <500ms"),
    "REQ-F-002": ("TC-F-002", "Integration", "Llamar /v1/score sin JWT; esperar HTTP 401"),
    "REQ-F-003": ("TC-F-003", "Integration", "Publicar mensaje en Kafka fraud.raw; verificar que Feature Service lo consume"),
    "REQ-F-004": ("TC-F-004", "Unit", "Calcular features de velocidad para TXN de prueba; verificar valores esperados"),
    "REQ-F-005": ("TC-F-005", "Integration", "Realizar score; consultar PG y verificar registro persistido con todos los campos"),
    "REQ-F-006": ("TC-F-006", "Unit", "Ejecutar SHAP sobre transacción de prueba; verificar que response incluye 5 features"),
    "REQ-F-007": ("TC-F-007", "E2E", "Registrar modelo en MLflow; verificar metadata, métricas F1 y DP-ratio"),
    "REQ-F-008": ("TC-F-008", "E2E", "Ejecutar 1000 TXN de prueba; verificar KPIs actualizados en dashboard"),
    "REQ-F-009": ("TC-F-009", "Integration", "TXN que viola regla de negocio; verificar que Rules Engine bloquea antes del ML"),
    "REQ-F-010": ("TC-F-010", "Integration", "Score > umbral; verificar webhook recibe payload en <2s"),
    "REQ-F-011": ("TC-F-011", "Unit", "Analista etiqueta TXN como fraude; verificar registro en tabla de feedback"),
    "REQ-F-012": ("TC-F-012", "Integration", "Intentar UPDATE en audit_log; verificar que BD retorna error de permiso"),
    "REQ-NF-001": ("TC-NF-001", "Performance", "Load test 1000 TPS durante 5min con k6; verificar p99 <200ms"),
    "REQ-NF-002": ("TC-NF-002", "Chaos", "Matar pod Score Service; verificar que k8s recupera en <15s"),
    "REQ-NF-003": ("TC-NF-003", "Security", "Escanear con SSL Labs; verificar TLS 1.3 y no TLS <1.2"),
    "REQ-NF-004": ("TC-NF-004", "Security", "Enviar JWT expirado; esperar HTTP 401 con mensaje adecuado"),
    "REQ-NF-005": ("TC-NF-005", "CI Gate", "PR fallida si cobertura de pytest <80%"),
    "REQ-NF-006": ("TC-NF-006", "Model Eval", "Evaluar modelo en dataset hold-out; verificar DP-ratio ≥0.80"),
    "REQ-NF-007": ("TC-NF-007", "Unit", "Cronometrar cálculo SHAP en 1000 TXN; verificar overhead <50ms p95"),
    "REQ-NF-008": ("TC-NF-008", "Performance", "Escalar a 5000 TPS; verificar latencia p99 no supera 300ms"),
    "REQ-NF-009": ("TC-NF-009", "Observability", "Generar 100 TXN; verificar trazas en Jaeger y métricas en Prometheus"),
    "REQ-NF-010": ("TC-NF-010", "DR", "Eliminar BD; restaurar desde backup; verificar RPO ≤5min y RTO ≤15min"),
}


# ── Generación del Excel ──────────────────────────────────────────

def generar_excel():
    wb = openpyxl.Workbook()

    # ── Hoja 1: OKR → Requisito ───────────────────────────────────
    ws1 = wb.active
    ws1.title = "OKR-a-Requisito"
    ws1.row_dimensions[1].height = 40

    headers1 = ["OKR ID", "Descripción OKR", "REQ ID", "Título Requisito",
                "Tipo", "Descripción Requisito"]
    for col, h in enumerate(headers1, start=1):
        cell = ws1.cell(row=1, column=col, value=h)
        _style_header(cell, COLOR_HEADER, 10)

    row = 2
    okr_map = {o[0]: o[1] for o in OKRs}

    # Construir índice inverso: OKR_ID → lista de REQs
    okr_to_reqs: dict[str, list] = {}
    for rid, rtitle, rdesc, rokrs in REQ_F:
        for okr in [o.strip() for o in rokrs.split(",")]:
            okr_to_reqs.setdefault(okr, []).append((rid, rtitle, rdesc, "Funcional"))
    for rid, rtitle, rdesc, rokrs in REQ_NF:
        for okr in [o.strip() for o in rokrs.split(",")]:
            okr_to_reqs.setdefault(okr, []).append((rid, rtitle, rdesc, "No Funcional"))

    for okr_id, okr_desc in OKRs:
        reqs = okr_to_reqs.get(okr_id, [])
        if not reqs:
            c1 = ws1.cell(row=row, column=1, value=okr_id)
            c2 = ws1.cell(row=row, column=2, value=okr_desc)
            for c in [c1, c2]:
                _style_cell(c, COLOR_LIGHT, bold=True)
            for col in range(3, 7):
                _style_cell(ws1.cell(row=row, column=col), COLOR_LIGHT)
            row += 1
        else:
            for i, (rid, rtitle, rdesc, rtype) in enumerate(reqs):
                bg = COLOR_LIGHT if row % 2 == 0 else COLOR_ALT
                c1 = ws1.cell(row=row, column=1,
                              value=okr_id if i == 0 else "")
                c2 = ws1.cell(row=row, column=2,
                              value=okr_desc if i == 0 else "")
                c3 = ws1.cell(row=row, column=3, value=rid)
                c4 = ws1.cell(row=row, column=4, value=rtitle)
                c5 = ws1.cell(row=row, column=5, value=rtype)
                c6 = ws1.cell(row=row, column=6, value=rdesc)
                for c in [c1, c2]:
                    _style_cell(c, COLOR_LIGHT, bold=(i == 0))
                for c in [c3, c4, c5, c6]:
                    _style_cell(c, bg)
                row += 1

    _set_col_widths(ws1, [12, 55, 14, 35, 15, 60])

    # ── Hoja 2: Requisito → Componente ───────────────────────────
    ws2 = wb.create_sheet("Requisito-a-Componente")
    ws2.row_dimensions[1].height = 40

    headers2 = ["REQ ID", "Título", "Tipo", "Componente Arquitectónico",
                "Responsabilidad", "OKR Asociado"]
    for col, h in enumerate(headers2, start=1):
        cell = ws2.cell(row=1, column=col, value=h)
        _style_header(cell, COLOR_HEADER, 10)

    row = 2
    all_reqs = [(r[0], r[1], "Funcional", r[3]) for r in REQ_F] + \
               [(r[0], r[1], "No Funcional", r[3]) for r in REQ_NF]
    for rid, rtitle, rtype, rokrs in all_reqs:
        comp, resp = REQ_TO_COMP.get(rid, ("—", "—"))
        bg = COLOR_LIGHT if row % 2 == 0 else COLOR_ALT
        for col, val in enumerate([rid, rtitle, rtype, comp, resp, rokrs], start=1):
            c = ws2.cell(row=row, column=col, value=val)
            _style_cell(c, bg)
        row += 1

    _set_col_widths(ws2, [14, 35, 15, 35, 55, 20])

    # ── Hoja 3: Requisito → Prueba ────────────────────────────────
    ws3 = wb.create_sheet("Requisito-a-Prueba")
    ws3.row_dimensions[1].height = 40

    headers3 = ["REQ ID", "Título Requisito", "Tipo REQ",
                "TC ID", "Tipo Prueba", "Descripción del Caso de Prueba",
                "OKR Impactado"]
    for col, h in enumerate(headers3, start=1):
        cell = ws3.cell(row=1, column=col, value=h)
        _style_header(cell, COLOR_HEADER, 10)

    row = 2
    for rid, rtitle, rtype, rokrs in all_reqs:
        tc_id, tc_tipo, tc_desc = REQ_TO_TEST.get(rid, ("—", "—", "—"))
        bg = COLOR_LIGHT if row % 2 == 0 else COLOR_ALT
        for col, val in enumerate([rid, rtitle, rtype, tc_id, tc_tipo, tc_desc, rokrs],
                                  start=1):
            c = ws3.cell(row=row, column=col, value=val)
            _style_cell(c, bg)
        row += 1

    _set_col_widths(ws3, [14, 35, 15, 12, 14, 65, 20])

    # ── Guardar ───────────────────────────────────────────────────
    out_dir = os.path.join(os.path.dirname(__file__), "..", "docs")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "trazabilidad.xlsx")
    wb.save(out_path)
    print(f"✅ Matriz de trazabilidad guardada en: {os.path.abspath(out_path)}")


if __name__ == "__main__":
    generar_excel()
