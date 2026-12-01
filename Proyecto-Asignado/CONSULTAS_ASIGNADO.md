# Segunda Parte — Proyecto Asignado (`PublicMunicipalWorks_DWH` / `IJCOPI`)

**Equipo:** Brenda Roa Venegas y Omar Flores Olivares · Grupo 3BV1 (ESCOM - IPN)

---

## 1. ¿Qué hace el sistema y qué datos carga?

El proyecto asignado es una plataforma de **monitoreo geoespacial y transparencia de obras públicas municipales**:
1. **Almacén dimensional (Data Warehouse en PostgreSQL):** Esquema en estrella (`warehouse.*`) con **2 tablas de hechos** (`fact_eventos_auditoria` y `fact_obra_mensual`) y **10 dimensiones** (5 de ellas de tipo **SCD Tipo 2** para guardar el historial de cambios de obras, regiones, constructoras, personal y presupuestos). En la semilla base carga **1,247 obras sintéticas** en 55 comunidades de Temascaltepec, **14,885 informes** y **55,740 eventos de auditoría**.
2. **Capa Lakehouse (versión extendida IJCOPI):** Integra **9 archivos oficiales** (SHCP 2020–2025, Censo INEGI 2020, CNGMD 2023 y Rezago Social CONEVAL 2020) en tres capas: **Bronce** (SeaweedFS / S3 con verificación `SHA-256`), **Plata** (10 tablas Apache Iceberg) y **Oro** (Parquet consultado con DuckDB), cargando además **1,537,019 registros proyecto-año** reales al almacén sin romper las 34 tablas originales.

---

## 2. Montaje local e incidencia resuelta

### Comandos de montaje
Desde la carpeta `Proyecto-Asignado`:

```powershell
docker compose -f docker/compose.yml up -d db
docker compose -f docker/compose.yml --profile tools run --rm seed
```

### Incidencias encontradas y cómo las resolvimos
1. **Conflicto de puertos / contenedores de PostgreSQL en Docker:** Al tener levantado nuestro PostgreSQL del proyecto propio, cuidamos que el propio corriera en el puerto `5434` (`pg-ventas-expo`) y el del proyecto asignado en su contenedor `obras-publicas-db-1`, verificando con `docker ps` que no chocaran.
2. **Rutas al copiar consultas en Windows (Git Bash vs. PowerShell):** Al copiar scripts SQL al contenedor con `docker cp lakehouse/consultas/. obras-publicas-db-1:/consultas`, Git Bash en Windows convierte `/consultas` en una ruta `C:/Program Files/Git/consultas` y falla. Lo resolvimos ejecutando los comandos directamente desde **PowerShell** (o anteponiendo `MSYS_NO_PATHCONV=1`).
3. **Dependencia del orden de inicialización en funciones PL/pgSQL:** En `FUNCIONES Y TRIGGERS.sql`, la función `warehouse.generar_snapshot_mensual` requiere que el esquema `warehouse` y la declaración `rec RECORD;` estén cargados después del DDL base; usando el perfil `--profile tools run --rm seed` del `docker/compose.yml`, los scripts se ejecutan en el orden correcto y la base queda poblada al 100%.

---

## 3. Las 3 Consultas del Proyecto Asignado (Álgebra Relacional, Árboles y SQL)

Estas son las tres consultas trabajadas en la práctica integrada (`algebra.md` — Ejercicio 2.3), tomadas del backend (`backend/routes/public.py`) y de las vistas analíticas del almacén (`db/arquitectura/FUNCIONES Y TRIGGERS.sql`). Entre las tres cubren **selección ($\sigma$)**, **proyección ($\pi$)**, **reunión ($\bowtie$ y $\text{⟕}$)** y **agrupación ($\gamma$)**.

---

### Consulta 1 — Conteo de informes por obra (`backend/routes/public.py`, línea 75)

1. **Pregunta:** ¿Cuántos informes mensuales de avance se han registrado para cada obra pública?
2. **Expresión en álgebra relacional:**
   $$\gamma_{\text{id\_obra};\; \text{count}(\text{id\_informe}) \to \text{total\_informes}}(\text{informes})$$
   ```text
   gamma id_obra; count(id_informe)->total_informes (informes)
   ```
3. **Árbol de operadores:**
   ```text
   γ id_obra; count(id_informe) → total_informes
       │
   informes
   ```
