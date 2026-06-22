# Sistema Operativo en UML — Módulo Operativo VinoTech

## Propósito

Representar la parte operativa de VinoTech mediante diagramas textuales legibles. Este documento evita gráficos miniatura o alargados y se concentra únicamente en el nivel operativo.

## Diagrama de Casos de Uso Operativo

```mermaid
flowchart LR
    Admin[Admin]
    Analista[Analista]
    Cliente[Cliente Viewer]
    Todos[Todos los actores]
    SistemaETL[Sistema ETL]
    SistemaAlertas[Sistema de Alertas]
    SistemaSeguridad[Sistema de Seguridad]

    CUO01["CU-O01 Autenticar en el Sistema"]
    CUO02["CU-O02 Cerrar Sesión"]
    CUO03["CU-O03 Visualizar KPIs del Dashboard"]
    CUO04["CU-O04 Ver Configuración del Sistema"]
    CUO05["CU-O05 Generar Datos Sintéticos"]
    CUO06["CU-O06 Resetear Pipeline ETL"]
    CUO07["CU-O07 Registrar Intento de Sesión"]
    CUO08["CU-O08 Ver Clientes por Vencer"]
    CUO09["CU-O09 Ver Detalle de Vino Individual"]
    CUO10["CU-O10 Actualizar Perfil de Usuario"]
    CUOP01["CU-OP-001 Ejecutar Pipeline ETL Operativo"]
    CUOP02["CU-OP-002 Mantener Catálogo de Datos"]
    CUOP03["CU-OP-003 Generar Reporte o Exportación"]
    CUOP04["CU-OP-004 Evaluar Alertas Post-ETL"]
    CUOP05["CU-OP-005 Auditar Ejecuciones ETL"]
    CUOP06["CU-OP-006 Gestionar Zonas Parquet"]

    Todos --> CUO01
    Todos --> CUO02
    Todos --> CUO09
    Todos --> CUO10
    Analista --> CUO03
    Cliente --> CUO03
    Admin --> CUO04
    Admin --> CUO05
    Admin --> CUO06
    SistemaSeguridad --> CUO07
    Admin --> CUO08
    Admin --> CUOP01
    Admin --> CUOP02
    Admin --> CUOP03
    Admin --> CUOP05
    Analista --> CUOP02
    Analista --> CUOP03
    SistemaETL --> CUOP01
    SistemaETL --> CUOP06
    SistemaAlertas --> CUOP04
    CUOP01 --> CUOP05
    CUOP01 --> CUOP04
```

## Diagrama de Paquetes

```mermaid
flowchart TB
    subgraph moduloOperativo [Módulo Operativo]
        pipelineETL[Pipeline ETL]
        zonasParquet[Zonas Parquet]
        modeloEstrella[Modelo Estrella]
        catalogoDatos[Catálogo de Datos]
        reportesExportaciones[Reportes y Exportaciones]
        alertasOperativas[Alertas Post-ETL]
        auditoriaOperativa[Auditoría Operativa]
        seguridadRoles[Seguridad por Roles]
        soporteOperativo[Soporte Operativo]
        configuracionOperativa[Configuración Operativa]
    end

    seguridadRoles --> pipelineETL
    seguridadRoles --> catalogoDatos
    seguridadRoles --> soporteOperativo
    pipelineETL --> zonasParquet
    zonasParquet --> modeloEstrella
    modeloEstrella --> catalogoDatos
    modeloEstrella --> reportesExportaciones
    modeloEstrella --> alertasOperativas
    pipelineETL --> auditoriaOperativa
    configuracionOperativa --> pipelineETL
    soporteOperativo --> reportesExportaciones
```

## Diagrama de Componentes

```mermaid
flowchart LR
    PocketBase[PocketBase]
    BackendPipeline["Backend Pipeline Python"]
    ParquetCrudo["Parquet Crudo"]
    ParquetProcesamiento["Parquet en Procesamiento"]
    ParquetProcesado["Parquet Procesado"]
    MonetDB[MonetDB Modelo Estrella]
    BackendCRUD["Backend CRUD"]
    BackendReportes["Backend Reportes Exportaciones Alertas"]
    NiceGUI[NiceGUI Interfaz Web]

    PocketBase --> BackendPipeline
    BackendPipeline --> ParquetCrudo
    ParquetCrudo --> ParquetProcesamiento
    ParquetProcesamiento --> ParquetProcesado
    ParquetProcesado --> MonetDB
    MonetDB --> BackendCRUD
    MonetDB --> BackendReportes
    BackendCRUD --> NiceGUI
    BackendReportes --> NiceGUI
    BackendPipeline --> NiceGUI
```

## Diagrama de Secuencia — Ejecutar Pipeline ETL Operativo

```mermaid
sequenceDiagram
    actor Admin
    participant UI as NiceGUI Pipeline
    participant Pipeline as Backend Pipeline
    participant Fuente as PocketBase
    participant Parquet as Zonas Parquet
    participant DB as MonetDB
    participant Log as Log Operativo

    Admin->>UI: Solicita ejecutar pipeline
    UI->>Pipeline: iniciar ejecución
    Pipeline->>Fuente: extraer registros
    Fuente-->>Pipeline: registros fuente
    Pipeline->>Parquet: guardar datos crudos
    Pipeline->>Parquet: transformar datos en procesamiento
    Pipeline->>Parquet: guardar datos procesados
    Pipeline->>DB: cargar modelo estrella
    DB-->>Pipeline: resultado de carga
    Pipeline->>Log: registrar estado y registros procesados
    Pipeline-->>UI: mostrar resultado
    UI-->>Admin: progreso y confirmación
```

## Diagrama de Flujo de Datos Operativo

```mermaid
flowchart TD
    fuente["PocketBase WineReviews"]
    extraccion["Extracción Operativa"]
    crudo["Parquet Crudo"]
    transformacion["Limpieza y Transformación"]
    procesamiento["Parquet en Procesamiento"]
    validacion["Validación de Calidad"]
    procesado["Parquet Procesado"]
    carga["Carga COPY INTO"]
    monetdb["MonetDB Modelo Estrella"]
    consumo["Dashboard Catálogo Reportes Exportaciones Alertas"]

    fuente --> extraccion
    extraccion --> crudo
    crudo --> transformacion
    transformacion --> procesamiento
    procesamiento --> validacion
    validacion --> procesado
    procesado --> carga
    carga --> monetdb
    monetdb --> consumo
```

## Nota de Alcance

Los casos estratégicos y tácticos se usan como contexto del análisis previo, pero no se desarrollan aquí porque esta iteración corresponde únicamente al sistema operativo.

