# Guía rápida para la exposición (13 minutos — Completa)

Esta guía resume todo lo que ya quedó integrado con la **Práctica 6, 7 y 8** terminada, por si quieren pasar las diapositivas de `presentacion.pdf` a su diseño en **Canva**.

---

## 1. Parte 1 — Proyecto Propio: ERGON / ORBON (6 minutos)

1. **Conexión Web -> ngrok -> API -> PostgreSQL (1.5 min):**
   - La página `index.html` (GitHub Pages) manda un `POST` JSON con `fetch()` a la URL HTTPS de `ngrok`.
   - `ngrok` redirige a la API local en Flask (`127.0.0.1:5000`), la cual lee `.env` y se conecta como `usuario_app` a PostgreSQL 17 en Docker (`localhost:5434`, base `ventas_industriales`).
2. **Registro en vivo y verificación en pgAdmin (1.5 min):**
   - En la página le dan al botón **"Llenar datos de prueba"** y **"Guardar Cliente en BD"**.
   - Copian el `SELECT * FROM cliente WHERE numerocliente = ...;` que aparece en pantalla, lo ejecutan en **pgAdmin** y muestran que la fila coincide.
3. **Esquema, integridad y permisos (1.5 min):**
   - Mostrar cómo pasó de **7 tablas iniciales a 10 tablas en 3FN/BCNF**.
   - Mencionar dominios (`correo_electronico`, `telefono_contacto`), reglas `CHECK` (`precio >= costo`, RFC), la FK compuesta `envio(folio, numerocliente) -> pedido` (`RESTRICT` / `CASCADE`) y los 3 usuarios (`usuario_app`, `usuario_consulta`, `usuario_admin`).
4. **Práctica integrada 6, 7 y 8 (1.5 min):**
   - **Normalización (`normalizacion.md`):**
     - `producto` estaba en **2FN** y fallaba **3FN** por la transitiva `claveProducto -> modeloProducto -> tipoProducto`; se creó `modelo_producto(modeloProducto [PK], tipoProducto)` (10 filas).
     - `sucursal` estaba en **1FN** (parcial `numeroCliente -> pais` y transitivas `ciudad -> estado -> pais`); se crearon `estado_ubicacion` (31 filas) y `ciudad_ubicacion` (51 filas).
   - **Consulta en RelaX vs SQL (`algebra.md`):**
     - Mostrar `08-reunion-natural.sql` (`producto NATURAL JOIN modelo_producto` con `costounitariousd > 2000` -> **4 filas**) o `13-division.sql` (pedidos que compraron todos los productos de `'Tráileres Monterrey'` -> **2 folios**: `100023` y `100031`).

---

## 2. Parte 2 — Proyecto Asignado: Obras Públicas (5 minutos)

1. **Sistema montado e incidencia (2 min):**
   - Mostrar el sitio estático publicado y la base `obras_publicas` montada en Docker (`1,247` obras sintéticas en Temascaltepec, esquema estrella con 10 dimensiones —5 SCD Tipo 2— desnormalizadas en **2FN** a propósito para ahorrar `JOIN`s en OLAP).
   - **Incidencia resuelta:** Separación de puertos/contenedores en Docker, rutas de `docker cp` en Windows (resuelto usando PowerShell en vez de Git Bash) y orden de carga con `--profile tools run --rm seed`.
2. **Las 3 consultas en Álgebra Relacional y SQL (`Proyecto-Asignado/CONSULTAS_ASIGNADO.md`) (3 min):**
   - **Consulta 1 (`public.py`):** Conteo de informes por obra -> $\gamma_{\text{id\_obra};\; \text{count}(\text{id\_informe})\to\text{total}}(\text{informes})$. Operador principal: **Agrupación ($\gamma$)**.
   - **Consulta 2 (`v_participacion_ciudadana`):** Propuestas y votos por región -> Usa **Selección ($\sigma$)**, **Proyección ($\pi$)**, **Reunión ($\bowtie$)**, **Reunión externa izquierda ($\text{⟕}$)** y **Agrupación ($\gamma$)**.
   - **Consulta 3 (`v_alertas_auditoria`):** Alertas críticas -> Usa **Reuniones ($\bowtie$)** del esquema estrella (`fact_eventos_auditoria` con `dim_tiempo`, `dim_tipo_evento`, `dim_obra`), **Selección ($\sigma$)** y **Proyección ($\pi$)**.

---

## 3. Parte 3 — Artículo y Mejoras (2 minutos)

1. **Resumen del manuscrito extendido (1 min):**
   - *From Synthetic Seeds to Federal Records...*: agrega una capa **Lakehouse** (SeaweedFS + Apache Iceberg + DuckDB) con **9 archivos oficiales** (SHCP 2020–2025, INEGI, CONEVAL), carga **1,537,019 registros proyecto-año** reales, mejora el criterio de costo **C1 por tipo de obra + C4 (regla R2)** (precisión `0.46 -> 0.51`, recall `0.35 -> 0.41`) y publica el mapa nacional con **253,346 obras de 2024**.
2. **Dos propuestas de mejora (1 min):**
   - **Mejora 1:** Cargar polígonos municipales reales del INEGI en la capa Plata (porque aproximar por cabecera municipal omite 783 obras en el Estado de México).
   - **Mejora 2:** Deflactar los montos de 2020–2025 con el índice de inflación (INPC) antes de calcular el criterio de costo C1.
