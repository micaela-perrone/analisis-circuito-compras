# Circuito de Compras: dónde se demora el pago

Análisis de procesos (minería de procesos) sobre el registro real del sistema de compras de una empresa multinacional: de la orden de compra al pago. Identifico dónde se acumula la demora, qué desvíos la explican y cuánto se ganaría corrigiendo el principal.

**Panel interactivo:** https://circuito-de-compras-micaela-perrone.streamlit.app/

## Pregunta de decisión

¿Qué desvíos del circuito estándar generan más demora y retrabajo, y cuánto se ganaría eliminando el principal?

## Hallazgos principales

- **Del pedido al pago pasan 77,3 días** (mediana) en el circuito principal; 1 de cada 10 ítems supera los 128 días.
- **Solo el 35% de los ítems sigue el circuito estándar.** Hay 7.689 recorridos distintos para un mismo proceso.
- **El cuello de botella se ubica en la liberación del pago:** en el 27,9% de los ítems el pago queda bloqueado y se libera, en la mediana, 19,3 días después de recibir la mercadería.
- **El control funciona, la liberación es lenta:** en el 99,3% de los casos el pago se libera después de la recepción, como corresponde.
- **El bloqueo es el desvío que más demora suma** (679 mil días): no es el que más atrasa a cada ítem, pero es el más frecuente.
- **Escenario:** liberar el pago dentro de los 5 días de recibida la mercadería acortaría el circuito 8,2 días en la mediana (−10,6%) y adelantaría 32.818 ítems.
- **Alertas de control:** 342 pagos liberados antes de recibir la mercadería y 1.138 pagos anteriores al primer desbloqueo.

## Datos

| | |
|---|---|
| Fuente | BPI Challenge 2019, registro de eventos publicado para investigación |
| Empresa | Multinacional del rubro pinturas y recubrimientos (anonimizada) |
| País | Países Bajos |
| Tipo de datos | Reales, anonimizados |
| Volumen | 1.595.923 pasos de 251.734 ítems de órdenes de compra |
| Alcance analizado | 251.270 ítems creados en 2018 (99,8% de los casos) |

## Cómo está armado

1. **Python (pandas):** exploración, control de calidad y limpieza del registro (fechas imposibles e ítems incompletos).
2. **SQLite:** base de datos con 1,59 millones de pasos limpios.
3. **SQL:** tiempos por etapa, distribución con funciones de ventana (`PERCENT_RANK`), impacto de cada desvío (CTE y `JOIN` de una tabla consigo misma), recorridos frecuentes y escenario de mejora.
4. **Streamlit y Plotly:** panel interactivo de siete páginas, con filtros, simulador del plazo de liberación y gráficos interactivos.

## Estructura del repositorio

```
src/          scripts de Python: exploración, calidad, limpieza y carga de la base
sql/          consultas SQL del análisis (01 a 09)
resultados/   resultados de cada consulta, en CSV (los lee el panel)
panel/        código del panel interactivo (Streamlit)
data/         salidas de control de la limpieza (los datos crudos no se suben)
```

## Cómo correrlo

1. Descargar el registro del BPI Challenge 2019 en formato CSV y guardarlo como `data/BPI_Challenge_2019.csv`.
2. Instalar las librerías: `pip install -r requirements.txt`
3. Crear la base: `python src/04-cargar-base.py`
4. Correr las consultas: `python src/05-consultar.py sql/01-tiempo-de-ciclo.sql` (y así con cada archivo de `sql/`)
5. Abrir el panel: `streamlit run panel/app.py`

## Límites del análisis

- Los días extra de cada desvío muestran una asociación, no una causa única: un ítem puede tener varios desvíos.
- El tramo del pago incluye el plazo pactado con el proveedor, que no es una demora.
- La fecha de la factura del proveedor es la del documento, no la de su carga en el sistema.
- El escenario es una estimación sobre datos históricos: la recomendación no se implementó.

## Autora

Micaela Perrone · Data & BI Analyst
[Portfolio](https://micaela-perrone.notion.site/MICAELA-A-PERRONE-PORTFOLIO-DE-DATA-ANALYTICS-BUSINESS-INTELLIGENCE-421fc29b39fb805db296d399d22f8817) · [GitHub](https://github.com/micaela-perrone)