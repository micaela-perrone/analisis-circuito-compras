# utiles.py
# Funciones de formato que usan todas las páginas.


# Convierte un número a texto con coma decimal (77.3 -> "77,3")
def coma(numero, decimales=1):
    return f"{numero:.{decimales}f}".replace(".", ",")


# Convierte un número entero a texto con punto de miles (32818 -> "32.818")
def miles(numero):
    return f"{numero:,}".replace(",", ".")


# Formato común de los gráficos: fondo blanco, coma decimal, colores de la paleta
def formato_grafico(fig, alto=380):
    fig.update_layout(
        height=alto, separators=",.",
        margin=dict(l=10, r=10, t=30, b=10),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#FFFFFF",
        font=dict(color="#0B0D3A"))
    return fig