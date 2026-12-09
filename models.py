
import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold, train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.cluster import KMeans
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, classification_report,
)

VARIABLES_MODELO_BASE = [
    "cantidad_vendida_norm", "hora_compra_norm",
    "promedio_ventas_7d_norm", "promedio_ventas_30d_norm",
    "es_fin_de_semana", "es_campana_comercial",
    "dia_semana_sin", "dia_semana_cos",
]


def _columnas_dummy(df: pd.DataFrame, prefijos):
    return [c for c in df.columns if any(c.startswith(p) for p in prefijos)]


def obtener_variables_predictoras(df: pd.DataFrame):
    """Arma la lista final de columnas predictoras: variables base + dummies."""
    dummies = _columnas_dummy(df, ["cat_", "tienda_", "promo_", "temp_"])
    return [c for c in VARIABLES_MODELO_BASE if c in df.columns] + dummies


def dividir_datos(df: pd.DataFrame, test_size: float = 0.2, random_state: int = 42):
    """
    Divide los datos evitando que registros de una misma combinación
    producto-tienda aparezcan tanto en entrenamiento como en prueba.
    """
    if not isinstance(df, pd.DataFrame):
        raise TypeError("df debe ser un pandas.DataFrame.")
    if df.empty:
        raise ValueError("No se puede dividir un conjunto de datos vacío.")
    if not 0 < test_size < 1:
        raise ValueError("test_size debe ser mayor que 0 y menor que 1.")
    if "nivel_demanda" not in df.columns:
        raise ValueError("Falta la columna objetivo 'nivel_demanda'.")

    X_cols = obtener_variables_predictoras(df)
    if not X_cols:
        raise ValueError(
            "No se encontraron variables predictoras. Ejecuta primero el preprocesamiento."
        )

    X = df[X_cols].copy()
    y = df["nivel_demanda"].copy()
    if y.isna().any():
        raise ValueError("La columna 'nivel_demanda' contiene valores nulos.")
    if y.nunique() < 2:
        raise ValueError("Se necesitan al menos dos niveles de demanda para entrenar.")
    if X.isna().any().any():
        raise ValueError("Las variables predictoras contienen valores nulos.")
    if not all(pd.api.types.is_numeric_dtype(X[col]) for col in X.columns):
        raise ValueError("Todas las variables predictoras deben ser numéricas.")

    if "grupo_producto_tienda" in df.columns:
        grupos = df["grupo_producto_tienda"]
        if grupos.isna().any():
            raise ValueError("La columna 'grupo_producto_tienda' contiene valores nulos.")
        n_grupos = grupos.nunique()
        n_splits = max(2, round(1 / test_size))
        if n_grupos < n_splits:
            raise ValueError(
                f"La partición agrupada necesita al menos {n_splits} grupos "
                f"producto-tienda; se encontraron {n_grupos}."
            )
        splitter = StratifiedGroupKFold(
            n_splits=n_splits,
            shuffle=True,
            random_state=random_state,
        )
        try:
            train_idx, test_idx = next(
                splitter.split(X, y, groups=grupos)
            )
        except ValueError as exc:
            raise ValueError(
                "No fue posible crear una partición estratificada por producto-tienda. "
                "Revisa la cantidad de grupos y la distribución de los niveles de demanda."
            ) from exc
        X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
        y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]
    else:
        try:
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=test_size, random_state=random_state, stratify=y
            )
        except ValueError as exc:
            raise ValueError(
                "No fue posible dividir los datos de forma estratificada. "
                "Se necesitan suficientes registros de cada nivel de demanda."
            ) from exc

    if X_train.empty or X_test.empty:
        raise ValueError("La partición produjo un conjunto de entrenamiento o prueba vacío.")

    return X_train, X_test, y_train, y_test, X_cols


def entrenar_random_forest(X_train, y_train, n_estimators=200, max_depth=12, random_state=42):
    modelo = RandomForestClassifier(
        n_estimators=n_estimators,
        max_depth=max_depth,
        random_state=random_state,
        n_jobs=-1,
    )
    modelo.fit(X_train, y_train)
    return modelo


def entrenar_arbol_decision(X_train, y_train, max_depth=6, random_state=42):
    modelo = DecisionTreeClassifier(max_depth=max_depth, random_state=random_state)
    modelo.fit(X_train, y_train)
    return modelo


def entrenar_logistic_regression(X_train, y_train, max_iter=1000, random_state=42):
    modelo = LogisticRegression(max_iter=max_iter, random_state=random_state, n_jobs=-1)
    modelo.fit(X_train, y_train)
    return modelo


def entrenar_knn(X_train, y_train, n_neighbors=7):
    modelo = KNeighborsClassifier(n_neighbors=n_neighbors, n_jobs=-1)
    modelo.fit(X_train, y_train)
    return modelo


