# Especificación — Módulo Operativo VinoTech

## 1. Objetivo

Definir la parte operativa de VinoTech, responsable de ejecutar y controlar actividades diarias como pipeline ETL, procesamiento Parquet, carga a MonetDB, mantenimiento del catálogo, generación de reportes/exportaciones, alertas post-ETL y trazabilidad operativa.

## 2. Contexto

El trabajo previo analiza VinoTech desde objetivos estratégicos, tácticos y operativos. De ese análisis se obtuvieron los casos de uso del sistema. Esta especificación desarrolla únicamente la parte operativa porque el alcance de la iteración solicita la especificación de la parte operativa y el sistema operativo.

## 3. Actores

- **Admin:** ejecuta operaciones críticas, administra usuarios, clientes, configuración y pipeline.
- **Analista:** consulta, valida, reporta y exporta información.
- **Sistema ETL:** ejecuta extracción, transformación y carga.
- **Sistema de Alertas:** evalúa reglas después de la ejecución del ETL.
- **Cliente/Viewer:** consume información autorizada.

## 4. Departamentos

- **Data Engineering:** pipeline ETL, Parquet, MonetDB, modelo estrella y calidad dimensional.
- **Data Analyst:** reportes, exportaciones, validación de datos e indicadores.
- **Admin del Sistema:** seguridad, configuración, usuarios y operaciones críticas.
- **Soporte:** revisión de clientes, incidencias y solicitudes operativas.

## 5. Paquetes

- Pipeline ETL.
- Zonas Parquet.
- Modelo Estrella.
- Catálogo de Datos.
- Reportes y Exportaciones.
- Alertas Post-ETL.
- Auditoría Operativa.
- Seguridad por Roles.
- Soporte Operativo.
- Configuración Operativa.

## 6. Requisitos Funcionales

- **RF-OP-001:** El sistema debe permitir ejecutar el pipeline ETL desde PocketBase hacia MonetDB pasando por Parquet.
- **RF-OP-002:** El sistema debe organizar datos en zonas Parquet: crudo, procesamiento y procesado.
- **RF-OP-003:** El sistema debe cargar y mantener el modelo estrella en MonetDB.
- **RF-OP-004:** El sistema debe permitir mantener catálogo de datos y dimensiones.
- **RF-OP-005:** El sistema debe permitir generar reportes y exportaciones.
- **RF-OP-006:** El sistema debe evaluar alertas post-ETL.
- **RF-OP-007:** El sistema debe auditar ejecuciones exitosas o fallidas.
- **RF-OP-008:** El sistema debe controlar acceso por roles.
- **RF-OP-009:** El sistema debe permitir consultar indicadores operativos.
- **RF-OP-010:** El sistema debe permitir gestionar soporte operativo.

## 7. Requisitos No Funcionales

- **RNF-OP-001:** Las consultas sobre alto volumen deben usar paginación o procesamiento server-side.
- **RNF-OP-002:** Las ejecuciones deben conservar trazabilidad entre origen, transformación y destino.
- **RNF-OP-003:** Las operaciones críticas deben respetar roles.
- **RNF-OP-004:** Los datos deben cumplir reglas mínimas de calidad.
- **RNF-OP-005:** La interfaz debe mostrar mensajes claros de progreso, éxito y error.

## 8. Reglas de Negocio

- **RN-OP-001:** Solo Admin puede ejecutar pipeline completo, reset o generación sintética.
- **RN-OP-002:** Analista puede consultar, reportar y exportar según permisos.
- **RN-OP-003:** Las cargas no deben duplicar datos.
- **RN-OP-004:** Las dimensiones deben mantener claves consistentes.
- **RN-OP-005:** Los valores desconocidos deben tratarse con reglas explícitas.
- **RN-OP-006:** ClickHouse y Airflow quedan fuera de esta iteración.

## 9. Entradas

- Registros de Wine Reviews desde PocketBase.
- Archivos Parquet.
- Parámetros de ejecución del pipeline.
- Filtros de búsqueda, reporte o exportación.
- Usuario autenticado y rol.

