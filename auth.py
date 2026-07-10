import streamlit as st
import hashlib

USUARIOS = {
    "admin": {"password": hashlib.sha256("admin123".encode()).hexdigest(), "rol": "Administrador", "nombre": "Administrador"},
    "analista": {"password": hashlib.sha256("analista123".encode()).hexdigest(), "rol": "Analista", "nombre": "Analista de Datos"},
    "gerente": {"password": hashlib.sha256("gerente123".encode()).hexdigest(), "rol": "Gerente", "nombre": "Gerente de Tienda"},
}


def _hash(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def verificar_credenciales(usuario: str, password: str) -> dict | None:
    u = USUARIOS.get(usuario)
    if u and u["password"] == _hash(password):
        return u
    return None


def login_page():
    st.markdown("""
    <style>
    .login-container {
        max-width: 420px; margin: 60px auto; padding: 40px 36px;
        background: #111827; border-radius: 24px;
        border: 1px solid rgba(255,255,255,0.09);
        box-shadow: 0 24px 60px rgba(0,0,0,0.45);
    }
    .login-logo { text-align: center; margin-bottom: 24px; }
    .login-title { font-size: 1.6rem; font-weight: 800; text-align: center; color: #F8FAFC; margin-bottom: 4px; }
    .login-sub { font-size: 0.88rem; color: #94A3B8; text-align: center; margin-bottom: 28px; }
    .demo-box {
        background: rgba(175,18,128,0.10); border: 1px solid rgba(175,18,128,0.25);
        border-radius: 12px; padding: 12px 16px; margin-top: 20px; font-size: 0.82rem; color: #CBD5E1;
    }
    </style>
    """, unsafe_allow_html=True)

    col_l, col_c, col_r = st.columns([1, 2, 1])
    with col_c:
        st.markdown('<div class="login-container">', unsafe_allow_html=True)
        st.markdown('<div class="login-title">🛒 Tambo+ IA</div>', unsafe_allow_html=True)
        st.markdown('<div class="login-sub">Sistema Inteligente de Clasificación de Ventas</div>', unsafe_allow_html=True)

        usuario = st.text_input("Usuario", placeholder="Ingresa tu usuario")
        password = st.text_input("Contraseña", type="password", placeholder="Ingresa tu contraseña")

        if st.button("Iniciar sesión", type="primary", use_container_width=True):
            datos = verificar_credenciales(usuario, password)
            if datos:
                st.session_state.autenticado = True
                st.session_state.usuario = usuario
                st.session_state.nombre_usuario = datos["nombre"]
                st.session_state.rol_usuario = datos["rol"]
                st.rerun()
            else:
                st.error("Usuario o contraseña incorrectos.")

        st.markdown("""
        <div class="demo-box">
            <b>Credenciales de demo:</b><br>
            👤 admin / admin123<br>
            👤 analista / analista123<br>
            👤 gerente / gerente123
        </div>
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)


def logout():
    for key in ["autenticado", "usuario", "nombre_usuario", "rol_usuario"]:
        st.session_state.pop(key, None)
    st.rerun()


def requiere_login():
    if not st.session_state.get("autenticado", False):
        login_page()
        st.stop()
