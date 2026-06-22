# VinoTech - Wine Analytics Platform

Aplicación web para análisis, gestión y explotación de reseñas de vinos. El sistema integra una interfaz en NiceGUI, autenticación por roles, pipeline ELT desde PocketBase hacia Parquet y MonetDB, dashboards analíticos, búsqueda avanzada, CRUD de catálogos, reportes, exportaciones, clientes, usuarios y alertas personalizadas.

Repositorio: `https://github.com/jcedenoi4/Kiro1.0`

## Información del Autor

| Campo | Detalle |
|---|---|
| Autor | Jilmar Cedeño |
| Correo | jcedenoi4@uteq.edu.ec |
| Fecha | Junio 2026 |
| Proyecto | VinoTech / Kiro1.0 |

## Resumen del Sistema

VinoTech trabaja sobre el dataset `Wine Reviews`, con más de 130.000 reseñas de vinos catalogadas por país, región, bodega, variedad, catador, precio y puntuación. La aplicación organiza los datos en un modelo analítico con tabla de hechos y dimensiones en MonetDB, usando archivos Parquet como zonas intermedias de procesamiento.

El flujo principal es:

```text
PocketBase -> Zona Crudo Parquet -> Zona Procesamiento Parquet -> Zona Procesado Parquet -> MonetDB -> NiceGUI
```

## Funcionalidades Actuales

- Login con sesiones por usuario y control de acceso por roles: `Admin`, `Analista` y `Viewer`.
- Dashboard con métricas generales del dataset, reseñas por rango de puntos, tendencia por precio, países principales y variedades.
- Página de rendimiento analítico con filtros para explorar puntuaciones, precios, países, variedades y bodegas.
- Búsqueda avanzada con filtros, paginación, exportación CSV y búsquedas favoritas por usuario.
- Ranking de top vinos y análisis de catadores.
- Catálogo CRUD para reseñas y dimensiones: países, variedades, bodegas, catadores, provincias, regiones, designaciones, rangos de puntos, rangos de precio y vinos.
- Pipeline ELT completo desde PocketBase a MonetDB, con carga por Parquet, reset de base de datos y generación de registros sintéticos.
- Auditoría del pipeline y operaciones de carga.
- Exportaciones de datos a CSV/Excel con historial.
- Reportes analíticos en PDF y CSV con historial de generación.
- Administración de usuarios con creación, edición, activación/desactivación y eliminación.
- Administración de clientes y suscripciones.
- Alertas personalizadas por precio o puntuación, evaluadas manualmente o al finalizar el pipeline.
- Página de configuración con información del entorno y conexiones.
- Soporte para ejecución local y con Docker Compose.

## Roles y Accesos

| Rol | Accesos principales |
|---|---|
| Admin | Todas las páginas: pipeline, usuarios, clientes, configuración, CRUD, reportes, exportaciones, alertas y analítica. |
| Analista | Analítica, búsqueda, catálogo, reportes, exportaciones y alertas. |
| Viewer | Dashboard, analítica, búsqueda, top vinos, catadores y alertas. |

Credenciales iniciales de desarrollo:

| Usuario | Contraseña | Rol |
|---|---|---|
| `admin` | `admin123` | Admin |
| `jilmar` | `kiro2025` | Admin |

> Cambiar estas credenciales antes de usar el sistema en un entorno real.

## Arquitectura del Proyecto

```text
.
├── app/
│   ├── main.py                     # Punto de entrada principal NiceGUI
│   ├── run.py                      # Entrada alternativa como paquete
│   ├── core/
│   │   ├── bootstrap.py            # Arranque de servicios y tablas base
│   │   ├── config.py               # Configuración por variables de entorno
│   │   └── paths.py                # Rutas internas del proyecto
│   ├── backend/
│   │   ├── auth.py                 # Login, sesiones, roles y usuarios
│   │   ├── pipeline.py             # Pipeline PocketBase -> Parquet -> MonetDB
│   │   ├── crud.py                 # Consultas, CRUD, auditoría, clientes y exportaciones
│   │   ├── reportes.py             # Reportes PDF/CSV
│   │   ├── alertas.py              # Alertas configurables
│   │   ├── api/                    # Rutas API auxiliares
│   │   ├── repositories/           # Adaptadores del backend
│   │   └── services/               # Servicios PocketBase, MonetDB y Parquet
│   └── frontend/
│       ├── layout.py               # Sidebar, topbar y navegación por rol
│       ├── theme.py                # Estilos visuales
│       └── pages/                  # Páginas de la aplicación
├── data/                           # Datos locales y zonas Parquet
├── docs/                           # Entregables académicos/documentación
├── diagrams/                       # Diagramas de arquitectura
├── specs/                          # Especificaciones del sistema
├── openspec/                       # Cambios y especificaciones OpenSpec
├── src/                            # Scripts académicos auxiliares
├── threat_model/                   # Modelo de amenazas STRIDE
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Tecnologías

- Python 3.12
- NiceGUI para la interfaz web
- FastAPI/Uvicorn como base web usada por NiceGUI
- PocketBase como fuente transaccional
- Parquet/PyArrow para zonas de datos
- MonetDB como base analítica
- Pandas para procesamiento
- ReportLab para generación de PDF
- Matplotlib/OpenPyXL para entregables académicos
- PyTM para modelado de amenazas
- Docker y Docker Compose para ejecución contenerizada

## Instalación Local

1. Crear y activar un entorno virtual:

```bash
python -m venv .venv
.venv\Scripts\activate
```

2. Instalar dependencias:

```bash
pip install -r requirements.txt
```

3. Verificar servicios requeridos:

- PocketBase disponible en `http://127.0.0.1:8090`.
- MonetDB instalado o accesible en `localhost:50000`.
- La colección configurada para datos de vinos debe llamarse `WineReviews`, salvo que se cambie con variables de entorno.

