# Tambo+ IA

Aplicación web de analítica de ventas que permite explorar datos, entrenar modelos de clasificación, segmentar registros y generar recomendaciones de apoyo para la reposición de productos.

<p align="left">
  <a href="https://tamboia-dwm8mksqdtvwqpcz2y9eaj.streamlit.app/"><img src="https://img.shields.io/badge/Demo-Streamlit-FF4B4B?logo=streamlit&logoColor=white" alt="Demo en Streamlit"></a>
  <a href="https://github.com/kyaram1622/tamboia/actions/workflows/tests.yml"><img src="https://github.com/kyaram1622/tamboia/actions/workflows/tests.yml/badge.svg?branch=main" alt="Pruebas automatizadas"></a>
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Streamlit-1.50%2B-FF4B4B?logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/scikit--learn-ML-F7931E?logo=scikitlearn&logoColor=white" alt="scikit-learn">
</p>

**[Probar aplicación](https://tamboia-dwm8mksqdtvwqpcz2y9eaj.streamlit.app/) · [Ver código fuente](https://github.com/kyaram1622/tamboia) · [Reportar un problema](https://github.com/kyaram1622/tamboia/issues)**

---

## Descripción

Tambo+ IA es un proyecto de analítica desarrollado con Python y Streamlit. Su objetivo es demostrar un flujo de trabajo que parte de datos de ventas, los prepara para el análisis, entrena modelos de aprendizaje automático y presenta resultados que pueden apoyar la revisión de la demanda y la reposición de productos.

El proyecto utiliza **datos simulados** y no está conectado a los sistemas internos ni a las ventas reales de Tambo+. Las predicciones y métricas son demostrativas; no deben interpretarse como resultados operativos de la empresa.

## Funcionalidades

- **Exploración de datos:** generación y consulta de registros simulados de ventas.
- **Preprocesamiento:** limpieza, transformación y preparación de variables.
- **Clasificación:** entrenamiento y comparación de Random Forest y Árbol de Decisión.
- **Evaluación:** métricas de clasificación, matrices de confusión y visualizaciones.
- **Predicción:** clasificación del nivel de demanda de un producto nuevo (alto, medio o bajo).
- **Segmentación:** agrupación de registros mediante K-Means y visualización PCA.
- **Retroalimentación:** simulación de nuevos registros y reentrenamiento de los modelos.
- **Recomendaciones:** indicadores y sugerencias de apoyo para revisar la reposición.
- **Integración opcional con Gemini:** funciones complementarias disponibles cuando se configura una clave API.

## Demo

La aplicación está publicada en Streamlit Community Cloud:

**[Abrir Tambo+ IA](https://tamboia-dwm8mksqdtvwqpcz2y9eaj.streamlit.app/)**

La demo utiliza información ficticia. La autenticación incluida también es de demostración y no protege información sensible ni está diseñada para producción.

## Capturas de pantalla

### Resumen
![Vista general de Tambo+ IA](assets/resumen.png)

### Entrenamiento de modelos
![Entrenamiento de modelos](assets/entrenamiento.png)

### Importancia de variables
![Importancia de variables](assets/importancia-variables.png)

### Clasificación de productos
![Clasificación de productos](assets/clasificacion.png)

### Resultados
![Resultados y visualizaciones](assets/resultados.png)

## API backend

El proyecto incluye una API REST inicial desarrollada con FastAPI, independiente de la interfaz Streamlit.

- `GET /health`: comprueba que la API está activa.
- `POST /api/v1/recommendations`: recibe registros de ventas en formato JSON y devuelve recomendaciones basadas en los campos requeridos.

Para iniciar la API localmente:

```bash
uvicorn api.main:app --reload
```

La documentación interactiva queda disponible en `http://127.0.0.1:8000/docs`.

Esta API es una primera integración y no sustituye todavía la aplicación Streamlit ni incorpora persistencia de datos o autenticación.

## Tecnologías

| Tecnología | Uso |
|---|---|
| Python | Lenguaje principal |
| Streamlit | Interfaz web y navegación |
| scikit-learn | Modelos de clasificación, K-Means y métricas |
| Pandas y NumPy | Manipulación y preparación de datos |
| Plotly y Matplotlib | Visualización de resultados |
| python-dotenv | Configuración de variables de entorno |
| GitHub Actions | Ejecución automatizada de pruebas |
| Gemini API (opcional) | Funcionalidades complementarias de IA generativa |

## Estructura del proyecto

```text
tamboia/
├── .github/
│   └── workflows/
│       └── tests.yml          # Integración continua
├── assets/                    # Capturas y recursos visuales
├── tests/                     # Pruebas automatizadas
│   ├── test_pipeline.py
│   └── test_recommendations.py
├── app.py                     # Interfaz y flujo principal de Streamlit
├── auth.py                    # Autenticación de demostración
├── data_generator.py          # Generación de datos simulados
├── preprocessing.py           # Limpieza y transformación
├── models.py                  # Entrenamiento y evaluación
├── recommendations.py         # Reglas de recomendación
├── gemini_client.py           # Cliente opcional de Gemini
├── requirements.txt           # Dependencias
├── .env.example               # Variables de entorno de ejemplo
└── README.md
```

La aplicación utiliza Streamlit como capa de presentación. Los procesos de generación de datos, preprocesamiento, modelado y recomendaciones están organizados en módulos Python independientes. La separación entre una API backend y la interfaz web no forma parte de la arquitectura actual.

## Ejecución local

### Requisitos

- Python 3.11 o superior.
- Git.

### 1. Clonar el repositorio

```bash
git clone https://github.com/kyaram1622/tamboia.git
cd tamboia
```

### 2. Crear un entorno virtual

**Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instalar dependencias

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Ejecutar la aplicación

```bash
streamlit run app.py
```

Abre la dirección que indique Streamlit, normalmente [http://localhost:8501](http://localhost:8501).

## Ejecutar las pruebas

El proyecto utiliza pytest y GitHub Actions para ejecutar las pruebas en cada Pull Request dirigido a `main`.

Instala pytest si todavía no está disponible:

```bash
pip install pytest
```

Ejecuta la suite desde la raíz del proyecto:

```bash
pytest -q
```

El resultado de la integración continua puede consultarse en la pestaña [Actions](https://github.com/kyaram1622/tamboia/actions).

## Configuración opcional de Gemini

La integración con Gemini es opcional. Para habilitarla:

1. Copia `.env.example` y crea un archivo local llamado `.env`.
2. Configura tu clave en la variable `GEMINI_API_KEY`.
3. Mantén el archivo `.env` fuera del control de versiones.
4. En Streamlit Community Cloud, configura la clave desde **App settings → Secrets**.

Ejemplo de secreto:

```toml
GEMINI_API_KEY = "tu_clave_api"
```

No compartas claves API en el código, commits, capturas o documentación pública. La aplicación puede utilizar sus funcionalidades principales sin configurar Gemini.

## Datos y metodología

El conjunto de datos es generado por el propio proyecto. Incluye variables de producto, categoría, tienda, fecha, horario, temporada, promoción y cantidad vendida. El generador utiliza una semilla para facilitar la reproducibilidad.

La partición de entrenamiento y prueba agrupa los registros por combinación de producto y tienda para evitar que una misma combinación aparezca en ambos conjuntos. La proporción es aproximadamente 80/20. Las variables de promedio móvil se calculan utilizando registros anteriores.

La etiqueta de nivel de demanda se obtiene a partir del total vendido por producto y tienda durante el periodo simulado. Los cuantiles que definen las categorías se calculan sobre el conjunto completo antes de la partición. Por ello, las métricas deben entenderse como una evaluación demostrativa de esa clasificación y **no como una medición de pronóstico sobre ventas futuras**.

## Limitaciones conocidas

- No se utilizan datos reales de Tambo+ ni existe conexión con sus sistemas internos.
- Las métricas dependen de las reglas y distribuciones del generador de datos.
- La autenticación es demostrativa y no debe utilizarse para proteger información real.
- La aplicación actual está construida como una aplicación Streamlit; todavía no expone una API REST independiente.
- Las recomendaciones son orientativas y no garantizan resultados comerciales.

## Autora

**Kyara** · [GitHub](https://github.com/kyaram1622)

---

Este repositorio es un proyecto de aprendizaje y portafolio. Las mejoras y decisiones técnicas se documentan mediante commits, ramas y Pull Requests.