## 10. Salidas

- Datos cargados en MonetDB.
- Tabla `fact_reviews` y dimensiones actualizadas.
- Mensajes de progreso del pipeline.
- Reportes PDF/CSV.
- Exportaciones CSV/Excel.
- Alertas disparadas o no disparadas.
- Evidencia de auditoría operativa.

## 11. Casos de Uso Operativos

- **CU-O01:** Autenticar en el Sistema.
- **CU-O02:** Cerrar Sesión.
- **CU-O03:** Visualizar KPIs del Dashboard.
- **CU-O04:** Ver Configuración del Sistema.
- **CU-O05:** Generar Datos Sintéticos para Pruebas.
- **CU-O06:** Resetear Pipeline ETL.
- **CU-O07:** Registrar Intento de Sesión.
- **CU-O08:** Ver Clientes por Vencer.
- **CU-O09:** Ver Detalle de Vino Individual.
- **CU-O10:** Actualizar Perfil de Usuario.
- **CU-OP-001:** Ejecutar Pipeline ETL Operativo.
- **CU-OP-002:** Mantener Catálogo de Datos.
- **CU-OP-003:** Generar Reporte o Exportación.
- **CU-OP-004:** Evaluar Alertas Post-ETL.
- **CU-OP-005:** Auditar Ejecuciones ETL.
- **CU-OP-006:** Gestionar Zonas Parquet.

## 12. Especificación Detallada de Casos de Uso Operativos

### CU-O01: Autenticar en el Sistema

**Actor principal:** Admin, Analista, Cliente/Viewer  
**Objetivo relacionado:** Seguridad operativa  
**Paquete relacionado:** Seguridad por Roles  

**Precondiciones:**

- La aplicación debe estar en ejecución.
- El usuario debe tener credenciales registradas o credenciales de respaldo permitidas.

**Flujo principal:**

1. El usuario abre la aplicación.
2. El sistema muestra la pantalla de autenticación.
3. El usuario ingresa usuario y contraseña.
4. El sistema valida credenciales.
5. El sistema identifica el rol del usuario.
6. El sistema inicia sesión y redirige al dashboard.

**Flujos alternativos:**

- **FA-O01-01:** Si las credenciales son incorrectas, el sistema muestra un mensaje de error y no inicia sesión.
- **FA-O01-02:** Si la base de datos no está disponible, el sistema puede usar credenciales de respaldo autorizadas.

**Criterios de aceptación:**

- **CA-O01-01:** El usuario válido puede ingresar al sistema.
- **CA-O01-02:** El usuario inválido no puede acceder.
- **CA-O01-03:** El sistema no revela si falló usuario o contraseña.

**Postcondiciones:**

- El usuario queda autenticado con un rol activo.

### CU-O02: Cerrar Sesión

**Actor principal:** Admin, Analista, Cliente/Viewer  
**Paquete relacionado:** Seguridad por Roles  

**Precondiciones:**

- El usuario debe estar autenticado.

**Flujo principal:**

1. El usuario selecciona la opción de cerrar sesión.
2. El sistema limpia la sesión activa.
3. El sistema redirige al login.

**Flujos alternativos:**

- **FA-O02-01:** Si ocurre un error al limpiar sesión, el sistema fuerza redirección al login.

**Criterios de aceptación:**

- **CA-O02-01:** Después de cerrar sesión, el usuario no puede acceder a rutas protegidas.
- **CA-O02-02:** El sistema vuelve a mostrar la pantalla de login.

**Postcondiciones:**

- La sesión queda finalizada.

### CU-O03: Visualizar KPIs del Dashboard

**Actor principal:** Analista, Cliente/Viewer  
**Objetivos relacionados:** OP-01, OP-03  
**Paquetes relacionados:** Dashboard, Modelo Estrella  

**Precondiciones:**

- El usuario debe estar autenticado.
- MonetDB debe tener datos cargados o responder con estado disponible.

