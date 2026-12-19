# pag_bloqueo.py
# Página Bloqueo de pago: cuánto tarda en liberarse el pago y cuántos ítems superan un plazo razonable.

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import estilo
from utiles import coma, miles, formato_grafico


@st.cache_data
def cargar_bloqueo():
    tramos = pd.read_csv("resultados/05-bloqueo-de-pago.csv", encoding="utf-8-sig")
    casos = pd.read_csv("resultados/09-escenario-por-caso.csv", encoding="utf-8-sig")
    espera = casos["dias_espera_liberacion"].dropna()  # solo los ítems que tuvieron bloqueo
    return tramos, espera


def bloqueo():
    tramos, espera = cargar_bloqueo()
    registro = tramos[tramos["tramo"].str.startswith("1.")].iloc[0]
    recepcion = tramos[tramos["tramo"].str.startswith("2.")].iloc[0]
    pago = tramos[tramos["tramo"].str.startswith("3.")].iloc[0]

    st.title("Bloqueo de pago: el control funciona, la liberación es lenta")
    st.caption(f"{miles(int(recepcion['casos']))} ítems del circuito principal tuvieron el pago bloqueado. "
               "El bloqueo protege a la empresa de pagar lo que no llegó; el problema es cuánto tarda "
               "en liberarse una vez recibida la mercadería.")

    # Tres tarjetas: un tramo cada una
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(estilo.tarjeta("Del registro de la factura a la liberación",
                                   f"{coma(registro['mediana_dias'])} días",
                                   f"mediana · 1 de cada 10: +{registro['p90_dias']:.0f} días",
                                   estilo.DEG_CELESTE), unsafe_allow_html=True)
    with c2:
        st.markdown(estilo.tarjeta("De la recepción a la liberación",
                                   f"{coma(recepcion['mediana_dias'])} días",
                                   f"mediana · 1 de cada 10: +{recepcion['p90_dias']:.0f} días",
                                   estilo.DEG_ALERTA), unsafe_allow_html=True)
    with c3:
        st.markdown(estilo.tarjeta("De la liberación al pago",
                                   f"{coma(pago['mediana_dias'])} días",
                                   "incluye el plazo de pago pactado",
                                   estilo.DEG_VIOLETA), unsafe_allow_html=True)

    # Barra deslizable: el usuario elige qué plazo considera razonable
    st.subheader("¿Cuántos ítems esperan más de lo razonable?")
    plazo = st.slider("Plazo razonable para liberar el pago después de recibir la mercadería (días)",
                      min_value=0, max_value=30, value=5, step=1)
    excedidos = int((espera > plazo).sum())
    st.markdown(f"**{miles(excedidos)} ítems ({coma(excedidos / len(espera) * 100)}% de los bloqueados)** "
                f"esperan más de {plazo} días para que se libere el pago.")

    # Histograma: en azul los que están dentro del plazo, en fucsia los que lo superan
    tope = 180
    visibles = espera[espera >= 0].clip(upper=tope)  # los de más de 180 días van al último tramo
    tramos_5 = dict(start=0, end=tope + 5, size=5)

    fig = go.Figure()
    fig.add_trace(go.Histogram(
        x=visibles[visibles <= plazo], xbins=tramos_5, name=f"Hasta {plazo} días",
        marker_color="#2F6BFF", hovertemplate="%{x} días<br>%{y} ítems<extra></extra>"))
    fig.add_trace(go.Histogram(
        x=visibles[visibles > plazo], xbins=tramos_5, name=f"Más de {plazo} días",
        marker_color="#E04FB0", hovertemplate="%{x} días<br>%{y} ítems<extra></extra>"))
    fig.update_layout(barmode="stack", bargap=0.05,
                      xaxis_title="Días entre la recepción de la mercadería y la liberación del pago",
                      yaxis_title="Ítems", legend=dict(orientation="h", y=1.12))
    st.plotly_chart(formato_grafico(fig, 380))
    st.caption("Tramos de 5 días. Los ítems que esperaron más de 180 días se agrupan en el último tramo.")

    # Alertas de control del bloqueo
    alertas = (
        estilo.fila_alerta(miles(int(recepcion["casos_negativos"])),
                           "pagos liberados antes de recibir la mercadería: riesgo de pagar lo que no llegó",
                           "Crítico")
        + estilo.fila_alerta(miles(int(pago["casos_negativos"])),
                             "pagos registrados antes del primer desbloqueo: revisar si hay varias facturas por ítem",
                             "Atención")
    )
    st.markdown(estilo.panel("Alertas de control", "Para revisar con Cuentas a Pagar", alertas),
                unsafe_allow_html=True)