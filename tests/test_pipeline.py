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

