# Fase 2 y traspaso al SIA

Este archivo reúne, en un solo lugar, lo que debe saber y hacer quien reciba el SRP para montarlo
en los servidores de la Secretaría. Es el punto de partida del programador: qué construir en el
servidor, qué es simulado en la Etapa 1 y hay que reemplazar, qué debe entregar el SIA antes, qué
falta decidir y cómo se prepara el paquete de traspaso.

Se mantiene al día en cada bloque: toda decisión nueva sobre la Fase 2 o el traspaso se escribe
aquí, además de en `DECISIONES.md`. El detalle técnico de cada campo está en `datos/esquema.json` (y en
`datos/DICCIONARIO-DATOS.md`, que se genera de él); las reglas de la Fase 2 del esquema son las `S-nn`
que se citan abajo.

**La Etapa 1 quedó cerrada con la versión 0.9.41 (D249).** Estado al 16-12-2026: versión 1.0.10. El SIA instaló la 1.0.0 el 30-10-2026 y aplicó la 1.0.1 el 03-11-2026 (D337, D346, D347) y la 1.0.5, con lo que pidió la prueba en campo del 19-11-2026 (D348 a D352); la 1.0.6 la armó el SIA el 01-12-2026, con el mapa base de Google, la 1.0.7 la trae al proyecto con la clave de especie que no se repite y el catálogo de especies del 04-12-2026 (D353 a D356), y el SIA la aplicó el 08-12-2026 con el vaciado; la 1.0.8 suma el informe del día, la fotografía del detalle en grande, los filtros cortos, la carga masiva lista para el histórico y «Ayuda y manual», con el manual en PDF y un correo de contacto, sin los folios del inventario, que van después (D357 a D362); no llegó a instalarse y sale dentro de la 1.0.9, con el catálogo del 15-12-2026 (D363) y las correcciones de lo que se reportó en campo con la 1.0.7: lo enviado que no llegaba, el mapa, el GPS, la búsqueda de especies y la entrada (D364), que el SIA instaló el 16-12-2026. La 1.0.10 sólo cambia la aplicación: la entrada con la meta, nombres y cargos escritos igual, «Carga de históricos» y, apagadas, las pantallas del correo de las cuentas (D365 a D368). Base del teléfono versión 12: `srp_db` en pruebas, `srp_sia` en la real.

**El servidor se construye en este proyecto**, en la carpeta `servidor/`, como módulo del backend central
del SIA (`src/modulos/srp/`), con la forma de sus módulos (D277). Se
prueba con PostgreSQL y PostGIS locales de la misma versión mayor que la del SIA. El nombre del
proyecto, de su esquema y de su ruta es **`srp`** (D249).

**Fase 1 hecha (D254), alineada con el backend del SIA (D277):** los guiones del esquema `srp` están en
`servidor/db/srp/`, con la numeración de los módulos del SIA —las diez tablas, generadas del diccionario,
más contraseñas, sesiones y versiones— y una sola cuenta de servicio, `srp_api`, con sus permisos mínimos.
Alcaldías, colonias del IECM y malla UGA se leen del esquema compartido `territorio` del SIA; el SRP sólo
guarda su capa propia, las colonias prioritarias. Se instala con `servidor/db/srp/instalar.sql`; sus
pruebas, en `servidor/pruebas/`. Ver `servidor/README.md` y `docs/ALINEACION-SIA.md`.

**Base local cargada (D255):** una réplica local de `territorio`, la capa propia y `srp.derivar`, que
ubica un punto con las mismas reglas que la aplicación; el catálogo de especies; la lista real de vehículos (sólo en el equipo
de desarrollo) y lo que guarda un teléfono de prueba con la demostración. Todo cupo, y PostGIS ubica
los 17,479 árboles y las 1,305 jornadas igual que la aplicación.

**Avance en el servidor (bloques 210 a 219, D290 a D299):**
- los permisos de cada perfil (fila 5);
- la consulta de jornadas y árboles por alcance;
- el registro de entradas;
- los seis catálogos (fila 6);
- la recepción de jornadas y árboles nuevos, con su folio (filas 1 y 3, en lo que toca a las altas);
- editar, eliminar, restaurar, sustituir y mover árboles, sin escribir sobre una versión vieja (filas 17,
  22 y 25, en lo que toca a los árboles);
- la vida de la jornada: edición, cierre, reapertura, datos de cierre, reporte entregado, relevo, puntos
  revisados y eliminación (filas 18, 20, 21 y 25);
- las fotografías como archivos, fuera de la base, con su registro y su uso de espacio (fila 10);
- los parámetros, para todos los teléfonos a la vez (fila 15);
- la prioridad de la colonia congelada con cada árbol y cada jornada (fila 19, en lo que toca a congelarla;
  el indicador de Supervisión llega con las consultas de la fila 13);
- el aviso de posible duplicado y la bandeja de doble conteo entre instituciones (fila 8).

**La aplicación hablando con el servidor (paso 4, por partes):**
- 4a, la conexión (bloque 220, D300): con datos reales se entra con las cuentas del servicio, bajan la cuenta
  y los catálogos, la sesión se confirma al abrir y una vencida pide la contraseña sin perder lo guardado.
- 4b, bajar (bloque 221, D301): las cuentas que ve cada quien y los parámetros se quedan en el teléfono; lo
  enviado llega del servidor y vive sólo en memoria, como pide S-11, con los avisos que Liber aprobó cuando
  falta.
- Las fotografías de lo enviado (bloque 222, D302): se piden al servidor al verlas o descargarlas, sin
  guardar copia.
