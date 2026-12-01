# Resumen del Artículo (Parte 3 de la Exposición — 2 minutos)

## 1. El Problema
En la mayoría de los municipios de México, los datos de obras públicas (presupuestos, contratistas, avances físicos y fotos) se llevan en hojas de Excel sueltas o sistemas aislados. Eso hace muy difícil:
- Ver el **historial de cambios** de una obra (por ejemplo, si le subieron el presupuesto o cambió de estatus).
- Detectar a tiempo **obras atrasadas** o con **pagos irregulares**.
- Mostrarle la información de forma clara a los ciudadanos en un mapa.
---

## 2. Los Datos y el Método

### ¿Qué datos usa?
Combina **9 archivos oficiales abiertos** (verificados con hash `SHA-256` para asegurar que no fueron alterados):
1. **SHCP (2020–2025):** Más de 2 millones de reportes de gasto federalizado en obras públicas de los 32 estados.
2. **INEGI (Censo 2020 y CNGMD 2023):** Población por localidad (189,432 localidades) y contrataciones públicas municipales.
3. **CONEVAL (2020):** Índice de rezago social de los 2,469 municipios.

### ¿Qué método / arquitectura usa?
Une un **Data Warehouse en PostgreSQL** con un **Data Lakehouse** (sin usar plataformas caras como Spark):
- **Bronce (SeaweedFS / S3):** Guarda los 9 archivos CSV originales intactos.
- **Plata (Apache Iceberg):** Limpia y organiza los datos en 10 tablas (`11 millones` de filas) con historial por año.
- **Oro (Parquet + DuckDB):** Genera las tablas analíticas y alimenta el mapa web estático.
- **Data Warehouse (PostgreSQL):** Tiene un esquema estrella con **dimensiones SCD Tipo 2** (guardan cada versión histórica cuando un proyecto cambia de año a año) y **1,537,019 registros proyecto-año**.
- **Reglas de alerta (C1 a C4):**
  - **C1 (Costo atípico por tipo):** El costo unitario de la obra es mucho más alto que la mediana de obras de su mismo tipo ($z > 3$).
  - **C2 (Retraso extremo):** La obra lleva más de **120 días** de retraso.
  - **C3 (Inconsistencia físico vs financiero):** Avance físico menor a **30%**, pero ya se pagó más del **80%**.
  - **C4 (Pago adelantado):** El porcentaje pagado supera al avance físico por más de **30 puntos**.

---

## 3. Resultado Principal y Avance vs. Primer Parcial

| Qué se tenía en el 1er Parcial | Qué se logró ahora en el 2do Parcial |
|---|---|
| Solo datos **sintéticos (inventados)** de un municipio (Temascaltepec: 1,247 obras simuladas). | Se cargaron **1,537,019 registros reales** de obras federales de todo México (2020–2025) sin romper las tablas originales. |
| El almacenamiento S3 solo guardaba fotos, no se podía consultar con SQL. | Se creó el **Lakehouse real** con Apache Iceberg y DuckDB. |
| La regla C1 comparaba todas las obras revueltas (una carretera normal parecía anomalía frente a una escuela). | Se corrigió **C1 por tipo de obra** y se agregó **C4** (regla R2), subiendo la precisión de **0.46 a 0.51** y el recall de **0.35 a 0.41**. |
| Mapa de prueba con solo 6 obras en el navegador. | Mapa nacional interactivo con **253,346 obras de 2024** y comparación satelital **antes y después** (Esri Wayback). |

**Resultado clave de rendimiento:** Se hicieron **7 consultas iguales** en PostgreSQL y en el Lakehouse (DuckDB). Ambas dieron **exactamente el mismo resultado**, pero:
- **DuckDB (Lakehouse)** fue mucho más rápido en sumas de todo el país (ej. `21 ms` contra `552 ms` en PostgreSQL).
- **PostgreSQL (Data Warehouse)** fue más rápido buscando un solo municipio o estado gracias a sus índices (`2.4 ms` contra `33 ms`).

---

## 4. Dos Propuestas de Mejora (con la estructura exacta que pide el PDF)

