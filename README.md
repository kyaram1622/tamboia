# Sistema Inteligente Tambo+ — Clasificación de Productos más Vendidos

Aplicación web desarrollada en **Python + Streamlit** que implementa el sistema
inteligente descrito en el informe del proyecto formativo (LRPD II — Sistemas
Inteligentes): clasificación de los productos más vendidos en las tiendas
Tambo+ mediante **Machine Learning** (Random Forest, Árboles de Decisión y
K-Means).

> **🎨 Versión 2 — interfaz rediseñada.** Se modernizó todo el diseño visual:
> encabezados tipo "hero" con degradado, tarjetas KPI, navegación lateral
> estilo "pills" con indicador de estado del pipeline, badges de colores para
> Alta/Media/Baja demanda y un nuevo módulo de **recomendaciones de
> reposición de stock** dentro de "4. Resultados y recomendaciones". La
> lógica de Machine Learning (modelos, métricas, preprocesamiento) no cambió.

## 📁 Estructura del proyecto

```
tambo_ia/
├── app.py              # Aplicación web (Streamlit) - interfaz principal (rediseñada)
├── data_generator.py   # Módulo de adquisición de datos (dataset simulado)
├── preprocessing.py    # Módulo de preprocesamiento (6 fases)
├── recommendations.py  # Módulo de recomendaciones de reposición de stock (NUEVO)
├── models.py            # Módulo de aprendizaje automático y evaluación
├── requirements.txt     # Dependencias del proyecto
└── README.md             # Este archivo
```

## ⚙️ Instalación

1. Asegúrate de tener **Python 3.9 o superior** instalado.
2. (Recomendado) Crea un entorno virtual:

   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Mac/Linux:
   source venv/bin/activate
   ```

3. Instala las dependencias:

   ```bash
   pip install -r requirements.txt
   ```

## ▶️ Ejecución

Desde la carpeta del proyecto, ejecuta:

```bash
streamlit run app.py
```

Esto abrirá automáticamente la aplicación en tu navegador en
`http://localhost:8501`. Si no se abre solo, copia esa dirección en tu navegador.

## 🧭 Cómo usar la aplicación

La barra lateral izquierda contiene los módulos del sistema, en el mismo
orden en que se describen en el Capítulo III del informe:

1. **🏠 Resumen del proyecto** — vista general y métricas generales.
2. **📥 Adquisición de datos** — explora el dataset simulado de ventas.
3. **🧹 Preprocesamiento** — revisa las 6 fases de limpieza y transformación.
4. **🤖 Entrenamiento de modelos** — presiona el botón **"Entrenar modelos"**
   para ejecutar Random Forest, Árbol de Decisión y K-Means.
5. **📊 Resultados y evaluación** — métricas (Accuracy, Precision, Recall,
   F1-Score), matrices de confusión y gráficos comparativos.
6. **🔮 Clasificar nuevo producto** — formulario interactivo para predecir
   el nivel de demanda (Alta/Media/Baja) de un producto a partir de sus
   características.
7. **🧩 Segmentación (K-Means)** — visualización de los clústeres de
   productos con comportamientos de venta similares (proyección PCA en 2D).
8. **🔁 Retroalimentación** — simula la llegada de nuevos datos de ventas y
   reentrena el sistema automáticamente.

> ⚠️ Debes presionar **"Entrenar modelos"** en el paso 4 antes de poder usar
> los módulos 5, 6, 7 y 8.

## 📌 Notas importantes

- El dataset es **simulado**, ya que Tambo es una empresa privada y no se
  tuvo acceso a información real de ventas (limitación declarada en el
  Capítulo I del informe). El generador (`data_generator.py`) crea un
  conjunto de datos coherente con patrones realistas de consumo (temporada,
  día de la semana, horario, promociones, popularidad por producto).
- Cada vez que presionas **"🔄 Regenerar dataset simulado"** en la barra
  lateral, se crea un nuevo conjunto de datos aleatorio (debes volver a
  entrenar los modelos).
- Para usar datos reales de ventas, reemplaza la función `generar_dataset()`
  en `data_generator.py` por la carga de tu propio archivo CSV con las
  mismas columnas (`producto`, `categoria`, `tienda`, `fecha_venta`,
  `dia_semana`, `temporada`, `hora_compra`, `promocion`, `cantidad_vendida`).

## 🛠️ Tecnologías utilizadas

- **Python 3** — lenguaje principal
- **Streamlit** — interfaz web interactiva
- **Scikit-learn** — Random Forest, Árbol de Decisión, K-Means, métricas
- **Pandas / NumPy** — manipulación y procesamiento de datos
- **Plotly** — visualizaciones interactivas