**Flujo principal:**

1. El usuario ingresa al dashboard.
2. El sistema consulta métricas agregadas en MonetDB.
3. El sistema muestra KPIs, tarjetas y gráficos operativos.
4. El usuario revisa indicadores de vinos, precios, puntos y registros.

**Flujos alternativos:**

- **FA-O03-01:** Si no existen datos, el sistema muestra indicadores vacíos o mensaje informativo.
- **FA-O03-02:** Si falla una consulta, el sistema muestra error en la sección afectada.

**Criterios de aceptación:**

- **CA-O03-01:** Los KPIs se muestran a usuarios autorizados.
- **CA-O03-02:** El dashboard no debe cargar todo el dataset en memoria.

**Postcondiciones:**

- El usuario visualiza el estado operativo de los datos.

### CU-O04: Ver Configuración del Sistema

**Actor principal:** Admin  
**Objetivo relacionado:** OP-08  
**Paquete relacionado:** Configuración Operativa  

**Precondiciones:**

- El Admin debe estar autenticado.

**Flujo principal:**

1. El Admin ingresa al módulo de configuración.
2. El sistema muestra información del entorno.
3. El sistema muestra parámetros de conexión y estado general.

**Flujos alternativos:**

- **FA-O04-01:** Si una conexión no está disponible, el sistema muestra estado de error.

**Criterios de aceptación:**

- **CA-O04-01:** Solo Admin puede consultar configuración crítica.
- **CA-O04-02:** La información se muestra de forma clara.

**Postcondiciones:**

- El Admin puede diagnosticar el estado operativo del entorno.

### CU-O05: Generar Datos Sintéticos para Pruebas

**Actor principal:** Admin  
**Paquete relacionado:** Pipeline ETL  

**Precondiciones:**

- El Admin debe estar autenticado.
- MonetDB debe estar disponible.

**Flujo principal:**

1. El Admin ingresa al módulo Pipeline.
2. El Admin selecciona generación de datos sintéticos.
3. El sistema genera registros de prueba.
4. El sistema inserta o prepara los datos según reglas operativas.
5. El sistema muestra resumen de registros generados.

**Flujos alternativos:**

- **FA-O05-01:** Si MonetDB falla, el sistema muestra error y cancela la operación.

**Criterios de aceptación:**

- **CA-O05-01:** Solo Admin puede generar datos sintéticos.
- **CA-O05-02:** El sistema muestra cantidad generada y resultado.

**Postcondiciones:**

- Existen datos de prueba para validar comportamiento operativo.

### CU-O06: Resetear Pipeline ETL

**Actor principal:** Admin  
**Objetivos relacionados:** OP-05, OP-10  
**Paquetes relacionados:** Pipeline ETL, Auditoría Operativa  

**Precondiciones:**

- El Admin debe estar autenticado.
- MonetDB debe estar disponible.

**Flujo principal:**

1. El Admin ingresa al módulo Pipeline.
2. El sistema solicita confirmación.
3. El Admin confirma la operación.
4. El sistema reinicia datos operativos controlados.
5. El sistema muestra resultado del reset.
6. El sistema registra evidencia de la operación.

**Flujos alternativos:**

- **FA-O06-01:** Si el Admin cancela, no se ejecuta ningún cambio.
- **FA-O06-02:** Si falla el reset, el sistema muestra error verificable.

**Criterios de aceptación:**

- **CA-O06-01:** El reset requiere confirmación.
- **CA-O06-02:** La operación debe registrar resultado.

**Postcondiciones:**

- El pipeline queda listo para recarga o nueva ejecución.

### CU-O07: Registrar Intento de Sesión

**Actor principal:** Sistema de Seguridad  
**Paquete relacionado:** Seguridad por Roles, Auditoría Operativa  

**Precondiciones:**

- El usuario intenta autenticarse.

**Flujo principal:**

1. El usuario envía credenciales.
2. El sistema valida el intento.
3. El sistema registra usuario, estado, fecha y datos disponibles del intento.

