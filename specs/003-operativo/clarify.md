# Aclaración de Requisitos — Módulo Operativo VinoTech

## Propósito

Este documento evidencia la fase de aclaración y validación previa al diseño. Su objetivo es eliminar ambigüedades antes de construir o modificar el sistema.

## Preguntas de Validación

### 1. ¿Qué parte del sistema se desarrolla?

Se desarrolla únicamente la parte operativa de VinoTech.

### 2. ¿Se deben desarrollar también los niveles estratégico y táctico?

No. El análisis estratégico y táctico se usa como base de trazabilidad, pero esta especificación desarrolla solo el nivel operativo porque la consigna solicita la especificación de la parte operativa.

### 3. ¿Cuál es el caso de uso central del módulo operativo?

El caso de uso central es **CU-OP-001: Ejecutar Pipeline ETL Operativo**, porque representa el flujo operativo principal de datos: extracción desde PocketBase, transformación a Parquet y carga a MonetDB.

### 4. ¿Qué queda fuera del alcance?

Quedan fuera del alcance ClickHouse, Airflow, modelos predictivos, API pública externa y desarrollo formal de módulos estratégicos o tácticos.

### 5. ¿Los diagramas deben ser imágenes?

No. Para evitar gráficos miniatura o alargados se usan diagramas textuales legibles en Mermaid.

## Resultado de Aclaración

La especificación queda validada para continuar con diseño, tareas y verificación del módulo operativo.

