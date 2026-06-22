# modulo-operativo Specification

## Purpose
Definir la especificación oficial del módulo operativo de VinoTech, responsable de ejecutar, mantener y verificar las actividades diarias de datos: pipeline ETL, zonas Parquet, carga a MonetDB, catálogo de datos, reportes/exportaciones, alertas post-ETL, auditoría y seguridad por roles.
## Requirements
### Requirement: Alcance operativo trazable
El sistema SHALL definir el módulo operativo de VinoTech como la parte responsable de ejecutar, mantener y verificar las actividades diarias de datos: pipeline ETL, zonas Parquet, carga a MonetDB, mantenimiento del catálogo, calidad dimensional, reportes/exportaciones operativas, alertas post-ETL y auditoría de ejecuciones.

#### Scenario: Relación con objetivos operativos
- **WHEN** se revise la especificación del módulo operativo
- **THEN** el sistema SHALL mostrar relación con objetivos operativos como OP-05, OP-07, OP-09, OP-10, OP-11, OP-13 y OP-14

#### Scenario: Relación con departamentos y paquetes
- **WHEN** se documente una función operativa
- **THEN** el sistema SHALL identificar el departamento responsable y el paquete funcional relacionado

### Requirement: Ejecución operativa del Pipeline ETL
El sistema SHALL permitir al Admin ejecutar el flujo operativo de datos desde PocketBase hacia MonetDB, pasando por archivos Parquet y registrando el resultado de la operación.

#### Scenario: Ejecución exitosa del pipeline
- **WHEN** el Admin ejecuta el pipeline ETL operativo
- **THEN** el sistema SHALL extraer datos desde PocketBase, transformarlos a Parquet, cargarlos en MonetDB y mostrar el resultado de la ejecución

#### Scenario: Prevención de ejecución simultánea
- **WHEN** existe una ejecución de pipeline en curso
- **THEN** el sistema SHALL impedir una segunda ejecución simultánea desde la interfaz operativa

### Requirement: Gestión de zonas Parquet operativas
El sistema SHALL organizar el procesamiento operativo de datos en archivos o zonas Parquet diferenciadas para datos crudos, datos en procesamiento y datos procesados.

#### Scenario: Generación de datos crudos
- **WHEN** el sistema extrae registros desde PocketBase
- **THEN** el sistema SHALL conservar una salida Parquet de datos crudos para trazabilidad operativa

#### Scenario: Generación de datos en procesamiento
- **WHEN** el sistema limpia, normaliza o prepara los registros extraídos
- **THEN** el sistema SHALL conservar una salida Parquet de datos en procesamiento

#### Scenario: Generación de datos procesados
- **WHEN** los datos están listos para carga analítica
- **THEN** el sistema SHALL conservar una salida Parquet de datos procesados para alimentar MonetDB

### Requirement: Carga y mantenimiento del modelo dimensional
El sistema SHALL cargar y mantener el modelo estrella en MonetDB con una tabla de hechos `fact_reviews` y sus dimensiones operativas.

#### Scenario: Carga del modelo estrella
- **WHEN** el pipeline carga datos procesados
- **THEN** el sistema SHALL construir o actualizar `fact_reviews` y las dimensiones necesarias para consulta analítica

#### Scenario: Control de dimensiones
- **WHEN** se registren valores desconocidos o incompletos en dimensiones
- **THEN** el sistema SHALL aplicar reglas de consistencia definidas para mantener la calidad dimensional

### Requirement: Mantenimiento operativo del Catálogo de Datos
El sistema SHALL permitir a usuarios autorizados visualizar, buscar, agregar y editar registros operativos de `fact_reviews` y dimensiones desde el Catálogo de Datos.

#### Scenario: Búsqueda operativa de registros
- **WHEN** el Admin o Analista busca registros en el Catálogo de Datos
- **THEN** el sistema SHALL filtrar resultados desde MonetDB sin cargar todo el dataset en memoria

#### Scenario: Actualización de registros
- **WHEN** el Admin o Analista modifica un registro autorizado
- **THEN** el sistema SHALL guardar el cambio y actualizar la información visible en el catálogo

### Requirement: Auditoría de ejecuciones operativas
El sistema SHALL registrar evidencia de las ejecuciones operativas del pipeline, incluyendo operación, estado, registros procesados y resultado.

#### Scenario: Registro de ejecución exitosa
- **WHEN** el pipeline finaliza correctamente
- **THEN** el sistema SHALL registrar la ejecución como exitosa con cantidad de registros procesados

#### Scenario: Registro de ejecución fallida
- **WHEN** el pipeline falla durante extracción, transformación o carga
- **THEN** el sistema SHALL registrar el error y mostrar un mensaje operativo verificable

### Requirement: Reportes y exportaciones operativas
El sistema SHALL permitir generar reportes y exportaciones operativas solicitadas por clientes o analistas en formatos utilizables.

#### Scenario: Exportación CSV o Excel
- **WHEN** el Admin o Analista solicita una exportación autorizada
- **THEN** el sistema SHALL generar un archivo CSV o Excel con filtros y registros correspondientes

#### Scenario: Generación de reporte operativo
- **WHEN** el Admin o Analista solicita un reporte operativo
- **THEN** el sistema SHALL generar una salida PDF o CSV con la información analítica solicitada

### Requirement: Evaluación de alertas post-ETL
El sistema SHALL evaluar alertas configuradas después de una ejecución del pipeline cuando existan reglas activas asociadas a clientes, puntuaciones, precios u otros criterios operativos.

#### Scenario: Alerta disparada
- **WHEN** una regla de alerta activa cumple su condición después del ETL
- **THEN** el sistema SHALL registrar la alerta disparada con el valor encontrado

#### Scenario: Sin alertas disparadas
- **WHEN** ninguna regla activa cumple su condición después del ETL
- **THEN** el sistema SHALL conservar la ejecución sin registrar falsos positivos

### Requirement: Seguridad operativa por roles
El sistema SHALL restringir las funciones operativas críticas según rol para proteger pipeline, datos y configuración.

#### Scenario: Acceso Admin a pipeline
- **WHEN** un usuario con rol Admin accede al módulo de pipeline
- **THEN** el sistema SHALL permitir ejecutar acciones operativas autorizadas

#### Scenario: Bloqueo a usuario no autorizado
- **WHEN** un usuario sin permisos intenta ejecutar una acción operativa crítica
- **THEN** el sistema SHALL bloquear la acción y mostrar un mensaje de acceso restringido

