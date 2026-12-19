-- 05-bloqueo-de-pago.sql
-- Cuándo se desbloquea el pago, en el circuito principal.

-- Paso 1: la primera vez que ocurre cada paso, por caso
WITH por_caso AS (
    SELECT
        caso,
        MIN(CASE WHEN actividad = 'Record Goods Receipt' THEN fecha END) AS recepcion,
        MIN(CASE WHEN actividad = 'Record Invoice Receipt' THEN fecha END) AS registro_factura,
        MIN(CASE WHEN actividad = 'Remove Payment Block' THEN fecha END) AS desbloqueo,
        MIN(CASE WHEN actividad = 'Clear Invoice' THEN fecha END) AS pago
    FROM eventos
    WHERE tipo_circuito = '3-way match, invoice before GR'
    GROUP BY caso
),

-- Paso 2: solo los casos con bloqueo que pasaron por todos los pasos
bloqueados AS (
    SELECT *
    FROM por_caso
    WHERE desbloqueo IS NOT NULL
      AND recepcion IS NOT NULL
      AND registro_factura IS NOT NULL
      AND pago IS NOT NULL
),

-- Paso 3: una fila por caso y por tramo
tramos AS (
    SELECT '1. Registro de factura a desbloqueo' AS tramo,
           julianday(desbloqueo) - julianday(registro_factura) AS dias
    FROM bloqueados
    UNION ALL
    SELECT '2. Recepción a desbloqueo',
           julianday(desbloqueo) - julianday(recepcion)
    FROM bloqueados
    UNION ALL
    SELECT '3. Desbloqueo a pago',
           julianday(pago) - julianday(desbloqueo)
    FROM bloqueados
),

-- Paso 4: posición de cada caso dentro de su tramo
ordenadas AS (
    SELECT
        tramo,
        dias,
        PERCENT_RANK() OVER (PARTITION BY tramo ORDER BY dias) AS posicion
    FROM tramos
)

SELECT
    tramo,
    COUNT(*) AS casos,
    SUM(CASE WHEN dias < 0 THEN 1 ELSE 0 END) AS casos_negativos,
    ROUND(100.0 * SUM(CASE WHEN dias < 0 THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_negativos,
    ROUND(MIN(CASE WHEN posicion >= 0.50 THEN dias END), 1) AS mediana_dias,
    ROUND(MIN(CASE WHEN posicion >= 0.90 THEN dias END), 1) AS p90_dias,
    ROUND(AVG(dias), 1) AS promedio_dias
FROM ordenadas
GROUP BY tramo
ORDER BY tramo;
