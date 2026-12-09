"""Generacion de recomendaciones a partir de ventas y niveles de demanda."""

import unicodedata

import pandas as pd


COLUMNAS_REQUERIDAS = {
    "producto", "tienda", "total_vendido", "nivel_demanda",
    "cantidad_vendida",
}


def _top_productos(df_legible: pd.DataFrame, nivel: str, n: int = 3) -> list:
    """Obtiene los productos con mayor venta dentro de un nivel de demanda."""
    base = df_legible.drop_duplicates(subset=["producto", "tienda"]).copy()
    base["total_vendido"] = pd.to_numeric(base["total_vendido"], errors="coerce")
    base = base.dropna(subset=["producto", "total_vendido", "nivel_demanda"])

    if base.empty:
        return []

    niveles = (
        base.groupby("producto")["nivel_demanda"]
        .agg(lambda valores: valores.mode().iat[0] if not valores.mode().empty else valores.iloc[0])
        .rename("nivel_demanda")
    )
    ventas = base.groupby("producto", as_index=False)["total_vendido"].sum()
    resumen = ventas.merge(niveles, on="producto", how="inner")
    resumen = resumen[resumen["nivel_demanda"] == nivel]
    return resumen.sort_values("total_vendido", ascending=False)["producto"].head(n).tolist()


def _normalizar_promocion(valor) -> str:
    """Normaliza texto para comparar promociones sin depender de tildes o mayusculas."""
    texto = str(valor).strip().casefold()
    return "".join(
        caracter for caracter in unicodedata.normalize("NFKD", texto)
        if not unicodedata.combining(caracter)
    )


def generar_recomendaciones(df_legible: pd.DataFrame) -> list:
    """Devuelve recomendaciones; si faltan datos esenciales, devuelve una lista vacia."""
    if not isinstance(df_legible, pd.DataFrame) or df_legible.empty:
        return []
    if not COLUMNAS_REQUERIDAS.issubset(df_legible.columns):
        return []

    recomendaciones = []
    base = df_legible.copy()
    base["cantidad_vendida"] = pd.to_numeric(base["cantidad_vendida"], errors="coerce")

    top_alta = _top_productos(base, "Alta", n=3)
    top_baja = _top_productos(base, "Baja", n=3)

    if top_alta:
        df_altos = base[base["producto"].isin(top_alta)]
        if "es_fin_de_semana" in df_altos.columns:
            ventas_finde = df_altos.loc[df_altos["es_fin_de_semana"].eq(1), "cantidad_vendida"].sum()
            ventas_totales = df_altos["cantidad_vendida"].sum()
            pct_finde_total = ventas_finde / ventas_totales if ventas_totales > 0 else 0
        else:
            pct_finde_total = 0

        if pct_finde_total > 0.32:
            titulo = "Incrementar stock prioritario"
            texto = (
                f"Incrementar el stock de **{', '.join(top_alta)}** durante los "
                f"fines de semana, periodo en el que concentran "
                f"{pct_finde_total:.0%} de sus ventas."
            )
        else:
            titulo = "Mantener stock alto y constante"
            texto = (
                f"Mantener un nivel de inventario alto y constante de "
                f"**{', '.join(top_alta)}**, productos clasificados como de "
                f"alta demanda en la mayoria de tiendas."
            )
        recomendaciones.append({
            "tipo": "alta", "icono": "🔼", "titulo": titulo, "texto": texto,
        })

    if top_baja:
        recomendaciones.append({
            "tipo": "baja",
            "icono": "🔽",
            "titulo": "Reducir pedido / liquidar stock",
            "texto": (
                f"Reducir el volumen de pedido de **{', '.join(top_baja)}** y evaluar "
                "promociones de liquidacion o reubicacion en gondola, ya que "
                "muestran baja rotacion en el periodo analizado."
            ),
        })

    if "promocion" in base.columns:
        promo = base["promocion"].fillna("Sin promocion").map(_normalizar_promocion)
        sin_promocion = promo.isin({"", "sin promocion", "ninguna", "nan", "none"})
        ventas_con_promo = base.loc[~sin_promocion, "cantidad_vendida"].mean()
        ventas_sin_promo = base.loc[sin_promocion, "cantidad_vendida"].mean()
        if pd.notna(ventas_con_promo) and pd.notna(ventas_sin_promo) and ventas_sin_promo > 0:
            incremento = (ventas_con_promo / ventas_sin_promo) - 1
            if incremento > 0.1:
                recomendaciones.append({
                    "tipo": "media",
                    "icono": "📣",
                    "titulo": "Ampliar promociones",
                    "texto": (
                        f"En los registros analizados, las ventas por transaccion con "
                        f"promocion son en promedio {incremento:.0%} mas altas que sin "
                        "promocion. Esta asociacion justifica evaluar promociones puntuales "
                        "en productos de **demanda media** para impulsar su rotacion."
                    ),
                })

    combinaciones = base.drop_duplicates(subset=["producto", "tienda"])
    n_media = int(combinaciones["nivel_demanda"].eq("Media").sum())
    if n_media:
        recomendaciones.append({
            "tipo": "media",
            "icono": "⚖️",
            "titulo": "Monitorear productos de demanda media",
            "texto": (
                f"Se identificaron **{n_media}** combinaciones producto-tienda en "
                "demanda media. Monitorear su evolucion: podrian subir de categoria "
                "con mejor ubicacion en gondola o promociones puntuales."
            ),
        })

    if "es_campana_comercial" in base.columns:
        campana = pd.to_numeric(base["es_campana_comercial"], errors="coerce")
        venta_campana = base.loc[campana.eq(1), "cantidad_vendida"].mean()
        venta_normal = base.loc[campana.eq(0), "cantidad_vendida"].mean()
        if pd.notna(venta_campana) and pd.notna(venta_normal) and venta_normal > 0:
            if venta_campana > venta_normal * 1.15:
                recomendaciones.append({
                    "tipo": "alta",
                    "icono": "🎄",
                    "titulo": "Planificar campañas comerciales",
                    "texto": (
                        "Durante temporadas de campaña comercial (Navidad, Fiestas Patrias) "
                        "las ventas suben de forma notable. Se recomienda anticipar "
                        "pedidos de los productos de alta demanda con 2-3 semanas de margen."
                    ),
                })

    return recomendaciones
