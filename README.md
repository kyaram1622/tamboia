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

El proyecto incorpora una API REST desarrollada con FastAPI, separada de la interfaz Streamlit y conectada a una base de datos mediante SQLAlchemy.

| Método | Endpoint | Función |
|---|---|---|
| GET | `/health` | Comprueba el estado del servicio (público) |
| POST | `/api/v1/auth/login` | Valida credenciales y devuelve un JWT |
| POST | `/api/v1/auth/change-password` | Cambia la contraseña propia e invalida JWT anteriores |
| POST | `/api/v1/users` | Crea cuentas de API (solo ADMIN) |
| POST | `/api/v1/recommendations` | Genera recomendaciones (ADMIN o ANALYST) |
| POST | `/api/v1/records` | Almacena un registro (ADMIN o ANALYST) |
| GET | `/api/v1/records` | Consulta registros paginados (ADMIN o ANALYST) |
| GET | `/api/v1/recommendations/stored` | Genera recomendaciones guardadas (ADMIN o ANALYST) |

La API utiliza SQLAlchemy para la persistencia y Alembic para gestionar los cambios del esquema. SQLite es la base predeterminada para desarrollo; mediante `DATABASE_URL` también se puede configurar PostgreSQL con el controlador psycopg. Las tablas se crean y actualizan mediante migraciones, no automáticamente al iniciar el servidor.

Antes de iniciar la API por primera vez, aplica el esquema de base de datos:

```bash
alembic upgrade head
```

Después, inicia la API localmente:

```bash
uvicorn api.main:app --reload
```

La documentación interactiva queda disponible en `http://127.0.0.1:8000/docs`.

### Configurar la autenticación

1. Copia `.env.example` a un archivo local llamado `.env`.
2. Define `JWT_SECRET_KEY` con un secreto aleatorio de al menos 32 caracteres.
3. Configura `API_ADMIN_USERNAME` y `API_ADMIN_PASSWORD` para crear el administrador inicial. La contraseña debe tener al menos 12 caracteres.
4. Inicia la API. El administrador se crea automáticamente si no existe.
5. Inicia sesión en `POST /api/v1/auth/login` con JSON y copia el `access_token`.
6. En Swagger, pulsa **Authorize** y pega el token como `Bearer <token>`.

Ejemplo de inicio de sesión:

```json
{
  "username": "admin_api",
  "password": "tu_clave_segura"
}
```

El administrador puede crear cuentas con `POST /api/v1/users`. Los roles disponibles son `ADMIN` y `ANALYST`. Las contraseñas se almacenan con hash Argon2 y los tokens JWT vencen en 30 minutos. La cuenta de demostración de Streamlit sigue separada de las cuentas de la API.

Cada usuario autenticado puede cambiar su contraseña mediante `POST /api/v1/auth/change-password`, enviando la contraseña actual y una nueva de 12 a 128 caracteres. El cambio invalida los JWT anteriores. Si se pierde el acceso a una cuenta, existe una herramienta local para restablecerla desde un entorno autorizado:

```bash
python -m scripts.reset_api_user_password
```

La herramienta solicita la cuenta y la nueva contraseña sin mostrarla en pantalla. Usa la misma variable `DATABASE_URL` que la API y aumenta la versión de credenciales para invalidar los tokens anteriores. No es un endpoint público. Consulta [la guía de seguridad de cuentas](docs/api-security.md) antes de usarla.

No reutilices contraseñas personales ni publiques el archivo `.env`. Para un despliegue público, configura secretos propios en el proveedor y utiliza PostgreSQL administrado con almacenamiento persistente.

## Tecnologías

| Tecnología | Uso |
|---|---|
| Python | Lenguaje principal |
| Streamlit | Interfaz web y navegación |
| scikit-learn | Modelos de clasificación, K-Means y métricas |
| Pandas y NumPy | Manipulación y preparación de datos |
| Plotly y Matplotlib | Visualización de resultados |
| python-dotenv | Configuración de variables de entorno |
| Alembic | Migraciones versionadas de base de datos |
| GitHub Actions | Ejecución automatizada de pruebas |
| Gemini API (opcional) | Funcionalidades complementarias de IA generativa |