- 4c, subir (bloque 223, D303): cada cambio queda en la cola de envío en la misma transacción, sale en orden
  con su versión y vuelve con lo que puso el servidor; las fotografías suben después de su árbol; al cerrar la
  jornada y entregar su reporte, lo recibido sale del teléfono.
- 4d, lo que el servidor no acepta (bloque 224, D304): la franja de arriba lo dice, la tarjeta lleva «No se
  pudo enviar» y en «Revisar» la persona decide qué hacer con cada cambio.
- 4e, la administración conectada, por partes:
  - los catálogos (bloque 225, D305): cada cambio va al servidor, que cuenta el uso de cada valor;
  - la bitácora del servidor (bloque 226, D306): el historial de cada árbol y el Registro de cambios se leen
    de allá;
  - Parámetros (bloque 227, D307): la Administración los cambia en el servidor con la pantalla que aprobó
    Liber (D299);
  - la bandeja de posibles duplicados (bloque 228, D308), con la pantalla que aprobó Liber (D299);
  - la carga masiva, del lado del servidor (bloque 229, D309): por tandas, con folio, oculta hasta completarse;
  - la pantalla de la carga masiva, conectada (bloque 230, D310). Con eso la administración queda conectada.

Ver `servidor/README.md`.

---

## 1. Qué construir en el servidor

Lo que dice «Hecho» ya está en el servidor y en el paquete de la versión 1.0.9, la última que cambia el servidor; el detalle, en
`servidor/README.md`. La última columna dice dónde vive cada regla en la aplicación.

