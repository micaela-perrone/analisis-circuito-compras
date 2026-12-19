# enlaces.py
# Convierte tarjetas y paneles en enlaces a las páginas de detalle, con efecto al pasar el mouse.

CSS = """
<style>
a.enlace-tarjeta, a.enlace-etapa {
    text-decoration: none !important;
    color: inherit !important;
    position: relative;
    border-radius: 18px;
    transition: transform .18s ease, filter .18s ease;
}
a.enlace-tarjeta { display: block; }
a.enlace-etapa { display: flex; flex: 1; min-width: 0; }
a.enlace-tarjeta:hover, a.enlace-etapa:hover {
    transform: translateY(-4px);
    filter: drop-shadow(0 12px 18px rgba(11,13,58,.18));
}
.ver-detalle {
    position: absolute; right: 14px; bottom: 10px;
    font-size: 12px; font-weight: 700; padding: 3px 10px; border-radius: 10px;
    background: rgba(255,255,255,.95); color: #2F6BFF;
    opacity: 0; transition: opacity .18s ease; pointer-events: none;
}
.ver-detalle.arriba { top: 10px; bottom: auto; }
a.enlace-tarjeta:hover .ver-detalle, a.enlace-etapa:hover .ver-detalle { opacity: 1; }
</style>
"""


# Envuelve una tarjeta o panel en un enlace a otra página del panel
def enlace(html, pagina):
    return (f'<a class="enlace-tarjeta" href="{pagina}" target="_self">'
            f'{html}<span class="ver-detalle">Ver detalle →</span></a>')


# Igual, pero para las etapas del circuito (la etiqueta va arriba, para no tapar el estado)
def enlace_etapa(html, pagina):
    return (f'<a class="enlace-etapa" href="{pagina}" target="_self">'
            f'{html}<span class="ver-detalle arriba">Ver detalle →</span></a>')