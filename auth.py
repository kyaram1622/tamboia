import hashlib
import hmac
import time

import streamlit as st


# Cuentas públicas de demostración. No utilizar para proteger información real.
# Las contraseñas se mantienen visibles en la interfaz porque el proyecto es una demo.
USUARIOS = {
    "admin": {
        "password": "admin123",
        "rol": "Administrador",
        "nombre": "Administrador",
    },
    "analista": {
        "password": "analista123",
        "rol": "Analista",
        "nombre": "Analista de Datos",
    },
    "gerente": {
        "password": "gerente123",
        "rol": "Gerente",
        "nombre": "Gerente de Tienda",
    },
}

MAX_INTENTOS = 5
BLOQUEO_SEGUNDOS = 60


def verificar_credenciales(usuario: str, password: str) -> dict | None:
    """Valida una cuenta de demostración con comparación de tiempo constante."""
    datos = USUARIOS.get(usuario.strip())
    if not datos:
        # Evita que la ausencia del usuario omita por completo la comparación.
        hmac.compare_digest(hashlib.sha256(password.encode()).digest(), b"\x00" * 32)
        return None

    coincide = hmac.compare_digest(
        hashlib.sha256(password.encode("utf-8")).digest(),
        hashlib.sha256(datos["password"].encode("utf-8")).digest(),
    )
    if not coincide:
        return None

    return {"rol": datos["rol"], "nombre": datos["nombre"]}


def _estado_intentos() -> dict:
    if "login_intentos" not in st.session_state:
        st.session_state.login_intentos = 0
    if "login_bloqueado_hasta" not in st.session_state:
        st.session_state.login_bloqueado_hasta = 0.0
    return {
        "intentos": st.session_state.login_intentos,
        "bloqueado_hasta": st.session_state.login_bloqueado_hasta,
    }


def login_page():
    st.markdown("""
    <style>
    .login-container {
        max-width: 420px; margin: 60px auto; padding: 40px 36px;
        background: #111827; border-radius: 24px;
        border: 1px solid rgba(255,255,255,0.09);
        box-shadow: 0 24px 60px rgba(0,0,0,0.45);
    }
    .login-title { font-size: 1.6rem; font-weight: 800; text-align: center; color: #F8FAFC; margin-bottom: 4px; }
    .login-sub { font-size: 0.88rem; color: #94A3B8; text-align: center; margin-bottom: 28px; }
    .demo-box {
        background: rgba(175,18,128,0.10); border: 1px solid rgba(175,18,128,0.25);
        border-radius: 12px; padding: 12px 16px; margin-top: 20px; font-size: 0.82rem; color: #CBD5E1;
    }
    </style>
    """, unsafe_allow_html=True)

    estado = _estado_intentos()
    ahora = time.time()
    segundos_restantes = max(0, int(estado["bloqueado_hasta"] - ahora))

    col_l, col_c, col_r = st.columns([1, 2, 1])
    with col_c:
        st.markdown('<div class="login-container">', unsafe_allow_html=True)
        st.markdown('<div class="login-title">🛒 Tambo+ IA</div>', unsafe_allow_html=True)
        st.markdown('<div class="login-sub">Sistema Inteligente de Clasificación de Ventas</div>', unsafe_allow_html=True)

        if segundos_restantes > 0:
            st.warning(
                f"Demasiados intentos. Vuelve a intentarlo en {segundos_restantes} segundos."
            )
        else:
            with st.form("form_login"):
                usuario = st.text_input("Usuario", placeholder="Ingresa tu usuario")
                password = st.text_input(
                    "Contraseña", type="password", placeholder="Ingresa tu contraseña"
                )
                enviado = st.form_submit_button(
                    "Iniciar sesión", type="primary", use_container_width=True
                )

            if enviado:
                datos = verificar_credenciales(usuario, password)
                if datos:
                    st.session_state.login_intentos = 0
                    st.session_state.login_bloqueado_hasta = 0.0
                    st.session_state.autenticado = True
                    st.session_state.usuario = usuario.strip()
                    st.session_state.nombre_usuario = datos["nombre"]
                    st.session_state.rol_usuario = datos["rol"]
                    st.rerun()
                else:
                    intentos = st.session_state.login_intentos + 1
                    st.session_state.login_intentos = intentos
                    if intentos >= MAX_INTENTOS:
                        st.session_state.login_bloqueado_hasta = time.time() + BLOQUEO_SEGUNDOS
                        st.session_state.login_intentos = 0
                        st.error("Se alcanzó el límite de intentos. Espera un minuto.")
                    else:
                        restantes = MAX_INTENTOS - intentos
                        st.error(
                            f"Usuario o contraseña incorrectos. Intentos restantes: {restantes}."
                        )

        st.markdown("""
        <div class="demo-box">
            <b>Credenciales de demostración:</b><br>
            👤 admin / admin123<br>
            👤 analista / analista123<br>
            👤 gerente / gerente123<br><br>
            <small>Accesos públicos para probar el proyecto. No introducir contraseñas personales.</small>
        </div>
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)


def logout():
    for key in [
        "autenticado",
        "usuario",
        "nombre_usuario",
        "rol_usuario",
        "login_intentos",
        "login_bloqueado_hasta",
    ]:
        st.session_state.pop(key, None)
    st.rerun()


def requiere_login():
    if not st.session_state.get("autenticado", False):
        login_page()
        st.stop()