| # | Tema | Qué debe hacer el servidor | Estado | Dónde está hoy en el código |
|---|---|---|---|---|
| 1 | Recepción y cola de envío (S-01) | Recibir cada árbol y cada jornada; el `id` (UUID) de cada registro es la clave de idempotencia: un reenvío no duplica. Confirmar la recepción para que el teléfono lo marque como recibido. | Hecho (D292, D303, D316) | Con datos reales, `js/cola.js`. Con datos de prueba, `js/envio.js` simula la cola completa: estados «por enviar», «cambios» y «recibido»; envío automático al guardar, al entrar, al volver la señal y cada minuto; «Enviar ahora». |
| 2 | Qué guarda el teléfono (S-11) | Ver el apartado 2. El servidor es la única fuente de verdad; el teléfono es copia de trabajo. | Hecho (D301) | Con datos reales, lo enviado vive sólo en memoria (`js/remoto.js`). Con datos de prueba el teléfono guarda todo. |
| 3 | Folio del ejemplar (S-02, reglas R1–R8) | Emitir el folio `AAA-000-00000` una sola vez al recibir el registro: celda UGA + consecutivo de una secuencia perpetua por celda (nunca `MAX+1`, nunca se reinicia). Inmutable. Guardar en el servidor, congelados al asignarlo, la celda, la versión de capas y el punto con que se asignó (R8); el teléfono sólo recibe el folio. | Hecho (D292); las capas, verificadas (D251) | `js/folio.js` (patrón, validación, etiqueta y, con datos de prueba, la emisión simulada). |
| 4 | Validación de cada renglón | Revisar todo lo que llega contra `datos/esquema.json`: tipos, nulos, dominios, referencias, punto dentro de la CDMX, foto que sea imagen. Una jornada nueva sin punto se rechaza (D260); sólo las anteriores a esa regla pueden no tenerlo. | Decidido | El teléfono ya no trae validador de archivos; la revisión que hacía `js/validar.js` hasta el bloque 112 queda en el historial de git como referencia. |
| 5 | Permisos (S-04) | Imponer en cada operación las reglas de `js/permisos.js` (`PERFILES` y `ACCIONES`); la pantalla sólo las refleja. | Decidido | `js/permisos.js`. |
| 6 | Integridad y unicidad (S-03) | Llaves foráneas con las relaciones del esquema; no eliminar lo que está en uso (un catálogo o una cuenta con registros se desactiva). | Decidido | `usosDe()` en `js/referencias.js`. |
| 7 | Bitácora | Registrar quién, cuándo y qué en cada alta, edición, eliminación y activación, del lado del servidor. | Decidido | `bitacora` en el teléfono; `js/almacen.js` la escribe en la misma operación que el dato. |
| 8 | Posible duplicado y doble conteo (S-05, D249, D299) | Avisar al recibir cuando otro registro de la misma especie y de otra jornada cae a menos de la incertidumbre combinada de ambos puntos (suma de precisiones, piso 4 m). Aviso, no bloqueo. **Doble conteo entre instituciones:** si el registro cercano es de otra institución, el servidor acepta el árbol y lo marca en una **bandeja de revisión de duplicados** que atiende la Administración global; ninguna de las dos instituciones ve los datos de la otra por esa marca. | Hecho (D298, D299, D308) | La bandeja, en `js/duplicados.js`; dentro de la jornada, los avisos de `js/jornadas.js`. |
| 9 | Bandeja de especies (S-06) | Donde el SIA resuelve cada «Otra especie»: alta en el catálogo o reasignación a una existente. | Decidido | `especie_id` vacío y `especie_otra` escrita en `plantaciones`; si la bandeja necesita estados propios, son del servidor. |
| 10 | Fotografías a archivo (S-07) | Sacar la foto del renglón y guardarla como archivo referido por `foto_id`. | Hecho (D295, D302) | En el teléfono la fotografía espera su envío dentro del registro (`foto_base64`); enviada, se pide al servidor. |
| 11 | Rederivación territorial (S-08) | Con las capas definitivas, recalcular alcaldía, colonia y celda UGA de todo registro según su `capa_version`. El servidor lo hace con `srp.derivar(lat, lng)`, que da lo mismo que el teléfono (D255). | Hecho (D255, D277) | `js/derivacion.js`; `srp.derivar` en `servidor/db/srp/04-srp-sobre-territorio.sql`. |
| 12 | Datos de prueba separados (S-09) | El servidor de producción arranca limpio y sólo recibe de la versión real. | Decidido | La versión de prueba guarda en `srp_db` y la real en `srp_sia` (`SRP.CONFIG.DB_NOMBRE`); nunca conviven en un teléfono. Ya no hay marca de prueba en las tablas. |
| 13 | Supervisión con todos los cabos | Supervisión, informes y CSV leen del servidor los datos de todas las cuadrillas e instituciones; la Administración los desglosa y filtra por organización (D187). Las consultas de Registros y Jornadas aceptan también especie, programa, alcaldía e institución (D200, D226); la institución sólo para la Administración global. El periodo llega como día, rango o año y mes. Para llenar las listas, el servidor responde también los valores disponibles de cada filtro dados los demás (D202). | Hecho (D301) | `js/indicadores.js`, `js/supervision.js`, `js/informes.js`; con datos reales leen lo que llega del servidor. |
| 14 | Instituciones externas (S-12, D186–D192) | Alcaldías, Gobierno de la CDMX (PAOT, SOBSE…), empresas y organizaciones civiles registran con cuentas de cabo y de coordinación que da de alta la Secretaría a solicitud; sólo SEDEMA tiene área y Administración global. La Coordinación trabaja con todos los cabos de su institución (D333): el alcance es la institución, no una cuadrilla, y las cuentas no llevan coordinadores. El servidor filtra por `organizacion_id`: una cuenta nunca recibe registros de otra institución. Carga en la base real el catálogo de instituciones de arranque (SEDEMA `o-sedema`, PAOT, SOBSE, Green Cover, Reforestamos México y las 16 alcaldías `o-alc-<cvegeo>`, fijas). Rechaza el acceso de cuentas cuya institución esté desactivada. El nombre de la cuenta va en `nombre_completo`. Lo que plantan suma a las cifras de la Ciudad. El servidor también impone los programas por tipo de institución, leyendo `catalogos.tipos_organizacion` de cada programa (SEDEMA, todos; de arranque: Reforestación Urbana para alcaldías, Gobierno de la CDMX y organizaciones civiles; Centro Histórico también para el Gobierno de la CDMX; Palmeras para empresas; D193, D315), y rechaza personal, chófer y vehículo en jornadas que no son de SEDEMA. Sólo la Administración cambia `tipos_organizacion`. «Jornadas de voluntariado» no se carga en la base real. | Decidido | `js/usuarios.js` (reglas de la cuenta), `js/sesion.js` y `accesoOrganizacion()` en `js/referencias.js` (acceso), `js/datos-ficticios.js` (arranque). |
| 15 | Parámetros del sistema (D195) | Guardar en el servidor los parámetros que hoy muestra Configuración › Parámetros (distancias de los avisos de jornada, niveles de precisión, margen del límite, espera del GPS, hora de atraso, reintento, fotografía y renglones por página) y repartirlos a todos los teléfonos; sólo la Administración global los cambia, y cada cambio va a la bitácora. Con datos de prueba se leen de `js/config.js`. | Hecho (D296, D307) | `SRP.configuracion.parametros()` en `js/configuracion.js` (lista y textos) y `js/config.js` (valores). |
| 16 | Carga masiva del histórico (D196) | Recibir el lote que hoy arma el teléfono (o el archivo, con la misma revisión de `js/carga.js`) y guardarlo en una transacción: jornadas con `carga_id`, árboles y el renglón `carga` de la bitácora; emitir los folios. El histórico es **por árbol**, de hasta 5,000 renglones y de una sola vez (D318). Validar igual que el teléfono: especie del catálogo por nombre científico, punto dentro de la Ciudad, fecha entre el 01-OCT-2024 y hoy (D317), programa, tipo e institución existentes, sin repetidos, y sin árboles que ya estén en la base con la misma huella (punto con seis decimales, especie, fecha e institución; D199). Deshacer un lote completo por `carga_id` en una transacción, con su renglón `ELIMINADO` de la entidad `carga` en la bitácora (D199). **El histórico cargado queda a nombre de la Administración global** (D249). En el servidor (D309): llega por tandas, cada árbol con su folio, y nada se ve hasta completar el lote; deshacer lo oculta y elimina sus árboles, porque un árbol con folio no se borra; la carga no pasa por la bandeja de posibles duplicados. | Hecho (D309, D310) | `js/carga.js` (reglas, agrupación y guardado), `js/excel.js` (lectura y escritura de Excel). |
| 17 | Sustitución de árboles (D203) | Recibir el sustituto y el original en una sola operación: el sustituto con `sustituye_id`, `motivo_sustitucion` (VANDALISMO, IMPACTO_VEHICULAR, ROBO, MUERTE, OTRO) y `motivo_sustitucion_otro` (obligatorio con OTRO); el original con estatus `sustituido` y `sustituido_por_id`. Validar que el original esté `activo`, sin sustituto y en el alcance de quien sustituye. El sustituto va en la jornada del original, con la fecha de la sustitución (no anterior a la plantación del original; D204), recibe su propio folio y cuenta como plantado en el periodo de esa fecha; los informes dicen las sustituciones por motivo. Al eliminar el sustituto, el original vuelve a `activo`. | Decidido | `js/registros.js` (`sustituir`, `eliminar`, `restaurar`), `js/formulario.js` (`guardarSustituto`). |
| 18 | Jornada de varios días y relevo de cabo (D204) | Aceptar en una jornada abierta árboles de días posteriores, cada uno con su `fecha_plantacion` entre `jornadas.fecha` y el día en que se recibe, y sólo de quien la tiene a su cargo: `relevo_id` o, sin relevo, `cabo_id` (S-13). Al cambiar la fecha de una jornada, aplicarla sólo a los árboles del día de inicio y rechazarla si queda después de un árbol de otro día. Relevo: aceptarlo sólo de una coordinación de la institución de la jornada, hacia un cabo activo de esa institución, con la jornada abierta (D333); guardar `relevo_id`, agregar el renglón a `relevos` y a la bitácora (`RELEVO`); entregar la jornada abierta y todos sus árboles al teléfono del cabo que la recibe y dejar de aceptar árboles del titular mientras dure; avisar del relevo a los dos cabos en su teléfono (hoy el aviso sale al entrar, en el equipo donde se hizo el relevo: `SRP.activa.avisarRelevos()`, D205). Los indicadores cuentan cada árbol en el periodo de su fecha y con su autor. | Decidido | `js/permisos.js` (`jornada.registrar`, `jornada.relevo`, `personasDe`), `js/jornadas.js` (`relevar`, `guardarEdicion`, `mover`), `js/jornada-activa.js` (`abiertas`, `fechaInicial`), `js/indicadores.js`. |
| 19 | Colonias prioritarias (D206, D244, D249, D250) | Guardar la capa de colonias prioritarias como capa propia del SRP (`srp.capa_prioritarias`, con su versión; la geometría recibida es simplificada) —si la prioridad puede ir como campo de una capa del SIA lo decide Liber (`docs/ALINEACION-SIA.md`, § 6, fila 13)—, y calcular en el servidor el indicador «Por prioridad de la colonia»: cada árbol cuenta en la prioridad de la colonia donde quedó plantado, aunque su jornada se haya ubicado en otra (D244); la jornada tiene una sola prioridad, la de la colonia donde se ubicó, y así se dice en su ficha y su reporte (D233). **La prioridad se congela con el árbol al recibirlo**, junto con la versión de la capa con que se calculó: si la capa cambia, los árboles ya recibidos conservan la suya. **La de la jornada, que imprime su reporte, también se congela al recibirla**, con la versión de la capa (D250): un reporte regenerado dice la misma prioridad. Hoy el teléfono las recalcula al consultar y no las guarda. Marginación, población y pobreza no se publican en el sitio. | Decidido | `js/prioritarias.js`, `herramientas/generar_capas.py`, `js/indicadores.js` (`prioridad`). |
| 20 | Solicitud (D217, D229) | Guardar en `jornadas` `solicitante_id` (→ tabla `solicitantes`, aparte de la de instituciones; lleva `tipo_solicitante` de una lista fija de siete), `solicitante_otro` y `solicitud_descripcion` (texto en varios renglones), y validar lo mismo que el teléfono: una jornada del programa «Solicitud especial» (id `p-solicitud`) lleva solicitante, del catálogo o escrito, y descripción, obligatoria; una jornada de otro programa lleva los tres vacíos (S-14). No hay campo de origen: lo dice el programa, y los árboles de una solicitud cuentan en ese programa. El solicitante no da acceso: quien solicita no ve la jornada por solicitarla, ni tiene cuenta por estar en el catálogo; si se quiere que la vea, es una decisión de permisos aparte. Decidir si «Otra instancia» se da de alta en el catálogo al recibirla o se queda como texto. El programa y los solicitantes de arranque (Oficina de la Secretaría, SOBSE, SEGIAGUA, Jefatura de Gobierno, 16 alcaldías, Diputadas y diputados) los cargan los datos de arranque del paquete (D315). | Hecho (D293, D315); falta decidir «Otra instancia» | `js/solicitud.js`; `js/referencias.js` (`nombreSolicitante`, `TIPOS_SOLICITANTE`); migración 9 en `js/almacen.js`. |
| 21 | Jornada íntegra y alcance por institución (S-15) | Entregar a quien tiene la jornada a su cargo todos sus árboles activos, los capture quien los capture: reporte, conciliación y avance se calculan con todos; los permisos de edición siguen por árbol. Decidir el alcance por `jornadas.organizacion_id`, no por la institución o coordinación actual de quien capturó. El cabo de un relevo ya devuelto conserva la lectura, no la edición. | Decidido | En el teléfono, el titular sólo ve los árboles que él capturó (`jornadasAlcance()` en `js/jornadas.js`), el alcance de la coordinación sale de los `coordinadores_ids` actuales del autor y `personasDe()` en `js/permisos.js` da edición a todos los relevos. No se corrige en la Etapa 1. |
| 22 | Escrituras parciales y folio inmutable (S-16) | Aplicar sólo los campos que cambia cada operación sobre el registro vigente; rechazar la escritura hecha sobre una versión anterior y devolver la vigente. El folio se asigna una vez y ninguna operación lo cambia ni lo anula. | Decidido | En el teléfono, cerrar la jornada desde la franja, eliminar desde una lista y guardar una edición escriben la copia que estaba en memoria (`js/jornada-activa.js`, `js/registros.js`, `js/formulario.js`). |
| 23 | Eliminados y registro de cambios (S-17) | Consulta de árboles y jornadas eliminados con su historial y «Restaurar»; registro de cambios con árboles y jornadas, valor anterior y nuevo, cuenta, fecha y hora e identificador del dispositivo; motivo de la eliminación. | Decidido | En el teléfono lo eliminado sólo se restaura desde el aviso «Deshacer»; el Registro de cambios muestra cuentas, catálogos y cargas, y la bitácora guarda los nombres de los campos, no sus valores. |
| 24 | Cola de envío por operación (S-18) | Enviar cada operación: altas, ediciones, eliminaciones, restauraciones, sustituciones, jornadas, cierres, reaperturas y relevos. | Hecho (D303) | `js/cola.js` envía cada operación con su nombre. La cola simulada de `js/envio.js`, con datos de prueba, sólo considera árboles activos. |
| 25 | Vigencia del reporte (D215) | Fijar `reporte_en` cuando se recibe el reporte entregado y anularlo en la misma transacción que reabra la jornada o que elimine, restaure, edite, mueva o sustituya uno de sus árboles, con su renglón de bitácora. Dos altas idénticas de jornada en el mismo instante se tratan como una sola (clave de la operación). | Decidido | `js/reportes.js` (`marcarGenerado`, `caducar`) y `js/jornada-activa.js` (`cambiarEstatus`, `volverACerrar`). |
| 26 | Mismas tablas en el teléfono y en el servidor (D225) | Crear las diez tablas del esquema tal cual: `plantaciones`, `jornadas`, `usuarios`, `bitacora` y los seis catálogos, cada uno en la suya (`programas`, `areas`, `especies`, `vehiculos`, `instituciones`, `solicitantes`). Cada tabla se envía y se recibe con su mismo nombre y sus mismos campos: no hay capa de traducción. Las llaves foráneas apuntan a la tabla de cada catálogo. | Decidido | `SRP.almacen.TABLA_DE_TIPO` y la migración 8 en `js/almacen.js`; `datos/esquema.json`. En memoria cada renglón de catálogo lleva `tipo` para la pantalla; no se guarda ni se envía. |
| 27 | Especies escritas (D232) | Dar a la Administración global la lista de lo escrito en `especie_otra` sobre los árboles de todas las instituciones, no sólo los del dispositivo, agrupada como en la pantalla y con su descarga. Es consulta: no cambia registros. | Decidido | `js/especies-revision.js` (`leer`, `descargar`). En la Etapa 1 la lista sale de los árboles que hay en el dispositivo de quien administra. |
| 28 | Usuarios y acceso (D249, D250; hecho en el servidor, D259) | **Base propia de usuarios, con correo y contraseña**; el módulo de usuarios se construye en este proyecto y no depende de un servicio externo de autenticación. El correo sólo identifica la cuenta: **no hay servicio de correo**. La Administración global da de alta cada cuenta con una contraseña temporal de un solo uso, que se cambia obligatoriamente al primer acceso. Las contraseñas se guardan con un algoritmo de derivación lento y con sal, nunca en claro ni con un resumen simple. Bloqueo temporal tras varios intentos fallidos. **Restablecimiento:** lo hace sólo la Administración global, que entrega otra contraseña temporal de un solo uso; las coordinaciones no restablecen (D250). Al desactivar una cuenta o su institución se cierran sus sesiones. **Sesión con cookie** sólo HTTP, segura y del mismo sitio; el cifrado termina antes del servidor de aplicaciones, así que la sesión confía en la cabecera del intermediario. **Sin señal:** quien ya inició sesión sigue capturando; si la sesión venció cuando vuelve la señal, el envío pide de nuevo la contraseña sin perder lo capturado. | Decidido | `js/sesion.js` (`autenticar()`, con proveedor «simulado»), `js/usuarios.js` (reglas de la cuenta), `AUTENTICACION` en `js/config.js`. |
| 29 | Paleta vegetal y fruto comestible (D252) | Guardar en `especies` `paleta_vegetal` (Sí · No) y `fruto_comestible` (Sí · No · Por determinar), los dos obligatorios en toda alta y edición; validar el dominio. Supervisión e informes cuentan los árboles con fruto comestible (M343), con el periodo y los filtros de siempre. | Decidido | `js/catalogos.js` (`PALETA`, `FRUTO`, `marcasEspecie`), `herramientas/generar_especies.py`. |
| 30 | Catálogos de arranque en la versión real (D273) | Sembrar en el esquema `srp` las 16 **alcaldías inactivas** (se activa cada una cuando empiece a usar el sistema; una institución inactiva no deja entrar a sus cuentas) y, en **solicitantes**, activos sólo la Oficina de la Secretaría, la Jefatura de Gobierno y SOBSE; los demás (SEGIAGUA, Diputadas y diputados y las 16 alcaldías como solicitantes) dados de alta e inactivos. La Secretaría, activa. |
| 31 | Conectar el módulo Usuarios con las cuentas del servidor (pedido de Liber, 08-10-2026) | **Dos cosas distintas:** el *rol de base de datos* con que el programa se conecta a PostgreSQL (uno por proyecto, técnico, como `irs_api` en el SIA) y las *cuentas de las personas* (Administración, coordinaciones, cabos), que son las del módulo Usuarios. **Hecho, si el SRP guarda sus cuentas (lo construido, D249):** con datos de prueba el módulo Usuarios (Configuración › Usuarios) guarda en el teléfono, como siempre; con datos reales lee y escribe en el servidor (bloque 232, D312). `srp.usuarios` tiene contraseñas derivadas y sesiones. Rutas: `/acceso/entrar`, `/acceso/salir`, `/acceso/yo` y `/acceso/contrasena`; `GET /cuentas` (lista); `POST /cuentas`, el alta, que muestra una sola vez la contraseña temporal para entregarla en persona; `PUT /cuentas/:id`, que edita perfil, institución, área, cargo y coordinadores con las reglas de `js/usuarios.js` repetidas en el servidor; «Restablecer contraseña» en la tuerca (`/cuentas/:id/restablecer`, sólo Administración global, D250); activar y desactivar (`/cuentas/:id/estado`); y eliminar sólo la cuenta sin uso, contado en el servidor (`GET /cuentas/usos`, `DELETE /cuentas/:id`). Todo está en `servidor/src/modulos/srp/acceso.ts` y `servidor/src/modulos/srp/cuentas.ts`. La pantalla de acceso usa `/acceso/entrar`, con cambio obligatorio al primer acceso (bloque 231, D311). El teléfono guarda sólo una copia de lectura de las cuentas, para los nombres en listas y para trabajar sin señal. **Si el SIA tiene una tabla común de cuentas (un solo acceso para todos sus módulos):** el SRP no guarda contraseñas; `srp.usuarios` conserva sólo lo propio del SRP (perfil, institución, área, coordinadores, activo en el SRP), ligado a la cuenta del SIA por su identificador o correo; dar de alta es buscar por correo a quien ya tiene cuenta del SIA y darle su perfil; activar o desactivar sólo afecta el acceso al SRP; el acceso y el restablecimiento los da el SIA (cambia D250); las rutas `/acceso` se sustituyen por la verificación de la sesión del SIA. **Antes de decidir, preguntar al SIA (Marcos):** si las cuentas de las personas viven por proyecto o en una tabla común, y cómo se identifica a la persona entre módulos. | Por decidir con el SIA | `js/usuarios.js`, `js/sesion.js`, `js/permisos.js`; `servidor/src/modulos/srp/cuentas.ts`, `servidor/src/modulos/srp/acceso.ts`, `servidor/db/srp/03-srp-acceso.sql`. |

