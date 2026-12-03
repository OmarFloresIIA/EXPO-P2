# Proyecto del Segundo Parcial — Bases de Datos

**Instituto Politécnico Nacional — Escuela Superior de Cómputo (ESCOM)**  
**Grupo:** 3BV1 | **Gestor del proyecto propio:** PostgreSQL 17 (Docker)

### Integrantes
- Brenda Roa Venegas
- Omar Flores Olivares

---

## 1. Proyecto propio (ERGON / ORBON — Ventas Industriales)

- **Aplicación web publicada (GitHub Pages):** `[PEGAR_AQUI_LINK_DE_TU_GITHUB_PAGES]`
- **Código de la página web (formulario):** [index.html](./index.html)
- **Evidencia del registro en la BD:** `[PEGAR_AQUI_RUTA_O_IMAGEN_DE_LA_CAPTURA]`

### Esquema y scripts de base de datos (10 tablas en 3FN / BCNF)
- **Esquema inicial (7 tablas base):** [01-esquema.sql](./Proyecto-Propio/Backend-ORBON/db/init/01-esquema.sql)
- **Migración 1 (Dominios y CHECK):** [02-dominios.sql](./Proyecto-Propio/Backend-ORBON/db/init/02-dominios.sql)
- **Migración 2 (Integridad referencial compuesta):** [03-referencias.sql](./Proyecto-Propio/Backend-ORBON/db/init/03-referencias.sql)
- **Migración 3 (Normalización a 3FN / BCNF — 10 tablas):** [003-normalizacion.sql](./Trabajo-Recopilado/PRACTICA678-DB/practica6-8/migraciones/003-normalizacion.sql)
- **Usuarios y permisos:** [permisos.sql](./Proyecto-Propio/Backend-ORBON/db/scripts/permisos.sql)
- **Carga de datos (COPY en transacción + normalización):** [poblar.py](./Proyecto-Propio/Backend-ORBON/db/poblar.py) y [base_datos_pedidos2.xlsx](./Proyecto-Propio/Backend-ORBON/db/base_datos_pedidos2.xlsx)
- **Guía de consultas en pgAdmin 4:** [CONSULTAS_PGADMIN.md](./Proyecto-Propio/CONSULTAS_PGADMIN.md)
- **Backend / API local (Flask):** [app.py](./Proyecto-Propio/Backend-ORBON/backend/app.py)

### Instrucciones rápidas para ejecutarlo localmente
Con Docker Desktop abierto, entra a `Proyecto-Propio/Backend-ORBON` en PowerShell (Windows) o Terminal (macOS) y ejecuta un solo comando:

```powershell
cd Proyecto-Propio\Backend-ORBON
.\iniciar.ps1
```

Esto levanta PostgreSQL 17 en el puerto `5434`, aplica el esquema, migraciones (incluyendo `003-normalizacion.sql`) y permisos, carga los 2,702 registros del Excel y enciende la API en `http://127.0.0.1:5000` (o `5001` en macOS). Para conectar la web pública se ejecuta `ngrok http 5000` (o `127.0.0.1:5001` en macOS). Más detalles en [Proyecto-Propio/Backend-ORBON/README.md](./Proyecto-Propio/Backend-ORBON/README.md).

### Práctica integrada 6, 7 y 8 (Completa)
- **Normalización (Dependencias funcionales, cierres, $F_{\min}$, 3FN y BCNF):** [normalizacion.md](./Trabajo-Recopilado/PRACTICA678-DB/practica6-8/normalizacion.md)
- **Almacén asignado frente a las formas normales:** [almacen-y-formas-normales.md](./Trabajo-Recopilado/PRACTICA678-DB/practica6-8/almacen-y-formas-normales.md)
- **Álgebra relacional y SQL (13 consultas de equipo + 3 del proyecto asignado):** [algebra.md](./Trabajo-Recopilado/PRACTICA678-DB/practica6-8/algebra.md)
- **Archivos `.sql` de las 13 consultas:** [consultas/](./Trabajo-Recopilado/PRACTICA678-DB/practica6-8/consultas)
- **Grupo de RelaX y script exportador:** [grupo.txt](./Trabajo-Recopilado/PRACTICA678-DB/practica6-8/relax/grupo.txt) y [exportar-grupo.py](./Trabajo-Recopilado/PRACTICA678-DB/practica6-8/relax/exportar-grupo.py)
- **Evidencias de ejecución en RelaX (19 capturas con árboles):** [evidencias.md](./Trabajo-Recopilado/PRACTICA678-DB/practica6-8/evidencias/evidencias.md)
- **Trabajo individual por integrante:** [omar.md](./Trabajo-Recopilado/PRACTICA678-DB/practica6-8/integrantes/omar.md) y [bren.md](./Trabajo-Recopilado/PRACTICA678-DB/practica6-8/integrantes/bren.md)

---

## 2. Proyecto asignado (Obras Públicas — IJCOPI)

