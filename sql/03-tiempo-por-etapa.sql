-- 03-tiempo-por-etapa.sql
-- Tiempo de cada tramo del circuito, en los dos circuitos 3-way.

-- Paso 1: la fecha de cada hito por caso
WITH hitos AS (
    SELECT
        caso,
        tipo_circuito,
        MIN(CASE WHEN actividad = 'Create Purchase Order Item' THEN fecha END) AS creacion,
        MIN(CASE WHEN actividad = 'Record Goods Receipt' THEN fecha END) AS recepcion,
        MIN(CASE WHEN actividad = 'Vendor creates invoice' THEN fecha END) AS factura_proveedor,
        MIN(CASE WHEN actividad = 'Record Invoice Receipt' THEN fecha END) AS registro_factura,
        MAX(CASE WHEN actividad = 'Clear Invoice' THEN fecha END) AS pago
    FROM eventos
    WHERE tipo_circuito LIKE '3-way%'
    GROUP BY caso, tipo_circuito
),

-- Paso 2: solo los casos que pasaron por todos los hitos
completos AS (
    SELECT *
    FROM hitos
    WHERE creacion IS NOT NULL
      AND recepcion IS NOT NULL
      AND factura_proveedor IS NOT NULL
      AND registro_factura IS NOT NULL
      AND pago IS NOT NULL
),

-- Paso 3: una fila por caso y por tramo (UNION ALL apila los tres tramos)
etapas AS (
    SELECT tipo_circuito, '1. Creación a recepción' AS etapa,
           julianday(recepcion) - julianday(creacion) AS dias
    FROM completos
    UNION ALL
    SELECT tipo_circuito, '2. Factura del proveedor a registro',
           julianday(registro_factura) - julianday(factura_proveedor)
    FROM completos
    UNION ALL
    SELECT tipo_circuito, '3. Registro de factura a pago',
           julianday(pago) - julianday(registro_factura)
    FROM completos
),

-- Paso 4: posición de cada caso dentro de su circuito y su tramo
ordenadas AS (
    SELECT
        tipo_circuito,
        etapa,
        dias,
        PERCENT_RANK() OVER (PARTITION BY tipo_circuito, etapa ORDER BY dias) AS posicion
    FROM etapas
)

SELECT
    tipo_circuito,
    etapa,
    COUNT(*) AS casos,
    ROUND(MIN(CASE WHEN posicion >= 0.50 THEN dias END), 1) AS mediana_dias,
    ROUND(MIN(CASE WHEN posicion >= 0.90 THEN dias END), 1) AS p90_dias,
    ROUND(AVG(dias), 1) AS promedio_dias
FROM ordenadas
GROUP BY tipo_circuito, etapa
ORDER BY tipo_circuito, etapa;