## 2. Qué guarda el teléfono (S-11)

Decisión del 28-09-2026. Con datos de prueba no aplica: ahí el teléfono es la única copia y el envío es
simulado, así que borrar lo «enviado» sería perderlo. Con datos reales se cumple desde el bloque 221 (D301):
lo enviado llega del servidor y vive sólo en memoria.

| Qué | Dónde vive |
|---|---|
| Lo que no se ha enviado | En el teléfono, hasta que el servidor confirme la recepción. |
| Árboles de la jornada abierta, enviados o no | En el teléfono, hasta cerrar la jornada y generar su reporte. Sin esto, con señal intermitente, el mapa, el conteo contra los previstos, los avisos de duplicados y el reporte quedarían incompletos. |
| Catálogos, especies, vehículos y la cuenta | En el teléfono, siempre, para capturar sin señal. |
| Jornadas cerradas, historial y fotografías recibidas | Sólo en el servidor. Se consultan y editan ahí, con señal: editar un árbol de hace un mes va directo al servidor, que valida y deja su bitácora. Sin señal la app dice «Sin señal: sólo puede ver y corregir lo que aún no se envía». |

Efectos: el teléfono no acumula historial ni fotos; un teléfono perdido sólo expone la jornada del
día; Registros, Jornadas y Supervisión pasan a leer del servidor lo enviado. En iPhone el navegador
no envía con la app cerrada: los datos salen cuando el cabo abre la app con señal.