- **Repositorio del fork:** `[PEGAR_AQUI_LINK_DE_TU_FORK]`
- **Versión estática publicada (GitHub Pages):** `[PEGAR_AQUI_LINK_DE_TU_GITHUB_PAGES_DEL_FORK]`
- **Carpeta local del proyecto asignado:** [Proyecto-Asignado](./Proyecto-Asignado)
- **Archivo con las 3 consultas, árboles de operadores, SQL, RelaX e incidencia de montaje:** [CONSULTAS_ASIGNADO.md](./Proyecto-Asignado/CONSULTAS_ASIGNADO.md)

### Instrucciones de montaje local
Desde la carpeta `Proyecto-Asignado`:

```powershell
cd Proyecto-Asignado
docker compose -f docker/compose.yml up -d db
docker compose -f docker/compose.yml --profile tools run --rm seed
```

Para consultar la base `obras_publicas` en PostgreSQL:

```powershell
docker exec -it obras-publicas-db-1 psql -U obras -d obras_publicas
```

Guía completa del repositorio en [Proyecto-Asignado/README.md](./Proyecto-Asignado/README.md) y [Proyecto-Asignado/lakehouse/consultas/README.md](./Proyecto-Asignado/lakehouse/consultas/README.md).

---

## 3. Artículo y exposición

### Referencia en APA 7
> Hurtado Avilés, G., González Casiano, U., Maldonado Mejía, M. T., & Zagal Flores, R. E. (2026). *From synthetic seeds to federal records: An extended dimensional data warehouse for municipal public works with a measured lakehouse layer* [Manuscrito enviado para publicación]. Escuela Superior de Cómputo, Instituto Politécnico Nacional. https://github.com/gabrielhuav/PublicMunicipalWorks_IJCOPI/blob/main/paper/ijcopi/Paper37_IJCOPI_v1_extendida.docx

*(Nota: El manuscrito se encuentra en revisión para la revista IJCOPI, por lo que aún no cuenta con DOI publicado. Copia local del manuscrito en [Paper37_IJCOPI_v1_extendida.docx](./Proyecto-Asignado/paper/ijcopi/Paper37_IJCOPI_v1_extendida.docx) y resumen de estudio en [articulo/resumen_articulo.md](./articulo/resumen_articulo.md)).*

### Dos propuestas de mejora

1. **Integrar polígonos municipales reales en el mapa**
   - **Limitación observada:** El sistema no almacena polígonos municipales y aproxima los filtros estatales usando la cabecera municipal más cercana. En el Estado de México (2024), esto deja fuera 783 obras de las 21,335 registradas.
   - **Qué cambiaríamos:** Cargar los polígonos municipales oficiales del Marco Geoestadístico del INEGI en la capa Plata para asignar cada obra según el polígono donde caen sus coordenadas.
   - **Cómo comprobaríamos que funciona:** Ejecutar nuevamente la consulta y vista del Estado de México 2024 y verificar que aparezcan las 21,335 obras completas sin registros omitidos en las fronteras.

2. **Ajustar los montos por inflación (INPC) en el criterio de costo C1**
   - **Limitación observada:** El criterio C1 por tipo de obra junta montos aprobados de 2020 a 2025 en pesos nominales sin ajustar por inflación, lo que provoca que obras recientes parezcan más caras que las de años anteriores solo por el cambio de precios.
   - **Qué cambiaríamos:** Agregar una tabla en la capa Plata con el Índice Nacional de Precios al Consumidor (INPC del INEGI) por año para convertir los montos a pesos constantes antes de calcular la mediana y el puntaje $z > 3$.
   - **Cómo comprobaríamos que funciona:** Comparar las obras marcadas con C1 antes y después del ajuste para comprobar que disminuyen las falsas alertas concentradas en 2024 y 2025.

### Presentación utilizada
- **Presentación en PDF:** [Presentacion_ORBON/presentacion.pdf](./Presentacion_ORBON/presentacion.pdf)
- **Código fuente en LaTeX (Beamer):** [Presentacion_ORBON/presentacion.tex](./Presentacion_ORBON/presentacion.tex)
- **Guía rápida de exposición:** [Presentacion_ORBON/GUIA_RAPIDA.md](./Presentacion_ORBON/GUIA_RAPIDA.md)

### Aportaciones de cada integrante

| Integrante | Aportaciones principales |
|---|---|
| **Brenda Roa Venegas** | Diseño y pruebas de restricciones de dominio, integridad referencial y permisos; normalización de `sucursal` (`estado_ubicacion` y `ciudad_ubicacion`), consultas en álgebra relacional y RelaX ([bren.md](./Trabajo-Recopilado/PRACTICA678-DB/practica6-8/integrantes/bren.md)); análisis del artículo y propuestas de mejora. |
| **Omar Flores Olivares** | Configuración de PostgreSQL 17 en Docker, migraciones, carga de datos y conexión entre el formulario web y la base local mediante API; normalización de `producto` (`modelo_producto`), consultas en álgebra relacional y RelaX ([omar.md](./Trabajo-Recopilado/PRACTICA678-DB/practica6-8/integrantes/omar.md)); montaje y consultas del proyecto asignado. |
