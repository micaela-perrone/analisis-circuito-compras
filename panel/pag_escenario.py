# pag_escenario.py
# Página Escenario: simulador del plazo de liberación del pago.

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import estilo
from utiles import coma, miles, formato_grafico


# Lee el archivo una sola vez y lo guarda en memoria (así el simulador responde rápido)
@st.cache_data
def cargar_escenario():
    return pd.read_csv("resultados/09-escenario-por-caso.csv", encoding="utf-8-sig")


# Días de ciclo si el pago se liberara, como máximo, "plazo" días después de recibir.
# Solo se acorta la espera que supera el plazo; los ítems sin bloqueo no cambian.
def simular(datos, plazo):
    ahorro = (datos["dias_espera_liberacion"] - plazo).clip(lower=0).fillna(0)
    return datos["dias_ciclo"] - ahorro, ahorro


# Mediana simulada para cada plazo de 0 a 30 días (para dibujar la curva)
@st.cache_data
def curva_medianas():
    datos = cargar_escenario()
    plazos = list(range(0, 31))
    medianas = [simular(datos, p)[0].median() for p in plazos]
    return plazos, medianas


def escenario():
    datos = cargar_escenario()

    st.title("Simulador de liberación del pago")
    st.caption("¿Cuánto se acortaría el circuito si el pago se liberara, como máximo, una cantidad de días "
               "después de recibir la mercadería? Supuesto: el tiempo entre la liberación y el pago no cambia. "
               "Es una estimación sobre datos históricos.")

    # Barra deslizable: el usuario elige el plazo
    plazo = st.slider("Plazo máximo para liberar el pago (días después de recibir la mercadería)",
                      min_value=0, max_value=30, value=5, step=1)

    # Cálculos con el plazo elegido
    dias_sim, ahorro = simular(datos, plazo)
    mediana_actual = datos["dias_ciclo"].median()
    mediana_sim = dias_sim.median()
    diferencia = mediana_actual - mediana_sim
    beneficiados = int((ahorro > 0).sum())

    # Cuatro tarjetas que se recalculan al mover la barra
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(estilo.tarjeta("Mediana actual", f"{coma(mediana_actual)} días",
                                   "de la orden al pago", estilo.DEG_CELESTE), unsafe_allow_html=True)
    with c2:
        st.markdown(estilo.tarjeta(f"Liberando en {plazo} días", f"{coma(mediana_sim)} días",
                                   "mediana con el plazo elegido", estilo.DEG_VIOLETA), unsafe_allow_html=True)
    with c3:
        st.markdown(estilo.tarjeta("Días menos", f"−{coma(diferencia)} días",
                                   f"−{coma(diferencia / mediana_actual * 100)}% del tiempo de ciclo",
                                   estilo.DEG_ALERTA), unsafe_allow_html=True)
    with c4:
        st.markdown(estilo.tarjeta("Ítems beneficiados", miles(beneficiados),
                                   f"{coma(beneficiados / len(datos) * 100)}% de los ítems pagados",
                                   estilo.DEG_VERDE_AGUA), unsafe_allow_html=True)

    # Gráfico interactivo: cómo cambia la mediana según el plazo
    st.subheader("¿Cómo cambia la mediana según el plazo?")
    plazos, medianas = curva_medianas()

    fig = go.Figure()
    fig.add_hline(y=mediana_actual, line_dash="dash", line_color="#9AA6C8",
                  annotation_text=f"Actual: {coma(mediana_actual)} días", annotation_position="top left")
    fig.add_trace(go.Scatter(
        x=plazos, y=medianas, mode="lines", line=dict(color="#2F6BFF", width=3),
        hovertemplate="Liberar en %{x} días<br>Mediana: %{y:.1f} días<extra></extra>"))
    fig.add_trace(go.Scatter(
        x=[plazo], y=[mediana_sim], mode="markers",
        marker=dict(size=14, color="#E04FB0", line=dict(color="#FFFFFF", width=2)),
        hovertemplate="Plazo elegido: %{x} días<br>Mediana: %{y:.1f} días<extra></extra>"))
    fig.update_layout(showlegend=False,
                      xaxis_title="Plazo máximo para liberar el pago (días)",
                      yaxis_title="Mediana de días de la orden al pago")
    st.plotly_chart(formato_grafico(fig))