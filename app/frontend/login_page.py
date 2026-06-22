"""
frontend/login_page.py
----------------------
Pantalla de acceso — VinoTech.
Diseño de dos columnas: panel de marca + formulario limpio.
"""

from nicegui import ui
from app.frontend.theme import inject_styles


def login_page():
    inject_styles()

    ui.add_head_html("""
    <style>
    html, body {
        height: 100%;
        margin: 0;
    }
    body.login-active {
        overflow: hidden;
    }
    /* Ocultar el contenedor vacío que inyecta NiceGUI solo en login */
    body.login-active .nicegui-content,
    body.login-active .q-page-container,
    body.login-active .q-layout,
    body.login-active .q-page { display: none !important; }
    .login-root {
        display: flex;
        height: 100vh;
        overflow: hidden;
        position: fixed;
        top: 0; left: 0; right: 0; bottom: 0;
        z-index: 9999;
    }
    .login-brand {
        width: 42%;
        background: linear-gradient(145deg, #1A3050 0%, #1E3A5F 55%, #2B5286 100%);
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        padding: 52px 48px;
        position: relative;
        overflow: hidden;
    }
    .login-brand::before {
        content: '';
        position: absolute;
        top: -80px; right: -80px;
        width: 320px; height: 320px;
        border-radius: 50%;
        background: rgba(74,158,191,0.12);
    }
    .login-brand::after {
        content: '';
        position: absolute;
        bottom: -60px; left: -60px;
        width: 240px; height: 240px;
        border-radius: 50%;
        background: rgba(74,158,191,0.08);
    }
    .brand-logo { display: flex; align-items: center; gap: 14px; }
    .brand-mark {
        width: 44px; height: 44px;
        background: rgba(74,158,191,0.9);
        border-radius: 10px;
        display: flex; align-items: center; justify-content: center;
    }
    .brand-name { font-size: 22px; font-weight: 700; color: white; letter-spacing: -0.3px; }
    .brand-tagline { color: rgba(255,255,255,0.4); font-size: 11px; letter-spacing: 1.5px; text-transform: uppercase; margin-top: 1px; }
    .brand-headline { color: white; font-size: 34px; font-weight: 700; line-height: 1.25; letter-spacing: -0.5px; max-width: 340px; }
    .brand-headline span { color: #4A9EBF; }
    .brand-desc { color: rgba(255,255,255,0.5); font-size: 14px; line-height: 1.7; margin-top: 16px; max-width: 300px; }
    .brand-features { display: flex; flex-direction: column; gap: 14px; margin-top: 36px; }
    .brand-feature { display: flex; align-items: center; gap: 12px; color: rgba(255,255,255,0.65); font-size: 13px; }
    .brand-feature-dot { width: 6px; height: 6px; border-radius: 50%; background: #4A9EBF; flex-shrink: 0; }
    .brand-footer { color: rgba(255,255,255,0.25); font-size: 11.5px; }
    .login-form-panel { flex: 1; display: flex; align-items: center; justify-content: center; background: #F7F9FC; padding: 40px; overflow-y: auto; }
    .login-form-box { width: 100%; max-width: 380px; }
    .login-title { font-size: 26px; font-weight: 700; color: #1A2535; letter-spacing: -0.4px; margin-bottom: 6px; }
    .login-subtitle { font-size: 13.5px; color: #8FA0B5; margin-bottom: 36px; }
    .form-group { margin-bottom: 20px; }
    .form-label { display: block; font-size: 12px; font-weight: 600; letter-spacing: 0.5px; text-transform: uppercase; color: #5A6A80; margin-bottom: 7px; }
    .form-input { width: 100%; padding: 11px 14px; border: 1.5px solid #DDE3EC; border-radius: 9px; font-size: 14px; font-family: 'DM Sans', sans-serif; color: #1A2535; background: white; outline: none; transition: border-color 0.18s, box-shadow 0.18s; box-sizing: border-box; }
    .form-input:focus { border-color: #4A9EBF; box-shadow: 0 0 0 3px rgba(74,158,191,0.15); }
    .login-btn { width: 100%; padding: 13px; background: #1E3A5F; color: white; border: none; border-radius: 9px; font-size: 14.5px; font-weight: 600; font-family: 'DM Sans', sans-serif; cursor: pointer; transition: background 0.18s, box-shadow 0.18s; margin-top: 8px; }
    .login-btn:hover { background: #2B5286; box-shadow: 0 6px 20px rgba(30,58,95,0.28); }
    .login-error { display: none; align-items: center; gap: 8px; padding: 11px 14px; background: #FDECEC; border: 1px solid #F5BDB8; border-radius: 8px; color: #C0392B; font-size: 13px; margin-top: 16px; }
    .login-error.visible { display: flex; }
    .login-hint { margin-top: 28px; padding: 14px 16px; background: #EEF5FB; border-radius: 8px; border: 1px solid #C8DFF0; font-size: 12.5px; color: #3A6A90; line-height: 1.6; }
    .login-hint strong { font-weight: 600; }
    @media (max-width: 720px) { .login-brand { display: none; } }
    </style>
    <script>document.body.classList.add('login-active');</script>
    """)

    ui.add_body_html("""
    <div class="login-root">
        <div class="login-brand">
            <div class="brand-logo">
                <div class="brand-mark">
                    <svg viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="1.8" style="width:22px;height:22px">
                        <path d="M8 22h8"/><path d="M12 11v11"/>
                        <path d="M7 3h10l1 7a5 5 0 0 1-5 5h0a5 5 0 0 1-5-5z"/>
                    </svg>
                </div>
                <div>
                    <div class="brand-name">VinoTech</div>
                    <div class="brand-tagline">Wine Analytics Platform</div>
                </div>
            </div>
            <div>
                <div class="brand-headline">Inteligencia de datos<br>para la industria<br><span>vinícola</span></div>
                <div class="brand-desc">Plataforma de análisis y gestión de datos de reseñas de vinos. Pipeline ELT integrado con MonetDB y PocketBase.</div>
                <div class="brand-features">
                    <div class="brand-feature"><span class="brand-feature-dot"></span>Dashboard con métricas en tiempo real</div>
                    <div class="brand-feature"><span class="brand-feature-dot"></span>Pipeline ELT automatizado</div>
                    <div class="brand-feature"><span class="brand-feature-dot"></span>Gestión completa del catálogo de datos</div>
                    <div class="brand-feature"><span class="brand-feature-dot"></span>Análisis por variedad, bodega y región</div>
                </div>
            </div>
            <div class="brand-footer">&copy; 2025 VinoTech &mdash; Wine Analytics Platform</div>
        </div>
        <div class="login-form-panel">
            <div class="login-form-box">
                <div class="login-title">Acceso al sistema</div>
                <div class="login-subtitle">Ingresa tus credenciales para continuar</div>
                <div class="form-group">
                    <label class="form-label" for="vt-user">Usuario</label>
                    <input class="form-input" id="vt-user" type="text" placeholder="Nombre de usuario" autocomplete="username"/>
                </div>
                <div class="form-group">
                    <label class="form-label" for="vt-pass">Contraseña</label>
                    <input class="form-input" id="vt-pass" type="password" placeholder="Contraseña" autocomplete="current-password"/>
                </div>
                <button class="login-btn" id="vt-login-btn" onclick="vtDoLogin()">Iniciar sesión</button>
                <div class="login-error" id="vt-error">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="width:16px;height:16px;flex-shrink:0"><circle cx="12" cy="12" r="10"/><line x1="15" y1="9" x2="9" y2="15"/><line x1="9" y1="9" x2="15" y2="15"/></svg>
                    <span id="vt-error-msg">Credenciales incorrectas. Intenta nuevamente.</span>
                </div>
                <div class="login-hint">
                    <strong>Acceso de prueba:</strong><br>
                    Usuario: <strong>admin</strong> &nbsp;&mdash;&nbsp; Contrasena: <strong>admin123</strong>
                </div>
            </div>
        </div>
    </div>
    <script>
    function vtDoLogin() {
        var user = document.getElementById('vt-user').value.trim();
        var pass = document.getElementById('vt-pass').value.trim();
        var btn  = document.getElementById('vt-login-btn');
        var err  = document.getElementById('vt-error');
        btn.textContent = 'Verificando...';
        btn.disabled = true;
        err.classList.remove('visible');
        fetch('/api/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ usuario: user, password: pass })
        })
        .then(function(r) { return r.json(); })
        .then(function(data) {
            if (data.ok) {
                window.location.href = '/dashboard';
            } else {
                err.classList.add('visible');
                document.getElementById('vt-error-msg').textContent = data.message || 'Credenciales incorrectas.';
                btn.textContent = 'Iniciar sesion';
                btn.disabled = false;
            }
        })
        .catch(function() {
            err.classList.add('visible');
            document.getElementById('vt-error-msg').textContent = 'Error de conexion. Intenta de nuevo.';
            btn.textContent = 'Iniciar sesion';
            btn.disabled = false;
        });
    }
    document.addEventListener('keydown', function(e) { if (e.key === 'Enter') vtDoLogin(); });
    </script>
    """)