4. **Operador principal:** La **agrupación y agregación ($\gamma$)**, porque recorre la tabla `informes`, agrupa los registros por `id_obra` y cuenta cuántos reportes tiene cada obra (evitando hacer miles de consultas individuales desde Python).
5. **SQL equivalente para ejecutar en PostgreSQL (`obras_publicas`):**
   ```sql
   SELECT id_obra, COUNT(id_informe) AS total_informes
   FROM public.informes
   GROUP BY id_obra
   ORDER BY total_informes DESC, id_obra
   LIMIT 10;
   ```
   *Correspondencia con el álgebra:* El `GROUP BY id_obra` junto con `COUNT(id_informe) AS total_informes` en el `SELECT` implementan directamente el operador $\gamma_{\text{id\_obra};\; \text{count}(\text{id\_informe}) \to \text{total\_informes}}$ sobre la relación `public.informes`.

---

### Consulta 2 — Participación ciudadana por región (`warehouse.v_participacion_ciudadana`)

1. **Pregunta:** Para cada región y año de convocatoria, ¿cuántas propuestas ciudadanas se registraron y cuántos votos se emitieron en total (incluyendo las propuestas que aún tienen 0 votos)?
2. **Expresión en álgebra relacional:**
   $$V \leftarrow \text{fact\_eventos\_auditoria} \bowtie \pi_{\text{tipo\_evento\_key}}\big(\sigma_{\text{codigo\_evento} = \text{'VOTO\_EMITIDO'}}(\text{dim\_tipo\_evento})\big)$$
   $$\gamma_{\text{region, anio\_convocatoria};\; \text{count}(\text{propuesta\_id}) \to \text{total\_propuestas},\; \text{count}(\text{evento\_key}) \to \text{total\_votos}}\big(\text{dim\_propuesta} \text{ ⟕ } V\big)$$
   ```text
   V = fact_eventos_auditoria natural join (pi tipo_evento_key (sigma codigo_evento = 'VOTO_EMITIDO' (dim_tipo_evento)))
   gamma region, anio_convocatoria; count(propuesta_id)->total_propuestas, count(evento_key)->total_votos (dim_propuesta left outer join V)
   ```
3. **Árbol de operadores:**
   ```text
   γ region, anio_convocatoria; count(propuesta_id) → total_propuestas, count(evento_key) → total_votos
       │
      ⟕ (propuesta_key)
     ╱   ╲
   dim_propuesta   ⋈ (tipo_evento_key)
                  ╱   ╲
   fact_eventos_auditoria   π tipo_evento_key
                                │
                            σ codigo_evento = 'VOTO_EMITIDO'
                                │
                            dim_tipo_evento
   ```
4. **Operador principal:** La **reunión externa izquierda ($\text{⟕}$)** seguida de la **agrupación ($\gamma$)** (además de la selección $\sigma$, proyección $\pi$ y reunión $\bowtie$ para filtrar los eventos de tipo `'VOTO_EMITIDO'`), porque conserva todas las propuestas de `dim_propuesta` aunque no tengan votos en `fact_eventos_auditoria`.
5. **SQL equivalente para ejecutar en PostgreSQL (`obras_publicas`):**
   ```sql
   SELECT
       dp.region,
       dp.anio_convocatoria,
       COUNT(DISTINCT dp.propuesta_id) AS total_propuestas,
       COUNT(v.evento_key) AS total_votos
   FROM warehouse.dim_propuesta dp
   LEFT JOIN warehouse.fact_eventos_auditoria v
       ON dp.propuesta_key = v.propuesta_key
      AND v.tipo_evento_key = (
          SELECT tipo_evento_key
          FROM warehouse.dim_tipo_evento
          WHERE codigo_evento = 'VOTO_EMITIDO'
      )
   GROUP BY dp.region, dp.anio_convocatoria
   ORDER BY dp.anio_convocatoria DESC, total_votos DESC
   LIMIT 10;
   ```
   *(También se puede consultar la vista directa: `SELECT * FROM warehouse.v_participacion_ciudadana LIMIT 10;`).*

---

### Consulta 3 — Alertas de auditoría (`warehouse.v_alertas_auditoria`)

1. **Pregunta:** ¿Cuáles son los eventos de auditoría que requieren atención inmediata o tienen un nivel de importancia mayor o igual a 8, mostrando su fecha, código de evento, obra y monto?
2. **Expresión en álgebra relacional:**
   $$J \leftarrow ((\text{fact\_eventos\_auditoria} \bowtie \text{dim\_tiempo}) \bowtie \text{dim\_tipo\_evento}) \bowtie \text{dim\_obra}$$
   $$\pi_{\text{evento\_key, fecha, codigo\_evento, obra\_id, nombre\_obra, monto\_costo}}\big(\sigma_{\text{requiere\_atencion} = \text{true} \;\lor\; \text{nivel\_importancia} \ge 8}(J)\big)$$
   ```text
   J = ((fact_eventos_auditoria natural join dim_tiempo) natural join dim_tipo_evento) natural join dim_obra
   pi evento_key, fecha, codigo_evento, obra_id, nombre_obra, monto_costo (sigma requiere_atencion = true or nivel_importancia >= 8 (J))
   ```