**Flujos alternativos:**

- **FA-O07-01:** Si no se puede registrar en base de datos, el sistema no debe bloquear el flujo principal de login.

**Criterios de aceptación:**

- **CA-O07-01:** Los intentos exitosos y fallidos deben ser registrables.
- **CA-O07-02:** El registro debe apoyar trazabilidad de seguridad.

**Postcondiciones:**

- Existe evidencia del intento de acceso cuando la persistencia está disponible.

### CU-O08: Ver Clientes por Vencer

**Actor principal:** Admin  
**Objetivo relacionado:** OP-08  
**Paquete relacionado:** Soporte Operativo  

**Precondiciones:**

- El Admin debe estar autenticado.
- Debe existir información de clientes.

**Flujo principal:**

1. El Admin ingresa al módulo de clientes.
2. El sistema consulta clientes con fecha de vencimiento próxima.
3. El sistema muestra listado ordenado para seguimiento.

**Flujos alternativos:**

- **FA-O08-01:** Si no existen clientes por vencer, el sistema muestra mensaje informativo.

**Criterios de aceptación:**

- **CA-O08-01:** Solo Admin puede consultar esta información operativa.
- **CA-O08-02:** La lista debe permitir priorizar soporte o renovación.

**Postcondiciones:**

- El Admin identifica clientes que requieren seguimiento.

### CU-O09: Ver Detalle de Vino Individual

**Actor principal:** Admin, Analista, Cliente/Viewer  
**Objetivos relacionados:** OP-01, OP-04  
**Paquetes relacionados:** Catálogo de Datos, Modelo Estrella  

**Precondiciones:**

- El usuario debe estar autenticado.
- Debe existir información del vino en MonetDB.

**Flujo principal:**

1. El usuario selecciona o busca un vino.
2. El sistema consulta `fact_reviews` y dimensiones relacionadas.
3. El sistema muestra detalle del vino, país, bodega, variedad, precio, puntos y descripción.

**Flujos alternativos:**

- **FA-O09-01:** Si el vino no existe, el sistema muestra mensaje de no encontrado.

**Criterios de aceptación:**

- **CA-O09-01:** El detalle debe incluir datos de la tabla de hechos y dimensiones.
- **CA-O09-02:** La consulta debe ser eficiente.

**Postcondiciones:**

- El usuario visualiza información puntual del catálogo.

### CU-O10: Actualizar Perfil de Usuario

**Actor principal:** Admin, Analista, Cliente/Viewer  
**Paquete relacionado:** Seguridad por Roles  

**Precondiciones:**

- El usuario debe estar autenticado.

**Flujo principal:**

1. El usuario ingresa a su perfil.
2. El sistema muestra datos editables permitidos.
3. El usuario actualiza información.
4. El sistema valida y guarda cambios.

**Flujos alternativos:**

- **FA-O10-01:** Si los datos son inválidos, el sistema muestra mensaje de validación.

**Criterios de aceptación:**

- **CA-O10-01:** El usuario puede actualizar datos permitidos.
- **CA-O10-02:** El sistema valida los campos antes de guardar.

**Postcondiciones:**

- El perfil del usuario queda actualizado.

### CU-OP-001: Ejecutar Pipeline ETL Operativo

Este caso de uso describe la ejecución operativa del pipeline ETL. Pertenece al nivel operativo porque actualiza los datos del sistema desde PocketBase, los transforma mediante archivos Parquet y los carga en MonetDB para que queden disponibles en dashboards, catálogo, reportes, exportaciones, alertas y auditoría.

**Actor principal:** Admin  
**Actores secundarios:** Sistema ETL, Sistema de Alertas  
**Objetivos relacionados:** OP-05, OP-10, OP-11  
**Paquetes relacionados:** Pipeline ETL, Zonas Parquet, Modelo Estrella, Auditoría Operativa, Alertas Post-ETL  

### Precondiciones

