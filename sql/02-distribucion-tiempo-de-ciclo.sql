-- 02-distribucion-tiempo-de-ciclo.sql
-- Mediana y percentiles del tiempo de creación a pago, por tipo de circuito.

-- Paso 1: fecha de creación y último pago de cada caso
WITH por_caso AS (
    SELECT
        caso,
        tipo_circuito,
        MIN(CASE WHEN actividad = 'Create Purchase Order Item' THEN fecha END) AS fecha_creacion,
        MAX(CASE WHEN actividad = 'Clear Invoice' THEN fecha END) AS fecha_pago
    FROM eventos
    GROUP BY caso, tipo_circuito
),

-- Paso 2: días hasta el pago, solo para los casos pagados
duraciones AS (
    SELECT
        tipo_circuito,
        julianday(fecha_pago) - julianday(fecha_creacion) AS dias
    FROM por_caso
    WHERE fecha_pago IS NOT NULL
),

-- Paso 3: función de ventana. Ordena los casos de cada circuito de menor a mayor
-- demora y le asigna a cada uno su posición relativa (de 0 a 1)
ordenadas AS (
    SELECT
        tipo_circuito,
        dias,
        PERCENT_RANK() OVER (PARTITION BY tipo_circuito ORDER BY dias) AS posicion
    FROM duraciones
)

-- Paso 4: el percentil es la primera demora que alcanza cada posición
SELECT
    tipo_circuito,
    COUNT(*) AS casos_pagados,
    SUM(CASE WHEN dias < 0 THEN 1 ELSE 0 END) AS pagos_antes_de_crear,
    ROUND(MIN(CASE WHEN posicion >= 0.25 THEN dias END), 1) AS p25_dias,
    ROUND(MIN(CASE WHEN posicion >= 0.50 THEN dias END), 1) AS mediana_dias,
    ROUND(MIN(CASE WHEN posicion >= 0.75 THEN dias END), 1) AS p75_dias,
    ROUND(MIN(CASE WHEN posicion >= 0.90 THEN dias END), 1) AS p90_dias,
    ROUND(AVG(dias), 1) AS promedio_dias
FROM ordenadas
GROUP BY tipo_circuito
ORDER BY casos_pagados DESC;
