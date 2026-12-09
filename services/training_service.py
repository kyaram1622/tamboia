"""Servicios de entrenamiento de modelos, independientes de Streamlit."""

from models import (
    dividir_datos,
    entrenar_random_forest,
    entrenar_arbol_decision,
    evaluar_modelo,
    entrenar_kmeans,
)


def entrenar_modelos(df):
    """Entrena los modelos de clasificación y segmentación para un DataFrame."""
    X_train, X_test, y_train, y_test, X_cols = dividir_datos(df)

    rf = entrenar_random_forest(X_train, y_train)
    eval_rf = evaluar_modelo(rf, X_test, y_test)

    dt = entrenar_arbol_decision(X_train, y_train)
    eval_dt = evaluar_modelo(dt, X_test, y_test)

    km_resultado = entrenar_kmeans(df, n_clusters=4)

    return {
        "rf": rf,
        "dt": dt,
        "eval_rf": eval_rf,
        "eval_dt": eval_dt,
        "km_resultado": km_resultado,
        "X_cols": X_cols,
        "X_test": X_test,
        "y_test": y_test,
    }