## 3. Qué es simulado y hay que reemplazar

| Pieza | Hoy (Etapa 1) | Qué hacer |
|---|---|---|
| Identificadores | `SRP.util.generarId()` en `js/util.js` usa `crypto.randomUUID()` y, si el navegador no lo tiene, arma un texto que no es UUID. | En el servidor los identificadores de árboles, jornadas, cuentas y bitácora son `uuid`: el respaldo debe dar siempre un UUID v4 (con `crypto.getRandomValues`). Las cuentas de prueba (`u-admin-1`…) y los datos de demostración no son UUID y nunca llegan al servidor. |
| Datos de prueba | `ES_FICTICIO: true` en `js/config.js`: banda de datos ficticios, entrada de prueba, cambio de perfil, herramientas del pie, espejo de campos. | `ES_FICTICIO: false` apaga todo eso y usa la base real `srp_sia`, vacía y distinta de la de prueba. |
| Acceso | `autenticar()` en `js/sesion.js` con proveedor «simulado»; con `ES_FICTICIO: false` el acceso queda cerrado. | Hecho con datos reales: el acceso con correo y contraseña contra la base propia de usuarios del servidor (fila 28, `AUTENTICACION.PROVEEDOR`; D311) y, en Usuarios, «Restablecer contraseña» para la Administración global (D312). |
| Envío | Servidor simulado en `js/envio.js`; nada sale del teléfono. | Hecho con datos reales (D303): la cola de `js/cola.js`, con los mismos estados, avisos y reintentos. El simulado se retira con `ES_FICTICIO`. |
| Folio | Emisión simulada por celda en `js/folio.js`, con consecutivos en `localStorage`. | La emite el servidor (apartado 1, fila 3). |
| Cuentas y catálogos de arranque | `js/datos-ficticios.js`; vehículos de prueba, con placas ficticias, en `assets/catalogos/catalogo-vehiculos.js`. | Hecho (D315): `assets/catalogos/catalogos-arranque.js` y `servidor/datos-arranque.js` escriben los datos de arranque del paquete. La lista real de vehículos (16, placa, modelo y tipo) está en `originales/vehiculos_reales_2026-09-26.csv`, fuera del repositorio: nunca se publica en el sitio. Las 79 especies de `assets/catalogos/catalogo-especies.js` ya son el catálogo real del SIA, con su paleta vegetal y su fruto comestible (se generan con `herramientas/generar_especies.py`). |
| Datos de demostración | `js/demostracion.js` (ids `demo-`). | La copia real no los lleva (`herramientas/preparar_produccion.py`, D315). |
| Reinicio de los datos de prueba | `SELLO_REINICIO` en `js/config.js` y `reiniciar()` en `js/almacen.js`: un teléfono con un sello anterior vuelve a empezar aunque tenga capturas (D190). | Retirar con `ES_FICTICIO`: con datos reales nunca se borra lo capturado, salvo una vez, después de la prueba en campo: el guion de vaciado cambia el sello del servidor (`srp.sello`) y cada teléfono borra lo de la prueba al conectarse (D345). |
| Espejo de campos | `js/espejo.js`. | La copia real no lo lleva (D315); las pruebas comprueban que la app abre sin él. |
| Claves de prueba en `localStorage` | `srp_secuencias_folio_prueba`, `srp_envios_prueba`, `srp_sin_senal_prueba`, `srp_demo_quitados`, `srp_sello_datos`. | Desaparecen con `ES_FICTICIO`. |