4. Ejecutar la aplicación:

```bash
python main.py
```

También se puede ejecutar como módulo:

```bash
python -m app.main
```

La aplicación abre en:

```text
http://localhost:8080
```

## Ejecución con Docker

El proyecto incluye `Dockerfile` y `docker-compose.yml` para levantar:

- `vinotech_pocketbase` en el puerto `8090`.
- `vinotech_monetdb` en el puerto `50000`.
- `vinotech_app` en el puerto `8080`.

Comando:

```bash
docker compose up --build
```

Para detener:

```bash
docker compose down
```

Para detener y borrar volúmenes:

```bash
docker compose down -v
```

## Variables de Entorno

La configuración principal está en `app/core/config.py` y también es compatible con `config.py` de la raíz.

| Variable | Uso | Valor por defecto |
|---|---|---|
| `POCKETBASE_EXE` | Ruta local del ejecutable PocketBase | `pocketbase.exe` del proyecto |
| `POCKETBASE_URL` | URL del servicio PocketBase | `http://127.0.0.1:8090` |
| `ADMIN_EMAIL` | Usuario administrador de PocketBase | correo configurado |
| `ADMIN_PASSWORD` | Contraseña de PocketBase | configurar localmente |
| `COLLECTION` | Colección origen en PocketBase | `WineReviews` |
| `PAGE_SIZE` | Tamaño de página para consultas | `200` |
| `MONETDB_EXE` | Ruta local de MonetDB en Windows | `mserver5.exe` |
| `MONETDB_DBPATH` | Carpeta de datos de MonetDB | `data/monetdb` |
| `MONETDB_HOST` | Host de MonetDB | `localhost` |
| `MONETDB_PORT` | Puerto de MonetDB | `50000` |
| `MONETDB_DB` | Base de datos MonetDB | `monetdb_data` |
| `MONETDB_USER` | Usuario MonetDB | `monetdb` |
| `MONETDB_PASS` | Contraseña MonetDB | `monetdb` |

## Páginas Principales

| Ruta | Página | Descripción |
|---|---|---|
| `/` | Login | Inicio de sesión. |
| `/dashboard` | Dashboard | Resumen general del dataset. |
| `/analytics` | Rendimiento | Análisis de variedades, precios y puntuaciones. |
| `/busqueda` | Búsqueda avanzada | Filtros, favoritos y exportación CSV. |
| `/top-vinos` | Top Vinos | Ranking por puntuación y calidad. |
| `/catadores` | Catadores | Análisis por taster/catador. |
| `/crud` | Catálogo de datos | Gestión de reseñas y dimensiones. |
| `/pipeline` | Pipeline ELT | Extracción, transformación y carga. |
| `/exportaciones` | Exportaciones | Exportación de datos e historial. |
| `/admin/usuarios` | Usuarios | Gestión de cuentas y roles. |
| `/admin/clientes` | Clientes | Gestión de clientes y suscripciones. |
| `/reportes` | Reportes | Generación PDF/CSV. |
| `/alertas` | Alertas | Alertas por precio y puntuación. |
| `/config` | Configuración | Estado del entorno y conexiones. |

## Pipeline de Datos

El pipeline implementa tres etapas de datos en Parquet:

1. Zona Crudo: guarda los registros originales extraídos desde PocketBase.
2. Zona Procesamiento: limpia, normaliza y deduplica datos.
3. Zona Procesado: valida calidad y deja el archivo listo para cargar a MonetDB.

Después carga el modelo analítico en MonetDB, incluyendo:

- `fact_reviews`
- `dim_vino`
- `dim_pais`
- `dim_provincia`
- `dim_region`
- `dim_catador`
- `dim_bodega`
- `dim_variedad`
- `dim_designation`
- `dim_precio`
- `dim_puntos`

El pipeline registra auditoría y evalúa alertas configuradas al finalizar.

## Entregables Académicos Incluidos

Además de la aplicación VinoTech, el repositorio conserva entregables de análisis y documentación:

- Documentación del proyecto en `docs/`.
- Diagramas C4 en `diagrams/`.
- Especificaciones en `specs/` y `openspec/`.
- Scripts para matriz de stakeholders y trazabilidad en `src/`.
- Modelo de amenazas STRIDE en `threat_model/`.

Comandos útiles:

```bash
python src/stakeholders_matrix.py
python src/trazabilidad.py
python threat_model/tm.py
```

## Subir Cambios a GitHub

Si el repositorio remoto todavía no está configurado:

```bash
git remote add origin https://github.com/jcedenoi4/Kiro1.0.git
git branch -M main
git push -u origin main
```

Si ya existe `origin`:

```bash
git remote set-url origin https://github.com/jcedenoi4/Kiro1.0.git
git push -u origin main
```
