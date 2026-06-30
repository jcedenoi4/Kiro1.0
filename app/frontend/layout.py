"""
frontend/layout.py
------------------
Layout compartido: Sidebar colapsable + Topbar para VinoTech.
"""

from nicegui import ui
from app.backend import auth
from app.backend import alertas as alrt
from app.frontend.theme import inject_styles, COLORS


NAV_ITEMS = [
    {
        "section": "Analítica",
        "roles": ["Admin", "Analista", "Viewer"],
        "items": [
            {"label": "Dashboard",          "path": "/dashboard",       "icon": "chart",    "roles": ["Admin", "Analista", "Viewer"]},
            {"label": "Rendimiento",        "path": "/analytics",       "icon": "grid",     "roles": ["Admin", "Analista", "Viewer"]},
            {"label": "Búsqueda Avanzada",  "path": "/busqueda",        "icon": "search",   "roles": ["Admin", "Analista", "Viewer"]},
            {"label": "Top Vinos",          "path": "/top-vinos",       "icon": "star",     "roles": ["Admin", "Analista", "Viewer"]},
            {"label": "Catadores",          "path": "/catadores",       "icon": "taster",   "roles": ["Admin", "Analista", "Viewer"]},
        ]
    },
    {
        "section": "Datos",
        "roles": ["Admin", "Analista"],
        "items": [
            {
                "label": "Catálogo",
                "path": "/crud",
                "icon": "database",
                "roles": ["Admin", "Analista"],
                "submenu": [
                    {"label": "Reseñas",          "table": "fact_reviews"},
                    {"label": "Países",            "table": "dim_pais"},
                    {"label": "Variedades de Uva", "table": "dim_variedad"},
                    {"label": "Bodegas",           "table": "dim_bodega"},
                    {"label": "Catadores",         "table": "dim_catador"},
                    {"label": "Provincias",        "table": "dim_provincia"},
                    {"label": "Regiones",          "table": "dim_region"},
                    {"label": "Designaciones",     "table": "dim_designation"},
                    {"label": "Rangos de Puntos",  "table": "dim_puntos"},
                    {"label": "Rangos de Precio",  "table": "dim_precio"},
                    {"label": "Vinos",             "table": "dim_vino"},
                ],
            },
            {"label": "Pipeline ELT",       "path": "/pipeline",        "icon": "pipeline", "roles": ["Admin"]},
            {"label": "Exportaciones",      "path": "/exportaciones",   "icon": "export",   "roles": ["Admin", "Analista"]},
        ]
    },
    {
        "section": "Administración",
        "roles": ["Admin", "Analista"],
        "items": [
            {"label": "Usuarios",           "path": "/admin/usuarios",  "icon": "users",    "roles": ["Admin"]},
            {"label": "Clientes",           "path": "/admin/clientes",  "icon": "clients",  "roles": ["Admin"]},
            {"label": "Reportes",           "path": "/reportes",        "icon": "reports",  "roles": ["Admin", "Analista"]},
            {"label": "Alertas",            "path": "/alertas",         "icon": "bell",     "roles": ["Admin", "Analista", "Viewer"]},
        ]
    },
    {
        "section": "Sistema",
        "roles": ["Admin"],
        "items": [
            {"label": "Configuración",      "path": "/config",          "icon": "settings", "roles": ["Admin"]},
        ]
    },
]

# Icon SVGs inline (subset used in nav)
_ICON_SVG = {
    "chart":    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" style="width:18px;height:18px"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/><line x1="2" y1="20" x2="22" y2="20"/></svg>',
    "grid":     '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" style="width:18px;height:18px"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/></svg>',
    "search":   '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" style="width:18px;height:18px"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>',
    "database": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" style="width:18px;height:18px"><ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/></svg>',
    "pipeline": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" style="width:18px;height:18px"><circle cx="5" cy="12" r="2"/><circle cx="19" cy="5" r="2"/><circle cx="19" cy="19" r="2"/><path d="M7 12h6m0-5h-2a2 2 0 0 0-2 2v6a2 2 0 0 0 2 2h2"/><line x1="17" y1="5" x2="13" y2="5"/><line x1="17" y1="19" x2="13" y2="19"/></svg>',
    "export":   '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" style="width:18px;height:18px"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>',
    "star":     '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" style="width:18px;height:18px"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>',
    "taster":   '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" style="width:18px;height:18px"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
    "users":    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" style="width:18px;height:18px"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
    "clients":  '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" style="width:18px;height:18px"><rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 7V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v2"/><line x1="12" y1="12" x2="12" y2="16"/><line x1="10" y1="14" x2="14" y2="14"/></svg>',
    "settings": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" style="width:18px;height:18px"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>',
    "logout":   '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" style="width:18px;height:18px"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/></svg>',
    "reports":  '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" style="width:18px;height:18px"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/><polyline points="10 9 9 9 8 9"/></svg>',
    "bell":     '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" style="width:18px;height:18px"><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.73 21a2 2 0 0 1-3.46 0"/></svg>',
}