### Mejora 1: Usar polígonos municipales reales en el mapa
- **Limitación observada:** El artículo menciona (Sección 9.4, Figura 5) que el lago no tiene los polígonos de los municipios y ubica cada municipio solo por su cabecera más cercana. Por esa aproximación, al filtrar el Estado de México en 2024 se quedan fuera **783 obras** (solo muestra 20,552 de 21,335).
- **Qué cambiaría:** Cargar los polígonos municipales oficiales del Marco Geoestadístico del INEGI en la capa Plata para validar en qué municipio cae cada coordenada `(latitud, longitud)`.
- **Cómo comprobaría si funciona:** Ejecutar de nuevo el filtro del Estado de México 2024 y comprobar que las 21,335 obras aparezcan completas sin omitir las 783 de las orillas.

### Mejora 2: Ajustar los montos por inflación antes de aplicar el criterio C1
- **Limitación observada:** En la Sección 9.3 los autores señalan que, al calcular el criterio C1 sobre los registros reales de 2020 a 2025, juntaron los montos en pesos nominales **sin ajuste por inflación**. Eso hace que las obras de 2024 o 2025 parezcan artificialmente más caras que las de 2020.
- **Qué cambiaría:** Agregar en la capa Plata una tabla con el índice de inflación anual (INPC de INEGI) para convertir todos los montos a pesos de un mismo año base antes de calcular la mediana y la desviación en C1.
- **Cómo comprobaría si funciona:** Comparar la lista de obras marcadas con C1 antes y después del ajuste y verificar que los años recientes (2024–2025) no concentren falsas alertas solo por el aumento general de precios.

*(Opción extra sencilla por si prefieren hablar del backend: En la Sección 7.2 la ruta `/api/public/obras` tarda `566 ms` porque devuelve todas las obras de golpe sin paginación; el cambio sería agregar `LIMIT` y `OFFSET` en la ruta de Flask, y se comprobaría midiendo con `medir_rendimiento.py` que el tiempo baje de `566 ms` a menos de `50 ms`).*

---

## 5. Guion rápido para decirlo en 2 minutos

> **Minuto 1 (Problema, datos, método y avance):**
> "El artículo ataca el problema de que los datos de obras públicas suelen estar dispersos en hojas de cálculo sin historial auditable.
> En el primer parcial el proyecto solo usaba datos sintéticos de Temascaltepec en un Data Warehouse en PostgreSQL. El gran avance de esta versión extendida es que construye una capa **Lakehouse** con **9 archivos oficiales** de SHCP, INEGI y CONEVAL de 2020 a 2025, usando SeaweedFS en bronce, **Apache Iceberg** en plata y **DuckDB** en oro.
> Con esto cargaron más de **1.5 millones de registros proyecto-año** reales, publicaron un mapa nacional con **253 mil obras de 2024**, mejoraron la regla de detección de costos comparando por **tipo de obra** y demostraron en 7 consultas que el Lakehouse es más rápido para sumas nacionales y PostgreSQL es más rápido para consultas de un solo municipio."
>
> **Minuto 2 (Las 2 mejoras):**
> "A partir del artículo proponemos dos mejoras:
> **La primera** es sobre el mapa: observamos que el sistema aproxima los estados por la cabecera municipal más cercana porque no guarda polígonos, lo que deja fuera 783 obras en el Estado de México. Cambiaríamos esto agregando los polígonos oficiales del INEGI en la capa Plata, y lo comprobaríamos verificando que el filtro estatal muestre el 100% de los registros.
> **La segunda** es sobre el criterio de costo C1: el artículo menciona que compara montos de 2020 a 2025 sin ajustar por inflación. Agregaríamos una tabla con el índice de inflación anual (INPC) para comparar todos los años en pesos constantes, y lo comprobaríamos midiendo que disminuyan las falsas alertas de sobrecosto en los años más recientes."

## Referencia en APA 7

> Hurtado Avilés, G., González Casiano, U., Maldonado Mejía, M. T., & Zagal Flores, R. E. (2026). *From synthetic seeds to federal records: An extended dimensional data warehouse for municipal public works with a measured lakehouse layer* [Manuscrito enviado para publicación]. Escuela Superior de Cómputo, Instituto Politécnico Nacional. https://github.com/gabrielhuav/PublicMunicipalWorks_IJCOPI/blob/main/paper/ijcopi/Paper37_IJCOPI_v1_extendida.docx
