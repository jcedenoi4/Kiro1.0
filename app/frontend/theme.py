"""
frontend/theme.py
-----------------
Sistema de diseño centralizado para VinoTech.
Paleta: Blanco / Slate / Celeste-Acero  —  sin emojis, profesional.
"""

from nicegui import ui


# ── Paleta de colores ────────────────────────────────────────────────
COLORS = {
    "primary":       "#1E3A5F",   # Azul marino profundo
    "primary_light": "#2B5286",   # Azul marino medio
    "accent":        "#4A9EBF",   # Celeste acero
    "accent_light":  "#D6EEF8",   # Celeste muy suave
    "surface":       "#F7F9FC",   # Gris blanco
    "white":         "#FFFFFF",
    "border":        "#DDE3EC",
    "text_primary":  "#1A2535",
    "text_secondary":"#5A6A80",
    "text_muted":    "#8FA0B5",
    "success":       "#2E7D62",
    "success_light": "#D4EDDF",
    "warning":       "#A05C00",
    "warning_light": "#FFF0D6",
    "danger":        "#C0392B",
    "danger_light":  "#FDECEC",
    "sidebar_width": "240px",
}


GLOBAL_CSS = f"""
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,300;0,9..40,400;0,9..40,500;0,9..40,600;0,9..40,700;1,9..40,300&family=DM+Mono:wght@400;500&display=swap');

*, *::before, *::after {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
}}

html, body {{
    font-family: 'DM Sans', sans-serif;
    background-color: {COLORS['surface']};
    color: {COLORS['text_primary']};
    font-size: 14px;
    line-height: 1.6;
    height: 100%;
}}

/* ── Sidebar ── */
.vt-sidebar {{
    width: {COLORS['sidebar_width']};
    height: 100vh;
    background: {COLORS['primary']};
    display: flex;
    flex-direction: column;
    position: fixed;
    left: 0;
    top: 0;
    z-index: 100;
    transition: transform 0.28s cubic-bezier(.4,0,.2,1), width 0.28s;
    overflow-x: hidden;
    overflow-y: auto;
}}

.vt-sidebar.collapsed {{
    width: 64px;
}}

.vt-sidebar-logo {{
    padding: 24px 20px 20px;
    border-bottom: 1px solid rgba(255,255,255,0.1);
    display: flex;
    align-items: center;
    gap: 12px;
}}

.vt-logo-mark {{
    width: 36px;
    height: 36px;
    background: {COLORS['accent']};
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}}

.vt-logo-mark svg {{
    width: 20px;
    height: 20px;
    fill: white;
}}

.vt-logo-text {{
    color: white;
    font-size: 17px;
    font-weight: 700;
    letter-spacing: -0.3px;
    white-space: nowrap;
    opacity: 1;
    transition: opacity 0.2s;
}}

.vt-logo-sub {{
    color: rgba(255,255,255,0.45);
    font-size: 10px;
    font-weight: 400;
    letter-spacing: 1.2px;
    text-transform: uppercase;
    white-space: nowrap;
}}

.collapsed .vt-logo-text,
.collapsed .vt-logo-sub {{
    opacity: 0;
    pointer-events: none;
}}

/* Nav items */
.vt-nav {{
    padding: 16px 0;
    flex: 1;
    overflow-y: auto;
    overflow-x: hidden;
    scrollbar-width: thin;
    scrollbar-color: rgba(255,255,255,0.15) transparent;
}}

.vt-nav::-webkit-scrollbar {{
    width: 4px;
}}

.vt-nav::-webkit-scrollbar-track {{
    background: transparent;
}}

.vt-nav::-webkit-scrollbar-thumb {{
    background: rgba(255,255,255,0.15);
    border-radius: 4px;
}}

.vt-nav::-webkit-scrollbar-thumb:hover {{
    background: rgba(255,255,255,0.3);
}}

.vt-nav-section {{
    padding: 8px 16px 4px;
    color: rgba(255,255,255,0.3);
    font-size: 10px;
    font-weight: 600;
    letter-spacing: 1.4px;
    text-transform: uppercase;
    white-space: nowrap;
    overflow: hidden;
    transition: opacity 0.2s;
}}

.collapsed .vt-nav-section {{
    opacity: 0;
}}

.vt-nav-item {{
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 10px 20px;
    color: rgba(255,255,255,0.65);
    cursor: pointer;
    transition: background 0.18s, color 0.18s;
    text-decoration: none;
    white-space: nowrap;
    border-left: 3px solid transparent;
    font-size: 13.5px;
    font-weight: 400;
}}

.vt-nav-item:hover {{
    background: rgba(255,255,255,0.07);
    color: white;
}}

.vt-nav-item.active {{
    background: rgba(74,158,191,0.18);
    color: white;
    border-left-color: {COLORS['accent']};
    font-weight: 500;
}}

.vt-nav-icon {{
    width: 18px;
    height: 18px;
    flex-shrink: 0;
    opacity: 0.75;
}}

.vt-nav-item.active .vt-nav-icon {{
    opacity: 1;
}}

.vt-nav-label {{
    transition: opacity 0.2s;
}}

.collapsed .vt-nav-label {{
    opacity: 0;
    pointer-events: none;
}}

/* User footer */
.vt-sidebar-footer {{
    padding: 16px 20px;
    border-top: 1px solid rgba(255,255,255,0.1);
    display: flex;
    align-items: center;
    gap: 10px;
}}

.vt-avatar {{
    width: 32px;
    height: 32px;
    border-radius: 50%;
    background: {COLORS['accent']};
    display: flex;
    align-items: center;
    justify-content: center;
    color: white;
    font-size: 13px;
    font-weight: 600;
    flex-shrink: 0;
}}

.vt-user-info {{
    flex: 1;
    min-width: 0;
    transition: opacity 0.2s;
}}

.vt-user-name {{
    color: white;
    font-size: 13px;
    font-weight: 500;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}}

.vt-user-role {{
    color: rgba(255,255,255,0.4);
    font-size: 11px;
}}

.collapsed .vt-user-info {{
    opacity: 0;
    pointer-events: none;
}}

/* ── Topbar ── */
.vt-topbar {{
    height: 60px;
    background: {COLORS['white']};
    border-bottom: 1px solid {COLORS['border']};
    display: flex;
    align-items: center;
    padding: 0 28px;
    gap: 16px;
    position: fixed;
    top: 0;
    right: 0;
    z-index: 90;
    transition: left 0.28s;
}}

.vt-topbar-left {{
    flex: 1;
    display: flex;
    align-items: center;
    gap: 12px;
}}

.vt-page-title {{
    font-size: 15px;
    font-weight: 600;
    color: {COLORS['text_primary']};
}}

.vt-breadcrumb {{
    font-size: 12px;
    color: {COLORS['text_muted']};
}}

/* ── Main content ── */
.vt-main {{
    padding: 80px 32px 40px;
    transition: margin-left 0.28s;
    min-height: 100vh;
}}

/* ── Cards ── */
.vt-card {{
    background: {COLORS['white']};
    border: 1px solid {COLORS['border']};
    border-radius: 12px;
    padding: 24px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04);
}}

.vt-stat-card {{
    background: {COLORS['white']};
    border: 1px solid {COLORS['border']};
    border-radius: 12px;
    padding: 20px 24px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    min-width: 180px;
    transition: box-shadow 0.2s, transform 0.2s;
}}

.vt-stat-card:hover {{
    box-shadow: 0 4px 16px rgba(0,0,0,0.09);
    transform: translateY(-1px);
}}

.vt-stat-label {{
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.8px;
    text-transform: uppercase;
    color: {COLORS['text_muted']};
    margin-bottom: 8px;
}}

.vt-stat-value {{
    font-size: 28px;
    font-weight: 700;
    color: {COLORS['text_primary']};
    line-height: 1;
}}

.vt-stat-sub {{
    font-size: 12px;
    color: {COLORS['text_muted']};
    margin-top: 4px;
}}

.vt-stat-icon {{
    width: 40px;
    height: 40px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 12px;
}}

/* ── Buttons ── */
.vt-btn {{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 9px 18px;
    border-radius: 8px;
    font-size: 13.5px;
    font-weight: 500;
    cursor: pointer;
    border: none;
    transition: all 0.18s;
    font-family: 'DM Sans', sans-serif;
    line-height: 1;
    white-space: nowrap;
}}

.vt-btn-primary {{
    background: {COLORS['primary']};
    color: white;
}}

.vt-btn-primary:hover {{
    background: {COLORS['primary_light']};
    box-shadow: 0 4px 12px rgba(30,58,95,0.25);
}}

.vt-btn-accent {{
    background: {COLORS['accent']};
    color: white;
}}

.vt-btn-accent:hover {{
    background: #3A8EAF;
    box-shadow: 0 4px 12px rgba(74,158,191,0.3);
}}

.vt-btn-ghost {{
    background: transparent;
    color: {COLORS['text_secondary']};
    border: 1px solid {COLORS['border']};
}}

.vt-btn-ghost:hover {{
    background: {COLORS['surface']};
    border-color: #BBC8D8;
}}

.vt-btn-danger {{
    background: {COLORS['danger']};
    color: white;
}}

.vt-btn-danger:hover {{
    background: #A93226;
}}

.vt-btn-success {{
    background: {COLORS['success']};
    color: white;
}}

.vt-btn-success:hover {{
    background: #256652;
}}

/* ── Section header ── */
.vt-section-title {{
    font-size: 20px;
    font-weight: 700;
    color: {COLORS['text_primary']};
    margin-bottom: 4px;
}}

.vt-section-sub {{
    font-size: 13px;
    color: {COLORS['text_muted']};
    margin-bottom: 24px;
}}

/* ── Badge ── */
.vt-badge {{
    display: inline-flex;
    align-items: center;
    padding: 3px 10px;
    border-radius: 100px;
    font-size: 11.5px;
    font-weight: 500;
}}

.vt-badge-blue {{ background: {COLORS['accent_light']}; color: {COLORS['primary']}; }}
.vt-badge-green {{ background: {COLORS['success_light']}; color: {COLORS['success']}; }}
.vt-badge-red {{ background: {COLORS['danger_light']}; color: {COLORS['danger']}; }}
.vt-badge-amber {{ background: {COLORS['warning_light']}; color: {COLORS['warning']}; }}

/* ── Inputs ── */
.vt-input {{
    width: 100%;
    padding: 9px 14px;
    border: 1px solid {COLORS['border']};
    border-radius: 8px;
    font-size: 13.5px;
    font-family: 'DM Sans', sans-serif;
    color: {COLORS['text_primary']};
    background: {COLORS['white']};
    transition: border-color 0.18s, box-shadow 0.18s;
    outline: none;
}}

.vt-input:focus {{
    border-color: {COLORS['accent']};
    box-shadow: 0 0 0 3px rgba(74,158,191,0.15);
}}

/* ── Table ── */
.vt-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 13px;
}}

.vt-table thead tr {{
    border-bottom: 2px solid {COLORS['border']};
}}

.vt-table thead th {{
    padding: 10px 16px;
    text-align: left;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.7px;
    text-transform: uppercase;
    color: {COLORS['text_muted']};
}}

.vt-table tbody tr {{
    border-bottom: 1px solid {COLORS['border']};
    transition: background 0.15s;
}}

.vt-table tbody tr:hover {{
    background: {COLORS['surface']};
}}

.vt-table tbody td {{
    padding: 10px 16px;
    color: {COLORS['text_primary']};
}}

/* ── Toggle hamburger ── */
.vt-hamburger {{
    width: 36px;
    height: 36px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    gap: 5px;
    cursor: pointer;
    border-radius: 8px;
    border: 1px solid {COLORS['border']};
    background: transparent;
    transition: background 0.18s;
    flex-shrink: 0;
}}

.vt-hamburger:hover {{
    background: {COLORS['surface']};
}}

.vt-hamburger-bar {{
    width: 18px;
    height: 2px;
    background: {COLORS['text_secondary']};
    border-radius: 2px;
    transition: all 0.2s;
}}

/* ── Log terminal ── */
.vt-terminal {{
    background: #0F172A;
    border-radius: 10px;
    padding: 16px 20px;
    font-family: 'DM Mono', monospace;
    font-size: 12.5px;
    color: #94A3B8;
    min-height: 220px;
    max-height: 380px;
    overflow-y: auto;
    line-height: 1.7;
    border: 1px solid #1E293B;
}}

.vt-terminal .ok {{ color: #4ADE80; }}
.vt-terminal .err {{ color: #F87171; }}
.vt-terminal .info {{ color: #60A5FA; }}
.vt-terminal .warn {{ color: #FBBF24; }}

/* ── Pipeline steps ── */
.vt-step-card {{
    background: white;
    border: 1px solid {COLORS['border']};
    border-radius: 12px;
    padding: 20px 24px;
    display: flex;
    flex-direction: column;
    gap: 12px;
    min-width: 200px;
}}

.vt-step-number {{
    width: 32px;
    height: 32px;
    border-radius: 50%;
    background: {COLORS['accent_light']};
    color: {COLORS['primary']};
    font-size: 13px;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
}}

.vt-step-name {{
    font-size: 14px;
    font-weight: 600;
    color: {COLORS['text_primary']};
}}

.vt-step-desc {{
    font-size: 12px;
    color: {COLORS['text_muted']};
}}

/* ── Divider ── */
.vt-divider {{
    border: none;
    border-top: 1px solid {COLORS['border']};
    margin: 20px 0;
}}

/* ── Status dot ── */
.vt-dot {{
    width: 8px;
    height: 8px;
    border-radius: 50%;
    display: inline-block;
    flex-shrink: 0;
}}

.vt-dot-green {{ background: #22C55E; box-shadow: 0 0 0 2px rgba(34,197,94,0.2); }}
.vt-dot-red   {{ background: #EF4444; box-shadow: 0 0 0 2px rgba(239,68,68,0.2); }}
.vt-dot-amber {{ background: #F59E0B; box-shadow: 0 0 0 2px rgba(245,158,11,0.2); }}

/* ── Select / Dropdown ── */
.vt-select {{
    padding: 9px 14px;
    border: 1px solid {COLORS['border']};
    border-radius: 8px;
    font-size: 13.5px;
    font-family: 'DM Sans', sans-serif;
    color: {COLORS['text_primary']};
    background: {COLORS['white']};
    cursor: pointer;
    outline: none;
    appearance: none;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 24 24' fill='none' stroke='%235A6A80' stroke-width='2'%3E%3Cpolyline points='6 9 12 15 18 9'%3E%3C/polyline%3E%3C/svg%3E");
    background-repeat: no-repeat;
    background-position: right 12px center;
    padding-right: 36px;
    min-width: 200px;
}}

.vt-select:focus {{
    border-color: {COLORS['accent']};
    box-shadow: 0 0 0 3px rgba(74,158,191,0.15);
}}

/* ── Notification/toast ── */
.vt-toast {{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 10px 16px;
    border-radius: 8px;
    font-size: 13px;
    font-weight: 500;
}}

.vt-toast-success {{ background: {COLORS['success_light']}; color: {COLORS['success']}; border: 1px solid #B7DDD1; }}
.vt-toast-error   {{ background: {COLORS['danger_light']};  color: {COLORS['danger']};  border: 1px solid #F5BDB8; }}
.vt-toast-info    {{ background: {COLORS['accent_light']};  color: {COLORS['primary']}; border: 1px solid #B6DFF0; }}

/* ── Responsive ── */
@media (max-width: 768px) {{
    .vt-sidebar {{
        transform: translateX(-100%);
    }}
    .vt-sidebar.mobile-open {{
        transform: translateX(0);
    }}
    .vt-topbar {{
        left: 0 !important;
    }}
    .vt-main {{
        margin-left: 0 !important;
    }}
}}


/* ── Fix: Responsive page headings ── */
h1 {{
    font-size: clamp(16px, 2.5vw, 22px) !important;
    line-height: 1.3 !important;
}}
.q-page h1, .nicegui-content h1 {{
    font-size: clamp(16px, 2.5vw, 22px) !important;
}}

/* ── Fix: Topbar left uses CSS var synced with sidebar ── */
:root {{
    --sidebar-w: 240px;
}}
.vt-topbar {{
    left: var(--sidebar-w) !important;
}}
.vt-main {{
    margin-left: var(--sidebar-w) !important;
}}

/* ── Fix: Plotly charts respect card width ── */
.vt-card .plotly, .vt-card .js-plotly-plot,
.vt-card > div > .js-plotly-plot {{
    width: 100% !important;
    max-width: 100% !important;
}}
.js-plotly-plot .plot-container {{
    width: 100% !important;
}}
.plotly > div {{
    width: 100% !important;
}}

/* ── Fix: Smooth scroll + section breathing ── */
html {{
    scroll-behavior: smooth;
}}

/* ── Fix: Contenido principal ocupa todo el ancho ── */
#vt-main > div, #vt-main > .nicegui-column, #vt-main > .nicegui-row {{
    width: 100% !important;
    max-width: 100% !important;
    box-sizing: border-box;
}}

/* ── Fix: KPI card grid layout ── */
.vt-kpi-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
    gap: 16px;
    margin-bottom: 28px;
}}
.vt-stat-card {{
    display: grid;
    grid-template-rows: auto auto auto;
    align-items: start;
    min-width: 0;
}}
.vt-stat-icon {{
    width: 40px !important;
    height: 40px !important;
    min-width: 40px !important;
    min-height: 40px !important;
    border-radius: 10px;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    margin-bottom: 12px;
}}
.vt-stat-icon svg {{
    width: 20px !important;
    height: 20px !important;
    flex-shrink: 0;
}}
.vt-stat-value {{
    font-size: clamp(20px, 2vw, 28px);
    font-weight: 700;
    line-height: 1.1;
}}

/* ── Nav group with submenu ── */
.vt-nav-group {{
    display: flex;
    flex-direction: column;
}}

.vt-nav-toggle {{
    cursor: pointer;
    user-select: none;
    justify-content: flex-start;
}}

.vt-nav-toggle .vt-chevron {{
    margin-left: auto;
    transition: transform 0.25s cubic-bezier(.4,0,.2,1);
    opacity: 0.5;
}}

.vt-nav-group.open .vt-nav-toggle .vt-chevron {{
    transform: rotate(180deg);
    opacity: 0.9;
}}

.vt-subnav {{
    overflow: hidden;
    max-height: 0;
    transition: max-height 0.3s cubic-bezier(.4,0,.2,1);
}}

.vt-nav-group.open .vt-subnav {{
    max-height: 500px;
}}

.vt-subnav-item {{
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 7px 20px 7px 48px;
    color: rgba(255,255,255,0.5);
    cursor: pointer;
    text-decoration: none;
    font-size: 12.5px;
    font-weight: 400;
    transition: background 0.15s, color 0.15s;
    white-space: nowrap;
    border-left: 3px solid transparent;
}}

.vt-subnav-item:hover {{
    background: rgba(255,255,255,0.06);
    color: rgba(255,255,255,0.85);
}}

.vt-subnav-item.active {{
    background: rgba(74,158,191,0.14);
    color: white;
    border-left-color: {COLORS['accent']};
    font-weight: 500;
}}

.vt-subnav-dot {{
    width: 5px;
    height: 5px;
    border-radius: 50%;
    background: rgba(255,255,255,0.3);
    flex-shrink: 0;
    transition: background 0.15s;
}}

.vt-subnav-item.active .vt-subnav-dot,
.vt-subnav-item:hover .vt-subnav-dot {{
    background: {COLORS['accent']};
}}

.collapsed .vt-subnav {{
    display: none;
}}

.collapsed .vt-nav-toggle .vt-chevron {{
    display: none;
}}

/* ── Sidebar colapsado: íconos visibles y centrados ── */
.collapsed .vt-logo-text,
.collapsed .vt-logo-sub,
.collapsed .vt-nav-label,
.collapsed .vt-nav-section,
.collapsed .vt-user-info {{
    display: none !important;
}}

.collapsed .vt-sidebar-logo {{
    justify-content: center;
    padding: 24px 0 20px;
}}

.collapsed .vt-nav-item,
.collapsed .vt-nav-toggle {{
    justify-content: center;
    padding: 12px 0;
    gap: 0;
}}

.collapsed .vt-sidebar-footer {{
    justify-content: center;
    padding: 16px 0;
}}

/* ── Topbar y main via CSS var ── */
.vt-topbar {{
    left: var(--sidebar-w) !important;
    transition: left 0.28s;
}}

#vt-main {{
    margin-left: var(--sidebar-w) !important;
    width: calc(100% - var(--sidebar-w)) !important;
    transition: margin-left 0.28s, width 0.28s;
}}

.modebar, .modebar-container {{
    display: none !important;
}}

/* Quasar overrides */
.q-btn {{ text-transform: none !important; border-radius: 8px !important; }}
.q-field__control, .q-field__control:before, .q-field__control:after {{ border-radius: 0px !important; }}
.q-field__control {{ border-radius: 0px !important; }}
.q-btn {{ border-radius: 0px !important; }}
.q-table {{ border-radius: 0px !important; overflow: hidden; }}
.q-table thead tr {{ background: {COLORS['surface']} !important; }}
.q-table thead th {{ 
    font-size: 11px !important; 
    font-weight: 600 !important;
    letter-spacing: 0.7px !important;
    text-transform: uppercase !important;
    color: {COLORS['text_muted']} !important;
}}
.q-table tbody td {{ color: {COLORS['text_primary']} !important; font-size: 13px !important; }}
.q-table__container {{ border: 1px solid {COLORS['border']} !important; border-radius: 0px !important; }}
.q-card {{ border-radius: 0px !important; border: 1px solid {COLORS['border']} !important; box-shadow: 0 1px 3px rgba(0,0,0,0.04) !important; }}
"""


