# Contexto del Agente — Módulo Operativo VinoTech

## Propósito

Este documento resume el contexto que debe usar cualquier asistente o desarrollador al trabajar sobre la especificación operativa de VinoTech.

## Stack del Proyecto

- **Lenguaje principal:** Python.
- **Interfaz:** NiceGUI.
- **Base fuente:** PocketBase.
- **Formato intermedio:** Parquet.
- **Base analítica:** MonetDB.
- **Arquitectura de datos:** modelo estrella con `fact_reviews` y dimensiones.

## Alcance Activo

El alcance activo es el módulo operativo:

- Pipeline ETL.
- Zonas Parquet.
- Modelo Estrella.
- Catálogo de Datos.
- Reportes y Exportaciones.
- Alertas Post-ETL.
- Auditoría Operativa.
- Seguridad por Roles.

## Reglas Para Trabajar

- No implementar funcionalidades que no estén especificadas.
- No incluir ClickHouse ni Airflow en esta iteración.
- No desarrollar módulos estratégicos ni tácticos como parte de esta iteración.
- Mantener trazabilidad con niveles empresariales, departamentos, paquetes, casos de uso e historias de usuario.
- Mantener diagramas legibles.

## Documentos Relacionados

- `specs/000-sistema-general/constitucion.md`
- `specs/000-sistema-general/spec.md`
- `specs/000-sistema-general/reglas.md`
- `specs/000-sistema-general/glosario.md`
- `specs/003-operativo/operativo-spec.md`
- `specs/003-operativo/plan.md`
- `specs/003-operativo/tasks.md`
- `specs/003-operativo/checklist.md`
- `specs/003-operativo/sistema-operativo-uml.md`

