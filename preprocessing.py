

import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler

DIAS_SEMANA_ORDEN = ["Lunes", "Martes", "Miercoles", "Jueves", "Viernes", "Sabado", "Domingo"]

# Mapa de equivalencias para estandarizar nombres de categorias que pudieran
# venir escritas de forma distinta entre tiendas (Fase 2)
MAPA_ESTANDARIZACION_CATEGORIA = {
    "beb. energ.": "Bebidas",
    "bebida energizante": "Bebidas",
    "bebidas": "Bebidas",
    "snacks": "Snacks y alimentos preparados",
}


def fase1_limpieza(df: pd.DataFrame) -> dict:
    """Elimina duplicados y trata valores faltantes."""
    log = {}
    df = df.copy()

    antes = len(df)
    df = df.drop_duplicates()
    log["duplicados_eliminados"] = antes - len(df)

    
    nulos_cantidad = df["cantidad_vendida"].isna().sum()
    df["cantidad_vendida"] = df.groupby(["producto", "tienda"])["cantidad_vendida"] \
        .transform(lambda s: s.fillna(s.mean()))
    df["cantidad_vendida"] = df["cantidad_vendida"].fillna(df["cantidad_vendida"].mean())
    df["cantidad_vendida"] = df["cantidad_vendida"].round().astype(int)
    log["nulos_cantidad_imputados"] = int(nulos_cantidad)

    nulos_promo = df["promocion"].isna().sum()
    df["promocion"] = df["promocion"].fillna("Sin promocion")
    log["nulos_promocion_imputados"] = int(nulos_promo)

    return {"df": df, "log": log}


def fase2_estandarizacion(df: pd.DataFrame) -> dict:
    """Unifica formatos de fecha, texto en categorias/tiendas/productos."""
    log = {}
    df = df.copy()

    df["fecha_venta"] = pd.to_datetime(df["fecha_venta"], errors="coerce").dt.strftime("%Y-%m-%d")

    for col in ["producto", "categoria", "tienda", "promocion", "dia_semana", "temporada"]:
        df[col] = df[col].astype(str).str.strip()

    df["categoria_lower"] = df["categoria"].str.lower()
    df["categoria"] = df["categoria_lower"].map(MAPA_ESTANDARIZACION_CATEGORIA).fillna(df["categoria"])
    df = df.drop(columns=["categoria_lower"])

    log["categorias_unicas"] = sorted(df["categoria"].unique().tolist())
    log["tiendas_unicas"] = sorted(df["tienda"].unique().tolist())

    return {"df": df, "log": log}


def fase3_nuevas_variables(df: pd.DataFrame) -> dict:
    """Genera variables derivadas a partir de la fecha y promedios moviles."""
    df = df.copy()
    df["fecha_venta"] = pd.to_datetime(df["fecha_venta"])

    df["mes"] = df["fecha_venta"].dt.month
    df["trimestre"] = df["fecha_venta"].dt.quarter
    df["es_fin_de_semana"] = df["dia_semana"].isin(["Sabado", "Domingo"]).astype(int)
    df["es_campana_comercial"] = df["temporada"].isin(["Navidad", "Fiestas Patrias"]).astype(int)

    # Se agregan las ventas por día para calcular ventanas temporales reales.
    # closed="left" excluye las ventas del día que se está evaluando.
    ventas_diarias = (
        df.groupby(["producto", "tienda", "fecha_venta"], as_index=False)["cantidad_vendida"]
        .sum()
        .sort_values("fecha_venta")
    )

    promedios = []
    for (producto, tienda), grupo in ventas_diarias.groupby(["producto", "tienda"]):
        grupo = grupo.sort_values("fecha_venta").set_index("fecha_venta")
        serie = grupo["cantidad_vendida"]
        calculado = pd.DataFrame(
            {
                "promedio_ventas_7d": serie.rolling("7D", closed="left", min_periods=1).mean(),
                "promedio_ventas_30d": serie.rolling("30D", closed="left", min_periods=1).mean(),
            },
            index=grupo.index,
        ).reset_index()
        calculado["producto"] = producto
        calculado["tienda"] = tienda
        promedios.append(calculado)

    promedios_df = pd.concat(promedios, ignore_index=True)
    df = df.merge(
        promedios_df,
        on=["producto", "tienda", "fecha_venta"],
        how="left",
        validate="many_to_one",
    )
    df[["promedio_ventas_7d", "promedio_ventas_30d"]] = (
        df[["promedio_ventas_7d", "promedio_ventas_30d"]].fillna(0)
    )

    log = {
        "nuevas_columnas": [
            "mes", "trimestre", "es_fin_de_semana", "es_campana_comercial",
            "promedio_ventas_7d", "promedio_ventas_30d",
        ]
    }
    return {"df": df, "log": log}


