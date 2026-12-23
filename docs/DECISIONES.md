# Decisiones del proyecto SRP

| # | Decisión | Motivo |
|---|---|---|
| D01 | Dos fases: Fase 1 local sin servidor; Fase 2 servidor, API y sincronización | Probar el flujo de campo antes de invertir en infraestructura |
| D02 | Cuatro perfiles: Registrador, Jefe de registradores, Administración global (SIA), Consulta | Definido por Liber, 21-09-2026. **Términos superados por D85**: hoy son Cabo, Coordinador, Administración global y Consulta (`CABO`, `COORDINADOR`, `ADMIN`, `VIEWER`); Consulta está definido en código y sin cuenta, por confirmar |
| D03 | Jefe edita registros de su equipo; en producción aparece en Fase 2 | Definido por Liber. **Léase Coordinador (D85)**: edita los de sus cabos, no elimina |
| D04 | Los cuatro perfiles se simulan desde Fase 1 | Definido por Liber: estructura lista antes de datos reales. Las cuentas de arranque son tres (Administración, Coordinador, Cabo) |
| D05 | Usuarios en tabla USUARIOS de la base (Fase 2); en Fase 1, almacén `usuarios` | Definido por Liber |
| D06 | Registrador se da de alta con nombre, apellidos, área y cargo-rol; queda fijo en el dispositivo | Cada dispositivo = un registrador. **Léase cabo (D85)**; la cuenta también lleva correo y coordinador |
| D07 | Editor de catálogos sólo para Administración global, en pestaña «Catálogos» | Definido por Liber |
| D08 | Un valor de catálogo con uso no se elimina: se desactiva | Auditoría completa; los registros conservan su valor |
| D09 | Catálogos iniciales: programas Reforestación Urbana y Centro Histórico; áreas Dirección de Infraestructura Verde y Coordinación del SIA | Definido por Liber |
| D10 | Toda alta, edición, eliminación, activación y desactivación queda en bitácora (quién, cuándo, perfil, campos) | Norma 7.7; definido por Liber |
| D11 | Eliminar un registro lo marca `eliminado`; no se borra | Norma 7.4: un solo camino de retiro, con constancia |
| D12 | Los registros guardan identificadores de especie, programa y registrador (hoy `cabo_id`, D85), no sus nombres | Fuente única: renombrar en catálogo actualiza todo. Sustituye el esquema previo que copiaba nombres |
| D13 | Bibliotecas incluidas localmente, no desde CDN | Funciona sin señal y al abrir con doble clic |
| D14 | Turf empaquetado sólo con punto-en-polígono (12 KB en lugar de 592 KB) | Rendimiento en teléfono modesto |
| D15 | En bordes entre polígonos gana el primero que contiene el punto | Precedencia declarada (Norma 6.6). [pendiente] revisar con capas reales |
| D16 | Cruce territorial en el navegador sólo para registro de campo | Si en Fase 2 se usa para turnar o validar, se hace en servidor (Norma 6.4) |
| D17 | Se retiran `enviado_en`, `id_servidor` y `comentarios` del esquema previo | Norma 4.7 y 1.8: sin uso en Fase 1; se agregan cuando exista el uso |
| D18 | Mapa: pan con dos dedos, acercar con +/−; alternativa de captura manual de coordenadas | Evita conflicto con el desplazamiento; Norma 6.10 |
| D19 | El filtro de periodo son atajos más listas de Año y Mes; el rango Desde/Hasta queda para casos finos | Definido por Liber: el sistema opera hasta 2030 y una fila de chips de mes sueltos deja de servir al acumularse los años. ~~Los atajos eran Este mes, Mes pasado y Este año~~: reducidos en D53 |
| D20 | Año/Mes y el rango Desde/Hasta no conviven: elegir uno limpia el otro | Dos criterios de fecha a la vez producen un resultado que nadie puede explicar |
| D21 | El mes sólo lista los meses con registros en el año elegido | Evita elegir un periodo vacío y dudar si el filtro falló |
| D22 | Al agregar en cualquier catálogo, la clave se sugiere a partir del nombre: sin acentos, mayúsculas, guion bajo; editable antes de guardar y fija después | Definido por Liber. La unión de datos se hace por clave (Norma 6.5), así que debe ser estable y legible |
| D23 | Si la clave sugerida ya existe, se propone con sufijo _2, _3 | Dos valores con la misma clave harían ambigua la unión |
| D24 | Las claves del catálogo real de especies se cargan tal cual; la generación automática aplica sólo a lo que se agregue después | Definido por Liber: su archivo ya trae claves propias |
| D25 | Escala de énfasis de tres niveles, única en toda la aplicación: guinda relleno para la acción principal, guinda de contorno para la alterna del mismo rango, gris subrayado para lo de apoyo (desplegar, salir, ampliar) | Señalado por Liber: «Registrar ubicación del punto» y «Capturar coordenadas a mano» eran las dos guindas y parecían lo mismo. El guinda queda reservado a los dos primeros niveles |
| D26 | Cerrar sesión y cambiar de usuario son texto clicable, sin caja | Definido por Liber. En el encabezado no hay acción principal que sostener, y dos cajas ahí pesaban más que el nombre al que acompañan |
| D27 | La insignia del perfil pierde el contorno guinda y pasa a fondo suave con texto gris | Se leía igual que un botón secundario, siendo una etiqueta que no se pulsa |
| D28 | El botón de ubicación cambia de acción a corrección: sin punto es guinda relleno; con punto puesto pasa a dorado y dice «Actualizar» | Definido por Liber. Es la misma señal de corregir que en el resto del sistema, y el color no va solo (Norma 8.4). ~~Con lápiz~~: sustituido por D48 |
| D29 | La fecha de plantación arranca sin valor y el programa sin preselección, aun cuando el catálogo tenga uno solo | Definido por Liber. Una fecha puesta de antemano se acepta sin mirarla, y la de captura rara vez es la de plantación |
| D30 | «Agregar registro nuevo» deja el formulario en blanco: ni especie, ni programa, ni fecha, ni fotografía, ni punto. Revierte a D-anterior, que conservaba programa, fecha y ubicación | Definido por Liber. Lo heredado se guarda sin que nadie lo note, y la coordenada del árbol anterior es el peor caso: se ve bien estando mal. Sólo sobrevive el encuadre del mapa, que no es un dato |
| D31 | Coordenadas, alcaldía y colonia salen del recuadro bajo el mapa y pasan a ser campos del formulario, de sólo lectura. Bajo el mapa queda únicamente el aviso de lo que ocurrió | Definido por Liber. Son datos del registro y se leen donde están los demás; el recuadro los presentaba como parte del mapa |
| D32 | Se retira el campo «Estás registrando como» y la nota del asterisco de la pantalla de registro | Definido por Liber: el encabezado ya dice quién tiene la sesión. Lo obligatorio pasa a anunciarse con el atributo `required`, además del asterisco |
| D33 | Cada registro guarda de dónde salió su coordenada (`punto_origen`: GPS, mapa, manual o ajustado) y, cuando vino del GPS, el margen de error del aparato (`gps_precision_m`) | Definido por Liber: la fotografía es opcional y la mayoría de los registros no la llevará, así que la coordenada carga con la prueba. Una tomada junto al árbol no vale lo mismo que una señalada desde una oficina, y ese dato sólo existe en el instante de la captura |
| D34 | La precisión se guarda si y sólo si el origen es `gps`; al mover el punto a mano se borra | Un margen de ±8 m junto a una coordenada que después se arrastró describiría algo que ya no existe. La auditoría comprueba la regla en cada corrida |
| D35 | El sistema llama a su cifra «árboles registrados», nunca «plantados», en pantalla y en el PDF, y el reporte lo dice expresamente | Definido por Liber: operativamente no se alcanzará a registrar todo lo que se plante, así que las dos cifras van a diferir. Nombrarlo protege a quien firme el documento |
| D36 | El PDF informa qué proporción de los registros se ubicó con GPS | Quien lee el reporte necesita saber de qué clase de coordenada se trata; una fila por punto abultaría la tabla, una cifra al pie se compara entre periodos |
| D37 | La fotografía es opcional y prioritaria sólo después del registro: si la imagen falla, el registro se conserva y la foto se adjunta después | Definido por Liber. En campo hay señal mala y batería baja; una imagen de 100 KB no puede tumbar un registro de 400 bytes |
| D38 | El SRP es la fuente del registro individual; el SIA construye encima el visor global, los tableros y la cifra pública, sobre una copia publicada, no sobre la base viva | Una consulta de análisis no puede competir con la captura en campo, que es lo que no puede fallar. Confirmado con la arquitectura del SIA: un esquema y una cuenta de servicio por módulo |
| D39 | El mapa de puntos de las pantallas de registros (cabo y coordinador) sí es del SRP; el mapa global es del SIA vía GeoServer | Los primeros son herramientas de trabajo sobre volúmenes pequeños; el global necesita agregación en servidor, y el SIA ya publica WMS/WFS/WMTS |
| D41 | Las capas de alcaldías y UGA del SIA sustituyen a las ficticias. Los originales se conservan intactos en `assets/fuentes/`; la aplicación carga versiones compactadas generadas por script, nunca editadas a mano | Definido por Liber al entregarlas. Conservar el original es la constancia de qué se recibió; generar por script hace reproducible la transformación y valida la entrega antes de aceptarla |
| D42 | El registro guarda `alcaldia_cve` (clave INEGI) además del nombre | La clave es la llave para unir con el esquema `territorio` del SIA (Norma 6.5); el nombre se guarda aparte para leerse sin cargar la capa, igual que `usuario_nombre` en la bitácora |
| D43 | Los defectos de la capa de alcaldías —cinco huecos, tres solapes— no se corrigen en el sistema: en un solape gana el primer polígono de la capa; en un hueco se guarda sin alcaldía, se avisa, y se conserva `capa_version` para rederivar | La capa es del SIA y se corrige ahí. Un árbol real plantado en un hueco no puede quedarse sin registrar por un defecto de la capa, y una regla fija garantiza que el mismo punto derive siempre lo mismo |
| D44 | El ámbito válido sigue siendo la caja de la ciudad, no la unión de las alcaldías | Con la unión, un punto en un hueco de la capa quedaría «fuera de la Ciudad de México» y no se podría guardar |
| D45 | `colonia` se guarda nula hasta que exista capa, y la pantalla lo dice como pendiente, no como falla | No hay capa de colonias. Mezclar una alcaldía real con una colonia ficticia haría pasar por real un dato inventado. ~~Superada~~ por D62: ya hay capa (de prueba) |
| D46 | `capa_version` guarda la versión de cada capa por separado (`alcaldias=…;uga=…`) | Las dos llegaron juntas hoy, pero no tienen por qué actualizarse juntas; con una sola versión no se sabría cuál cambió |
| D47 | El prefijo de la clave UGA no se usa como alcaldía del punto | En la frontera, la celda pertenece a una alcaldía y el punto a otra: 9 celdas tienen su centro en una alcaldía distinta de la de su prefijo. La alcaldía sale de su propia capa |
| D48 | El botón de ubicación lleva el icono de ubicación en sus dos estados; el estado de corrección se distingue por el color dorado y por el texto «Actualizar…» | Definido por Liber (sustituye la parte del lápiz de D28). El lápiz decía «editar» pero el botón no edita: vuelve a tomar la posición del GPS. El color sigue sin ir solo porque el texto cambia |
| D49 | Con «Capturar coordenadas a mano» desplegado, el botón de ubicación se oculta; reaparece al cerrarlo | Definido por Liber. Dos formas de fijar el punto a la vista al mismo tiempo confunden en campo; una regla CSS de respaldo (`:has`) lo oculta aunque falle el JS |
| D50 | Se reincorpora `comentarios` al registro de plantación: texto libre opcional, hasta 500 caracteres | Definido por Liber. **Modifica D17**, que lo retiró por no tener uso declarado (Norma 1.8); ahora lo tiene: observaciones del cabo sobre el sitio o el ejemplar. Sigue fuera del reporte PDF hasta la validación de reportes (ver pendientes) |
| D51 | En el selector de programa, «Reforestación Urbana» va primero y el resto en orden alfabético; sigue sin preselección | Definido por Liber: es el programa de casi toda la captura en campo. Se ordena por la clave `REFOR_URBANA`, no por el nombre, para que sobreviva a un cambio de redacción |
| D52 | La pestaña dice «Nuevo registro» y el formulario ya no repite el título; en edición el título sí se muestra («Editar registro») | Definido por Liber. En alta, pestaña y título decían lo mismo; en edición el contexto cambia respecto a la pestaña y hay que decirlo |
| D53 | Los atajos de periodo quedan en tres —Hoy, Este mes, Todos— y se agrega «Reiniciar filtros», que devuelve la vista a su estado de entrada: Hoy, sin año ni mes, sin rango y todos los cabos | Definido por Liber. «Mes pasado» y «Este año» se cubren con las listas de Año y Mes. «Todos» sólo quita el periodo y respeta el cabo elegido; Reiniciar lo devuelve todo, por eso son dos controles |
| D54 | Los tres datos del punto —Coordenadas, Alcaldía, Colonia— van en una sola fila de tres columnas en escritorio y tableta, y apilados en teléfono | Señalado por Liber: al ocultar «Cómo se obtuvo» (bloque 15) su celda vacía dejó un hueco junto a Coordenadas. El dato oculto sale de la rejilla; sigue anunciándose al lector de pantalla y guardándose |
| D40 | Espejo de campos al pie del formulario, sólo con datos de prueba: enseña los campos que llegan a la base sin tener lugar en la pantalla, más la entrada de bitácora que se escribiría. **Se elimina al cerrar la Etapa 1** (`js/espejo.js`, su sección en `index.html` y el bloque `.espejo` del CSS; nada más depende de él) | Definido por Liber, para llevar control visual mientras se afina la interfaz. No reconstruye el registro: lee el mismo objeto que escribe Guardar (`registroPrevisto()`), y su lista de campos es lo que queda al restar los visibles, así que un campo nuevo aparece solo. Lo que aún no existe —identificador, marcas de tiempo— se nombra como pendiente en vez de inventarse |

## Pendientes de decisión

- ~~Icono de la app instalada~~ Resuelto en D90: emblema del Programa de Reforestación Urbana en blanco sobre guinda
- ~~Tipografías sin señal~~ Resuelto en D87: Cabin y Roboto en `vendor/fuentes/` (woff2, ~110 KB)

- [resuelto, D253] **Los originales del SIA siguen en el historial de git del repositorio público.** Desde
  el bloque 102 (D164) ya no se publican ni se suben (`originales/`, fuera de git), pero quien
  revise commits anteriores en GitHub todavía puede descargarlos: capas en GeoJSON, Excel de
  especies, set de iconografía en .ai y metadatos. Opciones: (a) dejarlos así, si no preocupa que
  estén a la vista; (b) reescribir el historial con `git filter-repo` para quitar `assets/fuentes/`
  de todos los commits y subirlo con *force push*: es delicado, cambia los identificadores de todos
  los commits y obliga a volver a clonar cualquier otra copia del repositorio; (c) hacer privado el
  repositorio: con el plan gratuito de GitHub un repositorio privado no publica el sitio. Decide Liber. Anotado a petición suya,
  26-09-2026

- ~~Emisión del folio (Fase 2)~~ Resuelto en D292: el servidor da el folio al recibir el árbol, de una
  secuencia por celda, y el folio no cambia. Las capas quedaron verificadas contra las del SIA (D251) y las
  claves de las ocho celdas UGA son correctas (D249). Antes decía: no emitir un folio definitivo hasta que el
  SIA entregara la malla UGA corregida, alcaldías y colonias definitivas, y documentara que el prefijo UGA no
  indica territorio. Del análisis de Liber, sección 8
- [pendiente] **Bandeja de especies fuera de catálogo (Fase 2).** Con un responsable en el SIA que
  la cierre; sin ella el catálogo se degrada con variantes del mismo taxón (D68)
- ~~Validación de posible duplicado (Fase 2, servidor)~~ Resuelto en D298 y D299: el servidor compara con
  el árbol más cercano de otra jornada, de la misma especie, con la suma de las precisiones de D69, y la
  Administración global revisa la bandeja «Posibles duplicados»
- ~~Cola de envío al servidor (Fase 2)~~ Resuelto en D303 y corregido en D316: cada cambio espera en la
  cola del teléfono hasta que el servidor lo confirma. Antes decía: especificación acordada con Liber el
  22-09-2026 a partir de cómo lo resuelve KoboToolbox/Enketo: (1) cada registro guardado queda en
  cola con estado local `guardado` → `enviado` → `con error`; (2) mientras la app esté abierta y
  haya señal, un proceso en segundo plano intenta enviar la cola a intervalos y reintenta los
  fallidos; (3) botón «Enviar ahora» para forzar un intento entre automáticos; (4) nada se borra
  del dispositivo hasta que el servidor confirme la recepción; (5) la pastilla del encabezado
  (D83) pasa de «N guardados» a «N pendientes de enviar» y el bloque «Registros en este
  dispositivo» de Reportes muestra el estado de cada uno. No se adoptan de Kobo: el modal que
  exige OK en cada envío, la figura de borrador (aquí el registro está completo o no se guarda) ni
  esconder la cola en una barra lateral
- ~~Colonias en el teléfono (3 MB) o sólo en el servidor~~ Resuelto en D251, D255 y D277: las tres capas
  viajan con la aplicación, que deriva alcaldía, colonia y celda para verlas sin señal; el servidor vuelve a
  derivar con PostGIS sobre `territorio`, con las mismas capas, y su resultado manda. Antes decía: el SIA hace los cruces territoriales en PostGIS, no en el dispositivo (llamada del 22-09-2026). El diseño ya lo prevé: el teléfono deriva alcaldía, colonia y UGA para verlas en campo sin señal (provisional, con `capa_version`) y en Fase 2 el servidor rederiva con PostGIS y su resultado manda (S-08). Alcaldías (390 KB) y UGA (423 KB) se quedan en el teléfono; decidir si colonias (3 MB, IECM) se queda o se deriva sólo en el servidor y el cabo la ve al sincronizar. Lo que se pide al SIA: nombre de las tablas del esquema `territorio`, SRID, campos llave, versión y fecha de corte, y una exportación de esas mismas tablas (ST_AsGeoJSON o QGIS) para que teléfono y servidor crucen contra la misma geometría
- ~~Sustituir alcaldías y malla UGA por las definitivas~~ Hecho en el bloque 38 (D92)
- ~~Sustituir la capa de colonias~~ No hace falta: las colonias del IECM 2022 son la unidad oficial y definitiva (bloque 117, D180). Nota original: sustituir la capa de colonias (IECM 2022, de prueba) por la definitiva del SIA, con fuente, llave y fecha de corte, y volver a correr `pruebas/generar_capas.py`. Anotado por Liber, 22-09-2026
- ~~Las ocho claves UGA con prefijo distinto a su alcaldía siguen en la malla definitiva~~ Resuelto en
  D249: sus claves son correctas y se quedan así. Antes decía: (TLP-040, TLP-085, IZP-005, IZP-011, COY-054, MIH-001, MIH-002, IZC-021). No afectan al registro (la alcaldía sale de su capa), pero sí al folio: una de esas celdas daría `TLP-040-…` a un árbol de Milpa Alta. Confirmar con el SIA si se quedan así antes de emitir folios (condición 2 y 5 de la emisión)

- ~~Supervisión e informes por periodo~~ Decidido por Liber el 25-09-2026 y hecho en D157–D159. Antes decía: **Supervisión e informes por periodo (propuesta del 25-09-2026, pedido del área de
  plantación).** Pestaña «Supervisión» para coordinación y administración (cifras del periodo, «Qué
  atender», por cabo, por alcaldía con mapa, por especie y programa, calidad del dato) e informes
  semanal, mensual y por alcaldía en PDF, más la tabla en CSV. Límites: en la Etapa 1 cada teléfono
  ve sólo lo suyo (lo de otros cabos llega con el servidor) y el tablero institucional y la cifra
  pública siguen siendo del SIA (D38). Plan: bloque de indicadores (un solo cálculo), bloque de la
  pestaña y bloque de informes. Decisiones que faltan: 1) pestaña propia o dentro de Reportes;
  2) Fotografías dentro de Supervisión y, para administración, Catálogos y Usuarios al menú de la
  cuenta; 3) semana de lunes a domingo y mes calendario; 4) qué cuenta como plantado en el periodo
  (todos los activos, con las jornadas abiertas «en curso», o sólo las cerradas); 5) PDF y CSV o
  sólo PDF; 6) si el cabo ve su avance (una línea en Jornadas); 7) si la coordinación ve eliminados
  y editados por cabo; 8) formato que el área ya use para sus informes.

### Para resolver antes de montar en los servidores del SIA

- ~~El módulo de plantación que ya existe en el SIA~~ Resuelto en D249 y D251: el SRP entra como proyecto
  nuevo, con su esquema `srp`, y convive con el módulo anterior hasta operar; entonces el anterior se carga
  como histórico o se archiva. Las claves de especies son las del catálogo del SIA (D84)
- ~~Dónde viven las fotografías~~ Resuelto en D295: son archivos en el servidor de aplicaciones, fuera de la
  base y de lo publicado, como en los otros módulos del SIA, y `GET /fotos/uso` dice cuánto ocupan. Falta que
  el SIA diga la carpeta y su respaldo
- [pendiente] **Cuánto disco pedir a ADIP.** Depende de qué proporción suba foto: 10% son ~5 GB, 20% ~10 GB, 30% ~15 GB para la meta de 500 mil. ADIP autoriza con uso real medido, así que **el sistema debe reportar desde el primer mes cuántos registros llevan foto y cuánto pesan**, para que la solicitud sea una proyección con evidencia y no una estimación
- ~~Colonia o unidad territorial~~ Resuelto en D180 y D251: la unidad oficial son las 1,837 colonias del
  IECM 2022; las 1,817 unidades territoriales de `territorio` son otra capa y el SRP no la usa. Antes decía:
  ya llegaron alcaldías y UGA; falta la capa de colonias o de unidades territoriales. El esquema `territorio` del SIA tiene 1,817 unidades territoriales. Confirmar cuál es la unidad oficial de reporte y pedir esa capa; mientras, `colonia` se guarda nula (D45)
- ~~Fuente y fecha de corte de las dos capas recibidas~~ Anotadas en `herramientas/generar_capas.py` (origen,
  versión y fecha de corte de cada capa) y en `docs/PLAN-TRASPASO-SIA.md`, § 3. Antes decía: los atributos de alcaldías (`cvegeo`, `nomgeo`, `shape_area`, `region`) apuntan al Marco Geoestadístico del INEGI más campos propios; confirmar y anotar en `generar_capas.py`
- ~~Reportar al SIA los cinco huecos y tres solapes de la capa de alcaldías~~ Corregidos en la capa definitiva (D92). Antes decía: **Reportar al SIA los cinco huecos y tres solapes de la capa de alcaldías**, con sus coordenadas (en `BITACORA.md`, Bloque 15). El mayor hueco, de 1.2 ha, está cerca de 19.4838, -99.1499; el mayor solape, GAM–VCA, de 2.5 ha
- ~~Capas reales de colonias y malla UGA: origen, fecha de corte y área responsable~~ Resuelto: UGA en D92 y
  colonias en D180 y D251
- [pendiente] **Límites de nginx.** El servidor web tiene configurados límites de velocidad y de tamaño de subida. Con decenas de cuadrillas subiendo fotos a la vez se tocan; conocer el límite antes, no el primer día
- [pendiente] **HTTPS y geolocalización.** El navegador sólo entrega la posición del GPS en contexto seguro. Hacia el ciudadano hay HTTPS porque ADIP lo termina, pero una prueba por HTTP dentro de la red interna dejará el botón de ubicación sin responder, y parecerá un defecto del sistema
- [pendiente] **El sitio aún no se declara apto para difusión pública masiva.** Aclarar si montar el SRP ahí cuenta como difusión pública, dado que el personal de campo entra por el dominio público

### Para resolver en el diseño del programa

- ~~Qué cuenta como plantado~~ Decidido en D87: sólo el alta. El identificador (UUID y folio inmutable) admite un seguimiento posterior si en Fase 2 se decide
- ~~Cómo se evita el doble conteo~~ Resuelto en D249 y D298: el servidor acepta el registro y, si hay otro
  árbol cerca en otra jornada, lo pone en «Posibles duplicados» para que la Administración global decida
- ~~¿Una fotografía por árbol o por jornada?~~ Decidido en D87: por ejemplar, opcional. El contador de fotografías (D87) medirá el uso real para la solicitud a ADIP

- ~~Apellido materno obligatorio~~ Decidido en D87: opcional
- ~~¿Cada persona edita sus propios datos?~~ Decidido en D87: sólo Administración global
- ~~¿El Coordinador registra?~~ Decidido en D87: sí registra; no elimina
- ~~Perfil Consulta~~ Retirado en D87
- ~~`es_ficticio` en cierres y bitácora~~ Agregado en D87
- ~~Respaldo sin usuarios ni catálogos~~ Resuelto en D87: lleva las cinco tablas
- [pendiente] **Constancia de generación del parte.** Liber decidió (22-09-2026) **no** registrar cada generación del PDF en bitácora; queda sólo CREADO/EDITADO del cierre. Se reabre si en Fase 2 el parte se usa como evidencia formal
- ~~Aviso de privacidad en la pantalla de acceso~~ Resuelto: se consultó con la Unidad de Transparencia y no se requiere (D249, D321). Falta su respuesta por escrito, como constancia para el SIA
- ~~Comentarios en el parte PDF~~ Decidido en D164: sección «Comentarios por ejemplar» al final del reporte, sólo con los árboles que lo tienen
- ~~Doble conteo, capa oficial de colonias y mapa base para producción~~ Resueltos: el doble conteo en D298,
  las colonias y el mapa base en D251
- ~~Proveedor de mapa base para producción~~ Decidido en D251: CARTO para «Calles» y Esri para «Satélite».
  Mientras no se conecte CARTO, con su clave en el servidor, los dos son de Esri
- ~~Validación del catálogo de especies y su clasificación~~ Resuelto en D84: catálogo real del SIA con `tipo_distribucion` del SNIB
- ~~Formato de las claves del catálogo real de especies~~ Resuelto en D84: `ESP-0000`, consecutivo del SIA
- ~~Cuenta institucional para el repositorio~~ Resuelto: `SedemaOficina/SISTEMA-PLANTACION`
- ~~Aviso de privacidad: el sistema recaba nombre, área y cargo del personal (Norma 1.8)~~ Resuelto, como
  arriba (D249, D321)
- ~~Plegar los tres campos del punto~~ Decidido en D87: se dejan visibles
- ~~El campo «Comentarios» del registro en el reporte~~ Resuelto en D164 (ver arriba)

- ~~Clave de campo del ejemplar (`CIZ_366`)~~ **Descartada** por Liber en D87: no entra como atributo. Si en Fase 2 hace falta conciliar lo ya plantado, se reabre

- ~~Colonia en el parte~~ Resuelto en el bloque 21 (D62): sale del punto de cada registro

---

## Bloque 19 — El parte del día

- **D55. El reporte es el parte de un día, no de un periodo.** El botón sólo genera cuando el
  filtro está parado en una fecha: el atajo «Hoy», o un rango con la misma fecha en los dos
  extremos. Con mes, año o rango amplio queda apagado y la nota de al lado dice qué falta.
  *Por qué:* los datos que acompañan al parte —chófer, hora de finalización, observaciones— no
  valen para un mes, y son la mitad del documento. Así se escribe hoy en campo: un parte por
  jornada y por cuadrilla. *Qué se sacrifica:* ya no hay un PDF de «todo el mes»; los filtros de
  mes y año siguen sirviendo para mirar la lista en pantalla.

- **D56. Los datos de cierre se capturan al generar el reporte, no al empezar la jornada.** Se
  consideró un encabezado de jornada que se abriera al llegar al frente y lo descartó Liber: el
  chófer, la hora de finalización y las observaciones se saben al terminar. Pedirlos antes obliga
  a volver a abrirlos después. Todos los campos son **opcionales y de texto libre**, porque los
  partes varían de una cuadrilla a otra; los que quedan vacíos **no se imprimen**, para que el
  documento no parezca una plantilla a medio llenar. Lo capturado se guarda en el almacén
  `cierres`, con clave `fecha|cabo`: regenerar el parte de un día no obliga a volver a escribirlo.

- **D57. El encargado sale de la sesión.** A un cabo no se le pregunta: es él, y el campo se
  muestra como respuesta, no como pregunta. Quien ve a varias personas —coordinador o
  Administración— lo elige, y sólo entre **los cabos que tienen registros ese día**: ofrecer el
  padrón completo sería ofrecer a gente que no estuvo. Se guarda `encargado_id`, no el nombre: el
  nombre se lee de la cuenta, que es su fuente única.

- **D58. Lo que se calcula no se captura.** Los totales por especie, el total de ejemplares, el
  resumen por programa y la alcaldía del sitio salen de los registros. *Por qué:* el 21 de
  septiembre de 2026, un parte escrito a mano reportó «apertura de 13 cepas» junto a 112 árboles
  plantados; los folios listados eran 116 y los totales por especie sumaban 112. Un total que se
  teclea es un total que se puede equivocar, y el que sale mal es el que se reporta hacia arriba.

- **D59. La estructura de la base se comprueba al abrir.** `SRP.almacen.ALMACENES` declara los
  almacenes que el código da por existentes, y `abrir()` verifica que estén. Mientras toda la
  estructura viva en `MIGRACIONES[1]`, un dispositivo que ya abrió el sistema no vuelve a
  ejecutarla, y un almacén nuevo —como `cierres`— no aparecería solo: la pantalla fallaría al
  primer reporte sin decir por qué. Es el mismo problema que `SELLO_DATOS` resolvió para los
  datos, ahora para la estructura. *Sólo vale mientras los datos sean ficticios:* con el primer
  dato real, un almacén que falta pasa a ser una migración numerada (Norma 4.1), nunca un borrado.

## Bloque 20 — Ajustes al formulario de cierre

- **D60. El cierre se captura en el orden en que se lee el parte en papel.** El encargado va
  primero; luego sitio, actividades, personal participante, personal de apoyo (varias líneas,
  como el participante), observaciones, y al final la logística: chófer, modelo de vehículo,
  placa y hora de finalización. El vehículo se separa en modelo y placa porque son dos datos que
  se piden por separado; la hora se elige con el selector del teléfono, no se teclea, para que
  siempre salga con el mismo formato en el PDF. Definido por Liber. Un cierre guardado con el
  campo único `vehiculo` se muestra en «Modelo» al reabrirlo.
- **D61. El PDF se comparte sólo en dispositivos táctiles sin ratón; en escritorio se
  descarga.** El «compartir archivos» del navegador también existe en Windows (Chrome y Edge) y
  abría el panel de Compartir del sistema en lugar de guardar el reporte; el destino de Acrobat
  de ese panel recibía un archivo de longitud cero. El criterio es `(hover: none) and
  (pointer: coarse)`, no el ancho de pantalla: una laptop con pantalla táctil sigue descargando.

## Bloque 21 — Capa de colonias (de prueba)

- **D62. Colonias: fuera de zona urbana no hay colonia; en un solape gana la más pequeña; el
  nombre va como viene.** La capa del IECM 2022 no cubre el suelo de conservación (532 km²):
  un punto ahí se guarda con `colonia` nula y la pantalla dice «Sin colonia (fuera de zona
  urbana)», que no es un pendiente ni una falla. En los 215 solapes —una unidad habitacional
  dibujada encima del pueblo o colonia que la rodea— gana el polígono de menor área, que es la
  unidad más específica; regla declarada, no dejada al orden del archivo (Norma 6.6). El nombre
  se guarda como viene, en mayúsculas y con su tipo entre paréntesis (`SAN MIGUEL (BARR)`); sólo
  se quitan los espacios dobles, que son error de captura. La alcaldía sigue saliendo de su propia
  capa (D47): doce colonias tienen el interior en otra alcaldía que la que declaran. Se guarda
  también `colonia_cve` (`CVEUT`) como llave. Las tres reglas definidas por Liber. **La capa es
  de prueba** y se sustituye antes de liberar la etapa (ver pendientes).

## Bloque 22 — Registros legible y el espejo en tres lugares

- **D65. Cada renglón de Registros dice nombre común (científico) y alcaldía, colonia; el
  bloque de filtros va en una sola altura.** Las etiquetas Año, Mes, Cabo, Desde y Hasta van a
  la izquierda de su control, no encima: con etiqueta arriba los chips quedaban colgando por
  debajo de las listas y «Reiniciar» flotaba en medio. Señalado por Liber con capturas de
  escritorio y teléfono.
- **D66. El espejo de campos vive en los tres sitios donde algo se escribe a la base:** el
  formulario (registro previsto), el detalle de un registro (lo guardado, en Registros) y el
  cierre del parte (cierre previsto, en el diálogo de generar reporte). Un solo motor en
  `js/espejo.js`; cada espejo resta los campos visibles de su pantalla y muestra el resto con
  su nota. El del cierre lee `SRP.reportes.cierrePrevisto()`, que es el mismo objeto que escribe
  «Generar reporte» (la regla de D40): no puede desfasarse. Los tres se eliminan al cerrar la
  Etapa 1, como D40 lo establece; la lista de qué borrar está en la cabecera de `js/espejo.js`.
  Pedido por Liber.

## Bloque 23 — Folio: la estructura entra, la emisión espera

- **D67. Nomenclatura del folio: `AAA-000-00000`** (redacción vigente desde el bloque 54; sustituye
  a la de 22-09-2026, que llevaba además prefijo de sistema y año en 22 caracteres). Dos segmentos
  congelados al asignar, 13 caracteres fijos, patrón `/^[A-Z]{3}-\d{3}-\d{5}$/`:
  | Segmento | Formato | Origen |
  |---|---|---|
  | Celda UGA | `AAA-000` | Cruce punto-en-polígono contra la malla UGA vigente al alta |
  | Consecutivo | 5 dígitos | Tabla de secuencias por celda, servida por el servidor |
  Salen el prefijo de sistema y el año por redundantes con la base: el origen del registro y el
  ejercicio ya son campos y se consultan por ellos. La clave de especie sigue fuera del
  identificador y se conserva como atributo. `EXT-000` es la celda reservada para un punto fuera
  de la malla. Decisión del SIA acordada con Liber (23-09-2026); no se reabre.
- **D68. Reglas de operación adoptadas (R1–R10 del análisis).** R1: el registro nace con UUID y
  la pantalla dice PROVISIONAL hasta sincronizar. R2: nada definitivo —placa, rótulo, reporte—
  sale de un registro provisional; el PDF lo advierte. R3: el folio se asigna una sola vez, en el
  servidor, en una transacción. R4: el UUID es la clave de idempotencia. R5–R6 (ampliadas el 23-09-2026 al quitar el año del
  folio, que era la única señal visible de un reinicio): (a) el consecutivo corre por celda UGA en
  una tabla de secuencias PERPETUA y MONOTÓNICA; no se reinicia por ejercicio fiscal, por cambio
  de administración ni por versión del sistema; (b) nunca se calcula con MAX(folio)+1 ni con
  COUNT(registros)+1 sobre los registros vigentes: sólo se lee e incrementa la secuencia, de forma
  atómica, dentro de la transacción de asignación; (c) restricción UNIQUE en la columna `folio`;
  (d) los huecos en la serie son aceptables, la reutilización de un número no lo es; (e) techo de
  99 999 folios por celda sin reinicio. Regla de desbordamiento: al llegar la secuencia de una
  celda a 99 999, la asignación se detiene para esa celda con error explícito —el registro queda
  PROVISIONAL, nunca se recorta ni se reinicia el contador— y se resuelve por decisión expresa del
  SIA, que puede subdividir la celda en la malla o ampliar el ancho del consecutivo en una
  versión nueva del patrón que conviva con la anterior; los folios ya emitidos no cambian. R7: inmutable ante cualquier corrección. R8: al asignar se congelan folio, celda, versión
  de capas y coordenada (`folio_uga`, `folio_capa_version`, `folio_lat`, `folio_lng`); `uga` sigue
  siendo la vigente. R9: baja lógica, nunca física (ya era así). R10: el folio identifica al
  ejemplar, no al evento; el seguimiento cuelga del mismo folio. «Otra especie» pasa a ser un
  pendiente de catálogo: `especie_estatus = PENDIENTE_VALIDACION`. **En la Etapa 1 entra sólo la
  estructura**: los cinco campos del folio nacen nulos, `js/folio.js` guarda patrón, validación y
  etiqueta de campo, y la emisión se construye en Fase 2 cuando se cumpla el pendiente.
- **D69. El duplicado no se detecta por distancia fija.** El análisis proponía avisar cuando otro
  registro cae a menos de 5 m en 30 días. Con el GPS del teléfono —5–10 m a cielo abierto, 15–30
  entre edificios— y árboles plantados cada 3–8 m, cinco metros están por debajo del error del
  instrumento: en una jornada el aviso saltaría en casi todos los árboles (el vecino) y no saltaría
  en el duplicado real capturado con 15 m de error. Regla corregida, para el servidor: distancia
  menor que la incertidumbre combinada de ambos puntos (suma de sus `gps_precision_m`), con piso de
  5 m para puntos a mano o en el mapa. Lo que ningún umbral resuelve —dos cabos, dos teléfonos, un
  frente monoespecífico— se controla con el conteo del parte contra la meta y con la supervisión
  del coordinador. Se difiere íntegro a Fase 2; por ahora se guarda la precisión de cada punto,
  que es el insumo. Señalado por Liber; regla acordada.

## Bloque 24 — El parte de cualquier día

- **D70. El reporte es de un día, de cualquier día, y se puede volver a generar.** D55 dejaba el
  parte atado al chip «Hoy» o a un rango con Desde = Hasta; en la práctica sólo se sacaba el de
  hoy. Ahora un selector «Día del parte» junto al botón filtra la lista a la fecha elegida (ayer,
  la semana pasada) y habilita el reporte; el chip «Hoy» sigue siendo el atajo. Volver a generar
  el mismo día reabre el cierre con lo capturado —ya era así desde el bloque 19— y lo reescribe,
  con constancia en bitácora; la nota junto al botón lo dice. Definido por Liber.

## Bloque 25 — Sin señal: la app abre, y quien registra sabe qué hacer

- **D71. La aplicación abre sin señal y lo dice.** Un *service worker* (`sw.js`) guarda en el
  dispositivo todo lo que `index.html` pide con marca `?v=` —la lista sale del propio
  `index.html`, no de una escrita aparte— y lo sirve desde ahí. La versión llega en la dirección
  de registro (`sw.js?v=0.6.6`), la misma marca de siempre: una versión nueva es un worker nuevo,
  que llena su caché y borra la anterior al activarse; no hay dos mecanismos de versión. La
  página se pide primero a la red (3 s) y si no, a la caché: con señal se recibe la versión nueva,
  sin señal se abre la guardada. Mosaicos y tipografías siguen yendo a la red. Manifiesto para
  «Agregar a pantalla de inicio». El encabezado dice «Con conexión» o «Sin conexión · puede seguir
  registrando», con palabras, y Registros muestra cuántos registros guarda el dispositivo y qué
  hacer con ellos: en la Etapa 1, «no hay envío al servidor; genere el parte y compártalo; no
  borre los datos del navegador». Ese aviso es el sitio donde en Fase 2 irá «N pendientes de
  enviar» y el botón de sincronizar. Una pantalla «¿Qué hacer sin internet?» de cinco pasos lo
  dice en lenguaje de campo. Pedido por Liber.
- **D72. Respaldo del dispositivo, y se prueba restaurándolo.** «Guardar respaldo» produce un
  archivo con plantaciones, cierres y bitácora tal como están en la base —mismo esquema— y se
  entrega igual que el PDF (compartir en táctil, descargar en escritorio). Con cabos reales
  probando, el riesgo mayor no es la señal sino perder el teléfono o borrar el navegador, y hasta
  que exista el servidor este archivo es la única copia. Un respaldo que nunca se ha restaurado
  es una suposición (Norma 4.9): «Restaurar respaldo» existe en las herramientas de prueba, sólo
  agrega lo que no existe y nunca sobreescribe, y la prueba automatizada hace el viaje completo a
  un dispositivo limpio. En Fase 2 la restauración la hará el servidor a partir del mismo archivo.
  Incluido con el visto bueno de Liber.

## Bloque 26 — Tres ajustes del formulario en teléfono

- **D73. «Revisar y guardar» es verde, con el disco de guardar, más alto y de margen a margen en
  teléfono.** Verde porque en la escala de color del sistema es el color de guardar y confirmar
  (Norma 8.4: el color no va solo; lleva icono y palabra); el disco porque es el signo que todo el
  mundo lee como «guardar». Pedido por Liber.
- **D74. En la ficha «Revise antes de guardar», título y acciones quedan fijos arriba.** La ficha
  es larga (mapa, doce datos, foto) y «Guardar» al pie se perdía: había que desplazarse hasta el
  final para encontrarlo. La cabecera es pegajosa dentro del diálogo: Guardar y Corregir están
  siempre a la vista, y la lista se desplaza por debajo. Pedido por Liber.
- **D75. «Un periodo» abre el selector de fecha, y las fechas se encadenan.** Al tocar el atajo se
  abre el selector nativo de «Desde» (o queda el foco en él, si el navegador exige un gesto más
  reciente); al elegir Desde se abre «Hasta»; al elegir Hasta el periodo se aplica solo.
  «Aplicar» sigue ahí para corregir un extremo. Es el mismo criterio de avance automático del
  foco del formulario: al resolver un campo, el siguiente está listo. Señalado por Liber.

## Bloque 27 — Editar la especie desde la ficha

- **D76. Al volver al campo de especie con una elección vigente, la lista ofrece todo, y el texto
  queda seleccionado.** «Editar especie» desde la ficha llevaba al campo con «Ahuejote (Salix
  bonplandiana)» y el buscador filtraba con ese texto completo, que no coincide con ningún nombre
  por separado: sólo quedaba «Otra especie». Liber propuso arrancar en blanco; se prefiere
  conservar el texto seleccionado —se ve qué había y al teclear se reemplaza— y ofrecer la lista
  completa mientras la elección siga vigente; en cuanto se teclea, se filtra como siempre. El
  mismo defecto ocurría al volver a tocar el campo en el formulario, y queda resuelto por la
  misma vía.

## Bloque 28 — La ficha sin «Corregir»

- **D77. En la ficha «Revise antes de guardar» ya no hay botón «Corregir»: cada dato tiene su
  Editar.** Queda una × de «Cerrar sin guardar» en la cabecera (nivel de apoyo, con etiqueta
  accesible), porque la ficha necesita una salida que no sea guardar ni editar un campo, y en
  teléfono no hay tecla Esc. Señalado por Liber.

## Bloque 29 — La ficha bien apilada y Registros por bloques

- **D78. En la ficha de revisión el mapa va aislado en su propio contexto de apilamiento, el
  foco inicial es el título y el desplazamiento no se encadena.** En Safari las capas de Leaflet
  (z-index 200–600) se pintaban sobre la cabecera fija y tapaban «Guardar»; con `isolation:
  isolate` y `z-index: 0` en la caja del mapa, sus z-index no salen de ella. El foco inicial caía
  en la × —Enter cerraba—; ahora va al título. `overscroll-behavior: contain` evita que el gesto
  siga moviendo la página de atrás al llegar al final, y `100dvh` corrige la altura del diálogo con
  la barra del navegador de iOS. Señalado por Liber con captura.
- **D79. Registros se organiza en cuatro bloques con título, en el orden en que se usan:
  Filtrar; la lista; Parte del día; Registros en este dispositivo.** Antes filtros, lista,
  reporte, aviso y respaldo iban seguidos sin encabezados y se leían como una sola masa. Cada
  bloque va separado por un filete y con su `h2`; el aviso ya no repite «en este dispositivo»,
  que es el título. Señalado por Liber.

## Bloque 30 — La conexión se nota

- **D80. El estado de la conexión es una pastilla con icono, color y palabras, y tocarla abre
  la guía «¿Qué hacer sin internet?».** Verde con ondas: «Con conexión»; dorado con las ondas
  tachadas: «Sin conexión · puede seguir registrando». Dorado y no rojo porque no es un error. Vive
  en el encabezado de sesión, así que se ve en Nuevo registro y en Registros y nunca en el acceso.
  Pedido por Liber.

## Bloque 31 — Reportes aparte, sin saltos de foco, la cuenta a la vista

- **D81. «Reportes» es una pestaña propia.** Lleva el «Parte del día» (día y, para quien ve a
  varias personas, cabo; consulta propia de los registros del día) y el bloque «Registros en este
  dispositivo» con respaldo y guía sin internet. «Registros» queda sólo para filtrar, ver, editar
  y eliminar. Antes las dos cosas convivían en Registros (D79) y la pantalla mezclaba consulta con
  generación. `descripcionFiltro()` se retiró de registros.js por no tener uso. Propuesto por
  Liber, confirmado.
- **D82. Ningún formulario mueve el foco por su cuenta.** Se retira el avance automático de
  Nuevo registro (ubicación → especie → programa → fecha), el encadenado del filtro por periodo
  (Desde abría Hasta, Hasta aplicaba: D75 queda superada; «Un periodo» sólo muestra los campos y
  el rango entra con «Aplicar») y los saltos del alta de cuentas (perfil → coordinador, área →
  cargo). Desorientaba: la pantalla se desplazaba sola y en móvil se abrían selectores sin
  pedirlo. Se conservan los focos que la persona pide con su acción: «Editar» desde la ficha,
  «Agregar registro nuevo», el campo de «Otra especie» al elegirla, y los errores. Pedido por
  Liber.
- **D83. La pastilla de conexión lleva la cuenta de registros guardados** («Con conexión · 4
  guardados») en todas las pantallas, y el aviso «Registro guardado» dice que quedó en este
  dispositivo y cuántos van, sin pedir otro clic. Con D81 el bloque del dispositivo se fue a
  Reportes, a donde el cabo no va en campo; la pastilla sí se ve siempre. Tomado de la cola de
  envío de KoboToolbox, evaluada con Liber; lo que exige servidor queda en el pendiente «Cola de
  envío (Fase 2)».

## Bloque 32 — Catálogo real de especies

- **D84. El catálogo de especies es el del SIA, entra tal cual y su clave es la llave.** Liber
  entregó `CGO_ESPECIES_REFORESTACION_URBANA` (76 especies, 11 campos, verificadas contra
  EncicloVida/CONABIO el 22-09-2026), con las discrepancias resueltas en el propio archivo
  (*Cupressus* en lugar de *Hesperocyparis*, grafías corregidas, *Quercus rubra* sin registro en
  CONABIO). Se decide: (1) el Excel vive en `assets/fuentes/` y `pruebas/generar_especies.py`
  lo convierte en `assets/catalogo-especies.js`, que se siembra sin tocar; (2) `id` y `clave`
  son el `id_especie` (`ESP-0000`), única llave de enlace con las plantaciones, y las altas
  nuevas continúan el consecutivo sin escribirse a mano; (3) `nombre` es el nombre común (la
  etiqueta de campo) y el científico se muestra entre paréntesis; (4) `tipo_distribucion` con
  los cuatro valores del SNIB sustituye a Nativa/Introducida; (5) `genero` y `especie` se
  derivan del nombre científico al guardar, no se piden; (6) `otros_nombres_comunes` **se
  buscan** en el formulario y en Catálogos y la lista dice por cuál coincidió, porque un nombre
  puede señalar a varias especies y no debe resolver solo; (7) `formadecrecimiento`, `id_snib`,
  `id_enciclovida` y `nota_discrepancia` viajan con la especie y **no se copian al registro**:
  el registro guarda sólo `especie_id`, y el SIA obtiene lo demás por la clave; (8) las 76
  llevan `es_ficticio: false`, y el sello de datos sube para que los dispositivos de prueba
  vuelvan a sembrar. Supera el pendiente de validación del catálogo y el de formato de claves.
  Entregado por Liber, 22-09-2026.

## Bloque 33 — Inventario de tablas y diccionario de datos

- **D85. Terminología de perfiles.** Quien captura en campo es **cabo** y quien lo dirige,
  **coordinador**: son los términos del personal y sustituyen a «registrador» y «jefe de
  registradores» de D02–D06 y D12, que se conservan en la tabla como historia con la nota
  correspondiente. En código: `CABO`, `COORDINADOR`, `ADMIN` (Administración global) y `VIEWER`
  (Consulta, sin cuenta; ver pendiente). Definido por Liber (bloques anteriores); registrado aquí
  porque la tabla de decisiones seguía diciendo lo viejo.
- **D86. `esquema.json` es la fuente única del modelo de datos.** Tablas, campos (tipo, nulo,
  origen, dominio, pantalla, regla), dominios con su fuente en el código, relaciones, campos
  derivados, calculados, efímeros y condicionales, reglas de Fase 1 con el archivo donde viven
  y reglas de Fase 2. De él se genera `DICCIONARIO-DATOS.md` (`pruebas/generar_diccionario.py`),
  que incluye un borrador de tablas PostgreSQL para la Fase 2; **no se edita a mano**.
  `pruebas/auditoria.py` compara el esquema contra los almacenes reales (campos, llaves, índices),
  contra los dominios del código (`SRP.PERFILES`, `SRP.mapa.ORIGENES`, tipos de catálogo, lista
  de distribución, acciones y entidades de bitácora) y comprueba que el diccionario esté
  regenerado: un campo nuevo en el código sin su línea en el esquema hace fallar la auditoría.
  `MAPEO-CAMPOS.md` sigue como vista por pantalla y también se audita. Motivo: al pasar a la
  Fase 2 todo lo que se capturó, se derivó o se calculó debe estar en un solo lugar verificado,
  no repartido en el código y en la memoria de las iteraciones. Pedido por Liber, 22-09-2026.

## Bloque 34 — Decisiones del 22-09-2026 (Excel de pendientes)

- **D87. Diecisiete decisiones de Liber, tomadas en el Excel `SRP_decisiones_pendientes_2026-09-22`,
  y lo que se hizo con cada una.** Sistema, ejecutado en este bloque: (1) **se retira el perfil
  Consulta (`VIEWER`)**: quedan `CABO`, `COORDINADOR` y `ADMIN`; una cuenta con perfil desconocido
  ya no cae en Consulta sino en «Perfil no reconocido», sin permisos y con aviso; (2) **no** se
  registra en bitácora cada generación del parte (queda como pendiente reabrible); (3) **`es_ficticio`
  entra a `cierres` y `bitacora`**: la depuración de datos de prueba alcanza a las cinco tablas;
  (4) **el respaldo lleva las cinco tablas** y un resumen de fotografías; (5) **el Coordinador sí
  registra** y no elimina; (6) sólo Administración edita los datos de una cuenta; (7) apellido
  materno opcional; (8) **no** se agrega la clave de campo del ejemplar; (9) comentarios en el
  parte: sin decidir; (10) los tres campos del punto se quedan visibles; (11) **tipografías
  locales**: Liber entregó Cabin y Roboto; van en `vendor/fuentes/` como woff2 con subconjunto
  latino (~110 KB), sin Google Fonts, y el service worker las guarda en lista explícita porque el
  CSS las pide sin marca; (12) icono de la app: Liber entregó el set de iconografía del Manual de
  Identidad CDMX, que es para la interfaz; el icono de la app se compondrá con él (pendiente, bloque
  aparte); (13) **contador de fotografías**: «Registros en este dispositivo» dice cuántos llevan
  fotografía y cuánto pesan, y el respaldo lo lleva en `resumen`; (14) aviso de privacidad:
  pospuesto. Programa, registrado: (15) **fotografía por ejemplar, opcional**; (16) **sólo el alta
  cuenta como plantado**; (17) doble conteo, capa oficial de colonias y mapa base: sin decidir.
  Además, con el catálogo real de 76 especies, **la lista de especies ya no se corta en ocho**: al
  tocar el campo se ve completa con desplazamiento y al escribir filtra (Liber la creyó incompleta
  por ese tope). Sube el sello de datos.

## Bloque 35 — Iconografía institucional

- **D88. Los iconos de la interfaz salen del set de iconografía del Manual de Identidad Gráfica
  CDMX 2024-2030 cuando el set los tiene.** Liber entregó `ICONOS SET.ai` (300 iconos, trazo de 12
  pt sobre retícula de 48, vértices exteriores redondeados) y eligió: basura #1 (eliminar), cerrar
  #31, ubicación #12 (pin), cámara #62 (agregar fotografía) y ver #21. El archivo vive en
  `assets/fuentes/` y `pruebas/extraer_iconos.py` agrupa los trazados, los numera como en la hoja
  índice (`--indice` la regenera) y normaliza los elegidos a una caja de 24×24: lo que hay en
  `js/iconos.js` es reproducible. Palomita, lápiz, disco y señal no existen en el set y se
  conservan. El icono `ojo` pasa a llamarse `ver`. Decidido por Liber, 22-09-2026.

## Bloque 36 — Más iconos del set, logotipo del programa e icono de la app

- **D89. Iconos del set CDMX en acceso, cuenta, pestañas y acciones.** Elegidos por Liber:
  correo #53 y contraseña #63 (etiquetas del acceso), Entrar #11, cuenta con sesión #261,
  pestañas Nuevo registro #32, Registros #214 (árbol; el #183 era comida, corregido en el bloque 37), Reportes #50, Catálogos #48 y Usuarios #270
  (las cinco con icono para que la barra sea pareja; Liber marcó tres y las otras dos llevan la
  primera opción propuesta), «¿Qué hacer sin internet?» #24, buscar #4, agregar en catálogos
  #32, dar de alta #264 y avisos informativos #22 (aviso simulado, «Registros en este
  dispositivo»). Sin icono por decisión de Liber: cerrar sesión, generar reporte, guardar
  respaldo, reiniciar filtros, marca «usted»; la conexión sigue con las ondas. Los iconos se
  insertan al arrancar (`SRP.app.ponerIconos`, `SRP.ICONOS.poner`) para que el HTML no cargue
  trazados. Definido por Liber, 22-09-2026.
- **D90. El logotipo del Programa de Reforestación Urbana es el del encabezado y el del PDF, y
  su emblema es el icono de la app.** Liber entregó las seis versiones (color, blanco, calado;
  horizontal y vertical). Encabezado: versión color horizontal completa (Gobierno CDMX ·
  Secretaría del Medio Ambiente · Reforestación Urbana) en pantalla ancha, y en teléfono el
  recorte del emblema con el nombre del programa, porque el logotipo completo a 38 px de alto es
  ilegible. PDF: siempre la versión completa, cargada del mismo archivo (sale sin señal porque el
  service worker la guarda). Icono de la app: el emblema (árbol y pala) en blanco sobre guinda,
  esquinas redondeadas, en 192, 512, 512 enmascarable y apple-touch. Deja de usarse
  `assets/logo.js` (SEDEMA incrustado en base64): se movió a `_to_delete/` para que Liber lo
  borre. Los PNG originales viven en `assets/fuentes/logo-reforestacion-urbana/`. Pedido por
  Liber, 22-09-2026.

## Bloque 37 — Ventanas con cabecera fija

- **D91. Toda ventana con contenido lleva la cabecera fija de «Revise antes de guardar»:**
  título, × arriba a la derecha y la acción principal debajo, fijos mientras el cuerpo se
  desplaza. Detalle del registro (× y **Editar**, sólo si el perfil puede editar), Datos de cierre
  del día (× y **Generar reporte**; sin Cancelar), Agregar/Editar de catálogo y Dar de alta/Editar
  cuenta (× y **Guardar**; sin Cancelar), y «¿Qué hacer sin internet?» (sólo ×; sin Entendido).
  Una sola regla cierra todas: la clase `dialogo-cerrar`. Se quedan como están el aviso de
  «Registro guardado» y la confirmación de eliminar: son cortos y su decisión son sus dos botones.
  Además, la pestaña Registros cambia su icono al árbol #214. Pedido por Liber, 22-09-2026.

## Bloque 38 — Capas definitivas de alcaldías y malla UGA

- **D92. Entran las capas definitivas de alcaldías y UGA; colonias sigue de prueba.** Liber las
  entregó el 22-09-2026. Diagnóstico antes de cargar: **alcaldías** (INEGI, publicadas 14-AGO-2017;
  metadato del SIA del 01-ENE-2026, créditos INEGI/SEDEMA/CSIA): 16 polígonos válidos, **sin
  solapes ni huecos** —los tres solapes (mayor GAM–VCA, 2.5 ha) y cinco huecos (mayor 1.2 ha) de
  la entrega anterior quedaron corregidos—; el contorno de la ciudad cambia 0.16 km². El archivo
  viene como GeoJSON por renglones y ya no trae el prefijo de tres letras (`clv_mun`), que
  `generar_capas.py` toma de la clave INEGI. **Malla UGA**: 1,624 celdas, claves sin repetir, sin
  traslapes, cubre el 100 % de las alcaldías; **misma geometría que la anterior** (diferencia de
  redondeo, centroides a menos de 5 mm) y **las ocho claves con prefijo distinto a su alcaldía
  siguen igual**: no afecta al registro, sí al folio (pendiente). Los originales anteriores se
  movieron a `_to_delete/fuentes-anteriores/` para que Liber los borre; el metadato, el
  diccionario y el estilo SLD de alcaldías se guardan en `assets/fuentes/documentacion/`. Sube el
  sello de datos. Pedido por Liber, 22-09-2026.

## Bloque 39 — La cuenta en un menú

- **D93. El nombre, el perfil y las salidas de la cuenta van en un menú.** En el encabezado
  quedan el logotipo, la pastilla de conexión (siempre a la vista: es lo que el cabo necesita en
  campo) y un botón redondo con el icono de usuario. Al tocarlo aparecen el nombre, el perfil,
  «Cerrar sesión» y, sólo con datos de prueba, «Cambiar usuario (pruebas)», que desaparece con
  `ES_FICTICIO: false` como ya estaba previsto. El menú se cierra al tocar fuera o con Escape.
  En teléfono la pastilla dice «Con conexión · 4» (la palabra «guardados» se oculta para caber
  en una fila; la etiqueta accesible la dice completa). Antes el bloque ocupaba cuatro renglones.
  Pedido por Liber, 22-09-2026.

## Bloque 40 — Acciones de renglón en una tuerca

- **D94. Las acciones de cada renglón van en un menú que abre una tuerca.** En Registros,
  Catálogos y Usuarios, los botones Ver, Editar, Activar/Desactivar y Eliminar se sustituyen
  por una tuerca por renglón; al tocarla aparece un menú con las acciones que el perfil permite
  (las mismas reglas de antes: un coordinador no ve Eliminar, un valor o una cuenta con uso no
  ofrece Eliminar, nadie se desactiva a sí mismo). Eliminar va en rojo y con su icono. El menú
  se coloca junto a la tuerca sin que la tabla lo recorte, sigue a la tuerca al desplazar y se
  cierra al elegir, al tocar fuera o con Escape; se recorre con las flechas. El set CDMX no trae
  engrane suelto: se usa un contorno sencillo del mismo peso. Supera el renglón de botones de
  D72/D79 en la lista de registros. Pedido por Liber, 22-09-2026.

## Bloque 41 — Estilo único de atajos y filtros

- **D95. Atajos, filtros y buscadores siguen un solo estilo en toda la plataforma.** Se aplica
  la propuesta A de la maqueta aprobada por Liber. Los atajos (Hoy/Todos/Un periodo; Programas/
  Áreas/Especies) son botones de ancho igual con borde suave y esquinas de 10 px; el activo va
  en guinda suave con borde guinda, de modo que el único relleno guinda de cada vista es la
  acción principal («Aplicar», que pasa de secundario a primario, «Agregar», «Generar»). Los
  campos de filtro (listas, fechas y buscadores de Registros, Reportes, Catálogos y Usuarios,
  marcados con `.zona-filtros`) son cajas gris claro sin contorno fuerte, con etiqueta chica
  encima y, a la derecha, un cuadrito gris con la flecha o el calendario; los buscadores llevan
  dentro la lupa del set CDMX (antes iba en la etiqueta). Siguen siendo controles nativos: el
  teléfono abre su selector y el lector de pantalla los reconoce; en escritorio, tocar cualquier
  parte de la fecha abre el calendario. «Reiniciar filtros» sube al encabezado del grupo, en
  guinda a la derecha. «Hoy» muestra la fecha en un segundo renglón para caber en un tercio del
  teléfono y se sigue leyendo «Hoy, 22-SEP-2026». Los campos de los formularios de captura y de
  las ventanas conservan su contorno: ahí el límite visible del campo importa más que el
  parecido con la referencia. Pedido por Liber, 22-09-2026.

## Bloque 42 — Guardar a la mano, precisión del GPS y estados vacíos

- **D96. Tres ajustes para el trabajo en campo.** (1) «Revisar y guardar» va en una barra fija
  al pie de la pantalla mientras el formulario está a la vista; al llegar al final vuelve a su
  lugar. (2) Bajo el mapa, la precisión del GPS se muestra como insignia con punto de color y
  palabra: buena hasta ±10 m, aceptable hasta ±30 m (aconseja revisar el punto) y baja por
  encima (aconseja esperar y volver a ubicar o arrastrar el punto). Sobre el mapa se dibuja un
  círculo del tamaño del margen. Los umbrales viven en `CONFIG.MAPA`; son guía, no impiden
  guardar. Un punto a mano o ajustado no lleva insignia ni círculo, porque no tiene precisión.
  (3) Cuando la lista de registros queda vacía, el aviso trae el botón que resuelve: sin
  registros, «Registrar un árbol» (sólo a quien captura); sin registros de hoy, además «Ver
  todos»; con un filtro sin resultados, «Quitar filtros» (limpia periodo y cabo). Sustituye al
  texto «Toque «Todos»…». Elegidas por Liber de la lista de mejoras, 22-09-2026.
- **D97. Las salidas de la cuenta son texto.** En el menú de la cuenta, «Cambiar usuario
  (pruebas)» y «Cerrar sesión» son renglones de texto bajo un filete, como en la mayoría de los
  sistemas, en lugar de un botón con contorno y un enlace subrayado. Supera esa parte de D93.
  Pedido por Liber, 22-09-2026.

## Bloque 43 — Formulario revisado en iPhone

- **D98. Seis ajustes al formulario de Nuevo registro tras revisarlo en un iPhone.**
  (1) Al tocar Especie en teléfono, el campo sube al tope de la pantalla para que la lista no
  quede bajo el teclado; es un desplazamiento hasta lo que la persona tocó, no un salto de foco,
  así que D82 sigue en pie. (2) Los estados de «señalar» (hover) sólo existen con ratón: en
  iPhone un toque los dejaba pegados, la zona de foto quedaba rosa y la primera especie parecía
  elegida. Con foto cargada, la zona de carga se reduce a un renglón «Cambiar fotografía».
  (3) El foco de los campos de texto es un borde guinda de 2 px; el contorno azul queda para
  botones y enlaces. (4) Con hasta cuatro programas se eligen con botones de ancho igual, sin
  ninguno marcado de inicio (D29); la lista sigue siendo el dato y reaparece con más de cuatro.
  (5) Coordenadas, alcaldía y colonia van en una ficha compacta sin cajas de campo: renglones
  etiqueta-valor en teléfono, tres columnas en escritorio. (6) La fecha sigue arrancando vacía
  (D29) y lleva al lado un botón «Hoy» que la pone de un toque. Aprobadas por Liber, 22-09-2026.

## Bloque 44 — Ficha de revisión revisada en iPhone

- **D99. La ficha «Revise antes de guardar» sigue el orden del formulario y guarda desde el pie.**
  (1) Los datos van en el orden en que se capturan (Especie, Programa, Fecha, Alcaldía, Colonia,
  Coordenadas, Cómo se obtuvo, Cabo, Comentarios, Fotografía); Folio e Identificador bajan a un
  apartado final «Datos del sistema», en letra chica, porque no son algo que el cabo revise.
  (2) «Cómo se obtuvo» lleva la misma insignia de precisión que bajo el mapa y, si no es buena,
  pide revisar el punto con «Editar» en Coordenadas; es aviso, no impide guardar. (3) «Guardar»
  pasa de la cabecera a una barra fija al pie, verde y a todo el ancho, igual que «Revisar y
  guardar» en el formulario; la cabecera conserva el título y la ×. Sustituye a D74 en esta
  ficha. (4) Especie y «Especifique la especie» no pasan por el corrector ni por mayúsculas
  automáticas del teléfono, que subrayaban y podían cambiar los nombres científicos.
  Aprobadas por Liber, 22-09-2026.

## Bloque 45 — Lista de registros, filtros y tablas

- **D100. La lista y sus filtros se ajustan al teléfono, y las tablas se ordenan.**
  (1) Cada registro es una tarjeta: miniatura de la foto (o un árbol si no tiene), especie,
  lugar y fecha, con la tuerca arriba a la derecha; tocar la tarjeta abre el detalle. La lista
  ya no repite «PROVISIONAL» en cada registro: lo siguen diciendo el detalle, la ficha de
  revisión y el PDF, con lo que R1 (D68) se mantiene; el folio aparece en la tarjeta cuando
  exista. (2) Los filtros activos se ven como fichas con × (periodo y cabo). En teléfono el
  panel de filtros va plegado tras «Filtros (n)»; en escritorio sigue abierto. (3) Año/Mes y
  Desde/Hasta ya no se ven a la vez: con «Un periodo» abierto se ocultan Año y Mes. (4) El
  detalle sigue el orden del formulario, deja Folio e Identificador en «Datos del sistema» y
  pone «Editar» en la barra fija al pie, como la ficha de revisión (D99); muestra la insignia
  de precisión. (5) Al editar queda marcada la pestaña Registros. (6) Las tablas de Catálogos y
  Usuarios se ordenan tocando el encabezado (A-Z / Z-A, con aria-sort), el encabezado queda fijo
  al desplazar en escritorio y el estado lleva un punto de color junto a la palabra. (7) Todas
  las vistas miden lo mismo; en las de formulario y lectura el contenido conserva su línea
  corta, alineado a la izquierda. Aprobadas por Liber, 22-09-2026 (M05, M07, M10, M11, M30–M32,
  M34–M36).

## Bloque 46 — Avisos con «Deshacer», vista previa del parte y nombre del PDF

- **D101. Un solo aviso flotante y vista previa antes del PDF.** (1) Todos los avisos de la
  plataforma salen del mismo componente: arriba de la pantalla (para no tapar las barras fijas
  del pie), fondo oscuro neutro con filete e icono de éxito o alerta, texto, × para cerrarlo y,
  cuando la acción se puede revertir, «Deshacer». Dura 4.5 s, 7 s si es alerta y 8 s si trae
  «Deshacer». Se puede deshacer: eliminar un registro (vuelve con bitácora RESTAURADO),
  reiniciar filtros, quitar la foto del formulario y activar o desactivar un valor de catálogo o
  una cuenta. (2) El formulario de cierre ya no genera el PDF directo: su botón, al pie, dice
  «Ver vista previa» y abre una hoja con lo mismo que dirá el PDF (sitio, actividades, personal,
  ejemplares, totales, programa, observaciones y logística, sin los apartados vacíos). Desde ahí,
  «Generar PDF» o «Corregir datos de cierre», que vuelve al formulario con lo escrito.
  Elegidas por Liber, 22-09-2026 (M08, M09).
- **D102. El PDF se nombra con la palabra Reporte, quién responde y la fecha del parte.**
  Forma: `Reporte_<Nombre_Apellidos>_<AAAA-MM-DD>.pdf`, p. ej.
  `Reporte_Perengano_Gomez_Ejemplo_2026-09-22.pdf`. La persona es el encargado del cierre; si no
  lo hay, el cabo elegido en Reportes; si tampoco, quien genera. Sin acentos ni espacios para que
  ningún sistema de archivos ni app de mensajería lo altere. Sustituye a
  `Reporte_Plantacion_<fecha>.pdf`. Pedido por Liber, 22-09-2026.

## Bloque 47 — Parte del día: PDF más claro y ligero, cierre más ágil

- **D103. Ajustes al parte del día tras revisar un PDF real.** (1) En «Personal participante»
  el Encargado va primero y cada grupo lleva su subtítulo («Participantes», «Personal de apoyo»)
  con los nombres sangrados y con viñeta, uno por renglón; antes los de apoyo se leían como
  participantes. (2) En «Totales por especie» la cifra del Total y el encabezado «Ejemplares» se
  alinean a la derecha como las demás cifras. (3) El PDF se genera comprimido y el logotipo se
  incrusta en JPEG sobre blanco: el archivo pasa de ~800 KB a ~60 KB y se comparte sin problema
  por mensajería. (4) En Reportes, en teléfono, el cabo va a todo el ancho para que su nombre no
  se corte. (5) En el cierre, Chófer va solo; Modelo y Placa en una fila también en teléfono; la
  hora de finalización lleva un botón «Ahora». Elegidas por Liber, 22-09-2026 (M38, M39, M41–M43).

## Bloque 48 — Registros sin filtro de inicio, «reporte» en vez de «parte» y Reportes simplificado

- **D104. Ajustes pedidos por Liber tras usar la 0.6.27 en su iPhone.** (1) Registros abre con
  todos los registros, sin filtro, y con el panel de filtros abierto también en teléfono;
  «Filtros» lo pliega. «Reiniciar filtros» vuelve a Todos. Supera el inicio en «Hoy» (D64) y el
  panel plegado de inicio (D100). (2) Un solo atajo marcado a la vez: al abrir «Un periodo» se
  marca él y se desmarcan Hoy y Todos, aunque el rango entre hasta «Aplicar»; antes Todos seguía
  marcado y Un periodo llevaba contorno guinda, y parecían elegidos los dos. (3) Las fechas y la
  hora vacías muestran un texto guía («Seleccione en el calendario», «Elija la fecha», «Elija la
  hora»), porque el iPhone las deja en blanco y placeholder no aplica a esos controles. (4) En
  toda la interfaz, el PDF y los comentarios del código, «parte» pasa a «reporte» («Reporte del
  día», «Día del reporte», «Vista previa del reporte»). Los identificadores internos y las
  decisiones anteriores conservan su texto. (5) Se retira de Reportes el bloque «Registros en
  este dispositivo» (conteo, fotos y aviso). «Guardar respaldo» pasa al menú de la cuenta, porque
  es la única forma de sacar los datos del teléfono mientras no haya servidor; la guía de qué
  hacer sin internet sigue en la pastilla de conexión. 23-09-2026.

## Bloque 49 — Catálogos y Usuarios en teléfono

- **D105. Catálogos y Usuarios como tarjetas en teléfono y fichas de filtro sin duplicar.**
  (1) En teléfono cada especie, programa, área o usuario es una tarjeta compacta: nombre,
  científico (o correo), un renglón de resumen con el punto de estado (clave, distribución y uso;
  o perfil, área, coordinador y registros) y la tuerca arriba a la derecha. Tocar la tarjeta abre
  la edición. En computadora se conserva la tabla ordenable (D100). Antes cada fila medía 350–400
  px. (2) En las ventanas de catálogo y de usuario, «Guardar» pasa a la barra fija al pie, a todo
  el ancho, como en la ficha de revisión y el detalle (D99, D100). (3) Bajo el buscador, un
  contador: «76 especies», «4 de 76 especies», «3 usuarios». (4) La nota de que lo que tiene
  registros no se elimina se reduce a una línea. (5) Las fichas de filtros activos (D100) sólo se
  ven con el panel de filtros plegado: abierto, los atajos ya marcan lo mismo y la ficha «Hoy»
  se repetía. Elegidas por Liber, 23-09-2026 (M52–M56 y petición sobre la ficha «Hoy»).

## Bloque 50 — Modo sol (alto contraste)

- **D106. Modo sol para leer a pleno sol.** Interruptor «Modo sol (alto contraste)» en el menú
  de la cuenta. Al activarlo: texto negro, grises casi negros, bordes suaves a contornos
  visibles, campos de filtro blancos con borde de 2 px, atajos con borde de 2 px y el activo
  relleno de guinda con texto blanco, tarjetas con borde de 2 px y texto un punto más pesado.
  El guinda (8:1) y los colores de significado no cambian. Los textos guía (placeholder y campos
  vacíos) quedan en gris medio, sin negrita y en cursiva, para no confundirse con lo escrito. Se
  recuerda en el dispositivo; si el teléfono ya pide más contraste en sus ajustes de
  accesibilidad y la persona no ha elegido, arranca activado. Elegida por Liber (M12).

## Bloque 51 — Navegación abajo, estado de cuentas y forma de crecimiento

- **D107. Cinco ajustes elegidos por Liber de la lista pendiente.** (1) En teléfono (≤700 px)
  las secciones van en una barra fija abajo, al alcance del pulgar, con la sección activa marcada
  por un filete guinda arriba; la barra de «Revisar y guardar» sube para quedar encima de ella y
  respeta la zona segura del iPhone. En computadora siguen arriba. (2) Usuarios lleva atajos
  Activos / Inactivos / Todos (arranca en Todos) y el contador refleja el filtro. (3) La forma de
  crecimiento de una especie se elige con seis botones de opción múltiple (Árbol, Arbusto, Palma,
  Sufrútice, Liana, Hierba, tomados del catálogo real); se guarda igual que antes, como texto
  separado por comas, y una forma distinta que ya traiga el catálogo se conserva como botón.
  (4) Los campos del cierre del reporte son cajas grises como los filtros (clase
  `campos-grises`), con sus etiquetas normales. (5) La etiqueta «Fotografía» se alinea con las
  demás: el fieldset y su leyenda traían margen y relleno del navegador. 23-09-2026
  (M02, M57, M58, M40, M26).

## Bloque 52 — Crédito del mapa y autollenado de Safari

- **D108. Dos ajustes de la revisión en iPhone.** (1) En teléfono el crédito del mapa ocupa un
  renglón que termina en «…» y se despliega completo al tocarlo; sin la bandera del prefijo de
  Leaflet. La atribución de Esri se conserva íntegra, como exige el proveedor. (2) Para que Safari
  no ponga la llave, la tarjeta y la ubicación sobre el teclado en campos que no son de contacto:
  todos los formularios y campos fuera del acceso llevan `autocomplete="off"`, y mientras hay
  sesión el campo de contraseña sale de la página (vuelve al regresar al acceso, con su
  autollenado de contraseña). Safari decide al final; el efecto es reducirlo, no garantizarlo.
  Elegidas por Liber (M22, M23).

## Bloque 53 — Equilibrio en computadora

- **D109. Nuevo registro en dos columnas y Reportes centrado, sólo en computadora (≥1024 px).**
  Nuevo registro pone la ubicación (botón, captura a mano, mapa y ficha del punto) a la izquierda
  y los datos del árbol a la derecha; el mapa crece hasta 520 px de alto. Reportes centra su
  contenido y el reporte del día va como tarjeta. Resuelve la media pantalla vacía que dejó D100
  al igualar el ancho de las vistas. En teléfono y tableta no cambia nada. Elegida por Liber (M45).

## Bloque 55 — Folio simulado con datos de prueba

- **D110. Con datos de prueba, un servidor simulado emite el folio.** Para poder ver el folio en
  la lista, el detalle, la vista previa y el PDF antes de que exista el servidor, cuando
  `ES_FICTICIO` es verdadero y hay conexión, cada registro de prueba sin folio recibe el suyo al
  guardarse, al entrar a la app y al volver la señal. Se emite como lo hará el servidor real:
  una sola vez, con `AAA-000-00000` (D67), consecutivo leído e incrementado de una secuencia por
  celda que sólo avanza (R5–R6), y se congelan `folio_uga`, `folio_capa_version`, `folio_lat` y
  `folio_lng` (R8); la bitácora registra `FOLIO_ASIGNADO`. Sin conexión no se emite y el registro
  sigue PROVISIONAL, como pasará en campo. Límites, a propósito: la secuencia vive en el
  dispositivo (dos teléfonos de prueba pueden repetir número, que es lo que el servidor evitará)
  y el folio se muestra como «(simulado)» en el detalle; la vista previa y el PDF advierten
  «Folios SIMULADOS con datos de prueba: no valen para placas, rótulos ni oficios». Con
  `ES_FICTICIO` en falso nada de esto corre y D67–D68 rigen tal cual: folio nulo y PROVISIONAL
  hasta la Fase 2. Pedido por Liber, 23-09-2026.

## Bloque 56 — Envío al servidor simulado con datos de prueba

- **D111. Con datos de prueba se simula la cola de envío de la Fase 2.** Para ver en pruebas
  cómo funcionará el envío, con `ES_FICTICIO` cada registro nace «por enviar» y sale solo en
  cuanto hay señal: al guardar, al entrar, al volver la señal, al volver a la app y cada minuto
  mientras haya pendientes; «Enviar ahora» lo fuerza. El servidor simulado tarda 1.2 s, confirma
  la recepción y asigna el folio (D110). Si la señal se va a medio envío, nada se da por recibido.
  Una edición posterior vuelve a la cola y se reenvía sin cambiar el folio (R7). Estados:
  por enviar, cambios por enviar, recibido. Avisos: la pastilla del encabezado («Con conexión ·
  Al día», «Sin conexión · 3 por enviar», «Enviando 3…», en rojo con atraso); «Registro guardado»
  dice si se envió y a qué hora se confirmó o si quedó en el teléfono; una franja de atraso
  («Hoy es miércoles 23 de septiembre. Tiene 5 registros sin enviar desde el lunes 21…») cuando
  hay pendientes de días anteriores o, desde las 17:00, de hoy; la tarjeta lleva «Por enviar» y el
  detalle la fila «Envío»; la guía «¿Qué hacer sin internet?» muestra la cola y el último envío.
  El menú de cuenta trae «Simular sin señal (pruebas)» para probar sin modo avión. Límites, a
  propósito: nada sale del teléfono; lo «recibido» se anota en `localStorage` del dispositivo
  (`srp_envios_prueba`), no en la base, porque los dos campos de envío siguen pendientes para la
  Fase 2 (esquema, pendientes). Con `ES_FICTICIO` en falso nada de esto corre y la pantalla dice
  lo de D83. Pedido por Liber, 23-09-2026.

## Bloque 57 — Jornadas y el atajo «Un día»

- **D112. «Jornadas» es la cuarta sección: mapa y lista de lo registrado en un día de trabajo.**
  Al cierre, cabos y coordinadores necesitan comprobar que cada árbol plantado tenga su punto y
  corregir lo que salió mal. Una jornada es la fecha de plantación más el cabo, la misma llave
  del cierre del día; si ese día hubo dos sitios a más de 500 m, se muestran como dos tarjetas.
  La revisión tiene el mapa con los puntos numerados en el orden en que se registraron, la lista
  con el mismo número (tocar uno lo marca en ambos), la conciliación «Árboles plantados según la
  cuadrilla» contra los registrados (se guarda en el cierre como `arboles_plantados` y sale en el
  reporte), y avisos por punto: posible duplicado (misma especie a menos de 3 m), lejos del resto
  (a más de 150 m de la mediana de los demás) y precisión baja (peor que 30 m). «Está bien» marca
  el punto como revisado (`puntos_revisados` del cierre); «Eliminar» sólo aparece en duplicados;
  «Ver» y «Editar» vuelven a la misma jornada. «Registrar faltante» abre Nuevo registro con la
  fecha puesta; «Reporte de la jornada» abre Reportes en esa fecha. Va en la barra inferior del
  teléfono. Para que la llave coincida, un cabo guarda su cierre con su propio id (antes
  «fecha|TODOS»; se sigue leyendo). El sitio de la tarjeta sale del cierre o, si no, de la colonia
  más frecuente. Es un módulo aparte y no una vista de Registros por decisión de Liber, 23-09-2026.

- **D113. Atajo «Un día» en Registros y Jornadas.** Para ver una fecha concreta antes había que
  abrir «Un periodo» y repetirla en Desde y Hasta. «Un día» muestra una sola fecha y filtra en
  cuanto se elige, sin «Aplicar»; esconde año, mes y el rango mientras está activo. Los atajos
  quedan Hoy · Un día · Todos · Un periodo. Pedido por Liber, 23-09-2026.

## Bloque 58 — Vocabulario, iconos del menú y orden de secciones

- **D114. Los árboles se plantan, no se siembran; iconos en el menú de la cuenta; orden de las
  secciones.** (1) «Sembrar» se reserva a la agricultura: en pantalla, reporte y esquema se dice
  «plantar»; el campo del cierre pasa de `arboles_sembrados` a `arboles_plantados` (nunca llegó a
  producción) y la auditoría vigila que el término no vuelva. Cargar los datos de arranque se sigue
  llamando «sembrar» en `almacen.js`: no habla de árboles. (2) Cada opción del menú de la cuenta
  lleva icono: sol en «Modo sol», puerta en «Cerrar sesión» (los dos pedidos) y disco, señal
  tachada y usuario en las demás, por consistencia. (3) Las secciones van en este orden: Nuevo
  registro, Jornadas, Registros, Reportes (y Catálogos y Usuarios para administración). Pedido por
  Liber, 23-09-2026.

## Bloque 59 — Croquis de la jornada en el reporte y revisión de Jornadas en el teléfono

- **D115. El reporte lleva el croquis de la jornada.** Después de la tabla de ejemplares, una
  imagen con los puntos numerados en el mismo orden que la tabla, barra de escala y norte
  (`js/croquis.js`). Con conexión lleva de fondo la imagen de satélite del mismo proveedor del
  mapa (JPEG, 60–120 KB); sin conexión, si los mosaicos no llegan en 8 s o el servidor no permite
  copiarlos al lienzo, va sobre fondo liso (PNG de pocos KB) y el pie lo dice. Se arma una vez por
  conjunto de puntos y la reutilizan la vista previa y el PDF. La vista previa abre sin esperar
  la imagen y la coloca cuando está. [pendiente] Comprobar en el teléfono que los mosaicos de Esri
  permitan la copia (CORS); si no, el croquis saldrá siempre sin imagen y habrá que cambiar de
  proveedor o pasar por un servidor propio. Pedido por Liber (M64), 23-09-2026.

- **D116. Revisión de Jornadas con capturas del iPhone.** (1) El mapa de la jornada acepta zoom
  hasta 22 escalando la imagen (`ZOOM_JORNADA`): al 19, tope del proveedor, dos árboles a 3 m
  quedaban a 11 px y los pines se encimaban; el teléfono «rebotaba» al intentar acercar más.
  (2) Las acciones de cada punto siguen la Norma 8.4, color por significado y con icono: «Ver»
  con ojo, «Está bien» verde con palomita, «Eliminar» rojo con bote. (3) «Cancelar» y «Cancelar
  edición» van en rojo de contorno con tache (`.btn-cancelar`); el rojo relleno sigue reservado a
  eliminar. (4) El subtítulo de la jornada dice la fecha una sola vez. (5) El campo del conteo
  lleva `autocomplete="off"` para que Safari no ofrezca llave, tarjeta y ubicación. Pedido por
  Liber, 23-09-2026.

## Bloque 60 — La jornada es la unidad: varias en un día, un reporte por jornada

- **D117. Un cabo puede hacer varias jornadas en un día; cada una tiene su revisión, su
  conciliación y su reporte.** El área de plantación reporta días con dos o tres sitios
  (Parque de los Pericos en la mañana, Parque Hundido en la tarde). La jornada es fecha + cabo +
  número del día (1, 2, 3…, en el orden en que se empezaron a registrar). El reparto es
  automático: cada punto va a la jornada del día que tenga un punto a menos de
  `CONFIG.JORNADA.SEPARAR_M` (500 m); si ninguna, abre una nueva. Dos correcciones a mano desde la
  tuerca del punto, guardadas en el registro (`corte_jornada`: 'inicia' | 'continua') y en su
  historial: «Iniciar otra jornada aquí» y «Unir con la jornada anterior». Se descartó pedir al
  cabo que «abra» cada jornada con un botón: en campo se olvida y un olvido mezcla dos sitios sin
  que nadie lo note. La conciliación, los puntos revisados y el cierre son de la jornada: llave
  `fecha|cabo|n`, y el cierre guarda además `jornada_n` y `primer_registro_id` para reencontrarse
  si el número cambia (se eliminó una jornada anterior completa); lo guardado antes del bloque 60
  (`fecha|cabo`, `fecha|TODOS`) se lee para la jornada 1. Reportes: con el día y el cabo, el
  selector «Jornada» (sólo cuando hay más de una) y un PDF por jornada, con su sitio, sus
  ejemplares, su croquis y «Jornada 2 de 3» bajo la fecha; el archivo lleva `_J2`. Se retiró
  «Todos los cabos» del selector de Reportes porque un reporte de varios cabos ya no tiene
  sentido. La tarjeta de la jornada se llama como el sitio escrito en su cierre. Decidido por
  Liber: el reporte es por jornada, 23-09-2026.

## Bloque 61 — Galería de fotografías y cierre sin «Actividades»

- **D118. Sección «Fotografías» para coordinación y administración, con descarga; el cierre ya no
  pregunta «Actividades realizadas».** (1) Permiso `galeria` (COORDINADOR y ADMIN; el cabo ve sus
  fotografías en cada registro). La galería enseña las fotografías de los registros activos que
  alcanza quien entró, con los atajos Hoy · Un día · Todas y el filtro por cabo; una fotografía
  se abre grande con especie, fecha, cabo, lugar, folio y nombre de archivo, con «Descargar» y
  «Ver registro»; «Descargar todas» arma un ZIP con las filtradas. El ZIP se arma en la
  aplicación sin biblioteca, en modo «almacenar» (las JPEG no se comprimen más); los nombres son
  `Foto_<folio o identificador>_<fecha>_<especie>.jpg`. En teléfono se comparte con las apps del
  dispositivo y en computadora se descarga (D61). (2) La única actividad es plantar: el campo
  `actividades` sale del cierre, de la vista previa, del PDF y del esquema; un cierre anterior que
  lo traiga se ignora. Pedido por Liber, 23-09-2026.

## Bloque 62 — La jornada se declara antes de registrar

- **D119. La jornada se declara antes del primer árbol; supera a D117.** La gente trabaja por
  jornada de plantación, y el área pidió que se capture al inicio y una sola vez: nombre, fecha y
  comentarios. Sin una jornada abierta, «Nuevo registro» muestra «Iniciar jornada» en lugar del
  formulario; con una, el formulario lleva la franja de la jornada (nombre, fecha, cuántos árboles)
  con «Cambiar» (elegir otra abierta o iniciar otra) y «Cerrar jornada» (pasa a su revisión; se
  puede reabrir desde ahí o con «Registrar faltante»). Cada árbol nace con `jornada_id` y hereda
  la fecha de plantación: el campo deja de pedirse por árbol (decisión 1 de Liber). Nueva tabla
  `jornadas` (versión 2 de la base) que además absorbe lo que vivía en `cierres`: conteo, puntos
  revisados y datos de cierre del reporte; `cierres` se retira y «Sitio» sale del cierre porque
  lo da el nombre de la jornada (decisión 2). Los comentarios van al reporte como «Comentarios de
  la jornada» (decisión 3). El reparto automático de D117 se convierte en salvaguarda: un árbol a
  más de 500 m de los demás de la jornada abierta se pregunta antes de guardar; y la corrección
  manual pasa a «Mover a otra jornada» desde la tuerca del punto (decisión 4), que también ajusta
  la fecha. Al entrar con una jornada abierta de otro día se avisa. Los registros de prueba
  anteriores no llevan jornada: el sello de datos cambia y los dispositivos arrancan en blanco
  (decisión 5). Se descartó de nuevo pedir la jornada sin salvaguarda: la distancia sigue
  vigilando el olvido. Reportes: el selector «Jornada» lista las declaradas por nombre. En
  Fotografías y en el detalle del registro aparece el nombre de la jornada. Pedido por Liber
  (área de plantación), 23-09-2026.

## Bloque 63 — Inicio de jornada: bloqueo real, fecha con «Hoy», ubicación y programa en lista

- **D120. Cuatro ajustes al inicio de jornada tras la revisión de Liber.** (1) En computadora el
  formulario de registro asomaba bajo «Iniciar jornada»: la regla de dos columnas (D109) ponía
  `display: grid` y le ganaba al atributo `hidden`. Se corrige de raíz con `[hidden] { display:
  none !important }` (la única excepción a «sin !important» junto con reduced-motion) y, por si
  acaso, el botón de ubicación y el envío del formulario exigen jornada abierta y devuelven al
  panel si no la hay. (2) La fecha de la jornada arranca vacía, con el texto guía «Seleccione la
  fecha» y el botón «Hoy» a un toque, como el resto de las fechas (D29, D98). (3) Campo abierto
  «Ubicación de la jornada» (dirección, parque o referencia; opcional), guardado en
  `jornadas.ubicacion`; va en la franja y en el reporte bajo el nombre. (4) El programa se elige
  en la lista desplegable, ya no con botones (supera a D98 en ese punto): los programas crecen con
  el tiempo. De paso se retiró un bloque de estilos duplicado del envío (D111) que había quedado
  mal pegado. Pedido por Liber, 23-09-2026.

## Bloque 64 — Colores de la revisión de jornada

- **D121. Cerrar no es aprobar.** «Cerrar jornada» iba en verde y parecía una aprobación: pasa a
  guinda (acción de la casa) con candado, en la franja de Nuevo registro, en la revisión y en el
  diálogo de confirmación; «Reabrir jornada» va en dorado con lápiz (corregir). En cada punto,
  «Está bien» y «Eliminar» dejan de ser texto subrayado: botones pequeños de contorno, verde con
  palomita y rojo con bote (Norma 8.4), y en teléfono bajan a un segundo renglón para no aplastar
  la especie y el aviso. «Registrar faltante» y «Reporte de la jornada» llevan icono. El conteo
  de la conciliación ya no muestra un guion como texto guía, sino «Cantidad». De paso se corrigió
  que los iconos de la fila no se pintaban (la función de iconos se pasaba suelta y perdía `this`).
  Pedido por Liber, 23-09-2026.
- **D122. La jornada también se ubica.** En «Iniciar jornada», antes del campo de ubicación, un
  botón «Detectar ubicación de la jornada» toma la posición del teléfono y deriva alcaldía y
  colonia con las mismas capas que cada árbol (D47, D62); se muestran como datos de lectura y se
  guardan en la jornada (`lat`, `lng`, `gps_precision_m`, `alcaldia_cve`, `alcaldia`,
  `colonia_cve`, `colonia`). Es sólo de la jornada: no toca el mapa ni el punto de ningún árbol,
  y el campo «Ubicación de la jornada» (dirección o referencia escrita) se conserva y no se
  rellena solo. Sin tocar el botón, los siete campos quedan nulos. Alcaldía y colonia de la
  jornada van a la franja de Nuevo registro, a Jornadas (cuando aún no hay árboles) y al reporte,
  junto a la ubicación escrita. El botón sigue la regla del punto (D48): guinda sin detección,
  dorado «Detectar de nuevo» con ella. «Cambiar» pasa a «Cambiar de jornada». Pedido por Liber,
  23-09-2026.
- **D123. La ficha de revisión dice folio y distribución.** En «Revise antes de guardar» el Folio
  (PROVISIONAL hasta que el servidor lo asigne) sube de «Datos del sistema» a la lista, debajo de
  la Fotografía, porque es lo que la persona citará; en «Datos del sistema» queda sólo el
  identificador. La fila Especie añade el tipo de distribución del catálogo (Nativa, Endémica,
  Exótica, Exótica-Invasora) bajo el nombre común y el científico. Pedido por Liber, 23-09-2026.
- **D124. Sistema de botones sin el manual gráfico.** La auditoría de los 115 controles (23-09-2026)
  encontró 17 formas de botón y el origen de la confusión: el guinda (#9D2148) y el rojo (#B3261E)
  tienen 1.1:1 de contraste, así que mientras el guinda fuera el color de acción el rojo no podía
  significar nada, y cada parche (dorado oscurecido a café, contornos, subrayados) sumó formas.
  Liber pidió dejar el manual a un lado. Queda: cinco intenciones y tres pesos. Acento **pizarra**
  #2F4858 para avanzar (entrar, generar, descargar, cerrar jornada, agregar, aplicar); verde #1E7A46
  para comprometer (guardar con disco; iniciar jornada, confirmar y aprobar con palomita); rojo
  #C62828 para quitar (relleno sólo en la confirmación definitiva; contorno con tache para cancelar,
  con bote para eliminar en lista); ámbar (fondo #FFF4E0, borde #D98A1E, texto #8A4B00) para
  corregir (editar, reabrir, actualizar la ubicación, corregir el cierre); gris de contorno o texto
  para apoyo (Hoy, Ahora, Colocar punto, Ver, Cambiar de jornada, Ver mis registros, Mostrar más,
  volver con chevron). Pesos: 56 px cierra la pantalla, 48 normal, 40 en fila o franja. Un radio
  (8 px); los filtros son píldoras con el activo relleno del acento; la tuerca lleva borde; el
  tache de los diálogos va en círculo suave; los menús pintan Editar en ámbar y Eliminar y Cerrar
  sesión en rojo, y Desactivar/Activar llevan tache/palomita. Todo botón con color lleva icono
  («Agregar registro nuevo», «Generar reporte», «Ver vista previa», «Aplicar», «Colocar punto»,
  «Enviar ahora», «Corregir datos de cierre» lo recibieron). «Enviar ahora» pesa igual en la
  franja y en el diálogo. El guinda se conserva en encabezado, pie, títulos, tablas del reporte y
  marcadores del mapa: la app sigue siendo SEDEMA, pero el guinda deja de ser el color de los
  botones. Se conservan los nombres de clase (`btn-primario`, `btn-secundario`…) con su nuevo
  significado, para no tocar cada llamada; `--radio-pildora` es nuevo. Elegido por Liber entre
  pizarra, petróleo, verde bosque y guinda, 23-09-2026.
- **D125. «Cerrar jornada» siempre llega a la ficha.** Al cerrar desde la franja de Nuevo registro se
  va a Jornadas y se abre la ficha de esa jornada; si el filtro la dejaba fuera (estaba en «Hoy» y
  la jornada es de otro día, o en otro cabo), el filtro se ajusta a ella («Un día» con su fecha;
  cabo en «Todos»). Antes, en ese caso, se llegaba a la lista sin la jornada. Pedido por Liber,
  23-09-2026.
- **D126. La ficha de revisión enseña el folio que tocará y esconde el identificador.** Orden final
  de la ficha: …, Fotografía, Folio, Cabo. Con datos de prueba el Folio ya no dice PROVISIONAL sino
  el que recibirá al guardar («COY-049-00002 (simulado)»): la celda del punto y el consecutivo
  siguiente de la secuencia simulada, contando los registros de esa celda que aún esperan folio
  (`SRP.folio.previsto`); no incrementa la secuencia, la emisión sigue ocurriendo una sola vez al
  guardar y sincronizar (R3). Sin simulación (ES_FICTICIO en false) vuelve a decir PROVISIONAL,
  porque el folio real lo da el servidor. El bloque «Datos del sistema» con el identificador UUID
  y su nota se quitan de la ficha: es dato interno, no de quien registra; sigue en el detalle del
  registro y en el espejo. Pedido por Liber, 23-09-2026.
- **D127. «Registro guardado» responde qué quedó registrado.** El aviso va de lo que la persona
  reconoce a lo que el sistema confirma: especie (común en negritas, científico en cursiva), Folio
  (PROVISIONAL hasta que el envío simulado lo confirma; entonces se sustituye), Jornada · fecha,
  Lugar (alcaldía · colonia), Cómo se obtuvo con la misma insignia de precisión que la ficha, y al
  final el envío con su hora (verde con palomita) o la espera de señal (ámbar). Fuera el
  identificador UUID y la fecha suelta. Criterio propuesto y aprobado por Liber, 23-09-2026.
- **D128. Fichas y filtros de Jornadas.** Criterio de la ficha: identificar → cuándo → estado → dónde
  → cuánto → quién. Nombre en grande con la miniatura a la derecha (puntos pizarra; ámbar con
  aviso; rojo lejos del resto); «Hoy» o «Ayer» en negritas cuando aplica, el día con su fecha y la
  insignia «Jornada n de n» sólo si ese día hubo más de una; dos etiquetas de estado juntas y
  visibles: **Abierta** (verde relleno) o **Cerrada** (pizarra relleno con candado —no rojo, que
  en el sistema significa quitar/error y ya lo usa el descuadre de al lado—) más el resultado de
  la revisión con color; alcaldía · colonia (las detectadas al iniciar la jornada; si no, las de
  sus árboles) y en gris la ubicación escrita; cuatro cifras iguales: árboles, especies, por
  revisar, bien (= registros sin aviso pendiente), con los ceros atenuados; el cabo sólo para
  coordinador y administrador. El total dice «n jornadas · m árboles». Filtros: atajos **Todas ·
  Hoy · Un día · Un periodo** (Desde/Hasta con «Aplicar», como en Registros, D82) y **Año, Mes y
  Cabo** plegados en un acordeón «Más filtros» cuyo resumen dice lo elegido dentro; un día gana
  sobre año/mes y el rango limpia a los tres. Mockup aprobado por Liber, 23-09-2026.
- **D129. Registros con los mismos filtros que Jornadas.** Atajos en el orden Todos · Hoy · Un día
  · Un periodo, y Año, Mes y Cabo plegados en el acordeón «Más filtros», cuyo resumen dice lo
  elegido; se esconde si dentro no queda nada que elegir (con «Un día» o «Un periodo» abiertos y
  sin filtro por cabo). Se conserva la regla de D100: año/mes y Desde/Hasta nunca se ven a la
  vez. Fotografías no cambia: sus filtros son pocos. Decidido por Liber, 23-09-2026.
- **D130. Guardar en un toque.** Por árbol había nueve toques, tres de ellos de ceremonia (Revisar
  y guardar → Guardar → Agregar registro nuevo): en una jornada de cien árboles, trescientos toques
  y una ficha que ya nadie lee. Queda: un solo «Guardar»; la ficha «Revise antes de guardar» se
  abre sólo cuando hay algo que revisar —precisión que no es buena, especie fuera del catálogo,
  posible duplicado (< JORNADA.DUPLICADO_M de otro árbol de la jornada) o árbol lejos de la jornada
  (> JORNADA.SEPARAR_M, que sustituye la pregunta de D119)— o al editar, y lo dice arriba en un
  recuadro ámbar. La fotografía es opcional y nunca avisa (Liber). Al guardar desaparece el modal:
  el formulario queda en blanco y listo, con el foco en «Registrar ubicación», y arriba una franja
  verde dice «Guardado: especie · folio · lugar · envío» con «Corregir» (abre ese registro en
  edición) y «Ver»; el envío simulado actualiza la franja (D111). El programa pasa a la jornada:
  se elige al iniciarla (`jornadas.programa_id`, obligatorio), va en la franja y se hereda en el
  formulario, donde sigue pudiéndose cambiar por árbol; el dato del árbol sigue siendo
  `plantaciones.programa_id`. Encima del buscador de especies van las últimas tres de la jornada
  como atajos. Resultado: cinco toques por árbol (ubicación, especie, foto ×2, Guardar). Propuesto
  con números y aprobado por Liber, 23-09-2026.
- **D131. La meta se declara al iniciar; el reporte es de una jornada cerrada.** Quien inicia la
  jornada ya sabe cuántos árboles va a plantar: «Árboles que se van a plantar» (`meta_arboles`,
  obligatoria, 1–9999) sustituye al conteo de la cuadrilla que se capturaba en la revisión (D112);
  `arboles_plantados` deja de existir (las jornadas viejas se leen como meta). La revisión compara
  registrados contra la meta: abierta y por debajo es «En curso: n de m», no error; cerrada, falta
  o sobra en rojo; cuadra en verde. La ficha de Jornadas lleva las cifras meta · registrados
  (grandes) y por revisar · bien · especies, y «Abierta» con candado abierto. En Nuevo registro
  hay un solo panel «JORNADA ACTIVA» (nombre grande, fecha, lugar, programa, «n de meta árboles»,
  Cambiar/Cerrar) con el último árbol guardado dentro, y después el título «Nuevo árbol» (o
  «Editar árbol») separa el formulario: así siempre se ve en qué jornada se registra y el aviso de
  guardado no parece parte del formulario. El reporte es de una jornada cerrada: abierta todavía
  cambia; Reportes deshabilita el botón y lo dice, y la revisión sólo ofrece «Reporte de la
  jornada» cerrada. Pedido por Liber, 23-09-2026.
- **D132. La jornada se edita y, vacía, se elimina.** En la ficha de la jornada, «Editar jornada»
  (ámbar, lápiz) abre un diálogo con nombre, ubicación, programa, meta, fecha y comentarios; lo
  puede usar quien registra en ella o quien la alcanza (coordinador de ese cabo, administrador),
  esté abierta o cerrada y cumplida o no la meta; cada cambio va a la bitácora con sus campos, y
  si cambia la fecha sus árboles toman la fecha nueva (heredan, D119) y vuelven a la cola de envío.
  «Eliminar jornada» (rojo de contorno, bote) sólo aparece sin árboles: con árboles primero se
  mueven o se eliminan ellos. El programa deja de preguntarse por árbol: se hereda de la jornada,
  el campo queda oculto en Nuevo registro y sólo se ve al editar un registro, donde es dato del
  árbol. Propuesto en el análisis del 23-09-2026 (P1, P2) y aprobado por Liber; la observación del
  programa doble es suya, 24-09-2026.
- **D133. Cuatro salvaguardas de campo.** (1) Al cambiar de sección con un árbol a medias (punto,
  especie, foto o comentario, sin ser edición) se pregunta «¿Descartarlo y salir?» en rojo; antes
  se perdía en silencio. (2) «Cerrar jornada», desde la franja o desde la ficha, dice lo que queda
  pendiente —puntos por revisar y árboles por debajo o por encima de la meta— y deja cerrar de
  todos modos. (3) Cerrar, reabrir y editar una jornada lo puede hacer quien registra en ella o
  quien la alcanza (coordinador de ese cabo, administrador); reabrir una jornada ajena no la
  vuelve la activa de quien la reabre. (4) Con una jornada de otro día abierta, el aviso al entrar
  trae la acción «Cerrar «nombre»», y guardar en ella se confirma una vez por sesión («no es de
  hoy; el árbol quedará con esa fecha; cancele y toque Cambiar de jornada para iniciar la de
  hoy»). El aviso flotante deja bajar su acción a un renglón propio cuando el texto es largo.
  Propuesto en el análisis del 23-09-2026 (P3–P6) y aprobado por Liber, 24-09-2026.
- **D134. Reportes por jornada cerrada; la tarjeta dice su jornada.** Reportes deja de pedir «día →
  jornada → generar»: lista las jornadas cerradas al alcance, la más reciente arriba, con nombre,
  «Hoy/Ayer» y fecha, «Jornada n de m», árboles y especies, el cabo (coordinación) y, si ya tiene
  reporte, cuándo se generó; cada ficha lleva «Generar reporte» (pizarra) o «Volver a generar»
  (ámbar); una jornada sin árboles lo dice y no genera. Atajos Todas · Hoy · Un día y filtro por
  cabo para quien ve a varios; la nota cuenta las abiertas que aún no se pueden reportar. «Reporte
  de la jornada» desde Jornadas llega directo al cierre de esa jornada. La jornada guarda
  `reporte_en` al aceptar el cierre. En Registros cada tarjeta dice el nombre de la jornada antes
  de la alcaldía, para que la duda «¿en qué jornada quedó?» se resuelva sin abrir nada. Propuesto en
  el análisis del 23-09-2026 (P7, P8) y aprobado por Liber, 24-09-2026.
- **D135. Fotografías por jornada; saltos de página del PDF.** La galería añade la lista «Jornada»
  con las jornadas que tienen fotografías dentro del día y cabo elegidos (la más reciente arriba);
  elegir una deja sólo sus fotos, cada pie dice la jornada y el ZIP se llama con su nombre y su
  fecha; cambiar de día o de cabo limpia la jornada elegida. Los atajos quedan en el orden común
  Todas · Hoy · Un día (sin acordeón: aquí los filtros son pocos, D129). En el PDF, un bloque cabe
  si termina antes de alto − 19 (el pie va en alto − 16); antes se reservaban 24 mm más el aire
  del propio bloque y un apartado corto saltaba de página cuando sí cabía (M44). Propuesto en el
  análisis del 23-09-2026 (P9, P12) y aprobado por Liber, 24-09-2026.
- **D136. Notificaciones en tres tonos y espera visible.** El aviso flotante suma un tercer tono,
  «aviso» (filete azul claro, icono de información), para lo que informa sin ser confirmación ni
  error: «Jornada activa: X», reabierta para otro cabo, «Registre el árbol que falta», «No hay
  registros por enviar», datos de prueba actualizados. «Éxito» queda para lo que se guardó o se
  completó y «alerta» para bloqueos y fallas. La duración crece con el largo del texto (base 4.5 s,
  7 s en alerta, 8 s con «Deshacer», más 1 s por cada 40 caracteres) y se detiene mientras el
  puntero está encima. Lo que tarda se dice: «Guardar» pasa a «Guardando…» y se deshabilita desde
  el primer toque (un segundo toque ya no crea otro árbol); «Enviar ahora» dice «Enviando…»;
  «Descargar todas» dice «Armando…» y cede un cuadro antes de armar el ZIP para que el texto
  alcance a pintarse; al generar el PDF, un aviso «Generando reporte…» y la vista principal con
  aria-busy. Los botones vuelven a su texto e icono al terminar, pase lo que pase. Auditoría UX/UI
  del 24-09-2026, bloque 77, aprobada por Liber.
- **D137. El logotipo suma el SIA entre la Secretaría y Reforestación Urbana.** Orden: Gobierno
  CDMX · Secretaría del Medio Ambiente · SIA · Reforestación Urbana, en encabezado y PDF. Se arma
  con piezas oficiales, sin redibujar: el bloque del SIA sale del logotipo institucional horizontal
  a color (`SIA_LOGO-07.png`) a la escala del de Reforestación Urbana. En teléfono y tableta chica
  (hasta 767 px) va SIA · Reforestación Urbana, porque el completo quedaría ilegible. En el PDF el
  logotipo se fija por su alto (9.3 mm) para que sumar el SIA no encoja el resto. Complementa D90.
  Pedido por Liber, 24-09-2026.
- **D138. Pasos de la jornada y «Siguiente».** El flujo de una jornada se enseña como pasos:
  una tira de cuatro píldoras —Registrar · Cerrar · Revisar · Reporte— en el panel «Jornada
  activa» y en la ficha de la jornada, con el paso actual en acento y los hechos en verde con
  palomita. Registrar está hecho cuando hay árboles y, abierta, se alcanzó la meta; Cerrar, cuando
  está cerrada; Revisar, cerrada y sin puntos marcados; Reporte, con reporte generado. En la ficha,
  la barra fija del pie dice «Siguiente: …» y su botón principal lo hace (Registrar árboles, Cerrar
  jornada, Revisar puntos, Generar reporte); una acción aparece una sola vez: «Cerrar jornada» deja
  el encabezado cuando ya es lo que sigue y el reporte cede su lugar a «Revisar puntos» mientras
  haya marcados. Con todo hecho: «Jornada completa: reporte generado …» y «Volver a generar» en
  ámbar. Terminar un paso anuncia el siguiente: al cerrar (desde el panel o la ficha), al revisar el
  último punto y al generar el PDF («La jornada «X» quedó completa»), con el foco en el botón de lo
  que sigue; «Revisar puntos» lleva al primer pendiente con el foco en «Está bien». Con una fecha
  que no es hoy, el botón dice «Iniciar jornada del 22-SEP». La barra del pie se prefirió a una línea
  bajo la tira (como en la maqueta) porque queda siempre a la mano y evita repetir botones. De paso,
  los mapas quedan aislados (Leaflet dibujaba su atribución encima de la barra fija). Auditoría
  UX/UI del 24-09-2026, bloque 79 (plan: 78), aprobada por Liber.
- **D139. Confirmar sólo lo que no se deshace, y confirmar en viñetas.** La confirmación queda para
  lo irreversible —eliminar una jornada, una cuenta o un valor del catálogo, restablecer los datos
  de prueba, descartar un árbol sin guardar— y para decisiones cuyas consecuencias conviene ver
  antes: cerrar una jornada con pendientes y guardar en una jornada de otro día. Lo reversible se
  hace de una vez y el aviso dice qué se hizo y ofrece «Deshacer» (D101): eliminar un registro
  («Registro de Aile (folio) eliminado…», también desde la ficha de la jornada), desactivar un valor
  del catálogo y desactivar una cuenta. Antes pedían confirmar *y además* ofrecían deshacer: doble
  protección que gastaba la atención y restaba peso a las confirmaciones que sí importan. El
  diálogo pasa a ser estructurado: título con la acción, una pregunta, lo que implica en viñetas
  («Queda pendiente:», «Se pierde lo capturado:», «Qué pasa:») y una nota final; «No se puede
  deshacer» va en rojo con su icono sólo cuando es cierto. Restablecer dice cuánto se borra
  (registros, jornadas y, si los hay, los que no se han enviado); eliminar una cuenta o un valor
  recuerda la salida reversible (desactivar). El foco empieza en «Cancelar». La forma corta
  `confirmar(texto, boton, icono)` sigue sirviendo. Auditoría UX/UI del 24-09-2026, bloque 80,
  aprobada por Liber.
- **D140. Cada campo dice su error; ayuda, contador y «Hoy» donde hacen falta.** El resumen de
  errores de arriba se queda (con enlaces: sirve al lector de pantalla y en formularios largos),
  pero al llegar al campo, el campo mismo dice qué corregir: el mensaje va debajo, en rojo con
  icono, enlazado con aria-describedby, y se va en cuanto se corrige (al escribir, elegir, tocar
  «Hoy» o tomar la ubicación), sin esperar a volver a enviar. Una sola función para los seis
  formularios que validan (árbol, iniciar y editar jornada, cuentas, catálogo y acceso). Una línea
  de ayuda gris bajo «Árboles que se van a plantar» («Cuántos árboles trae la cuadrilla…») y bajo
  «Ubicación de la jornada» («Dirección, parque o referencia. La alcaldía y la colonia las da
  “Detectar ubicación”»), los dos campos que se prestaban a duda. Los campos con límite (nombre,
  ubicación, comentarios) muestran «420 / 500» al pasar del 80 % y avisan al llegar al tope, que
  antes cortaba en silencio. «Editar jornada» trae «Hoy» junto a la fecha y pone meta y fecha una
  bajo otra, como «Iniciar jornada». Auditoría UX/UI del 24-09-2026, bloque 81, aprobada por Liber.
- **D141. Una anatomía de tarjeta, secciones en la ficha, vacíos con salida y tres tamaños de
  icono.** Las tres tarjetas siguen el orden de Jornadas (D128): qué → cuándo y quién → fila de
  estado → dónde → cuánto → acción. Registros pone el folio y la marca de envío como etiquetas en
  el renglón de la fecha (compacta, D100) y el lugar con su icono; Reportes suma la etiqueta
  «Reporte generado…»/«Sin reporte todavía», el lugar y las cifras en el formato de Jornadas. La
  ficha de la jornada tiene subtítulos —Mapa, Conciliación, Puntos (N)— y, en teléfono, una barra
  fija arriba que salta a cada uno. Los cuatro listados muestran el vacío igual: icono, frase y la
  acción que saca de él (Ver todas, Iniciar una jornada, Ir a Jornadas, Registrar un árbol). Los
  iconos usan tres tamaños con nombre —chico 16, medio 20, grande 24— y cualquier número se lleva
  al escalón más cercano. «Cambiar de jornada» usa el icono de intercambio (el mapa queda para la
  sección) y las etiquetas de resultado llevan el icono de su tono (por revisar, completa,
  falta/sobra, en curso). Para que los botones de dos en dos no se partan en dos renglones desde
  360 px: «Registrar árbol», «Generar PDF», «Regenerar PDF» y «Cambiar» (con su nombre completo
  para el lector de pantalla), con menos aire a los lados. De paso se corrigió un resto de antes de
  D124: al pasar el puntero, el botón principal, la zona de la fotografía y la opción del combo se
  pintaban de guinda; ahora, del acento. Auditoría UX/UI del 24-09-2026, bloque 82, aprobada por
  Liber.
- **D142. Tablas que se leen solas, modo sol completo y atajos de teclado.** El encabezado fijo de
  las tablas en computadora ya existía (la tabla se desplaza dentro de su caja); se verificó y
  queda con prueba. La columna por la que está ordenada una tabla se distingue con fondo de acento
  y flecha en negritas (el lector de pantalla ya oía «Ordenado por…»). La cuenta sobre la tabla
  dice también cuántos están inactivos: «76 especies · 3 inactivas», «3 usuarios · 1 inactivo». El
  modo sol (D106) alcanza lo que llegó después: etiquetas de estado, cifras, pasos, avisos bajo el
  campo y la línea «Siguiente» llevan borde de 2 px y negritas. Atajos para capturar en
  computadora: Ctrl+Enter (⌘+Enter) guarda el árbol o confirma la ficha de revisión; con el
  buscador de especie vacío, 1, 2 y 3 eligen las recientes; Enter solo sigue sin guardar. La pista
  de los atajos sólo aparece con ratón y teclado. Hallazgo del bloque: «Guardar» esperaba al envío
  al servidor antes de volver (se quedaba en «Guardando…» mientras duraba, D136); ahora vuelve en
  cuanto el árbol queda en el teléfono y el envío corre aparte, como ya lo dice la franja. Con
  este bloque se cierra el plan de la auditoría UX/UI del 24-09-2026 (bloques 77 a 83).
- **D143. «Registrar jornada», con coordenadas a mano y «Dirección de la jornada».** A pedido de
  Liber, el panel que abre la jornada se llama «Registrar jornada» (el botón sigue diciendo
  «Iniciar jornada»: es la acción que la abre); la introducción dice que los árboles capturados en
  ella toman su programa y su fecha de plantación y pide anotar cuántos se programaron; se quita la
  línea «Los campos marcados con * son obligatorios» (el asterisco se explica solo). El nombre lleva
  una ayuda con ejemplos (Parque Los Pericos, Intervención en Calzada de Tlalpan). Bajo «Detectar
  ubicación de la jornada» está «Capturar coordenadas a mano», igual que en «Registrar árbol», para
  cuando el registro no se hace en el sitio o no hay señal: valida números y que el punto caiga en
  la Ciudad de México, y deriva alcaldía y colonia como el GPS. Si el GPS falla, ese desplegable se
  abre solo. La jornada guarda `punto_origen` (`gps` o `manual`); con punto a mano no hay precisión.
  «Ubicación de la jornada» pasa a «Dirección de la jornada», también en Editar jornada; el campo
  sigue siendo `ubicacion`. Esquema 2026-09-24. Pedido por Liber, 24-09-2026.
- **D144. Revisión de la ficha de la jornada en computadora.** Sobre una captura de Liber: la
  conciliación decía «hay 1 puntos» y «Quedan 1 punto por revisar»; ahora concuerda en número
  («hay 1 punto», «Queda 1 punto»). El mismo descuido se corrigió en el respaldo («1 registro»), en
  el aviso de una cuenta con registros, en el texto alternativo del croquis y en «Meta de la
  jornada: 1 árbol» del reporte. «Reabrir jornada» y «Editar jornada» salían de distinta altura
  (40 y 52 px) por un margen que «Reabrir» traía de cuando iba solo; se quitó. Y los dos llevaban el
  mismo lápiz ámbar, uno al lado del otro: «Reabrir» pasa al candado abierto, que es lo que hace, y
  el lápiz queda sólo para editar. Revisión pedida por Liber, 24-09-2026.
- **D145. Sistema de ancho en tableta y computadora; sin pista de atajos.** Liber notó que en
  computadora las pantallas se veían desordenadas después de quitar preguntas del formulario. Se
  revisaron las nueve vistas a 390, 820, 1366 y 1440 px. Causas: unas vistas se centraban y otras
  no (el panel de la jornada y «Nuevo árbol» centrados, el formulario pegado a la izquierda,
  Reportes centrado por D109); Jornadas, la ficha y Reportes ocupaban una columna de 44rem con media
  pantalla vacía; en el panel de la jornada activa «Jornada activa» quedaba a la izquierda de los
  datos (la regla de los párrafos le ganaba a la del rótulo) y «Cerrar jornada» se partía en dos
  renglones. Regla nueva, sólo de 601 px en adelante (el teléfono no cambia): 1) todas las vistas
  arrancan en el mismo borde izquierdo y nada se centra por su cuenta; 2) en computadora cada vista
  usa el ancho completo (78rem) y lo reparte: «Registrar jornada» en dos columnas (el lugar a la
  izquierda; programa, meta, fecha, comentarios y el botón a la derecha, como en «Nuevo árbol»), la
  ficha de la jornada con el mapa fijo a la izquierda y conciliación y puntos a la derecha, pasos y
  botones en un renglón y la barra del pie en un renglón; jornadas, registros y reportes en
  tarjetas de dos en dos; la entrada con sus dos tarjetas lado a lado; 3) los textos de ayuda
  conservan su línea corta (62 caracteres) y «Más filtros» mide lo que un formulario. El panel de
  la jornada activa usa rejilla desde 601 px: rótulo arriba, nombre y datos a la izquierda, botones
  a la derecha sin partirse, último guardado a todo lo ancho. «Guardar» ocupa su columna en
  computadora. Reemplaza el centrado de Reportes de D109. En el mapa de la ficha el encuadre deja
  más margen arriba a la izquierda: los botones de acercar tapaban el punto de la orilla (también
  en teléfono). A pedido de Liber se quita de la pantalla la pista «Atajo: Ctrl + Enter guarda…» y
  los números de las especies recientes, y con ellos el atajo 1-2-3 (sin pista era una tecla que
  elegía especie sin avisar); Ctrl+Enter sigue guardando y queda declarado sólo en
  `aria-keyshortcuts`. Pedido por Liber, 24-09-2026.
- **D146. Los pasos de la jornada, como indicador de avance.** Liber notó que «Registrar · Cerrar ·
  Revisar · Reporte» parecían fichas (chips): tenían la misma forma de píldora con borde que los
  filtros «Todas · Hoy · Un día», y el paso actual, relleno en acento, se veía igual que un filtro
  elegido; invitaban a tocarlos y no hacen nada. Se cambian por un indicador de avance como el de
  los formularios por pasos que él envió de referencia: un círculo por paso, unido al anterior por
  un tramo, con el nombre debajo. El actual va relleno en acento con su número y el nombre en
  negritas; el hecho, en verde con palomita, y el tramo que sale de él también en verde; el que
  falta, en blanco con borde gris y su número. El número lo pone la hoja de estilos, así el lector
  de pantalla oye «Registrar (hecho)» y no «1 Registrar». En el panel de la jornada activa los
  círculos miden 22 px y en la ficha 26 px; la tira no pasa de 30rem para que en computadora no se
  estire. El modo sol engruesa círculos y tramos. Se descartó dejar sólo texto («Paso 2 de 4:
  Cerrar»): pierde de un vistazo qué ya se hizo. Pedido por Liber, 24-09-2026.
- **D147. «Hoy» con el año en dos cifras.** En el teléfono el atajo «Hoy» mide un tercio de la
  pantalla y su fecha, «24-SEP-2026», se partía en dos renglones («24-SEP-» y «2026»). A pedido de
  Liber, el atajo dice «24-SEP-26». Sólo cambia ese atajo, en las cuatro vistas que lo tienen
  (Registros, Jornadas, Reportes y Fotografías), que ahora lo pintan desde un solo lugar
  (`SRP.util.pintarChipHoy`); la fecha no se parte y, en la fila de cuatro atajos de Registros y
  Jornadas, el chip cede relleno a los lados (6 px) para que quepa desde 320 px. Las demás fechas conservan el año completo: en la lista, el reporte
  y las fichas de filtro no falta espacio y el año completo evita dudas en documentos que se
  guardan. Pedido por Liber, 24-09-2026.
- **D148. «Regenerar reporte».** En Reportes, una jornada con reporte ofrecía «Volver a generar», que
  no dice qué se vuelve a generar, y en la ficha el mismo botón decía «Regenerar PDF»: dos nombres
  para una acción. A pedido de Liber, en Reportes dice «Regenerar reporte». En la barra de la ficha
  se queda «Regenerar PDF», que cabe junto a «Registrar árbol» desde 360 px (D141). Los dos dejan el
  lápiz, que desde D144 es sólo para editar, y llevan un icono nuevo de flecha en círculo
  (`regenerar`); siguen en ámbar porque rehacen algo ya hecho. Pedido por Liber, 24-09-2026.
- **D149. Lo capturado en el teléfono no se borra solo; ningún fallo se queda mudo.** Primer bloque
  del plan de la auditoría 360 del 24-09-2026 (hallazgos A1, A2, A8 y B3), condición para capturar
  árboles reales. 1) Antes, un `SELLO_DATOS` nuevo, un sello perdido (se guarda en localStorage) o
  una base de otra versión vaciaban los cinco almacenes sin preguntar; en la Etapa 1 el teléfono es
  la única copia. Ahora el sello sólo vuelve a cargar cuentas y catálogos de ejemplo cuando no hay
  nada capturado (árboles, jornadas o bitácora); si lo hay, se conserva todo. Una base a la que le
  falta un almacén, o de una versión posterior, se rehace conservando: se lee entera, se recrea y
  cada renglón vuelve a su almacén, con aviso («se conservó todo lo guardado: N árboles y M
  jornadas»). Un cambio en la forma de los datos viaja como migración numerada que traslada antes
  de retirar (la 2 retiró «cierres» sin trasladarlo). Se atienden `onblocked` y `onversionchange`
  (otra pestaña con otra versión). Con datos reales, una base de versión posterior pide recargar.
  2) Al guardar un árbol o iniciar una jornada se pide `navigator.storage.persist()`, para que el
  navegador no desaloje lo guardado por falta de espacio, y se avisa al 80 % de la cuota. La guía
  «¿Qué hacer sin internet?» dice ahora el estado del teléfono: si lo guardado está protegido, el
  espacio usado, si esta versión abre sin señal y el último respaldo; en iPhone desde Safari, pide
  agregar el SRP a la pantalla de inicio (Safari borra lo de los sitios no abiertos en 7 días) y lo
  sugiere una vez por sesión al guardar el primer árbol. Al cerrar una jornada, la confirmación
  recuerda el respaldo si el último no es de hoy. Cancelar «Compartir» ya no dice «Respaldo
  guardado»; la fecha del último respaldo se guarda en `srp_ultimo_respaldo`. 3) Las 19 acciones
  que escriben en el teléfono se declaran protegidas (`SRP.util.proteger`): si fallan, se dice qué
  no se pudo hacer y, si fue el espacio, qué hacer; el error sigue su camino para que quien llamó
  no continúe como si hubiera salido bien. «Guardar» decía «No se pudo guardar: .» con el espacio
  lleno. El PDF que falla ya no deja «Generando reporte…». Una red de seguridad avisa lo que falle
  fuera de esas acciones, sin silenciar la consola. 4) El service worker ya no muestra un 404 o un
  error del servidor en lugar de la app guardada, y la × de la franja «Guardado» dejó de lanzar un
  error. Quedan para bloques siguientes: guardar las fotos como Blob (ocupan un tercio más como
  texto) y el sello dentro de la base. Aprobado por Liber, 24-09-2026.
- **D150. Respaldo seguro.** Segundo bloque del plan de la auditoría 360 (hallazgos A3, A4, M1 y
  M10), condición para capturar árboles reales. 1) Lo tecleado ya se escapaba, pero los
  identificadores y la foto se pegaban sin escapar dentro de atributos HTML en unos 30 lugares: un
  respaldo alterado ejecutaba código en el teléfono de quien lo restauraba (comprobado en cuatro
  vectores). Ahora todo id que va en un atributo se escapa, los selectores usan `CSS.escape`, y una
  foto sólo se pinta si es una imagen en base64 (`SRP.util.fotoSegura`); la galería omite las que
  no lo son. La página declara una política de seguridad (CSP): sólo corre código del propio
  sitio, sin scripts ni manejadores en línea, con imágenes del sitio, de datos incrustados y del
  mapa base; y `referrer: no-referrer` para que el mapa no sepa desde qué sitio se pide. Si cambia
  el proveedor del mapa, su dominio se cambia también ahí. Los estilos sólo vienen de las hojas
  del sitio: el código los pone con `element.style`, que la política permite, y nunca escribe
  `style="…"` dentro de HTML. Mapa, croquis y PDF se comprobaron con la política puesta; las
  pruebas dejaron de usar `wait_for_function` de Playwright, que se compila con eval dentro de la
  página y la política lo bloquea. 2) Restaurar valida cada renglón contra
  el esquema: `pruebas/generar_diccionario.py` genera ahora también `js/esquema.js` (campos, tipos,
  nulos, dominios y referencias; la auditoría falla si no está regenerado) y `js/validar.js` revisa
  obligatorios, tipos, dominios, referencias, el ámbito del punto, la foto y que no se mezclen
  datos reales con de prueba; los campos no declarados se descartan y los identificadores sólo
  admiten letras, números, guion y guion bajo. Sólo entran árboles y jornadas del alcance de quien
  restaura; nunca cuentas, catálogos ni bitácora (la historia no se importa: cada registro
  restaurado deja su renglón RESTAURADO). Antes de escribir se enseña el resumen —cuántos entran,
  cuántos ya estaban y por qué no entra cada rechazado, nombrando el árbol por su folio y la
  referencia rota en palabras: «la especie no existe en este teléfono»— y se pide confirmación; todo entra en una
  sola transacción. Tope de 60 MB. Se agregó el dominio `estatus_jornada` y la relación
  `jornadas.programa_id` al esquema. 3) El respaldo lleva sólo el alcance de quien respalda: sus
  árboles y jornadas (también los eliminados), la bitácora de esos registros y de las cuentas sólo
  id y nombre; antes llevaba el padrón completo con correos, toda la bitácora y los registros de
  otras cuadrillas. Al guardarlo se avisa que contiene nombres, ubicaciones y fotos. 4) Apagar
  `ES_FICTICIO` ya apaga todo: mientras el proveedor de identidad siga «simulado», el acceso queda
  cerrado (antes cualquier contraseña servía); restaurar y restablecer ni siquiera se conectan. La
  pastilla dice «(simulado)» en pantallas anchas y en su etiqueta accesible, y la guía «servidor
  simulado». El README lleva la lista de verificación para salir a producción. Aprobado por Liber,
  24-09-2026.
- **D151. Integridad de los datos.** Tercer bloque del plan de la auditoría 360 (hallazgos A5, M8,
  M9 y las relaciones de M18), con las decisiones D1 y D2 de Liber. 1) El uso de un valor se cuenta
  en todas las tablas: `SRP.ref.usosDe(tabla)` lee las relaciones del esquema (`SRP.ESQUEMA`) y
  cuenta los renglones que nombran cada id, incluidos los árboles eliminados; la bitácora no cuenta,
  porque es la constancia. Catálogos y Cuentas lo usan para ofrecer «Eliminar» y para negarlo con
  el motivo en palabras («aparece en 2 árboles y 1 jornada»; «coordina a 1 cabo»); la columna Uso
  de Catálogos lo dice igual. Antes sólo se contaban árboles: se eliminaron un programa que usaban
  tres jornadas, un cabo con una jornada abierta y un coordinador con cabos asignados. 2) Una
  jornada sólo se elimina sin ningún árbol, ni eliminado: los eliminados se conservan como
  constancia y siguen apuntando a ella (antes, al deshacer la eliminación, el árbol quedaba en
  Registros y en ninguna jornada). La ficha no ofrece «Eliminar jornada» en ese caso y la función,
  si se llama, lo explica. 3) D2: el programa es de la jornada, como la fecha. Sus árboles lo toman
  siempre: al registrar, cuando cambia el de la jornada y al moverlos a otra; el formulario del
  árbol ya no tiene campo de programa (supera la parte de D130 y D132 que permitía cambiarlo por
  árbol): un árbol de otro programa va en otra jornada. Al editar la jornada, la fecha y el
  programa pasan a todos sus árboles —también a los eliminados— en la misma transacción que la
  jornada (`SRP.almacen.guardarJuntos`), con renglón en el historial de cada uno; el diálogo avisa
  que el programa se propaga, como ya avisaba con la fecha. Mover un árbol le da la fecha y el
  programa de su jornada nueva y quita su marca de revisado de la de origen, todo en una
  transacción, y sólo a jornadas del mismo cabo. Restaurar un árbol toma el renglón actual, no la
  copia de cuando se eliminó, y lo devuelve con los datos de su jornada; sin jornada no se
  restaura. Un árbol que entra por respaldo toma los de su jornada. 4) D1 y M9: la coordinación
  elimina jornadas vacías de su cuadrilla (`eliminarJornadaVacia` en `PERFILES`). Cada acción que
  escribe exige su permiso al empezar (`SRP.permisos.ACCIONES` y `exigir()`): registrar, editar,
  eliminar, restaurar y mover árboles; iniciar, editar, cerrar, reabrir, revisar y eliminar
  jornadas; el cierre del reporte; catálogos; cuentas; el ZIP de fotografías. Sin permiso, avisa
  y se detiene: un coordinador ya no elimina un registro ni un cabo desactiva un programa o la
  cuenta de administración llamando la función. Nadie se desactiva ni se elimina a sí mismo. Es
  la lista que impondrá el servidor en la Fase 2 (S-04). 5) Esquema: relaciones de
  `jornadas.programa_id` y `jornadas.puntos_revisados`; reglas R-J01 y R-J02; R-P03, R-A01, R-U04 y
  R-C03 al día; orígenes «Jornada» y «Dispositivo» declarados. Las pruebas corren una revisión de
  integridad sobre todo lo capturado (referencias, fecha y programa de la jornada, marcas de
  revisado), no sobre la base recién sembrada. 6) Las pruebas destaparon que el envío automático
  (cada minuto, al volver la señal) ponía su aviso encima del de «Deshacer» y se perdía la salida
  de lo recién eliminado: un aviso de fondo ya no tapa uno con acción (`secundario` en
  `SRP.util.anunciar`). En Usuarios, la tarjeta del cabo decía que «coordina» a su coordinador: ahora
  dice «coordinador: …», y la del coordinador, «coordina a N cabos». Las notas de Catálogos y
  Usuarios dicen la regla nueva. Aprobado por Liber, 24-09-2026.
- **D152. Territorio confiable.** Cuarto bloque del plan de la auditoría 360 (A6, A7, M3, M5, M6,
  M7 y B8). 1) El ámbito deja de ser la caja de la ciudad, que aceptaba Nezahualcóyotl, Naucalpan,
  Ecatepec o Huixquilucan (47 % de su superficie queda fuera) y hasta les daba celda UGA: ahora es
  la unión de las alcaldías con 100 m de margen (`MAPA.MARGEN_AMBITO_M`). Un punto dentro del
  margen toma la alcaldía más cercana y se avisa, en el árbol y en la jornada; más lejos se
  rechaza. La coordenada de la jornada por GPS también se revisa y se redondea a seis decimales.
  2) La aplicación no abre sin las tres capas y la biblioteca del cruce (`capasCompletas()`); el
  aviso ya no sugiere borrar los datos del sitio, donde viven los árboles, sino avisar a la
  coordinación. Sin alcaldía o sin las tres capas en `capa_version` no se emite folio: `EXT-000`
  queda sólo para un punto fuera de la malla dentro del margen. 3) Créditos del mapa tal como los
  declara cada servicio de Esri (Vantor en lugar de Maxar; HERE, Garmin y OpenStreetMap en vías y
  lugares), con «Powered by Esri», en todos los mapas —también la ficha de revisión y el detalle,
  que no tenían— y en el pie del croquis, partido en renglones. La licencia y el token de Esri
  siguen pendientes (D5). 4) `generar_capas.py` comprueba que cada geometría siga válida después
  de redondear y, si no, la ajusta a la misma rejilla con `shapely.set_precision` (nueve colonias
  inválidas); la auditoría lo revisa. «Sin colonia en la capa» sustituye a «Sin colonia (fuera de
  zona urbana)», que no era cierto en 31 km² urbanos, y «Sin alcaldía (territorio pendiente)» al
  rótulo del hueco. El detalle muestra la celda UGA y las capas con que se derivó el registro; el
  PDF, las capas. Si al editar cambia el territorio, la bitácora lo registra. 5) El GPS se escucha
  hasta 8 s y se queda con la mejor lectura; se detiene al llegar a precisión buena, al revisar o
  guardar, o si la persona pone el punto a mano; una falla pasajera no lo detiene. Tocar el mapa
  por debajo de zoom 17 primero acerca y luego coloca. El aviso de posible duplicado pasa de 3 a
  5 m. Las coordenadas se leen con cinco decimales (se guardan seis). Nuevo campo
  `plantaciones.uga_borde_m`, la distancia al borde de la celda: si es menor que la precisión del
  GPS, la ficha y el detalle dicen «celda incierta». 6) El folio se documenta con prefijo de celda,
  no de alcaldía, y el reporte marca «(simulado)» en cada renglón. 7) El aviso de imagen caída va
  en su propio renglón y ya no tapa la insignia de precisión. Pendiente para las capas
  definitivas: colonias recortadas a las alcaldías (en el 1.25 % del territorio la colonia es de
  otra demarcación). Aprobado por Liber, 24-09-2026.
- **D153. Orden del código y los textos, primera parte.** Quinto bloque del plan de la auditoría
  360 (M11, M12, M14, M16, M20, B1, B2 y B5). La segunda parte —hoja de estilos conforme a su norma
  (M13) y código repetido (M15)— queda como bloque aparte, con capturas de antes y después.
  1) El espejo de campos ya no es condición para arrancar: la llamada de `app.js` va protegida, la
  revisión de arranque no lo exige y sus instrucciones de retiro dicen lo cierto (dos bloques en
  el HTML, el archivo, sus estilos y nueve llamadas, todas protegidas). Las pruebas abren la app
  sin él, registran un árbol, ven su detalle y llegan a la vista previa del reporte. 2) La × de la
  franja «Guardado» tiene clase propia (`franja-cerrar`), con el mismo aspecto que la de los
  diálogos. 3) Un nombre por acción: «Registrar árbol» (antes también «Registrar un árbol» y
  «Registrar faltante»), «Ver detalle» (antes también «Ver registro»), «Quitar filtros» (antes
  también «Reiniciar filtros») y «Datos de cierre de la jornada»; el PDF habla de «esta jornada»,
  no de «esta fecha». Se conservan «Ver» en las filas de puntos y la franja, y «Generar PDF» y
  «Regenerar PDF» en la barra de la jornada, por espacio (D141, D148). La auditoría revisa que las
  etiquetas retiradas no vuelvan. 4) En el código la jornada guardada deja de llamarse «cierre»
  (`guardada`, `jornadaGuardada()`, `guardarEnJornada()`); el aviso dice «dirección» y no
  «ubicación»; los iconos se piden por nombre (chico, medio, grande). 5) Accesibilidad: Nuevo
  registro tiene su título de primer nivel, oculto a la vista y legible por el lector de pantalla;
  la banda de datos ficticios va dentro del encabezado; el crédito del mapa pasa a texto oscuro
  subrayado sobre fondo casi opaco (el azul de Leaflet daba 2.55:1). 6) Base del teléfono en la
  versión 3: índice de árboles por jornada, que ahora usan la jornada activa, la ficha y la edición
  de la jornada, y fuera los cinco índices que nada consultaba; subir de la 2 a la 3 conserva todo.
  7) Código sin uso fuera: `jornadasDe()`, el icono «ayuda», el botón «Hoy» de la fecha oculta del
  árbol. 8) README con el flujo vigente (Registrar jornada → Nuevo árbol → Jornadas → Reportes y
  Fotografías), el reporte por jornada y el mapa al día; comentarios corregidos (la franja
  «Guardado» en lugar del diálogo, la meta al iniciar, el respaldo del alcance, la fecha y el
  programa de la jornada). Aprobado por Liber, 25-09-2026.
- **D154. La tuerca, subir al inicio y un árbol capturado por error dentro de la jornada.** Pedido
  por Liber desde el iPhone, con capturas de la lista de puntos. 1) La tuerca salía ovalada en las
  filas de puntos (48 × 36 px): las filas bajan el alto mínimo de sus botones y la tuerca sólo fijaba
  el ancho. Ahora fija ancho y alto (48 px, círculo exacto en cualquier renglón) y en el teléfono va a
  la orilla derecha de la fila, a la misma altura en todos los puntos. 2) Botón flotante «Subir al
  inicio» con la flecha: aparece al bajar más de tres cuartos de pantalla, en la esquina inferior
  derecha, por encima de la navegación del teléfono y de la barra fija de la sección (Guardar en
  Nuevo registro, «Siguiente» en la jornada), y sigue a la barra cuando la página cambia de alto.
  Al subir, el foco va al título de la sección. 3) Cada página empieza arriba: al cambiar de sección,
  al abrir la ficha de una jornada y al volver a la lista. En iPhone el salto se perdía si la página
  seguía deslizándose por inercia al tocar la pestaña; ahora se corta la inercia un cuadro y el salto
  se repite ya pintada la sección. Tocar la pestaña de la sección en que se está sube a su inicio,
  como en las apps del teléfono. 4) Un árbol capturado por error se elimina desde la jornada: la
  tuerca del punto ofrece Editar, Mover a otra jornada y Eliminar, las mismas opciones que la tarjeta
  en Registros; si la fila ya trae «Eliminar» (duplicado), la tuerca no lo repite. Eliminar sigue
  siendo marcar con constancia, con «Deshacer» (D139). 5) La coordinación elimina los árboles que
  capturó ella —para corregir su propio error— y sigue sin eliminar los de sus cabos (D87 queda así
  acotado); la regla vive en `puedeEliminar()` y en las acciones `registro.eliminar` y
  `registro.restaurar`. El punto 5 lo amplió Liber en D155: la coordinación elimina cualquier árbol de su cuadrilla. Aprobado 25-09-2026.
- **D155. La coordinación elimina los árboles de su cuadrilla.** Decidido por Liber el 25-09-2026:
  «la coordinación puede eliminar cualquier árbol». Sustituye el «no elimina» de D87 y el punto 5
  de D154 (sólo lo que capturó ella). El perfil Coordinador tiene `eliminar: true` con su alcance de
  siempre: los árboles suyos y los de los cabos que tiene asignados; no los de otra cuadrilla, aunque
  se llame a la función. Eliminar sigue siendo marcar con constancia y con «Deshacer» (D139).
- **D156. Hoja de estilos conforme a su norma y código repetido (bloque 94b).** Sexto bloque del plan
  de la auditoría 360 (M13 y M15), con la huella visual de 22 estados en siete anchos (360, 390, 440,
  640, 720, 768 y 1280 px) antes y después. 1) Cada regla en su sección: las 104 que estaban después
  de las consultas pasaron a componentes o estados; el modo sol, junto, en estados. 2) Tres cortes de
  ancho documentados —480, 700 y 1024 px— y una sola consulta por corte: los de 600 y 767 se unieron
  al de 700 y el de 601 al de 701. Cambia sólo entre 601 y 767 px (tabletas chicas y teléfonos
  acostados): ahí se usa el diseño de teléfono (puntos apilados, franja en columna) y la barra de
  saltos de la ficha se deja para 700 px o menos. 3) Una clase por caso en lugar de #id (34
  selectores); Nuevo registro, Jornadas y Reportes son vistas anchas. 4) Fuera 29 selectores sin
  elemento (el diálogo «Registro guardado», la conciliación con campo, `.enlace`…) y el corte de
  400 px, que sólo los usaba. 5) Un selector, una regla: 11 duplicados unidos. 6) Sombras y velos
  como variables de :root; el código ya no escribe colores: el mapa, el croquis y el PDF los leen de
  la hoja (`SRP.util.color`, `colorBase`, `rgb`), y el PDF y el croquis no cambian con el modo sol.
  El círculo de precisión del GPS usa los mismos verde, ámbar y rojo que su insignia (antes eran
  otros). 7) Un solo resumen de errores para los seis formularios (título, texto escapado, enlaces y
  el foco en la caja), un solo botón «ocupado», una sola manera de armar listas de opciones y de
  personas, una sola barra de atajos de fecha para Registros, Jornadas, Reportes y Fotografías, y un
  solo modelo del reporte que pintan la vista previa y el PDF (la vista previa trae ahora las
  advertencias del pie). 8) El lugar se dice igual en todas partes: «Alcaldía Coyoacán · Col. Del
  Carmen». La auditoría revisa desde ahora la norma de la hoja y que el código no escriba colores.
  Propuesto por Claude, aprobado por Liber («continúa con 94b»), 25-09-2026.
- **D157. Indicadores de supervisión con un solo cálculo (bloque 96).** Primer bloque de lo que pidió
  el área de plantación (informes por alcaldía, semanales y mensuales, y un panel de supervisión).
  `js/indicadores.js` calcula, a partir de las jornadas y los árboles del alcance de quien consulta,
  todo lo que verán la pestaña Supervisión («Mi avance» del cabo) y los informes en PDF y CSV, para
  que lo que se ve y lo que se imprime no puedan diferir. Reglas decididas por Liber el 25-09-2026:
  1) sólo cuentan las jornadas cerradas; las abiertas del periodo se dicen aparte, «en curso», y las
  de días anteriores van a «Qué atender»; 2) la semana va de lunes a domingo, el mes y el año son de
  calendario, y también hay rango y «todo»; 3) cada perfil ve su alcance; 4) la coordinación ve los
  árboles eliminados y editados por cabo, como trazabilidad que no cambia la cifra; 5) el cabo
  consulta su propio avance por alcaldía, semana, mes y año. Indicadores: árboles plantados, jornadas
  cerradas y en curso, avance contra la meta, árboles por jornada, cabos que trabajaron de los
  asignados, especies y porcentaje de nativas (Nativa o Endémica en el catálogo), alcaldías y
  colonias, calidad del dato (foto, GPS, mapa, a mano, precisión mediana), qué atender (abiertas de
  días anteriores, puntos sin revisar, sin reporte), trazabilidad y la serie para la gráfica (por
  día en una semana, por semana en un mes, por mes en un año). Las definiciones quedan en
  `esquema.json` («indicadores») y en el diccionario, para que el SIA calcule igual en la Fase 2.
  En la Etapa 1 cada teléfono ve lo que tiene guardado; con el servidor se verá lo de toda la
  cuadrilla. Aprobado por Liber, 25-09-2026.
- **D158. Pestaña Supervisión y «Mi avance» (bloque 97).** Lo que pidió el área de plantación y
  decidió Liber el 25-09-2026: 1) pestaña propia, «Supervisión», primera en la barra y primera
  pantalla al entrar para la coordinación y la administración; para el cabo se llama «Mi avance»
  y va al final de su barra (él sigue entrando a Nuevo registro); 2) Fotografías pasa a estar dentro
  de Supervisión (con «Supervisión» para volver) y Catálogos y Usuarios salen de la barra al menú de
  la cuenta, para que la barra del teléfono no pase de cinco secciones; 3) periodo: Semana (de lunes
  a domingo), Mes, Año, Rango y Todo, con anterior y siguiente, sin avanzar al futuro; filtros de
  alcaldía, programa y, para quien supervisa, cabo. Qué se ve: seis cifras (árboles plantados,
  avance contra la meta, cabos que trabajaron o árboles por jornada, especies y porcentaje de
  nativas, alcaldías y colonias, jornadas en curso), «Qué atender» con las jornadas a las que lleva,
  la gráfica de avance (barras sin librería, con su tabla para el lector de pantalla), la tabla por
  cabo con sus pendientes, eliminados y editados (tocar un cabo abre sus jornadas), el mapa de las 16
  alcaldías coloreado según los árboles (sin mosaicos: se ve igual sin señal) con su tabla —o las
  colonias, con una alcaldía elegida—, especies, programas, calidad del dato y las jornadas cerradas
  del periodo. En computadora las cifras van en un renglón y el resto en dos columnas. Todo sale de
  `SRP.indicadores` (D157). Aprobado por Liber, 25-09-2026.
- **D159. Informes por periodo en PDF y CSV (bloque 98).** Lo que pidió el área de plantación:
  informes por alcaldía, semanales y mensuales; Liber decidió PDF y CSV, y que el área no entrega
  un formato propio (el diseño es nuestro). El informe es lo que se ve en Supervisión o Mi avance, en
  papel: su título lo dicen el periodo y la alcaldía («Informe semanal / mensual / anual de
  plantación», «· Alcaldía X»); lleva el membrete del reporte de la jornada, el periodo, de quién es
  (el cabo, la cuadrilla de la coordinación o toda la Ciudad) y los filtros; luego el resumen de
  indicadores, qué atender, el avance, por cabo (no en el del cabo), por alcaldía o —con una
  alcaldía— por colonia, todas las especies con su total, programas, jornadas cerradas del periodo y
  trazabilidad, con las notas de qué cuenta y qué no, y el aviso de datos de prueba. El CSV trae un
  renglón por árbol contado (folio, fecha, jornada, cabo, programa, especie, distribución, alcaldía,
  colonia, celda, coordenadas, origen y precisión, fotografía y reporte), con BOM para que Excel lea
  los acentos. Los nombres de archivo dicen qué son («Informe_mensual_2026-09_Cuauhtemoc.pdf»,
  «Arboles_semanal_…csv»). Sin jornadas cerradas en el periodo no se ofrece informe; sin árboles, no
  se ofrece tabla. En Reportes, un apartado dice dónde están los informes y lleva ahí. El reporte de
  cada jornada sigue igual: ése es el documento de campo; éste, el de seguimiento. Aprobado por
  Liber, 25-09-2026.
- **D160. Datos de demostración (bloque 99).** Liber pidió datos de varios meses, cabos y años para
  probar cómo funciona todo, con un botón para borrarlos y otro para recuperarlos, al final de la
  página. Sólo con datos de prueba (`ES_FICTICIO`): al pie, bajo «Restablecer» y «Restaurar
  respaldo», el apartado «Datos de demostración» con «Cargar datos de demostración» y «Quitar datos
  de demostración»; después de quitarlos, el primero dice «Recuperar datos de demostración». Qué se
  carga (`js/demostracion.js`): una segunda coordinación con tres cabos, tres cabos más para la
  coordinación de prueba y jornadas también para la cabo de prueba, de enero de 2024 a hoy (unas 550
  jornadas y 7,000 árboles), más en lluvias que en secas y un poco más cada año, cada una en una
  colonia real de las alcaldías de su cabo, con meta, cierre y casi siempre reporte; el territorio de
  cada árbol se deriva con las capas; lo anterior a hoy ya tiene folio y está enviado. Trae lo que la
  supervisión debe encontrar: dos jornadas abiertas de días anteriores, dos de hoy, puntos sin
  revisar, jornadas sin reporte, eliminados, editados, precisión baja y algunas fotografías. El
  generador usa una semilla fija: recuperar da las mismas cuentas, jornadas y árboles; los folios no
  se repiten porque la secuencia simulada nunca retrocede. Todo lleva identificador «demo-» (las
  cuentas, «u-demo-»), así que se quita sin agregar un campo al esquema y sin tocar lo capturado; si
  alguien registró algo propio dentro de lo de demostración (un árbol en una jornada de demostración,
  o entró con una cuenta de demostración), esa jornada, esa cuenta y su coordinación se conservan. Si
  quien está dentro usa una cuenta que se quitó, vuelve al acceso. Con volumen real salieron tres
  cosas que se corrigen en el mismo bloque: 1) en Supervisión, las jornadas del periodo y las
  colonias de una alcaldía se cortan en las primeras 15 con un botón para ver las demás (un año
  medía 18,000 px en computadora); 2) quien entra con otra cuenta empieza en la semana en curso y sin
  filtros, en vez de heredar el periodo de la cuenta anterior; 3) el envío simulado se detiene si la
  sesión se cierra a medio envío (antes fallaba al anotar la bitácora sin usuario). Se retira al
  cerrar la Etapa 1, con el resto de las herramientas de prueba. Pedido por Liber, 25-09-2026.
- **D161. La versión publicada llega con una sola recarga (bloque 99b).** Después de publicar el
  bloque 99, Liber no veía la versión nueva. GitHub Pages manda la página con
  «Cache-Control: max-age=600», y el service worker, que pide la página primero a la red (D71),
  la pedía con el modo normal del navegador: éste respondía con su copia de hasta 10 minutos, aunque
  se recargara. Ahora el service worker la pide con `cache: 'no-cache'`: el navegador pregunta al
  servidor si cambió (si no, la respuesta es corta, 304) y la versión nueva aparece al abrir o
  recargar una vez. Sin señal todo sigue igual: se abre la copia guardada. El cambio vive en el
  service worker, así que rige desde la versión siguiente a la que lo instala; el paso a la 0.6.81
  todavía puede pedir dos recargas. Una prueba lo reproduce con un servidor que manda la misma
  cabecera. Con el mismo bloque, el aviso de los datos de demostración dice el nombre real del
  botón del menú, «Cambiar usuario (pruebas)» (lo encontró la guía de prueba). Aprobado por Liber
  («sí, guarda»), 26-09-2026.
- **D162. Catálogo de vehículos en el reporte (bloque 100).** Liber entregó la lista de vehículos de
  las cuadrillas (placa, modelo y tipo, 16) y pidió que el reporte la use: se elige la placa y el
  modelo y el tipo se ponen solos, con botones de los vehículos que más usa esa persona, y que el
  catálogo esté en Catálogos. 1) Catálogo `vehiculo` en la tabla de catálogos: la placa es el nombre
  (en mayúsculas), `modelo` y `tipo_vehiculo` son obligatorios, la clave es la placa sin espacios y
  no se muestra (así «PRU006» y «PRU 006» son la misma). Lo lleva la Administración en Catálogos ›
  Vehículos, con alta, edición, desactivar y el uso por jornadas; con uso no se elimina (D151). Los 16
  de arranque (`assets/catalogo-vehiculos.js`) son reales, no ficticios, y se escribieron como el
  resto de los catálogos: «Dodge», «Estacas», «Grúa», «Pick up», y las placas con su espacio (las placas reales se sustituyeron por ficticias en el bloque 118, D181). 2) En
  los datos de cierre, «Vehículo» es una lista de placas agrupada por tipo; al elegir una se ven su
  modelo y su tipo. Arriba, a un toque, los tres que más ha usado el encargado de la jornada (el
  cabo, o el que elija la coordinación), el más usado primero. «Otro vehículo» abre modelo, placa y
  tipo para uno prestado o rentado. 3) La jornada guarda el vehículo (`vehiculo_id`) y una copia de
  placa, modelo y tipo (`vehiculo_tipo` es nuevo): el reporte es un documento y no cambia si después
  se corrige el catálogo. Una jornada de antes con la placa escrita a mano se reconoce si la placa
  está en el catálogo; si no, abre como «Otro vehículo» con lo que tenía. 4) El reporte dice
  «Vehículo: Dodge · Estacas, placa PRU 005». 5) Un teléfono que ya tiene capturas recibe el
  catálogo nuevo sin perder nada: con el sello nuevo se agregan los catálogos que falten, por id,
  una sola vez. Los datos de demostración usan estos vehículos, uno o dos por cabo. Nota: el
  repositorio es público, así que las placas quedan a la vista en GitHub. Pedido por Liber,
  26-09-2026.
- **D163. El reporte de la jornada por secciones (bloque 101).** Liber pidió rehacer el PDF del
  reporte con este orden y buen diseño: el nombre del cabo; 1) datos de identificación de la
  jornada (nombre, alcaldía, colonia, dirección, programa, árboles meta, el día completo
  —«Jueves 25 de septiembre de 2026»—, comentarios, hora de finalización y observaciones); 2)
  personal (participante, de apoyo y chófer); 3) datos del vehículo (tipo, modelo y placas); 4)
  croquis donde se vean todos los puntos, con el acercamiento automático; 5) ejemplares plantados
  (número, especie, nombre científico, coordenada y precisión; sin folio: «en el reporte no es
  necesario poner los folios»); 6) totales por especie con tipo de distribución, ejemplares y
  porcentaje del total; y gráficas de lo relevante; las etiquetas en negritas («**Chófer:** …»).
  Cómo quedó: título, franja con el nombre del cabo y cinco cifras (árboles plantados, meta,
  porcentaje de la meta, especies y porcentaje de nativas); cada sección con franja guinda numerada;
  los datos en dos columnas con la etiqueta en negritas, y los de varios renglones (comentarios,
  observaciones, listas de personal) a lo ancho; 7) gráficas: ejemplares por especie (las diez con
  más y el resto junto), distribución (nativa, endémica, exótica, exótica-invasora) y avance contra
  la meta, dibujadas con trazos, sin imágenes. Los porcentajes son enteros y suman 100 (resto
  mayor). El programa ya no va en su propio apartado (es uno por jornada, D151) y las notas de folios
  provisionales o simulados salen, porque ya no hay folio en el papel; quedan al pie la calidad del
  GPS, las capas, la advertencia de la cifra y quién lo generó. Croquis: el acercamiento ya no es
  sólo de niveles enteros, sino el exacto para que los puntos llenen el lienzo (hasta el 20,
  ampliando el satélite); si a ese nivel faltan mosaicos se prueba uno o dos más lejos; el círculo se
  achica con muchos puntos y los números que se enciman se apartan con una línea a su punto real.
  Si el croquis no cabe entero al final de una página pero sí a dos tercios, se reduce en vez de
  saltar de página. La vista previa pinta lo mismo, en el mismo orden (M15). Pedido por Liber,
  26-09-2026.
- **D164. Comentarios por ejemplar, originales fuera del sitio y jsPDF al día (bloque 102).**
  Decididos por Liber el 26-09-2026 de la lista de pendientes (decisiones 1, 2 y 8). 1) El campo
  «Comentarios» de cada árbol entra al reporte en una sección al final, «Comentarios por
  ejemplar», sólo con los árboles que lo tienen: número (el del croquis y la tabla), especie y
  texto, sin espacios de sobra ni renglones vacíos. Debajo de la tabla de ejemplares se avisa
  cuántos tienen comentario y dónde están; sin ninguno, la sección no sale ni se anuncia. Cierra el
  pendiente «Comentarios en el parte PDF». 2) Los originales (capas en GeoJSON, Excel de especies,
  set de iconografía en .ai y metadatos, 9.7 MB) salen de `assets/fuentes/`, que GitHub Pages
  publicaba, a `originales/` en la raíz, fuera de git (`.gitignore`). `generar_capas.py`,
  `generar_especies.py` y `extraer_iconos.py` los leen de ahí y, si faltan, se detienen y lo dicen;
  con ellos reproducen idénticos los archivos de la aplicación. La auditoría comprueba que no
  estén dentro del sitio y que `.gitignore` los deje fuera; en una copia sin la carpeta omite la
  comparación de las capas contra los originales y lo avisa. Siguen en el historial de git del
  repositorio público: sacarlos también de ahí exige reescribir el historial, y eso lo decide Liber.
  3) jsPDF 2.5.1 → 4.2.1 y AutoTable 3.8.2 → 5.0.8, sin cambios en el código del reporte ni de los
  informes. De M168 quedan las capas con su propia versión y aligeradas y la licencia del mapa base.
- **D165. Ayudas más cortas al iniciar la jornada (bloque 103).** Pedido de Liber el 26-09-2026.
  1) La ayuda de «Dirección de la jornada» dice sólo «Calle y número, entre calles o tramo.»: la
  plantación suele ir a lo largo de una calle o un tramo, no en un número; se quita la explicación
  de que la alcaldía y la colonia salen del punto de arriba. 2) «Árboles que se van a plantar» ya no
  lleva línea de ayuda, ni al iniciar ni en «Editar jornada»: la etiqueta basta. El campo deja de
  anunciar la ayuda (aria-describedby) y sólo anuncia su error cuando lo hay. Ajusta D140 en esos
  dos campos; la comparación de la meta con los árboles registrados en la revisión no cambia.
- **D166. Colores por significado en la aplicación; lo institucional, sólo en el PDF (bloque 104).**
  Pedido de Liber el 26-09-2026: la aplicación usaba nueve colores con significado y la paleta
  institucional marcaba estados (punto normal, por revisar, filtro activo, foco), con choques: «Revisar»
  en tres tonos, guinda y rojo casi iguales en el mapa, el dorado como «revisar» y como «exótica». Liber
  aceptó la propuesta (artefacto «Colores del SRP») con una condición: los puntos del mapa, siempre
  círculos. 1) Dos mundos: guinda, dorado y gris institucionales salen de la pantalla y quedan en
  variables `--pdf-*` para el reporte, los informes, su vista previa y el croquis; la identidad en
  pantalla la da el logotipo. 2) En pantalla, un color por pregunta: azul `#1B5FAA` (tocar, elegir,
  avanzar; también el único color de foco y la jornada abierta), verde (quedó bien), ámbar (hay que
  mirarlo; relleno `#F4A62A` con número oscuro), rojo (está mal) y gris `#5A6269` (sin carga: texto
  secundario, jornada cerrada, datos de prueba con rayas). Títulos en tinta `#1E2327`; neutros con
  tinte frío para no competir con la vegetación del mapa. 3) Puntos de la jornada (mapa, lista y
  miniatura), círculos con semáforo: sin aviso blanco con borde oscuro, por revisar ámbar, lejos del
  resto rojo con un anillo más (lo distingue sin ver el color), revisado verde; el elegido lleva anillo
  azul. El punto revisado ya no vuelve a verse normal y la miniatura de la tarjeta lo refleja.
  4) Corregir y editar pasan a botón neutro con lápiz: el ámbar queda sólo para «atención».
  5) Tablas con encabezado neutro; en Supervisión, los árboles plantados en verde (barras y mapa de
  alcaldías). 6) PDF: la gráfica de origen con colores lógicos (nativa verde, endémica verde oscuro,
  exótica dorado, invasora rojo, sin dato gris claro), el porcentaje sobre dorado y gris claro en
  texto oscuro (el blanco sobre dorado daba 3.0:1) y «Documento de prueba» en gris. Todo color de
  significado pasa 4.5:1 con su fondo. La barra del navegador pasa a blanco.
- **D167. «Correcto», tuerca sin círculo y «Hoy» sin año ni mes (bloque 105).** Observaciones de
  Liber el 26-09-2026. 1) «Sin aviso» no decía nada: en la leyenda del mapa de la jornada el punto
  blanco pasa a «Correcto» (pasó las revisiones automáticas: precisión del GPS, distancia al resto y
  posible duplicado); «Revisado», en verde, es el que tuvo un aviso y alguien confirmó con «Está
  bien». 2) La tuerca de acciones es sólo su icono, sin círculo ni contorno; conserva sus 48 px de
  toque, se aclara al pasar el cursor y lleva fondo azul claro con el menú abierto. 3) Hoy es hoy:
  en Registros y Jornadas, año y mes sólo acompañan a «Todos»/«Todas»; con «Hoy», «Un día» o «Un
  periodo» no se ofrecen, y si no queda nada más en «Más filtros» (el cabo sólo lo ven coordinación
  y administración), el acordeón no se muestra. Ajusta D100, D129 y D166.
- **D168. «Previstos», Supervisión con porcentajes y de diez en diez, y la barra contra el total
  (bloque 106).** Observaciones de Liber el 26-09-2026. 1) «Meta» se confundía con la meta del
  programa: lo que se escribe al iniciar la jornada son los árboles **previstos**, y así se dice en
  toda la aplicación, el reporte y el informe («previstos», «de lo previsto», «Árboles previstos»,
  «Cuadra: 4 previstos y 4 registrados», «Se plantó lo previsto», «Sin cantidad prevista»). El campo
  sigue siendo `meta_arboles`. 2) Supervisión: la gráfica de avance dice su unidad («Árboles plantados
  por día, semana, mes o año»; también en el informe); las tablas por alcaldía o colonia, especie y
  programa llevan el % del total de lo elegido (también en el informe); «Por especie» junta tabla y
  gráfica (una barra verde bajo cada nombre, medida contra la especie más plantada y sin carril de
  fondo); las listas largas (jornadas, colonias, especies) muestran 10 y «Mostrar 10 más» suma de diez
  en diez hasta el final, donde el mismo botón vuelve a las primeras 10 (antes 15 y todo de golpe).
  3) Reporte, «Ejemplares por especie»: la barra completa es el total de la jornada y se dice debajo;
  medida contra la especie más plantada, 3 árboles de 19 se veían como barra llena. Cantidades iguales
  llevan el mismo porcentaje (antes 3 de 19 salía 16 % en una fila y 15 % en «Otras»): el resto mayor
  se reparte por grupos de iguales y, si la suma no llega a 100, la nota lo advierte. «Otras N
  especies» calcula su porcentaje de su propia cantidad y sólo aparece con más de 11 especies.
- **D169. El reporte: franja del cabo con los datos de la jornada, comentarios en la tabla y la
  precisión en color (bloque 107).** Pedido de Liber el 26-09-2026. 1) La sección «1. Datos de
  identificación de la jornada» desaparece: sus datos (nombre, día, alcaldía, colonia, dirección,
  programa, hora de finalización, comentarios y observaciones) van en la misma franja del «Nombre del
  cabo», con el mismo estilo; los árboles previstos ya están en las cifras. 2) «Comentarios por
  ejemplar» (D164) deja de ser sección: el comentario va en su propia columna de la tabla de
  ejemplares, sólo si algún árbol tiene. 3) Sin columna «Nombre científico»: va entre paréntesis
  después del nombre común, en ejemplares y en totales por especie. 4) La precisión va en color con
  la escala de la aplicación: verde ±10 m o menos, ámbar hasta ±30 m, rojo más de ±30 m; «En el mapa»
  y «A mano», sin color; una nota lo explica. Quedan seis secciones: personal, vehículo, croquis,
  ejemplares, totales por especie y gráficas. Ajusta D163 y D164.
- **D170. Longitud con «−» fijo y pegar el par completo (bloque 108).** Hallazgo de la prueba del
  27-09-2026: en «Capturar coordenadas a mano» el teclado numérico del iPhone (y de algunos Android)
  no trae el signo menos, y como en la Ciudad de México toda longitud es negativa, el valor escrito
  (99.1332) se rechazaba por quedar fuera de la ciudad. 1) El campo «Longitud» muestra un «−» fijo
  pegado a su izquierda, fuera de lo que se escribe, y pide sólo el número (ejemplo 99.133200); para el
  lector de pantalla, la etiqueta dice que es negativa. 2) La longitud se guarda negativa con o sin
  signo, con «−» tipográfico y con coma decimal (`SRP.util.coordenadas`); el campo muestra el número
  sin signo cuando la aplicación lo llena. Un «−» ya escrito dentro del campo se descartó: se borra sin
  querer o se duplica al pegar. 3) Pegar en cualquiera de los dos campos el par que da Google Maps
  («19.4326, -99.1332», también con punto y coma, espacio, coma decimal o al revés) llena los dos; si se
  escribió el par en un solo campo, se reparte al salir de él o al tocar «Colocar punto». Un solo
  número nunca se toma por par. Aplica en «Registrar jornada» y en «Nuevo árbol».
- **D171. Confirmación «Registro exitoso» que se cierra sola (bloque 109).** Hallazgo de la prueba del
  27-09-2026: al guardar un árbol, la franja «Guardado» quedaba arriba y en un teléfono chico fuera de la
  pantalla; el cabo no sabía si se había guardado y podía repetir el registro. El tester pedía una
  ventana de confirmación; Liber aceptó la variante que no suma toques (D130 los quitó): 1) al guardar
  aparece al centro «Registro exitoso» con la palomita y la especie, se cierra sola a los 1.5 s, no
  atrapa los toques y el teléfono vibra un instante (si lo permite); el lector de pantalla oye
  «Registro exitoso: especie. Listo para el siguiente árbol.». 2) La página lleva la franja «Guardado»
  a la vista, arriba, con el formulario nuevo debajo y el foco en «Registrar ubicación», después de
  repintar la franja de la jornada y cancelando el desplazamiento suave que la lista de especies pudo
  dejar en curso. La franja conserva «Corregir» y «Ver».
  3) Bajo las coordenadas a mano, una línea de ayuda dice que se puede pegar el par como lo copia
  Google Maps (con ejemplo) y cómo copiarlo (pedido de Liber; complementa D170).
- **D172. Del mapa a la lista, «Generar reporte» único y la × del aviso en su lugar (bloque 110).**
  Observaciones de Liber el 27-09-2026. 1) En el detalle de la jornada, tocar un punto del mapa movía la
  lista pero el árbol quedaba en la orilla, tapado por la barra fija de «Siguiente»: ahora el árbol
  elegido queda al centro del espacio libre entre la barra de saltos de arriba y las barras fijas de
  abajo (`centrarEnLista`). 2) El botón del reporte tiene un solo estado, «Generar reporte», acción
  principal, en Reportes y en el detalle de la jornada (antes «Regenerar reporte» / «Regenerar PDF» en
  ámbar con flecha en círculo, D148). Que ya se generó lo dicen la insignia «Reporte generado…» y el
  paso «Reporte» con su palomita. 3) El aviso flotante es una rejilla (icono · texto · acción · ×): la
  × queda siempre arriba a la derecha; en teléfono chico «Deshacer» baja bajo el texto, y en
  computadora va en el mismo renglón. Antes, con un texto largo, la × caía sola abajo a la izquierda.
- **D173. Guía del mapa según el momento (bloque 111).** Hallazgo de la prueba del 27-09-2026: en
  «Nuevo árbol» nadie sabía que el marcador se arrastra ni que las coordenadas se actualizan solas.
  Liber aceptó una ayuda que cambia según el momento, no un bloque fijo de instrucciones: sin punto, la
  línea bajo el mapa dice «Toque el mapa donde está el árbol o use «Registrar ubicación del punto».»
  (sustituye a «Use el botón de ubicación…»); con el punto puesto, una segunda línea dice «¿No quedó
  justo en el árbol? Arrastre el marcador o toque otro sitio; las coordenadas se actualizan solas.»
  La línea de estado sigue diciendo la precisión o lo que pasó; la guía aparece y desaparece con el
  punto (`SRP.mapa.pintarGuia`, en `colocar` y `limpiar`).
- **D174. Textos de coordenadas, espacios y vehículo sólo del catálogo (bloque 112).** Pedido de Liber
  el 28-09-2026. 1) La ayuda bajo las coordenadas a mano dice «También puede pegar las dos coordenadas
  juntas, por ejemplo: 19.423212, -99.141426. En Google Maps se copian así: mantenga presionado el
  sitio y toque las coordenadas.» (el ejemplo con seis decimales, como lo muestra Google Maps en el
  teléfono). 2) El aviso de error dice «Escriba la latitud y la longitud, por ejemplo 19.4326 y
  99.1332, o pegue las dos juntas.»; «el par completo» no se entendía. 3) «Colocar punto» queda a
  16 px de la ayuda. 4) Se conserva la edición que Liber hizo directo en GitHub (commit a515b68): la
  guía con el punto puesto dice sólo «Arrastre el marcador o toque otro sitio; las coordenadas se
  actualizan solas.»; se corrigió la errata «ArrastreE» y el comentario del código donde quedó pegada
  la pregunta.
  5) «Especie» vuelve a tener aire respecto a la tabla del punto (margen abajo de `.campo-punto`).
  6) En la ficha «Revise antes de guardar», sin comentarios el renglón «Comentarios» no sale (el detalle
  del registro, en Registros, sigue diciendo «Sin comentarios»).
  7) Vehículo sólo del catálogo (Liber, 28-09-2026; responde el visto bueno pendiente de «Otro
  vehículo» del bloque 100): se retiran la opción «Otro vehículo» y los campos de modelo, placa y tipo a
  mano. Al guardar el cierre, placa, modelo y tipo se copian del vehículo elegido; sin vehículo quedan
  vacíos. Un vehículo prestado o rentado se da de alta primero en Catálogos. La base sube a la versión 4:
  la migración 4 enlaza con el catálogo las jornadas cuya placa escrita a mano sí está en él y quita lo
  escrito a mano que no está (y el `vehiculo` de antes del bloque 20); no borra jornadas ni otros datos.
- **D175. Sin respaldo en el teléfono (bloque 113; revoca D72 y la parte de respaldo de D149 y D150).**
  Liber, 28-09-2026: «eso no me sirve; elimina toda la lógica; eso va en Fase 2, en el servidor». Se
  retiran «Guardar respaldo» (menú de la cuenta), «Restaurar respaldo» (herramientas de prueba), el
  renglón «Último respaldo» de la guía «¿Qué hacer sin internet?», el recordatorio al cerrar la jornada
  y los avisos que pedían respaldar. `js/validar.js`, que sólo revisaba lo que entraba por un respaldo,
  sale de la aplicación (queda en el historial de git como referencia para el servidor); `js/esquema.js`
  se queda porque `js/referencias.js` lee de él las relaciones para contar el uso de cuentas y
  catálogos. Al abrir, la app borra del teléfono la fecha del último respaldo (`srp_ultimo_respaldo`).
  Lo que protege lo capturado en la Fase 2 es el servidor y su cola de envío automático (D111): el
  árbol se guarda en el teléfono y se envía solo en cuanto hay señal. Mientras no exista el servidor,
  lo capturado vive sólo en el teléfono; la guía sigue pidiendo no borrar los datos del navegador, y si
  alguien va a cambiar de teléfono debe cerrar antes sus jornadas y generar sus reportes. No se vuelve a
  proponer un respaldo en el teléfono, ni manual ni automático. Sin cambio en la base (sigue en la
  versión 4); «RESTAURADO» se conserva en la bitácora porque lo usa «Deshacer» al eliminar un árbol.
- **D176. Campos depurados y renombrados (bloque 114).** Resultado de la auditoría de campos del
  28-09-2026, aprobado por Liber el mismo día. Se quitan: `catalogos.genero` y `catalogos.especie`
  (salen del nombre científico), `catalogos.nota_discrepancia` (rastro de depuración del Excel del SIA;
  su lugar es ese Excel), `jornadas.creado_por_id` (siempre igual a `cabo_id`), `jornadas.fecha_creacion`
  (el mismo instante que `fecha_inicio`), el campo oculto del vehículo en el cierre (repetía la lista) y
  el código que pintaba el bloque retirado «Registros en este dispositivo». Se renombran: `meta_arboles`
  → `arboles_previstos` (vocabulario de D168, antes de que el servidor fije sus columnas) y, en cuentas,
  `fecha_alta`/`alta_por_id` → `fecha_creacion`/`creado_por_id`, como en catálogos. En jornadas,
  `editado_por_id` y `fecha_ultima_edicion` nacen vacíos hasta la primera edición, como en las demás
  tablas. Se corrige el esquema: regla de `reporte_en` sin «Volver a generar» y como fecha y hora con
  zona; «meta» → «previstos» en reglas e indicador; latitud y longitud de la jornada con seis decimales
  (también al guardarlas); `vehiculo_tipo` con la misma regla de nulo que placa y modelo; la clave
  `srp_demo_quitados` documentada; la nota del espejo de `lat_original` («el punto al guardar el árbol
  por primera vez»). La auditoría automática ya no usa una lista escrita a mano de los campos de la
  jornada: los toma de una jornada que arma el propio código y los compara contra el esquema. La base
  sube a la versión 5: la migración 5 hace todo lo anterior sobre lo ya guardado (incluido el conteo
  viejo `arboles_plantados`) sin borrar ningún registro. Quedan sin decidir `lat_original`/`lng_original`,
  `especie_estatus` y `fecha_cierre`; siguen guardándose como hasta ahora.
- **D177. Qué guarda el teléfono en la Fase 2, y un solo archivo para el traspaso (bloque 114).** Liber,
  28-09-2026. Con el servidor activo, el teléfono guarda sólo lo no enviado (hasta que el servidor
  confirme), los árboles de la jornada abierta (hasta cerrarla y generar su reporte) y los catálogos y la
  cuenta; lo demás —jornadas cerradas, historial y fotografías recibidas— vive sólo en el servidor y se
  consulta y edita ahí, con señal. No se implementa en la Etapa 1, donde el teléfono es la única copia.
  Queda como regla S-11 del esquema. Todo lo que el programador del SIA debe saber y hacer se reúne en
  `FASE2-Y-TRASPASO.md` (servidor, piezas simuladas, entregas del SIA, decisiones abiertas y paquete de
  traspaso); la lista de salida a producción del README apunta ahí. Desde este bloque los comentarios
  nuevos del código van en presente, sin números de decisión, mejora o bloque ni historia.
- **D178. Listas paginadas, cierre más claro y Reportes sin informes (bloque 115).** Pedido de Liber el
  28-09-2026. 1) Jornadas, Registros y Reportes se muestran de 10 en 10, con «Anterior», «Siguiente» y la
  lista de páginas para saltar, bajo la lista; arriba se conserva el total de todo lo filtrado («575
  jornadas · 7,477 árboles», «Total: 7,477 registros», «571 jornadas cerradas…») y abajo «Mostrando
  11–20 de 575 jornadas». Un filtro distinto regresa a la primera página; guardar, editar, cerrar o
  volver del detalle conserva la página. En teléfono chico, Anterior y Siguiente quedan sólo con su
  flecha. Sustituye a «Mostrar más» de Registros. 2) Datos de cierre de la jornada: los campos son blancos
  con contorno, como en los demás formularios (vacíos y grises parecían desactivados); se quita «Una por
  renglón» de Observaciones; las cajas de texto crecen con lo escrito, sin una segunda barra de
  desplazamiento dentro del diálogo (lo que se sentía «pegajoso»). La cabecera y el botón «Ver vista
  previa» siguen fijos. 3) En fechas y horas vacías, la guía propia («Elija la fecha») se quita al enfocar
  el campo: ya no se encima con «dd/mm/aaaa» del navegador. 4) Reportes se titula «Reportes de jornada» y
  ya no lleva el bloque «Informes por periodo» con «Ir a los informes»: repetía la pestaña Supervisión (Mi
  avance para el cabo), donde se generan los informes.
- **D179. Sin marca de prueba, bases separadas y campos sin uso en el árbol (bloque 116).** Liber,
  28-09-2026, tras revisar la estructura de las tablas. 1) Se quita `es_ficticio` de árboles, jornadas,
  cuentas, catálogos y bitácora. En su lugar, la versión de prueba y la real guardan en bases distintas
  del teléfono: `srp_db` con `ES_FICTICIO: true` y `srp_sia` con `false` (`SRP.CONFIG.DB_NOMBRE`). Nunca
  conviven en un teléfono y el servidor de producción sólo recibe de la real (S-09); al pasar al SIA no
  hay que filtrar nada. 2) Del árbol se quitan `lat_original` y `lng_original`: cuando se mueve el punto
  al editar, la bitácora guarda «Punto: lat, lng → lat, lng». 3) Se quitan `folio_uga`,
  `folio_capa_version`, `folio_lat` y `folio_lng`: la celda, la versión de capas y el punto con que se
  asignó el folio (R8) los congela el servidor al emitirlo; el teléfono sólo recibe `folio`. 4) Se quitan
  `foto_nombre` y `foto_bytes`: el nombre del archivo no se usa y el peso se calcula de la foto misma.
  5) Se quita `especie_estatus`: «Otra especie» ya se reconoce por `especie_id` vacío y `especie_otra`
  escrita; los estados de la bandeja del SIA, si hacen falta, son del servidor (S-06). 6) Se conserva
  `reporte_en` (cuándo se generó el reporte de la jornada). La base sube a la versión 6: la migración 6
  quita esos campos de lo ya guardado sin borrar ningún registro. El esquema queda en 99 campos.
- **D180. Fecha de cierre a la vista y colonias del IECM como unidad oficial (bloque 117).** Liber,
  28-09-2026. 1) Jornadas dice cuándo se cerró cada jornada: en la ficha, «Cerrada a las 15:40» si se
  cerró el mismo día de la jornada y «Cerrada el 23/09 a las 10:05» si fue otro; en el detalle, «cerrada
  el martes 22 de septiembre a las 15:40». Una jornada cerrada sin hora guardada dice sólo «Cerrada».
  `fecha_cierre` deja de ser un dato reservado. 2) Las colonias del IECM 2022 son la unidad oficial de
  reporte y la capa definitiva: se descarta la alternativa de las 1,817 unidades territoriales del SIA y
  ya no hay que sustituir la capa antes de liberar la etapa. Su versión pasa de `iecm-2022-prueba` a
  `iecm-2022`, con la misma geometría; la migración 7 cambia ese nombre en lo ya derivado y el detalle y
  el PDF dejan de decir «capa de prueba». Sigue abierto si la capa (3 MB) se queda en el teléfono o sólo
  en el servidor. En el 1.25 % del territorio una colonia cruza el límite de su alcaldía; la alcaldía
  siempre sale de su propia capa.
- **D181. Vehículos de prueba con placas ficticias y visto bueno de los bloques 100 y 101 (bloque
  118).** Liber, 28-09-2026. 1) Las 16 placas del catálogo de arranque eran reales y el repositorio y
  el sitio son públicos: se sustituyen por placas ficticias («PRU 001» a «PRU 016»), con los mismos
  modelos y tipos, así que el reporte se ve igual. La lista real queda fuera del repositorio, en
  `originales/vehiculos_reales_2026-09-26.csv`, y en la Fase 2 se carga en el servidor, como las
  cuentas reales. Un teléfono que ya tiene capturas recibe los de prueba con el sello nuevo; los de
  arranque anteriores se quitan si ninguna jornada los usa y se desactivan si alguna los usa (la
  jornada conserva su copia). Los que dio de alta la administración no se tocan. La auditoría falla si
  una placa real vuelve a aparecer en lo que se publica. Las placas reales se quitaron también de
  DECISIONES, BITACORA, MEJORAS y el esquema (en D162 y en ejemplos). Siguen en el historial de git
  desde el bloque 100, junto con los archivos originales del SIA; recomendación: resolverlo en el
  traspaso (copia sin historial para el SIA y el repositorio archivado y privado), o antes con un
  repositorio nuevo y limpio. 2) Visto bueno de Liber a lo que se dejó en los bloques 100 y 101: el
  catálogo escrito con mayúsculas y minúsculas y las placas con espacio; la franja con el nombre del
  cabo y cinco cifras; el reporte sin apartado propio del programa y sin notas de folios. Queda por
  confirmar el juego de tres gráficas.
- **D182. El reporte de la jornada con dos gráficas (bloque 119).** Liber, 28-09-2026 (opción b del
  punto 8). La sección de gráficas del reporte lleva sólo ejemplares por especie y distribución de
  las especies. Se quita la de avance contra lo previsto: repetía la franja de cifras del inicio
  (plantados, previstos y porcentaje). Cierra el visto bueno de los bloques 100 y 101. El avance de
  Supervisión y de los informes no cambia.
- **D183. Correcciones de la revisión de pantallas (bloque 120).** Liber, 29-09-2026, con notas en la
  página «Pantallas del SRP». 1) Se quita la leyenda «Los campos marcados con * son obligatorios» del
  acceso, de Catálogos y de Usuarios: el asterisco basta. 2) En el acceso, la nota bajo «Entrar» se
  separa del botón. 3) Registrar jornada dice sólo «Registre los datos de la jornada (proyecto) del
  día.». 4) El botón de la franja dice «Cambiar jornada». 5) El folio ya no lleva «(simulado)» en la
  franja «Guardado» ni en la ficha: la banda de datos ficticios ya lo dice. 6) Salir de «Nuevo
  registro» con un árbol a medias pregunta también cuando sólo se tecleó la especie sin elegirla de la
  lista, se escribió «Otra especie» o hay coordenadas escritas sin aplicar; antes eso se perdía sin
  aviso. 7) «¿Qué hacer sin internet?» ya no muestra si lo guardado está protegido, el espacio usado ni
  si abre sin señal; sólo, cuando hay registros en cola, cuántos son y de qué días («3 registros por
  enviar: 28-SEP-2026 (2) y 27-SEP-2026 (1).»), con «Enviar ahora». Se conserva el aviso para iPhone
  desde Safari, porque Safari borra lo guardado a los 7 días sin uso. El teléfono sigue pidiendo al
  navegador que no borre lo guardado y avisa si el espacio pasa del 80 %.
- **D184. Repositorio ordenado por carpetas (bloque 121).** Liber aprobó la propuesta del 29-09-2026
  tras revisar archivo por archivo. La raíz queda sólo con el sitio (`index.html`, `sw.js`,
  `manifest.webmanifest`) y el `README.md`. El modelo de datos va a `datos/` (`esquema.json`,
  `DICCIONARIO-DATOS.md`, `MAPEO-CAMPOS.md`); la memoria del proyecto a `docs/` (`DECISIONES.md`,
  `BITACORA.md`, `MEJORAS.md`, `FASE2-Y-TRASPASO.md`); los generadores a `herramientas/`
  (`generar_capas.py`, `generar_especies.py`, `generar_diccionario.py`, `extraer_iconos.py`), porque no
  son pruebas; `pruebas/` conserva sólo `prueba.py`, `auditoria.py` y `revisar.py`. En `assets/`, las
  capas van a `capas/` y los catálogos a `catalogos/`, separados de las imágenes. Salen del repositorio,
  a `historial/` (local), las dos maquetas HTML ya aplicadas y las dos pruebas de un comportamiento
  retirado (rehacer la base desde cero). Las tres copias viejas de `historial/` van a `_to_delete/`: git
  guarda esas versiones. Nuevos: `vendor/LICENCIAS.md` (versión y licencia de cada biblioteca y
  fuente) y `originales/LEEME.md` (qué es cada original, su fecha y qué genera). `.gitignore` deja fuera
  `__pycache__/`. Las decisiones y la bitácora anteriores conservan las rutas de su momento.
- **D185. Dos programas nuevos (bloque 122).** Liber, 29-09-2026: se agregan al catálogo de programas
  «Palmeras y compensaciones» (`PALMERAS_COMPENSACIONES`) y «Jornadas de voluntariado»
  (`JORNADAS_VOLUNTARIADO`). Llegan con el sello nuevo también a los teléfonos que ya tienen capturas,
  sin tocar lo capturado. Los datos de demostración reparten algunas jornadas en ellos sin cambiar sus
  totales. En la Fase 2 el catálogo real de programas se carga en el servidor.
- **D186. Organizaciones: alcaldías, PAOT, SOBSE y empresas usan el sistema (bloque 123).** Liber,
  29-09-2026. Además de la Secretaría registran las 16 alcaldías, PAOT, SOBSE y las empresas que la
  Secretaría contrata. Sus respuestas: 1) una alcaldía ve sólo lo suyo; 2) la Secretaría da de alta
  todas las cuentas, a solicitud de cada organización; 3) lo que plantan suma a las cifras de la
  Ciudad; 4) de las organizaciones externas no se piden datos de vehículos; 5) sólo la Secretaría da
  de alta programas. Con eso: catálogo nuevo de **Organizaciones** (tipo, contrato o convenio y
  vigencia, obligatoria para empresas); de arranque SEDEMA, PAOT, SOBSE y las 16 alcaldías (id
  `o-alc-` más su cvegeo). Cada cuenta lleva `organizacion_id` obligatorio; el área es sólo de
  SEDEMA; Administración global sólo en SEDEMA; el coordinador de un cabo es de su misma organización,
  y quien coordina cabos no cambia de organización sin reasignarlos. Así no hace falta un perfil
  nuevo: cabo y coordinación ya ven sólo lo suyo y lo de su cuadrilla, de modo que ninguna
  organización ve lo de otra. La jornada guarda la organización de quien la inicia (no cambia
  después); en las de fuera, el cierre no pide chófer ni vehículo y el reporte dice «Organización que
  ejecuta» y el contrato o convenio. Una organización desactivada o con la vigencia vencida deja fuera
  a sus cuentas, también con la sesión abierta; SEDEMA no se desactiva. Al abrir, las cuentas y jornadas
  anteriores quedan en SEDEMA; no es una migración numerada porque la estructura no cambia y porque,
  corriendo a la par de las anteriores en la misma actualización, podía pisar lo que éstas cambiaban. Pendiente para el bloque 124: filtros y totales por
  organización en Supervisión, Informes y reportes, y datos de demostración con una alcaldía y una
  empresa. En la Fase 2 el servidor filtra por organización (S-12).
- **D187. Supervisión, informes y tabla por organización (bloque 124).** Liber, 29-09-2026 («vamos
  con el 124»), con las recomendaciones que dejó sin objetar. 1) Lo que plantan las alcaldías, PAOT,
  SOBSE y las empresas suma al total de la Ciudad y se desglosa: Supervisión y el informe en PDF de
  la Administración traen «Por organización» (organización, tipo, árboles, % y jornadas) cuando
  plantó más de una. 2) Filtro «Organización» en Supervisión, sólo para la Administración: deja los
  árboles, las jornadas y los cabos de la elegida, y da nombre al informe y a la tabla
  («Arboles_todo_ALC_IZP.csv»). Las demás cuentas no lo necesitan: ya ven sólo su organización. 3)
  La tabla para Excel lleva la columna «Organización que ejecuta». 4) En la lista de jornadas de
  Supervisión, las de fuera dicen su organización. 5) Una empresa necesita contrato o convenio,
  además de vigencia. 6) Sin perfil nuevo de consulta por organización: su coordinación ve a sus
  cabos; se agrega si una organización tiene varias coordinaciones. 7) Los datos de demostración
  traen la Alcaldía Iztapalapa (una coordinación y dos cabos desde febrero de 2025) y una empresa
  (una coordinación y un cabo desde marzo de 2026, con contrato y vigencia), generadas con su propia
  semilla: lo de la Secretaría sale idéntico. La empresa de demostración se quita con los datos.
- **D188. Alta de cuentas por institución (bloque 125).** Liber, 29-09-2026: el alta va de lo
  general a lo particular. 1) Primero el **tipo de institución**, fijo: Alcaldía, Gobierno de la
  CDMX, Empresa privada, Organización civil (sustituyen a «Dependencia de gobierno» y «Organismo
  público»). 2) Luego la **institución** de ese tipo: las 16 alcaldías, fijas y sin repetir la
  palabra «Alcaldía» (se guardan así; en reportes, informes y la tabla se lee «Alcaldía Iztapalapa»);
  en los otros tres tipos, las que haya y «Agregar otra…», que da de alta la institución nueva en la
  misma operación que la cuenta (nombre único; clave puesta por el sistema). De arranque: SEDEMA,
  PAOT y SOBSE; Green Cover; Reforestamos México, A.C. 3) **Nombre completo** en un solo campo, en
  lugar de nombre y dos apellidos; al abrir, las cuentas que los tenían se unen. 4) **Sólo SEDEMA
  tiene coordinación** (y Administración global): las cuentas de fuera son de cabo, sin coordinador
  ni área. 5) Sin «Acceso hasta» ni vigencia: el acceso se corta desactivando la cuenta o la
  institución. 6) Sin contrato o convenio en el sistema (no se contestó; se aplicó la recomendación:
  vive en el expediente). 7) La pestaña de Catálogos se llama **Instituciones** y sólo renombra y
  desactiva; no agrega ni elimina; las alcaldías son fijas y SEDEMA no se desactiva. 8) En toda la
  pantalla se dice «institución» (filtro, «Por institución», «Institución que ejecuta»); el campo
  en la base sigue siendo `organizacion_id`. 9) Los datos de demostración quedan con dos cabos de la
  Alcaldía Iztapalapa y uno de una empresa, sin coordinación; lo de la Secretaría sale idéntico.
  Sustituye lo que D186 y D187 decían de vigencia, contrato, tipos y coordinación fuera de SEDEMA.
- **D189. Áreas de la Secretaría e instituciones sólo desde Catálogos (bloque 126).** Liber,
  30-09-2026. 1) El catálogo de áreas —sólo para cuentas de SEDEMA— es DGSANPAVA, Oficina de la
  Secretaría, Sistema de Información Ambiental y DGEIRA. Sustituye a «Dirección de Infraestructura
  Verde» y «Coordinación del SIA» (ésta se renombra a «Sistema de Información Ambiental»); en un
  teléfono con capturas, las cuentas del área retirada pasan a DGSANPAVA. 2) Las instituciones nuevas
  —de Gobierno de la CDMX, empresas y organizaciones civiles— ya no se crean desde «Dar de alta» con
  «Agregar otra…»: las agrega la Administración global, a solicitud, en Catálogos › Instituciones
  («Agregar institución»: tipo, nunca Alcaldía, y nombre; la clave la pone el sistema). Así nadie
  crea duplicados ni nombres mal escritos al dar de alta una cuenta. En el alta sólo se eligen, y el
  campo avisa dónde se agregan las que falten. Sustituye el punto 2 de D188.
- **D190. Una cuenta de prueba por tipo y reinicio de los datos de prueba (bloque 127).** Liber,
  30-09-2026: «rehaz los usuarios de prueba, quiero uno por tipo; todos los datos que existan, en un
  teléfono o en el código, por el momento son de prueba». 1) Siete cuentas de arranque: en la
  Secretaría, una por perfil (Administración global, Coordinación, Cabo); fuera, un cabo por tipo
  de institución (Alcaldía Iztapalapa, PAOT, Green Cover, Reforestamos México), sin área ni
  coordinación. 2) La entrada de prueba las ofrece en ese orden; las cuentas de los datos de
  demostración van aparte, en el grupo «Datos de demostración». 3) Reinicio: un teléfono con un sello
  anterior a `SELLO_REINICIO` (2026-09-30-usuarios) vuelve a empezar aunque tenga capturas —se quitan
  árboles, jornadas, demostración y envíos simulados; los folios simulados no retroceden— y lo avisa.
  Con sellos posteriores se vuelve a conservar lo capturado (D149).
- **D191. Programas por institución y cierre de empresas privadas (bloque 128).** Liber, 30-09-2026.
  1) «Palmeras y compensaciones» se separa en dos programas para todos: **Palmeras** (`PALMERAS`, el
  mismo `p-palmeras`) y **Compensaciones** (`COMPENSACIONES`, nuevo). 2) Una empresa privada sólo
  puede elegir **Palmeras** al iniciar o editar una jornada; las demás instituciones, todos los
  programas. La regla vive en `CONFIG.PROGRAMAS_POR_TIPO_INSTITUCION`, por clave de programa, y se
  comprueba también al guardar. 3) En «Datos de cierre» de una jornada de empresa privada no se piden
  Personal participante ni Personal de apoyo (tampoco chófer ni vehículo, como a toda institución de
  fuera); las demás instituciones de fuera sí los capturan. En un teléfono con capturas, el programa
  de arranque se renombra solo y llega «Compensaciones».
- **D192. Coordinación en cada institución, programas por tipo y cierre con personal sólo en SEDEMA
  (bloque 129).** Liber, 30-09-2026. 1) Alcaldías, Gobierno de la CDMX, empresas privadas y
  organizaciones civiles tienen cuentas de **cabo** y de **coordinador**; la Administración global
  sigue siendo sólo de SEDEMA, igual que el área. El cabo depende de un coordinador de su misma
  institución, que ve, corrige y supervisa lo de sus cabos y nunca lo de otra institución.
  Sustituye lo que D188 y D190 decían de «sin coordinación fuera de SEDEMA». 2) Programas: SEDEMA,
  todos; alcaldías, Gobierno de la CDMX y organizaciones civiles, **Reforestación Urbana**; empresas
  privadas, **Palmeras** (`CONFIG.PROGRAMAS_POR_TIPO_INSTITUCION`). Un programa nuevo queda sólo
  para SEDEMA hasta sumarlo a esa lista. Cuando la institución tiene uno solo, al iniciar la jornada
  ya viene elegido (matiza D130). 3) **Jornadas de voluntariado** sale del catálogo: en un teléfono
  con capturas se desactiva si alguna jornada o árbol lo usa, y si no, se quita. Las jornadas de la
  demostración que lo usaban pasan a Compensaciones. 4) «Datos de cierre»: Personal participante,
  Personal de apoyo, Chófer y Vehículo sólo en jornadas de SEDEMA; las demás instituciones capturan
  encargado, observaciones y hora, y su reporte no imprime personal ni vehículo aunque la jornada
  los traiga de antes. Sustituye el punto 3 de D191. 5) «Institución que ejecuta» aparece en todos
  los reportes, también en los de SEDEMA. 6) Cuentas de prueba: once (tres de SEDEMA y, por tipo de
  institución, un coordinador y su cabo); sello de reinicio `2026-09-30b-coordinacion`.
- **D193. Quién usa cada programa se marca en Catálogos (bloque 130).** Liber, 30-09-2026, sobre la
  propuesta M307. La regla de programas por tipo de institución deja la configuración y pasa al
  catálogo: cada programa guarda `tipos_organizacion`, la lista de tipos de institución (Alcaldía,
  Gobierno de la CDMX, Empresa privada, Organización civil) que, además de SEDEMA, pueden elegirlo al
  iniciar o editar una jornada. SEDEMA puede usar todos. La Administración lo marca con botones en
  Catálogos › Programas («Quién puede usarlo»), y la lista lo muestra («SEDEMA · Alcaldía…» o
  «Sólo SEDEMA»). Un programa nuevo empieza sólo para SEDEMA. De arranque se conserva lo de D192.
  Al abrir, un programa sin el dato recibe el de arranque o, si lo agregó la Administración, vacío.
  Quitar un tipo no cambia las jornadas que ya usan el programa: al editarlas lo conservan.
  Sustituye `CONFIG.PROGRAMAS_POR_TIPO_INSTITUCION` (D191, D192).
- **D194. Datos de demostración con todas las instituciones, perfiles y programas (bloque 131).**
  Liber, 30-09-2026: «que tenga datos de todos los perfiles e instituciones, programas». Se agrega
  una tercera pasada por el calendario, con su propia semilla (20260930), así que lo de la
  Secretaría y lo de Iztapalapa y la empresa de demostración salen igual que antes. Registran: los
  cuatro cabos de prueba de fuera y los seis coordinadores (los de prueba de cada institución, el de
  la Secretaría y la coordinación de demostración), éstos con un tercio de lo que captura un cabo; y
  seis cuentas de demostración nuevas: un cabo de PAOT, dos de Reforestamos México y uno de Green
  Cover, cada uno con el coordinador de prueba de su institución, y un cabo de SOBSE y uno de la
  Alcaldía Coyoacán sin coordinación. Cada institución usa sus programas (Reforestación Urbana, o
  Palmeras las empresas), sin personal, chófer ni vehículo fuera de la Secretaría. Así cada una de
  las diez cuentas de prueba que captura tiene datos en Mi avance o Supervisión, y la Administración
  ve el desglose por institución con ocho instituciones. Total aproximado: 1,300 jornadas, 17,000
  árboles, 16 cuentas de demostración. En Supervisión, lo que registra quien coordina cuenta en los
  árboles y aparece en la tabla «Por cabo», pero no en «X de Y cabos trabajaron», que sólo cuenta
  cabos.
- **D195. Configuración de la Administración global (bloque 132).** Liber, 30-09-2026. El menú de
  la cuenta de la Administración global tiene una sola entrada, **Configuración**, en lugar de
  Catálogos y Usuarios. Abre una pantalla con cinco tarjetas (icono, título, para qué sirve y un
  resumen al día): **Usuarios** y **Catálogos**, que siguen siendo sus vistas y vuelven con
  «Configuración»; **Parámetros**, los valores con que el sistema revisa (distancias de los avisos
  de jornada, niveles de precisión del GPS, margen del límite de la Ciudad, espera del GPS, hora de
  atraso, reintento de envío, tamaño de fotografía y renglones por página), leídos de la
  configuración y **sólo para consulta**: en la Fase 2 se cambian en el servidor para todos los
  teléfonos a la vez; **Registro de cambios**, lo que la bitácora dice de cuentas y catálogos (qué,
  sobre qué, quién y cuándo, con los campos cambiados), con filtros por tipo y por persona, de 10 en
  10, sin poder modificarse; y **Acerca del sistema** (versión, datos de prueba o reales, base del
  dispositivo, acceso, versión y corte de cada capa, mapa base, pendientes de envío y espacio usado).
  Coordinación y cabos no la tienen ni la abren llamándola directamente. Los datos de demostración
  se quedan en el pie (Liber).
- **D196. Catálogo de especies en Excel y carga masiva del histórico (bloque 133).** Liber,
  30-09-2026. 1) Catálogos › Especies tiene «Descargar en Excel»: las especies activas e inactivas
  con todos sus campos y cuántos usos tienen. 2) Configuración tiene la tarjeta **Carga masiva**,
  para subir de una vez los árboles plantados antes del sistema, de los que sólo se tiene latitud,
  longitud, nombre científico, fecha de plantación, programa, tipo de institución e institución
  (resuelve la decisión pendiente 5: el histórico se carga **por árbol**). Pasos: plantilla en
  Excel (con instrucciones y las listas válidas), revisión renglón por renglón sin guardar nada, y
  carga al confirmar. Se aceptan Excel (.xlsx) y CSV (coma o punto y coma); el Excel se escribe y
  se lee sin biblioteca externa. Reglas (Liber): los árboles se agrupan en **jornadas cerradas
  automáticas**, una por institución, fecha, programa y alcaldía, llamadas «Carga histórica ·
  alcaldía»; quedan **a nombre de quien carga**; una especie que no está en el catálogo
  **rechaza el renglón**, con el aviso de darla de alta; un programa que hoy no tiene marcado el
  tipo de institución **entra con aviso**. También rechazan el renglón: coordenadas que no son
  número o fuera de la Ciudad, fecha no válida o futura, programa, tipo o institución inexistentes,
  y el renglón repetido (mismo punto, especie y fecha). Hasta 20,000 renglones por archivo. Los
  renglones con problemas se descargan en Excel para corregirlos. Todo entra en una sola
  transacción. Cada jornada lleva `carga_id` (campo nuevo, la clave del lote); no se cuenta como
  «sin reporte» y sus avisos quedan revisados. Con datos de prueba el folio se emite al cargar.
  La bitácora guarda cada jornada, cada árbol y el lote (entidad nueva `carga`), que se ve en el
  Registro de cambios. Lo cargado lo ve la Administración global; las cuentas de la institución
  ven sólo lo que capturan ellas (está a nombre de quien carga).
- **D197. «Lejos del resto» frente al árbol más cercano y aprobar todos los puntos (bloque 134).**
  Liber, 01-10-2026, con datos reales: en una jornada con dos grupos (una banqueta y el parque de
  enfrente) todo el grupo chico salía «lejos del resto · a 210–240 m» aunque sus árboles estaban
  juntos, porque se medía contra la mediana de todos los puntos, que caía en el grupo grande.
  1) «Lejos del resto» se mide ahora contra el **árbol más cercano** de la jornada: sólo se marca
  el árbol que no tiene ningún otro a menos de `FUERA_M` (150 m), y el aviso dice «a N m del más
  cercano». Sigue pidiéndose con tres o más árboles. 2) En la conciliación de la ficha, con dos o
  más puntos por revisar, **«Marcar los N como revisados»**: pregunta antes, dice cuántos de cada
  aviso, queda en la bitácora con los números de los puntos y se deshace. «Está bien» por árbol se
  queda. 3) «Posible duplicado» sigue en 5 m (Liber). Los avisos nunca impiden cerrar ni generar el
  reporte.
- **D198. Buscar jornadas por nombre y filtrar por revisión (bloque 135).** Liber, 01-10-2026. Jornadas
  tiene un campo «Buscar por nombre» arriba de los filtros. Filtra mientras se escribe, sin distinguir
  mayúsculas ni acentos, y cada palabra tiene que estar en el nombre, en cualquier orden («parque norte»
  encuentra «Parque Hundido, sección norte»). Al lado, el filtro «Revisión» deja ver: Todas · Con algo
  por atender (cualquiera de las dos siguientes) · Con puntos por revisar (avisos de calidad sin marcar
  como revisados) · No cuadran con lo previsto (cerradas con un número de árboles distinto al previsto)
  · Sin pendientes. Usa los mismos criterios que la conciliación de cada jornada. Búsqueda y revisión se
  combinan con el periodo y los demás filtros. Sin coincidencias, el aviso dice lo buscado o el estado
  elegido, y «Ver todas» limpia las dos.

- **D199. La carga masiva reconoce lo ya cargado y se puede deshacer (bloque 136).** Liber, 01-10-2026,
  hallazgo H2 de la auditoría integral. Al revisar un archivo, cada renglón se compara con los árboles
  que ya están en el sistema por su huella: punto con seis decimales, especie, fecha e institución (la
  de su jornada). Un renglón que empata con un árbol guardado no entra y dice si ese árbol se cargó
  antes o se registró en campo; cada árbol guardado empata con un solo renglón, así que si el archivo
  trae más renglones iguales de los que hay guardados, los de más se revisan como nuevos (la regla de
  repetidos dentro del archivo sigue igual). Los eliminados no cuentan. Si todos los renglones ya
  estaban, el resumen dice que el archivo ya se había cargado. En la misma pantalla, «Cargas hechas»
  lista cada lote (fecha, archivo, árboles, jornadas, quién) con «Deshacer carga»: pide confirmar,
  dice cuántos árboles y jornadas quita y avisa lo editado o agregado después; al confirmar quita en
  una transacción las jornadas del lote y todos sus árboles, y la bitácora agrega un renglón
  `ELIMINADO` de la entidad `carga` («Carga deshecha del archivo…»). El lote queda tachado, sin botón,
  y el archivo se puede volver a cargar. El Registro de cambios lo muestra como «Carga masiva
  deshecha». El campo del archivo se vacía al leerlo, para que el mismo archivo corregido se pueda
  elegir otra vez.

- **D200. Filtros por especie, programa, alcaldía e institución; catálogo de instituciones con buscador
  (bloque 137).** Liber, 01-10-2026. En «Más filtros»:
  · Registros: especie (con «Otra especie»), programa y alcaldía para todos; tipo de institución e
    institución sólo para la Administración global, la única cuenta que ve más de una institución.
  · Jornadas: alcaldía (la de la jornada o la de cualquiera de sus árboles) para todos; tipo de
    institución e institución para la Administración global.
  Tipo e institución son dependientes: el tipo acota la lista de instituciones, elegir una institución
  pone su tipo y cambiar el tipo quita la institución de otro tipo. Las listas sólo traen lo que hay
  en lo que la cuenta ve. La institución de un árbol es la de su jornada. Liber pidió los filtros de
  institución para «administrador global y cabo»: el cabo sólo ve su institución, así que recibe
  alcaldía (y, en Registros, especie y programa); si quiere también el tipo y la institución, se
  muestran sin más. En Registros cada filtro tiene su ficha con ×; la de institución quita tipo e
  institución a la vez. «Quitar filtros» y «Ver todas» limpian todo. El resumen del acordeón enumera
  lo disponible («año, mes, cabo, especie, programa, alcaldía e institución») o lo elegido.
  Catálogos › Instituciones: buscador por nombre o clave (sin acentos) y filtro por tipo; la lista
  va agrupada por tipo, en el orden de los tipos, y por nombre. En toda fila de filtros con botones
  (Usuarios, Catálogos) los campos quedan alineados por abajo: sin margen inferior propio.

- **D201. Paginador con botones de página y «Resultados por página» (bloque 137).** Liber, 01-10-2026,
  con una imagen de referencia. Jornadas, Registros, Reportes y el Registro de cambios usan el mismo
  paginador: «Mostrando 11–20 de 85 jornadas»; «‹ Atrás», las páginas como botones y «Siguiente ›»;
  y «Resultados por página» con 10, 25, 50 o 100. Siempre se ven la primera y la última página, la
  actual (marcada) y sus vecinas, con «…» donde se saltan: siete lugares en pantalla ancha y cinco en
  teléfono, donde Atrás y Siguiente quedan sólo con su flecha. Cambiar el tamaño vuelve a la primera
  página y cada lista lo recuerda en el teléfono. Con una sola página quedan el texto y el tamaño; con
  10 resultados o menos no hay paginador. Sustituye la lista desplegable «Página N de M» de D178.

- **D202. Listas de filtro que dependen de las demás; Supervisión con el alcance de cada cuenta;
  «Quién registró» (bloque 138).** Liber, 01-10-2026, auditoría de filtros (F1, F2, F6, F9, F10).
  · En Registros, Jornadas y Supervisión cada lista ofrece sólo los valores que existen entre lo que
    pasa los demás filtros de lista (`SRP.util.facetas`): con PAOT elegida, «Quién registró» y
    Alcaldía traen sólo lo de PAOT. El periodo no cuenta para las listas, para que no cambien al
    moverse de fecha. Tipo de institución e institución se calculan juntos y siguen encadenados;
    al volver la institución a «Todas» su tipo queda elegido (se sube un nivel: todas las de ese tipo).
  · Lo elegido no se quita solo: si otra elección lo deja sin resultados, sigue elegido (con su
    nombre en la lista) y el aviso de vacío ofrece quitar filtros.
  · Supervisión: alcaldías y programas salen de las jornadas de la cuenta, ya no de la capa ni del
    catálogo completo (la coordinación de Iztapalapa veía 16 alcaldías; su cabo, 4 programas).
    Agrega tipo de institución, dependiente de institución, sólo para la Administración global; el
    cálculo de indicadores y el título del informe lo respetan. El resumen dice «alcaldía y programa».
  · La lista «Cabo» se llama «Quién registró» en Registros, Jornadas, Reportes, Galería y
    Supervisión, y la coordinación o la Administración llevan su perfil entre paréntesis. La ficha
    de Registros dice «Registró: …».
  · Registro de cambios: la primera opción de «Sobre» dice «Todo».

- **D203. Sustituir un árbol perdido; duplicados a 4 m (bloque 139).** Liber, 01-10-2026.
  · «Sustituir» (tuerca del árbol en Registros y en la ficha de la jornada, y botón del detalle) pide
    por qué se sustituye: Vandalismo, Impacto vehicular, Robo, Muerte u Otro (este último pide
    escribirlo). Luego abre el formulario «Sustituir árbol» en la **jornada del árbol perdido**
    (Liber): si está cerrada se reabre, como con «Registrar árbol»; la especie empieza igual y se
    puede cambiar. Puede hacerlo quien captura y alcanza al árbol (cabo y coordinación); la
    Administración global no captura.
  · Al guardar, en una sola operación, el sustituto entra con `sustituye_id`, `motivo_sustitucion` y
    `motivo_sustitucion_otro`, y el perdido pasa a estatus `sustituido` con `sustituido_por_id`; cada uno
    lleva su renglón de bitácora (acción nueva `SUSTITUIDO`). El perdido deja de listarse y de
    contar; el sustituto **suma como plantado** (Liber) y Supervisión, el informe PDF y la tabla CSV lo
    dicen aparte, por motivo. Como su jornada no cambia, la conciliación de previstos sigue cuadrando.
  · El sustituto se pinta en **morado** (`--sustituto`, Liber) en el mapa y la lista de la jornada, la
    miniatura y el croquis del reporte, salvo que tenga un aviso por atender; la leyenda lo explica.
    Tarjeta, ficha y detalle llevan la marca «Sustituto · motivo»; el detalle dice a cuál sustituye o
    quién lo sustituyó.
  · Mientras se ubica el sustituto, el perdido no cuenta como «posible duplicado». Si se elimina el
    sustituto, el perdido vuelve a `activo`; si se deshace, vuelve a quedar sustituido.
  · La fecha de plantación del sustituto es la de su jornada (regla de D151); el día real de la
    sustitución queda en su `fecha_registro` y en el historial.
  · «Posible duplicado» pasa de 5 m a **4 m** (`JORNADA.DUPLICADO_M`, Liber); la regla S-05 del
    servidor usa el mismo piso.

- **D204. Cada árbol con su fecha; jornada de varios días; relevo de cabo (bloque 140).** Liber, 01-10-2026.
  Las tres decisiones las tomó Liber: el árbol lleva la fecha del día en que se plantó, también el
  sustituto, con la fecha de la sustitución elegida al sustituir; en un relevo, cada árbol queda con
  su autor, la jornada con su titular y el relevo en la bitácora; el relevo lo hace la coordinación.
  Sustituye a la regla de D119 y D151 según la cual el árbol heredaba la fecha de su jornada, y a la
  línea de D203 sobre la fecha del sustituto.
  · `jornadas.fecha` es el día en que empieza la jornada. Cada árbol lleva su `fecha_plantacion`, entre
    ese día y hoy. Una jornada puede seguir abierta varios días: «Nuevo registro» enseña «Fecha de
    plantación» sólo cuando la jornada empezó antes de hoy. El día que se inicia (también si se inicia
    con una fecha pasada, para capturar lo atrasado), el árbol arranca con la fecha de la jornada; los
    días siguientes, con la de hoy. Lo elegido se conserva para el árbol siguiente de esa jornada, a
    la vista. Al guardar en una jornada de otro día se confirma una vez por sesión, diciendo con qué
    fecha queda el árbol. El aviso al entrar ya no pide cerrarla: dice que puede seguir en ella.
  · Franja, lista y ficha de Jornadas, «Cambiar jornada» y el reporte PDF dicen los días («28-SEP-2026
    al 01-OCT-2026»); en la ficha, los puntos de otro día llevan su fecha, y en el PDF la tabla de
    ejemplares suma la columna «Fecha» cuando hay más de un día.
  · Editar la fecha de la jornada: la toman los árboles plantados el día de inicio; los de otros días
    conservan la suya, y la jornada no puede empezar después de ninguno de ellos. Mover un árbol: si
    era del día de inicio, toma la fecha de la jornada nueva; si no, conserva la suya (nunca antes del
    inicio de la nueva). Restaurar: conserva la suya, salvo que la jornada ahora empiece después.
  · Sustituir pide «Fecha de la sustitución»: hoy de inicio, no antes de la plantación del árbol
    perdido ni después de hoy. Es la fecha de plantación del sustituto y se puede corregir al editarlo.
  · Supervisión, «Mi avance», informes y CSV cuentan cada árbol en el periodo de su fecha de
    plantación. Una jornada es del periodo si empezó en él o si tiene árboles plantados en él; el
    avance contra lo previsto es contra todos los árboles de la jornada, porque la meta es suya. Los
    árboles de la tabla por jornada son los del periodo, para que sumen el total.
  · Relevo: la coordinación, en la ficha de una jornada abierta de su cuadrilla, toca «Relevo de cabo»
    y elige a otro cabo activo de su cuadrilla y de la institución de la jornada (o se la devuelve al
    titular). Campos nuevos en `jornadas`: `relevo_id` (quién registra ahora; nulo, el titular) y
    `relevos` (cada relevo: a quién, cuándo y quién lo hizo). Bitácora con acción nueva `RELEVO`. El
    titular (`cabo_id`) no cambia; deja de poder registrar en ella mientras dure el relevo, pero la
    sigue viendo y puede cerrarla.
  · Registra en una jornada sólo quien la tiene a su cargo (permiso nuevo `jornada.registrar`); la
    sustitución sigue registrando en la jornada del árbol perdido aunque la tenga otro. Quien estuvo
    en un relevo ve la jornada y todos sus árboles, pero sólo edita los suyos. Cada árbol queda con
    su autor: Supervisión cuenta a cada cabo sus árboles; las jornadas, la meta y los pendientes
    siguen siendo del titular. «Quién registró» encuentra la jornada por el titular o por cualquier
    cabo con árboles en ella. El reporte dice «Relevo de cabo: nombre, desde el día».
  · La Administración global no hace relevos (no coordina cuadrillas); el cabo tampoco.
  · Etapa 1: el relevo se modela en el teléfono, como el resto del trabajo en equipo. Que la jornada
    llegue al teléfono del cabo que la recibe es del servidor (S-13, FASE2-Y-TRASPASO).

- **D205. La misma zona de filtros en todos los módulos; aviso del relevo (bloque 141).** Liber, 01-10-2026.
  Cierra M331 y M332 de la auditoría de filtros (F3, F4, F5, F7, F8, F11).
  · Zona compartida `SRP.zonaFiltros` (`js/filtros.js`): encabezado «Filtrar» con «Quitar filtros»,
    fichas de lo que está filtrando (cada una con su ×), buscar, los atajos Todas · Hoy · Un día · Un
    periodo y «Más filtros» con año, mes y las listas de la vista. Las listas dependen unas de otras
    (D202) y lo elegido se queda aunque ya no tenga resultados. «Quitar filtros» ofrece deshacer.
  · **Reportes** la usa: buscar por nombre, periodo y, en «Más filtros», si el reporte ya se generó,
    quién registró, programa, alcaldía y, para la Administración global, tipo de institución e
    institución. Antes sólo tenía Todas · Hoy · Un día y «Quién registró».
  · **Fotografías** la usa: buscar (especie, jornada o colonia), periodo, jornada (las de las fechas
    elegidas), quién registró, especie, programa, alcaldía e institución.
  · **Jornadas** suma el filtro de programa, las fichas y «Quitar filtros». **Supervisión** dice «Un
    periodo» en lugar de «Rango» y «Más filtros:» en lugar de «Filtros:», y lleva fichas y «Quitar
    filtros» de sus listas (el periodo no es un filtro que se quite: siempre hay uno).
  · **Usuarios** filtra por perfil y por tipo de institución, encadenado con la institución.
  · **Registros** conserva su panel plegable en teléfono (D100, D105): sus fichas se ven con el panel
    plegado. En las demás vistas no hay panel que plegar y las fichas se ven siempre.
  · **Aviso del relevo** (Liber): al entrar, quien recibió una jornada en relevo, quien dejó de
    registrar en una o el titular al que se la devolvieron lo lee en una ventana con «Entendido»: qué
    jornada, quién la tiene, quién hizo el relevo y cuándo. Sale una vez por relevo; lo leído se
    recuerda por cuenta en el dispositivo (`srp_relevos_vistos_<cuenta>`). En la Etapa 1 aparece en
    el equipo donde se hizo el relevo; que llegue al teléfono del otro cabo es del servidor (S-13).
  · Sustituir un árbol plantado hoy: no hay otro día que elegir; el campo de fecha queda fijo en hoy
    y dice por qué, en lugar de un calendario con todos los días apagados.

- **D206. Colonias prioritarias para reforestar (bloque 142).** Liber, 01-10-2026.
  Liber entregó la capa de su modelo de priorización (2,243 colonias, prioridad de Muy Baja a Muy
  Alta) y decidió: se dibujan los cinco niveles; del original se publican sólo colonia, alcaldía y
  prioridad (marginación CONAPO, estrato IDS, población y pobreza NBI se quedan en `originales/`,
  que no se publica); la capa va en Nuevo registro, en la ficha de la jornada y en Supervisión; y
  Supervisión cuenta los árboles por nivel.
  · `assets/capas/capa-prioritarias.js` sale de `originales/colonias_prioritarias_reforestacion.geojson`
    con `herramientas/generar_capas.py` (versión `priorizacion-2026-10-01`); viaja con la aplicación,
    así que se ve sin señal.
  · Es **capa de referencia**: no deriva ningún dato que se guarde. La prioridad del punto se calcula
    al mostrarla (`SRP.prioritarias.de`), con el polígono más pequeño cuando hay solape; fuera de la
    capa, «Sin dato». El registro no gana campos.
  · Un solo color, más intenso a mayor prioridad (`--pri-0` a `--pri-4`), para no depender de varios
    tonos; la leyenda y el texto dicen el nivel. La capa va debajo de los puntos y no atiende
    toques: no estorba al colocar el árbol. El botón «Colonias prioritarias» bajo el mapa la enciende
    o la apaga; arranca encendida y lo elegido se recuerda en el dispositivo.
  · Nuevo registro: campo de lectura «Prioridad de reforestación de la colonia» («Alta · Vicente
    Guerrero»). Ficha de la jornada: «Colonias prioritarias: 5 en prioridad alta y 2 en media».
  · Supervisión: apartado «Por prioridad de la colonia» con la cifra de árboles en prioridad alta o
    muy alta, la tabla por nivel y el mapa de colonias; el informe PDF lleva el mismo apartado y la
    tabla CSV, la columna «Prioridad de reforestación de la colonia».
  · Límites de la capa recibida, dichos en pantalla y anotados para el SIA: sus colonias no son las
    unidades territoriales del IECM con que se reporta; sus polígonos son simplificados (15 vértices
    en promedio) y se enciman en 6.5 km², así que cerca de un límite la prioridad es aproximada.
    Por decidir en la Fase 2: si la prioridad se congela con el árbol o se recalcula con la capa
    vigente (FASE2, fila 19).
  · De paso: tras «Iniciar jornada» el mapa de Nuevo registro vuelve a medir su caja; se quedaba sin
    tamaño hasta volver a entrar a la vista.

- **D207. La prioridad en la jornada y en todos los informes (bloque 143).** Liber, 01-10-2026.
  Liber pidió que todos los informes muestren la priorización y que la jornada la marque y la muestre.
  · **Prioridad de la jornada:** el nivel donde cayó la mayoría de sus árboles; en empate, el más
    alto; sin árboles con dato, la de su punto de ubicación (`SRP.prioritarias.deJornada`). Se dice
    «Prioridad alta» y, si no todos sus árboles cayeron ahí, «(8 de 10 árboles)». No se guarda: se
    calcula con la capa vigente, como la del árbol (D206).
  · **Dónde se ve:** al iniciar la jornada, «Prioridad de reforestación de la colonia» al detectar la
    ubicación; en la franja de la jornada activa; en la tarjeta de la lista de Jornadas y de Reportes,
    con su muestra de color; en el encabezado de la ficha; y en cada punto de la ficha.
  · **Filtro:** «Prioridad de la colonia» en «Más filtros» de Jornadas y de Reportes (cinco niveles y
    «Sin dato»), con su ficha.
  · **Reporte de la jornada** (vista previa y PDF): «Prioridad de reforestación», «Árboles por
    prioridad de la colonia» y la columna «Prioridad» en la tabla de ejemplares; la nota al pie de
    la tabla dice de dónde sale y que cerca de un límite es aproximada.
  · **Informe de Supervisión** (PDF): además del apartado «Por prioridad de la colonia» (D206), la
    tabla de jornadas lleva la columna «Prioridad»; la lista de jornadas en pantalla también la dice.
    La tabla CSV ya trae la prioridad de cada árbol.

- **D208. Paleta de prioridades (bloque 144).** Liber, 01-10-2026.
  La paleta de las colonias prioritarias es la del modelo de priorización, fijada por Liber:
  Muy alta `--p4` #7F1D12, Alta `--p3` #C2421B, Media `--p2` #E88A2E, Baja `--p1` #F4C56E y Muy baja
  `--p0` #F9E7BF. Sustituye al tono único de D206 (`--pri-0` a `--pri-4`). Vale para la capa en los
  tres mapas, las leyendas y las muestras de color de tarjetas y puntos. El nivel se sigue diciendo
  con texto en todos lados.

- **D209. Controles de la capa de prioridades sobre el mapa (bloque 145).** Liber, 01-10-2026.
  La capa de colonias prioritarias se maneja desde un botón de capas en la esquina superior derecha
  del mapa (44 × 44), que abre un panel con: el interruptor «Colonias prioritarias», una casilla
  por nivel (Muy alta a Muy baja) con su muestra de color, y la opacidad (10 a 100 %, de 5 en 5).
  Sustituye a la casilla que estaba debajo del mapa.
  · **Dónde:** en los tres mapas: Nuevo registro, la ficha de la jornada y Supervisión. En
    Supervisión la capa es el mapa mismo: no lleva interruptor, sí niveles y opacidad.
  · **Qué se recuerda:** encendido, niveles y opacidad, en el equipo (`srp_capa_prioritarias`), por
    grupo de mapas: los de campo comparten un ajuste (opacidad inicial 45 %) y Supervisión tiene el
    suyo (90 %). Es preferencia de pantalla: no cambia ningún dato ni ningún informe.
  · **Leyenda:** bajo el mapa, sólo con los niveles visibles. Escape cierra el panel; tocar o
    desplazar dentro del panel no mueve el mapa.

- **D210. Origen de la jornada: programada o pedido especial (bloque 146).** Liber, 01-10-2026.
  Una jornada puede venir del programa de trabajo o de un pedido especial de otra instancia (SOBSE,
  una alcaldía, otra dependencia). Es un dato de la jornada, distinto de la institución que ejecuta
  (`organizacion_id`) y del programa: quien pide no es quien planta.
  · **Campos:** `origen` (PROGRAMADA por omisión, o PEDIDO), `solicitante_id` (del catálogo de
    instituciones), `solicitante_otro` (el nombre, cuando la instancia no está en el catálogo) y
    `pedido_descripcion` (opcional). **No se pide oficio ni folio de la solicitud** (Liber).
  · **Captura:** lo marca quien inicia la jornada, en «Origen de la jornada»; se corrige en «Editar
    jornada». Con «Pedido especial» es obligatorio decir quién lo solicita. Al volver a «Programada»
    los datos del pedido se vacían. Las jornadas de carga masiva nacen programadas; una jornada sin
    el dato se lee como programada.
  · **Dónde se ve:** «Pedido especial · SOBSE» en la franja de la jornada activa, en las tarjetas de
    Jornadas y de Reportes y en el encabezado de la ficha; en el reporte de la jornada, «Pedido
    especial solicitado por» y «Descripción del pedido».
  · **Filtro «Origen»** en «Más filtros» de Jornadas, Reportes y Supervisión: Programada, Pedido
    especial (todos) y cada solicitante.
  · **Supervisión e informe:** apartado «Pedidos especiales» (cuántas jornadas y árboles del periodo
    fueron a solicitud de otra instancia, y de quién), sólo si hubo alguno; el CSV lleva origen,
    solicitante y descripción por árbol.
  · Una institución que solicita alguna jornada cuenta como usada: no se elimina del catálogo.

- **D211. El panel de la capa de prioridades cabe en el mapa del teléfono (bloque 147).** Liber, 01-10-2026.
  En el teléfono el panel de D209 se salía del mapa por abajo y la opacidad no se alcanzaba. Ahora se
  abre al lado del botón (no debajo), con los niveles en dos columnas y la opacidad en un renglón:
  mide unos 200 px de alto y cabe en el mapa más bajo (240 px) y en el teléfono más angosto (320 px).
  Al abrirse toma como máximo el alto y el ancho del mapa; si aun así no cupiera, se desplaza por
  dentro. Nueva herramienta `pruebas/auditoria_css.py`: auditoría de la hoja de estilos (norma,
  tokens, limpieza y estilos fuera de la hoja); sólo lee.

- **D212. Limpieza de la hoja de estilos y su norma de medidas (bloque 148).** Liber, 01-10-2026.
  Resultado de la auditoría de CSS. La hoja queda con la norma comprobable por `pruebas/auditoria_css.py`,
  que ahora corre dentro de `pruebas/auditoria.py` y falla si algo se sale.
  · **Medidas con token:** espacios `--e-*` (se agregan `--e-15`, 6 px, y `--e-25`, 10 px), letra
    `--t-*` (se agrega `--t-xxs`, 12 px), radios `--radio*` (se agregan `--radio-chico` 6 px,
    `--radio-min` 2 px y `--radio-grande` 18 px), capas `--z-*` (escala nueva, con los mismos
    valores que había) y duraciones `--dur-rapida` y `--dur-media`.
  · **Quedan escritas, a propósito:** las medidas propias de un componente (altos de control,
    iconos, mapas), las relativas a la letra (em) y los ajustes de hasta 3 px.
  · **Una regla por selector:** lo común a varios va en un grupo y lo propio de cada uno, en su regla,
    junto a su grupo («h1, h2 {…}» y enseguida «h1 {…}»). Esa forma se conserva: repetir las
    declaraciones en cada selector sería peor. Lo propio que estaba lejos de su grupo se llevó a su regla.
  · **Bloques idénticos:** se unen los del mismo componente (tres casos). Los de componentes distintos
    (once) se dejan: unirlos ataría componentes sin relación; la auditoría los lista «para saber».
  · **Fuera:** tres clases sin uso (`.aviso-envio`, `.campo-doble-fijo`, `.filtros-fila`) con sus siete reglas.
  · **Lo que cambia a la vista:** nada perceptible. Comparados los estilos calculados de todos los
    elementos en 114 pantallas (teléfono, tableta y escritorio, tres perfiles y los catorce diálogos),
    sólo cambian seis ajustes de 1 px o menos al entrar a la escala (un relleno de 7 a 8 px, una
    separación de 5 a 4 px, una letra de 12.8 a 13 px, una sangría de lista) y radios que se ven igual.
  · **No se tocó:** los seis selectores de cuatro niveles (tablas rayadas y contraste alto: son así por estructura).

- **D213. Sin conexión: versión nueva completa, pendientes a la vista y árbol a medias (bloque 149).** 02-10-2026.
  Resultado de la auditoría integral del 02-10-2026 (hallazgos A-07, M-19, M-23 y B-39). Se corrige en el
  teléfono lo que seguirá igual cuando exista el servidor; el alcance por cuenta, los permisos, el folio
  y la bitácora se dejan escritos como reglas del servidor (S-15 a S-18), porque ahí se impondrán.
  · **Versión nueva sin quedarse a medias:** el teléfono sigue con su versión guardada mientras la nueva
    no esté completa. La página guardada pregunta a la red qué versión está publicada y, si es otra, pide
    instalar su worker; éste baja todos los archivos y sólo entonces toma el control. Si la descarga se
    corta, no cambia nada y se reintenta al volver a la app o al recuperar la señal. La versión nueva se
    aplica sola con una recarga cuando no interrumpe: sin ventana abierta, sin árbol a medias y sin edición.
  · **Pendientes a la vista sin señal:** al guardar sin señal el indicador dice cuántos registros esperan
    envío; antes seguía en «Al día».
  · **Un envío a la vez:** dos avisos seguidos de «volvió la señal» ya no envían dos veces ni gastan dos
    folios por árbol (la marca del envío en curso se ponía después de una espera).
  · **El árbol a medias no se pierde:** punto, especie, comentarios, fecha y fotografía se copian en el
    teléfono cada vez que cambian (`srp_borrador_arbol`). Tras recargar, cerrar o volver de la cámara, el
    árbol reaparece al entrar a «Nuevo registro» con la misma cuenta y la misma jornada, y se avisa. Se
    borra al guardar o al descartar. No aplica a ediciones ni a sustituciones.
  · **Botón «atrás» del navegador:** cada sección queda en el historial. «Atrás» cierra la ventana abierta
    o vuelve a la sección anterior; con un árbol a medias no sale de «Nuevo registro» y lo dice.
  · **Iconos de instalación:** los tres iconos del manifiesto se guardan para abrir sin señal.
  · **No se hace en el teléfono:** jornada íntegra tras un relevo, permisos del relevo devuelto, cambio de
    institución de una cuenta, folio inmutable ante escrituras con copia anterior, consulta de eliminados
    y registro de cambios de árboles y jornadas. Quedan como reglas S-15 a S-18 del esquema y filas 21 a 24
    de `FASE2-Y-TRASPASO.md`. Las herramientas de prueba no se restringen: desaparecen con la versión real.
- **D214. Lo que se descarga: tabla sin fórmulas, letra del sistema en el PDF y totales que suman (bloque 150).** 02-10-2026.
  Resultado de la auditoría integral del 02-10-2026 (hallazgos M-13, M-20, B-32 y B-35). Son correcciones
  del teléfono que no cambian con el servidor: los informes y la tabla se arman aquí.
  · **Tabla CSV sin fórmulas:** un texto que empieza con «=», «+», «-», «@», tabulador o retorno sale con un
    apóstrofo delante. Excel lo muestra como texto y no lo calcula ni lo abre como enlace. Las cifras
    (la longitud es negativa) quedan como cifras.
  · **Roboto incrustada en los PDF:** el informe por periodo y el reporte de la jornada se escriben con la
    letra de la pantalla, en normal, negrita y cursiva. Una letra fuera del alfabeto básico (una «ā» en un
    nombre) ya no deforma el renglón. Los tres archivos TTF (latino básico y extendido, unos 32 KB cada
    uno) se leen al generar el primer PDF y quedan guardados para trabajar sin señal. Si no pudieran
    leerse, el PDF sale con Helvetica, como antes. El informe pesa unos 95 KB y el reporte unos 120 KB.
  · **Un solo formato de fecha y de cifra:** el sello del pie y el historial de un registro dicen
    «02-OCT-2026, 12:07 h», la fecha de todo el sistema con hora de 24 horas. «Árboles por jornada» usa
    punto decimal, igual que las demás cifras (coma de millares, punto decimal).
  · **La serie suma su total:** cada jornada cerrada cuenta una vez, en la casilla de su primer árbol del
    periodo. Una jornada de varios días que empezó antes del periodo ya no deja la columna en cero con
    el pie en uno.
  · **Eliminados por día local:** un árbol eliminado después de las 18:00 cuenta en el día en que se
    eliminó, con la misma conversión que las ediciones.
  · **Títulos del informe:** un título de sección no se queda solo al pie de la página; pasa a la
    siguiente junto con su tabla.
- **D215. Jornadas y reporte: un solo inicio, reporte vigente y sustitución que no deja la jornada abierta (bloque 151).** 02-10-2026.
  Resultado de la auditoría integral del 02-10-2026 (hallazgos M-18, M-14 y M-15). Son reglas del
  teléfono que el servidor deberá respetar igual.
  · **Un solo inicio:** dos toques seguidos en «Iniciar jornada» inician una sola jornada; el botón dice
    «Iniciando…» mientras se guarda.
  · **El reporte cuenta al entregarse:** `reporte_en` se fija cuando el PDF se descarga o se comparte. Abrir
    la vista previa guarda los datos del cierre, pero no da el reporte por generado. Si se cancela la hoja
    de compartir, tampoco.
  · **El reporte vale para lo que la jornada tenía:** si la jornada se reabre, o si uno de sus árboles se
    elimina, se restaura, se edita, se mueve a otra jornada (cambian las dos) o se sustituye, `reporte_en`
    vuelve a nulo en la misma operación y la bitácora lo dice («Su reporte deja de estar vigente: …»).
    Reportes y Supervisión la muestran sin reporte hasta que se genere de nuevo. No se agrega un campo:
    la constancia de que hubo un reporte anterior está en la bitácora.
  · **Sustituir en una jornada cerrada:** antes de reabrirla se pregunta, y se avisa si tiene reporte. Al
    guardar el sustituto o al cancelar, la jornada vuelve a cerrarse; ya no queda abierta fuera de las
    cifras de Supervisión.
- **D216. Pruebas que corren en cualquier equipo, textos al día y accesibilidad de los mapas (bloque 152).** 02-10-2026.
  Resultado de la auditoría integral del 02-10-2026 (hallazgos M-22, B-29, B-31 y B-36). Cierra las
  correcciones del teléfono que no dependen del servidor.
  · **Pruebas sin rutas fijas:** `prueba.py`, `auditoria.py` y `revisar.py` ubican el proyecto a partir de
    su propia carpeta y dejan lo que descargan en una carpeta temporal. `SRP_BASE` y `SRP_SALIDA` cambian
    la dirección de la aplicación y esa carpeta. `pruebas/requisitos.txt` lista las cinco bibliotecas. El
    README dice el tiempo real: de 25 a 35 minutos el recorrido completo.
  · **Fecha máxima al día:** el calendario de «Iniciar jornada» toma el máximo cada vez que se muestra;
    con la aplicación abierta de un día para otro ya deja elegir hoy.
  · **Mapas de Supervisión:** dejan de declararse imagen y pasan a ser un grupo con etiqueta, de modo
    que un lector de pantalla alcanza sus controles; la etiqueta remite a la tabla de al lado, que trae
    las mismas cifras.
  · **Indicador de conexión:** se ve igual (32 px) y su área sensible mide 44 px o más de alto.
  · **Textos al día:** el aviso de los datos de demostración dice lo que carga (más de 1,300 jornadas y
    17,000 árboles, de la Secretaría y de otras instituciones); el diccionario dice cinco catálogos; el
    README usa los nombres de pantalla («árboles que se van a plantar», Usuarios en el menú de la
    cuenta). Los comentarios del código ya no nombran a personas.
- **D217. Catálogo propio de solicitantes de pedidos especiales (bloque 153).** 02-10-2026. Decisión de Liber.
  «Quién lo solicita» tomaba el catálogo de instituciones, que es el de quienes ejecutan y tienen
  cuentas; quien pide un pedido especial no planta ni entra al sistema, y la lista no se podía ajustar
  sin tocar cuentas, filtros e informes.
  · **Catálogo `solicitante`**, sexto de la tabla `catalogos`, con `tipo_solicitante`. Se administra en
    Catálogos › Solicitantes: agregar, editar (nombre y tipo), desactivar y, sin uso, eliminar. La clave
    la pone el sistema y no se muestra.
  · **Tipos propios**, lista fija de siete (`SRP.ref.TIPOS_SOLICITANTE`): Alcaldía, Dependencia de
    gobierno, Congreso, Empresa, Organización civil, Escuela y Vecinos. Agrupan la lista y la tabla.
  · **De arranque**, los que dio Liber: las 16 alcaldías sin la palabra «Alcaldía» y en orden
    alfabético, Secretaría de Obras y Servicios (SOBSE), Secretaría de Gestión Integral del Agua
    (SEGIAGUA), Jefatura de Gobierno y Diputadas y diputados. PAOT, Green Cover, Reforestamos y la
    propia Secretaría ya no aparecen como solicitantes.
  · **«Otra instancia» se conserva**: el cabo escribe el nombre si el solicitante no está en el
    catálogo; la Administración lo da de alta después.
  · **El nombre se lee como se guarda**: «Pedido especial · Iztapalapa». En la lista, el grupo
    «Alcaldía» dice de qué se trata.
  · **Lo ya capturado**: al abrir, una jornada cuyo solicitante era una institución pasa al
    solicitante que le corresponde (una alcaldía, SOBSE) o queda escrita con su nombre como «Otra
    instancia». Un teléfono con capturas recibe el catálogo nuevo sin perder nada (sello
    `2026-10-02-solicitantes`).
  · **Sin cambio**: la institución que ejecuta, los filtros «Origen», el apartado «Pedidos
    especiales» de Supervisión, el reporte y el CSV; sólo cambia de dónde sale el nombre.
- **D218. Registrar viendo la jornada: editarla desde la franja, sus árboles en el mapa y aviso al llegar a lo previsto (bloque 154).** 02-10-2026.
  Pedido por Liber al probar el registro en campo.
  · **«Editar jornada» en la franja de «Nuevo registro»:** junto a «Cambiar jornada» y «Cerrar jornada»,
    con el mismo formulario de la ficha de Jornadas y el mismo permiso (`jornada.editar`). Al guardar se
    sigue en «Nuevo registro»; la franja, la fecha y el mapa se ponen al día.
  · **Los árboles de la jornada, a la vista mientras se registra:** el mapa de registro dibuja como punto
    cada árbol activo de la jornada (verde; morado si es sustituto). El marcador de gota queda sólo para el
    árbol que se está ubicando. Al pasar el cursor o al tocar un punto se lee la especie y el folio, y bajo
    el mapa aparece su renglón con «Ver», que abre la ficha del árbol sin salir del formulario.
    Tocar un punto no mueve el marcador. Sólo se dibuja la jornada con que se registra; al corregir un
    árbol, los demás de su jornada. La primera vez que se ve una jornada, el mapa encuadra lo ya plantado.
  · **Aviso al llegar a lo previsto:** cuando el árbol guardado es el último de los previstos, la misma
    confirmación «Registro exitoso» lo dice en un segundo renglón, dura 4 s en lugar de 1.5 y vibra dos
    veces. Es un solo aviso, no dos que se encimen. Después queda escrito en la franja, resaltado, junto a
    «Cerrar jornada»; pasado lo previsto, la franja dice cuántos van de más y el aviso no se repite.
  · **Ficha del registro:** «Editar» y «Sustituir árbol» van uno junto al otro; si no caben, uno bajo el
    otro con su separación.
  · **Fechas con «Hoy»:** los campos de fecha que llevan «Hoy» al lado (inicio de jornada, fecha de
    plantación, editar jornada y sustitución) no enseñan el botón de calendario del navegador: tocar el
    campo abre el calendario. En la sustitución el campo y «Hoy» están siempre disponibles; si el árbol
    perdido se plantó hoy, el calendario sólo ofrece hoy y la ayuda lo dice.
  · **Reporte de jornada sin la gráfica «Ejemplares por especie»:** la tabla «Totales por especie» ya da
    ese dato, con todas las especies. La sección 6 pasa a llamarse «Distribución de las especies» y conserva
    su barra. Modifica D163 y D168 en lo que toca a esa gráfica.
- **D219. Listas que se ordenan, sustituciones a la vista, varios coordinadores por cabo y mapa de colonias intervenidas (bloque 155).** 02-10-2026. Decisión de Liber.
  · **Orden de las listas:** Jornadas, Registros, Reportes y Fotografías traen sobre la lista «Ordenar»,
    con «Lo más reciente primero» (como llegaban) y «Lo más antiguo primero». Se recuerda por lista en el
    dispositivo. No es un filtro: no aparece entre los filtros activos ni lo quita «Quitar filtros».
  · **Sustituciones en la tarjeta de la jornada:** una sexta cifra dice cuántos de sus árboles reemplazan
    a uno que se perdió. Se calcula de los árboles con `sustituye_id`; no se guarda.
  · **Usuarios, etiquetas:** «Cargo» (antes «Cargo y rol») y «Perfil de captura» (antes «Perfil»). Los
    campos siguen llamándose `cargo_rol` y `perfil`.
  · **Un cabo puede tener más de un coordinador:** `usuarios.coordinador_id` se sustituye por la lista
    `usuarios.coordinadores_ids` (vacía si no tiene; todos de su misma institución). Cada coordinador de
    la lista ve, edita y releva al cabo como antes el único. En el alta se marcan en una lista de botones.
    Las cuentas guardadas con el campo anterior pasan a la lista al abrir la base (`normalizar()`); no
    cambia la estructura de la base, así que no hay migración numerada. Modifica D192 en ese punto.
  · **Mapa «Por prioridad de la colonia» (Supervisión y Mi avance):** se pintan sólo las colonias donde
    se plantó en lo filtrado, con el color de su prioridad. Es una sola rampa de color —la de prioridad—;
    la cantidad de árboles no se pinta: va en la etiqueta de cada colonia y en la tabla. Modifica D206
    en lo que toca a ese mapa; en Nuevo registro y en la ficha de la jornada la capa sigue completa.
  · **Pedidos especiales:** el catálogo de solicitantes de arranque suma «Oficina de la Secretaría», que
    va primera en «Quién lo solicita»; el grupo «Dependencia de gobierno» va antes que «Alcaldía». La
    descripción del pedido es obligatoria. Un teléfono con capturas recibe el solicitante nuevo con el
    sello de datos `2026-10-02b-oficina`, sin reiniciar. Modifica D210 y D217 en esos puntos.
- **D220. El reporte se genera en la ficha de la jornada, el cabo descarga sus fotografías y la capa de prioridad se apaga en campo (bloque 156).** 02-10-2026. Decisión de Liber.
  · **Sin sección Reportes:** se quitan la pestaña y la lista de «Reportes de jornada». El reporte se
    genera desde la ficha de la jornada cerrada, con «Generar reporte»: datos del cierre, vista previa y
    PDF, sin salir de Jornadas. Pedir la sección anterior (un «atrás» de una versión vieja) lleva a
    Jornadas. Modifica D134 y D205.
  · **Filtro «Reporte» en Jornadas:** «Generado» o «Sin generar», sobre las jornadas cerradas; va en
    «Más filtros», con su ficha. La tarjeta de una jornada cerrada con árboles dice «Reporte generado …»
    o «Sin reporte todavía».
  · **Fotografías del cabo:** el cabo abre «Fotografías» desde «Mi avance», ve sólo las de los árboles
    que registró y las descarga una por una o todas en ZIP. Cumple M369 y modifica D118.
  · **Capa de prioridad en campo (Nuevo registro y ficha de la jornada):** arranca apagada. Encendida,
    pinta sólo las colonias de la jornada: las de sus árboles y la del punto que se ubica o, sin árboles,
    la de la ubicación de la jornada. La leyenda aparece sólo con la capa encendida. La prioridad del
    punto y de la jornada se siguen diciendo en texto. La preferencia se guarda con otra clave, así que
    todos los dispositivos arrancan con la capa apagada. Modifica D206 y D209.
  · **Encuadre del mapa de registro:** si el mapa no estaba a la vista al entrar, encuadra los árboles de
    la jornada la primera vez que se pinta visible.

- **D221. El origen de la jornada se elige a propósito (bloque 157).** 03-10-2026. Decisión de Liber.
  · **Qué:** «Origen de la jornada» es obligatorio al iniciar una jornada. La lista abre en «Seleccione el
    origen» y la jornada no inicia hasta elegir «Programada» o «Pedido especial».
  · **Por qué:** con «Programada» puesta de antemano, un pedido especial podía quedar registrado como
    programado sin que nadie lo decidiera. Modifica D210.
  · **Lo que no cambia:** al editar, la jornada muestra el origen que ya tiene; las de carga masiva y las
    anteriores sin el dato se leen como programadas.

- **D222. La tarjeta de jornada resume lo normal y marca la excepción (bloque 157).** 03-10-2026. Decisión de Liber, sobre un ejemplo con tres diseños.
  · **Qué:** la tarjeta de la lista de Jornadas deja las seis cajas de cifras. Dice «n de m árboles» con
    una barra de avance (azul en curso, verde completa, ámbar si cerró sin cuadrar), las especies, el
    estado con la hora de cierre, «Reporte: fecha y hora» cuando ya se generó, el lugar, el programa y,
    para coordinación y administración, quién la tiene a su cargo. Lo que pide atención va en marcas que
    sólo aparecen cuando existe: por revisar, faltaron o sobran frente a lo previsto, sustituciones y
    «Sin reporte todavía».
  · **Por qué:** una tarjeta ocupaba la pantalla del teléfono y repetía datos (previstos y registrados ya
    los decía «Completa»; «bien» era el complemento de «por revisar»); los ceros pesaban igual que un
    dato. Las cifras completas siguen en la ficha de la jornada.
  · **Textos:** «Pedido especial · Solicita: …», con «Alcaldía» delante cuando quien pide es una alcaldía,
    y «Colonia de prioridad…»: la prioridad es de la colonia. Modifica D128, D131 y D219 en lo que toca a
    la tarjeta.

- **D223. «Nuevo registro» enseña lo que cambia y pliega lo que no (bloque 157).** 03-10-2026. Decisión de Liber, sobre un ejemplo del flujo.
  · **Qué:** en teléfono la jornada activa deja a la vista su nombre, cuántos árboles van (con barra frente
    a lo previsto) y sus acciones; fecha, lugar, programa, pedido, prioridad y pasos van en «Ver detalle».
    La ficha del punto no aparece hasta que hay punto. La simbología de prioridad dice sólo los niveles
    que el mapa pinta. Comentarios mide un renglón hasta que se usa; la zona de fotografía, lo que un
    botón, y la foto cargada no enseña el nombre del archivo.
  · **Revisión con avisos:** en un árbol nuevo el botón dice «Guardar de todos modos». Si el árbol quedó
    lejos de los demás, el mapa los pinta y se ofrece «Cambiar jornada»; lo capturado sigue en el
    formulario. Al corregir un árbol la revisión no cambia.
  · **Lo que se conserva:** sin avisos el árbol se guarda de una vez (D130), «Registro exitoso» aparece al
    centro sin tapar los toques (D171) y «Guardar» sigue fijo al pie (D96). El aviso de iPhone (D149)
    pasa del primer guardado a la entrada.
  · **Por qué:** la pantalla se recorre por cada árbol; lo que no cambia entre un árbol y otro no debe
    ocupar la primera pantalla. Modifica D119, D138 y D149 en lo que toca a la presentación.

- **D224. Cuarto perfil: Directivo, que ve y no modifica (bloque 158).** 03-10-2026. Decisión de Liber.
  · **Los cuatro perfiles:** el cabo registra y lleva su cuadrilla en campo; el coordinador tiene varios
    cabos, registra y supervisa; el directivo —subdirecciones, direcciones de área y direcciones
    generales, un solo perfil; el cargo los distingue— ve y no registra ni crea jornadas; la
    Administración global (el SIA) configura, lleva catálogos y cuentas, y ve, edita y elimina todo, sin
    capturar.
  · **Alcance del directivo:** en la Secretaría, toda la Ciudad; en otra institución, sólo lo de la suya
    (alcance `institucion`: la jornada por su `organizacion_id`; el árbol, por la institución de quien lo
    capturó).
  · **Qué hace:** Supervisión, Jornadas, Registros y Fotografías en lectura; descarga tablas, fotografías y
    los reportes ya generados. No genera reportes: generar deja marca en la jornada y es de quien la
    lleva. «Descargar reporte» abre la vista previa del reporte tal como quedó y entrega el PDF sin
    escribir nada.
  · **Por qué:** quien dirige necesita ver jornadas, árboles y fotografías reales, no sólo un tablero.
    Modifica D87, que había retirado el perfil de consulta, y D192.

- **D225. Cada catálogo en su tabla, igual en el teléfono y en el servidor (bloque 160).** 03-10-2026. Decisión de Liber.
  · **Qué:** la tabla única `catalogos`, que distinguía seis catálogos con un campo `tipo`, se reparte en
    `programas`, `areas`, `especies`, `vehiculos`, `instituciones` y `solicitantes`, cada una sólo con sus
    campos. La base del teléfono pasa a la versión 8; la migración lleva cada renglón a su tabla antes de
    retirar la anterior. El modelo queda en diez tablas y 152 campos.
  · **Por qué:** de los 20 campos de la tabla única, 11 sólo aplicaban a un catálogo, y la base no podía
    exigir que una especie tuviera nombre científico ni impedir que un árbol apuntara a un vehículo. Con
    tablas distintas en el teléfono y en el servidor haría falta una capa de traducción que alguien
    tendría que mantener. Se hace antes del traspaso al SIA y sin datos reales capturados.
  · **Lo que no cambia:** la sección Catálogos y sus pestañas. En memoria cada renglón lleva `tipo` para
    que la pantalla sepa de qué catálogo es; ese dato no se guarda. La bitácora sigue diciendo `catalogo`
    como entidad: los identificadores no se repiten entre tablas.

- **D226. Menos filtros, y la simplicidad se revisa sola (bloque 161).** 03-10-2026. Decisión de Liber.
  · **Qué:** los filtros bajan de 50 a 37 entre las siete vistas que filtran. El periodo se elige con seis
    atajos —Todas, Hoy, Este mes, Este año, Un día, Un periodo—: las listas de Año y de Mes desaparecen
    de Jornadas, Registros y Fotografías. La institución es una sola lista agrupada por tipo, en lugar de
    dos listas dependientes (Jornadas, Registros, Fotografías, Supervisión y Usuarios). En Jornadas,
    «Pendientes» reúne lo que hay por atender —puntos por revisar, cifras que no cuadran, reporte sin
    generar— y sustituye a «Revisión» y «Reporte»; la prioridad de la colonia se lee en la tarjeta y deja
    de ser filtro. «Origen» se conserva en Jornadas y en Supervisión.
  · **Por qué:** cada filtro se agregó por una razón válida, pero la suma pedía hasta trece decisiones en
    una pantalla de teléfono. Año y Mes repetían lo que ya resuelve «Un periodo»; el tipo de institución
    sólo servía para llegar a la institución.
  · **Regla que queda:** ninguna vista pide más de ocho filtros, y a la vista quedan a lo más cuatro; el
    resto va plegado en «Más filtros». `pruebas/auditoria.py` lo cuenta y falla si se rebasa. Al cerrar
    cada bloque se dice qué se agregó a la pantalla y qué se pudo quitar. Ajusta D128, D129, D167 y D202.

- **D227. Supervisión y «Mi avance» en resumen, con los desgloses plegados (bloque 163).** 03-10-2026. Decisión de
  Liber, sobre un ejemplo con dos opciones; eligió la A.
  · **Qué:** arriba van las cifras (cuatro para quien supervisa, tres para el cabo), «Qué atender», las
    descargas y la gráfica. Cada desglose —por cabo, institución, alcaldía, prioridad de la colonia,
    especie, programa, pedidos especiales y calidad del dato— es un renglón que dice su dato principal y
    se abre al tocarlo. En el teléfono sólo «Por cabo» viene abierto; con ancho, todos. Lo que la persona
    abre o cierra se conserva al cambiar de periodo o de filtro.
  · **Por cabo:** lista a quienes tuvieron jornadas en el periodo; los demás van juntos en un renglón que
    se abre («12 sin jornadas en el periodo»).
  · **Tablas en el teléfono:** renglones con nombre, árboles y porcentaje arriba, y lo demás debajo con su
    etiqueta. Ya no se parten palabras ni se sale una columna de lado.
  · **Jornadas del periodo:** la lista se sustituye por un enlace a Jornadas con el mismo periodo y filtros.
  · **Cabo:** no ve pedidos especiales, eliminados, ediciones ni la tabla CSV; «Calidad del dato» es para él
    «Mis registros» (fotografía, GPS, sustitutos). Conserva los dos mapas, dentro de sus secciones.
  · **Por qué:** la pantalla medía quince pantallas de teléfono para la Administración global y seis para el
    cabo; la mitad eran fichas de cabos, doce de ellos sin jornadas. Todo tenía el mismo peso y las
    descargas quedaban al final.
  · **Lo que no cambia:** los cálculos (`js/indicadores.js`), el informe en PDF y la tabla CSV.

- **D228. Eliminar una cuenta o un valor de catálogo pide escribirlo (bloque 164).** 04-10-2026. Decisión de Liber.
  · **Qué:** la confirmación de lo que no se deshace lleva un campo: para un valor de catálogo hay que
    escribir «ELIMINAR»; para una cuenta, su correo. El botón rojo no se activa hasta que lo escrito
    coincide (sin distinguir mayúsculas ni espacios de los lados); Intro confirma sólo entonces.
  · **Por qué:** un toque de más en el teléfono no debe borrar algo que no vuelve. Escribir obliga a una
    pausa y, en la cuenta, a mirar de quién es.
  · **Alcance:** esas dos eliminaciones y, desde el bloque 165, deshacer una carga masiva, que pide
    escribir «DESHACER»: quita de una vez todos los árboles y jornadas de un archivo. Las demás
    confirmaciones siguen igual; lo que tiene uso sigue sin poder eliminarse y se desactiva.

- **D229. La solicitud es un programa; se retira el origen de la jornada (bloque 166).** 04-10-2026. Decisión de Liber.
  · **Qué:** ya no se pregunta el origen (programada o pedido especial). «Solicitud» es una opción más de
    la lista Programa, la última; al elegirla se piden quién lo solicita, del catálogo de solicitantes, y
    la descripción de la solicitud, obligatoria y en varios renglones (hasta 500 caracteres).
  · **Consecuencia aceptada:** la solicitud sustituye al programa. Sus árboles cuentan en «Solicitud» y
    no en Reforestación Urbana, Palmeras u otro; no se guarda a qué programa habría correspondido.
  · **Filtros:** desaparece «Origen» de Jornadas y de Supervisión; las solicitudes se filtran con
    Programa. Quién solicitó se ve en el desglose «Solicitudes» de Supervisión y en el informe.
  · **Catálogo:** «Solicitud» es un valor del catálogo de programas: la Administración puede renombrarlo
    o desactivarlo. El sistema lo reconoce por su identificador (`p-solicitud`), no por su nombre.
    De arranque lo usa sólo la Secretaría, para que las demás instituciones sigan con su único programa
    ya elegido; la Administración lo abre a otros tipos en Catálogos › Programas › «Quién puede usarlo».
  · **Datos:** `jornadas.origen` se retira y `pedido_descripcion` pasa a `solicitud_descripcion`. La base
    del teléfono sube a la versión 9: la jornada que era pedido especial pasa al programa «Solicitud»,
    con sus árboles, y conserva solicitante y descripción. El modelo queda en 151 campos.
  · **No se carga por archivo:** la carga masiva rechaza el programa «Solicitud», porque el archivo no
    trae quién lo solicita.
  · Sustituye a D210 y D221, y ajusta D217 y D226.

- **D230. Espejo de campos en cada pantalla que escribe; el fondo no se mueve con un diálogo abierto (bloque 166).**
  04-10-2026. Observaciones de Liber en iPhone.
  · **Espejo:** además del formulario del árbol, su detalle y el cierre del reporte, llevan «Campos que
    viajan a la base y no se ven en pantalla» Iniciar jornada (la jornada prevista), la ficha de la
    jornada (la guardada) y el alta y la edición de cuentas y de valores de catálogo (lo que pone el
    sistema). Sólo en la versión de prueba; se retira con ella.
  · **Diálogos:** con uno abierto, la página de atrás no se desplaza.
  · **Mapa de la jornada:** la simbología dice sólo los tipos de punto que hay en esa jornada; el texto
    bajo el mapa dice «Árboles por prioridad de la colonia», no «Colonias prioritarias», porque cuenta
    árboles. En el control de capas, con «Colonias prioritarias» apagada sus niveles se ven apagados.
  · **Botones del detalle:** «Sustituir árbol» ya no se parte en dos renglones; si no cabe junto a
    «Editar», baja completo.

- **D231. «Configuración» va en la barra de secciones, no en el menú de la cuenta (bloque 166).**
  04-10-2026. Petición de Liber: en el teléfono, el acceso debe quedar al alcance del pulgar.
  · La Administración global tiene «Configuración» como última pestaña de su barra, junto a Registros:
    abajo en el teléfono y arriba en la computadora, igual que las demás secciones.
  · Sale del menú de la cuenta, que queda con Modo sol, las opciones de prueba y Cerrar sesión.
  · Dentro de Usuarios, Catálogos, Parámetros, Registro de cambios, Carga masiva y Acerca del sistema,
    la pestaña «Configuración» sigue marcada; tocarla regresa a las tarjetas de Configuración.
  · Los demás perfiles no la ven ni la abren. Ajusta D158 y D195.
  · **Orden de la barra:** quien registra —cabo y coordinación— tiene Nuevo registro, Jornadas,
    Registros y, al final, Supervisión («Mi avance» para el cabo). Quien sólo consulta —dirección y
    Administración global— la conserva al principio. La coordinación sigue entrando a Supervisión.
  · **Alcaldías sin la palabra en los catálogos:** en Catálogos › Instituciones y en las listas de
    institución de los filtros, una alcaldía va sólo con su nombre («Iztapalapa»): que es alcaldía lo
    dice su tipo o el grupo de la lista. En texto corrido (reporte, informes, cuentas) se sigue
    leyendo «Alcaldía Iztapalapa», para que no se confunda con una colonia o una empresa.

- **D232. Especies escritas: lo escrito en «Otra especie» se lista para la Administración global (bloque 167).**
  04-10-2026. Petición de Liber: ver cuáles especies escriben los usuarios. La revisión se hace fuera
  del sistema —primero si es un error de escritura, después contra EncicloVida (CONABIO)—, así que la
  pantalla es sólo de consulta: no asigna, no da de alta y no cambia ningún registro.
  · **Dónde:** Configuración › «Especies escritas». La tarjeta dice cuántas hay.
  · **Qué se ve:** un renglón por cada cosa escrita, sin distinguir mayúsculas, acentos ni espacios
    («Fresno», «fresno », «FRESNO» son una), con cuántos árboles y jornadas, quién la escribió, entre qué
    fechas, las otras formas en que se escribió y, si la hay y es una sola, la especie parecida del
    catálogo. No cuentan los árboles eliminados.
  · **Descarga:** «Descargar en Excel», con las mismas columnas y la clave de la parecida, para
    revisarla fuera.
  · **Después de revisar:** la especie nueva se da de alta en Catálogos › Especies; el árbol toma la
    especie al editarlo y entonces deja de aparecer en la lista. El modelo de datos no cambia (151 campos).
  · **Alcance en la Etapa 1:** la lista sale de los árboles que hay en el dispositivo de quien
    administra. Reunir lo de todas las instituciones es del servidor (fila 27 de `FASE2-Y-TRASPASO.md`).

- **D233. La prioridad de reforestación es de la jornada, no de cada árbol (bloque 168).**
  04-10-2026. Petición de Liber: la prioridad ya se ve al registrar la jornada; repetirla en cada árbol
  —bajo el mapa, bajo las coordenadas y en los informes— no aporta. Un árbol puede caer en una colonia
  de otra prioridad que la de su jornada; se acepta.
  · **Prioridad de la jornada:** la de la colonia donde se ubicó. Sólo una jornada sin ubicación toma el
    nivel donde cayó la mayoría de sus árboles. Sustituye a D207.
  · **Iniciar jornada:** en lugar del texto, la escala de los cinco niveles en orden, de menor a mayor,
    cada uno con su color y su nombre; el de la colonia crece, lleva marca y se dice con palabras
    debajo («Baja · Los Reyes»). Elegida por Liber entre tres variantes (barra, lista, fichas).
  · **Nuevo registro:** se quitan «Prioridad» bajo el mapa y «Prioridad de reforestación de la colonia»
    bajo las coordenadas.
  · **Mapas de campo (árbol y ficha de la jornada):** queda sólo el polígono de la colonia de la
    jornada, con el color de su prioridad, encendido de entrada; un botón sobre el mapa lo apaga y lo
    enciende. Ya no hay panel de niveles ni opacidad ahí; sigue en el mapa de Supervisión.
  · **Ficha de la jornada y reporte diario:** sólo la prioridad de la jornada; se quitan el desglose
    «Árboles por prioridad de la colonia» y la prioridad de cada punto o árbol.
  · **Supervisión e informes:** «Por prioridad de la colonia» cuenta cada árbol en la prioridad de su
    jornada y pinta las colonias de las jornadas. La tabla de árboles (CSV) ya no trae prioridad.
  · Ajusta D206 y D209.

- **D234. Detalle del registro sin «Datos del sistema»; el lugar, sin la palabra «Alcaldía» (bloque 168).**
  04-10-2026. Observaciones de Liber.
  · **Detalle del registro:** se quita el grupo «Datos del sistema» (celda UGA, capas, identificador y
    envío): son de la base de datos y no le sirven a quien consulta. El folio pasa al frente de los
    datos. En la versión de prueba, esos campos siguen en el espejo.
  · **Lugar:** «Coyoacán · Col. Del Carmen», sin «Alcaldía», en la franja de la jornada, la franja
    «Guardado», la lista de jornadas y la ficha. Ajusta el formato único del lugar (M15).
  · **Botones al pie:** «Editar» y «Sustituir árbol», y «Corregir datos» y «Generar PDF» en la vista
    previa del reporte, llevan los dos contorno y el mismo tamaño; van en un renglón en computadora y
    uno bajo el otro en teléfono, donde no caben sin partir su texto.
  · **Mover a otra jornada:** con más de cinco jornadas, el diálogo trae buscador por nombre y fecha
    del día; se combinan y dicen cuántas quedan.

- **D235. Los informes dicen siempre sus fechas; Fotografías va por páginas (bloque 168).**
  04-10-2026. Observaciones de Liber.
  · **Informes en PDF:** bajo el título va siempre «Periodo: del 01-ENE-2026 al 31-DIC-2026», además del
    nombre del periodo cuando lo tiene (mes, año, todo el registro). Si el periodo termina después de
    hoy se dice el corte. «Todo el registro» va del primer árbol o jornada a hoy. El pie de cada página
    repite el periodo, para que una hoja suelta diga de cuándo es.
  · **Fotografías:** por páginas, como Registros y Jornadas, de 25 en 25 (rejilla); la cuenta, el peso
    y «Descargar todas» siguen siendo de todo lo filtrado.

- **D236. Avisos: menos repetidos, ámbar para lo que no es falla y «en curso» hasta que termine (bloque 169).**
  05-10-2026. A partir del inventario de avisos (77 flotantes), con el visto bueno de Liber.
  · **Dos avisos menos:** «Jornada activa: …» (la franja ya lo dice) y «Catálogo actualizado» (la lista
    ya cambió) dejan de mostrarse; se siguen anunciando al lector de pantalla.
  · **El rojo es para lo que salió mal.** Pasan a ámbar 17 avisos que dicen una regla o una espera, no
    una falla: «Las alcaldías son fijas», «No puede desactivar su propia cuenta», «No se puede eliminar:
    aparece en…», «Sólo se mueve a otra jornada del mismo cabo», «Sin conexión… se enviarán solos»,
    «Sigue abierta la jornada…», entre otros. Siguen en rojo las fallas (no se pudo guardar, no se pudo
    generar el PDF), los datos mal puestos (rango de fechas al revés) y la falta de permiso.
  · **Duración:** el ámbar dura 6 s de base (antes 4.5 s), porque suele traer una regla que hay que leer;
    verde, 4.5 s; rojo, 7 s; con «Deshacer», 8 s; más 1 s por cada 40 caracteres.
  · **«Generando reporte…»** ya no se cierra a los 4.5 s: se queda hasta que el resultado lo sustituye;
    si no hay resultado (se canceló), se quita (`anunciar(…, { fijo: true })`, `quitarAviso()`).

- **D237. Jornada completa con ventana propia; un árbol de más se pregunta una vez; al cerrar se ofrece actualizar lo previsto (bloque 170).**
  05-10-2026. Petición de Liber, sobre una propuesta acordada en la conversación.
  · **Jornada completa:** al guardar el último árbol previsto ya no sale la tarjeta «Registro exitoso»
    con un renglón extra, sino una ventana distinta: «Jornada completa. Registró los 3 árboles previstos
    en «[jornada]»». No se cierra sola y ofrece «Cerrar jornada» o «Seguir registrando». Desde ahí,
    «Cerrar jornada» no vuelve a preguntar si no queda nada pendiente. Sustituye lo de D171 para ese caso.
  · **Un árbol de más:** con lo previsto ya registrado, el siguiente árbol se confirma antes de guardar
    («Este sería el árbol 4 de la jornada… ¿Lo registra de todos modos?»). Se pregunta una vez por
    jornada y se recuerda en el dispositivo: plantar de más es normal y preguntar en cada árbol sumaría
    un toque por árbol. Al cancelar, lo capturado sigue en pantalla. La sustitución no pregunta.
  · **Al cerrar con árboles de más** —desde Nuevo registro o desde la ficha— se ofrece actualizar los
    árboles previstos a lo registrado («Actualizar a 5» / «Dejar en 3»). Al actualizar, la conciliación
    cuadra y el cambio queda en el historial de la jornada; al dejarlo, la conciliación dice cuántos sobran.
  · La confirmación genérica acepta otro nombre para su segunda salida (`cancelar`), que entonces va
    neutra y sin tache.

- **D238. Una jornada con árboles en otra colonia los enseña y los dice; su prioridad sigue siendo una (bloque 171).**
  05-10-2026. Consulta de Liber sobre una jornada con árboles en dos colonias; propuesta aprobada.
  · **Mapas de campo (Nuevo registro y ficha de la jornada):** se pintan la colonia donde se ubicó la
    jornada y las colonias donde cayeron sus árboles, cada una con el color de su prioridad. El mismo
    botón las enciende y las apaga.
  · **Ficha de la jornada:** después de la prioridad, «1 árbol en otra colonia, de prioridad media»;
    con varias prioridades, «3 árboles en otras colonias: 2 de prioridad media y 1 de prioridad alta».
  · **Reporte de la jornada:** renglón «Árboles en otra colonia», debajo de «Prioridad de reforestación»,
    con el nombre de cada colonia: «1 en Pro Hogar, de prioridad media». Sólo aparece si los hay.
  · **Lo que no cambia (D233):** la prioridad de la jornada es la de la colonia donde se ubicó, y
    Supervisión e informes siguen contando cada árbol en la prioridad de su jornada. Los árboles que
    quedan fuera de la capa no se mencionan.

- **D239. Catálogo de especies: el Excel sale con la forma del libro de origen; «Especies escritas» vive en Catálogos › Especies (bloque 172).**
  05-10-2026. Petición de Liber.
  · **Descarga:** el archivo se llama `CGO_ESPECIES_REFORESTACION_URBANA_[fecha].xlsx` y trae las tres
    hojas del original: «especies» (las once columnas con sus nombres de campo: `id_especie`, `genero`,
    `especie`, `nombre_cientifico`, `nombre_comun`, `otros_nombres_comunes`, `tipo_distribucion`,
    `id_snib`, `formadecrecimiento`, `id_enciclovida`, `nota_discrepancia`), «diccionario_datos» y
    «catalogos». Así lo que sale del sistema se revisa con las mismas herramientas que el original.
    Género y especie se obtienen del nombre científico; las notas de discrepancia y las hojas de
    referencia las guarda `herramientas/generar_especies.py` en el catálogo generado. Ya no lleva las
    columnas «Estado» y «Usos», que se ven en pantalla.
  · **Especies escritas** deja de ser tarjeta de Configuración: se abre con un botón en Catálogos ›
    Especies, que dice cuántas hay, y regresa ahí. Sigue siendo sólo consulta (D232).
  · **Solicitantes:** al agregar no se ofrece el tipo «Alcaldía»: las dieciséis ya están en el catálogo.
    La que ya lo es lo conserva al editarla.

- **D240. La entrada de prueba ofrece una cuenta por rol distinto (bloque 172).**
  05-10-2026. Petición de Liber: la lista tenía 29 cuentas y un grupo «Datos de demostración» que se
  confundía con la herramienta del mismo nombre.
  · Se listan siete: Administración global, Directivo, Coordinador y Cabo de la Secretaría, y
    Directivo, Coordinador y Cabo de una alcaldía. Sustituye la lista anterior, de un par por tipo de institución.
  · Las demás cuentas de arranque (Gobierno de la CDMX, empresa, organización civil) y las de los datos
    de demostración siguen existiendo —son dueñas de sus jornadas y aparecen en filtros y Supervisión—
    pero no se ofrecen para entrar.
  · Las cuentas que se den de alta en Usuarios sí aparecen, en el grupo «Cuentas dadas de alta en
    Usuarios», para poder probarlas.
  · Con datos reales la entrada de prueba no existe (`ES_FICTICIO: false`): permite entrar sin
    contraseña. En el ambiente de pruebas del SIA puede conservarse.

- **D241. En una ventana, el campo que se escribe queda a la vista (bloque 172).**
  05-10-2026. Reporte de Liber en iPhone: en «Datos de cierre de la jornada», al tocar «Personal
  participante» salía el teclado y el campo quedaba tapado por el pie fijo.
  · Al enfocar un campo dentro de una ventana, y otra vez cuando el teclado termina de salir, el campo
    se lleva al centro de la ventana.
  · Con el teclado en pantalla, la ventana se limita al alto visible y su pie deja de estar fijo.
  · Aplica a todas las ventanas con campos. No probado en iPhone por Claude.

- **D242. Supervisión se vacía al entrar con otra cuenta (bloque 172).**
  05-10-2026. Hallazgo de la corrida de pruebas: al cambiar de cuenta en el mismo dispositivo, mientras
  se leían los datos de la nueva, la lista «Quién registró» y las cifras conservaban por un instante
  lo de la cuenta anterior; una coordinación de otra institución podía leer nombres que no le
  corresponden. Ahora, al entrar con otra cuenta, Supervisión borra de inmediato listas y cifras, y
  sus controles esperan a que estén los datos propios.

- **D243. La edición de un árbol se distingue de la captura (bloque 173).**
  05-10-2026. Petición de Liber; eligió la variante A entre tres ejemplos.
  · **Franja fija «Editando registro»** con el folio, que se queda arriba al desplazarse.
  · **Marco de acento** alrededor de ubicación y campos.
  · El botón dice **«Guardar cambios»**, también en la ficha de revisión.
  · Los campos conservan su apariencia. Se descartó marcarlos con línea punteada o en ámbar: el
    punteado ya significa «aquí se agrega una fotografía» y el ámbar, «advertencia».
  · «Nuevo registro» y la sustitución no cambian.

- **D244. Supervisión cuenta cada árbol en la colonia donde quedó, y cada nivel de prioridad por separado (bloque 174).**
  05-10-2026. Petición de Liber, tras probar una jornada con dos árboles en una colonia de prioridad muy
  alta y uno en otra de muy baja: Supervisión decía «3 de 3 en alta o muy alta» y pintaba una colonia.
  · «Por prioridad de la colonia» cuenta cada árbol en la prioridad de la colonia donde quedó plantado,
    aunque su jornada se haya ubicado en otra. El mapa pinta todas las colonias con árboles.
  · Ya no se suman «alta o muy alta»: el encabezado, la frase y el informe en PDF dicen cada nivel por
    separado («2 en muy alta · 1 en muy baja»). El pie de la tabla del PDF es el total.
  · **Sustituye a D233 en Supervisión e informes.** D233 sigue valiendo para la jornada: su prioridad es
    una, la de la colonia donde se ubicó, y así se dice en su ficha, su tarjeta y su reporte (D238).

- **D245. El botón de capas elige el mapa base —satélite o calles— y la simbología de las colonias va bajo el mapa (bloque 174).**
  05-10-2026. Petición de Liber.
  · En Nuevo registro y en la ficha de la jornada, el botón de capas abre un panel: «Mapa base»
    (Satélite, Calles) y la casilla «Colonias de la jornada». Sustituye al botón que sólo encendía o
    apagaba las colonias.
  · El mapa base elegido vale para todos los mapas (también los de la revisión y el detalle) y se
    recuerda en el dispositivo. «Calles» es el plano de calles del mismo proveedor y dominio que la
    imagen, así que la política de seguridad no cambia. El croquis del reporte sigue con imagen.
  · Bajo el mapa, la simbología dice qué prioridad es cada color de las colonias pintadas; sólo los
    niveles que se ven, y se oculta al apagar las colonias.

- **D246. «Cerrar jornada» desde «Jornada completa» cierra sin otra ventana (bloque 174).**
  05-10-2026. Petición de Liber: tras «Jornada completa» salía una segunda ventana de confirmación.
  Ahora cierra de inmediato y lleva a la ficha, que dice qué sigue (revisar puntos o generar el
  reporte). «Cerrar jornada» desde su botón habitual sí sigue preguntando. Sustituye lo de D237 para ese caso.

- **D247. Ajustes del bloque 174.**
  05-10-2026. Peticiones y un defecto reportado por Liber.
  · **Revise antes de guardar:** en computadora, «Cambiar jornada» y «Guardar de todos modos» van en un
    renglón, del mismo tamaño; en teléfono, uno debajo del otro.
  · **Especies escritas** se presenta en tabla (siete columnas); en teléfono, como fichas.
  · **Defecto:** la Administración global no podía editar ni sustituir un árbol: «Editar» la llevaba a
    Registros, porque no tiene permiso de «Nuevo registro». Ahora el formulario se le abre para
    corregir; «Nuevo registro» sigue sin abrírsele.

- **D248. Los formularios van en una columna también en computadora (bloque 175).**
  05-10-2026. Petición de Liber, aprobada sobre una comparación del antes y el después.
  · **Nuevo registro, Editar árbol y Registrar jornada** se llenan de arriba abajo, en una columna
    centrada y en el mismo orden que en el teléfono. En dos columnas el orden de lectura no era claro
    (de «Ubicación» se saltaba a «Especie»). «Guardar» sigue fijo al pie mientras se llena el formulario.
  · **No cambian** la ficha de la jornada ni Supervisión (mapa junto a su lista o su tabla: no son
    formularios) ni las listas de tarjetas de dos en dos.
  · Sustituye lo que D109 y D145 decían de Nuevo registro y Registrar jornada en dos columnas.

- **D249. Cierre de la Etapa 1 y decisiones para el traspaso al SIA.**
  05-10-2026. Decisiones de Liber.
  · **La Etapa 1 se cierra con la versión 0.9.41.** Lo que siga en la aplicación son correcciones de
    las pruebas en teléfono, no funciones nuevas. Lo siguiente es el servidor.
  · **Nombre:** `srp` para el proyecto, su esquema y su ruta.
  · **Acceso:** base propia de usuarios, con correo y contraseña; el módulo de usuarios se construye en
    este proyecto. No hay servicio de correo: la contraseña la restablece la Administración global.
  · **Doble conteo entre instituciones:** el servidor acepta el registro y lo marca en una bandeja de revisión.
  · **Prioridad de la colonia:** el servidor la congela con el árbol al recibirlo, con la versión de la capa.
  · **Histórico cargado:** queda a nombre de la Administración global.
  · **Celdas UGA con prefijo distinto al de su alcaldía:** sus claves son correctas.
  · **Aviso de privacidad:** consultado; no se requiere.
  · **Repositorio:** uno nuevo y limpio con el mismo nombre, al iniciar la fase de servidor.
  · **Excel del catálogo de especies:** se queda como el libro de origen, sin hoja de estado y usos.
  · La etiqueta «Perfil de captura» se queda como está.

- **D250. Restablecimiento de contraseñas y prioridad de la jornada (bloque 177).**
  05-10-2026. Decisiones de Liber.
  · **Sólo la Administración global restablece contraseñas**, con una contraseña temporal de un solo
    uso. Las coordinaciones no restablecen las de sus cabos. Se descarta la propuesta de D249.
  · **La prioridad de la jornada también se congela** al recibirla, con la versión de la capa, igual que
    la de cada árbol (D249). Un reporte regenerado dice la misma prioridad aunque la capa cambie.
  · Frutales (M343) sigue abierta.

- **D251. Capas verificadas, colonias del IECM 2022, mapa base y convivencia con el módulo actual (bloque 178).**
  05-10-2026. Decisiones de Liber, con la comparación de capas hecha ese día.
  · **Capas verificadas.** Alcaldías: iguales a las del servidor de mapas del SIA (16 claves, misma
    superficie, diferencia máxima de borde de 0.1 m por el redondeo). Colonias y malla UGA: los archivos
    que entregó el SIA son idénticos, byte por byte, a los originales con que se generó la aplicación.
  · **Colonias:** las 1,837 del IECM 2022. Las 1,817 unidades territoriales del esquema `territorio` son
    otra capa y el SRP no la usa. Las capas viajan con el SRP y el servidor las carga en su esquema.
  · **Mapa base:** CARTO para «Calles» y Esri, en su modalidad gratuita, para «Satélite». La clave de
    CARTO la guarda el servidor, fuera del repositorio; la aplicación pide las teselas a través de él. Se
    aplica al adaptar la aplicación al servidor; mientras, sigue Esri en las dos.
  · **Módulo de plantación actual del SIA:** convive con el SRP hasta que éste opere; entonces se carga
    como histórico o se archiva.

- **D252. Paleta vegetal y fruto comestible en el catálogo de especies (bloque 179).**
  05-10-2026. Petición de Liber, aprobada sobre un ejemplo del antes y el después. Atiende M343 en parte.
  · **Catálogo nuevo:** el libro `16._Registro_plantaciones_catalogos_05_10_2026.xlsx`, con 79 especies:
    las 76 de la paleta vegetal de la Secretaría y Níspero (ESP-0077), Peral (ESP-0078) y Ciruelo
    (ESP-0079), fuera de ella. Dos campos nuevos en `especies`: `paleta_vegetal` (Sí · No) y
    `fruto_comestible` (Sí · No · Por determinar). Ese libro es el que lee la herramienta del catálogo y
    contra el que se compara el Excel que descarga la app; el anterior pasó a `_to_delete/`. En su hoja
    `diccionario_datos` se corrigieron los textos que ya no estaban al día.
  · **Alta y edición:** las dos preguntas son obligatorias y empiezan sin respuesta: se eligen a
    propósito. «Por determinar» es una respuesta válida para el fruto mientras el área técnica lo revisa.
  · **Lista:** marca «Fuera de la paleta» en ámbar (algo que mirar) y «Fruto comestible» en gris (un
    dato, sin carga: el verde significa «quedó bien»). Filtro «Mostrar»: todas, con fruto comestible o
    fuera de la paleta.
  · **Captura:** la lista de especies de Nuevo registro avisa «Fuera de la paleta vegetal». Sólo informa:
    estar fuera de la paleta no impide registrar.
  · **Teléfonos con capturas:** reciben las especies nuevas y las dos respuestas sin perder nada; una
    especie que dio de alta la Administración queda con el fruto «Por determinar» y la paleta por
    declarar al editarla.
  · Contar los árboles con fruto comestible en Supervisión e informes queda para cuando lean del servidor.

- **D253. El repositorio limpio ya existe desde el 02-10-2026 (bloque 181).**
  05-10-2026. Comprobado al iniciar la fase de servidor, para cumplir lo que D249 pedía hacer en ella.
  · El repositorio público `SISTEMA-PLANTACION` se creó de nuevo el 02-10-2026, con el mismo nombre, a
    partir del commit «repositorio sin historial previo» (Bloque 148). El sitio conservó su dirección.
  · Su historial (31 commits al 05-10-2026) no trae archivos originales del SIA ni ninguna de las 16
    placas reales; todos los commits van a nombre de `SedemaOficina`, sin correo personal. Nadie lo ha
    copiado (*forks*: 0). El repositorio anterior ya no está entre los públicos de la cuenta.
  · No queda nada por hacer en GitHub. Si el anterior se conserva como privado, se borra o no a juicio de
    Liber; mientras sea privado, nadie más lo ve.

- **D254. La base de datos del servidor: esquema `srp`, cuentas y permisos (bloque 182).**
  05-10-2026. Fase 1 de la fase de servidor.
  · **Las tablas salen del diccionario.** `herramientas/generar_sql.py` traduce `datos/esquema.json` a
    `servidor/sql/02_tablas.sql`: las diez tablas con sus campos en el mismo orden, tipos y nulos, su llave,
    sus índices, una regla por cada lista de valores, «único» donde el diccionario lo dice, las llaves
    foráneas de cada «→ tabla.id» y un comentario por tabla y campo. La auditoría falla si el guion queda
    atrasado. Las reglas en prosa que se imponen en la base (patrón del folio y de la especie, especie o
    especie escrita, motivo «OTRO» escrito, árboles previstos de 1 a 9999, hora, correo en minúsculas)
    están en la herramienta.
  · **Dos tipos del diccionario, corregidos:** `jornadas.hora` pasa de `time` a `varchar(5)` («HH:MM» o
    vacío: el teléfono guarda '' cuando no se elige, y un `time` no lo admite); `plantaciones.especie_id`,
    de `char(8)` a `text`, el tipo de `especies.id`, para que la llave foránea funcione. `relevos` es
    `jsonb` en el servidor. La aplicación no usa esos tipos: no cambia su comportamiento.
  · **Llaves foráneas diferibles** y sin borrado en cascada: lo que está en uso no se elimina. Diferibles
    para escribir juntos, en una transacción, un árbol perdido y su sustituto, que se señalan entre sí. No
    hay llave en `bitacora.usuario_id` (conserva el nombre por si la cuenta desaparece) ni en las listas.
  · **Lo propio del servidor va aparte**, no en las tablas del teléfono: `credenciales` (la contraseña
    sólo derivada con sal, temporal de un solo uso, intentos y bloqueo), `sesiones` (sólo el resumen del
    testigo; cada cierre dice por qué) y `migraciones` (la instalación es la versión 1).
  · **Dos cuentas:** `srp_propietario`, dueña de todo, que no se conecta, y `srp_servicio`, la del servicio:
    lee, agrega, cambia y borra datos, pero no crea, altera, vacía ni borra tablas, y a la bitácora sólo le
    agrega renglones. Quien administra la base no ve los datos sin asumir la cuenta propietaria. No hace
    falta superusuario para instalar.
  · **Instalación en una sola transacción** (`servidor/sql/instalar.sql`); falla si el esquema ya existe.
  · **Pruebas del servidor en Node.js** (`servidor/`, `npm test`), con el cliente `pg`: instalan,
    comparan cada tabla contra el diccionario, prueban reglas y permisos, y destruyen.
  · **Pendiente para la adaptación de la app:** `SRP.util.generarId()` debe dar siempre un UUID v4, también
    en su respaldo (FASE2-Y-TRASPASO, apartado 3).

- **D255. Base local con capas en PostGIS, catálogos y los datos de la aplicación (bloque 183).**
  05-10-2026. Petición de Liber: antes del acceso, tener en el equipo la base como quedará en el SIA y
  comprobar que todo corre. Liber pidió cargar la lista real de vehículos.
  · **Capas en PostGIS** (`servidor/sql/04_capas.sql`, parte de la instalación): alcaldías, colonias, malla
    UGA y colonias prioritarias, con índice espacial, cargadas de `assets/capas/` —las mismas de la
    aplicación— con `npm run cargar -- capas`. `srp.capas` anota la versión de cada una.
  · **El punto no agrega campos:** las tablas siguen guardando latitud y longitud, como el teléfono;
    `srp.punto(lat, lng)` da el punto y lleva índice espacial en árboles y jornadas.
  · **`srp.derivar(lat, lng)`** da alcaldía, colonia, celda UGA, distancia al borde de la celda y
    capa_version con las reglas de `js/derivacion.js`: primer polígono en el orden de la capa, borde
    dentro, alcaldía más cercana dentro del margen, colonia más pequeña donde se enciman. Las distancias
    se miden sobre el elipsoide; la aplicación usa una proyección local: difieren hasta un 1 %.
  · **Cargador** (`servidor/cargar.js`): capas y especies (también en el SIA), vehículos de un CSV (la lista
    real, sólo en el equipo), y lo que exporta `herramientas/exportar_datos_app.py` de un teléfono de prueba
    con la demostración (sólo local). Lo de la aplicación entra con la cuenta del servicio, en una
    transacción. Los identificadores que no son UUID (cuentas de prueba, demostración) toman un UUID fijo
    derivado de ellos.
  · **Resultado:** las diez tablas del teléfono caben sin cambios —ningún campo de más ni de menos— y
    cumplen todas las reglas y llaves. PostGIS ubica los 17,479 árboles y las 1,305 jornadas igual que la
    aplicación. La captura real calcula la ubicación sobre el punto ya redondeado a seis decimales
    (`SRP.mapa.colocar`), igual que el servidor.
  · **Defecto encontrado y corregido en la demostración** (M451): 178 duplicados simulados copiaban el punto
    del árbol anterior y no su ubicación, y en tres puntos a centímetros de un límite la ubicación se
    calculaba antes de redondear. No afecta a la captura real.

- **D256. Opacidad de las colonias en campo y sustitución en morado, sin la especie del perdido (bloque 184).**
  05-10-2026. Peticiones de Liber, aprobadas sobre un ejemplo del antes y el después.
  · **Opacidad:** el botón de capas de los mapas de Nuevo registro y de la ficha de la jornada lleva, bajo
    «Colonias de la jornada», la barra de opacidad (10 a 100 %, empieza en 45 %), la misma en los dos
    mapas y recordada en el teléfono. Con las colonias apagadas, la barra se apaga. Sustituye lo que D245
    decía de que en campo no hay opacidad que elegir; los niveles siguen siendo sólo de Supervisión.
  · **Sustitución en morado**, el color del árbol sustituto en el mapa: franja fija «Sustituyendo árbol» con
    especie, folio y motivo del árbol perdido; el aviso y el marco del formulario en morado; «Guardar
    sustituto» (en verde, el color de guardar) y «Cancelar sustitución».
  · **Nada del árbol perdido llega precargado.** Antes llegaba la especie, y se podía guardar el sustituto
    sin mirarla. Ahora queda vacía y el primer botón rápido es «La misma: …» —también si el perdido era una
    especie escrita—. La ubicación ya llegaba vacía y sigue así.
  · **Se descartaron:** la fotografía obligatoria al sustituir (la fotografía nunca es obligatoria) y una
    marca en el mapa de dónde estaba el árbol perdido (Liber prefiere el mapa sin ella).

- **D257. Ajustes de captura en el teléfono (bloque 185).**
  05-10-2026. Reportes de Liber al probar en iPhone.
  · **Al iniciar la jornada la pantalla vuelve arriba:** quedaba a la altura de «Iniciar jornada», al fondo del
    formulario, y se veían «Guardar» y el pie. El foco sigue en «Registrar ubicación del punto».
  · **«Jornada completa»:** su título recibe el foco para el lector de pantalla, sin el marco de foco, como
    los títulos de las vistas (aplica a todo título de nivel 2 que recibe foco por programa). La ventana
    mide lo que su contenido; en iPhone, al cerrarse el teclado, llegó a tomar por un instante todo el alto
    con huecos entre sus partes: si un navegador vuelve a estirarla, el contenido queda junto arriba.
  · **«Cancelar edición» y «Cancelar sustitución»** ocupan el mismo ancho que «Guardar», debajo de él.

- **D258. Registrar jornada sin repeticiones y «Jornada completa» con el cierre primero (bloque 186).**
  06-10-2026. Peticiones de Liber.
  · **Escala de prioridad:** el nivel de la colonia va resaltado y su nombre en negritas; ya no se repite
    debajo «Media · colonia» (la colonia ya está en su campo). Debajo sólo se escribe algo cuando no hay
    nivel que resaltar («Detecte la ubicación…», «Sin dato en la capa de prioridad»).
  · **Dirección de la jornada:** «Calle y número, entre calles o tramo» pasa al texto de ejemplo del campo;
    se quita la línea de ayuda. Sustituye a lo que D165 decía de esa línea.
  · **«Campos que viajan a la base»:** en Registrar jornada se veían dos, la de la jornada y la del árbol
    (con sus campos: sustituye_id, motivo_sustitucion, foto_id…), porque la del árbol estaba fuera de su
    formulario y no se ocultaba con él. Ahora sólo se ve la del formulario que está a la vista. Cada una
    enseña los campos de su tabla que no están en pantalla, con lo que se capturó y lo que el sistema pone
    por detrás.
  · **«Especifique la especie»** lleva el asterisco de obligatorio; ya no se podía guardar vacía.
  · **«Revise antes de guardar»** dice el programa sin «El de la jornada».
  · **«Jornada completa»:** «Cerrar jornada» va primero y «Seguir registrando» después; el texto dice
    «Registró los N árboles previstos en la jornada «…»».

- **D259. Fase 2 del servidor: acceso con cuentas propias (bloque 187).**
  06-10-2026. Lo decidido en D249 y D250, construido en `servidor/src/`.
  · **Servicio en Express**, montable en el backend central del SIA (`crearRutas`) o solo (`npm run
    iniciar`). La cuenta de la base es `srp_servicio`; en desarrollo, la de administración local la asume
    al conectar (`SRP_ROL`).
  · **Contraseñas:** scrypt (N 32768, r 8, p 1) con sal de 16 bytes; el texto guardado lleva algoritmo y
    parámetros. Nueva contraseña: al menos 10 caracteres, letras y números, sin el correo, distinta de la
    anterior. Temporal de doce caracteres sin letras que se confunden, en tres grupos, para dictarla.
  · **Sesión:** testigo al azar de 32 bytes en una cookie sólo HTTP, `SameSite=Strict`, con ruta `/api/srp`
    y segura en el SIA; la base guarda su resumen SHA-256. Vence tras 12 horas sin uso o a los 7 días.
    Se confía en un salto de intermediario para saber que la petición llegó cifrada.
  · **Bloqueo:** 5 intentos fallidos seguidos, 15 minutos. Una cuenta inexistente y una contraseña
    equivocada responden igual y tardan lo mismo. Lo demás (cuenta o institución desactivada, temporal
    vencida) sólo se dice con la contraseña correcta.
  · **Cuentas:** alta, restablecimiento y activación, sólo por la Administración global, con las reglas del
    formulario de Usuarios y su renglón de bitácora. La temporal se responde una sola vez y vale 72 horas.
    La Administración no se desactiva a sí misma. La edición de los demás datos de la cuenta va con los
    permisos (fase 3).
  · **Primera cuenta** de una base nueva: `npm run cuenta-inicial`, que crea también la Secretaría y el área
    del SIA si faltan, y se niega si ya hay Administración global.
  · Plazos, largo mínimo y bloqueo son parámetros de entorno; se moverán a Configuración › Parámetros
    cuando los parámetros vivan en la base.

- **D260. La ubicación de la jornada es obligatoria (bloque 188).**
  06-10-2026. Liber: se registraba una jornada sin coordenadas. Sustituye lo que D122 decía de que, sin
  tocar el botón, la jornada se guardaba sin punto.
  · «Registrar jornada» lleva «Ubicación de la jornada *» sobre «Detectar ubicación de la jornada». Sin
    punto —del GPS o de «Capturar coordenadas a mano»— no se registra: el error lo dice bajo el botón y en el
    resumen, y se va en cuanto hay punto.
  · «Editar jornada» no cambia la ubicación; la carga masiva ya ubica cada jornada. Las jornadas
    anteriores a esta regla pueden no tener punto, por eso `lat` y `lng` siguen admitiendo nulos.
  · El servidor rechazará una jornada nueva sin punto (validación de la recepción, fase 4).
  · **La prioridad junto a la colonia** (misma petición de Liber): en la tarjeta de Jornadas, en la franja
    de la jornada (activa o del registro que se edita) y en la ficha, el lugar se dice «Alcaldía · Col. … ·
    ■ Alta · dirección»: la muestra del color y el nombre del nivel entre la colonia y la dirección. Se quita
    el renglón aparte «Colonia de prioridad …». Sin dato de prioridad no se pone nada. El lector de pantalla
    oye «prioridad alta».
  · **«Editar registro» sin el recuadro** «Está editando el registro del … capturado por …»: la franja fija
    «Editando registro» con el folio ya lo dice. La sustitución conserva el suyo, que dice la fecha del
    sustituto y la jornada donde se guarda.

- **D261. La ventana «Sustituir árbol» en morado y con otros textos (bloque 188).**
  06-10-2026. Petición de Liber; eligió la variante B.
  · Franja de arriba e icono de intercambio junto al título en morado, el color del sustituto en el mapa.
    El botón «Registrar el sustituto» sigue azul (avanzar).
  · Texto: «El … (folio, fecha) se perdió por alguna razón. El nuevo árbol se registra en la misma jornada y
    queda en el mapa en morado.» La pregunta pasa a «Razón de la sustitución *».
  · La fecha no cambia: desde el día en que se plantó el árbol perdido —nunca antes del día de la jornada— y
    hasta hoy. Liber pidió que el mínimo fuera el día de la jornada; con la explicación (en una jornada de
    varios días permitiría fechar el sustituto antes que el árbol que reemplaza) aceptó dejarla igual.

- **D262. «Lo que viaja a la base de datos», una sola sección en todas las pantallas que guardan (bloque 188).**
  06-10-2026. Petición de Liber, aprobada sobre un ejemplo. Sólo en la versión de prueba.
  · Sustituye a «Campos que viajan a la base y no se ven en pantalla». En Nuevo registro, Editar, Sustituir,
    el detalle del árbol, Registrar jornada, la ficha de la jornada, el cierre del reporte, Usuarios y
    Catálogos dice lo mismo y en el mismo orden: **dónde se guarda** (la base del teléfono y su tabla; el
    esquema `srp` del servidor y su tabla), **lo que se ve en pantalla** con la etiqueta donde se captura
    (del diccionario de datos), **lo que no se ve** con de dónde sale, y el renglón de **bitácora** que se
    escribe en el mismo acto, cuando se escribe. Un valor muy largo (la fotografía) se recorta y dice cuánto mide.
  · **Defecto corregido:** en Registrar jornada no se desplegaba. Al tocar su título justo después de
    escribir en un campo, el campo avisaba su cambio y la sección se volvía a pintar entre que el dedo bajaba
    y subía. Ahora se actualiza su contenido sin reemplazarla.
  · El diccionario en el navegador (`js/esquema.js`) lleva ahora, por campo, dónde se ve en pantalla.

- **D263. El programa de la jornada, también a un toque (bloque 189).**
  07-10-2026. Petición de Liber tras probar en el teléfono; aprobada sobre un ejemplo.
  · En Registrar jornada, sobre la lista de programas, tres chips: «Reforestación Urbana» siempre primero,
    por ser el programa más común, y después los que más ha usado quien inicia la jornada; si ha usado
    pocos, completan los del catálogo en su orden. La lista completa sigue debajo.
  · Tocar un chip elige ese programa en la lista; elegir en la lista marca su chip. Con un solo programa
    posible (una alcaldía, una empresa privada) ya viene puesto y no hay chips.

- **D264. La confirmación «Registro exitoso» dura un segundo (bloque 189).**
  07-10-2026. Petición de Liber: tapaba la pantalla demasiado tiempo. Antes, segundo y medio.
  · En «Jornada completa» la nota dice ahora «Si se plantaron más árboles, siga registrando; al cerrar se
    ajusta la cantidad prevista.» Liber preguntó qué pasa con la cantidad prevista si se siguen
    registrando árboles: ya estaba resuelto (al pasar de lo previsto se confirma una vez por jornada, y al
    cerrar se ofrece actualizar la cantidad a lo registrado); faltaba decirlo en la ventana.

- **D265. Mapa en campo: deslizador de opacidad más grande y simbología sólo cuando explica algo (bloque 189).**
  07-10-2026. Petición de Liber tras probar en el teléfono.
  · El deslizador nativo era delgado y su botón chico. Ahora la barra es gruesa, el botón de 28 px, el
    área de toque de 44 px y, en el panel de campo, va en su propio renglón a todo lo ancho.
  · La simbología bajo el mapa («Colonia de la jornada, de prioridad: …») repetía lo que ya dice la
    jornada junto a su colonia. Sólo aparece cuando hay colonias de dos o más niveles en el mapa.

- **D266. En «Datos de cierre de la jornada», el cabo no ve el campo Encargado (bloque 189).**
  07-10-2026. Petición de Liber, para acortar la pantalla.
  · El cabo es el encargado de su propio reporte: se guarda (`encargado_id`) y el reporte lo imprime,
    pero no se le muestra. Quien ve a varias personas (coordinación, administración) sigue eligiéndolo
    entre los cabos con registros ese día: para ellos es una elección, no un dato repetido.

- **D267. La versión nueva también llega con la app abierta, y se avisa al aplicarla (bloque 190).**
  07-10-2026. Liber preguntó si la página podía recargarse sola al publicar una versión, o pedir al usuario
  que refresque. Ya se recargaba sola (al abrir, al volver a la app o al recuperar la señal; baja la versión
  completa y recarga cuando no interrumpe nada). Quedaban dos huecos:
  · Con la app abierta y al frente no se volvía a preguntar. Ahora se pregunta también cada 15 minutos,
    sólo si la app está a la vista; es una consulta de pocos kilobytes.
  · La recarga era silenciosa. Ahora, tras recargar por una versión nueva, un aviso verde dice «Se
    actualizó a la versión …», una sola vez.
  · No se pide al usuario que refresque: en campo es un toque más y la recarga sola ya espera a que no
    haya ventana abierta, árbol a medias ni edición en curso.

- **D268. «Seguir registrando» ya es la respuesta a «¿Lo registra de todos modos?» (bloque 190).**
  07-10-2026. Liber preguntó si, al seguir registrando con los árboles previstos completos, había que pedir
  antes la nueva cantidad prevista. Se le recomendó que no: en ese momento casi nunca se sabe cuántos más
  habrá, y al cerrar ya se sabe el número exacto (ahí se ofrece «Actualizar a N», D264). Aceptó.
  · Lo que sobraba era la pregunta del árbol siguiente: tocar «Seguir registrando» ya dice que habrá más.
    Ahora cuenta como esa respuesta y el árbol de más se guarda sin preguntar.
  · Si «Jornada completa» se cierra de otro modo (Escape), la pregunta se queda: puede ser un árbol
    registrado dos veces por error.
  · El orden de los botones no cambia: «Cerrar jornada» primero (D258), por ser lo más común.

- **D269. El horario de la jornada pasa a Conciliación (bloque 190).**
  07-10-2026. Liber preguntó qué significaban las horas del renglón de la ficha y si convenía mostrarlas o
  sólo guardarlas para analizar tiempos. Ya se guardaban todas: `fecha_inicio`, `fecha_registro` de cada
  árbol y `fecha_cierre`.
  · El renglón de arriba de la ficha queda corto: ya no lleva las horas del primer y el último árbol, y del
    cierre sólo dice «cerrada».
  · En Conciliación, un renglón «Horario: 17:49 a 19:42 (1 h 53 min) · cerrada hoy a las 19:48 · 57 min
    entre árbol y árbol en promedio». En una jornada de varios días sólo dice el cierre: las noches
    deformarían la duración y el promedio.
  · Es la hora de captura, no la de plantación: si se captura todo al final, mide la captura.
  · El análisis entre jornadas (promedios por cabo, programa o mes) espera a que la app lea del servidor,
    en Supervisión, como el conteo de frutales.

- **D270. Lo que sobraba en las pantallas, fuera (bloque 191).**
  07-10-2026. Liber pidió revisar todas las pantallas, ventanas y mensajes con todas las cuentas y variantes;
  la revisión está en `docs/REVISION-PANTALLAS.md`. Aprobó A, B, C, D4, E, F, G y H; D1, D2 y D3 quedan pendientes.
  · **A1.** El pie de cada sección sólo dice la versión. «Restablecer datos de prueba» y «Datos de
    demostración» pasan a la ventana «Datos de prueba», en el menú de la cuenta.
  · **A2.** Sin párrafos que repiten el título (Registrar jornada, Jornadas, Fotografías, Configuración,
    Acerca del sistema). Mi avance y Supervisión dicen sólo la regla: «Sólo cuentan las jornadas cerradas.»
  · **A3.** En Usuarios y Catálogos sólo se marca lo inactivo.
  · **A4.** «Quitar filtros» sólo con algo filtrado (faltaba en Registros).
  · **A5.** «Más filtros» en el mismo orden en todas las secciones: quién registró, especie, programa,
    alcaldía, institución.
  · **A6, A7.** Sin «Fase 2» ni «Etapa 1» en Parámetros y Acerca del sistema; el mapa base dice «Esri
    (provisional)» hasta conectar CARTO.
  · **B.** Registrar jornada: sin la ayuda que repetía el ejemplo del nombre; lo detectado en un renglón
    («Cuauhtémoc · Col. CENTRO IV · ■ Muy alta») en lugar de dos cajas y la escala de cinco niveles (que
    desaparece); avisos de ubicación cortos; «Fecha» en lugar de «Fecha de la jornada de plantación»; la
    dirección con el mismo ejemplo dentro del campo al iniciar y al editar.
  · **C.** La franja con lo previsto completo dice sólo «Siguiente: cerrar la jornada.» (o cuántos van de
    más). **Defecto corregido:** la etiqueta del punto en el mapa decía «PROVISIONAL» aunque el árbol ya
    tuviera folio; ahora dice la especie y el folio en cuanto llega.
  · **D4.** Con todos los pasos hechos, la ficha dice «Todo listo: reporte generado …» y no «Jornada
    completa», que es la ventana de cuando se llega a lo previsto.
  · **E1.** Datos de cierre: «Todos opcionales: lo que quede vacío no sale en el reporte.»
  · **F.** Detalle del árbol sin renglones vacíos ni «Cabo» en los árboles propios; el folio lo asigna «el
    servidor» en el historial; «Sustituir» con un árbol plantado hoy dice la fecha en lugar de preguntarla.
  · **G1.** Un periodo sin jornadas cerradas da el mismo aviso corto a todos los perfiles, con las jornadas
    en curso y «Qué atender»; ya no un tablero en ceros.
  · **H1.** «¿Qué hacer sin internet?»: con envío, al cambiar de teléfono hay que enviar lo pendiente.

- **D271. Chips de programa: sólo el fijo y los usados (bloque 192).** Corrige D263.
  07-10-2026. Liber vio tres chips en una cuenta sin jornadas: cuando alguien había usado pocos programas,
  se completaban con los del catálogo, y eso no fue lo acordado. Ahora: «Reforestación Urbana» siempre y,
  después, sólo los programas que esa persona ya usó (los dos que más). Quien no ha usado otros ve un solo chip.

- **D272. El reporte, el informe y la tabla, corregidos según su revisión (bloque 192).**
  07-10-2026. Revisión de los archivos en `docs/REVISION-ARCHIVOS.md`; Liber aprobó P (salvo P6 y P7, por
  decidir), S y C. La plantilla de Excel (X) queda pendiente.
  · **Reporte de la jornada.** El croquis va primero, después los ejemplares y los totales; Personal y Datos
    del vehículo, al final: así el croquis cabe en la página 1 también en las jornadas de la Secretaría. La
    distribución de las especies va bajo los totales, sin sección propia. La cifra dice «nativas o
    endémicas». El crédito del mapa va sólo en el texto bajo el croquis, ya no también sobre la imagen.
    «Comentarios al iniciar» y «Observaciones del cierre».
  · **Informe de Supervisión.** Plurales bien dichos en los pendientes («1 eliminado»); «Por quién registró»
    en lugar de «Por cabo» (las coordinaciones también registran); «17 de 17» en un renglón; la primera
    semana de un mes se nombra por el día 1; las notas del final, juntas; la coordinación de otra
    institución dice cuál; «menos de 1 %» en lugar de «0 %»; el solicitante con su nombre completo
    («Alcaldía Iztapalapa», también en la pantalla); sin la palabra «etapa»; sin la tabla de trazabilidad
    en ceros.
  · **Tabla CSV.** La columna «Cabo» se llama «Quién registró».

- **D273. Alcaldías y solicitantes que se activan cuando hagan falta (bloque 193).**
  08-10-2026. Petición de Liber: tener todo dado de alta y activarlo cuando se pida usar el sistema.
  · **Alcaldías (Instituciones).** Ya no son fijas en su estado: se activan y desactivan desde su tuerca. Siguen
    sin agregarse, renombrarse ni eliminarse. Una alcaldía inactiva no deja entrar a sus cuentas y no se ofrece al
    dar de alta una cuenta; el formulario dice dónde activarla.
  · **De arranque**, en la versión real, las 16 inactivas. En la de prueba, Liber eligió dejar activas
    Iztapalapa y Coyoacán, que tienen cuentas de prueba y datos de demostración.
  · **Solicitantes.** De arranque, activos sólo la Oficina de la Secretaría, la Jefatura de Gobierno y SOBSE; los
    demás (SEGIAGUA, Diputadas y diputados y las 16 alcaldías) dados de alta e inactivos. Un solicitante inactivo
    no se ofrece en «Quién lo solicita», pero la jornada que ya lo tiene lo conserva.
  · **En un teléfono con datos**, lo que nadie activó ni editó toma el estado de arranque (sello de datos nuevo);
    una alcaldía con cuentas se queda activa, para no cortarles el acceso.
  · La versión real todavía no siembra catálogos en el teléfono: los recibirá del servidor. La regla queda en
    `docs/FASE2-Y-TRASPASO.md` (punto 30).

- **D274. Lo pendiente de las dos revisiones (bloque 194).**
  08-10-2026. Liber aprobó lo que quedaba de `docs/REVISION-PANTALLAS.md` y `docs/REVISION-ARCHIVOS.md`, y eligió en P6,
  P7 y X3.
  · **D1.** En el teléfono los filtros de Jornadas arrancan plegados, con el botón «Filtros» que dice cuántos hay y las
    fichas de lo filtrado, como en Registros; la lista queda arriba. En computadora, siempre abiertos.
  · **D2.** El renglón «Siguiente» de la ficha sólo sale cuando agrega algo: cuántos puntos hay por revisar, que una
    jornada cerrada está vacía, que todo está listo, o que lo hace otra persona. Quien puede hacerlo ya tiene el paso
    marcado y su botón. Los avisos al cerrar o revisar siguen diciendo qué sigue.
  · **D3.** A quien no puede hacer lo que sigue (el Directivo; la coordinación en «registrar»), el renglón le dice «(lo
    hace el cabo)».
  · **P6.** El reporte ya no imprime con qué capas se derivó el territorio: se guarda en cada árbol (`capa_version`).
  · **P7.** La colonia se queda como viene en la capa, en mayúsculas: es el dato oficial.
  · **X1, X2, X4.** La plantilla de carga ofrece listas para elegir en nombre científico, programa, tipo de institución
    e institución (avisan sin impedir, porque la carga reconoce alias), su hoja «Árboles» trae filtro, y las
    instrucciones dicen el límite de 20,000 renglones y que los árboles quedan a nombre de quien carga, en jornadas de
    carga histórica.
  · **X3.** La Secretaría es «Gobierno de la CDMX» en todo el sistema; el informe ya no dice «Secretaría».
  · Supervisión en pantalla: «Por quién registró», como el informe y la tabla.

- **D275. Comentarios del código sin la historia del proyecto (bloque 195).**
  08-10-2026. A pedido de Liber, antes de pasar al servidor y de entregar el código.
  · Los comentarios de `js/`, `css/estilos.css`, `index.html`, `sw.js` y `herramientas/` dicen qué hace el código, por
    qué así y qué cuidar. Se quitaron los números de decisión, de mejora y de bloque, quién pidió qué, lo que había
    antes y las notas entre Liber y Claude; esa historia vive en DECISIONES y BITACORA. Las referencias a la Norma y a
    las reglas (R…) se quedan: dicen qué regla vigente se cumple.
  · Se cambiaron sólo comentarios. Los textos que son código —las descripciones del espejo de campos, los comentarios
    de las columnas en `servidor/sql/02_tablas.sql` (salen de `datos/esquema.json`) y los mensajes de las
    herramientas— se dejaron como están. La única excepción es el encabezado que `generar_diccionario.py` escribe en
    `js/esquema.js`, que tenía que cambiar igual que el de `esquema.js` para que se regenere idéntico.
  · Los comentarios nuevos se escriben así: en presente y sin números de decisión ni de bloque.

- **D276. Sin historia ni nombres también en textos, datos y documentos de entrega (bloque 196).**
  08-10-2026. Liber pidió completar la limpieza de D275: también los textos que son código y todo lo que nombra a
  Liber o a Claude fuera de `docs/`.
  · Sin números de decisión, de mejora ni de bloque, y sin nombres: las descripciones del espejo de campos, los textos
    de las pruebas y de las auditorías, `datos/esquema.json` (y lo que sale de él: `js/esquema.js`,
    `datos/DICCIONARIO-DATOS.md` y `servidor/sql/02_tablas.sql`), `datos/MAPEO-CAMPOS.md`, `README.md`, las
    herramientas, los encabezados de las capas y del catálogo de especies, y `.gitignore`. La columna «referencia» de
    las reglas que esperan al servidor apunta ahora a un archivo o a FASE2-Y-TRASPASO, no a una decisión.
  · Se quedan los identificadores que son código: las reglas (`R-D01`, `S-05`…), las comprobaciones de la auditoría de
    la hoja (`D1`, `D2`, `D3`) y la etiqueta de la versión en el pie («Bloque N»), que sirve para saber qué versión
    tiene el teléfono.
  · `docs/` (DECISIONES, BITACORA, MEJORAS, revisiones y traspaso) se queda como está: es la historia del proyecto.
    Liber lo eligió sabiendo que el repositorio es público.

- **D277. El servidor con la forma de los módulos del SIA (bloque 197).**
  08-10-2026. Liber pidió revisar el backend del SIA y preparar el proyecto para que el SIA trabaje lo menos
  posible y todo quede como lo hace el SIA. La revisión y el plan están en `docs/ALINEACION-SIA.md`.
  · El SIA ya tiene un módulo `plantacion`, que sustituyó a un sistema anterior. El SRP va aparte, convive
    con él y lo sustituye cuando funcione; entonces el SIA retira el viejo (Liber).
  · Liber aprobó: el esquema sigue siendo `srp`, con la cuenta `srp_api` y la ruta `/api/srp`; el servicio
    pasa a TypeScript con la forma de los módulos del SIA. Queda abierta, para el SIA, dónde viven las
    cuentas de las personas.
  · Hecho en este bloque: los guiones pasan a `servidor/db/srp/` con la numeración del SIA; una sola cuenta,
    `srp_api`, en lugar de `srp_propietario` y `srp_servicio` (los objetos quedan a nombre de quien instala,
    como en el SIA); alcaldías, colonias del IECM y malla UGA se leen de `territorio` con
    `territorio_lectura`, sin copia propia; queda en `srp` sólo la capa de colonias prioritarias, que es otro
    marco de colonias (2,243); una segunda instalación se detiene sin tocar nada; la base local lleva una
    réplica de las tablas de `territorio`, que nunca se entrega.
  · Las capas de la aplicación van en orden de clave, y el servidor desempata por clave: en un punto sobre
    un borde compartido, el teléfono y el servidor eligen el mismo polígono.
  · La demostración no deja árboles fuera de la ciudad: en el límite con el Estado de México, el árbol que
    simula un error de captura (a unos 390 m de su sitio) podía salir de la capa de alcaldías y quedar sin
    alcaldía ni folio. Si sale, se queda en el punto del sitio. Apareció al cambiar el orden de las capas,
    porque la demostración elige colonias por su posición.

- **D278. Sin código muerto en la aplicación (bloque 198).**
  08-10-2026. Liber pidió una auditoría de limpieza antes de entregar: código que nada usa, comentarios y
  etiquetas de pruebas con historia, nombres de archivo y documentación. Sin subagentes, como manda la regla
  del proyecto; `servidor/` queda para después de la fase 2, que lo reescribe.
  · Se buscó lo que nada usa en todo el proyecto a la vez (JS, HTML, CSS, pruebas y herramientas), también
    con nombres armados al vuelo, con un analizador de JS, eslint (variables locales, código inalcanzable) y
    pyflakes. Se quitaron nueve funciones y propiedades sin uso, una variable local y dos imports de Python.
    Las 467 clases de la hoja se usan; no había archivos sin cargar ni nombrados por su historia.
  · Las etiquetas de las pruebas dicen sólo qué comprueban: sin «ya no» cuando habla de algo que se quitó del
    sistema, y sin claves de auditoría (A5, B8, M16…). Las reglas del folio (R1 a R8) se quedan: el código
    también las nombra.
  · La documentación técnica nombra la fuente vigente del catálogo de especies y los cinco archivos de `js/`
    que faltaban en el README.

- **D279. Auditoría integral de la aplicación antes del traspaso (bloque 199).**
  08-10-2026. Liber pidió una auditoría integral y profesional antes de pasar el sistema al SIA: ahora la
  aplicación y, al terminar sus fases, el servidor; los cuatro frentes (seguridad y datos personales,
  integridad, accesibilidad y uso en campo, código y rendimiento); corrigiendo sobre la marcha lo que no
  cambia pantallas ni decisiones. El informe está en `docs/AUDITORIA-INTEGRAL-APP.md`.
  · Corregido: identificadores UUID también sin `crypto.randomUUID`; mapas fijos sin marcador enfocable y
    como grupo con su etiqueta; la API fuera de la caché del service worker; el texto del periodo de los
    filtros en una sola función; el traspaso al día con `territorio`.
  · Para el SIA, en el § 4 del traspaso: compresión y caché del servidor web, y las cabeceras de seguridad
    que una etiqueta `<meta>` no puede poner (`frame-ancestors`, transporte, tipo, permisos).
  · Aceptado: los puntos encimados en el mapa de la jornada, por la excepción «equivalente» de WCAG 2.5.8.
  · Cobertura de las pruebas: 98.6 % de los renglones de `js/`, medida con el perfilador de V8. La medición encontró
    cuatro funciones sin uso dentro de objetos armados al vuelo (`fijarDia`, `etiqueta`, `contar`, `resumen`): quitadas.

- **D280. La sesión vence tras una semana sin uso (bloque 200).**
  09-10-2026. Liber: la sesión dura una semana; si en una semana no se entra, pide la contraseña otra vez. Sin
  límite total: quien entra al menos una vez por semana no vuelve a escribirla.
  · Cada uso renueva la semana (`expira_en` se recorre a lo más una vez por minuto). Desactivar la cuenta o su
    institución, o cambiar o restablecer la contraseña, sigue cerrando sus sesiones al instante.
  · La cookie dura 400 días, lo más que admiten los navegadores; quien decide si la sesión vale es el servidor.
  · Sustituye a las 12 horas sin uso y 7 días como máximo de D259. Parámetro: `SRP_SESION_INACTIVIDAD_DIAS`.

- **D281. El mes y el año, dentro de «Un periodo» (bloque 201).**
  09-10-2026. Liber propuso quitar «Este mes» y «Este año», porque se pueden elegir con «Un periodo»; eligió la
  variante de dejarlos dentro de «Un periodo» para que ver un mes no cueste unos siete toques.
  · Registros, Jornadas y Fotografías: la fila queda en cuatro atajos y un renglón (Todas · Hoy · Un día ·
    Un periodo). Dentro de «Un periodo», «Este mes», «Mes pasado» (nuevo) y «Este año» llenan Desde y Hasta
    y aplican; el que coincide con el rango aplicado queda marcado.
  · El periodo es un día o un rango: se retira el filtro interno por año y mes. Un mes o un año completos se
    nombran en la ficha por su nombre («Septiembre de 2026», «2026»). Supervisión y Mi avance no cambian.

- **D282. Auditoría completa del proyecto (bloque 202).**
  12-10-2026. Liber pidió la auditoría más completa posible: archivos, código sin uso, persistencia, reglas,
  conexiones, rapidez, diseño, experiencia de uso, textos, botones, avisos y tipografía. Informe en
  `docs/AUDITORIA-COMPLETA.md`; lo que cambia la pantalla, en propuestas que se aprueban antes.
  · Corregido: repositorio local compactado (37 → 5 MB); README al día con los archivos y la forma de servir la
    app; la limpieza heredada del respaldo y su prueba, fuera; títulos «BLOQUE n:» de las pruebas, fuera; dos
    reglas documentadas con funciones que ya no existen; el proveedor institucional y el aviso de privacidad,
    al día en lo que no se ve.
  · Recomendación para la fase 4: fotografías en un almacén aparte en el teléfono y depuración de lo ya
    confirmado por el servidor, antes de que un año de trabajo pese cientos de megas en cada lista.

- **D283. Territorios de Paz, Utopías y «Solicitud especial» (bloque 202).**
  12-10-2026. Liber pidió dos programas nuevos en Registrar jornada, que «Solicitud» se llame «Solicitud
  especial» y que los «Seleccione…» de Programa y Quién lo solicita dejen de ser una opción de la lista.
  · «Territorios de Paz» (`p-territorios-paz`) y «Utopías» (`p-utopias`) llegan de arranque sólo para SEDEMA,
    como Centro Histórico y Compensaciones; la Administración los abre a otros tipos de institución en
    Catálogos › Programas. En la lista van por orden alfabético, entre Reforestación Urbana, primero, y
    «Solicitud especial», al final.
  · «Solicitud especial» conserva su identificador y su clave (`p-solicitud`, `SOLICITUD`): lo capturado no cambia.
  · Un teléfono con capturas recibe los dos programas y el nombre nuevo con el sello de datos; un programa que
    la Administración ya editó no se renombra.
  · «Seleccione un programa» y «Seleccione quién lo solicita» se ven mientras no hay nada elegido y no
    aparecen al abrir la lista. Las demás listas con «Seleccione…» (área, perfil, institución, tipo, cabo del
    relevo) no cambian.

- **D284. Las 12 propuestas de la auditoría completa (bloque 203).**
  12-10-2026. Liber aprobó las 12 propuestas de `docs/AUDITORIA-COMPLETA.md` § 3.
  · Área de toque: los controles que se ven de 28 a 40 px responden en 44 px con un `::after` transparente,
    junto a la regla de cada componente; se ven igual. El selector «Resultados por página» crece a 44 px a la
    vista, porque un selector no admite área ampliada.
  · Versión: `SRP.util.textoVersion()` lleva el bloque sólo con datos de prueba.
  · Palabras: «teléfono» en lo que ve el cabo; «este equipo» en Configuración, en los datos de prueba y en los
    errores que puede ver cualquiera. La auditoría vigila que «dispositivo» no vuelva a lo que se ve.
  · El aviso del acceso de prueba es una advertencia: ámbar (`--editar`).
  · Interlineados: 1, 1.2 y 1.5; la auditoría de la hoja marca cualquier otro. Monoespaciada: `--fuente-mono`.
  · Crédito del mapa: un renglón a lo ancho del mapa (`container-type` en el mapa y `cqw`), en teléfono y en
    computadora.
  · Listas: `LISTA_PAGINA_ANCHA` (25) desde 701 px de ancho; lo que cada quien elige se sigue recordando.

- **D285. Súper auditoría antes del servidor (bloque 204).**
  12-10-2026. Liber pidió dejar todo limpio y probado antes de la fase 2, en cuatro frentes: otros
  navegadores, pruebas confiables, el servidor actual y librerías y migraciones. Informe en
  `docs/AUDITORIA-COMPLETA.md` § 5.
  · La prueba elige el motor (`SRP_MOTOR`) y la fecha (`SRP_HOY`), y espera la marca `data-listo` que pone la
    app al arrancar, no tiempos fijos. El WebKit de Playwright para Windows no sustituye a Safari: sin campo
    de fecha ni `overscroll-behavior`, y se cae sin red con el service worker; Safari real queda en M170 y M46.
  · Servidor: cada intento de acceso se anota en la base antes de verificar la contraseña, en un solo paso;
    antes, intentos simultáneos no bloqueaban la cuenta. La temporal reparte parejo sus letras.
  · Pruebas que dependían del día (años escritos a mano, «Este año» con datos de agosto, Supervisión en un
    lunes 1): calculan lo esperado con la fecha del día.
  · Para la fase 4: lo que baje del servidor al teléfono se escribe por partes y se mide en un iPhone real;
    escribir 17,800 árboles de golpe tomó 11 minutos en WebKit.

- **D286. Lo que el SIA pidió a otros proyectos, y una guía para los nuevos (bloque 205).**
  12-10-2026. Liber compartió las características del SIA y la revisión que su equipo hizo de dos paquetes
  (Reforestación y Categorías de Protección), y pidió aplicarlas al SRP y sacar de ellas una guía para
  empezar proyectos nuevos ya alineados al SIA.
  · `docs/ALINEACION-SIA.md` § 6: quince puntos, cada uno con su estado en el SRP y su fase. Para la fase 2:
    un mismo 401 para toda entrada fallida; el paquete como lo revisa el SIA (ZIP con su suma, manifiesto,
    diff sobre `sia-backend`, `typecheck`); la guía de instalación con su orden y su fragmento del servidor
    web. Para la 3: el límite por procedencia con el módulo común del SIA y scrypt con N=2^14. Para la 4:
    tandas de menos de un minuto, fotografías con su estimado de espacio, bitácora inmutable por disparador.
  · Decisión 3 (dónde viven las cuentas): el SIA se inclina por el esquema propio cuando las personas son
    externas y la oficina da las altas, si queda por escrito quién las opera. Falta ese acuerdo.
  · Pendiente de Liber: de qué catálogo salen las 2,243 colonias del modelo de priorización; el SIA no
    quiere una tercera capa de colonias si la prioridad cabe en una existente.
  · `docs/GUIA-PROYECTOS-SIA.md`: cómo está montado el SIA, lo que se decide antes de programar, base,
    backend, cuentas, servidor web, capas, aplicación, paquete y lista de verificación. Sin direcciones,
    nombres de equipo, versiones ni detalles de seguridad de la infraestructura.
  · El documento de infraestructura no se copia a ningún archivo: de él se tomaron sólo reglas de diseño.

- **D287. El servidor del SRP con lo que el SIA pidió a otros proyectos (bloque 206).**
  12-10-2026. Liber pidió aplicar al SRP lo de `docs/ALINEACION-SIA.md` § 6. Se tomó como modelo el módulo
  `acceso` de la versión vigente de `sia-backend`.
  · Toda entrada fallida responde el mismo 401, con el mismo mensaje, y verifica la contraseña también en la
    cuenta bloqueada o desactivada, para que el tiempo no diga nada: «Correo o contraseña incorrectos. Si son
    correctos y no puede entrar, consulte a la Administración global.» Sólo a quien escribió la contraseña
    correcta se le dice que su temporal venció.
  · Contraseñas en el formato de `acceso`: scrypt N=2^14, r=8, p=1, sal de 16 bytes, 64 de derivada, en
    base64url, texto en NFKC. Las guardadas con el formato anterior siguen verificando.
  · Sesión como `acceso`: testigo de 32 bytes en base64url, revisado antes de buscarlo; su resumen sha256 en
    hexadecimal, con su regla en la tabla; cookie `sia_srp_sesion`. La duración sigue siendo la del SRP.
  · La bitácora no se edita, no se borra y no se vacía, por disparadores que alcanzan también a quien
    administra la base.
  · Se conserva lo que el SRP hace mejor que `acceso`: el intento se anota antes de verificar, así que
    intentos simultáneos no pasan del máximo.
  · Dos saltos conocidos por omisión (`SRP_PROXY`). El límite por procedencia espera a la fase 3, con el
    `procedencia.ts` del SIA, que hoy todavía toma la última entrada de `X-Forwarded-For`.
  · `servidor/servidor-web/srp.conf`, `herramientas/empaquetar.py` y la instalación en el orden del SIA.

- **D288. El servidor en TypeScript, con la forma de un módulo del SIA (bloque 208).**
  12-10-2026. Fase 2 de `docs/ALINEACION-SIA.md`, aprobada por Liber el 08-10-2026 (decisión 2 de ese
  documento).
  · El módulo vive en `servidor/src/modulos/srp/` y es lo único que viaja: `crearRutasSrp(pool)` da sus
    rutas y el backend central lo monta en `/api/srp` con su propia conexión (`SRP_DB_USER`, `SRP_DB_PASS`).
    El resto de `servidor/src/` sirve para correrlo fuera del SIA, en desarrollo y en las pruebas.
  · Mismas herramientas y versiones que `sia-backend`: Express 5, TypeScript 7 con su `tsconfig.check.json`,
    `tsup`. Sin dependencias nuevas.
  · Errores con la forma del SIA (`errores.ts`): el detalle sólo al registro, 503 si la base no responde,
    falta de permiso de `srp_api` señalada como tal. La respuesta sigue siendo `{ codigo, mensaje }`, que la
    aplicación necesita para distinguir una sesión vencida de una contraseña mala.
  · La primera cuenta, como las da el SIA: `deploy/srp-cuenta-inicial.mjs` calcula el resumen en el equipo
    de quien administra e imprime sólo el SQL; la temporal sale una vez por la salida de errores y nunca
    toca la base. Antes, `npm run cuenta-inicial` la escribía directo en la base.
  · El paquete se probó dentro de una copia de `sia-backend`: el diff aplica limpio, `npm run typecheck`
    sin errores y el binario compilado del SIA, con el módulo adentro y conectado como `srp_api`, pasa la
    prueba de humo. El diff y los archivos completos llevan líneas del repositorio del SIA: se arman y se
    guardan sólo en `servidor/local/`, que no se sube.

- **D289. El paquete de la fase 2 va al SIA para revisión, en 0.9.64 (bloque 209).**
  12-10-2026. La guía del SIA pide que todo paquete entregado lleve `VERSION` en 1 o más. Liber eligió
  mandar el de la fase 2 para revisión, en la versión de prueba 0.9.64, y dejar el 1 para la primera
  instalación, con el sistema completo (la aplicación conectada y la recepción de la fase 4). Así el SIA
  revisa la forma del módulo antes de que crezca, sin instalar algo que nadie puede usar todavía.
  · El paquete lleva `VERSION` y su LEEME lo dice desde el principio, junto con lo que falta para la
    versión 1.
  · `empaquetar.py` pide `VERSION` y la misma versión en el LEEME. Se detiene con 0.N, salvo con
    `--revision` y un LEEME que diga «para revisión». La guía recoge esa excepción.

- **D290. Los permisos de cada perfil en el servidor y el registro de entradas (bloque 210).**
  13-10-2026. Fase 3, en lo que no depende de las respuestas del SIA; lo aprobó Liber.
  · `permisos.ts` tiene las reglas de `js/permisos.js` (perfiles, alcance y acciones) y el servidor las
    impone. Una prueba carga `js/permisos.js` tal cual y compara las dos, perfil por perfil, acción por
    acción, sobre cientos de registros de borde. Si cambia una regla, cambia en los dos lados.
  · Qué árboles ve cada cuenta: los de su alcance y, de una jornada donde estuvo de relevo sin ser su
    titular, todos los de esa jornada. Así los enseña hoy la vista de Jornadas de la aplicación.
  · La consulta aplica el alcance en la base (`alcanceSql`, `veArbolSql`), sin traer todo a memoria, y se
    comprueba contra la aplicación con todas las cuentas y todos los árboles de la base local.
  · `GET /jornadas` y `GET /plantaciones` van por páginas en orden de identificador, sin la fotografía y
    con las fechas en UTC. Una cuenta con un perfil que no existe no ve nada.
  · `srp.bitacora_acceso` tiene la forma de `acceso.bitacora`: entrada, entrada fallida, bloqueo, salida y
    cambio de contraseña, con procedencia y navegador. Sólo crece, como `srp.bitacora`.
  · Una cuenta que ya intentó entrar no se elimina, porque su registro la sostiene: se desactiva.
  · La procedencia se importa del módulo común del SIA (`src/comun/procedencia.ts`) y no se copia. Fuera
    del SIA la da un sustituto local con las mismas dos funciones, que no viaja.
  · El esquema sigue en la versión 1: no se ha instalado en ninguna parte. El paquete de revisión de la
    fase 2 no trae la tabla nueva; el de la versión 1 la traerá.
  · Las pruebas del servidor corren en un orden fijo, primero la que instala la base, y cada una con un
    tope de diez minutos. La limpieza deshace y cierra su conexión aunque falle. Una corrida interrumpida
    había dejado una conexión con bloqueos, y la siguiente esperó siete horas.

- **D291. Los catálogos en el servidor (bloque 211).**
  14-10-2026. Paso 2 de lo que se puede avanzar sin las respuestas del SIA.
  · `catalogos.ts` lleva las reglas del editor de catálogos de la aplicación (`js/catalogos.js`): las mismas
    validaciones y mensajes, y las mismas claves que pone el sistema. Una prueba carga `js/catalogos.js`
    tal cual y compara la validación caso por caso.
  · Lo que en la aplicación limita la pantalla (una lista para elegir el tipo de institución, la
    distribución o los tipos de un programa) aquí se revisa aparte, porque al servidor le puede llegar
    cualquier cosa.
  · Un valor con uso no se elimina. El uso se cuenta con las mismas relaciones que la aplicación, y una
    prueba comprueba que sean las llaves foráneas de la base. Si alguien empieza a usarlo entre la cuenta y
    el borrado, la llave lo detiene.
  · Las altas y ediciones de un mismo catálogo van una tras otra, para que la clave sugerida y el
    consecutivo de especies no se repitan. Las lecturas y los registros de campo no esperan.
  · Desactivar lo que ya estaba desactivado no deja renglón en la bitácora: no es un cambio.
  · Los parámetros no se pasaron al servidor. Hoy son fijos y su pantalla sólo los muestra; hacerlos
    editables cambia esa pantalla y espera la decisión de Liber.

- **D292. La recepción de jornadas y árboles nuevos, y el folio (bloque 212).**
  14-10-2026. Paso 3, primera parte (3a). Liber confirmó que nada se conecta todavía a un servidor real: se
  prepara el paquete para que lo monte el SIA.
  · Una sola ruta, `POST /envios`, recibe operaciones con el nombre de la acción de permisos que las
    autoriza; hoy `jornada.crear` y `registro.crear`. Así la cola del teléfono (S-18) manda cada operación
    tal cual, y las que siguen se agregan con su nombre.
  · Hasta 100 operaciones por envío, cada una en su propia transacción, para que una rechazada no detenga a
    las demás y cada envío termine en mucho menos de un minuto (§ 6.3 de la alineación).
  · El id del registro es la clave (R4): reenviar da la misma respuesta. Si el id ya es de otra cuenta, se
    rechaza.
  · El servidor vuelve a ubicar el punto y pone autor, institución, estado y programa. Las reglas y los
    mensajes son los de «Iniciar jornada» y «Registrar árbol».
  · El folio se asigna al recibir el árbol (R3), de una secuencia por celda que se lee e incrementa en un
    solo paso (R5). Lo que se congela (R8) va en `srp.folios`, una tabla del servidor: `plantaciones`
    sigue siendo la misma tabla del teléfono. En el tope de 99,999 el árbol se recibe PROVISIONAL (R6). Un
    disparador impide cambiar o anular un folio (R7).
  · Al cargar datos que ya traen folio, la secuencia de cada celda se pone después del más alto. Es la
    única vez que se mira el folio más alto; al asignar, nunca.
  · Quedan para después: la fotografía (3d), la prioridad congelada con el árbol y la jornada (fila 19) y
    el aviso de posible duplicado (fila 8).
  · Corrige D291: los parámetros ya estaban decididos desde D195 (en el servidor, que los cambie la
    Administración global y los reciban los teléfonos). Se hacen como está decidido; el cambio de su
    pantalla se muestra a Liber con el antes y el después al conectar la aplicación.

- **D293. Los cambios a un árbol en el servidor (bloque 213).**
  14-10-2026. Paso 3b.
  · `registro.editar`, `registro.eliminar`, `registro.restaurar`, `registro.sustituir` y `registro.mover`
    llegan por `POST /envios`, con las reglas, las bitácoras y los efectos de `js/formulario.js`,
    `js/registros.js` y `js/jornadas.js`.
  · La versión de un registro es el momento de su último cambio en el servidor, o el de su alta (S-16). Los
    cambios del servidor se fechan al milésimo de segundo, la precisión con que el teléfono guarda las
    fechas, para que la versión vaya y vuelva sin perder nada.
  · Una versión que ya no es la vigente no escribe: se responde con el registro vigente. Un reenvío de algo
    ya aplicado (el árbol ya está eliminado, ya está en la jornada destino, ya tiene esos valores) se
    reconoce y no se repite, sin pedir versión.
  · La edición recibe sólo los campos que cambiaron y vuelve a calcular el territorio siempre, como la
    aplicación. Una especie desactivada se conserva si el árbol ya la tenía; una nueva tiene que estar
    activa.
  · Se editan, eliminan y mueven los árboles activos, y se restauran los eliminados: son los que la
    aplicación ofrece en sus listas.
  · La sustitución no pide la versión del original: lo que cuenta es que siga activo y sin sustituto, que
    es lo que la aplicación revisa. El reporte de la jornada deja de estar vigente también al sustituir
    (fila 25); la aplicación hoy no lo hace porque reabre la jornada para registrar el sustituto.
  · Lo que cambia de otros registros (el original de un sustituto, la jornada cuyo reporte deja de estar
    vigente, la jornada de origen al mover) vuelve en `otras`, para que el teléfono los ponga al día.
  · `recepcion.ts` se separó en cuatro: la ruta, lo común, las jornadas y los árboles.

- **D294. La vida de la jornada en el servidor (bloque 214).**
  14-10-2026. Paso 3c.
  · Ocho operaciones por `POST /envios`: `jornada.editar`, `.cerrar`, `.reabrir`, `.revisar`, `.cierre`,
    `.reporte`, `.relevo` y `.eliminar`. Las seis primeras piden el permiso `jornada.editar`, como en la
    aplicación; el nombre de la operación dice qué hace. Reglas, mensajes, bitácora y efectos de
    `js/jornadas.js`, `js/jornada-activa.js` y `js/reportes.js`.
  · La versión de una jornada es el momento de su último cambio en el servidor, o el de su inicio (S-16).
  · Editar la jornada cambia sus árboles en la misma transacción: todos toman el programa nuevo y, los del
    día de inicio, la fecha nueva, con su renglón de bitácora cada uno (fila 18). Los árboles cambiados
    vuelven en `otras`.
  · Al editarla se conservan el programa y el solicitante que ya tenía aunque se hayan desactivado, como en
    las listas de la aplicación; uno nuevo tiene que estar activo y disponible para la institución de la
    jornada.
  · Los datos de cierre y el reporte son de una jornada cerrada; la aplicación sólo los ofrece así. El
    servidor copia del catálogo la placa, el modelo y el tipo del vehículo, y rechaza personal, apoyo,
    chófer y vehículo en las jornadas que no son de la Secretaría (fila 14).
  · En la bitácora de los puntos revisados, el servidor nombra cada árbol por su folio. La aplicación dice
    «punto 3», que es su lugar en la lista de la pantalla, y el servidor no lo conoce.
  · El relevo guarda su fecha al milésimo de segundo y en UTC, como la escribe el teléfono.
  · Eliminar una jornada ya eliminada se reconoce por su renglón en la bitácora y no se toma como error.

- **D295. Las fotografías como archivos (bloque 215).**
  14-10-2026. Paso 3d; § 6.11 de la alineación y fila 10 de FASE2-Y-TRASPASO.
  · Cada fotografía es un archivo en la carpeta `SRP_FOTOS_DIR`, fuera de la base y de lo publicado,
    nombrado por el `foto_id` de su árbol, en subcarpetas por sus dos primeros caracteres. En la base sólo
    queda su registro, `srp.fotografias`: árbol, tipo, peso, huella sha256, quién y cuándo. La tabla del
    teléfono conserva `foto_base64`, que en el servidor queda vacía.
  · La imagen viaja tal cual, no dentro de un JSON: pesa un tercio menos y no choca con el límite de 100 KB
    de las demás peticiones. Hasta `SRP_FOTO_MAXIMO_KB` (1024); se revisa que sea JPEG, PNG o WebP por sus
    primeros bytes.
  · Llega después de su árbol y de quien puede editarlo. No se reemplaza: una nueva lleva otro id, como ya
    hace la aplicación al cambiar la fotografía. La misma huella es un reenvío; otra distinta, un error.
  · El archivo se escribe con otro nombre y se renombra al terminar, antes de registrarlo: nunca queda
    registrada una fotografía a medias.
  · La descarga sigue el alcance de los árboles, y quien no ve el árbol recibe «no existe». Se puede guardar
    en el navegador, porque no cambia.
  · Sin carpeta, el módulo arranca igual: el SIA puede instalarlo antes de decidir dónde van las fotografías.
  · `GET /fotos/uso`, para la Administración: cuántas hay, cuánto ocupan y cuánto ocuparían en un año al
    ritmo de los últimos 30 días. Estimado: 60 a 120 KB por fotografía; un cabo con fotografía en cada árbol
    junta de 300 a 600 MB al año.
  · En la base local, la carga pasa a archivos las fotografías de la demostración (707), como las dejaría el
    servidor.
  · El guion de la cuenta pasa de `05-srp-rol-y-grants.sql` a `06-…`, para que el de las fotografías vaya
    antes que los permisos.

- **D296. Los parámetros en el servidor (bloque 216).**
  14-10-2026. Como lo decidió D195: se cambian en el servidor, para todos los teléfonos a la vez, sólo los
  cambia la Administración global y cada cambio va a la bitácora.
  · Son los trece valores que muestra Configuración › Parámetros, con el nombre que tienen en
    `js/config.js` y sus mismos valores de arranque. Una prueba los compara con `js/config.js` y con la
    pantalla.
  · Los valores de arranque, los rangos y la descripción viven en el módulo (`parametros.ts`); en la base
    sólo los cambiados (`srp.parametros`, en `06-srp-parametros.sql`). El guion de la cuenta pasa a
    `07-srp-rol-y-grants.sql`.
  · Los rangos los propuso Claude para que ningún valor deje al sistema sin sentido (una distancia de cero,
    un GPS que no espera); la aplicación hoy no los edita. Se revisan con Liber al conectar la pantalla de
    Parámetros, que pasará de sólo consulta a poder cambiarlos; ese cambio de pantalla se le muestra antes.
  · La bitácora del teléfono sólo admite cinco entidades, y los parámetros no son una. Se anotan como
    `catalogo`, con `parametro:CLAVE` de identificador, para no cambiar el diccionario de datos ni la
    aplicación por ahora.
  · La recepción toma del parámetro el margen del límite de la Ciudad.
  · Los parámetros del acceso siguen en el entorno del backend: son de seguridad y los fija el SIA.

- **D297. La prioridad de la colonia, congelada en el servidor (bloque 217).**
  14-10-2026. Como lo decidieron D249 y D250.
  · `srp.prioridad(lat, lng)` da la prioridad de la colonia de la capa propia donde cae el punto. Si dos
    colonias se enciman, la del polígono más pequeño, con la misma área plana que usa la aplicación.
  · Al recibir un árbol, un sustituto o una jornada, se congela su prioridad con la versión de la capa
    (`srp.prioridades`). Si la capa cambia, lo recibido conserva la suya.
  · Sólo corregir el punto de un árbol la vuelve a calcular: es una corrección, no un cambio de capa. El
    punto de una jornada no se edita.
  · Cada renglón apunta a su árbol o a su jornada con una llave y se va con él, así que nunca queda suelto.
    La primera versión lo identificaba sin llave, y al eliminar una jornada vacía quedaba suelto.
  · En la base local, la carga congela la de cada árbol y cada jornada con punto, como si los recibiera.
  · Todavía no se devuelve en las consultas. Se mostrará con los indicadores de Supervisión y el reporte, al
    conectar la aplicación; mientras, el teléfono la sigue calculando al consultar.

- **D298. Posible duplicado y bandeja de doble conteo, en el servidor (bloque 218).**
  14-10-2026. Como lo decidieron S-05 y D249.
  · Al recibir un árbol nuevo, un sustituto, uno restaurado o uno con el punto corregido, `srp.vecinos`
    busca el árbol activo más cercano de otra jornada a menos de la suma de las precisiones de los dos
    puntos, nunca menos que «Puntos duplicados» (4 m). Un punto puesto en el mapa o escrito no trae
    precisión: cuenta el piso.
  · Quedan fuera los de su misma jornada. Ahí avisa el teléfono, con su regla (misma especie a menos de
    4 m) y su «Está bien». Con la suma de las precisiones, 27 m en promedio en la demostración, seis de
    cada diez árboles tendrían un vecino así dentro de su jornada: ahí el aviso del servidor sólo haría
    ruido.
  · Misma institución: aviso en la respuesta (`duplicado`), del más cercano. Lleva folio, especie y
    jornada sólo si quien manda puede ver ese árbol; si no, sólo la distancia.
  · Otra institución: se recibe sin decir nada y la pareja va a `srp.duplicados`. Entra una vez por pareja,
    y de cada árbol sólo el más cercano, para que la bandeja no se llene. En la demostración, 270 de los
    17,192 árboles activos tienen un vecino así de otra institución (27 a menos de 4 m), y 355 uno de su
    institución en otra jornada.
  · La bandeja: `GET /duplicados` y `POST /duplicados/revision`, sólo para la Administración global.
    · Cada pareja se marca «mismo» o «distintos», con una nota, y una revisión no se cambia.
    · Si son el mismo árbol, se elimina uno como cualquier otro registro.
    · Un árbol eliminado saca la pareja de pendientes; si se restaura, vuelve.
  · La revisión no va a la bitácora: el historial de cada árbol sale de ella y lo ve su institución. La
    pareja guarda quién la revisó y cuándo.
  · El permiso es una acción nueva, `duplicado.revisar`, que por ahora sólo existe en el servidor
    (`ACCIONES_DEL_SERVIDOR`). La prueba de paridad comprueba que no esté en la aplicación. Al hacer la
    pantalla de la bandeja pasa a los dos lados, y esa pantalla se le muestra antes a Liber.
  · La carga de la demostración no llena la bandeja: la bandeja es de lo que se recibe.
  · `07-srp-duplicados.sql` es nuevo, y el guion de la cuenta pasa a `08-srp-rol-y-grants.sql`.

- **D299. Las pantallas de Parámetros y de la bandeja, y la misma especie en los posibles duplicados (bloque 219).**
  14-10-2026. Decisiones de Liber, con capturas de la propuesta hechas sobre la aplicación.
  · **Parámetros**, para la Administración global:
    · Cada valor lleva «Editar», con el lápiz. Abre un diálogo con la explicación, el campo, el rango, el
      valor de arranque y «Guardar».
    · Los que guardan dos valores —tamaño de la fotografía y renglones por página— llevan dos campos en su
      diálogo.
    · Un valor cambiado dice «Cambiado», cuándo, quién y cuál es el de arranque.
    · La nota de arriba dice que el cambio llega a cada teléfono al conectarse y queda en el Registro de
      cambios.
    · En teléfono, el valor baja bajo el nombre.
    · La tarjeta de Configuración dice cuántos valores hay y cuántos se cambiaron: «11 valores · 1 cambiado».
  · **Bandeja**: una tarjeta nueva en Configuración, «Posibles duplicados», con cuántas parejas faltan por
    revisar. En su pantalla:
    · la nota, «Mostrar» (por revisar, revisadas o todas) y el conteo;
    · una tarjeta por pareja con la distancia, la precisión sumada, el día en que se detectó y un mapa con los
      dos puntos: ámbar el que llegó después y azul el que ya estaba;
    · los datos de los dos árboles lado a lado: especie, folio, institución, quién lo registró, jornada,
      fecha, cómo se ubicó y colonia, cada uno con «Abrir en Registros»;
    · los botones «Es el mismo árbol» y «Son distintos».
  · **La regla**: sólo cuenta un árbol de la misma especie, la del catálogo o lo escrito en «Otra especie» sin
    acentos ni mayúsculas. Vale también para el aviso dentro de una institución. Sustituye en eso a S-05 y a
    D298.
    · Con la demostración cargada en la aplicación, la bandeja pasaba de 351 parejas a 32; con 4 m fijos
      serían 11. Liber eligió la misma especie con la suma de las precisiones.
    · Las especies de la demostración se asignaron al azar: con datos reales la diferencia será menor.
    · Si una institución escribió a mano una especie que está en el catálogo, esa pareja no sale.

- **D300. La conexión de la aplicación con el servidor (bloque 220, versión 0.9.65).**
  14-10-2026. Primera parte del paso 4, que Liber aprobó hacer por partes.
  · **Dónde está el servicio.** `CONFIG.API` es `/api/srp` del mismo sitio: el servidor web del SIA reenvía
    `/api/` a su backend. Un pedido sin respuesta en `ESPERA_SERVIDOR_MS` (20 s) cuenta como sin conexión.
  · **Un solo interruptor.** Con `ES_FICTICIO: false`, el acceso es siempre el del servicio, nunca el
    simulado. Para el paquete del SIA basta ese valor.
  · **`js/servidor.js`.** Es el único lugar que habla con el servicio, y nunca lanza: cada pedido dice si
    respondió, si faltó conexión o qué no aceptó, con el mensaje del servicio. Un 502, 503 o 504 del
    servidor web cuenta como falta de conexión. Si el servicio ya no reconoce la sesión, avisa a
    `SRP.sesion`.
  · **Entrar.** El servicio verifica correo y contraseña; luego bajan los seis catálogos, que reemplazan a
    los del teléfono, y la propia cuenta. Si los catálogos no bajan y el teléfono no tiene unos de antes, no
    se entra y se cierra la sesión del servicio.
  · **Volver a abrir.** Se entra sin esperar con la sesión anotada y la cuenta guardada, también sin señal.
    Si hay señal, el servicio confirma la sesión y se ponen al día la cuenta y los catálogos. Si la
    Administración le cambió el perfil, la institución, el nombre o la coordinación, se vuelve a entrar
    con lo nuevo.
  · **Sesión que ya no vale** (vencida, cerrada por la Administración, cuenta o institución desactivada):
    vuelve el acceso con el mensaje del servicio, y lo guardado en el teléfono se queda.
  · **Contraseña temporal.** La pantalla para cambiarla llega con el paso 5. Mientras, se dice y no se
    entra, y la sesión que abrió el servicio se cierra.
  · **Cerrar sesión** cierra también la del servicio. Sin señal, ésa vence sola.
  · **En desarrollo:**
    · `pruebas/servir.py` reenvía `/api/` al servicio local, como el servidor web del SIA.
    · `pruebas/prueba_conexion.py` prueba todo lo anterior en un navegador, con `ES_FICTICIO: false` sólo
      dentro de la prueba.
  · Con datos de prueba nada cambia: nada sale del teléfono.

- **D301. Lo que baja del servidor, y lo enviado sólo en memoria (bloque 221, versión 0.9.66).**
  14-10-2026. Segunda parte del paso 4. Liber eligió seguir S-11 en lugar de guardar una copia de lo enviado,
  y aprobó los avisos con capturas.
  · **Lo que se queda en el teléfono**, para trabajar sin señal:
    · los catálogos y la cuenta;
    · las cuentas que ve cada quien (`GET /cuentas`, nuevo), con correo sólo para la Administración global;
    · los parámetros (`localStorage`), que se aplican al abrir, antes de que los use nadie;
    · y lo que aún no se envía.
  · **Lo enviado vive sólo en memoria.** Las jornadas y los árboles del alcance de cada quien llegan del
    servidor al entrar o al abrir con señal, por páginas de 2,000. Con la demostración, la Administración
    trae 17,481 árboles y 1,306 jornadas en unos 4 s, en esta computadora.
    · Al cerrar la aplicación o la sesión no queda nada.
    · `SRP.almacen` entrega lo enviado junto con lo del teléfono. Si un registro está en los dos lados, manda
      el del teléfono, que lleva lo que aún no se envía.
    · Las versiones «Locales» leen sólo lo del teléfono: la pastilla y la cola cuentan con ellas.
    · Editar algo enviado lo guarda en el teléfono hasta que se envíe (4c).
  · **Cuando falta lo enviado** (sin señal, o el servidor no lo dio), con lo que Liber aprobó:
    · Registros y Jornadas enseñan sólo lo del teléfono, con una franja ámbar, y el total dice «en este
      teléfono». Mientras llega, el total dice «Trayendo lo enviado del servidor…».
    · Supervisión (Mi avance, para el cabo) y Fotografías enseñan sólo un aviso, en lugar de cifras
      incompletas.
    · Si hay señal y el servidor falla, se dice «No se pudo traer lo enviado».
    · Al volver la señal se confirma la sesión y se trae lo que faltaba. Desde D364 se vuelve a pedir solo, y los
      árboles propios de la jornada abierta se guardan en el teléfono.
  · **Qué cuentas ve cada quien:**
    · el directivo de la Secretaría, todas; el de otra institución, las de la suya;
    · la coordinación, la suya, las de su cuadrilla y las de sus coordinadores;
    · el cabo, la suya y las de sus coordinadores;
    · y todos, a quien aparezca en lo que ven: titulares, relevos, encargados y quien editó.
  · **Pendiente:** las fotografías de lo enviado no vienen en la lista. Se pedirán al servidor al verlas;
    mientras, Fotografías y las miniaturas sólo enseñan las del teléfono.
  · Con datos de prueba nada cambia.

- **D302. Las fotografías de lo enviado, del servidor y sin copia (bloque 222, versión 0.9.67).**
  14-10-2026. Lo que quedó pendiente en D301, con la regla de S-11.
  · La fotografía de un árbol que guarda el teléfono va dentro del registro, como siempre. La de lo enviado
    se pide al servidor (`GET /fotos/:id`) sólo cuando se ve o se descarga:
    · la miniatura de Mis registros y la del detalle;
    · Fotografías;
    · la descarga de una o de todas en ZIP, pedidas de seis en seis;
    · la vista previa al corregir un árbol enviado.
  · **Sin copia en el teléfono.** El servidor respondía que el navegador podía guardarla un año (bloque 215).
    Eso chocaba con S-11, así que ahora responde `no-store` y cada fotografía se vuelve a pedir al verla.
    Pesan de 60 a 120 KB y sólo se piden las de la página que se ve.
  · **La que no llegó** —el árbol dice que tiene, pero el servidor no la tiene todavía— no se ve rota. En Mis
    registros queda la miniatura vacía; en Fotografías no ocupa cuadro. Si al descargar todas alguna no
    llega, se dice cuántas faltaron.
  · El peso que dice Fotografías es el de las que guarda el teléfono: las del servidor no se bajan para
    pesarlas.
  · Al corregir un árbol enviado, su fotografía se ve en la ficha sin bajarla al registro: el árbol conserva
    su foto_id.
  · Con datos de prueba nada cambia.

- **D303. El envío real: la cola de envío (bloque 223, versión 0.9.68).**
  14-10-2026. Tercera parte del paso 4.
  · **La cola** es un almacén nuevo del teléfono, `envios` (la base pasa a la versión 10). No es una tabla de
    datos del sistema: el diccionario la describe entre lo que guarda el teléfono, y el servidor no la tiene.
  · **Qué se anota.** Cada uno de los quince lugares donde la aplicación cambia una jornada o un árbol dice qué
    operación del servidor le corresponde. El almacén la anota en la cola en la misma transacción que el
    cambio, con la versión que el servidor tenía del registro: o quedan los dos o ninguno.
    · Lo que cambia junto pero hace el servidor por su cuenta no se anota: el original de un sustituto, el
      reporte que deja de estar vigente, los árboles que toman el programa de su jornada, las jornadas de un
      árbol que se mueve. El servidor lo hace y lo devuelve.
  · **Qué viaja.** Se arma al enviar, con el registro como esté entonces:
    · un alta lleva lo que se le corrigió antes de enviarla;
    · varias ediciones de algo ya enviado se juntan en una, con sólo los campos que cambiaron respecto de lo
      que tenía el servidor;
    · si otra operación del mismo registro espera, la versión se sabe cuando el servidor responde ésa;
    · un alta que se borró del teléfono antes de salir no manda nada de ese registro;
    · sólo se envía lo de quien tiene la sesión.
  · **Cómo se envía.** En orden, hasta cien por vez y nunca dos del mismo registro en el mismo envío.
    · Lo recibido sale de la cola y su respuesta manda: folio, territorio y versión.
    · Lo rechazado se queda con su motivo, detiene lo que sigue de ese registro y se dice en un aviso con el
      mensaje del servidor.
    · Un árbol cuya jornada todavía no llega espera.
    · La fotografía nueva sube después de su árbol; si el servidor aún no la recibe, se intenta después.
  · **Qué se queda en el teléfono (S-11).** Lo que espera envío, y la jornada abierta —o cerrada sin su
    reporte— con sus árboles. Lo demás sale con su historial y se sigue viendo como lo enviado.
  · **Lo que se ve** es lo del envío simulado, con el estado de la cola: la pastilla, la franja de atraso,
    «Enviar ahora», la franja «Guardado» y la marca «Por enviar». Los avisos no dicen «(simulado)».
  · **La sesión que vence** con un árbol a medias no saca a nadie del formulario: se avisa, y al guardarlo el
    envío que sigue pide entrar.
  · **Pendiente para 4d:** resolver desde la pantalla lo que el servidor no aceptó.
  · **Pendiente para 4d o después:** la jornada abierta del cabo que llega del servidor, iniciada en otro
    teléfono, se tiene sólo en memoria; sin señal no estaría.
  · **Pendiente para 4e:** la carga masiva sigue con el envío simulado.
  · Con datos de prueba nada cambia: el envío sigue simulado.

- **D304. Lo que el servidor no aceptó, resuelto desde la pantalla (bloque 224, versión 0.9.69).**
  15-10-2026. Cuarta parte del paso 4. Las pantallas las aprobó Liber con sus muestras.
  · **Cómo se dice.**
    · La franja de arriba, la misma del atraso, va antes que él: «El servidor no aceptó N cambios. Siguen
      guardados en el teléfono; revíselos para que no se queden sin enviar.», con «Revisar».
    · La tarjeta del árbol y la de la jornada dicen «No se pudo enviar», en rojo; la franja «Guardado» del
      formulario, también.
    · El aviso del envío dice el motivo y remite a «Revisar».
  · **La ventana «Cambios que el servidor no aceptó»** (`js/rechazos.js`). Cada cambio con su registro, qué
    se cambió, «Por qué» —el motivo del servidor, y el de cada campo si lo dio— y los botones que tocan:
    · alguien más cambió el registro antes: «Enviar mi cambio otra vez», que lo aplica sobre lo que hay ahora
      —sólo los campos que cambió la persona—, o «Quedarme con lo del servidor». Dice quién y cuándo, si esa
      cuenta se ve; si fue la misma cuenta, que fue desde otro teléfono;
    · los datos no pasan: «Corregir» abre el árbol en el formulario o la edición de la jornada, y al guardar
      se vuelve a enviar solo;
    · un alta que nunca llegó: «Eliminar este registro» la quita del teléfono con su historial, y el árbol
      que sustituía vuelve a contar como plantado. Una jornada con árboles en el teléfono no se elimina: se
      corrige;
    · lo demás —sin permiso, el registro ya no está o ya cambió de estado—: «Descartar mi cambio». El
      registro del teléfono vuelve a como lo tiene el servidor; si no se sabe, una corrección se deshace con
      lo que había antes;
    · falló el servidor: «Enviar otra vez».
    · Eliminar y descartar borran lo que hizo la persona: piden confirmación y llevan el borde rojo.
  · **Lo que no se vuelve a enviar solo.** Un rechazo espera a la persona, salvo uno por datos cuando se
    corrige el registro. Que el servidor no tenga su base en ese momento ya no es rechazo: espera y se
    intenta después.
  · **Al volver a la entrada** se cierra cualquier ventana que hubiera quedado abierta: encima de la entrada
    no dejaba escribir la contraseña. Lo encontró la prueba de conexión, con la sesión vencida y «Revisar»
    abierta.
  · Con datos de prueba nada cambia: el envío sigue simulado y no hay rechazos.
  · **Sigue pendiente:** la jornada abierta iniciada en otro teléfono se tiene sólo en memoria (4e o
    después); la carga masiva sigue con el envío simulado (4e).

- **D305. Los catálogos, en el servidor (bloque 225, versión 0.9.70).**
  15-10-2026. Primera parte de 4e, la administración conectada, que va en tres: catálogos, Parámetros y la
  bandeja de posibles duplicados, cada una probada y subida por separado.
  · **Con datos reales los catálogos viven en el servidor** (`js/catalogos.js`). Alta, edición, activar,
    desactivar y eliminar van allá: el servidor lo revisa con las mismas reglas que la pantalla y lo anota en
    su bitácora; el teléfono guarda el renglón que le devuelve y no escribe bitácora propia.
  · **La pantalla no cambia.** Revisa lo mismo antes de mandar, para que el error se vea al momento; lo que
    sólo el servidor puede saber —que otra persona ya dio de alta ese nombre— vuelve como error del campo, con
    el formulario abierto. «Guardar» dice «Guardando…» mientras responde.
  · **El uso de cada valor lo cuenta el servidor**, con todos los registros, no con los que tiene el teléfono.
    Si no responde, el uso dice «Sin dato» y no se ofrece eliminar.
  · **Sin conexión** se consultan, pero no cambian: el aviso lo dice.
  · Los demás teléfonos reciben los catálogos al entrar y al volver a abrir con señal.
  · **Pendiente:** con datos reales la bitácora de lo enviado está en el servidor, que todavía no tiene cómo
    consultarse desde la pantalla: el Registro de cambios de Configuración sólo ve lo del teléfono, y el
    historial de un árbol ya enviado dice «Sin movimientos registrados».
  · Con datos de prueba nada cambia.

- **D306. La bitácora, desde el servidor (bloque 226, versión 0.9.71).**
  15-10-2026. Segunda parte de 4e. Cierra el hueco que dejó ver el bloque 225: con datos reales el teléfono
  no guarda la bitácora de lo enviado (S-11), así que el historial de un árbol ya enviado decía «Sin
  movimientos registrados» y el Registro de cambios sólo veía lo del teléfono.
  · **Dos consultas nuevas en el servidor** (`historial.ts`), sólo de lectura:
    · `GET /plantaciones/:id/historial`: lo que se le hizo a un árbol, en orden. Sólo para quien ve el árbol;
      para los demás, como si no existiera.
    · `GET /cambios`: cuentas, catálogos, parámetros y cargas masivas, lo más reciente primero y por páginas.
      Sólo la Administración global.
    · Las fechas van al milésimo de segundo, como las demás del servicio: así las lee cualquier navegador.
  · **La hora de cada renglón de la bitácora es la del momento en que se anota**, no la del inicio de su
    transacción. El alta de un árbol y su folio, que pasan en la misma operación, tenían la misma hora y
    podían salir en desorden. Lo encontró la prueba nueva.
  · **En la aplicación** (`js/almacen.js`, `js/registros.js`, `js/configuracion.js`):
    · el historial de un árbol que ya llegó viene del servidor, con lo del teléfono que aún espera envío;
      el de uno que nunca ha llegado, o sin respuesta del servidor, es el del teléfono;
    · el Registro de cambios viene del servidor; sin respuesta, queda el del teléfono y se dice;
    · el Registro de cambios dice los parámetros como «Edición del parámetro Puntos duplicados · 4 → 6 m»;
    · la edición de un valor de catálogo que después se eliminó dice «elemento eliminado»; antes ponía el
      nombre del campo como si fuera el del valor.
  · Las pantallas no cambian. Con datos de prueba nada cambia.
  · **Sigue pendiente:** Parámetros editables y la bandeja de posibles duplicados (D299); la carga masiva
    conectada.

- **D307. Parámetros, que cambia la Administración (bloque 227, versión 0.9.72).**
  16-10-2026. Tercera parte de 4e, con la pantalla que aprobó Liber (D299).
  · **Con datos reales** (`js/configuracion.js`), cada valor de Configuración › Parámetros lleva «Editar», que
    abre su diálogo: la explicación, el campo —dos, en el tamaño de la fotografía y en los renglones por
    página—, el rango, el valor de arranque y «Guardar». Las esperas se escriben en segundos y el servidor las
    guarda en milisegundos.
  · **Lo que se revisa antes de mandar** es lo mismo que revisa el servidor: un número entero, dentro de su
    rango, de su lista si la tiene, y la precisión buena menor que la aceptable. Lo que sólo sabe el servidor
    —otra persona cambió la aceptable mientras tanto— vuelve como error del campo.
  · **Al guardar**, este teléfono toma el valor al momento; los demás, la próxima vez que se conectan. El
    cambio queda en el Registro de cambios como «Edición del parámetro …», con el antes y el después.
  · **Un valor que no es el de arranque** dice «Cambiado», el día, quién y cuál era el de arranque. La tarjeta
    de Configuración los cuenta: «11 valores · 1 cambiado».
  · «Puntos duplicados» dice además que el servidor la usa como la distancia mínima para avisar de árboles de
    otras jornadas.
  · **Sin conexión** se consultan sin «Editar», y se dice. **Con datos de prueba** no cambia nada: sólo se
    consultan, como antes.
  · La prueba del servidor que compara los parámetros con la pantalla busca ahora la función por su firma
    nueva.

- **D308. La bandeja de posibles duplicados (bloque 228, versión 0.9.73).**
  16-10-2026. Cuarta parte de 4e, con la pantalla que aprobó Liber (D299).
  · **La tarjeta** «Posibles duplicados», en Configuración, dice cuántas parejas faltan por revisar. Sólo con
    datos reales y para la Administración global: con datos de prueba no hay tarjeta y la vista no se abre.
  · **La pantalla** (`js/duplicados.js`): la nota, «Mostrar» (por revisar, revisadas o todas) y la cuenta. Cada
    pareja con la distancia de hoy —si se corrigió un punto, la nueva—, la precisión de los dos GPS sumada —
    sólo si los dos puntos vienen del GPS—, el día en que se detectó y un mapa con los dos puntos: ámbar el que
    llegó después y azul el que ya estaba. Abajo, los dos árboles uno junto al otro (en teléfono, uno bajo el
    otro) con especie, folio, institución, quién lo registró, jornada, fecha, cómo se ubicó y colonia, cada uno
    con «Abrir en Registros», que abre su ficha.
  · **La decisión**: «Es el mismo árbol» o «Son distintos». Queda en el servidor y no se vuelve a revisar. Si es
    el mismo, el aviso dice cómo seguir: eliminar uno de los dos desde su ficha. Las revisadas dicen cuándo,
    quién y qué se decidió.
  · **La nota dice «de la misma especie»** y el mínimo vigente de «Puntos duplicados»: la muestra aprobada
    era de antes de la regla de la misma especie y tenía los 4 m escritos.
  · **El permiso `duplicado.revisar`** pasa a las acciones de los dos lados (`js/permisos.js` y
    `permisos.ts`), como se había dicho al hacer la bandeja del servidor (D298).
  · **Si se cambia «Mostrar» mientras llega la lista anterior**, sólo cuenta la última consulta: la prueba
    encontró que una respuesta tardía podía pintar encima de la nueva.

- **D309. La carga masiva, en el servidor (bloque 229).**
  16-10-2026. Quinta parte de 4e, la del servidor; la pantalla se conecta en el bloque que sigue. Liber decidió
  qué hace «Deshacer carga» y si la carga pasa por la bandeja, y dijo que su histórico es de 5,000 árboles como
  mucho.
  · **El problema que se resolvió.** Con datos reales cada árbol recibe su folio, y un árbol con folio no se borra
    del servidor (R8): el folio nunca se repite. «Deshacer carga» no podía borrar.
  · **Decisión de Liber: deshacer oculta el lote.** Para quien usa el sistema se ve igual que en la versión de
    prueba: los árboles y sus jornadas desaparecen de las listas, del mapa y de las cifras, y el archivo se puede
    volver a cargar. En el servidor quedan, con sus árboles eliminados y su folio, que no se vuelve a usar.
  · **Decisión de Liber: la carga histórica no pasa por la bandeja** de posibles duplicados. Los árboles que
    lleguen después desde el campo sí se comparan con todo, como siempre.
  · **Cómo llega un lote** (`cargas.ts`, `08-srp-cargas.sql`, tabla `srp.cargas`):
    · por tandas de hasta 400 árboles, cada una con las jornadas que estrena; la aplicación mandará 300, que
      caben con holgura en los 100 KB de cada pedido;
    · cada tanda en su transacción: revisa cada renglón con las reglas de la aplicación —punto en la Ciudad,
      especie del catálogo, fecha no futura y la de su jornada, institución y programa que existen, sin
      repetidos y sin lo que ya está con la misma huella— y si uno no pasa no guarda nada de la tanda y dice qué
      renglones y por qué;
    · lo que guarda lleva territorio, prioridad, folio y bitácora, como cualquier árbol; reenviar una tanda no
      la repite;
    · mientras sube, nada del lote se ve (`srp.de_carga_oculta`, en las consultas de jornadas y árboles); al
      completarlo se ve entero, cada jornada se ubica en el centro de sus árboles —con la regla de la alcaldía de
      la aplicación— y la bitácora anota el lote;
    · un lote que no se terminó de subir también se quita.
  · **Medido en la base local:** 5,000 árboles en 17 tandas de 300, en 14 segundos; la tanda más lenta, 1.2 s.
  · La cuenta `srp_api` registra, completa y deshace lotes, y no los borra; el guion de la cuenta pasa a
    `09-srp-rol-y-grants.sql`.

- **D310. La pantalla de la carga masiva, conectada (bloque 230, versión 0.9.74).**
  16-10-2026. Última parte de 4e: con ella la administración queda conectada al servidor.
  · **Con datos reales** (`js/carga.js`), la revisión del archivo es la misma, en el teléfono. Al cargar, el lote
    va al servidor por tandas de 300 árboles (D309) y el botón dice «Subiendo tanda N de M…». Al terminar, el
    teléfono vuelve a traer lo enviado: los árboles se ven con su folio en Jornadas, Registros y Supervisión.
  · **Si algo falla a medias, no se carga nada.** Si el servidor no aceptó un renglón, se dice cuál y el lote se
    quita solo. Si se fue la conexión, el aviso pide quitar en «Cargas hechas» lo que haya quedado sin terminar.
  · **«Cargas hechas»** viene del servidor. Una carga sin terminar se ve ahí, sin contar en ningún lado, con
    «Deshacer carga». La confirmación de deshacer dice lo mismo que en la versión de prueba, sin los renglones
    de lo editado o agregado después, que sólo sabe el servidor (lo quita igual).
  · **«Deshacer carga»** la quita de la vista y de las cifras (decisión de Liber, D309), y el mismo archivo se
    puede volver a cargar.
  · Con datos de prueba nada cambia.

- **D311. «Cambie su contraseña», al entrar con una temporal (bloque 231, versión 0.9.75).**
  17-10-2026. Primera parte del paso 5, con la pantalla que aprobó Liber con su muestra.
  · **Con datos reales**, quien entra con la contraseña temporal que le dio la Administración no entra todavía:
    en lugar del formulario de entrada aparece «Cambie su contraseña», con su nombre. El servicio, mientras
    tanto, sólo le deja cambiarla (`/acceso/contrasena`).
  · **Lo que pide**, a la vista bajo el campo: al menos 10 caracteres, letras y números, y que no contenga su
    correo; además, que sea distinta de la temporal y que las dos coincidan. Se revisa en el teléfono para decir
    de una vez qué falta, y el servicio la vuelve a revisar con sus reglas.
  · **«Mostrar lo que escribo»** cambia los dos campos para verlos. **«Guardar y entrar»** la cambia y entra
    como siempre: bajan catálogos, cuentas y parámetros, y llega lo enviado. **«Salir sin cambiarla»** cierra la
    sesión que abrió el servicio.
  · El largo mínimo lo dice `CONTRASENA_MINIMA` (10), el mismo del servicio; si el SIA cambia el del servicio,
    el servicio dice el suyo al rechazar.
  · Si la Administración le restablece la contraseña mientras tenía la sesión abierta, al confirmar la sesión se
    le pide entrar con la temporal nueva.
  · Con datos de prueba nada cambia: no hay contraseñas.

- **D312. Usuarios, conectado (bloque 232, versión 0.9.76).**
  17-10-2026. Segunda parte del paso 5, con las pantallas que aprobó Liber con su muestra.
  · **Con datos reales** (`js/usuarios.js`), el alta, la edición, activar, desactivar y eliminar van al
    servidor, que los revisa con las mismas reglas del formulario; sólo cuando responde cambia el teléfono. Si
    el servidor no acepta algo, lo dice en su campo y el formulario sigue abierto. Sin conexión no cambia nada
    y se dice.
  · **La contraseña temporal** se ve una sola vez, en la ventana «Cuenta creada» (al dar de alta) o
    «Contraseña restablecida»: grande, en letra de ancho fijo, con «Copiar», cuándo vence, que al entrar se
    le pedirá cambiarla, que se entrega en persona o por teléfono y que no se vuelve a mostrar.
  · **«Restablecer contraseña»**, en la tuerca de cada cuenta activa salvo la propia, pregunta antes: la
    contraseña de ahora deja de servir y se cierra su sesión en todos sus teléfonos, sin perder lo que no haya
    enviado.
  · **Desactivar** cierra sus sesiones, y el aviso lo dice; «Deshacer» la vuelve a activar.
  · **Eliminar** sólo aparece si la cuenta no aparece en nada: ni en árboles, jornadas, otras cuentas o
    catálogos, ni coordina cabos, y nunca entró al sistema. Lo cuenta el servidor (`GET /cuentas/usos`) y lo
    vuelve a revisar al eliminar. Antes, una cuenta de coordinación con cabos que nunca había entrado se podía
    eliminar en el servidor, porque esa lista no es una llave foránea de la base: ahora no.
  · El texto aprobado decía que la temporal «sirve una sola vez»; en realidad sirve hasta que la persona
    escribe una propia o vence. La ventana dice sólo «Vence en 72 horas» (lo que diga el servicio).
  · Con datos de prueba nada cambia: no hay contraseñas, y no aparece «Restablecer contraseña».

- **D313. La revisión del servidor (bloque 233, versión 0.9.77).**
  17-10-2026. Antes del manual y del paquete v1. El informe está en `docs/REVISION-SERVIDOR.md`: 13
  hallazgos, ninguno crítico ni alto; los de severidad media, corregidos.
  · **Límite por procedencia**, lo que el SIA pide en todo paquete: pasadas 30 entradas fallidas desde una
    dirección en 15 minutos, esa dirección espera sin que se verifique nada. Esperaba a que el SIA corrigiera
    su módulo común de procedencia, y ya lo corrigió. Si un día diera la misma dirección para todos,
    `SRP_INTENTOS_POR_PROCEDENCIA=0` apaga el límite.
  · **La contraseña actual**, al cambiarla, cuenta como un intento de entrar: ya no se puede adivinar con
    una sesión abierta.
  · **En la base**, `srp_api` ya no puede borrar árboles, contraseñas ni sesiones, que el servicio nunca
    borra, y cada consulta suya se cancela a los 50 segundos.
  · **Integridad**: los textos llevan en el servidor los largos del formulario; dos envíos de la misma
    fotografía van uno a la vez; un árbol PROVISIONAL recibe su folio al editarlo, si ya se puede ubicar.
  · **Rendimiento**: dos índices. Lo más lento que trae un teléfono al entrar, todos los árboles para la
    Administración, tarda 0.3 s con los 17,479 de la base local.
  · **Para el SIA**: el plazo de conservación del registro de entradas, con el aviso de privacidad.
  · En la aplicación, los campos sin largo máximo lo tienen, y la entrada dice cuándo esperar.

- **D314. El manual de la Administración global (bloque 234, versión 0.9.78).**
  17-10-2026. Liber eligió un PDF con capturas, sólo para la Administración global; el uso en campo queda
  fuera.
  · **El manual** (`docs/manual/Manual-Administracion-SRP.pdf`, 23 páginas) tiene 13 secciones: para qué es,
    primeros pasos, entrar, Configuración, Usuarios, Catálogos, Parámetros, posibles duplicados, carga masiva,
    Registro de cambios, las demás pestañas, qué hacer si… y buenas prácticas.
  · **Las capturas son de la aplicación de verdad**, con datos reales contra el servicio local, y las toma
    `herramientas/manual_administracion.py`. La misma herramienta arma el PDF desde
    `docs/manual/manual-administracion.html` y pone en la portada la versión y la fecha. Así el manual se
    vuelve a generar cuando algo cambia: en el paquete v1 se rehace con la versión 1.
  · **Dos cuidados**, porque el repositorio es público: la contraseña temporal que se ve es de ejemplo, y
    ninguna captura enseña el catálogo de vehículos, que en la base local tiene las placas reales.
  · Las capturas son de teléfono, sin la franja de arriba ni las pestañas de abajo, que se repiten; una, de
    computadora. Se toman con Edge, si está instalado, para que el botón de archivo diga «Elegir archivo».
  · Al revisar las capturas apareció un texto mal armado en el Registro de cambios: de una cuenta que ya se
    eliminó decía «Alta de la cuenta cuenta eliminada». Ahora la nombra por su correo, que guardan su alta y
    su eliminación.

- **D315. La versión 1: el paquete de instalación para el SIA (bloque 235).**
  17-10-2026. Es lo que el SIA instala en su servidor; después la Administración global opera el sistema desde
  la pantalla, con el manual.
  · **Los catálogos de arranque los confirmó Liber**: los 7 programas, las 4 áreas con sus siglas, las 21
    instituciones y los 21 solicitantes. Las 79 especies van como vienen del Excel oficial, sin corregir
    nombres, y los 16 vehículos de la lista real, que sigue al día. Un cambio: Centro Histórico lo puede usar
    también el Gobierno de la CDMX. El permiso es por tipo de institución, así que vale para PAOT y SOBSE;
    Liber lo prefirió a un permiso institución por institución, que habría sido una función nueva.
  · **Los catálogos de arranque son los reales** y salen de `js/datos-ficticios.js` a
    `assets/catalogos/catalogos-arranque.js`. La versión de prueba los toma de ahí; sólo cambia que
    Coyoacán e Iztapalapa siguen activas, porque tienen cuentas y datos de demostración. Un teléfono de
    prueba con capturas recibe el permiso nuevo de Centro Histórico si nadie editó el programa.
  · **En el SIA se cargan con un guion SQL**, `datos/srp-datos-arranque.sql`, que escribe
    `servidor/datos-arranque.js`. Lleva los catálogos de arranque, las especies, los vehículos y la capa de
    colonias prioritarias. Va en una transacción, agrega lo que falte y la capa sólo si está vacía: correrlo
    otra vez no cambia nada. No lleva órdenes de psql, así que corre igual desde Node: «npm run cargar --
    arranque» carga el mismo guion en la base local. Las placas reales van sólo en el guion del paquete.
  · **La copia de la aplicación que se publica** la arma `herramientas/preparar_produccion.py`: pone
    `ES_FICTICIO` en false y quita las cuentas de prueba, los vehículos de prueba, la demostración y el
    espejo de campos, con su `<script>`. Sus botones y bloques se quedan en `index.html`, ocultos. Para que
    abra sin ellos, la revisión de arranque exige las cuentas de prueba y la demostración sólo en la versión
    de prueba, y lo que usa la versión real de esos archivos ahora sale de los catálogos de arranque.
  · **Versión 1** en `VERSION` y en la marca de `index.html`: la franja dice «Versión 1». Así lo pide la guía
    del SIA para un paquete que se instala.
  · La primera cuenta crea la Secretaría con el mismo nombre que su catálogo de arranque.
  · **El paquete** (`servidor/local/entrega-sia/srp-v1-2026-10-17/`, fuera de git) trae la aplicación, los
    guiones de la base, los datos de arranque, el cambio a `sia-backend` sobre su versión vigente (el diff y
    los archivos completos), el guion de la primera cuenta, el fragmento del servidor web, el manual en PDF,
    `VERSION` y un LEEME con la instalación en cinco pasos, lo que se verificó, lo que falta y las preguntas
    para el SIA.
  · **Se ensayó la instalación con los archivos del paquete**, en limpio: los guiones, la verificación como
    `srp_api`, los datos de arranque dos veces, la primera cuenta, el backend del SIA con el módulo y la
    aplicación real; la primera persona entra con la temporal, escribe la suya y ve los catálogos.
- **D316. La cola de envío: nada se queda atorado ni se pierde (bloque 236).**
  19-10-2026. Es el bloque 1 del plan de corrección de la auditoría del 19-10-2026, que Liber aprobó junto con
  el bloque 2, con sus pantallas.
  · **Una pestaña a la vez.** Con el SRP abierto en dos pestañas del mismo teléfono, cada una tenía su copia de
    la cola en memoria y limpiaba el teléfono según la suya: así se perdió un árbol. Liber eligió trabajar en
    una a la vez, frente a compartir la cola entre pestañas, que dejaba a la otra enseñando datos viejos. Trabaja
    la última que se abrió; las demás muestran «El SRP se abrió en otra pestaña» con «Usar aquí», que recarga y
    toma el turno. El turno se anota en localStorage, que avisa a las demás pestañas. Además, por si una pestaña
    alcanza a guardar algo al perder el turno: la limpieza decide con lo que espera en el almacén y el envío
    relee la cola del almacén antes de salir.
  · **Una corrección que al final dejó todo igual también viaja.** El servidor la reconoce como repetida y
    responde con el registro como lo tiene; de ahí toma su versión el cambio que sigue. Antes se descartaba en
    el teléfono, y el cambio siguiente esperaba para siempre una versión que nadie le iba a dar. Como red, una
    operación sin versión cuya anterior ya no está toma la del registro como lo tiene el servidor; si no es la
    vigente, el servidor lo dice y se resuelve en «Revisar».
  · **Lo que salió y no tuvo respuesta se reenvía tal como salió.** Queda marcado con lo que llevó y el
    servidor lo reconoce; lo que se cambie mientras tanto va en otra operación, después. Así ya no hay un falso
    «se cambió desde otro teléfono». Si el servidor contesta sin aplicarlo («la jornada todavía no llega»), o lo
    rechaza, la marca se quita y lo que se corrija vuelve a viajar con él.
  · **Una jornada eliminada en el servidor ya no se espera.** El servidor responde `JORNADA_ELIMINADA` cuando la
    bitácora dice que existió y se eliminó; si no, sigue siendo «todavía no llega». La jornada sale del teléfono
    con sus cambios pendientes; sus árboles sin enviar van a «Revisar» con «Pasar a otra jornada», sólo a las
    abiertas del cabo, donde el servidor los recibe, o «Eliminar este registro». Si era la activa, se elige o se
    inicia otra.
  · **La fotografía sólo sale de la cola con la confirmación del servicio**, que trae su id. Un «correcto» que
    no trae el JSON del servicio —una página de mantenimiento, el portal de una red wifi— cuenta como no tener
    señal, en todos los pedidos.
  · **Cerrar sesión con algo sin enviar se dice antes.** Liber eligió avisar y ofrecer enviarlo, frente a
    impedir que entre otra cuenta, que dejaría una tableta compartida bloqueada si esa persona no vuelve.
    «Enviar ahora» cierra la sesión si sale todo.
  · **La pastilla cuenta también las jornadas** con un cambio por enviar —el cierre, el reporte—, que antes no
    se veían: con ellas pendientes decía «Al día». Y se pone en rojo, como con el atraso, si algo lleva 30
    minutos sin salir aunque haya conexión (`MINUTOS_ENVIO_ATORADO`); la guía dice qué hacer.
  · **Lo que respondió el servidor se pone en el teléfono antes de soltar la operación**: si no cabe, la
    operación se queda y al reenviarla el servidor la reconoce. Antes el árbol se quedaba sin folio.
  · **En una jornada ya cerrada** el aviso dice «Esta jornada ya está cerrada: inicie otra en Nuevo registro o
    reábrala en Jornadas.», y no «No tiene permiso».
- **D317. Las fechas (bloque 237).**
  19-10-2026. Es el bloque 2 del plan de corrección de la auditoría del 19-10-2026.
  · **La fecha mínima es el 01-OCT-2024.** Liber: el programa empezó en octubre de 2024, así que ésos serán sus
    registros más viejos. Vale para jornadas, árboles, sustituciones y la carga masiva, en la pantalla y en el
    servidor (`CONFIG.FECHA_MINIMA` y `FECHA_MINIMA` del servicio, que deben ser la misma). Detiene también el
    año tecleado con dos cifras, que el campo de fecha deja como 0026. Al editar vale sólo si la fecha cambia:
    corregir una jornada o un árbol sin tocar su fecha no se detiene. Los datos de demostración de la versión
    de prueba empiezan en enero de 2024 y se quedan así: son de prueba, y la mínima sólo vale para lo nuevo o
    lo que cambia.
  · **En campo, una fecha de hace más de 30 días se confirma** (`DIAS_AVISO_FECHA`): «¿La fecha es correcta? El …
    fue hace N días.», con «Sí, es correcta» y «Corregirla». Así se detecta 2025 tecleado por 2026, que la
    fecha mínima no detiene. Liber lo pidió junto con la mínima, frente a sólo la mínima o a bloquear lo de más
    de un año. Pregunta sólo por una fecha nueva o cambiada —al iniciar o editar una jornada y en la fecha del
    árbol—, no por la que propone la jornada, y una vez confirmada no vuelve a preguntar por ella.
  · **«Hoy» es el de la Ciudad de México** (`CONFIG.ZONA`), como en el servidor, aunque el teléfono esté en otra
    zona o con un horario de verano viejo. La hora que se enseña también.
  · **La hora del teléfono se compara con la del servidor** en cada respuesta del servicio (la cabecera Date). Si
    difiere más de 10 minutos (`MINUTOS_RELOJ`), una franja ámbar arriba dice cuánto y qué hacer. Sólo cuenta la
    hora de una respuesta del servicio, no la de un portal de red. El servidor no guarda todavía su propia hora
    de recepción: lo capturado sin señal con el reloj mal, antes de ver la franja, queda con la fecha del
    teléfono.
  · **Con la aplicación abierta de un día para otro**, la fecha del árbol se pone al día antes de guardar y al
    volver a la aplicación; el campo se enseña porque la jornada ya es de otro día. Lo que se eligió a propósito
    se queda.
  · **Una fecha imposible** (mes 13, día 45) es una fecha no válida, con su mensaje; antes daba error interno y,
    en la carga masiva, tiraba la tanda.
- **D318. El servidor (bloque 238).**
  20-10-2026. Es el bloque 3 del plan de corrección de la auditoría del 19-10-2026.
  · **La carga masiva es una sola, de hasta 5,000 árboles** (Liber). El límite por archivo bajó de 20,000 a
    5,000, y el texto ya no dice «divídalo». Con una carga hecha, otro archivo se avisa antes de cargar, sin
    impedirlo: así se pueden subir después los renglones que se corrigieron. Liber lo prefirió a bloquear la
    segunda, que obligaría a deshacer la primera entera para corregir un renglón.
  · **Una carga a la vez**, en el servidor, con un candado: mientras un lote sube, otro no empieza, y se dice de
    quién y de qué archivo es el que sube. Un lote que deja de subir 15 minutos se quedó a medias y ya no
    estorba; se quita en «Cargas hechas». Al completar un lote se revisa otra vez que otro, completado mientras
    éste subía, no haya traído los mismos árboles. Un lote cuya primera tanda no pasa no se queda.
  · **Siempre queda una Administración global activa.** Desactivar, eliminar o quitarle el perfil a la última
    se rechaza con su mensaje, revisado con un candado en la misma transacción.
  · **Las cuentas y los valores de catálogo llevan versión al editarse**, como árboles y jornadas: el momento de
    su último cambio en el servidor, comparado al milésimo. Si otra Administración los cambió mientras tanto, el
    formulario se vuelve a llenar con lo suyo y lo dice (Liber eligió esto, frente a guardar sólo los campos
    cambiados). Una edición sin versión, de una aplicación de antes, no se revisa.
  · **Los largos máximos**, iguales en pantalla, en el servidor y en la base: nombre de catálogo 120, nombre
    científico 140, otros nombres comunes 400, modelo 40, tipo de vehículo 30, correo 254. La prueba que compara
    la validación de catálogos con la de la aplicación los incluye.
  · **Lo que la base no puede guardar** —un texto más largo que su columna, un número fuera de rango, una fecha
    imposible— es un dato que corregir (`DATOS_INVALIDOS`), no una falla del servidor.
  · **Las fotografías se revisan enteras**: una JPEG bloque por bloque hasta su imagen, una PNG hasta su bloque
    final, una WebP con su largo. Se guardan sin los datos de la cámara (la ubicación y el modelo del teléfono)
    y ninguna respuesta se interpreta por su contenido. Una fotografía es de un solo árbol.
  · **Lo raro de la API**: una precisión del GPS de más de 100 km queda sin dato; el carácter nulo se quita; una
    hora del teléfono del futuro o de antes del programa se cambia por la del servidor. La hora en que llegó cada
    árbol y cada jornada ya la guarda la bitácora, con la del servidor: no hizo falta otra columna.
  · **Desactivar una institución cierra al momento las sesiones de sus cuentas**, como lo decía el README.

- **D319. Los reportes y los archivos (bloque 239).**
  20-10-2026. Es el bloque 4 del plan de corrección de la auditoría del 19-10-2026. Liber aprobó el antes y el
  después del reporte y los avisos nuevos.
  · **El recuadro de datos del reporte se reparte entre páginas.** Un dato que en media columna pasaría de tres
    renglones ocupa el renglón entero, y si el recuadro no cabe en la página, sigue en la siguiente, con su fondo.
    Antes, una «Solicitud especial» con textos largos se salía por el pie. Las cinco cifras pasan a la página
    siguiente si ya no caben.
  · **La columna «Especie» guarda al menos 45 mm** en la tabla de ejemplares: un comentario con una palabra muy
    larga (un enlace) se parte en renglones en vez de aplastarla.
  · **Lo que la letra del PDF no tiene.** Roboto viene recortada al alfabeto latino. Todo texto de los dos PDF —el
    reporte de la jornada y el informe— pasa por un filtro: el acento escrito aparte se junta con su letra, las
    marcas invisibles se quitan, el tabulador es un espacio, y lo demás (emojis, otros alfabetos) sale como «?»,
    uno por tramo. El aviso al entregar el PDF lo dice. Lo guardado no cambia: sólo el documento.
  · **Los PDF traen sus propiedades**: título, asunto, la Secretaría como autora, el sistema y su versión como
    creador, el idioma (es-MX) y el título en la ventana del lector. No lleva el nombre de quien lo genera: ya va
    en el texto.
  · **El CSV en la codificación de Windows**, la que usa Excel en español con «CSV (delimitado por comas)», se lee:
    si el archivo no es UTF-8 válido, se lee con la de Windows. Antes respondía «faltan columnas».
  · **El Excel que genera el sistema** quita U+FFFE y U+FFFF, que el XML no admite: con uno solo, Excel daba el
    libro por dañado.
  · **Fotografías**: lo transparente de un PNG queda blanco al pasarlo a JPEG (antes, negro). Una HEIC —la de los
    iPhone— que el navegador no abre dice qué hacer: guardarla como JPG o subirla desde el teléfono. En el iPhone
    el navegador ya la entrega en JPEG.
- **D320. Las pruebas y las herramientas (bloque 240).**
  20-10-2026. Es el bloque 5 del plan de corrección de la auditoría del 19-10-2026. Liber decidió que las pruebas
  corran solas en GitHub en cada subida.
  · **La prueba completa, por tramos** (`pruebas/por_tramos.py`). Cada sección que abre su propia ventana corre en
    su propio proceso, con un tiempo máximo de 20 minutos. Un tramo que se detiene se anota, con el renglón de
    `prueba.py` donde se detuvo y el final de su salida, y los demás siguen. El primer tramo es el recorrido
    inicial, junto con las secciones que usan su misma ventana. Al final se suman comprobaciones, fallas y tramos
    detenidos. `prueba.py` se puede seguir corriendo de una pieza.
  · **Un equipo lento, simulado** (`--lento 4`, o `SRP_LENTO`): el navegador corre como en un equipo cuatro veces
    más lento (sólo Chromium). Así salen las esperas fijas que alcanzan en un equipo rápido y no en otro. Con ese
    freno, Playwright pierde la simulación «sin red» al recargar, y la prueba la vuelve a poner por su cuenta.
  · **Esperar a lo que se espera.** Las esperas fijas que fallaron con el equipo lento ahora esperan una condición:
    la lista pintada, la ficha abierta, el aviso a la vista. Lo que dura poco en pantalla, como la tarjeta
    «Registro exitoso» (un segundo), se anota en la página al mostrarse, no cuando la prueba alcanza a mirar.
    Quedan unas 1,700 esperas fijas que hoy alcanzan; la que falle se cambia igual.
  · **En GitHub** (`.github/workflows/pruebas.yml`), en cada subida a `main` y en cada propuesta de cambio, en un
    equipo con Linux y la zona horaria de la Ciudad, corren:
    – la sintaxis de los guiones: una secuencia de escape inválida es error;
    – la hoja de estilos, la consistencia y la presentación;
    – la prueba completa por tramos. Su resumen queda en la página de la corrida, y el resultado de cada tramo se
      guarda 14 días.
    No corren ahí el servicio ni la base de datos (`npm test` y `prueba_conexion.py`), que se prueban en el equipo de
    desarrollo. Tampoco lo que se compara con `originales/`, que no se sube: la prueba lo dice, y del catálogo de
    especies revisa lo publicado.
  · **`revisar.py`, al día**: llega a Nuevo registro como lo hace una persona, con «Detectar ubicación» e «Iniciar
    jornada». Sus 12 avisos falsos desaparecen.
  · **`prueba.py`, `auditoria.py` y `revisar.py` salen con 1 si algo falla**, para que GitHub marque la subida.
  · **Saltos de renglón LF** en los cinco generadores, también en Windows. La huella de las capas
    (`datos/HUELLA-CAPAS.json`) se volvió a sacar: estaba atrasada desde el bloque 197, cuando se regeneraron las
    capas. La herramienta de antes da lo mismo que la de ahora. Cambian cinco centroides en el sexto decimal (unos
    10 cm), muy por debajo de la tolerancia de la comparación con el SIA (unos 5 m).
  · **Las cuatro secuencias de escape inválidas** de `prueba.py`, corregidas.
  · **El empaquetador se detiene**, antes de escribir nada, si el paquete trae archivos de trabajo (respaldos,
    temporales, bitácoras, archivos del sistema) o un posible secreto. Un aviso revisado que no es secreto se anota en
    `AVISOS-REVISADOS.txt`, con la suma del archivo y el motivo; si el archivo cambia, vuelve a detenerse.
  · **Dos fallas de la aplicación que encontró el equipo lento:**
    – un mapa fijo (el de la ficha de un árbol o el de una pareja de duplicados) que se quitaba antes de ajustar su
      tamaño daba error en la consola. Ahora el ajuste se cancela al quitar el mapa;
    – en Jornadas, con dos atajos tocados seguidos, la lista que tardaba más en pintarse podía quedar encima de la
      última: «Hoy» marcado y todas las jornadas a la vista. Ahora cada pintura lleva su turno, como en «Posibles
      duplicados», y una que termina tarde ya no se pinta.
- **D321. Los documentos y la entrega (bloque 241).**
  21-10-2026. Es el bloque 6 del plan de corrección de la auditoría del 19-10-2026. Liber decidió el aviso de
  privacidad.
  · **Aviso de privacidad: no se requiere.** Se consultó con la Unidad de Transparencia (D249). Todos los
    documentos lo dicen igual. Falta su respuesta por escrito, como constancia para el SIA: va en «Lo que falta
    antes de operar» del paquete.
  · **Los pendientes del encabezado** que ya se resolvieron quedan tachados, con la decisión que los resolvió:
    15 de 21. Siguen abiertos seis, que dependen del SIA o de la operación: la bandeja de especies, el disco,
    los límites del servidor web, HTTPS en la red interna, la difusión pública y la constancia del parte.
  · **Dos datos internos de la infraestructura del SIA** salen de este documento. Quedan en el historial de git.
  · **Registro fijo de fallas de componentes compartidos:** `docs/FALLAS-COMPARTIDAS.md`, para el equipo del SIA.
  · **El paquete, otra vez armado con la 1.0.5**, sobre la versión vigente de `sia-backend`, del 20-10-2026
    (`servidor/local/entrega-sia/`). Va con el número de la aplicación, el mismo de la pantalla y del manual,
    y no como «1» con otra fecha, como sugiere la guía: así las tres dicen lo mismo. La base y los datos de
    arranque no cambiaron desde la versión 1. El LEEME trae:
    – «Si ya está instalada la versión 1»: se reemplazan los 21 archivos del módulo y la aplicación, sin
      guiones;
    – «Revertir»: el servidor web, el backend y la base, en el orden contrario al de la instalación. La base se
      restaura del respaldo sólo antes de operar;
    – una sola lista de lo que falta antes de operar, y la pregunta de la difusión pública.
    `AVISOS-REVISADOS.txt` viaja con los dos avisos revisados del empaquetador, y `app/` lleva su `VERSION`,
    como pide la guía (sección 8): `herramientas/preparar_produccion.py` la copia.
  · **El manual de la Administración** vuelve a generarse con la 1.0.5:
    – la carga histórica es de una sola vez y de hasta 5,000 renglones; decía 20,000 por archivo;
    – la fecha mínima, el 01-OCT-2024;
    – tres casos nuevos en «Qué hacer si…»: alguien más cambió lo que se editaba, la última Administración
      global y la otra pestaña;
    – «la pastilla», como la llama la aplicación.
    La herramienta que lo arma usaba árboles de mayo de 2024, anteriores a la fecha mínima, y se atoraba
    desde la 1.0.2: ahora usa noviembre de 2024.
  · **Una revisión de coherencia independiente**, que es la prueba que cierra el bloque, encontró 26
    contradicciones y datos atrasados. Los más serios: el plan de traspaso decía que el servidor no lee las capas
    de `territorio`; el LEEME no decía cómo actualizar una versión 1 ya instalada; el README decía que ningún
    registro tiene folio. Se corrigieron en el plan de traspaso, la especificación, el README, la alineación, la
    revisión del servidor, el manual y el LEEME. Las que no se tocan se dicen en la bitácora.
  · **Al día:** el tablero de mejoras. M171 ya no aplica, M397 está hecha y M398 verificada. Se agregan M523
    (un texto de la carga masiva) y M524 (paginar Usuarios y Posibles duplicados), para el bloque 7. El resumen
    contaba 445 hechas, y la tabla tiene 503.
- **D322. Las propuestas de pantalla de la auditoría (bloque 242, versión 1.1).**
  21-10-2026. Es el bloque 7, el último del plan de corrección de la auditoría del 19-10-2026. Liber aprobó las
  diez muestras con su antes y su después (`servidor/local/muestras-b7/`, fuera de git), que los datos de cierre
  vuelvan en lugar de preguntar al salir, y los cuatro ajustes que no cambian lo que se ve.
  · **Usuarios por páginas** (C3-01): de 10 en 10 en el teléfono y de 25 en la computadora, con el paginador de
    Registros y Jornadas. Tocar un encabezado ordena toda la lista, no sólo la página (`SRP.util.ordenarLista`), y
    otra búsqueda u otro filtro vuelven a la página 1. «Posibles duplicados» ya iba por páginas desde la 0.9.73: la
    auditoría midió una página de 10 parejas. No cambia.
  · **«Entrar» sin espacio en el teléfono** (E3-R1-06): si guardar lo que baja falla, el botón vuelve y un recuadro
    «No se pudo entrar» dice qué pasó, sin marcar ningún campo. La sesión que ya había abierto el servidor se
    cierra. La auditoría lo había dejado sin confirmar: con la versión de antes el botón se quedaba apagado.
  · **Doble toque** (E3-R1-08): «Cerrar jornada» y «Ver vista previa» no hacen nada si ya están trabajando, y dicen
    «Cerrando…» y «Preparando…». Antes, dos toques escribían dos veces la operación y su bitácora.
  · **Lo escrito no se pierde** (E3-R1-10, E3-R1-11), como el árbol a medias: «Registrar jornada» a medio llenar
    (`srp_borrador_jornada`) y los datos de cierre de una jornada (`srp_borrador_cierre`) vuelven después de una
    recarga o de salir con «Atrás», con la misma cuenta y, el cierre, en la misma jornada. Lo dicen con un aviso:
    el de «Registrar jornada», abajo; el del cierre, dentro de la ventana. La ubicación de la jornada no vuelve:
    se detecta otra vez. El borrador se quita al guardar, y el de la jornada también con «Cancelar».
  · **El rechazo nombra lo que se desactivó** (E3-R4-08): si la especie, el programa, el solicitante o el vehículo
    existen en el catálogo pero se desactivaron, el servidor lo dice con su nombre («La especie «Fresno» se
    desactivó en el catálogo: elija otra…»). Lo que no existe sigue diciendo que se elija de la lista.
  · **El punto «por revisar»** (A6-01) y su leyenda llevan borde oscuro, como los demás puntos: sobre «Calles» el
    borde blanco daba 1.8 a 1 contra el fondo.
  · **Accesibilidad**, sin cambio a la vista: en teléfono los botones de orden del encabezado, que no se ven, salen
    del orden del teclado y el lector de pantalla los sigue leyendo (B4-01); la lista de Jornadas tiene nombre fijo
    (B4-02); el mapa de cada pareja de duplicados es un grupo con su nombre, como los demás mapas fijos (B4-03); los
    nombres de cabos de Supervisión miden 30 px de alto (B1-01).
  · **Textos**: la carga masiva con una sola jornada dice «Se formará 1 jornada cerrada… marcada» (M523), y los
    datos de demostración, «de enero de 2024 a hoy» en lugar de «casi tres años» (M501). La tarjeta de los datos de
    demostración decía lo mismo que la ventana y también cambió.
  · **El paquete de la 1.1** va sobre la versión de `sia-backend` del 21-10-2026, que trae otro módulo en
    `src/db.ts` y `src/index.ts`: lo del SRP es el mismo de la versión 1 y va después de ese módulo.
- **D323. El respaldo para el piloto (bloque 243).**
  22-10-2026. Liber volvió a pensar D175 antes del piloto y la mantiene: el teléfono no guarda una copia de lo
  enviado (S-11, D301). Lo que ya recibió el servidor lo protege el respaldo del SIA, y se le pide antes del piloto.
  · **Por qué no en el teléfono.** En campo, lo que más se puede perder es lo que todavía no se envía. Si el
    teléfono se pierde, una copia en él se pierde con él, y para sacarla hace falta señal, con la que la cola ya
    lo envió. Lo que el servidor no aceptó ya se queda en el teléfono con su motivo. Una copia de lo enviado sólo
    ayudaría si la base del SIA perdiera lo ya recibido, y para eso está su respaldo.
  · **Antes del piloto, del SIA y por escrito:**
    – que el respaldo diario de la base incluya el esquema `srp`, con una restauración de prueba ya con el SRP
      instalado: es el criterio de la fase 2 del plan de traspaso;
    – que la carpeta de las fotografías tenga su propio respaldo, que el plan pedía antes de operar y ahora se
      pide antes del piloto.
    Va como pregunta 7 del LEEME del paquete de la 1.1 y en la fase 5 del plan de traspaso.
  · **Cada día del piloto:**
    – la Coordinación descarga la tabla de Supervisión en CSV y las fotografías en ZIP a una carpeta de la
      Secretaría: es una copia que no depende del SIA ni del teléfono, y la misma que sirve para la revisión diaria;
    – nadie termina el día sin que la pastilla diga «Al día»;
    – en iPhone, la aplicación va en la pantalla de inicio.
  · **Si el SIA no lo garantiza**, se vuelve a considerar una copia temporal de lo enviado en el teléfono, sólo
    durante el piloto, de los últimos días y sin fotografías, para volver a enviarla. Reenviar no duplica (S-01).
  · Sin cambio en la aplicación ni en el servidor: la versión sigue en 1.1.
- **D324. Lo aprendido del montaje de Categorías de Protección (bloque 244).**
  22-10-2026. El SIA instaló el 21-10-2026 el Tablero de Categorías de Protección, otro proyecto de la Secretaría,
  con su paquete tal cual. Funciona con entrada en la dirección del SIA. Se revisó cómo quedó montado, por dentro
  (su paquete y `sia-backend`) y por fuera (sus respuestas sin sesión).
  · **Cómo está montado:** todo cuelga de su propia dirección, también su API; el servidor web pide sesión antes de
    entregar cualquier archivo del tablero; cuentas propias que opera la Oficina desde una vista de
    administración, y el SIA sólo mantiene el servidor. El SIA cerró el camino directo a su API bajo `/api/`.
  · **Quién opera las cuentas:** el SIA ya aceptó ahí lo mismo que propone el SRP. Queda como precedente para el
    acuerdo por escrito (pregunta 1 del paquete).
  · **La dirección de la API:** Liber decidió esperar la respuesta del SIA a la pregunta 2. Si pide `/srp/api/`,
    como en Categorías, el SRP lo admite con la ruta de un renglón de `js/config.js`, `SRP_RUTA` para la cookie y
    una ubicación más en `srp.conf`. La pregunta 2 del LEEME lo ofrece.
  · **No se pide sesión para los archivos del SRP:** su código ya es público, esconderlo no protege nada y
    complicaría el trabajo sin señal y las actualizaciones; los datos ya la piden.
  · **Dos ajustes al paquete, aprobados por Liber:**
    – `location ^~ /srp/` en `srp.conf`, como Categorías: ninguna regla de expresión regular del `server` se queda
      con archivos de la aplicación. En un nginx real con una regla general de caché, sin el `^~` esa regla se
      quedaba con las licencias (10 de 12); con él, 12 de 12. Lo que hace funcionar la aplicación ya salía bien,
      porque el bloque trae sus propias reglas: es prevención;
    – la comprobación al instalar: `/srp/sw.js` debe responder JavaScript. El servidor del SIA responde con su
      página a cualquier dirección que no conoce, `/srp/` incluida hoy; sin el bloque, el teléfono recibiría esa
      página en lugar del archivo que hace funcionar la aplicación sin señal, sin ningún error a la vista.
  · Sin cambio en la aplicación ni en el servidor: la versión sigue en 1.1.
- **D325. La entrega por GitHub, y las entradas después del piloto (bloque 245).**
  22-10-2026. Liber decidió dos cosas.
  · **«Entradas», después del piloto.** Se prepararon las muestras con su antes y su después
    (`servidor/local/muestras-entradas/`, fuera de git): la pantalla de quién entró, cuándo y desde qué equipo,
    con los intentos fallidos y los bloqueos, y la última actividad de cada cuenta en Usuarios. En la computadora,
    otra columna no cabe en una pantalla común; la actividad va en la columna «Estado», que pasa a «Actividad». Los
    datos ya los guarda el servidor. Queda como M532, para la 1.2, y la 1.1 se entrega ya.
  · **La entrega va por GitHub y no como ZIP**, igual que la del Tablero de Categorías de Protección, que el SIA ya
    baja así: un repositorio privado aparte, `srp-sia`, con una etiqueta por entrega. La primera es
    `entrega-2026-10-22`, con la versión 1.1. No puede ir en este repositorio, que es público: lleva las placas
    reales y archivos del backend del SIA.
  · **La entrega, otra vez probada sobre la versión de `sia-backend` del 21-10-2026**, la más nueva, que trae un
    panel más en `src/index.ts`. El diff de la 1.1 ya no aplicaba ahí, porque cambiaron los renglones del SIA que lo
    rodean; se rehízo, y lo que agrega el SRP es idéntico.
  · **Los saltos de renglón.** Las copias de `sia-backend` para probar se bajaban con la conversión de git en
    Windows, y los archivos completos `src/db.ts` y `src/index.ts` de los paquetes de la 1.0.5 y la 1.1 salieron
    con saltos de Windows, distintos de los del SIA. El diff nunca los tuvo y aplica igual. Desde esta entrega, la
    copia se baja byte por byte y los dos archivos completos van como en el repositorio del SIA. El repositorio de
    la entrega lleva un `.gitattributes` que guarda cada archivo tal cual, para que las sumas del manifiesto
    coincidan en cualquier equipo.
- **D326. La cámara en Android (bloque 246).**
  24-10-2026. En la prueba en campo, en un teléfono Android, «Agregar fotografía» abría sólo las fotos guardadas:
  no ofrecía tomar la foto.
  · **Por qué.** Desde Android 14, cuando una página pide sólo imágenes, Chrome abre el selector de fotos del
    sistema, y ese selector no trae cámara. Le pasa a cualquier página, no sólo al SRP. La página no puede pedir
    otro menú de forma oficial.
  · **Liber eligió el menú del teléfono, como en el iPhone**, y no dos botones. El selector pide además
    `android/allowCamera`, que no es un tipo de archivo: es una indicación no oficial con la que Chrome vuelve a
    ofrecer «Cámara». Se reportó que funciona en Chrome 134 y 135, con Android 14 y 15.
  · **Si Chrome deja de atenderla, no se rompe nada:** se abren las fotos guardadas, como antes.
  · **Con la indicación, el menú puede dejar elegir otro tipo de archivo.** La aplicación ya rechaza lo que no es
    imagen («El archivo no es una imagen.») y rehace la foto antes de guardarla; ahora hay una prueba de eso.
  · **Si en el teléfono de la prueba no sale «Cámara»**, se pasa a dos botones, «Tomar foto» y «Galería», cuya
    muestra ya vio Liber: funcionan en cualquier teléfono, pero cambian la pantalla.
  · Versión 1.1.1. La entrega al SIA se rehace con ella cuando la prueba en campo quede aprobada.
- **D327. El reporte de la jornada, sin coordenadas (bloque 246).**
  24-10-2026. Liber pidió quitar las coordenadas de cada árbol del reporte: en el papel no sirven. La tabla de
  ejemplares queda con N.º, Especie y Precisión; Comentario, como antes, sólo si algún árbol lo tiene, y la fecha
  cuando la jornada duró varios días.
  · **Dónde quedó cada árbol lo sigue diciendo el croquis**, con el mismo número que la tabla; la coordenada se queda
    en el sistema y en lo que se descarga para trabajar los datos.
  · **La precisión se queda**, con su color y su nota: dice si el punto es confiable sin leer números.
  · Va en la misma versión 1.1.1.
- **D328. Los cambios pedidos tras la prueba en campo (bloque 247).**
  24-10-2026. Liber pasó ocho cambios del documento de la prueba en campo, con sus claves (RP-01 a RP-12; las que
  faltan no se pidieron), y aprobó las muestras con el antes y el después (`servidor/local/muestras-b247/`, fuera
  de git). Las figuras del documento no correspondían a la aplicación y no se tomaron en cuenta.
  · **RP-01, suelo o macetón.** Cada árbol guarda `sitio_plantacion`: `suelo` o `maceton`. En «Nuevo registro» son
    dos botones entre la especie y los comentarios. **Liber eligió que cada árbol empiece en «Suelo»**, no en lo
    último de la jornada: casi siempre es suelo, y un macetón olvidado no se repite en los siguientes. El sustituto
    toma el sitio del árbol que reemplaza, porque va en el mismo lugar; la carga masiva pone «Suelo», porque la
    plantilla no lo pregunta. Se lee en la ficha de revisión y en el detalle. El reporte lleva la columna «Sitio»
    sólo si algún árbol de la jornada quedó en macetón, como la de «Comentario»; el CSV de Supervisión la lleva
    siempre. La base del teléfono pasa a la versión 11: los árboles ya guardados quedan en «Suelo». En el
    servidor el campo vale `suelo` si no llega, para las versiones anteriores de la aplicación; el esquema
    tiene su restricción de valores.
  · **RP-03, sin folio en «Detalle del registro».** **Liber eligió quitarlo también de la ventana de la
    fotografía**; se queda en la tarjeta de Registros, en el CSV y en la base. Tampoco va en «Sustituye a» ni en
    la línea del historial en que el servidor lo asigna.
  · **RP-04, «Sustituir árbol» en morado**, el color del árbol sustituto en el mapa: junto a «Editar», blanco, ya no
    se confunden. El morado se suma a los colores por significado.
  · **RP-05, el cabo no ve «Cabo» en Fotografías.** Sólo ve sus fotografías: el renglón repetía su nombre. La
    coordinación, la dirección y la Administración global lo siguen viendo.
  · **RP-06, la hora de finalización es obligatoria** en los datos de cierre. Sin ella no sale la vista previa:
    el campo se marca, dice qué falta y recibe el foco. El servidor sigue aceptando jornadas sin hora: las
    anteriores no la tienen.
  · **RP-07, revisar antes de cerrar.** Al cerrar con puntos por revisar, la ventana ofrece primero «Revisar los N
    puntos» y «Cerrar jornada» queda de contorno. Lleva a la ficha de la jornada, en el primer punto; cada punto
    atendido («Está bien», corregido, movido o eliminado) lleva al siguiente, y sin ninguno pendiente vuelve a
    preguntar si se cierra. Se puede cerrar de todos modos, como antes.
  · **RP-09, el nombre del cabo en lo que se descarga.** El reporte de la jornada ya lo llevaba. Ahora también el
    informe, el CSV y el ZIP de fotografías cuando son de un solo cabo: lo que descarga el cabo, lo filtrado por
    «Quién registró» y, en el ZIP, una jornada. **Liber eligió que con varios cabos el archivo no lleve nombre.**
  · **RP-12, el modo sol encendido desde el principio**, para leer a pleno sol. Si alguien lo apaga, se recuerda en
    ese teléfono, y quien ya lo había apagado lo sigue teniendo apagado.
  · Versión 1.2, porque la base cambia. La entrega al SIA se rehace con ella.
- **D329. «Sustituir árbol» de contorno morado (bloque 248).**
  24-10-2026. Liber aclaró que el RP-04 pedía el morado en el borde, no en el relleno que se puso en la 1.2 (D328).
  Eligió con la muestra del antes y el después: fondo blanco, con el borde, la letra y el icono morados, como
  «Cancelar» lleva el rojo. Es la regla de la aplicación para dos botones en la misma fila: junto a «Editar» se
  distinguen y ninguno compite. Al pasar el puntero, en computadora, se llena del morado suave de la marca de
  sustituto. Versión 1.2.1.
- **D330. La calle de cada árbol (bloque 249).**
  25-10-2026. Los técnicos pidieron la calle de cada árbol («Av. X entre calle Y y calle Z») y reportes por calle. Liber
  aprobó la capa de calles de la Ciudad de México (paquete calles-cdmx 1.0.0) y las muestras con el antes y el después
  (`servidor/local/muestras-calles/`, fuera de git), y pidió programarlo.
  · **La pone el servidor**, como el folio: al recibir el árbol y cada vez que se corrige su punto, un disparador de
    `srp.plantaciones` toma el tramo más cercano de `territorio.calles`, a 40 m o menos. Doce campos del árbol: el estado
    (`ok`, `lejos` o nulo mientras no se calcula), la clave y la versión del tramo, el nombre, las dos esquinas, otra calle
    casi igual de cerca (esquina, a menos de 4 m más), la red vial, el tipo de vía, quién la atiende, la llave del nombre y la
    distancia. Lo que mande el teléfono en esos campos no cuenta. Sólo los árboles: la jornada no lleva calle.
  · **Sin la capa, nada falla**: el SIA todavía no confirma dónde la instala. El árbol queda por asignar y
    `srp.recalcular_calles()` calcula después los que no tienen calle o la tienen de otra versión. Las correcciones de la
    capa (versión 1.1, cuando contesten la Secretaría, SEMOVI y las alcaldías) cambian datos, no campos: se recalcula.
  · **Quién la atiende sale de la capa**, tramo por tramo: «Gobierno Central», «Alcaldía X», «Concesión», «Gobierno Federal»,
    etc. «Por confirmar» se dice «quién la atiende, por confirmar», no se toma como de la alcaldía.
  · **Cómo se enseña:** en el detalle, bajo la colonia; en el reporte, la columna «Calle» después de la especie, si algún
    árbol ya la tiene; en el informe y en Supervisión, «Por red vial» con quién atiende cada red y una tabla de cada red, con
    las cuadras seguidas juntas en un tramo; en el CSV, calle, entre calles, red vial y quién atiende la calle. Una misma
    calle es su llave dentro de la alcaldía del árbol (un tramo del límite puede ser de la vecina). Con una sola esquina, o
    con la misma calle en las dos, se dice «a la altura de».
  · **En Pages**, la versión de prueba no tiene servidor. **Liber eligió que la calle se vea en Pages** con una copia ligera
    de la capa (`assets/calles/`, por celdas de unos 4 km), y **eligió publicarla en el repositorio público con su cita**,
    aunque el SIA no ha contestado si publica la capa abierta: todo sale de fuentes públicas. El servidor simulado la
    calcula al enviar, con las mismas reglas; la prueba compara los dos con los mismos puntos. La versión del SIA no lleva
    la copia.
  · **Entrega:** Liber eligió entregar la 1.2.1 en cuanto apruebe la prueba en campo, y la calle en la entrega siguiente.
  · Versión 1.3, porque la base cambia.
- **D331. El GPS se escucha hasta 30 segundos (bloque 250).**
  25-10-2026. En la prueba en campo, la precisión que dio cada teléfono fue: iPhone 17, ±7, 5 y 3 m; Motorola Edge 70,
  ±8 y 12 m; Honor 400, ±25, 25 y 28 m; dos Redmi Note 13 Pro, ±23 y 28 m, y ±23, 28 y 30 m. El iPhone se cierra con cada
  lectura, como un GPS que ya tomó satélites; el Honor y los Redmi se quedan en 23–30 m o empeoran, como una ubicación
  por red. La aplicación dejaba de escuchar a los 8 s, contados desde que se toca el botón, y se quedaba con lo que
  hubiera. Liber pidió ajustar ya lo que no dependa de repetir la prueba.
  · **El GPS se escucha hasta 30 s** (`MAPA.GPS_AFINAR_MS`), y sigue parando en cuanto la precisión es buena, al revisar
    o guardar, o si la persona pone el punto a mano. El punto aparece con la primera lectura y se puede guardar en
    cualquier momento: con los teléfonos que ya dan ±10 m o menos no cambia nada. Mientras escucha, la franja dice
    «Afinando la lectura del GPS, hasta 30 s. Mientras, puede llenar lo demás.», para que nadie se quede esperando.
  · **Con precisión aceptable, el consejo dice cómo corregir:** «Revise en el mapa que el punto esté en el árbol; si no,
    arrástrelo hasta él». Arrastrado, el punto queda como «ajustado», sin la precisión del GPS.
  · **No se tocó:** los niveles de precisión (10 y 30 m): subirlos callaría el aviso, pero con ±25 m no se distingue un
    árbol del de al lado. Tampoco la regla de duplicados del servidor (suma de las dos precisiones) ni la del punto de la
    jornada (una sola lectura): se deciden con la segunda prueba y con datos reales.
  · **Pendiente (M551):** una guía para el equipo con los ajustes del teléfono y la indicación de usar siempre Chrome.
  · Versión 1.3.1. Va sobre la 1.3; la 1.2.1 que se entrega al SIA no lo lleva, salvo que se decida pasarlo.

- **D332. La capa de calles final (bloque 251).**
  25-10-2026. Liber terminó la capa de calles de la Ciudad de México y la dejó como la versión 1.0.0, por ser la primera que
  se entrega. El paquete con que se hizo la 1.3 era previo y llevaba el mismo número. Frente a él, la capa final tiene los
  mismos 178,771 tramos, con los mismos trazos y claves, y cambia en tres cosas:
  · **Quién la atiende:** «Gobierno Central» y «Por confirmar» pasan a «Gobierno de CDMX» en 13,961 tramos. Todo tramo dice
    quién lo atiende; la pantalla conserva «quién la atiende, por confirmar» sólo para un tramo que no lo dijera.
  · **Red vial:** 62 tramos pasan de secundaria a primaria, con su tipo de vía.
  · **Nombres:** dos nombres de prueba quedan sin nombre («calle sin nombre»), y con ellos cambian las calles «entre» de
    cuatro tramos vecinos.
  · La copia ligera de la versión de prueba se regeneró con el paquete final (97 celdas, 18.8 MB, 5.2 MB comprimidos), y
    la base local de desarrollo lo tiene instalado.
  · **Como el número no cambió, `srp.recalcular_calles()` no rehace lo que se calculó con el paquete previo.** En el SIA
    no importa: la capa se instala una sola vez, ya final. En la base local se rehízo vaciando la versión de los árboles;
    en la versión de prueba, los árboles ya enviados desde un teléfono conservan la calle que tenían. En adelante, un
    cambio de datos sube la versión de la capa (1.1.0), como dice su paquete, y `recalcular_calles` lo toma solo.
  · Versión 1.3.2.

- **D333. La Coordinación trabaja con todos los cabos de su institución (bloque 252).**
  25-10-2026. Al revisar la jornada compartida, Liber decidió que la Coordinación no se limite a su cuadrilla:
  «así lo quiero». Sustituye la regla de D155 y la del alcance «equipo» (los cabos que la tenían asignada en
  `coordinadores_ids`).
  · **Alcance «institución»** para el perfil Coordinador, en el teléfono y en el servidor: ve, corrige y elimina los
    registros de cualquier cabo de su institución, también los de otra coordinación; todo queda en el historial. Es
    la misma regla que ya tenía la dirección de una institución que no es la Secretaría. Cada coordinación sigue sin
    ver lo de otra institución.
  · **El relevo** ofrece a cualquier cabo activo de la institución de la jornada.
  · **Usuarios ya no asigna coordinadores** (Liber eligió quitar el campo): sin el campo en la cuenta del cabo, sin
    la columna en la lista ni «coordina a N cabos» en el renglón. La ayuda de cada perfil lo dice. `coordinadores_ids`
    sigue en la tabla, sin uso: lo ya capturado se conserva y las altas nuevas lo dejan vacío. Ya no cuenta para
    impedir que una cuenta se elimine, y una coordinación puede cambiar de institución.
  · Supervisión, Registros, Fotografías y los informes de la coordinación abarcan su institución; el informe dice
    «Institución (coordinación: nombre)».
  · Versión 1.4, con D334.

- **D334. La jornada compartida (bloque 252).**
  25-10-2026. La prueba en campo pidió (TD-01) que en los eventos masivos varios cabos registren en una misma
  jornada, y que desarrollo presentara una propuesta. Se valoraron tres opciones: cabos de apoyo en la jornada, un
  evento con varias jornadas y dejarlo como estaba. Liber aprobó la primera, con sus muestras, y decidió:
  · **El nombre:** «jornada compartida». «Común» se descartó porque también quiere decir «normal».
  · **Quién la abre:** la Coordinación, el mismo día del evento (una jornada no se abre con fecha futura), y queda
    como titular: la cierra y genera el reporte.
  · **Quién puede ser cabo de apoyo:** cualquier cabo activo de la institución (D333).
  · **El cierre sólo avisa** si un cabo de apoyo no ha terminado su parte; no lo impide.
  · **Las instrucciones, en pantalla:** la ventana «Cabos de apoyo» explica en seis pasos cómo funciona, empezando
    por abrirla el mismo día, y el cabo de apoyo recibe un aviso al entrar.
  · **Cómo funciona.** `jornadas.cabos_apoyo` guarda a cada cabo de apoyo: desde cuándo y quién lo puso, y, si deja
    de registrar, hasta cuándo y por qué (`terminado` o `quitado`). Un cabo de apoyo vigente registra en la jornada;
    la ve con todos sus árboles, pero sólo corrige los suyos, y no cambia sus datos ni la cierra. «Terminar mi parte»
    envía lo suyo y saca la jornada de su lista. En la ficha, «Cabos de apoyo» ocupa el lugar de «Relevo de cabo»
    en la jornada de la Coordinación; el relevo sigue igual en las jornadas de un cabo.
  · **El cierre** dice, de cada cabo de apoyo vigente, cuántos árboles suyos llegaron y a qué hora el último. Si se
    cierra antes, lo que le falte enviar se queda en su teléfono, sin perderse, hasta que se reabra la jornada.
  · **El reporte** dice «Jornada compartida, coordina:», el renglón «Cabos de apoyo» con los árboles de cada uno y la
    columna «Cabo»; las jornadas de un solo cabo no cambian.
  · **Servidor:** `jornada.compartir` lleva sólo los cabos que entran y salen, para no deshacer lo que un cabo hizo
    mientras tanto; `jornada.terminar` no cambia la versión de la jornada, para que lo que la Coordinación tenga por
    enviar no choque. `GET /jornadas/:id` trae una jornada al día con sus árboles: la Coordinación lo pide al abrir
    la ficha de una jornada compartida y al cerrarla. Al traer lo enviado, una jornada que el teléfono guarda sin
    nada por enviar toma la del servidor, que otros pudieron cambiar (también un relevo). Acción nueva de la
    bitácora: `APOYO`.
  · **Pendiente:** si el SIA ya tuviera instalada una versión anterior, la 1.4 necesita agregar `cabos_apoyo` a
    `srp.jornadas` y la acción `APOYO` a la regla de la bitácora. Hoy no hay nada instalado: se instala completa.
  · Versión 1.4.

- **D335. Abrir la jornada compartida desde el formulario, encontrarla con un filtro y datos de prueba al día (bloque 253).**
  25-10-2026. Al probar la 1.4, Liber tardó en encontrar cómo abrir una jornada compartida: había que iniciarla
  como cualquier otra, ir a Jornadas, abrir su ficha y buscar «Cabos de apoyo». Pidió también poder filtrar por
  jornadas compartidas, para cabos, coordinación y directivos, y que los datos de prueba estuvieran al día. Se
  presentaron muestras con el antes y el después, y Liber aprobó lo recomendado:
  · **Desde el formulario.** En «Registrar jornada», sólo para la Coordinación, «¿Quién registra en esta jornada?»:
    «Sólo yo» (arranca así) o «Varios cabos · jornada compartida». Con «Varios cabos» se marcan ahí a los cabos
    activos de su institución, como en la ventana, y el botón dice «Iniciar jornada compartida». Sin ninguno
    marcado lo pide. El borrador del formulario guarda la elección. Al iniciar se guardan el alta y, después, los
    cabos de apoyo, como dos operaciones (`jornada.crear` y `jornada.compartir`): el servidor no cambia.
  · **Desde la franja.** En la jornada activa de la Coordinación, «Cabos de apoyo» abre la misma ventana sin salir
    de Nuevo registro: en el teléfono va en su propio renglón; en la computadora los cuatro botones van de dos en
    dos, porque en un renglón apretaban el nombre y los pasos. El de la ficha se queda.
  · **El filtro «Tipo de jornada»** (Todas, Compartidas, No compartidas) en «Más filtros» de Registros, Jornadas y
    Supervisión, para todos los perfiles: como las demás listas, ofrece sólo lo que hay. Se propuso también en
    Fotografías, pero ahí serían nueve filtros y la regla de D226 pide ocho como máximo: Liber eligió dejar
    Fotografías como estaba (la compartida se elige en su lista «Jornada»). Jornadas queda justo en ocho. En el
    código el filtro se llama `compartida` (`si` o `no`), y sus listas `*-compartida`. Una jornada
    es compartida si alguna vez tuvo cabos de apoyo. El cabo ve las compartidas en que participó y sus árboles en
    ellas. La tarjeta de Jornadas dice «compartida con N cabos» (sin contar a los que se quitaron). En Supervisión
    los indicadores cuentan sólo las del tipo elegido; el informe en PDF lo dice bajo el periodo, su nombre de
    archivo lo lleva y el CSV trae la columna «Jornada compartida» (Sí o No) después de «Jornada».
  · **Datos de prueba.** Una cuarta pasada, con su propia semilla, agrega 39 jornadas compartidas (de las seis
    coordinaciones, con 2 a 5 cabos de su institución; casi todos terminan su parte, a alguno lo quitan y alguno
    la olvida) y 21 relevos (a veces la jornada vuelve al titular). Hoy quedan abiertas una compartida (coordina
    Estela Ramírez; registran Rocío Hernández y Yolanda Cruz, con árboles de las tres y a medias de lo previsto) y un
    relevo (de Julián Ortega a Marisol Pérez). Centro Histórico, como en las demás pasadas, sólo en Cuauhtémoc. Las
    tres pasadas anteriores dan las mismas jornadas y árboles que antes. Ninguna cuenta de prueba guarda
    coordinadores: corrige los árboles de un cabo la coordinación de su institución. Al quitar la demostración, la
    jornada con algo propio se conserva con quienes registran en ella (titular, relevos y cabos de apoyo), ya no con
    la coordinación de la cuenta.
  · **El aviso de relevo** al entrar habla sólo de jornadas abiertas: con los relevos viejos de la demostración, un
    cabo leía al entrar relevos de hace meses, y en un teléfono nuevo pasaría lo mismo.
  · **Falla de la 1.4, corregida.** Si un cabo de apoyo tenía además una jornada suya abierta, iniciada después, al
    elegir la compartida en «Cambiar jornada» Nuevo registro lo regresaba a la suya: sólo dejaba activa una jornada
    donde fuera titular o relevo. Ahora también una compartida donde es cabo de apoyo vigente. Salió con los datos de
    prueba nuevos, pasada la medianoche.
  · Versión 1.4.1.

- **D336. El manual del personal y el de la Administración al día (bloque 254).**
  27-10-2026. Liber pidió el manual del personal (M555). Eligió lo recomendado: **un solo manual con un capítulo por
  perfil** y **sólo en PDF**, como el de la Administración, sin nada nuevo dentro de la aplicación. Aprobó una muestra
  (portada, índice y dos secciones) y pidió el membrete con las cuatro marcas: Gobierno de la Ciudad, Secretaría, SIA y
  Reforestación Urbana.
  · **Contenido.** 19 secciones: cinco para todos (cada perfil, el teléfono listo para el GPS, entrar, la pantalla y
    sin señal), seis para cabos, cinco para coordinación, una para dirección, «Qué hacer si…» y buenas prácticas. La
    guía del teléfono (M551) va completa en la sección 2.
  · **Capturas.** `herramientas/manual_personal.py` las toma de la aplicación con datos reales contra el servicio local,
    con cinco cuentas de ejemplo que borra al terminar. Nunca abre la lista de vehículos, que en la base local trae las
    placas reales. La fotografía del árbol es un dibujo.
  · **El PDF** lo arma `herramientas/manual_pdf.py`, igual para los dos manuales: la versión de `VERSION` en la portada,
    el membrete chico arriba de cada página menos la portada (que trae el grande) y las capturas en JPEG. Así el manual
    del personal pesa 3.8 MB y no 10.6, y se puede mandar por WhatsApp.
  · **El manual de la Administración**, al día con la 1.4: ya no dice que a cada cabo se le asignan coordinadores, el
    perfil de coordinación es el de `js/permisos.js` y «Qué hacer si…» dice qué hacer si alguien cambia de institución.
    Sus capturas se volvieron a tomar.
  · Al rearmar el paquete con la 1.0.0 se vuelven a correr los dos programas, para que la portada diga esa versión.

- **D337. Lo que Liber decidió para la entrega al SIA (bloque 254).**
  27-10-2026. Respuestas a las «Preguntas abiertas para el SIA» del paquete y decisiones nuevas. Entran al LEEME del
  próximo paquete.
  · **Quién opera las cuentas.** La Secretaría, con dos cuentas de Administración global. El SIA crea la primera con
    `servidor/deploy/srp-cuenta-inicial.mjs`, que sigue creando una sola; quien la recibe da de alta la segunda desde
    Usuarios, y las dos dan de alta las demás. Los correos van sólo en el paquete privado.
  · **El registro de entradas** (`srp.bitacora_acceso`) se conserva un año y se borra solo; si el SIA tiene una regla
    para sus sistemas, se usa la suya (la copia de sia-backend revisada no tiene ninguna). Se programa al armar el
    paquete: una función del dueño, única excepción del disparador de inmutabilidad, que el servidor llama una vez al día.
  · **No es difusión pública.** Es un sistema interno, con cuentas. Va en el dominio público sólo porque el personal de
    campo entra desde su teléfono con datos móviles: el LEEME lo dice para que no quede sólo en la red interna.
  · **Las siglas se quedan SRP.** Se pensó en SRU (Sistema de Reforestación Urbana) y se descartó: cambiarlas tocaba el
    esquema, la cuenta de servicio, las rutas, el módulo y la cookie, y no valía el riesgo.
  · **La primera versión que se instale en el SIA es la 1.0.0**, con una sola numeración: al armar el paquete, el
    proyecto entero pasa de 1.4.x a 1.0.0, también la versión de prueba. Los teléfonos comparan la versión sólo por
    igualdad, así que bajar el número no estorba la actualización. Al SIA no le ha llegado ningún paquete del SRP.
  · **Prueba real y vaciado.** Con todo instalado, Liber probará en campo con datos ficticios y después dejará el
    servidor en blanco. El paquete lleva un guion de vaciado que corre el SIA una vez, con una palabra de confirmación:
    borra jornadas, árboles, fotografías, bitácoras, folios y lo que depende de ellos, y conserva catálogos, parámetros
    y cuentas. Los folios vuelven a empezar en 1 (los reportes de la prueba se tiran). Un sello del servidor cambia al
    vaciar y cada teléfono, al conectarse, borra lo que guardaba, para no reenviar datos de prueba.
  · **La capa de calles.** El SRP la lee de `territorio.calles` en la base, no de GeoServer. Liber prefiere esperar a
    que el SIA instale la capa antes de pedir la instalación del SRP.
  · La lista real de vehículos sigue al día.

- **D338. Los manuales ya con la 1.0.0, la nota de Usuarios y la guía del teléfono (bloque 255).**
  27-10-2026. Liber pidió los dos manuales ya con la versión 1.0.0, la que se instalará en el SIA, y las dos
  correcciones que dejó el bloque 254.
  · **Los manuales con la 1.0.0.** El proyecto sigue en la 1.4.x hasta armar el paquete (D337). Los dos programas
    aceptan `--version X`: la portada dice X y la aplicación de las capturas también, porque `index.html` llega con
    la marca X. Es la misma aplicación; sólo cambia el número. Si la aplicación cambia antes del paquete, se vuelven a
    generar igual.
  · **La nota de Usuarios** (M564) ya no habla de «cabos a su cargo», que no existen desde la 1.4: «Una cuenta con
    árboles o jornadas, o que ya entró al sistema, no se elimina: se desactiva». Con datos de prueba, sin «o que ya
    entró al sistema», como antes. Liber pidió hacerla sin muestra previa: el antes y el después van en el cierre.
  · **La guía «Teléfono listo para el GPS»** de Claude Docs decía «Ubicar»: ahora dice «Registrar ubicación del
    punto» y, para volver a ubicar, «Actualizar ubicación con mi posición». La página de la prueba en campo no lo
    decía en ningún paso.
  · Versión 1.4.2.

- **D339. Lo que Liber decidió sobre la auditoría del 27-10-2026 (bloque 256).**
  27-10-2026. La auditoría (`docs/AUDITORIA-2026-10-27.md`) dejó 22 preguntas en su sección 8. Liber eligió lo
  recomendado en todas; en la 15 pidió dejarlo escrito para el SIA en el LEEME. Con los números de esa sección:
  · **La jornada compartida.**
    - 1 c: lo que un cabo de apoyo capturó mientras estaba en la jornada llega aunque lo hayan quitado; con la
      jornada cerrada, el árbol espera y se envía solo al reabrirla; la ventana de cierre dice cuántos pueden
      faltar.
    - 2 a: la jornada compartida y la recibida en relevo se guardan en el teléfono mientras la persona registra en
      ellas (excepción a D301).
    - 3 a: no se elimina una compartida con cabos de apoyo vigentes.
    - 7 a: los reenvíos de «Cabos de apoyo» y «Terminar mi parte» llevan lo que conocía el teléfono.
    - 8 a: no hay relevo en una compartida.
    - 9 b: en una compartida sólo la Coordinación mueve árboles.
    - 19 b: el aviso de entrada sigue como ventana, con una marca para las pruebas.
  · **Las cifras.**
    - 4 a: «cabos que trabajaron» son los que tienen árboles en lo filtrado, sean titulares, de relevo o de apoyo.
    - 5 a: una calle con tramos en dos redes se parte.
    - 22 a: la primera carga, en 2 MB comprimida o menos.
  · **El servidor y la seguridad.**
    - 10 a: «Sustituir» revisa el permiso antes de responder.
    - 11 a: la versión de la calle se lee de la tabla de versiones de capas del SIA.
    - 12 a: el registro de entradas se borra solo al año, desde el servidor.
    - 13 a: las sesiones cerradas, también un año.
    - 14 a: el correo intentado sólo si tiene forma de correo.
    - 15: el aviso de body-parser va en el LEEME, para que el SIA actualice su backend.
    - 16 a: recalcular las calles por tandas.
  · **La entrega.**
    - 17 a: el SIA confirma por escrito que no tiene nada instalado y el instructivo dice «primera instalación».
    - 18 a: `coordinadores_ids` se quita antes de la 1.0.0.
    - 20 a: las diferencias de la calle de la versión de prueba se documentan.
    - 21: la corrida de GitHub en verde se revisa al cerrar cada bloque, con su indicador en el README.
  · **La pantalla.** 6 a: «Coordinación» y «Dirección» en todo.
  · El plan de corrección de la sección 11 se sigue en orden. Las propuestas que cambian una pantalla se enseñan
    antes con su antes y después.

- **D340. El bloque 4 antes que el 2 y el 3, y cómo quedaron sus decisiones (bloque 257).**
  28-10-2026. Liber pidió seguir de noche sin detenerse. Los bloques 2, 3 y 5 cambian pantallas y esperan su visto
  bueno (las muestras van en una página aparte); el 4 no cambia ninguna y sus decisiones ya estaban tomadas (D339), así
  que se adelantó y sale como 1.4.4. Los bloques 2, 3 y 5 toman las versiones siguientes.
  · **El registro de entradas y las sesiones, un año (12 a y 13 a).** `srp.recortar_acceso()` borra lo de hace más de un
    año: las entradas, y las sesiones cerradas o vencidas. Corre con los permisos de quien instaló el esquema; sólo la
    cuenta del servicio la puede llamar, y es la única excepción del disparador de la bitácora. El servicio la llama
    con la primera entrada de cada día, sin detener a quien entra: así no hace falta un programador de tareas.
  · **El correo intentado (14 a).** Lo que no tiene forma de correo se anota como «(no es un correo)».
  · **La versión de la calle (11 a).** `srp.version_calles()` lee la vigente de `territorio.version_capa`, como las otras
    tres capas; si el SIA todavía no la registró ahí, la del paquete de calles.
  · **Recalcular las calles (16 a).** Pasa a ser un procedimiento: `CALL srp.recalcular_calles();`, fuera de una
    transacción abierta, por tandas de 2,000 confirmadas una por una. Con 18,359 árboles tardó 11 segundos.
  · **La ruta de búsqueda (E1-03).** La instalación la fija en «srp y el esquema de PostGIS» antes de crear las
    funciones: ya no depende de la sesión de quien instala.
  · **`coordinadores_ids` (18 a).** Sale del esquema, del servidor, de la aplicación y de las pruebas. Un teléfono que
    lo tenga guardado lo pierde al abrir la base; un teléfono anterior que lo mande al servidor no guarda nada.
  · **La versión del esquema.** Sube con cada cambio de campos: `huella_campos` es la huella de los campos de esa
    versión, y `pruebas/auditoria.py` avisa si cambian sin subirla. Queda en 2026-10-28, «Fase 2: el teléfono y el
    servidor».
  · **Sin hacer: E1-05**, los permisos por columna para que la cuenta del servicio no escriba los campos de la calle. Era
    opcional: el disparador los pone en cada alta y en cada cambio de punto, y ningún código los escribe.

- **D341. El vaciado después de la prueba real: qué se borra y qué ve el teléfono.**
  28-10-2026. Liber contestó las tres preguntas que dejó abiertas D337, con lo recomendado:
  · **Las bitácoras:** se borra sólo lo de la prueba, lo que dice de jornadas, árboles y fotografías; se conserva lo
    de cuentas y catálogos, y el registro de entradas.
  · **Las fotografías:** el guion borra sus registros en la base, y el instructivo le pide al SIA vaciar la carpeta
    `SRP_FOTOS_DIR` en ese mismo momento.
  · **Los teléfonos:** al conectarse después del vaciado, cada uno borra lo que guardaba y lo dice: «El servidor se
    vació después de la prueba: se borró lo que guardaba este teléfono.»

- **D342. Liber aprueba las muestras de los bloques 2, 3 y 5.**
  28-10-2026. «Apruebo todas», sobre la página de muestras (P-1 a P-26 y R-1), con las opciones recomendadas donde
  había que elegir: el «% del total» de cada calle con un decimal y «menos de 0.1 %» (P-23 B), y los porcentajes del
  reporte de jornada con un decimal y la nota del redondeo (R-1 A). P-5 y P-6 no hacen falta con la decisión 2 a.
  El bloque 2 va en dos partes: las reglas, en el servidor y en la aplicación a la par, y después lo que pasa en el
  teléfono.

- **D343. Cómo se programó la compartida en campo (bloques 261 y 262).**
  28-10-2026. Lo que el servidor y el teléfono se dicen, para quien mantenga el módulo:
  · `jornada.compartir` y `jornada.terminar` llevan `desde`: lo que el teléfono conocía de cada cabo (nulo si no estaba).
    El servidor aplica el cambio sólo si sigue igual; si no, responde «recibido, repetido».
  · Al recibir un árbol de una compartida cuenta la hora en que se capturó (`fecha_registro`): un cabo de apoyo que ya
    terminó o al que quitaron registra todavía lo de antes de esa hora. Con la jornada cerrada, lo que se recibiría
    abierta se responde `JORNADA_CERRADA` y el teléfono lo vuelve a mandar solo; lo capturado después de salir,
    `FUERA_DE_LA_JORNADA`, con la jornada, la hora y si terminó o lo quitaron.
  · Eliminar una compartida con cabos de apoyo vigentes se responde `CON_APOYOS`, con sus nombres; mover un árbol de
    una compartida sin ser la Coordinación, `COMPARTIDA`.
  · El teléfono guarda la jornada donde registra sin ser titular (cabo de apoyo vigente o cabo del relevo) mientras está
    abierta, y la suelta al cerrarse, al dejar de registrar en ella o al cerrar sesión. Es la excepción a D301 que
    decidió Liber (2 a).

- **D344. Cómo se programaron las cifras del bloque 3 (bloque 263).**
  28-10-2026. Con las decisiones 4 a y 5 a y las muestras aprobadas (D342):
  · **Los porcentajes con un decimal**, redondeados uno por uno, son los de las listas que son una parte chica del total:
    las calles de cada red y, para que se lean igual, la tabla de las redes. Las tablas que reparten todo el total
    (institución, alcaldía, colonia, especie, programa) siguen en enteros que suman 100. En el reporte de jornada, los
    totales por especie van con un decimal (R-1 A); la barra de la distribución sigue en enteros que suman 100.
  · **«Cabos que trabajaron»** son los cabos con árboles en lo filtrado. Las «Jornadas» de cada cabo son aquellas donde
    registró al menos un árbol; «De lo previsto» y los pendientes siguen siendo de las jornadas a su cargo, que son las
    que tiene que revisar. Un cabo cuya jornada cerrada no tiene árboles suyos ya no cuenta como «trabajó».
  · **Mi avance** dice «árboles suyos» y «sus jornadas, con todos los que registraron» sólo cuando en sus jornadas hay
    árboles de otros (compartida o relevo); lo mismo en Supervisión con un cabo elegido y en el informe PDF.
  · **La cita de la capa** es la del índice del paquete de calles, palabra por palabra (la muestra aprobada la resumía).
    Va copiada en `SRP.calles.CITA` porque la versión del SIA no lleva el índice, y `pruebas/auditoria.py` comprueba que
    sean iguales.
  · **El CSV, sin la cita.** El informe proponía agregarla como un renglón más. Liber decidió no hacerlo, con lo
    recomendado: el CSV tiene un renglón por árbol para abrirlo en Excel o procesarlo, y un renglón de texto al final
    estorba; la cita va completa en Supervisión y en el informe PDF.

- **D345. El vaciado tras la prueba, el sello de los datos y lo que respondió el SIA (bloque 265).**
  28-10-2026. Lo que pidió D337 con lo que decidió Liber en D341, y lo que cambió con las respuestas del SIA:
  · **El guion de vaciado** es `servidor/db/srp/vaciar-tras-prueba.sql`. Lo corre una vez quien administra la base, con
    `-v confirmar=VACIAR-SRP`; sin esa palabra no toca nada. Va en una transacción y apaga los disparadores de
    inmutabilidad de la bitácora y de los folios sólo dentro de ella. Borra jornadas, árboles, registros de fotografías,
    folios con sus secuencias, duplicados, prioridades congeladas, cargas y lo que la bitácora dice de jornadas,
    árboles y cargas; conserva cuentas, contraseñas, sesiones, catálogos, parámetros, la capa de prioritarias, el
    registro de entradas y lo que la bitácora dice de cuentas y catálogos. La cuenta del servicio no lo puede correr.
  · **El sello de los datos** es un renglón de `srp.sello`: nace con la instalación y el guion lo cambia. Llega al
    teléfono al entrar y al confirmar la sesión, y el teléfono lo manda en la cabecera `X-SRP-Sello` con todo lo que
    envía. Si es más viejo que el vigente, el servicio responde `SELLO_DISTINTO` (409) con el vigente, y el teléfono borra los
    árboles, las jornadas, la bitácora, lo pendiente y los borradores; conserva la sesión, las cuentas y los catálogos,
    y dice «El servidor se vació después de la prueba: se borró lo que guardaba este teléfono.» Se descartó mandarlo en
    cada respuesta: costaba una consulta también en cada lectura, y con revisarlo al entrar, al confirmar y en cada envío
    nada de la prueba vuelve a entrar. Sin cabecera (un teléfono que aún no lo conoce) se atiende como siempre.
    `SELLO_REINICIO`, el de la versión de prueba, no cambia.
  · **La ruta de la API que ve el navegador es `/srp/api`**, como pidió el SIA (antes `/api/srp`): la aplicación en
    `/srp/` y su API dentro, como Categorías. Por dentro el módulo sigue montado en `/api/srp`, como los demás del
    backend del SIA: el servidor web pasa `/srp/api/` a `/api/srp/`, y `pruebas/servir.py` hace lo mismo en las pruebas.
    La cookie va acotada a la ruta pública, `/srp/api`. El fragmento lleva su propia ubicación para la API y la de la
    entrada con límite de velocidad.
  · **Las cabeceras de seguridad** van en `servidor-web/srp-cabeceras.conf`, incluido en cada ubicación de `srp.conf`:
    las globales del sitio repetidas (un `add_header` en una ubicación deja de heredarlas) y la política de seguridad
    de contenido de `index.html` más `frame-ancestors`; sin HSTS. `pruebas/servir.py` manda las mismas, y
    `pruebas/auditoria.py` comprueba que la política sea la de `index.html` y que cada ubicación las incluya.
  · **El sello empieza con la fecha y la hora** (`srp.sello_nuevo()`), así que se ordena en el tiempo. El servicio sólo
    rechaza lo que trae un sello más viejo que el suyo, y el teléfono sólo borra lo suyo si el del servidor es más
    nuevo: si un día se restaura un respaldo de antes del vaciado (los respaldos del SIA rotan en unos 14 días), nadie
    borra datos reales y lo pendiente se recibe. La constancia del vaciado queda en `srp.sello.nota`.
  · **Cada envío del teléfono lleva hasta 80 KB de JSON** (`SRP.cola.LOTE_BYTES`), además del tope de 100 operaciones:
    el backend del SIA corta el JSON en 100 KB, y el propio módulo también. Las tandas de la carga masiva ya tenían su
    tope de 80 KB, y las fotografías no viajan en JSON.
  · **Sin bandera para la prueba en campo.** El SIA propuso separar los datos de la prueba con una bandera. El SRP no la
    necesita: la prueba es toda con datos ficticios y después se corre el guion de vaciado. Va así en el instructivo,
    con lo que el SIA dijo del respaldo de las fotografías y de la restauración, como requisitos antes de operar.

- **D346. La versión 1.0.0 y el paquete para el SIA (bloque 266).**
  29-10-2026. La segunda parte del bloque 6 del plan de corrección de la auditoría del 27-10-2026, con lo que pidió D337
  y lo que se vio al armar el paquete sobre el `sia-backend` vigente:
  · **La numeración vuelve a empezar en la 1.0.0** (D337): `VERSION`, las marcas de `index.html`, la franja («Versión
    1.0.0», y en la versión de prueba «Versión 1.0.0 (Bloque 266)») y la instalación en `srp.migraciones` («Instalación
    de la versión 1.0.0: …», que nombra también el sello de los datos). Los teléfonos comparan la versión sólo por
    igualdad (`sw.js` y `js/conexion.js`), así que bajar el número no estorba la actualización. `servidor/package.json`
    sigue en 0.1.0: es el arnés local y no viaja.
  · **El SQL por la entrada estándar.** El SIA aplica el SQL de cada módulo con psql por la entrada estándar, un archivo
    por módulo, y por esa vía `\ir` no encuentra los archivos. `servidor/db/srp/srp-instalar-por-stdin.sql` trae los
    guiones de `instalar.sql` ya juntos, en su orden y en una transacción. No se edita: lo arma
    `herramientas/instalar_por_stdin.py`, que se detiene si un guion lleva una orden de psql; `pruebas/auditoria.py`
    comprueba que corresponda a los guiones, y el empaquetador, además, que el instructivo lo nombre. `instalar.sql` se
    queda para correrlo desde la carpeta. Lleva las siglas en el nombre: el SIA busca cada archivo por su nombre en todas
    las carpetas de su base y se detiene si hay dos, y Categorías ya tiene un `instalar-por-stdin.sql`.
  · **El manejador de errores, también detrás del módulo.** Al armar el diff se vio que `sia-backend` pone
    `express.json()` y `helmet()` para todas las rutas antes de montar los módulos. Un cuerpo roto o de más de 100 KB
    falla en ese lector y ya no entra al router del SRP: respondía la página de error de Express, en HTML. Como en
    Categorías, el módulo exporta `manejarErroresSrp` y el backend lo monta detrás:
    `app.use("/api/srp", crearRutasSrp(poolSrp), manejarErroresSrp)`. `crearApp`, el servicio local, lee el JSON igual
    que el SIA antes del módulo, para que las pruebas lo cubran.
  · **El vaciado sin confirmación sale con error.** Sin `-v confirmar=VACIAR-SRP` se detenía sin tocar nada, pero con
    `\echo` y `\quit` salía con 0, y un mecanismo automático lo habría tomado por un vaciado hecho. Ahora levanta un error
    con el mensaje. Es el único guion con una variable: el instructivo lo manda correr con psql directo, no con el
    mecanismo con que el SIA aplica los demás, que no pasa variables.
  · **Las dependencias del servicio local**: `body-parser` 2.4.0 y `qs` 6.17.1, sin avisos en lo que corre (decisión
    15). Queda uno bajo de `esbuild`, herramienta de desarrollo que no viaja; su aviso es del servidor de desarrollo, que
    no se usa. Al SIA el instructivo le pide actualizar los suyos.
  · **Los manuales** con la 1.0.0 y los hallazgos D1-08 a D1-23 y B3-01: «Coordinación» y «Dirección», la ficha sin
    folio, los textos de los botones, los filtros reales, lo que avisa el cierre con cabos de apoyo y qué pasa con un
    árbol que llega después, la pantalla del bloque 264, y un renglón para el aviso del vaciado. Los PDF declaran
    idioma es-MX, llevan estructura etiquetada y un marcador por sección.
  · **Dos ediciones de cuentas al mismo tiempo.** En la última corrida de las pruebas, dos Administraciones que se
    quitaban el perfil una a la otra al mismo tiempo terminaron en un bloqueo mutuo de la base (500). Al editar una
    cuenta, `SELECT … FOR UPDATE` también detenía la referencia a la cuenta propia que la misma edición escribe (quién
    editó, la bitácora). La edición no cambia el id, así que el bloqueo correcto es `FOR NO KEY UPDATE`, que no detiene
    esas referencias. Se reprodujo en la base con dos conexiones: con `FOR UPDATE`, bloqueo mutuo; con
    `FOR NO KEY UPDATE`, las dos siguen. Los demás `FOR UPDATE` se quedan: protegen borrados o el orden entre jornadas y
    árboles, que no fallaron.
  · **El mensaje del GPS cita el botón tal como se ve:** «… toque «Actualizar ubicación con mi posición», o arrastre el
    punto hasta el árbol.» Lo aprobó Liber con su antes y después; lo había visto la revisión de los manuales.
  · **Lo que vio la revisión independiente del instructivo** (19 observaciones, todas atendidas): «Revertir» ya no
    restaura el respaldo de toda la base, que es compartida: quita el esquema, la cuenta y su línea de acceso; el
    fragmento cierra `/api/srp/` con 404, porque la regla general del SIA para `/api/` la habría publicado sin el límite de
    la entrada de sesión; la verificación de la cuenta se hace con `SET ROLE srp_api` después de comprobar
    `current_user`, y cada orden que debe fallar va en su propia transacción que se deshace, para que no dañe nada si se
    corre por error como quien administra; el paso 1.2 comprueba que `territorio_lectura` lea la capa de calles; los
    datos de arranque empiezan con `\set ON_ERROR_STOP on`; la comprobación de la calle en la aplicación pasa al arranque
    de la prueba en campo, con los textos que de verdad se ven.
  · **El paquete** se armó sobre `sia-backend` en el último commit de `main` después de `git fetch` el
    29-10-2026: 22 archivos del módulo, `db.ts` y `index.ts`. Su instructivo es privado (lleva las cuentas iniciales):
    vive en el paquete, no en este repositorio. La entrega va al repositorio privado `srp-sia`, con la etiqueta
    `entrega-2026-10-29`, que Liber pidió crear (repositorio `SedemaOficina/srp-sia`, privado).

- **D347. El sello viaja con cada operación, y sin sello no entra después del vaciado (bloque 267).**
  31-10-2026. El SIA instaló la 1.0.0 el 30-10-2026 y, al probarla con el backend corriendo, encontró que el sello del
  vaciado tenía una salida: un envío con el sello de antes se rechazaba (`SELLO_DISTINTO`), pero el mismo envío sin la
  cabecera `X-SRP-Sello` entraba como recibido. En la aplicación eso podía pasar: el sello se guardaba en el
  almacenamiento del navegador y la cola en la base del teléfono; si el navegador perdía el primero y conservaba la
  cola, al entrar el teléfono no tenía sello, tomaba el nuevo sin compararlo y mandaba lo de la prueba con él. El SIA
  propuso dos cambios, y se hicieron así:
  · **En el servidor**, una vez hecho el vaciado, lo que llega sin sello se responde `409 SELLO_DISTINTO`, con el
    vigente, igual que lo que llega con uno viejo. Antes del vaciado se atiende como siempre. El servicio sabe que hubo
    un vaciado porque la constancia de `srp.sello.nota` ya no es «Instalación», la que pone la instalación: así la base
    no cambia y la 1.0.0 ya instalada se actualiza sin correr ningún guion. Reemplaza el «sin cabecera se atiende como
    siempre» de D345.
  · **En el teléfono**, el sello pasa a la misma base que la cola (migración 12, el almacén `ajustes`), y cada operación
    lleva el sello vigente al anotarla. Un envío lleva un solo sello: lo anotado con otro va en el envío que sigue. Las
    operaciones que ya esperaban toman el sello guardado; sin sello guardado se quedan sin él, viajan sin cabecera y el
    servidor las rechaza si ya se vació. El vaciado borra la cola y pone el sello nuevo en la misma transacción. Al
    abrir, la aplicación quita el sello que la 1.0.0 dejaba en el navegador, para que una base nueva no lo vuelva a
    tomar.
  · **Lo demás, igual:** lo que no viene de la cola (las pantallas de la Administración, la carga masiva) lleva el sello
    que conoce el teléfono; el acceso no se revisa; un sello más nuevo que el del servidor, el de un respaldo de antes
    del vaciado, se acepta.
  · **La entrega de la 1.0.1 es una actualización:** cambian 8 archivos de la aplicación y `src/modulos/srp/sello.ts`; la
    base, las variables, el servidor web y los datos de arranque, no. El diff de la actualización se armó y se probó
    sobre el `main` de `sia-backend` que ya trae el SRP, con sus archivos idénticos a los de la entrega anterior. El
    ensayo de instalación, con `--anterior`, comprueba que el diff de la entrega anterior más el de la actualización
    dejan `sia-backend` idéntico a los archivos completos de la nueva. Revertir la aplicación sólo sirve antes de que
    los teléfonos abran la 1.0.1: su base, ya en la versión 12, no la abre la 1.0.0. Va en la etiqueta
    `entrega-2026-10-31` del repositorio privado `srp-sia`.

- **D348. Lo que pidió la prueba en campo del 19-11-2026; el cabo de apoyo registra desde la ficha (bloque 268).**
  21-11-2026. Primera prueba en campo con la 1.0.1 instalada en el SIA: 14 teléfonos y 93 registros. Liber pasó el
  documento de observaciones del equipo, se le presentó un plan y respondió sus preguntas.
  · **El cabo de apoyo no podía registrar en la jornada compartida.** La ficha de la jornada mostraba «Registrar árbol»
    sólo al titular y al cabo del relevo; al cabo de apoyo le decía «los registran la Coordinación y sus cabos de
    apoyo». Si ya tenía una jornada propia abierta, Nuevo registro se quedaba en ella y sólo «Cambiar jornada» llevaba a
    la compartida: nadie lo encontró. En Android no hubo manera en ningún teléfono; en iPhone, saliendo y volviendo a
    entrar a Nuevo registro. Ahora la ficha tiene «Registrar árbol» también para el cabo de apoyo vigente, mientras la
    jornada está abierta, y lo lleva a Nuevo registro con la compartida como jornada activa. El botón ya lo permitía; lo
    que faltaba era mostrarlo. Una prueba daba por bueno lo anterior: ahora esa frase la lee quien sólo mira la jornada.
  · **La jornada que le pasaron a quien entró, en otro color.** Liber eligió con muestra la opción A: franja y fondo
    verde azulado (`--asignada`, 5.4:1; en modo sol, 7.4:1) y arriba de la tarjeta «Relevo: ahora registra usted» o
    «Compartida: usted es cabo de apoyo», que también lee el lector de pantalla. Sólo las abiertas. La Coordinación que
    abrió la compartida no la ve marcada.
  · **Las respuestas de Liber para lo que sigue:**
    - El relevo sí llegó al cabo; el aviso «El servidor no aceptó 1 cambio» pudo ser de otro cambio o de la conexión. Se
      reproduce en el bloque 269.
    - Los avisos de posible duplicado que salían eran el de guardar y el de la revisión al cerrar. Los dos usan «Puntos
      duplicados», un parámetro que la Administración baja a 3 m en Parámetros, sin versión nueva. El de guardar
      comparaba con cualquier especie: pasará a comparar sólo con la misma, como la revisión. El aviso del servidor entre
      jornadas no salió.
    - La capa de colonias, apagada al abrir cualquier mapa y para todos los perfiles, con la opción de encenderla.
    - Hoy el teléfono baja lo que cambian los demás sólo al entrar o al abrir la aplicación. Pasará a pedirlo cada 2
      minutos para cabos y Coordinación mientras la aplicación está abierta, y para la Administración, que baja más de
      17 mil árboles, al volver a la aplicación y con un botón.
    - El mapa base, pendiente: falta saber si el SIA tiene una ortofoto de la Ciudad y si se acepta un proveedor con
      clave y costo.
    - En el manual, los teléfonos se nombran sólo como «modelos con baja precisión en la prueba».
  · **El plan:** 268 a 270 corrigen lo que estorba en campo (M565 a M572), 271 pone al día los dos manuales (M575) y 272
    arma la entrega para el SIA. Después, girar el mapa y el mapa base (M573, M574), en la 1.1.0. Cada bloque sube la
    versión, así que la entrega llevará la del último.

- **D349. Lo de los demás, al día cada 2 minutos pidiendo sólo lo que cambió; el relevo, con la jornada al día (bloque
  269).** 21-11-2026.
  · **Por qué sólo lo nuevo.** Hoy el teléfono baja todo lo enviado al entrar o al abrir la aplicación, y nada más. En la
    base local cada árbol pesa unos 1.25 KB tal como lo manda el servidor: bajar todo cada 2 minutos serían unos 11 MB
    por vez para una institución con 8,681 árboles (más de 300 MB por hora) y 1.6 MB para un cabo con 1,322. Se le
    presentaron a Liber dos caminos y eligió «sólo lo nuevo, cada 2 minutos»; el otro era actualizar sólo al volver a la
    aplicación y con un botón, bajando todo.
  · **En el servidor**, `GET /jornadas` y `GET /plantaciones` aceptan `?cambios=<marca>` y traen sólo lo que la bitácora
    anota desde esa marca, con el índice que la bitácora ya tenía (entidad, fecha). Cada respuesta trae su `marca`: un
    minuto antes de la consulta, con la hora de la base, para no perder lo que otra transacción ya anotó y aún no
    termina. De una jornada con un relevo o un cambio de cabos de apoyo llegan también sus árboles, porque quien la
    recibe empieza a verlos. La primera página de `/jornadas` dice `eliminadas` y `completo`: una carga masiva se completa
    o se deshace sin anotar cada árbol, y entonces se trae todo. La base no cambia: viaja sólo `consultas.ts`.
  · **En el teléfono** (`js/remoto.js`), se busca lo nuevo cada `ACTUALIZAR_MS` (2 minutos) para cabos y Coordinación
    con la aplicación a la vista; para todos, al volver a la aplicación después de 30 s, al tocar «Actualizar» y al
    volver la señal si la vez anterior falló. La Administración y la Dirección ven todo y para ellas no corre el reloj,
    como se acordó en D348. Con una marca de más de 6 horas, o si el servidor dice `completo`, se trae todo sin quitar de
    la vista lo que había; un servidor que no da marca deja el reloj apagado. Lo que llega dispara los avisos de relevo y
    de jornada compartida y vuelve a pintar Jornadas (la lista, o la ficha abierta sin cerrarla ni seguir la revisión de
    puntos) y Registros (en la misma página); con una ventana abierta espera a la siguiente vez. Supervisión y
    Fotografías se arman al abrirlas.
  · **La franja**, aprobada con muestra, arriba de la lista de Jornadas y de Registros: «Al día a las 12:40» con
    «Actualizar»; «Buscando lo nuevo…»; «Sin señal: lo de los demás, hasta las 12:40», en ámbar. El botón dice al
    terminar si llegó algo.
  · **Lo que se dice al personal:** con señal, lo que uno guarda sale en segundos (sin señal, se reintenta cada minuto) y
    los demás lo ven en a lo más 2 minutos, o al tocar «Actualizar». Va en los manuales (M575).
  · **El relevo.** La causa del aviso: el relevo viajaba con la versión de la jornada que el teléfono de la Coordinación
    trajo al entrar; si su titular la cambió después, el servidor lo rechazaba por versión vieja, y «Revisar › Enviar
    otra vez» lo mandaba con la vigente: por eso al final sí llegaba. Se reprodujo contra el servidor local. Ahora la
    ventana del relevo trae la jornada al día antes de elegir y, si el servidor lo rechaza por versión pero en la jornada
    registra el mismo cabo que vio la Coordinación, el relevo sale otra vez solo, una vez, con la versión vigente. Si
    alguien hizo otro relevo mientras tanto, se queda en «Revisar». El servidor no cambia para esto.

- **D350. El duplicado por especie, la mira en lugar del pin, las colonias apagadas al abrir y la foto con dos botones
  (bloque 270).** 21-11-2026. Tercer bloque de lo que pidió la prueba en campo del 19-11-2026.
  · **Duplicado al guardar, sólo con la misma especie.** El aviso de la ficha de revisión («Posible duplicado: a 1.2 m
    de…») comparaba con los árboles de la jornada de cualquier especie, y la revisión de la jornada sólo con los de la
    misma: dos especies plantadas a 3 m se avisaban al guardar. Ahora los dos usan la misma clave de especie
    (`SRP.jornadas.claveEspecie`). La distancia sigue siendo el parámetro «Puntos duplicados», que la Administración baja
    a 3 m desde Parámetros, sin versión nueva.
  · **El pin era grande, no chico.** El documento decía que el tamaño del pin «dificulta la visibilidad»; se le mostró a
    Liber una muestra con el pin más grande y aclaró que el equipo lo quería más chico, porque tapa lo que hay debajo al
    ajustar el punto. Con una segunda muestra eligió la mira: un aro de 16 px con el punto exacto al centro, que tapa casi
    nada, dentro de una caja de 44 px para arrastrarla con el dedo. Se quitó también el `title` del marcador, que el
    navegador mostraba como etiqueta flotante «Ubicación del árbol» junto al punto; el nombre queda en `aria-label`.
  · **Las colonias, apagadas al abrir.** En los mapas de campo (Nuevo registro y la ficha de la jornada), para todos los
    perfiles, la capa empieza apagada cada vez que se abre la aplicación; si alguien la enciende, sigue encendida hasta
    cerrarla, y la opacidad elegida se recuerda. El mapa de colonias de Supervisión no cambia: ahí la capa es el mapa
    mismo y no tiene interruptor; apagarla lo dejaría vacío.
  · **La foto con dos botones.** En el Cubot KingKong ES el menú del teléfono (`accept="image/*,android/allowCamera"`, del
    bloque 246) sólo ofrecía las fotos guardadas. Era el caso previsto entonces: dos botones. «Tomar foto» abre la cámara
    de atrás (`capture="environment"`) y «Galería», las fotos guardadas; una línea debajo dice cuál es cuál. Con una foto
    cargada, los dos quedan en un renglón para cambiarla y la línea se oculta. El icono de galería no existe en el set de
    identidad. Liber lo aprobó con muestra.

- **D351. Los manuales al día con lo de la prueba en campo, y «Puntos duplicados» arranca en 3 m (bloque 271).**
  21-11-2026.
  · **3 m de arranque.** Al poner al día el manual de la Administración, su captura de Parámetros enseñaba 4 m, el valor
    de arranque. Se le preguntó a Liber si lo cambiaba él en Parámetros o si se dejaba en 3 m en el código; eligió el
    código. `JORNADA.DUPLICADO_M` pasa a 3 en `js/config.js` y en `parametros.ts` (la prueba de paridad exige que sean
    iguales). En el SIA, la base guarda sólo los valores que alguien cambió: si nadie lo cambió, al instalar la entrega
    queda en 3 m; si ya lo cambiaron, se queda su valor. Por ser un cambio de código, la versión sube a 1.0.5.
  · **El manual del personal**: en la sección 2, los modelos con baja precisión en la prueba (Redmi 13C, Redmi Note 13 Pro
    y Samsung Galaxy A33), como pidió Liber, y que casi todos mejoran al esperar unos segundos; en la 4, «Lo que hacen los
    demás, al día»: lo que se guarda sale en segundos y los demás lo ven en a lo más 2 minutos o al tocar «Actualizar»;
    en la 7, la mira, las colonias apagadas al abrir, «Tomar foto» y «Galería», y el duplicado sólo de la misma especie a
    menos de 3 m; en la 10, el aviso del relevo y de la compartida, que también llega con la app abierta, y dos capturas
    nuevas del cabo de apoyo: su lista de Jornadas con la compartida en verde azulado y la ficha con «Registrar árbol»;
    en la 14, que la ventana del relevo trae la jornada al día; en la 18, dos renglones nuevos.
  · **El manual de la Administración**: «Puntos duplicados» en 3 m y por qué; la franja «Al día», que para la
    Administración no corre sola; cuánto tarda en verse lo de otra persona.
  · **El registro de la prueba**, en `docs/PRUEBA-CAMPO-2026-11-19.md`: la tabla de precisión por teléfono, sin nombres de
    personas, y qué bloque atendió cada observación.
  · La guía «Teléfono listo para el GPS» (documento de Claude Docs, fuera del repositorio) no cambió: sus ajustes son los
    mismos; lo nuevo de la prueba va en la sección 2 del manual.

- **D352. La entrega 1.0.5 al SIA: una actualización de la 1.0.1 (bloque 272).** 22-11-2026.
  · **Qué lleva.** La aplicación (12 archivos distintos de la 1.0.1), dos archivos del módulo (`consultas.ts`, con
    `?cambios=`, y `parametros.ts`, con los 3 m) y los dos manuales de la 1.0.5. La base, las variables, el servidor web y
    los datos de arranque no cambian. Antes de armarla se confirmó que el `main` de `sia-backend` (después de `git
    fetch`, en `038ff09`) trae el módulo de la 1.0.1 con sus 22 archivos y que sólo esos dos difieren de los del proyecto.
  · **Cómo se armó**, como la 1.0.1: la entrega anterior sacada de su etiqueta (`entrega-2026-10-31`) como base; la
    instalación completa (`backend/srp.diff` y `backend/completos/`) sobre `7cf93cc`, el commit anterior al SRP; la
    actualización (`backend/srp-1.0.1-a-1.0.5.diff`) sobre el `main` vigente, donde aplica limpio y compila; la aplicación
    con `herramientas/preparar_produccion.py`; el manifiesto, el ZIP y su suma con `herramientas/empaquetar.py`.
  · **El instructivo** abre con «Actualizar de la 1.0.1 a la 1.0.5»: qué trae, qué cambia, los pasos, cómo comprobarlo
    («Al día a las…» en Jornadas) y cómo revertir. Dice que el orden no importa: la aplicación nueva con el backend de
    antes no recibe la marca y no busca cada 2 minutos; la de antes con el backend nuevo funciona como hoy. La base del
    teléfono no cambió de versión (12), así que revertir la aplicación no deja teléfonos sin abrir. Del salto de número:
    entre la 1.0.1 y la 1.0.5 no hubo entregas; los de en medio fueron versiones de prueba del proyecto.
  · **Va a la etiqueta `entrega-2026-11-22`** del repositorio privado `srp-sia`. El correo para el SIA queda redactado
    en `servidor/local/borradores/` (privado); lo manda Liber.

- **D353. La clave de una especie no se vuelve a dar, ni la de una eliminada; el comentario del folio, al día (bloque
  273).** 04-12-2026. Lo pidió Liber al revisar cómo se forman los identificadores del sistema.
  · **El hueco.** La clave `ESP-0000` era «la mayor en uso + 1»: la calculaba el teléfono y el servidor la aceptaba tal
    cual. Una especie sin uso se puede eliminar; si era la de número mayor, la siguiente alta recibía su misma clave,
    aunque el esquema dice que «nunca se reutiliza». Dos altas al mismo tiempo, además, terminaban en «Esa clave ya está
    en uso» sobre un campo que no se puede escribir.
  · **Lo decidido.** La clave la da el servidor al guardar, sin tomar la que manda el teléfono: la mayor entre las del
    catálogo y las que anotó la bitácora (alta, edición, eliminación), más uno. La bitácora no se edita, y el vaciado
    tras la prueba en campo conserva lo que dice de catálogos. Con datos de prueba, el teléfono hace lo mismo con su
    propia bitácora.
  · **Por qué la bitácora y no una secuencia nueva.** La base no cambia: para el SIA es sólo `catalogos.ts` y la
    aplicación. La bitácora ya guardaba la constancia de cada especie, con su clave. Lo que no cubre: una especie
    borrada a mano en la base, sin pasar por el sistema.
  · **Lo que ve la Administración.** El formulario sigue mostrando la clave que sigue; si al guardar el servidor da otra
    (la mostrada era de una especie eliminada, u otra Administración dio esa misma), el aviso lo dice: «La especie
    quedó con la clave ESP-0081: la ESP-0080 ya se había usado.»
  · **El folio.** El comentario de `js/folio.js` decía que aún no se emitían folios y que todos eran nulos; los asigna
    el servidor al recibir el árbol (`asignarFolio`, desde la fase de servidor). Se puso al día con lo que hace hoy;
    el código no cambió.
  · **Para el SIA**, en la próxima entrega: `catalogos.ts` y la aplicación. La base no cambia.

- **D354. El catálogo de especies del 04-12-2026 llega al SIA con un guion, justo después del vaciado (bloque 273).**
  04-12-2026. La Secretaría pidió 7 cambios de nombre científico y 4 altas (83 especies); el libro nuevo quedó en
  `originales/` y el catálogo de la aplicación, al día.
  · **Lo que decidió Liber.** ESP-0015 pasa a *Citrus x limon* (el limón del vivero); ESP-0077 a *Eriobotrya japonica*;
    ESP-0032 y ESP-0033 a *Hesperocyparis*; ESP-0074 a *Acacia farnesiana*; ESP-0003 y ESP-0045 sólo con el género
    («sp.»), porque no se sabe la especie del vivero. Las altas, ESP-0080 a ESP-0083, quedan fuera de la paleta vegetal
    pero se plantan porque están en vivero.
  · **Por qué un guion.** En el SIA el catálogo vive en la base, y los datos de arranque no tocan especies ya instaladas
    (`ON CONFLICT DO NOTHING`). Hacerlo a mano desde Catálogos › Especies son once capturas en las que cabe un error, y
    las altas recibirían la clave que diera el servidor, no necesariamente la de la aplicación. Liber eligió el guion:
    `servidor/db/srp/especies-2026-12-04.sql`.
  · **Cómo es.** Una transacción. Pide con `-v cuenta=` el correo de una cuenta activa de la Administración global, a
    cuyo nombre quedan los cambios y sus renglones en la bitácora; sin ella no toca nada. Antes de cambiar algo revisa
    que cada especie diga lo que se espera, que las claves ESP-0080 a ESP-0083 estén libres y que ningún nombre nuevo
    choque con otro; si algo no cuadra, se detiene sin tocar nada y dice qué fue. Correrlo otra vez no cambia nada. Al
    final lista las especies que se dieron de alta durante la prueba en campo, para revisarlas. Su prueba,
    `servidor/pruebas/especies-2026-12-04.test.js`, corre al final de `npm test`.
  · **Las claves ESP-0080 a ESP-0083 van a propósito.** Así el SIA y la aplicación dicen lo mismo. Si en la prueba en
    campo alguien dio de alta una especie con alguna de esas claves, el guion se detiene: después del vaciado ningún
    árbol la usa, así que se elimina desde Catálogos y se vuelve a correr. Con D353, la siguiente alta recibe ESP-0084.
  · **El orden del día del cambio**, en el instructivo de la entrega: respaldo de la base → `vaciar-tras-prueba.sql` →
    `especies-2026-12-04.sql` → vaciar `SRP_FOTOS_DIR`. Liber dijo que «poner el 0 en el servidor» es la primera versión
    real: se conservan las cuentas y la configuración, y se borran los registros y las jornadas (el vaciado).
  · **El correo de la cuenta no va al repositorio**: el instructivo dice `-v cuenta=<correo>` y el SIA pone el suyo.
  · El comentario de la tabla `srp.especies` sigue diciendo «79 de arranque», para no meter un cambio de base.

- **D355. El mapa base de Google que puso el SIA en su 1.0.6 pasa al proyecto, y el bloque 273 se entrega como 1.0.7
  (bloque 274).** 06-12-2026.
  · **Lo que se encontró al armar la entrega.** El SIA publicó el 01-12-2026, por su cuenta, una «1.0.6» en `srp-sia`
    (etiqueta `entrega-2026-12-01`): el mapa base en pantalla pasa de Esri a Google sin cuenta, por decisión de la
    Secretaría de ese día. Cambió `index.html` (la política de seguridad), `js/config.js` (`MAPA.GOOGLE`), `js/mapa.js`
    (`pintarBase` elige el proveedor), `js/croquis.js` (el PDF sigue con Esri, con `CREDITO_ESRI`) y
    `servidor-web/srp-cabeceras.conf` (`img-src` con `mt0`–`mt3.google.com` y `tile.googleapis.com`; `connect-src` con
    `tile.googleapis.com`). El sitio ya dice 1.0.6. El proyecto no tenía nada de eso, y la entrega del bloque 273, que
    iba a ser la 1.0.6, lo habría quitado al copiar `app/` encima.
  · **Liber decidió conservar el mapa de Google** y entregar todo como **1.0.7**, encima de `entrega-2026-12-01`: la
    1.0.6 del SIA fue el mapa de Google, y la nuestra pasó a 1.0.7. Los cinco archivos se trajeron tal cual, byte por
    byte, de esa etiqueta (en `config.js` e `index.html`, sólo lo del mapa: su etapa y sus marcas `?v=` son las del
    proyecto).
  · **El riesgo, como lo dice el LEEME del SIA.** Los mosaicos sin llave son los que usa la propia página de Google
    Maps: no es un servicio público, no tiene contrato ni soporte, **va contra los términos de Google** y puede dejar de
    responder o bloquearse sin aviso. Ese día el mapa se queda sin imagen y el punto se coloca igual, con el GPS o a
    mano. Las salidas ya están en `config.js`: una llave de la Map Tiles API (con cuenta de facturación de SEDEMA y
    costo por uso) o `SIN_CUENTA: null` para volver a Esri. Con llave, si Google no da la sesión, también vuelve a Esri.
    Lo decidido en D251 (CARTO para «Calles» y Esri para «Satélite») queda como la salida.
  · **Las pruebas siguen al proveedor.** `pruebas/prueba.py` esperaba Esri en los créditos y en las capas; ahora espera
    Google sin cuenta (`lyrs=y` y `lyrs=m`, «Google Maps» y «© Google») en los mapas de captura, revisión, detalle y
    jornada, y comprueba aparte que con `SIN_CUENTA: null` vuelven las tres capas de Esri con «Powered by Esri», Vantor
    y OpenStreetMap, y «Calles: Esri» en el plano. En computadora el crédito de Google cabe en un renglón y ya no hay
    nada que desplegar: la prueba pide que, si cabe, no esconda nada, y prueba el despliegue con el de Esri. La
    auditoría sigue comparando la política de seguridad de
    `index.html` con la de `srp-cabeceras.conf`: las dos son las del SIA.
  · M574 (mapa de mayor resolución) pasa a «En curso»: falta ver en campo si Google basta.

- **D356. La entrega 1.0.7 al SIA: la 1.0.6 del SIA más la clave de especie y el catálogo de especies (bloque 274).**
  06-12-2026.
  · **Qué lleva.** Sobre `entrega-2026-12-01`: la aplicación (7 archivos distintos de la 1.0.6 del SIA, los mismos que
    cambió el bloque 273; `mapa.js`, `croquis.js` y la política de seguridad, idénticos), `catalogos.ts` por el diff de
    la actualización y el guion `db/srp/especies-2026-12-04.sql` (D353 y D354). El esquema de la base, las variables,
    el servidor web y los manuales no cambian. La 1.0.6 del SIA no tocó el backend, así que la actualización se llama
    `backend/srp-1.0.6-a-1.0.7.diff` y va sobre el `main` de `sia-backend` (después de `git fetch`, en `c113b68`), que
    trae el módulo de la 1.0.5 (`642b02f`, 23-11-2026) con sus 22 archivos idénticos a los de esa entrega; sólo
    `catalogos.ts` difiere del proyecto. Ese `main` ya trae dependencias nuevas del SIA (`@aws-sdk`), así que la
    actualización se compiló en una copia con su propio `npm ci`.
  · **Los datos de arranque, con las 83 especies.** `datos/srp-datos-arranque.sql` se generó otra vez con
    `servidor/datos-arranque.js`, para que una instalación nueva tenga el mismo catálogo que la aplicación. Frente al de
    la 1.0.6 cambian sólo las especies y su conteo; a los vehículos se les dejó la fecha de alta anterior (el generador
    pone la del momento), para que esa parte quede idéntica. En la base ya instalada no se vuelven a correr: agregarían
    las cuatro altas sin bitácora, y el guion se detendría. El instructivo lo dice. En una instalación nueva el guion no
    hace falta: dice «ya tenía estos cambios».
  · **Los manuales no cambian.** Dicen que la clave «la sugiere o la pone el sistema» y que una especie nueva «toma la
    clave ESP siguiente», lo que sigue siendo cierto, y no nombran al proveedor del mapa. Su portada dice 1.0.5, y el
    instructivo lo aclara.
  · **El instructivo** parte del LEEME de la 1.0.6 del SIA y abre con «Actualizar de la 1.0.6 a la 1.0.7», en dos
    partes. El código, cuando se quiera; el orden entre backend y aplicación no importa, porque la aplicación nueva manda
    la clave que muestra y el backend de antes la toma, y la de antes guarda la que le devuelve el backend nuevo. El
    catálogo, el día del cambio: respaldo → `vaciar-tras-prueba.sql` → `especies-2026-12-04.sql` con
    `-v cuenta=<correo de una cuenta activa de la Administración global>` → vaciar `SRP_FOTOS_DIR`. Dice qué hacer si
    una clave de ESP-0080 a ESP-0083 ya es de una especie de la prueba: eliminarla desde Catálogos y volver a correr el
    guion. «La prueba real y el vaciado» lleva el mismo orden. Revertir es volver a publicar la `app/` de
    `entrega-2026-12-01`, con el mismo mapa. La sección de la 1.0.6 queda como historia, con su riesgo, y la de la 1.0.1
    a la 1.0.5 sale, porque su diff ya no viaja en el paquete.
  · **El ensayo de instalación prueba el guion** (`pruebas/ensayo_instalacion.py`), con psql, como lo dice el
    instructivo, después del vaciado. En la instalación nueva, no cambia nada. Con `--anterior` (la 1.0.6 del SIA),
    sobre sus especies: sin cuenta y con una que no es de la Administración global, no toca nada; con una especie de la
    prueba en ESP-0080 se detiene, y eliminada ésta, deja las 83 iguales a los datos de arranque.
  · **Con esta entrega el servidor queda en cero** (Liber, 06-12-2026): «con esta entrega ya el servidor debe quedar en
    0, ya la lanzaré oficialmente». No habrá otra prueba corta en campo antes del vaciado: el instructivo pide al SIA el
    código y, en seguida, el vaciado y el catálogo de especies, con una hora acordada con la Secretaría, que avisa al
    personal que nadie capture hasta que el SIA diga que terminó. «Poner el 0» es lo de siempre: se conservan las
    cuentas, los catálogos y la configuración, y se borran jornadas, árboles, fotografías y folios. Sigue abierto lo que
    el SIA puso como condición para operar con datos reales: el respaldo de la carpeta de fotografías y la restauración
    de prueba; el instructivo lo sigue diciendo en «Lo que falta antes de operar».
  · **Va a la etiqueta `entrega-2026-12-06`** del repositorio privado `srp-sia`. El correo para el SIA queda redactado
    en `servidor/local/borradores/` (privado); lo manda Liber.

- **D357. El informe del día: un solo PDF con todas las jornadas de un día y su mapa (bloque 275).** 08-12-2026.
  · **Por qué.** Liber notó que no había cómo descargar en un PDF todas las jornadas de un día con su mapa: el reporte
    es de una jornada (D117) y los informes por periodo (Supervisión) no llevan mapa. La propuesta se le presentó como
    página de Claude (privada) y decidió las cinco preguntas el mismo día.
  · **De dónde sale.** De Jornadas, con «Hoy» o «Un día» y al menos una jornada en la lista: el botón «Informe del día
    (PDF)» va debajo del total. Entran las jornadas que la lista enseña, con todos sus filtros (quién registró,
    institución, alcaldía, programa, tipo de jornada, nombre), y cada perfil saca lo que ya ve; no hay permiso nuevo. Un
    periodo de un solo día no lo ofrece: es otra pregunta.
  · **Lo que lleva.** Una portada con el membrete y el título del reporte, el día en letra, de quién es lo informado y
    los filtros; cinco cifras (árboles plantados, jornadas cerradas, en curso, alcaldías y el % de nativas o
    endémicas); el mapa; la lista de las jornadas (número, jornada, lugar, cabo si quien lo saca ve a otros, árboles
    de la meta, reporte y la hoja donde empieza cada una); y las notas. Detrás, la hoja de cada jornada cerrada con
    árboles: la misma del reporte (`SRP.reportes.dibujarHoja`), con «Informe del día … · N.º n» arriba a la derecha.
  · **Las cinco decisiones de Liber.**
    1. Las jornadas abiertas van en el mapa (marcador blanco con borde guinda) y en la lista como «En curso», en gris y
       cursiva, sin hoja y fuera de las cifras: el informe de la tarde ya dice qué falta.
    2. Una cerrada sin reporte generado, o cuyo reporte dejó de estar vigente, entra con su hoja, armada con lo que la
       jornada tiene, y una franja dorada: «Reporte de la jornada pendiente…». En la lista dice «Pendiente», en ámbar.
       Una de carga masiva (como serán los históricos) no tiene reporte de campo que generar, como en los indicadores:
       entra con su hoja, sin franja, y en la lista dice «Carga masiva».
    3. En el mapa, un marcador numerado por jornada (en el promedio de sus árboles) sobre satélite de Esri, como el
       croquis (D355: Google no va en documentos). Los árboles se ven en el croquis de cada hoja. Una jornada sin
       árboles no tiene marcador ni hoja.
    4. Sólo un día. Con más de 15 jornadas, antes de armarlo, un aviso sugiere filtrar por institución o alcaldía:
       «Armarlo de todos modos» o «Filtrar primero», que abre «Más filtros».
    5. Sale al SIA con la 1.0.8, junto con la renumeración de folios del inventario (hacia el 22-12-2026). Mientras,
       vive en la rama `informe-del-dia`, sin cambiar la versión.
  · **El orden y los números.** Primero las cerradas y después las que siguen abiertas, cada grupo por su hora de
    inicio; ése es su número en la lista y en el mapa. La hoja de cada jornada sólo se sabe al dibujarlas: la celda
    queda vacía, se anota dónde quedó y se escribe al final.
  · **No escribe nada.** Descargarlo no marca ningún reporte como generado ni toca la jornada ni la bitácora; el
    reporte de cada jornada se sigue generando desde su ficha. No lleva folio, como el reporte. Lo dicen sus notas.
  · **Cómo se hizo.** El cuerpo de `SRP.reportes.generar` pasó a `dibujarHoja` (con `encabezado` y `pendiente`
    opcionales) y el pie a `ponerPie`, para que el reporte y el informe usen la misma hoja; el reporte de una jornada
    sale igual que antes. `distribucionDe` da la distribución y el % de nativas de cualquier lista de árboles.
    `SRP.croquis.generar` acepta un `lema` propio y puntos con `etiqueta` (su número) y `hueco` (en curso: blanco con
    borde guinda y una sombra, `--croquis-sombra`, para que no se pierda entre las calles).
  · **El tamaño.** Un día de 9 jornadas (98 árboles) da 27 hojas y 1.7 MB: lo pesado son los croquis; el logotipo va una
    sola vez, porque jsPDF no repite una imagen igual. Armarlo tarda unos segundos con conexión; sin ella, cada croquis
    espera su imagen hasta 8 s y sale sobre papel, como el reporte.

- **D358. En el detalle del registro, la fotografía se abre en grande al tocarla (bloque 276).** 09-12-2026.
  · **Por qué.** Liber, en su teléfono con la 1.0.7: en la ficha de un árbol la fotografía sólo se veía chica (a lo más
    9rem de alto) y tocarla no hacía nada; en Fotografías, en cambio, sí se abre grande. Pidió que vaya en el paquete de
    la 1.0.8.
  · **Cómo.** La fotografía de la ficha es un botón con «Ver en grande» debajo; abre el mismo visor de Fotografías
    (`SRP.galeria.abrir`, el diálogo `dlg-foto`), encima de la ficha, con los datos del árbol y «Descargar». Sin «Ver
    detalle», porque la ficha sigue abierta debajo: al cerrar el visor se vuelve a ella, con el foco en la fotografía.
    Desde Fotografías el visor sigue igual, con «Ver detalle». Nada nuevo que permitir: quien ve la ficha ya podía ver y
    descargar esa fotografía en Fotografías.
  · **Sale con la 1.0.8**, junto con el informe del día (D357) y la renumeración de folios.

- **D359. Filtros en el teléfono: los periodos en un renglón y «Más filtros» corto y plegado (bloque 277).**
  09-12-2026.
  · **Por qué.** Liber, en su iPhone con la 1.0.7: en Supervisión los botones «Semana, Mes, Año, Un periodo, Todo» se
    veían muy apretados («Un periodo» se partía en dos renglones), y el acordeón decía «Más filtros: quién registró,
    tipo de jornada, programa, alcaldía e institución», en dos renglones. Pidió que diga sólo «Más filtros» y que lo
    demás se vea al desplegarlo. Luego, lo mismo en Registros, donde además «Más filtros» le salía desplegado. Va en el
    paquete de la 1.0.8.
  · **Los periodos.** Antes eran columnas iguales; ahora cada botón toma el ancho de su texto, sin partirlo, y lo que
    sobra se reparte (`.chips-periodo` y `.chips-cinco`, con flex y 6 px entre botones). Así en Supervisión (cinco) y
    en Jornadas, Registros y Fotografías (cuatro: Todas, Hoy, Un día, Un periodo). Caben en un renglón desde 360 px;
    en una pantalla más angosta pasan a dos filas en lugar de partir el texto.
  · **«Más filtros», corto, en todos los módulos.** El resumen es el mismo en Supervisión, Jornadas, Registros y
    Fotografías (y los demás que usan la zona de filtros): «Más filtros» sin nada elegido dentro, «Más filtros (2)»
    con dos. Antes enumeraba lo que ofrecía o lo que había elegido; lo elegido ya lo dicen las fichas de arriba, con su
    ⊗. Se cambió en todos para que la misma zona diga lo mismo (D205). Una sola función lo arma:
    `SRP.util.textoMasFiltros`.
  · **«Más filtros», plegado al entrar.** Al abrir la app ya salía plegado, pero quedaba como se dejó: en el teléfono la
    app sigue en memoria, así que si alguna vez se abrió, seguía abierto al volver a Registros. Ahora, cada vez que se
    entra a una sección, su «Más filtros» empieza plegado (`SRP.app.mostrarVista`); lo elegido dentro no se pierde, y
    el resumen dice cuántos. Dentro de la misma sección se queda como se deja.

- **D360. Carga masiva: hasta 6,000 renglones, y los árboles son de la institución de su jornada (bloque 278).**
  10-12-2026.
  · **Por qué.** Llegó el histórico de plantaciones de Reforestación Urbana: normalizado, son 5,219
    árboles de SEDEMA y de Green Cover, y la carga aceptaba hasta 5,000 renglones. Liber decidió subirlo en un solo
    archivo, no partirlo en dos cargas. Además, Green Cover tendrá cuentas y debe ver su histórico; pero los árboles de
    una carga quedan a nombre de quien sube el archivo (la Administración, de la Secretaría), y el alcance «de la
    institución» toma la de quien capturó el árbol: Green Cover habría visto sus jornadas sin árboles, y la coordinación
    de la Secretaría habría visto árboles de Green Cover sin su jornada.
  · **El tope.** `MAX_RENGLONES` pasa de 5,000 a 6,000 (`js/carga.js`); la plantilla y sus listas válidas lo toman de
    ahí. Sigue siendo una sola carga (D318), ahora de hasta 6,000 árboles. El servidor no tenía tope de renglones:
    recibe la carga por tandas, cada una con su tope de peso (D309).
  · **De quién son.** Un árbol de una jornada de carga masiva es de la institución de su jornada; los demás árboles
    siguen siendo de la institución de quien los capturó. Vale para todo lo que decide el alcance «de la institución»
    (Coordinación, y Dirección fuera de la Secretaría): qué se ve en Registros, Jornadas, Supervisión, Fotografías e
    informes, y qué se puede editar, eliminar, sustituir o mover. Los informes y filtros por institución ya contaban
    cada árbol con la institución de su jornada. Sin cambio en la base ni en los datos ya guardados: la jornada ya
    dice su institución y su carga.
  · **Cómo, en los dos lados.** En la aplicación, `SRP.ref.institucionDeCarga` da la institución de una jornada de carga
    (las del teléfono, anotadas al abrir y al cargar; las del servidor, de lo enviado en memoria) y `alcanza` la usa
    antes que la de quien capturó. En el servidor, `alcanceSql` lo pide a la base con la jornada del árbol, y
    `autoresDe` hace que quien responde del árbol cuente con la institución de su jornada (`autoresDeCarga`). La prueba
    de permisos compara las dos reglas con árboles de carga y la consulta con dos jornadas de carga, una de otra
    institución y una de la Secretaría; la de cargas, que la coordinación de la institución del archivo ve y edita sus
    árboles y la de la Secretaría no.
  · **Lo que se ve de quien subió.** Quien ve un árbol de carga ve el nombre de la cuenta que lo subió, como «quién lo
    registró» (sin su correo): la dirección de Green Cover verá el nombre de la Administración. Desde D367 ve «Carga de
    históricos».

- **D361. La 1.0.8 sale sin los folios del inventario (bloque 278).**
  10-12-2026.
  · **Por qué.** La renumeración de los folios al inventario, con el folio de 4 dígitos, iba en la 1.0.8 (D356), pero
    la tabla del último número por UGA va a tardar. Liber pidió entregar ya lo demás para que el SIA lo instale.
  · **Qué lleva la 1.0.8.** El informe del día (D357), la fotografía del detalle en grande (D358), los periodos en un
    renglón y «Más filtros» corto y plegado (D359), y la carga masiva de hasta 6,000 renglones con sus árboles de la
    institución de su jornada (D360). El 11-12 se sumó «Ayuda y manual» (D362). El esquema de la base no cambia.
  · **Qué queda para una segunda entrega.** Los folios del inventario y la renumeración de todos los registros, con el
    folio de 4 dígitos, el aviso antes del tope y qué hacer con `EXT-000`. Mientras, los folios siguen provisionales.
  · **El histórico.** Se carga cuando el área confirme el guayabo (*Psidium cattleianum*, 20 árboles), sin esperar a
    los folios: entra con folio provisional y la renumeración lo incluirá como a todo lo demás. Antes se había decidido
    cargarlo después de la versión con folios definitivos. Desde el 15-12 ya no espera al área: es ESP-0059 (D363).
  · **Los manuales.** Se rehacen ahora para la 1.0.8, con capturas y PDF; en la entrega de los folios sólo se vuelven a
    tomar las capturas que muestran un folio.

- **D362. «Ayuda y manual»: el manual en PDF y un correo de contacto para todas las cuentas (bloque 278).**
  11-12-2026.
  · **Por qué.** Liber pidió que el manual en PDF, en su última versión, se pueda descargar desde el sistema, con un
    botón a la vista para quien tenga dudas, y que todas las cuentas vean un correo para reportar fallas, pedir
    mantenimiento o cualquier otra situación.
  · **Dónde.** En el menú de la cuenta (el botón de la persona), «Ayuda y manual», para todos los perfiles: abre una
    ventana con «¿Tiene dudas?» y el botón del manual, y «¿Algo no funciona?» con el correo. Configuración la ve sólo
    la Administración global, así que no servía para el personal; ella tiene además la tarjeta «Ayuda y manuales», que
    abre la misma ventana y dice si ya hay correo de contacto. Una pestaña más se descartó: la barra del teléfono ya va
    llena.
  · **Qué manual descarga cada quien.** Cabos, Coordinación y Dirección, el manual del personal; la Administración
    global, ése y el suyo.
  · **La última versión.** Los manuales viajan con la aplicación, en `docs/manual/`, y se piden con la marca de la
    versión (`?v=`): una versión nueva trae los suyos y nadie descarga uno viejo. El archivo lleva la versión en el
    nombre (`Manual-Personal-SRP-1.0.8.pdf`). No se guardan de antemano en el teléfono (son varios megas que no todos
    van a usar): la primera vez se bajan con señal y, ya bajados, el service worker los guarda y se descargan también
    sin señal hasta la versión siguiente. Sin señal y sin bajarlo antes, la ventana lo dice. En el teléfono se ofrecen
    para compartir o guardar, como los reportes; en la computadora, se descargan.
  · **El correo.** Va en la configuración de la aplicación (`SRP.CONFIG.AYUDA.CORREO`); vacío, la ventana no muestra
    ese apartado. Cambiarlo es una versión nueva de la aplicación: un dato de texto editable desde Configuración pedía
    cambiar la base, y la 1.0.8 no la cambia. La ventana lo da con su enlace para escribir (el asunto dice la versión) y
    «Copiar el correo», para el teléfono sin una aplicación de correo configurada.
  · **En el paquete.** `herramientas/preparar_produccion.py` copia los dos PDF a `app/docs/manual/` y se detiene si la
    configuración pide otros; el servidor web los sirve con la regla general de `/srp/`, sin cambio en su fragmento.

- **D363. El Guayabo japónico (ESP-0059) sale de la paleta vegetal, y los 20 guayabos del histórico son esa especie
  (bloque 279).**
  15-12-2026.
  · **La paleta.** Liber mandó la última versión del catálogo de especies. Comparada celda por celda con la del
    04-12-2026 cambia una sola: ESP-0059, *Psidium cattleyanum*, pasa de «Sí» a «No» en la paleta vegetal. Quedan 75
    especies en la paleta y ocho fuera. Estar fuera no impide registrar ni cargar: sólo se avisa.
  · **En el SIA.** Los datos de arranque no tocan las especies que ya están en la base, así que la Administración global
    lo cambia a mano en Catálogos › Especies, con su renglón en la bitácora. Un guion para una sola respuesta no se
    justifica, y no hace falta esperar otra versión.
  · **El histórico.** El área escribió *Psidium cattleianum* en 20 árboles y se dieron por una especie que faltaba en el
    catálogo: se iba a preguntar al área y a darla de alta como ESP-0084 (D361). Es ESP-0059 con la grafía anterior, como
    ya decía su nota de discrepancia. No se da de alta nada (sería un duplicado): al normalizar, esos 20 pasan a *Psidium
    cattleyanum*, con los otros nombres anteriores del catálogo. Con eso el histórico ya no espera nada del área; se
    carga cuando el SIA tenga la 1.0.8 o la entrega que la incluya.

- **D364. La 1.0.9 junta lo acumulado y corrige lo que se reportó en campo: lo enviado que no llega, el mapa, el GPS, la
  búsqueda de especies y la entrada (bloque 280).** 15-12-2026.
  · **Por qué.** Una brigada reportó con la 1.0.7 que los árboles «desaparecen» (tenía 21 y veía 1), que el mapa no
    acerca lo suficiente, que el GPS manda el punto lejos, que al buscar una especie sale otra y que a veces la app no
    deja entrar. Liber pidió mandar todo en una sola entrega, no una versión por cada cosa. La 1.0.8 no llegó a
    instalarse: la 1.0.9 la incluye. Los folios del inventario (D356) y el correo de contacto (D362) quedan para la
    segunda entrega.
  · **Los árboles no se perdían.** Estaban en el servidor. La app traía lo enviado una sola vez, al abrir; si esa
    descarga fallaba con señal débil, no se volvía a pedir hasta cerrar y abrir otra vez, y mientras la cuenta de la
    jornada bajaba a lo que guardaba el teléfono, con la pastilla en «Al día». Ahora:
    · se vuelve a pedir solo: a los 10, 20, 40 y 60 segundos, al volver a la app, al volver la señal, después de un envío
      que sí llegó y con «Traer ahora». Cada teléfono espera un poco distinto, para no pedir todos juntos;
    · la cuenta dice «en este teléfono» o «trayendo los ya enviados…», una franja en Nuevo registro explica que nada se
      perdió y la pastilla dice «Incompleto». Sin conexión es lo normal en campo y la franja no se repite ahí;
    · al llegar, la cuenta y los puntos del mapa se actualizan sin cambiar de pantalla y sin tocar lo que se captura;
    · cerrar la jornada, sacar su reporte y el informe del día con la cuenta a medias se avisa o espera.
  · **Excepción a D301 y S-11, la segunda (la primera, D343).** El teléfono guarda además los árboles que la persona
    registró en la jornada abierta donde registra, también los que mandó desde otro teléfono con su cuenta, y la jornada
    propia que abrió en otro. Son suyos y de una jornada en curso; los de otros cabos no se guardan. Salen del
    teléfono al cerrar la jornada y, desde ahora, también al cerrar sesión: antes ahí se quedaba la jornada propia. Con
    «Cerrar sesión» sólo se queda lo que espera envío.
  · **Los tiempos de espera.** 20 s para todo dejaba a una señal de 100 kbps sin poder subir nunca una fotografía: lo que
    sube tiene ahora 60 s. Lo que baja no tenía límite y una descarga cortada se quedaba en «Trayendo…»: tiene 100 s.
    Al reintentar se pide por tramos de 500 en lugar de 2,000.
  · **El mapa.** Se acerca hasta 22 (antes 19): dos árboles a 3 m, que se encimaban, quedan a unos 80 puntos. Google tiene
    imagen hasta 21 en la ciudad —se revisaron 40 lugares al azar— y de ahí se amplía; la imagen de respaldo llega a 19 y
    también se amplía. Se descartó abrir siempre más cerca: a 19 se reconoce la calle.
  · **El GPS.** El punto sí seguía a la lectura mejor, pero el mapa se quedaba en la primera y el punto salía de la
    pantalla. Ahora el mapa lo sigue, salvo que la persona lo haya arrastrado; si sólo lo acercó, se respeta. Una
    ubicación de más de ±100 m (la aproximada, que da el teléfono cuando el navegador no tiene permiso de la precisa) ya
    no coloca el árbol: se espera al GPS y, si no llega, se dice cómo dar el permiso.
  · **La búsqueda.** Sale primero la especie que se llama como lo escrito y después las que lo tienen entre sus otros
    nombres: con «pata de vaca» salía antes otra que también se llama así en otros lados.
  · **La entrada.** Lo que no es del correo ni de la contraseña ya no los marca en rojo. Si el servidor web pide esperar
    porque entran muchos a la vez, la app lo dice y reintenta sola cuatro veces. El mensaje de una entrada fallida, igual
    para todas, dice ahora que con cinco intentos fallidos la cuenta espera 15 minutos aunque después se escriba la
    contraseña correcta: en campo se insistía sin saberlo. El mensaje no dice si ése es el caso, para no revelar el
    estado de una cuenta. La causa, con los registros del SIA: cuatro intentos fallidos, la
    cuenta en espera desde el quinto y más de veinte intentos durante esos 15 minutos; entró en cuanto se cumplieron. El
    servidor no rechazó a nadie más y no hubo que cambiar ningún límite.
  · **«Mostrar contraseña».** Con la causa a la vista, Liber pidió poder ver lo que se escribe al entrar: un botón bajo la
    contraseña, como el que ya tenía la pantalla de cambiarla. Empieza oculta cada vez que se abre la pantalla.
  · **«Los saca».** El servidor no cerró ninguna sesión. WhatsApp, Safari, Chrome y el ícono de la pantalla de inicio guardan
    cada uno la suya, y quien cambia de lugar tiene que entrar otra vez y no ve lo que dejó sin enviar en el otro. No se
    corrige en la aplicación: el manual del personal pide abrirla siempre desde el ícono.
  · **No se tocó.** Más de cinco entradas correctas de la misma cuenta en la misma décima de segundo pueden recibir un
    rechazo, porque cada intento se anota antes de verificar. No pasa con personas y cambiarlo abriría una forma de medir
    contraseñas.

- **D365. La entrada dice para qué es: la meta, la Ciudad en hexágonos y a dónde escribir (bloque 281).** 16-12-2026.
  · **Lo que pidió Liber.** La pantalla de entrada se veía cargada a la izquierda en la computadora; pidió centrarla, poner
    la meta del millón de árboles y los logotipos, pasar «Mostrar contraseña» a una casilla, como en otras plataformas, y
    el correo en «¿No puede entrar?». De tres muestras eligió la B: una mitad verde con la meta y la Ciudad de México
    armada con hexágonos, y la otra con la ventana. En el teléfono, la meta arriba y la ventana debajo, con «Entrar» a la
    vista sin bajar.
  · **La frase.** «Un millón de árboles para 2030», con el visto bueno de Liber; abajo, «Cada árbol que se registra en
    campo cuenta para la meta.» No se enseña ninguna cifra de avance: la entrada se ve sin cuenta.
  · **La imagen** es nuestra: `herramientas/ciudad_entrada.py` la arma con el contorno de la capa de UGA (55 KB). No lleva
    logotipos nuevos: los del SIA y Reforestación Urbana ya están en el encabezado.
  · **La casilla** empieza sin marcar cada vez que se abre la pantalla, como antes el botón (D364).
  · **El correo** es el mismo de «Ayuda y manual» (D362), que Liber ya dio: `SRP.CONFIG.AYUDA.CORREO`. Se puede copiar,
    porque en un teléfono sin programa de correo el enlace no abre nada.

- **D366. Los nombres y los cargos se escriben igual en todas las cuentas (bloque 283).** 16-12-2026.
  · **Por qué.** En Usuarios convivían nombres en mayúsculas, en minúsculas y con espacios de más, y el mismo cargo escrito
    de varias formas. Salen así en reportes e informes.
  · **La regla, aprobada por Liber.** Nombre: cada palabra con mayúscula y «de, del, la, las, los, y» en minúscula. Cargo:
    sólo la primera letra en mayúscula y las siglas completas (JUD, SEDEMA, las de las áreas e instituciones del
    catálogo). Sin espacios de más. Si en un cargo hay mayúsculas puestas a propósito entre palabras en minúscula, se
    respetan: «Encargado del vivero Nezahualcóyotl».
  · **Cómo se ve.** Al escribir, el formulario dice «Se guardará así: …» sólo si cambia algo, y el cargo propone los que ya
    hay. Los acentos no se corrigen solos: no se puede saber si falta uno.
  · **Las cuentas que ya están** no cambian solas: no se toca el nombre de nadie sin que alguien lo vea. Al abrir una y
    guardarla, queda con la regla.
  · **Sólo en la aplicación.** El servidor no se toca en esta versión (D368); la misma regla en `cuentas.ts` va con la
    siguiente que sí lo cambie.

- **D367. Lo cargado en lote dice «Carga de históricos», no el nombre de quien subió el archivo (bloque 284).** 16-12-2026.
  · **Por qué.** Los 5,239 árboles del histórico salían a nombre de la cuenta de la Administración que subió el archivo:
    en Supervisión parecía que una persona había plantado cinco mil árboles.
  · **Dónde.** En Supervisión, Registros, Jornadas, Fotografías, Usuarios, el informe del día, los informes, Excel y el
    reporte de la jornada, y como una opción más de «Quién registró». Esos árboles no cuentan en la persona que los subió.
  · **Los datos no cambian.** `cabo_id` sigue siendo la cuenta que subió el archivo. Es sólo lo que se lee
    (`SRP.ref.quienRegistro`). Quién lo subió sigue a la vista donde importa: en el historial de cada árbol, en el Registro
    de cambios y en «Cargas hechas». Los permisos tampoco cambian (D360). Cambia lo que D360 decía de lo que se ve.
  · La ficha del árbol y la de su fotografía dicen «Registró» en lugar de «Cabo»: también registran las coordinaciones.

- **D368. Las pantallas del correo de las cuentas van en la 1.0.10, apagadas (bloque 282).** 16-12-2026.
  · **Qué son.** «¿Olvidó su contraseña?», que pide un código; «Tengo un código», con el que la persona pone su contraseña,
    sea por olvido o por invitación; en Usuarios, la casilla «Enviar invitación por correo» del alta y «Enviar
    invitación» en la tuerca. Con esto ya no hace falta dictar contraseñas por teléfono. La temporal de hoy se queda como
    respaldo.
  · **Por qué apagadas.** El servidor del correo lo escribe el SIA sobre la 1.0.9 y todavía no está. Liber decidió que la
    1.0.10 salga sin esperarlo y que se enciendan en la versión siguiente, ya probadas con su servidor. El interruptor es
    `SRP.CONFIG.AUTENTICACION.CORREO_CUENTAS`; apagado no se ve nada y la dirección con `#codigo`, a donde lleva el botón
    del correo, abre la entrada de siempre.
  · **Por eso la 1.0.10 no cambia el servidor:** entregarlo pisaría lo que el SIA está escribiendo. Antes de otra
    entrega que lo toque hay que pedirle sus archivos al día.
  · **Lo acordado.** Código de 6 números; 15 minutos al olvidar y 72 horas en la invitación; 5 intentos por código; otro
    cada minuto, hasta 5 por hora. La respuesta es la misma exista o no la cuenta. Con el código no se entra solo: se
    vuelve a la entrada con el correo puesto. Las reglas de la contraseña las revisa el servidor y la pantalla muestra su
    motivo.
  · **Si el servidor no contesta como se espera.** Sin la ruta, «Esta función todavía no está disponible». Si el alta
    con invitación regresa una contraseña temporal, como hace el servidor de hoy, se enseña como siempre.
  · **Fuera de la primera versión:** un código cada vez que se entra. En campo, con mala señal, dejaría a la gente sin trabajar.

- **D369. La Coordinación de la Secretaría consulta lo de todas las instituciones y modifica sólo lo de la suya (bloque 286).** 17-12-2026.
  · **Por qué.** Una Coordinación de la Secretaría no veía lo de las empresas que supervisa (1,501 árboles de Green Cover
    quedaban fuera de sus 4,474), y no hay en el sistema una relación de quién supervisa a quién.
  · **Qué se decidió.** Consulta todo; edita, elimina y cierra sólo lo de la Secretaría. Si una empresa debe corregir algo, lo
    hace su gente o la Administración. Las coordinaciones de otras instituciones no cambian. «PAUS» es la PAOT.
  · **Cómo se programó.** `consulta` aparte de `alcance` en el perfil: `alcance` dice lo que se modifica y `consulta`, lo que
    se ve. Las pantallas y el servidor leen la consulta; las acciones siguen con `alcanza`.
  · **Cómo se ve.** «Quién plantó» (Gobierno de la Ciudad, empresas privadas, organizaciones civiles; las alcaldías van con el
    Gobierno), con color por tipo: Secretaría en verde, empresas en café, resto del Gobierno en guinda, organizaciones civiles
    en gris; siempre con el nombre escrito.
- **D370. El reporte de la jornada es opcional (bloque 286).** 17-12-2026.
  · **Por qué.** No tiene efecto en ninguna cifra y las brigadas no lo generan a diario; pedirlo llenaba «Qué atender» de
    jornadas «pendientes» que no lo estaban.
  · **Qué cambia.** Tres pasos, sin «Sin reporte todavía» ni su filtro, sin «reporte» en «Qué atender» ni en los pendientes por
    persona. «Generar reporte» sigue disponible, no es el botón principal, y el informe del día dice «sin generar».
- **D371. Los bosques urbanos son áreas de la Secretaría y sus 13 polígonos viven en el esquema del SRP (bloque en curso, rama `bosques-urbanos`).** 19-12-2026.
  · **Por qué.** El SRP excluía los bosques urbanos y el Bosque de San Juan de Aragón ya planta dentro del bosque sin que se
    cuente. Liber necesita cifras por bosque, una cuenta por persona y que los bosques cuenten en los totales de la Secretaría.
  · **Qué se decidió.** 1) Cada bosque es un área de la Secretaría (no una institución: como institución se trataría como gente
    de fuera, sin área, sin coordinación y fuera de los totales de SEDEMA). 2) Los 13 polígonos del Decreto (Áreas de Valor
    Ambiental, grupo «Bosque Urbano»; 1,311.8 ha) van en `srp.bosques`, no en `territorio`. 3) El bosque de un árbol se
    deduce de su punto y, dentro de uno, el árbol no recibe calle. 4) El área se guarda en la jornada al abrirla. 5) Un
    solo programa, Reforestación Urbana. 6) Las especies nuevas las revisa Liber. Sin puesto formal: algunos bosques no
    tienen estructura, sólo a la persona.
  · **Qué se descartó.** Dar de alta los bosques como instituciones (se hizo dos veces en producción por error; el servidor no
    permite borrarlas y las quita Marcos con SQL). Un «sitio» sin polígono: con los polígonos en mano ya no hace falta.
  · **Plan y piezas:** `docs/PLAN-BOSQUES-URBANOS.md`.

- **D372. El correo de las cuentas se enciende en la 1.0.13, sólo en la aplicación.** 22-12-2026.
  · **Por qué.** El SIA ya tiene las rutas en producción, en modo lista (sólo reciben unas direcciones de prueba); faltaba la
    aplicación con `CORREO_CUENTAS` en true para probar el recorrido completo.
  · **Qué se decidió.** Se enciende la bandera; ante CORREO_BLOQUEADO se muestra el mensaje del servidor sin añadidos; los
    textos y manuales dicen cómo recuperar la contraseña por correo y dejan la contraseña temporal como respaldo.
  · **Qué se vigila.** Mientras el correo siga en modo lista, «¿Olvidó su contraseña?» la ve todo el mundo pero el código sólo
    llega a las direcciones de prueba, y un alta con invitación a otra dirección no crea la cuenta: hay que desmarcar la casilla.

- **D373. Supervisión reparte el detalle en pestañas.** 23-12-2026, 1.0.14.
  · **Por qué.** Liber: «muy confuso, mucha información, muchas cosas desplegadas».
  · **Qué se decidió.** Cuatro pestañas y una a la vez; «Por quién registró» enseña los tres más recientes; las descargas
    van en «Descargar»; las cargas históricas no cuentan en el aviso de árboles en bosque de otra cuenta.
  · **Qué se descartó.** Dejar la misma página con los desgloses sólo plegados. Los eliminados y editados por persona
    quedan sólo como totales en «Calidad del dato».
