# Guion de Exposición (13 minutos) — Proyecto Segundo Parcial

**Equipo:** Brenda Roa Venegas y Omar Flores Olivares · **Grupo:** 3BV1 (ESCOM - IPN)  
**Presentación:** `DB EXPOSICION 2` (Canva, 23 diapositivas) · **Meta de ensayo:** ~12 minutos (1 min de margen)

---

## Parte 1 — Proyecto Propio: ORBON (6 minutos | Diapositivas 1 a 18)

### 0:00 – 0:45 · Diapositivas 1 a 4 (Portada, Índice y Resumen) — *Brenda*
> "Buenos días/tardes, somos Brenda Roa y Omar Flores del grupo 3BV1. Nuestra exposición se divide en tres partes: el proyecto propio ORBON con la práctica 6, 7 y 8; el proyecto asignado de Obras Públicas; y el artículo con nuestras dos mejoras.
>
> *(Diapositiva 4)* ORBON es una empresa B2B de aceites industriales con tres líneas: OMNIGOLD, HYVOLT y HYPRENE. Para sustituir registros aislados, desarrollamos un portal web operativo donde el personal puede dar seguimiento a pedidos y envíos, consultar el directorio de clientes y registrar clientes nuevos validados en la base de datos."

### 0:45 – 1:30 · Diapositivas 5 a 8 (Modelo EER y Relacional) — *Brenda*
> "Partimos de un modelo EER con especializaciones en cliente, producto y transportista. Al pasarlo al modelo relacional actualizado y normalizarlo, pasamos de 7 tablas iniciales a 10 tablas en 3FN y BCNF, agregando `modelo_producto`, `estado_ubicacion` y `ciudad_ubicacion`."

### 1:30 – 3:30 · Diapositivas 9 a 12 (GitHub Pages, Conexión, Registro y pgAdmin) — *Omar / Brenda*
> *(Diapositivas 9–10)* "Nuestra interfaz está publicada en GitHub Pages, pero por seguridad el navegador nunca se conecta directo a PostgreSQL. Cuando el trabajador envía el formulario, JavaScript usa `fetch()` para mandar un JSON en `POST` por el túnel `ngrok` hasta nuestra API local en Flask (`app.py`). La API lee las credenciales desde el archivo privado `.env` y ejecuta el `INSERT` en PostgreSQL dentro de Docker en el puerto `5434`.
>
> *(Diapositivas 11–12 — Demo en vivo)* Vamos a la pestaña **Registrar Cliente**, llenamos los datos de prueba y guardamos. En **Seguimiento de Pedidos** y **Directorio de Clientes** también vemos los registros en tiempo real. Ahora abrimos **pgAdmin 4**, ejecutamos `SELECT * FROM cliente WHERE numerocliente = ...;` y comprobamos que la fila guardada coincide exactamente con lo capturado."

### 3:30 – 4:30 · Diapositivas 13 a 15 (Integridad, Permisos y Scripts) — *Brenda*
> *(Diapositiva 14)* "La base protege sus datos con dominios de correo y teléfono (`02-dominios.sql`), reglas `CHECK` para validar RFC, CP, subtipos de cliente y que `precio >= costo`. Además, en `envio` pusimos una llave foránea compuesta `(folio, numerocliente) -> pedido` para impedir asignar un envío a otro cliente; usamos `RESTRICT` en pedidos y envíos, y `CASCADE` en detalles y sucursales.
>
> *(Diapositiva 15)* Separamos los permisos en tres roles (`permisos.sql`): `usuario_app` para la API, `usuario_consulta` solo con `SELECT`, y `usuario_admin` como dueño de tablas. Todos los scripts están en `Proyecto-Propio/Backend-ORBON/db/` y `poblar.py` carga los 2,702 registros con `COPY` en una sola transacción."

### 4:30 – 6:00 · Diapositivas 16 a 18 (Práctica integrada 6, 7 y 8) — *Brenda / Omar*
> *(Diapositiva 17)* "Para la práctica integrada normalizamos dos tablas: en `producto` había una dependencia transitiva `claveProducto -> modeloProducto -> tipoProducto`, por lo que extrajimos `modelo_producto` (10 filas). En `sucursal` había una dependencia parcial y transitiva de ubicación, así que creamos `estado_ubicacion` (31) y `ciudad_ubicacion` (51). Con eso las 10 tablas quedan en BCNF.
>
> *(Diapositiva 18)* Finalmente, comparamos RelaX contra SQL: en la reunión natural de `producto` con `modelo_producto` (costo > 2,000 USD) ambos arrojan las mismas 4 filas; y en división, ambos devuelven los 2 folios (`100023` y `100031`) que compraron todos los productos de `'Tráileres Monterrey'`."

