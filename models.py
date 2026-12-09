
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

    Se conserva una partición estratificada aleatoria como alternativa
    para dataframes antiguos que no incluyan la columna de agrupación.
    """
    X_cols = obtener_variables_predictoras(df)
    X = df[X_cols]
    y = df["nivel_demanda"]

    if "grupo_producto_tienda" in df.columns:
        n_splits = max(2, round(1 / test_size))
        splitter = StratifiedGroupKFold(
            n_splits=n_splits,
            shuffle=True,
            random_state=random_state,
        )
        train_idx, test_idx = next(
            splitter.split(X, y, groups=df["grupo_producto_tienda"])
        )
        X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
        y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]
    else:
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )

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
    Realiza una prediccion para un producto nuevo a partir de un
    diccionario de caracteristicas (Modulo de clasificacion y prediccion).
    Las columnas no especificadas se completan con 0.
    """
    fila = {col: 0 for col in X_cols}
    fila.update({k: v for k, v in datos_dict.items() if k in fila})
    X_nuevo = pd.DataFrame([fila])[X_cols]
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