# Page titles map
PAGE_TITLES = {
    "/dashboard":       ("Dashboard",           "Resumen general del sistema"),
    "/analytics":       ("Rendimiento",         "Análisis de variedades y puntuaciones"),
    "/busqueda":        ("Búsqueda Avanzada",   "Filtros avanzados y exportación"),
    "/top-vinos":       ("Top Vinos",           "Ranking y mejores vinos por puntuación"),
    "/catadores":       ("Análisis de Catadores","Perfil y rendimiento de cada taster"),
    "/crud":            ("Catálogo de Datos",   "Gestión de registros y dimensiones"),
    "/pipeline":        ("Pipeline ELT",        "Extracción, transformación y carga"),
    "/exportaciones":   ("Exportaciones",       "Exportar datos a CSV y Excel"),
    "/admin/usuarios":  ("Usuarios",            "Gestión de cuentas y roles"),
    "/admin/clientes":  ("Clientes",            "Gestión de clientes y suscripciones"),
    "/reportes":        ("Reportes",            "Generación de reportes PDF y CSV"),
    "/alertas":         ("Alertas",             "Alertas personalizadas sobre el dataset"),
    "/config":          ("Configuración",       "Parámetros del sistema"),
    "/perfil":          ("Mi Perfil",           "Editar tu información personal y contraseña"),
}


