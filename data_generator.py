

import numpy as np
import pandas as pd
from datetime import datetime, timedelta

CATALOGO = {
    "Bebidas": [
        "Coca Cola 500ml", "Inca Kola 500ml", "Agua San Luis 625ml",
        "Red Bull 250ml", "Gatorade 500ml", "Cafe Listo Tambo",
        "Cerveza Pilsen 355ml", "Jugo Frugos 296ml",
    ],
    "Snacks y alimentos preparados": [
        "Sandwich de Pollo", "Empanada de Carne", "Hot Dog Tambo",
        "Papas Lays", "Galletas Oreo", "Chizitos", "Chocolate Sublime",
    ],
    "Higiene y cuidado personal": [
        "Jabon Dove", "Shampoo Sedal", "Desodorante Rexona",
        "Pasta Dental Colgate", "Papel Higienico Suave",
    ],
    "Limpieza del hogar": [
        "Detergente Ariel", "Limpiapisos Sapolio", "Esponja Scotch Brite",
        "Ambientador Glade",
    ],
    "Marca propia": [
        "Agua Tambo+", "Snack Mix Tambo+", "Bebida Energizante Tambo+",
    ],
    "Servicios digitales": [
        "Recarga Claro", "Recarga Movistar", "Pago de Luz",
        "Recarga Lima Pass",
    ],
}

TIENDAS = [
    "Tambo Miraflores", "Tambo San Isidro", "Tambo Surco",
    "Tambo Comas", "Tambo San Juan de Lurigancho", "Tambo Chincha",
    "Tambo La Molina", "Tambo Los Olivos",
]

PROMOCIONES = ["Sin promocion", "2x1", "Descuento 20%", "Combo especial"]

DIAS_SEMANA = ["Lunes", "Martes", "Miercoles", "Jueves", "Viernes", "Sabado", "Domingo"]


_TODOS_LOS_PRODUCTOS = sorted({p for lista in CATALOGO.values() for p in lista})
_rng_popularidad = np.random.RandomState(123)
POPULARIDAD_PRODUCTO = {
    p: _rng_popularidad.uniform(0.4, 2.6) for p in _TODOS_LOS_PRODUCTOS
}


def _temporada(fecha: datetime) -> str:
    """Determina la temporada del ano segun la fecha (campanas comerciales en Peru)."""
    mes, dia = fecha.month, fecha.day
    if mes == 12 or (mes == 1 and dia <= 5):
        return "Navidad"
    if mes == 7 and 20 <= dia <= 31:
        return "Fiestas Patrias"
    if mes in (1, 2):
        return "Verano"
    if mes in (3, 4, 5):
        return "Otono"
    if mes in (6, 7, 8):
        return "Invierno"
    return "Primavera"


def _factor_demanda(producto: str, categoria: str, dia_semana: str, hora: int, temporada: str, promo: str) -> float:
    """
    Aplica factores realistas que afectan la demanda, para que el dataset
    simulado refleje patrones de consumo coherentes (igual a lo descrito
    en el marco teorico: la temporada, el dia y la ubicacion influyen en las ventas).
    """
    factor = POPULARIDAD_PRODUCTO.get(producto, 1.0)

    if categoria == "Bebidas":
        if dia_semana in ("Viernes", "Sabado"):
            factor *= 1.6
        if hora >= 18:
            factor *= 1.4

    if categoria == "Snacks y alimentos preparados":
        if 12 <= hora <= 14 or hora >= 19:
            factor *= 1.5

    if temporada == "Navidad":
        factor *= 1.8
    elif temporada == "Fiestas Patrias":
        factor *= 1.5
    elif temporada == "Verano" and categoria == "Bebidas":
        factor *= 1.7

    if promo != "Sin promocion":
        factor *= 1.4

    return factor


def generar_dataset(
    n_dias: int = 180,
    semillas_por_dia: int = 60,
    seed: int = 42,
    fecha_fin: datetime | None = None,
) -> pd.DataFrame:
    """
    Genera un conjunto de ventas simulado y reproducible.

    Por defecto, el periodo termina en la fecha actual. Se puede indicar
    una fecha de cierre y una semilla para repetir experimentos.
    """
    if not isinstance(n_dias, int) or isinstance(n_dias, bool) or n_dias < 1:
        raise ValueError("n_dias debe ser un entero mayor o igual que 1.")
    if not isinstance(semillas_por_dia, int) or isinstance(semillas_por_dia, bool) or semillas_por_dia < 1:
        raise ValueError("semillas_por_dia debe ser un entero mayor o igual que 1.")
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise ValueError("seed debe ser un entero.")

    rng = np.random.default_rng(seed)
    fecha_fin = fecha_fin or datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    fecha_inicio = fecha_fin - timedelta(days=n_dias - 1)

    registros = []
    fecha_actual = fecha_inicio

    while fecha_actual <= fecha_fin:
        dia_semana = DIAS_SEMANA[fecha_actual.weekday()]
        temporada = _temporada(fecha_actual)

        for _ in range(semillas_por_dia):
            categoria = rng.choice(list(CATALOGO.keys()))
            producto = rng.choice(CATALOGO[categoria])
            tienda = rng.choice(TIENDAS)
            hora = int(np.clip(rng.normal(loc=15, scale=5), 6, 23))
            promo = rng.choice(PROMOCIONES, p=[0.65, 0.15, 0.12, 0.08])

            factor = _factor_demanda(producto, categoria, dia_semana, hora, temporada, promo)
            base = rng.poisson(lam=4)
            cantidad_vendida = max(1, int(base * factor))

            registros.append({
                "producto": producto,
                "categoria": categoria,
                "tienda": tienda,
                "fecha_venta": fecha_actual.strftime("%Y-%m-%d"),
                "dia_semana": dia_semana,
                "temporada": temporada,
                "hora_compra": hora,
                "promocion": promo,
                "cantidad_vendida": cantidad_vendida,
            })

        fecha_actual += timedelta(days=1)

    df = pd.DataFrame(registros)

    duplicados = df.sample(frac=0.01, random_state=1)
    df = pd.concat([df, duplicados], ignore_index=True)

    idx_nulos = df.sample(frac=0.015, random_state=2).index
    df.loc[idx_nulos, "cantidad_vendida"] = np.nan

    idx_nulos_promo = df.sample(frac=0.01, random_state=3).index
    df.loc[idx_nulos_promo, "promocion"] = None

    df["categoria"] = df["categoria"].replace({
        "Bebidas": "Bebidas",
    })

    return df.sample(frac=1, random_state=7).reset_index(drop=True)


if __name__ == "__main__":
    data = generar_dataset()
    data.to_csv("dataset_tambo_ventas.csv", index=False)
    print(f"Dataset generado: {len(data)} registros")
    print(data.head())
