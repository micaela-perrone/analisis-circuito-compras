# secciones.py
# Define las páginas del panel en un solo lugar, para usarlas en el menú (app.py)
# y en los botones de la página Resumen (inicio.py).

import streamlit as st
import paginas

RESUMEN = st.Page("inicio.py", title="Resumen", icon=":material/dashboard:", default=True)
TIEMPOS = st.Page(paginas.tiempos, title="Tiempos por etapa", icon=":material/timer:")
DESVIOS = st.Page(paginas.desvios, title="Desvíos", icon=":material/call_split:")
BLOQUEO = st.Page(paginas.bloqueo, title="Bloqueo de pago", icon=":material/lock:")
RECORRIDOS = st.Page(paginas.recorridos, title="Recorridos", icon=":material/route:")
ESCENARIO = st.Page(paginas.escenario, title="Escenario", icon=":material/trending_down:")
CALIDAD = st.Page(paginas.calidad, title="Calidad del dato", icon=":material/database:")

TODAS = [RESUMEN, TIEMPOS, DESVIOS, BLOQUEO, RECORRIDOS, ESCENARIO, CALIDAD]