## 4. Qué debe entregar el SIA antes de operar

- Las tres capas son definitivas y **están verificadas contra las del SIA** (D251): alcaldías y UGA del SIA, y colonias del IECM 2022 (1,837), que son la unidad oficial de reporte. Las claves de las ocho celdas UGA con prefijo distinto a su alcaldía son correctas (D249). Una capa nueva se carga con `herramientas/generar_capas.py`.
- Mapa base de producción (D251): **CARTO para «Calles»** y **Esri, en su modalidad gratuita, para «Satélite»**; confirmar los términos de uso de cada uno. La clave de CARTO la guardará el servidor, en su configuración fuera del repositorio, y la app pedirá las teselas a través de él: nunca va en el código de la app ni en el repositorio. Ese paso falta en el servidor. **Desde la 1.0.7 el mapa en pantalla es de Google sin cuenta**, como lo puso el SIA en su 1.0.6 por decisión de la Secretaría del 01-12-2026 (D355): va contra los términos de Google y puede dejar de responder; las salidas son una llave de la Map Tiles API o volver a Esri (`SIN_CUENTA: null`), y lo de CARTO y Esri queda para entonces. El croquis del PDF sigue con Esri. El dominio de cada proveedor que llegue directo al teléfono se agrega a la política de seguridad de `index.html` y de `servidor-web/srp-cabeceras.conf`.
- Convenio o carta responsiva con cada institución externa antes de darle cuentas; el sistema no guarda su referencia (D188), vive en el expediente.
- Dónde viven las fotografías (archivo y disco) y su respaldo: viven fuera de la base y no entran a su respaldo. El espacio disponible alcanza para el piloto, no para la operación plena.
- Límites del servidor web: tamaño de subida y peticiones por minuto.
- El módulo y el esquema de plantación que ya existen en el SIA no se reutilizan: el SRP entra como proyecto nuevo, con su esquema, su ruta y su cuenta de servicio (03-10-2026), todos con el nombre `srp` (D249). Al SIA se le pide el esquema `srp`, una cuenta de servicio de permisos mínimos, el lugar en el servidor de aplicaciones y la ruta. El módulo de usuarios lo trae el SRP: no se pide al SIA.
- Preguntas al SIA para la construcción: si el SRP entra como módulo del backend central o como servicio aparte, y con qué convenciones; la versión de Node.js del servidor de aplicaciones; quién crea el esquema y la cuenta de servicio (el SIA con el guion que entrega el SRP, o el proyecto); cómo se instala una versión nueva y quién lo hace; si hay ambiente de pruebas separado.
- Ya no aplican: el aviso de privacidad, que se consultó con la Unidad de Transparencia y no se requiere (D249, D321). Falta su respuesta por escrito, como constancia para el SIA; y el proveedor institucional de identidad (el acceso es con cuentas propias, fila 28).
- Alcaldías, colonias del IECM 2022 y malla UGA se leen del esquema compartido `territorio` del SIA, con `territorio_lectura` (D277); el SRP sólo carga su capa propia de colonias prioritarias. Hay que confirmar que las capas de `territorio` son las mismas que lleva la app (preguntas en `docs/ALINEACION-SIA.md`, § 4). Las 1,817 unidades territoriales de `territorio` son otra capa y el SRP no la usa.
- Servidor web: los archivos de texto (HTML, JS, CSS) se entregan comprimidos con gzip o brotli. Sin compresión, la primera carga baja 7.27 MB en lugar de 1.97 MB (unos 1.80 MB en el teléfono) y tarda unas cuatro veces más en 4G (medido en la auditoría del 27-10-2026; D279). El presupuesto es de 2 MB comprimida (D339). `index.html` y `sw.js` van sin caché del navegador (`Cache-Control: no-cache`); lo demás lleva su marca `?v=` y puede guardarse mucho tiempo.
- Cabeceras de seguridad: las pone el servidor web del SIA para todo el dominio. El fragmento del SRP (`srp.conf`) no lleva `add_header` en sus ubicaciones ni `Strict-Transport-Security`, como pide el SIA. A la aplicación le conviene la política de `index.html` también como cabecera `Content-Security-Policy`, con `frame-ancestors 'none'` (una etiqueta `<meta>` no puede ponerla: es la que impide meter la app en un marco ajeno), `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer` y `Permissions-Policy` con ubicación y cámara sólo para el propio sitio.
- El orden de todo lo anterior, con responsables y criterios de salida, está en `docs/PLAN-TRASPASO-SIA.md`.

