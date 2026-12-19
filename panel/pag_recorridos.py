# pag_recorridos.py
# Página Recorridos: los caminos más frecuentes que siguen los ítems del circuito principal.

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import estilo
from utiles import coma, miles, formato_grafico

# Nombre de cada paso en español
PASOS = {
    "Create Purchase Requisition Item": "Solicitud de compra",
    "Create Purchase Order Item": "Crear ítem de la orden",
    "Receive Order Confirmation": "Confirmación del proveedor",
    "Vendor creates invoice": "El proveedor emite la factura",
    "Record Goods Receipt": "Recepción de mercadería",
    "Record Invoice Receipt": "Registro de la factura",
    "Remove Payment Block": "Liberación del pago",
    "Clear Invoice": "Pago",
    "Delete Purchase Order Item": "Ítem borrado",
}


# Traduce un recorrido completo: "A > B > C" -> ["Paso A", "Paso B", "Paso C"]
def traducir(recorrido):
    return [PASOS.get(p, p) for p in recorrido.split(" > ")]


@st.cache_data
def cargar_recorridos():
    r = pd.read_csv("resultados/08-recorridos-frecuentes.csv", encoding="utf-8-sig").reset_index(drop=True)
    r["nombre"] = [f"Recorrido {i + 1}" for i in range(len(r))]
    # Tipo de recorrido: estándar (los dos primeros), con bloqueo de pago, u otros
    r["tipo"] = ["Con bloqueo de pago" if "Remove Payment Block" in rec
                 else ("Circuito estándar" if i < 2 else "Otros")
                 for i, rec in enumerate(r["recorrido"])]
    r["pasos"] = [" → ".join(traducir(rec)) for rec in r["recorrido"]]
    r["dias_texto"] = [f"{coma(d)} días en promedio" if pd.notna(d) else "sin pago registrado"
                       for d in r["promedio_dias_hasta_pago"]]
    return r


def recorridos():
    r = cargar_recorridos()
    pct_estandar = r["pct_casos"].iloc[0] + r["pct_casos"].iloc[1]

    st.title("Recorridos: qué caminos siguen los ítems")
    st.caption("Circuito principal. Un recorrido es la secuencia de pasos de un ítem, en el orden en que ocurrieron.")

    # Tres tarjetas
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(estilo.tarjeta("Ítems en el circuito estándar", f"{coma(pct_estandar)}%",
                                   "los dos recorridos limpios", estilo.DEG_CELESTE), unsafe_allow_html=True)
    with c2:
        st.markdown(estilo.tarjeta("Recorridos distintos", miles(int(r["total_recorridos_distintos"].iloc[0])),
                                   "para un mismo proceso", estilo.DEG_VIOLETA), unsafe_allow_html=True)
    with c3:
        st.markdown(estilo.tarjeta("Los 10 más frecuentes", f"{coma(r['pct_casos'].sum())}%",
                                   "de los ítems; el resto se dispersa", estilo.DEG_VERDE_AGUA),
                    unsafe_allow_html=True)

    # Gráfico: los 10 recorridos más frecuentes, coloreados por tipo
    st.subheader("Los 10 recorridos más frecuentes")
    colores_tipo = {"Circuito estándar": "#2F6BFF", "Con bloqueo de pago": "#E04FB0", "Otros": "#B8B5F0"}

    fig = go.Figure()
    for tipo, color in colores_tipo.items():
        parte = r[r["tipo"] == tipo]
        fig.add_trace(go.Bar(
            y=parte["nombre"], x=parte["pct_casos"], orientation="h", name=tipo, marker_color=color,
            customdata=parte[["pasos", "casos", "dias_texto"]],
            hovertemplate="<b>%{y}</b><br>%{customdata[0]}<br>%{customdata[1]:,} ítems · %{x:.1f}%"
                          "<br>%{customdata[2]}<extra></extra>"))
    fig.update_layout(xaxis_title="% de los ítems", legend=dict(orientation="h", y=1.12),
                      yaxis=dict(categoryorder="array", categoryarray=r["nombre"].tolist()[::-1]))
    st.plotly_chart(formato_grafico(fig, 420))
    st.caption("Pasá el mouse por cada barra para ver los pasos del recorrido. Los recorridos con bloqueo de pago "
               "tardan unos 20 días más que el mismo recorrido sin bloqueo.")

    # Un recorrido paso a paso, elegido por el usuario
    st.subheader("Ver un recorrido paso a paso")
    opciones = [f"{n} · {coma(p)}% de los ítems" for n, p in zip(r["nombre"], r["pct_casos"])]
    eleccion = st.selectbox("Elegí un recorrido", opciones)
    fila = r.iloc[opciones.index(eleccion)]

    cadena = ""
    for i, paso in enumerate(traducir(fila["recorrido"])):
        destacado = paso == "Liberación del pago"
        fondo = estilo.DEG_ALERTA if destacado else "#FFFFFF"
        texto = "#FFFFFF" if destacado else estilo.TEXTO
        if i > 0:
            cadena += '<span style="color:#9AA6E8;font-weight:700;margin:0 6px">→</span>'
        cadena += (f'<span style="display:inline-block;margin:4px 0;padding:8px 14px;border-radius:12px;'
                   f'background:{fondo};color:{texto};font-size:13px;font-weight:600;'
                   f'border:1px solid rgba(11,13,58,.10)">{paso}</span>')
    st.markdown(estilo.panel(fila["nombre"], f"{miles(int(fila['casos']))} ítems · {fila['dias_texto']}", cadena),
                unsafe_allow_html=True)