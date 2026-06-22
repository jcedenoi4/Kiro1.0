# Reglas Generales — VinoTech

## Reglas de Especificación

- Las especificaciones deben estar organizadas por módulos o partes del sistema.
- Cada módulo debe tener su propio archivo de especificación.
- Los requisitos deben tener identificadores.
- Los criterios de aceptación deben permitir verificar el cumplimiento.
- Las restricciones y el fuera de alcance deben declararse explícitamente.

## Reglas de Calidad

- Las consultas con grandes volúmenes deben ejecutarse del lado de la base de datos.
- Las operaciones críticas deben registrar evidencia de ejecución.
- Las acciones deben respetar roles y permisos.
- Los datos deben conservar trazabilidad desde la fuente hasta la interfaz.
- Los diagramas deben ser legibles.

## Reglas de Datos

- PocketBase funciona como fuente de datos.
- Parquet funciona como zona intermedia de transformación.
- MonetDB funciona como base analítica.
- NiceGUI funciona como interfaz web.
- El modelo estrella debe conservar consistencia entre `fact_reviews` y sus dimensiones.

