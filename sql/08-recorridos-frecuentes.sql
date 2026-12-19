-- 08-recorridos-frecuentes.sql
-- Los 10 recorridos más frecuentes del circuito principal.

-- Paso 1: los pasos de cada caso, ordenados por fecha
WITH ordenados AS (
    SELECT caso, actividad, fecha
    FROM eventos
    WHERE tipo_circuito = '3-way match, invoice before GR'
    ORDER BY caso, fecha, actividad
),

-- Paso 2: una fila por caso, con sus pasos encadenados en orden y sus días hasta el pago
recorridos AS (
    SELECT
        caso,
        GROUP_CONCAT(actividad, ' > ') AS recorrido,
        julianday(MAX(CASE WHEN actividad = 'Clear Invoice' THEN fecha END))
          - julianday(MIN(CASE WHEN actividad = 'Create Purchase Order Item' THEN fecha END)) AS dias
    FROM ordenados
    GROUP BY caso
)

-- Paso 3: cuántos casos siguen cada recorrido
SELECT
    recorrido,
    COUNT(*) AS casos,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct_casos,
    ROUND(AVG(dias), 1) AS promedio_dias_hasta_pago,
    COUNT(*) OVER () AS total_recorridos_distintos
FROM recorridos
GROUP BY recorrido
ORDER BY casos DESC
LIMIT 10;