## 5. Decisiones abiertas

| Tema | Opciones | Recomendación |
|---|---|---|
| Fotografías | Espacio y respaldo del volumen donde vivan | Ampliación solicitada antes de la operación plena |
| Módulo de plantación actual del SIA, al final | Cuando el SRP opere: cargar su contenido como histórico (fila 16) o archivarlo. Hasta entonces conviven (D251) | — |
| Cuentas de las personas (fila 31) | Cada proyecto guarda las suyas (lo construido: `srp.usuarios` con contraseñas) o el SIA tiene una tabla común con un solo acceso, y el SRP guarda sólo el perfil | Preguntar al SIA. El módulo Usuarios ya está conectado a las cuentas propias (D312); si el SIA elige la tabla común, se cambia como dice la fila 31. Quién las opera ya está decidido: dos cuentas de Administración global de la Secretaría (D337) |
| Frutales (M343) | La marca ya está en el catálogo, «fruto comestible» (D252). Falta contar esos árboles en Supervisión y en los informes | Contarlos con el periodo y los filtros de siempre |

Ya decididas (D249 a D251): colonias del IECM 2022 y capas verificadas; mapa base con CARTO y Esri (desde la 1.0.7, en pantalla, Google sin cuenta: D355); doble conteo entre instituciones (fila 8), histórico cargado a nombre de la
Administración global (fila 16), prioridad congelada con el árbol y con la jornada (fila 19, D250), acceso con cuentas propias
y restablecimiento sólo por la Administración global (fila 28, D250). Repositorio: el nuevo y limpio, con el
mismo nombre, existe desde el 02-10-2026 (Bloque 148); su historial no trae archivos originales del SIA ni
placas reales, y el sitio conservó su dirección (D253).

