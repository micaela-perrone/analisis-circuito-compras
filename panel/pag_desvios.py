# pag_desvios.py
# Página Desvíos: matriz de prioridad (frecuencia × impacto) y detalle de cada desvío.

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import estilo
from utiles import coma, miles, formato_grafico


@st.cache_data
def cargar_desvios():
    d = pd.read_csv("resultados/04-impacto-de-desvios.csv", encoding="utf-8-sig")
    d["peso"] = d["casos_con_desvio"] * d["dias_extra"] / 1000  # en miles de días
    return d.sort_values("peso", ascending=False)


def desvios():
    d = cargar_desvios()

    st.title("Desvíos: qué atrasa el circuito")
    st.caption("Circuito principal. Se compara la mediana de días de la orden al pago entre los ítems "
               "con y sin cada desvío. Muestra una asociación, no una causa única: "
               "un mismo ítem puede tener varios desvíos a la vez.")

    # Matriz de prioridad: frecuencia (eje horizontal) × impacto (eje vertical)
    st.subheader("¿Qué desvío conviene atacar primero?")
    maximo = d["peso"].max()
    tamanios = (20 + 50 * (d["peso"] / maximo) ** 0.5).tolist()  # burbuja según el peso total
    colores = ["#E04FB0" if n == "Bloqueo de pago" else "#2F6BFF" for n in d["desvio"]]

    fig = go.Figure(go.Scatter(
        x=d["pct_casos"], y=d["dias_extra"], mode="markers+text",
        text=d["desvio"], textposition="top center",
        marker=dict(size=tamanios, color=colores, opacity=0.8, line=dict(color="#FFFFFF", width=2)),
        customdata=d[["casos_con_desvio", "peso"]],
        hovertemplate="<b>%{text}</b><br>%{x:.1f}% de los ítems<br>+%{y:.1f} días por ítem"
                      "<br>%{customdata[1]:.0f} mil días en total<extra></extra>"))
    fig.update_layout(showlegend=False,
                      xaxis_title="Frecuencia: % de ítems con el desvío",
                      yaxis_title="Impacto: días extra por ítem (mediana)")
    fig.update_xaxes(range=[-2, 33])
    fig.update_yaxes(range=[0, 30])
    st.plotly_chart(formato_grafico(fig, 420))
    st.caption("El tamaño de cada burbuja es el peso total (ítems afectados × días extra). "
               "El bloqueo de pago no es el desvío que más atrasa a cada ítem, pero es el más frecuente: "
               "por eso es el que más demora suma.")

    # Detalle de un desvío elegido por el usuario
    st.subheader("Detalle de un desvío")
    elegido = st.selectbox("Elegí un desvío", d["desvio"].tolist())
    fila = d[d["desvio"] == elegido].iloc[0]
    degradado = estilo.DEG_ALERTA if elegido == "Bloqueo de pago" else estilo.DEG_VERDE_AGUA

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(estilo.tarjeta("Ítems con el desvío", miles(int(fila["casos_con_desvio"])),
                                   f"{coma(fila['pct_casos'])}% de los ítems pagados",
                                   estilo.DEG_CELESTE), unsafe_allow_html=True)
    with c2:
        st.markdown(estilo.tarjeta("De la orden al pago", f"{coma(fila['mediana_con_desvio'])} días",
                                   f"mediana con el desvío · sin él: {coma(fila['mediana_sin_desvio'])} días",
                                   estilo.DEG_VIOLETA), unsafe_allow_html=True)
    with c3:
        st.markdown(estilo.tarjeta("Días extra por ítem", f"+{coma(fila['dias_extra'])} días",
                                   f"{fila['peso']:.0f} mil días en total", degradado),
                    unsafe_allow_html=True)