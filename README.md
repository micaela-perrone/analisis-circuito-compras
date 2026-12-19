# Circuito de Compras: Cuellos de Botella y Reprocesos

**El cuello de botella se ubica en la liberación del pago.** Análisis del circuito real de compras de una empresa multinacional, desde la orden de compra hasta el pago de la factura, con Python, SQL y un panel interactivo.

🔗 **Panel interactivo:** https://circuito-de-compras-micaela-perrone.streamlit.app/

📄 **Resumen ejecutivo:** [resumen-ejecutivo-circuito-compras.pdf](docs/resumen-ejecutivo-circuito-compras.pdf)

![Resumen del panel](docs/capturas/01-resumen.png)

## Pregunta de decisión

¿Qué desvío del circuito estándar genera más demora, y cuánto se ganaría corrigiéndolo?

## Ficha de datos

| | |
|---|---|
| **Fuente** | BPI Challenge 2019, registro de eventos publicado para investigación en 4TU.ResearchData |
| **Empresa** | Multinacional del rubro pinturas y recubrimientos (anonimizada) |
| **País** | Países Bajos |
| **Tipo de datos** | Reales, anonimizados |
| **Volumen** | 1.595.923 pasos de 251.734 ítems de órdenes de compra |
| **Alcance** | Ítems creados en 2018, con pasos hasta comienzos de 2019 |

## Síntesis del caso

- **Problema:** en el circuito principal (factura antes de la recepción, con verificación de tres vías), un ítem tarda una mediana de 77,3 días desde la orden hasta el pago, y 1 de cada 10 supera los 128 días. Solo el 35% de los ítems sigue el recorrido estándar: hay 7.689 recorridos distintos para un mismo proceso.
- **Hallazgo:** el desvío que más demora suma es el bloqueo de pago. Afecta al 27,9% de los ítems pagados y les agrega una mediana de 14 días, 679 mil días en total. El bloqueo cumple su función de control, pero una vez recibida la mercadería el pago tarda una mediana de 19,3 días en liberarse, y 1 de cada 10 ítems espera más de 88 días.
- **Recomendación:** fijar un plazo máximo de 5 días para liberar el pago después de registrada la recepción, con un indicador semanal de los ítems que superan ese plazo.
- **Impacto estimado:** con ese plazo, la mediana del circuito bajaría de 77,3 a 69,1 días (−8,2 días, −10,6%). Se beneficiarían 32.818 ítems, con 1,44 millones de días de espera menos. Se calculó sobre los datos históricos, con el supuesto de que el tiempo entre la liberación y el pago no cambia. Es una estimación: la recomendación no se implementó en la operación.

## Casos para revisar en Cuentas a Pagar

- 342 pagos liberados antes de recibir la mercadería.
- 1.138 pagos registrados antes del primer desbloqueo.
- Cerca de 7.800 ítems creados entre enero y septiembre que siguen sin cerrar.
- 4.804 ítems creados y borrados sin ningún otro paso.

## El panel

El panel tiene siete páginas. En el Resumen, cada tarjeta lleva a la página con el detalle.

### Tiempos por etapa
Mediana y percentil 90 de cada tramo del circuito, con selector del tipo de circuito.

![Tiempos por etapa](docs/capturas/02-tiempos-por-etapa.png)

### Desvíos
Matriz de prioridad: frecuencia de cada desvío frente a los días extra que suma por ítem.

![Desvíos](docs/capturas/03-desvios.png)

### Bloqueo de pago
Distribución de la espera entre la recepción y la liberación del pago, con un control para elegir el plazo razonable.

![Bloqueo de pago](docs/capturas/04-bloqueo-de-pago.png)

### Recorridos
Los 10 recorridos más frecuentes y el detalle paso a paso de cada uno.

![Recorridos](docs/capturas/05-recorridos.png)

### Escenario
Simulador: cuánto se acortaría el circuito según el plazo máximo para liberar el pago.

![Escenario](docs/capturas/06-escenario.png)

### Calidad del dato
Ficha de datos, controles realizados y registros excluidos.

![Calidad del dato](docs/capturas/07-calidad-del-dato.png)

## Cómo se hizo

1. **Exploración** del archivo original (`src/01-explorar.py`).
2. **Control de calidad** de fechas, actividades y tipos de circuito (`src/02-calidad.py` y `src/03-fechas-por-caso.py`).
3. **Limpieza y carga en SQLite** (`src/04-cargar-base.py`). Se excluyeron 82 ítems con fechas imposibles y 382 creados en 2019, incompletos al cierre del registro. Quedaron 251.270 ítems, el 99,8% del total.
4. **Nueve consultas SQL** (`sql/`), ejecutadas con `src/05-consultar.py`. Los resultados se guardan en `resultados/`. Técnicas usadas: CTE, funciones de ventana para mediana y percentiles, self-join, UNION ALL y GROUP_CONCAT para reconstruir los recorridos.
5. **Panel interactivo** en Streamlit y Plotly (`panel/`), publicado en Streamlit Community Cloud.

## Herramientas

Python (pandas) · SQL (SQLite) · Streamlit · Plotly · Git y GitHub

## Limitaciones

- La comparación de desvíos muestra una asociación, no una causa única: un mismo ítem puede tener varios desvíos.
- El escenario es una estimación sobre datos históricos.
- Los ítems sin pago creados a fin de año siguen en curso por el corte del registro; no son necesariamente demoras.
- Los tramos del circuito no se suman entre sí: la factura puede llegar antes que la mercadería y los tramos se superponen.

## Estructura del repositorio

- `data/`: resúmenes de la exploración y del control de calidad. Los datos originales no se suben por su tamaño.
- `sql/`: consultas SQL.
- `src/`: scripts de Python.
- `resultados/`: resultados de las consultas en CSV.
- `panel/`: código del panel interactivo.
- `docs/`: resumen ejecutivo del caso en PDF.
- `docs/capturas/`: capturas del panel.

## Cómo ver el panel en la computadora

Requiere Python 3. Desde la carpeta del proyecto:

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run panel/app.py
```

---

**Autora:** Micaela Perrone