## 6. Lista de verificación antes de entregar al SIA

Lo que hoy es de prueba y no debe llegar a producción. Los detalles están en el apartado 3.

Hecho en el paquete de la versión 1 (bloque 235, D315). El repositorio sigue siendo la versión de prueba; la
copia que se publica en el SIA la arma `herramientas/preparar_produccion.py`.

- [x] `ES_FICTICIO: false` en la copia real. Con eso desaparecen la banda «Datos ficticios de prueba»,
      «Entrar como usuario de prueba», el cambio de perfil, «Simular sin señal», «Restablecer datos de
      prueba» y «Campos que viajan a la base y no se ven en pantalla».
- [x] La entrada como usuario de prueba permite entrar sin contraseña: no existe con `ES_FICTICIO: false`.
      Sí puede conservarse en el ambiente de pruebas del SIA, con `ES_FICTICIO: true`.
- [x] Los datos de demostración (`js/demostracion.js`) y el espejo de campos (`js/espejo.js`): la copia real
      no los lleva, ni sus bloques de `index.html`: `preparar_produccion.py` los quita, con las herramientas de
      prueba (`js/herramientas-prueba.js`), y revisa que no quede ninguna de sus frases (M563).
- [x] **Vehículos:** los del catálogo de la app son ficticios y la copia real no los lleva. La lista real,
      que está en `originales/` y no se publica, va en el guion de datos de arranque del paquete.
- [x] Áreas, instituciones, programas y solicitantes de arranque: los reales, en
      `assets/catalogos/catalogos-arranque.js`, entran al servidor con el guion de datos de arranque. Las
      cuentas de prueba (`js/datos-ficticios.js`) no van: la copia real no las lleva.
- [x] El catálogo de especies sí es el real (79 especies: 76 de la paleta vegetal y 3 fuera de ella); no se sustituye.
- [x] Conectar el acceso con cuentas propias (correo y contraseña), la API de envío y la emisión de folios.
- [x] Ninguna cuenta con contraseña conocida: la primera la da el guion de la primera cuenta, con una
      temporal que se cambia al entrar; las demás, la Administración global desde Usuarios.
- [x] **Limpiar los comentarios del código** (pedido de Liber, 08-10-2026; hecho en el bloque 195, D275), antes de pasar al servidor y de
      entregar el código. Quedan sólo los que ayudan a un tercero a entender y mantener: qué hace, por qué así y
      qué cuidar. Fuera la historia del proyecto: números de decisión y de bloque («(D166)», «antes …», «Bloque
      188»), quién pidió qué («Liber pidió», «la prueba de campo pidió»), lo que se hizo antes y se quitó, y notas
      internas entre Liber y Claude. Esa historia ya vive en `docs/DECISIONES.md` y `docs/BITACORA.md`. Alcance:
      `js/`, `css/estilos.css`, `index.html`, `sw.js`, `servidor/` y `herramientas/`. Hoy hay unas 600 referencias
      a decisiones solamente en `js/`, `css/estilos.css` e `index.html`. Sin cambiar código, sólo comentarios; se
      verifica con la prueba completa y las auditorías, y comparando que el código sin comentarios quede igual.

## 7. Paquete de traspaso (al cerrar la Etapa 1)

Se hace en un solo bloque, cuando la Etapa 1 deje de cambiar, para no hacer trabajo doble:

1. `ESPECIFICACION.md` con sólo las reglas vigentes, ordenadas por módulo (captura, jornadas,
   reportes, permisos, datos, folio, sin señal, Fase 2), con identificadores estables y marcando
   qué implementa el servidor. Absorbe este archivo.
2. `docs/DECISIONES.md`, `docs/BITACORA.md` y `docs/MEJORAS.md` pasan a `docs/historial/` como archivo de auditoría.
3. `README.md` para el programador: cómo correr la app y las pruebas, qué es simulado (apartado 3) y
   la guía de integración con el servidor (apartados 1 y 2).
4. Comentarios del código en presente, sin números de decisión, mejora o bloque ni historia; se
   quedan las referencias a reglas de negocio (p. ej. R1–R8 del folio). Desde el bloque 114 los
   comentarios nuevos ya se escriben así.
5. Una prueba de auditoría que falle si queda en el código un número de decisión, de mejora o de
   bloque, o un «antes…».
6. Fuera del paquete lo que sólo sirvió al proceso de la Etapa 1 (herramientas y notas de sesión).
