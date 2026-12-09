import base64
import os

import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from sklearn.decomposition import PCA

from data_generator import generar_dataset
from preprocessing import ejecutar_pipeline_completo
from models import (
    dividir_datos, entrenar_random_forest, entrenar_arbol_decision,
    evaluar_modelo, entrenar_kmeans, importancia_variables,
    obtener_variables_predictoras, predecir_nuevo_producto,
)
from recommendations import generar_recomendaciones
from auth import requiere_login, logout
from gemini_client import gemini_disponible, generar_recomendacion_gemini, generar_analisis_dashboard_gemini

st.set_page_config(
    page_title="Tambo+ | Sistema Inteligente de Ventas",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap');

:root {
    --primary: #AF1280;
    --primary-dark: #7B0D60;
    --primary-light: #E06DC3;
    --accent: #FFEE0C;
    --ok: #1FAE6E;
    --warn: #FFEE0C;
    --danger: #F8FAFC;
    --bg: #090B13;
    --card: #111827;
    --text: #F8FAFC;
    --muted: #94A3B8;
    --radius: 20px;
}

html, body, [class*="css"]  { font-family: 'Poppins', sans-serif; color: var(--text); }

/* Fondo general */
[data-testid="stAppViewContainer"] { background-color: var(--bg); }
[data-testid="stHeader"] { background: rgba(15,23,42,0.0); }

/* ---------- SIDEBAR ---------- */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #14151B 0%, #1F2128 100%);
}
[data-testid="stSidebar"] * { color: #E8E9ED !important; }
[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,0.12); }

