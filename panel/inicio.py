# inicio.py
# Página Resumen. La configuración general y el menú están en app.py.

import pandas as pd
import streamlit as st
import estilo  # nuestro archivo de colores y diseños


# Convierte un número a texto con coma decimal (77.3 -> "77,3")
def coma(numero):
    return f"{numero:.1f}".replace(".", ",")


# Convierte un número entero a texto con punto de miles (220886 -> "220.886")
def miles(numero):
    return f"{numero:,}".replace(",", ".")


# ---- Datos: se leen de los resultados de las consultas SQL ----
distribucion = pd.read_csv("resultados/02-distribucion-tiempo-de-ciclo.csv", encoding="utf-8-sig")
principal = distribucion[distribucion["tipo_circuito"] == "3-way match, invoice before GR"].iloc[0]

recorridos = pd.read_csv("resultados/08-recorridos-frecuentes.csv", encoding="utf-8-sig")
pct_estandar = recorridos["pct_casos"].iloc[0] + recorridos["pct_casos"].iloc[1]  # los dos recorridos limpios
total_recorridos = recorridos["total_recorridos_distintos"].iloc[0]

desvios = pd.read_csv("resultados/04-impacto-de-desvios.csv", encoding="utf-8-sig")
bloqueo = desvios[desvios["desvio"] == "Bloqueo de pago"].iloc[0]

escenario = pd.read_csv("resultados/06-escenario-desbloqueo.csv", encoding="utf-8-sig")
mediana_actual = escenario["mediana_dias"].iloc[0]
mediana_escenario = escenario["mediana_dias"].iloc[1]
ahorro = mediana_actual - mediana_escenario
pct_ahorro = ahorro / mediana_actual * 100

etapas = pd.read_csv("resultados/03-tiempo-por-etapa.csv", encoding="utf-8-sig")
etapas = etapas[etapas["tipo_circuito"] == "3-way match, invoice before GR"]
recepcion = etapas[etapas["etapa"].str.startswith("1.")].iloc[0]
factura = etapas[etapas["etapa"].str.startswith("2.")].iloc[0]
pago = etapas[etapas["etapa"].str.startswith("3.")].iloc[0]

bloqueos = pd.read_csv("resultados/05-bloqueo-de-pago.csv", encoding="utf-8-sig")
liberacion = bloqueos[bloqueos["tramo"].str.startswith("2.")].iloc[0]

situacion = pd.read_csv("resultados/07-casos-sin-pago.csv", encoding="utf-8-sig")
total_items = situacion["casos"].sum()
pct_borrados = situacion[situacion["situacion"].str.startswith("2.")]["pct_casos"].iloc[0]

# ---- Título ----
st.title("El cuello de botella se ubica en la liberación del pago")
st.caption(f"Circuito principal · {miles(total_items)} ítems creados en 2018 · BPI Challenge 2019")

# ---- Las cuatro tarjetas de indicadores ----
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(estilo.tarjeta(
        "Tiempo de la orden al pago",
        f"{coma(principal['mediana_dias'])} días",
        f"mediana · 1 de cada 10 supera {principal['p90_dias']:.0f}",
        estilo.DEG_CELESTE), unsafe_allow_html=True)

with col2:
    st.markdown(estilo.tarjeta(
        "Ítems en el circuito estándar",
        f"{pct_estandar:.0f}%",
        f"{miles(total_recorridos)} recorridos distintos",
        estilo.DEG_VERDE_AGUA), unsafe_allow_html=True)

with col3:
    st.markdown(estilo.tarjeta(
        "Ítems con bloqueo de pago",
        f"{coma(bloqueo['pct_casos'])}%",
        f"+{coma(bloqueo['dias_extra'])} días de mediana por ítem",
        estilo.DEG_ALERTA), unsafe_allow_html=True)

with col4:
    st.markdown(estilo.tarjeta(
        "Escenario: liberar en 5 días",
        f"−{coma(ahorro)} días",
        f"−{coma(pct_ahorro)}% del tiempo de ciclo",
        estilo.DEG_VIOLETA), unsafe_allow_html=True)

