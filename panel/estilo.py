# estilo.py
# Paleta "Claro" del panel. Si algún día cambian los colores, se toca solo este archivo.

FONDO = "#EEF3FA"            # fondo general, gris azulado muy claro
TEXTO = "#0B0D3A"            # azul noche, para títulos y números
TEXTO_SUAVE = "#5B6385"      # gris azulado, para textos secundarios
MENU_FONDO = "linear-gradient(180deg,#070826 0%,#0F0C3F 60%,#1A0F4A 100%)"
MENU_TEXTO = "#A9AEDD"       # lila claro, para el texto del menú

# Degradé del título: azul noche -> azul -> verde azulado
DEG_TITULO = "linear-gradient(90deg,#0B0D3A 0%,#2F3FB8 60%,#0D9488 100%)"

# Degradés de las tarjetas
DEG_CELESTE = "linear-gradient(135deg,#1FC8F0 0%,#2F6BFF 100%)"
DEG_VERDE_AGUA = "linear-gradient(135deg,#2FE0B5 0%,#19A9E0 100%)"
DEG_VIOLETA = "linear-gradient(135deg,#3A2FB8 0%,#7B5CFF 100%)"
DEG_ALERTA = "linear-gradient(135deg,#7B5CFF 0%,#E04FB0 100%)"  # acento: marca el problema

# Reglas de diseño (CSS) que se aplican a toda la página
CSS = f"""
<style>
[data-testid="stAppViewContainer"] {{ background: {FONDO}; }}
[data-testid="stSidebar"] {{ background: {MENU_FONDO}; }}
[data-testid="stSidebar"] * {{ color: {MENU_TEXTO}; }}
h2, h3, p {{ color: {TEXTO}; }}

/* Título con degradé: el color de fondo se recorta con la forma de las letras */
h1 {{
    background: {DEG_TITULO};
    -webkit-background-clip: text;
    background-clip: text;
    width: fit-content;
}}
h1, h1 * {{ color: transparent !important; }}
</style>
"""


# Arma una tarjeta de indicador con fondo en degradé
def tarjeta(titulo, valor, detalle, degradado):
    return (
        f'<div style="border-radius:18px;background:{degradado};padding:16px 20px;'
        f'box-shadow:0 14px 34px rgba(11,13,58,.18);position:relative;overflow:hidden">'
        f'<div style="position:absolute;right:-26px;top:-30px;width:110px;height:110px;'
        f'border-radius:50%;background:rgba(255,255,255,.14)"></div>'
        f'<p style="margin:0;font-size:14px;color:rgba(255,255,255,.9)">{titulo}</p>'
        f'<p style="margin:6px 0 2px;font-size:32px;font-weight:800;color:#FFFFFF">{valor}</p>'
        f'<p style="margin:0;font-size:13px;color:rgba(255,255,255,.88)">{detalle}</p>'
        f'</div>'
    )

# ---- Etiquetas de estado (Normal, Atención, Crítico) ----
ESTADOS = {
    "Normal": "#0D9488",    # verde azulado
    "Atención": "#B45309",  # ámbar oscuro
    "Crítico": "#C0266F",   # fucsia oscuro
}


def etiqueta(estado):
    c = ESTADOS[estado]
    return (f'<span style="padding:2px 9px;border-radius:10px;background:{c}1F;color:{c};'
            f'font-weight:700;font-size:11px;white-space:nowrap">{estado}</span>')


# Íconos de las etapas (dibujos simples)
ICONOS = {
    "orden": '<path d="M6 2h9l5 5v15H6zM14 2v6h6M9 13h8M9 17h5"/>',
    "recepcion": '<path d="M3 7l9-4 9 4-9 4zM3 7v10l9 4 9-4V7"/>',
    "factura": '<path d="M6 2h12v20l-3-2-3 2-3-2-3 2zM9 7h6M9 11h6M9 15h4"/>',
    "liberacion": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 7.5-2"/>',
    "pago": '<rect x="2" y="6" width="20" height="13" rx="2"/><path d="M2 10h20M6 15h4"/>',
}


# Arma la tarjetita de una etapa del circuito
def etapa(numero, nombre, icono, valor, detalle, nota, estado, degradado):
    destacada = estado == "Crítico"
    borde = "1.5px solid rgba(224,79,176,.5)" if destacada else "1px solid rgba(11,13,58,.07)"
    fondo = "linear-gradient(180deg,#FDF1FA,#FFFFFF)" if destacada else "linear-gradient(180deg,#F6F9FE,#FFFFFF)"
    return (
        f'<div style="flex:1;min-width:0;border-radius:14px;border:{borde};background:{fondo};'
        f'padding:12px 14px;display:flex;flex-direction:column;gap:6px">'
        f'<div style="display:flex;align-items:center;gap:8px">'
        f'<div style="width:28px;height:28px;border-radius:8px;background:{degradado};display:flex;'
        f'align-items:center;justify-content:center"><svg width="15" height="15" viewBox="0 0 24 24" '
        f'fill="none" stroke="#FFFFFF" stroke-width="2.2">{ICONOS[icono]}</svg></div>'
        f'<span style="font-size:11px;color:{TEXTO_SUAVE};font-weight:700">{numero}</span>'
        f'<b style="font-size:13px;color:{TEXTO}">{nombre}</b></div>'
        f'<p style="margin:4px 0 0;font-size:24px;font-weight:800">{valor}</p>'
        f'<p style="margin:0;font-size:12px;color:{TEXTO_SUAVE}">{detalle}</p>'
        f'<div style="margin-top:auto;display:flex;justify-content:space-between;align-items:center;gap:6px">'
        f'<span style="font-size:11px;color:{TEXTO_SUAVE}">{nota}</span>{etiqueta(estado)}</div>'
        f'</div>'
    )