- El usuario Admin debe estar autenticado.
- PocketBase debe estar disponible como fuente de datos.
- MonetDB debe estar disponible como destino analítico.
- La interfaz NiceGUI debe estar en ejecución.
- No debe existir otra ejecución del pipeline en curso.

### Flujo Principal

1. El Admin ingresa al módulo Pipeline.
2. El sistema valida permisos.
3. El Admin ejecuta el pipeline.
4. El sistema extrae datos desde PocketBase.
5. El sistema transforma datos hacia Parquet.
6. El sistema carga datos en MonetDB.
7. El sistema muestra resultado y registros procesados.

### Flujos Alternativos

- **FA-OP-001:** Si PocketBase no está disponible, el sistema muestra un error de conexión y no continúa la extracción.
- **FA-OP-002:** Si MonetDB no está disponible, el sistema muestra un error operativo y cancela la carga.
- **FA-OP-003:** Si ya existe una ejecución en curso, el sistema bloquea una segunda ejecución simultánea.
- **FA-OP-004:** Si ocurre un error durante transformación o carga, el sistema muestra el error y conserva evidencia de la falla.

### Criterios de Aceptación

- **CA-OP-001:** Dado un Admin autenticado, cuando ejecuta el pipeline, entonces el sistema muestra progreso.
- **CA-OP-002:** Dado un pipeline finalizado, cuando la carga termina, entonces MonetDB contiene datos disponibles.
- **CA-OP-003:** Dado un error de extracción, transformación o carga, cuando ocurre la falla, entonces el sistema muestra un mensaje verificable.

### Postcondiciones

- Los datos quedan cargados o actualizados en MonetDB si la ejecución fue exitosa.
- El sistema deja evidencia de resultado, estado y registros procesados.
- Las alertas post-ETL pueden evaluarse con los datos actualizados.

### CU-OP-002: Mantener Catálogo de Datos

**Actor principal:** Admin, Analista  
**Objetivos relacionados:** OP-07  
**Paquetes relacionados:** Catálogo de Datos, Modelo Estrella  

**Precondiciones:**

- El usuario debe estar autenticado.
- MonetDB debe estar disponible.

**Flujo principal:**

1. El usuario ingresa al catálogo o CRUD.
2. El sistema muestra registros paginados.
3. El usuario busca, crea o edita registros permitidos.
4. El sistema valida cambios.
5. El sistema guarda los datos y actualiza la vista.

**Flujos alternativos:**

- **FA-OP-002-01:** Si el registro no existe, el sistema muestra mensaje informativo.
- **FA-OP-002-02:** Si una dimensión está referenciada, el sistema evita eliminación insegura.

**Criterios de aceptación:**

- **CA-OP-002-01:** El catálogo usa búsqueda o paginación server-side.
- **CA-OP-002-02:** Los cambios autorizados persisten correctamente.

**Postcondiciones:**

- El catálogo conserva datos actualizados y consistentes.

### CU-OP-003: Generar Reporte o Exportación

**Actor principal:** Admin, Analista  
**Objetivos relacionados:** OP-09, OP-13  
**Paquetes relacionados:** Reportes y Exportaciones  

**Precondiciones:**

- El usuario debe estar autenticado.
- Deben existir datos consultables en MonetDB.

**Flujo principal:**

1. El usuario ingresa a reportes o exportaciones.
2. Selecciona tipo de salida y filtros.
3. El sistema ejecuta consulta en MonetDB.
4. El sistema genera PDF, CSV o Excel.
5. El sistema deja disponible la descarga.
6. El sistema registra historial cuando aplique.

**Flujos alternativos:**

- **FA-OP-003-01:** Si no hay datos, el sistema muestra mensaje claro.
- **FA-OP-003-02:** Si falla la generación, el sistema informa el error.

**Criterios de aceptación:**

- **CA-OP-003-01:** El archivo debe respetar los filtros aplicados.
- **CA-OP-003-02:** La salida debe estar disponible en formato solicitado.

**Postcondiciones:**

