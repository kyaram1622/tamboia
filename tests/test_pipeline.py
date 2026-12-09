from datetime import datetime

import pandas as pd

from data_generator import generar_dataset
from models import dividir_datos, entrenar_random_forest
from preprocessing import ejecutar_pipeline_completo


def _dataset_preprocesado():
    datos = generar_dataset(
        n_dias=90,
        semillas_por_dia=60,
        seed=42,
        fecha_fin=datetime(2026, 12, 8),
    )
    return ejecutar_pipeline_completo(datos)["df_preprocesado"]


def test_generador_es_reproducible_con_la_misma_semilla_y_fecha():
    fecha_fin = datetime(2026, 12, 8)
    primero = generar_dataset(n_dias=10, semillas_por_dia=10, seed=7, fecha_fin=fecha_fin)
    segundo = generar_dataset(n_dias=10, semillas_por_dia=10, seed=7, fecha_fin=fecha_fin)

    pd.testing.assert_frame_equal(primero, segundo)
    assert pd.to_datetime(primero["fecha_venta"]).max() == pd.Timestamp(fecha_fin.date())


def test_promedios_moviles_no_incluyen_la_fila_actual():
    datos = pd.DataFrame(
        {
            "producto": ["Producto A", "Producto A", "Producto A"],
            "tienda": ["Tienda 1", "Tienda 1", "Tienda 1"],
            "fecha_venta": ["2026-01-01", "2026-01-02", "2026-01-03"],
            "dia_semana": ["Jueves", "Viernes", "Sabado"],
            "temporada": ["Verano", "Verano", "Verano"],
            "cantidad_vendida": [10, 20, 30],
        }
    )

    from preprocessing import fase3_nuevas_variables

    resultado = fase3_nuevas_variables(datos)["df"]
    assert resultado["promedio_ventas_7d"].tolist() == [0, 10, 15]


def test_particion_no_comparte_grupos_producto_tienda():
    df = _dataset_preprocesado()
    X_train, X_test, y_train, y_test, columnas = dividir_datos(df)

    grupos_train = set(df.loc[X_train.index, "grupo_producto_tienda"])
    grupos_test = set(df.loc[X_test.index, "grupo_producto_tienda"])

    assert grupos_train.isdisjoint(grupos_test)
    assert "grupo_producto_tienda" not in columnas
    assert len(X_train) > 0 and len(X_test) > 0
    assert len(y_train) == len(X_train)
    assert len(y_test) == len(X_test)


def test_modelo_entrena_y_predice_con_la_particion_agrupada():
    df = _dataset_preprocesado()
    X_train, X_test, y_train, y_test, _ = dividir_datos(df)

    modelo = entrenar_random_forest(X_train, y_train, n_estimators=20, max_depth=6)

    predicciones = modelo.predict(X_test)
    assert len(predicciones) == len(y_test)
    assert set(predicciones).issubset({"Alta", "Media", "Baja"})


def test_dividir_datos_rechaza_test_size_fuera_de_rango():
    df = pd.DataFrame(
        {
            "cantidad_vendida_norm": [0.1, 0.2, 0.3, 0.4],
            "nivel_demanda": ["Alta", "Baja", "Alta", "Baja"],
        }
    )

    import pytest

    with pytest.raises(ValueError, match="test_size"):
        dividir_datos(df, test_size=1)


def test_dividir_datos_informa_si_falta_la_columna_objetivo():
    import pytest

    with pytest.raises(ValueError, match="nivel_demanda"):
        dividir_datos(pd.DataFrame({"cantidad_vendida_norm": [0.1, 0.2]}))


def test_dividir_datos_informa_si_hay_pocos_grupos():
    import pytest

    df = pd.DataFrame(
        {
            "cantidad_vendida_norm": [0.1, 0.2, 0.3, 0.4],
            "nivel_demanda": ["Alta", "Baja", "Alta", "Baja"],
            "grupo_producto_tienda": ["A", "B", "C", "D"],
        }
    )

    with pytest.raises(ValueError, match="al menos 5 grupos"):
        dividir_datos(df)


def test_dividir_datos_rechaza_dataframe_vacio():
    import pytest

    with pytest.raises(ValueError, match="vacío"):
        dividir_datos(pd.DataFrame())