def build_layout(current_path: str):
    """
    Construye el sidebar + topbar y retorna el contenedor
    donde debe ir el contenido de la página.
    """
    inject_styles()
    usuario = auth.usuario_actual() or "Admin"
    rol      = auth.rol_actual()
    initials = usuario[:2].upper()

    title, _ = PAGE_TITLES.get(current_path, ("VinoTech", ""))
    try:
        alertas_vivas = alrt.get_resumen_alertas(
            auth.usuario_actual() if not auth.es_admin() else ""
        ).get("en_vivo", 0)
    except Exception:
        alertas_vivas = 0
    alerta_badge = ""
    if alertas_vivas:
        alerta_badge = (
            f'<a href="/alertas" style="display:inline-flex;align-items:center;gap:6px;'
            f'background:#FDEEEE;color:#C0392B;border:1px solid #F0BBBB;'
            f'border-radius:999px;padding:6px 12px;font-size:12px;font-weight:700;'
            f'text-decoration:none;">{_ICON_SVG["bell"]}<span>{alertas_vivas} alerta(s)</span></a>'
        )

    # ── Sidebar HTML (filtrado por rol) ──────────────────────────────
    nav_html = ""
    for group in NAV_ITEMS:
        # Filtrar items del grupo según el rol
        items_visibles = [
            item for item in group["items"]
            if rol in item.get("roles", ["Admin", "Analista", "Viewer"])
        ]
        if not items_visibles:
            continue  # Omitir sección completa si no hay ítems visibles

        nav_html += f'<div class="vt-nav-section">{group["section"]}</div>'
        for item in items_visibles:
            if "submenu" in item:
                # Item with expandable submenu
                active_cls = "active" if item["path"] == current_path else ""
                is_open = current_path == item["path"]
                open_cls = "open" if is_open else ""
                chevron_svg = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="width:14px;height:14px;transition:transform 0.25s;flex-shrink:0;" class="vt-chevron"><polyline points="6 9 12 15 18 9"/></svg>'
                submenu_items_html = ""
                for sub in item["submenu"]:
                    submenu_items_html += f"""
                    <a class="vt-subnav-item" href="{item['path']}?table={sub['table']}" data-table="{sub['table']}">
                        <span class="vt-subnav-dot"></span>
                        <span class="vt-nav-label">{sub['label']}</span>
                    </a>"""
                nav_html += f"""
                <div class="vt-nav-group {open_cls}" id="vt-group-catalogo">
                    <div class="vt-nav-item vt-nav-toggle {active_cls}" onclick="vtToggleGroup('vt-group-catalogo')">
                        {_ICON_SVG.get(item['icon'], '')}
                        <span class="vt-nav-label">{item['label']}</span>
                        {chevron_svg}
                    </div>
                    <div class="vt-subnav">
                        {submenu_items_html}
                    </div>
                </div>"""
            else:
                active_cls = "active" if item["path"] == current_path else ""
                nav_html += f"""
                <a class="vt-nav-item {active_cls}" href="{item['path']}">
                    {_ICON_SVG.get(item['icon'], '')}
                    <span class="vt-nav-label">{item['label']}</span>
                </a>"""

    # Add logout at bottom of nav
    nav_html += f"""
    <a class="vt-nav-item" href="#" id="vt-logout-btn" style="margin-top:auto;">
        {_ICON_SVG['logout']}
        <span class="vt-nav-label">Cerrar sesión</span>
    </a>"""

    sidebar_html = f"""
    <aside class="vt-sidebar" id="vt-sidebar">
        <div class="vt-sidebar-logo">
            <div class="vt-logo-mark">
                <svg viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="1.8" style="width:20px;height:20px">
                    <path d="M8 22h8"/><path d="M12 11v11"/>
                    <path d="M7 3h10l1 7a5 5 0 0 1-5 5h0a5 5 0 0 1-5-5z"/>
                </svg>
            </div>
            <div>
                <div class="vt-logo-text">VinoTech</div>
                <div class="vt-logo-sub">Wine Analytics</div>
            </div>
        </div>
        <nav class="vt-nav">
            {nav_html}
        </nav>
        <div class="vt-sidebar-footer">
            <a href="/perfil" style="display:flex;align-items:center;gap:12px;text-decoration:none;
               padding:4px 6px;border-radius:10px;transition:background 0.15s;"
               onmouseover="this.style.background='rgba(255,255,255,0.08)'"
               onmouseout="this.style.background='transparent'">
                <div class="vt-avatar">{initials}</div>
                <div class="vt-user-info">
                    <div class="vt-user-name">{auth.nombre_actual() or usuario.capitalize()}</div>
                    <div class="vt-user-role">{auth.rol_actual()}</div>
                </div>
                <svg viewBox="0 0 24 24" fill="none" stroke="rgba(255,255,255,0.4)" stroke-width="1.8"
                     style="width:14px;height:14px;margin-left:auto;flex-shrink:0;">
                    <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/>
                    <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/>
                </svg>
            </a>
        </div>
    </aside>"""

    topbar_html = f"""
    <header class="vt-topbar" id="vt-topbar" style="left:var(--sidebar-w,240px);">
        <div class="vt-topbar-left">
            <button class="vt-hamburger" id="vt-toggle" aria-label="Toggle sidebar" onclick="vtToggleSidebar()">
                <span class="vt-hamburger-bar"></span>
                <span class="vt-hamburger-bar"></span>
                <span class="vt-hamburger-bar"></span>
            </button>
            <div>
                <div class="vt-page-title">{title}</div>
                <div class="vt-breadcrumb">VinoTech &rsaquo; {title}</div>
            </div>
        </div>
        <div style="margin-left:auto;display:flex;align-items:center;gap:12px;">
            {alerta_badge}
        </div>
    </header>"""

    toggle_js = """
    <script>
    var _vtCollapsed = false;

    function vtToggleSidebar() {
        var sb   = document.getElementById('vt-sidebar');
        var tb   = document.getElementById('vt-topbar');
        var main = document.getElementById('vt-main');
        _vtCollapsed = !_vtCollapsed;
        var w = _vtCollapsed ? '64px' : '240px';

        document.documentElement.style.setProperty('--sidebar-w', w);

        if (sb) {
            if (_vtCollapsed) {
                sb.classList.add('collapsed');
            } else {
                sb.classList.remove('collapsed');
            }
        }
    }

    function vtToggleGroup(id) {
        var group = document.getElementById(id);
        if (group) group.classList.toggle('open');
    }

    document.addEventListener('DOMContentLoaded', function() {
        var logoutBtn = document.getElementById('vt-logout-btn');
        if (logoutBtn) {
            logoutBtn.addEventListener('click', function(e) {
                e.preventDefault();
                fetch('/api/logout').then(function() { window.location.href = '/'; });
            });
        }

        var params = new URLSearchParams(window.location.search);
        var activeTable = params.get('table') || 'fact_reviews';
        var subItems = document.querySelectorAll('.vt-subnav-item');
        subItems.forEach(function(el) {
            if (el.getAttribute('data-table') === activeTable) {
                el.classList.add('active');
            }
        });

        if (window.innerWidth < 768) {
            vtToggleSidebar();
        }
    });
    </script>
    """

    ui.add_body_html(sidebar_html + topbar_html + toggle_js)

    # ── Main content container ────────────────────────────────────────
    container = ui.element("div").style(
        "margin-left:240px; padding: 80px 32px 40px; min-height:100vh; "
        "background:#F7F9FC; transition: margin-left 0.28s; "
        "width:calc(100% - 240px); box-sizing:border-box;"
    ).props('id="vt-main"')
    return container


def logout_handler():
    """Manejador de logout para usar en la ruta /api/logout."""
    auth.logout()
    return ui.navigate.to("/")