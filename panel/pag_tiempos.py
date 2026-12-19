# pag_tiempos.py
# Página Tiempos por etapa: mediana y percentil 90 de cada tramo, con selector de circuito.

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import estilo
from utiles import coma, miles, formato_grafico

# Nombre que ve el usuario -> nombre del circuito en los datos
CIRCUITOS = {
    "Factura antes de la recepción": "3-way match, invoice before GR",
    "Factura después de la recepción": "3-way match, invoice after GR",
}


@st.cache_data
def cargar_tiempos():
    etapas = pd.read_csv("resultados/03-tiempo-por-etapa.csv", encoding="utf-8-sig")
    distribucion = pd.read_csv("resultados/02-distribucion-tiempo-de-ciclo.csv", encoding="utf-8-sig")
    return etapas, distribucion


def tiempos():
    etapas, distribucion = cargar_tiempos()

    st.title("Tiempos por etapa")
    st.caption("Cuántos días tarda cada tramo del circuito. La mediana muestra el caso típico; "
               "el percentil 90, los casos más lentos (1 de cada 10 tarda más que ese valor).")

    # Selector del tipo de circuito: todo lo de abajo se recalcula según la elección
    eleccion = st.radio("Tipo de circuito", list(CIRCUITOS.keys()), horizontal=True)
    codigo = CIRCUITOS[eleccion]

    total = distribucion[distribucion["tipo_circuito"] == codigo].iloc[0]
    tramos = etapas[etapas["tipo_circuito"] == codigo].sort_values("etapa")

    # Tres tarjetas del circuito elegido
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(estilo.tarjeta("Ítems pagados", miles(int(total["casos_pagados"])),
                                   "en este circuito", estilo.DEG_CELESTE), unsafe_allow_html=True)
    with c2:
        st.markdown(estilo.tarjeta("De la orden al pago", f"{coma(total['mediana_dias'])} días",
                                   "mediana", estilo.DEG_VIOLETA), unsafe_allow_html=True)
    with c3:
        st.markdown(estilo.tarjeta("Los más lentos", f"{coma(total['p90_dias'])} días",
                                   "percentil 90: 1 de cada 10 tarda más", estilo.DEG_VERDE_AGUA),
                    unsafe_allow_html=True)

    # Gráfico: mediana y percentil 90 de cada tramo
    st.subheader("¿Cuánto tarda cada tramo?")
    nombres = tramos["etapa"].str[3:]  # quita el número del principio ("1. ")
    maximo = tramos["mediana_dias"].max()
    colores = ["#E04FB0" if m == maximo else "#2F6BFF" for m in tramos["mediana_dias"]]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=nombres, x=tramos["p90_dias"], orientation="h", name="Percentil 90",
        marker_color="#D5DBEE",
        hovertemplate="%{y}<br>Percentil 90: %{x:.1f} días<extra></extra>"))
    fig.add_trace(go.Bar(
        y=nombres, x=tramos["mediana_dias"], orientation="h", name="Mediana",
        marker_color=colores,
        hovertemplate="%{y}<br>Mediana: %{x:.1f} días<extra></extra>"))
    fig.update_layout(barmode="group", xaxis_title="Días",
                      yaxis=dict(autorange="reversed"),
                      legend=dict(orientation="h", y=1.12))
    st.plotly_chart(formato_grafico(fig, 360))
    st.caption("En fucsia, el tramo con la mediana más alta. Los tramos no se suman entre sí: "
               "la factura puede llegar antes que la mercadería y los tramos se superponen.")