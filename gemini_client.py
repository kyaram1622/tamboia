import os

import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

GEMINI_MODEL = "gemini-2.0-flash"
_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"


def _obtener_api_key() -> str:
    """Lee la clave desde Streamlit Secrets o, como alternativa, desde el entorno."""
    try:
        clave_secrets = st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        clave_secrets = ""

    return str(clave_secrets or os.getenv("GEMINI_API_KEY", "")).strip()


def gemini_disponible() -> bool:
    return bool(_obtener_api_key())


def _llamar_gemini(prompt: str) -> str:
    api_key = _obtener_api_key()
    if not api_key:
        return "Gemini no está configurado. Agrega GEMINI_API_KEY en Streamlit Secrets o en el archivo .env."

    try:
        r = requests.post(
            _URL,
            headers={"x-goog-api-key": api_key},
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=15,
        )
        if r.status_code == 429:
            return "⚠️ Se alcanzó el límite de solicitudes de Gemini. Inténtalo más tarde."
        r.raise_for_status()
        return r.json()["candidates"][0]["content"]["parts"][0]["text"]
    except requests.exceptions.Timeout:
        return "⚠️ Gemini no respondió a tiempo. Intenta de nuevo."
    except requests.exceptions.HTTPError as exc:
        status = exc.response.status_code if exc.response is not None else "desconocido"
        return f"⚠️ No se pudo completar la consulta a Gemini (HTTP {status}). Revisa la configuración de la API Key."
    except (KeyError, IndexError, TypeError, ValueError):
        return "⚠️ Gemini devolvió una respuesta con un formato inesperado."
    except requests.exceptions.RequestException:
        return "⚠️ No se pudo establecer conexión con Gemini. Intenta de nuevo."


def generar_recomendacion_gemini(prediccion: str, producto_info: dict, probabilidades: dict | None = None) -> str:
    proba_texto = ", ".join(f"{k}: {v:.1%}" for k, v in probabilidades.items()) if probabilidades else "No disponibles"
    prompt = f"""Eres un experto en retail e inventarios para tiendas de conveniencia en Perú (cadena Tambo+).

El sistema de Machine Learning clasificó un producto con estos datos:
- Nivel de demanda predicho: {prediccion}
- Categoría: {producto_info.get('categoria', 'N/A')}
- Tienda: {producto_info.get('tienda', 'N/A')}
- Temporada: {producto_info.get('temporada', 'N/A')}
- Promoción activa: {producto_info.get('promocion', 'N/A')}
- Día de la semana: {producto_info.get('dia_semana', 'N/A')}
- Hora de compra: {producto_info.get('hora_compra', 'N/A')}h
- Probabilidades del modelo: {proba_texto}

Genera una recomendación concisa (máximo 4 puntos) para el gerente de tienda sobre:
1. Gestión de stock e inventario
2. Estrategia de precios o promociones
3. Posicionamiento en góndola
4. Acción inmediata recomendada

Responde en español, directo y accionable. Sin introducciones largas."""
    return _llamar_gemini(prompt)


def generar_analisis_dashboard_gemini(metricas_resumen: dict) -> str:
    prompt = f"""Eres un analista de datos senior para Tambo+, cadena de tiendas de conveniencia en Perú.

Resumen del sistema de clasificación de ventas:
- Total de transacciones analizadas: {metricas_resumen.get('total_transacciones', 'N/A')}
- Productos de alta demanda: {metricas_resumen.get('alta', 'N/A')}
- Productos de demanda media: {metricas_resumen.get('media', 'N/A')}
- Productos de baja demanda: {metricas_resumen.get('baja', 'N/A')}
- Accuracy del mejor modelo: {metricas_resumen.get('accuracy', 'N/A')}
- Producto más vendido: {metricas_resumen.get('top_producto', 'N/A')}

Genera un análisis ejecutivo breve (3-4 oraciones) con los hallazgos más importantes y una recomendación estratégica para la dirección de Tambo+. Responde en español."""
    return _llamar_gemini(prompt)
