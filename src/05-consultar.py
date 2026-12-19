# 05-consultar.py
# Corre una consulta de la carpeta sql y guarda el resultado en la carpeta resultados.
# Uso: python src\05-consultar.py sql\nombre-de-la-consulta.sql

import os
import sqlite3
import sys

import pandas as pd

archivo_sql = sys.argv[1]  # la consulta que indicamos al correr el script

with open(archivo_sql, encoding="utf-8") as f:
    consulta = f.read()

con = sqlite3.connect("data/compras.db")
resultado = pd.read_sql_query(consulta, con)
con.close()

# Mostramos en la terminal la cantidad de filas y, como máximo, las primeras 20
pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 50)
print(f"Filas: {len(resultado)}")
print(resultado.head(20).to_string(index=False))

# Guardamos el resultado completo en un CSV con el mismo nombre que la consulta
os.makedirs("resultados", exist_ok=True)
nombre = os.path.splitext(os.path.basename(archivo_sql))[0]
resultado.to_csv(f"resultados/{nombre}.csv", index=False, encoding="utf-8-sig")
print(f"\nGuardado en resultados/{nombre}.csv")