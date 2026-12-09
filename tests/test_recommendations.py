import pandas as pd

from recommendations import generar_recomendaciones


def test_recomendaciones_devuelve_lista_vacia_si_dataframe_vacio():
    assert generar_recomendaciones(pd.DataFrame()) == []


def test_recomendaciones_devuelve_lista_vacia_si_faltan_columnas_esenciales():
    datos = pd.DataFrame({"producto": ["Producto A"], "cantidad_vendida": [4]})
    assert generar_recomendaciones(datos) == []


def test_recomendaciones_maneja_valores_nulos_y_ventas_no_numericas():
    datos = pd.DataFrame({
        "producto": ["Producto A", "Producto A", "Producto B"],
        "tienda": ["Tienda 1", "Tienda 1", "Tienda 2"],
        "total_vendido": ["120", "120", "dato invalido"],
        "nivel_demanda": ["Alta", "Alta", "Baja"],
        "cantidad_vendida": [10, None, "dato invalido"],
        "es_fin_de_semana": [1, 0, 0],
        "promocion": ["2x1", None, "Sin promocion"],
        "es_campana_comercial": [1, 0, 0],
    })

    resultado = generar_recomendaciones(datos)

    assert isinstance(resultado, list)
    assert resultado
    assert all({"tipo", "icono", "titulo", "texto"} <= set(item) for item in resultado)


def test_recomendaciones_con_datos_validos_conserva_niveles_de_demanda():
    datos = pd.DataFrame({
        "producto": ["Producto A", "Producto B", "Producto C"],
        "tienda": ["Tienda 1", "Tienda 1", "Tienda 1"],
        "total_vendido": [300, 20, 100],
        "nivel_demanda": ["Alta", "Baja", "Media"],
        "cantidad_vendida": [15, 1, 5],
        "es_fin_de_semana": [1, 0, 0],
        "promocion": ["2x1", "Sin promocion", "Sin promocion"],
        "es_campana_comercial": [1, 0, 0],
    })

    resultado = generar_recomendaciones(datos)
    titulos = [item["titulo"] for item in resultado]

    assert "Incrementar stock prioritario" in titulos
    assert "Reducir pedido / liquidar stock" in titulos
    assert "Monitorear productos de demanda media" in titulos


def test_recomendaciones_reconocen_sin_promocion_con_tildes_y_mayusculas():
    df = pd.DataFrame(
        {
            "producto": ["Producto A"] * 4,
            "tienda": ["Tienda 1"] * 4,
            "total_vendido": [100] * 4,
            "nivel_demanda": ["Alta"] * 4,
            "cantidad_vendida": [20, 20, 10, 10],
            "promocion": ["2x1", "Descuento", "SIN PROMOCION", "Sin promoción"],
        }
    )

    recomendaciones = generar_recomendaciones(df)
    recomendacion_promo = next(
        (r for r in recomendaciones if r["titulo"] == "Ampliar promociones"),
        None,
    )

    assert recomendacion_promo is not None
    assert "100%" in recomendacion_promo["texto"]
    assert "asociacion" in recomendacion_promo["texto"]

