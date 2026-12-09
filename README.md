# Sistema Inteligente Tambo+  
### Clasificación de productos y apoyo a la reposición de stock

Aplicación web desarrollada con **Python y Streamlit** para explorar datos de ventas, entrenar modelos de aprendizaje automático y clasificar productos según su nivel de demanda. El proyecto forma parte del LRPD final del curso de Sistemas Inteligentes.

<p align="left">
  <img src="https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/Scikit--learn-Machine%20Learning-F7931E?logo=scikitlearn&logoColor=white" alt="Scikit-learn">
  <img src="https://img.shields.io/badge/Pandas-Data%20Analysis-150458?logo=pandas&logoColor=white" alt="Pandas">
  <img src="https://img.shields.io/badge/Plotly-Visualizations-3F4F75?logo=plotly&logoColor=white" alt="Plotly">
</p>

---

## Descripción

El sistema permite trabajar con un conjunto de datos de ventas, realizar su preprocesamiento y comparar distintos modelos de Machine Learning. También incluye una sección para clasificar nuevos productos y otra para generar recomendaciones relacionadas con la reposición de stock.

La aplicación utiliza un **dataset simulado**. No representa ventas reales de las tiendas Tambo+, ya que no se contó con acceso a esa información.

## Vistas de la aplicación

A continuación se muestran algunas pantallas de los módulos desarrollados:

### Resumen del proyecto

![Pantalla de resumen de Tambo+](assets/resumen.png)

### Entrenamiento de modelos

![Módulo de entrenamiento de modelos](assets/entrenamiento.png)

### Importancia de variables

![Gráfico de importancia de variables](assets/importancia-variables.png)

### Clasificación de productos

![Módulo de clasificación de productos](assets/clasificacion.png)

### Resultados y visualizaciones

![Gráficos de resultados del sistema](assets/resultados.png)

## Funcionalidades

- **Resumen del proyecto:** vista general de la aplicación y sus indicadores.
- **Adquisición de datos:** generación y exploración de datos simulados de ventas.
- **Preprocesamiento:** ejecución de seis fases de limpieza y transformación.
- **Entrenamiento:** ejecución de Random Forest y Árbol de Decisión para clasificación, además de K-Means para segmentación.
- **Evaluación:** consulta de métricas como Accuracy, Precision, Recall y F1-Score, además de matrices de confusión y gráficos comparativos.
- **Clasificación:** predicción del nivel de demanda de un producto (Alta, Media o Baja).
- **Segmentación:** agrupación de productos con comportamientos de venta similares mediante K-Means y visualización PCA en 2D.
- **Retroalimentación:** simulación de nuevos datos y reentrenamiento de los modelos.
- **Recomendaciones:** apoyo para identificar necesidades de reposición de stock.

## Tecnologías utilizadas

| Tecnología | Uso |
|---|---|
| Python | Lenguaje principal |
| Streamlit | Interfaz web |
| Scikit-learn | Modelos de Machine Learning y métricas |
| Pandas y NumPy | Manipulación y procesamiento de datos |
| Plotly | Gráficos y visualizaciones |
| Matplotlib | Visualizaciones |
| Requests | Solicitudes HTTP |
| python-dotenv | Gestión de variables de entorno |

## Estructura del proyecto

```text
tamboia/
├── .github/workflows/        # Automatización de pruebas con GitHub Actions
│   └── tests.yml
├── tests/                    # Pruebas automatizadas
│   └── test_pipeline.py
├── assets/                   # Capturas de pantalla del sistema
│   ├── resumen.png
│   ├── entrenamiento.png
│   ├── importancia-variables.png
│   ├── clasificacion.png
│   └── resultados.png
├── app.py                    # Aplicación principal de Streamlit
├── auth.py                   # Módulo de autenticación
├── data_generator.py         # Generación del conjunto de datos simulado
├── preprocessing.py          # Limpieza y transformación de datos
├── models.py                 # Entrenamiento y evaluación de modelos
├── recommendations.py        # Recomendaciones de reposición
├── gemini_client.py          # Cliente para integración con Gemini
├── logo-tambo.png            # Recurso gráfico
├── requirements.txt          # Dependencias del proyecto
├── .env.example              # Ejemplo de configuración local
└── README.md                 # Documentación
```

## Requisitos previos

- Python 3.10 o superior.
- Git (opcional, para clonar el repositorio).

## Instalación y ejecución

1. Clona el repositorio:

   ```bash
   git clone https://github.com/kyaram1622/tamboia.git
   cd tamboia
   ```

2. Crea y activa un entorno virtual:

   **Windows (PowerShell):**
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

   **macOS / Linux:**
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

3. Instala las dependencias:

   ```bash
   pip install -r requirements.txt
   ```

4. Inicia la aplicación:

   ```bash
   streamlit run app.py
   ```

5. Abre en el navegador la dirección local que muestra Streamlit, normalmente:

   ```text
   http://localhost:8501
   ```


