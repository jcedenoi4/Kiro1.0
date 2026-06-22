# Plan Técnico — Módulo Operativo VinoTech

## Propósito

Definir cómo se construye y representa técnicamente la parte operativa de VinoTech a partir de la especificación.

## Arquitectura

```text
PocketBase -> Parquet crudo -> Parquet en procesamiento -> Parquet procesado -> MonetDB -> NiceGUI
```

## Componentes

- **PocketBase:** fuente original de datos.
- **Pipeline ETL:** extracción, transformación y carga.
- **Parquet:** zona intermedia de datos.
- **MonetDB:** base analítica con modelo estrella.
- **NiceGUI:** interfaz web para operación, consulta y reportes.
- **Módulo de Alertas:** evaluación posterior al ETL.
- **Módulo de Auditoría:** registro de ejecuciones y resultados.

## Base de Datos

El módulo operativo usa MonetDB con:

- Tabla de hechos `fact_reviews`.
- Dimensiones: vino, país, provincia, región, catador, bodega, variedad, designación, precio y puntos.
- Tablas auxiliares: usuarios, sesiones, clientes, alertas, reportes, exportaciones, búsquedas y auditoría.

## Interfaces Operativas

- `/pipeline`: ejecución y control del ETL.
- `/crud`: mantenimiento del catálogo.
- `/reportes`: generación de reportes.
- `/exportaciones`: exportación de datos.
- `/alertas`: gestión y revisión de alertas.
- `/config`: revisión de configuración operativa.
- `/dashboard`: indicadores operativos.

## Decisiones

- Mantener MonetDB como base analítica actual.
- Usar Parquet como zona intermedia.
- Mantener NiceGUI como interfaz de presentación.
- Usar diagramas textuales legibles.
- Dejar ClickHouse y Airflow fuera de alcance.

