# 03-fechas-por-caso.py
# Objetivo: dimensionar cuántos casos tienen fechas imposibles antes de decidir qué hacer con ellos.

import pandas as pd

ARCHIVO = "data/BPI_Challenge_2019.csv"

columnas = ["case concept:name", "event concept:name", "event time:timestamp"]
df = pd.read_csv(ARCHIVO, encoding="latin-1", usecols=columnas)

df["fecha"] = pd.to_datetime(
    df["event time:timestamp"], format="%d-%m-%Y %H:%M:%S.%f", errors="coerce"
)

# 1) Marcamos como imposible toda fecha anterior a 2017 o posterior a 2019
df["fecha_imposible"] = (df["fecha"].dt.year < 2017) | (df["fecha"].dt.year > 2019)

casos_afectados = df.loc[df["fecha_imposible"], "case concept:name"].unique()
total_casos = df["case concept:name"].nunique()

print("Pasos con fecha imposible:", df["fecha_imposible"].sum())
print("Casos afectados:", len(casos_afectados))
print("Porcentaje de casos afectados:", round(len(casos_afectados) / total_casos * 100, 3), "%")

# 2) Año en que se creó cada ítem de orden de compra
creacion = df[df["event concept:name"] == "Create Purchase Order Item"]
print("\nCasos según el año de creación del ítem de la orden:")
print(creacion["fecha"].dt.year.value_counts().sort_index())

# 3) Tres casos con fecha imposible, con todos sus pasos ordenados por fecha
muestra = casos_afectados[:3]
detalle = (
    df[df["case concept:name"].isin(muestra)]
    .sort_values(["case concept:name", "fecha"])
    [["case concept:name", "event concept:name", "fecha"]]
)
print("\nDetalle de tres casos con fecha imposible:")
print(detalle.to_string(index=False))
