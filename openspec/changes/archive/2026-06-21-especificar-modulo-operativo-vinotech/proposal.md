## Why

La entrega del módulo operativo solicita aplicar Spec Driven Development para construir la especificación de la parte operativa de VinoTech, tomando como base el análisis previo de niveles empresariales, objetivos, casos de uso e historias de usuario. Este cambio es necesario para acordar qué debe cubrir el módulo operativo antes de generar diseño, tareas, UML o implementación.

## What Changes

- Se creará la capacidad `modulo-operativo` para documentar formalmente la parte operativa de VinoTech.
- Se especificarán las operaciones diarias vinculadas al pipeline ETL, mantenimiento del modelo dimensional, catálogo de datos, reportes/exportaciones operativas, alertas posteriores al ETL y auditoría.
- Se relacionará la especificación con el nivel empresarial operativo, departamentos responsables, paquetes del sistema, casos de uso e historias de usuario.
- Se dejarán fuera del alcance actual ClickHouse y Airflow, según la indicación del deber para esta iteración.
- No se modificarán funcionalidades existentes ni se introducirán cambios **BREAKING**.

## Capabilities

### New Capabilities

- `modulo-operativo`: Cubre la especificación de la parte operativa de VinoTech, incluyendo ejecución del pipeline ETL, procesamiento PocketBase → Parquet → MonetDB, control de calidad dimensional, operaciones del catálogo de datos, generación operativa de reportes/exportaciones, alertas post-ETL y trazabilidad de ejecuciones.

### Modified Capabilities

- Ninguna. No existen capacidades previas en `openspec/specs/` que deban modificarse.

## Impact

- Afecta la documentación de OpenSpec en `openspec/changes/especificar-modulo-operativo-vinotech/`.
- Usará como fuentes principales la Guía de Especificación de Semana 7, el Análisis Empresarial de VinoTech y las especificaciones existentes en `.kiro/specs/`.
- Servirá como base para crear la especificación, diseño, tareas y documentos entregables del módulo operativo.
- No afecta código fuente, base de datos, dependencias, APIs ni comportamiento actual de la aplicación.
