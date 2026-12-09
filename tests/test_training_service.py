from services import training_service


def test_entrenar_modelos_coordina_clasificacion_y_segmentacion(monkeypatch):
    datos = object()
    x_train, x_test = object(), object()
    y_train, y_test = object(), object()
    columnas = ["variable_1"]
    random_forest, arbol = object(), object()
    eval_rf, eval_dt, kmeans = object(), object(), object()

    monkeypatch.setattr(
        training_service,
        "dividir_datos",
        lambda df: (x_train, x_test, y_train, y_test, columnas),
    )
    monkeypatch.setattr(
        training_service,
        "entrenar_random_forest",
        lambda X, y: random_forest,
    )
    monkeypatch.setattr(
        training_service,
        "entrenar_arbol_decision",
        lambda X, y: arbol,
    )
    evaluaciones = iter([eval_rf, eval_dt])
    monkeypatch.setattr(
        training_service,
        "evaluar_modelo",
        lambda modelo, X, y: next(evaluaciones),
    )
    monkeypatch.setattr(
        training_service,
        "entrenar_kmeans",
        lambda df, n_clusters: kmeans,
    )

    resultado = training_service.entrenar_modelos(datos)

    assert resultado == {
        "rf": random_forest,
        "dt": arbol,
        "eval_rf": eval_rf,
        "eval_dt": eval_dt,
        "km_resultado": kmeans,
        "X_cols": columnas,
        "X_test": x_test,
        "y_test": y_test,
    }