def _modelo_prueba_prediccion(columnas=None):
    from sklearn.tree import DecisionTreeClassifier

    if columnas is None:
        columnas = [
            "cantidad_vendida_norm",
            "hora_compra_norm",
            "promedio_ventas_7d_norm",
            "promedio_ventas_30d_norm",
            "es_fin_de_semana",
            "es_campana_comercial",
            "dia_semana_sin",
            "dia_semana_cos",
            "cat_Bebidas",
        ]
    X = pd.DataFrame(
        [
            [0.1, 0.2, 0.3, 0.4, 0, 0, 0.1, 0.9, 1],
            [0.8, 0.7, 0.6, 0.5, 1, 1, 0.9, 0.1, 0],
            [0.2, 0.3, 0.2, 0.1, 0, 0, 0.2, 0.8, 1],
            [0.9, 0.8, 0.7, 0.6, 1, 1, 0.8, 0.2, 0],
        ],
        columns=columnas,
    )
    y = ["Alta", "Baja", "Alta", "Baja"]
    return DecisionTreeClassifier(random_state=42).fit(X, y), columnas


def _datos_prediccion_validos():
    return {
        "cantidad_vendida_norm": 0.4,
        "hora_compra_norm": 0.5,
        "promedio_ventas_7d_norm": 0.3,
        "promedio_ventas_30d_norm": 0.2,
        "es_fin_de_semana": 0,
        "es_campana_comercial": 0,
        "dia_semana_sin": 0.7,
        "dia_semana_cos": 0.2,
        "cat_Bebidas": 1,
    }


def test_prediccion_usa_el_mismo_orden_de_columnas_del_entrenamiento():
    from models import predecir_nuevo_producto

    modelo, columnas = _modelo_prueba_prediccion()
    datos = _datos_prediccion_validos()
    datos = dict(reversed(list(datos.items())))

    prediccion, probabilidades = predecir_nuevo_producto(modelo, columnas, datos)

    assert prediccion in {"Alta", "Baja"}
    assert probabilidades is not None
    assert abs(sum(probabilidades.values()) - 1) < 1e-9


def test_prediccion_completa_dummies_no_seleccionadas_con_cero():
    from models import predecir_nuevo_producto

    modelo, columnas = _modelo_prueba_prediccion()
    datos = _datos_prediccion_validos()
    datos.pop("cat_Bebidas")

    prediccion, _ = predecir_nuevo_producto(modelo, columnas, datos)
    assert prediccion in {"Alta", "Baja"}


def test_prediccion_rechaza_variables_base_faltantes():
    import pytest
    from models import predecir_nuevo_producto

    modelo, columnas = _modelo_prueba_prediccion()
    datos = _datos_prediccion_validos()
    datos.pop("hora_compra_norm")

    with pytest.raises(ValueError, match="variables obligatorias"):
        predecir_nuevo_producto(modelo, columnas, datos)


def test_prediccion_rechaza_variables_desconocidas():
    import pytest
    from models import predecir_nuevo_producto

    modelo, columnas = _modelo_prueba_prediccion()
    datos = _datos_prediccion_validos()
    datos["variable_inexistente"] = 1

    with pytest.raises(ValueError, match="no reconoce"):
        predecir_nuevo_producto(modelo, columnas, datos)


def test_prediccion_rechaza_valores_no_numericos_o_no_finitos():
    import pytest
    from models import predecir_nuevo_producto

    modelo, columnas = _modelo_prueba_prediccion()
    datos = _datos_prediccion_validos()
    datos["cantidad_vendida_norm"] = "muchas"

    with pytest.raises(ValueError, match="numéricas"):
        predecir_nuevo_producto(modelo, columnas, datos)

    datos["cantidad_vendida_norm"] = float("nan")
    with pytest.raises(ValueError, match="nulos o infinitos"):
        predecir_nuevo_producto(modelo, columnas, datos)


def test_prediccion_rechaza_columnas_distintas_a_las_del_modelo():
    import pytest
    from models import predecir_nuevo_producto

    modelo, columnas = _modelo_prueba_prediccion()
    columnas_invertidas = list(reversed(columnas))

    with pytest.raises(ValueError, match="no coinciden"):
        predecir_nuevo_producto(modelo, columnas_invertidas, _datos_prediccion_validos())


def test_generador_crea_exactamente_la_cantidad_de_dias_solicitada():
    datos = generar_dataset(
        n_dias=10,
        semillas_por_dia=2,
        seed=9,
        fecha_fin=datetime(2026, 12, 8),
    )

    assert pd.to_datetime(datos["fecha_venta"]).nunique() == 10
    assert pd.to_datetime(datos["fecha_venta"]).min() == pd.Timestamp("2026-11-29")
    assert pd.to_datetime(datos["fecha_venta"]).max() == pd.Timestamp("2026-12-08")


def test_generador_rechaza_cantidades_de_dias_invalidas():
    import pytest

    with pytest.raises(ValueError, match="n_dias"):
        generar_dataset(n_dias=0)
    with pytest.raises(ValueError, match="n_dias"):
        generar_dataset(n_dias=-5)
    with pytest.raises(ValueError, match="semillas_por_dia"):
        generar_dataset(n_dias=2, semillas_por_dia=0)
