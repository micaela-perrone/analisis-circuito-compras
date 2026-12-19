# 04-cargar-base.py
# Objetivo: aplicar las reglas de limpieza y guardar los datos en una base SQLite.

import sqlite3
import pandas as pd

ARCHIVO = "data/BPI_Challenge_2019.csv"
BASE = "data/compras.db"

# Columnas que usamos y su nombre nuevo en español
nombres = {
    "case concept:name": "caso",
    "case Purchasing Document": "orden",
    "case Item": "item",
    "case Company": "empresa",
    "case Vendor": "proveedor",
    "case Spend area text": "area_gasto",
    "case Sub spend area text": "subarea_gasto",
    "case Document Type": "tipo_documento",
    "case Item Type": "tipo_item",
    "case Item Category": "tipo_circuito",
    "case GR-Based Inv. Verif.": "verifica_con_recepcion",
    "case Goods Receipt": "requiere_recepcion",
    "event concept:name": "actividad",
    "event User": "usuario",
    "event Cumulative net worth (EUR)": "monto_eur",
    "event time:timestamp": "fecha_texto",
}

df = pd.read_csv(ARCHIVO, encoding="latin-1", usecols=list(nombres.keys()))
df = df.rename(columns=nombres)
pasos_originales = len(df)
casos_originales = df["caso"].nunique()

# Convertimos la fecha de texto a fecha real
df["fecha"] = pd.to_datetime(df["fecha_texto"], format="%d-%m-%Y %H:%M:%S.%f")
df = df.drop(columns="fecha_texto")

# Regla 1: excluir los casos con alguna fecha anterior a 2017 o posterior a 2019
imposible = (df["fecha"].dt.year < 2017) | (df["fecha"].dt.year > 2019)
casos_fecha_imposible = df.loc[imposible, "caso"].unique()
df = df[~df["caso"].isin(casos_fecha_imposible)]

# Regla 2: quedarnos solo con los ítems creados en 2018
creacion = df[df["actividad"] == "Create Purchase Order Item"]
casos_2018 = creacion.loc[creacion["fecha"].dt.year == 2018, "caso"].unique()
casos_excluidos_2019 = df["caso"].nunique() - len(casos_2018)
df = df[df["caso"].isin(casos_2018)]

# Ordenamos por caso y fecha, para leer cada circuito en orden
df = df.sort_values(["caso", "fecha"])

# Guardamos en la base SQLite (si la tabla ya existe, se reemplaza)
con = sqlite3.connect(BASE)
df.to_sql("eventos", con, if_exists="replace", index=False, chunksize=50000)

# Un índice por caso acelera las consultas que agrupan por caso
con.execute("CREATE INDEX IF NOT EXISTS idx_eventos_caso ON eventos (caso)")
con.commit()

# Verificación: contamos directamente desde la base
pasos_base, casos_base = con.execute(
    "SELECT COUNT(*), COUNT(DISTINCT caso) FROM eventos"
).fetchone()
con.close()

print("Pasos originales:", pasos_originales)
print("Casos originales:", casos_originales)
print("Casos excluidos por fecha imposible:", len(casos_fecha_imposible))
print("Casos excluidos por crearse en 2019:", casos_excluidos_2019)
print("Pasos cargados en la base:", pasos_base)
print("Casos cargados en la base:", casos_base)