# ---- Circuito etapa por etapa ----
circuito = (
    '<div style="display:flex;gap:8px;align-items:stretch">'
    + estilo.etapa("1", "Orden", "orden", miles(total_items), "ítems creados en 2018",
                   f"{coma(pct_borrados)}% borrados", "Normal", estilo.DEG_CELESTE)
    + estilo.FLECHA
    + estilo.etapa("2", "Recepción", "recepcion", f"{coma(recepcion['mediana_dias'])} días",
                   "de la orden a la mercadería", f"1 de cada 10: +{recepcion['p90_dias']:.0f} días",
                   "Normal", estilo.DEG_VIOLETA)
    + estilo.FLECHA
    + estilo.etapa("3", "Factura", "factura", f"{coma(factura['mediana_dias'])} días",
                   "de la factura a su registro", f"1 de cada 10: +{factura['p90_dias']:.0f} días",
                   "Normal", estilo.DEG_VERDE_AGUA)
    + estilo.FLECHA
    + estilo.etapa("4", "Liberación del pago", "liberacion", f"{coma(liberacion['mediana_dias'])} días",
                   "de la recepción al desbloqueo", f"{coma(bloqueo['pct_casos'])}% de los ítems",
                   "Crítico", estilo.DEG_ALERTA)
    + estilo.FLECHA
    + estilo.etapa("5", "Pago", "pago", f"{coma(pago['mediana_dias'])} días",
                   "del registro de la factura al pago", "incluye plazo pactado",
                   "Atención", estilo.DEG_CELESTE)
    + '</div>'
)

st.markdown(estilo.panel(
    "¿En qué etapa se demora el pago?",
    "Mediana de días de cada tramo · la etapa resaltada es el cuello de botella",
    circuito), unsafe_allow_html=True)

# ---- Los tres paneles de abajo ----
izq, centro, der = st.columns(3)

# Panel 1: peso de cada desvío = ítems afectados × días extra (en miles de días)
desvios["peso"] = desvios["casos_con_desvio"] * desvios["dias_extra"] / 1000
desvios = desvios.sort_values("peso", ascending=False)
peso_max = desvios["peso"].max()

contenido_desvios = ""
for _, fila in desvios.iterrows():
    contenido_desvios += estilo.barra(
        fila["desvio"],
        f"{fila['peso']:.0f} mil días",
        max(fila["peso"] / peso_max * 100, 1),
        f"{coma(fila['pct_casos'])}% de ítems · +{coma(fila['dias_extra'])} días",
        destacada=(fila["desvio"] == "Bloqueo de pago"),
    )

with izq:
    st.markdown(estilo.panel_fijo(
        "¿Qué desvío genera más demora?",
        "Ítems afectados × días extra que suma cada desvío",
        contenido_desvios), unsafe_allow_html=True)

# Panel 2: escenario de mejora
actual = escenario.iloc[0]
mejora = escenario.iloc[1]
millones_ahorrados = f"{mejora['dias_ahorrados_total'] / 1_000_000:.2f}".replace(".", ",")

contenido_escenario = (
    estilo.LEYENDA_ESCENARIO
    + estilo.comparacion("Mediana (días)", actual["mediana_dias"], mejora["mediana_dias"], actual["p90_dias"])
    + estilo.comparacion("Percentil 90 (días)", actual["p90_dias"], mejora["p90_dias"], actual["p90_dias"])
    + estilo.dos_datos("Ítems beneficiados", miles(int(mejora["casos_beneficiados"])),
                       "Días ahorrados", f"{millones_ahorrados} M")
)

with centro:
    st.markdown(estilo.panel_fijo(
        "¿Cuánto se ganaría?",
        "Si el pago se liberara hasta 5 días después de recibir",
        contenido_escenario), unsafe_allow_html=True)

# Panel 3: alertas de control
liberados_antes = int(bloqueos[bloqueos["tramo"].str.startswith("2.")]["casos_negativos"].iloc[0])
pagados_antes = int(bloqueos[bloqueos["tramo"].str.startswith("3.")]["casos_negativos"].iloc[0])

# Ítems sin cerrar creados de enero a septiembre (los de fin de año están en curso)
abiertos = situacion[situacion["situacion"].str[:2].isin(["3.", "4.", "5."])]
antiguos = (abiertos["casos"] * (100 - abiertos["pct_creados_oct_dic"]) / 100).sum()
antiguos = int(round(antiguos, -2))  # redondeado a centenas

borrados_directos = int(recorridos[
    recorridos["recorrido"] == "Create Purchase Order Item > Delete Purchase Order Item"
]["casos"].iloc[0])

contenido_alertas = (
    estilo.fila_alerta(miles(liberados_antes), "pagos liberados antes de recibir la mercadería", "Crítico")
    + estilo.fila_alerta(miles(pagados_antes), "pagos anteriores al primer desbloqueo", "Atención")
    + estilo.fila_alerta(f"≈ {miles(antiguos)}", "ítems de enero a septiembre sin cerrar", "Atención")
    + estilo.fila_alerta(miles(borrados_directos), "ítems creados y borrados sin otro paso", "Normal")
)

with der:
    st.markdown(estilo.panel_fijo(
        "¿Qué hay que revisar ya?",
        "Casos para Cuentas a Pagar",
        contenido_alertas), unsafe_allow_html=True)