# Guía rápida de consultas en pgAdmin 4 (ORBON)

Base de datos: `ventas_industriales` (PostgreSQL 17, puerto `5434`).  
Para ejecutar cualquiera de estas consultas, abre **pgAdmin 4** -> clic derecho en `ventas_industriales` -> **Query Tool**.

---

## 1. Verificar un cliente recién registrado

```sql
-- Últimos 5 clientes registrados
SELECT numerocliente, razonsocial, correocliente, telefonocliente, tipocliente
FROM cliente
ORDER BY numerocliente DESC
LIMIT 5;

-- Buscar un cliente específico por su clave primaria (cambia 935)
SELECT *
FROM cliente
WHERE numerocliente = 935;

-- Buscar por nombre o correo
SELECT numerocliente, razonsocial, correocliente, rfc, idfiscalglobal
FROM cliente
WHERE razonsocial ILIKE '%Bajío%';
```

---

## 2. Seguimiento de un pedido (cliente, envío y productos)

```sql
-- Ver pedidos filtrados por estatus ('REGISTRADO', 'EN PROCESO', 'ENVIADO', 'ENTREGADO', 'CANCELADO')
SELECT p.folio, p.dia, p.mes, p.anio, p.estatus, c.numerocliente, c.razonsocial
FROM pedido p
JOIN cliente c ON c.numerocliente = p.numerocliente
WHERE p.estatus = 'ENVIADO'
ORDER BY p.anio DESC, p.mes DESC, p.dia DESC;

-- Seguimiento completo de un pedido por folio (cambia 100498)
SELECT
    p.folio,
    p.estatus,
    c.razonsocial AS cliente,
    e.numeroguia,
    t.nombreempresa AS transportista,
    s.nombreplanta AS sucursal_destino,
    cu.ciudad,
    eu.estado,
    eu.pais,
    e.costoflete
FROM pedido p
JOIN cliente c ON c.numerocliente = p.numerocliente
LEFT JOIN envio e ON e.folio = p.folio
LEFT JOIN transportista t ON t.clavetransportista = e.clavetransportista
LEFT JOIN sucursal s ON s.numerocliente = e.numerocliente AND s.clavesucursal = e.clavesucursal
LEFT JOIN ciudad_ubicacion cu ON cu.ciudad = s.ciudad
LEFT JOIN estado_ubicacion eu ON eu.estado = cu.estado
WHERE p.folio = 100498;
```

---

## 3. Ver los productos (partidas) y el total de un pedido

```sql
-- Partidas de un pedido (cambia 100498)
SELECT
    d.folio,
    d.claveparcial,
    d.claveproducto,
    pr.modeloproducto,
    mp.tipoproducto AS linea,
    d.cantidad,
    d.precioaplicado,
    (d.cantidad * d.precioaplicado) AS subtotal_usd
FROM detalle d
JOIN producto pr ON pr.claveproducto = d.claveproducto
JOIN modelo_producto mp ON mp.modeloproducto = pr.modeloproducto
WHERE d.folio = 100498
ORDER BY d.claveparcial;
```

---

## 4. Sucursales y ubicación normalizada (3FN / BCNF)

```sql
-- Sucursales de un cliente con su ciudad, estado y país
SELECT
    s.numerocliente,
    c.razonsocial,
    s.clavesucursal,
    s.nombreplanta,
    s.ciudad,
    cu.estado,
    eu.pais
FROM sucursal s
JOIN cliente c ON c.numerocliente = s.numerocliente
JOIN ciudad_ubicacion cu ON cu.ciudad = s.ciudad
JOIN estado_ubicacion eu ON eu.estado = cu.estado
ORDER BY s.numerocliente, s.clavesucursal;
```

---

## 5. Resúmenes y conteos generales

```sql
-- Cantidad de pedidos por estatus
SELECT estatus, COUNT(*) AS total_pedidos
FROM pedido
GROUP BY estatus
ORDER BY total_pedidos DESC;

-- Clientes con más pedidos y monto total acumulado (USD)
SELECT
    c.numerocliente,
    c.razonsocial,
    COUNT(DISTINCT p.folio) AS total_pedidos,
    COALESCE(SUM(d.cantidad * d.precioaplicado), 0) AS total_usd
FROM cliente c
LEFT JOIN pedido p ON p.numerocliente = c.numerocliente
LEFT JOIN detalle d ON d.folio = p.folio
GROUP BY c.numerocliente, c.razonsocial
ORDER BY total_usd DESC
LIMIT 10;
```
