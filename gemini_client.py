import os
import requests
from dotenv import load_dotenv

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = "gemini-2.0-flash"
_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"


def gemini_disponible() -> bool:
    return bool(GEMINI_API_KEY)


def _llamar_gemini(prompt: str) -> str:
    try:
        r = requests.post(
            _URL,
            params={"key": GEMINI_API_KEY},
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=15,
        )
        if r.status_code == 429:
            return "⚠️ Límite diario de Gemini alcanzado. Vuelve a intentarlo mañana o usa otra API Key."
        r.raise_for_status()
        return r.json()["candidates"][0]["content"]["parts"][0]["text"]
    except requests.exceptions.Timeout:
        return "⚠️ Gemini no respondió a tiempo. Intenta de nuevo."
    except Exception as e:
        return f"⚠️ Error al consultar Gemini: {e}"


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