.sidebar-brand {
    display: flex; align-items: center; gap: 12px;
    padding: 4px 0 4px 0;
}
.sidebar-brand .logo {
    width: 52px; height: 52px; border-radius: 18px;
    background: #1F2937; overflow: hidden;
    display: flex; align-items: center; justify-content: center;
    box-shadow: 0 16px 32px rgba(0,0,0,0.35);
}
.sidebar-brand .logo img {
    width: 100%; height: 100%; object-fit: contain;
}
.sidebar-brand .title { font-weight: 800; font-size: 1.1rem; line-height: 1.05; }
.sidebar-brand .subtitle { font-size: 0.72rem; color: #D1D5DB !important; }
.sidebar-section-label {
    font-size: 0.70rem; letter-spacing: .08em; text-transform: uppercase;
    color: #7C828D !important; margin: 14px 0 4px 2px; font-weight: 600;
}

/* Radio del sidebar como "pills" de navegacion */
[data-testid="stSidebar"] div[role="radiogroup"] { gap: 2px; }
[data-testid="stSidebar"] div[role="radiogroup"] label {
    background: transparent;
    border-radius: 10px;
    padding: 9px 12px !important;
    margin-bottom: 2px;
    transition: background 0.15s ease;
    width: 100%;
}
[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background: rgba(255,255,255,0.07);
}
[data-testid="stSidebar"] div[role="radiogroup"] label[data-baseweb="radio"] > div:first-child {
    display: none;
}

/* Badges de estado en el sidebar */
.status-pill {
    display: inline-block; font-size: 0.68rem; font-weight: 600;
    padding: 2px 9px; border-radius: 999px; margin-top: 2px;
}
.status-ok { background: rgba(31,174,110,0.18); color: #4ADE80 !important; }
.status-pending { background: rgba(255,255,255,0.08); color: #CBD5E1 !important; }

/* ---------- HERO HEADER ---------- */
.hero {
    background: linear-gradient(135deg, rgba(175,18,128,0.88) 0%, rgba(14,23,53,0.98) 100%);
    border-radius: var(--radius);
    padding: 28px 34px;
    margin-bottom: 24px;
    color: var(--text);
    box-shadow: 0 16px 40px rgba(0,0,0,0.35);
    position: relative;
    overflow: hidden;
}
.hero::after {
    content: "";
    position: absolute; right: -24px; top: -24px;
    width: 200px; height: 200px; border-radius: 50%;
    background: rgba(255,255,255,0.08);
}
.hero .hero-inner {
    display: flex; align-items: center; gap: 22px; flex-wrap: wrap;
    margin-bottom: 18px;
}
.hero .hero-logo {
    width: 96px; min-width: 96px; border-radius: 22px;
    background: #0F172A; padding: 10px; box-shadow: 0 16px 30px rgba(0,0,0,0.35);
    object-fit: contain;
}
.hero .eyebrow {
    font-size: 0.78rem; font-weight: 700; letter-spacing: .14em;
    text-transform: uppercase; opacity: 0.95; margin-bottom: 6px;
}
.hero h1 {
    font-size: 2.15rem; font-weight: 800; margin: 0 0 8px 0;
    color: var(--text);
}
.hero p {
    font-size: 1rem; opacity: 0.92; margin: 0; max-width: 720px;
    color: var(--text);
}

/* ---------- KPI CARDS ---------- */
.kpi-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-bottom: 20px; }
.kpi-card {
    background: #111827; border-radius: var(--radius);
    padding: 18px 18px 14px 18px;
    box-shadow: 0 12px 24px rgba(0,0,0,0.18);
    border: 1px solid rgba(255,255,255,0.07);
}
.kpi-card .kpi-icon { font-size: 1.3rem; margin-bottom: 6px; }
.kpi-card .kpi-value { font-size: 1.55rem; font-weight: 800; color: var(--text); line-height: 1.1; }
.kpi-card .kpi-label { font-size: 0.80rem; color: var(--muted); margin-top: 2px; }

/* ---------- SECTION CARD (contenedor generico) ---------- */
.section-card {
    background: #0F172A; border-radius: var(--radius);
    padding: 22px 24px; margin-bottom: 18px;
    box-shadow: 0 12px 28px rgba(0,0,0,0.20);
    border: 1px solid rgba(255,255,255,0.08);
}
.section-title {
    font-weight: 700; font-size: 1.05rem; color: var(--text);
    margin-bottom: 4px; display: flex; align-items: center; gap: 8px;
}
.section-subtitle { color: var(--muted); font-size: 0.88rem; margin-bottom: 14px; }

/* ---------- BADGES de demanda ---------- */
.badge { display: inline-block; font-weight: 700; font-size: 0.78rem;
    padding: 3px 12px; border-radius: 999px; }
.badge-alta { background: rgba(227,6,19,0.12); color: var(--primary); }
.badge-media { background: rgba(242,169,0,0.16); color: #B5790A; }
.badge-baja { background: rgba(107,114,128,0.14); color: #4B5563; }

/* ---------- Tarjetas de recomendacion ---------- */
.reco-card {
    border-radius: 14px; padding: 14px 16px; margin-bottom: 10px;
    border-left: 5px solid var(--primary); background: rgba(175,18,128,0.12);
}
.reco-card.media { border-left-color: var(--accent); background: rgba(255,238,12,0.14); }
.reco-card.baja { border-left-color: #6B7280; background: rgba(148,163,184,0.14); }
.reco-card .reco-title { font-weight: 700; font-size: 0.92rem; margin-bottom: 2px; color: var(--text); }
.reco-card .reco-text { font-size: 0.88rem; color: #CBD5E1; }

/* ---------- Botones ---------- */
div.stButton > button[kind="primary"] {
    background: linear-gradient(120deg, var(--primary), var(--primary-dark));
    border: none; border-radius: 12px; font-weight: 600;
    padding: 0.55rem 1.4rem; box-shadow: 0 8px 24px rgba(175,18,128,0.28);
}
div.stButton > button[kind="primary"]:hover { filter: brightness(1.06); }
div.stButton > button:not([kind="primary"]) {
    border-radius: 12px; font-weight: 500;
}

/* Metricas nativas */
[data-testid="stMetricValue"] { color: var(--primary); font-weight: 800; }
[data-testid="stMetric"] {
    background: #111827; border-radius: 14px; padding: 10px 14px;
    border: 1px solid rgba(255,255,255,0.08); box-shadow: 0 8px 16px rgba(0,0,0,0.16);
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] { gap: 6px; }
.stTabs [data-baseweb="tab"] {
    border-radius: 10px 10px 0 0; padding: 8px 16px; font-weight: 600;
}

/* DataFrames con esquinas redondeadas */
[data-testid="stDataFrame"] { border-radius: 14px; overflow: hidden; }

footer, #MainMenu { visibility: hidden; }
</style>
""", unsafe_allow_html=True)


def _get_logo_data_uri():
    logo_path = os.path.join(os.path.dirname(__file__), "logo-tambo.png")
    try:
        with open(logo_path, "rb") as f:
            encoded = base64.b64encode(f.read()).decode()
        return f"data:image/png;base64,{encoded}"
    except FileNotFoundError:
        return ""


def hero(eyebrow: str, titulo: str, descripcion: str):
    logo_uri = _get_logo_data_uri()
    logo_tag = f'<img class="hero-logo" src="{logo_uri}" alt="Logo Tambo">' if logo_uri else ""
    st.markdown(f"""
    <div class="hero">
        <div class="hero-inner">
            {logo_tag}
            <div>
                <div class="eyebrow">{eyebrow}</div>
                <h1>{titulo}</h1>
                <p>{descripcion}</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def kpi_grid(items):
    """items: lista de tuplas (icono, valor, etiqueta)"""
    cards = "".join(
        f"""<div class="kpi-card">
                <div class="kpi-icon">{icono}</div>
                <div class="kpi-value">{valor}</div>
                <div class="kpi-label">{etiqueta}</div>
            </div>"""
        for icono, valor, etiqueta in items
    )
    st.markdown(f'<div class="kpi-grid">{cards}</div>', unsafe_allow_html=True)


def section_card_open(titulo: str, subtitulo: str = "", icono: str = ""):
    st.markdown(f"""
    <div class="section-card">
        <div class="section-title">{icono} {titulo}</div>
        <div class="section-subtitle">{subtitulo}</div>
    """, unsafe_allow_html=True)


def section_card_close():
    st.markdown("</div>", unsafe_allow_html=True)


def badge_demanda(nivel: str) -> str:
    mapa = {"Alta": "badge-alta", "Media": "badge-media", "Baja": "badge-baja"}
    return f'<span class="badge {mapa.get(nivel, "badge-baja")}">{nivel} demanda</span>'


def inicializar_estado():
    # Si resultado_prep no tiene logs o scaler, limpiar solo datos del pipeline
    prep = st.session_state.get("resultado_prep", {})
    if not prep or "logs" not in prep or "scaler" not in prep:
        for key in ["df_crudo", "resultado_prep", "modelos_entrenados", "rf", "dt",
                    "eval_rf", "eval_dt", "km_resultado", "X_cols", "X_test", "y_test", "registros_nuevos"]:
            st.session_state.pop(key, None)
    if "df_crudo" not in st.session_state:
        st.session_state.df_crudo = generar_dataset(n_dias=180, semillas_por_dia=60)
    if "resultado_prep" not in st.session_state:
        st.session_state.resultado_prep = ejecutar_pipeline_completo(st.session_state.df_crudo)
    if "modelos_entrenados" not in st.session_state:
        st.session_state.modelos_entrenados = False
    if "registros_nuevos" not in st.session_state:
        st.session_state.registros_nuevos = []
    if "mensaje_retroalimentacion" not in st.session_state:
        st.session_state.mensaje_retroalimentacion = None


def entrenar_todos_los_modelos():
    df = st.session_state.resultado_prep["df_preprocesado"]
    X_train, X_test, y_train, y_test, X_cols = dividir_datos(df)

    rf = entrenar_random_forest(X_train, y_train)
    eval_rf = evaluar_modelo(rf, X_test, y_test)

    dt = entrenar_arbol_decision(X_train, y_train)
    eval_dt = evaluar_modelo(dt, X_test, y_test)

    km_resultado = entrenar_kmeans(df, n_clusters=4)

    st.session_state.rf = rf
    st.session_state.dt = dt
    st.session_state.eval_rf = eval_rf
    st.session_state.eval_dt = eval_dt
    st.session_state.km_resultado = km_resultado
    st.session_state.X_cols = X_cols
    st.session_state.X_test = X_test
    st.session_state.y_test = y_test
    st.session_state.modelos_entrenados = True


inicializar_estado()
requiere_login()

# Solo después de estar autenticado, verificar que logs exista
if "logs" not in st.session_state.get("resultado_prep", {}):
    for key in ["df_crudo", "resultado_prep", "modelos_entrenados", "rf", "dt",
                "eval_rf", "eval_dt", "km_resultado", "X_cols", "X_test", "y_test"]:
        st.session_state.pop(key, None)
    st.session_state.df_crudo = generar_dataset(n_dias=180, semillas_por_dia=60)
    st.session_state.resultado_prep = ejecutar_pipeline_completo(st.session_state.df_crudo)
    st.session_state.modelos_entrenados = False


with st.sidebar:
    logo_uri = _get_logo_data_uri()
    logo_tag = f'<img src="{logo_uri}" alt="Logo Tambo">' if logo_uri else ""
    st.markdown(f"""
    <div class="sidebar-brand">
        <div class="logo">{logo_tag}</div>
        <div>
            <div class="title">Tambo+ IA</div>
            <div class="subtitle">Clasificacion inteligente de ventas</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sidebar-section-label">Navegacion</div>', unsafe_allow_html=True)

    pagina = st.radio(
        "Modulo",
        [
            "🏠  Resumen",
            "📥  1. Adquisicion de datos",
            "🧹  2. Preprocesamiento",
            "🤖  3. Entrenamiento de modelos",
            "📊  4. Resultados y recomendaciones",
            "🔮  5. Clasificar nuevo producto",
            "🧩  6. Segmentacion (K-Means)",
            "🔁  7. Retroalimentacion",
        ],
        label_visibility="collapsed",
    )

    st.markdown('<div class="sidebar-section-label">Estado del pipeline</div>', unsafe_allow_html=True)
    estado_modelo = (
        '<span class="status-pill status-ok">Entrenado ✓</span>'
        if st.session_state.modelos_entrenados
        else '<span class="status-pill status-pending">Pendiente</span>'
    )
    st.markdown(f"""
    <div style="font-size:0.82rem; line-height:1.9;">
        Datos cargados &nbsp;<span class="status-pill status-ok">Listo ✓</span><br>
        Preprocesamiento &nbsp;<span class="status-pill status-ok">Listo ✓</span><br>
        Modelos ML &nbsp;{estado_modelo}
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    if st.button("🔄  Regenerar dataset simulado", use_container_width=True):
        for key in ["df_crudo", "resultado_prep", "modelos_entrenados"]:
            st.session_state.pop(key, None)
        inicializar_estado()
        st.rerun()

    st.markdown('<div class="sidebar-section-label">🤖 Gemini IA</div>', unsafe_allow_html=True)
    if gemini_disponible():
        st.markdown('<span class="status-pill status-ok">Gemini configurado ✓</span>', unsafe_allow_html=True)
    else:
        st.markdown('<span class="status-pill status-pending">Gemini no configurado</span>', unsafe_allow_html=True)

    st.markdown("---")
    st.caption(f"👤 {st.session_state.get('nombre_usuario', '')} · {st.session_state.get('rol_usuario', '')}")
    if st.button("🚪 Cerrar sesión", use_container_width=True):
        logout()

    st.caption("Proyecto LRPD II — Sistemas Inteligentes\n\nUniversidad Privada San Juan Bautista")

df_crudo = st.session_state.df_crudo
resultado_prep = st.session_state.resultado_prep
df_legible = resultado_prep["df_legible"]
df_modelo = resultado_prep["df_preprocesado"]
logs = resultado_prep["logs"]

COLOR_DEMANDA = {"Alta": "#E30613", "Media": "#F2A900", "Baja": "#6c757d"}


if pagina == "🏠  Resumen":
    hero(
        "Producto formativo · LRPD II",
        "Sistema Inteligente Tambo+",
        "Clasificacion automatica de productos mas vendidos mediante Machine "
        "Learning (Random Forest, Arbol de Decision y K-Means), con reportes, "
        "graficos y recomendaciones de reposicion de stock.",
    )

    kpi_grid([
        ("🧾", f"{len(df_crudo):,}", "Transacciones simuladas"),
        ("📦", df_legible["producto"].nunique(), "Productos distintos"),
        ("🏬", df_legible["tienda"].nunique(), "Tiendas"),
        ("🗂️", df_legible["categoria"].nunique(), "Categorias"),
    ])

    col1, col2 = st.columns([1.3, 1])
    with col1:
        section_card_open(
            "¿Que hace este sistema?", icono="💡",
            subtitulo="Flujo de extremo a extremo, segun el informe del proyecto."
        )
        st.write(
            "Recopila datos de ventas (simulados, dado que Tambo es una empresa "
            "privada), los limpia y transforma en 6 fases, entrena modelos de "
            "Machine Learning para clasificar los productos en **Alta**, **Media** "
            "o **Baja** demanda, evalua su desempeno y entrega recomendaciones de "
            "reposicion de stock en tiempo real."
        )
        st.markdown(
            "1. **Adquisicion de datos** — historial de ventas\n"
            "2. **Preprocesamiento** — limpieza, codificacion, normalizacion\n"
            "3. **Aprendizaje automatico** — Random Forest, Arbol de Decision, K-Means\n"
            "4. **Clasificacion y prediccion** — nivel de demanda por producto\n"
            "5. **Visualizacion y recomendaciones** — paneles, graficos y reposicion\n"
            "6. **Retroalimentacion** — el sistema se actualiza con nuevos datos"
        )
        section_card_close()

    with col2:
        section_card_open(
            "Distribucion de demanda", icono="📊",
            subtitulo="Niveles actuales segun los datos procesados."
        )
        dist = df_legible.drop_duplicates(subset=["producto", "tienda"])["nivel_demanda"].value_counts()
        fig = px.pie(
            values=dist.values, names=dist.index, hole=0.55,
            color=dist.index, color_discrete_map=COLOR_DEMANDA,
        )
        fig.update_traces(textinfo="percent+label")
        fig.update_layout(margin=dict(t=10, b=10, l=10, r=10), height=280,
                           showlegend=False, paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, width="stretch")
        section_card_close()

    st.info("👉 Usa el menu de la izquierda para recorrer cada modulo del sistema, "
            "en el mismo orden en que se describe en el Capitulo III del informe.")

    if gemini_disponible():
        section_card_open("Análisis ejecutivo con Gemini IA", icono="🤖")
        if st.button("✨ Generar análisis con Gemini", type="primary"):
            dist = df_legible.drop_duplicates(subset=["producto", "tienda"])["nivel_demanda"].value_counts()
            top_prod = df_legible.groupby("producto")["total_vendido"].sum().idxmax()
            acc = f"{st.session_state.eval_rf['metricas']['accuracy']:.1%}" if st.session_state.modelos_entrenados else "N/A"
            with st.spinner("Consultando Gemini..."):
                analisis = generar_analisis_dashboard_gemini({
                    "total_transacciones": len(df_crudo),
                    "alta": dist.get("Alta", 0),
                    "media": dist.get("Media", 0),
                    "baja": dist.get("Baja", 0),
                    "accuracy": acc,
                    "top_producto": top_prod,
                })
            st.markdown(analisis)
        section_card_close()


elif pagina == "📥  1. Adquisicion de datos":
    hero(
        "Modulo 1",
        "Adquisicion de datos",
        "Variables recolectadas: producto, categoria, cantidad vendida, fecha, "
        "tienda, promociones y horario de compra.",
    )

    st.markdown(
        "Dado que Tambo es una empresa privada y no se tuvo acceso a su informacion "
        "real de ventas (limitacion declarada en el Capitulo I), se genero un "
        "**dataset simulado** con las variables descritas en la metodologia."
    )

    kpi_grid([
        ("📋", f"{len(df_crudo):,}", "Total de registros"),
        ("🧬", df_crudo.shape[1], "Variables capturadas"),
        ("📅", f"{df_crudo['fecha_venta'].min()}", "Fecha inicial"),
        ("📅", f"{df_crudo['fecha_venta'].max()}", "Fecha final"),
    ])

    section_card_open("Muestra del dataset crudo (sin procesar)", icono="📥")
    st.dataframe(df_crudo.head(20), width="stretch")
    section_card_close()

    section_card_open(
        "Calidad de los datos crudos", icono="🔍",
        subtitulo="Inconsistencias detectadas antes del preprocesamiento."
    )
    c1, c2, c3 = st.columns(3)
    c1.metric("Duplicados presentes", int(df_crudo.duplicated().sum()))
    c2.metric("Nulos en cantidad vendida", int(df_crudo["cantidad_vendida"].isna().sum()))
    c3.metric("Nulos en promocion", int(df_crudo["promocion"].isna().sum()))
    st.caption(
        "Se introdujeron deliberadamente estas inconsistencias para reflejar "
        "problemas reales de calidad de datos (Fase 1 del preprocesamiento)."
    )
    section_card_close()

    section_card_open("Catalogo de productos por categoria", icono="🗂️")
    catalogo_cols = st.columns(2)
    categorias = list(df_crudo["categoria"].unique())
    for i, cat in enumerate(categorias):
        productos = sorted(df_crudo[df_crudo["categoria"] == cat]["producto"].unique())
        with catalogo_cols[i % 2]:
            with st.expander(f"{cat}  ·  {len(productos)} productos"):
                st.write(", ".join(productos))
    section_card_close()


elif pagina == "🧹  2. Preprocesamiento":
    hero(
        "Modulo 2",
        "Preprocesamiento de datos",
        "Limpieza, eliminacion de duplicados, normalizacion y codificacion de "
        "variables — 6 fases descritas en la seccion 3.4 del informe.",
    )

    tabs = st.tabs([
        "🧹 Limpieza", "🔤 Estandarizacion", "✨ Nuevas variables",
        "🔢 Codificacion", "📐 Normalizacion", "🏷️ Nivel de demanda",
    ])

    with tabs[0]:
        st.markdown("**Limpieza de datos:** eliminacion de duplicados e imputacion de valores faltantes.")
        l = logs["fase1"]
        kpi_grid([
            ("🗑️", l["duplicados_eliminados"], "Duplicados eliminados"),
            ("➕", l["nulos_cantidad_imputados"], "Nulos de cantidad imputados"),
            ("➕", l["nulos_promocion_imputados"], "Nulos de promocion imputados"),
            ("✅", f"{len(df_crudo):,}", "Registros tras limpieza"),
        ])
        st.caption("Cantidad vendida → se imputa con el promedio del mismo producto/tienda. "
                   "Promocion → se asigna la categoria 'Sin promocion'.")

    with tabs[1]:
        st.markdown("**Estandarizacion de formatos:** fechas a `AAAA-MM-DD` y unificacion de "
                     "nombres de categorias/tiendas/productos.")
        c1, c2 = st.columns(2)
        with c1:
            st.write("**Categorias estandarizadas**")
            st.write(", ".join(logs["fase2"]["categorias_unicas"]))
        with c2:
            st.write("**Tiendas estandarizadas**")
            st.write(", ".join(logs["fase2"]["tiendas_unicas"]))

    with tabs[2]:
        st.markdown("**Creacion de nuevas variables** a partir de la fecha y promedios moviles:")
        st.code("\n".join(logs["fase3"]["nuevas_columnas"]))
        st.dataframe(
            df_legible[["producto", "fecha_venta", "mes", "trimestre",
                        "es_fin_de_semana", "es_campana_comercial",
                        "promedio_ventas_7d", "promedio_ventas_30d"]].head(10),
            width="stretch",
        )

    with tabs[3]:
        st.markdown("**Codificacion de variables categoricas:** one-hot encoding para "
                     "categoria/tienda/promocion/temporada, y codificacion ciclica "
                     "(seno/coseno) para el dia de la semana.")
        st.write(f"Se generaron **{len(logs['fase4']['columnas_generadas'])}** columnas dummy.")
        st.dataframe(
            df_modelo[["dia_semana_sin", "dia_semana_cos"]].head(7).reset_index(drop=True),
            width="stretch",
        )

    with tabs[4]:
        st.markdown("**Normalizacion:** las variables numericas se escalan al rango [0, 1] con MinMaxScaler.")
        cols_norm = [f"{c}_norm" for c in logs["fase5"]["columnas_normalizadas"]]
        st.dataframe(df_modelo[cols_norm].describe().T, width="stretch")

    with tabs[5]:
        st.markdown("**Asignacion de niveles de demanda** usando los percentiles 33 y 66 "
                     "por categoria y tienda.")
        dist = logs["fase6"]["distribucion_niveles"]
        fig = px.bar(
            x=list(dist.keys()), y=list(dist.values()),
            labels={"x": "Nivel de demanda", "y": "Cantidad de registros"},
            color=list(dist.keys()), color_discrete_map=COLOR_DEMANDA,
        )
        fig.update_layout(showlegend=False, height=350, paper_bgcolor="rgba(0,0,0,0)",
                           plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, width="stretch")

    st.success(f"✅ Dataset final listo para entrenamiento: **{df_modelo.shape[0]:,} filas** "
               f"× **{df_modelo.shape[1]} columnas**")


elif pagina == "🤖  3. Entrenamiento de modelos":
    hero(
        "Modulo 3",
        "Aprendizaje automatico",
        "Random Forest y Arbol de Decision (supervisados) para clasificar el "
        "nivel de demanda; K-Means (no supervisado) para segmentar productos.",
    )

    section_card_open(
        "Division del conjunto de datos", icono="📐",
        subtitulo="80% entrenamiento / 20% prueba, con estratificacion por clase."
    )
    c1, c2 = st.columns(2)
    c1.metric("Entrenamiento", "80%")
    c2.metric("Prueba", "20%")
    section_card_close()

    col_btn, col_info = st.columns([1, 3])
    with col_btn:
        entrenar_click = st.button("🚀  Entrenar modelos", type="primary", use_container_width=True)
    if entrenar_click:
        with st.spinner("Entrenando Random Forest, Arbol de Decision y K-Means..."):
            entrenar_todos_los_modelos()
        st.success("Modelos entrenados correctamente. Ve al modulo **4. Resultados y recomendaciones**.")

    if st.session_state.modelos_entrenados:
        section_card_open("Variables predictoras utilizadas", icono="🧬")
        st.code(", ".join(st.session_state.X_cols[:12]) + " ...")
        st.caption(f"Total de variables predictoras: {len(st.session_state.X_cols)}")
        section_card_close()

        section_card_open("Variables mas importantes (Random Forest)", icono="⭐")
        imp = importancia_variables(st.session_state.rf, st.session_state.X_cols, top_n=10)
        fig = px.bar(x=imp.values, y=imp.index, orientation="h",
                     labels={"x": "Importancia", "y": ""}, color_discrete_sequence=["#E30613"])
        fig.update_layout(height=400, yaxis=dict(autorange="reversed"),
                           paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, width="stretch")
        section_card_close()
    else:
        st.info("Presiona **Entrenar modelos** para ejecutar el modulo de aprendizaje automatico.")


elif pagina == "📊  4. Resultados y recomendaciones":
    hero(
        "Modulo 4 y 5",
        "Resultados, visualizacion y recomendaciones",
        "Metricas de evaluacion, rankings de productos, tendencias en el tiempo "
        "y recomendaciones automaticas de reposicion de stock.",
    )

    if not st.session_state.modelos_entrenados:
        st.warning("⚠️ Primero debes entrenar los modelos en el modulo **3. Entrenamiento de modelos**.")
        st.stop()

    eval_rf = st.session_state.eval_rf
    eval_dt = st.session_state.eval_dt

    tab_metricas, tab_rankings, tab_reco = st.tabs([
        "📈 Metricas del modelo", "🏆 Rankings y tendencias", "💡 Recomendaciones",
    ])

    
    with tab_metricas:
        kpi_grid([
            ("🎯", f"{eval_rf['metricas']['accuracy']:.1%}", "Accuracy · Random Forest"),
            ("🌳", f"{eval_dt['metricas']['accuracy']:.1%}", "Accuracy · Arbol de Decision"),
            ("📦", f"{df_legible['producto'].nunique()}", "Productos clasificados"),
            ("🏬", f"{df_legible['tienda'].nunique()}", "Tiendas evaluadas"),
        ])

        section_card_open("Comparacion de metricas", icono="📊",
                           subtitulo="Seccion 3.7 del informe — Accuracy, Precision, Recall, F1-Score.")
        comparacion = pd.DataFrame({
            "Random Forest": eval_rf["metricas"],
            "Arbol de Decision": eval_dt["metricas"],
        }).T
        comparacion.columns = ["Accuracy", "Precision", "Recall", "F1-Score"]
        st.dataframe(comparacion.style.format("{:.2%}").background_gradient(cmap="Reds", axis=0),
                     width="stretch")

        fig = px.bar(
            comparacion.reset_index().melt(id_vars="index"),
            x="variable", y="value", color="index", barmode="group",
            labels={"index": "Modelo", "variable": "Metrica", "value": "Valor"},
            color_discrete_map={"Random Forest": "#E30613", "Arbol de Decision": "#F2A900"},
        )
        fig.update_layout(yaxis_tickformat=".0%", height=380,
                           paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, width="stretch")
        section_card_close()

        section_card_open("Matrices de confusion", icono="🧮")
        c1, c2 = st.columns(2)
        for col, eval_res, nombre in [(c1, eval_rf, "Random Forest"), (c2, eval_dt, "Arbol de Decision")]:
            with col:
                st.markdown(f"**{nombre}**")
                matriz = eval_res["matriz_confusion"]
                etiquetas = eval_res["etiquetas"]
                fig = go.Figure(data=go.Heatmap(
                    z=matriz, x=etiquetas, y=etiquetas,
                    colorscale="Reds", text=matriz, texttemplate="%{text}",
                ))
                fig.update_layout(
                    xaxis_title="Prediccion", yaxis_title="Real",
                    height=320, margin=dict(t=10, b=10),
                    paper_bgcolor="rgba(0,0,0,0)",
                )
                st.plotly_chart(fig, width="stretch")
        section_card_close()

  
    with tab_rankings:
        ranking = (
            df_legible.drop_duplicates(subset=["producto", "tienda"])
            .groupby("producto")["total_vendido"].sum()
            .sort_values(ascending=False)
        )

        section_card_open("Productos mas vendidos vs. menos vendidos", icono="🏆")
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**🔝 Top 10 mas vendidos**")
            fig = px.bar(ranking.head(10).sort_values(), orientation="h",
                         color_discrete_sequence=["#E30613"])
            fig.update_layout(showlegend=False, height=400, xaxis_title="Unidades vendidas",
                               yaxis_title="", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, width="stretch")
        with c2:
            st.markdown("**🔻 Top 10 menos vendidos**")
            fig = px.bar(ranking.tail(10).sort_values(), orientation="h",
                         color_discrete_sequence=["#9CA3AF"])
            fig.update_layout(showlegend=False, height=400, xaxis_title="Unidades vendidas",
                               yaxis_title="", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, width="stretch")
        section_card_close()

        section_card_open("Tendencia de ventas en el tiempo", icono="📈")
        tendencia = df_legible.groupby("fecha_venta")["cantidad_vendida"].sum().reset_index()
        fig = px.line(tendencia, x="fecha_venta", y="cantidad_vendida",
                       labels={"fecha_venta": "Fecha", "cantidad_vendida": "Unidades vendidas"})
        fig.update_traces(line_color="#E30613")
        fig.update_layout(height=320, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, width="stretch")
        section_card_close()

        section_card_open("Tabla de clasificacion por producto", icono="🗂️")
        tabla = (
            df_legible.drop_duplicates(subset=["producto", "tienda"])
            .groupby(["producto", "categoria"])
            .agg(total_vendido=("total_vendido", "sum"),
                 nivel_demanda=("nivel_demanda", lambda s: s.mode().iat[0] if not s.mode().empty else s.iloc[0]))
            .reset_index()
            .sort_values("total_vendido", ascending=False)
        )
        tabla["Clasificacion"] = tabla["nivel_demanda"].apply(badge_demanda)
        st.write(
            tabla[["producto", "categoria", "total_vendido", "Clasificacion"]]
            .rename(columns={"producto": "Producto", "categoria": "Categoria", "total_vendido": "Total vendido"})
            .to_html(escape=False, index=False),
            unsafe_allow_html=True,
        )
        section_card_close()

    with tab_reco:
        section_card_open(
            "Recomendaciones automaticas de reposicion de stock", icono="💡",
            subtitulo="Generadas a partir de los patrones detectados por el sistema."
        )
        recos = generar_recomendaciones(df_legible)
        if recos:
            for r in recos:
                st.markdown(f"""
                <div class="reco-card {r['tipo']}">
                    <div class="reco-title">{r['icono']} {r['titulo']}</div>
                    <div class="reco-text">{r['texto']}</div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No hay suficientes datos para generar recomendaciones.")
        section_card_close()

        section_card_open("Resumen ejecutivo", icono="📌",
                           subtitulo="Para incluir en el informe o presentacion final.")
        dist = df_legible.drop_duplicates(subset=["producto", "tienda"])["nivel_demanda"].value_counts()
        st.write(
            f"De un total de **{dist.sum()}** combinaciones producto-tienda analizadas, "
            f"**{dist.get('Alta', 0)}** se clasifican como alta demanda, "
            f"**{dist.get('Media', 0)}** como demanda media y "
            f"**{dist.get('Baja', 0)}** como baja demanda."
        )
        section_card_close()

        csv = df_legible.drop_duplicates(subset=["producto", "tienda"])[
            ["producto", "categoria", "tienda", "total_vendido", "nivel_demanda"]
        ].sort_values("total_vendido", ascending=False).to_csv(index=False)
        st.download_button(
            "⬇️  Descargar clasificacion completa (CSV)",
            data=csv, file_name="clasificacion_productos_tambo.csv", mime="text/csv",
        )


elif pagina == "🔮  5. Clasificar nuevo producto":
    hero(
        "Modulo 4",
        "Clasificacion y prediccion",
        "Ingresa las caracteristicas de una venta para predecir si el producto "
        "correspondiente sera de alta, media o baja demanda.",
    )

    if not st.session_state.modelos_entrenados:
        st.warning("⚠️ Primero debes entrenar los modelos en el modulo **3. Entrenamiento de modelos**.")
        st.stop()

    section_card_open("Caracteristicas de la venta", icono="📝")
    with st.form("form_prediccion"):
        c1, c2, c3 = st.columns(3)
        with c1:
            categoria = st.selectbox("Categoria", sorted(df_legible["categoria"].unique()))
            tienda = st.selectbox("Tienda", sorted(df_legible["tienda"].unique()))
        with c2:
            dia_semana = st.selectbox("Dia de la semana",
                                       ["Lunes", "Martes", "Miercoles", "Jueves", "Viernes", "Sabado", "Domingo"])
            temporada = st.selectbox("Temporada", sorted(df_legible["temporada"].unique()))
        with c3:
            promocion = st.selectbox("Promocion", sorted(df_legible["promocion"].unique()))
            hora_compra = st.slider("Hora de compra", 6, 23, 15)

        cantidad_estimada = st.slider("Cantidad vendida estimada (unidades por venta)", 1, 30, 5)
        promedio_7d = st.slider("Promedio de ventas (ultimos 7 dias)", 0.0, 30.0, 8.0)
        promedio_30d = st.slider("Promedio de ventas (ultimos 30 dias)", 0.0, 30.0, 7.0)

        modelo_elegido = st.radio("Modelo a utilizar", ["Random Forest", "Arbol de Decision"], horizontal=True)
        enviado = st.form_submit_button("🔮  Predecir nivel de demanda", type="primary")
    section_card_close()

    if enviado:
        dias_orden = ["Lunes", "Martes", "Miercoles", "Jueves", "Viernes", "Sabado", "Domingo"]
        idx_dia = dias_orden.index(dia_semana)

        scaler = resultado_prep["scaler"]
        valores_norm = scaler.transform([[cantidad_estimada, hora_compra, promedio_7d, promedio_30d]])[0]

        datos = {
            "cantidad_vendida_norm": valores_norm[0],
            "hora_compra_norm": valores_norm[1],
            "promedio_ventas_7d_norm": valores_norm[2],
            "promedio_ventas_30d_norm": valores_norm[3],
            "es_fin_de_semana": int(dia_semana in ("Sabado", "Domingo")),
            "es_campana_comercial": int(temporada in ("Navidad", "Fiestas Patrias")),
            "dia_semana_sin": np.sin(2 * np.pi * idx_dia / 7),
            "dia_semana_cos": np.cos(2 * np.pi * idx_dia / 7),
            f"cat_{categoria}": 1,
            f"tienda_{tienda}": 1,
            f"promo_{promocion}": 1,
            f"temp_{temporada}": 1,
        }

        modelo = st.session_state.rf if modelo_elegido == "Random Forest" else st.session_state.dt
        prediccion, probabilidades = predecir_nuevo_producto(modelo, st.session_state.X_cols, datos)

        color = {"Alta": "#E30613", "Media": "#F2A900", "Baja": "#6c757d"}[prediccion]
        st.markdown(
            f"<div style='padding:1.4rem;border-radius:18px;background:{color}1A;"
            f"border:2px solid {color};text-align:center; margin: 16px 0;'>"
            f"<div style='font-size:0.85rem;color:{color};font-weight:700;letter-spacing:.08em;"
            f"text-transform:uppercase;'>Resultado de la prediccion</div>"
            f"<h2 style='color:{color};margin:6px 0 0 0;'>Nivel de demanda: {prediccion}</h2></div>",
            unsafe_allow_html=True,
        )

        if probabilidades:
            section_card_open("Probabilidades por clase", icono="📊")
            prob_df = pd.DataFrame({"Nivel": list(probabilidades.keys()), "Probabilidad": list(probabilidades.values())})
            fig = px.bar(prob_df, x="Nivel", y="Probabilidad",
                         color="Nivel", color_discrete_map={"Alta": "#E30613", "Media": "#F2A900", "Baja": "#6c757d"})
            fig.update_layout(yaxis_tickformat=".0%", showlegend=False, height=300,
                               paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, width="stretch")
            section_card_close()

        if gemini_disponible():
            section_card_open("Recomendación de Gemini IA", icono="🤖")
            with st.spinner("Consultando Gemini..."):
                recomendacion = generar_recomendacion_gemini(
                    prediccion=prediccion,
                    producto_info={
                        "categoria": categoria,
                        "tienda": tienda,
                        "temporada": temporada,
                        "promocion": promocion,
                        "dia_semana": dia_semana,
                        "hora_compra": hora_compra,
                    },
                    probabilidades=probabilidades,
                )
            st.markdown(recomendacion)
            section_card_close()
        elif not gemini_disponible():
            st.caption("💡 Agrega tu API Key de Gemini en la barra lateral para obtener recomendaciones con IA.")


elif pagina == "🧩  6. Segmentacion (K-Means)":
    hero(
        "Modulo 3",
        "Segmentacion de productos con K-Means",
        "Agrupa productos con comportamientos de venta similares sin usar "
        "categorias predefinidas (aprendizaje no supervisado, seccion 3.3.4).",
    )

    if not st.session_state.modelos_entrenados:
        st.warning("⚠️ Primero debes entrenar los modelos en el modulo **3. Entrenamiento de modelos**.")
        st.stop()

    km_resultado = st.session_state.km_resultado
    df_km = km_resultado["df"]

    section_card_open("Parametros de segmentacion", icono="⚙️")
    n_clusters = st.slider("Numero de clusters", 2, 8, 4)
    section_card_close()

    if n_clusters != df_km["cluster"].nunique():
        with st.spinner("Recalculando clusters..."):
            st.session_state.km_resultado = entrenar_kmeans(df_modelo, n_clusters=n_clusters)
            km_resultado = st.session_state.km_resultado
            df_km = km_resultado["df"]

    pca = PCA(n_components=2, random_state=42)
    coords = pca.fit_transform(df_km[km_resultado["X_cols"]])
    df_plot = pd.DataFrame({
        "PCA 1": coords[:, 0], "PCA 2": coords[:, 1],
        "Cluster": df_km["cluster"].astype(str),
        "Producto": df_km["producto"] if "producto" in df_km.columns else df_legible["producto"],
    })

    section_card_open("Visualizacion de clusters (PCA)", icono="🧩")
    fig = px.scatter(
        df_plot.sample(min(2000, len(df_plot)), random_state=1),
        x="PCA 1", y="PCA 2", color="Cluster",
        hover_data=["Producto"],
        color_discrete_sequence=px.colors.qualitative.Set1,
    )
    fig.update_layout(height=480, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, width="stretch")
    section_card_close()

    section_card_open("Productos representativos por cluster", icono="🗂️")
    df_km_legible = df_km.copy()
    if "producto" not in df_km_legible.columns:
        df_km_legible["producto"] = df_legible["producto"].values
        df_km_legible["categoria"] = df_legible["categoria"].values

    for cluster_id in sorted(df_km_legible["cluster"].unique()):
        productos_cluster = df_km_legible[df_km_legible["cluster"] == cluster_id]["producto"].value_counts().head(6)
        with st.expander(f"Cluster {cluster_id} · {(df_km_legible['cluster'] == cluster_id).sum()} registros"):
            st.write(", ".join(productos_cluster.index.tolist()))
    section_card_close()


elif pagina == "🔁  7. Retroalimentacion":
    hero(
        "Modulo 6",
        "Retroalimentacion del sistema",
        "El sistema incorpora nuevos datos de ventas y reentrena los modelos "
        "para mantenerse actualizado y mejorar progresivamente su precision.",
    )

    section_card_open("Simular llegada de nuevos datos de ventas", icono="➕")
    dias_extra = st.slider("Dias adicionales de ventas a simular", 7, 90, 30)
    reentrenar_click = st.button("➕  Agregar nuevos datos y reentrenar", type="primary")
    section_card_close()

    if reentrenar_click:
        accuracy_anterior = (
            st.session_state.eval_rf["metricas"]["accuracy"]
            if st.session_state.modelos_entrenados else None
        )
        registros_anteriores = len(st.session_state.df_crudo)

        with st.spinner("Generando nuevos datos, reprocesando y reentrenando..."):
            nuevos = generar_dataset(n_dias=dias_extra, semillas_por_dia=60)
            st.session_state.df_crudo = pd.concat(
                [st.session_state.df_crudo, nuevos], ignore_index=True
            )
            st.session_state.resultado_prep = ejecutar_pipeline_completo(
                st.session_state.df_crudo
            )
            entrenar_todos_los_modelos()

        accuracy_nueva = st.session_state.eval_rf["metricas"]["accuracy"]
        st.session_state.mensaje_retroalimentacion = {
            "registros_agregados": len(nuevos),
            "registros_anteriores": registros_anteriores,
            "registros_totales": len(st.session_state.df_crudo),
            "accuracy_anterior": accuracy_anterior,
            "accuracy_nueva": accuracy_nueva,
            "dias": dias_extra,
        }
        st.rerun()

    mensaje = st.session_state.get("mensaje_retroalimentacion")
    if mensaje:
        st.success(
            f"✅ Se agregaron {mensaje['registros_agregados']:,} registros "
            f"({mensaje['dias']} días). El modelo fue reentrenado correctamente."
        )
        st.info(
            f"Registros: {mensaje['registros_anteriores']:,} → "
            f"{mensaje['registros_totales']:,}. "
            f"Exactitud Random Forest: "
            + (
                f"{mensaje['accuracy_anterior']:.1%} → "
                if mensaje["accuracy_anterior"] is not None else "sin medición previa → "
            )
            + f"{mensaje['accuracy_nueva']:.1%}."
        )
        if st.button("Cerrar confirmación", key="cerrar_mensaje_retroalimentacion"):
            st.session_state.mensaje_retroalimentacion = None
            st.rerun()

    if st.session_state.modelos_entrenados:
        kpi_grid([
            ("🎯", f"{st.session_state.eval_rf['metricas']['accuracy']:.1%}", "Exactitud actual (Random Forest)"),
            ("🧾", f"{len(st.session_state.df_crudo):,}", "Registros usados para entrenar"),
            ("📦", df_legible["producto"].nunique(), "Productos en el modelo"),
            ("🏬", df_legible["tienda"].nunique(), "Tiendas en el modelo"),
        ])
        st.caption(
            "Cada vez que el sistema recibe nuevos datos de ventas, ajusta sus modelos "
            "(seccion 'Modulo de retroalimentacion' del marco teorico), permitiendo que "
            "se adapte a cambios en el comportamiento del consumidor."
        )
    else:
        st.info("Entrena los modelos primero para ver metricas de retroalimentacion.")