# Flechita entre etapas
FLECHA = ('<div style="display:flex;align-items:center"><svg width="10" height="12" viewBox="0 0 10 12">'
          '<path d="M1 1l7 5-7 5" fill="none" stroke="#9AA6E8" stroke-width="2"/></svg></div>')


# Panel blanco con borde en degradé, título y subtítulo
def panel(titulo, subtitulo, contenido):
    return (
        f'<div style="margin-top:18px;border-radius:18px;padding:16px 20px;border:1px solid transparent;'
        f'background:linear-gradient(#FFFFFF,#FFFFFF) padding-box,linear-gradient(135deg,'
        f'rgba(47,224,181,.55),rgba(123,92,255,.2) 45%,rgba(224,79,176,.4)) border-box;'
        f'box-shadow:0 14px 34px rgba(11,13,58,.08)">'
        f'<p style="margin:0;font-size:17px;font-weight:700">{titulo}</p>'
        f'<p style="margin:2px 0 12px;font-size:12px;color:{TEXTO_SUAVE}">{subtitulo}</p>'
        f'{contenido}</div>'
    )

# Panel blanco de altura fija, para que los tres paneles de abajo queden parejos
def panel_fijo(titulo, subtitulo, contenido, alto=400):
    return (
        f'<div style="margin-top:18px;border-radius:18px;padding:16px 20px;border:1px solid transparent;'
        f'background:linear-gradient(#FFFFFF,#FFFFFF) padding-box,linear-gradient(135deg,'
        f'rgba(47,224,181,.55),rgba(123,92,255,.2) 45%,rgba(224,79,176,.4)) border-box;'
        f'box-shadow:0 14px 34px rgba(11,13,58,.08);height:{alto}px;box-sizing:border-box">'
        f'<p style="margin:0;font-size:17px;font-weight:700">{titulo}</p>'
        f'<p style="margin:2px 0 12px;font-size:12px;color:{TEXTO_SUAVE}">{subtitulo}</p>'
        f'{contenido}</div>'
    )


# Barra horizontal de un desvío (la destacada va con el degradé de alerta)
def barra(nombre, valor_texto, porcentaje, detalle, destacada=False):
    color = DEG_ALERTA.replace("135deg", "90deg") if destacada else "#D5DBEE"
    peso = "font-weight:700;" if destacada else ""
    return (
        f'<div style="margin-bottom:9px;font-size:12.5px">'
        f'<div style="display:flex;justify-content:space-between;margin-bottom:3px">'
        f'<span style="{peso}color:{TEXTO}">{nombre}</span><b style="color:{TEXTO}">{valor_texto}</b></div>'
        f'<div style="height:9px;background:rgba(11,13,58,.05);border-radius:5px">'
        f'<div style="width:{porcentaje}%;height:100%;border-radius:5px;background:{color}"></div></div>'
        f'<div style="font-size:11px;color:{TEXTO_SUAVE};margin-top:2px">{detalle}</div></div>'
    )


# Leyenda del escenario: gris = actual, azul = escenario
LEYENDA_ESCENARIO = (
    f'<div style="display:flex;gap:14px;font-size:11px;color:{TEXTO_SUAVE}">'
    f'<span><span style="display:inline-block;width:9px;height:9px;border-radius:2px;'
    f'background:#D5DBEE;margin-right:4px"></span>Actual</span>'
    f'<span><span style="display:inline-block;width:9px;height:9px;border-radius:2px;'
    f'background:#2F6BFF;margin-right:4px"></span>Liberar en 5 días</span></div>'
)


# Dos barras para comparar el valor actual con el del escenario
def comparacion(texto, actual, escenario, maximo):
    def fmt(x):
        return f"{x:.1f}".replace(".", ",")
    ancho_actual = actual / maximo * 75
    ancho_escenario = escenario / maximo * 75
    return (
        f'<div style="margin-top:12px;font-size:12.5px"><span style="color:{TEXTO_SUAVE}">{texto}</span>'
        f'<div style="display:flex;align-items:center;gap:8px;margin-top:5px">'
        f'<div style="height:11px;width:{ancho_actual}%;background:#D5DBEE;border-radius:5px"></div>'
        f'<span style="color:{TEXTO_SUAVE}">{fmt(actual)}</span></div>'
        f'<div style="display:flex;align-items:center;gap:8px;margin-top:4px">'
        f'<div style="height:11px;width:{ancho_escenario}%;background:{DEG_CELESTE.replace("135deg", "90deg")};'
        f'border-radius:5px"></div><b style="color:{TEXTO}">{fmt(escenario)}</b></div></div>'
    )


# Dos cajitas con un dato cada una
def dos_datos(titulo1, valor1, titulo2, valor2):
    def caja(t, v):
        return (f'<div style="flex:1;border-radius:12px;background:#EEF3FA;padding:9px 12px">'
                f'<p style="margin:0;font-size:11px;color:{TEXTO_SUAVE}">{t}</p>'
                f'<p style="margin:2px 0 0;font-size:19px;font-weight:800;color:#2F6BFF">{v}</p></div>')
    return f'<div style="display:flex;gap:10px;margin-top:16px">{caja(titulo1, valor1)}{caja(titulo2, valor2)}</div>'


# Fila de una alerta de control
def fila_alerta(cantidad, texto, estado):
    return (
        f'<div style="display:flex;align-items:center;gap:10px;padding:10px 0;'
        f'border-bottom:1px solid rgba(11,13,58,.06)">'
        f'<b style="width:66px;flex-shrink:0;font-size:15px;color:{TEXTO}">{cantidad}</b>'
        f'<span style="flex:1;font-size:12.5px;color:{TEXTO}">{texto}</span>{etiqueta(estado)}</div>'
    )