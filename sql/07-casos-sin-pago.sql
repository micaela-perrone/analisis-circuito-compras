-- 07-casos-sin-pago.sql
-- Situación de cada ítem del circuito principal y cuántos se crearon a fin de año.

-- Paso 1: por caso, su fecha de creación y una marca para cada paso clave
WITH por_caso AS (
    SELECT
        caso,
        MIN(CASE WHEN actividad = 'Create Purchase Order Item' THEN fecha END) AS creacion,
        MAX(CASE WHEN actividad = 'Clear Invoice' THEN 1 ELSE 0 END) AS pagado,
        MAX(CASE WHEN actividad = 'Delete Purchase Order Item' THEN 1 ELSE 0 END) AS borrado,
        MAX(CASE WHEN actividad = 'Record Goods Receipt' THEN 1 ELSE 0 END) AS con_recepcion,
        MAX(CASE WHEN actividad = 'Record Invoice Receipt' THEN 1 ELSE 0 END) AS con_factura
    FROM eventos
    WHERE tipo_circuito = '3-way match, invoice before GR'
    GROUP BY caso
),

-- Paso 2: cada caso recibe una sola situación, en este orden de prioridad
clasificados AS (
    SELECT
        caso,
        creacion,
        CASE
            WHEN pagado = 1 THEN '1. Pagado'
            WHEN borrado = 1 THEN '2. Ítem borrado'
            WHEN con_recepcion = 0 THEN '3. Sin recepción de mercadería'
            WHEN con_factura = 0 THEN '4. Recibido, sin factura registrada'
            ELSE '5. Con factura, sin pago'
        END AS situacion
    FROM por_caso
)

-- Paso 3: cantidad de casos, porcentaje sobre el total y porcentaje creado entre octubre y diciembre
SELECT
    situacion,
    COUNT(*) AS casos,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct_casos,
    ROUND(100.0 * SUM(CASE WHEN creacion >= '2018-10-01' THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_creados_oct_dic
FROM clasificados
GROUP BY situacion
ORDER BY situacion;