- El usuario obtiene una salida operativa usable.

### CU-OP-004: Evaluar Alertas Post-ETL

**Actor principal:** Sistema de Alertas  
**Objetivo relacionado:** OP-11  
**Paquetes relacionados:** Alertas Post-ETL  

**Precondiciones:**

- El pipeline debe haber finalizado.
- Deben existir alertas activas configuradas.

**Flujo principal:**

1. El pipeline finaliza.
2. El sistema consulta alertas activas.
3. El sistema evalúa cada regla contra datos actualizados.
4. Si una condición se cumple, registra alerta disparada.
5. Si no se cumple ninguna condición, no genera falsos positivos.

**Flujos alternativos:**

- **FA-OP-004-01:** Si una alerta falla, el sistema continúa evaluando las demás.

**Criterios de aceptación:**

- **CA-OP-004-01:** Las alertas activas se evalúan después del ETL.
- **CA-OP-004-02:** Los disparos se registran con valor encontrado.

**Postcondiciones:**

- Las alertas quedan evaluadas con datos recientes.

### CU-OP-005: Auditar Ejecuciones ETL

**Actor principal:** Admin, Sistema ETL  
**Objetivo relacionado:** OP-10  
**Paquete relacionado:** Auditoría Operativa  

**Precondiciones:**

- Debe existir una ejecución ETL.

**Flujo principal:**

1. El pipeline inicia o finaliza una operación.
2. El sistema registra tipo de operación.
3. El sistema registra estado, duración y registros procesados cuando aplique.
4. El Admin puede revisar evidencia de ejecución.

**Flujos alternativos:**

- **FA-OP-005-01:** Si la ejecución falla, el sistema registra el error disponible.

**Criterios de aceptación:**

- **CA-OP-005-01:** Toda ejecución relevante debe poder auditarse.
- **CA-OP-005-02:** Los errores deben quedar visibles para revisión.

**Postcondiciones:**

- Existe evidencia operativa para trazabilidad.

### CU-OP-006: Gestionar Zonas Parquet

**Actor principal:** Sistema ETL, Admin  
**Objetivos relacionados:** OP-05, OP-07  
**Paquetes relacionados:** Zonas Parquet, Pipeline ETL  

**Precondiciones:**

- Deben existir datos extraídos o una ejecución de pipeline.

**Flujo principal:**

1. El sistema extrae datos desde PocketBase.
2. El sistema conserva datos crudos.
3. El sistema transforma datos en procesamiento.
4. El sistema genera datos procesados.
5. El sistema usa los datos procesados para alimentar MonetDB.

**Flujos alternativos:**

- **FA-OP-006-01:** Si falla la escritura Parquet, el sistema cancela la carga y muestra error.

**Criterios de aceptación:**

- **CA-OP-006-01:** Las zonas Parquet deben permitir trazabilidad.
- **CA-OP-006-02:** Los datos procesados deben alimentar la carga analítica.

**Postcondiciones:**

- Existen archivos o salidas intermedias que respaldan el flujo operativo.

## 13. Fuera de Alcance

- Desarrollo formal de módulos estratégicos y tácticos.
- ClickHouse.
- Airflow.
- Modelos predictivos.
- API pública externa.
- Firma digital de reportes.

## 14. Dependencias del Módulo Operativo

El módulo operativo depende de los siguientes elementos para funcionar correctamente:

| Dependencia | Uso en el módulo operativo |
|---|---|
| PocketBase | Fuente de datos original para la colección de reseñas de vinos. |
| Parquet | Formato intermedio para conservar datos extraídos y transformados. |
| MonetDB | Base analítica donde se carga el modelo estrella. |
| NiceGUI | Interfaz web donde el usuario ejecuta y consulta operaciones. |
| Python | Lenguaje principal para pipeline, backend y páginas operativas. |
| Roles de usuario | Control de acceso para Admin, Analista y Viewer. |

## 15. Modelo de Datos Operativo

El sistema operativo debe conservar un modelo estrella compuesto por:

