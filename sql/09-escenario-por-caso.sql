-- 09-escenario-por-caso.sql
-- Una fila por ítem pagado del circuito principal: días de la orden al pago y días de espera
-- entre la recepción de la mercadería y la liberación del pago. La usa el simulador del panel.
-- Los días van sin redondear, para que el simulador coincida exactamente con la consulta 06.

-- Paso 1: fechas clave de cada caso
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
)

-- Paso 2: solo los pagados; la espera queda vacía si el ítem no tuvo bloqueo
SELECT
    caso,
    julianday(pago) - julianday(creacion) AS dias_ciclo,
    CASE
        WHEN desbloqueo IS NOT NULL AND recepcion IS NOT NULL
        THEN julianday(desbloqueo) - julianday(recepcion)
    END AS dias_espera_liberacion
FROM por_caso
WHERE pago IS NOT NULL;