def evaluar_modelo(modelo, X_test, y_test, etiquetas=("Alta", "Media", "Baja")):
    
    y_pred = modelo.predict(X_test)

    metricas = {
        "accuracy": accuracy_score(y_test, y_pred),
        "precision": precision_score(y_test, y_pred, average="macro", zero_division=0),
        "recall": recall_score(y_test, y_pred, average="macro", zero_division=0),
        "f1_score": f1_score(y_test, y_pred, average="macro", zero_division=0),
    }

    etiquetas_presentes = [e for e in etiquetas if e in set(y_test) | set(y_pred)]
    matriz = confusion_matrix(y_test, y_pred, labels=etiquetas_presentes)
    reporte = classification_report(y_test, y_pred, output_dict=True, zero_division=0)

    return {
        "metricas": metricas,
        "matriz_confusion": matriz,
        "etiquetas": etiquetas_presentes,
        "reporte": reporte,
        "y_pred": y_pred,
    }


def entrenar_kmeans(df: pd.DataFrame, n_clusters: int = 4, random_state: int = 42):
    """
    Entrena K-Means sobre el conjunto completo (no supervisado), agrupando
    productos segun patrones de venta similares, tal como se describe
    en la seccion 3.3.4 del informe.
    """
    X_cols = obtener_variables_predictoras(df)
    X = df[X_cols]

    modelo = KMeans(n_clusters=n_clusters, random_state=random_state, n_init=10)
    clusters = modelo.fit_predict(X)

    df_resultado = df.copy()
    df_resultado["cluster"] = clusters

    return {"modelo": modelo, "df": df_resultado, "X_cols": X_cols}


def importancia_variables(modelo, columnas, top_n=10):
    """Extrae las variables mas importantes del modelo (Random Forest / Arbol)."""
    importancias = pd.Series(modelo.feature_importances_, index=columnas)
    return importancias.sort_values(ascending=False).head(top_n)


def predecir_nuevo_producto(modelo, X_cols, datos_dict: dict):
    """
    Valida y ordena las caracteristicas de un producto antes de predecir.
    Las variables base son obligatorias; las dummies no seleccionadas valen 0.
    """
    if not isinstance(datos_dict, dict):
        raise TypeError("datos_dict debe ser un diccionario de características.")
    if not X_cols:
        raise ValueError("X_cols no puede estar vacío.")
    if len(X_cols) != len(set(X_cols)):
        raise ValueError("X_cols contiene nombres de columnas duplicados.")

    columnas_modelo = getattr(modelo, "feature_names_in_", None)
    if columnas_modelo is not None and list(columnas_modelo) != list(X_cols):
        raise ValueError(
            "Las columnas recibidas no coinciden con las utilizadas para entrenar el modelo."
        )

    columnas_requeridas = [
        col for col in X_cols
        if col in VARIABLES_MODELO_BASE
    ]
    faltantes = [col for col in columnas_requeridas if col not in datos_dict]
    if faltantes:
        raise ValueError(
            "Faltan variables obligatorias para la predicción: "
            + ", ".join(faltantes)
        )

    desconocidas = [col for col in datos_dict if col not in X_cols]
    if desconocidas:
        raise ValueError(
            "Se recibieron variables que el modelo no reconoce: "
            + ", ".join(desconocidas)
        )

    fila = {col: 0 for col in X_cols}
    fila.update(datos_dict)
    X_nuevo = pd.DataFrame([fila], columns=X_cols)

    try:
        X_nuevo = X_nuevo.apply(pd.to_numeric, errors="raise")
    except (TypeError, ValueError) as exc:
        raise ValueError("Todas las características de la predicción deben ser numéricas.") from exc

    valores = X_nuevo.to_numpy(dtype=float)
    if not np.isfinite(valores).all():
        raise ValueError("Las características no pueden contener valores nulos o infinitos.")

    prediccion = modelo.predict(X_nuevo)[0]
    probabilidades = None
    if hasattr(modelo, "predict_proba"):
        probabilidades = dict(zip(modelo.classes_, modelo.predict_proba(X_nuevo)[0]))
    return prediccion, probabilidades


if __name__ == "__main__":
    from data_generator import generar_dataset
    from preprocessing import ejecutar_pipeline_completo

    crudo = generar_dataset()
    resultado_prep = ejecutar_pipeline_completo(crudo)
    df = resultado_prep["df_preprocesado"]

    X_train, X_test, y_train, y_test, X_cols = dividir_datos(df)

    rf = entrenar_random_forest(X_train, y_train)
    eval_rf = evaluar_modelo(rf, X_test, y_test)
    print("Random Forest:", eval_rf["metricas"])

    dt = entrenar_arbol_decision(X_train, y_train)
    eval_dt = evaluar_modelo(dt, X_test, y_test)
    print("Arbol de Decision:", eval_dt["metricas"])

    km = entrenar_kmeans(df)
    print("K-Means clusters generados:", km["df"]["cluster"].nunique())