---

## Parte 2 — Proyecto Asignado: Obras Públicas (5 minutos | Diapositiva 19 + Demo en vivo)

### 6:00 – 7:45 · Diapositiva 19 + Sistema montado e Incidencia — *Omar*
> "Pasamos al proyecto asignado: monitoreo de Obras Públicas Municipales. Aquí vemos su sitio estático publicado y, en nuestro entorno local, levantamos su contenedor de PostgreSQL (`obras_publicas`) con 1,247 obras de Temascaltepec en un esquema estrella de 2 tablas de hechos y 10 dimensiones (5 SCD Tipo 2, en 2FN para evitar `JOIN`s en analítica).
>
> Durante el montaje resolvimos tres incidencias: separamos puertos de Docker (`5434` para ORBON y `55432` para Obras Públicas), en Windows evitamos que Git Bash alterara las rutas de `docker cp` usando PowerShell, y ejecutamos `--profile tools run --rm seed` para respetar el orden entre DDL, triggers y datos."

### 7:45 – 11:00 · Las 3 Consultas en vivo (Álgebra, Árbol y SQL) — *Omar / Brenda*
*(Mostrar en vivo en PostgreSQL / RelaX siguiendo `Proyecto-Asignado/CONSULTAS_ASIGNADO.md`)*

1. **Consulta 1 (`public.py`):**
   > "Pregunta cuántos informes tiene cada obra. Su operador principal es la agrupación ($\gamma_{\text{id\_obra};\,\text{count(id\_informe)}}$) sobre `informes`, que en SQL corresponde a `GROUP BY id_obra`."
2. **Consulta 2 (`v_participacion_ciudadana`):**
   > "Calcula propuestas y votos por región y año conservando las que tienen 0 votos. Combina selección ($\sigma$), proyección ($\pi$), reunión ($\bowtie$), reunión externa izquierda ($\text{⟕}$ —operador clave para no perder propuestas sin votos—) y agrupación ($\gamma$)."
3. **Consulta 3 (`v_alertas_auditoria`):**
   > "Lista los eventos críticos que requieren atención o tienen importancia $\ge 8$. Su operador principal son las reuniones ($\bowtie$) entre `fact_eventos_auditoria` y tres dimensiones (`dim_tiempo`, `dim_tipo_evento`, `dim_obra`), seguidas de selección ($\sigma$) y proyección ($\pi$)."

---

## Parte 3 — Artículo y Mejoras (2 minutos | Diapositivas 20 a 23)

### 11:00 – 12:00 · Diapositivas 20 y 21 (Resumen del manuscrito) — *Brenda*
> "Para cerrar, el manuscrito extendido resuelve que los municipios manejan sus obras en hojas sueltas sin historial auditable. El avance frente al primer parcial es enorme: sobre el almacén en PostgreSQL agregaron un Lakehouse con 9 fuentes oficiales (SHCP, INEGI y CONEVAL, verificadas con `SHA-256`) dividido en Bronce (SeaweedFS), Plata (Apache Iceberg) y Oro (Parquet/DuckDB). Pasaron de 1,247 obras sintéticas a más de 1.5 millones de registros reales, publicaron el mapa nacional con 253,346 obras y comprobaron que DuckDB es más rápido en sumas nacionales (`21 ms`) mientras PostgreSQL gana en filtros por municipio (`2.4 ms`)."

### 12:00 – 13:00 · Diapositivas 22 y 23 (2 Propuestas de Mejora) — *Brenda*
> *(Diapositiva 22)* "Nuestra primera mejora es sobre el mapa: vimos que aproxima cada municipio por su cabecera más cercana porque no guarda polígonos, dejando fuera 783 obras en el Estado de México. Cargaríamos los polígonos oficiales del INEGI en la capa Plata y comprobaríamos que al filtrar Estado de México 2024 aparezcan completas las 21,335 obras.
>
> *(Diapositiva 23)* La segunda mejora es sobre el criterio de costo C1: compara montos de 2020 a 2025 en pesos nominales sin ajustar por inflación, haciendo que obras recientes parezcan más caras. Agregaríamos una tabla del INPC del INEGI en la capa Plata para pasar todo a pesos constantes antes de calcular la mediana y `z > 3`, y comprobaríamos que bajen las falsas alertas concentradas en 2024 y 2025. Muchas gracias, quedamos atentos a sus preguntas."