3. **Árbol de operadores:**
   ```text
   π evento_key, fecha, codigo_evento, obra_id, nombre_obra, monto_costo
       │
   σ requiere_atencion = true ∨ nivel_importancia ≥ 8
       │
      ⋈ (obra_key)
     ╱   ╲
    ⋈     dim_obra
   ╱ ╲
  ⋈   dim_tipo_evento
 ╱ ╲
fact_eventos_auditoria  dim_tiempo
   ```
4. **Operador principal:** Las **reuniones ($\bowtie$)** del esquema estrella entre la tabla de hechos `fact_eventos_auditoria` y las 3 dimensiones (`dim_tiempo`, `dim_tipo_evento`, `dim_obra`), combinadas con la **selección ($\sigma$)** de eventos críticos y la **proyección ($\pi$)** de las columnas del reporte.
5. **SQL equivalente para ejecutar en PostgreSQL (`obras_publicas`):**
   ```sql
   SELECT
       fea.evento_key,
       t.fecha AS fecha_evento,
       te.codigo_evento,
       o.obra_id,
       o.nombre_obra,
       fea.monto_costo
   FROM warehouse.fact_eventos_auditoria fea
   JOIN warehouse.dim_tiempo t ON fea.tiempo_key = t.tiempo_key
   JOIN warehouse.dim_tipo_evento te ON fea.tipo_evento_key = te.tipo_evento_key
   JOIN warehouse.dim_obra o ON fea.obra_key = o.obra_key
   WHERE fea.requiere_atencion = TRUE
      OR te.nivel_importancia >= 8
   ORDER BY t.fecha DESC
   LIMIT 10;
   ```
   *(También se puede consultar la vista directa: `SELECT evento_key, fecha_evento, codigo_evento, obra_id, nombre_obra, monto_costo, tipo_alerta FROM warehouse.v_alertas_auditoria LIMIT 10;`).*

---

## 4. Mini-grupo para probar las 3 consultas en RelaX

Como todos los operadores usados en las 3 consultas ($\sigma, \pi, \bowtie, \text{⟕}, \gamma$) están soportados por **RelaX**, puedes pegar este bloque pequeño en el **Group Editor** de RelaX para ejecutar en vivo cualquiera de las 3 expresiones de arriba:

```text
group: Proyecto Asignado Obras Publicas

informes = {
  id_informe:number, id_obra:string
  1, 'OBR-001'
  2, 'OBR-001'
  3, 'OBR-002'
  4, 'OBR-003'
  5, 'OBR-003'
  6, 'OBR-003'
}

dim_tiempo = {
  tiempo_key:number, fecha:string
  20260115, '2026-01-15'
  20260210, '2026-02-10'
  20260305, '2026-03-05'
}

dim_tipo_evento = {
  tipo_evento_key:number, codigo_evento:string, nivel_importancia:number
  1, 'VOTO_EMITIDO', 3
  2, 'REGISTRO_COSTO', 9
  3, 'MODIFICACION_PRESUPUESTO', 8
  4, 'INFORME_MENSUAL', 5
}

dim_obra = {
  obra_key:number, obra_id:string, nombre_obra:string
  10, 'OBR-001', 'Rehabilitacion Red Agua Potable Centro'
  20, 'OBR-002', 'Pavimentacion Camino Real Temascaltepec'
  30, 'OBR-003', 'Construccion Tanque San Mateo'
}

dim_propuesta = {
  propuesta_key:number, propuesta_id:string, region:string, anio_convocatoria:number
  100, 'PROP-01', 'Cabecera Municipal', 2026
  200, 'PROP-02', 'Cabecera Municipal', 2026
  300, 'PROP-03', 'San Francisco Oxtotilpan', 2026
}

fact_eventos_auditoria = {
  evento_key:number, tiempo_key:number, tipo_evento_key:number, obra_key:number, propuesta_key:number, requiere_atencion:boolean, monto_costo:number
  5001, 20260115, 1, 10, 100, false, 0
  5002, 20260115, 1, 10, 100, false, 0
  5003, 20260210, 2, 20, 200, true, 1450000
  5004, 20260305, 3, 30, 200, false, 890000
  5005, 20260305, 4, 10, 200, false, 120000
}
```