## Estructura del proyecto

```text
tamboia/
├── .github/
│   └── workflows/
│       └── tests.yml          # Integración continua
├── assets/                    # Capturas y recursos visuales
├── migrations/                # Historial de migraciones Alembic
├── alembic.ini                # Configuración de migraciones
├── api/                       # API REST, esquemas y persistencia
│   ├── database.py             # Conexión y sesiones SQLAlchemy
│   ├── db_models.py            # Modelos de ventas y usuarios
│   ├── main.py                 # Rutas FastAPI
│   ├── persistence_service.py  # Operaciones de base de datos
│   └── security.py             # JWT, Argon2 y control por roles
├── services/                   # Servicios reutilizables
├── tests/                      # Pruebas automatizadas
│   ├── test_api.py
│   ├── test_api_auth.py
│   ├── test_api_persistence.py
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

La aplicación Streamlit se mantiene como interfaz de demostración. FastAPI ofrece una capa backend independiente, mientras que SQLAlchemy gestiona la persistencia de registros. Los módulos de análisis y recomendaciones se reutilizan desde los servicios de la API.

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
- La API incluye autenticación JWT, roles básicos y un límite temporal de intentos fallidos de inicio de sesión. El limitador actual guarda su estado en memoria del proceso; para varias instancias debe sustituirse por un almacén compartido. Antes de producción también se requieren rotación de secretos, recuperación de contraseña y auditoría.
- SQLite es la configuración local predeterminada; para un despliegue con varios usuarios se debe configurar una base de datos PostgreSQL administrada y persistente. Los cambios del esquema se gestionan con Alembic.
- La autenticación de Streamlit sigue siendo una demostración independiente; no debe confundirse con la autenticación del backend.
- Las recomendaciones son orientativas y no garantizan resultados comerciales.

## Autora

**Kyara** · [GitHub](https://github.com/kyaram1622)

---

Este repositorio es un proyecto de aprendizaje y portafolio. Las mejoras y decisiones técnicas se documentan mediante commits, ramas y Pull Requests.


## Despliegue de la API en Render

La API puede desplegarse como un servicio web independiente de Streamlit. El archivo `render.yaml` contiene la configuración inicial y `requirements-api.txt` instala solo las dependencias necesarias para el backend.

### Preparación

1. Crea una base de datos PostgreSQL administrada y persistente en el proveedor que elijas.
2. Copia la URL de conexión de PostgreSQL y configúrala como `DATABASE_URL` en el servicio. La API adapta automáticamente las direcciones `postgresql://` o `postgres://` al controlador Psycopg 3 instalado.
3. En Render, crea un Blueprint desde este repositorio y revisa los recursos y variables que propone `render.yaml`.
4. Configura `DATABASE_URL` antes del primer despliegue. Render generará `JWT_SECRET_KEY` y `API_ADMIN_PASSWORD`; consulta sus valores privados desde el panel del servicio y guárdalos en un gestor seguro.
5. Cuando el despliegue termine, comprueba `/health` y abre `/docs` para probar los endpoints.

El comando de inicio aplica las migraciones con Alembic antes de arrancar Uvicorn. La base de datos debe estar disponible en ese momento. No uses SQLite en el disco efímero de un servicio alojado para guardar datos que deban conservarse.

### Variables de entorno

| Variable | Uso |
|---|---|
| `DATABASE_URL` | URL de conexión a PostgreSQL persistente |
| `JWT_SECRET_KEY` | Clave privada para firmar tokens JWT |
| `API_ADMIN_USERNAME` | Usuario administrador inicial |
| `API_ADMIN_PASSWORD` | Contraseña inicial del administrador (mínimo 12 caracteres) |

El plan gratuito de un servicio web puede suspenderse por inactividad y no es adecuado para garantizar disponibilidad continua. Verifica los límites y posibles costos del proveedor antes de crear una base de datos o elegir un plan. Este despliegue no modifica la demo de Streamlit.
