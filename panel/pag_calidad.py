# pag_calidad.py
# Página Calidad del dato: ficha de datos, limpieza aplicada, controles y límites del análisis.

import plotly.graph_objects as go
import streamlit as st
import estilo
from utiles import coma, miles, formato_grafico

# Resultados de la limpieza (fuente: data/carga-base.txt, generado por src/04-cargar-base.py)
CASOS_ORIGINALES = 251734
EXCLUIDOS_FECHA_IMPOSIBLE = 82
EXCLUIDOS_CREADOS_2019 = 382
CASOS_CONSERVADOS = 251270
PASOS_ORIGINALES = 1595923
PASOS_CONSERVADOS = 1591969


def fila_ficha(dato, valor):
    return (f'<div style="display:flex;gap:12px;padding:8px 0;border-bottom:1px solid rgba(11,13,58,.06);'
            f'font-size:13px"><b style="width:130px;flex-shrink:0;color:{estilo.TEXTO}">{dato}</b>'
            f'<span style="color:{estilo.TEXTO}">{valor}</span></div>')


def calidad():
    st.title("Calidad del dato")
    st.caption("Qué datos se usaron, qué se limpió y por qué, y hasta dónde llegan las conclusiones.")

    izq, der = st.columns(2)

    # Ficha de datos
    ficha = (
        fila_ficha("Fuente", "BPI Challenge 2019, registro de eventos publicado para investigación")
        + fila_ficha("Empresa", "Multinacional del rubro pinturas y recubrimientos (anonimizada)")
        + fila_ficha("País", "Países Bajos")
        + fila_ficha("Tipo de datos", "Reales, anonimizados")
        + fila_ficha("Volumen", f"{miles(PASOS_ORIGINALES)} pasos de {miles(CASOS_ORIGINALES)} ítems de órdenes de compra")
        + fila_ficha("Alcance", "Ítems creados en 2018, con pasos hasta comienzos de 2019")
    )
    with izq:
        st.markdown(estilo.panel_fijo("Ficha de datos", "De dónde salen los datos", ficha, alto=380),
                    unsafe_allow_html=True)

    # Controles de calidad superados
    controles = (
        estilo.fila_alerta("0", "fechas que no se pudieron convertir", "Normal")
        + estilo.fila_alerta("0", "pagos registrados antes de crear la orden", "Normal")
        + estilo.fila_alerta("1", "creación por ítem: cada ítem se creó una sola vez", "Normal")
        + estilo.fila_alerta(f"{coma(CASOS_CONSERVADOS / CASOS_ORIGINALES * 100)}%",
                             "de los casos conservados tras la limpieza", "Normal")
    )
    with der:
        st.markdown(estilo.panel_fijo("Controles superados", "Verificaciones antes de analizar", controles,
                                      alto=380), unsafe_allow_html=True)

    # Cascada: de los casos originales a los conservados
    st.subheader("¿Qué se excluyó y por qué?")
    fig = go.Figure(go.Waterfall(
        x=["Ítems originales", "Fechas imposibles", "Creados en 2019", "Ítems analizados"],
        y=[CASOS_ORIGINALES, -EXCLUIDOS_FECHA_IMPOSIBLE, -EXCLUIDOS_CREADOS_2019, CASOS_CONSERVADOS],
        measure=["absolute", "relative", "relative", "total"],
        text=[miles(CASOS_ORIGINALES), f"−{EXCLUIDOS_FECHA_IMPOSIBLE}", f"−{EXCLUIDOS_CREADOS_2019}",
              miles(CASOS_CONSERVADOS)],
        textposition="outside",
        increasing=dict(marker=dict(color="#2F6BFF")),
        decreasing=dict(marker=dict(color="#E04FB0")),
        totals=dict(marker=dict(color="#2FE0B5")),
        connector=dict(line=dict(color="#D5DBEE")),
        hovertemplate="%{x}: %{text}<extra></extra>"))
    fig.update_yaxes(range=[250500, 252100], title="Ítems")
    st.plotly_chart(formato_grafico(fig, 360))
    st.caption("El eje vertical no empieza en cero, para que se vean las exclusiones: son el 0,2% de los ítems. "
               "Fechas imposibles: pasos fechados entre 1948 y 2016 o en 2020, por un error de carga del año. "
               "Creados en 2019: casos incompletos al cierre del registro.")

    # Límites del análisis
    limites = (
        "<ul style='margin:0;padding-left:18px;font-size:13px;line-height:1.7'>"
        "<li>Los días extra de cada desvío muestran una asociación, no una causa única: "
        "un ítem puede tener varios desvíos.</li>"
        "<li>El tramo del pago incluye el plazo pactado con el proveedor, que no es una demora.</li>"
        "<li>La fecha de la factura del proveedor es la del documento, no la de su carga en el sistema.</li>"
        "<li>Los ítems sin pago creados a fin de año están mayormente en curso al cierre del registro.</li>"
        "<li>El escenario es una estimación sobre datos históricos: la recomendación no se implementó.</li>"
        "</ul>"
    )
    st.markdown(estilo.panel("Límites del análisis", "Lo que hay que tener en cuenta al leer los resultados",
                             limites), unsafe_allow_html=True)