"""Servicio de recomendaciones reutilizable desde la API y otras interfaces."""

import pandas as pd

from recommendations import COLUMNAS_REQUERIDAS, generar_recomendaciones


def generar_recomendaciones_desde_registros(records: list[dict]) -> list[dict]:
    """Valida registros JSON y delega el cálculo al módulo de recomendaciones."""
    if not records:
        raise ValueError("Se debe enviar al menos un registro.")

    df = pd.DataFrame.from_records(records)
    faltantes = sorted(COLUMNAS_REQUERIDAS.difference(df.columns))
    if faltantes:
        raise ValueError(
            "Faltan campos requeridos: " + ", ".join(faltantes)
        )

    return generar_recomendaciones(df)
