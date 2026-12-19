-- 06-escenario-desbloqueo.sql
-- Escenario: el pago se desbloquea como máximo 5 días después de recibir la mercadería.
-- Supuesto: el tiempo entre el desbloqueo y el pago no cambia.

-- Paso 1: fechas clave de cada caso del circuito principal
WITH por_caso AS (
    SELECT
        caso,
        MIN(CASE WHEN actividad = 'Create Purchase Order Item' THEN fecha END) AS creacion,
        MIN(CASE WHEN actividad = 'Record Goods Receipt' THEN fecha END) AS recepcion,
        MIN(CASE WHEN actividad = 'Remove Payment Block' THEN fecha END) AS desbloqueo,
        MAX(CASE WHEN actividad = 'Clear Invoice' THEN fecha END) AS pago
    FROM eventos
    WHERE tipo_circuito = '3-way match, invoice before GR'
    GROUP BY caso
),

-- Paso 2: días de ciclo actuales y días que se ahorrarían en cada caso
pagados AS (
    SELECT
        caso,
        julianday(pago) - julianday(creacion) AS dias_actual,
        CASE
            WHEN desbloqueo IS NOT NULL
             AND recepcion IS NOT NULL
             AND julianday(desbloqueo) - julianday(recepcion) > 5
            THEN julianday(desbloqueo) - julianday(recepcion) - 5
            ELSE 0
        END AS ahorro
    FROM por_caso
    WHERE pago IS NOT NULL
),

-- Paso 3: los dos escenarios, uno debajo del otro
escenarios AS (
    SELECT '1. Actual' AS escenario, dias_actual AS dias, 0 AS ahorro
    FROM pagados
    UNION ALL
    SELECT '2. Desbloqueo en 5 días o menos', dias_actual - ahorro, ahorro
    FROM pagados
),

-- Paso 4: posición de cada caso dentro de su escenario
ordenadas AS (
    SELECT
        escenario,
        dias,
        ahorro,
        PERCENT_RANK() OVER (PARTITION BY escenario ORDER BY dias) AS posicion
    FROM escenarios
)

SELECT
    escenario,
    COUNT(*) AS casos,
    SUM(CASE WHEN ahorro > 0 THEN 1 ELSE 0 END) AS casos_beneficiados,
    ROUND(SUM(ahorro), 0) AS dias_ahorrados_total,
    ROUND(MIN(CASE WHEN posicion >= 0.50 THEN dias END), 1) AS mediana_dias,
    ROUND(MIN(CASE WHEN posicion >= 0.90 THEN dias END), 1) AS p90_dias,
    ROUND(AVG(dias), 1) AS promedio_dias
FROM ordenadas
GROUP BY escenario
ORDER BY escenario;