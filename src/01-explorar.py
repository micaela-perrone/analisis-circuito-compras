# 01-explorar.py
# Primer vistazo al registro de compras del BPI Challenge 2019.

import pandas as pd

ruta = "data/BPI_Challenge_2019.csv"

try:
    df = pd.read_csv(ruta, encoding="utf-8", low_memory=False)
    print("Codificación: utf-8")
except UnicodeDecodeError:
    df = pd.read_csv(ruta, encoding="latin-1", low_memory=False)
    print("Codificación: latin-1")

print("\nFilas y columnas:", df.shape)

print("\nColumnas y tipo de dato:")
print(df.dtypes)

# Las primeras 3 filas, "acostadas": cada columna en un renglón
pd.set_option("display.width", 250)
print("\nPrimeras filas:")
print(df.head(3).T)