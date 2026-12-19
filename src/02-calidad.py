# 02-calidad.py
# Objetivo: revisar la calidad de las fechas y conocer la estructura del circuito.

import pandas as pd

ARCHIVO = "data/BPI_Challenge_2019.csv"

# Leemos solo las 4 columnas que necesitamos: es más rápido y usa menos memoria
columnas = [
    "case concept:name",      # caso: ítem de la orden de compra
    "event concept:name",     # paso del circuito
    "event time:timestamp",   # fecha y hora del paso
    "case Item Category",     # tipo de circuito
]
df = pd.read_csv(ARCHIVO, encoding="latin-1", usecols=columnas)

# 1) Convertimos la fecha de texto a fecha real.
#    El formato del archivo es día-mes-año hora:minutos:segundos.milisegundos
#    errors="coerce" deja vacía la fecha que no se pueda convertir, en vez de cortar el script
df["fecha"] = pd.to_datetime(
    df["event time:timestamp"], format="%d-%m-%Y %H:%M:%S.%f", errors="coerce"
)

print("Fechas que no se pudieron convertir:", df["fecha"].isna().sum())
print("Fecha mínima:", df["fecha"].min())
print("Fecha máxima:", df["fecha"].max())

# 2) Cantidad de pasos por año, para ubicar las fechas imposibles
print("\nPasos por año:")
print(df["fecha"].dt.year.value_counts().sort_index())

# 3) Cantidad de casos (ítems de orden de compra distintos)
print("\nCantidad de casos:", df["case concept:name"].nunique())

# 4) Pasos del circuito y cuántas veces aparece cada uno
print("\nPasos del circuito y cantidad de veces:")
print(df["event concept:name"].value_counts())

# 5) Cantidad de casos por tipo de circuito
print("\nCasos por tipo de circuito:")
print(
    df.groupby("case Item Category")["case concept:name"]
    .nunique()
    .sort_values(ascending=False)
)
