

import pandas as pd


def _top_productos(df_legible: pd.DataFrame, nivel: str, n: int = 3):
    sub = (
        df_legible.drop_duplicates(subset=["producto", "tienda"])
        .groupby("producto")["total_vendido"].sum()
        .reset_index()
    )
    niveles = (
        df_legible.drop_duplicates(subset=["producto", "tienda"])
        .groupby("producto")["nivel_demanda"]
        .agg(lambda s: s.mode().iat[0] if not s.mode().empty else s.iloc[0])
    )
    sub = sub.merge(niveles, on="producto")
    sub = sub[sub["nivel_demanda"] == nivel].sort_values("total_vendido", ascending=False)
    return sub.head(n)["producto"].tolist()


def generar_recomendaciones(df_legible: pd.DataFrame) -> list:
    
    recomendaciones = []

    top_alta = _top_productos(df_legible, "Alta", n=3)
    top_baja = _top_productos(df_legible, "Baja", n=3)

    if top_alta:
        df_altos = df_legible[df_legible["producto"].isin(top_alta)]
        pct_finde = df_altos.groupby("es_fin_de_semana")["cantidad_vendida"].sum()
        pct_finde_total = pct_finde.get(1, 0) / max(pct_finde.sum(), 1)

        if pct_finde_total > 0.32:
            recomendaciones.append({
                "tipo": "alta",
                "icono": "🔼",
                "titulo": "Incrementar stock prioritario",
                "texto": (
                    f"Incrementar el stock de **{', '.join(top_alta)}** durante los "
                    f"fines de semana, periodo en el que concentran "
                    f"{pct_finde_total:.0%} de sus ventas."
                ),
            })
        else:
            recomendaciones.append({
                "tipo": "alta",
                "icono": "🔼",
                "titulo": "Mantener stock alto y constante",
                "texto": (
                    f"Mantener un nivel de inventario alto y constante de "
                    f"**{', '.join(top_alta)}**, productos clasificados como de "
                    f"alta demanda en la mayoria de tiendas."
                ),
            })

    if top_baja:
        recomendaciones.append({
            "tipo": "baja",
            "icono": "🔽",
            "titulo": "Reducir pedido / liquidar stock",
            "texto": (
                f"Reducir el volumen de pedido de **{', '.join(top_baja)}** y evaluar "
                f"promociones de liquidacion o reubicacion en gondola, ya que "
                f"muestran baja rotacion en el periodo analizado."
            ),
        })

    if "promocion" in df_legible.columns:
        ventas_con_promo = df_legible[df_legible["promocion"] != "Sin promocion"]["cantidad_vendida"].mean()
        ventas_sin_promo = df_legible[df_legible["promocion"] == "Sin promocion"]["cantidad_vendida"].mean()
        if pd.notna(ventas_con_promo) and pd.notna(ventas_sin_promo) and ventas_sin_promo > 0:
            incremento = (ventas_con_promo / ventas_sin_promo) - 1
            if incremento > 0.1:
                recomendaciones.append({
                    "tipo": "media",
                    "icono": "📣",
                    "titulo": "Ampliar promociones",
                    "texto": (
                        f"Las ventas con promocion activa son en promedio "
                        f"{incremento:.0%} mas altas que sin promocion. Se recomienda "
                        f"ampliar las promociones a los productos de **demanda media** "
                        f"para impulsar su rotacion."
                    ),
                })

    n_media = df_legible.drop_duplicates(subset=["producto", "tienda"])
    n_media = (n_media["nivel_demanda"] == "Media").sum()
    if n_media:
        recomendaciones.append({
            "tipo": "media",
            "icono": "⚖️",
            "titulo": "Monitorear productos de demanda media",
            "texto": (
                f"Se identificaron **{n_media}** combinaciones producto-tienda en "
                f"demanda media. Monitorear su evolucion: podrian subir de categoria "
                f"con mejor ubicacion en gondola o promociones puntuales."
            ),
        })

    if "es_campana_comercial" in df_legible.columns:
        venta_campana = df_legible[df_legible["es_campana_comercial"] == 1]["cantidad_vendida"].mean()
        venta_normal = df_legible[df_legible["es_campana_comercial"] == 0]["cantidad_vendida"].mean()
        if pd.notna(venta_campana) and pd.notna(venta_normal) and venta_campana > venta_normal * 1.15:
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