- **Tabla de hechos:** `fact_reviews`.
- **Dimensiones:** `dim_vino`, `dim_pais`, `dim_provincia`, `dim_region`, `dim_catador`, `dim_bodega`, `dim_variedad`, `dim_designation`, `dim_precio` y `dim_puntos`.
- **Tablas auxiliares:** `usuarios`, `sesiones`, `clientes`, `auditoria_etl`, `alertas_configuradas`, `alertas_disparadas`, `reportes_generados`, `historial_exportaciones` y `busquedas_favoritas`.

### Reglas de Persistencia

- `fact_reviews` debe quedar disponible para dashboards, reportes, búsquedas y exportaciones.
- Las dimensiones deben mantener claves consistentes para evitar registros huérfanos.
- Las tablas auxiliares deben permitir seguridad, trazabilidad y seguimiento operativo.
- Los datos importados desde PocketBase deben poder rastrearse hasta su carga en MonetDB.

## 16. Interfaces Operativas

| Ruta o módulo | Propósito | Actor principal |
|---|---|---|
| `/` o login | Autenticar usuarios. | Todos los actores |
| `/dashboard` | Consultar KPIs operativos. | Analista / Cliente |
| `/pipeline` | Ejecutar pipeline, reset y generación de datos. | Admin |
| `/crud` | Mantener catálogo y dimensiones. | Admin / Analista |
| `/reportes` | Generar reportes PDF/CSV. | Admin / Analista |
| `/exportaciones` | Exportar datos CSV/Excel. | Admin / Analista |
| `/alertas` | Gestionar y revisar alertas. | Admin / Cliente |
| `/config` | Ver configuración y estado del sistema. | Admin |
| `/admin/usuarios` | Gestionar usuarios y roles. | Admin |
| `/admin/clientes` | Gestionar clientes y suscripciones. | Admin |

## 17. Matriz de Trazabilidad Operativa

| Objetivo | Caso de uso relacionado | Paquete |
|---|---|---|
| OP-01 Monitorear vinos con puntuación alta y precio bajo | CU-O03, CU-O09, CU-OP-003 | Dashboard, Reportes |
| OP-02 Actualizar mapa de regiones | CU-OP-001, CU-OP-006 | Pipeline ETL, Zonas Parquet |
| OP-03 Generar recomendaciones diarias | CU-O03, CU-OP-003 | Dashboard, Reportes |
| OP-04 Monitorear bodegas aliadas | CU-O09, CU-OP-002 | Catálogo de Datos |
| OP-05 Ejecutar pipeline ETL | CU-OP-001 | Pipeline ETL |
| OP-07 Mantener calidad dimensional | CU-OP-002, CU-OP-006 | Catálogo, Modelo Estrella |
| OP-08 Atender soporte operativo | CU-O04, CU-O08, CU-O10 | Configuración, Clientes, Usuarios |
| OP-09 Generar reportes | CU-OP-003 | Reportes |
| OP-10 Auditar ejecuciones ETL | CU-OP-005 | Auditoría |
| OP-11 Evaluar alertas post-ETL | CU-OP-004 | Alertas |
| OP-13 Exportar datos | CU-OP-003 | Exportaciones |
| OP-14 Guardar búsquedas favoritas | CU-O03, CU-OP-002 | Búsqueda, Catálogo |

## 18. Errores y Validaciones Esperadas

| Situación | Respuesta esperada |
|---|---|
| Credenciales incorrectas | Mostrar error y no iniciar sesión. |
| Usuario sin rol permitido | Bloquear acción crítica. |
| PocketBase no disponible | Mostrar error operativo verificable. |
| MonetDB no disponible | Mostrar error y no continuar carga. |
| Archivo Parquet inexistente | Informar ruta o etapa faltante. |
| Consulta sin resultados | Mostrar tabla vacía o mensaje claro. |
| Exportación sin datos | Cancelar exportación y notificar al usuario. |
| Alerta sin coincidencias | No registrar falsos positivos. |

