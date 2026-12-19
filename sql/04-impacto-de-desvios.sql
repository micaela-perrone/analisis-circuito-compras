-- 04-impacto-de-desvios.sql
-- Días extra de tiempo de ciclo asociados a cada desvío, en el circuito principal.

-- Paso 1: por caso, sus fechas y una marca (1 = sí, 0 = no) para cada desvío
WITH por_caso AS (
    SELECT
        caso,
        MIN(CASE WHEN actividad = 'Create Purchase Order Item' THEN fecha END) AS creacion,
        MAX(CASE WHEN actividad = 'Clear Invoice' THEN fecha END) AS pago,
        MAX(CASE WHEN actividad = 'Change Price' THEN 1 ELSE 0 END) AS cambio_precio,
        MAX(CASE WHEN actividad = 'Change Quantity' THEN 1 ELSE 0 END) AS cambio_cantidad,
        MAX(CASE WHEN actividad = 'Remove Payment Block' THEN 1 ELSE 0 END) AS bloqueo_pago,
        MAX(CASE WHEN actividad = 'Cancel Invoice Receipt' THEN 1 ELSE 0 END) AS anulacion_factura,
        MAX(CASE WHEN actividad = 'Cancel Goods Receipt' THEN 1 ELSE 0 END) AS anulacion_recepcion
    FROM eventos
    WHERE tipo_circuito = '3-way match, invoice before GR'
    GROUP BY caso
),

-- Paso 2: solo los casos pagados, con sus días de ciclo
pagados AS (
    SELECT *, julianday(pago) - julianday(creacion) AS dias
    FROM por_caso
    WHERE pago IS NOT NULL
),

-- Paso 3: una fila por caso y por desvío, con la marca de si lo tuvo
largo AS (
    SELECT 'Cambio de precio' AS desvio, cambio_precio AS tiene, dias FROM pagados
    UNION ALL SELECT 'Cambio de cantidad', cambio_cantidad, dias FROM pagados
    UNION ALL SELECT 'Bloqueo de pago', bloqueo_pago, dias FROM pagados
    UNION ALL SELECT 'Anulación de factura', anulacion_factura, dias FROM pagados
    UNION ALL SELECT 'Anulación de recepción', anulacion_recepcion, dias FROM pagados
),

-- Paso 4: posición de cada caso dentro de su grupo (desvío + con o sin)
ordenadas AS (
    SELECT
        desvio,
        tiene,
        dias,
        PERCENT_RANK() OVER (PARTITION BY desvio, tiene ORDER BY dias) AS posicion
    FROM largo
),

-- Paso 5: cantidad de casos y mediana de cada grupo
medianas AS (
    SELECT
        desvio,
        tiene,
        COUNT(*) AS casos,
        MIN(CASE WHEN posicion >= 0.50 THEN dias END) AS mediana
    FROM ordenadas
    GROUP BY desvio, tiene
)

-- Paso 6: unimos la tabla consigo misma para comparar con y sin desvío
SELECT
    con.desvio,
    con.casos AS casos_con_desvio,
    ROUND(100.0 * con.casos / (con.casos + sin.casos), 1) AS pct_casos,
    ROUND(sin.mediana, 1) AS mediana_sin_desvio,
    ROUND(con.mediana, 1) AS mediana_con_desvio,
    ROUND(con.mediana - sin.mediana, 1) AS dias_extra
FROM medianas AS con
JOIN medianas AS sin
    ON sin.desvio = con.desvio
   AND sin.tiene = 0
WHERE con.tiene = 1
ORDER BY dias_extra DESC;
