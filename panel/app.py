# app.py
# Punto de entrada del panel: configura la página, aplica los colores y arma el menú lateral.

import streamlit as st
import estilo
import paginas

# Configuración general: título de la pestaña y ancho completo
st.set_page_config(page_title="Circuito de Compras", page_icon="🛒", layout="wide")

# Colores de la paleta para todas las páginas
st.markdown(estilo.CSS, unsafe_allow_html=True)

# Menú lateral: cada opción es una página
menu = st.navigation([
    st.Page("inicio.py", title="Resumen", icon=":material/dashboard:", default=True),
    st.Page(paginas.tiempos, title="Tiempos por etapa", icon=":material/timer:"),
    st.Page(paginas.desvios, title="Desvíos", icon=":material/call_split:"),
    st.Page(paginas.bloqueo, title="Bloqueo de pago", icon=":material/lock:"),
    st.Page(paginas.recorridos, title="Recorridos", icon=":material/route:"),
    st.Page(paginas.escenario, title="Escenario", icon=":material/trending_down:"),
    st.Page(paginas.calidad, title="Calidad del dato", icon=":material/database:"),
])

# Debajo del menú, el nombre del proyecto
with st.sidebar:
    st.markdown("### Circuito de Compras")
    st.caption("De la orden al pago")

# Muestra la página elegida
menu.run()