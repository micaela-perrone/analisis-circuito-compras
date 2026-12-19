# app.py
# Punto de entrada del panel: configura la página, aplica los colores y arma el menú lateral.

import streamlit as st
import estilo
import secciones

# Configuración general: título de la pestaña y ancho completo
st.set_page_config(page_title="Circuito de Compras", page_icon="🛒", layout="wide")

# Colores de la paleta para todas las páginas
st.markdown(estilo.CSS, unsafe_allow_html=True)

# Menú lateral: las páginas están definidas en secciones.py
menu = st.navigation(secciones.TODAS)

# Debajo del menú, el nombre del proyecto
with st.sidebar:
    st.markdown("### Circuito de Compras")
    st.caption("De la orden al pago")

# Muestra la página elegida
menu.run()