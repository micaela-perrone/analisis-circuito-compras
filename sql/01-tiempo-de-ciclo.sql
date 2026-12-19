-- 01-tiempo-de-ciclo.sql
-- Tiempo desde la creación del ítem hasta el pago, por tipo de circuito.

-- Paso 1: una fila por caso, con su fecha de creación y su último pago
WITH por_caso AS (
    SELECT
        caso,
        tipo_circuito,
        MIN(CASE WHEN actividad = 'Create Purchase Order Item' THEN fecha END) AS fecha_creacion,
        MAX(CASE WHEN actividad = 'Clear Invoice' THEN fecha END) AS fecha_pago
    FROM eventos
    GROUP BY caso, tipo_circuito
)

-- Paso 2: resumen por tipo de circuito
SELECT
    tipo_circuito,
    COUNT(*) AS casos,
    SUM(CASE WHEN fecha_pago IS NOT NULL THEN 1 ELSE 0 END) AS casos_pagados,
    ROUND(100.0 * SUM(CASE WHEN fecha_pago IS NOT NULL THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_pagados,
    ROUND(AVG(julianday(fecha_pago) - julianday(fecha_creacion)), 1) AS dias_promedio,
    ROUND(MAX(julianday(fecha_pago) - julianday(fecha_creacion)), 1) AS dias_maximo
FROM por_caso
GROUP BY tipo_circuito
ORDER BY casos DESC;
