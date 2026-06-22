"""
src/stakeholders_matrix.py
--------------------------
Genera la Matriz de Mendelow (Poder vs Interés) para el proyecto
de Detección de Fraude Transaccional.
Guarda el resultado en docs/stakeholders.png
"""

import os
import matplotlib
matplotlib.use("Agg")  # Backend sin ventana (headless)
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

# ── Definición de stakeholders ────────────────────────────────────
# (nombre, poder 1-10, interés 1-10)
STAKEHOLDERS = [
    # (nombre,                  poder, interés)
    ("Chief Risk Officer",       9,     9),
    ("Head of Fraud",            8,     10),
    ("Fraud Analysts",           5,     10),
    ("Data Science Lead",        7,     9),
    ("ML Engineers",             5,     9),
    ("Regulador Financiero",     9,     7),
    ("Clientes Finales",         3,     7),
    ("Comercios Afiliados",      4,     6),
]

# Cuadrantes Mendelow
# Alto Poder / Alto Interés  → Gestionar de Cerca (rojo)
# Alto Poder / Bajo Interés  → Mantener Satisfecho (naranja)
# Bajo Poder / Alto Interés  → Mantener Informado (azul)
# Bajo Poder / Bajo Interés  → Monitorear (gris)

def clasificar(poder: float, interes: float) -> tuple[str, str]:
    """Retorna (cuadrante, color) según la clasificación Mendelow."""
    umbral = 5.5
    if poder >= umbral and interes >= umbral:
        return "Gestionar de Cerca", "#E74C3C"
    elif poder >= umbral and interes < umbral:
        return "Mantener Satisfecho", "#E67E22"
    elif poder < umbral and interes >= umbral:
        return "Mantener Informado", "#2E86C1"
    else:
        return "Monitorear", "#7F8C8D"


def generar_matriz():
    fig, ax = plt.subplots(figsize=(12, 9))

    # Fondo de cuadrantes
    ax.axhspan(5.5, 10.5, xmin=0.5, xmax=1.0,
               facecolor="#FADBD8", alpha=0.5, zorder=0)  # Alto/Alto - rojo suave
    ax.axhspan(5.5, 10.5, xmin=0.0, xmax=0.5,
               facecolor="#FDEBD0", alpha=0.5, zorder=0)  # Alto/Bajo - naranja suave
    ax.axhspan(0.5, 5.5, xmin=0.5, xmax=1.0,
               facecolor="#D6EAF8", alpha=0.5, zorder=0)  # Bajo/Alto - azul suave
    ax.axhspan(0.5, 5.5, xmin=0.0, xmax=0.5,
               facecolor="#F2F3F4", alpha=0.5, zorder=0)  # Bajo/Bajo - gris suave

    # Etiquetas de cuadrantes
    quad_labels = [
        (8.0, 2.5, "MANTENER\nSATISFECHO", "#E67E22"),
        (8.0, 8.0, "GESTIONAR\nDE CERCA",  "#E74C3C"),
        (2.5, 2.5, "MONITOREAR",           "#7F8C8D"),
        (2.5, 8.0, "MANTENER\nINFORMADO",  "#2E86C1"),
    ]
    for px, iy, texto, color in quad_labels:
        ax.text(iy, px, texto, fontsize=9, color=color, fontweight="bold",
                ha="center", va="center", alpha=0.4,
                bbox=dict(boxstyle="round,pad=0.3", facecolor="white", alpha=0.6))

    # Líneas divisorias
    ax.axhline(y=5.5, color="gray", linewidth=1.2, linestyle="--", alpha=0.6)
    ax.axvline(x=5.5, color="gray", linewidth=1.2, linestyle="--", alpha=0.6)

    # Scatter de stakeholders
    for nombre, poder, interes in STAKEHOLDERS:
        _, color = clasificar(poder, interes)
        ax.scatter(interes, poder, s=300, color=color, zorder=5,
                   edgecolors="white", linewidths=1.5)
        # Ajuste de offset para evitar solapamiento
        offset_x = 0.2
        offset_y = 0.25
        ax.annotate(
            nombre,
            xy=(interes, poder),
            xytext=(interes + offset_x, poder + offset_y),
            fontsize=9,
            color="#2C3E50",
            bbox=dict(boxstyle="round,pad=0.25", facecolor="white",
                      edgecolor=color, alpha=0.85, linewidth=1.2),
            arrowprops=dict(arrowstyle="-", color=color, lw=0.8),
            zorder=6,
        )

    # Leyenda
    leyenda = [
        mpatches.Patch(color="#E74C3C", label="Gestionar de Cerca (Alto P / Alto I)"),
        mpatches.Patch(color="#E67E22", label="Mantener Satisfecho (Alto P / Bajo I)"),
        mpatches.Patch(color="#2E86C1", label="Mantener Informado (Bajo P / Alto I)"),
        mpatches.Patch(color="#7F8C8D", label="Monitorear (Bajo P / Bajo I)"),
    ]
    ax.legend(handles=leyenda, loc="lower right", fontsize=8.5,
              framealpha=0.9, edgecolor="gray")

    # Ejes y títulos
    ax.set_xlim(0.5, 10.5)
    ax.set_ylim(0.5, 10.5)
    ax.set_xlabel("Nivel de Interés →", fontsize=12, fontweight="bold", color="#2C3E50")
    ax.set_ylabel("Nivel de Poder →", fontsize=12, fontweight="bold", color="#2C3E50")
    ax.set_title(
        "Matriz de Mendelow — Stakeholders\nProyecto: Detección de Fraude Transaccional",
        fontsize=14, fontweight="bold", color="#1A252F", pad=15
    )
    ax.set_xticks(range(1, 11))
    ax.set_yticks(range(1, 11))
    ax.grid(True, linestyle=":", alpha=0.3)

    plt.tight_layout()

    # Guardar
    out_dir = os.path.join(os.path.dirname(__file__), "..", "docs")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "stakeholders.png")
    plt.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"✅ Matriz guardada en: {os.path.abspath(out_path)}")


if __name__ == "__main__":
    generar_matriz()