# SVG Icons (inline, clean)
ICONS = {
    "grid": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/></svg>',
    "database": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/></svg>',
    "pipeline": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="5" cy="12" r="2"/><circle cx="19" cy="5" r="2"/><circle cx="19" cy="19" r="2"/><path d="M7 12h6m0-5h-2a2 2 0 0 0-2 2v6a2 2 0 0 0 2 2h2"/><line x1="17" y1="5" x2="13" y2="5"/><line x1="17" y1="19" x2="13" y2="19"/></svg>',
    "chart": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/><line x1="2" y1="20" x2="22" y2="20"/></svg>',
    "logout": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/></svg>',
    "wine": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M8 22h8"/><path d="M12 11v11"/><path d="M7 3h10l1 7a5 5 0 0 1-5 5h0a5 5 0 0 1-5-5z"/></svg>',
    "user": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>',
    "check": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg>',
    "x": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>',
    "settings": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>',
    "filter": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3"/></svg>',
    "refresh": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><polyline points="23 4 23 10 17 10"/><polyline points="1 20 1 14 7 14"/><path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"/></svg>',
    "play": '<svg viewBox="0 0 24 24" fill="currentColor"><polygon points="5 3 19 12 5 21 5 3"/></svg>',
    "plus": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>',
    "edit": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>',
    "trash": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/><path d="M10 11v6"/><path d="M14 11v6"/><path d="M9 6V4a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2"/></svg>',
}


def inject_styles():
    """Inyecta el CSS global de VinoTech en la página actual."""
    ui.add_head_html(f"<style>{GLOBAL_CSS}</style>")


def icon_html(name: str, size: int = 18, cls: str = "") -> str:
    """Retorna el SVG de un icono con tamaño y clase dados."""
    svg = ICONS.get(name, "")
    return f'<span class="vt-nav-icon {cls}" style="width:{size}px;height:{size}px;display:inline-flex;align-items:center;justify-content:center;">{svg}</span>'