## Despliegue en Streamlit Community Cloud

La interfaz está desarrollada con Streamlit, por lo que el despliegue recomendado es **Streamlit Community Cloud**.

1. Sube los cambios a la rama `main` de GitHub.
2. Ingresa a [Streamlit Community Cloud](https://share.streamlit.io/) e inicia sesión con GitHub.
3. Selecciona **Create app** y el repositorio `kyaram1622/tamboia`.
4. Elige la rama `main` y el archivo principal `app.py`.
5. En **Advanced settings → Secrets**, agrega la clave de Gemini si deseas habilitar esa integración:

   ```toml
   GEMINI_API_KEY = "TU_CLAVE_DE_GEMINI"
   ```

6. Pulsa **Deploy** y espera a que Streamlit instale las dependencias de `requirements.txt`.

La aplicación puede ejecutarse sin configurar Gemini; en ese caso, los módulos que no dependen de esa integración siguen disponibles. No publiques claves en el repositorio ni en capturas de pantalla.


## Acceso de demostración

La aplicación incluye tres perfiles de demostración para probar la navegación según el rol:

| Usuario | Rol |
|---|---|
| admin | Administrador |
| analista | Analista de Datos |
| gerente | Gerente de Tienda |

Las contraseñas de demostración se muestran en la pantalla de inicio de sesión. El formulario limita los intentos fallidos dentro de la sesión actual del navegador. Estas cuentas son públicas y únicamente sirven para probar el proyecto con datos simulados; no deben utilizarse para proteger información real ni reutilizarse en otros servicios. El control de intentos por sesión no sustituye un limitador centralizado por usuario o dirección IP. El mecanismo de autenticación es demostrativo y no está diseñado para producción.

## Configuración opcional de Gemini

La integración con Gemini es opcional. Para activarla, configura la variable `GEMINI_API_KEY` en el entorno local o en los secretos de Streamlit.

**Opción 1: archivo .env local**

1. Copia `.env.example` a un archivo llamado `.env`.
2. Reemplaza el valor de ejemplo por tu propia clave.
3. No subas el archivo `.env` a GitHub.

**Opción 2: Streamlit Community Cloud**

En la configuración de la aplicación, agrega `GEMINI_API_KEY` en la sección **Secrets**. No escribas la clave directamente en el código fuente.

Si no se configura la clave, el resto de los módulos puede utilizarse sin las recomendaciones generadas por Gemini.

## Flujo de uso

1. Revisa el resumen del proyecto.
2. Genera o consulta el dataset simulado.
3. Ejecuta el preprocesamiento.
4. Entra al módulo de entrenamiento y presiona **Entrenar modelos**.
5. Consulta los resultados y las métricas de evaluación.
6. Prueba la clasificación de un nuevo producto.
7. Explora la segmentación y las recomendaciones de reposición.

> **Importante:** entrena los modelos antes de utilizar los módulos de resultados, clasificación, segmentación y retroalimentación.

## Consideraciones sobre los datos

El conjunto de datos es simulado porque no se dispuso de registros reales de ventas de Tambo+. Su generador utiliza variables como producto, categoría, tienda, fecha, día de la semana, temporada, horario, promoción y cantidad vendida.

El generador utiliza una semilla fija por defecto para facilitar la reproducibilidad y toma la fecha actual como cierre del periodo simulado. Se puede cambiar la semilla o indicar otra fecha final al llamar a `generar_dataset`. Cada vez que se regenera el dataset, es necesario volver a ejecutar el preprocesamiento y entrenar los modelos.

## Validación de los modelos

La partición de entrenamiento y prueba se realiza mediante grupos de producto y tienda. Así, los registros de una misma combinación permanecen en un solo conjunto y la evaluación comprueba cómo responde el modelo ante combinaciones que no estuvieron en el entrenamiento. La proporción configurada es aproximadamente 80% para entrenamiento y 20% para prueba. Los promedios móviles se calculan con registros anteriores y no incluyen la venta del día que se está evaluando.

La etiqueta `nivel_demanda` se construye a partir del total vendido por producto y tienda durante todo el periodo simulado. Los puntos de corte de demanda baja, media y alta se calculan con los cuantiles del conjunto completo antes de realizar la partición. Por ello, la evaluación debe entenderse como una demostración sobre categorías definidas para ese periodo, no como una medición independiente de la capacidad de anticipar ventas futuras. Para evaluar pronósticos futuros sería necesario definir las categorías y separar los datos respetando el orden del tiempo.

## Alcance y limitaciones

Los resultados dependen de los datos simulados y de las reglas utilizadas para generarlos. Las métricas y predicciones permiten demostrar el funcionamiento del proyecto, pero no representan resultados validados con ventas reales ni garantizan el comportamiento de las tiendas Tambo+. La autenticación también es demostrativa y no debe utilizarse para proteger información real.

## Autora

**Kyara**  
GitHub: [@kyaram1622](https://github.com/kyaram1622)

---
