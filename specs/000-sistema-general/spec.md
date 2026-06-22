# Especificación General — VinoTech

## Objetivo General

VinoTech es una plataforma de analítica vinícola que transforma reseñas, calificaciones y datos geográficos en información útil para dashboards, reportes, exportaciones, alertas y consultas analíticas.

## Contexto del Problema

La organización necesita mantener datos vinícolas disponibles, consistentes y consultables para apoyar decisiones de negocio. El sistema integra una fuente de datos en PocketBase, una capa analítica en MonetDB y una interfaz web en NiceGUI.

## Niveles Empresariales

- **Estratégico:** define el rumbo de VinoTech, la expansión, la visión comercial y las metas de largo plazo.
- **Táctico:** convierte la estrategia en planes, módulos, recursos, métricas y seguimiento por áreas.
- **Operativo:** ejecuta las actividades diarias: ETL, mantenimiento de datos, soporte, reportes, exportaciones, alertas y auditoría.

## Módulos del Sistema

- Dashboard y KPIs.
- Analytics.
- Top Vinos.
- Catadores.
- Búsqueda avanzada.
- CRUD de datos.
- Reportes.
- Alertas.
- Pipeline ETL.
- Exportaciones.
- Usuarios y roles.
- Clientes y suscripciones.
- Configuración.
- Autenticación.
- Auditoría y trazabilidad.

## Arquitectura General

```text
PocketBase -> Parquet -> MonetDB -> NiceGUI
```

## Iteración Actual

Aunque el análisis previo contempla niveles estratégicos, tácticos y operativos, esta iteración desarrolla formalmente la parte operativa porque el alcance definido se concentra en:

- Especificación de la parte operativa.
- Sistema operativo en UML.