def fase4_codificacion(df: pd.DataFrame) -> dict:
    
    df = df.copy()

    df["dia_semana_num"] = df["dia_semana"].map(
        {d: i for i, d in enumerate(DIAS_SEMANA_ORDEN)}
    )
    df["dia_semana_sin"] = np.sin(2 * np.pi * df["dia_semana_num"] / 7)
    df["dia_semana_cos"] = np.cos(2 * np.pi * df["dia_semana_num"] / 7)

    df_encoded = pd.get_dummies(
        df,
        columns=["categoria", "tienda", "promocion", "temporada"],
        prefix=["cat", "tienda", "promo", "temp"],
    )

    log = {"columnas_generadas": [c for c in df_encoded.columns if c not in df.columns]}
    return {"df": df_encoded, "log": log}


def fase5_normalizacion(df: pd.DataFrame, columnas_numericas=None) -> dict:
    """Escala las variables numericas continuas al rango [0, 1]."""
    df = df.copy()
    if columnas_numericas is None:
        columnas_numericas = [
            "cantidad_vendida", "hora_compra", "promedio_ventas_7d", "promedio_ventas_30d",
        ]

    scaler = MinMaxScaler()
    df[[f"{c}_norm" for c in columnas_numericas]] = scaler.fit_transform(df[columnas_numericas])

    log = {"columnas_normalizadas": columnas_numericas}
    return {"df": df, "log": log, "scaler": scaler}


def fase6_nivel_demanda(df: pd.DataFrame) -> dict:
   
    df = df.copy()

    ventas_por_producto = (
        df.groupby(["producto", "categoria", "tienda"])["cantidad_vendida"]
        .sum()
        .reset_index()
        .rename(columns={"cantidad_vendida": "total_vendido"})
    )

    p33 = ventas_por_producto.groupby(["categoria", "tienda"])["total_vendido"].transform(
        lambda s: s.quantile(0.33)
    )
    p66 = ventas_por_producto.groupby(["categoria", "tienda"])["total_vendido"].transform(
        lambda s: s.quantile(0.66)
    )

    def clasificar(valor, corte33, corte66):
        if valor <= corte33:
            return "Baja"
        elif valor <= corte66:
            return "Media"
        return "Alta"

    ventas_por_producto["nivel_demanda"] = [
        clasificar(v, c33, c66)
        for v, c33, c66 in zip(ventas_por_producto["total_vendido"], p33, p66)
    ]

    df = df.merge(
        ventas_por_producto[["producto", "categoria", "tienda", "total_vendido", "nivel_demanda"]],
        on=["producto", "categoria", "tienda"],
        how="left",
    )

    # Identificador auxiliar para separar grupos completos en entrenamiento/prueba.
    # No se utiliza como variable predictora.
    df["grupo_producto_tienda"] = (
        df["producto"].astype(str) + "||" + df["tienda"].astype(str)
    )

    distribucion = df["nivel_demanda"].value_counts().to_dict()
    log = {"distribucion_niveles": distribucion}
    return {"df": df, "log": log}


def ejecutar_pipeline_completo(df_crudo: pd.DataFrame) -> dict:
    """Ejecuta las 6 fases en orden y retorna el dataframe final + logs de cada fase."""
    logs = {}

    r1 = fase1_limpieza(df_crudo)
    logs["fase1"] = r1["log"]

    r2 = fase2_estandarizacion(r1["df"])
    logs["fase2"] = r2["log"]

    r3 = fase3_nuevas_variables(r2["df"])
    logs["fase3"] = r3["log"]

    r6 = fase6_nivel_demanda(r3["df"])
    logs["fase6"] = r6["log"]

    r4 = fase4_codificacion(r6["df"])
    logs["fase4"] = r4["log"]

    r5 = fase5_normalizacion(r4["df"])
    logs["fase5"] = r5["log"]

    return {
        "df_preprocesado": r5["df"],
        "df_legible": r6["df"],
        "scaler": r5["scaler"],
        "logs": logs,
    }


if __name__ == "__main__":
    from data_generator import generar_dataset

    crudo = generar_dataset()
    resultado = ejecutar_pipeline_completo(crudo)
    print("Logs del pipeline:")
    for fase, log in resultado["logs"].items():
        print(f"\n{fase}: {log}")
    print("\nForma final:", resultado["df_preprocesado"].shape)
