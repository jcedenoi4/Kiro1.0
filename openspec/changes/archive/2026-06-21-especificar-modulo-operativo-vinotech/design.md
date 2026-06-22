## Context

VinoTech ya cuenta con una base funcional para la operación diaria del sistema: el pipeline ETL extrae datos desde PocketBase, transforma registros a Parquet y carga el modelo estrella en MonetDB; el Catálogo permite mantener `fact_reviews` y sus dimensiones; y las páginas de reportes, exportaciones, alertas y configuración apoyan actividades operativas del sistema.

El Análisis Empresarial de VinoTech define el nivel operativo como el encargado de ejecutar actividades diarias como ETL, soporte y generación de reportes. También enumera objetivos operativos como ejecutar el pipeline cada 4 horas, mantener calidad dimensional, auditar ejecuciones ETL, evaluar alertas post-ETL y exportar datos solicitados por clientes. La Guía de Especificación de Semana 7 exige que esta definición se trabaje con Spec Driven Development antes de implementar.

Restricciones principales:

- El cambio se enfoca en especificación, diseño, tareas y entregables del módulo operativo.
- No se modifica código funcional en esta fase.
- ClickHouse y Airflow quedan fuera del alcance actual.
- La especificación debe relacionar nivel empresarial, departamentos, paquetes, casos de uso e historias de usuario.

## Goals / Non-Goals

**Goals:**

- Definir técnicamente el alcance del módulo operativo de VinoTech.
- Relacionar los objetivos operativos con componentes existentes: Pipeline ETL, Modelo Estrella, Catálogo de Datos, Reportes, Exportaciones, Alertas, Auditoría y Configuración.
- Preparar la base para la especificación formal `modulo-operativo` en OpenSpec.
- Dejar claro el flujo operativo PocketBase → Parquet → MonetDB → interfaz NiceGUI.
- Establecer decisiones para el documento de especificaciones y el documento UML del sistema operativo.

**Non-Goals:**

- No implementar ClickHouse.
- No implementar Airflow.
- No agregar una nueva base de datos de agregaciones.
- No cambiar la lógica actual del pipeline, CRUD, reportes o alertas.
- No crear modelos predictivos ni ejecutar procesos ML en esta iteración.
- No reemplazar las especificaciones previas de `.kiro/specs`; se usarán como contexto.

## Decisions

### Decision 1: Tratar `modulo-operativo` como una capacidad OpenSpec nueva

La carpeta `openspec/specs/` no contiene capacidades previas. Por eso el módulo operativo se modelará como una capacidad nueva llamada `modulo-operativo`.

Alternativa considerada: modificar specs existentes de `.kiro/specs`. Se descarta porque esas specs pertenecen al flujo previo de Kiro y OpenSpec requiere una capacidad propia para el cambio actual.

### Decision 2: Tomar el caso de uso principal desde la operación de datos

El caso de uso principal para la documentación será la ejecución operativa del pipeline ETL, porque conecta directamente con OP-05, OE-05, PocketBase, Parquet, MonetDB, modelo estrella y disponibilidad de datos.

Casos complementarios del módulo:

- Generar datos sintéticos para pruebas.
- Resetear Pipeline ETL.
- Mantener catálogo de datos y dimensiones.
- Generar reportes/exportaciones solicitadas.
- Evaluar alertas post-ETL.
- Registrar o consultar evidencia de ejecución.

Alternativa considerada: usar login como caso principal. Se descarta porque login es operativo, pero no representa el núcleo del módulo operativo solicitado para datos, ETL y calidad.

### Decision 3: Mantener MonetDB como base analítica actual

La especificación usará MonetDB como destino operativo-analítico del pipeline porque es la base implementada y documentada. ClickHouse se deja como futuro/no incluido.

Alternativa considerada: diseñar una base de agregaciones con ClickHouse. Se descarta por instrucción explícita de dejar ClickHouse fuera por ahora.

### Decision 4: Mantener ejecución manual/controlada del pipeline

La especificación documentará la ejecución desde la interfaz `/pipeline` y el flujo actual del sistema. Airflow se mencionará solo como posibilidad futura, no como requisito actual.

Alternativa considerada: exigir ejecución automática cada 2 o 4 horas con orquestador. Se descarta para esta iteración porque Airflow queda fuera de alcance y el sistema actual opera desde interfaz.

### Decision 5: Representar el sistema operativo con UML textual legible

El documento UML usará diagramas textuales claros para evitar gráficos miniatura o alargados, como advierte la consigna. Los diagramas mínimos serán: casos de uso, paquetes, componentes, secuencia y flujo de datos.

Alternativa considerada: insertar capturas o imágenes pequeñas. Se descarta porque la consigna pide no usar gráficos miniatura o deformados.

## Risks / Trade-offs

- Riesgo: La consigna menciona ejecución periódica del pipeline, pero Airflow queda fuera de alcance. → Mitigación: documentar frecuencia como regla operativa objetivo y marcar orquestación externa como futuro.
- Riesgo: El módulo operativo puede mezclarse con funciones tácticas y estratégicas. → Mitigación: mapear cada requisito con objetivos OP, departamentos, paquetes y casos de uso.
- Riesgo: La especificación puede quedar demasiado amplia. → Mitigación: priorizar Pipeline ETL, Modelo Estrella, Catálogo, Reportes/Exportaciones, Alertas y Auditoría.
- Riesgo: La documentación no cubra todos los casos operativos. → Mitigación: definir un caso principal demostrable y casos complementarios documentados.
- Riesgo: No exista implementación completa de auditoría ETL persistente aunque esté descrita en el análisis previo. → Mitigación: especificar la trazabilidad como requisito del módulo y verificar contra lo disponible antes de implementar.
