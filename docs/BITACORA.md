# Bitácora de bloques

## Bloque 1 — Cascarón funcional con datos ficticios (21-09-2026)
Etapa 1 de la norma. Estado: **cerrado**.

**Qué se construyó:** acceso y alta de registrador; cuatro perfiles simulados; registro con mapa,
GPS, captura manual de coordenadas, cruce territorial, autocompletado de especie, «Otra especie»,
foto comprimida y resumen previo; listado con filtros por mes y rango; edición con historial;
eliminación con constancia; PDF con logotipo y resumen por programa; editor de catálogos con
bloqueo de eliminación en uso, activar/desactivar y bitácora.

**Verificación:** sintaxis de todos los .js; recorrido automatizado de 32 comprobaciones en los cuatro
perfiles, sin errores de consola; auditorías de código sin uso, hojas de estilo (sin selectores
duplicados, sin colores fuera de :root) y contraste (todo ≥4.5:1 en texto).

**Hallazgo abierto:** guinda y color de error tienen la misma luminancia (1.15:1 entre sí). Se
distinguen por tono, por texto explícito y por borde; nunca sólo por color. Revisar al fijar paleta final.

**Eliminado del esquema previo y por qué:** ver DECISIONES D12 y D17.

## Bloque 2 — Filtro de periodo y claves sugeridas (21-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.2.0.

**Petición de Liber:** (1) el sistema opera hasta 2030 y los chips de mes sueltos se vuelven
inmanejables, «quizás separar»; (2) al agregar en catálogos debe sugerirse una clave por
defecto, siempre en mayúsculas, en todos los catálogos.

**Qué se construyó:** filtro de periodo con tres atajos (Este mes, Mes pasado, Este año) más
listas de Año y Mes, con el rango Desde/Hasta para casos finos; el mes lista sólo los meses con
registros del año elegido; elegir periodo limpia el rango y al revés. Clave sugerida a partir del
nombre en programas, áreas y especies, con sufijo si la clave ya existe, mayúsculas forzadas al
escribir, y sin resugerir una vez que se edita a mano o al editar un valor existente.

**Eliminado y por qué:** la fila de chips de mes (`#filtro-meses`) y la función `pintarMeses()`,
sustituidas por el nuevo filtro (D19). No queda rastro en código, textos ni documentación.

**Defecto encontrado y corregido durante la prueba:** al elegir Año o Mes en las listas, los chips
de atajo se quedaban marcados y la pantalla mostraba dos periodos distintos a la vez.

**Corrección menor de la misma pasada:** la columna Uso de Catálogos decía «1 registros»; ahora
concuerda en singular y plural, también en el aviso de eliminación bloqueada.

**Verificación:** sintaxis de todos los .js; recorrido automatizado de 47 comprobaciones en los
cuatro perfiles, sin errores de consola; auditorías de hojas de estilo (sin clases sin uso, sin
selectores duplicados, sin colores fuera de `:root`, un solo `!important`, el de reduced-motion),
código sin uso, identificadores del HTML y textos.

## Bloque 4 — Acceso con cuenta y administración de usuarios (21-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.3.0.

**Petición de Liber:** (1) la pantalla inicial debe ser un acceso con usuario y contraseña,
simulado por ahora, y el alta de registrador sale de ahí: va dentro, para dar de alta usuarios;
(2) quien registra lo hace varias veces en una sesión, así que debe haber un botón de agregar
registro nuevo; (3) el control de ubicación debe estar en el mapa, en guinda, en lugar del botón
de abajo, conservando la captura manual de coordenadas.

**Qué se construyó:** acceso con correo y contraseña; pestaña «Usuarios» sólo para la
Administración global, con alta, edición, activación, desactivación y eliminación de cuentas,
asignación de perfil, área y jefe, y buscador; panel de confirmación tras guardar con «Agregar
registro nuevo», que conserva programa, fecha y ubicación; control de ubicación dentro del mapa,
abajo a la derecha, con aviso de que está buscando señal.

**Eliminado y por qué:** el formulario de alta de registrador de la pantalla de acceso y
`SRP.sesion.registrarNuevo()`, sustituidos por el alta desde Usuarios (D30); el botón «Usar mi
ubicación» de debajo del mapa, sustituido por el control dentro del mapa (D36); el aviso flotante
«Registro guardado», que repetía lo que ya dice el panel (Norma 9.4). Sin rastro en código,
textos ni documentación.

**Declarado en pantalla:** la contraseña no se verifica todavía. Comprobarla en el navegador es
seguridad aparente; el aviso está en la pantalla de acceso mientras `ES_FICTICIO` sea true, y la
razón queda en el comentario de `autenticar()` (Norma 9.6).

**Datos ficticios:** los usuarios ahora llevan correo en `@ejemplo.local`; se agregó una cuenta
desactivada y se dejó a una persona sin apellido materno, ambos como casos de prueba.

**Verificación:** sintaxis de todos los .js; recorrido automatizado de 77 comprobaciones en los
cinco perfiles de prueba, sin errores de consola; auditorías de hojas de estilo, código sin uso,
identificadores y textos, todas limpias.

## Bloque 5 — Marca de versión en los archivos (21-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.3.1.

**Hallazgo de Liber, en su teléfono y en su computadora:** tras publicar el Bloque 4, el navegador
que ya había abierto el sitio mostraba una página casi vacía con la versión anterior en el pie; en
una ventana de incógnito abría bien. El navegador servía unos archivos de su memoria y otros de la
red, y esa mezcla no arranca.

**Qué se hizo:** cada archivo propio se pide con una marca `?v=` en `index.html`, que sube al
cerrar cada bloque; el navegador ve una dirección distinta y no puede reutilizar la anterior.
`js/config.js` lee ese número de su propia dirección, así que la versión se escribe en un solo
lugar. Y si aun así alguien cae en una mezcla, al abrir se comprueba que estén las piezas de la
versión actual y se explica en pantalla cómo forzar la recarga, en vez de quedar en blanco.

**Por qué importa más allá de hoy:** el mismo problema habría aparecido en el teléfono de cada
técnico en cada publicación, y como no da error visible, se habría diagnosticado como «la app no
sirve».

**Verificación:** recorrido automatizado de 79 comprobaciones, sin errores de consola, incluidas
dos nuevas: que todos los archivos propios lleven marca y que la versión del pie salga de ella.
Se probó además el caso de versión mezclada, forzándolo, y muestra el aviso.

## Bloque 6 — Mapa de satélite, fotografía y lenguaje de los botones (21-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.4.0.

**Peticiones de Liber:** (1) capa base de satélite con las calles visibles, sin otra capa; (2) un
solo botón de fotografía que despliegue el menú del teléfono, como en la imagen que envió; (3) la
ficha de revisión con botón para corregir cada dato, vista del mapa con el punto y la fotografía,
más el identificador, que no se edita, y con la ubicación corregible sólo volviendo a colocar el
punto; (4) el aviso de guardado como modal que sustituye a la ficha; (5) botones con carga
psicológica: guardar en verde con palomita, eliminar en rojo con bote de basura, corregir en otro
color con lápiz.

**Qué se construyó:** imagen de satélite de Esri con los nombres de vías y lugares encima, con su
atribución; un solo selector de fotografía sin `capture`, de modo que el teléfono ofrece su menú
nativo, y el botón cambia de «Agregar» a «Cambiar fotografía» según haya foto; ficha de revisión
con mapa de sólo lectura, fotografía, identificador y un botón de corregir por dato, que cierra la
ficha y deja el foco donde se corrige; aviso de guardado como modal con los dos caminos;
paleta por significado con icono y palabra en cada acción.

**Medición de color (Norma 8.4):** verde 6.50:1, rojo 6.54:1 y dorado oscuro 5.89:1 sobre blanco,
todos por encima del mínimo. Entre sí, en cambio, hay 1.01 a 1.30:1: en luminancia son casi el
mismo color, así que quien no distingue el tono depende del icono y del texto. Por eso ninguna
acción va sólo con color. El rojo de error se unificó con el de eliminar (#B3261E).

**Eliminado y por qué:** la capa de OpenStreetMap y `MOSAICOS_URL`, sustituidas por `CAPAS`; los
dos botones de fotografía y sus dos selectores; el panel de guardado en línea, ahora modal; la
clase `.btn-editar-solido`, que quedó sin uso.

**Defecto encontrado y corregido durante la prueba:** el mapa de la ficha de revisión seguía vivo
al cerrarla, y su marcador se contaba junto con el del mapa principal.

**Ajuste de la misma pasada:** en el teléfono, los botones de cada registro pasaron de una columna
a la derecha a una fila debajo, y el rango de fechas se plegó en «Más filtros»: entre ambas cosas,
los registros vuelven a caber en la primera pantalla.

**Verificación:** sintaxis de todos los .js; recorrido automatizado de 99 comprobaciones, sin
errores de consola; auditorías de estilos, código sin uso, identificadores y textos, limpias.

**No verificado aquí:** que las teselas de satélite carguen. La red de esta sesión bloquea el
dominio del proveedor; se comprueba al abrir el sitio desde el teléfono.

## Bloque 7 — Ajuste de presentación y ubicación a petición (21-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.4.1.

**Hallazgos de Liber probando en el sitio publicado**, con capturas de escritorio y de teléfono:
el mapa se estiraba verticalmente al alejar el zoom del navegador; el botón de fotografía y
varios elementos quedaban desfasados entre escritorio y teléfono; en la ficha de revisión el
botón de lápiz ocupaba más de lo necesario; la ubicación se pedía sola al entrar, y debe ser
acción de la persona. Aparte, pidió el campo Registrador arriba del mapa.

**Defecto de fondo encontrado al medir:** la página se podía arrastrar de lado en la pantalla de
registro, en todos los anchos probados. La causa era de especificidad: `.campo input { width: 100% }`
y `.oculto-visual` tienen la misma, y ganaba la primera, así que el selector de archivo —invisible—
medía todo el ancho de la ventana y empujaba el documento. Corregido con `.campo .oculto-visual`,
que gana por especificidad y no por orden, con la razón anotada junto a la regla.

**Qué se ajustó:** alto del mapa acotado con `clamp`; ancho máximo por vista, 44 rem para
formularios y 78 rem para las pantallas de tabla, de modo que la de usuarios ya no se corta;
encabezado, pestañas y pie alineados a un ancho fijo, para que la barra superior no salte al
cambiar de pestaña; los botones de una fila de tabla dejan de apilarse en pantalla ancha; el campo
de fecha deja de centrarse y desbordar en Safari de iPhone; el botón de fotografía deja de ocupar
todo el ancho en monitor; la ficha usa la palabra «Editar»; y la ubicación sólo se obtiene al tocar
el control, con el mapa diciendo qué hacer mientras tanto.

**Cómo se verificó:** recorrido automatizado de 103 comprobaciones, sin errores de consola, más una
revisión de presentación en ocho combinaciones de ancho y zoom —360, 390, 768, 1280 y 1920 px, y
1280 px con zoom al 50, 67 y 200 %— midiendo en cada una si la página se arrastra de lado, cuánto
mide el mapa y si algún control queda por debajo del tamaño tocable. Las tres medidas quedaron
limpias. Auditorías de estilos, código sin uso, identificadores y textos, también.

**Eliminado:** la clase `.btn-icono`, que quedó sin uso al pasar la ficha a botones con palabra.

## Bloque 8 — Cabo y coordinador, campos obligatorios y flujo de captura (21-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.5.0. Base de datos en versión 2.

**Peticiones de Liber:** asterisco en los campos obligatorios; chip de «Hoy» con la fecha, y que sea
el filtro por omisión; cambiar «registrador» por **cabo** y «jefe de registradores» por
**coordinador** en plataforma, código y campos; etiqueta «Estás registrando como:»; un botón propio
para registrar la ubicación, retirando el control de dentro del mapa, con la captura manual justo
debajo; alcaldía y colonia sin botón de editar en la ficha; el foco en el botón de ubicación al
empezar otro registro; y que al cerrar un dato el foco pase solo al siguiente.

**El renombre es también una migración.** Cambiarlo sólo en el código habría dejado a cada
dispositivo ya usado con `registrador_id` y `jefe_id`, de modo que un cabo dejaría de ver sus
propios registros y un coordinador su cuadrilla, sin error visible. La migración 2 renombra el
índice, traduce los campos de plantaciones y cuentas, y ajusta el perfil guardado en la bitácora
para que el historial siga siendo legible, sin tocar qué se hizo ni cuándo. La migración 1 se dejó
intacta, con la nomenclatura anterior, porque los dispositivos que la corrieron tienen esa
estructura exacta.

Se escribió una prueba aparte (`prueba_migracion.py`) que construye una base como la dejó la
versión anterior, abre la aplicación y comprueba las nueve cosas que deben cumplirse: que la base
suba a la versión 2, que el índice se renombre, que cada plantación conserve a su autor, que no se
pierda ningún otro dato, que el perfil y el coordinador se traduzcan, que la bitácora conserve
acción y fecha, y que el cabo migrado entre y siga viendo su registro. Las nueve pasan.

**Cambio en cómo se prueba:** las pruebas pasan de abrir el archivo directamente a servirlo en
`http://127.0.0.1:8099/`. Con `file://` no es posible preparar la base antes de que arranque la
aplicación, que es justo lo que hacía falta para probar la actualización entre versiones. De paso,
el navegador trata el sistema como en el sitio publicado.

**Avance del foco:** sólo se avanza cuando la respuesta quedó cerrada —una especie elegida de la
lista, un programa seleccionado, un punto tomado con el botón— nunca mientras se escribe ni
mientras se arrastra el marcador. Arrebatar el foco a media palabra sería peor que no avanzar.

**Eliminado:** el control de ubicación de dentro del mapa y su estilo; los botones de editar de
alcaldía y colonia en la ficha.

**Verificación:** sintaxis de todos los .js; recorrido automatizado de 116 comprobaciones, sin
errores de consola; prueba de migración, 9 comprobaciones; revisión de presentación en ocho
combinaciones de ancho y zoom; auditorías de estilos, código sin uso, identificadores y textos.
Una comprobación nueva verifica que ningún campo obligatorio se quede sin asterisco.

## Bloque 9 — Ficha de la fotografía, fechas legibles y base sin migraciones (21-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.5.1.

**Peticiones de Liber:** el campo de fotografía como una ficha de archivo —zona de carga, y debajo
miniatura, nombre, peso y papelera— para poder quitarla si fue la equivocada; que al elegir una
especie el campo quede con el nombre común y el científico, como en el catálogo; que las fechas se
muestren como 21-SEP-2026; y borrar lo acumulado para empezar sin migraciones, porque todo son
datos de prueba.

**Sobre la base sin migraciones.** Se consolidó la estructura definitiva en una sola, se retiró la
migración anterior y su prueba, y se añadió lo que faltaba: un dispositivo que ya abrió una
estructura posterior no puede abrirla hacia atrás, así que la base se descarta y se rehace. Eso
vale **sólo mientras todo sea ficticio**, y queda dicho junto al código y en las decisiones: con
el primer dato real, cada cambio de estructura vuelve a ser una migración que conserva lo
guardado. La prueba correspondiente (`prueba_base_vieja.py`) construye una base con una estructura
muy posterior, abre el sistema y comprueba que arranca, que queda en la estructura de ahora y que
los datos de prueba se siembran de nuevo.

**Sobre el peso de la fotografía:** se muestra el de la imagen ya comprimida. Enseñar el tamaño
del archivo original sería decir un número que no corresponde a nada de lo que se guarda.

**Defecto encontrado y corregido:** la zona de carga no apilaba su icono y sus textos, porque
`.campo label { display: block }` vencía a `.zona-foto` por tener la misma especificidad y venir
después. Es el segundo caso igual en dos bloques, así que la revisión de presentación incorpora
ahora una comprobación que declara qué debe valer cada regla de disposición y avisa cuando otra la
anula, en las ocho combinaciones de ancho y zoom.

**Verificación:** sintaxis; 124 comprobaciones del recorrido, sin errores de consola; prueba de
base anterior, 4 comprobaciones; revisión de presentación con la comprobación nueva; auditorías de
estilos, código sin uso, identificadores y textos.

## Bloque 11 — Fichas legibles y la administración deja de capturar (21-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.5.3.

**Peticiones de Liber, sobre capturas de la ficha de revisión y del detalle:** el pin es tan grande
que tapa lo que hay alrededor del punto, en los dos mapas; la fotografía debe verse abajo, en el
renglón donde se la nombra, en lugar del texto con su peso; la nota del final está demasiado junta
al resto; las etiquetas de campo deben ir en negritas para distinguirlas de un vistazo; el detalle
de un registro debe parecerse a la ficha —mapa, etiquetas en negritas, fotografía e historial
abajo—; y la Administración global no debe tener módulo de Registrar.

**Sobre lo último:** quien registra en campo es el cabo, y el registro tiene que quedar a nombre de
quien plantó el árbol, no de quien administra el sistema. La Administración conserva el resto:
ve, edita y elimina cualquier registro, y lleva catálogos y cuentas.

**Qué se hizo:** pin de 24×32 px anclado en la punta, que es la que marca la coordenada; la
fotografía pasa a su propio renglón al final de ambas fichas; aire alrededor de la nota; etiquetas
en negritas; y el detalle rehecho con la misma estructura y las mismas clases que la ficha de
revisión, de modo que quien revisa un registro guardado ve lo mismo, en el mismo orden, que quien
lo capturó.

**Una pieza que estaba duplicada:** el mapa de sólo lectura se escribía en el formulario y habría
que haberlo repetido en el detalle. Se movió a `SRP.mapa.estatico()`, que ambos usan. Cada ficha
destruye su mapa al cerrarse: uno vivo dentro de un diálogo oculto sigue consumiendo y, como ya se
vio en el Bloque 6, su marcador se cuenta junto con el del mapa principal.

**Eliminado:** las clases propias del detalle, que quedaron sin uso al adoptar las de la ficha.

**También en este bloque:** cerrar sesión y cambiar de usuario pasan al encabezado, junto al
nombre y el perfil, y desaparecen del pie. En teléfono el bloque de usuario baja a su propia fila
para que los dos botones quepan en línea en vez de apilarse; el encabezado queda en 138 px.

**Ajuste en la revisión de presentación:** recorría todas las vistas con la Administración, que ya
no tiene Registrar, de modo que medía un mapa de cero píxeles. Ahora cada vista se revisa con el
perfil que la tiene, y avisa si alguna no abre.

**Verificación:** 120 comprobaciones del recorrido, diez de ellas nuevas sobre el orden y el peso
visual de las fichas y sobre los botones de sesión; 35 de auditoría de consistencia; la revisión
de presentación en ocho combinaciones de ancho y zoom; y las auditorías de estilos, código sin
uso, identificadores y textos.

---

## Bloque 12 — Mapeo de campos, escala de énfasis y formulario en blanco

**Documento de mapeo de campos.** `MAPEO-CAMPOS.md` reúne, módulo por módulo, la etiqueta que se
ve en pantalla, el nombre con que se guarda, si es obligatorio y de dónde sale el dato: de la
persona, de un catálogo, de la capa geográfica, del sistema o de la sesión. Los campos no se
escribieron de memoria: se extrajeron ejecutando el sistema y capturando un árbol. Lleva además
una tabla de lo que se reutiliza entre módulos y otra de lo previsto que todavía no existe, porque
un campo sin uso es una promesa de que el sistema hace algo que no hace.

El documento se comprueba solo. La auditoría compara la lista contra los campos que el sistema
guarda de verdad, en los dos sentidos: lo que se guarda tiene que estar escrito, y lo escrito tiene
que existir. Un documento de campos que nadie comprueba envejece en silencio y acaba mintiendo.

**Escala de énfasis.** Liber señaló que «Registrar ubicación del punto» y «Capturar coordenadas a
mano» eran las dos guindas y parecían del mismo tipo. La corrección no fue de ese caso sino de la
regla: hay tres niveles en toda la aplicación —guinda relleno para la acción principal, guinda de
contorno para la alterna del mismo rango, gris subrayado para lo de apoyo— y el guinda queda
reservado a los dos primeros. Se revisó dónde más pasaba lo mismo: los dos desplegables
(«Capturar coordenadas a mano» y «Más filtros»), los botones de texto («Mostrar más», «Cancelar
edición», «Restablecer datos de prueba») y la insignia del perfil, que con contorno guinda se leía
como un botón secundario siendo una etiqueta que no se pulsa.

**Cerrar sesión y cambiar de usuario** pasan a texto clicable, sin caja, con un punto medio entre
los dos. En el encabezado no hay acción principal que sostener.

**El botón de ubicación distingue capturar de corregir.** Sin punto es la acción principal: guinda
relleno, icono de ubicación, «Registrar ubicación del punto». Con punto puesto ya no se captura
sino que se corrige, y se ve como todo lo que se corrige en el sistema: dorado, lápiz y
«Actualizar ubicación con mi posición». El color nunca va solo (Norma 8.4).

**El formulario arranca en blanco, y vuelve a blanco.** La fecha de plantación ya no se rellena con
la de hoy y el programa no se preselecciona aunque el catálogo tenga uno solo. «Agregar registro
nuevo» limpia todo: especie, programa, fecha, fotografía, coordenadas escritas a mano, derivación
territorial y punto. Antes conservaba programa, fecha y ubicación porque los árboles de una jornada
suelen compartirlos; en campo eso se convierte en el dato del árbol anterior guardado sin que nadie
lo note, y la coordenada heredada es el peor de los casos, porque se ve bien estando mal. Lo único
que sobrevive es el encuadre del mapa, que no es un dato y no se guarda en ningún lado.

**Los datos del punto son campos del formulario.** Coordenadas, alcaldía y colonia salen del
recuadro que colgaba del mapa y pasan a campos de sólo lectura, con su etiqueta, donde están los
demás datos del registro. Bajo el mapa queda únicamente el aviso de lo que ocurrió —si hubo señal,
con qué precisión, qué hacer si falló—, ya sin repetir la coordenada. Son `<output>` y no
`<input readonly>` porque su contenido es texto: así el lector de pantalla anuncia el cambio en
cuanto el punto se mueve.

**Eliminado:** el campo «Estás registrando como» y la nota del asterisco en la pantalla de
registro. El encabezado ya dice quién tiene la sesión abierta, y en edición el aviso de la franja
dice quién capturó el registro. Como la nota explicaba el asterisco, lo obligatorio pasa a
anunciarse también con el atributo `required`, que es lo que lee un lector de pantalla.

**Verificación:** 134 comprobaciones del recorrido completo, catorce de ellas nuevas sobre la
escala de énfasis, los campos del punto, la fecha sin valor y el formulario en blanco —esta última
enumera el estado entero y falla nombrando qué quedó sucio, no comprobando campo por campo—; 37 de
auditoría, dos de ellas la comparación del mapeo contra la realidad; la revisión de presentación en
ocho combinaciones de ancho y zoom; y las dos pruebas de migración de datos y base anteriores.

---

## Bloque 13 — De dónde salió la coordenada, y cómo se llama la cifra

Este bloque no nació de un defecto sino de una conversación sobre la meta del programa: 500 mil
árboles a 2030, con una fotografía que es opcional y que, según la operación real, la mayoría de
los registros no va a llevar.

**Si la fotografía no es la prueba, la coordenada lo es.** Y hasta ahora el sistema trataba todas
las coordenadas por igual. Guardaba `lat` y `lng`, pero tiraba dos datos que ya tenía en la mano:

- **La precisión del GPS.** El aparato la devuelve en cada lectura y el sistema la mostraba en
  pantalla —«precisión ±112 m»— sin guardarla. Un punto con ±8 m y uno con ±500 m quedaban
  idénticos en la base, y no lo son: el segundo puede estar a cinco cuadras del árbol.
- **De dónde salió el punto.** Hay cuatro caminos —el botón de GPS, tocar el mapa, teclear
  coordenadas y arrastrar el pin— y el registro no distinguía ninguno. No es lo mismo un punto
  tomado con el aparato junto al árbol que uno colocado desde una oficina tres días después.

Ahora se guardan `punto_origen` y `gps_precision_m`, y se ven en la pantalla de captura, en la
ficha de revisión y en el detalle. Son datos que sólo existen en el instante de la captura: si no
se escriben entonces, no se reconstruyen nunca.

**La regla que los sostiene:** la precisión se guarda **si y sólo si** el origen es `gps`. Al
mover el punto a mano, el margen del aparato deja de describirlo y se borra, en vez de quedarse
junto a una coordenada nueva insinuando una exactitud que ya no tiene. La auditoría comprueba esa
equivalencia en cada corrida, en los cuatro orígenes.

**Cómo se llama la cifra.** Operativamente no se alcanzará a registrar todo lo que se plante, así
que el número del sistema y el número del programa van a diferir, y la diferencia será grande. El
reporte ahora se titula «Reporte de árboles registrados», su total dice «árboles registrados» y
lleva al pie una línea que lo delimita: la cifra corresponde a lo registrado dentro del filtro y no
equivale al total plantado. Es una etiqueta que no cuesta nada y protege a quien firme el documento.

**Calidad de la ubicación en el reporte.** El PDF informa qué proporción de los registros se ubicó
con GPS. Una columna por renglón habría abultado la tabla; una cifra al pie dice lo mismo y se
compara entre periodos.

**La auditoría del mapeo se ganó el sueldo.** Al agregar los dos campos, la comprobación que
compara `MAPEO-CAMPOS.md` contra lo que el sistema guarda de verdad falló nombrándolos, antes de
que el documento envejeciera en silencio. Para eso se escribió.

**Decisiones y pendientes.** Se registraron las decisiones D33 a D39 y se abrió en `DECISIONES.md`
una sección de pendientes para antes de montar en los servidores del SIA: el módulo `plantacion`
antecesor y sus claves de especies, la salida de la fotografía a archivo, el disco que habrá que
pedirle a ADIP según la proporción que suba foto, colonia contra unidad territorial, los límites de
nginx, el contexto seguro que exige la geolocalización, y el estado de difusión pública del sitio.
Más tres decisiones de programa: qué cuenta como plantado, cómo se evita el doble conteo y si la
fotografía es por árbol o por jornada.

**Verificación:** 140 comprobaciones del recorrido, seis de ellas nuevas sobre los cuatro orígenes
del punto y la regla de la precisión; 39 de auditoría, dos nuevas sobre el origen y la
equivalencia; la revisión de presentación en ocho combinaciones de ancho y zoom; y las dos pruebas
de migración. Se revisó además el PDF generado, renglón por renglón.

---

## Bloque 14 — Espejo de campos para la versión de prueba

Liber pidió ver, al pie del formulario, los campos que llegan a la base sin tener lugar en la
pantalla: identificadores, marcas de tiempo, el punto original, la UGA, la versión de la capa.
Es control visual mientras se afina la interfaz, y **desaparece al cerrar la Etapa 1**.

**Cómo se construyó para que no mienta.** Un panel así es fácil de hacer mal: se escribe una lista
de campos a mano, se pintan valores calculados aparte, y a las dos semanas enseña algo distinto de
lo que se guarda. Se evitó de dos maneras:

- No reconstruye el registro. Se extrajo de `guardar()` la armadura del objeto a
  `registroPrevisto()`, y ahora **los dos —Guardar y el espejo— leen el mismo objeto**. Si el espejo
  enseña un valor, ese valor es el que se escribe.
- No tiene lista de campos ocultos. Tiene una lista de los **visibles** —los que sí están en la
  pantalla— y el espejo es lo que queda al restar. Un campo nuevo aparece solo, sin que nadie se
  acuerde de agregarlo. La prueba cierra el círculo: entre visibles y espejo no puede faltar ningún
  campo del registro, y falla nombrando el que falte.

**Lo que aún no existe se nombra, no se inventa.** `registroPrevisto()` pone la hora actual en las
marcas de tiempo para tener el objeto completo; enseñar esa hora cambiando con cada tecla haría
creer que ya está fijada. El espejo dice «(se fija al guardar)» o «(se fija al revisar)» donde
corresponde, en el registro y en la entrada de bitácora.

**En edición cambia de cara:** `cabo_id` conserva al cabo que capturó aunque edite el coordinador,
`editado_por_id` enseña a quien está editando, y la bitácora anuncia EDITADO. Se comprobó con la
cabo editando lo suyo y con el coordinador editando lo ajeno.

**Para quitarlo cuando llegue el momento:** borrar `js/espejo.js` y su `<script>`, la sección
`#espejo-campos` de `index.html` y el bloque `.espejo` del CSS. Está marcado en los tres lugares
y nada más depende de él: no escribe en ningún almacén ni participa en la validación.

**Ajuste de presentación:** en teléfono el título de cada tabla se rompía palabra por palabra por
la combinación de `table-layout: fixed` con el apilado en bloque; el `caption` pasa también a
bloque en esa anchura.

**Verificación:** 150 comprobaciones del recorrido, diez nuevas sobre el espejo —cobertura total de
campos, valores reales, actualización en vivo sin recargar, y las dos caras de la edición—; 39 de
auditoría; la revisión de presentación en ocho combinaciones de ancho y zoom; y las dos pruebas de
migración.

---

## Bloque 15 — Capas reales del SIA: alcaldías y malla UGA

Llegaron los dos GeoJSON. Antes de tocar código se revisaron los dos archivos completos:
estructura, sistema de referencia, atributos, claves, geometrías y topología.

**Lo que traen.** Alcaldías: 16 MultiPolygon en EPSG:4326, un polígono cada uno, con `cvegeo`
(clave INEGI, `09012`), `nomgeo` y `clv_mun` (`TLP`); 17,414 vértices y coordenadas con hasta 11
decimales. UGA: 1,624 hexágonos de 1 km² exacto (0.998–1.001), un solo atributo `CLAVE` con la
forma `TLP-318`; el prefijo es una de las 16 claves de alcaldía. Sin claves repetidas, sin
geometrías inválidas, sin anillos abiertos. La malla cubre toda la ciudad y se sale 140 km² por
los bordes, como corresponde a una malla regular.

**Lo que traen de defecto, medido.** Entre polígonos vecinos de alcaldías hay **tres solapes**
—GAM–VCA de 25,203 m², CUH–GAM de 6,044 m², GAM–AZC de 27 m²— y **cinco huecos**: uno de
12,272 m² cerca de 19.4838, -99.1499, y cuatro menores de 339, 94, 12 y 9 m². Son de la fuente y
se reportan al SIA; el sistema no los corrige. Además, 9 hexágonos tienen su centro en una
alcaldía distinta de la de su prefijo, y 152 lo tienen fuera de toda alcaldía: son celdas de
frontera. Consecuencia de diseño: **el prefijo de la UGA no es la alcaldía del punto** (D47).

**Cómo entran al sistema.** Los originales se guardan intactos en `assets/fuentes/`, con su
suma de verificación anotada abajo. La aplicación carga versiones compactadas que produce
`pruebas/generar_capas.py`: atributos mínimos, seis decimales (~11 cm, por debajo de la exactitud
de cualquier capa de límites), sin indentación. El script valida la entrega antes de escribir
—cantidad de features, claves únicas, anillos cerrados, que las coordenadas caigan en la CDMX,
que todo prefijo de UGA sea una alcaldía— y si algo no cuadra se detiene sin generar a medias.
Se probó incrustar la caja de cada feature y se descartó: eran 80 KB de números que se deducen
de los que ya viajan; la derivación las calcula al cargar en un milisegundo.

**Peso.** 390 KB de alcaldías y 423 KB de UGA. Se cargan una vez y quedan en la memoria del
navegador con la marca de versión. Derivar un punto cuesta 0.05 ms en promedio gracias al
descarte por caja; la primera derivación, que calcula las cajas, 5 ms.

**Qué cambia en el registro.** Se guarda `alcaldia_cve` (la clave INEGI, llave para unir con el
SIA) además del nombre; `uga` pasa a ser la clave real del hexágono; `capa_version` guarda la
versión de cada capa por separado; `colonia` queda nula, y la pantalla lo dice como pendiente,
no como falla. Un punto en un hueco de la capa se guarda sin alcaldía, con aviso, y con la
versión para rederivarlo cuando el SIA corrija la capa: un árbol real no se queda sin registrar
por un defecto de la geometría (D43, D44).

**Las reglas quedan escritas en la prueba.** Puntos conocidos —Zócalo, Ajusco, Milpa Alta— con
su alcaldía, su clave INEGI y su UGA; el punto interior del hueco mayor, que deriva UGA y
versión pero no alcaldía; el solape GAM–VCA, que deriva siempre el mismo polígono; un punto
fuera de la ciudad; y el costo por derivación. La auditoría comprueba que las claves cargadas
sean exactamente las del original del SIA, en las dos capas, y que ninguna plantación ni capa
sea ya ficticia.

**Retirado:** `assets/capas-ficticias.js`. No se borró: está en `_to_delete/`, que git ya no
sigue, para que Liber lo elimine a mano. El sello de datos cambia para que los dispositivos de
prueba vuelvan a sembrar y no queden registros derivados con la capa ficticia junto a los reales.

**Sumas de verificación de los originales (MD5):**
`39b969b9203e3604b711d42dea0bcf73  alcaldias_cdmx.json`,
`8de0e914d1c5cdca1815a09a7a2481e3  ugasdata.wgs84.json`.

**Verificación:** 161 comprobaciones del recorrido, once nuevas sobre las capas; 44 de auditoría,
cinco nuevas; la revisión de presentación en ocho combinaciones de ancho y zoom; y las dos pruebas
de migración.

## Bloque 22 — Registros legible, filtros a una altura y el espejo en tres lugares (22-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.3.

**Qué cambió.** Cada renglón de Registros dice ahora «Capulín *(Prunus serotina subsp.
capuli)*» y «Cuauhtémoc, CENTRO IV» (D65). El bloque de filtros pone las etiquetas a la
izquierda de su control: chips, listas, «Reiniciar» y las fechas de «Un periodo» quedan en una
misma altura, en escritorio en una sola fila y en teléfono partido en dos o tres. La nota del
botón de reporte decía «dentro de Más filtros», que ya no existe; ahora dice «en Un periodo». Y
«Se reportarán los 1 registro» pasa a «Se reportará el registro del…».

**El espejo, en tres lugares (D66).** Hasta hoy sólo el formulario enseñaba los campos que
viajan a la base sin verse. Ahora también el detalle de un registro (plegado al pie, con los 14
campos guardados que la ficha no muestra: `es_ficticio`, `estatus`, `lat_original`,
`lng_original`, `alcaldia_cve`, `colonia_cve`, `uga`, `capa_version`, `foto_id`, `foto_nombre`,
`foto_bytes`, `fecha_registro`, `fecha_ultima_edicion`, `editado_por_id`) y el cierre del parte
(plegado antes de «Generar reporte», con los siete que no se capturan más la entrada de
bitácora, repintado con cada tecla). Para que el del cierre no pudiera mentir, `aceptar()` dejó
de armar el objeto a mano: ahora lo pide a `cierrePrevisto()`, el mismo que lee el espejo. Las
notas del espejo se completaron con `colonia_cve`, `foto_nombre` y `foto_bytes`.

**Verificación:** sintaxis; 194 comprobaciones del recorrido (cuatro nuevas: renglón con
científico y colonia, espejo del detalle con `colonia_cve`, espejo del cierre con sus siete
campos, y que lo escrito en el cierre entra al objeto que se guarda), sin errores de consola; 45 de
auditoría; presentación sin desbordes; sin selectores duplicados, clases ni ids sin uso; sin
rastro del texto «Más filtros». Marca de versión 0.6.3.

## Bloque 23 — Folio: la estructura entra, la emisión espera (22-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.4.

**De dónde viene.** Del análisis de nomenclatura de Liber: folio `SRP-AAA-000-AAAA-00000`, con la
clave de especie fuera del identificador, asignación única en el servidor al sincronizar, UUID
como clave de idempotencia, tabla de secuencias que sólo avanza, inmutabilidad y baja lógica
(D67, D68). El análisis condiciona la emisión a que el SIA entregue la malla UGA corregida y
congelada; por eso en esta etapa **entra la estructura y no la emisión**.

**Qué cambió.** Nuevo `js/folio.js` con el patrón, la validación, `armar()` (con `EXT-000` para
un punto fuera de la malla) y la etiqueta de campo `folio · especie · alcaldía · fecha`: es el
código que el servidor reutilizará. El registro nace con cinco campos nulos —`folio`,
`folio_uga`, `folio_capa_version`, `folio_lat`, `folio_lng`— que se congelan al asignar (R8) y
quedan aparte de `uga`, que sigue siendo la vigente. `especie_estatus` marca `VALIDADA` o
`PENDIENTE_VALIDACION` («Otra especie» deja de ser un problema del identificador y pasa a ser un
pendiente de catálogo). La ficha de revisión, el detalle, cada renglón de Registros y la tabla de
ejemplares del PDF muestran **PROVISIONAL** donde irá el folio (R1), y el PDF advierte que un
parte con registros provisionales no sustituye al definitivo (R2). El espejo enseña los cinco
campos con la leyenda «lo asigna el servidor al sincronizar».

**Lo que se difiere, y por qué, quedó escrito.** En DECISIONES (pendientes) están las cinco
condiciones del SIA para emitir folios, la bandeja de especies fuera de catálogo y la validación
de duplicados. Esta última con la regla corregida (D69): el análisis proponía 5 m fijos, pero el
GPS del teléfono da 5–10 m a cielo abierto y 15–30 entre edificios, y los árboles van cada 3–8 m;
la regla del servidor será la incertidumbre combinada de ambos puntos, con piso de 5 m para
puntos a mano o en el mapa. El insumo —`gps_precision_m`— ya se guarda desde el bloque 13.

**Verificación:** sintaxis; 201 comprobaciones del recorrido (siete nuevas: patrón, armado y
largo del folio, PROVISIONAL en pantalla, cinco campos nulos al nacer, `especie_estatus` en los
dos casos, y que ningún campo nuevo queda fuera del espejo), sin errores de consola; 45 de
auditoría (MAPEO-CAMPOS al día con los seis campos); presentación sin desbordes; el PDF generado
en la prueba trae la columna Folio, PROVISIONAL en cada renglón y la advertencia. Marca de
versión 0.6.4.

## Bloque 24 — El parte de cualquier día (22-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.5.

**Qué cambió (D70).** Selector «Día del parte» junto al botón de reporte: elegir una fecha filtra
la lista a ese día y habilita el reporte, sin pasar por «Un periodo» con Desde = Hasta. El
selector no admite fechas futuras y se sincroniza con el filtro: al tocar «Hoy» muestra hoy; con
«Todos» queda vacío y el botón apagado, con la nota que lo explica. La edición del parte no es
nueva —el cierre se reabre con lo capturado—, pero nadie lo sabía: la nota ahora lo dice.

**Verificación:** sintaxis; 204 comprobaciones del recorrido (tres nuevas: una fecha pasada
filtra y habilita, ningún atajo queda marcado, el cierre es del día elegido), sin errores de
consola; 45 de auditoría; presentación sin desbordes. Marca de versión 0.6.5.

## Bloque 25 — Sin señal: la app abre, y quien registra sabe qué hacer (22-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.6.

**De dónde viene.** Liber preguntó si el formulario funciona sin internet y pidió que quien
registra lo sepa y sepa qué hacer cuando tenga señal. Funcionaba a medias: con la app abierta sí;
cerrada y sin señal, dependía de la caché del navegador; y nada en pantalla decía que los
registros se quedan en el teléfono ni que borrar el navegador los pierde.

**Qué cambió (D71, D72).** `sw.js` guarda la app completa (34 archivos, capas incluidas) con la
marca de versión de `index.html`; la página va primero a la red y, sin ella, a lo guardado.
Manifiesto e iconos provisionales para instalarla. `js/conexion.js`: indicador «Con conexión» /
«Sin conexión · puede seguir registrando» en el encabezado; aviso en Registros con cuántos
registros guarda el dispositivo y qué hacer según haya o no señal; pantalla «¿Qué hacer sin
internet?» de cinco pasos; «Guardar respaldo» (plantaciones, cierres y bitácora, mismo esquema)
entregado como el PDF, y «Restaurar respaldo» en las herramientas de prueba, que sólo agrega lo
que no existe. `entregar()` de reportes se generalizó a `entregarArchivo()` para que el respaldo
y el PDF salgan por la misma puerta.

**Verificación:** sintaxis; 215 comprobaciones del recorrido (once nuevas), sin errores de
consola: el worker guarda la app con la marca `srp-0.6.6`; con la red apagada la página vuelve a
abrir en la misma versión; el encabezado y el aviso cambian de texto; el respaldo lleva las tres
tablas y se restaura en un contexto limpio (0 → 4) sin duplicar al repetir. 45 de auditoría;
presentación sin desbordes; sin selectores duplicados, clases, ids ni colores fuera de `:root`.
Marca de versión 0.6.6.

**Pendientes anotados:** icono definitivo de la identidad gráfica; tipografías alojadas en
`vendor/` si se quiere la identidad completa sin señal.

## Bloque 26 — Tres ajustes del formulario en teléfono (22-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.7.

**Qué cambió.** «Revisar y guardar» pasa a verde con icono de disco, 56 px de alto y ancho
completo en teléfono (D73); nuevo icono `disco` en `iconos.js`. En la ficha de revisión, el título
y los botones Guardar y Corregir van en una cabecera pegajosa: no se pierden al desplazar (D74).
En Registros, «Un periodo» abre el selector de Desde, Desde encadena a Hasta y Hasta aplica el
periodo (D75); `abrirSelector()` usa `showPicker()` cuando el navegador lo permite y deja el
foco si no.

**Verificación:** sintaxis; 220 comprobaciones del recorrido (cinco nuevas: color, icono, alto y
ancho del botón; cabecera fija con el botón visible tras desplazar; foco en Desde, paso a Hasta y
aplicación automática), sin errores de consola; 45 de auditoría; presentación sin desbordes; sin
selectores duplicados ni clases sin uso. Marca de versión 0.6.7.

## Bloque 27 — Editar la especie desde la ficha (22-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.8.

**Qué cambió (D76).** `filtrarEspecies()` ofrece la lista completa mientras haya una especie
elegida; al teclear, `especieId` se anula y vuelve a filtrar. Una línea, con su porqué en el
código.

**Verificación:** sintaxis; 222 comprobaciones (dos nuevas: Editar especie vuelve al campo con
texto y lista completa; al teclear filtra), sin errores de consola; 45 de auditoría. Marca de
versión 0.6.8.

## Bloque 28 — La ficha sin «Corregir» (22-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.9.

**Qué cambió (D77).** Se retira «Corregir» de la ficha de revisión; queda «Guardar» y una × de
«Cerrar sin guardar» junto al título. Nuevo icono `cerrar`. La prueba que usaba el color de
«Corregir» como referencia del dorado ahora lee el token `--editar` directamente.

**Verificación:** sintaxis; 223 comprobaciones (una nueva: la × cierra y no existe Corregir), sin
errores de consola; 45 de auditoría; presentación sin desbordes. Marca de versión 0.6.9.

## Bloque 29 — La ficha bien apilada y Registros por bloques (22-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.10.

**Ficha de revisión (D78).** Auditoría de superposiciones hecha como usuario en teléfono: el
mapa se pintaba sobre la cabecera fija en Safari y ocultaba «Guardar»; el foco abría en la ×; el
desplazamiento se encadenaba con la página; la altura del diálogo excedía la pantalla con la barra
de iOS. Cuatro correcciones de estilo y una de marcado (título con `tabindex="-1"` y `autofocus`).
La prueba mide con `elementFromPoint` que sobre la cabecera sólo está la cabecera, y comprueba
aislamiento, foco y contención.

**Registros (D79).** Cuatro bloques titulados: Filtrar, lista, Parte del día, Registros en este
dispositivo. Nueva clase `.bloque` (filete y separación); el `h2` de cada bloque usa
`.titulo-bloque`, que ya existía.

**Verificación:** sintaxis; 224 comprobaciones (una nueva de apilamiento y foco; la del aviso
comprueba también los tres títulos), sin errores de consola; 45 de auditoría; presentación sin
desbordes en ocho combinaciones; sin selectores duplicados ni clases sin uso. Marca de versión
0.6.10.

## Bloque 30 — La conexión se nota (22-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.11.

**Qué cambió (D80).** El indicador de conexión pasa de texto gris a pastilla con icono (`senal`,
`sinSenal`), color por estado y etiqueta accesible; es un botón que abre la guía de qué hacer sin
internet, con lo que la guía queda a un toque en la pantalla principal.

**Verificación:** sintaxis; 225 comprobaciones (una nueva: la pastilla abre la guía), sin errores
de consola; presentación sin desbordes. Marca de versión 0.6.11.

## Bloque 31 — Reportes aparte, sin saltos de foco, la cuenta a la vista (22-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.12.

**Reportes (D81).** Nueva pestaña y vista `vista-reportes` con dos bloques: «Parte del día»
(`pdf-dia` con máximo hoy, `pdf-cabo` sólo para quien ve a varias personas, nota con cuántos
registros se reportarán y botón que se apaga sin registros) y «Registros en este dispositivo»
(aviso, respaldo, guía). `SRP.reportes` gana `preparar`, `registrosAlcance`, `registrosDelDia`,
`refrescarVista` y `generarDesdeVista`; `registros.js` pierde toda la lógica de reporte y el
`descripcionFiltro()` muerto. `app.js` prepara la vista al entrar y la incluye en la comprobación
de versión completa.

**Sin saltos de foco (D82).** Fuera `ORDEN_FOCO`/`avanzarFoco` y sus tres llamadas en
formulario.js; fuera el encadenado Desde → Hasta → Aplicar y `abrirSelector` en registros.js;
fuera los saltos perfil → coordinador y área → cargo en usuarios.js.

**La cuenta a la vista (D83).** `SRP.conexion.contarGuardados()` alimenta la pastilla («Con
conexión · N guardados»), el bloque de Reportes y la nueva línea `dlg-guardado-dispositivo` del
aviso de guardado. La pastilla se refresca al entrar, al guardar y al eliminar.

**Evaluación de KoboToolbox.** A petición de Liber se comparó su cola de envío sin conexión: lo
que aplica hoy entró como D83; lo que exige servidor quedó especificado en el pendiente «Cola de
envío al servidor (Fase 2)». Liber entregó además el catálogo real de especies (76), que se
carga en el bloque 32; queda anotado con sus dos decisiones abiertas.

**Verificación:** sintaxis; 229 comprobaciones (Reportes: bloques, día por omisión, cabo según
alcance, botón que se apaga; D82: seis; D83: tres), sin errores de consola; 45 de auditoría;
presentación sin desbordes en ocho combinaciones, ahora con la vista Reportes. Marca de versión
0.6.12.

## Bloque 32 — Catálogo real de especies (22-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.13.

**Qué cambió (D84).** `assets/fuentes/CGO_ESPECIES_REFORESTACION_URBANA_2026-09-22.xlsx` y
`pruebas/generar_especies.py` → `assets/catalogo-especies.js` (76 especies, `meta` con fuente,
fecha de corte y siguiente clave). `datos-ficticios.js` siembra ese catálogo en lugar de las 24
especies inventadas; `SELLO_DATOS` sube a `2026-09-22-catalogo-especies`. `referencias.js` gana
`especieCoincide()` (nombre, científico, otros nombres), que usan el autocompletado del
formulario (con «también: …») y el buscador de Catálogos. `catalogos.js`: tabla con
Distribución y otros nombres; alta de especie con clave `ESP-0000` consecutiva y fija, tipo de
distribución, otros nombres, forma de crecimiento, id SNIB e id EncicloVida validados, género y
epíteto derivados; `grupo` desaparece. `espejo.js` anota qué viaja con `especie_id`.

**Documentación.** MAPEO-CAMPOS: módulo Catálogos reescrito con los campos de especie y la
columna «se ve en el formulario de registro»; en Registro, apartado de campos de la especie que
viajan sin verse. README: sección «Catálogo de especies». DECISIONES: D84 y dos pendientes
resueltos.

**Verificación:** sintaxis; 237 comprobaciones (ocho nuevas: 76 especies, búsqueda por otro
nombre con aviso, nombres que señalan a varias, tabla con distribución, cuatro Quercus, búsqueda
en Catálogos por otros nombres, clave consecutiva fija, validaciones y guardado de la especie
nueva, inactiva fuera del formulario), sin errores de consola; 45 de auditoría con el mapeo al
día; presentación sin desbordes. Marca de versión 0.6.13.

## Bloque 33 — Inventario de tablas y diccionario de datos (22-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.14 (sólo cambia la marca y la etapa; no hay cambios
funcionales).

**Qué se hizo (D86).** `esquema.json` nuevo: 5 tablas, 94 campos con tipo, nulo, origen,
dominio, pantalla y regla; 12 dominios con su fuente en el código; 13 relaciones; 14 campos
derivados; 7 cálculos que no se guardan; 12 estados efímeros; 8 campos condicionales; 27 reglas
de Fase 1 con el archivo donde viven; 10 reglas de Fase 2; 4 capas/catálogos externos.
`pruebas/generar_diccionario.py` lo convierte en `DICCIONARIO-DATOS.md` (13 secciones, con el
borrador de tablas PostgreSQL). `pruebas/auditoria.py` gana 30 comprobaciones: almacenes,
campos por tabla, llaves e índices, dominios contra el código, acciones y entidades de bitácora,
relaciones, diccionario regenerado y rastro de términos superados en la documentación vigente.
Prueba negativa hecha: quitar un campo o un valor del esquema hace fallar la auditoría.

**Auditoría de la documentación (pedida por Liber).** Hallazgos y qué se hizo: (1) D02–D06 y
D12 seguían con «registrador» y «jefe de registradores»: se anotan como superadas y se registra
D85; el pendiente sobre el «Jefe» se reescribe con el término vigente. (2) MAPEO decía que
`es_ficticio` está «en los cuatro almacenes»: son tres (plantaciones, usuarios, catalogos); cierres
y bitácora no la llevan, queda como pendiente de decisión. (3) El perfil Consulta (`VIEWER`) sigue
en el código sin cuenta, mientras Liber cuenta tres perfiles: pendiente de decisión, no se retira
sin confirmar. (4) El respaldo no lleva usuarios ni catalogos: pendiente. (5) `programa_id` y
`area_id` se tipifican como texto (los ids de arranque no son UUID). README: sección «Modelo de
datos» y regla en «Al cerrar un bloque».

**Verificación:** sintaxis; 237 comprobaciones del recorrido; 81 de auditoría; presentación sin
desbordes. Marca de versión 0.6.14.

## Bloque 34 — Decisiones del Excel y tipografías locales (22-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.15.

**Qué cambió (D87).** `permisos.js`: fuera `VIEWER`; `SRP.SIN_PERMISOS` para perfiles
desconocidos (alcance `ninguno`, que `alcanza()` respeta); Coordinador confirmado como registra sí
/ elimina no. `reportes.js` y `almacen.js`: `es_ficticio` en cierres y bitácora. `conexion.js`:
respaldo y restauración sobre `SRP.almacen.ALMACENES` (cinco tablas), `resumenFotos()` y
`registrosPropios()`; el aviso del dispositivo dice cuántos llevan fotografía y cuánto pesan.
`formulario.js`: la lista de especies sin tope de ocho; placeholder «Toque para ver la lista o
escriba para buscar». Tipografías: `vendor/fuentes/` (cabin.woff2 variable 400–700,
roboto-regular/medium/bold.woff2, OFL de Cabin), `@font-face` en `estilos.css`, sin Google Fonts
en `index.html`, lista explícita en `sw.js`. `SELLO_DATOS` sube.

**Documentación.** esquema.json (perfil con tres valores, `es_ficticio` en dos tablas más, respaldo
con cinco tablas, dos cálculos nuevos), diccionario regenerado, MAPEO (perfil, cierres, bitácora,
clave de campo descartada), README (cuentas, estructura, sin Consulta), DECISIONES (D87, diez
pendientes cerrados, cuatro reabiertos o mantenidos con la decisión de Liber).

**Verificación:** sintaxis; 241 comprobaciones (cuatro nuevas: tres perfiles, respaldo de cinco
tablas con resumen, `es_ficticio` en cierres y bitácora, contador de fotografías), sin errores de
consola; 81 de auditoría (perfiles a tres, esquema al día); presentación sin desbordes. El service
worker guarda 39 archivos, tipografías incluidas. Marca de versión 0.6.15.

## Bloque 35 — Iconografía institucional (22-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.16.

**Qué cambió (D88).** `assets/fuentes/ICONOS_SET_CDMX_2024-2030.ai` (fuente) y
`pruebas/extraer_iconos.py` (agrupa los 300 trazados del PDF embebido, los numera y normaliza los
elegidos). `js/iconos.js`: basura, cerrar, ubicación, cámara y ver tomados del set; `ojo` → `ver`
(`registros.js`). La cámara de la zona de fotografía deja de ser SVG en línea en `index.html` y la
pone `formulario.js` desde `SRP.ICONOS` (`#icono-foto`). Para elegirlos se entregó a Liber una
propuesta HTML con las opciones y una hoja índice numerada del set.

**Verificación:** sintaxis; 241 comprobaciones sin errores de consola; 81 de auditoría;
presentación sin desbordes; el extractor reproduce exactamente los cinco trazados de iconos.js.
Marca de versión 0.6.16.

## Bloque 36 — Más iconos, logotipo del programa e icono de la app (22-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.17.

**Iconos (D89).** Trece iconos más del set en `js/iconos.js` (extraídos con
`pruebas/extraer_iconos.py`, cuya `SELECCION` los documenta por número) y `SRP.ICONOS.poner()`;
`SRP.app.ponerIconos()` los coloca al arrancar en etiquetas del acceso, botón Entrar, nombre de
la cuenta, las cinco pestañas (ahora en columna icono + texto), ayuda sin internet, buscar,
agregar, dar de alta y avisos informativos. CSS: pestañas en columna, iconos en etiquetas y
avisos.

**Logotipo e icono (D90).** `assets/encabezado-ru.png` (1400 px, completo) y
`assets/encabezado-ru-movil.png` (recorte) en un `<picture>` con corte a 480 px; ambos con
marca `?v=` (la móvil vía `preload`) para que el worker los guarde. El PDF carga el completo con
`cargarLogo()` y calcula su alto por proporción. `assets/icono-192.png`, `icono-512.png`,
`icono-512-maskable.png` y `apple-touch-icon.png` generados del emblema en blanco;
`manifest.webmanifest` con `purpose` separado. `assets/logo.js` fuera de `index.html` y movido a
`_to_delete/`.

**Verificación:** sintaxis; 241 comprobaciones sin errores de consola; 81 de auditoría;
presentación sin desbordes en ocho combinaciones (encabezado con logotipo nuevo incluido); el
worker guarda 41 archivos. Marca de versión 0.6.17.

## Bloque 37 — Ventanas con cabecera fija (22-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.18.

**Qué cambió (D91).** `index.html`: cabecera `.dialogo-cabecera` (título con foco inicial, ×
`.dialogo-cerrar`, acción) en `dlg-detalle`, `dlg-cierre`, `dlg-catalogo`, `dlg-usuario` y
`dlg-senal`; fuera los botones Cancelar/Cerrar/Entendido del pie. `app.js`: un solo manejador para
todas las ×. `registros.js`: botón Editar en el detalle según `puedeEditar`. Se retiran los
manejadores sueltos de cancelar en catálogos, usuarios, reportes y conexión, y el foco forzado al
abrir el cierre. Icono de la pestaña Registros: árbol #214.

**Verificación:** 243 comprobaciones (dos nuevas: las cinco ventanas con cabecera fija, × y sin
Cancelar; Editar en el detalle), sin errores de consola; auditoría y presentación sin hallazgos.
Marca de versión 0.6.18.

## Bloque 38 — Capas definitivas de alcaldías y UGA (22-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.19.

**Diagnóstico (D92).** Alcaldías nuevas: 16 válidos, 0 solapes, 0 huecos (antes 3 y 5); el punto
del hueco de 1.2 ha (19.4838, -99.1499) ahora es Gustavo A. Madero. UGA nueva: 1,624 celdas,
geometría igual a la anterior, ocho prefijos distintos a su alcaldía, cobertura total, sin
traslapes. **Qué cambió:** `assets/fuentes/alcaldias_cdmx.json` y `UGA_CDMX.geojson` definitivos;
anteriores en `_to_delete/fuentes-anteriores/`; `assets/fuentes/documentacion/` con metadato,
diccionario y SLD. `generar_capas.py`: lee GeoJSON por renglones, convierte Polygon a
MultiPolygon, prefijo por clave INEGI, campo `clave` de la UGA, versiones `sia-2026-01-01` y
`sia-2026-09-22`. `derivacion.js` y `referencias.js`: comentarios al día. Prueba del hueco y del
solape reescritas para comprobar la corrección; auditoría lee las fuentes nuevas. Esquema,
diccionario, MAPEO, README y DECISIONES al día.

**Verificación:** 243 comprobaciones sin errores de consola, 81 de auditoría, presentación sin
desbordes. Marca de versión 0.6.19.

## Bloque 39 — La cuenta en un menú (22-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.20.

**Qué cambió (D93).** `index.html`: `#btn-cuenta` con `#menu-cuenta` (nombre, perfil, Cerrar
sesión, Cambiar usuario de prueba); los ids de siempre se conservan. `app.js`: `menuCuenta()`,
cierre al tocar fuera y con Escape, etiqueta accesible con nombre y perfil. `conexion.js`: la
palabra «guardados» en su propio `span`, oculto en teléfono. CSS: encabezado en una fila,
botón redondo, menú desplegable, pastilla sin partirse. Pruebas: abren el menú antes de salir;
tres comprobaciones nuevas (menú plegado, contenido al abrir, Escape).

**Verificación:** 244 comprobaciones sin errores de consola; 81 de auditoría; presentación sin
desbordes en ocho combinaciones; sin desborde a 320, 360 y 390 px. Marca de versión 0.6.20. El logotipo se encoge con su proporción cuando falta ancho (visto a 640 px con zoom al 200 %).

## Bloque 40 — Acciones de renglón en una tuerca (22-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.21.

**Qué cambió (D94).** `iconos.js`: icono `tuerca` y `menuAcciones(id, etiqueta, items)`, que
arma la tuerca y un menú de opciones que conservan `data-accion` y `data-id` (los módulos
atienden el clic sin cambios). `registros.js`, `catalogos.js` y `usuarios.js` usan el menú.
`app.js`: `iniciarMenusAcciones()` abre, coloca con `position: fixed`, sigue la tuerca al
desplazar, cierra al elegir, fuera o con Escape, y recorre con flechas. CSS de tuerca y menú.
Pruebas: ayudante `accion()` que abre la tuerca antes de elegir; cuatro comprobaciones nuevas
(tuerca por renglón y menú cerrado, opciones con icono, foco a la primera, Escape).

**Verificación:** 247 comprobaciones sin errores de consola; 81 de auditoría; presentación sin
desbordes. Marca de versión 0.6.21.

## Bloque 41 — Estilo único de atajos y filtros (22-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.22.

**Qué cambió (D95).** Maqueta previa con dos variantes; Liber eligió la A (activo suave).
`index.html`: encabezado de grupo `.grupo-cab` con «Reiniciar filtros»; clase `.zona-filtros`
en los filtros de Registros, Reportes, Catálogos y Usuarios; «Aplicar» primario; texto guía del
buscador de especies. CSS: variables `--borde-filtro`, `--fondo-campo`, `--radio-filtro`;
atajos en rejilla de ancho igual; campos grises con cuadrito de flecha o calendario (SVG en la
hoja) y lupa del set CDMX; filtros en teléfono de dos en dos. `registros.js`: la fecha de «Hoy»
en su propio renglón con coma oculta. `app.js`: la fecha de filtro abre el calendario al tocarla;
la lupa ya no se pone en la etiqueta. Pruebas: la del atajo de hoy lee el texto completo; una
comprobación nueva del estilo (activo suave, anchos iguales, cuadritos, Reiniciar en el
encabezado, Aplicar primario).

**Verificación:** 249 comprobaciones sin errores de consola; 81 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.22.

## Bloque 42 — Guardar a la mano, precisión del GPS y estados vacíos (22-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.23.

**Qué cambió (D96, D97).** `index.html`: clase `barra-guardar` en las acciones del formulario;
`#registros-vacio`; salidas de la cuenta como `menu-opcion`. `config.js`: `PRECISION_BUENA_M` y
`PRECISION_ACEPTABLE_M`. `mapa.js`: `nivelPrecision()`, `mostrarPrecision()` y `dibujarMargen()`
(círculo Leaflet que se borra con puntos no GPS y al limpiar). `registros.js`: `pintarVacio()` y
`quitarFiltros()`. CSS de barra fija, estado vacío, insignia de precisión y menú de cuenta.
Pruebas: ocho comprobaciones nuevas (tres niveles de precisión y el caso manual, barra fija,
vacío ausente con datos, filtro sin resultados y «Quitar filtros») y la de cerrar sesión
reescrita para el renglón de texto.

**Verificación:** 257 comprobaciones sin errores de consola; 81 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.23.

## Bloque 43 — Formulario revisado en iPhone (22-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.24.

**Origen:** capturas de Liber del formulario en su iPhone 17 (v0.6.22).

**Qué cambió (D98).** `index.html`: botones de programa sobre la lista, botón «Hoy» junto a la
fecha, etiqueta de coordenadas abreviada (el resto para lector de pantalla). `formulario.js`:
`iniciarProgramas()`, `pintarProgramas()`, `enfocar()` (errores y corrección llevan al control
visible), `darEspacioALista()`, clase `con-foto`. CSS: todos los `:hover` pasan a
`@media (hover: hover)`; foco guinda en campos; ficha compacta del punto; fecha con «Hoy»;
zona de foto reducida; `.campo .oculto-visual` sin relleno ni borde. `revisar.py` ignora
controles ocultos a propósito. Pruebas: siete comprobaciones nuevas (botones de programa sin
preselección y con un toque, «Hoy», foco guinda, zona de foto reducida, ficha compacta, lista
de especies sin opción marcada) y la del foco del programa reescrita.

**Verificación:** 264 comprobaciones sin errores de consola; 81 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.24.

## Bloque 44 — Ficha de revisión revisada en iPhone (22-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.25.

**Origen:** capturas de Liber del formulario lleno y de la ficha de revisión (v0.6.24).

**Qué cambió (D99).** `index.html`: «Guardar» en `.dialogo-pie` al final de la ficha; atributos
`spellcheck`, `autocorrect` y `autocapitalize` en los campos de especie. `formulario.js`: filas
de la ficha en el orden del formulario, apartado «Datos del sistema» y `textoOrigenRevision()`
con la insignia de precisión. CSS: `.dialogo-pie` y `.revision-sistema`. Pruebas: cuatro
comprobaciones nuevas (campos de especie sin corrector, Guardar al pie fijo y a todo el ancho,
orden con Folio e Identificador al final, insignia en «Cómo se obtuvo»). Se crea `MEJORAS.md`
con columna de prioridad.

**Verificación:** 268 comprobaciones sin errores de consola; 81 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.25.

## Bloque 45 — Lista de registros, filtros y tablas (22-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.26.

**Origen:** capturas de Liber de Mis registros, menú de la tuerca, detalle y edición (v0.6.25),
más M05, M07, M10 y M11 de la lista de diseño.

**Qué cambió (D100).** `index.html`: botón `#btn-filtros`, `#filtros-activos`, panel
`#panel-filtros`, cajas de Año y Mes con id, «Editar» del detalle en `#detalle-pie`.
`registros.js`: tarjeta con miniatura, clic en tarjeta abre el detalle, `pintarFichas()`,
`plegarFiltros()`, Año/Mes ocultos con el periodo abierto, detalle reordenado con «Datos del
sistema». `formulario.js`: `textoOrigenRevision()` sin consejo para el detalle. `app.js`: la
pestaña Registros se marca al editar. `util.js`: `ordenable()` y `ordenarFilas()`, usados por
`catalogos.js` y `usuarios.js`. CSS: tarjeta, fichas, botón de filtros, panel plegado en
≤700 px, encabezado fijo y ordenable, punto de estado, mismo ancho de vistas. Pruebas: ayudante
`abrir_filtros()` y ocho comprobaciones nuevas.

**M33 (menú de la tuerca lejos de la tuerca):** verificado con captura normal del iPhone; el
menú sale junto a su tuerca. Era efecto de la captura de página completa. Sin falla.

**Verificación:** 276 comprobaciones sin errores de consola; 81 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.26.

## Bloque 46 — Avisos con «Deshacer», vista previa del parte y nombre del PDF (22-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.27.

**Qué cambió (D101, D102).** `util.js`: `anunciar(mensaje, tipo, op)` con icono, × y
«Deshacer». `registros.js`: deshacer eliminar (`restaurar()`) y reiniciar filtros
(`volverAFiltro()`). `formulario.js`: deshacer quitar foto. `catalogos.js` y `usuarios.js`:
deshacer activar/desactivar. `index.html`: botón del cierre al pie como «Ver vista previa»;
ventana `#dlg-previa`. `reportes.js`: `htmlPrevia()`, botones Generar PDF y Corregir,
`nombreArchivo()`. CSS: aviso arriba con fondo oscuro y colores propios de contraste; hoja de
vista previa. Pruebas: nueve comprobaciones nuevas (aviso arriba con × y Deshacer, Deshacer de
eliminar y de reiniciar filtros con bitácora, vista previa con apartados y sin los vacíos,
Corregir vuelve al cierre, nombre del archivo).

**Verificación:** 285 comprobaciones sin errores de consola; 81 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.27.

## Bloque 47 — Parte del día: PDF más claro y ligero, cierre más ágil (22-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.28.

**Origen:** PDF real y capturas de Reportes enviados por Liber (v0.6.26).

**Qué cambió (D103).** `reportes.js`: `gruposPersonal()` para el PDF y la vista previa;
Total y encabezado de Ejemplares a la derecha; `compress: true` y `logoJPEG()`; botón «Ahora».
`index.html`: logística del cierre reacomodada con `#btn-hora-ahora`. CSS: `campo-doble-fijo`,
cabo a todo el ancho en Reportes en teléfono, cifras y listas de la vista previa. Pruebas: seis
comprobaciones nuevas (fila Modelo/Placa, «Ahora», orden del personal, Total a la derecha,
peso del PDF menor a 150 KB) y dos ajustadas.

**Verificación:** 290 comprobaciones sin errores de consola; 81 de auditoría; presentación sin
desbordes en ocho combinaciones; PDF de prueba de 60 KB. Marca de versión 0.6.28.

## Bloque 48 — Registros sin filtro de inicio, «reporte» en vez de «parte» y Reportes simplificado (23-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.29.

**Qué cambió (D104).** `registros.js`: inicio y reinicio en Todos; un solo atajo marcado.
`index.html`: panel de filtros abierto de inicio; `data-vacio` en fecha de plantación, Desde,
Hasta y hora de finalización; «parte» → «reporte»; se retira el bloque del dispositivo de
Reportes; «Guardar respaldo» en el menú de la cuenta. `app.js`: `iniciarVacios()`.
`conexion.js`: sin el botón de ayuda de Reportes; respaldo cierra el menú. `reportes.js`,
`espejo.js`, `almacen.js`: textos. CSS: texto guía de campos vacíos; se quita el contorno de
«Un periodo» abierto. Pruebas: siete comprobaciones nuevas y las de inicio en Hoy, bloque del
dispositivo y respaldo reescritas.

**Verificación:** 294 comprobaciones sin errores de consola; 81 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.29.

## Bloque 49 — Catálogos y Usuarios en teléfono (23-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.30.

**Origen:** revisión M24 hecha con capturas propias en tamaño iPhone (perfil de administración)
y petición de Liber sobre la ficha «Hoy» repetida.

**Qué cambió (D105).** `catalogos.js` y `usuarios.js`: clases `c-titulo`, `c-sub`,
`c-movil-oculta`, `c-acciones` y celda `c-resumen`; clic en la tarjeta abre la edición;
contadores `#cat-cuenta` y `#usr-cuenta`. `index.html`: notas de una línea, `tabla-tarjetas`,
Guardar al pie en las dos ventanas. `registros.js`: fichas visibles sólo con el panel plegado.
CSS: tarjeta compacta en ≤480 px, contador, fichas condicionadas. Pruebas: cuatro
comprobaciones nuevas (contador de especies, tarjeta abre edición con Guardar al pie, tarjeta de
usuario compacta con contador, ficha «Hoy» sólo plegado) y una ajustada.

**Verificación:** 298 comprobaciones sin errores de consola; 81 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.30.

## Bloque 50 — Modo sol (alto contraste) (23-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.31.

**Qué cambió (D106).** `index.html`: interruptor `#btn-contraste` (role=switch) en el menú de la
cuenta. `config.js`: `CLAVE_CONTRASTE`. `app.js`: `iniciarContraste()`. CSS: variables
redefinidas en `:root[data-contraste="alto"]`, trazos y pesos del modo, `--texto-guia` para
placeholder y campos vacíos, interruptor. Pruebas: tres comprobaciones nuevas (interruptor
apagado de inicio, activar pone texto negro y guarda la preferencia, se apaga) y el puntero se
retira tras usar el menú para no alterar la prueba de énfasis.

**Verificación:** 301 comprobaciones sin errores de consola; 81 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.31.

## Bloque 51 — Navegación abajo, estado de cuentas y forma de crecimiento (23-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.32.

**Qué cambió (D107).** CSS: barra de secciones fija abajo en ≤700 px con `--alto-nav`, barra de
guardar encima, `body` con relleno inferior; `campos-grises` extiende el estilo de los filtros
al cierre; `chips-multi`; leyenda y fieldset sin margen. `index.html`: `#usr-estado`,
`#cat-forma-botones` con el campo `#cat-forma` oculto, `campos-grises` en el cierre.
`catalogos.js`: `FORMAS`, `pintarFormas()`, `alternarForma()`. `usuarios.js`: filtro por estado.
Pruebas: siete comprobaciones nuevas.

**Verificación:** 308 comprobaciones sin errores de consola; 81 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.32.

## Bloque 52 — Crédito del mapa y autollenado de Safari (23-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.33.

**Qué cambió (D108).** `mapa.js`: prefijo sin bandera y crédito que se despliega al tocarlo.
`app.js`: `campoClave()` retira y devuelve el campo de contraseña; `sinAutollenado()`. CSS:
crédito en un renglón en ≤700 px. Pruebas: tres comprobaciones nuevas y la de atribución lee el
texto completo.

**Verificación:** 311 comprobaciones sin errores de consola; 81 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.33.

## Bloque 53 — Equilibrio en computadora (23-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.34.

**Qué cambió (D109).** `index.html`: envolturas `.registrar-columnas` y `.registrar-ubicacion`
en Nuevo registro. CSS: rejilla de dos columnas, mapa más alto y Reportes centrado en ≥1024 px.
`revisar.py` admite mapa de hasta 530 px en computadora. Pruebas: dos comprobaciones nuevas
(columnas en Nuevo registro, Reportes centrado).

**Verificación:** 313 comprobaciones sin errores de consola; 81 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.34.

## Bloque 54 — Nomenclatura del folio: `AAA-000-00000` (23-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.35.

**De dónde viene.** Decisión del SIA acordada con Liber: el folio pierde el prefijo de sistema y
el año, redundantes con la base (el origen y el ejercicio ya son campos). La entrada del bloque 23
se conserva como historia; la redacción vigente está en D67 y en las R5–R6 ampliadas de D68.

**Qué cambió.** `js/folio.js`: `PATRON` `/^[A-Z]{3}-\d{3}-\d{5}$/`, `LARGO` 13, `TECHO` 99 999;
`armar(uga, consecutivo)` sin año y con rechazo de consecutivos fuera de 1–99 999; cabecera
reescrita. `esquema.json`: `folio` pasa de char(22) a char(13), dominio nuevo con UNIQUE,
regla y S-02 con la secuencia perpetua y monotónica, S-03 con UNIQUE en `plantaciones.folio`.
`DICCIONARIO-DATOS.md` regenerado. `MAPEO-CAMPOS.md` y `README.md` con la nomenclatura nueva.
`DECISIONES.md`: D67 reescrita con constancia de sustitución, R5–R6 de D68 ampliadas con la
condición dura y la regla de desbordamiento, ejemplo del pendiente de las claves UGA corregido.
`auditoria.py`: tres comprobaciones nuevas (esquema en 13 caracteres y único, patrón del código,
ningún rastro del formato anterior fuera de la bitácora). Pruebas: la del folio reescrita y dos
nuevas (el formato anterior ya no valida; consecutivo fuera de rango se rechaza).

**Lo que no cambia.** Especie fuera del folio; asignación única en el servidor e inmutable (R7);
UUID como clave de idempotencia (R4); `EXT-000` fuera de la malla; el folio identifica al
ejemplar (R10); baja lógica (R9); campos congelados (R8); en Etapa 1 folio nulo y PROVISIONAL
en pantalla y PDF; emisión en Fase 2 condicionada a las capas definitivas del SIA.

**Verificación:** 315 comprobaciones sin errores de consola; 84 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.35.

## Bloque 55 — Folio simulado con datos de prueba (23-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.36.

**Qué cambió (D110).** `js/folio.js`: `simulado()`, `leerSecuencias()`, `siguiente()`,
`emitirPendientes()` y `textoLargo()`. `config.js`: `CLAVE_SECUENCIAS_PRUEBA`. Emisión al guardar
(`formulario.js`, que además muestra el folio en «Registro guardado»), al entrar (`app.js`) y al
volver la señal (`conexion.js`). `registros.js`: el detalle escribe «(simulado)» y el historial
escribe las acciones sin guion bajo. `reportes.js`: aviso de folios simulados en vista previa y
PDF. `esquema.json`: acción de bitácora `FOLIO_ASIGNADO`; diccionario regenerado. Pruebas: la de
R8 comprueba el nacimiento en nulo con `registroPrevisto()` y cuatro nuevas (asignación y
congelamiento, bitácora y unicidad desde la secuencia, texto «(simulado)», sin conexión no se
emite).

**Verificación:** 319 comprobaciones sin errores de consola; 84 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.36.

## Bloque 56 — Envío al servidor simulado con datos de prueba (23-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.37.

**Qué cambió (D111).** Nuevo `js/envio.js`: cola, estados, envío con demora y corte, franja de
atraso, guía con la cola, «Simular sin señal», reintento por minuto y al volver a la app.
`config.js`: `CLAVE_ENVIOS_PRUEBA`, `CLAVE_SIN_SENAL_PRUEBA`, `DEMORA_ENVIO_PRUEBA_MS`,
`REINTENTO_ENVIO_MS`, `HORA_CIERRE_JORNADA`. `conexion.js`: `enLinea()` obedece a «Simular sin
señal»; pastilla con «por enviar», «Al día», «Enviando…» y atraso en rojo. `formulario.js`:
«Registro guardado» dice «Enviando…» y luego enviado con hora o por enviar; la edición vuelve a
la cola. `registros.js`: marca «Por enviar», fila «Envío» en el detalle y corrección de la lista
en su lugar tras un envío (repintar cerraba el menú de la tuerca). `app.js`: envío al entrar.
`index.html`: franja, cola en la guía, interruptor en el menú. Estilos de pastilla, franja y
marca. Pruebas: se actualizan las de la pastilla y el aviso de guardado (D83) y se agregan 16
de D111 (envío al guardar, atraso con fecha, «Enviar ahora» sin señal, envío solo al volver la
señal, marca y folio en la tarjeta, detalle, reenvío de cambios, interruptor y corte a medio envío).

**Verificación:** 335 comprobaciones sin errores de consola; 84 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.37.

## Bloque 57 — Jornadas y el atajo «Un día» (23-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.38.

**Qué cambió (D112, D113).** Nuevo `js/jornadas.js`: agrupación por fecha y cabo con partición
por sitio, avisos (duplicado, lejos, precisión), mapa Leaflet con pines numerados, conciliación
guardada en el cierre, «Está bien», regreso a la jornada tras ver, editar o eliminar. `index.html`:
pestaña y vista «Jornadas», chip «Un día» en Registros. `config.js`: `JORNADA` (3, 150, 500 m).
`reportes.js`: un cabo guarda el cierre con su id; la conciliación sale en la vista previa y el
PDF; el cierre conserva `arboles_sembrados` y `puntos_revisados`. `registros.js`: «Un día»,
eliminar/restaurar refrescan Jornadas. `formulario.js` y `app.js`: la edición vuelve a Jornadas.
`iconos.js`: icono de mapa. `esquema.json`: dos campos en cierres; diccionario y MAPEO al día.
Pruebas: 30 nuevas (sección, barra inferior, atajos, tarjeta, mapa y lista numerados, avisos,
conciliación y su guardado, selección cruzada, eliminar duplicado, «Está bien», ver/editar y
regreso, reporte con conciliación, «Un día» en ambas vistas, llave del cierre); `revisar.py`
revisa Jornadas con una abierta.

**Verificación:** 366 comprobaciones sin errores de consola; 84 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.38.

## Bloque 58 — Vocabulario, iconos del menú y orden de secciones (23-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.39.

**Qué cambió (D114).** «Sembrados» → «plantados» en `index.html`, `jornadas.js`, `reportes.js`,
`espejo.js`, `esquema.json` (campo `arboles_plantados`), MAPEO y MEJORAS; diccionario regenerado.
`iconos.js`: `sol` y `salir`; `app.js` pone icono a las cinco opciones del menú de la cuenta.
`index.html`: pestañas en el orden Nuevo registro, Jornadas, Registros, Reportes. Pruebas: orden
de las pestañas e iconos del menú; auditoría: el término «sembrar» no aparece en pantalla,
reportes ni esquema (85 comprobaciones).

**Verificación:** 368 comprobaciones sin errores de consola; 85 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.39.

## Bloque 59 — Croquis en el reporte y revisión de Jornadas (23-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.40.

**Qué cambió (D115, D116).** Nuevo `js/croquis.js` (Web Mercator, mosaicos con CORS y tiempo
límite, fondo liso de respaldo, puntos numerados, escala, norte, caché). `reportes.js`: apartado
«Croquis de la jornada» en vista previa (se llena cuando la imagen está) y PDF. `jornadas.js`:
zoom hasta 22, acciones con icono y color, subtítulo sin fecha repetida. `index.html`/`app.js`:
`.btn-cancelar` con tache en «Cancelar» y «Cancelar edición»; `autocomplete="off"` en el conteo.
`config.js`: `ZOOM_JORNADA`. Pruebas: croquis en vista previa y PDF (peso), encuadre, iconos de
las acciones, «Cancelar» en rojo.

**Verificación:** 374 comprobaciones sin errores de consola; 85 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.40.

## Bloque 60 — La jornada es la unidad: varias en un día y un reporte por jornada (23-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.41.

**Qué cambió (D117).** `jornadas.js`: reparto secuencial por cercanía con correcciones a mano
(`corte()`), `jornadasDe(fecha, cabo)`, conciliación por jornada, tarjeta «Jornada 2 de 3».
`reportes.js`: `claveCierre(fecha, cabo, n)`, `cierreDeJornada()` con tres caminos, selector
«Jornada», `abrir()` con la jornada, «Jornada 2 de 3» en vista previa y PDF, `_J2` en el nombre
del archivo, sin «Todos los cabos». `formulario.js`: `corte_jornada` nace nulo. `index.html`:
selector y textos «Reporte de la jornada». `esquema.json`: `corte_jornada` en plantaciones;
`jornada_n` y `primer_registro_id` en cierres; MAPEO y diccionario al día. Pruebas: 14 nuevas
(tres sitios → tres jornadas, conciliación propia, llave del cierre, unir y deshacer, separar a
mano y su rastro, selector en Reportes, cierre y vista previa de la jornada 2, nombre `_J2`,
tarjeta con el sitio del cierre); se adaptan las del cierre y el coordinador.

**Verificación:** 388 comprobaciones sin errores de consola; 85 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.41.

## Bloque 61 — Galería de fotografías y cierre sin «Actividades» (23-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.42.

**Qué cambió (D118).** Nuevo `js/galeria.js` (filtros, rejilla, foto grande, descarga, ZIP en modo
almacenar con CRC-32). `permisos.js`: `galeria`. `app.js`: sección, pestaña y candado. `iconos.js`:
`descargar`. `index.html`: vista, diálogo de foto, pestaña «Fotografías»; sale «Actividades
realizadas». `reportes.js`: CAMPOS sin `actividades`, ni en vista previa ni en PDF. `esquema.json`,
MAPEO y diccionario al día. Estilos de rejilla y foto grande. Pruebas: 8 nuevas (galería del
coordinador, cuenta y peso, foto grande con datos, descarga con nombre legible, «Ver registro»,
ZIP válido con JPEG, el cabo sin galería, cierre sin «Actividades»); `revisar.py` revisa la galería.

**Verificación:** 396 comprobaciones sin errores de consola; 85 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.42.

## Bloque 62 — La jornada se declara antes de registrar (23-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.43.

**Qué cambió (D119).** Nuevo `js/jornada-activa.js` (inicio, franja, cambiar, cerrar, reabrir,
aviso de otro día, salvaguarda de distancia). `almacen.js`: base versión 2 con tabla `jornadas`,
sin `cierres`. `config.js`: sello de datos nuevo (arranque en blanco). `formulario.js`: fecha
heredada y oculta, `jornada_id`, comprobación de distancia, fila «Jornada» en la revisión.
`jornadas.js`: lee la tabla, «Mover a otra jornada», «Cerrar/Reabrir» en la revisión,
comentarios. `reportes.js`: jornadas por nombre, cierre en la jornada, «Jornada:» y «Comentarios
de la jornada» en vista previa y PDF, sin «Sitio». `registros.js` y `galeria.js`: fila «Jornada».
`espejo.js`, `esquema.json`, MAPEO y diccionario al día. `index.html`: panel «Iniciar jornada»,
franja, diálogos de cambiar y mover. Pruebas: 12 nuevas o reescritas (inicio con validación,
franja, fecha heredada, tres jornadas declaradas, mover con historial, reabrir/cerrar, selector
por nombre, cierre y reporte de la jornada); `revisar.py` inicia una jornada para revisar el
formulario.

**Verificación:** 402 comprobaciones sin errores de consola; 85 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.43.

## Bloque 63 — Inicio de jornada: bloqueo real, «Hoy», ubicación y programa en lista (23-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.44.

**Qué cambió (D120).** `estilos.css`: `[hidden]` con `!important`; bloque duplicado del envío
retirado. `jornada-activa.js`: `exigir()`, «Hoy», fecha vacía al abrir, campo `ubicacion`, franja
con ubicación. `formulario.js`: ubicación y envío exigen jornada; `MAX_BOTONES_PROGRAMA` en 0
(lista desplegable). `reportes.js`: ubicación junto al nombre en vista previa y PDF. `index.html`:
«Hoy», texto guía y campo de ubicación. `espejo.js`, `esquema.json`, MAPEO y diccionario al día.
Pruebas: fecha vacía y «Hoy», ubicación guardada y en la franja, bloqueo del formulario sin
jornada (incluida la regla de computadora), programa en lista.

**Verificación:** 404 comprobaciones sin errores de consola; 85 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.44.

## Bloque 64 — Colores de la revisión de jornada (23-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.45.

**Qué cambió (D121).** `jornadas.js`: botones de contorno por significado, iconos del pie,
«Cerrar/Reabrir» en guinda/dorado, corrección de la llamada a iconos. `jornada-activa.js`:
«Cerrar jornada» con candado en guinda. `app.js`: `confirmar()` pinta en guinda con candado.
`index.html`: texto guía «Cantidad». `estilos.css`: `.btn-exito-linea`, `.btn-peligro-linea`,
acciones del punto en segundo renglón en teléfono. Pruebas: clases y colores de los botones.

**Verificación:** 404 comprobaciones sin errores de consola; 85 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.45.

## Bloque 65 — Ubicación de la jornada y ficha de revisión (23-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.46.

**Qué cambió (D122, D123).** `index.html`: botón «Detectar ubicación de la jornada», aviso y
datos de lectura Alcaldía/Colonia antes del campo de ubicación. `jornada-activa.js`:
`detectarUbicacion()`, `pintarDetectar()`, `lugarDe(j)`; la jornada guarda punto, precisión,
alcaldía y colonia; «Cambiar de jornada». `jornadas.js`, `reportes.js`: alcaldía y colonia de la
jornada en la lista, el detalle y el reporte. `referencias.js`: `especieDe` devuelve
`distribucion`. `formulario.js`: Folio bajo la Fotografía; distribución en la fila Especie.
`esquema.json`, `espejo.js`, `auditoria.py`: siete campos nuevos de jornadas; diccionario
regenerado. `estilos.css`: aviso de detección y línea de distribución. Pruebas: orden del botón,
detección con alcaldía y colonia, campo de texto intacto, campos nulos sin detección, ficha.

**Verificación:** 411 comprobaciones sin errores de consola; 85 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.46.

## Bloque 66 — Sistema de botones (23-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.47.

**Qué cambió (D124, D125).** `estilos.css`: tokens `--acento`, `--acento-oscuro`, `--acento-suave`,
`--editar-borde`, `--neutro-borde`, `--neutro-fondo`, `--radio-pildora`; nuevos valores de verde,
rojo y ámbar; `btn-primario` pizarra, `btn-secundario` gris, `btn-editar` ámbar claro,
`btn-texto` sin subrayado, `.volver` con chevron, `.dialogo-cerrar` en círculo, tuerca con borde,
chips píldora con activo relleno, pestaña activa en acento, `.menu-editar`; franja de jornada con
acciones a todo lo ancho en teléfono. `index.html`: clases de «Enviar ahora», «Quitar foto»,
«Aplicar», «Mostrar más», «Corregir datos de cierre», «Hoy»/«Ahora» compactos, «Cerrar sesión»
en rojo. `app.js`: iconos de once botones fijos; Guardar con disco. `formulario.js`: «Editar» de
la ficha con lápiz. `iconos.js`: `menu-editar`. `catalogos.js`, `usuarios.js`: icono en
Desactivar/Activar. `jornadas.js`: el filtro se ajusta a la jornada que se cierra. Pruebas:
colores nuevos, D124 (acento, radio, píldoras, apoyo, volver) y D125.

**Verificación:** 413 comprobaciones sin errores de consola; 85 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.47.

## Bloque 67 — Folio previsto en la ficha de revisión (23-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.48.

**Qué cambió (D126).** `folio.js`: `previsto(registro)`. `formulario.js`: `revisar()` asíncrono;
filas Fotografía, Folio (previsto o PROVISIONAL), Cabo; sin bloque «Datos del sistema». Pruebas:
el identificador se lee del estado, folio previsto con patrón y sin gastar secuencia, orden final.

**Verificación:** 411 comprobaciones sin errores de consola; 85 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.48.

## Bloque 68 — Aviso «Registro guardado» (23-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.49.

**Qué cambió (D127).** `index.html`: el aviso lleva especie, lista de datos y línea de envío.
`formulario.js`: `pintarDatosGuardado()`; `enviarTrasGuardar` actualiza `#dlg-guardado-folio` y
pinta el envío con icono. `estilos.css`: `.guardado-especie`, `.guardado-datos`,
`.guardado-envio`. Pruebas: orden de datos, sin identificador, insignia de precisión, folio.

**Verificación:** 412 comprobaciones sin errores de consola; 85 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.49.

## Bloque 69 — Fichas y filtros de Jornadas (23-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.50.

**Qué cambió (D128).** `index.html`: atajos Todas/Hoy/Un día/Un periodo, Desde/Hasta + Aplicar,
acordeón «Más filtros» con año, mes y cabo. `jornadas.js`: filtro con dia/desde/hasta/anio/mes/
cabo, `cumpleFiltro`, `llenarAnios/llenarMeses`, `cuando()`, `lugarDe()`, ficha nueva,
`miniatura(j, avisos)` con tono por aviso, total con árboles; D125 ajusta también el rango.
`estilos.css`: ficha (`.jornada-cab`, `.jornada-estatus`, `.jornada-cifras`…), `.chips-cuatro`,
`.acordeon-filtros`; chip activo oscuro bajo el cursor. Pruebas: orden de atajos, acordeón, orden y
contenido de la ficha, colores de estado, rango, año y mes.

**Verificación:** 420 comprobaciones sin errores de consola; 85 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.50.

## Bloque 70 — «Más filtros» en Registros (23-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.51.

**Qué cambió (D129).** `index.html`: atajos Todos/Hoy/Un día/Un periodo y acordeón con año, mes y
cabo en Registros. `registros.js`: `sincronizarControles` pinta el resumen del acordeón y lo
esconde cuando no aplica. Pruebas: orden de atajos, acordeón, cabo dentro del acordeón.

**Verificación:** 421 comprobaciones sin errores de consola; 85 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.51.

## Bloque 71 — Guardar en un toque (23-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.52.

**Qué cambió (D130).** `index.html`: Programa en «Iniciar jornada», franja `#franja-guardado`,
`#especies-recientes`, `#revision-avisos`; sin `dlg-guardado`. `formulario.js`:
`enviarFormulario()`, `avisos()`, `revisar(avisos)`, `mostrarGuardado` como franja,
`enviarTrasGuardar` sobre la franja, `pintarEspeciesRecientes()`, `heredarPrograma()`;
`guardar` sin la pregunta de distancia. `jornada-activa.js`: `llenarProgramas()`, programa en la
jornada y en la franja; `preparar` hereda programa y pinta especies; `confirmarDistancia`
retirado. `app.js`: comprobación de `franja-guardado`. `estilos.css`: franja, avisos, chips
recientes. `esquema.json`, `espejo.js`, `auditoria.py`, `MAPEO-CAMPOS.md`, diccionario:
`jornadas.programa_id`. Pruebas: programa obligatorio en la jornada y heredado; ficha sólo con
aviso (precisión ±40 m); franja de guardado con envío y folio; especies recientes; ayudantes
`iniciar_jornada` y `registrar` al flujo nuevo.

**Verificación:** 422 comprobaciones sin errores de consola; 85 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.52.

## Bloque 72 — Meta de la jornada, panel de jornada y reportes cerrados (23-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.53.

**Qué cambió (D131).** `index.html`: campo «Árboles que se van a plantar»; panel de jornada con
rótulo y la franja de guardado dentro; título «Nuevo árbol»; conciliación con cifras y sin campo.
`jornada-activa.js`: meta obligatoria; franja con «n de meta»; rótulo; título del formulario.
`jornadas.js`: `metaDe()`, `estado()` con meta y estatus, cinco cifras, candado abierto,
conciliación sin campo (en curso/falta/sobra), «Reporte de la jornada» sólo cerrada; se retira
`guardarConteo`. `reportes.js`: botón deshabilitado y nota con la jornada abierta; texto de la
meta. `iconos.js`: `candadoAbierto`. `estilos.css`: panel, rótulo, título, seis columnas de
cifras, conciliación. `esquema.json`, `espejo.js`, `auditoria.py`, `MAPEO-CAMPOS.md`, diccionario:
`meta_arboles` en lugar de `arboles_plantados`. Pruebas: meta obligatoria y en la franja, panel y
título, conciliación con meta, cifras y candados, reporte bloqueado con jornada abierta.

**Verificación:** 425 comprobaciones sin errores de consola; 85 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.53.

## Bloque 73 — Editar y eliminar jornada; programa heredado sin preguntar (24-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.54.

**Qué cambió (D132).** `index.html`: acciones de la ficha (estado, editar, eliminar) y
`dlg-editar-jornada`. `jornadas.js`: `abrirEditar`, `guardarEdicion` (herencia de fecha a los
árboles), `eliminarJornada`, permisos con `puedeEditar`. `formulario.js`: `heredarPrograma` oculta
`#caja-programa`; al editar se muestra. `estilos.css`: `.jornada-acciones-cab`. Pruebas: edición
con validación y herencia de fecha, eliminación de jornada vacía, campo de programa oculto;
ayudante `registrar` fija el programa en el dato; la prueba de eliminar elige un registro sin foto.

**Verificación:** 434 comprobaciones sin errores de consola; 85 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.54.

## Bloque 74 — Salvaguardas de campo (24-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.55.

**Qué cambió (D133).** `app.js`: confirmación al salir con un árbol a medias. `formulario.js`:
`aMedias()`, confirmación de jornada de otro día antes de guardar. `jornada-activa.js`:
`textoCierre()` con pendientes y meta, aviso con acción al entrar, `confirmarOtroDia()`, `reabrir`
sólo activa si es propia. `jornadas.js`: cerrar/reabrir para quien alcanza la jornada, mismo texto
de cierre. `estilos.css`: el aviso flotante envuelve su acción. Pruebas: texto de cierre, confirmar
en jornada de otro día, salir con árbol a medias, coordinador cierra/reabre; ayudante `registrar`
atiende la confirmación y devuelve el id guardado.

**Verificación:** 443 comprobaciones sin errores de consola; 85 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.55.

## Bloque 75 — Reportes por jornada cerrada y jornada en la tarjeta (24-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.56.

**Qué cambió (D134).** `index.html`: Reportes con atajos, cabo y `#pdf-lista`; sin día/selector/
botón únicos. `reportes.js`: `filtro`, `aplicarAtajo`, `pintarLista`, `preparar` con el pedido
directo al cierre; `reporte_en` al aceptar. `jornadas.js`: `irAlReporte` sin fecha. `registros.js`:
nombre de la jornada en la tarjeta. `app.js`: sin `btn-pdf`. `estilos.css`: `.reporte-ficha`,
`.registro-jornada`. `esquema.json`, `espejo.js`, `auditoria.py`, `MAPEO-CAMPOS.md`, diccionario:
`reporte_en`. Pruebas: lista de cerradas, atajos, un día, ficha con «Volver a generar», llegada
directa desde Jornadas, filtro por cabo; ayudante `reporte_de`.

**Verificación:** 448 comprobaciones sin errores de consola; 85 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.56.

## Bloque 76 — Fotografías por jornada y saltos del PDF (24-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.57.

**Qué cambió (D135).** `index.html`: lista «Jornada» en la galería y atajos en orden común.
`galeria.js`: `filtro.jornada`, `llenarJornadas`, pie con la jornada, ZIP con nombre y fecha.
`reportes.js`: regla de salto de página ajustada al pie. `estilos.css`: `.galeria-jornada`.
Pruebas: orden de atajos, lista de jornadas, filtro y ZIP por jornada, limpieza al cambiar de día.

**Verificación:** 453 comprobaciones sin errores de consola; 85 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.57.

## Bloque 77 — Notificaciones y espera (24-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.58.

**Qué cambió (D136).** `util.js`: `anunciar()` con tono «aviso», duración por largo del texto y
pausa con el puntero encima. `estilos.css`: `--aviso-aviso` y su filete e icono. Tono «aviso» en
`app.js`, `envio.js`, `jornada-activa.js` y `jornadas.js` (cinco mensajes informativos).
`formulario.js`: «Guardando…», aria-busy y candado contra doble toque en `enviarFormulario()` y
`guardar()`. `envio.js`: `conBoton()` para «Enviando…». `galeria.js`: «Armando…» y un cuadro
cedido antes del ZIP. `reportes.js`: «Generando reporte…» con aria-busy en la vista principal.
Pruebas: tonos, duración corta y larga, pausa con el puntero, doble toque (un solo árbol),
aria-busy del PDF, del ZIP y de «Enviar ahora».

**Verificación:** 471 comprobaciones sin errores de consola; 85 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.58.

## Bloque 78 — Logotipo con el SIA (24-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.59.

**Qué cambió (D137).** Logotipo nuevo armado con piezas oficiales: el de Reforestación Urbana
(`assets/fuentes/logo-reforestacion-urbana/ru_color.png`) y el bloque del SIA (emblema y sigla) del
logotipo institucional `SIA_LOGO-07.png` (Drive del SIA), a la misma escala (escudo CDMX de igual
ancho), con la sigla alineada a «Secretaría del» y los filetes del original. Fuente en alta:
`assets/fuentes/logo-reforestacion-urbana/logo_sedema_sia_ru_color.png` (2963 × 263). Web:
`assets/encabezado-ru-sia.png` (1762 × 144, encabezado y PDF) y `assets/encabezado-ru-sia-movil.png`
(1114 × 228, SIA · Reforestación Urbana). `index.html`: rutas, texto alternativo y corte del
`<picture>` de 480 a 767 px (entre 481 y 767 px el completo quedaba de 17 a 27 px de alto).
`reportes.js`: el logotipo del PDF se fija por su alto (9.3 mm, el que tenía) y no por su ancho;
pasa de 90 a 114 mm de ancho. Los PNG anteriores, a `_to_delete/`.

**Verificación:** 471 comprobaciones sin errores de consola (en una corrida previa falló «aria-busy
se quita al terminar», que espera fija 1.5 s; falla igual con la 0.6.58 en el mismo equipo: es de
tiempo, no de este bloque). 85 de auditoría; presentación sin desbordes en ocho
combinaciones. Alto del logotipo medido: 24 px a 360, 30 px a 390, 40 px de 481 en adelante. PDF
revisado a la vista. Marca de versión 0.6.59.

## Bloque 79 — Pasos de la jornada (24-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.60.

**Qué cambió (D138).** `jornadas.js`: `PASOS`, `pasos()`, `htmlPasos()`, `siguiente()`,
`avisarCierre()`, `pintarPasos()`, `enfocarSiguiente()`, `irAPendiente()`, `cambiarEstado()`; el
aviso de «Está bien» dice qué sigue. `jornada-activa.js`: tira en el panel, «Meta cumplida…
Siguiente: cerrar», `pintarBotonIniciar()` y aviso al llegar a la ficha tras cerrar. `reportes.js`:
cierre del ciclo en el aviso del PDF y repintado de la lista. `index.html`: `#franja-pasos`,
`#franja-siguiente`, `#jornada-pasos`, `#jornada-siguiente`, `#btn-jornada-siguiente`.
`estilos.css`: `.pasos`, `.paso`, `.pasos-siguiente`, orden de la barra y mapas aislados.
Pruebas: botón con fecha de otro día, tira en cada paso, barra y foco tras cerrar, reabrir con
meta cumplida, duplicado a propósito para «Revisar puntos», ciclo completo hasta «Jornada
completa», mapa sin tapar la barra. La prueba de aria-busy del PDF ya no espera 1.5 s fijos: espera a
que termine (hasta 8 s), lo que resuelve la falla intermitente anotada en el Bloque 78.
Se trabajó en paralelo al Bloque 78 (logotipo con el SIA, otra sesión): nació como «78» y se
renumeró a 79 / D138 / 0.6.60, fusionado a tres vías sobre el 78 sin tocar sus cambios.

**Verificación:** 500 comprobaciones sin errores de consola; 85 de auditoría; presentación sin
desbordes en ocho combinaciones. Marca de versión 0.6.60.

## Bloque 80 — Confirmaciones (24-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.61.

**Qué cambió (D139).** `index.html`: `#dlg-confirmar` con título, pregunta, encabezado y lista de
viñetas, y nota. `app.js`: `confirmar()` acepta la forma estructurada; restablecer y descartar el
árbol la usan. `formulario.js`: `resumenAMedias()`. `jornada-activa.js`: `confirmacionCierre()`
(antes `textoCierre`) y la de otro día. `jornadas.js`: cerrar y eliminar jornada. `registros.js`:
eliminar sin confirmar, con el aviso que nombra el registro. `catalogos.js` y `usuarios.js`:
desactivar sin confirmar; eliminar, estructurado. `estilos.css`: `.confirmar-*`.
Pruebas: estructura y foco del diálogo, pendientes en viñetas, lo que se pierde al descartar,
restablecer con números y «Cancelar» sin efecto, forma corta, eliminar y desactivar sin diálogo
con «Deshacer», y que registros, catálogo y cuentas sólo confirmen al eliminar.

**Verificación:** 510 comprobaciones sin errores de consola; 85 de auditoría;
presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.61.

## Bloque 81 — Campos (24-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.62.

**Qué cambió (D140).** `util.js`: `erroresEnCampos()`, `quitarErrorCampo()`,
`iniciarContadores()`, `pintarContador()`, `refrescarContadores()`. `app.js`: contadores al iniciar
y el error de un campo se quita al corregirlo; el acceso usa la función común. `formulario.js`,
`jornada-activa.js`, `jornadas.js`, `usuarios.js`, `catalogos.js`: la usan en su validación y al
limpiar; «Hoy» y la especie quitan su error. `mapa.js`: tomar la ubicación quita el suyo.
`index.html`: ayudas de meta y ubicación, «Hoy» en Editar jornada y meta y fecha en renglones
propios. `estilos.css`: `.campo-error`, `.ayuda-campo`, `.contador`. A pedido de Liber, el espejo
«Campos que viajan a la base y no se ven en pantalla» de Nuevo registro sale plegado, como los del
detalle y el cierre.
Pruebas: error bajo cada campo con icono y aria-describedby, igual al resumen; se quita al
corregir; ayudas enlazadas; contador oculto, visible y lleno; errores del árbol bajo el botón de
ubicación y la especie; «Hoy» en Editar jornada; errores limpios al reabrir el diálogo.

**Verificación:** 526 comprobaciones sin errores de consola; 85 de auditoría;
presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.62.

## Bloque 82 — Tarjetas, secciones e iconos (24-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.63.

**Qué cambió (D141).** `iconos.js`: `TAMANOS`, `tamano()`, iconos `intercambio` y `reloj`; 56
llamadas pasan de números a chico/medio/grande. `util.js`: `htmlVacio()`. `registros.js`: tarjeta
con `.registro-meta` (fecha y estado) y lugar con icono; `htmlEstado()`; el vacío usa el patrón
común. `reportes.js`: tarjeta con estado, lugar y cifras; `#pdf-vacio` con «Ir a Jornadas».
`jornadas.js`: `iconoTono()`, icono en la etiqueta y en la conciliación, saltos de sección, cuenta
de puntos, vacío con salida y etiquetas cortas de la barra. `galeria.js`: vacío con salida.
`jornada-activa.js`: «Cambiar» con intercambio. `index.html`: subtítulos y `#jornada-saltos`,
`#pdf-vacio`. `estilos.css`: `.etiqueta`, `.registro-meta`, `.saltos`, `.titulo-seccion`, tarjeta
de Reportes en columna, menos aire en botones de barra y hover en acento.
Pruebas: tres tamaños de icono en cinco vistas, subtítulos, barra de saltos (teléfono sí,
computadora no) y su foco, iconos de resultado, botones de la barra en un renglón a 360 px,
anatomía de Registros y Reportes, «Cambiar» con intercambio, vacíos con salida en Jornadas,
Reportes y Fotografías.

**Verificación:** 542 comprobaciones sin errores de consola; 85 de auditoría;
presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.63.

## Bloque 83 — Tablas y accesibilidad (24-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.64.

**Qué cambió (D142).** `formulario.js`: Ctrl/⌘+Enter guarda o confirma la ficha; 1–3 eligen las
especies recientes con el buscador vacío; `data-n` en las recientes. `index.html`: pista de atajos
y `aria-keyshortcuts` en Guardar. `catalogos.js` y `usuarios.js`: cuenta de inactivos.
`estilos.css`: columna ordenada en acento, pista de atajos sólo con puntero fino, modo sol en
etiquetas, cifras, pasos y avisos.
Pruebas: encabezado fijo al desplazar la tabla de especies, columna ordenada en acento, cuentas
con inactivos, modo sol en etiquetas y cifras, «1» elige la reciente sin escribirse, Ctrl+Enter
guarda y confirma la ficha de revisión, números normales con texto en el buscador, «Guardar»
vuelve en seguida con el envío en curso (`formulario.js`: el envío tras guardar ya no se espera).
Cierra el plan de la auditoría UX/UI (bloques 77–83).

**Verificación:** 553 comprobaciones sin errores de consola; 85 de auditoría;
presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.64.

## Bloque 84 — Registrar jornada (24-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.65.

**Qué cambió (D143).** `index.html`: título «Registrar jornada», introducción nueva, sin la línea
de obligatorios, ayuda del nombre, «Capturar coordenadas a mano» en el panel y «Dirección de la
jornada» en el panel y en Editar jornada. `jornada-activa.js`: `aplicarCoordenadas()`, origen del
punto, desplegable abierto si el GPS falla, limpieza al volver al panel y `punto_origen` al guardar.
`esquema.json` (2026-09-24): `jornadas.punto_origen` y reglas de lat/lng/precisión y dirección;
`DICCIONARIO-DATOS.md` regenerado; `MAPEO-CAMPOS.md`, `espejo.js` y `auditoria.py` al día.
Pruebas: título, introducción, ayuda y etiqueta; coordenadas inválidas, fuera de la CDMX y válidas
(con coma decimal); la jornada guarda `manual` sin precisión; GPS guarda `gps`; sin permiso se abre
el desplegable; espejo del cierre con veintiséis campos.

**Verificación:** 563 comprobaciones sin errores de consola; 85 de auditoría;
presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.65.

## Bloque 85 — Revisión de la ficha de la jornada (24-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.66.

**Qué cambió (D144).** `jornadas.js`: concordancia de la conciliación y candado abierto en
«Reabrir jornada». `conexion.js`, `usuarios.js`, `reportes.js`: singulares en el respaldo, el aviso
de cuenta con registros, el croquis y la meta del reporte. `estilos.css`: sin el margen de
`#btn-jornada-estado`.
Pruebas: jornada cerrada con un punto de precisión baja (la de la captura): conciliación en
singular, botones a la misma altura, candado en «Reabrir», meta de 1 árbol en el reporte. La
prueba de «Guardar» deshabilitado al enviar lee el estado en el mismo instante (era intermitente
desde que el guardado ya no espera al envío).

**Verificación:** 567 comprobaciones sin errores de consola; 85 de auditoría;
presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.66.

## Bloque 86 — Sistema de ancho en tableta y computadora (24-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.67.

**Qué cambió (D145).** Revisión de las nueve vistas a 390, 820, 1366 y 1440 px, con capturas de
antes y después. `estilos.css`: nada se centra por su cuenta (panel de jornada, franja y «Nuevo
árbol» arrancan en el borde de la vista); el rótulo «Jornada activa» va solo en su renglón; bloque
nuevo «Sistema de ancho» (601 px en adelante): franja de la jornada en rejilla con botones a la
derecha sin partirse; vistas de formulario y lectura a todo lo ancho con ayudas de 62 caracteres;
en computadora «Registrar jornada» en dos columnas, ficha de la jornada con mapa fijo a la
izquierda y lista a la derecha, pasos y botones en un renglón, barra del pie en un renglón,
tarjetas de dos en dos en Jornadas, Registros y Reportes, entrada con tarjetas lado a lado,
miniaturas de Fotografías algo mayores y «Guardar» a lo ancho de su columna. Se quita el centrado
de Reportes (D109) y la pista de atajos con los números de las recientes. `index.html`: columnas
`ini-col-lugar`/`ini-col-plan` en el formulario de la jornada y `ficha-cuerpo` con
`ficha-col-mapa`/`ficha-col-lista` en la ficha (en teléfono no se notan); sin `.atajo-pista`.
`formulario.js`: sin el atajo 1-2-3 ni `data-n`; Ctrl+Enter se queda. `jornadas.js`: el encuadre del
mapa de la ficha deja margen bajo los botones de acercar.
Pruebas: ficha en una columna en teléfono y en dos en computadora (mapa fijo, pasos y botones en un
renglón, barra en un renglón); mismo borde izquierdo en Jornadas, Registros y Reportes; listas de
dos columnas a todo lo ancho en computadora y de una en teléfono; panel de la jornada activa a 820
y 1280 px (rótulo solo, «Cerrar jornada» en una línea a la derecha, panel, título y formulario en
el mismo borde); «Guardar» a lo ancho; «Registrar jornada» en dos columnas en computadora y en una
en teléfono; ningún punto bajo los botones de acercar; sin pista ni atajo numérico. La prueba de
Reportes centrado (D109) pasa a comprobar que arranca en el borde, como las demás.

**Verificación:** 579 comprobaciones sin errores de consola; 85 de auditoría;
presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.67.

## Bloque 87 — Los pasos de la jornada, como indicador de avance (24-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.68.

**Qué cambió (D146).** `jornadas.js`: `htmlPasos()` arma cada paso con su círculo (`.paso-marca`,
con palomita si está hecho) y su nombre (`.paso-texto`); el número sale de un contador de la hoja
de estilos. `estilos.css`: fuera las píldoras; círculos, tramos entre pasos, nombre debajo, estados
hecho/actual/pendiente, tamaños del panel y de la ficha, tope de 30rem y modo sol.
Pruebas: con un estado fijo (dos hechos, «Revisar» actual) se comprueba que son círculos en un
renglón con el nombre debajo y sin borde de píldora; el actual en acento, los hechos con palomita,
el pendiente con su número; tramos verdes después de un paso hecho y gris después del actual; el
lector de pantalla no oye los números.

**Verificación:** 583 comprobaciones sin errores de consola; 85 de auditoría;
presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.68.

## Bloque 88 — «Hoy» con el año en dos cifras y «Regenerar reporte» (24-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.69.

**Qué cambió (D147, D148).** `util.js`: `pintarChipHoy(el)` pinta el atajo con la fecha corta
(«24-SEP-26») y la coma oculta para el lector de pantalla. `registros.js`, `jornadas.js`,
`reportes.js` y `galeria.js` lo usan en lugar de repetir el mismo HTML cuatro veces. `estilos.css`:
la fecha del atajo no se parte y la fila de cuatro atajos lleva menos relleno lateral.
`reportes.js`: «Volver a generar» pasa a «Regenerar reporte». `iconos.js`: icono `regenerar` (flecha
en círculo), que reemplaza al lápiz en Reportes y en «Regenerar PDF» de la ficha (`jornadas.js`).
Pruebas: el atajo de Registros dice «Hoy, 24-SEP-26»; en Registros, Jornadas y Reportes la fecha
cabe en un renglón a 390 px; `formatearFecha` sigue dando el año completo. «Regenerar reporte» en
ámbar, con la flecha y sin lápiz; «Regenerar PDF» de la ficha con la flecha.

**Verificación:** 586 comprobaciones sin fallas; en consola, sólo una tesela de Esri que la red de la
sesión de pruebas bloqueó (ajeno al código); 85 de auditoría; presentación sin desbordes en ocho
combinaciones. Marca de versión 0.6.69.

## Bloque 89 — Blindaje de los datos en el teléfono (24-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.70.

**Qué cambió (D149).** `almacen.js`: `sembrarSiVacio()` devuelve qué hizo (`sembrado`, `igual`,
`resembrado`, `conservado`) y nunca vacía la base si hay capturas; `rehacerConservando()` y
`leerTodo()` rehacen la base sin perder renglones; `vigilarVersion()` y `onblocked`;
`cuidarAlmacenamiento()` (persistencia y aviso de espacio) y `estadoAlmacenamiento()`; comentarios
del encabezado al día (nombraban `ESTRUCTURA_VERSION`, que no existe). `util.js`: `mensajeError`,
`avisarError`, `proteger` y `redDeSeguridad`. Las acciones que escriben en `catalogos`, `usuarios`,
`jornada-activa`, `jornadas`, `registros`, `reportes`, `conexion` y `folio` se declaran protegidas al
final de cada módulo. `formulario.js`: mensaje de error veraz al guardar, `pintarEnvio()` y
persistencia tras guardar. `conexion.js`: estado del teléfono en la guía, fecha y resultado real
del respaldo, sugerencia de instalar en iPhone, registro del service worker que ya no se calla.
`jornada-activa.js`: recordatorio del respaldo al cerrar. `reportes.js`: el PDF que falla se avisa.
`app.js`: red de seguridad, avisos de arranque y la × de «Guardado» sin error. `sw.js`: la copia
guardada gana a un error del servidor. `foto.js`: pesos en GB. `index.html` y `estilos.css`: el
bloque de estado de la guía. `config.js`: `CLAVE_ULTIMO_RESPALDO`. `esquema.json`: versión 2 de la
base, regla de arranque nueva y las cinco claves de localStorage que faltaban declarar;
`DICCIONARIO-DATOS.md` regenerado. `README.md`: la sección del sello describe la regla nueva.
Pruebas: sello nuevo y sello perdido con capturas conservan árboles, jornadas y cuentas; una base
de versión posterior se rehace conservando y lo avisa; un teléfono sin capturas sí recarga los
datos de ejemplo; `persist()` se pide al guardar; la guía dice protección, espacio, arranque sin
señal y «Hace 3 días»; la confirmación de cierre recuerda el respaldo; cancelar el respaldo no
dice «guardado»; espacio lleno en una acción y al guardar un árbol; las 19 acciones protegidas; el
PDF que falla; la red de seguridad; la × de «Guardado».

**Verificación:** 601 comprobaciones sin errores de consola; 85 de auditoría;
presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.70.

## Bloque 90 — Respaldo seguro (24-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.71.

**Qué cambió (D150).** `index.html`: política de seguridad (CSP) y `referrer`; carga de
`js/esquema.js` y `js/validar.js`. `util.js`: `fotoSegura()`. Ids escapados en los atributos de
`app.js`, `catalogos.js`, `formulario.js`, `galeria.js`, `jornada-activa.js`, `jornadas.js`
(también `CSS.escape` en dos selectores), `registros.js`, `reportes.js` y `usuarios.js`; años y
meses de los filtros escapados; fotos validadas en Registros, Fotografías, la ficha de revisión y
la edición. `validar.js` (nuevo): tipos, obligatorios, dominios, referencias y reglas del ámbito,
la foto y datos reales contra de prueba; el resumen nombra el árbol por su folio y la referencia rota
en palabras. `esquema.js` (nuevo, generado). `generar_diccionario.py`:
`generar_js()`; `auditoria.py`: comprueba que `js/esquema.js` esté regenerado. `conexion.js`:
respaldo del alcance con aviso de datos personales; restauración validada, del alcance, con
confirmación, en una transacción y con renglón RESTAURADO; restaurar sólo se conecta en modo de
prueba; «(simulado)» en la pastilla. `envio.js`: «servidor simulado» en la guía. `sesion.js`: el
acceso simulado se cierra sin `ES_FICTICIO`; comentarios al día. `app.js`: restablecer sólo en
modo de prueba; `ESQUEMA` y `validar` en la revisión de arranque. `config.js`: `RESPALDO_MAX_MB`
y la advertencia del dominio del mapa. `esquema.json`: dominio `estatus_jornada`, relación de
`jornadas.programa_id`, respaldo y regla R-D02 nuevos; `DICCIONARIO-DATOS.md` regenerado.
`README.md`: estructura, base del dispositivo, sin señal, cómo correr las pruebas (quita dos
archivos de prueba que no existían) y lista de salida a producción.
Pruebas: la política de seguridad está declarada; un respaldo alterado con seis renglones malos
(fuera de la CDMX, otra cuadrilla, especie inexistente, foto que no es imagen, id con código,
estatus inventado) y una cuenta de administración intrusa sólo deja entrar el árbol y la jornada
válidos, con su RESTAURADO y sin ejecutar nada; un id y una foto con código ya guardados se pintan
como texto; un respaldo real no se mezcla con los de prueba; con `ES_FICTICIO` apagado el acceso
simulado no abre. Se ajustaron la prueba del respaldo (sólo el alcance, sin cuentas ni catálogos)
y la de restaurar (confirmación y alcance de quien restaura). `auditoria.py` revisa además que ni
la página ni el HTML que arma el código traigan estilos o manejadores en línea. Las esperas de
`prueba.py` preguntan desde fuera (`esperar()`): `wait_for_function` de Playwright se compila con
eval y la política la bloquea, lo que dejaba sin esperar al croquis y al PDF.

**Verificación:** 609 comprobaciones sin errores de consola; 87 de auditoría;
presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.71.

## Bloque 91 — Integridad de los datos (24-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.72.

**Qué cambió (D151).** `referencias.js`: `usosDe()`, `totalUsos()` y `textoUsos()`, leídos de las
relaciones del esquema. `permisos.js`: `eliminarJornadaVacia` en los tres perfiles (la coordinación
elimina jornadas vacías, decisión D1), `ACCIONES`, `puede()` y `exigir()`. `almacen.js`:
`guardarJuntos()`, varios cambios en una transacción. `catalogos.js` y `usuarios.js`: el uso se
cuenta en todas las tablas y se dice en palabras; permiso exigido al guardar, cambiar el estado y
eliminar; nadie se desactiva ni se elimina a sí mismo. `jornadas.js`: la edición propaga fecha y
programa a todos los árboles, también los eliminados, en la misma transacción (decisión D2);
`mover()` da fecha y programa de la jornada nueva, quita la marca de revisado de la de origen y
sólo acepta jornadas del mismo cabo; «Eliminar jornada» sólo sin ningún árbol, ni eliminado;
permisos exigidos al cerrar, reabrir, editar, revisar y eliminar. `registros.js`: permisos al
eliminar y restaurar; restaurar parte del renglón actual y lo devuelve con los datos de su
jornada. `jornada-activa.js`: permisos al iniciar, cerrar y reabrir; `cambiarEstatus()` y
`reabrir()` dicen si se hizo. `formulario.js` e `index.html`: sin campo de programa en el árbol
(`programaDeJornada()`); la ficha de revisión dice «El de la jornada»; permiso al guardar.
`reportes.js` y `galeria.js`: permiso al guardar el cierre y al armar el ZIP. `util.js` y `envio.js`:
el aviso del envío automático ya no tapa uno con «Deshacer». `usuarios.js`: la tarjeta del cabo dice «coordinador: …» (decía
«coordina …») y la del coordinador, «coordina a N cabos». `index.html`: notas de Catálogos y
Usuarios con la regla de uso nueva. `conexion.js`: el árbol
que entra por respaldo toma fecha y programa de su jornada. `index.html`: aviso de que el programa
se propaga al editar la jornada. `estilos.css`: `.revision-sub`. `esquema.json`: relaciones de
`jornadas.programa_id` y `jornadas.puntos_revisados`, reglas R-J01 y R-J02, R-P03, R-A01, R-U04,
R-C03, S-03 y S-04 al día, orígenes declarados; `DICCIONARIO-DATOS.md` regenerado. `MAPEO-CAMPOS.md`
y `README.md` al día.
Pruebas: revisión de integridad sobre todo lo capturado en la prueba principal (referencias,
fecha y programa iguales a los de la jornada, marcas de revisado); en una base nueva, cambiar el
programa y la fecha de una jornada los cambia en sus tres árboles, también el eliminado, con su
historial; restaurar devuelve el árbol con los datos actuales de su jornada; mover le da los de la
jornada nueva, quita su marca de revisado y no acepta la jornada de otro cabo; una jornada con un
árbol eliminado no se borra ni llamando la función; un cabo no desactiva un programa ni la cuenta
de administración, y un coordinador no elimina un registro, llamando las funciones; la
coordinación elimina una jornada vacía de su cuadrilla; un programa usado sólo por una jornada y
un coordinador con un cabo no se eliminan y el aviso dice por qué. Se ajustaron las pruebas del
programa en el formulario (ya no existe el campo) y el ayudante `registrar()` inicia otra jornada
cuando el árbol es de otro programa. La prueba del espacio lleno usa una acción que la cuenta de
coordinación sí tiene (cambiar el estado de su jornada): la de catálogos ahora se detiene antes
por falta de permiso.

**Verificación:** 632 comprobaciones sin errores de consola; 89 de auditoría;
presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.72.

## Bloque 92 — Territorio confiable (24-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.73.

**Qué cambió (D152).** `derivacion.js`: ámbito por la unión de las alcaldías con margen
(`dentroDelAmbito()`, `cercana()`, `distanciaBorde()`), `capasCompletas()`, y `derivar()` devuelve
`fuera_m` y `uga_borde_m`. `config.js`: `MARGEN_AMBITO_M`, `GPS_AFINAR_MS`, `ZOOM_TOQUE`,
`DUPLICADO_M` en 5, créditos de las tres capas y `CREDITO_PROVEEDOR`. `mapa.js`: `ponerCredito()` en
todos los mapas, GPS afinado (`ubicar()` con `watchPosition`, `detenerAfinado()`), `alTocar()` con
zoom mínimo y renglón de avisos `aviso()` separado de la precisión. `jornadas.js`: crédito común.
`formulario.js`: aviso junto al límite, `uga_borde_m`, cinco decimales, «celda incierta» en la
ficha, bitácora del territorio rederivado al editar y fin del afinado al revisar. `jornada-activa.js`:
coordenada redondeada, rechazo fuera de la ciudad y aviso junto al límite. `folio.js`:
`puedeEmitir()` y `celdaIncierta()`; prefijo de celda documentado. `referencias.js`: rótulos «Sin
colonia en la capa» y «Sin alcaldía (territorio pendiente)», `textoCapas()`. `registros.js`: celda
UGA y capas en el detalle, cinco decimales. `reportes.js`: «(simulado)» por renglón y nota de capas
en la vista previa y el PDF. `croquis.js`: crédito completo en renglones. `app.js`: capas exigidas
al arrancar y aviso sin «borre los datos». `index.html` y `estilos.css`: renglón `#mapa-aviso`.
`generar_capas.py`: geometrías válidas tras redondear; `capa-colonias.js` regenerada (nueve
colonias ajustadas; alcaldías y UGA idénticas). `auditoria.py`: geometrías válidas y créditos en
todos los mapas. `esquema.json`: campo `uga_borde_m`, folio, alcaldía, colonia, UGA, reglas R-P01,
R-P07, R-P12, R-P13, R-P14 y S-02, estado de la capa de colonias, orígenes; `DICCIONARIO-DATOS.md`
regenerado. `MAPEO-CAMPOS.md` y `README.md` al día.
Pruebas: Nezahualcóyotl, Huixquilucan, Naucalpan y Ecatepec se rechazan y el Zócalo no; a 39 m del
límite se acepta con la alcaldía más cercana y a 250 m no; los rótulos nuevos; la jornada y el árbol
junto al límite lo dicen; el GPS con ±60 m sigue escuchando, una lectura de ±8 m mueve el punto y
detiene la escucha, y una posterior ya no; un punto puesto a mano no lo mueve el GPS; a zoom 12 el
primer toque acerca y el segundo coloca; el aviso de imagen y la precisión conviven; créditos en el
mapa de captura y en el del detalle; el registro guarda `uga_borde_m`; el detalle dice celda y
capas; «celda incierta»; sin alcaldía o sin capas no hay folio ni `EXT-000`; editar con cambio de
territorio queda en el historial; sin la capa de colonias la app no abre y no sugiere borrar datos;
el reporte dice sus capas y marca cada folio simulado. Los datos de prueba insertados a mano llevan
ahora `capa_version`, como un registro real.

**Verificación:** 659 comprobaciones sin errores de consola; 91 de auditoría;
presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.73.

## Bloque 94 — Orden del código y los textos, primera parte (25-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.74.

**Qué cambió (D153).** `app.js`: espejo opcional al arrancar y fuera de la revisión de arranque;
«Quitar filtros»; iconos por nombre. `espejo.js`: instrucciones de retiro corregidas.
`index.html`: clase `franja-cerrar` en la × de la franja «Guardado»; «Registrar árbol»; «Quitar
filtros»; «Datos de cierre de la jornada»; título de primer nivel legible en Nuevo registro; banda
de datos ficticios dentro del encabezado; fecha oculta del árbol sin su botón «Hoy»; marca 0.6.74.
`estilos.css`: `.franja-cerrar` y crédito del mapa legible. `formulario.js`: título legible, sin el
botón «Hoy», comentarios al día. `jornadas.js`: `guardada`, `jornadaGuardada()`,
`guardarEnJornada()`, «dirección» en el aviso, índice por jornada, sin `jornadasDe()`.
`jornada-activa.js`: árboles de la jornada por su índice. `registros.js` y `galeria.js`: «Registrar
árbol», «Ver detalle», «Filtros quitados». `reportes.js`: pie del PDF por jornada. `almacen.js`:
migración 3. `config.js`: `DB_VERSION` 3. `iconos.js` y `extraer_iconos.py`: sin «ayuda».
`conexion.js` y `envio.js`: comentarios al día. `esquema.json`: versión 3 e índices;
`DICCIONARIO-DATOS.md` regenerado. `README.md`: cómo se usa, reporte de la jornada, mapa, base,
lista de salida a producción. `auditoria.py`: etiquetas retiradas.
Pruebas: sin el espejo (archivo, bloques y script) la app abre, registra un árbol, abre su detalle,
los datos de cierre y la vista previa, sin errores; la × de la franja la oculta sin error; título
legible, banda en el encabezado y etiquetas únicas; la base en la versión 3 con sus índices; una
base en la versión 2 sube a la 3 conservando árboles y jornadas. Se ajustaron los textos de las
pruebas que nombraban las etiquetas retiradas.

**Verificación:** 668 comprobaciones sin errores de consola; 92 de auditoría;
presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.74.

## Bloque 95 — La tuerca, subir al inicio y errores en la jornada (25-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.75.

**Qué cambió (D154).** `estilos.css`: la tuerca fija ancho y alto (círculo de 48 px) y en el
teléfono va a la orilla derecha de la fila de puntos; botón `btn-subir` flotante, con su borde en
modo sol y su estado al señalar; `html.sin-inercia` para cortar la inercia en pantallas táctiles.
`index.html`: botón «Subir al inicio»; marca 0.6.75. `app.js`: `alInicio()` (salto a la cima que
sobrevive a la inercia del iPhone) en cada cambio de sección; la pestaña actual sube a su inicio;
`iniciarSubir()` (aparece al bajar, se coloca encima de la navegación y de la barra fija, sigue los
cambios de alto de la página y al subir enfoca el título). `jornadas.js`: la ficha y la lista
empiezan arriba; la tuerca del punto ofrece Editar, Mover a otra jornada y Eliminar sin repetir
«Eliminar» de un duplicado. `iconos.js`: flecha «subir». `permisos.js`: la coordinación elimina lo
que capturó ella (`eliminarPropios`), no lo de sus cabos. `esquema.json` (R-A01), `README.md` y
`DICCIONARIO-DATOS.md` al día. `config.js`: Bloque 95.
Pruebas: el botón no se ve arriba; al bajar aparece redondo, encima de la navegación y de la barra
Guardar; al tocarlo sube y enfoca el título; al cambiar de sección desde abajo la nueva empieza
arriba y la pestaña actual sube; la tuerca es un círculo en Registros y en los puntos, alineada a la
derecha; la tuerca del punto lejano ofrece Editar, Mover y Eliminar; eliminarlo lo saca de la
jornada sin salir de la ficha y «Deshacer» lo devuelve; en un duplicado «Eliminar» no se repite;
«Editar» abre el árbol y al cancelar vuelve a la ficha; en la ficha el botón queda encima de la
barra «Siguiente»; la lista de jornadas empieza arriba al volver; la coordinación elimina su propio
árbol y no el del cabo.

**Verificación:** 687 comprobaciones sin errores de consola; 92 de auditoría;
presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.75.

## Bloque 94b — Estilos y código repetido (25-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.76.

**Qué cambió (D155, D156).** `permisos.js`: la coordinación elimina lo de su cuadrilla (D155).
`estilos.css`: reordenada según su norma (cada regla en su sección, tres cortes, una consulta por
corte, sin #id, sin 29 selectores muertos ni 11 duplicados, sombras y velos como variables, colores
del croquis y del PDF en :root, marcador del mapa con clases); encabezado con la norma completa.
`index.html`: clases en lugar de #id, tres vistas anchas, `tabindex` en los resúmenes de errores,
marca 0.6.76. `util.js`: `color()`, `colorBase()`, `rgb()`, `resumenErrores()`, `ocupado()`,
`opciones()`, `paresPersonas()`, `atajos`. `referencias.js`: `lugar()`. `reportes.js`: `modelo()`
que pintan `htmlPrevia()` y `generar()`, `colores()`. `mapa.js` y `croquis.js`: colores de la hoja.
`app.js`, `catalogos.js`, `formulario.js`, `jornada-activa.js`, `jornadas.js`, `usuarios.js`,
`registros.js`, `galeria.js`, `envio.js`: usan los comunes. `esquema.json` (R-A01), `README.md` y
`DICCIONARIO-DATOS.md` al día. `auditoria.py`: siete revisiones nuevas de la norma de la hoja y de
colores en el código. `config.js`: Bloque 94b.
Pruebas: la coordinación elimina lo de su cuadrilla y no lo de fuera; resumen de errores con título,
enlaces y foco; texto escapado en resúmenes y listas; botón ocupado; lugar en un solo formato;
colores desde :root, el del PDF igual con modo sol; barra de atajos; vista previa con el mismo modelo
que el PDF; marcador del mapa con la guinda de la hoja.
Huella visual (22 estados × 7 anchos, antes y después): iguales en 360, 390, 440, 768 y 1280 px salvo
lo buscado —el lugar con «Alcaldía» y las advertencias en la vista previa—; en 640 y 720 px, el
diseño de teléfono por la unión de cortes.

**Verificación:** 696 comprobaciones sin errores de consola; 99 de auditoría;
presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.76.

## Bloque 96 — Indicadores de supervisión (25-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.77.

**Qué cambió (D157).** `js/indicadores.js` (nuevo): periodos (semana de lunes a domingo, mes, año,
rango, todo; avanzar y retroceder), carga de lo que alcanza quien entra (jornadas con sus árboles,
eliminados y ediciones de la bitácora, cabos asignados) y el cálculo puro del modelo: cifras, calidad
del dato, serie, por cabo, por alcaldía, por colonia, por especie, por programa, jornadas del
periodo, en curso, qué atender, trazabilidad y el detalle por árbol para el CSV. `index.html`: carga
el módulo; marca 0.6.77. `app.js`: la revisión de arranque lo exige. `esquema.json`: sección
«indicadores»; `generar_diccionario.py` y `DICCIONARIO-DATOS.md`: su tabla. `config.js`: Bloque 96.
Pruebas: periodos (lunes a domingo, febrero y bisiesto, año, avanzar y retroceder, rango); con datos
conocidos, sólo cuentan las cerradas, la en curso aparte, avance contra la meta, por cabo y por
alcaldía con colonias, calidad del dato, qué atender, filtros de alcaldía y cabo, serie por día,
semana y mes, detalle por árbol; la coordinación supervisa a sus cabos asignados.

**Verificación:** 708 comprobaciones sin errores de consola; 99 de auditoría;
presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.77.

## Bloque 97 — Supervisión y Mi avance (25-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.78.

**Qué cambió (D158).** `js/supervision.js` (nuevo): periodo (semana, mes, año, rango, todo; anterior
y siguiente), filtros, cifras, qué atender, gráfica SVG con su tabla oculta, por cabo, mapa por
alcaldía sin mosaicos, colonias con una alcaldía, especies, programas, calidad del dato y jornadas
del periodo; de ahí se va a la ficha de una jornada o a las jornadas de un cabo. `index.html`: la
vista, la pestaña (Supervisión o Mi avance), sin pestañas de Fotografías, Catálogos y Usuarios,
Catálogos y Usuarios en el menú de la cuenta, «Supervisión» para volver desde Fotografías; marca
0.6.78. `app.js`: orden y nombre de la pestaña por perfil, entrada a Supervisión para quien
supervisa, Fotografías marca Supervisión, menú de administración, revisión de arranque.
`galeria.js`: botón para volver. `iconos.js`: «avance», «anterior» y «siguiente». `estilos.css`:
componentes de Supervisión, tabla corta que no se vuelve tarjeta, dos columnas en computadora.
`README.md`: cómo se usa. Pruebas del bloque que abrían Fotografías, Catálogos y Usuarios por su
pestaña, ahora por Supervisión y el menú; `registrar()` se asegura de estar en Nuevo registro.
Pruebas: barras por perfil (cabo, coordinación, administración) y a qué sección entra cada uno; Mi
avance cuenta la jornada cerrada y no la abierta; qué atender; periodos; filtro sin datos y quitar
filtros; mapa de 16 alcaldías con la que tiene árboles resaltada; sin desplazamiento lateral en el
teléfono; de «Qué atender» a la ficha; tabla por cabo y sus jornadas; Fotografías ida y vuelta;
cifras en un renglón en computadora.

**Verificación:** 734 comprobaciones sin errores de consola; 99 de auditoría;
presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.78.

## Bloque 98 — Informes por periodo en PDF y CSV (25-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.79.

**Qué cambió (D159).** `js/informes.js` (nuevo): el informe en PDF (membrete, título por periodo y
alcaldía, resumen, qué atender, avance, por cabo, por alcaldía o colonia, especies con total,
programas, jornadas, trazabilidad, notas, pie con página X de Y) y la tabla en CSV (un renglón por
árbol, BOM, comillas escapadas), con nombres de archivo que dicen qué son. `supervision.js`: botones
«Informe en PDF» y «Tabla en CSV», apagados si no hay qué informar. `reportes.js` e `index.html`:
apartado «Informes por periodo» en Reportes que lleva a Supervisión o Mi avance; marca 0.6.79.
`iconos.js`: «tabla». `app.js`: la revisión de arranque exige el módulo. `supervision.js`: el mapa
dice el crédito de la capa de alcaldías (la auditoría pide crédito en todos los mapas).
`auditoria.py`: la revisión de colores en el código mira colores de jsPDF, no cualquier arreglo de
tres números. `README.md`: los informes.
Pruebas: Reportes dice dónde están los informes y lleva ahí; el cabo descarga su informe semanal
(nombre, título, su nombre, sin tabla por cabo, peso); la coordinación, el mensual de una alcaldía
con colonias y tabla por cabo, y la tabla en CSV con un renglón por árbol y acentos; el CSV escapa
comillas y comas; sin jornadas cerradas no se ofrece informe ni tabla.

**Verificación:** 734 comprobaciones sin errores de consola; 99 de auditoría;
presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.79.

## Bloque 99 — Datos de demostración (25-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.80.

**Qué cambió (D160).** `js/demostracion.js` (nuevo): generador con semilla fija (siete cuentas, unas
550 jornadas y 7,000 árboles de enero de 2024 a hoy, temporada de lluvias y crecimiento anual,
colonias reales, territorio derivado, folios de la secuencia simulada, envíos, bitácora, eliminados,
editados y fotografías chicas dibujadas), carga en una sola transacción, retiro por rango de clave
«demo-» y «u-demo-» que conserva lo que tenga algo propio y limpia la bitácora y los envíos, y los
botones del pie con su confirmación, avance en porcentaje y aviso. `index.html`: apartado «Datos de
demostración» al pie; marca 0.6.80. `app.js`: iconos, arranque del módulo, se muestra con sesión y
se oculta en el acceso; la revisión de arranque exige el módulo. `supervision.js`: jornadas del
periodo y colonias cortadas en 15 con «Ver las N…» / «Ver sólo las 15…»; el periodo y los filtros se
reinician al entrar con otra cuenta. `folio.js`: la emisión simulada se detiene si la sesión se
cierra a medio envío. `estilos.css`: el apartado del pie y el botón de las listas largas.
`README.md`: cómo se usan.
Pruebas: el apartado no aparece en el acceso; con sesión, «Cargar» y «Quitar» apagado; la
confirmación dice cuánto se agrega; mientras carga no se puede quitar; lo cargado (jornadas,
árboles, años, cabos, cuentas, abiertas de antes y de hoy, sin reporte, eliminados, fotografías,
territorio, folios, bitácora) y que lo propio sigue ahí; Supervisión del año 2025 con siete cabos;
corte en 15 jornadas y en colonias, abrir y cerrar; informe anual de una alcaldía; al cambiar de
cuenta, semana en curso sin filtros; cuadrilla de cada coordinación; Mi avance de una cabo de
demostración; quitar deja lo propio, conserva la jornada con un árbol propio, su cabo y su
coordinación, y saca al acceso a quien usaba una cuenta quitada; «Recuperar» devuelve los mismos
datos; con datos reales no se carga nada.

**Verificación:** 760 comprobaciones sin errores de consola; 99 de auditoría;
presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.80.

## Bloque 99b — La versión publicada llega con una recarga (26-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.81.

**Qué cambió (D161).** `sw.js`: la página se pide a la red con `cache: 'no-cache'`, para que la
copia de 10 minutos que GitHub Pages permite guardar al navegador no tape una versión recién
publicada. `js/demostracion.js` y `README.md`: el aviso nombra el botón «Cambiar usuario
(pruebas)», como se llama en el menú. `index.html` y `js/config.js`: marca 0.6.81.
`MEJORAS.md`: cómo ver la versión nueva.
Pruebas: una copia de la app servida con «Cache-Control: max-age=600» queda con su service worker;
se cambia la página publicada y basta abrir la app una vez para verla (sin el cambio, la prueba
falla: reproduce lo que vio Liber); sin señal sigue abriendo. El aviso de la carga de
demostración nombra «Cambiar usuario (pruebas)». Dos fechas de una prueba anterior estaban
escritas a mano (21 y 22 de septiembre) y el 26 chocaban con la jornada de «hace cinco días»:
ahora son relativas a hoy (hace tres y cuatro días).

**Verificación:** 764 comprobaciones sin errores de consola; 99 de auditoría;
presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.81.

## Bloque 100 — Catálogo de vehículos en el reporte (26-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.82.

**Qué cambió (D162).** `assets/catalogo-vehiculos.js` (nuevo): los 16 vehículos de las cuadrillas.
`js/datos-ficticios.js`: los siembra con los demás catálogos. `js/almacen.js`: `completarCatalogos()`
agrega a un teléfono con capturas los catálogos que le falten, una vez por sello; `js/config.js`:
sello `2026-09-26-vehiculos`, marca «Bloque 100». `js/catalogos.js` e `index.html`: pestaña
Vehículos con placa, modelo y tipo (tipos propuestos al escribir), placa en mayúsculas, clave sin
espacios y oculta, validación de placa repetida. `js/reportes.js` e `index.html`: en el cierre, lista
de placas agrupada por tipo, modelo y tipo que se ponen solos, los tres vehículos que más usa el
encargado a un toque, «Otro vehículo» con sus tres campos, reconocimiento de placas escritas antes;
el reporte dice modelo, tipo y placa. `js/espejo.js`: nota de `vehiculo_id`. `js/demostracion.js`:
jornadas con vehículos del catálogo. `css/estilos.css`: el campo de vehículo, y los cuatro botones de Catálogos se parten en dos renglones en un teléfono chico (a 360 px ya no caben). `esquema.json` (y su
diccionario y `js/esquema.js` regenerados), `MAPEO-CAMPOS.md`, `README.md`: catálogo de vehículos,
`jornadas.vehiculo_id` y `jornadas.vehiculo_tipo`. `pruebas/auditoria.py`: `vehiculo_id` entre los
campos de la jornada.
Pruebas: los 16 vehículos en Catálogos con placa, modelo y tipo; alta con errores, placa repetida
sin espacio, alta correcta; en el cierre, placas agrupadas por tipo, frecuentes de la cabo en orden,
un toque y la lista ponen modelo y tipo, se guarda el vehículo con su copia, vista previa y PDF con
«Dodge · Estacas, placa PRU 005»; al regenerar ya viene elegido; «Otro vehículo»; placa escrita
antes reconocida o abierta como otro; frecuentes para la coordinación; uso en el catálogo que impide
eliminar; teléfono con capturas y sello anterior recibe los 16 vehículos sin perder jornadas; los
datos de demostración usan el catálogo. La prueba del cierre anterior elige «Otro vehículo» para
escribir su camioneta.

**Verificación:** 788 comprobaciones sin errores de consola; 100 de auditoría;
presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.82.

## Bloque 101 — El reporte de la jornada por secciones (26-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.83.

**Qué cambió (D163).** `js/reportes.js`: modelo nuevo del reporte (nombre del cabo, cinco cifras,
identificación, personal, vehículo, ejemplares sin folio con coordenada y precisión, totales con
distribución y porcentaje, gráficas y notas), vista previa y PDF con secciones numeradas en franja
guinda, datos en columnas con etiqueta en negritas, tablas y gráficas dibujadas; porcentajes que
suman 100; el croquis se reduce si cabe a dos tercios al final de la página. `js/croquis.js`:
acercamiento exacto (fraccionario, hasta 20) para llenar el lienzo, mosaicos ampliados y un nivel
más lejos si faltan, círculos que se achican con muchos puntos y números apartados con línea a su
punto. `js/util.js`: `fechaLarga()` («Jueves 25 de septiembre de 2026»). `css/estilos.css`: la
vista previa por secciones, cifras, datos, gráficas y su versión para teléfono chico.
`README.md`: el reporte. Marca 0.6.83.
Pruebas: fecha completa; cabo y cinco cifras; identificación con el día completo; personal y
vehículo; siete secciones en orden y numeradas; totales con distribución y porcentajes que suman
100, también en la gráfica; gráficas por especie, distribución y meta; etiquetas en negritas; la
vista previa no se sale de lado en el teléfono; el PDF con las siete secciones, sin folios y ligero;
cinco árboles a un par de metros (dos encimados) sin números encimados; encuadre exacto que llena el
croquis. Se ajustaron las pruebas anteriores del reporte a la estructura nueva.

**Verificación:** 802 comprobaciones sin errores de consola; 100 de auditoría;
presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.83.

## Bloque 102 — Comentarios por ejemplar, originales fuera del sitio y jsPDF al día (26-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.84.

**Qué cambió (D164).** `js/reportes.js`: `textoComentario()` y, en el modelo, `comentarios` (sólo
los árboles que lo tienen) y `notaEjemplares`; la vista previa y el PDF cierran con la sección
«Comentarios por ejemplar» y avisan debajo de los ejemplares. `css/estilos.css`: el comentario de
varios renglones los conserva. `assets/fuentes/` → `originales/` (fuera de git, `.gitignore`);
`pruebas/generar_capas.py`, `generar_especies.py` y `extraer_iconos.py` leen de ahí y se detienen
si falta; las capas y el catálogo generados de nuevo salen idénticos (sólo cambia el texto de su
origen). `pruebas/auditoria.py`: los originales no están en el sitio, `.gitignore` los deja fuera
y, si la copia no los tiene, se omite la comparación con aviso. `vendor/`: jsPDF 4.2.1 y AutoTable
5.0.8. `esquema.json` (regla de `comentarios`), DICCIONARIO-DATOS, MAPEO-CAMPOS y README. Marca 0.6.84.
Pruebas: jsPDF 4.2.1 con la tabla disponible; `assets/fuentes` ya no existe en el sitio; sin
comentarios la sección no sale ni se anuncia; con dos, es la última sección y trae sólo esos dos,
con su número, especie y el texto limpio; el aviso debajo de los ejemplares; el PDF cierra con los
comentarios. La prueba de las secciones del Bloque 101 acepta la octava cuando hay comentarios.

**Verificación:** 810 comprobaciones sin errores de consola; 102 de auditoría;
presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.84.

## Bloque 103 — Ayudas más cortas al iniciar la jornada (26-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.85.

**Qué cambió (D165).** `index.html`: la ayuda de «Dirección de la jornada» queda en «Calle y número,
entre calles o tramo.»; «Árboles que se van a plantar» pierde su línea de ayuda al iniciar y en
«Editar jornada», con su `aria-describedby`. `esquema.json` (regla de `ubicacion`), DICCIONARIO-DATOS
y `js/espejo.js` con el texto nuevo. Marca 0.6.85.
Pruebas: las dos comprobaciones de D140 que tocaban estos campos se ajustaron: la dirección trae el
texto nuevo y enlazado; la meta no trae ayuda y, con error, sólo anuncia el error, también en
«Editar jornada».

**Verificación:** 810 comprobaciones sin errores de consola; 102 de auditoría;
presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.85.

## Bloque 104 — Colores por significado; lo institucional, sólo en el PDF (26-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.86.

**Qué cambió (D166).** `css/estilos.css`: variables por rol (acento azul, `--atencion-relleno`,
`--cabeza-tabla`, `--gris-rayas`, neutros fríos) y las institucionales como `--pdf-guinda`,
`--pdf-dorado`, `--pdf-gris`, `--pdf-fila`, `--pdf-borde`, más `--dist-endemica` y `--dist-sin-dato`;
ninguna regla de pantalla usa ya guinda ni dorado; puntos, leyenda y miniatura con el semáforo
circular; corregir neutro; tablas, Supervisión, franja de edición, filtros, foco y banda de datos de
prueba con sus colores nuevos; el modo sol ya no redefine el dorado. `js/jornadas.js`: el tono `ok`
para el punto revisado en lista, mapa y miniatura (que ahora recibe los revisados). `js/reportes.js`
y `js/croquis.js`: leen `--pdf-*`; la gráfica de origen con colores lógicos y texto oscuro sobre los
tramos claros. `index.html`: leyenda de cuatro estados y `theme-color` blanco; `manifest.webmanifest`.
Comentarios de `mapa.js`, `jornada-activa.js` e `iconos.js` al día. Marca 0.6.86.
Pruebas: barrido de todas las pantallas (Registro, Jornadas y su detalle, Registros, Reportes,
Catálogos, Usuarios y Supervisión) sin guinda ni dorado fuera de la vista previa; colores y forma
circular de los cuatro estados del punto y anillo azul del elegido; leyenda; miniatura con revisados;
contraste de cada color de significado ≥ 4.5:1; corregir neutro; colores del PDF y de la gráfica de
origen; vista previa en guinda; el punto revisado en verde en la lista y el mapa. Se ajustaron 16
comprobaciones anteriores que fijaban pizarra, guinda o ámbar de corregir.

**Verificación:** 820 comprobaciones sin errores de consola; 102 de auditoría;
presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.86.

## Bloque 105 — «Correcto», tuerca sin círculo y «Hoy» sin año ni mes (26-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.87.

**Qué cambió (D167).** `index.html`: en la leyenda del mapa de la jornada, «Sin aviso» → «Correcto»;
ids `caja-jornada-anio` y `caja-jornada-mes`. `css/estilos.css`: la tuerca sin círculo ni contorno.
`js/registros.js` y `js/jornadas.js`: año y mes sólo con «Todos»/«Todas»; el acordeón «Más filtros»
se oculta si no le queda nada y su resumen dice sólo lo disponible. Marca 0.6.87.
Pruebas: la leyenda espera «Correcto»; con «Hoy» (y en Jornadas también con «Un día») no hay año ni
mes, con «Todos»/«Todas» sí, en Registros y en Jornadas; la tuerca sin círculo, fondo ni contorno y
con 48 px de toque.

**Verificación:** 825 comprobaciones sin errores de consola; 102 de auditoría;
presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.87.

## Bloque 106 — «Previstos», Supervisión con porcentajes y la barra contra el total (26-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.88.

**Qué cambió (D168).** `js/jornadas.js`, `js/jornada-activa.js`, `js/reportes.js`, `js/informes.js`,
`js/supervision.js`, `index.html` y `js/espejo.js`: «meta» → «previstos» en todo lo que se lee.
`js/supervision.js`: título con unidad, `conPct()` para el % del total, especies con barra, listas de
diez en diez (`CORTE` 10, `data-orden`, `data-vistas`). `js/informes.js`: % del total en alcaldía,
colonia, especie y programa, y título con unidad. `js/reportes.js`: `porcentajes()` con empates,
barra de especie contra el total con su nota, «Otras N especies» sólo con más de 11. `css/estilos.css`:
`.sup-esp-barra`. Marca 0.6.88.
Pruebas: empates en porcentajes (3 de 19 = 16 %); «Otras N especies» y la nota de la barra; en
Supervisión, «de lo previsto», la unidad de la gráfica, el % en las tres tablas y especies de diez en
diez con su barra; jornadas: 10, «Mostrar 10 más» suma diez y al final vuelve a 10. Se ajustaron las
comprobaciones anteriores con «meta» y el corte de 15.

**Verificación:** 833 comprobaciones sin errores de consola; 102 de auditoría;
presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.88.

## Bloque 107 — El reporte: franja del cabo, comentarios en la tabla y precisión en color (26-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.89.

**Qué cambió (D169).** `js/reportes.js`: el modelo sin «Árboles previstos» en los datos, la tabla de
ejemplares con especie y nombre científico juntos, columna de comentario cuando la hay, nivel de
precisión (`nivelPrecision`) y nota de colores; sin `comentarios` ni `notaEjemplares`; la vista previa
y el PDF pintan la franja del cabo con los datos de la jornada (el PDF mide la franja antes de pintar
el fondo) y la precisión en color (`didParseCell`); totales por especie sin columna de nombre
científico. `css/estilos.css`: franja del cabo y colores de precisión en la vista previa. Marca 0.6.89.
`index.html`: sin la frase «Anote cuántos árboles se programaron para plantar» en «Registrar jornada»
(pedido de Liber).
Pruebas: franja con los datos antes de las cifras; seis secciones; columnas de ejemplares y de totales;
comentarios en su columna, sin sección; colores de precisión; el PDF con la franja y los comentarios
en la tabla. Se ajustaron las comprobaciones de los bloques 101 y 102.

**Verificación:** 837 comprobaciones sin errores de consola; 102 de auditoría;
presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.89.

## Bloque 108 — Longitud con «−» fijo y pegar el par completo (27-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.90.

**Qué cambió (D170).** `js/util.js`: `SRP.util.coordenadas` (número con coma decimal y «−»
tipográfico, longitud siempre negativa, reconocimiento del par, reparto en los dos campos al pegar o
al salir del campo). `js/jornada-activa.js` y `js/formulario.js`: leen con ese módulo, reparten el par
antes de colocar el punto y el mensaje de ayuda da el ejemplo sin signo; al llenar el campo desde el
mapa, la longitud va sin signo. `index.html`: los dos campos de longitud con el «−» fijo, ejemplo
99.133200 y la etiqueta para lector de pantalla. `css/estilos.css`: `.campo-signo` y `.signo-fijo`.
Marca 0.6.90.
Pruebas: número con coma y espacios; longitud negativa con o sin signo, con «−» tipográfico o coma;
el par con coma, punto y coma, espacio o al revés, y un solo número no es par; el «−» pegado al campo
con teclado decimal; 99.1332 sin signo coloca el punto en Cuauhtémoc; pegar el par en Latitud llena
los dos; el par escrito en un campo se reparte al colocar; «Nuevo árbol» con el mismo campo.

**Verificación:** 846 comprobaciones sin errores de consola; 102 de auditoría;
presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.90.

## Bloque 109 — Confirmación «Registro exitoso» que se cierra sola (27-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.91.

**Qué cambió (D171).** `index.html`: `#confirmacion-guardado` (aria-hidden; el aviso para lector de
pantalla sigue en la franja). `js/formulario.js`: `confirmarGuardado()` con `DURACION_CONFIRMACION`
1500 ms y vibración de 60 ms; tras `SRP.activa.preparar()` se cancela el desplazamiento pendiente de
`darEspacioALista` (ahora guarda su temporizador) y, dos cuadros después, la franja «Guardado» se
lleva al tope. `css/estilos.css`: `.confirmacion-*` y `scroll-margin-top` de la franja. Marca 0.6.91.
Pruebas (teléfono de 375 × 667): al guardar sale al centro «Registro exitoso Aile» con palomita y sin
atrapar toques; la franja queda completa en pantalla y el foco en «Registrar ubicación»; a los 1.5 s
la confirmación se cierra sola.
Añadido a pedido de Liber: bajo los campos de coordenadas a mano, en «Registrar jornada» y «Nuevo
árbol», una línea de ayuda dice que se puede pegar el par como lo copia Google Maps (con ejemplo) y
cómo copiarlo; va enlazada a los dos campos. Pruebas: el texto en los dos formularios y el ejemplo,
pegado en Longitud, llena los dos campos. También a pedido de Liber: bajo los datos del punto se quitó
«Los tres salen del punto en el mapa. Para cambiarlos hay que volver a colocarlo.» (y su regla de estilo).

**Verificación:** 852 comprobaciones sin errores de consola; 102 de auditoría;
presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.91. (La nota quitada al final
se verificó en la corrida del Bloque 110.)

## Bloque 110 — Del mapa a la lista, «Generar reporte» único y la × del aviso (27-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.92.

**Qué cambió (D172).** `js/jornadas.js`: `centrarEnLista()` lleva el árbol tocado en el mapa al centro
del espacio libre; el botón del pie dice siempre «Generar reporte», acción principal. `js/reportes.js`:
el botón de cada ficha, siempre «Generar reporte». `css/estilos.css`: `.aviso` en rejilla, con
«Deshacer» bajo el texto en teléfono chico. Marca 0.6.92.
Pruebas (teléfono de 375 × 667 y computadora): tocar el último punto del mapa deja ese árbol a la vista,
sin barras encima; en Reportes todos los botones dicen «Generar reporte», también con reporte ya
generado, y «Regenerar» no aparece; el aviso con «Deshacer» deja la × arriba a la derecha y «Deshacer»
bajo el texto, y en computadora ambos en un renglón. Se ajustaron las comprobaciones de D148. En 360 px
«Registrar árbol» y «Generar reporte» caben en un renglón cada uno: en teléfono chico la barra
del pie lleva menos relleno y no parte la etiqueta (`css/estilos.css`, corte de 480 px); la prueba de
D141 ahora cuenta renglones y desbordes en lugar de exigir 48 px exactos.

**Verificación:** 858 comprobaciones sin errores de consola; 102 de auditoría;
presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.92.

## Bloque 111 — Guía del mapa según el momento (27-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.93.

**Qué cambió (D173).** `index.html`: `#mapa-guia` bajo el mapa. `js/mapa.js`: `GUIA_SIN_PUNTO` y
`pintarGuia()`, llamada al colocar y al limpiar el punto. `js/formulario.js`: la línea de estado sin
punto usa `GUIA_SIN_PUNTO`. `css/estilos.css`: `.mapa-guia`. Marca 0.6.93.
Pruebas: sin punto, la línea dice cómo ponerlo y la guía de ajuste no se ve; con el punto, la guía dice
que se arrastra y que las coordenadas se actualizan solas; al limpiar el formulario vuelve la primera. Se ajustó la comprobación anterior de la línea del mapa y la
prueba del Bloque 109 acepta el aviso de «jornada de otro día» cuando corre cerca de la medianoche.

**Verificación:** 862 comprobaciones sin errores de consola; 102 de auditoría;
presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.93.

## Bloque 112 — Textos de coordenadas, espacios y vehículo sólo del catálogo (28-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.94.

**Qué cambió (D174).** `index.html`: nueva ayuda de coordenadas en los dos formularios; guía del mapa
como la dejó Liber en GitHub (sin la pregunta), con la errata y el comentario corregidos.
`js/formulario.js` y `js/jornada-activa.js`: el aviso de error dice «pegue las dos juntas». En la ficha
«Revise antes de guardar» (`js/formulario.js`), sin comentarios el renglón «Comentarios» ya no sale.
`css/estilos.css`: `.coord-manual > .btn` con margen arriba y `.campo-punto` con margen abajo: «Especie» ya
no queda pegada a la tabla de coordenadas, alcaldía y colonia (se había quedado sin aire al quitar la nota
del Bloque 109). Vehículo sólo del catálogo: `index.html` sin «Otro vehículo» ni sus tres campos;
`js/reportes.js` copia placa, modelo y tipo del catálogo al guardar el cierre; `js/jornada-activa.js`
crea la jornada con el vehículo vacío (los tres datos ya no llegan por `SRP.reportes.CAMPOS`); `js/almacen.js`, migración 4
(`DB_VERSION` 4 en `js/config.js`) que limpia lo escrito a mano; `esquema.json` (origen «Catálogo»),
DICCIONARIO-DATOS, `js/espejo.js`, MAPEO-CAMPOS y README. Marca 0.6.94.
Pruebas: «Colocar punto» a 16 px o más de la ayuda; el aviso de error con el texto nuevo; la ayuda con
el ejemplo de seis decimales; la guía empieza con «Arrastre el marcador»; «Especie» a 24 px o más de la tabla del punto;
la ficha de revisión sin comentarios no enseña ese renglón y con comentario sí; el cierre sin «Otro vehículo» ni
campos a mano; «Sin vehículo» deja los tres datos vacíos; una base en la versión 3 sube a la 4 enlazando la
placa que está en el catálogo y quitando lo que no, sin tocar lo demás. Se ajustaron las comprobaciones de
D162, del espejo del cierre (ahora treinta campos: los tres del vehículo viajan a la base sin verse) y
de la versión de la base.

**Verificación:** 870 comprobaciones sin errores de consola; 102 de auditoría sin hallazgos; presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.94.


## Bloque 113 — Sin respaldo en el teléfono (28-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.95.

**Qué cambió (D175).** `index.html`: sin «Guardar respaldo» en el menú de la cuenta, sin «Restaurar
respaldo (pruebas)» en el pie, sin `js/validar.js`; la guía «¿Qué hacer sin internet?» ya no habla de
respaldos y dice qué hacer antes de cambiar de teléfono. `js/conexion.js`: fuera `respaldar()`,
`restaurar()` y `textoUltimoRespaldo()`, y el renglón «Último respaldo»; al iniciar borra
`srp_ultimo_respaldo`. `js/jornada-activa.js`: la confirmación de cierre ya no recuerda el respaldo.
`js/config.js`: fuera `CLAVE_ULTIMO_RESPALDO` y `RESPALDO_MAX_MB`. `js/app.js`: `validar` sale de los
módulos que se comprueban al arrancar y `btn-respaldo` de los iconos del menú. `js/almacen.js` y
`js/util.js`: con el espacio lleno se pide liberar espacio del teléfono sin borrar los datos del
navegador. `js/validar.js` pasa a `_to_delete/`. `esquema.json`: base en versión 4, fuera la clave
`srp_ultimo_respaldo`, el archivo de respaldo, la regla R-D02 y la S-10 de Fase 2; DICCIONARIO-DATOS y
`js/esquema.js` regenerados. README, `pruebas/generar_diccionario.py` y `pruebas/auditoria.py` al día.
Marca 0.6.95.
Pruebas: el recorrido del respaldo (descarga, restauración en un teléfono limpio, respaldo alterado y
datos reales contra prueba) se sustituye por comprobar que ya no existen el botón, la restauración, el
validador ni la fecha guardada; la guía y la confirmación de cierre sin respaldo; las acciones protegidas
pasan de 19 a 17; la defensa contra un id o una foto con código se prueba metiendo el registro directo en
la base; la revisión de integridad lee las relaciones de `SRP.ESQUEMA`. Nueva sección `ctx35`: la fecha
vieja del último respaldo se limpia al abrir, ninguna pantalla menciona respaldos y el esquema del
navegador sigue cargado.

**Verificación:** 863 comprobaciones sin errores de consola; 102 de auditoría sin hallazgos; presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.95.

## Bloque 114 — Campos depurados, renombrados y archivo de Fase 2 (28-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.96.

**Qué cambió (D176, D177).** Migración 5 en `js/almacen.js` (`DB_VERSION` 5): quita de las especies
`genero`, `especie` y `nota_discrepancia`; de las jornadas, `creado_por_id` y `fecha_creacion`;
pasa `meta_arboles` (o el viejo `arboles_plantados`) a `arboles_previstos`; deja sin datos de edición
las jornadas que nunca se editaron, sin nulos el vehículo y con seis decimales el punto; en cuentas,
`fecha_alta`/`alta_por_id` pasan a `fecha_creacion`/`creado_por_id`. Código: `js/catalogos.js` ya no
deriva género ni epíteto; `js/jornada-activa.js` crea la jornada con `arboles_previstos`, sin quién la
creó ni cuándo, sin datos de edición y con el punto a seis decimales; `js/jornadas.js`
(`previstosDe()` sustituye a `metaDe()`, también en `js/indicadores.js`, `js/reportes.js` y
`js/jornada-activa.js`; el aviso de edición dice «árboles previstos»); `js/usuarios.js`,
`js/datos-ficticios.js` y `js/demostracion.js` con los nombres nuevos; `index.html` sin el campo
oculto del vehículo y `js/reportes.js` lee la lista; `js/conexion.js` sin `refrescarAvisoEnvio()` ni
`resumenFotos()`; `js/espejo.js` al día. `pruebas/generar_especies.py` ya no copia género, epíteto ni
nota de discrepancia y `assets/catalogo-especies.js` se regeneró. `esquema.json` (113 campos; regla
S-11 de Fase 2), DICCIONARIO-DATOS y MAPEO-CAMPOS al día. `pruebas/auditoria.py` toma los campos de
la jornada del código. Nuevo `FASE2-Y-TRASPASO.md`; el README apunta a él. Marca 0.6.96.
Pruebas: se ajustaron las que usaban los nombres viejos, el espejo del cierre (veintiocho campos), la
especie nueva (sin género ni epíteto) y la versión de la base. Nueva sección `ctx36`: una base en la
versión 4 sube a la 5 depurando especies, jornadas y cuentas sin perder datos; una jornada editada
conserva quién y cuándo; ya no existen el código muerto ni el campo oculto; las jornadas nuevas guardan
`arboles_previstos`.

**Verificación:** 870 comprobaciones sin errores de consola; 102 de auditoría sin hallazgos; presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.96.

## Bloque 115 — Listas paginadas, cierre más claro y Reportes sin informes (28-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.97.

**Qué cambió (D178).** `js/util.js`: `paginar()`, `pintarPaginador()` y `subirA()`, compartidos;
`LISTA_PAGINA` pasa a 10 en `js/config.js`. `js/jornadas.js`, `js/registros.js` y `js/reportes.js`
pintan sólo la página y conservan los totales de todo lo filtrado; la página vuelve a 1 sólo si cambia
el filtro. `index.html`: un `nav.paginador` bajo cada lista; fuera «Mostrar más»; Reportes con el título
«Reportes de jornada» y sin el bloque de informes; el cierre sin la clase de campos grises ni «Una por
renglón». `js/reportes.js`: las cajas de texto del cierre crecen con lo escrito. `css/estilos.css`:
estilos del paginador (y su versión de teléfono chico), cajas del cierre sin asa ni barra, la guía de
fechas se oculta al enfocar, y se quitan las reglas de campos grises que ya nadie usaba. Marca 0.6.97.
Pruebas: se ajustaron las de Reportes (título, sin informes; los informes se abren desde su pestaña).
Nueva sección `ctx37`: con 23 jornadas, Jornadas, Registros y Reportes muestran 10 por página con su
total arriba y «Mostrando…» abajo; «Siguiente», la lista de páginas y «Anterior» apagado en la primera;
volver del detalle conserva la página; el mismo filtro no regresa a la primera y uno distinto sí; el
cierre con cajas blancas, sin «Una por renglón» y sin barra propia; la guía de la fecha se quita al
enfocar.

**Verificación:** 881 comprobaciones sin errores de consola; 102 de auditoría sin hallazgos; presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.97.

## Bloque 116 — Sin marca de prueba y campos sin uso (28-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.98.

**Qué cambió (D179).** `js/config.js`: `DB_NOMBRE_PRUEBA` (`srp_db`) y `DB_NOMBRE_REAL` (`srp_sia`);
`DB_NOMBRE` se elige con `ES_FICTICIO`; `DB_VERSION` 6. `js/almacen.js`: migración 6 y la bitácora sin
marca de prueba. `js/formulario.js`: el árbol ya no lleva `es_ficticio`, punto original, `folio_*`,
nombre ni peso de foto ni estatus de especie; al editar, si el punto cambió, la bitácora dice de dónde a
dónde. `js/folio.js`: la emisión simulada sólo pone `folio`. `js/envio.js`, `js/registros.js`,
`js/galeria.js`, `js/espejo.js`, `js/catalogos.js`, `js/usuarios.js`, `js/jornada-activa.js`,
`js/datos-ficticios.js`, `js/demostracion.js`, `assets/catalogo-vehiculos.js` y
`assets/catalogo-especies.js` (regenerado): sin `es_ficticio`; la galería calcula el peso de la foto.
`esquema.json` (99 campos), `DICCIONARIO-DATOS.md`, `js/esquema.js`, `MAPEO-CAMPOS.md` y
`FASE2-Y-TRASPASO.md` al día. Marca 0.6.98. `pruebas/auditoria.py` toma los campos del árbol del propio
código, como ya hacía con la jornada. Pruebas ajustadas a la ausencia de esos campos. Nueva sección
`ctx38`: una base versión 5 con todos los campos retirados se migra a la 6 sin ellos y sin perder
registros ni `reporte_en`; la versión de prueba usa `srp_db` y la real usaría `srp_sia`; mover el punto
al editar deja «Punto: … → …» en la bitácora; Fotografías sigue diciendo el peso.

**Verificación:** 888 comprobaciones sin errores de consola; 102 de auditoría sin hallazgos; presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.98.

## Bloque 117 — Fecha de cierre a la vista y colonias definitivas (28-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.6.99.

**Qué cambió (D180).** `js/jornadas.js`: `textoCierre()` y su uso en la ficha (insignia y texto para
lector de pantalla) y en el subtítulo del detalle. `pruebas/generar_capas.py` y
`assets/capa-colonias.js` (regenerada, misma geometría): la capa de colonias es la definitiva, versión
`iecm-2022`. `js/almacen.js`: migración 7; `js/config.js`: `DB_VERSION` 7. Comentarios de
`js/derivacion.js`, `js/referencias.js` y `js/reportes.js` al día. `esquema.json` (regla de `colonia`,
fuente de `colonia_cve`, capa de colonias, pantalla de `fecha_cierre`), `DICCIONARIO-DATOS.md`,
`js/esquema.js`, `MAPEO-CAMPOS.md`, `README.md`, `FASE2-Y-TRASPASO.md` (sin las dos decisiones y con las
tres capas definitivas) y el pendiente de colonias en `DECISIONES.md`. Marca 0.6.99. Pruebas: las de
capas esperan `Colonias iecm-2022` sin «capa de prueba»; las de migraciones, la versión 7. Nueva sección
`ctx39`: una base versión 6 con `colonias=iecm-2022-prueba` sube a la 7 con `iecm-2022` sin tocar la
colonia; a 360 px, con hora de Ciudad de México, la ficha dice «Cerrada a las 15:40», «Cerrada el 23/09
a las 10:05», «Cerrada» sin hora y «Abierta»; el texto para lector de pantalla y el detalle lo dicen con
el día en letra; sin desbordes.

**Verificación:** 895 comprobaciones sin errores de consola; 102 de auditoría sin hallazgos; presentación sin desbordes en ocho combinaciones. Marca de versión 0.6.99.

## Bloque 118 — Vehículos de prueba con placas ficticias (28-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.7.0.

**Qué cambió (D181).** `assets/catalogo-vehiculos.js`: 16 vehículos de prueba, «PRU 001» a «PRU 016»,
con los modelos y tipos de siempre; la lista real pasa a `originales/vehiculos_reales_2026-09-26.csv`
(fuera de git). `js/almacen.js`: `completarCatalogos()` retira los vehículos de arranque que ya no
vienen (sin uso se quitan, con uso se desactivan). `js/config.js`: sello `2026-09-28-placas-prueba`,
marca «Bloque 118». `js/catalogos.js`: el ejemplo de placa del aviso y del comentario es «1234 AB».
Sin placas reales en `DECISIONES.md`, `BITACORA.md`, `MEJORAS.md`, `esquema.json` y
`DICCIONARIO-DATOS.md`. `README.md` y `FASE2-Y-TRASPASO.md` (vehículos reales en el servidor,
historial de git, visto bueno) al día. Marca 0.7.0. `pruebas/auditoria.py`: el catálogo sólo trae
placas «PRU 000» y ninguna placa real aparece en lo que se publica. Pruebas con las placas nuevas.
Nueva sección `ctx40`: un teléfono nuevo recibe los 16 de prueba; uno con capturas y el sello anterior
agrega los que falten, quita el vehículo viejo sin uso, desactiva el que usa una jornada (que conserva
su copia) y no toca el que dio de alta la administración.

**Verificación:** 898 comprobaciones sin errores de consola; 104 de auditoría sin hallazgos; presentación sin desbordes en ocho combinaciones. Marca de versión 0.7.0.

## Bloque 119 — El reporte de la jornada con dos gráficas (28-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.7.1.

**Qué cambió (D182).** `js/reportes.js`: el modelo del reporte ya no arma la gráfica de avance; la
vista previa y el PDF pintan sólo ejemplares por especie y distribución. `css/estilos.css`: fuera las
reglas de la barra de avance, que ya nadie usa. `README.md` y `FASE2-Y-TRASPASO.md` (sin la decisión
de las gráficas) al día. Marca 0.7.1. Pruebas: la vista previa trae dos gráficas con sus títulos y
ninguna barra de avance; el PDF no dice «Avance contra lo previsto».

**Verificación:** 898 comprobaciones sin errores de consola; 104 de auditoría sin hallazgos; presentación sin desbordes en ocho combinaciones. Marca de versión 0.7.1.

## Bloque 120 — Correcciones de la revisión de pantallas (29-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.7.2.

**Qué cambió (D183).** `index.html`: sin la leyenda del asterisco (acceso, Catálogos, Usuarios); texto
nuevo de Registrar jornada; la guía sin conexión con el estado oculto por omisión. `css/estilos.css`:
fuera `.nota-obligatorio`; la nota bajo «Entrar» con separación. `js/jornada-activa.js`: «Cambiar
jornada», sin etiqueta accesible distinta del texto. `js/folio.js` y `js/formulario.js`: el folio sin
«(simulado)». `js/formulario.js`: `aMedias()` y `resumenAMedias()` cuentan la especie tecleada, «Otra
especie» y las coordenadas escritas. `js/conexion.js`: la guía sólo muestra el aviso de iPhone; fuera
`listaSinSenal()`. `js/almacen.js`: fuera `estadoAlmacenamiento()`. `js/envio.js`: la cola dice cuántos
registros y de qué días, y sólo aparece si hay alguno. Marca 0.7.2. Pruebas ajustadas (folio, cola,
guía, botón, texto de la jornada). Nueva sección `ctx41`: sin leyenda en ninguna pantalla y nota
separada de «Entrar»; texto de Registrar jornada; «Cambiar jornada»; especie tecleada y coordenadas
escritas cuentan como árbol a medias y cancelar conserva lo escrito; formulario vacío no pregunta;
franja «Guardado» sin «(simulado)»; la guía con tres registros en cola de dos días.

**Verificación:** 908 comprobaciones sin errores de consola; 104 de auditoría sin hallazgos; presentación sin desbordes en ocho combinaciones. Marca de versión 0.7.2.

## Bloque 121 — Repositorio ordenado por carpetas (29-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.7.3.

**Qué cambió (D184).** Movidos con `git mv`: `datos/`, `docs/`, `herramientas/`, `assets/capas/` y
`assets/catalogos/`. Rutas al día en `index.html`, los cuatro generadores (salidas nuevas),
`pruebas/auditoria.py`, `datos/esquema.json`, `datos/MAPEO-CAMPOS.md`, `docs/FASE2-Y-TRASPASO.md`, los
comentarios de `js/` y el `README.md` (estructura reescrita por carpetas). Regenerados sin cambio de
datos: las tres capas, el catálogo de especies, `datos/DICCIONARIO-DATOS.md` y `js/esquema.js` (sólo
cambia la ruta en su encabezado). Nuevos `vendor/LICENCIAS.md` y `originales/LEEME.md`; `.gitignore`
con `__pycache__/`. Fuera del repositorio: `pruebas/AUDITORIA-BOTONES.html` y
`pruebas/MOCKUP-JORNADAS.html` a `historial/maquetas/`; `pruebas/prueba_base_vieja.py` y
`pruebas/prueba_datos_viejos.py` a `historial/pruebas-retiradas/`; las copias
`historial/2026-09-21_bloque1_cerrado`, `2026-09-21_bloque2_cerrado` y `2026-09-22-bloque19` a
`_to_delete/`. Marca 0.7.3.

**Verificación:** 908 comprobaciones sin errores de consola; 104 de auditoría sin hallazgos; presentación sin desbordes en ocho combinaciones. Marca de versión 0.7.3.

## Bloque 122 — Dos programas nuevos (29-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.7.4.

**Qué cambió (D185).** `js/datos-ficticios.js`: programas `p-palmeras` y `p-voluntariado`; encabezado
al día (los vehículos ya son de prueba). `js/config.js`: sello `2026-09-29-programas`, marca «Bloque
122». `js/demostracion.js`: una de cada diez jornadas de demostración va a cada programa nuevo, sin
consumir azar de más. `datos/esquema.json` y `datos/DICCIONARIO-DATOS.md`: los ids de arranque. Marca
0.7.4. Nueva sección `ctx42`: Iniciar jornada ofrece los cuatro programas; un teléfono con capturas y
el sello anterior recibe los dos nuevos y conserva lo capturado.

**Verificación:** 911 comprobaciones sin errores de consola; 104 de auditoría sin hallazgos; presentación sin desbordes en ocho combinaciones. Marca de versión 0.7.4.

## Bloque 123 — Organizaciones: alcaldías, PAOT, SOBSE y empresas (29-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.8.0.

**Qué cambió (D186).** Catálogo nuevo de organizaciones (`js/catalogos.js`, pestaña «Organizaciones»):
tipo, contrato o convenio y vigencia, obligatoria para empresas; SEDEMA no se desactiva. De arranque
(`js/datos-ficticios.js`): SEDEMA, PAOT, SOBSE y las 16 alcaldías. `js/usuarios.js`: campo
Organización (propone SEDEMA), área sólo en SEDEMA, sin Administración global fuera de SEDEMA,
coordinador de la misma organización, sin cambio de organización de quien coordina cabos, columna y
filtro de organización. `js/referencias.js`: `organizacionDe`, `esSedema`, `accesoOrganizacion`.
`js/sesion.js` y `js/app.js`: una organización desactivada o vencida deja fuera a sus cuentas, también
con la sesión abierta, y no se ofrecen en la entrada de prueba (que dice la organización de las de
fuera). `js/jornada-activa.js`: la jornada guarda `organizacion_id` de quien la inicia. `js/reportes.js`:
el cierre de una jornada de fuera oculta chófer y vehículo; el reporte dice «Organización que ejecuta»
y el contrato o convenio. `js/almacen.js`: `asignarOrganizacion()` al abrir deja en SEDEMA las cuentas y
jornadas sin organización. Se probó primero como migración 8 y pisaba lo que la 5 cambiaba en la misma
actualización; por eso corre al abrir y la base sigue en la versión 7. `js/espejo.js`: nota del campo.
`js/demostracion.js`: cuentas y jornadas de demostración en SEDEMA, sin cambiar sus totales.
`datos/esquema.json`: `usuarios.organizacion_id`, `jornadas.organizacion_id`, `catalogos.tipo_organizacion`,
`instrumento`, `vigente_hasta`; dominio `tipo_organizacion`; relaciones, condicionales, R-U05, R-C05 y
S-12. `datos/MAPEO-CAMPOS.md`, `datos/DICCIONARIO-DATOS.md`, `README.md` y `docs/FASE2-Y-TRASPASO.md`
(fila 14 y lo que debe entregar el SIA) al día. Marca 0.8.0. Nueva sección `ctx43` (21 comprobaciones).

**Verificación:** 932 comprobaciones sin errores de consola; 107 de auditoría sin hallazgos; presentación sin desbordes en ocho combinaciones. Marca de versión 0.8.0.

## Bloque 124 — Supervisión, informes y tabla por organización (29-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.8.1.

**Qué cambió (D187).** `js/indicadores.js`: `organizacionDe()`, filtro `organizacion` (jornadas,
árboles eliminados y editados, cabos asignados), `porOrganizacion` con tipo, la organización en la
lista de jornadas y en cada renglón del detalle. `js/supervision.js` e `index.html`: filtro
«Organización» sólo para la Administración, apartado «Por organización» cuando plantó más de una, y
la organización en las jornadas de fuera. `js/informes.js`: título y nombre de archivo con la
organización elegida, tabla «Por organización» en el PDF y columna «Organización que ejecuta» en el
CSV. `js/catalogos.js` e `index.html`: contrato o convenio obligatorio para empresas.
`js/demostracion.js`: Alcaldía Iztapalapa y una empresa de demostración, en una segunda pasada con su
propia semilla (lo de la Secretaría sale idéntico: mismas 574 jornadas y los mismos árboles); la
empresa entra y sale con los datos. `datos/esquema.json`: indicador «Por organización».
`README.md`, `docs/FASE2-Y-TRASPASO.md` y el diccionario al día. Marca 0.8.1. Nueva sección `ctx44`
(9 comprobaciones); `ctx21` ajustada a 12 cuentas y 10 cabos de demostración, y `ctx23` revisa los vehículos sólo en los reportes de la Secretaría.

**Verificación:** 941 comprobaciones sin errores de consola; 107 de auditoría sin hallazgos; presentación sin desbordes en ocho combinaciones. Marca de versión 0.8.1.

## Bloque 125 — Alta de cuentas por institución (29-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.8.2.

**Qué cambió (D188).** `index.html` y `js/usuarios.js`: el alta empieza por «Tipo de institución»
(cuatro fijos) y despliega «Institución» (o «Alcaldía», con las 16 sin repetir la palabra); «Agregar
otra…» pide el nombre de la institución nueva y la guarda con la cuenta en una sola operación
(`guardarJuntos`); «Nombre completo» en un campo; área sólo en SEDEMA; fuera de SEDEMA sólo perfil
Cabo y sin coordinador. `js/catalogos.js`: pestaña «Instituciones» sin «Agregar» ni «Eliminar», sólo
«Renombrar» y «Desactivar»; alcaldías fijas; sin contrato ni vigencia; `claveLibreDe()`.
`js/referencias.js`: `TIPOS_INSTITUCION`, `nombreOrganizacion()` antepone «Alcaldía», el acceso ya no
mira vigencia. `js/almacen.js`: `normalizar()` al abrir (sustituye a `asignarOrganizacion()`): institución
y nombre completo en las cuentas, institución en las jornadas, tipos, alcaldías y campos de antes en
las instituciones. `js/datos-ficticios.js`: 21 instituciones de arranque, cuentas con nombre completo.
`js/demostracion.js`: cabos de fuera sin coordinación. `js/util.js`: `nombreCompleto()` lee el campo
único. «Institución» en Supervisión, informes, CSV y reporte. Sello `2026-09-29-instituciones`.
`datos/esquema.json`, `datos/MAPEO-CAMPOS.md`, diccionario, `README.md` y `docs/FASE2-Y-TRASPASO.md` al
día. Marca 0.8.2. Secciones `ctx43` (instituciones, 18 comprobaciones) y `ctx44` (supervisión por
institución, 8) reescritas; el alta de ctx admin y la demostración de `ctx21` ajustadas.

**Verificación:** 937 comprobaciones sin errores de consola; 107 de auditoría sin hallazgos; presentación sin desbordes en ocho combinaciones. Marca de versión 0.8.2.

## Bloque 126 — Áreas de la Secretaría e instituciones desde Catálogos (30-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.8.3.

**Qué cambió (D189).** `js/datos-ficticios.js`: áreas DGSANPAVA, Oficina de la Secretaría, Sistema
de Información Ambiental y DGEIRA; cuentas de prueba en DGSANPAVA; `areasRetiradas`.
`js/almacen.js`: `completarCatalogos()` pasa las cuentas del área retirada a su sustituta, la quita y
renombra las áreas de arranque que nadie editó. `js/demostracion.js`: cuentas de la Secretaría en
DGSANPAVA. `index.html` y `js/usuarios.js`: sin «Agregar otra…» ni el campo de institución nueva; aviso
«una institución nueva se agrega en Catálogos › Instituciones». `js/catalogos.js`: «Agregar
institución» vuelve, con tipo (sin Alcaldía) y nombre; la clave la pone el sistema; al renombrar el
tipo no cambia. Sello `2026-09-30-areas`. Esquema, mapeo, diccionario y README al día. Marca 0.8.3.
`ctx43` ajustada (20 comprobaciones: agregar institución, alta sin «Agregar otra…», áreas). Las pruebas del reporte toman una jornada de la Secretaría: según el día, la primera de la lista podía ser de la alcaldía de demostración, sin apartado de vehículo, y la numeración de secciones cambiaba.

**Verificación:** 939 comprobaciones sin errores de consola; 107 de auditoría sin hallazgos; presentación sin desbordes en ocho combinaciones. Marca de versión 0.8.3.

## Bloque 127 — Una cuenta de prueba por tipo y reinicio de los datos de prueba (30-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.8.4.

**Qué cambió (D190).** `js/datos-ficticios.js`: siete cuentas de arranque (tres de la Secretaría y
un cabo por tipo de institución). `js/app.js`: la entrada de prueba ordena por Secretaría, perfil y
tipo de institución, con las cuentas de demostración en su grupo; aviso de reinicio.
`js/config.js`: sello `2026-09-30-usuarios` y `SELLO_REINICIO`. `js/almacen.js`: `reiniciar()` y el
caso `'reiniciado'` en `sembrarSiVacio()`. Pruebas: nueva sección `ctx45`; conteos de cuentas y
cabos ajustados; la prueba de vehículos de un teléfono anterior usa `sello-viejo`. Auditoría: siete
cuentas, área sólo en la Secretaría y la institución de cada cuenta en el catálogo. Marca 0.8.4.

**Verificación:** 944 comprobaciones sin errores de consola; 109 de auditoría sin hallazgos; presentación sin desbordes en ocho combinaciones. Marca de versión 0.8.4.

## Bloque 128 — Programas por institución y cierre de empresas privadas (30-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.8.5.

**Qué cambió (D191).** `js/datos-ficticios.js`: programas «Palmeras» y «Compensaciones».
`js/config.js`: `PROGRAMAS_POR_TIPO_INSTITUCION` y sello `2026-09-30-programas`. `js/referencias.js`:
`programasPara()`. `js/jornada-activa.js` y `js/jornadas.js`: iniciar y editar jornada ofrecen sólo los
programas de la institución; al iniciar se comprueba. `index.html` y `js/reportes.js`: el cierre de
una empresa privada oculta y deja vacíos Personal participante y Personal de apoyo. `js/almacen.js`:
`completarCatalogos()` renombra también los programas de arranque sin editar. Esquema, mapeo y
diccionario al día. Marca 0.8.5. Nueva sección `ctx46`; `ctx42` con los cinco programas.

**Verificación:** 950 comprobaciones sin errores de consola; 109 de auditoría sin hallazgos; presentación sin desbordes en ocho combinaciones. Marca de versión 0.8.5.

## Bloque 129 — Coordinación en cada institución, programas por tipo y cierre con personal sólo en SEDEMA (30-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.8.6.

**Qué cambió (D192).** `js/usuarios.js`: fuera de SEDEMA el perfil es cabo o coordinador; el cabo
elige coordinador de su misma institución y se valida. `js/config.js`: `PROGRAMAS_POR_TIPO_INSTITUCION`
para los cuatro tipos y sellos `2026-09-30b-coordinacion`. `js/referencias.js`: `programasPara()` da
todos a SEDEMA. `js/jornada-activa.js`: con un solo programa posible, viene elegido.
`js/datos-ficticios.js`: sin «Jornadas de voluntariado» (`programasRetirados`) y once cuentas.
`js/almacen.js`: `completarCatalogos()` retira los programas de arranque que ya no vienen.
`js/reportes.js`: el cierre de fuera oculta personal, apoyo, chófer y vehículo; el reporte dice la
institución que ejecuta también en SEDEMA y no imprime personal ni vehículo de fuera.
`js/app.js`: la entrada de prueba ordena las de fuera por tipo y perfil. `js/demostracion.js`:
cabos de Iztapalapa con su coordinador, sin personal en jornadas de fuera y Compensaciones en lugar
de voluntariado. Esquema, mapeo y diccionario al día. Marca 0.8.6. Nueva sección `ctx47`; `ctx42`,
`ctx43`, `ctx45` y `ctx46` ajustadas. Auditoría: once cuentas, coordinador de la misma institución y
Administración sólo en SEDEMA.

**Verificación:** 963 comprobaciones sin errores de consola; 111 de auditoría sin hallazgos; presentación sin desbordes en ocho combinaciones. Marca de versión 0.8.6.

## Bloque 130 — Quién usa cada programa, en Catálogos (30-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.8.7.

**Qué cambió (D193).** `js/datos-ficticios.js`: cada programa de arranque con `tipos_organizacion`.
`js/config.js`: sin `PROGRAMAS_POR_TIPO_INSTITUCION`; sello `2026-09-30c-programas` (no reinicia).
`js/referencias.js`: `programasPara()` lee el catálogo; `textoUsoPrograma()`. `js/almacen.js`:
`normalizar()` completa `tipos_organizacion` en los programas que no lo tienen. `js/catalogos.js` e
`index.html`: «Quién puede usarlo» con botones de los cuatro tipos al agregar o editar un programa, y
la columna «Quién lo usa» en la lista. Esquema (101 campos), mapeo y diccionario al día. Marca 0.8.7.
Nueva sección `ctx48`.

**Verificación:** 972 comprobaciones sin errores de consola; 111 de auditoría sin hallazgos; presentación sin desbordes en ocho combinaciones. Marca de versión 0.8.7.

## Bloque 131 — Demostración con todas las instituciones, perfiles y programas (30-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.8.8.

**Qué cambió (D194).** `js/demostracion.js`: tercera pasada `CUADRILLAS_INSTITUCIONES` con su semilla
y cuánto captura cada cuenta; seis cuentas de demostración nuevas; la institución de cada jornada
sale de la cuenta que la registra; los coordinadores sin coordinación corrigen lo suyo; vehículo
de respaldo para quien no tiene favoritos; texto del pie al día. Con el volumen nuevo salieron dos
fallas, corregidas: `js/supervision.js` descarta lo leído si mientras cargaba se salió o se cambió de
cuenta (antes pintaba los datos de la cuenta anterior); `js/indicadores.js`: «X de Y cabos
trabajaron» cuenta sólo cabos (con un coordinador que registra salía «4 de 3»). Marca 0.8.8. Nueva
sección `ctx49`; conteos de la demostración ajustados en `ctx21`, `ctx44` y `ctx45`.

**Verificación:** 980 comprobaciones sin errores de consola; 111 de auditoría sin hallazgos; presentación sin desbordes en ocho combinaciones. Marca de versión 0.8.8.

## Bloque 132 — Configuración de la Administración global (30-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.8.9.

**Qué cambió (D195).** `js/configuracion.js` (nuevo): tarjetas con resumen, Parámetros (de
`SRP.CONFIG`), Registro de cambios (bitácora de `usuario` y `catalogo`, filtros, paginador) y Acerca
del sistema. `index.html`: entrada «Configuración» en el menú; vistas `configuracion`, `parametros`,
`cambios` y `acerca`; «Configuración» para volver en Usuarios y Catálogos. `js/app.js`: menú, candado
de las vistas nuevas e inicio del módulo. `css/estilos.css`: tarjetas, valores y renglones del
registro. La fecha del registro se da en la hora del dispositivo, igual que la hora. Marca 0.8.9.
Nueva sección `ctx50`; las pruebas que entraban por Catálogos y Usuarios del menú pasan por
Configuración.

**Verificación:** 990 comprobaciones sin errores de consola; 111 de auditoría sin hallazgos; presentación sin desbordes en ocho combinaciones. Marca de versión 0.8.9.

## Bloque 133 — Catálogo de especies en Excel y carga masiva (30-09-2026)
Etapa 1. Estado: **cerrado**. Versión 0.9.0.

**Qué cambió (D196).** `js/excel.js` (nuevo): escribir .xlsx con `SRP.zip` y leer .xlsx (directorio
central y `DecompressionStream`) y CSV. `js/carga.js` (nuevo): plantilla, revisión, descarga de
problemas y carga en una transacción. `js/catalogos.js`: «Descargar en Excel» en Especies.
`index.html`: tarjeta y vista `carga`; botón del catálogo; «Cargas masivas» en el filtro del
Registro de cambios. `js/configuracion.js`: resumen de la tarjeta y la carga en el registro.
`js/permisos.js`: acción `carga.masiva`. `js/indicadores.js`: una jornada con `carga_id` no se cuenta
sin reporte. `js/jornada-activa.js`, `js/demostracion.js` y `js/espejo.js`: `carga_id`. Esquema
(campo `jornadas.carga_id` y entidad `carga` de la bitácora), mapeo y diccionario al día.
`css/estilos.css`: cifras y problemas de la revisión. Marca 0.9.0. Nueva sección `ctx51`; `ctx50`
con seis tarjetas.

**Verificación:** 1,004 comprobaciones sin errores de consola; 111 de auditoría sin hallazgos; presentación sin desbordes en ocho combinaciones. Marca de versión 0.9.0.

## Bloque 134 — «Lejos del resto» frente al más cercano y aprobar todos los puntos (01-10-2026)
Etapa 1. Estado: **cerrado**. Versión 0.9.1.

**Qué cambió (D197).** `js/jornadas.js`: `avisos()` mide «lejos» contra el árbol más cercano (sale
`mediana()`, sin uso); `pintarConciliacion()` muestra «Marcar los N como revisados» con dos o más
pendientes y permiso de editar; `marcarTodosRevisados()` con confirmación, bitácora y «Deshacer».
`index.html` y `css/estilos.css`: el botón en la conciliación. `js/configuracion.js`: texto del
parámetro. Marca 0.9.1. Nueva sección `ctx52`.

**Verificación:** 1,010 comprobaciones sin errores de consola; 111 de auditoría sin hallazgos; presentación sin desbordes en ocho combinaciones. Marca de versión 0.9.1.

## Bloque 135 — Buscar jornadas por nombre y filtrar por revisión (01-10-2026)
Etapa 1. Estado: **cerrado**. Versión 0.9.2.

**Qué cambió (D198).** `index.html`: campo `#jornada-buscar` en los filtros de Jornadas. `js/jornadas.js`:
`filtro.texto`, búsqueda por palabras en `cumpleFiltro()`, aviso de vacío con lo buscado y «Ver
todas» que limpia la búsqueda. Filtro `#jornada-revision` (`filtro.revision`): `pendientesDe()` calcula
si la jornada tiene puntos por revisar o no cuadra con lo previsto, y `cumpleRevision()` aplica la
opción elegida. Los dos campos van en `.campo-doble`, que se apila en teléfono. Marca 0.9.2. Nueva
sección `ctx53`.

**Verificación:** prueba.py 1016 comprobaciones, 0 fallas (ctx53: 6); auditoria.py 111, 0 hallazgos; revisar.py sin problemas.

## Bloque 136 — La carga masiva reconoce lo ya cargado y se puede deshacer (01-10-2026)
Etapa 1. Estado: **cerrado**. Versión 0.9.3.

**Qué cambió (D199).** `js/carga.js`: `huella()`, `existentes()` y `revisar(filas, existentes)`
(error «Ya está en el sistema…», cuenta `yaEstaban` en el resumen); `lotes()`, `pintarLotes()`,
`deshacer(lote)` y `archivoDe()`; `cargar` y `deshacer` envueltas con `SRP.util.proteger`; el campo
del archivo se vacía al leerlo. `index.html`: apartado «Cargas hechas» (`#carga-lotes`,
`#carga-lotes-vacio`). `js/configuracion.js`: «Carga masiva deshecha» en el Registro de cambios y la
tarjeta cuenta sólo las cargas. `css/estilos.css`: botón del lote y lote deshecho tachado. Marca
0.9.3. Nueva sección `ctx54`. Origen: auditoría integral del 01-10-2026, hallazgo H2.

**Verificación:** prueba.py 1029 comprobaciones, 0 fallas (ctx54: 13); auditoria.py 111, 0 hallazgos; revisar.py sin problemas.

## Bloque 137 — Filtros por especie, programa, alcaldía e institución, y paginador nuevo (01-10-2026)
Etapa 1. Estado: **cerrado**. Versión 0.9.4.

**Qué cambió (D200, D201).** `js/util.js`: `llenarInstituciones()`, `elegirInstitucion()`, `llenarLista()` y
`enumerar()`. `js/registros.js`: `filtro` con especie, programa, alcaldía, tipo e institución;
`filtroVacio()`, `orgDe()`, `especieDe()`, `llenarListas()`, `llenarInstituciones()` y `elegidos()`
(fichas y resumen). `js/jornadas.js`: `filtro` con alcaldía, tipo e institución; `orgDe()`,
`alcaldiasFiltro()` y `llenarListas()`. `js/catalogos.js`: buscador y `#cat-filtro-tipo` en
Instituciones, lista agrupada por tipo. `index.html`: los selectores nuevos en «Más filtros» de
Registros y Jornadas, `#caja-cat-filtro-tipo` y `#cat-buscar-etiqueta`. `css/estilos.css`:
`.fila-botones > .campo` sin margen inferior (Usuarios y Catálogos alineados). Marca 0.9.4. Nueva
sección `ctx55`; dos pruebas anteriores del acordeón al día. `pruebas/auditoria.py`: comprobación
nueva de que ningún id se repita en `index.html` (el filtro de tipo de Catálogos nació con el id del
selector del formulario y lo dejaba sin responder; se llama `#cat-filtro-tipo`).
Paginador (D201): `SRP.util.tamPagina()`, `paginasVisibles()`, `paginar(lista, pagina, clave)` y
`pintarPaginador()` con botones de página, «Atrás», «Siguiente» y «Resultados por página»;
`CONFIG.TAMANOS_PAGINA`; estilos `.paginador-num`, `.paginador-salto` y `.paginador-tamano`. Pruebas
de paginación de `ctx37` al día.

**Verificación:** prueba.py 1047 comprobaciones, 0 fallas (ctx55: 17; ctx37 con el paginador nuevo); auditoria.py 112, 0 hallazgos; revisar.py sin problemas.

## Bloque 138 — Listas de filtro que dependen de las demás y Supervisión con su alcance (01-10-2026)
Etapa 1. Estado: **cerrado**. Versión 0.9.5.

**Qué cambió (D202).** `js/util.js`: `facetas()`, `tipoDe()`; `llenarLista()` y
`llenarInstituciones()` conservan lo elegido; `paresPersonas()` dice el perfil de la coordinación y
la Administración. `js/registros.js`: `VALORES`, `cumpleListas()` y `llenarListas()` con facetas,
llamada en cada `aplicar()`. `js/jornadas.js`: `cumpleListas()` y listas con facetas (quién registró
sale de las jornadas, no de los árboles). `js/supervision.js`: `cumple()`, `alcaldiasDe()`,
`llenarFiltros()` con facetas en cada `pintar()`, filtro `tipo` (`#sup-tipo`). `js/indicadores.js` y
`js/informes.js`: el tipo de institución filtra y titula. `index.html`: «Quién registró» en cinco
pantallas, `#caja-sup-tipo`, «Todo» en `#cmb-sobre`. Marca 0.9.5. Nueva sección `ctx56`. Origen:
auditoría de filtros del 01-10-2026 (F1, F2, F6, F9, F10).

**Verificación:** prueba.py 1058 comprobaciones, 0 fallas (ctx56: 9; ctx19, ctx20, ctx21, ctx44 y ctx49 al día con las listas nuevas); auditoria.py 112, 0 hallazgos; revisar.py sin problemas.

## Bloque 139 — Sustituir un árbol perdido y duplicados a 4 m (01-10-2026)
Etapa 1. Estado: **cerrado**. Versión 0.9.6.

**Qué cambió (D203).** `js/config.js`: `DUPLICADO_M` 4 y `MOTIVOS_SUSTITUCION`. `js/permisos.js`:
`registro.sustituir`. `js/registros.js`: `sustituir()`, `elegirMotivo()`, `seguirSustitucion()`,
`filasSustitucion()`; `eliminar()` y `restaurar()` devuelven o vuelven a sustituir al original en la
misma transacción. `js/formulario.js`: `estado.sustitucion`, `sustituir()`, `guardarSustituto()`; los
cuatro campos nuevos en `registroPrevisto()`; el original fuera del aviso de duplicado.
`js/jornadas.js`: `tonoPunto()` y la opción en la tuerca del punto. `js/referencias.js`:
`motivoSustitucion()`. `js/indicadores.js`, `js/supervision.js`, `js/informes.js`: sustitutos por
motivo y dos columnas en el CSV. `js/croquis.js`: punto morado. `js/carga.js` y `js/demostracion.js`:
los campos nuevos en nulo. `index.html`: `#dlg-sustituir`, `#btn-detalle-sustituir`, leyenda.
`css/estilos.css`: `--sustituto`, `--sustituto-fondo`, `[data-tono="sust"]`, `.marca-sustituto`.
`datos/esquema.json` (cuatro campos, dominio `motivo_sustitucion`, estatus `sustituido`, acción
`SUSTITUIDO`, relación), `DICCIONARIO-DATOS.md` regenerado y `MAPEO-CAMPOS.md`. Marca 0.9.6. Nueva
sección `ctx57`; dos pruebas al día con 4 m.

**Pendientes anotados (Liber):** los dos bloques de filtros que el plan llamaba 139 y 140 siguen por
hacer, con otro número: Reportes y Galería con el patrón completo, programa en Jornadas, perfil y tipo
en Usuarios (F3, F4, F5, F11); y la misma zona de filtros en los cinco módulos (F7, F8). Además, tres
peticiones para después (M333–M335): agregar árboles a una jornada en otro día; que otro cabo
registre en la jornada que inició un cabo distinto; y el mapa de colonias prioritarias de su modelo de
priorización.

**Verificación:** prueba.py 1070 comprobaciones, 0 fallas (ctx57: 12; tres pruebas anteriores al día con «Sustituir» y la leyenda); auditoria.py 114, 0 hallazgos; revisar.py sin problemas.


## Bloque 140 — Cada árbol con su fecha, jornada de varios días y relevo de cabo (01-10-2026)
Etapa 1. Estado: **cerrado**. Versión 0.9.7.

**Qué cambió (D204).** `js/jornada-activa.js`: `capturista()`, `abiertas()` por quien registra (titular o
relevo), `fechaInicial()`, `fechaElegida`, `pintarCampoFecha()`; `preparar()` pone la fecha según la
jornada o la sustitución; la confirmación de «Jornada de otro día» y el aviso al entrar dicen que se
puede seguir en ella; franja y «Cambiar jornada» con los días y el relevo; `relevo_id` y `relevos` al
iniciar. `js/formulario.js`: «Fecha de plantación» con «Hoy», validada entre el inicio de la jornada y
hoy; `sustituir()` recibe la fecha; guardar exige `jornada.registrar`; la ficha de revisión la lleva en
su renglón. `js/registros.js`: «Fecha de la sustitución» en `#dlg-sustituir`; `restaurar()` conserva
la fecha. `js/jornadas.js`: `jornadasAlcance()` con todos los árboles de una jornada en relevo y
`personas`; filtro «Quién registró» por titular o autor; lista y ficha con los días, el relevo y la
fecha de cada punto de otro día; `guardarEdicion()` y `mover()` con la regla del día de inicio;
`candidatosRelevo()`, `abrirRelevo()`, `relevar()`. `js/permisos.js`: `relevar` (sólo coordinación),
`personasDe()`, `jornada.registrar`, `jornada.relevo`. `js/util.js`: `diasJornada()`, `textoDias()`,
`fechaEnJornada()`. `js/indicadores.js`: árboles por su fecha de plantación y por su autor; jornadas
del periodo por inicio o por árboles; `soloDe` para «Mi avance». `js/supervision.js`: «Quién registró»
por personas. `js/reportes.js`: «Días de la jornada», «Relevo de cabo» y columna «Fecha». `index.html`:
`#caja-fecha-arbol`, `#sustituir-fecha`, `#btn-jornada-relevo`, `#dlg-relevo`. `css/estilos.css`:
`.lista-nota`. `js/carga.js`, `js/demostracion.js`, `js/espejo.js`: campos nuevos. `datos/esquema.json`
(`relevo_id`, `relevos`, acción `RELEVO`, R-P04, R-P09, R-J02, R-J05, S-13, indicadores),
`DICCIONARIO-DATOS.md` regenerado, `MAPEO-CAMPOS.md`, README y FASE2 (fila 18). Marca 0.9.7. Nueva
sección `ctx58`; la prueba sintética de indicadores da a sus árboles la fecha de su jornada.

**Corrección de Liber:** todo lo capturado hasta hoy es ficticio; el hallazgo H1 de la auditoría
(datos reales en la versión de prueba) deja de ser urgente. `SELLO_REINICIO` sigue sin cambiar.

**Verificación:** prueba.py 1101 comprobaciones, 0 fallas (ctx58: 31; tres pruebas anteriores al día con la fecha de plantación y los campos del relevo; una espera más firme en ctx44); auditoria.py 114, 0 hallazgos; revisar.py sin problemas.

## Bloque 141 — La misma zona de filtros en todos los módulos y aviso del relevo (01-10-2026)
Etapa 1. Estado: **cerrado**. Versión 0.9.8.

**Qué cambió (D205).** `js/filtros.js` (nuevo): `SRP.zonaFiltros.crear()`, zona compartida con
buscar, atajos, «Un periodo», «Más filtros», listas dependientes, fichas y «Quitar filtros» con
deshacer. `js/reportes.js` y `js/galeria.js` la usan (`zona`, `filtro` como lectura de `zona.filtro`);
se retiran sus atajos y listas propios. `js/jornadas.js`: filtro de programa, `fichas()`,
`quitarFiltros()`. `js/supervision.js`: fichas, «Quitar filtros» con deshacer, «Más filtros:».
`js/indicadores.js`: «Un periodo». `js/usuarios.js`: perfil y tipo de institución, `cumpleListas()`,
`llenarFiltros()`. `js/util.js`: `pintarFichas()`. `js/jornada-activa.js`: `avisarRelevos()`;
`js/app.js`: lo llama al entrar y `confirmar()` acepta `soloAceptar`. `js/registros.js`: la fecha de
la sustitución queda fija cuando el árbol perdido es de hoy. `index.html`: `#pdf-filtros`,
`#galeria-filtros`, fichas y «Quitar filtros» en Jornadas y Supervisión, `#jornada-programa`,
`#usr-filtro-perfil`, `#usr-filtro-tipo`. `css/estilos.css`: `.filtros-usuarios`. `esquema.json`
(S-13 con el aviso), `DICCIONARIO-DATOS.md`, FASE2 (fila 18), README. Marca 0.9.8. Nueva sección
`ctx59`; `ctx58` comprueba los avisos del relevo; ocho pruebas anteriores al día con los atajos y
los textos nuevos.

**Verificación:** prueba.py 1122 comprobaciones; la corrida completa dio 1 falla, que era de la propia prueba (contaba 6 listas en «Más filtros» de Jornadas y ahora son 7, con programa): se corrigió y se comprobó aparte (ctx59: 17; ctx58: 35, con los avisos del relevo); auditoria.py 114, 0 hallazgos; revisar.py sin problemas.

## Bloque 142 — Colonias prioritarias para reforestar (01-10-2026)
Etapa 1. Estado: **cerrado**. Versión 0.9.9.

**Qué cambió (D206).** `herramientas/generar_capas.py`: capa `prioritarias` (sólo colonia, alcaldía y
prioridad). `assets/capas/capa-prioritarias.js` (nueva, generada, 1 MB). `js/prioritarias.js` (nuevo):
`de()`, `textoPunto()`, `contar()`, `resumen()`, `pintar()`, `control()`, `alternar()`. `js/mapa.js` y
`js/jornadas.js`: control de la capa bajo el mapa; la ficha dice en qué prioridad cayeron los árboles.
`js/formulario.js`: «Prioridad de reforestación de la colonia». `js/indicadores.js`: `prioridad` y la
columna del detalle. `js/supervision.js`: apartado y `pintarMapaPrioridad()`. `js/informes.js`: apartado
del PDF y columna del CSV. `js/jornada-activa.js`: el mapa vuelve a medirse tras iniciar la jornada.
`index.html`: `#mapa-prioritarias`, `#dato-prioridad`, `#jornada-prioritarias`, `#jornada-prioridad`,
dos scripts. `css/estilos.css`: `--pri-0` a `--pri-4`, `.pri-*`. `esquema.json` (capa, calculado,
indicador), `DICCIONARIO-DATOS.md`, FASE2 (fila 19), README, `originales/LEEME.md`. `pruebas/auditoria.py`
revisa la geometría de las cuatro capas. Marca 0.9.9. Nueva sección `ctx60`.

**Verificación:** prueba.py 1133 comprobaciones; la corrida completa dio 2 fallas, las dos de la propia prueba (contaba cuatro campos de lectura del punto y ahora son cinco, con la prioridad; y una espera corta en ctx21 con la base de demostración): corregidas y comprobadas aparte (ctx60: 11; ctx21: 27, 0 fallas); auditoria.py 114, 0 hallazgos; revisar.py sin problemas.

## Bloque 143 — La prioridad en la jornada y en todos los informes (01-10-2026)
Etapa 1. Estado: **cerrado**. Versión 0.9.10.

**Qué cambió (D207).** `js/prioritarias.js`: `deJornada()`, `textoJornada()`, `insignia()`,
`opcionesFiltro()`, `claveFiltro()`, `textoFiltro()`. `js/jornada-activa.js`: `#ini-prioridad` al
detectar la ubicación y la prioridad en la franja. `js/jornadas.js`: `prioridad` en `jornadasAlcance()`,
marca en la tarjeta, en el encabezado de la ficha y en cada punto, filtro `prioridad` con su ficha.
`js/reportes.js`: filtro y marca en la lista; el modelo del reporte lleva «Prioridad de
reforestación», «Árboles por prioridad de la colonia», la columna «Prioridad» y la nota.
`js/indicadores.js`, `js/informes.js`, `js/supervision.js`: prioridad de cada jornada en la tabla
del informe y en la lista. `index.html`: `#ini-prioridad`, `#jornada-filtro-prioridad`.
`css/estilos.css`: `.pri-insignia`. `esquema.json` (calculado), `DICCIONARIO-DATOS.md`, FASE2 (fila 19).
Marca 0.9.10. Nueva sección `ctx61`.

**Verificación:** prueba.py 1144 comprobaciones. Primera corrida: se detuvo en ctx32 porque la lista de Jornadas tardaba al cruzar de una vez los árboles de todas las jornadas con la capa; la prioridad de la jornada pasó a calcularse sólo cuando se pide. Segunda corrida completa: 6 fallas, todas de pruebas que esperaban lo de antes (una lista más en «Más filtros», la columna «Prioridad» en la tabla de ejemplares, el encabezado de la ficha), puestas al día y comprobadas aparte (ctx25, ctx39, ctx59 y ctx61 en 0 fallas); auditoria.py 114, 0 hallazgos; revisar.py sin problemas.

## Bloque 144 — Paleta de prioridades (01-10-2026)
Etapa 1. Estado: **cerrado**. Versión 0.9.11.

**Qué cambió (D208).** `css/estilos.css`: variables `--p0` a `--p4` con la paleta que fijó Liber, en
lugar de `--pri-0` a `--pri-4`; `.pri-nivel-0` a `4` las usan. `js/prioritarias.js`: comentario al día.
`pruebas/prueba.py`: ctx60 comprueba los cinco colores. Marca 0.9.11.

**Verificación:** cambio sólo de colores: ctx60 (11) y ctx61 (11) en 0 fallas; auditoria.py 114, 0 hallazgos; revisar.py sin problemas. No se repitió la corrida completa (la última, del bloque 143, 1144 comprobaciones).

## Bloque 145 — Controles de la capa de prioridades sobre el mapa (01-10-2026)
Etapa 1. Estado: **cerrado**. Versión 0.9.12.

**Qué cambió (D209).** `js/prioritarias.js`: `control(mapa, { grupo, leyenda, interruptor, interactiva })`
arma sobre el mapa un botón de capas con su panel (interruptor, cinco niveles y opacidad); el ajuste
se guarda por grupo de mapas en `srp_capa_prioritarias`. `js/iconos.js`: icono `capas`. `js/mapa.js`,
`js/jornadas.js`, `js/supervision.js`: usan el control. `css/estilos.css`: `.pri-capas…`,
`.pri-sin-N`. `index.html`: sale la casilla de debajo del mapa. `pruebas/prueba.py`: ctx60 al día.

**Verificación:** se probó junto con el bloque 146 (una sola corrida completa): prueba.py 1167 comprobaciones, 0 fallas; auditoria.py 116, 0 hallazgos; revisar.py sin problemas.

## Bloque 146 — Origen de la jornada: programada o pedido especial (01-10-2026)
Etapa 1. Estado: **cerrado**. Versión 0.9.13.

**Qué cambió (D210).** Nuevo `js/pedido.js` (`SRP.pedido`): el bloque de campos «Origen de la jornada»
(el mismo en «Iniciar jornada» y «Editar jornada»), su lectura y validación, la marca de las tarjetas
y el filtro «Origen». `js/jornada-activa.js`: `iniciarJornada()` guarda `origen`, `solicitante_id`,
`solicitante_otro` y `pedido_descripcion`; la franja lo dice. `js/jornadas.js`: edición, tarjeta,
encabezado de la ficha y filtro. `js/reportes.js`: tarjeta, filtro y dos renglones en el reporte.
`js/indicadores.js`: `pedidos` (jornadas, árboles y solicitantes), filtro `origen` y tres columnas
en el detalle. `js/supervision.js` y `js/informes.js`: filtro, apartado «Pedidos especiales» y CSV.
`js/util.js`: `llenarLista` acepta un orden propio. `js/carga.js` y `js/demostracion.js`: las
jornadas nacen con el origen (la demostración trae pedidos de SOBSE, de una alcaldía y de una
instancia fuera del catálogo). `js/espejo.js`, `datos/esquema.json` (cuatro campos, dominio
`origen_jornada`, relación, R-J06, S-14), `DICCIONARIO-DATOS.md`, `MAPEO-CAMPOS.md`, `README.md`,
FASE2 (fila 20). No se pide oficio ni folio. Marca 0.9.13. Nueva sección `ctx62` (17 comprobaciones).
Pendiente anotado: M343, marcar las especies frutales en el catálogo.

**Verificación:** prueba.py 1167 comprobaciones. Primera corrida completa: 6 fallas, todas de pruebas que esperaban lo de antes (una lista más en «Más filtros», cuatro campos más en el espejo de la jornada, tres columnas más en el CSV), puestas al día. Segunda corrida completa: 0 fallas; auditoria.py 116, 0 hallazgos; revisar.py sin problemas.

## Bloque 147 — El panel de la capa cabe en el teléfono y auditoría de CSS (01-10-2026)
Etapa 1. Estado: **cerrado**. Versión 0.9.14.

**Qué cambió (D211).** `css/estilos.css`: `.pri-capas` en fila (el panel al lado del botón),
`.pri-capas-niveles` en dos columnas, `.pri-capas-opacidad` en un renglón, filas de 34 px.
`js/prioritarias.js`: al abrir, el panel toma como máximo el alto y el ancho del mapa.
`pruebas/prueba.py`: ctx60 comprueba que el panel cabe a 390 y a 320 px de ancho. Nueva
`pruebas/auditoria_css.py` (sólo lee). Pendientes anotados: M345, limpieza de la hoja. Marca 0.9.14.

**Verificación:** cambio de estilos del panel: ctx60 (18) en 0 fallas; auditoria.py 116, 0 hallazgos; revisar.py sin problemas. No se repitió la corrida completa (la última, del bloque 146, 1167 comprobaciones, 0 fallas). auditoria_css.py: norma dura, 14 hallazgos (selectores declarados dos veces, anteriores a este bloque).

## Bloque 148 — Limpieza de la hoja de estilos (01-10-2026)
Etapa 1. Estado: **cerrado**. Versión 0.9.15.

**Qué cambió (D212).** `css/estilos.css`: tokens nuevos (`--e-15`, `--e-25`, `--t-xxs`, `--radio-chico`,
`--radio-min`, `--radio-grande`, escala `--z-*`, `--dur-rapida`, `--dur-media`); 41 espacios, 18 radios,
4 tamaños de letra, 17 capas y 6 transiciones pasan a token; fuera `.aviso-envio`, `.campo-doble-fijo`
y `.filtros-fila` (siete reglas); lo propio de `.barra-jornada .btn` y `.franja-jornada-acciones .btn`
va en su regla; se unen `.btn-cancelar` y `.btn-peligro-linea`, `.jornada-titulo-caja` y `.jornada-datos`,
y los `thead` ocultos de las tablas en teléfono. `pruebas/auditoria_css.py`: criterios afinados (grupo
más caso propio, em relativos, bloques idénticos sólo del mismo componente) y código de salida;
`pruebas/auditoria.py` la corre. `README.md`. Marca 0.9.15.

**Verificación:** estilos calculados de todos los elementos comparados antes y después en 114 pantallas (164,226 elementos): sólo cambian los ajustes previstos, de 1 px o menos, y radios de píldora equivalentes; ningún cambio por orden de reglas. prueba.py 1168 comprobaciones, 0 fallas; auditoria.py 117, 0 hallazgos (incluye auditoria_css.py: norma de la hoja, 0 hallazgos); revisar.py sin problemas.

## Bloque 149 — Sin conexión: versión completa, pendientes y árbol a medias (02-10-2026)
Etapa 1. Estado: **cerrado**. Versión 0.9.16.

**Qué cambió (D213).** `sw.js`: si la red trae una versión distinta de la del worker, sirve la página
guardada; guarda los tres iconos del manifiesto. `js/conexion.js`: `buscarVersionNueva()` (pregunta la
versión publicada y registra su worker), `aplicarVersionNueva()` (recarga cuando no interrumpe).
`js/envio.js`: `enviar()` marca el envío en curso antes de cualquier espera (`_enviar()` hace el trabajo)
y refresca el indicador también sin señal. `js/formulario.js`: `guardarBorrador()`, `recuperarBorrador()`,
`quitarBorrador()`; `limpiar(conservarBorrador)`. `js/jornada-activa.js`: recupera el borrador al preparar
«Nuevo registro». `js/app.js`: `mostrarVista(nombre, desdeHistorial)` anota la sección en el historial y
atiende «atrás». `datos/esquema.json`: clave `srp_borrador_arbol` y reglas S-15 a S-18; diccionario y
`js/esquema.js` regenerados. `docs/FASE2-Y-TRASPASO.md`: filas 21 a 24. `pruebas/prueba.py`: ctx63. Marca 0.9.16.

**Verificación:** prueba.py 1182 comprobaciones, 0 fallas (ctx63, 14 nuevas: versión nueva incompleta y completa, indicador sin señal, borrador, «atrás», folio único al volver la señal, iconos en caché); auditoria.py 117, 0 hallazgos; revisar.py sin problemas. La prueba del doble toque en «Guardar» da el segundo toque en el mismo instante que el primero, sin depender de la posición del botón.

## Bloque 150 — Lo que se descarga: tabla sin fórmulas, Roboto en el PDF y totales que suman (02-10-2026)
Etapa 1. Estado: **cerrado**. Versión 0.9.17.

**Qué cambió (D214).** `js/informes.js`: la tabla CSV antepone un apóstrofo a los textos que empiezan como
fórmula; el informe se escribe con Roboto; «Árboles por jornada» con punto decimal; un título de sección
no se queda solo al pie de la página. `js/reportes.js`: `leerFuentes()` y `ponerFuentes(doc)` incrustan
Roboto (normal, negrita y cursiva) en el informe y en el reporte de la jornada; sin los archivos, sale con
Helvetica. `js/util.js`: `formatearFechaHora()` da «02-OCT-2026, 12:07 h». `js/indicadores.js`: los
eliminados se asignan al periodo por día local; en la serie, cada jornada cuenta en la casilla de su
primer árbol del periodo. `js/supervision.js`: punto decimal en el promedio. `sw.js`: guarda las tres
tipografías TTF. `vendor/fuentes/`: `roboto-regular.ttf`, `roboto-bold.ttf`, `roboto-italic.ttf` y
`Roboto-OFL.txt`; `vendor/LICENCIAS.md` al día. `pruebas/prueba.py`: ctx64. Marca 0.9.17.

**Verificación:** prueba.py 1190 comprobaciones, 0 fallas (ctx64, 8 nuevas: serie que suma, CSV sin
fórmulas, Roboto incrustada en informe y reporte, sello, eliminados por día local); auditoria.py 117,
0 hallazgos; revisar.py sin problemas. Tres comprobaciones anteriores dependían de esperas fijas o del
orden de dos árboles guardados en el mismo instante y fallaban de forma intermitente en un equipo más
lento, también con la versión 0.9.16: ahora esperan el resultado (guardado del árbol y relevo en los
bloques 140 y 141, tabla de Usuarios) o comparan sin depender del orden (prioridad por punto).

## Bloque 151 — Jornadas y reporte: un solo inicio, reporte vigente y sustitución que cierra (02-10-2026)
Etapa 1. Estado: **cerrado**. Versión 0.9.18.

**Qué cambió (D215).** `js/jornada-activa.js`: `iniciarJornada()` no guarda dos veces (`guardarJornadaNueva()`
hace el alta); `cambiarEstatus()` anula `reporte_en` al reabrir; `reabrirParaSustituto()` pregunta antes de
reabrir y `volverACerrar()` cierra de nuevo. `js/reportes.js`: `aceptar()` ya no fija `reporte_en`;
`marcarGenerado()` lo fija al entregar el PDF; `caducar()` devuelve las escrituras que lo anulan.
`js/registros.js`: eliminar y restaurar anulan el reporte de la jornada; la sustitución en jornada cerrada
pasa por la pregunta. `js/formulario.js`: editar un árbol anula el reporte de su jornada; `sustituir()`
recuerda la jornada reabierta y `cerrarReabierta()` la cierra al guardar, al cancelar o al salir.
`js/jornadas.js`: mover un árbol anula el reporte de las dos jornadas. `datos/esquema.json` y
`js/espejo.js`: regla de `reporte_en`; diccionario y `js/esquema.js` regenerados.
`docs/FASE2-Y-TRASPASO.md`: fila 25. `pruebas/prueba.py`: ctx65. Marca 0.9.18.

**Verificación:** prueba.py 1200 comprobaciones, 0 fallas (ctx65, 10 nuevas: un solo inicio con dos toques,
vista previa que no marca, reporte generado al entregar, reporte sin vigencia al eliminar un árbol,
pregunta antes de reabrir, cierre al cancelar y al guardar el sustituto); auditoria.py 117, 0 hallazgos;
revisar.py sin problemas. La pregunta de la sustitución vive en el módulo de la jornada: en
`js/registros.js` sigue sin haber confirmaciones (D139).

## Bloque 152 — Pruebas en cualquier equipo, textos al día y accesibilidad de los mapas (02-10-2026)
Etapa 1. Estado: **cerrado**. Versión 0.9.19.

**Qué cambió (D216).** `pruebas/prueba.py`, `auditoria.py` y `revisar.py`: sin rutas fijas; `SRP_BASE` y
`SRP_SALIDA`; `pruebas/requisitos.txt`. `README.md`: sección «Pruebas» con bibliotecas y tiempos reales, y
nombres de pantalla. `js/jornada-activa.js`: la fecha máxima se pone cada vez que se muestra «Iniciar
jornada». `js/supervision.js`: los dos mapas pasan de imagen a grupo con etiqueta. `css/estilos.css`: área
sensible del indicador de conexión. `js/demostracion.js`: aviso de carga al día. `datos/esquema.json`:
cinco catálogos; diccionario y `js/esquema.js` regenerados. Comentarios sin nombres propios en
`js/app.js`, `config.js`, `formulario.js`, `iconos.js`, `indicadores.js`, `reportes.js` e `index.html`.
`pruebas/prueba.py`: ctx66. Marca 0.9.19.

**Verificación:** las tres pruebas se corrieron desde una copia del proyecto en otra carpeta (con un
espacio en la ruta) y otro puerto: prueba.py 1204 comprobaciones, 0 fallas (ctx66, 4 nuevas: fecha
máxima, área de toque del indicador, mapas como grupo); auditoria.py 117, 0 hallazgos; revisar.py sin
problemas.

## Bloque 153 — Catálogo propio de solicitantes de pedidos especiales (02-10-2026)
Etapa 1. Estado: **cerrado**. Versión 0.9.20.

**Qué cambió (D217).** `js/datos-ficticios.js`: 20 solicitantes de arranque (16 alcaldías sin la palabra,
SOBSE, SEGIAGUA, Jefatura de Gobierno, Diputadas y diputados). `js/referencias.js`: `TIPOS_SOLICITANTE`,
`nombreSolicitante()`, `ordenSolicitantes()`. `js/pedido.js`: «Quién lo solicita» sale del catálogo de
solicitantes, agrupado por tipo. `js/catalogos.js` e `index.html`: pestaña «Solicitantes» con buscador,
filtro por tipo, alta, edición, desactivación y eliminación sin uso; campo «Tipo de solicitante».
`js/almacen.js` `normalizar()`: la jornada cuyo solicitante era una institución pasa a su solicitante o
queda como «Otra instancia». `js/config.js`: sello `2026-10-02-solicitantes`. `js/configuracion.js`,
`js/espejo.js`, `js/demostracion.js`: textos e ids al día. `datos/esquema.json`: seis catálogos, dominio
`tipo_solicitante`, campo `catalogos.tipo_solicitante`, relación de `jornadas.solicitante_id`, R-C06, R-J06
y S-14; diccionario y `js/esquema.js` regenerados; `datos/MAPEO-CAMPOS.md`. `README.md` y
`docs/FASE2-Y-TRASPASO.md` (fila 20). `pruebas/prueba.py`: ctx62 al día y ctx67. Marca 0.9.20.

**Verificación:** prueba.py 1216 comprobaciones, 0 fallas (ctx67, 12 nuevas: solicitantes de arranque,
pestaña, búsqueda y filtro, alta con validación, lista agrupada, edición, uso y desactivación,
eliminación, paso de las jornadas de antes y llegada del catálogo a un teléfono con capturas);
auditoria.py 115, 0 hallazgos (sin las dos comparaciones de capas contra `originales/`, que la copia de
prueba no trae); auditoria_css.py 0 hallazgos; revisar.py sin problemas.

## Bloque 154 — Registrar viendo la jornada: editarla desde la franja, sus árboles en el mapa y aviso al llegar a lo previsto (02-10-2026)
Etapa 1. Estado: **cerrado**. Versión 0.9.21.

**Qué cambió (D218).** `index.html`: `#btn-franja-editar` en la franja de la jornada activa, `#mapa-plantados`
bajo el mapa de registro, `#confirmacion-completa` en la confirmación de guardado y `dialogo-pie-doble` en el
pie de la ficha del registro. `js/jornadas.js`: `abrirEditar(jornada, desdeRegistro)` y `guardarEdicion()`
trabajan sobre `enEdicion`; desde «Nuevo registro» repintan la franja en lugar de abrir la ficha.
`js/mapa.js`: `pintarPlantados()`, `elegirPlantado()` y `pintarRenglonPlantados()` dibujan los árboles de la
jornada como puntos con etiqueta y acceso a su ficha; el marcador de gota va siempre encima.
`js/jornada-activa.js`: `preparar()` pinta los puntos (al corregir, los demás de la jornada) y la franja
resalta lo previsto cumplido o cuántos van de más. `js/formulario.js`: `confirmarGuardado()` recibe lo previsto
cuando el árbol guardado lo completa. `js/registros.js`: eliminar o restaurar desde «Nuevo registro» pone al
día franja y mapa; la fecha de la sustitución ya no se bloquea. `js/app.js`: tocar un campo de fecha con
«Hoy» abre el calendario. `js/reportes.js`: sin la gráfica «Ejemplares por especie»; la sección 6 es
«Distribución de las especies». `css/estilos.css`: puntos y renglón del mapa, aviso de jornada completa,
pie doble, fecha sin botón de calendario y botones de la franja en teléfono; fuera las reglas de las barras.

**Verificación:** prueba.py 1240 comprobaciones (ctx68, 24 nuevas: botón de la franja, puntos y su
etiqueta, «Ver», edición sin salir, aviso de jornada completa, pie de la ficha, fecha de la sustitución).
La corrida completa dio 1 falla, ajena al bloque: la prueba del buscador de Catálogos leía la etiqueta a
un tiempo fijo; ahora espera a verla, igual que la del reinicio por sello, y cada una pasó varias veces
seguidas corrida aparte. No se repitió la corrida completa después de ese ajuste. auditoria.py 118, 0
hallazgos; revisar.py sin problemas. El bloque se montó sobre los Bloques 152 y 153, cerrados el mismo
día en otra sesión: los cambios se fusionaron archivo por archivo y la corrida se hizo sobre el resultado.
Queda anotado M369 (los cabos descargan sus fotografías), pendiente.

## Bloque 155 — Listas que se ordenan, sustituciones a la vista, varios coordinadores por cabo y mapa de colonias intervenidas (02-10-2026)
Etapa 1. Estado: **cerrado**. Versión 0.9.22.

**Qué cambió (D219).** `js/util.js`: `ordenLista()`, `ordenar()` y `pintarOrden()`; `index.html`: barra
`lista-barra` con `#jornadas-orden`, `#registros-orden`, `#pdf-orden` y `#galeria-orden`. `js/jornadas.js`,
`js/registros.js`, `js/reportes.js` y `js/galeria.js` ordenan su lista con ellas; la tarjeta de la jornada
suma la cifra de sustituciones. `datos/esquema.json`: `usuarios.coordinadores_ids` (uuid[]) en lugar de
`coordinador_id`, con sus reglas y relación; `js/esquema.js` y `DICCIONARIO-DATOS.md` regenerados.
`js/almacen.js`: `normalizar()` pasa el campo anterior a la lista. `js/usuarios.js`: lista de botones
`#usr-coordinadores`, validación, bitácora y etiquetas «Cargo» y «Perfil de captura». `js/permisos.js`,
`js/indicadores.js`, `js/jornadas.js` (relevo), `js/demostracion.js` y `js/datos-ficticios.js` leen la
lista. `js/prioritarias.js`: `de()` devuelve el id de la colonia y `pintar()` acepta `intervenidas`;
`js/indicadores.js` cuenta los árboles por colonia y `js/supervision.js` pinta sólo esas colonias.
`css/estilos.css`: barra de orden y rejilla de seis cifras (cuatro chicas por renglón; de dos en dos en
teléfono). `js/datos-ficticios.js`: solicitante «Oficina de la Secretaría»; `js/referencias.js`: las
dependencias antes que las alcaldías y ese solicitante primero; `js/pedido.js`: descripción obligatoria;
`js/config.js`: sello de datos `2026-10-02b-oficina`.

**Verificación:** prueba.py 1257 comprobaciones, 0 fallas (ctx69, 16 nuevas: orden en Jornadas y Registros,
cifra de sustituciones, etiquetas de Usuarios, cabo con dos coordinadores y su alcance, paso del campo
anterior a la lista, mapa con sólo la colonia intervenida; más la descripción obligatoria del pedido en
ctx62); auditoria.py 118, 0 hallazgos; revisar.py sin problemas.

## Bloque 156 — El reporte en la ficha de la jornada, fotografías del cabo y capa de prioridad apagada en campo (02-10-2026)
Etapa 1. Estado: **cerrado**. Versión 0.9.23.

**Qué cambió (D220).** `index.html`: fuera la pestaña «Reportes» y `#vista-reportes`; `#jornada-reporte` en
«Más filtros» de Jornadas; `#galeria-nota`. `js/reportes.js`: sin lista ni zona de filtros; conserva el
cierre, la vista previa y el PDF, y al entregar refresca Jornadas. `js/jornadas.js`: `irAlReporte()` abre
el cierre en el sitio; filtro `reporte` (`claveReporte()`, ficha, resumen de «Más filtros»); insignia
`insignia-reporte` en la tarjeta. `js/app.js`: una sección que no existe lleva a Jornadas.
`js/permisos.js`: el cabo tiene `galeria`; `js/galeria.js`: nota y regreso según el alcance.
`js/prioritarias.js`: en campo la capa arranca apagada (clave `srp_capa_prioritarias_2`),
`coloniasDe()`, y `pintar()` rehace la capa cuando cambian las colonias; `js/mapa.js` y `js/jornadas.js`
le dan las colonias de la jornada. `js/mapa.js`: el encuadre de los árboles espera a que el mapa esté a
la vista. `css/estilos.css`: fuera las reglas de la tarjeta de Reportes.

**Verificación:** prueba.py 1256 comprobaciones (ctx70, 13 nuevas: reporte desde la ficha, tarjeta y filtro
«Reporte», fotografías del cabo; y las pruebas que dependían de la lista de Reportes, reescritas sobre
Jornadas). La corrida completa dio 1 falla, de una prueba que contaba cinco listas «Quién registró» (ahora
son cuatro); se ajustó y pasó corrida aparte. revisar.py pedía la vista Reportes: ahora revisa las
fotografías del cabo, y pasa sin problemas. auditoria.py 118, 0 hallazgos. No se repitió la corrida completa
después de esos dos ajustes de prueba.


## Bloque 157 — Origen de la jornada obligatorio, tarjeta de jornada con avance y «Nuevo registro» compacto (03-10-2026)
Etapa 1. Estado: **cerrado**. Versión 0.9.24.

**Qué cambió (D221, D222, D223).** `js/jornada-activa.js`: la franja lleva `franja-jornada-avance` (cuántos van y su
barra) y, en teléfono, «Ver detalle» (`pintarDetalle()`) para fecha, lugar, programa, pedido, prioridad y
pasos. `js/formulario.js`: la ficha del punto (`#campo-punto`) aparece sólo con punto; en la revisión de un
árbol nuevo con avisos el botón dice «Guardar de todos modos»; si quedó lejos, el mapa pinta los demás
árboles (`revision-otro`) y se ofrece «Cambiar jornada» (`#btn-resumen-cambiar`). `js/app.js` y
`js/conexion.js`: el aviso de iPhone sale al entrar, no al primer guardado. `js/prioritarias.js`: la leyenda
dice sólo los niveles que el mapa pinta. `css/estilos.css`: ficha del punto en un renglón, zona de
fotografía del alto de un botón y sin nombre de archivo, comentarios de un renglón que crece. `js/jornadas.js`: la tarjeta de la lista lleva una línea de avance
(`jornada-avance`: registrados de previstos, «completa», especies), su barra (`jornada-barra`, un SVG: la
política de seguridad no admite estilos en línea), el estado con la hora de cierre y «Reporte: fecha y
hora» (`cuandoCorto()`), programa y, para quien ve jornadas de otros, el responsable; las marcas
(`jornada-marcas`) salen sólo cuando hay algo: por revisar, lo que no cuadra con lo previsto,
sustituciones y «Sin reporte todavía». Fuera las seis cajas de cifras. `js/prioritarias.js`: la tarjeta dice
«Colonia de prioridad…». `js/pedido.js`: «Pedido especial · Solicita: …», y una alcaldía se nombra con su
tipo. `css/estilos.css`: estilos de la tarjeta; fuera la rejilla de cifras. `js/pedido.js`: la lista de origen abre sin elegir («Seleccione el origen») al
iniciar una jornada, lleva asterisco y `errores()` la exige; al editar conserva el origen de la jornada.
`docs/FASE2-Y-TRASPASO.md`: el alcance de la coordinación nombra `coordinadores_ids`.

**Verificación:** prueba.py 1265 comprobaciones, 0 fallas (ctx71, 8 nuevas: franja compacta y su detalle,
ficha del punto, guardado directo, revisión de un árbol lejos, revisión al corregir; ctx62, el origen sin
elegir; y las pruebas de la tarjeta, la franja y la leyenda, adaptadas). Las fallas se imprimen ahora en
cuanto ocurren, y dos esperas fijas pasaron a esperar su condición. auditoria.py 118, 0 hallazgos;
auditoria_css.py 0; revisar.py sin problemas. No probado en iPhone real.

## Bloque 158 — Perfil Directivo, de sólo lectura (03-10-2026)
Etapa 1. Estado: **cerrado**. Versión 0.9.25.

**Qué cambió (D224).** `js/permisos.js`: `SRP.PERFILES.DIRECTIVO` (sin registrar, editar, eliminar, relevar,
catálogos ni cuentas; con fotografías); `de()` da alcance `institucion` al directivo de fuera de la
Secretaría y `alcanza()` lo resuelve por la institución de la jornada o de quien capturó.
`js/reportes.js`: `descargar()` y vista previa de sólo lectura («Descargar PDF», sin «Corregir datos de
cierre»); `entregar()` no marca el reporte ni escribe historial en ese caso. `js/jornadas.js`: sin permiso
sobre la jornada, el botón es «Descargar reporte» y sólo aparece si ya hay reporte; «Revisar puntos» es
de quien puede modificarla. `js/indicadores.js`, `js/informes.js`, `js/registros.js`, `js/supervision.js`,
`js/app.js`: textos y cuadrillas del alcance por institución; el directivo entra a Supervisión.
`js/datos-ficticios.js`: cuentas `u-dir-1` (Secretaría) y `u-dir-alc` (alcaldía); `SELLO_DATOS`
`2026-10-03-directivo`.

**Verificación:** prueba.py 1274 comprobaciones, 0 fallas (ctx72, 9 nuevas: lo que el directivo ve y lo que
no puede, la descarga del reporte sin escribir, el alcance por institución y el catálogo de perfiles; y las
pruebas que contaban cuentas y perfiles, al día con las trece cuentas y los cuatro perfiles).
auditoria.py 118, 0 hallazgos; auditoria_css.py 0; revisar.py sin problemas. No probado en iPhone real.

## Bloque 159 — Revisión del modelo de datos: campos, etiquetas y diccionario (03-10-2026)
Etapa 1. Estado: **cerrado**. Versión 0.9.26. Sólo documentación y auditoría: la aplicación no cambia.

**Qué se revisó.** Una base de datos con cinco tablas (`plantaciones` 30 campos, `usuarios` 13, `catalogos`
20, `bitacora` 9, `jornadas` 41: 113 campos) y 16 dominios. Lo que el sistema guarda coincide con
`datos/esquema.json` campo por campo, con sus llaves e índices; el diccionario está regenerado.

**Qué se corrigió.** `datos/esquema.json`: «Personal participante» (decía «Personal de SEDEMA
participante»), «Registrar árbol» (decía «Registrar faltante») y la tarjeta del reporte; versión del esquema
2026-10-03. `datos/MAPEO-CAMPOS.md`: la tabla de la jornada lleva la columna «Etiqueta en pantalla» (no la
tenía) y la de la bitácora dice las nueve acciones y las cinco entidades (decía cinco y cuatro).
`pruebas/auditoria.py`: seis comprobaciones nuevas —el mapeo nombra todos los campos de cada tabla, y
cada etiqueta del mapeo es la que la pantalla dice—.

**Verificación:** auditoria.py 124 comprobaciones, 0 hallazgos; auditoria_css.py 0. La corrida completa de
prueba.py no se repitió: no cambió código de la aplicación (la última, del bloque 158, 1274 y 0 fallas).

## Bloque 160 — Cada catálogo en su tabla (03-10-2026)
Etapa 1. Estado: **cerrado**. Versión 0.9.27. Base del teléfono, versión 8.

**Qué cambió (D225).** `js/almacen.js`: diez tablas (`ALMACENES`); `TABLA_DE_TIPO`, `TABLAS_CATALOGO` y
`CAMPOS_CATALOGO`; `catalogos()`, `catalogo(id)`, `guardarCatalogo()`, `borrarCatalogo()`, `ponerCatalogo()` y
`quitarCatalogo()`; migración 8, que reparte la tabla única; `rehacerConservando()` reparte también lo de una
base anterior; `normalizar()`, `completarCatalogos()` y `sembrar()` escriben en la tabla de cada catálogo.
`js/referencias.js`: lee los seis catálogos y `usosDe('catalogos')` cuenta contra las seis tablas.
`js/catalogos.js` y `js/demostracion.js`: guardan y eliminan con las funciones nuevas.
`datos/esquema.json`: seis tablas en lugar de una, relaciones y reglas al día; `datos/MAPEO-CAMPOS.md`,
`README.md` y `docs/FASE2-Y-TRASPASO.md` (fila 26). `herramientas/generar_diccionario.py`: el borrador de
PostgreSQL dice que las tablas son las mismas en ambos lados.

`js/almacen.js` abre además en dos pasos una base anterior a la versión 7 (`versionActual()`, `subirA()`):
primero la lleva a la 7 y después reparte los catálogos, porque retirar la tabla única mientras una
migración anterior la recorre interrumpía la actualización.

**Verificación:** prueba.py 1280 comprobaciones, 0 fallas (ctx73, 6 nuevas: la migración desde la versión 7
con un renglón de cada catálogo, las diez tablas, los campos propios de cada una, el uso contado contra
su tabla y la escritura desde la pantalla; las cuatro pruebas de migración desde versiones 2 a 6 llegan
ahora a la 8). auditoria.py 139 comprobaciones, 0 hallazgos; auditoria_css.py 0; revisar.py sin problemas.
No probado en iPhone real.

## Bloque 161 — Menos filtros (03-10-2026)
Etapa 1. Estado: **cerrado**. Versión 0.9.28. Base del teléfono, versión 8 (sin cambio).

**Qué cambió (D226).** `index.html`, `js/jornadas.js`, `js/registros.js` y `js/filtros.js`: seis atajos de
periodo (Todas, Hoy, Este mes, Este año, Un día, Un periodo); sin listas de Año ni de Mes.
`js/util.js`: `llenarInstituciones()` arma una sola lista agrupada por tipo; se retira la pareja
dependiente tipo–institución, y `facetas()` deja de tratarla aparte. `js/jornadas.js`: «Pendientes»
incluye «Sin reporte todavía»; se retiran los filtros Reporte y Prioridad de la colonia.
`js/supervision.js`, `js/indicadores.js`, `js/informes.js` y `js/usuarios.js`: sin tipo de institución
como filtro. `css/estilos.css`: `.chips-seis` (tres columnas en el teléfono, seis con ancho); se retira
`.chips-cuatro`.

**Simplicidad, fija.** `pruebas/auditoria.py` cuenta los filtros de cada vista —cada lista, cada
búsqueda y el grupo de atajos— y falla si alguna pide más de ocho, o más de cuatro a la vista.
`README.md`, «Al cerrar un bloque»: se dice qué se agregó a la pantalla y qué se pudo quitar.

**Cuenta:** Supervisión 7 → 6, Registros 9 → 6, Jornadas 13 → 8, Fotografías 11 → 8, Usuarios 5 → 4;
Catálogos 3 y Registro de cambios 2, sin cambio. Total, 50 → 37.

**Verificación:** prueba.py 1280 comprobaciones; la corrida completa dio una falla, de una comprobación
que aún esperaba las listas anteriores de Fotografías: se corrigió la comprobación y su sección (ctx59) se
repitió sin fallas. ctx74, 6 nuevas: seis atajos en dos renglones de tres en el teléfono y en uno con
ancho, tope de filtros por vista, y «Este año» con su ficha. auditoria.py 141 comprobaciones, 0 hallazgos;
auditoria_css.py 0; revisar.py sin problemas. No probado en iPhone real.

## Bloque 162 — Plan de traspaso al SIA y huella de capas (03-10-2026)
Etapa 1. Estado: **cerrado**. Sin cambio en la aplicación ni en la versión (0.9.28).

**Qué se decidió.** En el SIA el SRP entra como proyecto nuevo, con otro nombre: no reutiliza el módulo ni
el esquema de plantación que ya existen ahí. Las capas se consumirán del esquema territorial del SIA,
previa comprobación de que son las mismas.

**Qué se agregó.** `docs/PLAN-TRASPASO-SIA.md`: punto de partida, arquitectura de destino, verificación de
capas, siete fases con responsable y criterio de salida, decisiones de arranque, capacidad y riesgos. No
lleva direcciones de red, nombres de equipo ni versiones exactas: el repositorio es público.
`herramientas/huella_capas.py`: escribe `datos/HUELLA-CAPAS.md` y `datos/HUELLA-CAPAS.json` —por capa,
polígonos, claves, superficie y envolvente; por polígono, superficie y centroide— y, con un archivo de
otra fuente, dice qué claves faltan, cuáles sobran y qué polígonos cambiaron. Trae la consulta de PostGIS
para obtener la huella del otro lado. `docs/FASE2-Y-TRASPASO.md`, apartado 4, y `README.md`.

**Hallazgo.** Las colonias no coinciden en número: 1,837 polígonos del IECM 2022 en el SRP y 1,817
unidades territoriales en el esquema del SIA. Hay que conciliarlas antes de derivar en el servidor.

**Verificación:** la huella comparada contra sí misma da las tres capas iguales. Contra la base del SIA no
se ha corrido: requiere acceso a su red.

## Bloque 163 — Supervisión y «Mi avance» en resumen (03-10-2026)
Etapa 1. Estado: **cerrado**. Versión 0.9.29.

**Qué cambió (D227).** `js/supervision.js`: `html()` arma cifras (cuatro o tres), «Qué atender», el ancla
de las descargas, la gráfica y los desgloses como `details.sup-seccion` con su resumen; `abierta()`,
`alPlegar()` y `abrirTodo()` llevan qué está abierto; los mapas se dibujan al abrir su sección;
`tabla()` pone la etiqueta de cada celda; «Por cabo» separa a quienes no tuvieron jornadas;
`verJornadas()` abre Jornadas con el periodo y los filtros; el cabo no ve pedidos, eliminados, ediciones
ni CSV. `index.html`: `#sup-acciones`. `css/estilos.css`: `.sup-seccion`, `.sup-resumen`, `.sup-pendiente`
y, hasta 700 px, las tablas de Supervisión como renglones. Sin cambio en `js/indicadores.js`, en el
informe en PDF ni en la tabla CSV.

**Qué cambió (D231).** `index.html` y `js/app.js`: «Configuración» es una pestaña de la barra de
secciones para la Administración global y deja el menú de la cuenta; queda marcada también dentro de
sus apartados. Supervisión va al final de la barra para quien registra (`p.registrar`).
`js/catalogos.js` y `js/util.js`: las alcaldías, sólo con su nombre en el catálogo y en las listas
de institución.

**Pantalla: qué se agregó y qué se quitó.** Se agregó el renglón-resumen de cada desglose y el enlace a
Jornadas. Se quitaron dos cifras (especies y alcaldías, que pasaron al resumen de su sección), la lista de
jornadas cerradas y, para el cabo, pedidos especiales, eliminados, ediciones y la tabla CSV. En el
teléfono, con los datos de demostración: Administración global, de 12,480 a 2,570 px; cabo, de 4,160 a 1,225.

**Verificación:** prueba.py 1291 comprobaciones, 0 fallas (ctx75, 10 nuevas: largo de la pantalla, cifras,
secciones plegadas con su resumen, descargas bajo las cifras, cabos sin jornadas aparte, mapa al abrir,
tablas en renglones sin salirse de lado, lo abierto se conserva, enlace a Jornadas con el periodo, «Mi
avance» del cabo con sus dos mapas, y todo abierto con ancho). Las comprobaciones anteriores del contenido
abren antes los desgloses (`abrir_sup`). auditoria.py 141 comprobaciones, 0 hallazgos; auditoria_css.py 0;
revisar.py sin problemas. No probado en iPhone real.

## Bloque 164 — Eliminar pide escribirlo (04-10-2026)
Etapa 1. Estado: **cerrado**. Versión 0.9.30.

**Qué cambió (D228).** `js/app.js`: `confirmar()` acepta `escribir` (lo que hay que teclear) y
`escribirEtiqueta`; `revisarPalabra()` activa el botón cuando coincide; el foco entra al campo e Intro
confirma. `index.html`: `#dlg-confirmar-escribir` con `#confirmar-palabra`. `js/catalogos.js` pide
«ELIMINAR»; `js/usuarios.js`, el correo de la cuenta. `css/estilos.css`: `.confirmar-escribir`.

**Pantalla: qué se agregó y qué se quitó.** Un campo, sólo en esas dos confirmaciones. Nada se quitó.

**Verificación:** prueba.py 1299 comprobaciones, 0 fallas (8 nuevas: en la eliminación de una cuenta, el
botón espera, otro correo no lo activa e Intro no elimina; ctx76, lo mismo para un valor de catálogo, el
campo vuelve vacío y las demás confirmaciones no piden escribir). auditoria.py 141 comprobaciones, 0
hallazgos; auditoria_css.py 0; revisar.py sin problemas. No probado en iPhone real.

## Bloque 165 — Deshacer una carga masiva pide escribirlo (04-10-2026)
Etapa 1. Estado: **cerrado**. Versión 0.9.31.

**Qué cambió (D228).** `js/carga.js`: la confirmación de «Deshacer carga» pide escribir «DESHACER».
Siguen sin palabra, por decisión, eliminar una jornada vacía y restablecer los datos de prueba.

**Corrección de un error del bloque 163.** En Supervisión, cerrar y volver a abrir «Por prioridad de la
colonia» o «Por alcaldía» producía un error de Leaflet: el mapa nuevo se creaba sobre el mismo contenedor
y la capa de colonias prioritarias seguía apuntando al mapa retirado. `js/prioritarias.js`: `soltar(mapa)`.
`js/supervision.js`: `quitarMapas()` suelta y retira; al plegar una sección se retira su mapa; el ajuste
diferido del encuadre actúa sólo sobre el mapa que lo pidió.

**Pantalla: qué se agregó y qué se quitó.** El campo, en esa confirmación. Nada se quitó.

**Verificación:** prueba.py 1301 comprobaciones, 0 fallas (2 nuevas: la carga pide «DESHACER»; cerrar y
reabrir las secciones con mapa no da error). Una corrida anterior del bloque falló por ese error y por
haber corrido otras pruebas al mismo tiempo; la definitiva corrió sola. auditoria.py 141 comprobaciones, 0
hallazgos; auditoria_css.py 0; revisar.py sin problemas. No probado en iPhone real.

## Bloque 166 — La solicitud es un programa; espejos en cada pantalla que escribe (04-10-2026)
Etapa 1. Estado: **cerrado**. Versión 0.9.32. Base del teléfono, versión 9.

**Qué cambió (D229).** `js/solicitud.js` sustituye a `js/pedido.js`: el bloque de «Quién lo solicita» y
«Descripción de la solicitud» (área de texto) se muestra con el programa «Solicitud»
(`SRP.CONFIG.PROGRAMA_SOLICITUD`). `js/almacen.js`: migración 9. `js/datos-ficticios.js`: el programa
`p-solicitud`; `SELLO_DATOS` nuevo, para que un teléfono con capturas lo reciba. `js/jornada-activa.js`,
`js/jornadas.js`, `js/supervision.js`, `js/indicadores.js`, `js/informes.js`, `js/reportes.js`,
`js/carga.js`, `js/referencias.js`, `js/demostracion.js`: sin origen; `modelo.solicitudes` en lugar de
`modelo.pedidos`; el CSV lleva «Quién lo solicita» y «Descripción de la solicitud». `index.html`: sin los
filtros «Origen». `datos/esquema.json` (151 campos), diccionario, `datos/MAPEO-CAMPOS.md`, `README.md` y
`docs/FASE2-Y-TRASPASO.md` (fila 20).

**Qué cambió (D230).** `js/espejo.js`: `htmlGuardado()`, `colocar()`, `refrescarIniciar()`, `enFicha()` y
`enFormulario()`; notas de los campos que faltaban. `js/jornada-activa.js`: `armarJornada()` y
`jornadaPrevista()`, para que el espejo enseñe el mismo objeto que se guarda. `css/estilos.css`: la
página no se desplaza con un diálogo abierto; los botones del pie del detalle no se parten.

**Pantalla: qué se agregó y qué se quitó.** Se quitó una pregunta al iniciar la jornada (Origen) y un
filtro en Jornadas y en Supervisión: Jornadas queda en 7 y Supervisión en 5. Se agregó la opción
«Solicitud» en Programa. Los espejos sólo existen en la versión de prueba. La Administración gana una pestaña y pierde una
opción del menú de la cuenta.

**Verificación:** corrida completa sola, 1,314 comprobaciones: 1,313 correctas y 1 expectativa de prueba por ajustar (el solicitante de una jornada que no es solicitud se suelta en la migración), corregida y repetida sola su sección (ctx73) sin fallas; sin errores de consola. `auditoria.py`: 140 comprobaciones, 0 hallazgos. `auditoria_css.py`: 0 hallazgos. `revisar.py`: sin problemas. No probado en iPhone por Claude.

## Bloque 167 — Especies escritas (04-10-2026)

Versión 0.9.33. Petición de Liber: ver, en la Administración global, las especies que los usuarios
escriben en «Otra especie». Se construyó primero con acciones (asignar, dar de alta, dejar) y Liber
lo acotó a consulta: la revisión la hace fuera, contra EncicloVida. Se retiraron las acciones y el
campo que requerían.

**Qué cambió (D232).** `js/especies-revision.js` (nuevo): `leer()` agrupa lo escrito, `parecida()`
dice la especie del catálogo que se le parece, `descargar()` entrega la lista en Excel.
`index.html`: tarjeta y vista `vista-revision-especies`. `js/app.js` y `js/configuracion.js`: la
vista es de Configuración y su tarjeta dice cuántas hay. `README.md`, `datos/MAPEO-CAMPOS.md`,
`docs/FASE2-Y-TRASPASO.md` (fila 27). El modelo de datos no cambia.

**Pantalla: qué se agregó y qué se quitó.** Se agregó una tarjeta en Configuración (siete) y su
pantalla de consulta. No se quitó nada. Para cabos, coordinación y dirección no cambia nada.

**Verificación:** corrida completa sola, 1,322 comprobaciones, 0 fallas, sin errores de consola (última sección `ctx78`). `auditoria.py`: 140 comprobaciones, 0 hallazgos. `auditoria_css.py`: 0 hallazgos. No probado en iPhone por Claude.

## Bloque 168 — La prioridad es de la jornada; detalle sin datos de la base (04-10-2026)

Versión 0.9.34. Observaciones de Liber en computadora, con capturas.

**Qué cambió (D233).** `js/prioritarias.js`: `deJornada()` toma la colonia donde se ubicó la jornada;
`coloniaDeJornada()`, `htmlEscala()`; el control de mapa en modo `simple` (un botón); la capa arranca
encendida en campo (clave `srp_capa_prioritarias_3`). `js/jornada-activa.js` e `index.html`: la escala
en Iniciar jornada. `js/formulario.js`, `js/mapa.js`, `js/jornadas.js`: sin prioridad por punto ni
leyenda bajo el mapa. `js/reportes.js`: sin desglose ni columna por árbol. `js/indicadores.js`: cada
árbol cuenta en la prioridad de su jornada; sin prioridad en el detalle por árbol. `js/informes.js`,
`js/supervision.js`: columnas y textos.

**Qué cambió (D234).** `js/registros.js`: el detalle sin «Datos del sistema», con el folio al frente.
`js/espejo.js`: celda, capas e identificador vuelven al espejo. `js/referencias.js`: `lugar()` sin
«Alcaldía». `js/jornadas.js` e `index.html`: `pintarMover()`, buscador y fecha en «Mover a otra
jornada». `css/estilos.css`: pie de dos acciones con el mismo tamaño.

**Qué cambió (D235).** `js/informes.js`: `fechasPeriodo()` y `textoPeriodo()`, en el encabezado y el pie
del PDF. `js/galeria.js`, `js/util.js`, `js/config.js`: paginador en Fotografías, de 25 en 25.

**Pantalla: qué se agregó y qué se quitó.** Se quitaron: dos textos de prioridad en Nuevo registro, el
panel de niveles y opacidad en los mapas de campo, el desglose y la prioridad por punto en la ficha, un
renglón y una columna del reporte, el grupo «Datos del sistema» del detalle (cuatro renglones) y la
palabra «Alcaldía» del lugar. Se agregaron: la escala en Iniciar jornada (sustituye a un texto) y dos
campos en «Mover a otra jornada», que sólo aparecen con más de cinco jornadas.

**Verificación:** corrida completa sola, 1,325 comprobaciones, 0 fallas, sin errores de consola (última sección `ctx79`). `auditoria.py`: 140 comprobaciones, 0 hallazgos. `auditoria_css.py`: 0 hallazgos. `revisar.py`: sin problemas. No probado en iPhone por Claude.

## Bloque 169 — Avisos: menos, con el color que corresponde (05-10-2026)

Versión 0.9.35. Tres ajustes que salieron del inventario de avisos, aprobados por Liber.

**Qué cambió (D236).** `js/util.js`: `anunciar()` acepta `{ fijo: true }` y el ámbar dura 6 s de base;
`quitarAviso()`. `js/reportes.js`: «Generando reporte…» fijo, y se quita al terminar. `js/jornada-activa.js`
y `js/catalogos.js`: dos avisos pasan a `anunciarSilencioso()`. 17 avisos de `'alerta'` a `'aviso'` en
`catalogos`, `usuarios`, `jornadas`, `registros`, `formulario`, `jornada-activa` y `envio`.

**Pantalla: qué se agregó y qué se quitó.** Se quitaron dos avisos flotantes. No se agregó nada.

**Verificación:** corrida completa sola, 1,330 comprobaciones, 0 fallas, sin errores de consola (última sección `ctx80`). `auditoria.py`: 140 comprobaciones, 0 hallazgos. `auditoria_css.py`: 0 hallazgos. `revisar.py`: sin problemas. No probado en iPhone por Claude. Incluye el texto guía «Elija la fecha» en «Mover a otra jornada».

## Bloque 170 — Jornada completa, árboles de más y previstos al cerrar (05-10-2026)

Versión 0.9.36. Petición de Liber.

**Qué cambió (D237).** `index.html` y `css/estilos.css`: diálogo `dlg-completa`. `js/formulario.js`:
`avisarCompleta()`; `guardar()` llama a `SRP.activa.confirmarExceso()`. `js/jornada-activa.js`:
`confirmarExceso()`, `ofrecerActualizarPrevistos()`, `cerrarJornada({ sinPreguntarSiCuadra })`.
`js/jornadas.js`: el cierre desde la ficha también ofrece actualizar. `js/app.js`: `confirmar()` acepta
`cancelar`.

**Pantalla: qué se agregó y qué se quitó.** Se agregó una ventana (jornada completa, en lugar del renglón
extra de la tarjeta) y dos preguntas que sólo aparecen al rebasar lo previsto. Se quitó el renglón
«Se registraron los N árboles previstos» de la tarjeta de guardado.

**Verificación:** corrida completa sola, 1,336 comprobaciones, 0 fallas, sin errores de consola (última sección `ctx81`). `auditoria.py`: 140 comprobaciones, 0 hallazgos. `auditoria_css.py`: 0 hallazgos. `revisar.py`: sin problemas. No probado en iPhone por Claude.

## Bloque 171 — Jornada con árboles en otra colonia (05-10-2026)

Versión 0.9.37. Consulta de Liber; propuesta aprobada.

**Qué cambió (D238).** `js/prioritarias.js`: `coloniaDeJornada()` devuelve la colonia de la jornada y
las de sus árboles; `otrasColonias()` y `textoOtras()`; el filtro de la capa acepta colonias sin
árboles. `js/jornadas.js`: la línea de datos de la ficha añade los árboles en otra colonia.
`js/reportes.js`: renglón «Árboles en otra colonia» en la identificación.

**Pantalla: qué se agregó y qué se quitó.** Se agregó un dato en la ficha y un renglón en el reporte,
sólo cuando hay árboles en otra colonia; en el mapa, los polígonos de esas colonias. No se quitó nada.

**Verificación:** se verificó junto con el Bloque 172.

## Bloque 172 — Entrada de prueba por rol, catálogo de especies con la forma del original y campo a la vista (05-10-2026)

Versión 0.9.38. Peticiones de Liber.

**Qué cambió.** D239: `js/catalogos.js` (`librosEspecies()`, botón «Especies escritas», tipo de
solicitante sin «Alcaldía»), `herramientas/generar_especies.py` y `assets/catalogos/catalogo-especies.js`
(notas de discrepancia, anchos y hojas de referencia en `meta`; las especies no cambian),
`js/especies-revision.js`, `js/configuracion.js`, `index.html`. D240: `js/app.js` (`CUENTAS_POR_ROL`).
D241: `js/app.js` (`cuidarCampoEnVentana()`), `css/estilos.css` (`.con-teclado`).
D242: `js/supervision.js` (al cambiar de cuenta se vacían listas y cifras; `pintar()` espera los datos).
`docs/FASE2-Y-TRASPASO.md`: lista de verificación previa al traspaso.

**Pantalla: qué se agregó y qué se quitó.** Se quitaron una tarjeta de Configuración, 22 cuentas y un
grupo de la lista de entrada de prueba, y una opción del tipo de solicitante. Se agregó un botón en
Catálogos › Especies.

**Pruebas.** Las secciones entran con `entrar_como()`, que añade a la lista las cuentas que ya no se ofrecen.

**Verificación:** corrida completa sola, 1,348 comprobaciones, 0 fallas, sin errores de consola (última sección `ctx82`). `auditoria.py`: 140 comprobaciones, 0 hallazgos. `auditoria_css.py`: 0 hallazgos. `revisar.py`: sin problemas. No probado en iPhone por Claude: el campo a la vista con el teclado se comprobó en pantalla baja simulada.

## Bloque 173 — La edición de un árbol se distingue de la captura (05-10-2026)

Versión 0.9.39. Petición de Liber (variante A).

**Qué cambió (D243).** `index.html`: `#edicion-franja`. `css/estilos.css`: `.edicion-franja` y el marco
de `.registrar-columnas` en edición. `js/formulario.js`: `editar()` y `limpiar()` ponen y quitan la
franja, la marca `data-editando` y el texto del botón.

**Pantalla: qué se agregó y qué se quitó.** Se agregó una franja de un renglón, sólo al editar. No se quitó nada.

**Verificación:** corrida completa sola, 1,350 comprobaciones, 0 fallas, sin errores de consola (última sección `ctx82`). `auditoria.py`: 140 comprobaciones, 0 hallazgos. `auditoria_css.py`: 0 hallazgos. `revisar.py`: sin problemas. No probado en iPhone por Claude.

## Bloque 174 — Prioridad por árbol en Supervisión, mapa base, simbología y cierre directo (05-10-2026)

Versión 0.9.40. Peticiones de Liber y un defecto reportado por él.

**Qué cambió.** D244: `js/indicadores.js` (cada árbol en su colonia; se quitó `altas`), `js/supervision.js`
e `js/informes.js` (cada nivel por separado). D245: `js/config.js` (`CAPAS_CALLES`), `js/mapa.js`
(`ponerBase()`, `pintarBase()`, `cambiarBase()`), `js/prioritarias.js` (panel de capas de campo,
`armarPanel()`, simbología), `js/jornadas.js`, `index.html` (`#mapa-simbologia`, `#jornada-simbologia`).
D246: `js/jornada-activa.js` (`cerrarJornada({ directo })`). D247: `index.html` y `css/estilos.css` (pie
de la revisión), `js/especies-revision.js` (tabla), `js/app.js` (la vista de registro se abre a quien edita).

**Pantalla: qué se agregó y qué se quitó.** Se quitó una ventana de confirmación y la frase «alta o muy
alta». Se agregaron el panel de capas (en lugar del interruptor), un renglón de simbología bajo el mapa
y la tabla de especies escritas (en lugar de la lista).

**Verificación:** corrida completa sola, 1,362 comprobaciones, 2 fallas, sin errores de consola (última sección `ctx83`). Las dos fallas son de las pruebas, no del sistema: una esperaba el texto anterior de la nota del mapa de prioridad (corregida; su sección pasa sola, 15 de 15) y otra es intermitente, en el aviso de relevo de cabo (sección `ctx58`), que no toca este bloque: pasa sola (35 de 35) y con el procesador ralentizado, y quedó instrumentada para decir qué leyó la próxima vez que falle. `auditoria.py`: 140 comprobaciones, 0 hallazgos. `auditoria_css.py`: 0 hallazgos. `revisar.py`: sin problemas. No probado en iPhone por Claude; el mapa de calles no se vio con imagen real, porque el entorno de pruebas no alcanza el servicio de mapas.

## Bloque 175 — Formularios en una columna en computadora; cierre de la Etapa 1 (05-10-2026)

Versión 0.9.41. Petición de Liber.

**Qué cambió (D248).** `css/estilos.css`: en computadora la vista de registro mide el ancho de formulario
(`--ancho-formulario`) y deja de repartirse en dos columnas, igual que «Registrar jornada».
`docs/DECISIONES.md`: D249, con el cierre de la Etapa 1 y las decisiones para el traspaso.

**Pantalla: qué se agregó y qué se quitó.** No se agregó ni se quitó nada: cambió la disposición.

**Verificación:** corrida completa sola, 1,363 comprobaciones, 0 fallas, sin errores de consola (última sección `ctx83`). Dos corridas anteriores no terminaron porque el entorno de pruebas se reinició a media corrida. `auditoria.py`: 140 comprobaciones, 0 hallazgos. `auditoria_css.py`: 0 hallazgos. `revisar.py`: sin problemas. No probado en iPhone por Claude.

## Bloque 176 — Arranque de la fase de servidor: equipo y documentación del traspaso (05-10-2026)

Versión de la aplicación sin cambio: 0.9.41. Primer bloque de la fase de servidor (fase 0).

**Qué cambió (D249, al detalle).** `docs/FASE2-Y-TRASPASO.md`: el servidor se construye en este proyecto
(`servidor/`) con el nombre `srp`; fila 8, doble conteo entre instituciones con bandeja de revisión;
fila 16, histórico a nombre de la Administración global; fila 19, prioridad congelada con el árbol al
recibirlo y conteo por árbol (D244); fila 28 nueva, usuarios y acceso con cuentas propias, sin servicio
de correo; apartados 3 a 6 al día (preguntas al SIA, decisiones abiertas y ya tomadas, lista de
verificación). `docs/PLAN-TRASPASO-SIA.md`: ruta `/srp/`, esquema `srp`, sesión con cookie detrás del
intermediario, conexión cifrada a la base, responsables de las fases 2 a 4 (el SRP construye; el SIA
ejecuta e instala), decisiones 1, 2 y 7 cerradas y 8 y 9 nuevas, siguiente paso. `README.md`: la línea
de `sesion.js`.

**Pantalla: qué se agregó y qué se quitó.** Nada: sólo documentación. Configuración › Acceso aún dice
«proveedor institucional de identidad»; se corrige al adaptar la aplicación al servidor.

**Equipo de desarrollo.** Node.js, git, Python con Playwright, y PostgreSQL con PostGIS locales en la
misma versión mayor que el SIA, con una base de desarrollo y una cuenta sin privilegios de superusuario.
En Windows las pruebas de Python se corren con `PYTHONUTF8=1`.

**Verificación:** `auditoria.py` en Windows, 140 comprobaciones, 0 hallazgos. No se corrió `prueba.py`:
no cambió código de la aplicación.

## Bloque 177 — Restablecimiento de contraseñas y prioridad de la jornada (05-10-2026)

Versión de la aplicación sin cambio: 0.9.41.

**Qué cambió (D250).** `docs/DECISIONES.md`: D250. `docs/FASE2-Y-TRASPASO.md`: fila 28, sólo la
Administración global restablece contraseñas; fila 19, la prioridad de la jornada también se congela al
recibirla; apartado 5, frutales (M343) como decisión abierta en lugar del restablecimiento por la
coordinación.

**Pantalla: qué se agregó y qué se quitó.** Nada: sólo documentación.

**Verificación:** `auditoria.py`, 140 comprobaciones, 0 hallazgos.

## Bloque 178 — Capas verificadas contra las del SIA; colonias, mapa base y módulo actual (05-10-2026)

Versión de la aplicación sin cambio: 0.9.41.

**Qué cambió (D251).** Comparación de las tres capas: alcaldías contra el servicio WFS del servidor de
mapas del SIA (iguales); colonias y malla UGA contra los archivos que entregó el SIA (idénticos a los
originales). `docs/PLAN-TRASPASO-SIA.md`: apartado 3 con el resultado, fase 1 cumplida, decisiones 3, 5 y
6 cerradas, riesgo de capas atendido. `docs/FASE2-Y-TRASPASO.md`: apartados 4 y 5 al día (capas, mapa
base con CARTO y Esri, convivencia con el módulo actual).

**Pantalla: qué se agregó y qué se quitó.** Nada: sólo documentación.

**Verificación:** comparación geométrica con Shapely; `auditoria.py`, 140 comprobaciones, 0 hallazgos.

## Bloque 179 — Paleta vegetal y fruto comestible en el catálogo de especies (05-10-2026)

Versión 0.9.42. Petición de Liber, aprobada sobre un ejemplo del antes y el después. Reabre la
aplicación después del cierre de la Etapa 1.

**Qué cambió (D252).** Catálogo: `originales/16._Registro_plantaciones_catalogos_05_10_2026.xlsx` (79
especies; textos de su diccionario corregidos) sustituye al libro anterior, que pasó a `_to_delete/`.
`herramientas/generar_especies.py` lo lee y valida los dos campos nuevos; `assets/catalogos/catalogo-especies.js`
regenerado. `datos/esquema.json`: `paleta_vegetal` y `fruto_comestible` en `especies`, con sus dominios
(153 campos); diccionario y `js/esquema.js` regenerados. `js/catalogos.js`: preguntas obligatorias en el
alta y la edición, marcas en la lista, filtro «Mostrar», Excel con trece columnas y cuenta por valor.
`js/almacen.js`: los dos campos en la tabla y su llegada a teléfonos con capturas; `SELLO_DATOS` nuevo.
`js/formulario.js`: aviso «Fuera de la paleta vegetal» en la lista de especies. `css/estilos.css`: marcas.
`js/configuracion.js`: nombres de los campos en el Registro de cambios. Pruebas: sección `ctx84` y las
cuentas de especies al día.

**Pantalla: qué se agregó y qué se quitó.** Se agregó: en Catálogos › Especies, las marcas «Fuera de la
paleta» y «Fruto comestible», el filtro «Mostrar» y, en el formulario, «¿Pertenece a la paleta vegetal de
la Secretaría?» y «¿Su fruto es comestible?»; en Nuevo registro, «Fuera de la paleta vegetal» bajo el
nombre de la especie. No se quitó nada.

**Verificación:** primera corrida completa en Windows (equipo de Liber). Las pruebas se escribieron en
Linux: se ajustaron para Windows los enlaces de carpeta (enlace de directorio en lugar de enlace
simbólico, que pide permisos de administrador) y se quitan antes de borrar la copia temporal. Segunda
corrida: 1,367 de 1,371. Fallas: (1) el Excel de especies salía ordenado por clave y el libro de origen
va por nombre científico; corregido, y su sección pasa sola, 16 de 16; (2 y 3) «Subir al inicio» en la
ficha, que pasa sola dos veces, 19 de 19: sólo falla con la carga de la corrida completa; (4) el PDF del
reporte pesa 184 KB y la prueba pide menos de 150: en este equipo el croquis trae la imagen satelital
real (88 KB). Tercera corrida, con el código final: se detuvo a la mitad en los datos de demostración
(un aviso tapó el botón de la cuenta, de tiempo); hasta ahí, sólo el PDF y «aria-busy» del PDF, que se
genera más rápido de lo que la prueba alcanza a ver. La sección nueva `ctx84` pasa sola, 8 de 8.
`auditoria.py`: 142 comprobaciones, 0 hallazgos. `auditoria_css.py`: 0 hallazgos. No probado en
teléfono por Claude.

## Bloque 180 — La prueba completa corre limpia en Windows (05-10-2026)

Versión de la aplicación sin cambio: 0.9.42. Sólo cambian las pruebas.

**Qué cambió.** `pruebas/prueba.py`: el límite de peso del reporte PDF sube de 150 a 250 KB (decisión de
Liber): con señal, el croquis trae la imagen satelital real y el reporte pesa unos 184 KB, todavía ligero
para mensajería. Tres comprobaciones que esperaban un tiempo fijo ahora esperan a que ocurra lo que
comprueban: el estado «ocupado» mientras se arma el PDF (un observador lo anota aunque el PDF termine
antes de mirarlo), «Subir al inicio» en Nuevo registro y en la ficha de la jornada, y el cambio de cuenta
en los datos de demostración (se cierra antes el aviso que tapaba el botón de la cuenta).

**Pantalla: qué se agregó y qué se quitó.** Nada.

**Verificación:** corrida completa en Windows, sola: 1,371 comprobaciones, 0 fallas, sin errores de
consola (última sección `ctx84`). Es la primera corrida completa limpia en el equipo de Liber.

## Bloque 181 — El repositorio limpio ya existía (05-10-2026)

Versión de la aplicación sin cambio: 0.9.42. Sólo documentación.

**Qué cambió (D253).** Al preparar el repositorio limpio que pedía D249 se comprobó que ya existe: el
público se creó de nuevo el 02-10-2026 (Bloque 148), con el mismo nombre. `docs/DECISIONES.md`: D253 y el
pendiente de los originales en el historial, resuelto. `docs/FASE2-Y-TRASPASO.md` y
`docs/PLAN-TRASPASO-SIA.md`: el repositorio deja de figurar como pendiente.

**Pantalla: qué se agregó y qué se quitó.** Nada.

**Verificación:** fecha de creación del repositorio en la API pública de GitHub; búsqueda de las 16 placas
reales en los 31 commits (ninguna); ningún archivo de `originales/` ni de `assets/fuentes/` en el
historial; autores de los commits; lista de repositorios públicos de la cuenta; sitio en línea (HTTP 200).
No se pudo ver si el repositorio anterior existe como privado: lo ve sólo la cuenta de Liber.

## Bloque 182 — Fase 1 del servidor: la base de datos (05-10-2026)

Versión de la aplicación sin cambio: 0.9.42. Primer bloque con código del servidor.

**Qué cambió (D254).** Nuevo `servidor/`: `sql/00_cuentas.sql`, `01_esquema.sql`, `02_tablas.sql`
(generado), `03_acceso.sql`, `04_permisos.sql`, `instalar.sql` y `destruir_local.sql`; `package.json` con el
cliente `pg`; `pruebas/apoyo.js` y `pruebas/esquema.test.js`; `README.md`. Nuevo
`herramientas/generar_sql.py`. `datos/esquema.json`: `jornadas.hora` a `varchar(5)` y
`plantaciones.especie_id` a `text`; diccionario y `js/esquema.js` regenerados. `pruebas/auditoria.py`:
comprueba que el guion de tablas esté al día. `.gitignore`: `servidor/node_modules/` y `servidor/.env`.
`README.md`, `docs/FASE2-Y-TRASPASO.md` y `docs/PLAN-TRASPASO-SIA.md` al día.

**Pantalla: qué se agregó y qué se quitó.** Nada.

**Verificación:** en la base local (PostgreSQL con PostGIS, cuenta sin superusuario): `npm test`, 7 de 7
—instalación en una transacción, las diez tablas iguales al diccionario campo por campo, segunda
instalación rechazada sin dejar nada a medias, la cuenta que administra no ve los datos, la cuenta del
servicio escribe una cadena completa (institución, cuenta, catálogos, jornada, árboles, un sustituto y su
original, bitácora), trece reglas rechazan lo inválido, ocho operaciones prohibidas al servicio,
borrado en cascada de contraseña y sesiones, destrucción y reinstalación limpias—. La instalación con
`psql -f instalar.sql` también, a mano. `auditoria.py`: 143, 0 hallazgos. No se corrió `prueba.py`: la
aplicación sólo cambió dos tipos en `js/esquema.js`, que no usa.

## Bloque 183 — Base local con capas en PostGIS, catálogos y datos de la aplicación (05-10-2026)

Versión 0.9.43. Petición de Liber.

**Qué cambió (D255).** `servidor/sql/04_capas.sql` (nuevo): capas, `srp.punto`, `srp.derivar` e índices
espaciales; `04_permisos.sql` pasa a `05_permisos.sql`, con lectura de capas y uso de las funciones.
`servidor/cargar.js` (nuevo) y `servidor/bd.js` (conexión, instalación y destrucción, compartidas con las
pruebas). `servidor/pruebas/datos.test.js` (nuevo); `esquema.test.js` deja la base cargada al terminar.
`herramientas/exportar_datos_app.py` (nuevo). `js/demostracion.js`: la ubicación de cada árbol y jornada de
demostración se calcula sobre el punto que se guarda, y la del duplicado simulado sobre su propio punto.
`.gitignore`: `servidor/local/`. `servidor/README.md`, `README.md`, `docs/FASE2-Y-TRASPASO.md`,
`docs/PLAN-TRASPASO-SIA.md` y `docs/MEJORAS.md` al día.

**Pantalla: qué se agregó y qué se quitó.** Nada. En los datos de demostración, 181 árboles cambian de
colonia, alcaldía o celda a la que de verdad les corresponde.

**Verificación:** `npm test` en el servidor, 12 de 12: el esquema (7) y los datos (5): capas completas,
especies, las diez tablas de la aplicación cargadas completas, PostGIS igual a la aplicación en 17,479
árboles y 1,305 jornadas, vehículos reales en las jornadas. Antes de corregir la demostración, la misma
comparación dio 182 diferencias, todas explicadas. `auditoria.py`: 143, 0 hallazgos. `prueba.py`, corrida
completa sola: 1,371 comprobaciones, 0 fallas, sin errores de consola. No probado en teléfono por Claude.

## Bloque 184 — Opacidad de las colonias en campo; sustitución en morado y sin la especie del perdido (05-10-2026)

Versión 0.9.44. Peticiones de Liber, aprobadas sobre un ejemplo.

**Qué cambió (D256).** `js/prioritarias.js`: el panel de campo lleva la barra de opacidad, guardada con el
estado del grupo de campo. `js/formulario.js`: `sustituir()` ya no elige la especie; pone la franja
«Sustituyendo árbol» con especie, folio y motivo, el modo morado, «Guardar sustituto» y «Cancelar
sustitución»; `limpiar()` lo quita; `pintarEspeciesRecientes()` pone primero «La misma: …» (también con
especie escrita). `index.html`: título de la franja y texto del botón de cancelar con su propio elemento.
`css/estilos.css`: franja, aviso, marco y botón «La misma» en morado. Pruebas: `ctx85`, y las secciones de
sustitución eligen «La misma» antes de guardar; la ficha ya trae opacidad.

**Pantalla: qué se agregó y qué se quitó.** Se agregó: la barra de opacidad en el botón de capas de Nuevo
registro y de la ficha de la jornada; en la sustitución, la franja morada, el marco morado y el botón «La
misma: …». Se quitó: la especie precargada al sustituir.

**Verificación:** primera corrida completa, 5 fallas de 1,377: dos comprobaciones de antes decían que el
panel de campo no tiene opacidad (se actualizaron a la regla nueva; su sección pasa sola, 22 de 22) y tres de
Supervisión y Jornadas que pasan solas (18 de 18 y 4 de 4) y no tocan lo cambiado. Segunda corrida
completa: 1,377 comprobaciones, 0 fallas, sin errores de consola. `auditoria.py`: 143, 0 hallazgos;
`auditoria_css.py`: 0 hallazgos. No probado en teléfono por Claude.

## Bloque 185 — Ajustes de captura en el teléfono (05-10-2026)

Versión 0.9.45. Reportes de Liber al probar en iPhone.

**Qué cambió (D257).** `js/jornada-activa.js`: al guardar la jornada nueva, la página vuelve arriba antes de
poner el foco en la ubicación. `css/estilos.css`: los títulos de nivel 2 con foco por programa no dibujan el
marco; «Jornada completa» mide lo que su contenido y lo mantiene junto arriba; el botón de cancelar de la
barra de guardar ocupa todo el ancho. Pruebas: `ctx86`, y `ctx85` mide los dos botones.

**Pantalla: qué se agregó y qué se quitó.** Se quitó el marco azul del título de «Jornada completa». Cambió
la posición al iniciar una jornada y el ancho de «Cancelar edición» y «Cancelar sustitución».

**Verificación:** una primera corrida completa se detuvo por dos comprobaciones de tiempo ajenas a este
bloque (la búsqueda de jornadas y la pestaña de instituciones leían la pantalla antes de terminar de
pintarse; pasan solas dos veces); ahora esperan a que la pantalla esté lista. Segunda corrida completa:
1,381 comprobaciones, 0 fallas, sin errores de consola. `auditoria.py`: 143, 0 hallazgos; `auditoria_css.py`:
0 hallazgos. El estiramiento de «Jornada completa» no se pudo reproducir en Chromium (ocurre en iPhone al
cerrarse el teclado): la prueba fuerza la ventana más alta y comprueba que el contenido no se separe. No
probado en teléfono por Claude.

## Bloque 186 — Registrar jornada sin repeticiones; «Jornada completa» con el cierre primero (06-10-2026)

Versión 0.9.46. Peticiones de Liber.

**Qué cambió (D258).** `js/prioritarias.js`: `htmlEscala()` ya no escribe el nivel y la colonia debajo de la
escala si hay nivel. `index.html`: la dirección de la jornada sin línea de ayuda y con su texto de ejemplo;
asterisco en «Especifique la especie»; en «Jornada completa», «Cerrar jornada» antes que «Seguir
registrando». `js/formulario.js`: sin «El de la jornada» en la revisión; «en la jornada «…»» en «Jornada
completa». `css/estilos.css`: el espejo del árbol se oculta con su formulario; fuera la regla de negritas del
texto bajo la escala. Pruebas: `ctx87`, y las comprobaciones de esos textos al día.

**Pantalla: qué se agregó y qué se quitó.** Se quitó: «Media · colonia» bajo la escala, la línea de ayuda de
la dirección, «El de la jornada» en la revisión y la sección «Campos que viajan a la base» del árbol mientras
se registra la jornada. Se agregó: el asterisco de «Especifique la especie». Cambió el orden de los botones de
«Jornada completa» y su texto.

**Verificación:** las secciones afectadas pasan solas (10, 25, 5 y 4, con `ctx87` nueva). Una primera corrida
completa dio fallas de conexión y de Supervisión mientras en el mismo equipo corrían las pruebas del servidor
(scrypt ocupa el procesador): la corrida completa debe correr sola. Corrida completa sola: 1,385
comprobaciones, 0 fallas, sin errores de consola. `auditoria.py`: 143, 0 hallazgos. No probado en teléfono por Claude.

## Bloque 187 — Fase 2 del servidor: acceso con cuentas propias (06-10-2026)

Versión de la aplicación sin cambio. Sólo el servidor.

**Qué cambió (D259).** `servidor/src/`: `config.js`, `contrasenas.js`, `sesiones.js`, `conexion.js`,
`acceso.js`, `cuentas.js` y `app.js`. `servidor/iniciar.js` y `servidor/cuenta-inicial.js`. `servidor/bd.js`
comparte la lectura del archivo de contraseñas. `servidor/package.json`: Express 5 y las órdenes
`iniciar` y `cuenta-inicial`. `servidor/pruebas/acceso.test.js`. `servidor/README.md` y
`docs/FASE2-Y-TRASPASO.md` al día.

**Pantalla: qué se agregó y qué se quitó.** Nada: la aplicación todavía no usa el servicio (fase 6).

**Verificación:** `npm test` en el servidor, 21 de 21 (esquema 7, datos 5, acceso 9). La primera cuenta,
creada en una base recién instalada y rechazada la segunda vez. No probado contra el servidor del SIA.

## Bloque 188 — La ubicación de la jornada es obligatoria (06-10-2026)

Versión 0.9.47. Petición de Liber.

**Qué cambió (D260).** `index.html`: «Ubicación de la jornada *» sobre el botón de detectar.
`js/jornada-activa.js`: `iniciarJornada()` exige el punto; `pintarDetectar()` quita el error al haberlo.
`datos/MAPEO-CAMPOS.md`, `docs/FASE2-Y-TRASPASO.md` y `docs/MEJORAS.md` al día. Pruebas: `ctx88`; la
comprobación que decía que sin detectar se guardaba sin punto ahora dice que no se registra; y, como casi
ninguna prueba trata de la ubicación de la jornada, al tocar «Iniciar jornada» sin punto se capturan a mano
las coordenadas del Zócalo (se apaga con `window.__sinPuntoAutomatico`).

Además: `js/prioritarias.js`, `marca()` en lugar de `insignia()`; `js/jornadas.js` (tarjeta y ficha) y
`js/jornada-activa.js` (franja) ponen la marca entre la colonia y la dirección; `css/estilos.css`, fuera los
estilos del renglón aparte. `js/formulario.js`: «Editar registro» sin el recuadro de aviso. Pruebas: las de
la prioridad leen la marca junto a la colonia.

También (D261, D262): `index.html`, `js/registros.js` y `css/estilos.css`, la ventana «Sustituir árbol» en
morado con sus textos nuevos. `js/espejo.js` reescrito alrededor de `htmlCuerpo()`, la misma sección en todas
las pantallas; las dos secciones fijas de `index.html` quedan como su contenedor; `css/estilos.css`, el
recuadro de destino. `herramientas/generar_diccionario.py`: `js/esquema.js` lleva la etiqueta de pantalla de
cada campo. `pruebas/auditoria.py`: su jornada de prueba lleva ubicación. Pruebas: `ctx89`, y las de la
sección leen sus tablas por separado.

**Pantalla: qué se agregó y qué se quitó.** Se agregó el rótulo «Ubicación de la jornada *» y el error cuando
falta; en «Sustituir árbol», la franja y el icono morados; en la sección de prueba de lo que viaja a la base,
el destino, lo que se ve en pantalla y la bitácora en todas las pantallas. Se quitó el renglón «Colonia de
prioridad …» (la prioridad pasa junto a la colonia, en la tarjeta, la franja y la ficha) y el recuadro «Está
editando el registro…» de «Editar registro».

**Verificación.** `pruebas/prueba.py` completa, sola: 1,394 comprobaciones, 0 fallas (una corrida previa se
cortó a la mitad porque el servidor local de prueba rechazó una conexión; se repitió entera).
`pruebas/auditoria.py`: 143 comprobaciones, 0 hallazgos; `pruebas/auditoria_css.py`: 0 hallazgos. No se
probó en un teléfono real: la ubicación obligatoria, la marca de prioridad junto a la colonia, la ventana
morada y la sección de lo que viaja a la base se vieron sólo en el navegador de pruebas.

**Siguiente paso.** Fase 3 del servidor (permisos por perfil e institución, edición de cuentas), cuando Liber
lo indique.

## Bloque 189 — Ajustes de la prueba en el teléfono (07-10-2026)

Versión 0.9.48. Peticiones de Liber al probar la 0.9.47 en su teléfono, aprobadas sobre un ejemplo.

**Qué cambió.** `index.html` y `js/jornada-activa.js`: chips de programa sobre la lista
(`pintarProgramasFrecuentes()`, `marcarChipPrograma()`; D263). `js/formulario.js`: la confirmación al
centro dura 1 s; `index.html`, la nota de «Jornada completa» (D264). `css/estilos.css`: el deslizador de
opacidad; `js/prioritarias.js`: la simbología bajo el mapa sólo con dos o más niveles (D265).
`index.html`, `js/reportes.js` y `js/espejo.js`: el campo Encargado del cierre se oculta al cabo y el espejo
lo cuenta entre lo que no se ve (D266). `datos/esquema.json`, `datos/MAPEO-CAMPOS.md` y, generados,
`datos/DICCIONARIO-DATOS.md` y `servidor/sql/02_tablas.sql` (sólo el comentario de la regla). Pruebas:
`ctx90`; las de la simbología, del encargado y de la confirmación, al día.

**Pantalla: qué se agregó y qué se quitó.** Se agregaron los chips de programa en Registrar jornada y el
deslizador grande en el panel de capas. Se quitaron el campo Encargado del cierre para el cabo y la
simbología bajo el mapa cuando hay un solo nivel; la confirmación al centro se ve menos tiempo.

**Verificación.** `pruebas/prueba.py` completa, sola: 1,403 comprobaciones, 0 fallas. La primera corrida dio 2
fallas de pruebas que había que poner al día, no de la aplicación: el espejo del cierre ya cuenta
`encargado_id` entre lo que no se ve, y la del botón «Subir al inicio» exigía que quedara siempre encima de la
barra Guardar aunque no se tocaran (ahora revisa que no se encimen). `pruebas/auditoria.py`: 143
comprobaciones, 0 hallazgos; `pruebas/auditoria_css.py`: 0 hallazgos; `servidor` (`npm test`): 21 de 21. No se
probó en un teléfono real: el tamaño del deslizador en iPhone y los chips de programa se vieron sólo en el
navegador de pruebas; en Firefox la barra del deslizador queda con su estilo propio.

**Siguiente paso.** Que Liber pruebe la 0.9.48 en su teléfono; después, la fase 3 del servidor.

## Bloque 190 — La versión nueva, también con la app abierta (07-10-2026)

Versión 0.9.49. Preguntas de Liber; aprobó las dos propuestas.

**Qué cambió (D267).** `js/conexion.js`: `vigilarVersion()` pregunta por una versión nueva cada 15 minutos
mientras la app está a la vista; `aplicarVersionNueva()` anota la versión de antes al recargar y
`avisarActualizada()` lo dice una vez al abrir la nueva. Pruebas: `ctx91`, y en `ctx63` el aviso tras
aplicarse la versión nueva.

También (D268): `js/jornada-activa.js`, `aceptarExceso()`; `js/formulario.js`, «Seguir registrando» la llama.
Pruebas: `ctx68` y `ctx81` al día (la pregunta del árbol de más se prueba cerrando «Jornada completa» con
Escape).

Y (D269): `index.html`, `js/jornadas.js` (`pintarHorario()`) y `css/estilos.css`: el horario de la jornada en
Conciliación. Pruebas: `ctx92`; la del cierre de otro día lee el horario.

**Defecto del bloque 189 corregido.** En el teléfono, los chips de programa partían las palabras
(«Reforestació / n Urbana»): `css/estilos.css`, `.chips-programa`, cada chip mide lo que su nombre y se parte
sólo entre palabras. Se vio en la revisión de pantallas que pidió Liber.

**Pantalla: qué se agregó y qué se quitó.** Se agregaron el aviso verde «Se actualizó a la versión …» después de
una actualización y el renglón «Horario» en Conciliación. Se quitaron la pregunta «¿Lo registra de todos
modos?» después de «Seguir registrando» y las horas del renglón de arriba de la ficha.

**Verificación.** `pruebas/prueba.py` completa, sola: 1,412 comprobaciones, 0 fallas. Después se ajustó el caso
de varios árboles en el mismo minuto del horario («2 árboles, a las 19:57», sin duración ni promedio en
cero): se probó con `ctx92` y la sección del cierre de otro día, no con otra corrida completa.
`pruebas/auditoria.py`: 143 comprobaciones, 0 hallazgos; `pruebas/auditoria_css.py`: 0 hallazgos. El aviso
«Se actualizó a la versión …» se probó con una versión simulada (9.9.9) en un servidor de prueba; en el
teléfono se verá a partir de la siguiente actualización. No se probó en un teléfono real.

**Siguiente paso.** La revisión de todas las pantallas que pidió Liber (sugerencias, sin tocar código).

## Bloque 191 — Lo que sobraba en las pantallas (07-10-2026)

Versión 0.9.50. Revisión de todas las pantallas pedida por Liber (`docs/REVISION-PANTALLAS.md`); aprobó A,
B, C, D4, E, F, G y H. D1, D2 y D3 quedan pendientes.

**Qué cambió (D270).** `index.html`: pie con la versión; ventana `dlg-prueba` con la demostración y
restablecer; menú «Datos de prueba»; fuera los párrafos de presentación, la ayuda del nombre, las cajas de
alcaldía y colonia y la escala de prioridad (en su lugar `ini-lugar`); «Fecha»; el ejemplo de la dirección
al editar; el cierre con su regla corta; Supervisión con los filtros en el orden común. `js/app.js`:
`cerrarDatosPrueba()` y el menú. `js/demostracion.js`: cierra la ventana al terminar. `js/jornada-activa.js`:
el renglón de lo detectado, avisos cortos, la franja. `js/prioritarias.js`: fuera `htmlEscala()`.
`js/mapa.js`: `textoPlantado()` sin «PROVISIONAL» y `refrescarFolios()`; `js/formulario.js` la llama tras
enviar. `js/jornadas.js`: «Todo listo». `js/registros.js`: detalle sin renglones vacíos ni «Cabo» propio,
historial del folio, «Quitar filtros», fecha fija al sustituir. `js/usuarios.js` y `js/catalogos.js`: sólo
lo inactivo. `js/supervision.js`: la regla corta, el orden de los filtros, el aviso de periodo vacío.
`js/galeria.js`, `js/configuracion.js`, `js/envio.js` y `js/reportes.js`: sus textos. `css/estilos.css`:
fuera la escala; `.ini-lugar`, `.sustituir-fecha-fija`, la marca de inactivo. `datos/esquema.json` y
`datos/MAPEO-CAMPOS.md`: «Fecha»; generados al día. Pruebas: las que leían lo quitado o movido, al día; la
etiqueta del punto con su folio, nueva.

**Pantalla: qué se agregó y qué se quitó.** Se agregaron la ventana «Datos de prueba» y el renglón de lo
detectado en Registrar jornada. Se quitaron el bloque de prueba del pie, cinco párrafos de presentación, la
ayuda del nombre, las cajas de alcaldía y colonia, la escala de prioridad, «Activo» en cada tarjeta,
«PROVISIONAL» en el mapa, la cuenta repetida en la franja, los renglones vacíos del detalle y el tablero en
ceros de Supervisión.

**Verificación.** `pruebas/prueba.py` completa, sola: 1,417 comprobaciones, 0 fallas. Antes hubo cuatro corridas
que se detuvieron en pruebas desactualizadas (leían lo que se quitó: la caja de alcaldía, el renglón de
fotografía vacío, «Quitar filtros» sin filtros, el párrafo de Fotografías), no en fallas de la aplicación. En
una apareció una vez «L is not defined» en la consola de alguna página de prueba; no se repitió en las dos
corridas siguientes ni al correr aparte las secciones sospechosas. Para ubicarlo si vuelve, cada falla dice
ahora su renglón en `pruebas/prueba.py`. `pruebas/auditoria.py`: 143 comprobaciones, 0 hallazgos;
`pruebas/auditoria_css.py`: 0 hallazgos. No se probó en un teléfono real.

**Siguiente paso.** La revisión de los PDF por dentro y de la plantilla de Excel de la carga masiva, que pidió
Liber; después, D1, D2 y D3 si los aprueba, y la fase 3 del servidor.

## Bloque 192 — Chips de programa; el reporte, el informe y la tabla (07-10-2026)

Versión 0.9.51. Liber vio en su teléfono tres chips de programa en una cuenta sin jornadas, y aprobó las
correcciones de los PDF y la tabla CSV (`docs/REVISION-ARCHIVOS.md`).

**Qué cambió (D271).** `js/jornada-activa.js`, `pintarProgramasFrecuentes()`: después de «Reforestación
Urbana» van sólo los programas que la persona ya usó, hasta dos; ya no se completa con los del catálogo.
`datos/MAPEO-CAMPOS.md` al día. Pruebas: `ctx90` prueba la cuenta sin jornadas (un solo chip) y el orden de
los usados.

También (D272): `js/reportes.js`, el orden de las secciones, la distribución bajo los totales
(`htmlDistribucion()`), «nativas o endémicas», los nombres de los dos textos libres; `js/croquis.js`, sin el
crédito dibujado (fuera `pieDeImagen()` y la variable `--velo-pie`); `js/informes.js`, plurales, «Quién
registró», anchos de columna, notas juntas, la institución de la coordinación, «menos de 1 %», sin «etapa»
ni trazabilidad en ceros, y la columna de la tabla; `js/indicadores.js`, la etiqueta de la primera semana y
el solicitante completo; `js/solicitud.js`, `nombreClave()` con «Alcaldía». Pruebas: las del reporte por
secciones, del informe y de la tabla, al día.

**Pantalla: qué se agregó y qué se quitó.** Se quitaron los chips de programas que la persona no ha usado. En
el reporte se quitó la sección «Distribución de las especies» (la barra queda bajo los totales) y el
crédito sobre el croquis; en el informe, la tabla de trazabilidad cuando está en ceros.

**Herramienta de prueba.** `pruebas/servir.py` sirve la aplicación para las pruebas: `python -m http.server`
deja sólo 5 conexiones en espera y en Windows rechazaba archivos al abrir la app (unos 55 a la vez). Ésa era
la causa del «L is not defined» intermitente (el mapa no cargaba) y de un `ECONNREFUSED` anterior; no de la
aplicación. Los dos servidores internos de `pruebas/prueba.py` admiten también 256 en espera. El README lo
dice. Cada falla de la prueba dice ahora su renglón.

**Verificación.** `pruebas/prueba.py` completa, sola, con `pruebas/servir.py`: 1,418 comprobaciones, 0 fallas,
sin errores de consola. `pruebas/auditoria.py`: 143 comprobaciones, 0 hallazgos; `pruebas/auditoria_css.py`: 0
hallazgos. Los PDF se generaron y se vieron página por página antes de los cambios; después, la prueba del
reporte por secciones lee el PDF nuevo (orden, secciones y cifras), pero no se volvieron a mirar como imagen.
No se probó en un teléfono real.

**Siguiente paso.** Alcaldías y solicitantes que se activan cuando hagan falta (pedido de Liber, ya decidido).

## Bloque 193 — Alcaldías y solicitantes que se activan cuando hagan falta (08-10-2026)

Versión 0.9.52. Petición de Liber; eligió cómo dejar la versión de prueba y cuáles solicitantes traer activos.

**Qué cambió (D273).** `js/datos-ficticios.js`: las alcaldías de arranque inactivas salvo Iztapalapa y Coyoacán;
los solicitantes inactivos salvo Oficina de la Secretaría, Jefatura de Gobierno y SOBSE. `js/almacen.js`,
`completarCatalogos()`: en un teléfono con datos, lo que nadie activó ni editó toma ese estado (una alcaldía con
cuentas se queda activa). `js/config.js`: sello de datos nuevo. `js/catalogos.js`: las alcaldías se activan y
desactivan desde su tuerca. `js/usuarios.js`: si la alcaldía no aparece al dar de alta una cuenta, se dice dónde
activarla. `index.html`: la nota de Instituciones. `docs/FASE2-Y-TRASPASO.md`: el arranque de la versión real.
Pruebas: las de Instituciones y Solicitantes, al día; una nueva activa y desactiva una alcaldía. Por el mismo
cambio, la tarjeta de Catálogos cuenta 7 instituciones (las activas) y la plantilla de carga masiva ofrece sólo
las activas, porque un renglón con una institución inactiva no se carga; sus pruebas, al día.

**Pantalla: qué se agregó y qué se quitó.** Se agregó «Activar/Desactivar» en la tuerca de cada alcaldía y la ayuda
en el alta de cuentas. En «Quién lo solicita» dejan de ofrecerse los solicitantes inactivos.

**Verificación.** `pruebas/prueba.py` completa, sola, con `pruebas/servir.py`: 1,420 comprobaciones, 0 fallas, sin
errores de consola. Antes, una corrida dio 4 fallas de pruebas que suponían todo activo (las tarjetas, la plantilla,
«Quién lo solicita» y el aviso de «alcaldías fijas») y otra se detuvo porque un aviso flotante tapó el botón de la
cuenta en la prueba de «Datos de prueba»; las dos se corrigieron en las pruebas. `pruebas/auditoria.py`: 143
comprobaciones, 0 hallazgos; `pruebas/auditoria_css.py`: 0 hallazgos. No se probó en un teléfono real ni la
actualización de un teléfono con datos de verdad: la regla de «lo que nadie tocó» se probó con la base de prueba.

**Siguiente paso.** Lo que Liber apruebe de lo pendiente (D1, D2, D3; P6, P7; X1 a X4; «Quién registró» en la
pantalla de Supervisión) y la fase 3 del servidor.

## Bloque 194 — Lo pendiente de las dos revisiones (08-10-2026)

Versión 0.9.53. Liber aprobó lo pendiente y eligió en P6 (quitarla), P7 (como viene) y X3 (Gobierno de la CDMX).

**Qué cambió (D274).** `index.html` y `js/jornadas.js`: el botón «Filtros» y el panel plegado de Jornadas
(`plegarFiltros()`); el renglón «Siguiente» de la ficha, sólo cuando agrega algo, con «(lo hace el cabo)» a quien no
puede hacerlo. `js/reportes.js`: sin la nota de capas (fuera `textoCapas()` del reporte). `js/excel.js`:
`validacionesXml()` y el filtro en una hoja con sólo encabezados. `js/carga.js`: las listas, el filtro y las tres
instrucciones nuevas. `js/indicadores.js`: el tipo de la Secretaría. `js/supervision.js`: «Por quién registró».
Pruebas: el arnés abre los filtros de Jornadas al cargar (`FILTROS_ABIERTOS`; casi ninguna prueba trata de eso);
`ctx93` prueba el teléfono sin esa ayuda y el renglón del Directivo; la plantilla, sus listas y su filtro; las del
renglón «Siguiente», al día.

**Pantalla: qué se agregó y qué se quitó.** Se agregaron el botón «Filtros» en Jornadas (teléfono) y las listas de la
plantilla. Se quitaron el renglón «Siguiente» cuando repetía el paso y la nota de capas del reporte.

También, en `docs/FASE2-Y-TRASPASO.md`: la limpieza de comentarios del código antes de pasar al servidor (§ 6) y cómo
conectar el módulo Usuarios con las cuentas del servidor según lo que conteste el SIA (fila 31 y § 5), las dos a
pedido de Liber.

**Verificación.** `pruebas/prueba.py` completa, sola: 1,425 comprobaciones, 1 falla de tiempos (el chip «Este año» de
Jornadas se leyó antes de que terminara de marcarse; el resto de esa comprobación pasó). La prueba espera ahora a que
el chip quede marcado y su sección pasa sola (4 de 4); no se repitió la corrida completa. La corrida anterior se había
detenido en otra espera (el buscador de Catálogos, que pasa solo), también corregida en la prueba. Entre esas corridas
no cambió el código de la aplicación, sólo las pruebas. En la consola salió un aviso de CORS de un mosaico externo de
Esri, ajeno a la app. `pruebas/auditoria.py`: 143 comprobaciones, 0 hallazgos; `pruebas/auditoria_css.py`: 0
hallazgos. No se probó en un teléfono real; la plantilla con listas se revisó con openpyxl, no abriéndola en Excel.

**Siguiente paso.** Las respuestas del SIA (esquema, `territorio`, cuentas, marco de las pantallas); la limpieza de
comentarios; la fase 3 del servidor.

## Bloque 195 — Comentarios del código sin la historia del proyecto (08-10-2026)

Versión 0.9.54. A pedido de Liber («LIMPIA COMENTARIOS»), antes de pasar al servidor y de entregar el código.

**Qué cambió (D275).** Sólo comentarios, en 38 archivos de `js/`, `css/estilos.css`, `index.html`, `sw.js` y
`herramientas/` (en `servidor/` no había nada que quitar). Primero, con un guion, se quitaron de 588 comentarios los
números de decisión, de mejora y de bloque y las notas «(antes …)». Luego, a mano, se reescribieron 102 comentarios
que contaban la historia (qué pidió quién, lo que había antes, «Fase 1/2», el color guinda que ya no se usa para el
foco) para que digan lo que hace hoy el código; 16 que sólo eran un número se quitaron. También 15 párrafos y cinco
descripciones de las herramientas. El orden del reporte descrito en `js/reportes.js` quedó al día (croquis,
ejemplares, totales con barra, personal, vehículo). Las referencias a la Norma y a las reglas (R…) se quedan.
`herramientas/generar_diccionario.py` escribe el encabezado de `js/esquema.js` ya sin números; al regenerarlo sale
idéntico.

No se tocaron, porque son código y no comentarios: las descripciones del espejo de campos (`js/espejo.js`), el
comentario que `js/app.js` pone en la página en lugar del campo de contraseña, los comentarios de columna de
`servidor/sql/02_tablas.sql` (salen de `datos/esquema.json`), los mensajes de `herramientas/` y el encabezado que
`generar_especies.py` escribe en el catálogo de especies.

**Pantalla: qué se agregó y qué se quitó.** Nada: la pantalla es la misma.

**Verificación.** El código sin comentarios es idéntico antes y después en los 70 archivos (JS comparado por fichas
del analizador, CSS, HTML y SQL sin comentarios ni espacios, Python por su árbol sin descripciones); la única
diferencia es el texto del encabezado que escribe `generar_diccionario.py`, buscada a propósito. `pruebas/prueba.py`
completa, sola: 1,425 comprobaciones, 0 fallas, sin errores de consola (en la salida aparecen conexiones que el
navegador cerró a medio envío en el servidor de prueba, sin efecto en ninguna comprobación). `pruebas/auditoria.py`:
143 comprobaciones, 0 hallazgos; `pruebas/auditoria_css.py`: 0 hallazgos; `servidor`, `npm test`: 21 de 21. No se
probó en un teléfono real (no hacía falta: no cambió el código).

**Siguiente paso.** Las respuestas del SIA (esquema, `territorio`, cuentas, marco de las pantallas) y la fase 3 del
servidor: permisos por perfil e institución, edición y lista de cuentas, y conectar el módulo Usuarios.

## Bloque 196 — Sin historia ni nombres también en textos, datos y documentos de entrega (08-10-2026)

Versión 0.9.55. Liber pidió completar la limpieza: también los textos que son código y todo lo que dice «Liber» o
«Claude».

**Qué cambió (D276).** Fuera de `docs/` ya no hay números de decisión, de mejora ni de bloque, ni nombres. Una pasada
automática quitó 685 referencias entre paréntesis: descripciones del espejo de campos (`js/espejo.js`), el comentario
que `js/app.js` deja en la página, los textos de `pruebas/prueba.py`, `pruebas/auditoria.py` y `pruebas/revisar.py`,
`datos/esquema.json`, `datos/MAPEO-CAMPOS.md`, `README.md`, las herramientas, los encabezados de las capas y del
catálogo de especies, y `.gitignore`. A mano: 33 frases que contaban la historia o nombraban a Liber, y 21 títulos y
comentarios de sección en las pruebas. Se regeneraron `js/esquema.js`, `datos/DICCIONARIO-DATOS.md` y
`servidor/sql/02_tablas.sql`. Liber eligió dejar `docs/` como está.

**Pantalla: qué se agregó y qué se quitó.** Nada. Sólo cambian las descripciones del espejo de campos de la versión de
prueba, que ya no llevan números de decisión.

**Verificación.** La pasada automática confundió `pg22.goto(B22)` y `pg63.goto(B63)` (seis llamadas en
`pruebas/prueba.py`) con referencias de bloque y las rompió; la primera corrida completa lo detectó (2 fallas y se
detuvo). Se restauraron y se comparó cada `.py` cambiado contra la versión anterior, token por token sin contar
textos ni comentarios: idénticos. En JS sólo cambiaron textos. `pruebas/prueba.py` completa, sola: 1,425
comprobaciones, 0 fallas, sin errores de consola (otra vez algunas conexiones cortadas en el servidor de prueba, sin
efecto). `pruebas/auditoria.py`: 143 comprobaciones, 0 hallazgos; `pruebas/auditoria_css.py`: 0 hallazgos;
`servidor`, `npm test`: 21 de 21. La base local del servidor conserva los comentarios de columna anteriores hasta que
se reinstale; no se probó en un teléfono real.

**Siguiente paso.** Las respuestas del SIA y la fase 3 del servidor.

## Bloque 197 — El servidor con la forma de los módulos del SIA (08-10-2026)

Versión 0.9.56. Liber pidió revisar el backend del SIA y preparar el proyecto para que el SIA trabaje lo menos
posible; aprobó dejar el esquema `srp` y pasar el servicio a TypeScript. La revisión, las decisiones, las fases y
las preguntas para el SIA están en `docs/ALINEACION-SIA.md`.

**Qué cambió (D277).** Fase 1 de la alineación:
- `servidor/sql/` pasa a `servidor/db/srp/`, del `01-srp-esquema` al `05-srp-rol-y-grants`, más `instalar.sql`.
- Una sola cuenta, `srp_api`, que hereda `territorio_lectura`, en lugar de `srp_propietario` y `srp_servicio`.
- `srp.derivar` lee alcaldías, colonias del IECM y malla UGA de `territorio`; en `srp` queda sólo la capa de
  colonias prioritarias.
- Una segunda instalación se detiene con un mensaje claro, sin tocar nada.
- La réplica local de `territorio` está en `servidor/db/local/territorio.sql` (nunca se entrega), y
  `npm run cargar -- territorio` la llena desde `assets/capas/`.
- `herramientas/generar_capas.py` escribe las capas en orden de clave; las cuatro capas regeneradas tienen los
  mismos elementos y datos, sólo cambia el orden.
- `js/demostracion.js`: un árbol desplazado que sale de la ciudad se queda en su sitio.
- Pruebas del servidor, `servidor/README.md`, `docs/FASE2-Y-TRASPASO.md` y `docs/PLAN-TRASPASO-SIA.md`, al día.
- `servidor/sql/00_cuentas.sql`, sin uso, se movió a `_to_delete/`.

**Pantalla: qué se agregó y qué se quitó.** Nada.

**Verificación.** Pruebas del servidor: 21 de 21. Entre ellas, PostGIS leyendo `territorio` ubica los 17,479
árboles y las jornadas igual que la aplicación, y `srp_api` no tiene ningún permiso directo fuera de `srp` ni
puede escribir en `territorio`. `instalar.sql` probado con `psql`: instala y una segunda vez se niega.
La primera corrida de esas pruebas se colgó con una transacción abortada en la limpieza de las de acceso,
estando la base local aún con la instalación anterior; después de limpiarla, las tres corridas siguientes pasaron.
`pruebas/prueba.py` completa, sola: la primera corrida dio 1 falla (la demostración, corregida y su sección
27 de 27); la segunda, 4 fallas en la lista de puntos de una jornada, cuya sección pasa sola (19 de 19);
la tercera, 1,425 comprobaciones, 0 fallas, sin errores de consola. Auditorías: 143 comprobaciones, 0
hallazgos; hoja de estilos, 0. No se probó contra el `territorio` real del SIA: las columnas y versiones de sus
capas están en las preguntas para el SIA.

**Siguiente paso.** La respuesta del SIA sobre las cuentas de las personas, y la fase 2: el servicio en
TypeScript con la forma de los módulos del SIA.

## Bloque 198 — Sin código muerto en la aplicación (08-10-2026)

Versión 0.9.57. Liber pidió una auditoría de limpieza antes de entregar; se hizo sin subagentes y sin tocar
`servidor/`, que la fase 2 reescribe.

**Qué cambió (D278).**
- Código sin uso, quitado: `SRP.configuracion.VISTAS`, `SRP.indicadores.TIPOS`,
  `SRP.jornadas.registrosAlcance`, `SRP.prioritarias.textoPunto`, `opcionesFiltro`, `claveFiltro` y
  `textoFiltro`, `SRP.solicitud.CAMPOS`, `SRP.util.tipoDe`; una variable local en `formulario.js guardar()`;
  los imports `json` de `extraer_iconos.py` y `math` de `generar_capas.py`.
- Comentarios con historia: `jornadas.js` («antes decía…»), `index.html` (fecha de un cambio), `config.js`
  (fecha en el sello de reinicio), `util.js`, `configuracion.js` («lo decidido…»).
- `pruebas/prueba.py`: 79 etiquetas y comentarios sin «ya no» cuando habla de algo que se quitó del sistema, y
  21 sin claves de auditoría. Se comprobó que sólo cambiaron textos: el código de la prueba, token por token,
  es el mismo.
- Documentación: `README.md` (cinco archivos de `js/` que faltaban en el árbol, una frase con historia),
  `datos/esquema.json` (fuente vigente del catálogo de especies y sus claves, frases con historia, referencias
  a una auditoría con fecha) y lo que sale de él, `datos/MAPEO-CAMPOS.md`.

**Pantalla: qué se agregó y qué se quitó.** Nada.

**Verificación.** Análisis de nombres sin uso en todo el proyecto (JS, HTML, CSS, pruebas y herramientas,
también nombres armados al vuelo), eslint y pyflakes: después de quitar, ningún hallazgo nuevo. Las 467
clases de la hoja se usan. `pruebas/prueba.py` completa, sola: 1,425 comprobaciones, 0 fallas, sin errores de
consola. `pruebas/auditoria.py`: 143 comprobaciones, 0 hallazgos; hoja de estilos, 0; servidor, 21 de 21.
Búsqueda final («claude», «IA», «decidi», «pidi», «auditor», versiones) fuera de `docs/`, `vendor/` y
`originales/`: quedan sólo coincidencias legítimas (la herramienta `auditoria.py`, la extensión `.ai`,
comandos de trazados SVG, «decidir» y «pidió» referidos a lo que hace la persona en pantalla) y una nota del
catálogo de especies que viene del Excel original del SIA. No se probó en un teléfono real.

**Siguiente paso.** La fase 2 del servidor: el servicio en TypeScript con la forma de los módulos del SIA.

## Bloque 199 — Auditoría integral de la aplicación (08 y 09-10-2026)

Versión 0.9.58. Liber pidió una auditoría integral y profesional antes de pasar el sistema al SIA: la
aplicación ahora, el servidor al terminar sus fases, corrigiendo sobre la marcha. Informe completo en
`docs/AUDITORIA-INTEGRAL-APP.md`.

**Qué cambió (D279).**
- `js/util.js`: `generarId` da un UUID v4 con `crypto.getRandomValues` cuando no hay `crypto.randomUUID`
  (antes, un `id-…` con `Math.random` que el servidor rechazaría). `textoPeriodo`, el texto del periodo
  de los filtros, en un solo lugar (estaba tres veces).
- `js/mapa.js` e `index.html`: en los mapas fijos el marcador no se enfoca y el contenedor es un grupo con
  su etiqueta.
- `sw.js`: la API va directo a la red.
- `js/registros.js`: reiniciar los filtros llama a «Quitar filtros» en vez de repetirlo.
- Código sin uso que encontró la cobertura: `fijarDia`, `folio.etiqueta`, `prioritarias.contar` y `resumen`.
- `docs/FASE2-Y-TRASPASO.md`, § 4: capas de `territorio`, compresión y caché del servidor web, cabeceras de
  seguridad. `README.md`: descripción de `prioritarias.js`.

**Pantalla: qué se agregó y qué se quitó.** Nada visible.

**Verificación.** Herramientas: análisis propio del HTML que arma el código (190 lugares), eslint, pyflakes,
jscpd (duplicación: 0 %), axe-core 4.10 (WCAG 2.2 AA y buenas prácticas: 14 pantallas, 4 perfiles, teléfono
y computadora, 16 ventanas, modo sol), mediciones con CPU 4 y 6 veces más lenta, y cobertura con el
perfilador de V8: 98.6 % de los renglones de `js/`. Lighthouse no corrió (incompatible con Node 24 del
equipo). La corrida con medición de cobertura da 6 fallas en «sin señal»: la sesión de depuración que mide
interfiere con la emulación de red de Playwright al recargar. `pruebas/prueba.py` completa sin medición,
sola: 1,425 comprobaciones, 0 fallas, sin errores de consola (dos veces: antes y después de quitar las
funciones sin uso). `pruebas/auditoria.py`: 143, 0 hallazgos; hoja de estilos, 0; servidor, 21 de 21. No se
probó en teléfonos reales ni con VoiceOver o TalkBack.

**Siguiente paso.** La fase 2 del servidor, y al terminar sus fases, su parte de la auditoría.

## Bloque 200 — La sesión vence tras una semana sin uso (09-10-2026)

Versión 0.9.59. Liber decidió la duración de la sesión antes de la fase 2 del servidor.

**Qué cambió (D280).** `servidor/src/sesiones.js`: el vencimiento se recorre con cada uso y ya no hay
duración máxima; la cookie dura 400 días. `servidor/src/config.js`: `inactividadDias` (7) en lugar de las
horas de inactividad y los días máximos. `servidor/src/acceso.js`, la prueba de vencimiento de
`servidor/pruebas/acceso.test.js`, `servidor/README.md` y `docs/ALINEACION-SIA.md`, al día.

**Pantalla: qué se agregó y qué se quitó.** Nada.

**Verificación.** Pruebas del servidor: 21 de 21; la de vencimiento comprueba que al entrar vence en siete
días, que tras seis días sin uso sigue valiendo y el uso le devuelve la semana completa, que a los siete
días pide la contraseña sin perder lo capturado, y que la cookie dura 400 días. `pruebas/auditoria.py`: 143,
0 hallazgos. En la aplicación sólo cambió la marca de versión: no se repitió `pruebas/prueba.py`.

**Siguiente paso.** La fase 2 del servidor.

## Bloque 201 — El mes y el año, dentro de «Un periodo» (09-10-2026)

Versión 0.9.60. Liber propuso quitar «Este mes» y «Este año» de los filtros y eligió dejarlos dentro de «Un
periodo», con «Mes pasado» además.

**Qué cambió (D281).** `index.html`, `js/registros.js`, `js/jornadas.js` y `js/filtros.js` (Fotografías): la
fila de atajos queda en Todas · Hoy · Un día · Un periodo; dentro de «Un periodo», «Este mes», «Mes pasado» y
«Este año» llenan Desde y Hasta y aplican con el «Aplicar» de cada vista. Se retira el filtro interno por año y
mes (`anio`, `mes`): el periodo es un día o un rango. `js/util.js`: `rangoRapido`, `finDeMes`,
`htmlRapidos`, `atajos.rapidos` y `atajos.marcarRapidos`; `textoPeriodo` nombra un mes o un año completos.
`js/supervision.js`: el paso a Jornadas ya no lleva año ni mes. `css/estilos.css`: cuatro atajos en un renglón;
los periodos rápidos en su renglón, sin estirar «Aplicar». Pruebas: las de «Este mes» y «Este año» pasan al
panel, y se agregan «Mes pasado» (comparado contra el mes anterior calculado aparte) y el nombre del mes en la
ficha.

**Pantalla: qué se agregó y qué se quitó.** Se quitaron «Este mes» y «Este año» de la fila de atajos de Registros,
Jornadas y Fotografías; se agregaron, dentro de «Un periodo», «Este mes», «Mes pasado» y «Este año».

**Verificación.** `pruebas/prueba.py` completa, sola: 1,427 comprobaciones, 0 fallas, sin errores de consola.
`pruebas/auditoria.py`: 143, 0 hallazgos; hoja de estilos, 0; eslint sin avisos. Revisado en pantalla a 360,
390 y 1,280 px: los cuatro atajos en un renglón de 46 px de alto. No se probó en un teléfono real.

**Siguiente paso.** La fase 2 del servidor.

## Bloque 202 — Auditoría completa; Territorios de Paz, Utopías y «Solicitud especial» (12-10-2026)

Versión 0.9.61. Liber pidió la auditoría más completa posible de todo el proyecto y, durante ella, dos programas
nuevos, el nombre «Solicitud especial» y que los «Seleccione…» de Programa y Quién lo solicita dejen de ser una
opción de la lista.

**Auditoría (D282).** Informe en `docs/AUDITORIA-COMPLETA.md`: recorrido de 50 pantallas con los cuatro perfiles
en teléfono y computadora, ortografía de los 2,018 textos con el diccionario es_MX, los 96 avisos, código sin
uso, reglas documentadas contra el código, la carpeta local y git. Corregido sobre la marcha, sin cambiar la
pantalla: repositorio compactado (37 → 5 MB); README con los archivos al día y `servir.py` para abrir la app;
fuera la limpieza heredada del respaldo (`js/conexion.js`) y su prueba; fuera 46 títulos «BLOQUE n:» de las
pruebas; `datos/esquema.json` con las funciones vigentes en R-P09 y R-R01 y con cuentas propias en lugar del
proveedor institucional (S-04, S-12), con el diccionario, `js/esquema.js` y el SQL regenerados; el comentario
de `js/sesion.js`. Una prueba de Supervisión en computadora dependía del día de la semana: elige «Todo». Lo que
cambia la pantalla queda en 12 propuestas, por aprobar.

**Programas (D283).** `js/datos-ficticios.js`: «Territorios de Paz» y «Utopías», de arranque sólo para SEDEMA;
«Solicitud» pasa a «Solicitud especial» con el mismo identificador y clave. `js/config.js`: sello de datos
nuevo, para que un teléfono con capturas reciba los programas y el nombre (`completarCatalogos`).
`js/util.js`: `opciones` admite un texto que sólo guía (opción vacía, deshabilitada y escondida); lo usan
Programa en Registrar jornada y en Editar jornada (`js/jornada-activa.js`, `js/jornadas.js`) y Quién lo
solicita (`js/solicitud.js`). Comentarios, `index.html`, README y `datos/esquema.json` dicen «Solicitud
especial»; el esquema lista los siete programas de arranque. Pruebas: las listas de programas por institución,
Catálogos › Programas, la plantilla de carga (seis programas: «Solicitud especial» no se carga por archivo), el
reporte, los indicadores y el CSV con el nombre nuevo; nuevas, que los dos «Seleccione…» sólo guían y que un
teléfono con capturas recibe los dos programas y el nombre nuevo.

**Pantalla: qué se agregó y qué se quitó.** Se agregaron «Territorios de Paz» y «Utopías» a la lista Programa
(y a los chips, cuando se usen). «Solicitud» se llama «Solicitud especial». Se quitaron «Seleccione un
programa» y «Seleccione quién lo solicita» de las opciones: siguen a la vista mientras no se elige nada.

**Verificación.** `pruebas/prueba.py` completa, sola: 1,427 comprobaciones, 1 falla, sin errores de consola. La
falla era de la prueba: esperaba cuatro programas en la plantilla de carga y ahora son seis. Corregida, la
sección de Excel y carga masiva corrió de nuevo: 29 de 29. `pruebas/auditoria.py`: 143, 0 hallazgos; hoja de
estilos, 0; eslint sin avisos. Que la lista abierta no muestre el «Seleccione…» se comprobó por sus atributos
(deshabilitada y escondida); la lista nativa del sistema no se puede capturar, y en Safari de iPhone una opción
escondida puede verse en gris sin poder elegirse. No se probó en un teléfono real.

**Siguiente paso.** Aprobar o descartar las 12 propuestas de la auditoría; después, la fase 2 del servidor.

## Bloque 203 — Las 12 propuestas de la auditoría completa (12-10-2026)

Versión 0.9.62. Liber aprobó las 12 propuestas de `docs/AUDITORIA-COMPLETA.md` § 3.

**Qué cambió (D284).**
- `css/estilos.css`: los controles que se ven de 28 a 40 px (encabezados que ordenan, paginación, × de avisos,
  ventanas y fichas de filtro, «Filtros», «Quitar filtros», «Deshacer», saltos de la ficha, programas
  frecuentes, botones del punto en el mapa, enlaces de las tablas de Supervisión) responden en 44 px con un
  `::after` transparente junto a la regla de cada uno. En el teléfono los botones de página miden 44 px de
  ancho: los de las orillas tocan el borde y el área no puede crecer a los lados. «Resultados por página», 44 px.
- Interlineados en 1, 1.2 y 1.5; `--fuente-mono` para `<code>` y el folio por asignar; el crédito del mapa en
  un renglón en teléfono y computadora (`container-type` en el mapa). Aviso del acceso de prueba en ámbar.
- `js/util.js`: `textoVersion()` (el bloque sólo con datos de prueba) y `tamInicial()` (25 renglones desde
  701 px; `LISTA_PAGINA_ANCHA` en `js/config.js`). `js/app.js` y `js/configuracion.js` los usan; Parámetros
  dice «10 en teléfono · 25 en computadora».
- `js/iconos.js`: icono `filtros`; `js/app.js` pone la ubicación en «Colocar punto» y el de filtros en «Filtros».
- `js/jornadas.js`: la ficha de la jornada en dos renglones (`.ficha-renglon`).
- Textos: «GPS del teléfono», «Este teléfono no ofrece ubicación», «guardado en este teléfono», «registros
  guardados en este teléfono»; «este equipo» en Configuración, los datos de prueba, el informe y los errores
  de arranque; «Territorio recalculado»; «El acceso con el servidor todavía no está conectado…»; «Con el
  servidor, cada cuenta entra con su correo y su contraseña».
- `pruebas/auditoria_css.py` marca un interlineado fuera de los tres; `pruebas/auditoria.py` (144), que
  «dispositivo» no aparezca en lo que se ve. `pruebas/prueba.py`: sección nueva en computadora (aviso ámbar,
  versión real, iconos, monoespaciada, 25 por página, áreas de toque del encabezado y de la × del aviso, ficha
  en dos renglones, crédito del mapa) y las esperas de Parámetros, del origen del GPS y del historial.

**Pantalla: qué se agregó y qué se quitó.** Se agregaron los iconos de «Colocar punto» y «Filtros», el segundo
renglón de la ficha de la jornada y 15 renglones más por página en computadora. Se quitó «(Bloque …)» del pie
en la versión real y el rojo del aviso de prueba. Cambiaron palabras («teléfono», «este equipo»,
«recalculado»). Lo demás se ve igual: crece el área que responde al toque.

**Verificación.** `pruebas/prueba.py` completa, sola: 1,437 comprobaciones, 2 fallas, sin errores de consola. Una
era de la prueba (Parámetros esperaba «10»). La otra, del cambio: el área ampliada del último botón de página
salía 2 px del paginador en el teléfono; se corrigió con botones de 44 px sin área a los lados. Las secciones de
Configuración, filtros y paginador, paginación y la nueva corrieron de nuevo: 10, 16, 12 y 10, sin fallas.
Auditorías: 144 sin hallazgos; hoja de estilos, 0; eslint sin avisos. Medido en pantalla: ningún control por
debajo de 44 px salvo el enlace «Saltar al contenido» (sólo con teclado); el paginador cabe en 360 px con
1,793 páginas; el crédito del mapa ocupa 17 px plegado. No se probó en un teléfono real; en Safari de iPhone
anterior a la versión 16 el crédito usa el ancho de la pantalla en lugar del del mapa.

**Siguiente paso.** La fase 2 del servidor.

## Bloque 204 — Súper auditoría antes del servidor (12-10-2026)

Versión 0.9.63. Liber pidió dejar todo limpio y probado antes de la fase 2 del servidor, en cuatro frentes:
otros navegadores, pruebas confiables, el servidor actual y librerías y migraciones. Informe en
`docs/AUDITORIA-COMPLETA.md` § 5 (D285).

**Qué cambió.**
- `servidor/src/acceso.js`: cada intento de acceso se anota en la base, en un solo paso, antes de verificar la
  contraseña; con el código anterior, ocho intentos simultáneos se probaban todos y la cuenta no se bloqueaba.
  La cuenta vuelve a contar desde cero en cuanto la contraseña es correcta. `servidor/src/contrasenas.js`: la
  temporal reparte parejo sus 31 letras (`crypto.randomInt`). Prueba nueva de intentos simultáneos, que falla
  con el código anterior. `servidor/README.md` y el comentario de `credenciales.intentos_fallidos`, al día.
- `js/app.js`: `marcarListo()` pone `data-listo` al terminar de arrancar, también si se detiene por un error.
  `index.html`: la imagen del encabezado del teléfono se precarga sólo en pantallas de teléfono.
- `pruebas/prueba.py`: `SRP_MOTOR` elige el motor (en WebKit se bloquea el service worker) y `SRP_HOY` la fecha,
  en Python y en el navegador; cada carga y recarga espera `data-listo`. Diez comprobaciones que dependían del
  día calculan lo esperado con la fecha (años escritos a mano, «Este año» con árboles de ayer o de agosto,
  Supervisión vacía un 1 de enero, con la utilidad `anio_con_datos`); el aviso del relevo espera su ventana;
  el peso del reporte admite hasta 350 KB, porque varía con la imagen del croquis; una prueba de coordenadas
  vacía la longitud antes de escribir el par. Dos títulos de sección con números de bloque, fuera.
- `vendor/LICENCIAS.md`: Leaflet Gesture Handling 1.2.2 y Turf 6.x, confirmadas. README: cómo correr las
  pruebas en WebKit y con otra fecha.

**Pantalla: qué se agregó y qué se quitó.** Nada a la vista. Propuesta pendiente (M501): la ventana de datos de
demostración dice «casi tres años», y con cada año que pasa son más.

**Verificación.**
- `pruebas/prueba.py` completa, sola, con la fecha de hoy: 1,437 comprobaciones, 0 fallas, sin errores de
  consola.
- Como si fuera el lunes 1 de enero de 2029: la suite completa hasta la sección del mapa de prioridad, y de
  ahí al final por secciones (26, sin fallas), después de corregir las pruebas que dependían del día.
- WebKit: 57 secciones independientes pasan completas (523 comprobaciones); 19 se omitieron porque cargan los
  datos de demostración, que en WebKit tardan 11 minutos; 3 dependen de la sesión principal. La suite completa
  no corre en el WebKit de Windows (sin campo de fecha, sin `overscroll-behavior`, se cae sin red con el
  service worker). Firefox no abre en este equipo: le falta una biblioteca de Microsoft que no se instaló.
- Servidor: 22 pruebas, 0 fallas. `pruebas/auditoria.py`: 144, 0 hallazgos; hoja de estilos, 0; eslint sin
  avisos en la app ni en el servidor.
- No se probó en un iPhone ni en un Android reales.

**Siguiente paso.** La fase 2 del servidor.

## Bloque 205 — Lo que el SIA pidió a otros proyectos, y una guía para los nuevos (12-10-2026)

Sin cambio en la aplicación: sigue la versión 0.9.63. Liber compartió las características del SIA, sus
conversaciones con el equipo del SIA y la revisión que ese equipo hizo de dos paquetes antes de instalarlos
(Reforestación y Categorías de Protección), y pidió aplicarlas al SRP y hacer una guía para empezar proyectos
nuevos ya alineados al SIA (D286).

**Qué cambió.**
- `docs/ALINEACION-SIA.md`: tres rasgos del SIA que importan al diseño (dónde termina el cifrado, el servidor
  web como puerta y su corte de un minuto, la base aislada); la decisión 3 inclinada a esquema propio, con la
  propuesta de quién opera las cuentas; las fases 2 a 4 con lo que les toca; dos preguntas nuevas (dónde
  cuelga la API, límite de subida); y la sección 6, con quince puntos que el SIA pidió a otros proyectos,
  cada uno con su estado en el SRP y su fase.
- `docs/GUIA-PROYECTOS-SIA.md`, nueva: cómo está montado el SIA, lo que se decide antes de programar, base de
  datos, módulo del backend, cuentas y sesiones, fragmento del servidor web, mapas y capas, aplicación,
  paquete que se entrega, lista de verificación, preguntas al SIA y lo que no se hace.
- `docs/AUDITORIA-COMPLETA.md`: la cuenta bloqueada que responde distinto ya no se da por aceptada; el SIA
  pide un único 401, y va en la fase 2.
- README: el árbol de `docs/` con la guía.

Del documento de infraestructura no se copió nada a ningún archivo: ni direcciones, ni nombres de equipo, ni
versiones, ni detalles de seguridad. Se tomaron sólo las reglas de diseño que se desprenden de él.

**Pantalla: qué se agregó y qué se quitó.** Nada.

**Verificación.** Revisión de lo que se sube contra direcciones, nombres de equipo, versiones y nombres de la
infraestructura: sin coincidencias. No hubo cambios de código: no se corrieron las pruebas.

**Siguiente paso.** La fase 2 del servidor, ya con los puntos de la sección 6 que le tocan.

## Bloque 206 — El servidor con lo que el SIA pidió a otros proyectos (12-10-2026)

Sin cambio en la aplicación: sigue la versión 0.9.63. Liber pidió aplicar al SRP los puntos de
`docs/ALINEACION-SIA.md` § 6 (D287). Modelo: el módulo `acceso` de la versión vigente de `sia-backend`.

**Qué cambió.**
- `servidor/src/acceso.js`: un mismo 401 para toda entrada fallida (correo inexistente, cuenta o institución
  desactivadas, cuenta bloqueada, contraseña mala), verificando siempre la contraseña; límites de largo
  (correo hasta 254, contraseña hasta 256).
- `servidor/src/contrasenas.js`: el formato de `acceso`; lee también el anterior.
- `servidor/src/sesiones.js`: resumen sha256 en hexadecimal, testigo revisado antes de buscarlo, cookie
  `sia_srp_sesion`; una cookie mal escrita ya no tumba la petición.
- `servidor/db/srp/03-srp-acceso.sql`: `testigo_resumen` como texto hexadecimal con su regla; disparadores
  que impiden editar, borrar o vaciar la bitácora.
- `servidor/src/config.js` y `app.js`: dos saltos conocidos por omisión; el comentario dice dónde termina el
  cifrado.
- `servidor/servidor-web/srp.conf`: el fragmento del servidor web, con las reglas del SIA y el manifiesto de la
  aplicación con su tipo. `herramientas/empaquetar.py`: el manifiesto, el ZIP y su `.sha256`.
- `servidor/README.md`: el formato de las contraseñas y de la sesión, la respuesta única y la instalación en el
  orden del SIA. `docs/ALINEACION-SIA.md` § 6: el estado de cada punto. La plantilla de la skill
  `proyecto-sia` recibió también el manifiesto.
- Pruebas del servidor: toda entrada fallida responde igual (correo inexistente, desactivada, bloqueada y de
  institución desactivada, las tres últimas con la contraseña correcta); el formato de la contraseña; el
  testigo y su resumen; cookies mal formadas; la bitácora que ni la administración edita, borra o vacía; el
  resumen con su regla. La de intentos simultáneos comprueba el máximo exacto en la base, porque las
  respuestas ya no distinguen la cuenta bloqueada.

**Pantalla: qué se agregó y qué se quitó.** Nada: la aplicación todavía no habla con el servidor. Cuando lo
haga, quien tenga la cuenta desactivada o bloqueada leerá el mensaje único.

**Verificación.** Servidor: 24 pruebas, 0 fallas, contra la base local reinstalada con el esquema nuevo.
Antes de esa corrida, una primera vuelta falló a medias (una prueba nueva estaba mal escrita: insertaba en la
bitácora sin `usuario_id`) y dejó 12 cuentas de prueba en la base local; se borraron a mano y no quedó
rastro. El fragmento del servidor web no se
validó con nginx: no hay uno en este equipo. eslint sin avisos.

**Siguiente paso.** La fase 2: el servicio en TypeScript con la forma de los módulos de `sia-backend`.

## Bloque 207 — La versión, siempre en pantalla (12-10-2026)

Versión 0.9.64. Liber pidió una regla para todos los proyectos que van al SIA: un número de versión de prueba
mientras no pasen al SIA, versión 1 al pasar, y siempre a la vista en la interfaz. Se agregó a la guía y a la
skill del SIA, y se aplicó aquí.

**Qué cambió.**
- Franja fija de 20 px arriba, en todas las pantallas, también la de acceso: «Versión de prueba 0.9.64», en
  ámbar. Al pasar al SIA dirá «Versión 1», en gris. Si la versión no llega, dice «Versión sin identificar», en
  rojo. Ocupa su propio lugar: el cuerpo, la barra de saltos de la ficha, la franja de edición y el aviso
  bajan lo mismo, así que no tapa ningún control.
- `VERSION` en la raíz, con el mismo número que la marca `?v=`.
- `docs/GUIA-PROYECTOS-SIA.md`: la versión actualizada de la guía, con la sección «Versión en pantalla».
- README: `VERSION` en «Al cerrar un bloque».

**Pantalla: qué se agregó y qué se quitó.** Se agregó la franja de la versión. No se quitó nada.

**Verificación.** La prueba del acceso comprueba que `VERSION` y la marca coinciden y que la franja se ve
fija arriba con el texto que les toca. La sesión que hizo el bloque corrió la prueba completa: 1,440
comprobaciones, 0 fallas.

Antes de subirlo, `auditoria_css.py` marcó el interlineado de la franja (19 px, fuera de los tres de la
norma). Pasó a 1.5, que en 20 px se ve igual. El comentario de `textoVersion`, que había quedado arriba de
la función nueva, volvió a su lugar, y `VERSION` entró al árbol del README. Después de esos cambios:
- prueba completa: 1,440 comprobaciones, 0 fallas;
- `auditoria.py`: 144 comprobaciones, 0 hallazgos;
- `auditoria_css.py`: 0 hallazgos.

## Bloque 208 — El servidor en TypeScript, con la forma de un módulo del SIA (12-10-2026)

Sin cambio en la aplicación: la versión 0.9.64 es la del bloque 207. Fase 2 de `docs/ALINEACION-SIA.md`,
aprobada el 08-10-2026 (D288). Se trabajó al mismo tiempo que el bloque 207, en otra sesión; su código
llegó a git antes (`2c46ac9`) y esta entrada, después del 207.

**Qué cambió.**
- `servidor/src/modulos/srp/`, nuevo: `config.ts`, `contrasenas.ts`, `sesiones.ts`, `transaccion.ts`,
  `errores.ts`, `acceso.ts`, `cuentas.ts` y `rutas.ts`, con `crearRutasSrp(pool)`. Es lo único que viaja al
  SIA; el backend central lo monta en `/api/srp` con `SRP_DB_USER` y `SRP_DB_PASS`.
- `errores.ts` traduce como el SIA: JSON mal formado (400), demasiado grande (413), base sin conexión (503),
  permiso que le falta a `srp_api` (500, nombrado en el registro), correo repetido (409). El detalle va sólo
  al registro; la respuesta sigue siendo `{ codigo, mensaje }`.
- `servidor/src/independiente.ts` e `iniciar.ts`: el módulo fuera del SIA, para desarrollo y pruebas.
  `servidor/bd.d.ts`: los tipos de `bd.js`.
- `servidor/deploy/srp-cuenta-inicial.mjs`: la primera cuenta, como las da el SIA. Imprime sólo el SQL; la
  temporal sale una vez por la salida de errores y nunca toca la base. Sustituye a `cuenta-inicial.js`.
- `package.json`: `build`, `typecheck` y `test`, que compila antes; Express 5, TypeScript 7 y `tsup` en las
  versiones de `sia-backend`. `tsconfig.check.json` como el del SIA, `tsup.config.ts`, y `dist/` en
  `.gitignore`. Los archivos JS anteriores, en `_to_delete/servidor-js-antes-de-typescript/`.
- `servidor/README.md`: el código, las órdenes y la instalación con la primera cuenta.
  `docs/ALINEACION-SIA.md`: fase 2 y § 6.9 hechas. `docs/FASE2-Y-TRASPASO.md`: las rutas nuevas. README: la
  carpeta `servidor/`.
- El paquete para el SIA, `srp-fase2-2026-10-12`, en `servidor/local/entrega-sia/`, fuera del repositorio
  porque el diff y los archivos completos llevan líneas de `sia-backend`. Contiene los guiones, el diff,
  los archivos completos, el guion de la primera cuenta, el fragmento del servidor web y el LEEME con la
  instalación en tres pasos, más el manifiesto, el ZIP y su `.sha256`. Todavía no se entrega.

**Pantalla: qué se agregó y qué se quitó.** Nada: la aplicación todavía no habla con el servidor.

**Verificación.** `npm run typecheck` sin errores. Servidor: 25 pruebas, 0 fallas. La nueva comprueba que
el guion de la primera cuenta da una sola, con el resumen de la temporal que entrega, y que la segunda vez
se niega. En una copia desechable de `sia-backend`, en su versión vigente al 12-10-2026:
- el diff aplica limpio;
- `typecheck` y `build` pasan sin errores;
- el binario del SIA, con el módulo adentro y contra la base local, pasa 10 de 10 en la prueba de humo.
  Comprueba que entra como `srp_api` sin superusuario, el 401 único, la cookie con sus cuatro atributos,
  `no-store`, las cabeceras de helmet, el 404 propio, la salida y que `/api/health` sigue respondiendo.

Las sumas del ZIP y del manifiesto coinciden. No se probó en el servidor del SIA ni con nginx.
`npm audit` da un aviso bajo de esbuild, el mismo que tiene `sia-backend`.

**Siguiente paso.** Entregar el paquete al SIA cuando Liber lo decida. Después, la fase 3:
- en el servidor, los permisos por perfil e institución, y la edición de cuentas;
- el registro de entradas como `acceso.bitacora`;
- el límite por procedencia con `procedencia.ts` del SIA.

## Bloque 209 — El paquete de la fase 2, para revisión (12-10-2026)

Sin cambio en la aplicación: sigue la versión 0.9.64. La guía del SIA, actualizada en el bloque 207, pide
que todo paquete entregado lleve `VERSION` en 1 o más. Liber eligió mandar el de la fase 2 para revisión,
en 0.9.64, y dejar el 1 para la primera instalación (D289).

**Qué cambió.**
- El paquete `srp-fase2-2026-10-12` (fuera del repositorio) lleva `VERSION`. Su LEEME dice desde el
  principio «Versión de prueba 0.9.64 · para revisión: todavía no se instala», y suma lo que falta para la
  versión 1. Se volvió a armar: 21 archivos en el manifiesto, con su ZIP y su `.sha256`.
- `herramientas/empaquetar.py`: pide `VERSION` en la raíz y la misma versión en el LEEME. Con 0.N se
  detiene, salvo con `--revision` y un LEEME que diga «para revisión».
- `docs/GUIA-PROYECTOS-SIA.md`: la excepción del paquete para revisión. `docs/ALINEACION-SIA.md`,
  `servidor/README.md` y el README, al tanto.

**Pantalla: qué se agregó y qué se quitó.** Nada.

**Verificación.** `empaquetar.py` se probó contra una carpeta de ensayo con cada caso: sin `VERSION`, con
`VERSION` inválido, un LEEME sin la versión o con el número suelto, 0.N sin `--revision`, `--revision` con un
LEEME que no lo dice, y los dos casos buenos (1, y 0.N para revisión). Sobre el paquete real, sin
`--revision` se detiene y con `--revision` lo arma. Las sumas del ZIP y del manifiesto coinciden. El aviso
sobre `backend/completos/src/db.ts` son líneas del propio `sia-backend`, como en el bloque 208.

**Siguiente paso.** Liber manda el paquete al SIA. Después, la fase 3 del servidor.

## Bloque 210 — Los permisos de cada perfil en el servidor y el registro de entradas (13-10-2026)

Sin cambio en la aplicación: sigue la versión 0.9.64. Primer paso de lo que se puede avanzar sin las
respuestas del SIA (D290).

**Qué cambió.**
- `servidor/src/modulos/srp/permisos.ts`, nuevo: las reglas de `js/permisos.js`. Lo usan las cuentas
  (`exigirPermiso`, que responde con la misma frase que da la aplicación) y las consultas.
- `servidor/src/modulos/srp/consultas.ts`, nuevo: `GET /jornadas` y `GET /plantaciones`, cada cuenta lo de
  su alcance, por páginas, sin la fotografía y con las fechas en UTC.
- `srp.bitacora_acceso`, en `03-srp-acceso.sql`, con sus disparadores. `srp_api` sólo la lee y le agrega
  renglones (`05-srp-rol-y-grants.sql`). `acceso.ts` anota cada entrada, intento fallido, bloqueo, salida
  y cambio de contraseña.
- `servidor/src/comun/procedencia.ts`: el sustituto local del módulo común del SIA; no viaja.
- `servidor/src/independiente.ts`: la conexión local asume `srp_api` al abrirse, como parámetro de
  arranque. La consulta aparte que lo hacía antes provocaba un aviso de la biblioteca de PostgreSQL.
- Pruebas:
  - `permisos.test.js`, nueva: las reglas comparadas con la aplicación; la consulta, contra la base
    completa; y las rutas.
  - `acceso.test.js` y `esquema.test.js`: el registro de entradas, que sólo crece, y que una cuenta con
    entradas no se elimina.
  - `apoyo.js`: `limpiar`, que deshace y cierra aunque falle.
  - `package.json`: orden fijo y tope de diez minutos por prueba.
- `servidor/README.md`: rutas, permisos, registro de entradas y pruebas. `docs/ALINEACION-SIA.md`: lo hecho
  de la fase 3.

**Pantalla: qué se agregó y qué se quitó.** Nada: la aplicación todavía no habla con el servidor.

**Verificación.**
- Servidor: 32 pruebas, 0 fallas, sin avisos. La comparación de reglas hizo más de 100,000 comprobaciones.
  La de la consulta usó las 31 cuentas y los 17,479 árboles de la demostración, más los de la prueba.
- En una copia desechable de `sia-backend`, en su versión vigente, con su propio módulo de procedencia:
  - `npm run typecheck` y `npm run build`, sin errores;
  - la prueba de humo, 13 de 13: la consulta pide sesión, la Administración consulta árboles por páginas
    sin la fotografía, y el registro anota entrada fallida, entrada, salida y entrada, cada una con su
    procedencia.
- Al terminar, la base local quedó sin cuentas de prueba ni renglones sobrantes.

Un tropiezo: antes de una pausa se detuvo una corrida de pruebas, pero sus procesos siguieron vivos y
dejaron una conexión con bloqueos. La corrida siguiente esperó siete horas sin avisar. Se detuvieron los
procesos y, para que no se repita, las pruebas tienen orden fijo y tope de tiempo, y la limpieza siempre
cierra su conexión.

No se probó: el límite por procedencia, que espera la corrección del módulo común del SIA, ni la edición
de cuentas, que espera su respuesta sobre dónde viven.

**Siguiente paso.** El paso 2: catálogos y parámetros en el servidor.

## Bloque 211 — Los catálogos en el servidor (14-10-2026)

Sin cambio en la aplicación: sigue la versión 0.9.64. Paso 2 de lo que se puede avanzar sin las respuestas
del SIA (D291).

**Qué cambió.**
- `servidor/src/modulos/srp/catalogos.ts`, nuevo: lectura de los seis catálogos para cualquier cuenta con
  sesión, y uso, alta, edición, activación, desactivación y eliminación para la Administración global, con
  las reglas de `js/catalogos.js`.
- `servidor/src/modulos/srp/bitacora.ts`, nuevo: la bitácora de cambios en un solo lugar. Las cuentas y
  los catálogos la escriben igual.
- `errores.ts`: un valor repetido en un catálogo responde con el mismo mensaje que da la aplicación.
- Pruebas: `catalogos.test.js`, nueva: la validación comparada con la aplicación (19,804 casos) y las rutas.
- `servidor/README.md` y `docs/ALINEACION-SIA.md`, al tanto.

**Pantalla: qué se agregó y qué se quitó.** Nada: la aplicación todavía no habla con el servidor.

**Verificación.**
- Servidor: 42 pruebas, 0 fallas, sin avisos.
  - La validación coincidió con la de la aplicación en los 19,804 casos.
  - La primera corrida falló sólo por el mínimo de casos que pedía la prueba, que estaba mal calculado.
- Al terminar, la base local quedó sin valores, cuentas ni renglones de prueba.
- En la copia desechable de `sia-backend`: `typecheck` y `build` sin errores, y la prueba de humo 15 de 15.
  Las dos nuevas: los seis catálogos se leen con sesión, y la Secretaría no se desactiva.

No se probó: la pantalla de Catálogos conectada al servidor, que llega en el paso 4.

**Por decidir.** Los parámetros (distancias, GPS, hora de atraso, tamaño de foto) son fijos y su pantalla
sólo los muestra. Hacerlos editables cambia esa pantalla: se le propone a Liber antes de hacerlo.

**Siguiente paso.** El paso 3: la recepción de jornadas y árboles, con el folio y las fotografías.

## Bloque 212 — La recepción de jornadas y árboles nuevos, con su folio (14-10-2026)

Sin cambio en la aplicación: sigue la versión 0.9.64. Paso 3a (D292). Liber confirmó que nada se conecta
todavía a un servidor real: todo corre en la base local y en una copia desechable del backend del SIA.

**Qué cambió.**
- `servidor/src/modulos/srp/recepcion.ts`, nuevo: `POST /envios`, con `jornada.crear` y
  `registro.crear`. El servidor vuelve a ubicar el punto, pone autor, institución y programa, revisa como
  los formularios de la aplicación y asigna el folio.
- `04-srp-sobre-territorio.sql`: `srp.folio_secuencias` (el último consecutivo de cada celda, hasta
  99,999) y `srp.folios` (cada folio, con la celda, la versión de capas y el punto congelados), y el
  disparador que impide cambiar o anular un folio. `05-srp-rol-y-grants.sql`: lo que `srp_api` puede hacer
  con ellos.
- `servidor/cargar.js`: los folios que trae la carga quedan registrados y cada celda sigue después de su
  folio más alto (la demostración trae 17,179 folios simulados en 611 celdas).
- `bitacora.ts`: las acciones de la bitácora son las de la regla de la tabla.
- Pruebas: `recepcion.test.js`, nueva. `esquema.test.js` y `datos.test.js`: el folio no cambia, la cuenta
  del servicio no lo borra y cada celda queda después de su folio más alto. Se ajustó una prueba anterior
  que intentaba cambiar el formato del folio de un árbol que ya tenía folio: ahora lo detiene primero la
  regla de que el folio no cambia, y la prueba revisa el formato en un árbol sin folio.
- `servidor/README.md`, `docs/ALINEACION-SIA.md` y `docs/FASE2-Y-TRASPASO.md`: el avance.

**Pantalla: qué se agregó y qué se quitó.** Nada: la aplicación todavía no habla con el servidor.

**Verificación.**
- Servidor: 53 pruebas, 0 fallas, sin avisos.
  - 12 envíos al mismo tiempo en una celda dieron 12 folios distintos y seguidos.
  - En el tope de 99,999, el árbol quedó PROVISIONAL sin que el contador se moviera.
  - Ni quien administra la base pudo cambiar o borrar un folio.
- En la copia desechable de `sia-backend`: `typecheck` y `build` sin errores, y la prueba de humo 16 de 16.
  Ahí una cuenta de cabo mandó una jornada y un árbol, y recibió el folio `CUH-021-00042`, que sigue al más
  alto de la demostración en esa celda.
- Al terminar, la base local quedó sin datos de prueba. La secuencia de las celdas que usaron las
  pruebas avanzó, como debe: los huecos se aceptan.

No se probó: la cola del teléfono mandando de verdad, que llega en el paso 4.

**Siguiente paso.** 3b: ediciones, eliminaciones, restauraciones y sustituciones, con la regla de no
escribir sobre una versión vieja (S-16).

## Bloque 213 — Editar, eliminar, restaurar, sustituir y mover árboles en el servidor (14-10-2026)

Sin cambio en la aplicación: sigue la versión 0.9.64. Paso 3b (D293).

**Qué cambió.**
- `servidor/src/modulos/srp/recepcion-arboles.ts`, nuevo: las seis operaciones de los árboles (alta,
  edición, eliminación, restauración, sustitución y cambio de jornada), con las reglas y la bitácora de la
  aplicación.
- `recepcion-apoyo.ts`, nuevo: la forma de la respuesta, la versión de un registro, el punto, el folio y
  el reporte que deja de estar vigente. `recepcion-jornadas.ts`, nuevo: el alta de jornadas.
  `recepcion.ts` queda con la ruta.
- Pruebas: `recepcion.test.js`, con cinco más. Cubren editar, eliminar y restaurar, sustituir, mover, el
  alcance de cada perfil y la versión vieja. La cuenta de prueba de coordinación tiene a su cargo al cabo
  de prueba.
- `servidor/README.md`, `docs/ALINEACION-SIA.md` y `docs/FASE2-Y-TRASPASO.md`: el avance.

**Pantalla: qué se agregó y qué se quitó.** Nada: la aplicación todavía no habla con el servidor.

**Verificación.**
- Servidor: 58 pruebas, 0 fallas, sin avisos. Las cinco nuevas pasaron a la primera.
  - Un cambio sobre una versión vieja no escribió y devolvió lo vigente.
  - Un reenvío no se repitió.
  - Eliminar un sustituto devolvió al original, y restaurarlo lo volvió a sustituir.
  - La coordinación corrigió un árbol de su cuadrilla; otro cabo y la dirección no pudieron.
- En la copia desechable de `sia-backend`: `typecheck` y `build` sin errores, y la prueba de humo 17 de 17.
  La nueva edita el árbol recibido sobre su versión: se aplica y el folio no cambia.
- Al terminar, la base local quedó sin datos de prueba.

No se probó: la cola del teléfono mandando estos cambios, que llega en el paso 4.

**Siguiente paso.** 3c: la vida de la jornada en el servidor. Editarla, cerrarla, reabrirla, el relevo,
la solicitud al editarla, el reporte entregado y eliminar una jornada vacía.

## Bloque 214 — La vida de la jornada en el servidor (14-10-2026)

Sin cambio en la aplicación: sigue la versión 0.9.64. Paso 3c (D294).

**Qué cambió.**
- `servidor/src/modulos/srp/recepcion-jornadas.ts`: editar, cerrar, reabrir, marcar puntos revisados,
  datos de cierre, reporte entregado, relevo y eliminar, con las reglas, los mensajes y la bitácora de la
  aplicación. Al editar se conserva el solicitante que ya tenía la jornada, aunque se haya desactivado.
- `recepcion.ts`: las ocho operaciones nuevas y la lista completa de lo que lleva cada una.
- Pruebas: `recepcion.test.js`, con cinco más, y una cuenta de cabo y un vehículo de prueba nuevos.
- `servidor/README.md`, `docs/ALINEACION-SIA.md` y `docs/FASE2-Y-TRASPASO.md`: el avance.

**Pantalla: qué se agregó y qué se quitó.** Nada: la aplicación todavía no habla con el servidor.

**Verificación.**
- Servidor: 63 pruebas, 0 fallas, sin avisos. Las cinco nuevas pasaron a la primera.
  - Editar la jornada movió de fecha a su árbol del día de inicio y no al de otro día, y no dejó que
    empezara después de él.
  - Reabrirla dejó sin vigencia su reporte.
  - En una jornada cerrada no se pudo registrar.
  - Tras el relevo registró el cabo que la recibió y el titular ya no, hasta que se la devolvieron.
  - Una jornada con un árbol eliminado no se pudo eliminar.
- En la copia desechable de `sia-backend`: `typecheck` y `build` sin errores, y la prueba de humo 17 de 17.
- Al terminar, la base local quedó sin datos de prueba.

No se probó: la aplicación mandando estas operaciones, que llega en el paso 4.

**Siguiente paso.** 3d: las fotografías como archivos, fuera de la base y de lo publicado, con su estimado
de espacio (§ 6.11 de la alineación).

## Bloque 215 — Las fotografías como archivos (14-10-2026)

Sin cambio en la aplicación: sigue la versión 0.9.64. Paso 3d (D295).

**Qué cambió.**
- `servidor/src/modulos/srp/fotografias.ts`, nuevo: subir, bajar y medir el uso de las fotografías.
  `config.ts`: `SRP_FOTOS_DIR` y `SRP_FOTO_MAXIMO_KB`.
- `05-srp-fotografias.sql`, nuevo: `srp.fotografias`. El guion de la cuenta pasa a
  `06-srp-rol-y-grants.sql`, con el permiso de sólo agregar registros de fotografías.
- `servidor/cargar.js`: las 707 fotografías de la demostración quedan como archivos en
  `servidor/local/fotos`, que no se sube, y los árboles sin la imagen.
- `src/iniciar.ts`: fuera del SIA, las fotografías van a `servidor/local/fotos` si no se dice otra carpeta.
- Pruebas: `fotografias.test.js`, nueva. `esquema.test.js` y `datos.test.js`: el registro sólo crece, y la
  demostración queda con sus fotografías como archivos, con la misma huella.
- `servidor/README.md`, `docs/ALINEACION-SIA.md` (§ 6.11) y `docs/FASE2-Y-TRASPASO.md`: el avance.

**Pantalla: qué se agregó y qué se quitó.** Nada: la aplicación todavía no habla con el servidor.

**Verificación.**
- Servidor: 68 pruebas, 0 fallas. El único aviso del registro es el que provoca a propósito la prueba del
  archivo que falta.
- En la copia desechable de `sia-backend`: `typecheck` y `build` sin errores, y la prueba de humo 18 de 18.
  La nueva sube la fotografía del árbol recibido; queda como archivo fuera de la base y se descarga igual.
- Al terminar, la base local quedó sin datos de prueba y la carpeta temporal de las pruebas, borrada.

No se probó: la aplicación mandando fotografías, que llega en el paso 4, ni una carpeta del SIA, que
todavía no existe.

**Siguiente paso.** Los parámetros en el servidor (D195). Luego, la prioridad congelada con el árbol y la
jornada, y el aviso de posible duplicado.

## Bloque 216 — Los parámetros en el servidor (14-10-2026)

Sin cambio en la aplicación: sigue la versión 0.9.64. Lo que decidió D195, hecho en el servidor (D296).

**Qué cambió.**
- `servidor/src/modulos/srp/parametros.ts`, nuevo: los trece parámetros con su valor de arranque, su rango
  y su descripción; `GET /parametros` y `PUT /parametros/:clave`.
- `06-srp-parametros.sql`, nuevo: `srp.parametros`. El guion de la cuenta pasa a `07-srp-rol-y-grants.sql`.
- `recepcion-apoyo.ts`: el margen del límite de la Ciudad sale del parámetro.
- Pruebas: `parametros.test.js`, nueva. `esquema.test.js`: la tabla nueva.
- `servidor/README.md` y `docs/FASE2-Y-TRASPASO.md`: el avance.

**Pantalla: qué se agregó y qué se quitó.** Nada. La pantalla de Parámetros sigue siendo de sólo consulta y
lee `js/config.js` hasta que la aplicación hable con el servidor; entonces podrá cambiarlos, y ese cambio
de pantalla se muestra antes a Liber.

**Verificación.**
- Servidor: 71 pruebas, 0 fallas. El único aviso del registro es el que provoca a propósito la prueba de la
  fotografía que falta.
- Los trece valores de arranque son los de `js/config.js`, y son justo los que lee la pantalla.
- Con margen 0, un punto a unos cientos de metros fuera del límite se rechazó; con margen 1000, se recibió
  con la alcaldía más cercana.
- En la copia desechable de `sia-backend`: `typecheck` y `build` sin errores, y la prueba de humo 19 de 19.
- Al terminar, los parámetros quedaron sin cambios guardados y la base local sin datos de prueba.

No se probó: los teléfonos recibiendo los parámetros, que llega en el paso 4.

**Siguiente paso.** La prioridad congelada con el árbol y la jornada (fila 19), y el aviso de posible
duplicado (fila 8).

## Bloque 217 — La prioridad de la colonia, congelada en el servidor (14-10-2026)

Sin cambio en la aplicación: sigue la versión 0.9.64. Lo que decidieron D249 y D250, hecho en el
servidor (D297).

**Qué cambió.**
- `04-srp-sobre-territorio.sql`: `srp.prioridad(lat, lng)` y `srp.prioridades`. `07-srp-rol-y-grants.sql`:
  lo que `srp_api` puede hacer con ellas.
- `recepcion-apoyo.ts`: `congelarPrioridad`. La recepción congela la prioridad de cada jornada, árbol y
  sustituto que entra, y la recalcula si se corrige el punto de un árbol.
- `servidor/cargar.js`: congela la de lo que carga, como si lo recibiera.
- Pruebas:
  - `recepcion.test.js`: la prioridad se congela, se conserva aunque cambie la capa y se recalcula al
    corregir el punto.
  - `datos.test.js`: cada árbol y cada jornada con punto tiene la suya, igual a la que da la capa.
  - `esquema.test.js`: la tabla nueva.
- `servidor/README.md` y `docs/FASE2-Y-TRASPASO.md`: el avance.

**Pantalla: qué se agregó y qué se quitó.** Nada: la aplicación todavía no habla con el servidor.

**Verificación.**
- Servidor: 73 pruebas, 0 fallas.
- Un tropiezo: la primera versión de la tabla identificaba el registro sin llave. Las pruebas dejaron 55
  renglones sueltos, y lo mismo habría pasado al eliminar una jornada vacía. Ahora cada renglón tiene su
  llave y se va con su árbol o su jornada; tras las pruebas, 18,784 prioridades congeladas para los
  18,784 árboles y jornadas con punto.
- En la copia desechable de `sia-backend`: `typecheck` y `build` sin errores, y la prueba de humo 19 de 19.

No se probó: mostrarla en Supervisión y en el reporte desde el servidor, que llega al conectar la
aplicación.

**Siguiente paso.** El aviso de posible duplicado y la bandeja de doble conteo entre instituciones (fila 8).

## Bloque 218 — El posible duplicado y la bandeja de doble conteo, en el servidor (14-10-2026)

Sin cambio en la aplicación: sigue la versión 0.9.64. Lo que decidieron S-05 y D249, hecho en el servidor
(D298).

**Qué cambió.**
- `07-srp-duplicados.sql`, nuevo:
  - `srp.vecinos`, que busca el árbol cercano que podría ser el mismo;
  - la bandeja `srp.duplicados`;
  - un índice para la peor precisión.
- El guion de la cuenta pasa a `08-srp-rol-y-grants.sql`.
- `servidor/src/modulos/srp/duplicados.ts`, nuevo: la revisión al recibir y las dos rutas de la bandeja.
- `recepcion-arboles.ts`: revisa al recibir un árbol nuevo, un sustituto, uno restaurado o uno con el
  punto corregido.
- `permisos.ts`: `duplicado.revisar`, una acción que por ahora sólo existe en el servidor.
- Pruebas:
  - `duplicados.test.js`, nueva.
  - `permisos.test.js`: la acción nueva no está en la aplicación, y sólo la Administración global la tiene.
  - `esquema.test.js`: la tabla nueva.
- `servidor/README.md` y `docs/FASE2-Y-TRASPASO.md`: el avance. El README dice también, entre las pruebas,
  la de la prioridad congelada del bloque 217.

**Pantalla: qué se agregó y qué se quitó.** Nada: la aplicación todavía no habla con el servidor. La pantalla
de la bandeja, para la Administración global, se le mostrará antes a Liber.

**Verificación.**
- Servidor: 80 pruebas, 0 fallas. El único aviso del registro es el que provoca a propósito la prueba
  de la fotografía que falta.
- Antes de escribir la regla se midió sobre la demostración, con la suma de las precisiones (27 m en
  promedio):
  - seis de cada diez árboles tendrían un vecino así dentro de su jornada: por eso esos se dejan al
    teléfono;
  - 355 tienen uno de su institución en otra jornada;
  - 270 tienen uno de otra institución, 27 de ellos a menos de 4 m.
  - Buscar los vecinos de un árbol tarda de 1 a 4 ms, con el índice del punto.
- Dos tropiezos:
  - la prueba nueva usaba un programa que no está disponible para empresas;
  - buscaba su lugar sin árboles ubicando 441 puntos, y tardaba 18 s. Ahora ubica sólo los diez más
    céntricos, y la prueba completa tarda 1.6 s.
- En la copia desechable de `sia-backend`: `typecheck` y `build` sin errores, y la prueba de humo 20 de 20.
  La nueva comprobación es que la Administración ve la bandeja y el cabo no.
- Al terminar, la bandeja quedó vacía y la base local sin datos de prueba.

No se probó: la pantalla de la bandeja ni el aviso en el teléfono, que llegan al conectar la aplicación.

**Siguiente paso.** El paso 4: que la aplicación hable con el servidor. Antes de tocar pantallas, se le
muestran a Liber el antes y el después de Parámetros y la propuesta de la bandeja.

## Bloque 219 — Las pantallas aprobadas y la misma especie en los posibles duplicados (14-10-2026)

Sin cambio en la aplicación: sigue la versión 0.9.64 (D299).

**Lo que se le mostró a Liber.** Capturas de la aplicación con los datos de demostración, con la propuesta
armada encima sólo para la captura, sin cambiar código:
- Parámetros hoy y con «Editar», y el diálogo para editar un valor;
- Configuración con la tarjeta nueva de la bandeja;
- la bandeja de posibles duplicados, en computadora y en teléfono.

Liber aprobó las dos pantallas como se ven. De las tres reglas para la bandeja eligió la segunda: la suma de
las precisiones, sólo entre árboles de la misma especie. En la demostración, eso deja 32 parejas, contra 351
con la regla anterior y 11 con 4 m fijos.

**Qué cambió.**
- `07-srp-duplicados.sql`: `srp.especie_clave`, la especie para comparar. `srp.vecinos` sólo cuenta los de la
  misma especie.
- `08-srp-rol-y-grants.sql`: `srp_api` usa la función nueva.
- `datos/esquema.json` y `datos/DICCIONARIO-DATOS.md`: la regla S-05 dice la misma especie y la bandeja.
  `js/esquema.js` no cambia: no lleva las reglas.
- `duplicados.test.js`: una prueba más. Otra especie a un metro no avisa; el mismo nombre escrito en «Otra
  especie» con otras mayúsculas y sin acento, sí.
- `servidor/README.md` y `docs/FASE2-Y-TRASPASO.md`: la regla y el avance.

**Pantalla: qué se agregó y qué se quitó.** Nada todavía: se programan al conectar la aplicación.

**Verificación.**
- Servidor: 81 pruebas, 0 fallas. El único aviso del registro es el de la fotografía que falta, a propósito.
- `pruebas/auditoria.py`: 144 comprobaciones, 0 hallazgos.
- En la copia desechable de `sia-backend`: `typecheck` y `build` sin errores, y la prueba de humo sin fallas.
- La base local quedó sin datos de prueba.
- Dos tropiezos:
  - el guion que escribió la función puso los acentos como caracteres invisibles en lugar de su código de escape; se corrigió;
  - el generador del diccionario escribe con saltos de línea de Windows, y `js/esquema.js` parecía cambiado
    entero sin cambiar nada. Se dejó como estaba.

No se probó: las especies reales. En la demostración se asignaron al azar, así que con datos reales la
diferencia entre las dos reglas será menor.

**Siguiente paso.** El paso 4: que la aplicación hable con el servidor, por partes.

## Bloque 220 — La conexión de la aplicación con el servidor (14-10-2026)

**Versión 0.9.65.** Primera parte del paso 4 (D300).

| Qué | Cómo queda |
|---|---|
| Entrar con datos reales | El servicio verifica correo y contraseña; bajan la cuenta y los catálogos |
| Volver a abrir | Se entra sin esperar, también sin señal; con señal, el servicio confirma la sesión y pone al día cuenta y catálogos |
| Sesión que ya no vale | Vuelve el acceso con el mensaje del servicio; lo guardado se queda |
| Contraseña temporal | Se dice que todavía no se puede cambiar desde la aplicación, y no se entra |
| Cerrar sesión | Cierra también la del servicio |
| En desarrollo | `servir.py` reenvía `/api/` al servicio local; `prueba_conexion.py` prueba lo anterior en un navegador |

**Qué cambió.**
- `js/config.js`:
  - `API` (`/api/srp`) y `ESPERA_SERVIDOR_MS` (20 s);
  - con `ES_FICTICIO: false` el acceso es el del servicio;
  - `ETAPA` pasa al bloque 220.
- `js/servidor.js`, nuevo: el único lugar que habla con el servicio.
- `js/sesion.js`: el acceso con el servidor, la confirmación al abrir y la sesión perdida.
- `js/almacen.js`: `reemplazar`, para lo que llega del servidor.
- `js/app.js`: entrar espera la respuesta, con el botón inactivo mientras tanto, y la sesión se confirma
  al abrir.
- `index.html`: el archivo nuevo y la marca 0.9.65; `VERSION`.
- `pruebas/servir.py`: reenvía `/api/`.
- `pruebas/prueba_conexion.py` y `pruebas/apoyo_servidor.mjs`, nuevos.
- `pruebas/prueba.py`: el mensaje del acceso simulado con datos reales.
- Documentación:
  - `README.md` y `servidor/README.md`: cómo se entra y cómo se usan juntos;
  - `docs/FASE2-Y-TRASPASO.md`: el avance;
  - `docs/MEJORAS.md`: la versión al pie.

**Pantalla: qué se agregó y qué se quitó.** Con datos de prueba, nada. Con datos reales:
- el botón «Entrar» queda inactivo mientras responde el servicio;
- los mensajes de acceso son los del servicio;
- al vencer la sesión aparece el aviso que lo explica.

**Verificación.**
- Aplicación: `prueba.py`, fallas: 0 de 1440. `auditoria.py`, 144 comprobaciones sin hallazgos; la
  norma de la hoja, sin hallazgos.
- Conexión: `prueba_conexion.py`, 18 de 18, a la primera:
  - con datos reales, nada de prueba en pantalla;
  - una contraseña equivocada, sin conexión y una temporal, cada una con su mensaje;
  - al entrar bajan la cuenta (cookie sólo HTTP que la página no lee) y los catálogos (79 especies,
    22 instituciones);
  - volver a abrir confirma la sesión, y sin señal se abre igual;
  - un cambio de nombre en el servidor llega;
  - la sesión vencida pide la contraseña y conserva lo guardado;
  - «Cerrar sesión» cierra la del servicio.
- Al terminar, la base local quedó sin cuentas de prueba y la cuenta local devolvió el rol `srp_api`.
- Un tropiezo: la primera corrida de `prueba.py` se detuvo en la sección del directivo. El PDF del reporte
  no se descargó en 60 s, y ese PDF dibuja el croquis con mosaicos de Esri, de internet. La sección sola
  pasó 9 de 9, y la corrida completa repetida, 0 fallas. No tiene que ver con el acceso.

No se probó:
- en un teléfono real, ni en Safari;
- el servidor web del SIA: se probó con `servir.py`, que hace lo mismo en esta computadora;
- la sesión perdida a media captura: hoy sólo se descubre al abrir, y al subir lo capturado (4c) se
  cuidará que no saque a nadie de un árbol a medias.

**Siguiente paso.** 4b: bajar del servidor las jornadas, los árboles, los parámetros y las cuentas del
alcance de cada quien.

## Bloque 221 — Lo que baja del servidor, y lo enviado sólo en memoria (14-10-2026)

**Versión 0.9.66.** Segunda parte del paso 4 (D301).

Antes de programar se encontró que la idea de bajar las jornadas y los árboles al teléfono chocaba con S-11,
que decidió que el teléfono no acumule historial. Liber eligió seguir S-11 y aprobó, con capturas de la
propuesta, la franja «Sin señal» de Registros y Jornadas y el aviso de Mi avance.

| Qué | Cómo queda con datos reales |
|---|---|
| Catálogos, cuenta, cuentas que se ven y parámetros | Bajan al entrar y al abrir con señal, y se quedan en el teléfono |
| Lo enviado | Llega del servidor y vive sólo en memoria; al cerrar no queda nada |
| Sin señal | Registros y Jornadas, sólo lo del teléfono con su franja; Mi avance, Supervisión y Fotografías, sólo su aviso |
| Servidor con falla | Lo mismo, diciendo «No se pudo traer lo enviado» |
| Al volver la señal | Se confirma la sesión y se trae lo que faltaba |
| Parámetros | Los del servidor valen en el teléfono, también al abrir sin señal |

**Qué cambió.**
- Servidor:
  - `cuentas.ts`: `GET /cuentas`, las cuentas que ve cada quien;
  - `permisos.test.js`: qué cuentas ve cada perfil.
- Aplicación:
  - `js/remoto.js`, nuevo;
  - `js/almacen.js`: lo enviado junto con lo del teléfono, y las lecturas «Locales»;
  - `js/sesion.js`: lo que baja al entrar y al confirmar, y soltar lo enviado al salir;
  - `js/app.js`: los parámetros guardados al abrir y la vuelta de la señal;
  - `js/registros.js` y `js/jornadas.js`: el total;
  - `js/conexion.js` y `js/envio.js`: cuentan sólo lo del teléfono;
  - `index.html` y `css/estilos.css`: la franja y el aviso; la marca 0.9.66 y `VERSION`.
- Pruebas: `prueba_conexion.py` y su apoyo, con lo nuevo.
- Documentación:
  - `README.md` y `servidor/README.md`: lo que baja, lo enviado y las cuentas;
  - `docs/FASE2-Y-TRASPASO.md`: el avance y el estado de S-11;
  - `docs/MEJORAS.md`: la versión al pie.

**Pantalla: qué se agregó y qué se quitó.** Con datos de prueba, nada. Con datos reales, lo aprobado:
- la franja ámbar «Sin señal» o «No se pudo traer lo enviado» arriba de Mis registros y de Jornadas;
- su total dice «en este teléfono», o «Trayendo lo enviado del servidor…» mientras llega;
- en Mi avance, Supervisión y Fotografías, el aviso centrado en lugar de su contenido.

**Verificación.**
- Servidor: 82 pruebas, 0 fallas.
- Aplicación: `prueba.py`, fallas: 0 de 1440. `auditoria.py`, 144 comprobaciones sin hallazgos; la
  norma de la hoja, sin hallazgos.
- Conexión: `prueba_conexion.py`, 29 de 29. Además de lo del bloque 220:
  - el cabo baja sólo su cuenta, la única con correo;
  - lo que mandó llega del servidor y se ve en Mis registros y Jornadas, con 0 renglones guardados en el
    teléfono;
  - un parámetro cambiado en el servidor llega, y sin señal se queda;
  - sin señal, la franja de Mis registros y el aviso de Mi avance;
  - con falla del servidor, su franja;
  - «Cerrar sesión» suelta lo enviado;
  - la Administración baja 32 cuentas con correo y trae 17,481 árboles y 1,306 jornadas en 4.4 s, sin
    guardarlos.
- En la copia desechable de `sia-backend`: `typecheck` y `build` sin errores. La prueba de humo, con una
  comprobación nueva (qué cuentas ve la Administración y cuáles el cabo): una corrida tuvo una falla que no
  se alcanzó a ver, porque sólo se guardó el final; las tres siguientes, 21 de 21.
- Tres tropiezos de la ruta nueva, que la prueba atrapó antes de subir:
  - comparar un id con una lista de ids;
  - un alias que chocaba con los de las reglas de permisos;
  - un parámetro que no se usaba en un caso.
- La primera corrida de `prueba.py` dio 5 fallas que dependen del tiempo:
  - el color del atajo activo medido a media transición;
  - cuatro del envío simulado, que le da 300 ms a «Enviar ahora».
  La computadora estaba muy ocupada. Ninguna toca lo que cambió, porque con datos de prueba `js/remoto.js`
  no corre, y la corrida repetida dio 0.
- Al terminar, la base local sin datos de prueba.

No se probó:
- las fotografías de lo enviado, que todavía no se piden al servidor;
- un teléfono real, ni Safari;
- con cuántos datos se vuelve lenta la descarga en un teléfono con mala señal.

**Siguiente paso.** Las fotografías de lo enviado, pedidas al servidor al verlas; luego 4c, subir lo
capturado.

## Bloque 222 — Las fotografías de lo enviado (14-10-2026)

**Versión 0.9.67.** Lo que quedó pendiente del bloque 221 (D302).

| Qué | Cómo queda con datos reales |
|---|---|
| Fotografía de un árbol enviado | Se pide al servidor al verla: en la tarjeta y el detalle de Mis registros, en Fotografías y al corregirlo |
| Descargar | Una, o todas en ZIP, pedidas al servidor; si alguna no llega, se dice cuántas |
| Copia en el teléfono | Ninguna: el servidor responde `no-store` |
| La que no llegó | No se ve rota: queda la miniatura vacía, o no ocupa cuadro en Fotografías |

**Qué cambió.**
- Servidor: `fotografias.ts` responde `no-store` en lugar de dejar que el navegador la guarde un año;
  `fotografias.test.js` lo comprueba.
- Aplicación:
  - `js/foto.js`: de dónde sale la fotografía que se ve, sus bytes para descargarla, y quitar la que no
    llega;
  - `js/registros.js`, `js/galeria.js` y `js/formulario.js` la usan;
  - `js/app.js` lo arranca;
  - `css/estilos.css`: lo que se quita no ocupa lugar;
  - la marca 0.9.67 y `VERSION`.
- Pruebas: `prueba_conexion.py`, con una fotografía en el servidor y una que nunca llegó; su apoyo borra las
  fotografías de prueba y la prueba, su carpeta.
- Documentación: los README, `docs/FASE2-Y-TRASPASO.md` y `docs/MEJORAS.md`.

**Pantalla: qué se agregó y qué se quitó.** Con datos de prueba, nada. Con datos reales:
- las fotografías de lo enviado aparecen donde ya aparecían las del teléfono;
- la que no llegó deja la miniatura vacía de siempre.

**Verificación.**
- Servidor: 82 pruebas, 0 fallas.
- Aplicación: `prueba.py`, fallas: 0 de 1440. `auditoria.py`, 144 comprobaciones sin hallazgos; la
  norma de la hoja, sin hallazgos.
- Conexión: `prueba_conexion.py`, 31 de 31:
  - la fotografía del servidor se ve en Mis registros y en Fotografías;
  - se descarga entera y no queda nada en el teléfono;
  - la que nunca llegó deja la miniatura vacía y no ocupa cuadro.
- En la copia desechable de `sia-backend`: `typecheck` y `build` sin errores, y la prueba de humo 21 de 21
  dos veces.
- Un tropiezo: la limpieza de la prueba no borraba el registro de la fotografía antes del árbol, y la primera
  corrida dejó sus cuentas en la base. Se corrigió y se limpiaron. Las carpetas temporales de fotografías de
  corridas anteriores, que eran de la prueba, se borraron, y la prueba ya borra la suya.
- Al terminar, la base local sin datos de prueba.

No se probó: en un teléfono real, cuánto tarda una página de miniaturas con mala señal.

**Siguiente paso.** 4c: subir lo capturado al servidor —jornadas, árboles, cambios y fotografías— con su
folio, quitando del teléfono lo que el servidor confirme, salvo la jornada abierta.

## Bloque 223 — El envío real (14-10-2026)

**Versión 0.9.68.** Tercera parte del paso 4 (D303). Base del teléfono en la versión 10.

| Qué | Cómo queda con datos reales |
|---|---|
| Cada cambio | Se anota en la cola de envío en la misma transacción, como la operación del servidor |
| Enviar | Solo, al guardar, al volver la señal, al volver a la aplicación y cada minuto; en orden y con su versión |
| La respuesta | Trae el folio y lo que pone el servidor; la fotografía sube después de su árbol |
| Lo que el servidor no acepta | Se queda con su motivo y se dice; resolverlo desde la pantalla es 4d |
| Al cerrar y entregar el reporte | Lo recibido sale del teléfono y se sigue viendo como enviado |
| Sesión vencida a medio árbol | Se avisa; se pide entrar al guardarlo |

**Qué cambió.**
- `js/cola.js`, nuevo.
- `js/almacen.js`: el almacén `envios` (migración 10), las escrituras que anotan en la cola, y las de sólo
  el teléfono.
- `js/envio.js`, `js/conexion.js`, `js/registros.js` y `js/formulario.js`: el envío real con lo que ya se
  veía del simulado.
- Los quince lugares que cambian jornadas o árboles dicen su operación: `formulario.js`, `registros.js`,
  `jornadas.js`, `jornada-activa.js` y `reportes.js`.
- `js/servidor.js`: subir una fotografía. `js/sesion.js`: la sesión que vence a medio árbol.
- `js/app.js`: la cola al abrir.
- `js/config.js`: la base, versión 10.
- `index.html` y `VERSION`: la marca 0.9.68.
- `datos/esquema.json` y `datos/DICCIONARIO-DATOS.md`: la cola, entre lo que guarda el teléfono; la versión
  de la base, que decía 8.
- Pruebas:
  - `prueba.py`: la base en la versión 10;
  - `prueba_conexion.py` y su apoyo: el envío real.
- Documentación: `README.md`, `docs/FASE2-Y-TRASPASO.md` y `docs/MEJORAS.md`.

**Pantalla: qué se agregó y qué se quitó.** Con datos de prueba, nada. Con datos reales se ve lo mismo que
con el envío simulado, sin «(simulado)». Hay dos avisos nuevos:
- «El servidor no aceptó…», con el motivo del servidor;
- el de la sesión vencida con un árbol a medias.

**Verificación.**
- Aplicación: `auditoria.py`, 144 comprobaciones sin hallazgos. `prueba.py` dio 5 fallas de 1440, y las cinco
  eran pruebas que esperaban la base en la versión 9: lo que comprobaban estaba bien, ya en la 10. Se
  corrigieron:
  - tres secciones corridas solas, 0 fallas;
  - las otras dos dependen del recorrido completo y no corren solas: sus valores, en la corrida, eran
    justo los nuevos.
  No se repitió la corrida completa.
- Conexión: `prueba_conexion.py`, 41 de 41, capturando en la pantalla con datos reales:
  - la jornada iniciada llega al servidor y se queda en el teléfono;
  - el árbol llega con su fotografía y el folio del servidor vuelve al teléfono; la franja dice «enviado»;
  - sin conexión, el árbol queda por enviar y la pastilla lo cuenta; al volver sale;
  - una corrección llega como cambio;
  - si otra persona cambió el árbol antes, el servidor no escribe encima, y el cambio se queda con su motivo
    y se dice;
  - cerrada la jornada y entregado su reporte, sale del teléfono con lo recibido y se sigue viendo; el árbol
    con el cambio rechazado se queda;
  - la sesión que vence a medio árbol no saca a nadie del formulario.
- Tropiezo: la prueba nueva no ubicaba la jornada antes de iniciarla (ahora se pide), así que el árbol caía
  en otra jornada que ya tenía sus previstos. Era de la prueba, no de la aplicación.
- La base local quedó sin datos de prueba, y la prueba borra sus carpetas.

No se probó:
- en un teléfono real, ni con mala señal de verdad;
- un envío de más de cien operaciones;
- dos personas que comparten teléfono con cambios por enviar.

**Siguiente paso.** 4d: qué hacer desde la pantalla con lo que el servidor no acepta. Probablemente necesite
una pantalla o un aviso nuevo, que se muestra antes.

## Bloque 224 — Lo que el servidor no aceptó (15-10-2026)

**Versión 0.9.69.** Cuarta parte del paso 4 (D304).

| Caso | Qué ofrece «Revisar» |
|---|---|
| Alguien más cambió el registro antes | «Enviar mi cambio otra vez» o «Quedarme con lo del servidor» |
| Los datos no pasan | «Corregir»; y «Eliminar este registro» si nunca llegó, o «Descartar mi cambio» |
| Sin permiso, ya no está o ya cambió de estado | «Eliminar este registro» si nunca llegó; si no, «Descartar mi cambio» |
| Falló el servidor | «Enviar otra vez» |

**Qué cambió.**
- `js/rechazos.js`, nuevo: la ventana «Revisar».
- `js/cola.js`: el estado «rechazado», el motivo de cada campo, y enviar otra vez, descartar y eliminar un
  alta; un rechazo por datos se vuelve a intentar al corregir el registro; «sin base» del servidor espera.
- `js/envio.js`: la franja dice antes lo que el servidor no aceptó, con «Revisar»; el aviso remite a ella.
- `js/registros.js`, `js/jornadas.js` y `js/formulario.js`: «No se pudo enviar».
- `js/app.js`: al volver a la entrada se cierra cualquier ventana abierta.
- `index.html` y `css/estilos.css`: la ventana y sus estilos; la marca roja.
- `datos/esquema.json` y `datos/DICCIONARIO-DATOS.md`: la cola dice qué pasa con lo rechazado.
- `VERSION`, `js/config.js` e `index.html`: la marca 0.9.69.
- Pruebas: `prueba_conexion.py` y su apoyo, que ahora dice quién cambió el árbol.
- Documentación: `README.md`, `docs/FASE2-Y-TRASPASO.md` y `docs/MEJORAS.md`.

**Pantalla: qué se agregó y qué se quitó.** Con datos de prueba, nada. Con datos reales:
- se agregó la franja «El servidor no aceptó…» con «Revisar», la ventana «Cambios que el servidor no
  aceptó» y la marca «No se pudo enviar» en las tarjetas y en la franja «Guardado»;
- el aviso de un rechazo cambió: ya no pide «vuelva a hacer su cambio», remite a «Revisar»;
- no se quitó nada.

**Verificación.**
- Conexión: `prueba_conexion.py`, 50 de 50, con datos reales en la pantalla:
  - el rechazo por versión pone la franja y la marca, y la ventana dice de qué árbol es, qué se cambió y por
    qué;
  - «Enviar mi cambio otra vez» llega al servidor; «Quedarme con lo del servidor» deja en el teléfono lo que
    puso la otra persona;
  - dos altas con el punto fuera de la Ciudad dan el motivo del servidor; «Corregir» abre el árbol, y al
    guardarlo se envía y vuelve con su folio; «Eliminar este registro» pide confirmación y lo quita con su
    historial;
  - una corrección de la jornada que no pasa pone la marca en su tarjeta, y «Descartar mi cambio» la deja
    como la tiene el servidor.
- Tropiezos, de la prueba y no de la aplicación: un texto mal armado en una comprobación; una corrida no
  pudo imprimir sus resultados por los acentos en la consola; y la prueba dejaba abierta la ventana antes de
  escribir en el formulario. Esto último enseñó un caso real: con la sesión vencida, la ventana se quedaba
  encima de la entrada. Ya se cierra.
- En una corrida falló una vez la comprobación de Fotografías (la que no llegó tardó en ocultar su cuadro);
  no se repitió en la siguiente. No toca nada de este bloque.
- Aplicación: `auditoria.py`, 144 comprobaciones sin hallazgos. `prueba.py`, 1 falla de 1,440: en el reporte con
  comentarios, la consola registró dos veces que el servidor de mapas de Esri negó un mosaico al armar el
  PDF. Es del proveedor del mapa, en una sección que no toca nada de este bloque; no se repitió la corrida.
  (La primera corrida se cortó a medias cuando se apagó el servidor de la aplicación con la sesión.)
- `auditoria_css.py`: 0 hallazgos.
- La base local quedó sin datos de prueba.

No se probó:
- en un teléfono real;
- «Enviar otra vez» tras una falla del servidor, ni el rechazo de una fotografía: no hay cómo provocarlos
  en la prueba;
- eliminar un sustituto que el servidor no aceptó (el código devuelve el original a «plantado», pero no
  hay prueba que lo recorra).

**Siguiente paso.** 4e, la administración conectada: catálogos, Parámetros editable y la bandeja de
posibles duplicados, con las pantallas que ya aprobó Liber (D299).

## Bloque 225 — Los catálogos, en el servidor (15-10-2026)

**Versión 0.9.70.** Primera parte de 4e (D305).

| Qué | Con datos reales |
|---|---|
| Agregar, editar, activar, desactivar y eliminar | Van al servidor; el teléfono guarda lo que responde |
| Lo que el servidor no acepta | Vuelve como error del campo, con el formulario abierto |
| Cuántos registros usan cada valor | Lo cuenta el servidor; si no responde, «Sin dato» y no se ofrece eliminar |
| Sin conexión | Se consultan; nada cambia, y se dice |

**Qué cambió.**
- `js/catalogos.js`: con datos reales, los cambios y el uso de cada valor van con el servidor.
- `VERSION`, `js/config.js` e `index.html`: la marca 0.9.70.
- Pruebas: `prueba_conexion.py` recorre los catálogos como Administración; su apoyo lee y da de alta un valor
  de catálogo, y al limpiar quita los que dieron de alta las cuentas de la prueba.
- Documentación: `README.md`, `docs/FASE2-Y-TRASPASO.md` y `docs/MEJORAS.md`.

**Pantalla: qué se agregó y qué se quitó.** Con datos de prueba, nada. Con datos reales la pantalla es la
misma; sólo sin conexión el uso dice «Sin dato», y hay un aviso nuevo: «Sin conexión con el servidor: el
catálogo no cambió…». No se quitó nada.

**Verificación.**
- Conexión: `prueba_conexion.py`, 56 de 56. Con la Administración en la pantalla:
  - un área dada de alta llega al servidor y queda en el teléfono, y el uso de cada área lo cuenta el
    servidor;
  - renombrarla, desactivarla y eliminarla llegan al servidor;
  - si otra persona ya dio de alta ese nombre, el servidor no lo acepta y el formulario lo dice en su campo;
  - sin conexión, desactivar no cambia nada y se dice.
- Aplicación: `prueba.py`, 0 fallas de 1,440; `auditoria.py`, 144 comprobaciones sin hallazgos; `auditoria_css.py`,
  0 hallazgos.
- La base local quedó sin datos de prueba.

No se probó:
- en un teléfono real;
- los demás catálogos uno por uno con el servidor (especies, vehículos, instituciones, solicitantes,
  programas): usan el mismo camino que áreas, y sus reglas ya las compara la prueba de paridad del servidor.

**Hueco encontrado.** Con datos reales la bitácora de lo enviado está en el servidor, no en el teléfono: el
historial de un árbol ya enviado diría «Sin movimientos registrados», y el Registro de cambios de
Configuración sólo vería lo del teléfono.

**Siguiente paso.** Se propone un bloque antes de Parámetros: leer la bitácora del servidor para el
historial del árbol y para el Registro de cambios. Después, Parámetros editables y la bandeja de posibles
duplicados, con las pantallas que aprobó Liber (D299).

## Bloque 226 — La bitácora, desde el servidor (15-10-2026)

**Versión 0.9.71.** Segunda parte de 4e (D306). Liber aceptó hacerla antes de Parámetros.

| Qué | Con datos reales |
|---|---|
| Historial de un árbol ya enviado | Lo trae el servidor, con lo del teléfono que aún espera envío |
| Registro de cambios | Lo trae el servidor; sin respuesta, lo de este equipo, y se dice |
| Orden de la bitácora | Cada renglón con la hora en que se anota: el alta y su folio ya no se cruzan |

**Qué cambió.**
- Servidor: `historial.ts`, nuevo, con `GET /plantaciones/:id/historial` y `GET /cambios`; `rutas.ts` lo
  monta; `bitacora.ts` fecha cada renglón al anotarlo.
- `js/almacen.js`: el historial de un árbol, del servidor o del teléfono. `js/registros.js` lo usa.
- `js/configuracion.js`: el Registro de cambios desde el servidor; los parámetros y los valores eliminados
  bien dichos.
- `VERSION`, `js/config.js` e `index.html`: la marca 0.9.71.
- Pruebas: `servidor/pruebas/historial.test.js`, nueva; `prueba_conexion.py`, el historial y el Registro de
  cambios.
- Documentación: `README.md`, `servidor/README.md`, `docs/FASE2-Y-TRASPASO.md` y `docs/MEJORAS.md`.

**Pantalla: qué se agregó y qué se quitó.** Con datos de prueba, nada. Con datos reales las pantallas son
las mismas, con lo que les faltaba. Hay un aviso nuevo: «Sin conexión con el servidor: se ven sólo los cambios
hechos en este equipo». La edición de un valor ya eliminado dice «elemento eliminado». No se quitó nada.

**Verificación.**
- Servidor: `npm test`, 84 pruebas sin fallas (las 2 nuevas incluidas). La primera corrida de la nueva
  encontró el desorden del alta y su folio.
- En la copia del sistema del SIA: compila (`typecheck`) y la prueba de humo da 22 de 22, con la bitácora.
- Conexión: `prueba_conexion.py`, 59 de 59:
  - el historial de un árbol que ya salió del teléfono trae del servidor su alta, su folio y su corrección,
    en orden;
  - el Registro de cambios trae lo que la Administración hizo con un área, lo más reciente primero;
  - sin conexión, el Registro de cambios dice que sólo ve lo de este equipo.
- Aplicación: `prueba.py`, 0 fallas de 1,440; `auditoria.py`, 144 comprobaciones sin hallazgos; `auditoria_css.py`,
  0 hallazgos.
- La base local quedó sin datos de prueba.

No se probó:
- en un teléfono real;
- el historial de un árbol con un cambio que todavía espera envío, junto con lo del servidor (el código los
  une por la hora; no hay prueba que lo recorra).

**Siguiente paso.** Parámetros editables, con la pantalla que aprobó Liber (D299).

## Bloque 227 — Parámetros, que cambia la Administración (16-10-2026)

**Versión 0.9.72.** Tercera parte de 4e (D307), con la pantalla que aprobó Liber (D299).

| Qué | Con datos reales |
|---|---|
| Cada valor | «Editar», con su diálogo: rango, valor de arranque y «Guardar» |
| El que no es el de arranque | «Cambiado», el día, quién y cuál era |
| La tarjeta de Configuración | «11 valores · 1 cambiado» |
| Al guardar | Este teléfono lo usa al momento; los demás, al conectarse; queda en el Registro de cambios |
| Sin conexión | Sólo se consultan, y se dice |

**Qué cambió.**
- `js/configuracion.js`: Parámetros con el servidor, su diálogo y lo que revisa.
- `index.html`: el diálogo del parámetro; la nota de Parámetros con su identificador.
- `css/estilos.css`: el renglón con «Editar»; en teléfono, el valor bajo el nombre.
- `js/app.js`: el icono de «Guardar» del diálogo.
- `VERSION`, `js/config.js` e `index.html`: la marca 0.9.72.
- Pruebas: `prueba_conexion.py`, Parámetros como Administración; `servidor/pruebas/parametros.test.js`
  busca la función de la pantalla por su firma nueva.
- Documentación: `README.md`, `docs/FASE2-Y-TRASPASO.md` y `docs/MEJORAS.md`.

**Pantalla: qué se agregó y qué se quitó.** Con datos de prueba, nada. Con datos reales, lo aprobado:
«Editar» en cada valor, su diálogo, «Cambiado…» en el que no es el de arranque, la nota nueva arriba y la
cuenta en la tarjeta. Avisos nuevos: «Guardado. Cada teléfono lo recibe la próxima vez que se conecte.» y el
de sin conexión. Se quitó, sólo con datos reales, el «· sólo consulta» de la tarjeta.

**Verificación.**
- Conexión: `prueba_conexion.py`, 65 de 65. Como Administración, en la pantalla:
  - cada valor con «Editar», y el que cambió otra cuenta dice cuándo, quién y cuál era; la tarjeta los cuenta;
  - cambiar el margen del límite lo guarda en el servidor y este teléfono lo usa al momento;
  - el tamaño de la fotografía y los renglones por página cambian sus dos valores;
  - fuera de rango no se manda; lo que sólo sabe el servidor vuelve en su campo;
  - el Registro de cambios lo dice como parámetro, y sin conexión no hay «Editar».
  Una corrida dio 1 falla de la prueba: esperaba el nombre de la cuenta antes de que la prueba misma lo
  cambiara. Se corrigió la comprobación y la siguiente dio 65 de 65.
- Servidor: `npm test`, 84 sin fallas.
- Aplicación: `prueba.py`, 0 fallas de 1,440; `auditoria.py`, 144 comprobaciones sin hallazgos; `auditoria_css.py`,
  0 hallazgos.
- La base local quedó sin datos de prueba: los parámetros que cambió la prueba se quitan al terminar.

No se probó:
- en un teléfono real;
- que los demás teléfonos tomen el cambio al conectarse: lo hace la descarga de parámetros, que ya probaba
  el bloque 221.

**Siguiente paso.** La bandeja de posibles duplicados, con la pantalla que aprobó Liber (D299).

## Bloque 228 — La bandeja de posibles duplicados (16-10-2026)

**Versión 0.9.73.** Cuarta parte de 4e (D308), con la pantalla que aprobó Liber (D299).

| Qué | Con datos reales |
|---|---|
| Tarjeta en Configuración | «N parejas por revisar» |
| Cada pareja | Distancia, precisión sumada, día, mapa ámbar y azul, los dos árboles con «Abrir en Registros» |
| La decisión | «Es el mismo árbol» o «Son distintos»; queda en el servidor |
| Revisadas | Cuándo, quién y qué se decidió |

**Qué cambió.**
- `js/duplicados.js`, nuevo: la bandeja.
- `index.html`: la tarjeta y la vista; `css/estilos.css`: la pareja, su mapa y sus puntos.
- `js/configuracion.js`: la tarjeta y su cuenta; `js/app.js`: la vista, sólo con datos reales.
- `js/permisos.js` y `servidor/src/modulos/srp/permisos.ts`: `duplicado.revisar` en las acciones de los dos
  lados.
- `VERSION`, `js/config.js` e `index.html`: la marca 0.9.73.
- Pruebas: `prueba_conexion.py`, la bandeja como Administración, y su apoyo anota parejas y las quita al
  terminar; `prueba.py`, que con datos de prueba no hay tarjeta ni vista.
- Documentación: `README.md`, `servidor/README.md`, `docs/FASE2-Y-TRASPASO.md` y `docs/MEJORAS.md`.

**Pantalla: qué se agregó y qué se quitó.** Con datos de prueba, nada. Con datos reales, lo aprobado: la
tarjeta y la bandeja. La nota dice además «de la misma especie» y el mínimo vigente, en vez de los 4 m fijos de
la muestra. No se quitó nada.

**Verificación.**
- Conexión: `prueba_conexion.py`, 70 de 70. Como Administración:
  - la tarjeta dice cuántas faltan y la bandeja enseña cada pareja con su mapa, sus dos árboles y la decisión;
  - «Abrir en Registros» abre la ficha;
  - «Es el mismo árbol» la quita de las que faltan y dice cómo seguir; en «Revisadas» se ve quién y qué
    decidió;
  - «Son distintos» queda en el servidor, y sin pendientes la bandeja lo dice.
  La primera corrida se detuvo en el cambio de «Mostrar»: una respuesta tardía pintaba encima de la nueva. Se
  corrigió en la aplicación y la siguiente dio 70 de 70.
- Servidor: `npm test`, 84 sin fallas. En la copia del sistema del SIA compila y la prueba de humo da 22 de 22.
- Aplicación: `prueba.py`, 0 fallas de 1,441 (una comprobación nueva: con datos de prueba no hay bandeja);
  `auditoria.py`, 144 comprobaciones sin hallazgos; `auditoria_css.py`, 0 hallazgos.
- La base local quedó sin datos de prueba.

No se probó:
- en un teléfono real;
- con parejas que de verdad detecte el servidor: la prueba las anota directo; la detección ya la prueba
  `servidor/pruebas/duplicados.test.js`;
- con cientos de parejas (cada página dibuja un mapa por pareja).

**Siguiente paso.** La carga masiva conectada al servidor: hoy sigue con el envío simulado.

## Bloque 229 — La carga masiva, en el servidor (16-10-2026)

Quinta parte de 4e (D309), sólo del servidor: la aplicación no cambia y su versión sigue en 0.9.73.

| Qué | Cómo queda |
|---|---|
| Cómo llega un lote | Por tandas de hasta 400 árboles, cada una todo o nada, con las reglas de la aplicación |
| Cada árbol | Con territorio, prioridad, folio y bitácora |
| Mientras sube | No se ve nada del lote |
| Al completarlo | Se ve entero; cada jornada en el centro de sus árboles; la bitácora anota el lote |
| Deshacer (decisión de Liber) | Oculta el lote y elimina sus árboles, sin borrar: un árbol con folio no se borra |
| Bandeja de duplicados (decisión de Liber) | La carga histórica no pasa por ella |

**Qué cambió.**
- `servidor/src/modulos/srp/cargas.ts`, nuevo; `rutas.ts` lo monta; `consultas.ts` no enseña lo de un lote
  que sube o se deshizo.
- `servidor/db/srp/08-srp-cargas.sql`, nuevo: la tabla de lotes y `srp.de_carga_oculta`. El guion de la cuenta
  pasa a `09-srp-rol-y-grants.sql`, con sus permisos sobre los lotes; `instalar.sql` y `01-srp-esquema.sql` lo
  nombran.
- Pruebas: `servidor/pruebas/cargas.test.js`, nueva; `esquema.test.js` cuenta la tabla nueva y que la cuenta no
  borra lotes.
- Documentación: `servidor/README.md`, `docs/FASE2-Y-TRASPASO.md` y `docs/ALINEACION-SIA.md`.

**Pantalla: qué se agregó y qué se quitó.** Nada: la pantalla de la carga se conecta en el bloque que sigue.

**Verificación.**
- Servidor: `npm test`, 88 pruebas sin fallas (las 4 nuevas incluidas). La primera corrida de la prueba nueva encontró que una
  jornada no puede nacer con cero árboles previstos: ahora nace con los de su primera tanda y al completar se
  ajusta al total.
- Medido en la base local: 5,000 árboles en 17 tandas de 300, en 14 segundos, la tanda más lenta en 1.2 s y la
  más pesada en 69 KB. Con tandas de 400 una pesaba 90 KB, muy cerca del tope de 100 KB: por eso la aplicación
  mandará 300. En esa medición, unos puntos al azar cayeron fuera de la Ciudad y el servidor rechazó la tanda
  entera, diciendo cuáles.
- En la copia del sistema del SIA compila, y la prueba de humo da 23 de 23, ya con los lotes.
- La base local quedó sin datos de prueba.

No se probó:
- desde la pantalla: se conecta en el bloque que sigue;
- con el tope de 100 KB del servidor web del SIA, que todavía no se sabe (pregunta 6 al SIA).

**Siguiente paso.** Conectar la pantalla de la carga masiva: mandar el lote por tandas con su avance, las cargas
hechas y «Deshacer carga» desde el servidor.

## Bloque 230 — La pantalla de la carga masiva, conectada (16-10-2026)

**Versión 0.9.74.** Última parte de 4e (D310): la administración queda conectada al servidor.

| Qué | Con datos reales |
|---|---|
| Revisar el archivo | Igual, en el teléfono |
| Cargar | Por tandas de 300; el botón dice «Subiendo tanda N de M…»; al terminar se ve todo con su folio |
| Si algo falla | No se carga nada, y se dice por qué |
| Cargas hechas | Del servidor; una sin terminar se puede quitar |
| Deshacer carga | La quita de la vista y de las cifras; el archivo se puede volver a cargar |

**Qué cambió.**
- `js/carga.js`: la carga, la lista y el deshacer con el servidor.
- `VERSION`, `js/config.js` e `index.html`: la marca 0.9.74.
- Pruebas: `prueba_conexion.py`, la carga masiva como Administración; su apoyo quita los lotes de la prueba.
- Documentación: `README.md`, `docs/FASE2-Y-TRASPASO.md` y `docs/MEJORAS.md`.

**Pantalla: qué se agregó y qué se quitó.** Con datos de prueba, nada. Con datos reales: el botón dice
«Subiendo tanda N de M…» mientras sube; «Cargas hechas» enseña también una carga sin terminar; hay avisos
nuevos para cuando el servidor no acepta un renglón o se va la conexión. No se quitó nada.

**Verificación.**
- Conexión: `prueba_conexion.py`, 73 de 73. Como Administración, en la pantalla:
  - un archivo de 4 árboles sube al servidor, los árboles vuelven con su folio y se ven, y el lote aparece en
    «Cargas hechas»;
  - «Deshacer carga» lo quita de la vista y del teléfono, y el mismo archivo se puede volver a cargar;
  - sin conexión no se carga nada y se dice.
  La primera corrida encontró que, sin conexión, el aviso de la lista de cargas tapaba el de «no se cargó
  nada»: sin conexión la lista ya no se vuelve a pintar.
- Aplicación: `prueba.py`, 0 fallas de 1,441 en la segunda corrida. La primera se detuvo en «sustituir un árbol», que
  este bloque no toca: la ventana «Revise antes de guardar» tardó en abrirse más de lo que espera la prueba y
  quedó abierta tapando lo que seguía; repetida, pasó completa. `auditoria.py`, 144 comprobaciones sin
  hallazgos; `auditoria_css.py`, 0 hallazgos.
- La base local quedó sin datos de prueba.

No se probó:
- en un teléfono real;
- con un archivo grande desde la pantalla: los 5,000 árboles se midieron directo contra el servidor (D309);
- que el servidor rechace un renglón que el teléfono dejó pasar: lo prueba el servidor.

**Siguiente paso.** El paso 5: la pantalla para cambiar la contraseña temporal y Usuarios conectado. Son
pantallas nuevas: primero se muestran.

## Bloque 231 — «Cambie su contraseña», al entrar con una temporal (17-10-2026)

**Versión 0.9.75.** Primera parte del paso 5 (D311), con la pantalla que aprobó Liber.

| Qué | Con datos reales |
|---|---|
| Entrar con una temporal | Aparece «Cambie su contraseña», con su nombre |
| Lo que pide | Al menos 10 caracteres, letras y números, sin su correo, distinta de la temporal |
| Guardar y entrar | La cambia en el servicio y entra como siempre |
| Salir sin cambiarla | Cierra la sesión que abrió el servicio |

**Qué cambió.**
- `index.html`: el formulario «Cambie su contraseña»; `css/estilos.css`: las reglas bajo el campo.
- `js/sesion.js`: entrar con una temporal, cambiarla y salir sin cambiarla; lo que sigue a entrar quedó en un
  solo lugar.
- `js/app.js`: el formulario, lo que revisa y sus botones; `js/config.js`: `CONTRASENA_MINIMA`.
- `VERSION`, `js/config.js` e `index.html`: la marca 0.9.75.
- Pruebas: `prueba_conexion.py`, la cuenta con temporal recorre la pantalla nueva.
- Documentación: `README.md`, `docs/FASE2-Y-TRASPASO.md` y `docs/MEJORAS.md`.

**Pantalla: qué se agregó y qué se quitó.** Con datos de prueba, nada. Con datos reales se agregó «Cambie su
contraseña» y el aviso «Listo: su contraseña quedó cambiada…»; se quitó el mensaje «Su contraseña es temporal…
esta versión todavía no permite cambiarla».

**Verificación.**
- Conexión: `prueba_conexion.py`, 78 de 78. La cuenta con temporal:
  - no entra: ve «Cambie su contraseña» con su nombre;
  - una nueva corta, sin números o que no coincide se dice en su campo y no se manda;
  - «Salir sin cambiarla» vuelve a la entrada y cierra la sesión en el servicio;
  - con una que cumple, entra y se le dice; desde entonces la temporal ya no sirve y la propia sí.
- Aplicación: `prueba.py`, 1 falla de 1,441, en una parte que este bloque no toca: la lista de Jornadas filtrada
  por un día no tenía aún sus tres tarjetas cuando la prueba las contó, sin errores en la consola. No se
  repitió la corrida: la del bloque siguiente la vuelve a pasar entera. `auditoria.py` dio 1 hallazgo, de
  este bloque: una medida suelta en el estilo nuevo, que se cambió por la del proyecto; después, 144
  comprobaciones sin hallazgos y `auditoria_css.py` 0 hallazgos.
- La base local quedó sin datos de prueba.

No se probó:
- en un teléfono real (el teclado y el autocompletado de contraseñas de cada teléfono);
- una temporal vencida: el servicio la rechaza al entrar con su propio mensaje, que ya probaba el servidor.

**Siguiente paso.** Usuarios conectado: alta con la contraseña temporal a la vista una sola vez,
«Restablecer contraseña», activar y desactivar, y editar, que todavía le falta al servidor.

## Bloque 232 — Usuarios, conectado (17-10-2026)

**Versión 0.9.76.** Segunda y última parte del paso 5 (D312), con las pantallas que aprobó Liber.

| Qué | Con datos reales |
|---|---|
| Dar de alta | En el servidor; la ventana «Cuenta creada» enseña la contraseña temporal una vez, con «Copiar» |
| Editar | En el servidor, con sus reglas; el correo no cambia |
| Restablecer contraseña | En la tuerca, con confirmación; enseña la temporal nueva y cierra sus sesiones |
| Desactivar | Cierra sus sesiones; «Deshacer» la activa otra vez |
| Eliminar | Sólo si no aparece en nada y nunca entró, contado en el servidor |
| Sin conexión | No cambia nada, y se dice |

**Qué cambió.**
- `servidor/src/modulos/srp/cuentas.ts`: editar una cuenta (`PUT /cuentas/:id`), en qué aparece cada
  cuenta (`GET /cuentas/usos`) y eliminarla (`DELETE /cuentas/:id`).
- `js/usuarios.js`: la pantalla con el servidor, «Restablecer contraseña» y la ventana de la temporal;
  `index.html` y `css/estilos.css`: esa ventana; `js/app.js`: su botón «Listo».
- `VERSION`, `js/config.js` e `index.html`: la marca 0.9.76.
- Pruebas: `servidor/pruebas/acceso.test.js` (editar y eliminar), `prueba_conexion.py` (Usuarios como
  Administración) y su apoyo, que quita también las cuentas que la prueba da de alta; `prueba.py` cuenta la
  confirmación nueva de cuentas («Restablecer contraseña», que no se deshace).
- Documentación: `README.md`, `servidor/README.md`, `docs/FASE2-Y-TRASPASO.md` y `docs/MEJORAS.md`.

**Pantalla: qué se agregó y qué se quitó.** Con datos de prueba, nada. Con datos reales se agregó
«Restablecer contraseña» en la tuerca de cada cuenta activa (no en la propia), la ventana de la contraseña
temporal y los avisos de cuando no hay conexión; el aviso de desactivar dice si cerró su sesión, y la nota
sobre la lista dice que una cuenta que ya entró al sistema tampoco se elimina. «Eliminar» aparece en menos
cuentas: ya no en una que entró alguna vez. No se quitó nada más.

**Verificación.**
- Servidor: `npm test`, 90 sin fallas (las 2 nuevas de cuentas incluidas). Las pruebas nuevas:
  - editar sigue las reglas del formulario: el correo no cambia, quien coordina cabos no cambia de
    institución y nadie se quita su propia Administración;
  - eliminar sólo la cuenta sin uso: una que ya entró o que coordina a un cabo responde por qué no;
  - un cabo no edita, no elimina y no ve los usos.
- Conexión: `prueba_conexion.py`, 90 de 90 en dos corridas (12 comprobaciones nuevas). Como Administración,
  en la pantalla:
  - la cuenta propia sólo se edita, y otra con uso ofrece «Restablecer contraseña» y no «Eliminar»;
  - el alta va al servidor y «Cuenta creada» enseña la temporal y cuándo vence; «Copiar» la copia;
  - con esa temporal la cuenta nueva entra, en otro navegador, y se le pide escribir una propia;
  - editar va al servidor y cambia en el teléfono;
  - «Restablecer contraseña» pregunta y da otra temporal: la de antes ya no sirve y la nueva sí;
  - desactivar cierra su sesión y lo dice, y «Deshacer» la activa otra vez;
  - una cuenta que ya entró no se elimina y se dice por qué; una sin uso se elimina del servidor;
  - sin conexión el alta no se guarda, se dice y el formulario sigue abierto con lo escrito.
- Copia del servicio del SIA: compila sin errores y su prueba de humo da 23 de 23.
- Aplicación: `prueba.py`, en tres corridas completas:
  - la primera dio 1 falla de 1,441, de este bloque: la comprobación que cuenta las confirmaciones esperaba
    una sola en Usuarios, y ahora hay dos —eliminar y «Restablecer contraseña», que no se deshace—; se ajustó;
  - la segunda se cortó porque el servidor local de la prueba se apagó por tiempo;
  - la tercera dio 1 falla de 1,441, en una parte que este bloque no toca: «Este año» en Jornadas, cuya lista
    no estaba lista a los 0.6 segundos que espera la prueba. En la primera corrida pasó.
  Así, con el mismo código, cada comprobación pasó en al menos una corrida. Después se agregó la nota de
  Usuarios con datos reales, que no cambia nada con datos de prueba; la comprobó la segunda corrida de
  `prueba_conexion.py`. `auditoria.py`, 144 comprobaciones sin hallazgos; `auditoria_css.py`, 0 hallazgos.
- La base local quedó sin datos de prueba.

No se probó:
- en un teléfono real («Copiar» depende de que el navegador lo permita: si no, la temporal queda
  seleccionada para copiarla a mano, y eso no se probó);
- que el servidor rechace en la edición algo que el teléfono dejó pasar: lo prueba el servidor.

**Siguiente paso.** La revisión del servidor (bloque 233), antes del manual de la Administración y del
paquete v1.

## Bloque 233 — La revisión del servidor (17-10-2026)

**Versión 0.9.77.** Antes del manual y del paquete v1 (D313). Informe completo: `docs/REVISION-SERVIDOR.md`.

| # | Qué se encontró | Qué se hizo |
|---|---|---|
| 1 | Sin límite de entradas fallidas por procedencia | 30 en 15 minutos por dirección; después, espera |
| 2 | La contraseña actual se podía probar sin límite al cambiarla | Cuenta como un intento de entrar |
| 3 | Una consulta de más de un minuto seguía corriendo en la base | `srp_api` la cancela a los 50 s |
| 4 | La cuenta del servicio podía borrar árboles, contraseñas y sesiones | Ya no: sólo lo que se borra sin uso |
| 5 | Textos sin largo máximo en el servidor | Los del formulario de la aplicación |
| 6 | Dos envíos de la misma fotografía al mismo tiempo | Uno a la vez |
| 7 | Un árbol PROVISIONAL nunca recibía su folio | Lo recibe al editarlo |
| 8 | Un valor de configuración mal escrito hacía fallar el alta o la entrada | Se usa el de arranque y se avisa |
| 9 | Dos consultas recorrían una tabla entera | Dos índices |
| 10 | Comentarios que no decían lo que pasa | Corregidos |
| 11–13 | Una diferencia de 1 ms al entrar; el plazo del registro de entradas; los datos de la fotografía | Aceptado; para el SIA; sin acción |

**Qué cambió.**
- Servidor:
  - `acceso.ts`, el límite por procedencia y el turno para la contraseña actual;
  - `config.ts`, la variable nueva y los valores mal escritos;
  - `fotografias.ts`, uno a la vez;
  - `recepcion-arboles.ts` y `recepcion-jornadas.ts`, los largos y el folio pendiente;
  - `cuentas.ts`, los largos;
  - `contrasenas.ts`, un comentario;
  - `src/comun/procedencia.ts`, sólo local, con el criterio corregido del SIA.
- Base: `03` y `05`, tres índices; `09`, los permisos y el tope de 50 s.
- Aplicación:
  - `index.html`, el largo máximo de «Otra especie», los datos de cierre y el cargo;
  - `VERSION`, `js/config.js` e `index.html`, la marca 0.9.77.
- Pruebas: 5 nuevas del servidor y 3 ampliadas; en `prueba_conexion.py`, el aviso de esperar. En `prueba.py`, las dos
  comprobaciones de Jornadas que fallaban por tiempo esperan a la lista y no un tiempo fijo.
- Documentación: `docs/REVISION-SERVIDOR.md` (nuevo), `README.md`, `servidor/README.md`,
  `docs/ALINEACION-SIA.md` y `docs/MEJORAS.md`.

**Pantalla: qué se agregó y qué se quitó.** Se agregó un aviso en la entrada, sólo con datos reales:
«Hubo demasiados intentos fallidos desde esta conexión. Espere 15 minutos e intente de nuevo.». Seis campos
de texto tienen ahora largo máximo: «Otra especie» y el cargo de una cuenta, 120 caracteres; en el cierre,
personal, apoyo y observaciones 2,000, y chófer 120. Se ve igual. No se quitó nada.

**Verificación.**
- Servidor: `npm test`, 95 sin fallas, con las 5 nuevas y las 3 ampliadas. La primera corrida encontró un error en una prueba
  nueva, la del tope de la cuenta del servicio, que estaba mal escrita; se corrigió.
- Base: reinstalada desde los guiones; los índices, los permisos y el tope quedaron como dicen.
- Copia del servicio del SIA: compila sin errores y su prueba de humo da 23 de 23.
- Conexión: `prueba_conexion.py`, 91 de 91, ya con la cuenta del servicio sin permiso para borrar árboles:
  eliminar una cuenta sin uso sigue funcionando.
- Mediciones: antes y después de los índices, en el informe.
- Aplicación: `prueba.py`, 0 fallas de 1,441 en la primera corrida, con las dos comprobaciones de Jornadas
  que fallaban por tiempo (bloques 231 y 232) ya esperando a la lista. `auditoria.py`, 144 comprobaciones sin
  hallazgos; `auditoria_css.py`, 0 hallazgos.
- La base local quedó sin datos de prueba.

No se probó:
- con muchos teléfonos a la vez, ni en el servidor del SIA;
- que el choque de dos fotografías ocurra sin el candado: la prueba nueva no logró provocarlo, así que el
  arreglo es preventivo;
- el aviso de esperar contra el servicio desde la pantalla: la pantalla se probó con la respuesta simulada,
  y el servicio, en sus propias pruebas.

**Siguiente paso.** El manual de la Administración global (bloque 234), y después el paquete v1 (235).

## Bloque 234 — El manual de la Administración global (17-10-2026)

**Versión 0.9.78.** Un PDF con capturas, sólo para la Administración global, como eligió Liber (D314).

| Qué | Dónde |
|---|---|
| El manual, 23 páginas | `docs/manual/Manual-Administracion-SRP.pdf` |
| Su fuente | `docs/manual/manual-administracion.html` |
| 25 capturas de la aplicación con datos reales | `docs/manual/capturas/` |
| La herramienta que toma las capturas y arma el PDF | `herramientas/manual_administracion.py` |

**Qué cambió.**
- El manual, su fuente, sus capturas y su herramienta (nuevos).
- `pruebas/apoyo_servidor.mjs`: una pareja de ejemplo para la bandeja de duplicados, y el cargo de las cuentas
  que prepara.
- `js/configuracion.js`: el Registro de cambios nombra por su correo a una cuenta que ya se eliminó.
- `VERSION`, `js/config.js` e `index.html`: la marca 0.9.78.
- Pruebas: `prueba_conexion.py` comprueba ese texto.
- Documentación: `README.md` y `docs/MEJORAS.md`.

**Pantalla: qué se agregó y qué se quitó.** En el Registro de cambios, una cuenta que ya se eliminó se nombra
por su correo («Alta de la cuenta jose.lopez@ejemplo.local»); antes decía «Alta de la cuenta cuenta
eliminada». Nada más cambió.

**Verificación.**
- El manual se generó completo contra el servicio local, y se revisó página por página. Dos intentos de
  acomodo se descartaron: el primero dejaba páginas medio vacías, y el segundo separaba algunas capturas de
  su texto. Quedó el texto a la izquierda y su captura a la derecha, recortada, dos por página.
- La base local quedó sin las cuentas, la pareja ni la carga del manual.
- Conexión: `prueba_conexion.py`, 92 de 92, con la comprobación nueva.
- Aplicación: `prueba.py`, 0 fallas de 1,441 en la primera corrida. `auditoria.py`, 144 comprobaciones sin hallazgos;
  `auditoria_css.py`, 0 hallazgos.

No se probó:
- el PDF impreso en papel; se revisó en pantalla.

**Siguiente paso.** El paquete v1 para el SIA (bloque 235): quitar lo de prueba, los catálogos y los
vehículos reales, la versión 1 y el manual vuelto a generar con ella. Antes, Liber confirma que la lista de
16 vehículos sigue al día.

## Bloque 235 — La versión 1: el paquete de instalación para el SIA (17-10-2026)

**Versión 1.** El paquete que el SIA instala en su servidor, con la aplicación real, los datos de arranque y el
manual (D315).

| Qué | Dónde |
|---|---|
| Los catálogos de arranque reales | `assets/catalogos/catalogos-arranque.js` |
| El guion de datos de arranque para el SIA | `servidor/datos-arranque.js` → `datos/srp-datos-arranque.sql` del paquete |
| La copia de la aplicación que se publica | `herramientas/preparar_produccion.py` → `app/` del paquete |
| El paquete | `servidor/local/entrega-sia/srp-v1-2026-10-17/` y su ZIP, fuera de git |

**Qué cambió.**
- `assets/catalogos/catalogos-arranque.js` (nuevo): programas, áreas, instituciones y solicitantes de
  arranque. Centro Histórico, también para el Gobierno de la CDMX.
- `js/datos-ficticios.js`: toma de ahí los catálogos de arranque; se queda con las cuentas y los vehículos de
  prueba.
- `js/almacen.js`: lo que usa la versión real sale de los catálogos de arranque; un teléfono de prueba con
  capturas recibe quién puede usar cada programa de arranque que nadie editó.
- `js/app.js`: la revisión de arranque exige las cuentas de prueba y la demostración sólo en la versión de
  prueba; la demostración, sólo si está.
- `js/config.js`: el sello de los datos de prueba; `SELLO_REINICIO` no cambió.
- `index.html`: carga los catálogos de arranque y marca los dos archivos que sólo carga la versión de prueba.
- `servidor/datos-arranque.js` (nuevo) y `servidor/cargar.js` (la orden `arranque`, y usa sus funciones).
- `servidor/deploy/srp-cuenta-inicial.mjs`: el nombre de la Secretaría, como en el catálogo.
- `herramientas/preparar_produccion.py` (nuevo).
- `pruebas/servir.py` (`--raiz`) y `pruebas/prueba_conexion.py` (`--app`): las pruebas corren también sobre la
  copia real.
- `datos/esquema.json`, el diccionario y `servidor/db/srp/02-srp-tablas.sql`: el permiso de Centro Histórico.
- El manual, otra vez generado, con la versión 1.
- `VERSION` e `index.html`: la versión 1.
- Pruebas: `servidor/pruebas/esquema.test.js` (los datos de arranque en una base recién instalada, dos veces)
  y las de `prueba.py` que cuentan los programas de cada institución.
- Documentación: `README.md`, `servidor/README.md`, `docs/FASE2-Y-TRASPASO.md`, `docs/ALINEACION-SIA.md` y
  `docs/MEJORAS.md`.

**Pantalla: qué se agregó y qué se quitó.**
- La franja de arriba dice «Versión 1»; antes, «Versión de prueba 0.9.78».
- Iniciar jornada ofrece Centro Histórico también al Gobierno de la CDMX (PAOT y SOBSE), y Catálogos ›
  Programas dice «SEDEMA · Gobierno de la CDMX».
- En la copia real no hay nada de prueba; eso ya pasaba con `ES_FICTICIO` en false, y ahora además no se
  cargan los archivos.

**Verificación.**
- Ensayo de instalación con los archivos del paquete, en la base local en limpio: 18 de 18: los guiones, la verificación como `srp_api`, los datos de arranque dos veces, la primera cuenta, el backend del SIA con el módulo y la aplicación real; la primera persona entra con la temporal, escribe la suya y ve los catálogos.
- Servidor: `npm test`, 96 de 96 (una nueva: los datos de arranque).
- Prueba de humo sobre la versión vigente de `sia-backend` con el módulo integrado: 23 de 23. El diff aplica limpio; `npm run typecheck` sin errores.
- Conexión, con el repositorio: `prueba_conexion.py`, 92 de 92.
- Conexión, con la copia real del paquete: `prueba_conexion.py --app`, 93 de 93, con la que comprueba que no carga ningún archivo de prueba.
- Aplicación: `prueba.py`, 0 fallas en 1,441.
- Auditorías: 144 sin hallazgos; hoja de estilos sin hallazgos.

No se probó:
- la instalación en el servidor del SIA, que la hace el SIA;
- el manual impreso en papel; se revisó en pantalla.

**Siguiente paso.** Liber decide cuándo entrega el paquete al SIA. Antes de operar faltan el acuerdo por
escrito de quién opera las cuentas, los datos de la primera Administración global, el plazo de conservación
del registro de entradas y confirmar el mapa base.

## Bloque 236 — La cola de envío: nada se queda atorado ni se pierde (19-10-2026)

**Versión 1.0.1.** El bloque 1 del plan de corrección de la auditoría del 19-10-2026
(`docs/AUDITORIA-2026-10-19.md`, § 11): las dos fallas críticas y las demás de la cola de envío (D316).

| Hallazgo | Qué pasaba | Qué pasa ahora |
|---|---|---|
| E3-R1-01, crítico | Una corrección que al final dejaba todo igual atoraba para siempre el cambio siguiente del mismo registro, y la pastilla decía «Al día» | La corrección vacía también viaja: el servidor la reconoce y su respuesta trae la versión que toma el cambio siguiente |
| E3-R1-02, crítico | Con el SRP abierto en dos pestañas se perdía un árbol, y el cierre y el reporte no llegaban | Se trabaja en una pestaña a la vez; la limpieza del teléfono y el envío leen la cola del almacén, no de la memoria de cada pestaña |
| E3-R1-03 | Un corte de señal tras una corrección, y otra corrección encima, daban un falso «se cambió desde otro teléfono» | Lo que salió sin respuesta vuelve a salir igual y el servidor lo reconoce; lo que se cambia mientras tanto va aparte |
| E3-R4-03 | Un árbol de una jornada eliminada en el servidor esperaba para siempre, sin aviso | El servidor responde «la jornada se eliminó»; la jornada sale del teléfono y el árbol va a «Revisar», con «Pasar a otra jornada» |
| F2-01 | Una respuesta «200» que no era del servicio daba la fotografía por subida, y se perdía | Sólo la confirmación del servicio, con el id de la fotografía, la saca de la cola; cualquier otra respuesta es como no tener señal |
| E3-R4-05 | «Cerrar sesión» con algo sin enviar no decía nada | Lo dice y ofrece enviarlo |
| E3-R1-07 | Sin espacio al recibir la respuesta del servidor, el árbol se quedaba sin folio en el teléfono | Primero se pone en el teléfono lo que respondió el servidor y luego sale la operación de la cola |
| E3-R1-12 | En una jornada ya cerrada, el aviso decía «No tiene permiso para registrar en esta jornada» | «Esta jornada ya está cerrada: inicie otra en Nuevo registro o reábrala en Jornadas.» |
| La pastilla | Contaba sólo árboles | Cuenta también las jornadas con un cambio por enviar, y se pone en rojo si algo no sale en 30 minutos aunque haya conexión |

**Qué cambió.**
- `js/cola.js`:
  - la corrección vacía viaja;
  - lo que sale queda marcado con lo que lleva, y sin respuesta se reenvía igual;
  - una operación sin versión cuya anterior ya no está la toma del registro como lo tiene el servidor;
  - antes de enviar se relee la cola del almacén, y la limpieza decide con lo que espera en el almacén;
  - la jornada eliminada en el servidor sale del teléfono con lo suyo, y sus árboles van a «Revisar»;
  - se vigila lo que no sale con conexión;
  - lo que respondió el servidor se pone antes de soltar la operación;
  - la fotografía sólo sale con la confirmación del servicio.
- `js/turno.js` (nuevo): una pestaña a la vez, con su aviso y «Usar aquí».
- `js/servidor.js`: un «correcto» sin el JSON del servicio cuenta como sin respuesta.
- `js/envio.js` y `js/conexion.js`: los pendientes cuentan las jornadas; la pastilla en rojo con lo atorado; la
  guía lo dice; el aviso de la jornada eliminada; sólo envía la pestaña con el turno, y no se recarga sola.
- `js/app.js`: el turno al arrancar; «Cerrar sesión» con pendientes; la ventana de confirmar acepta una
  salida más (`elegir`).
- `js/rechazos.js` y `js/jornadas.js`: «Pasar a otra jornada» desde «Revisar», sólo a las abiertas del cabo;
  un árbol sin su jornada conserva su fecha al moverlo.
- `js/formulario.js`: el texto de la jornada cerrada.
- `js/almacen.js`: `ponerLocales`, varios a la vez. `js/config.js`: `MINUTOS_ENVIO_ATORADO`.
- `index.html` y `css/estilos.css`: el aviso del turno y el botón de más en la ventana de confirmar.
- Servidor: `recepcion-apoyo.ts`, `recepcion-arboles.ts` y `recepcion-jornadas.ts`: `JORNADA_ELIMINADA`, con la
  bitácora como constancia de que la jornada existió.
- Pruebas: `servidor/pruebas/recepcion.test.js` (lo que llega para una jornada eliminada) y
  `pruebas/prueba_conexion.py` (13 comprobaciones nuevas y dos al día, abajo).

**Pantalla: qué se agregó y qué se quitó.** Lo aprobó Liber el 19-10-2026, con el antes y el después.
- La pestaña que quedó atrás muestra «El SRP se abrió en otra pestaña», con «Usar aquí».
- «Cerrar sesión» con algo sin enviar abre «Cerrar sesión · Tiene N registros sin enviar», con «Enviar ahora»,
  «Cerrar sesión de todos modos» y «Cancelar». Sin pendientes, sale como antes.
- La pastilla cuenta las jornadas («Con conexión · 2 por enviar»; la etiqueta dice «1 registro y 1 jornada por
  enviar») y la guía dice «1 jornada por enviar». Lo que no sale en 30 minutos con conexión la pone en rojo y
  la guía dice qué hacer.
- En «Revisar», un árbol de una jornada eliminada dice «Por qué: Esa jornada se eliminó en el servidor. Páselo
  a otra jornada suya para enviarlo.», con «Pasar a otra jornada» y «Eliminar este registro».
- El aviso de la jornada cerrada, con su texto nuevo.
- No se quitó nada.

**Verificación.**
- Antes y después, con los guiones de la auditoría, en su copia y en modo real:
  - `verificar_criticas.py`, V4 (E3-R1-01): antes, atorado 2 de 2; después, la eliminación llega y la cola
    queda vacía, 2 de 2.
  - `verificar_criticas.py`, V5 (E3-R1-02): antes, el árbol perdido 2 de 2; después, el árbol, el cierre y el
    reporte llegan, 2 de 2.
  - `verificar_altas.py`, V1 (E3-R4-03): antes, «todavía no llega» sin aviso, 2 de 2; después, en «Revisar» y en
    la franja, 2 de 2.
  - `foto_falso_ok.py` (F2-01): antes, la fotografía perdida 2 de 2; después, con `foto_falso_ok_despues.py`, se
    queda en la cola y llega cuando contesta el servicio, 2 de 2.
- Servidor: `npm test`, 96 de 96; la de la jornada eliminada lleva cuatro comprobaciones nuevas.
- Conexión, con el repositorio: `prueba_conexion.py`, 105 de 105; antes, 92.
- Conexión, con la copia real: `prueba_conexion.py --app`, 106 de 106; antes, 93.
- Aplicación: `prueba.py`, 0 fallas en 1,441. Esta vez terminó, corriendo sola. En la auditoría no terminó en
  4 de 4 corridas (A1-01), que se hicieron con otras pruebas en marcha.
- Auditorías: 144 sin hallazgos; hoja de estilos sin hallazgos; `revisar.py`, los mismos 12 avisos falsos de la
  línea base (A1-04).

Dos pruebas de la conexión se pusieron al día:
- «Cerrar sesión» ahora pasa por su ventana.
- Las dos altas con datos que el servidor no acepta se simulan sin señal para el teléfono. Antes eran con la
  conexión cortada a medio envío, y lo que salió sin respuesta ahora se reenvía tal como salió.

No se probó:
- en teléfonos reales, ni en WebKit o Firefox, el aviso de la otra pestaña;
- la falta de espacio con el límite real del navegador: se simuló con un error al guardar;
- E3-R1-03 contra el código anterior: la prueba nueva repite su secuencia.

**Siguiente paso.** El bloque 2 del plan: las fechas (fecha mínima del 01-OCT-2024, aviso a los 30 días, el
cambio de día con la aplicación abierta y la hora del teléfono).

## Bloque 237 — Las fechas (19-10-2026)

**Versión 1.0.2.** El bloque 2 del plan de corrección de la auditoría del 19-10-2026
(`docs/AUDITORIA-2026-10-19.md`, § 11), con las decisiones de Liber sobre la fecha mínima (D317).

| Hallazgo | Qué pasaba | Qué pasa ahora |
|---|---|---|
| E3-R2-01 | Se aceptaba cualquier año: «19/10/26» quedaba como 0026, y también 1900; Mi avance «Todo» pasaba a 2,001 casillas | Nada antes del 01-OCT-2024, cuando empezó el programa, en la pantalla, la carga masiva y el servidor; en campo, una fecha de hace más de 30 días pide confirmación |
| E3-R3-01 | Una fecha imposible (mes 13, día 45) daba error interno y, en la carga masiva, tiraba la tanda | Es una fecha no válida, con su mensaje |
| E3-R1-04 | Con la aplicación abierta de un día para otro, el árbol de la mañana quedaba con la fecha de ayer, con su campo oculto | Antes de guardar, y al volver a la aplicación, la fecha se pone al día y el campo se ve |
| E3-R1-05 | Con el reloj o la zona del teléfono distintos de los de la Ciudad de México, las fechas se rechazaban sin decir por qué, o se aceptaban falsas | «Hoy» y la hora son los de la Ciudad de México; si la hora del teléfono difiere de la del servidor, una franja ámbar lo dice |
| E3-R2-18 | Las fechas de Excel anteriores al 1-MAR-1900 se leían con un día menos | Quedan antes de la fecha mínima y no entran |
| `aFecha` y la serie | Un año de dos cifras se tomaba como 19xx, con el día de la semana equivocado, y la casilla del año no casaba | Se arma con `setFullYear`, y las casillas, con el año a cuatro cifras |

**Qué cambió.**
- `js/config.js`: `FECHA_MINIMA` (01-OCT-2024), `DIAS_AVISO_FECHA` (30), `ZONA` (America/Mexico_City) y `MINUTOS_RELOJ`
  (10).
- `js/util.js`: «hoy» en la zona de la Ciudad de México (`diaDe`), los días desde una fecha, la fecha mínima y su
  texto; `fechaLarga` con el año como viene.
- `js/indicadores.js`: `aFecha` con `setFullYear`; el día de una marca de tiempo en la zona de la Ciudad; las
  casillas por año y por mes con el año a cuatro cifras.
- `js/envio.js`: el día y la hora en la zona de la Ciudad, también para el atraso de la tarde.
- `js/reloj.js` (nuevo): la hora del teléfono contra la de cada respuesta del servicio, y su franja.
- `js/servidor.js`: anota la hora de cada respuesta del servicio.
- `js/jornada-activa.js`: la fecha mínima y el aviso al iniciar; la fecha que propone la jornada; la fecha del
  árbol al día con la aplicación abierta de un día para otro.
- `js/jornadas.js`, `js/formulario.js` y `js/registros.js`: la fecha mínima, sólo si la fecha cambia, y el aviso
  de los 30 días al editar la jornada y la fecha del árbol.
- `js/carga.js`: el renglón con fecha anterior al programa no entra, y la plantilla lo dice.
- `index.html` y `css/estilos.css`: la franja de la hora.
- Servidor (`recepcion-apoyo.ts`, `recepcion-jornadas.ts`, `recepcion-arboles.ts` y `cargas.ts`): `esFecha` ya no
  truena; la fecha mínima en jornadas, árboles, sustituciones y carga masiva.
- Pruebas: `servidor/pruebas/recepcion.test.js` y `cargas.test.js` (la fecha mínima, las fechas imposibles y la
  corrección vacía), `pruebas/prueba_conexion.py` (comprobaciones nuevas, abajo) y `pruebas/prueba.py` (las
  fechas de la carga masiva de prueba, de julio a noviembre de 2024).

**Pantalla: qué se agregó y qué se quitó.** Lo aprobó Liber el 19-10-2026, con el antes y el después.
- Una fecha antes del 01-OCT-2024 dice en su campo «La fecha no puede ser anterior al 01-OCT-2024, cuando
  empezó el programa.»; en la carga masiva, «La fecha … es anterior al 01-OCT-2024, cuando empezó el programa.».
- Una fecha nueva o cambiada de hace más de 30 días pregunta «¿La fecha es correcta? · El 09-SEP-2026 fue hace 40
  días.», con «Sí, es correcta» y «Corregirla». Una vez confirmada, los árboles que siguen con ella no vuelven a
  preguntar.
- Con la hora del teléfono mal, una franja ámbar arriba: «La hora de este teléfono está mal: va 3 días atrasada.
  Corríjala en los ajustes del teléfono: las fechas de los registros se toman de ella.».
- Las instrucciones de la plantilla de carga dicen desde cuándo se aceptan fechas.
- No se quitó nada.

**Verificación.**
- Servidor: `npm test`, 96 de 96, con comprobaciones nuevas:
  - la fecha mínima: 0026, 1900 y 30-SEP-2024 no entran y el 01-OCT-2024 sí;
  - las fechas imposibles, en el envío y en la carga masiva;
  - la corrección vacía.
- Conexión, con el repositorio: `prueba_conexion.py`, 112 de 112; antes, 105. Lo nuevo:
  - el año de dos cifras;
  - el aviso de los 30 días con «Corregirla» y «Sí, es correcta»;
  - el árbol de esa jornada sin volver a preguntar;
  - la carga masiva;
  - la franja de la hora con el servidor tres días adelante;
  - la zona de Tokio;
  - el cruce de la medianoche con la aplicación abierta.
- Conexión, con la copia real: `prueba_conexion.py --app`, 113 de 113; antes, 106.
- Aplicación: `prueba.py`, 0 fallas en 1,441. Dos corridas anteriores, con el equipo ocupado, tuvieron una falla de
  tiempos cada una, en puntos distintos: ver «Enviando…» a los 700 ms de guardar, e iniciar una jornada con la
  demostración cargada. Ese paso, solo, pasó 2 de 2, y la corrida siguiente, sola, 0 fallas.
- Auditorías: 144 sin hallazgos; hoja de estilos sin hallazgos; `revisar.py`, los mismos 12 avisos falsos (A1-04).

`prueba.py` se puso al día en dos cosas:
- las fechas de su carga masiva de prueba, de julio a noviembre de 2024;
- al iniciar o editar una jornada de hace meses, responde «Sí, es correcta».

No se probó:
- en teléfonos reales;
- detrás del servidor web del SIA. Si agrega su propia cabecera Date, la aplicación toma la primera, y así se probó
  con el servidor local, que deja dos;
- E3-R1-04 contra el código anterior: la prueba nueva repite su secuencia.

**Siguiente paso.** Liber decide si sigue con el bloque 3 del plan, el servidor: las cargas intercaladas, la última
Administración global, la versión de cuentas y catálogos y los largos.

## Bloque 238 — El servidor (20-10-2026)

**Versión 1.0.3.** El bloque 3 del plan de corrección de la auditoría del 19-10-2026
(`docs/AUDITORIA-2026-10-19.md`, § 11), con lo que Liber dijo de la carga masiva: habrá una sola, de hasta 5,000
árboles (D318).

| Hallazgo | Qué pasaba | Qué pasa ahora |
|---|---|---|
| E3-R4-01, alto | Dos cargas del mismo archivo al mismo tiempo duplicaban el histórico | Una carga a la vez: la que llega mientras otra sube espera y se le dice. Y un lote no se completa si otro, completado mientras subía, trajo los mismos árboles |
| E3-R4-02, alto | Dos Administraciones que se desactivaban una a la otra al mismo tiempo dejaban al sistema sin nadie que lo administrara | La última Administración global activa no se desactiva, no se elimina ni deja de serlo, con un candado en la base |
| E3-R4-04 | Dos Administraciones editando la misma cuenta o el mismo valor: ganaba la última, en silencio | La edición lleva la versión; la segunda ve «Alguien más cambió…» y el formulario con lo que guardó la otra |
| E3-R2-05 | Un histórico con un árbol por día no subía: la tanda pasaba de 100 KB | Las tandas se arman por peso, hasta 80 KB |
| E3-R2-06, E3-R2-07 | Textos de catálogo muy largos daban error interno, o entraban a todas las listas | Largo máximo en pantalla y servidor: nombre 120, científico 140, otros nombres 400, modelo 40, tipo 30 |
| E3-R2-14 | Una cuenta con un correo de más de 254 caracteres nunca podía entrar | El correo lleva hasta 254 |
| E3-R2-11 | El servidor sólo miraba el comienzo de una fotografía y guardaba los datos de la cámara | Se revisa entera, se guarda sin la ubicación ni el modelo del teléfono, y nada se interpreta por su contenido (`nosniff`); el ZIP de Fotografías nombra cada una con la extensión de su tipo |
| E3-R2-12 | Otra cuenta podía «reclamar» la fotografía de un árbol ajeno | Una fotografía es de un solo árbol |
| E3-R3-02, E3-R2-13 | Una precisión del GPS enorme, el carácter nulo o una hora imposible daban error interno o se aceptaban | La precisión de más de 100 km queda sin dato; el nulo se quita; una hora del futuro o de antes del programa es la del servidor; lo que la base no puede guardar es un dato que corregir, no un error interno |
| E3-R4-06 | Desactivar una institución cerraba las sesiones de sus cuentas hasta su siguiente uso | Las cierra al momento |
| La carga masiva (Liber) | Hasta 20,000 renglones por archivo, «divídalos en varios» | Hasta 5,000: es la carga histórica, de una sola vez; con una carga hecha, otro archivo se avisa antes |

**Qué cambió.**
- Servidor:
  - `cargas.ts`: una carga a la vez, con candado, y un lote que deja de subir 15 minutos ya no estorba; la
    revisión al completar; un lote cuya primera tanda no pasa no se queda.
  - `cuentas.ts`: la última Administración global; la versión de la cuenta, que también viaja en la respuesta;
    el correo hasta 254.
  - `catalogos.ts`: los largos máximos; la versión del valor (`mismaVersion`); una institución desactivada
    cierra las sesiones de sus cuentas.
  - `fotografias.ts`: la imagen entera y sin datos de la cámara.
  - `recepcion-apoyo.ts` y `recepcion-arboles.ts`: una fotografía, de un solo árbol; la precisión, el nulo y
    las horas.
  - `errores.ts`: un dato que la base no puede guardar es `DATOS_INVALIDOS`.
  - `rutas.ts`: `X-Content-Type-Options: nosniff` en todas las respuestas.
- Aplicación:
  - `js/carga.js`: 5,000 renglones; el aviso de una carga hecha; las tandas por peso; el aviso de otra carga
    subiendo.
  - `js/usuarios.js` y `js/catalogos.js`: la versión al editar, y el formulario con lo de la otra persona
    cuando cambió mientras tanto; el correo hasta 254 y los largos de catálogo, como el servidor.
  - `js/galeria.js`: la extensión de cada fotografía.
  - `js/util.js`: `avisoEn`, la caja de un aviso informativo.
  - `index.html`: el aviso de los dos formularios y el largo máximo de sus campos.
- Pruebas: `servidor/pruebas/` (cargas, acceso, catálogos, fotografías y recepción),
  `pruebas/prueba_conexion.py` y `pruebas/prueba.py` (los 5,000 renglones de la plantilla).
- Documentación: `servidor/README.md`.

**Pantalla: qué se agregó y qué se quitó.** Lo aprobó Liber el 20-10-2026, con el antes y el después.
- Carga masiva:
  - las instrucciones dicen «Hasta 5,000 renglones: es la carga histórica, de una sola vez.»;
  - un archivo más grande dice que pasa del máximo y que se revise que sea el correcto;
  - con una carga hecha, «Cargar» pregunta antes «Ya hay una carga histórica · N árboles, del … ¿Cargar este
    archivo también?», con «Lo que ya está en el sistema no se vuelve a cargar.»;
  - si otra carga está subiendo, se dice de quién y de qué archivo, y que espere.
- Usuarios y Catálogos: si otra Administración cambió la cuenta o el valor mientras se editaba, el formulario
  se vuelve a llenar con lo suyo y dice arriba «Alguien más cambió esta cuenta mientras usted la editaba…».
- Usuarios: la última Administración global activa no se desactiva ni deja de serlo, con su mensaje.
- Los campos con largo máximo lo dicen, como los demás.
- No se quitó nada.

**Verificación.**
- Servidor: `npm test`, 105 de 105; antes, 96. Lo nuevo:
  - una carga a la vez, y dos lotes del mismo archivo, uno de ellos detenido más de 15 minutos;
  - la última Administración global, con dos que se desactivan o se quitan el perfil al mismo tiempo;
  - la versión de cuentas y catálogos, el correo de 254 y los largos de catálogo;
  - la imagen entera y sin datos de la cámara, y la fotografía de un solo árbol;
  - la precisión imposible, el carácter nulo y la hora del año 2999;
  - la institución desactivada que cierra las sesiones.
- Los guiones de la auditoría, repetidos sobre esta versión (`verificar_altas_despues.py`, en la evidencia):
  - dos cargas del mismo archivo intercaladas: la segunda espera y quedan 3 árboles, 2 de 2; antes, 6;
  - dos Administraciones, las únicas activas, que se desactivan una a la otra al mismo tiempo: el sistema sin
    ninguna 0 de 8; antes, las dos desactivadas 5 de 8.
- Conexión, con el repositorio: `prueba_conexion.py`, 119 de 119; antes, 112. Lo nuevo:
  - la cuenta y el valor de catálogo que otra Administración cambia mientras se editan;
  - el aviso de una carga ya hecha;
  - 300 árboles en 300 jornadas, en tandas de menos de 100 KB;
  - el aviso de otra carga subiendo.

  Las dos primeras corridas se detuvieron por fallas de la prueba, no del sistema: una prueba nueva reusaba un
  nombre que otra de más abajo necesitaba, y la segunda se lanzó sin la letra UTF-8 de la consola. La tercera pasó
  completa.
- Conexión, con la copia real: `prueba_conexion.py --app`, 120 de 120; antes, 113.
- Aplicación: `prueba.py`, 0 fallas en 1,441, en la primera corrida.
- Auditorías: 144 sin hallazgos; hoja de estilos sin hallazgos; `revisar.py`, los mismos 12 avisos falsos (A1-04).

No se probó:
- en teléfonos reales;
- detrás del servidor web del SIA;
- una carga de 5,000 renglones de punta a punta contra el servicio: las tandas por peso se probaron con 300
  árboles en 300 jornadas, sin subirlas;
- la limpieza de los datos de la cámara con una fotografía de un teléfono real: con imágenes armadas en la prueba;
- los hallazgos medios contra el código anterior: las pruebas nuevas repiten la secuencia del revisor.

**Siguiente paso.** Liber decide si sigue con el bloque 4 (los reportes PDF y el CSV) o con el 5 (las pruebas y
las herramientas). Antes de entregar al SIA, rearmar el paquete con esta versión.

## Bloque 239 — Los reportes y los archivos (20-10-2026)

**Versión 1.0.4.** El bloque 4 del plan de corrección de la auditoría del 19-10-2026
(`docs/AUDITORIA-2026-10-19.md`, § 11). Liber aprobó el antes y el después (D319).

| Hallazgo | Qué pasaba | Qué pasa ahora |
|---|---|---|
| E3-R2-03 | En una «Solicitud especial» con textos largos, el recuadro de datos del reporte se salía por el pie de la página 1 | Lo largo ocupa el renglón entero y el recuadro sigue en la página siguiente |
| E3-R2-02 | Un enlace en un comentario aplastaba la columna «Especie» hasta una letra de ancho | «Especie» guarda al menos 45 mm y el enlace se parte en renglones |
| E3-R2-08 | Los emojis y otros alfabetos desaparecían del PDF sin aviso; un acento escrito aparte se perdía | El acento se junta con su letra; lo que la letra no tiene sale como «?», y el aviso lo dice |
| E3-R2-09 | Los PDF no traían título, autora ni idioma | Los traen, y el lector muestra el título en la ventana |
| E3-R2-04 | El CSV que guarda Excel en español se rechazaba con «faltan columnas» | Se lee en la codificación de Windows |
| E3-R2-16 | El Excel que genera el sistema quedaba dañado con U+FFFE o U+FFFF | Esos caracteres se quitan al escribir |
| E3-R2-17 | Un PNG transparente quedaba con fondo negro; una HEIC decía «no es una imagen» | Fondo blanco; la HEIC dice qué hacer |

**Qué cambió.**
- `js/reportes.js`:
  - el recuadro de datos, por renglones y por tramos de página;
  - el ancho mínimo de «Especie»;
  - `prepararPDF`: la letra, el filtro de lo que no tiene (`limitarTexto`) y las propiedades del documento;
  - el aviso al entregar.
- `js/informes.js`: el informe usa `prepararPDF` y avisa igual.
- `js/excel.js`: `textoCsv`, con la codificación de Windows; U+FFFE y U+FFFF fuera del XML.
- `js/foto.js` y `js/formulario.js`: el fondo blanco y la HEIC.
- Pruebas: `pruebas/prueba.py`, sección ctx95.

**Pantalla: qué se agregó y qué se quitó.** Lo aprobó Liber el 20-10-2026, con el antes y el después.
- Reporte de la jornada: con textos largos, el recuadro sigue en la página siguiente; lo que en media columna pasa
  de tres renglones va a lo ancho. «Especie» guarda su ancho.
- Reporte e informe: «?» en lugar de lo que la letra no tiene, y el aviso «Algunos caracteres que la letra del PDF
  no tiene (emojis u otros alfabetos) salen como «?».».
- Nuevo registro: el mensaje de la fotografía HEIC.
- No se quitó nada.

**Verificación.**
- Antes y después, con los guiones del revisor de la auditoría, sobre el código del bloque 238 y sobre una copia
  con la corrección:
  - el reporte con todos los textos al máximo: 15 renglones fuera de la hoja; después, ninguno;
  - una palabra de 19 a 79 caracteres en un comentario: «Coordenada» bajaba de 256 a 128 pt, y con el enlace del
    revisor la especie quedaba de una letra de ancho; después, 214 pt siempre;
  - emojis, hebreo, árabe y acentos escritos aparte; los dos CSV de Windows; el Excel con U+FFFE y U+FFFF; el PNG
    transparente y la HEIC: cada uno falla antes y pasa después.
- Aplicación: `prueba.py`, 0 fallas en 1,450, en la primera corrida; antes, 1,441. La sección nueva (ctx95), corrida
  contra el código de antes, da 8 fallas de 9.
- Conexión, con el repositorio: `prueba_conexion.py`, 119 de 119. Con la copia real de la 1.0.4: 120 de 120.
- Auditorías: 144 sin hallazgos; hoja de estilos sin hallazgos; `revisar.py`, los mismos 12 avisos falsos (A1-04).
- El servidor no cambió: `npm test` no se volvió a correr.

Tres renglones nuevos llevaban los caracteres invisibles escritos tal cual; se cambiaron por su código (`\u200B`…)
mientras corría `prueba.py`, que es lo mismo para el navegador. Las dos pruebas de conexión corrieron después.

No se probó:
- en teléfonos reales, ni con una fotografía HEIC de un iPhone: la de la prueba es una cabecera HEIC armada, y en
  Safari, que sí abre la HEIC, no se probó;
- con un CSV guardado por Excel: el de la prueba se escribió en la codificación de Windows con Python;
- el informe de Supervisión con emojis: comparte el filtro con el reporte, que sí se probó;
- el PDF con Helvetica, que sólo sale si Roboto no se puede leer.

**Siguiente paso.** Liber decide si sigue con el bloque 5 (las pruebas y las herramientas) o con otro. Antes de
entregar al SIA, rearmar el paquete con esta versión.

## Bloque 240 — Las pruebas y las herramientas (20-10-2026)

**Versión 1.0.5.** El bloque 5 del plan de corrección de la auditoría del 19-10-2026
(`docs/AUDITORIA-2026-10-19.md`, § 11). Liber decidió que las pruebas corran solas en GitHub en cada subida (D320).

| Hallazgo | Qué pasaba | Qué pasa ahora |
|---|---|---|
| A1-01 | La prueba completa de la aplicación no terminaba: en 4 corridas se detuvo en 4 puntos distintos | Corre por tramos, cada uno en su proceso; uno que se detiene no detiene a los demás. Las 80 partes terminaron en cada corrida |
| A1-04 | `revisar.py` no llegaba a Nuevo registro y daba 12 avisos falsos | Llega como una persona y no da ninguno |
| A3-01 | En Windows, los generadores escribían saltos CRLF: 9 archivos regenerados diferían de lo guardado sólo en eso | Escriben LF: regenerados, quedan idénticos |
| A4-01 | 4 secuencias de escape inválidas en `prueba.py` | Ninguna; en GitHub, una nueva es error |
| F4-01 | El empaquetador sólo avisaba ante archivos de trabajo y posibles secretos | Se detiene, salvo los avisos ya revisados |
| M170 | Las pruebas no corrían solas | Corren en GitHub en cada subida, con Chromium |
| Nuevo: el mapa fijo | Un mapa fijo que se quitaba antes de ajustar su tamaño daba error en la consola | El ajuste se cancela al quitar el mapa |
| Nuevo: Jornadas | Con dos atajos tocados seguidos en un equipo lento, la lista del primero podía quedar encima de la del segundo | Queda siempre la del último atajo |

Las dos fallas nuevas de la aplicación las encontró el equipo lento simulado.

**Qué cambió.**
- `pruebas/por_tramos.py` (nuevo): la prueba completa por tramos, con `--lento`, `--solo`, `--desde`, `--json` y
  `--resumen`. De un tramo que se detiene dice el renglón de `prueba.py` donde se detuvo.
- `pruebas/prueba.py`:
  - el equipo lento simulado (`SRP_LENTO`);
  - esperas a una condición donde el equipo lento hizo fallar las fijas: la lista de Jornadas pintada, la ficha
    de la jornada abierta, la tarjeta «Registro exitoso» anotada al mostrarse;
  - las cuatro secuencias de escape, y la salida con 1 si algo falla;
  - dos secciones nuevas: ctx96 (el mapa fijo) y ctx97 (dos atajos seguidos en Jornadas).
- `pruebas/revisar.py`: llega a Nuevo registro con «Detectar ubicación» e «Iniciar jornada». Con
  `pruebas/auditoria.py`, sale con 1 si algo falla.
- `herramientas/`: los cinco generadores escriben LF; `empaquetar.py` se detiene y lee `AVISOS-REVISADOS.txt`.
- `datos/HUELLA-CAPAS.json`: vuelta a sacar; estaba atrasada desde el bloque 197.
- `js/mapa.js` y `js/duplicados.js`: el ajuste del tamaño del mapa fijo (`ajustarLuego`).
- `js/jornadas.js`: cada pintura de la lista lleva su turno.
- `.github/workflows/pruebas.yml` (nuevo). El resumen de la prueba completa queda en la página de la corrida.
- `docs/evidencia-2026-10-19/guiones/`: `lista_atrasada.py`, `mapa_quitado.py` y `sin_leaflet.py` (nuevos).
- `README.md` y `servidor/README.md`: la prueba por tramos y el equipo lento.

**Pantalla: qué se agregó y qué se quitó.** Nada a la vista. En Jornadas, la lista ya no puede quedarse con la
de un atajo anterior. No se quitó nada.

**Verificación.**
- Antes y después:
  - `lista_atrasada.py`: antes, «Hoy» marcado con 3 jornadas de otro día a la vista, 2 de 2; después, la lista
    del atajo, 2 de 2;
  - `mapa_quitado.py`: antes, «Cannot read properties of undefined (reading '_leaflet_pos')», 2 de 2; después,
    sin error, 2 de 2;
  - el empaquetador, sobre una copia del paquete del 17-10:
    – sin revisar, se detiene con los 2 avisos conocidos y no escribe el ZIP;
    – con los dos revisados, arma el paquete, con 113 archivos;
    – si un archivo revisado cambia, se detiene otra vez;
    – con `~$LEEME.docx` y un `.bak`, se detiene;
  - los generadores, corridos en una copia: antes, 9 archivos diferían de lo guardado sólo en CRLF; después,
    ninguno;
  - secuencias de escape en `prueba.py`: 4 antes, ninguna después;
  - `revisar.py`: 12 avisos falsos antes; después, «sin problemas».
- La prueba completa por tramos, en este equipo:
  - normal: 80 tramos y 1,452 comprobaciones, con 2 fallas, en 45 min;
  - con el equipo 3 veces más lento: 1,452 de 1,452, en 44 min;
  - el primer tramo, con el equipo 4 veces más lento, dos veces: 645 de 645 las dos;
  - otra vez normal, después de corregir la prueba de la tarjeta: 1,452 de 1,452, en 44 min. Con la lenta, son
    dos corridas seguidas iguales: todas las comprobaciones, sin fallas.
- Las 2 fallas de la corrida normal fueron de la prueba y del equipo, no de la aplicación. A la vez corrían las
  pruebas de otros dos proyectos, y un tramo tardó 49 s en lugar de 27:
  - la tarjeta «Registro exitoso» dura un segundo y la prueba la buscaba después. Ahora se anota al mostrarse;
  - «L is not defined»: el servidor de prueba no entregó una vez la biblioteca del mapa. Es el mismo error que
    sale al quitarla a propósito (`sin_leaflet.py`), y la aplicación arranca igual;
  - los dos tramos, repetidos: 3 de 3 sin fallas.
- Conexión, con el repositorio: `prueba_conexion.py`, 119 de 119. Con la copia real de la 1.0.5: 120 de 120. La
  primera vez las dos se cortaron por tiempo, en esperas de 30 s, mientras corrían las pruebas de los otros
  proyectos; repetidas, pasaron.
- Auditorías: hoja de estilos sin hallazgos; 144 sin hallazgos; `revisar.py` sin problemas.
- El servidor no cambió: `npm test` no se volvió a correr.
- En GitHub, la primera corrida (Linux, Chromium) pasó todos sus pasos en 33 min: la sintaxis, la hoja de estilos,
  la consistencia, la presentación y la prueba completa por tramos, sin fallas ni tramos detenidos, en 30 min.
  Su registro sólo se ve con sesión iniciada en GitHub, y de ahí no se leyó el número de comprobaciones. Desde la
  corrida siguiente, las cifras quedan en el resumen de la corrida, que también pide sesión iniciada.
- Su único aviso: las tres acciones de GitHub del flujo corrían en Node 20, que GitHub retira. Pasaron a su versión
  7, que corre en Node 24.

No se probó:
- en teléfonos reales;
- con WebKit (Safari), ni aquí ni en GitHub: el equipo lento simulado es sólo de Chromium;
- `prueba_conexion.py` y `npm test` en GitHub: necesitan la base de datos y se corren en el equipo de desarrollo;
- quedan unas 1,700 esperas fijas que hoy alcanzan: sólo se cambiaron las que fallaron con el equipo lento.

**Siguiente paso.** Liber decide si sigue con el bloque 6 (los documentos y la entrega) o con el 7 (las propuestas
de pantalla). Antes de entregar al SIA, rearmar el paquete con esta versión y su `AVISOS-REVISADOS.txt`.

## Bloque 241 — Los documentos y la entrega (21-10-2026)

**Sin versión nueva de la aplicación: sigue la 1.0.5.** El bloque 6 del plan de corrección de la auditoría del
19-10-2026 (`docs/AUDITORIA-2026-10-19.md`, § 11). Liber decidió el aviso de privacidad (D321).

| Hallazgo | Qué pasaba | Qué pasa ahora |
|---|---|---|
| D1-01 | 21 «[pendiente]» en el encabezado de las decisiones, muchos ya resueltos | 15 tachados, con la decisión que los resolvió; quedan 6, del SIA o de la operación |
| D1-02 | El aviso de privacidad tenía cuatro estados en cuatro documentos | Uno: no se requiere; falta la constancia escrita |
| D1-03 | El plan de traspaso daba por faltantes el servicio y el paquete | Al día, igual que su punto de partida, sus fases y su siguiente paso |
| D1-04 | El README tenía tiempos y la revisión de presentación atrasados | Ya corregido en el bloque 240 |
| D1-05 | M397, M398 y M171 seguían «por hacer» | Hecha, verificada y descartada |
| E1-01 | Un documento público nombraba dos datos internos del SIA | Ya no; quedan en el historial de git |
| F5-01 | El paquete no decía cómo revertir la instalación | «Revertir», y «Si ya está instalada la versión 1» |
| G2-01 | No había registro fijo de fallas de componentes compartidos | `docs/FALLAS-COMPARTIDAS.md` |
| Nuevo: el manual | Decía «hasta 20,000 renglones por archivo»; su herramienta se atoraba desde la 1.0.2 | Al día con la 1.0.5 y la herramienta, con una fecha válida |
| Nuevo: el paquete | Armado el 17-10 sobre una versión anterior de `sia-backend` | Otra vez armado, sobre la del 20-10-2026 |

**Qué cambió.**
- `docs/DECISIONES.md`: el encabezado y D321.
- `docs/FALLAS-COMPARTIDAS.md` (nuevo).
- `docs/PLAN-TRASPASO-SIA.md`, `docs/FASE2-Y-TRASPASO.md`, `docs/ALINEACION-SIA.md`, `docs/REVISION-SERVIDOR.md`,
  `README.md` y `servidor/README.md`: lo que encontró la revisión de coherencia, el aviso de privacidad y
  «Revertir».
- `docs/manual/`: el texto, las capturas y el PDF.
- `herramientas/manual_administracion.py`: la fecha de los árboles de ejemplo.
- `herramientas/preparar_produccion.py`: la copia que se publica lleva `VERSION`.
- `docs/MEJORAS.md`: M171, M397, M398, M523, M524 y el resumen.
- El paquete `srp-v1.0.5-2026-10-21`, en `servidor/local/entrega-sia/`, fuera de git.

**Pantalla: qué se agregó y qué se quitó.** Nada: la aplicación no cambió. Al tomar las capturas del manual se
vio que la carga masiva, con una sola jornada, dice «Se formarán 1 jornada cerrada… marcadas»: queda en M523,
para el bloque 7, porque cambia un texto de la pantalla.

**Verificación.**
- El paquete:
  - ensayo de instalación con sus propios archivos, en la base local en limpio: 18 de 18;
  - sobre una copia de `sia-backend` del 20-10-2026: el diff aplica limpio y se deshace limpio,
    `npm run typecheck` sin errores y `npm run build` con el módulo;
  - ese binario contra la base local: 23 de 23;
  - las pruebas del servidor: 105 de 105;
  - la aplicación del paquete contra el servicio: `prueba_conexion.py --app`, 120 de 120;
  - el empaquetador: 116 archivos, los dos avisos revisados; las sumas del manifiesto y del ZIP, bien;
    ninguna ruta personal.
- Lo del SRP en `src/db.ts` y `src/index.ts` es igual al de la versión 1, salvo un comentario; la base y los
  datos de arranque, iguales.
- El manual: 25 capturas con la 1.0.5 y su PDF; el del paquete es el mismo.
- La revisión de coherencia la hizo un revisor independiente, en sólo lectura, sobre todos los documentos, el
  manual contra el código y el LEEME: 26 hallazgos (3 altos). Se corrigieron todos, salvo:
  - D317 y D318 se contradicen en la hora de recepción: son decisiones con fecha y la segunda corrige a la
    primera;
  - la guía del SIA pide la verificación como `srp_api` al final, y el paquete la pone antes de los datos de
    arranque: la guía es general y el orden del paquete es el que se probó;
  - `servidor/README.md` nombra la base local de desarrollo: es la del equipo de desarrollo, no del SIA;
  - tres dudas que no se pueden resolver desde aquí: si el SIA ya respondió las preguntas de la alineación
    (§ 4), si las correcciones del catálogo de especies ya venían en el Excel y si la versión 1 llegó a
    instalarse.
- Auditorías: 144 sin hallazgos; hoja de estilos sin hallazgos; los guiones, sin avisos de sintaxis.
- La aplicación no cambió: la prueba completa no se volvió a correr aquí; corre en GitHub con la subida.

No se probó:
- la instalación en el servidor del SIA, que la hace el SIA;
- la actualización desde una versión 1 instalada: no hay una instalada aquí; se comprobó que lo del SRP en
  `db.ts` e `index.ts` no cambia;
- «Revertir» en una base con datos: se comprobó que el cambio a `sia-backend` se deshace limpio; la restauración
  del respaldo ya está probada (auditoría, E2).

**Siguiente paso.** Liber decide cuándo entrega el paquete al SIA. Queda el bloque 7: las propuestas de
pantalla, con su antes y después.

## Bloque 242 — Las propuestas de pantalla (21-10-2026)

**Versión 1.1.** El bloque 7, el último del plan de corrección de la auditoría del 19-10-2026
(`docs/AUDITORIA-2026-10-19.md`, § 11). Liber aprobó las diez muestras con su antes y su después, que los datos de
cierre vuelvan y los cuatro ajustes que no cambian la pantalla (D322).

| Hallazgo | Qué pasaba | Qué pasa ahora |
|---|---|---|
| C3-01 | Usuarios no iba por páginas: con 103 cuentas, 13,099 px en el teléfono | De 10 en 10 (25 en la computadora); el orden de la tabla vale para toda la lista |
| E3-R1-06 | Si al entrar no cabían los catálogos en el teléfono, «Entrar» se quedaba apagado sin decir nada | El botón vuelve y un recuadro dice qué pasó y qué hacer; la sesión del servidor se cierra |
| E3-R1-08 | Dos toques en «Cerrar jornada» o «Ver vista previa» escribían dos veces la operación y la bitácora | Una vez; mientras trabajan dicen «Cerrando…» y «Preparando…» |
| E3-R1-10 | Recargar a mitad de «Registrar jornada» perdía lo escrito | Vuelve, con un aviso |
| E3-R1-11 | Salir con «Atrás» o recargar perdía los datos de cierre escritos | Vuelven al abrir otra vez la ventana, con un aviso adentro |
| E3-R4-08 | El rechazo por un valor desactivado del catálogo sólo decía que se eligiera otro | Nombra el valor y dice que se desactivó |
| A6-01 | El punto «por revisar» sobre «Calles» casi no se separaba del fondo (1.8 a 1) | Borde oscuro, como los demás; también en la leyenda |
| B1-01 | Los nombres de cabos de Supervisión medían 23 px de alto | 30 px |
| B4-01 | En teléfono, los botones de orden escondidos recibían el foco del teclado | Salen del orden del teclado; el lector de pantalla los sigue leyendo |
| B4-02 | La lista de Jornadas tomaba su nombre de un texto a veces vacío | Nombre fijo |
| B4-03 | El mapa de cada pareja de duplicados era «imagen» con enlaces adentro | Un grupo con su nombre, como los demás mapas fijos |
| M523, M501 | «Se formarán 1 jornada… marcadas»; «casi tres años» de datos de demostración | «Se formará 1 jornada… marcada»; «de enero de 2024 a hoy» |

«Posibles duplicados» ya iba por páginas desde la 0.9.73; la auditoría midió una página de 10 parejas. No cambió.

**Qué cambió.**
- `js/usuarios.js` y `index.html` (`usr-paginas`): Usuarios por páginas. `js/util.js`: `ordenable` acepta a quien
  vuelve a pintar, y `ordenarLista` ordena toda la lista con el criterio de la tabla.
- `js/app.js` (`noSePudoEntrar`) y `js/sesion.js` (`abrir`): «Entrar» cuando falla guardar lo que baja.
- `js/jornadas.js` (`cambiarEstado`) y `js/reportes.js` (`aceptar`): el doble toque.
- `js/jornada-activa.js` y `js/reportes.js`: los borradores de «Registrar jornada» y de los datos de cierre;
  `index.html`: el aviso `cie-recuperado`.
- `servidor/src/modulos/srp/`: `nombreDesactivado` en `recepcion-apoyo.ts`, y sus mensajes en
  `recepcion-arboles.ts` y `recepcion-jornadas.ts`.
- `css/estilos.css`: el borde del punto por revisar y su leyenda, y el alto de los nombres de cabos. `js/util.js`
  (`ordenSinFoco`): en teléfono los botones de orden salen del orden del teclado. `index.html`: el nombre de la lista
  de Jornadas. `js/duplicados.js`: el mapa como grupo.
- `js/carga.js` y `js/demostracion.js`: los textos.
- `herramientas/manual_administracion.py`: busca la cuenta cuando no está en la página que se ve. El manual, otra vez
  generado con la 1.1, dice que Usuarios va por páginas.
- Pruebas: `pruebas/prueba.py`, sección ctx98 (16 comprobaciones); `pruebas/prueba_conexion.py`, el mapa de duplicados,
  y «Eliminar» y el alta sin conexión esperan su resultado en lugar de un tiempo fijo (con el equipo ocupado, la
  lista se volvía a pintar después de la revisión); `servidor/pruebas/recepcion.test.js`, los cuatro mensajes.
- Evidencia: `docs/evidencia-2026-10-19/guiones/bloque7.py`, nuevo. `barrido.py` ya no cuenta como «control tapado»
  lo que está escondido con el recorte de 1 px y fuera del orden del teclado: es sólo para el lector de pantalla.
  Si un botón así vuelve a recibir el foco, lo cuenta otra vez.
- `VERSION`, `index.html` y `js/config.js`: la 1.1. `README.md`: los borradores. `docs/ALINEACION-SIA.md`,
  `docs/FASE2-Y-TRASPASO.md`, `docs/PLAN-TRASPASO-SIA.md` y `servidor/README.md`: el paquete vigente es el de la 1.1.
- El paquete `srp-v1.1-2026-10-21`, en `servidor/local/entrega-sia/`, fuera de git. El SIA publicó hoy otra versión
  de `sia-backend`, con un módulo nuevo en `src/db.ts` y `src/index.ts`: lo del SRP es el mismo y va
  después de él.

**Pantalla: qué se agregó y qué se quitó.** Lo aprobado en las muestras, sin nada más:
- Usuarios: el paginador al pie de la lista.
- La entrada: el recuadro «No se pudo entrar».
- «Cerrando…» y «Preparando…» en sus botones, mientras trabajan.
- El aviso de lo recuperado en «Registrar jornada» (abajo) y en los datos de cierre (dentro de la ventana).
- El texto del aviso del servidor; el borde oscuro del punto por revisar; los dos textos corregidos.
- La tarjeta de los datos de demostración también dice «de enero de 2024 a hoy»: decía «casi tres años», igual que
  la ventana aprobada.
- No se quitó nada.

**Verificación.**
- Antes y después, con `bloque7.py`, que revisa cada punto por separado: con la 1.0.5, bien 1 de 13 (el orden de
  toda la lista, que sin páginas ya era de toda la lista); con la 1.1, 13 de 13. Con la 1.0.5, el botón «Entrar» se
  quedaba apagado: E3-R1-06 queda confirmado.
- El servidor: la prueba nueva de los cuatro mensajes falla con el código de antes («Elija una especie de la
  lista…») y pasa con el nuevo.
- La prueba completa (`por_tramos.py`): 81 tramos, 1,469 de 1,469. Con el equipo ocupado por otras pruebas, los
  tramos 36 y 37 se detuvieron por tiempo; repetidos aparte, 12 de 12.
- Las pruebas del servidor: 106 de 106. La aplicación contra el servicio: `prueba_conexion.py`, 119 de 119; con la copia para
  el SIA (`--app`), 120 de 120.
- El barrido de la auditoría, con datos de prueba y con datos reales: ninguno de los hallazgos que encontró
  (detalle en `docs/AUDITORIA-2026-10-19.md`, «Bloque 7»).
- El paquete:
  - ensayo de instalación con sus propios archivos, en la base local en limpio: 18 de 18;
  - sobre una copia de `sia-backend` del 21-10-2026: el diff aplica limpio y se deshace limpio,
    `npm run typecheck` sin errores y `npm run build` con el módulo;
  - ese binario contra la base local: 23 de 23;
  - el empaquetador: 116 archivos, los dos avisos revisados; las sumas del manifiesto y del ZIP, bien;
    ninguna ruta personal.
- Auditorías: 144 sin hallazgos; hoja de estilos sin hallazgos; los guiones, sin avisos de sintaxis.

No se probó:
- en teléfonos reales; la falta de espacio se simuló con el error que da el navegador, no llenando un teléfono;
- el aviso del servidor en pantalla con datos reales: se probó la respuesta del servidor y, aparte, cómo la
  aplicación pone el motivo en su aviso, que no cambió;
- Safari: las pruebas automáticas siguen sólo en Chromium (M170).

**Siguiente paso.** Con esto termina el plan de corrección de la auditoría. Quedan fuera del plan, como estaban en
el informe, cuatro hallazgos bajos (E3-R1-09, E3-R2-10, E3-R2-15 y E3-R3-03, que se confirma con el SIA). Liber
decide cuándo entrega al SIA el paquete de la versión 1.1.

## Bloque 243 — El respaldo para el piloto (22-10-2026)

**Sin versión nueva: la aplicación y el servidor no cambian.** Liber preguntó cómo probar el sistema en campo y
cómo respaldar lo capturado durante el piloto, y volvió a pensar D175 (sin respaldo en el teléfono). La mantiene, y
lo ya recibido lo protege el respaldo del SIA, que se pide antes del piloto (D323).

| Momento del árbol | Qué lo protege |
|---|---|
| Capturado, sin enviar | La cola, que lo envía en cuanto hay señal; la regla de no terminar el día sin «Al día» |
| Enviado y recibido | El respaldo diario del SIA, confirmado antes del piloto, y la descarga diaria de la Coordinación |
| Rechazado por el servidor | Se queda en el teléfono con su motivo, como ya hacía |

**Qué cambió.**
- `docs/DECISIONES.md`: D323.
- `docs/PLAN-TRASPASO-SIA.md`: la fase 5 dice qué se confirma antes del piloto y qué se hace cada día; el
  respaldo de las fotografías se pide antes del piloto y no antes de operar; un riesgo nuevo, la falla de la
  base durante el piloto.
- El paquete `srp-v1.1-2026-10-21`, fuera de git: su LEEME trae la pregunta 7, sobre el respaldo, y el piloto
  dice que va antes. Se volvió a armar con el mismo nombre; el ZIP de antes está en `_to_delete/`.

**Pantalla.** Nada.

**Verificación.** El ZIP coincide con su `.sha256` y el manifiesto con cada archivo. Comparado con el ZIP de
antes, los mismos 117 archivos, y sólo cambian el LEEME y el manifiesto.

**Siguiente paso.** Liber decide cuándo entrega al SIA el paquete de la versión 1.1, ahora con la pregunta del
respaldo.

## Bloque 244 — Lo aprendido del montaje de Categorías de Protección (22-10-2026)

**Sin versión nueva: la aplicación y el servidor no cambian.** Liber pidió ver cómo quedó montado en el SIA el
Tablero de Categorías de Protección, que ya funciona con entrada en la dirección del SIA (D324).

| | Categorías (instalado el 21-10-2026) | SRP (paquete 1.1) |
|---|---|---|
| Dirección | Su propia carpeta, con la API dentro | `/srp/`, con la API en `/api/srp/` |
| Archivos de la página | Sólo con sesión | Públicos; los datos, con sesión |
| Entrada | Página del servidor | Pantalla de la aplicación |
| Sesión | 30 días | 7 días sin uso, renovada con cada uso |
| Quién opera las cuentas | La Oficina, desde su administración | La Administración global, desde Usuarios |

Desde fuera, hoy: el tablero sin sesión lleva a su entrada y sólo el logotipo se ve sin ella; su API no responde por
el camino directo bajo `/api/`. `/srp/` responde con la página que el SIA da a cualquier dirección que no conoce, y
`/api/srp/` llega al backend, que no tiene el módulo: el SRP no está instalado.

**Qué cambió.**
- `servidor/servidor-web/srp.conf`: `location ^~ /srp/`.
- `servidor/README.md` y el LEEME del paquete: el `^~` y la comprobación de `/srp/sw.js` al instalar. El LEEME
  dice también cómo se probó el bloque y, en la pregunta 2, que el SRP admite la API dentro de `/srp/`.
- `docs/ALINEACION-SIA.md` y `docs/PLAN-TRASPASO-SIA.md`: el precedente de quién opera las cuentas, y el fragmento
  del servidor web.
- `docs/DECISIONES.md`: D324.
- El paquete `srp-v1.1-2026-10-21`, otra vez armado con el mismo nombre; el ZIP de antes está en `_to_delete/`.

**Pantalla.** Nada.

**Verificación.** `srp.conf`, en un nginx real con la aplicación del paquete, una página comodín en `/` y, aparte,
una regla general de caché por expresión regular:

| | Sin la regla general | Con la regla general |
|---|---|---|
| Antes, sin `^~` | 12 de 12 | 10 de 12: la regla se quedaba con las dos licencias (`.md` y `.txt`) |
| Después, con `^~` | 12 de 12 | 12 de 12 |

Revisa la aplicación, `sw.js` como JavaScript y sin caché, lo versionado con 30 días, el manifiesto con su tipo,
las licencias, el 404 de lo que no existe, la redirección relativa de `/srp` y las cabeceras del `server`. La
comprobación al instalar distingue los dos casos: sin el bloque, `/srp/sw.js` da `200 text/html`; con él,
`200 application/javascript`. La prueba vive fuera del repositorio, con el resto del trabajo sobre el SIA.

No se probó: el bloque en el servidor del SIA, que no se conoce por dentro; la regla general es supuesta.

**Siguiente paso.** Liber decide cuándo entrega al SIA el paquete de la versión 1.1.

## Bloque 245 — La entrega por GitHub (22-10-2026)

**Sin versión nueva: la aplicación y el servidor no cambian.** Liber decidió entregar la 1.1 ya, por un
repositorio privado en GitHub y no como ZIP, y dejar para después del piloto la pantalla de entradas (D325).

| Qué | Antes | Ahora |
|---|---|---|
| Cómo llega al SIA | ZIP con su `.sha256` | Repositorio privado `srp-sia`, etiqueta `entrega-2026-10-22` |
| `sia-backend` sobre el que se probó | El del 21-10-2026, antes de su panel nuevo | El más nuevo, del 21-10-2026, con su panel nuevo en `src/index.ts` |
| `db.ts` e `index.ts` completos | Con saltos de renglón de Windows | Byte por byte como en el repositorio del SIA |
| «Entradas» y la última actividad | — | Muestras hechas; M532, para después del piloto |

**Qué cambió.**
- La entrega, en `servidor/local/srp-sia/`, fuera de git de este repositorio: el contenido de la 1.1, el diff
  rehecho, los dos archivos completos del SIA tal cual, `.gitattributes`, el aviso revisado de `db.ts` con su suma
  nueva y el LEEME con «Cómo se baja y se comprueba», la versión de `sia-backend` probada y, en «Si ya está
  instalada una versión anterior», el cambio de `srp.conf`. Su primer commit lleva la etiqueta `entrega-2026-10-22`.
- `servidor/README.md`: cómo se arma y se sube una entrega.
- `docs/PLAN-TRASPASO-SIA.md`: lo que falta del lado del SIA y el siguiente paso.
- `docs/MEJORAS.md`: M532. `docs/DECISIONES.md`: D325.

**Pantalla.** Nada.

**Verificación.**
- Sobre una copia de `sia-backend` del 21-10-2026 bajada byte por byte: el diff de la 1.1 no aplicaba; el rehecho
  aplica limpio y se deshace limpio. Lo que agrega y quita el SRP es idéntico al de la 1.1. `npm run typecheck`
  sin errores y `npm run build` con el módulo.
- Ese binario, contra la base local: la prueba de humo, 23 de 23.
- El ensayo de instalación con los archivos de la entrega y ese backend, en la base local en limpio: 18 de 18.
- El empaquetador: 117 archivos, los dos avisos revisados. Dos clones de la entrega, con y sin la conversión de
  saltos de renglón de git: las 117 sumas coinciden en los dos.
- La revisión automática de los documentos: 144 comprobaciones sin hallazgos.

No se probó: la subida a GitHub, porque el repositorio privado todavía no existe; ni la instalación en el SIA.

**Siguiente paso.** Liber crea en GitHub el repositorio privado `SedemaOficina/srp-sia`, vacío, y le da acceso al
SIA; con eso se suben `main` y la etiqueta.

## Bloque 246 — La cámara en Android y el reporte sin coordenadas (24-10-2026)

**Versión 1.1.1.** Dos cosas de la prueba en campo: en Android, «Agregar fotografía» no ofrecía la cámara (D326), y
Liber pidió quitar las coordenadas de la tabla de árboles del reporte (D327).

| Qué | Antes | Ahora |
|---|---|---|
| «Agregar fotografía» en Android 14 y posteriores, con Chrome | Sólo las fotos guardadas | El menú del teléfono, con «Cámara» (por probar en el teléfono) |
| Un archivo que no es imagen, elegido desde ese menú | Se rechazaba, sin prueba que lo cuidara | Se rechaza con su aviso; prueba nueva |
| Tabla de árboles del reporte | N.º, Especie, Coordenada, Precisión (y Fecha y Comentario si hay) | N.º, Especie, Precisión (y Fecha y Comentario si hay) |

**Qué cambió.**
- `index.html`: el selector de la fotografía pide `image/*,android/allowCamera`; las marcas `?v=` pasan a 1.1.1.
- `js/reportes.js`: la tabla de ejemplares sin la columna de la coordenada, en la vista previa y en el PDF; la
  precisión, con su color, pasa a la tercera columna.
- `VERSION`, `js/config.js` (etapa), `README.md` (versión y contenido del reporte), `docs/MEJORAS.md` (M533 y
  M534), `docs/DECISIONES.md` (D326 y D327).
- `pruebas/prueba.py`: el selector pide la cámara; un archivo que no es imagen se rechaza y no queda como foto; la
  tabla de ejemplares sin coordenadas, con y sin comentarios; en el PDF, la columna «Precisión» guarda su lugar.

**Pantalla.**
- Se agregó: en Android, «Cámara» en el menú de «Agregar fotografía». El recuadro se ve igual.
- Se quitó: la columna «Coordenada» del reporte de la jornada.

**Verificación.**
- La prueba completa por tramos: 1,469 de 1,471. Las dos que fallan fallan igual con la 1.1 sin cambios (sobre una
  copia del commit anterior, servida aparte) y no tienen que ver con este bloque:
  - los porcentajes de los totales por especie: con los datos de demostración de hoy, una jornada de 21 árboles
    con 13 especies de un solo árbol. Cada una sale con 4 % (es 4.8 %) y la suma da 92 %; la regla de que
    cantidades iguales lleven el mismo porcentaje no alcanza a repartir los puntos. La prueba admite hasta 3
    puntos abajo. Queda como pendiente;
  - la hoja «especies» del Excel de Catálogos contra el libro de origen: el libro de `originales/` se volvió a
    guardar el 23-10-2026 con tres especies movidas al principio; el contenido es el mismo, sólo cambió el orden.
- En una corrida anterior del primer tramo fallaron 3 comprobaciones de tiempos (catálogo y usuarios); repetido, 648
  de 648.
- La revisión automática: 144 sin hallazgos; `revisar.py` sin problemas; la hoja de estilos sin hallazgos.
- La vista previa del reporte, a mano: N.º, Especie, Precisión y Comentario cuando algún árbol lo tiene.

No se probó: el menú de la cámara en un teléfono Android ni el del iPhone, porque aquí no hay teléfonos. En el
iPhone, «Seleccionar archivo» y las apps de archivos, como Google Drive, siguen en el menú: los pone el iPhone y una
página no los puede quitar.

**Siguiente paso.** Liber prueba la 1.1.1 en el Android: si el menú trae «Cámara», queda; si no, se pasa a dos
botones. Con la prueba en campo aprobada se rehace la entrega al SIA con la 1.1.1.

## Bloque 247 — Los cambios pedidos tras la prueba en campo (24-10-2026)

**Versión 1.2.** Ocho cambios del documento de la prueba en campo (claves RP-01 a RP-12; las que faltan no se
pidieron), con las muestras del antes y el después aprobadas por Liber (D328).

| Clave | Qué | Antes | Ahora |
|---|---|---|---|
| RP-01 | Sitio de plantación | No se registraba | «Suelo» o «Macetón» en cada árbol, empieza en «Suelo»; en la ficha, el detalle, el reporte (si hay macetón) y el CSV |
| RP-03 | Folio en el detalle y en la ventana de la fotografía | Se mostraba | No se muestra; sigue en la tarjeta, el CSV y la base |
| RP-04 | «Sustituir árbol» en el detalle | Blanco, igual que «Editar» | Relleno de morado |
| RP-05 | «Cabo» en la ventana de una fotografía, para el cabo | Su propio nombre | No sale; la coordinación, la dirección y la Administración lo siguen viendo |
| RP-06 | Hora de finalización del cierre | Opcional | Obligatoria: sin ella no sale la vista previa |
| RP-07 | Cerrar con puntos por revisar | Sólo «Cerrar jornada» o «Cancelar» | Primero «Revisar los N puntos»: lleva a cada uno y al final vuelve a preguntar |
| RP-09 | Nombre de lo que descarga un cabo | Informe, CSV y ZIP sin su nombre | Con su nombre (también con el filtro «Quién registró» y, el ZIP, con una jornada) |
| RP-12 | Modo sol | Apagado de inicio | Encendido de inicio; si se apaga, se recuerda |

**Qué cambió.**
- `datos/esquema.json`: `plantaciones.sitio_plantacion` (`suelo` o `maceton`) con su dominio; la hora de la jornada
  dice que es obligatoria para el reporte; la base del teléfono en la versión 11. De ahí se regeneraron
  `js/esquema.js`, `datos/DICCIONARIO-DATOS.md` y `servidor/db/srp/02-srp-tablas.sql`.
- `herramientas/generar_sql.py`: valor de arranque por campo (`PREDETERMINADOS`): `sitio_plantacion` vale `suelo`
  si quien escribe no lo dice.
- `js/config.js` (`SITIOS_PLANTACION`, `DB_VERSION` 11), `js/almacen.js` (migración 11), `js/referencias.js`
  (`SRP.ref.sitio`), `js/formulario.js` (los dos botones, la ficha, la edición, el sustituto y el borrador),
  `js/registros.js` (detalle sin folio y con el sitio), `js/galeria.js` (sin folio; sin «Cabo» para el cabo;
  nombre del ZIP), `js/reportes.js` (columna «Sitio»; hora obligatoria), `js/indicadores.js` e `js/informes.js`
  (columna del CSV; nombre del cabo), `js/jornada-activa.js` y `js/jornadas.js` (revisar antes de cerrar),
  `js/app.js` (modo sol de inicio; «Cerrar jornada» de contorno cuando la acción es otra), `js/demostracion.js`
  (uno de cada 37 árboles en macetón, sin cambiar el resto), `js/carga.js` (la carga masiva pone suelo),
  `js/espejo.js`, `css/estilos.css` (`.btn-sustituir`, el morado en los colores por significado), `index.html`.
- Servidor: `recepcion-arboles.ts` recibe, revisa y corrige el sitio; sin él, suelo, o el del árbol que se
  sustituye. `cargar.js` pone suelo en lo exportado antes.
- `README.md`, `datos/MAPEO-CAMPOS.md`, `docs/MEJORAS.md` (M535 a M542), `docs/DECISIONES.md` (D328).
- Pruebas: `servidor/pruebas/recepcion.test.js`, una nueva; `esquema.test.js` inserta un árbol por posición de
  columnas y se ajustó a la columna nueva. `pruebas/prueba.py`: sección ctx99 (25 comprobaciones) y los ajustes
  de lo que cambió (base 11, detalle sin folio, hora en los cierres, nombre del informe, el cierre que ahora
  pregunta con «Revisar»). Las pruebas corren con el modo sol apagado, como un teléfono donde se apagó; su
  arranque encendido se prueba aparte.

**Pantalla.**
- Se agregó: «Sitio de plantación» (Suelo y Macetón) en Nuevo registro, y su renglón en la ficha y en el detalle;
  la columna «Sitio» del reporte cuando hay un macetón; «Revisar los N puntos» al cerrar; el asterisco y el
  aviso de la hora de finalización; el morado de «Sustituir árbol»; el modo sol encendido.
- Se quitó: el folio del detalle y de la ventana de la fotografía; el renglón «Cabo» de esa ventana para el cabo.

**Verificación.**
- La prueba completa por tramos: 1,494 de 1,496 (82 tramos, con los 25 de la sección nueva). Las dos que fallan
  son las mismas de la 1.1.1 y no tienen que ver con este bloque: los porcentajes de los totales por especie con
  muchas especies de un árbol, y la hoja «especies» contra el libro de `originales/`, que se volvió a guardar con
  otro orden (bloque 246).
- En la corrida final se detuvo una vez el tramo 42 (jornada de varios días y relevo): al iniciar una jornada la
  prueba no la encontró. Repetido dos veces, 35 de 35; en la primera corrida del bloque también pasó. Intermitente,
  1 de 4; no se pudo reproducir.
- Antes de esa corrida, las pruebas que esperaban la base 10, el folio en el detalle, el nombre del informe sin
  cabo y los cierres sin hora se ajustaron a lo nuevo; una que reemplazaba la confirmación de cierre se quedaba
  esperando, porque el cierre ahora pregunta con otra ventana: se ajustó.
- La sección nueva, sola: 25 de 25.
- Pruebas del servidor: 107 de 107 (una nueva). Prueba de conexión con el servidor local: 119 de 119.
- La revisión automática: 145 sin hallazgos; la hoja de estilos sin hallazgos; `revisar.py` sin problemas (sus
  capturas se movieron a `_to_delete/b247-capturas-revisar/`). El SQL generado, al día con el esquema.

No se probó: en un teléfono de verdad (aquí no hay teléfonos), ni en WebKit. El modo sol de inicio se ve en el
primer arranque de cada teléfono; en los que ya lo habían apagado sigue apagado.

**Siguiente paso.** Liber prueba la 1.2 en campo con los pasos de la página «Prueba en campo SRP», que ya dicen
1.2 (un árbol en macetón y el cierre sin hora). Con la prueba aprobada se rehace la entrega al SIA con la 1.2: la
base lleva una columna nueva; si el SIA hubiera instalado ya una versión anterior, la entrega llevaría además
cómo agregarla.

## Bloque 248 — «Sustituir árbol» de contorno morado (24-10-2026)

**Versión 1.2.1.** Liber aclaró que el RP-04 pedía el morado en el borde del botón, no en el relleno que llevó la
1.2. Eligió con la muestra del antes y el después (D329).

| Qué | 1.1.1 | 1.2 | Ahora |
|---|---|---|---|
| «Sustituir árbol», en el pie del detalle | Blanco con contorno gris, igual que «Editar» | Relleno de morado, letra blanca | Blanco con contorno, letra e icono morados |

**Qué cambió.**
- `css/estilos.css`: `.btn-sustituir` con fondo blanco y borde de 2 px, letra e icono en el morado del sustituto;
  al pasar el puntero, en computadora, el morado suave de la marca de sustituto. Sale `--sustituto-oscuro`, que
  sólo usaba el relleno.
- `index.html` (las marcas `?v=` pasan a 1.2.1), `VERSION`, `js/config.js` (etapa), `README.md` (versión),
  `docs/MEJORAS.md` (M543), `docs/DECISIONES.md` (D329).
- `pruebas/prueba.py`: la sección ctx99 pide ahora el fondo blanco, la letra morada y el borde morado.

**Pantalla.**
- Cambió: «Sustituir árbol» deja el relleno y queda de contorno morado. Lo demás del detalle se ve igual.

**Verificación.**
- Doce tramos de la prueba: los del detalle y la sustitución (41, 42, 43, 51, 52, 68, 72 y 82) y los que revisan
  la versión, el trabajo sin señal y la búsqueda de la versión nueva (1, 35, 46 y 74): 854 de 855. La que falla es
  la de siempre: la hoja «especies» contra el libro de `originales/`, que se volvió a guardar con otro orden. No se
  corrió la prueba completa: el cambio es sólo de la hoja de estilos y de las marcas de versión.
- El botón medido en el navegador, con el modo sol de inicio, a 390 y a 1280 px: fondo blanco, letra y borde
  morados de 2 px. Las capturas, vistas a mano. El morado suave sólo sale con el puntero encima.
- La revisión automática: 145 sin hallazgos; la hoja de estilos sin hallazgos; `revisar.py` sin problemas (sus
  capturas se movieron a `_to_delete/b248-capturas-revisar/`).

No se probó: en un teléfono de verdad, porque aquí no hay.

**Siguiente paso.** Liber prueba la 1.2.1 en campo con la página «Prueba en campo SRP», que ya dice 1.2.1. Con la
prueba aprobada se rehace la entrega al SIA con la 1.2.1.

## Bloque 249 — La calle de cada árbol (25-10-2026)

**Versión 1.3.** Los técnicos pidieron la calle de cada árbol y reportes por calle. Liber aprobó la capa de calles de la
Ciudad de México (paquete calles-cdmx 1.0.0) y las muestras, eligió que se vea en Pages con una copia ligera de la capa y
publicarla con su cita, y que la calle vaya en la entrega siguiente a la 1.2.1 (D330).

| Qué | Antes | Ahora |
|---|---|---|
| Detalle del árbol | Sin calle | «Calle», bajo la colonia: el nombre, entre qué calles, la esquina si hay otra casi igual de cerca, la red vial y quién la atiende; «Se asigna al enviar» o «Sin calle a menos de 40 m» |
| Reporte de la jornada | N.º, Especie, (Sitio), Precisión | La columna «Calle» después de la especie, si algún árbol ya la tiene; la vialidad primaria se marca |
| Informe y Supervisión | Sin calles | «Por red vial»: primarias, secundarias y carreteras, con quién las atiende, sin calle cercana y por asignar; una tabla de cada red con las cuadras seguidas juntas |
| Tabla para Excel | Sin calle | Calle, entre calles, red vial y quién atiende la calle |
| Servidor | Sin calle | La pone la base al recibir el árbol y al corregir su punto; sin la capa, por asignar, y `srp.recalcular_calles()` |

**Qué cambió.**
- `datos/esquema.json`: doce campos al final de `plantaciones` (`calle_estado` … `calle_distancia_m`), los dominios
  `calle_estado` y `vialidad_red`, la capa y su derivación. De ahí se regeneraron `js/esquema.js`,
  `datos/DICCIONARIO-DATOS.md` y `servidor/db/srp/02-srp-tablas.sql`. `datos/MAPEO-CAMPOS.md`, a mano.
- Servidor: `db/srp/09-srp-calles.sql`, nuevo: `srp.calle` (el tramo más cercano a 40 m o menos de `territorio.calles`,
  la esquina, «calle sin nombre»; vacía si la capa no está), el disparador al recibir y al corregir el punto, y
  `srp.recalcular_calles()`. El guion de la cuenta pasa a `10-srp-rol-y-grants.sql`, con permiso sobre `srp.calle` y no
  sobre recalcular. `instalar.sql`, `01-srp-esquema.sql`, `servidor/README.md`.
- `herramientas/generar_calles.py`, nuevo: la copia ligera en `assets/calles/` (97 celdas de 0.04°, 18.8 MB; cada celda
  con los tramos a 60 m o menos de ella; coordenadas en millonésimas de grado; cita y suma de la fuente en `indice.json`).
  `herramientas/preparar_produccion.py` no la copia a la versión del SIA.
- `js/calles.js`, nuevo: cómo se enseña y se cuenta la calle y el servidor simulado, con las reglas de `srp.calle`.
  `js/registros.js` (detalle), `js/reportes.js` (columna), `js/indicadores.js`, `js/informes.js` y `js/supervision.js`
  (por calle y por red; CSV), `js/formulario.js` (el árbol nuevo nace sin calle; al corregir el punto se vacía),
  `js/cola.js` (la calle es de lo que pone el servidor), `js/envio.js` (el envío simulado la pone), `js/demostracion.js`
  (la demostración llega con calles), `js/espejo.js`, `css/estilos.css`, `index.html`.
- `README.md` (la sección «La calle de cada árbol», con la fuente, sus sumas y la cita), `docs/DECISIONES.md` (D330),
  `docs/MEJORAS.md` (M544 a M548).
- Pruebas: `servidor/pruebas/recepcion.test.js`, una nueva; `pruebas/prueba.py`, la sección ctx100 (12 comprobaciones).
  La base local de desarrollo lleva ahora `territorio.calles`, instalada con el `instalar.sql` del paquete.

**Pantalla.**
- Se agregó: «Calle» en el detalle del árbol; la columna «Calle» del reporte; «Por calle» en Supervisión y «Por red vial»
  en el informe; cuatro columnas en la tabla para Excel.

**Verificación.**
- La prueba completa por tramos: 1,507 de 1,508 (83 tramos, con los 12 de la sección nueva). La que falla es la de siempre:
  la hoja «especies» contra el libro de `originales/`, que se volvió a guardar con otro orden. En la primera corrida
  fallaron otras cuatro: tres pruebas esperaban el reporte sin la columna «Calle» (los árboles enviados y la
  demostración ya la traen) y una encontró que «Por calle» no se abría con ancho, como los demás desgloses de
  Supervisión: se corrigió. Repetidos esos tramos, 704 de 704; la segunda corrida completa es la de arriba.
- El servidor y el servidor simulado dan la misma calle a los mismos puntos (Calle Parroquia, su clave, sus esquinas,
  7 m; Periférico; el centro del Zócalo, sin calle): la prueba del servidor y la sección nueva lo comparan.
- Pruebas del servidor: 108 de 108 (una nueva). Prueba de conexión con el servidor local: 120 de 120 (una nueva: la
  calle que pone el servidor vuelve al teléfono). Su primera corrida no llegó al servicio porque el puerto 8098 lo
  ocupaba el servidor de la copia de las muestras; detenido ese servidor, pasó completa.
- La revisión automática: 147 sin hallazgos. La hoja de estilos marcó la primera vez una regla repetida, que se unió;
  después, sin hallazgos. `revisar.py` sin problemas (sus capturas se movieron a `_to_delete/b249-capturas-revisar/`).
- La copia para el SIA (`preparar_produccion.py`): 76 archivos, sin `assets/calles/`.
- La demostración carga con calles en unos 4 segundos: de 18,646 árboles, 15,272 con calle y 3,374 sin calle cercana
  (sus puntos caen al azar; con 20,000 árboles reales, el 93 % tuvo calle).
- En Pages, publicado: la demostración llegó con calles y sin errores, pero tardaba 19 segundos en bajar las 97 celdas
  una tras otra. Ahora se bajan de ocho en ocho: 6 segundos. La celda más grande viaja comprimida en 187 KB.

No se probó: en un teléfono de verdad, ni con la capa instalada en el SIA (no se sabe todavía dónde va).

**Siguiente paso.** Liber prueba en campo; con la prueba aprobada se entrega la 1.2.1 al SIA, y después la 1.3 con la
calle. Antes de instalar la 1.3, el SIA instala la capa de calles, o se corre `srp.recalcular_calles()` cuando la instale.

## Bloque 250 — El GPS se escucha hasta 30 segundos (25-10-2026)

**Versión 1.3.1.** En la prueba en campo, el Honor 400 y los dos Redmi Note 13 Pro se quedaron en ±23–30 m sin mejorar,
mientras el iPhone 17 llegó a ±3 m y el Motorola Edge 70 a ±8 m. Liber pidió el diagnóstico y después ajustar lo que no
dependa de repetir la prueba (D331).

| Qué | Antes | Ahora |
|---|---|---|
| Escucha del GPS al ubicar el árbol | Hasta 8 s desde que se toca el botón | Hasta 30 s; sigue parando al llegar a precisión buena, al revisar o guardar, o al poner el punto a mano |
| Franja mientras escucha | «Afinando la lectura del GPS unos segundos…» | «Afinando la lectura del GPS, hasta 30 s. Mientras, puede llenar lo demás.» |
| Consejo con precisión aceptable | «Revise en el mapa que el punto esté en el árbol.» | «… ; si no, arrástrelo hasta él.» |

**Qué cambió.**
- `js/config.js`: `MAPA.GPS_AFINAR_MS` de 8000 a 30000, con el porqué.
- `js/mapa.js`: el texto de la franja mientras se afina (toma el tope de la configuración) y el consejo de la precisión
  aceptable.
- `datos/esquema.json`: la regla R-P13 dice 30 s; de ahí se regeneró `datos/DICCIONARIO-DATOS.md`.
- `pruebas/prueba.py`: la prueba del afinado lee el texto nuevo; una nueva, el consejo de la precisión aceptable.
- `docs/DECISIONES.md` (D331), `docs/MEJORAS.md` (M549 y M550 hechas; M551 por hacer: la guía de ajustes del teléfono
  para el equipo, con la indicación de usar siempre Chrome). Las marcas de versión, a 1.3.1.

**No se tocó**, a propósito: los niveles de precisión (10 y 30 m), la regla de duplicados del servidor y el punto de la
jornada. Se deciden con la segunda prueba en campo y con datos reales.

**Verificación.**
- La prueba por tramos, los dos que tocan esto: el recorrido inicial (con la ficha de revisión que se abre con ±40 m y
  las marcas de versión) y «Territorio confiable» (el afinado y el consejo nuevo): 674 de 674, sin fallas. No se corrió
  la prueba completa: el cambio es de un tiempo, dos textos y las marcas de versión.
- La revisión automática: 147 sin hallazgos.
- La franja medida en el navegador a 360 y 390 px, con ±25 m: el texto del afinado y el consejo caben en dos renglones,
  con la misma altura que antes. Las capturas, vistas a mano.

No se probó: en un teléfono de verdad, ni si 30 s le bastan al Honor y a los Redmi para tomar satélites. Eso lo dice la
segunda prueba en campo.

**Siguiente paso.** La segunda prueba en campo, con el protocolo de lecturas a los 5, 15, 30 y 60 s en un punto conocido.
La guía de ajustes del teléfono para el equipo queda por hacer (M551).

## Bloque 251 — La capa de calles final (25-10-2026)

**Versión 1.3.2.** Liber terminó la capa de calles de la Ciudad de México y la dejó como la 1.0.0, por ser la primera que se
entrega; el paquete con que se hizo la 1.3 era previo y llevaba el mismo número (D332).

| Qué cambió en la capa | Tramos |
|---|---|
| Quién la atiende: «Gobierno Central» y «Por confirmar» pasan a «Gobierno de CDMX» | 13,961 |
| Red vial: de secundaria a primaria, con su tipo de vía | 62 |
| Dos nombres de prueba quedan sin nombre; cambian las calles «entre» de sus 4 vecinos | 2 |

Los 178,771 tramos, sus trazos y sus claves son los mismos. Se comparó la copia ligera anterior con la nueva, tramo por
tramo y campo por campo.

**Qué cambió.**
- `assets/calles/`: regenerada con `herramientas/generar_calles.py` sobre el paquete final (97 celdas, 18.8 MB, 5.2 MB
  comprimidos; 93 celdas y el índice cambian). Fuente: `calles-cdmx-1.0.0.zip` (sha256 `64ac222d…a973`), su
  `datos/calles_cdmx.gpkg` (sha256 `9ecc1236…400f`); la cita no cambió.
- `datos/esquema.json`: `calle_atiende` con los valores de la capa final; de ahí `servidor/db/srp/02-srp-tablas.sql` y
  `datos/DICCIONARIO-DATOS.md`. `datos/MAPEO-CAMPOS.md`, igual.
- `js/calles.js`: «quién la atiende, por confirmar» sólo si un tramo no lo dijera; los comentarios, con «Gobierno de CDMX».
- `pruebas/prueba.py` y `servidor/pruebas/recepcion.test.js`: lo que la capa dice ahora de Periférico y de las primarias.
- README (huellas del paquete), `docs/DECISIONES.md` (D332), `docs/MEJORAS.md` (M552 hecha; por hacer, M553 jornada
  compartida, M554 la Coordinación con toda su institución y M555 el manual de uso para el personal). Marcas de versión,
  a 1.3.2.
- Base local de desarrollo: la capa previa se movió a un esquema aparte, sin borrarla; la final se instaló con el
  `instalar.sql` de su paquete (conteos de control correctos). Como el número no cambió, `srp.recalcular_calles()` no
  rehacía nada: se vació la versión de los árboles y se recalcularon los 18,359.

**Verificación.**
- La prueba por tramos completa: 1,508 de 1,509. La que falla es la de siempre, la hoja de especies del Excel de
  `originales/`, que no es de la aplicación.
- Las pruebas del servidor: 108 de 108. La prueba con el servidor local: 120 de 120.
- La revisión automática: 147 sin hallazgos.

No se corrió la revisión de pantallas: ninguna pantalla cambió de forma, sólo los datos de la capa. No se probó en un
teléfono de verdad. En la versión de prueba, los árboles ya enviados conservan la calle con que se enviaron.

**Siguiente paso.** La 1.4: la jornada compartida (M553) y la Coordinación con toda su institución (M554), con las muestras
que Liber aprobó.

## Bloque 252 — La jornada compartida y la Coordinación con toda su institución (25-10-2026)

**Versión 1.4.** La prueba en campo pidió (TD-01) que varios cabos registren en una misma jornada en los eventos
masivos. Se presentó una propuesta con tres opciones y sus muestras; Liber aprobó la jornada compartida y decidió el
nombre, que la abre la Coordinación, que el cierre sólo avisa y que puede ser cabo de apoyo cualquier cabo de la
institución. Con eso cambió también una regla de fondo: la Coordinación trabaja con todos los cabos de su institución,
no sólo con su cuadrilla (D333, D334).

| Qué | Antes | Ahora |
|---|---|---|
| Varios cabos en una jornada | Uno a la vez, con el relevo | Jornada compartida: la Coordinación la abre y marca cabos de apoyo, que registran a la vez |
| Instrucciones | — | La ventana «Cabos de apoyo» explica en seis pasos cómo funciona, empezando por abrirla el mismo día; el cabo de apoyo recibe un aviso al entrar |
| El cabo de apoyo | — | La jornada aparece entre las suyas; su franja dice quién coordina y cuántos árboles son suyos; «Terminar mi parte» en lugar de «Cerrar jornada» |
| Cerrar | — | Cada cabo de apoyo que no ha terminado es un pendiente más, con sus árboles y la hora del último; avisa, no impide |
| Reporte | «Nombre del cabo» | En una compartida, «Jornada compartida, coordina:», el renglón «Cabos de apoyo» y la columna «Cabo» |
| Alcance de la Coordinación | Su cuadrilla (los cabos que la Administración le asignó) | Toda su institución |
| Relevo | A un cabo de su cuadrilla | A cualquier cabo de la institución de la jornada |
| Usuarios | Campo y columna «Coordinadores»; «coordina a N cabos» | Sin coordinadores; la ayuda de cada perfil dice con quién trabaja |

**Qué cambió.**
- `datos/esquema.json`: `jornadas.cabos_apoyo` (al final, con `[]` de arranque), la acción `APOYO`, la regla R-J07,
  `coordinadores_ids` sin uso y las reglas de cuentas y de relevo al día. De ahí `servidor/db/srp/02-srp-tablas.sql`,
  `datos/DICCIONARIO-DATOS.md` y `js/esquema.js`; `herramientas/generar_sql.py` con el valor de arranque y la regla de
  la lista. `datos/MAPEO-CAMPOS.md`.
- Servidor: `permisos.ts` (alcance «institución» para la Coordinación; `apoyoVigente`, `soloDeApoyo`; las acciones
  `jornada.compartir` y `jornada.terminar`; el cabo de apoyo registra, pero no edita ni cierra), `recepcion-jornadas.ts`
  (`compartirJornada`, que recibe sólo los cabos que entran y salen, y `terminarParte`, que no cambia la versión de la
  jornada; el relevo con cualquier cabo de la institución), `recepcion.ts`, `consultas.ts` (`GET /jornadas/:id`),
  `cuentas.ts` (sin validar ni guardar coordinadores; ya no cuentan para eliminar una cuenta), `bitacora.ts`,
  `recepcion-apoyo.ts`, `cargar.js` y el registro de la instalación en `10-srp-rol-y-grants.sql`.
- Aplicación: `js/permisos.js` (las mismas reglas), `js/jornadas.js` (la ficha de una compartida, la ventana y
  `compartir()`), `js/jornada-activa.js` (las jornadas del cabo de apoyo, su franja, `terminarParte()`, el aviso al
  entrar, los pendientes al cerrar y `alLlegarLoEnviado()`), `js/cola.js` (la operación lleva lo que cambió; el cabo
  de apoyo suelta la jornada cuando ya no registra), `js/remoto.js` (`alDia()` y `tomarLocales()`), `js/reportes.js`,
  `js/usuarios.js`, `js/referencias.js`, `js/indicadores.js`, `js/informes.js`, `js/registros.js`, `js/sesion.js`,
  `js/app.js`, `js/espejo.js`, `js/carga.js`, `js/demostracion.js`, `index.html` (el botón, la ventana y sin el campo
  de coordinadores) y `css/estilos.css`.
- Dos cosas que salieron al programar: el teléfono no se enteraba de lo que otros cambiaban en una jornada que
  guardaba (ahora toma la del servidor si nada suyo espera envío), y con el servidor de verdad la jornada del cabo de
  apoyo —o la recibida en relevo— llegaba después de entrar, sin aviso ni jornada activa (ahora se revisa al llegar
  lo enviado).
- `docs/DECISIONES.md` (D333, D334), `docs/MEJORAS.md` (M553, M554, M556–M558; M555, el manual de uso, por hacer),
  README y `servidor/README.md`. Marcas de versión, a 1.4.

**Verificación.**
- La prueba por tramos completa: 1,518 de 1,519. La que falla es la de siempre, la hoja de especies del Excel de
  `originales/`. Incluye la sección nueva de la jornada compartida (15 de 15) y las secciones que esperaban la
  cuadrilla o el campo de coordinadores, al día con la regla nueva.
- Las pruebas del servidor: 109 de 109, con una nueva de la jornada compartida (quién la comparte, quién registra, quién
  no la cambia ni la cierra, «Terminar mi parte» sin cambiar la versión, lo que viaja al agregar y quitar, y la jornada
  al día) y la regla de alcance de la Coordinación en la prueba que compara la aplicación con la base.
- La prueba con el servidor local: 125 de 125, con cinco nuevas: una Coordinación agrega un cabo de apoyo; el cabo, en
  otro teléfono, recibe el aviso y la jornada activa, registra y termina su parte; al cerrar, la Coordinación trae la
  jornada al día y ya no lo cuenta como pendiente.
- La revisión automática: 147 sin hallazgos (una regla de estilos repetida se unió). La revisión de pantallas, sin
  problemas.
- Las pantallas ya programadas, capturadas en teléfono, coinciden con las muestras que Liber aprobó.

No se probó en teléfonos de verdad: el recorrido de la Coordinación y dos cabos lo dice la siguiente prueba en campo.

**Siguiente paso.** Probar la jornada compartida en campo, con la Coordinación y dos cabos en teléfonos distintos.

## Bloque 253 — Abrir la jornada compartida desde el formulario, el filtro «Tipo de jornada» y datos de prueba al día (26-10-2026)

**Versión 1.4.1.** Al probar la 1.4, Liber tardó en encontrar cómo abrir una jornada compartida, pidió poder filtrar
por jornadas compartidas en todos los perfiles y que los datos de prueba estuvieran al día. Se presentaron muestras
con el antes y el después y Liber aprobó lo recomendado (D335).

| Qué | Antes | Ahora |
|---|---|---|
| Abrir una jornada compartida | Iniciarla como cualquier otra, ir a Jornadas, abrir su ficha y buscar «Cabos de apoyo» | En «Registrar jornada», «¿Quién registra en esta jornada?»: «Sólo yo» o «Varios cabos», con los cabos marcados ahí y «Iniciar jornada compartida» |
| Agregar un cabo después | Sólo desde la ficha | También desde la franja de la jornada activa, sin salir de Nuevo registro |
| Encontrar las compartidas | No había cómo | «Tipo de jornada» en «Más filtros» de Registros, Jornadas y Supervisión, para todos los perfiles; Fotografías se queda en ocho filtros (D226) |
| Tarjeta de Jornadas | Sólo el nombre de quien coordina | «compartida con N cabos» |
| Informe de Supervisión | — | Dice el filtro; su CSV trae la columna «Jornada compartida» |
| Datos de prueba | Sin compartidas ni relevos; 17 cuentas con coordinadores | 39 compartidas y 21 relevos, dos abiertos hoy; ninguna cuenta con coordinadores |
| Aviso de relevo al entrar | De todos los relevos, también de jornadas cerradas hace meses | Sólo de jornadas abiertas |
| Cabo de apoyo con otra jornada suya abierta | Al elegir la compartida, Nuevo registro lo regresaba a la suya (falla de la 1.4) | Se queda en la compartida |

**Qué cambió.**
- `js/jornada-activa.js`: la pregunta del formulario (`pintarQuien`, `ponerQuien`, `apoyosElegidos`), su borrador y su
  error; `guardarJornadaNueva` guarda los cabos de apoyo después del alta; el botón de la franja; el aviso de relevo,
  sólo de jornadas abiertas; `preparar` deja activa la compartida del cabo de apoyo.
- `js/jornadas.js`: `guardarApoyos`, que usan la ventana y el formulario; la ventana se abre también desde la franja;
  el filtro (`COMPARTIDA`, `siCompartida`, `fichaCompartida`, `llenarCompartida`) y la tarjeta (`textoCompartida`).
- `js/registros.js` y `js/supervision.js`: el filtro en cada vista. `js/indicadores.js` y `js/informes.js`: los
  indicadores, el informe, su nombre y la columna del CSV.
- `js/demostracion.js`: la jornada de demostración en una función (`jornadaDe`), la cuarta pasada (`eventos`), las
  cuentas sin coordinadores y lo que se conserva al quitar. `js/datos-ficticios.js`: las cuentas de arranque sin
  coordinadores.
- `index.html` (la pregunta, el botón de la franja y las tres listas) y `css/estilos.css` (el botón en su renglón en el
  teléfono; en la computadora, los botones de dos en dos).
- `datos/esquema.json` y `datos/DICCIONARIO-DATOS.md`: cuatro reglas que todavía hablaban de la cuadrilla, al día con
  D333.
- `docs/DECISIONES.md` (D335), `docs/MEJORAS.md` (M559–M562) y README. Marcas de versión, a 1.4.1.

**Verificación.**
- La prueba por tramos completa (tercera corrida, con todo): 1,536 de 1,539. Dos son las de siempre: la hoja de
  especies del Excel de `originales/` y los porcentajes del reporte con muchas especies de un árbol, que esperan la
  decisión de Liber y dependen de la fecha de los datos de prueba. La tercera, en la sección inicial, iba y venía:
  el reporte salía sin la columna «Calle» porque el envío simulado aún no la ponía; ahora la prueba pide el envío
  y la espera, y esa sección pasó 645 de 645. La sección nueva (ctx102) tiene 19 comprobaciones.
- Las primeras corridas encontraron también: pruebas viejas que esperaban los filtros y el aviso de antes, o que
  tomaban «la última jornada de la demostración» (ahora puede ser compartida); esperas fijas que con más datos no
  alcanzaban; el choque de nombres con la lista retirada «Tipo de institución» (las listas nuevas se llaman
  `*-compartida`); la regla de ocho filtros en Fotografías (Liber eligió dejarla como estaba); los vehículos que
  faltaban en las jornadas de demostración nuevas; y, pasada la medianoche, la falla de la 1.4 del cabo de apoyo
  con otra jornada suya abierta.
- Las pruebas del servidor: 109 de 109 (sin cambios en el servidor; una prueba cambió sólo su título).
- La prueba con el servidor local: 126 de 126, con una nueva: sin señal, la jornada nace compartida desde el
  formulario y, al volver la señal, llegan su alta y su cabo de apoyo, en orden.
- La revisión automática: 147 sin hallazgos (Jornadas queda justo en ocho filtros); la de la hoja de estilos, sin
  hallazgos; la revisión de pantallas, sin problemas (capturas en `_to_delete/b253-capturas-revisar/`).
- Las pantallas programadas, capturadas en teléfono y computadora, coinciden con las muestras aprobadas; en la
  computadora, los botones de la franja de la Coordinación van de dos en dos.
- Los datos de prueba: las tres pasadas anteriores dan las mismas jornadas y árboles que antes.

No se probó en teléfonos de verdad.

**Siguiente paso.** Probar la 1.4.1 en el teléfono con la página de la prueba en campo (pasos 11 y 12).

## Bloque 254 — El manual del personal y el de la Administración al día (27-10-2026)

**Sin cambio de versión: la aplicación no cambió.** Liber pidió el manual del personal (M555). Eligió un solo manual
con un capítulo por perfil, sólo en PDF; aprobó una muestra y pidió el membrete con las cuatro marcas (D336). En la
misma sesión decidió lo que falta para la entrega al SIA (D337).

| Qué | Antes | Ahora |
|---|---|---|
| Manual del personal | No existía; la guía del teléfono era un documento aparte | 35 páginas: cada perfil, el teléfono listo para el GPS, entrar, la pantalla, sin señal; seis secciones para cabos, cinco para coordinación, una para dirección, «Qué hacer si…» y buenas prácticas, con 31 capturas |
| Manual de la Administración | Decía que a cada cabo se le asignan coordinadores | Al día con la 1.4, con capturas nuevas |
| Membrete | Ninguno | Gobierno de la Ciudad, Secretaría, SIA y Reforestación Urbana: grande en la portada, chico arriba de cada página |
| Peso del PDF | — | Personal: 3.8 MB; Administración: 2.7 MB. Las capturas van en JPEG |

**Qué cambió.**
- `docs/manual/manual-personal.html`, `docs/manual/capturas-personal/` y `docs/manual/Manual-Personal-SRP.pdf`.
- `herramientas/manual_personal.py`: las capturas contra el servicio local, con cinco cuentas de ejemplo que borra al
  terminar; recorta las capturas largas.
- `herramientas/manual_pdf.py`: el PDF de los dos manuales. `herramientas/manual_administracion.py` lo usa.
- `docs/manual/manual-administracion.html`: sin coordinadores asignados, el perfil de coordinación de
  `js/permisos.js`, la portada con el membrete y la referencia al manual del personal; sus capturas, de nuevo.
- `docs/DECISIONES.md` (D336, D337), `docs/MEJORAS.md` (M555 hecha, M551 al día, M564 nueva), README,
  `docs/FASE2-Y-TRASPASO.md` y `docs/PLAN-TRASPASO-SIA.md` (quién opera las cuentas).

**Hallado.**
- La guía «Teléfono listo para el GPS» decía «Ubicar»: el botón dice «Registrar ubicación del punto» y, ya ubicado,
  «Actualizar ubicación con mi posición». El manual usa los textos reales.
- La nota de «Eliminar» en Usuarios todavía dice «cabos a su cargo» (M564).

**Verificación.**
- Los dos programas corrieron completos contra el servicio local, sin errores en la página.
- Se revisaron las 35 páginas del manual del personal y las 24 del de la Administración.
- Ninguna de las 16 placas reales aparece en el texto de los dos PDF ni en sus fuentes, y ninguna captura abre la
  lista de vehículos.
- `pruebas/auditoria.py`: 147 comprobaciones, 0 hallazgos.
- No se corrió la prueba completa de la aplicación: no cambió ningún archivo de la aplicación.

**Siguiente paso.** Liber revisa el manual. Después, la prueba en campo de la 1.4.1 y el paquete para el SIA con la 1.0.0.

## Bloque 255 — Los manuales con la 1.0.0 y dos correcciones (27-10-2026)

**Versión 1.4.2.** Liber pidió los dos manuales ya con la versión 1.0.0 y las correcciones pendientes del bloque 254
(D338).

| Qué | Antes | Ahora |
|---|---|---|
| Manuales | Decían versión 1.4.1 | Dicen 1.0.0, en la portada y en las capturas |
| Nota de Usuarios | «Una cuenta con árboles, jornadas o cabos a su cargo, o que ya entró al sistema, no se elimina: se desactiva.» | «Una cuenta con árboles o jornadas, o que ya entró al sistema, no se elimina: se desactiva.» |
| Guía del teléfono (Claude Docs) | «Ubicar» | «Registrar ubicación del punto» y «Actualizar ubicación con mi posición» |

**Qué cambió.**
- `js/usuarios.js` e `index.html`: la nota de Usuarios. Marcas de versión, `VERSION` y la etapa de `js/config.js`, a
  1.4.2.
- `herramientas/manual_pdf.py`: `version_pedida`, `marcar_version` y la versión en `imprimir`;
  `herramientas/manual_personal.py` y `herramientas/manual_administracion.py` aceptan `--version`.
- Los dos manuales y sus capturas, generados con `--version 1.0.0`.
- `pruebas/prueba_conexion.py`: la nota de Usuarios ya no dice «a su cargo».
- `docs/DECISIONES.md` (D338), `docs/MEJORAS.md` (M564 hecha, M551 al día) y README.
- Fuera del repositorio: el documento «Teléfono listo para el GPS» y la página de la prueba en campo, a 1.4.2.

**Verificación.**
- `pruebas/prueba_conexion.py`: 126 de 126. La primera corrida se cayó en la prueba de dos cargas masivas a la vez:
  leyó la revisión del archivo antes de que terminara. La segunda pasó completa.
- `pruebas/auditoria.py`: 147 comprobaciones, 0 hallazgos.
- Los dos PDF dicen «Versión del sistema: 1.0.0» y ningún 1.4; las capturas enseñan «Versión 1.0.0».
- No se corrió la prueba completa de la aplicación: sólo cambiaron una nota y el número de versión.

**Siguiente paso.** La prueba en campo, ahora con la 1.4.2, y la auditoría antes del paquete.

## Bloque 256 — Las pruebas en verde (28-10-2026)

**Versión 1.4.3.** El bloque 1 del plan de corrección de la auditoría del 27-10-2026 (`docs/AUDITORIA-2026-10-27.md`),
con las decisiones de Liber (D339). Sube también el informe de la auditoría y su evidencia de texto.

| Qué | Antes | Ahora |
|---|---|---|
| «Generar reporte» desde la ficha abierta (A1-01) | Usaba los árboles de cuando se abrió la ficha: la calle o el folio que el envío les ponía después no llegaban al reporte | Vuelve a leer los árboles de la jornada antes de generarlo |
| La prueba completa (A1-02) | Se detenía o fallaba de vez en cuando en los tramos 8, 13, 18, 40, 42, 54, 84 y 85: esperaba tiempos fijos | Espera lo que pasa en pantalla: que la jornada quede activa, que terminen los avisos de entrada, que se pinte la lista o el aviso |
| Avisos de entrada (A1-05, decisión 19) | Las pruebas no sabían cuándo terminaba la revisión de avisos | `<html data-avisos>` dice «revisando» y, al terminar, «listos». No cambia nada en pantalla |
| GitHub (A1-03, decisión 21) | En rojo desde el bloque 252, sin aviso ni constancia | El README lleva el indicador de las pruebas y la regla de cierre: revisar la corrida del commit anterior y anotar su número aquí |
| `preparar_produccion.py` (A3-01) | En un clon de Windows con fin de renglón CRLF se caía y dejaba una copia a medias | Reconoce LF y CRLF, arma la copia en una carpeta temporal y sólo la pasa al destino si termina bien. `.gitattributes` fija LF |
| El rol del servicio en las pruebas (A1-04, en parte) | `apoyo_servidor.mjs quitar` le retiraba `srp_api` a la cuenta local aunque otra prueba lo usara | Lo presta sólo si falta y ya no lo retira. Falta una base propia para `npm test`: crearla pide la cuenta de administración de PostgreSQL |

**Qué cambió.**
- `js/jornadas.js` (`irAlReporte`), `js/jornada-activa.js` (`conAvisos`, `alLlegarLoEnviado`) y `js/app.js` (la entrada).
- `pruebas/prueba.py`: `aceptar_avisos`, `esperar_avisos` e `iniciar_jornada` esperan condiciones; los tramos 8, 13,
  18, 40, 42, 54, 84 y 85 sin esperas fijas donde fallaban; ctx102 comprueba la marca `data-avisos`.
- `pruebas/auditoria.py`: dos comprobaciones nuevas de `preparar_produccion.py` (la copia desde LF y desde CRLF es la
  misma; ante un error no se crea el destino). Fallan con la herramienta de antes y pasan con la nueva.
- `pruebas/apoyo_servidor.mjs`, `herramientas/preparar_produccion.py` y `.gitattributes` (nuevo).
- README (indicador de GitHub, la versión en la franja de arriba, regla de cierre), `VERSION`, marcas de `index.html`,
  etapa de `js/config.js`, `docs/MEJORAS.md` y `docs/DECISIONES.md` (D339, las 22 decisiones de Liber).
- `docs/AUDITORIA-2026-10-27.md` con su «Seguimiento de las correcciones», y `docs/evidencia-2026-10-27/` (228 archivos
  de texto, 2.5 MB). Las capturas y lo sensible se quedan fuera del repositorio.

**Verificación.**
- `pruebas/por_tramos.py` (la prueba completa): 1,538 de 1,540 comprobaciones, sin tramos detenidos, 55 min. Las dos
  fallas son las conocidas: el Excel de `originales/`, que compara con un archivo que no está en el repositorio, y los
  porcentajes del reporte, que esperan la decisión de Liber (R-1 de las muestras). La auditoría había dado 844
  comprobaciones, 3 fallas y 3 tramos detenidos.
- Las repeticiones: los tramos 8 y 42, tres veces sin fallas; con el equipo 4 veces más lento, el 42 falló 1 de 2 (la
  espera al guardar la fecha) y se corrigió. Una segunda corrida completa, con el equipo ocupado por otra sesión, detuvo
  los tramos 13 y 18 y falló el 40: tres esperas fijas más, corregidas. Después de la última corrección, los tramos 13 y
  42 pasan 2 de 2, una vez normal y otra con el equipo lento.
- `pruebas/prueba_conexion.py`: 126 de 126. `pruebas/auditoria.py`: 149 comprobaciones, 0 hallazgos.
- `npm test` no se corrió: el servidor no cambió.
- GitHub, la corrida del commit anterior (bloque 255, número 40566918223): en rojo, con 1,489 comprobaciones, 2 fallas
  (la calle del reporte, que corrige A1-01, y los porcentajes) y los tramos 8 y 85 detenidos (A1-02). De la de este
  bloque se espera sólo la de los porcentajes.

**Siguiente paso.** El bloque 4 (servidor y base), que no cambia pantallas. Las muestras de los bloques 2, 3 y 5
esperan la aprobación de Liber en una página aparte.

## Bloque 257 — El servidor y la base (28-10-2026)

**Versión 1.4.4.** El bloque 4 del plan de corrección de la auditoría del 27-10-2026, adelantado a los bloques 2 y 3:
no cambia pantallas y sus decisiones ya estaban tomadas (D339, D340).

| Qué | Antes | Ahora |
|---|---|---|
| «Sustituir» un árbol eliminado (E1-01) | Devolvía el árbol entero, con sus comentarios, a quien no lo alcanzaba | Rechazo por permiso, sin datos; a quien lo alcanza, el árbol al día |
| Registro de entradas y sesiones (D337) | Crecían sin fin | Se guardan un año: el servicio llama a `srp.recortar_acceso()` con la primera entrada del día |
| El correo intentado (E1-04) | Se guardaba lo escrito, aunque fuera una contraseña | Lo que no tiene forma de correo queda como «(no es un correo)» |
| Versión de la calle (F6-01) | De la tabla del paquete de calles | De la que el SIA tiene por vigente en `territorio.version_capa`; si falta, la del paquete |
| Recalcular las calles (E2-01) | Una sola sentencia: si se interrumpía, no guardaba nada | `CALL srp.recalcular_calles();`, por tandas de 2,000 confirmadas una por una |
| Ruta de búsqueda de las funciones (E1-03) | La de la sesión de quien instalaba (`"$user", public`) | Fija: `srp` y el esquema de PostGIS |
| Bitácora al corregir el punto (E2-02) | No decía la calle | «Calle: sin calle a 40 m → Calle Parroquia, a 7 m» |
| Lista de cabos mal formada (E3-03) | «Recibido, repetido», sin hacer nada | Error de datos |
| Caracteres de dirección en los textos (E3-04) | Volteaban el aviso de la compartida | El servidor los quita |
| Reglas en la base (D2-01) | La calle y los cabos de apoyo sólo dependían del servicio | La base exige su forma |
| Versión del esquema (D2-02) | 2026-10-04 desde hace tres cambios de campos | 2026-10-28, con la huella de sus campos; la auditoría avisa si cambian sin subirla |
| `coordinadores_ids` (F1-01) | Sin uso desde la 1.4, en cinco lugares | Fuera de todo |

**Qué cambió.**
- Base: `01-srp-esquema.sql` (la ruta), `03-srp-acceso.sql` (`srp.recortar_acceso` y la excepción del disparador),
  `09-srp-calles.sql` (`srp.version_calles`, el procedimiento), `10-srp-rol-y-grants.sql` (permisos y verificación) y
  `02-srp-tablas.sql`, generado otra vez.
- Esquema: `datos/esquema.json` (sin `coordinadores_ids`, la relación de los cabos de apoyo, la versión y su huella),
  `herramientas/generar_sql.py` (cinco reglas nuevas), `herramientas/generar_diccionario.py` (`--version` y la huella);
  `DICCIONARIO-DATOS.md`, `js/esquema.js` y `MAPEO-CAMPOS.md` al día.
- Servicio: `acceso.ts`, `sesiones.ts`, `cuentas.ts`, `recepcion-arboles.ts`, `recepcion-jornadas.ts` y
  `recepcion-apoyo.ts`; `deploy/srp-cuenta-inicial.mjs`.
- Aplicación, sin cambios en pantalla: `js/almacen.js` (quita el campo al abrir la base), `js/usuarios.js`,
  `js/referencias.js`, `js/configuracion.js`, `js/datos-ficticios.js` y `js/demostracion.js`.
- Pruebas: seis nuevas del servidor (`esquema`, `recepcion` y `acceso`) y las cuentas de prueba sin el campo;
  `pruebas/auditoria.py` (la huella del esquema; tres comprobaciones del campo quitado se vuelven una);
  `pruebas/prueba.py` y `pruebas/prueba_conexion.py`.
- README, `servidor/README.md`, `VERSION`, marcas de `index.html`, etapa de `js/config.js`, `docs/MEJORAS.md`,
  `docs/DECISIONES.md` (D340) y el seguimiento del informe de la auditoría.

**Verificación.**
- `npm test`: 115 de 115 (antes, 109): las seis nuevas y las de siempre, con las cuentas sin el campo quitado.
- `pruebas/prueba_conexion.py`: 126 de 126. La primera corrida se detuvo al preparar sus cuentas:
  `pruebas/apoyo_servidor.mjs` todavía las creaba con `coordinadores_ids`; se corrigió.
- `pruebas/auditoria.py`: 147 comprobaciones, 0 hallazgos (antes, 149: las tres del campo quitado se vuelven una, y
  entra la de la versión del esquema). La primera corrida encontró el campo en `MAPEO-CAMPOS.md`; se quitó.
- `pruebas/por_tramos.py` (la prueba completa): 1,539 de 1,540, sin tramos detenidos, 46 min. Sólo falló el Excel de
  `originales/`. La de los porcentajes no salió esta vez: depende de la fecha de los datos de demostración, y la
  decisión R-1 sigue pendiente.
- Recalcular las calles de los 18,359 árboles de la base local: 11 s, con un aviso cada 2,000.
- GitHub, la corrida del commit anterior (bloque 256, número 40642306243): en verde, la primera desde el bloque 252.

**Para el SIA.** Al instalar la capa de calles después del SRP, o una versión nueva: `CALL srp.recalcular_calles();`
(antes era `SELECT`), fuera de una transacción. Va en el instructivo del paquete (bloque 6).

**Siguiente paso.** Las muestras de los bloques 2, 3 y 5 esperan la aprobación de Liber; con ella, el bloque 2.

## Bloque 258 — El paquete sin secretos ni archivos de prueba, y los documentos al día (28-10-2026)

**Sin versión nueva:** no cambia la aplicación. Adelanta tres puntos del bloque 6 del plan de corrección de la auditoría
del 27-10-2026 que no tocan pantallas: la herramienta del paquete (F4-02), un resto de prueba en la base (F4-03, en
parte) y las contradicciones entre documentos (D1-02, D1-03, D1-06 y D1-07).

| Qué | Antes | Ahora |
|---|---|---|
| `herramientas/empaquetar.py` (F4-02) | Con seis archivos plantados en un paquete (un `.env` con contraseña y servidor, un respaldo de la base, una lista con columna «clave», una carpeta de editor, una captura y un archivo de prueba), armaba el ZIP con los seis | Se detiene con cada uno. Busca además variables de entorno con su valor, equipos de la red interna, cuentas `@ejemplo.local`, la lista de archivos de prueba de `preparar_produccion.py` y una aplicación con `ES_FICTICIO` en `true` |
| El identificador de la cuenta en la base (F4-03, en parte) | El comentario decía «las de arranque: u-admin-1, u-coord-1, u-cabo-1», que no es cierto en una instalación | UUID v4, también la primera cuenta; sólo la versión de prueba usa `u-admin-1`. Lo demás de F4-03 (`CUENTAS_POR_ROL` en `js/app.js`) va con M563 |
| `docs/FASE2-Y-TRASPASO.md` (D1-02, D1-06) | Las filas 14 y 18 hablaban de la cuadrilla y los coordinadores de cada cabo; la carga, de 6.6 MB y 1.7 MB | La regla de la institución (D333); 7.27 MB y 1.97 MB, con el presupuesto de 2 MB (D339) |
| `docs/PLAN-TRASPASO-SIA.md` (D1-03) | «Siguiente paso»: entregar la 1.1 con la etiqueta `entrega-2026-10-22` | Terminar el plan de corrección y entregar la 1.0.0, la primera que se instala (D337) |
| `docs/ALINEACION-SIA.md` (D1-07) | La pregunta 1, quién opera las cuentas, seguía abierta | Resuelta con D337 |

**Qué cambió.** `herramientas/empaquetar.py`; `pruebas/auditoria.py` (dos comprobaciones: un paquete limpio se arma, y
con cada uno de los seis archivos plantados no); `datos/esquema.json`, con `DICCIONARIO-DATOS.md` y `02-srp-tablas.sql`
generados otra vez; los tres documentos.

**Verificación.**
- Los seis archivos plantados, con la herramienta anterior: el ZIP se armó las seis veces. Con la nueva: se detiene las
  seis.
- La entrega anterior (1.1), copiada y empaquetada con la herramienta nueva: se arma igual, con los dos avisos que ya
  estaban revisados. La primera versión del patrón de la red interna se detenía con «doc.internal», una propiedad de la
  biblioteca de PDF; ahora sólo busca nombres de equipo en direcciones, correos y asignaciones.
- `pruebas/auditoria.py`: 149 comprobaciones, 0 hallazgos. `npm test`: 115 de 115.
- No se corrieron la prueba completa ni la de conexión: la aplicación y el servidor no cambiaron.
- GitHub, la corrida del bloque 257 (número 40648783369): seguía en curso al subir este bloque; se anota en el siguiente.

**Pendiente del bloque 6.** M563 (que la copia para el SIA no lleve ni escondidos los bloques de prueba de `index.html`)
pide sacar del arranque de `js/app.js` y `js/envio.js` lo que sólo usa la versión de prueba: se deja para hacerlo con
Liber, junto con el guion de vaciado, el instructivo y la renumeración a 1.0.0. La herramienta del paquete de la skill
`proyecto-sia` es otra copia y no cambió.

## Bloque 259 — La copia para el SIA sin nada de prueba (28-10-2026)

**Versión 1.4.5.** M563, el pedido de Liber del 26-10-2026, y lo que quedaba de F4-03 (auditoría del 27-10-2026): la
copia que se instala en el SIA ya no lleva, ni escondidos, los bloques de la versión de prueba. No cambia nada en
pantalla, ni en la versión de prueba ni en la real.

| Qué | Antes | Ahora |
|---|---|---|
| La copia para el SIA | Quitaba los archivos de prueba, pero `index.html` conservaba, ocultos, la franja de datos ficticios, «Entrar como usuario de prueba», «Simular sin señal», «Datos de prueba», «Cambiar usuario» y el espejo de campos; `js/app.js` y la hoja de estilos decían «Datos de prueba» | `preparar_produccion.py` quita los seis bloques marcados «Sólo con datos de prueba» y se detiene si algún archivo de la copia dice todavía una de esas frases |
| El arranque (`js/app.js`) | Conectaba los botones de prueba aunque no se usaran | Lo de la versión de prueba (la entrada con una cuenta de ejemplo, «Datos de prueba», «Restablecer», «Cambiar usuario», la franja y las cuentas por rol) pasa a `js/herramientas-prueba.js`, que la copia no lleva; el arranque lo llama sólo si existe |

**Qué cambió.**
- `js/herramientas-prueba.js` (nuevo), `js/app.js` y `js/demostracion.js` (cierra la ventana con el archivo nuevo).
- `index.html`: las marcas de los seis bloques y el `<script>` del archivo nuevo, con los otros dos de la versión de
  prueba. `css/estilos.css`: un comentario sin la frase.
- `herramientas/preparar_produccion.py`: quita los bloques marcados y el archivo nuevo, y revisa las frases.
- `pruebas/prueba_conexion.py`: con `--app`, comprueba que la copia no trae esos bloques ni sus frases, ni carga las
  herramientas de prueba.
- README, `docs/FASE2-Y-TRASPASO.md`, `docs/MEJORAS.md` (M563 hecha), `VERSION`, marcas de `index.html` y etapa de
  `js/config.js`.

**Verificación.**
- `pruebas/prueba_conexion.py --app` sobre la copia: 129 de 129. La primera corrida se cayó por un error de la prueba
  nueva (llamé `b` a una lista y ese nombre era el del navegador); se corrigió.
- La entrega anterior (1.1) traía las seis frases en `index.html`, y «Datos de prueba» también en `js/app.js` y en la
  hoja de estilos: las comprobaciones nuevas habrían fallado con ella. La copia nueva no trae ninguna.
- `pruebas/prueba_conexion.py`: 126 de 126. `pruebas/auditoria.py`: 149 comprobaciones, 0 hallazgos.
- `pruebas/por_tramos.py` (la prueba completa): 1,539 de 1,540, sin tramos detenidos, 47 min; sólo falló el Excel de
  `originales/`.
- GitHub: la corrida del bloque 257 (40648783369) se canceló al subir el 258, que la reemplaza; la del 258
  (40650447843), en verde.

## Bloque 260 — El empaquetador revisa el instructivo (28-10-2026)

**Sin versión nueva:** no cambia la aplicación. La parte automática de F4-01 (auditoría del 27-10-2026): el
instructivo de la entrega 1.1 mandaba verificar en un guion que ya no existe y no decía nada de la capa de calles.

| Qué | Antes | Ahora |
|---|---|---|
| `herramientas/empaquetar.py`, con la base en el paquete | No revisaba el instructivo contra los guiones | Se detiene si `instalar.sql` no corre todos los guiones de `db/srp/`, si el LEEME nombra uno que no está, si no nombra el de la verificación de la cuenta del servicio, o si, con la calle, no dice `territorio.calles` y `recalcular_calles` |

**Qué cambió.** `herramientas/empaquetar.py` y `pruebas/auditoria.py` (un instructivo bien escrito arma el paquete;
uno que nombra `09-srp-rol-y-grants.sql` o que no dice cómo recalcular la calle, no).

**El instructivo de la 1.0.0.** Un borrador fuera del repositorio, en la carpeta local del paquete
(`servidor/local/borradores/`), con los 17 puntos de F4-01. Lo que todavía no existe o espera respuesta va marcado
«[POR LLENAR]» o «[POR CONFIRMAR]»: el guion de vaciado, las cuentas iniciales, las cifras de la verificación y la
confirmación del SIA de que no tiene nada instalado. Se termina en el bloque 6.

**Verificación.**
- La entrega anterior (1.1), copiada y empaquetada: se arma igual. Con su instructivo y los guiones de hoy, que es lo
  que encontró la auditoría, se detiene con tres motivos: `instalar.sql` y la carpeta no coinciden, no nombra
  `10-srp-rol-y-grants.sql` y no dice nada de la calle.
- El borrador de la 1.0.0 pasa la revisión.
- `pruebas/auditoria.py`: 150 comprobaciones, 0 hallazgos.
- No se corrieron la prueba completa ni la de conexión: la aplicación y el servidor no cambiaron.
- GitHub: la corrida del bloque 259 (40657880345), en verde. La página publicada sirve la 1.4.5.

## Bloque 261 — La jornada compartida: las reglas (28-10-2026)

**Versión 1.4.6.** La primera parte del bloque 2 del plan de corrección de la auditoría del 27-10-2026, con las
decisiones de Liber (D339) y las muestras aprobadas (D342): las reglas de la jornada compartida, en el servidor y en
la aplicación a la par.

| Qué | Antes | Ahora |
|---|---|---|
| El cabo de apoyo al que quitan o que termina (B6-01) | Lo que capturó sin señal antes de salir se rechazaba al llegar | Se recibe: cuenta la hora en que lo capturó, no la de llegada |
| Reenvíos de «Cabos de apoyo» y de «Terminar mi parte» (E3-01, decisión 7 a) | Uno que llegaba dos veces volvía a poner al cabo que ya terminó, o terminaba al que la Coordinación volvió a marcar | Cada cambio lleva el `desde` que conocía el teléfono y el servidor lo aplica sólo si sigue igual |
| «Terminar mi parte» después del cierre (E3-02) | El cabo se quedaba vigente en una jornada cerrada | Se acepta: queda terminado |
| El relevo en una compartida (E1-02, decisión 8 a) | Otra Coordinación podía hacerlo, y un cabo de apoyo terminaba con permisos de titular | No hay relevo en una compartida, y quien fue cabo de apoyo nunca edita, cierra ni elimina la jornada. La ficha dice por qué no aparece «Relevo de cabo» (P-21) |
| Eliminar una compartida (B6-03, decisión 3 a) | Se podía con cabos trabajando, y sus árboles se quedaban sin jornada | No mientras haya cabos de apoyo vigentes: la ficha lo dice en lugar del botón (P-4) y el servidor responde con quiénes faltan |
| Mover árboles de una compartida (decisión 9 b) | El cabo de apoyo sacaba sus árboles y la Coordinación los perdía de su reporte | Sólo la Coordinación: el cabo ya no ve «Mover a otra jornada», y la ficha lo dice (P-22) |
| Quitar a un cabo de apoyo (P-3) | Se desmarcaba y «Guardar» lo quitaba sin preguntar | «¿Quitar a … de «…»?», con lo que pasa con sus árboles |

**Qué cambió.**
- Servidor: `permisos.ts` (la regla de quien fue de apoyo, el relevo, eliminar y terminar), `recepcion-jornadas.ts`
  (el `desde` de compartir y de terminar, y el rechazo `CON_APOYOS`) y `recepcion-arboles.ts` (lo capturado antes de
  salir, y `COMPARTIDA` al mover).
- Aplicación: `js/permisos.js` (las mismas reglas), `js/cola.js` (el `desde` en lo que se envía), `js/jornadas.js`
  (la nota de la ficha, «Mover» y la confirmación de quitar) e `index.html` (la nota).
- `servidor/pruebas/recepcion.test.js`: dos pruebas nuevas.
- `VERSION`, marcas de `index.html`, etapa de `js/config.js`, README, `docs/MEJORAS.md`, `docs/DECISIONES.md` (D341 y
  D342) y el seguimiento del informe.

**Verificación.**
- `npm test`: 117 de 117 (antes, 115). Las dos pruebas nuevas cubren lo capturado antes de salir, los reenvíos en los
  dos sentidos con un solo «Agrega» en la bitácora, terminar después del cierre, el relevo, mover y eliminar. La que
  compara los permisos del servidor y de la aplicación, acción por acción, sigue igual en los dos lados con las reglas
  nuevas.
- `pruebas/prueba_conexion.py`: 126 de 126. `pruebas/auditoria.py`: 150 comprobaciones, 0 hallazgos.
- `pruebas/por_tramos.py` (la prueba completa): 1,539 de 1,540, sin tramos detenidos, 46 min; sólo falló el Excel de
  `originales/`.
- Las pruebas de la aplicación para lo que se ve (la nota de la ficha, la confirmación de quitar, «Mover») entran con la
  segunda parte, en una sección nueva (ctx103).
- GitHub: la corrida del bloque 260 (40661981242), en verde.

**Siguiente paso.** La segunda parte del bloque 2: lo que pasa en el teléfono del cabo de apoyo.

## Bloque 262 — La jornada compartida: lo que pasa en el teléfono (28-10-2026)

**Versión 1.4.7.** La segunda parte del bloque 2 del plan de corrección de la auditoría del 27-10-2026, con las
muestras aprobadas (D342). Con ella el bloque 2 queda completo.

| Qué | Antes | Ahora |
|---|---|---|
| La compartida, y la recibida en relevo, al abrir sin señal (B6-02, decisión 2 a) | Desaparecía de Nuevo registro: no se guardaba en el teléfono | Se guarda mientras se registra en ella (sólo la jornada, sin los árboles de otros) y se suelta al cerrarse, al dejar de registrar en ella o al cerrar sesión |
| Lo capturado para una jornada que la Coordinación ya cerró (B6-01, decisión 1 c) | Se rechazaba para siempre; la única salida era eliminarlo | Espera en el teléfono, sin pasar a «Revisar», y llega solo cuando la reabren. Nuevo registro lo dice: «La Coordinación cerró «…». Sus N árboles se enviarán cuando la reabra. Avísele.» (P-1) |
| El cabo al que quitaron, o cuya jornada se cerró, con señal (B6-04) | La jornada seguía activa y cada árbol nuevo salía rechazado sin explicación | Al enviar, la jornada se trae al día y sale de Nuevo registro, con un aviso que dice por qué y desde qué hora (P-7). Lo capturado después de salir va a «Revisar», con «Pasar a otra jornada» y «Eliminar» |
| El aviso al cerrar (C5-01) | Con puntos por revisar se perdía la advertencia de los cabos de apoyo | Dice las dos cosas (P-2) |
| Las listas al entrar (B5-01, B5-02) | Una respuesta vacía las borraba sin aviso; una dañada decía «Falta corregir 1 dato · listas[t].forEach is not a function» | Se conservan las que había, con su aviso (P-20); sin listas de antes no se entra y se dice que el servidor respondió algo que no se entiende (P-17) |
| La calle de lo recibido sin señal (B6-05, sólo versión de prueba) | Se quedaba sin calle hasta otro envío | La recibe al volver la red y al entrar |

**Qué cambió.**
- Servidor: `recepcion-arboles.ts` responde `JORNADA_CERRADA` (lo que se recibiría con la jornada abierta) y
  `FUERA_DE_LA_JORNADA` (lo capturado después de salir, con la hora y el motivo); `recepcion-apoyo.ts`, sus campos.
- Aplicación: `js/cola.js` (lo que espera, los dos rechazos y soltar la jornada ajena), `js/remoto.js` (guardar la
  jornada donde se registra sin ser titular, y las listas), `js/jornada-activa.js` (el aviso de lo que espera, salir
  de la compartida y la nota del cierre), `js/envio.js`, `js/rechazos.js`, `js/jornadas.js`, `js/sesion.js`,
  `js/app.js`, `js/calles.js` y `js/conexion.js`; `index.html` (el aviso de lo que espera).
- Pruebas: `servidor/pruebas/recepcion.test.js` (los dos rechazos nuevos), `servidor/pruebas/acceso.test.js` (una
  espera que fallaba 1 de 4 veces), `pruebas/prueba.py` (sección ctx103) y `pruebas/prueba_conexion.py` (la
  compartida en campo y las listas).
- `VERSION`, marcas de `index.html`, etapa de `js/config.js`, README, `docs/MEJORAS.md` y el seguimiento del informe.

**Verificación.**
- `npm test`: 117 de 117. La primera corrida falló en dos: la de «cerrar y reabrir» esperaba el rechazo por permiso de
  antes (ahora el árbol espera a que reabran, como se decidió) y una de la Administración global con dos cambios al
  mismo tiempo, que falló 1 de 4 veces: la que llega segunda puede recibir «sin permiso» en lugar de la explicación,
  porque la primera ya le quitó el perfil; siempre quedó una Administración. Se ajustaron las dos.
- `pruebas/prueba_conexion.py`: 132 de 132, con 6 comprobaciones nuevas: la compartida guardada en el teléfono y
  activa al abrir sin señal; los 2 árboles capturados sin señal que esperan con su aviso, sin «Revisar», cuando la
  Coordinación quita al cabo y cierra; los mismos 2 que llegan al reabrir; las listas vacías que se conservan; y la
  entrada con listas dañadas.
- `pruebas/auditoria.py`: 150 comprobaciones, 0 hallazgos.
- `pruebas/por_tramos.py` (la prueba completa, ahora de 86 tramos): 1,545 de 1,548, 47 min. Además del Excel de
  `originales/`, fallaron dos comprobaciones de la prueba: la de ctx101 buscaba la nota de cierre de antes, y la nueva
  de ctx103 esperaba la nota del relevo en la Administración global, que no hace relevos (la ve otra Coordinación de la
  misma institución). Corregidas, los dos tramos pasan 3 de 3, una vez con el equipo 4 veces más lento.
- GitHub: la corrida del bloque 261 (40671156804), en verde.

**Siguiente paso.** El bloque 3, las cifras: el «% del total» por calle con un decimal (P-23 B), los cabos que
trabajaron, las calles en dos redes, la cita de la capa y los porcentajes del reporte (R-1 A).

## Bloque 263 — Las cifras de Supervisión y de los informes (28-10-2026)

**Versión 1.4.8.** El bloque 3 del plan de corrección de la auditoría del 27-10-2026, con las decisiones 4 a y 5 a
(D339) y las muestras aprobadas (D342): P-15, P-16, P-23 B, P-24, P-25 y R-1 A. Lo que se decidió al programarlo va en
D344.

| Qué | Antes | Ahora |
|---|---|---|
| El «% del total» de cada calle (B2-01, P-23 B) | Inflado: con la demostración, una calle con 84 de 21,874 árboles decía «1 %», igual que una con 3; las 3,790 calles, distintas de su porcentaje real | Con un decimal, redondeado por sí solo: «0.4 %»; lo que no llega, «menos de 0.1 %». La tabla de las redes, igual |
| «Cabos que trabajaron» con «Compartidas» (B2-02, decisión 4 a, P-24) | «0 de 20»: contaba a los titulares, y en una compartida la titular es la Coordinación. 17 cabos con árboles salían «sin jornadas» | «17 de 20»: los cabos que registraron árboles. Las jornadas de cada cabo son aquellas donde registró, como titular, relevo o apoyo |
| Mi avance del cabo de apoyo (B2-02, P-24) | Mezclaba sus árboles con los de toda la jornada sin decirlo | «árboles suyos» y «sus jornadas, con todos los que registraron: 488 de 486 previstos». Igual en el informe PDF |
| Una calle con tramos en dos redes (B2-03, decisión 5 a, P-16) | Iba entera a la red de su primer árbol: las listas no sumaban su renglón (carreteras, 10 contra 130) | Va en las dos listas, cada una con sus árboles; cada lista suma lo que dice su red |
| La cita de la capa de calles (D3-01, P-15) | Abreviada, sin «(INEGI, SICT, IMT)», el Portal de Datos Abiertos ni lo que hizo SEDEMA | La del índice de la capa, completa, en Supervisión y en el informe |
| La columna «Cabo» del reporte de una compartida (C3-02, P-25) | Cada nombre se partía en dos o tres renglones | Un nombre por renglón: «Cabo» más ancha y «Calle» un poco menos |
| Los porcentajes del reporte de jornada (R-1 A) | Enteros que no sumaban 100: con 21 árboles, «4 %» cada especie de 1 y la columna en 92 % | Con un decimal: 19.0 % y 4.8 %; si la columna no da 100 justo, la nota «Cada porcentaje está redondeado a un decimal; la suma puede diferir de 100 en unas décimas». Es la comprobación que, según la fecha, dejaba a GitHub en rojo |

**Qué cambió.**
- `js/indicadores.js`: la llave de la calle lleva su red; «cabos que trabajaron» y las jornadas de cada cabo, por sus
  árboles; la marca de cuando lo previsto incluye árboles de otros; y el porcentaje con un decimal (`pct1`,
  `textoPct1`).
- `js/supervision.js` y `js/informes.js`: las calles y las redes con un decimal; los textos de Mi avance y del informe.
- `js/calles.js`: `CITA`, la del índice de la capa, en el pie.
- `js/reportes.js`: los totales por especie con un decimal y su nota, partida en renglones en el PDF; la columna
  «Cabo».
- Pruebas: `pruebas/prueba.py`, sección ctx104 nueva (15 comprobaciones) y la de los totales del reporte;
  `pruebas/auditoria.py`, la cita igual a la del índice.
- `VERSION`, marcas de `index.html`, etapa de `js/config.js`, README (la cita y las cifras por calle),
  `docs/MEJORAS.md`, `docs/DECISIONES.md` (D344) y el seguimiento del informe.

**Verificación.**
- `pruebas/por_tramos.py` (la prueba completa, ahora de 87 tramos): 1,562 de 1,563, 47 min. La única falla es la
  conocida del Excel de `originales/`. El tramo nuevo (ctx104), 15 de 15.
- Antes y después: las pruebas nuevas, corridas contra la 1.4.7, se detienen porque usan funciones que no existían.
  Una sonda aparte midió lo mismo en las dos versiones con la demostración (21,874 árboles ese día): la calle con 84
  árboles, «1 %» antes y «0.4 %» ahora; carreteras, su lista 10 contra 130 antes e iguales ahora; con «Compartidas»,
  «0 de 20» antes y «17 de 20» ahora; la cita completa, no antes y sí ahora; el reporte de 21 árboles, 92 % antes y
  100.4 % con la nota ahora.
- En lugar del recálculo en SQL de la auditoría (`r1/b2/`, que necesita su entorno en modo real), un recuento
  independiente de lo guardado: árboles por red y por calle, y cabos con árboles, en «Todo», «Compartidas» y «No
  compartidas». 0 diferencias con Supervisión en 3,813, 163 y 3,705 calles; cabos 20, 17 y 20.
- El PDF, revisado a la vista: la columna «Cabo» y los totales por especie. Ahí se vio que la nota del redondeo, más
  larga, se salía del margen; ya va partida en renglones.
- `pruebas/prueba_conexion.py`: 132 de 132.
- `pruebas/auditoria.py`: 151 comprobaciones (una nueva: la cita), 0 hallazgos.
- `npm test` no se corrió: el servidor no cambió.
- GitHub: la corrida del bloque 262 (40679948558), en verde.

**Siguiente paso.** El bloque 5, la pantalla y los textos (P-8 a P-14, P-18, P-19 y P-26), en dos partes.

## Bloque 264 — La pantalla y los textos (28-10-2026)

**Versión 1.4.9.** El bloque 5 del plan de corrección de la auditoría del 27-10-2026, con la decisión 6 a (D339) y las
muestras aprobadas (D342): P-8 a P-14, P-18, P-19 y P-26. El aviso de entrada del cabo de apoyo (A1-05) ya se resolvió
en el bloque 256 con la decisión 19 b.

| Qué | Antes | Ahora |
|---|---|---|
| La franja de la Coordinación en una compartida (C1-01, P-8) | «· compartida» escondido en el detalle, que en el teléfono va plegado | «Compartida · 2 cabos registrando, 1 terminó», a la vista también en el teléfono; al tocarlo se abre «Cabos de apoyo» |
| La ventana «Cabos de apoyo» (C3-01, P-9) | Seis pasos de instrucciones a la vista y «Guardar» al final, a más de una pantalla en el teléfono; sin buscador | «Guardar» fijo al pie; las instrucciones plegadas en «Cómo funciona una jornada compartida», abiertas sólo la primera vez; con más de 10 cabos, «Buscar cabo»; cada cabo dice cuántos árboles lleva y si hoy tiene otra jornada abierta |
| Un cabo marcado (C6-01, P-14) | Renglón azul relleno, igual que el botón «Guardar» | Fondo azul claro, borde azul de 2 px y palomita |
| El siguiente paso de una compartida (C5-03, P-10) | «Siguiente: registrar los árboles que faltan (lo hace el cabo) (9 de 60).» | «Siguiente: registrar los árboles que faltan (9 de 60); los registran la Coordinación y sus cabos de apoyo.» |
| «Terminar mi parte» (C2-01, P-13) | «La jornada sale de su lista y ya no registra en ella.» | «Ya no podrá registrar en ella; la seguirá viendo en Jornadas.» |
| La calle en el detalle (C1-02, P-11) | «Calle secundaria · Alcaldía Xochimilco», que se leía como la alcaldía del árbol | «Calle secundaria · la atiende la Alcaldía Xochimilco» (y «el Gobierno de CDMX», «las Alcaldías…») |
| El GPS mientras afina (C2-02, P-12) | «Afinando la lectura del GPS, hasta 30 s.» y, al terminar con precisión baja, «Espere unos segundos…» | «Afinando la lectura del GPS (faltan 24 s).», con la cuenta a la vista (el lector de pantalla oye «hasta 30 s» una vez); al terminar con precisión baja, «El GPS no mejoró en 30 s. Vaya a un lugar abierto y toque «Actualizar ubicación», o arrastre el punto hasta el árbol.» |
| El círculo de precisión (A6-01, P-19) | Trazo de 1.5 px, que casi no se distingue sobre el mapa de calles | Trazo de 2.5 px sobre un halo blanco de 1 px |
| El nombre de cada perfil (C5-02, decisión 6 a, P-18) | «Coordinador», «(coordinación)» y «Coordinación»; «Directivo» y «Dirección» | «Coordinación» y «Dirección» en todo: el menú, Usuarios, el historial, los filtros y los PDF |
| «Revise antes de guardar» (C5-04, P-26) | Terminaba con el folio y el nombre del propio cabo, que el detalle ya no enseña | Sin folio ni «Cabo», igual que el detalle |

**Qué cambió.**
- `js/jornada-activa.js` (la línea de la compartida en la franja y el texto de «Terminar mi parte»), `js/jornadas.js`
  (la ventana «Cabos de apoyo», su buscador y el siguiente paso), `index.html` (la ventana), `css/estilos.css` (el
  cabo marcado, las instrucciones plegadas y la línea de la franja) y `js/config.js` (la marca de instrucciones vistas).
- `js/calles.js` («la atiende…»), `js/mapa.js` (la cuenta del GPS, su mensaje al terminar y el círculo con halo).
- `js/permisos.js` y `servidor/src/modulos/srp/permisos.ts` (las etiquetas de los perfiles, iguales en los dos lados) y
  `js/util.js` («(Coordinación)» en las listas).
- `js/formulario.js` (la ficha sin folio ni «Cabo») y `js/folio.js` (sin el folio previsto ni la «celda incierta»,
  que sólo usaba esa ficha). `datos/esquema.json`, `DICCIONARIO-DATOS.md`, `MAPEO-CAMPOS.md`, `js/esquema.js`,
  `servidor/db/srp/02-srp-tablas.sql` y el README: `uga_borde_m` ya no se muestra; la celda la decide el servidor.
- Pruebas: `pruebas/prueba.py`, sección ctx105 nueva (9 comprobaciones), y las del GPS, el círculo, la ficha, la calle,
  los perfiles y las instrucciones; `pruebas/auditoria.py`, un solo nombre por perfil. Además, dos pruebas que dependían
  del tiempo: ctx102 esperaba tiempos fijos (con el equipo lento fallaba) y ahora espera a que se cumpla cada cosa; y
  `servidor/pruebas/recepcion.test.js` capturaba los árboles «de después» en el mismo instante en que quitaban al cabo
  (al milisegundo cuenta como «antes»), y ahora les pone una hora dos segundos posterior.
- `VERSION`, marcas de `index.html`, etapa de `js/config.js`, README, `docs/MEJORAS.md` y el seguimiento del informe.
- Los manuales se regeneran con la 1.0.0 (bloque 6): todavía dicen «Coordinador» y muestran el folio en la ficha.

**Verificación.**
- `pruebas/por_tramos.py` (la prueba completa, ahora de 88 tramos): 1,552 de 1,554 y un tramo detenido, en 89 min.
  - La falla conocida del Excel de `originales/`.
  - ctx100 esperaba el texto anterior de la calle («· Alcaldía Benito Juárez»); corregida, 12 de 12.
  - ctx102 se detuvo por tiempo una vez. Repetido 3 de 3 sin fallas; con el equipo 4 veces más lento fallaba en sus
    esperas fijas, que ahora esperan a que se cumpla cada cosa: 20 de 20 también así.
  - El tramo nuevo (ctx105), 9 de 9.
- A la vista, en un teléfono de 390 px: la franja con «Compartida · 2 cabos registrando», la ventana con los árboles de
  cada cabo y «tiene otra jornada abierta», el cabo marcado y «Guardar» fijo al pie; las instrucciones, abiertas la
  primera vez y plegadas la segunda.
- `npm test`: 117 de 117. La primera corrida dio 116: la prueba del cabo al que quitaron capturaba su árbol en el mismo
  milisegundo; corregida, como se dice arriba.
- `pruebas/prueba_conexion.py`: 132 de 132.
- `pruebas/auditoria.py`: 152 comprobaciones (una nueva: un solo nombre por perfil), 0 hallazgos.
- GitHub: la corrida del bloque 263 (40732554940), en verde.

**Siguiente paso.** El bloque 6, el paquete 1.0.0 para el SIA: el guion de vaciado con el aviso del teléfono, el
instructivo, los manuales y el ensayo de instalación.

## Bloque 265 — El vaciado tras la prueba en campo y lo que respondió el SIA (28-10-2026)

**Versión 1.4.10.** La primera parte del bloque 6 del plan de corrección (el paquete 1.0.0): el guion de vaciado que
pidió D337 con lo que decidió Liber en D341, y los ajustes por las respuestas del SIA del mismo día. Lo programado va
en D345.

| Qué | Antes | Ahora |
|---|---|---|
| Dejar el servidor en blanco después de la prueba en campo | No había cómo: reinstalar desde cero o borrar a mano | `servidor/db/srp/vaciar-tras-prueba.sql`, con la palabra `VACIAR-SRP`: borra lo de la prueba y conserva cuentas, catálogos, parámetros y el registro de entradas; los folios vuelven a empezar en 1 |
| Los teléfonos después del vaciado | Habrían reenviado lo de la prueba al servidor limpio | El sello de los datos (`srp.sello`) cambia al vaciar; el teléfono lo manda con lo que envía, y si es más viejo que el del servidor el servicio no lo acepta. El teléfono borra lo que guardaba y dice «El servidor se vació después de la prueba: se borró lo que guardaba este teléfono.» |
| La ruta de la API | `/api/srp` | El navegador la ve en `/srp/api`, dentro de la de la aplicación, como pidió el SIA; por dentro sigue montada en `/api/srp`, como los demás módulos, y el servidor web traduce una en otra (como Categorías). La cookie, acotada a `/srp/api` |
| Las cabeceras de seguridad | El fragmento no ponía ninguna, para no perder las globales del sitio | `srp-cabeceras.conf`, incluido en cada una de las 7 ubicaciones: las globales repetidas y la política de seguridad de contenido de `index.html` más `frame-ancestors`; sin HSTS. Las pruebas corren con ellas |
| Restaurar un respaldo de antes del vaciado | Con un sello cualquiera, los teléfonos habrían borrado datos reales sin enviar | El sello empieza con la fecha y la hora: el teléfono sólo borra si el del servidor es más nuevo, y el servicio sólo rechaza uno más viejo. La constancia del vaciado queda en `srp.sello.nota` |
| El peso de cada envío del teléfono | Hasta 100 operaciones, sin tope de peso: cada árbol pesa unos 1,126 bytes, así que 100 pasaban de los 100 KB que acepta el backend | Hasta 80 KB de JSON por envío; lo que no cabe va en el siguiente |
| La prueba en campo en el instructivo | «Por llenar» | La frase que pidió Liber para el SIA («El SRP no usa bandera…»), el comando, qué borra y qué conserva, y los pasos del día del cambio; el respaldo de las fotografías y una restauración de prueba, como requisitos antes de operar |

**Qué cambió.**
- Base: `01-srp-esquema.sql` (la tabla del sello con su constancia y `srp.sello_nuevo()`), `10-srp-rol-y-grants.sql`
  (la cuenta del servicio sólo lee el sello) y el guion nuevo `vaciar-tras-prueba.sql`.
- Servicio: `src/modulos/srp/sello.ts` (nuevo), `acceso.ts` (el sello al entrar y al confirmar), `rutas.ts`, `config.ts`
  (la ruta pública `/srp/api` y el montaje `/api/srp`), `iniciar.ts` e `independiente.ts`; `bd.js` corre el guion como
  psql, para las pruebas.
- Aplicación: `js/servidor.js` (la cabecera del sello y el rechazo `SELLO_DISTINTO`), `js/sesion.js` (anotar el sello y
  borrar lo de la prueba), `js/almacen.js`, `js/app.js`, `js/cola.js` (el tope de 80 KB) y `js/config.js` (la ruta).
- Servidor web: `servidor/servidor-web/srp.conf`, con la ubicación de la API (`/srp/api/` a `/api/srp/`) y la de la
  entrada, y `srp-cabeceras.conf` (nuevo), incluido en cada ubicación.
- Pruebas: `servidor/pruebas/vaciado.test.js` (nuevo: sin confirmación no toca nada, la cuenta del servicio no lo
  puede correr, y con ella borra y conserva lo debido), `acceso.test.js` (el sello y la cookie en `/srp/api`),
  `esquema.test.js`; `pruebas/prueba_conexion.py` (el teléfono que envía con el sello de antes, quien entra después del
  vaciado, y el tope de peso), `pruebas/apoyo_servidor.mjs`, `pruebas/servir.py` (traduce la ruta como el servidor
  web, deja pasar la cabecera del sello y manda las cabeceras de seguridad del archivo que se entrega) y
  `pruebas/auditoria.py` (la política del servidor web, la de `index.html` en cada ubicación).
- Documentos: el README del servidor, el README, `docs/FASE2-Y-TRASPASO.md`, `docs/PLAN-TRASPASO-SIA.md`,
  `docs/ALINEACION-SIA.md` (las preguntas que ya respondió el SIA) y `docs/DECISIONES.md` (D345). El instructivo del
  paquete, que no se sube, con todo lo anterior y las respuestas del SIA.
- `VERSION`, marcas de `index.html`, etapa de `js/config.js`, README y `docs/MEJORAS.md`.

**Verificación.**
- `pruebas/por_tramos.py` (la prueba completa, 88 tramos): 1,573 de 1,574, 52 min. La única falla es la conocida del
  Excel de `originales/`. En la corrida anterior falló además ctx102: la demostración de ese día (29-10) no traía un
  cabo de apoyo al que quitaran de una compartida; ahora siempre trae uno, y la comprobación pasó, 20 de 20. En esa
  misma corrida el tramo 43 se detuvo porque el equipo se suspendió; repetido, 12 de 12.
- Antes: con la 1.4.9, cada árbol pesaba unos 1,126 bytes en el envío, así que uno de 100 pasaba de los 100 KB.
  Ahora tres árboles con un tope de prueba de 1,500 bytes salen en 3 envíos y llegan todos.
- `npm test`: 121 de 121 (13 + 8 + 97 + 3). Las 3 de `vaciado.test.js` son nuevas, y la del sello en
  `acceso.test.js`: el formato, el 409 con el sello de antes, que un sello más nuevo se acepte (el respaldo restaurado),
  y la cookie en `/srp/api`. Al vaciar, los dos disparadores de inmutabilidad quedan encendidos (revisado en
  `pg_trigger`) y la bitácora sigue rechazando un `TRUNCATE`.
- `pruebas/prueba_conexion.py`: 138 de 138. Seis nuevas: el sello al entrar, el tope de peso, el teléfono que envía con
  el sello de antes (borra, sigue dentro y lo dice), lo pendiente que no llega al servidor limpio, quien entra después
  del vaciado con algo guardado, y sin errores en la página. Todas a través de `pruebas/servir.py`, que ya traduce la
  ruta y manda las cabeceras de seguridad.
- `pruebas/auditoria.py`: 153 comprobaciones (una nueva: las cabeceras del servidor web), 0 hallazgos.
- GitHub: la corrida del bloque 264 (40756370092), en verde.

**Siguiente paso.** La segunda parte del bloque 6: pasar todo a la 1.0.0, rehacer los manuales, armar el paquete y el
ensayo de instalación.

## Bloque 266 — La versión 1.0.0 y el paquete para el SIA (29-10-2026)

**Versión 1.0.0.** La segunda parte del bloque 6 del plan de corrección de la auditoría del 27-10-2026: la numeración
de la primera instalación (D337), los manuales, el paquete armado sobre el `sia-backend` vigente y su ensayo de
instalación. Lo programado va en D346.

| Qué | Antes | Ahora |
|---|---|---|
| La versión | 1.4.10 | 1.0.0, la primera que se instala (D337): la franja, `VERSION`, las marcas y la instalación en la base |
| Cómo instala el SIA la base | `instalar.sql`, con `\ir`: por la entrada estándar, como el SIA aplica el SQL de cada módulo, no encuentra los archivos | `srp-instalar-por-stdin.sql`, con los mismos guiones ya juntos; lo arma un programa y `auditoria.py` y el empaquetador revisan que corresponda |
| Un envío roto o de más de 100 KB, en el SIA | El backend del SIA lee el JSON antes del módulo: respondía la página de error de Express, en HTML | `{ codigo, mensaje }`, como Categorías: el manejador de errores del SRP va también detrás del módulo |
| El vaciado sin la palabra de confirmación | No tocaba nada, pero salía como si hubiera terminado bien | Sale con error: «No se vació nada: falta -v confirmar=VACIAR-SRP» |
| Los manuales | Decían 1.0.0, pero «Coordinador», el folio en la ficha y 16 diferencias con la aplicación (D1-08 a D1-23); los PDF sin idioma ni marcadores (B3-01) | Al día con la aplicación, con «Coordinación» y «Dirección»; 37 y 24 páginas, con idioma, estructura y un marcador por sección |
| Las dependencias del servicio local | Un aviso alto (`body-parser`) y uno moderado (`qs`) | Actualizadas, sin avisos en lo que corre (decisión 15) |
| Dos Administraciones que se editan una a la otra al mismo tiempo | La base abortaba una por bloqueo mutuo: error 500 | Las dos terminan; a la segunda se le dice por qué no (`FOR NO KEY UPDATE`) |
| El mensaje del GPS cuando no mejora | «… toque «Actualizar ubicación»…», y el botón dice otra cosa | «… toque «Actualizar ubicación con mi posición»…», como el botón |
| «Revertir» en el instructivo | Restaurar el respaldo de toda la base, que es compartida con los demás módulos | Quitar sólo lo del SRP: su esquema, su cuenta y su línea de acceso |
| `/api/srp/` | Sólo se decía que no se publica | El fragmento la cierra con 404 |
| El paquete | El de la 1.1, sobre una copia de `sia-backend` del 21-10, nunca enviado | El de la 1.0.0, sobre el último commit de `main` del 29-10, con su instructivo completo, en el repositorio privado `srp-sia` con la etiqueta `entrega-2026-10-29` |

**Qué cambió.**
- `VERSION`, las 65 marcas de `index.html`, la etapa de `js/config.js`, el README (la versión y la jornada compartida
  sin «desde la 1.4.1») y `docs/MEJORAS.md`; `servidor/db/srp/10-srp-rol-y-grants.sql` (el nombre de la instalación).
- `herramientas/instalar_por_stdin.py` (nuevo) y `servidor/db/srp/srp-instalar-por-stdin.sql` (generado);
  `servidor/db/srp/instalar.sql` (dice cuál usar); `herramientas/empaquetar.py` (pide el instalador por la entrada
  estándar al día y nombrado en el instructivo); `pruebas/auditoria.py` (que corresponda a los guiones, y dos casos
  más del instructivo).
- `servidor/src/modulos/srp/rutas.ts` (`manejarErroresSrp`, exportado), `servidor/src/independiente.ts` (lee el JSON
  antes del módulo, como el SIA) y `servidor/pruebas/acceso.test.js` (un JSON roto y uno de 120 KB).
- `servidor/db/srp/vaciar-tras-prueba.sql` (sale con error sin la confirmación) y `servidor/bd.js` (lo corre como
  psql).
- `servidor/package-lock.json`: `body-parser` 2.4.0 y `qs` 6.17.1.
- `pruebas/ensayo_instalacion.py` (nuevo): el ensayo de instalación de la auditoría, adaptado a la 1.0.0, para correrlo
  con cada entrega.
- `servidor/src/modulos/srp/cuentas.ts` (la edición de una cuenta, con `FOR NO KEY UPDATE`).
- `js/mapa.js` (el mensaje del GPS) y `pruebas/prueba.py`; `js/reportes.js` (un comentario que decía «ese día» en lugar
  de «la jornada»).
- `servidor/servidor-web/srp.conf` (`/api/srp/` con 404), `servidor/db/srp/10-srp-rol-y-grants.sql` (la verificación con
  `SET ROLE` y cada orden que debe fallar en su transacción) y `servidor/datos-arranque.js` (el archivo empieza con
  `\set ON_ERROR_STOP on`).
- Los manuales: `docs/manual/manual-personal.html`, `manual-administracion.html`, sus PDF y 32 capturas;
  `herramientas/manual_pdf.py` (idioma, estructura y marcadores, y el membrete chico una sola vez) y
  `herramientas/manual_personal.py`.
- Documentos: el README del servidor (el instalador por la entrada estándar, el montaje con su manejador y el paquete
  de la 1.0.0), `docs/PLAN-TRASPASO-SIA.md`, `docs/FASE2-Y-TRASPASO.md`, `docs/ALINEACION-SIA.md` y `docs/DECISIONES.md`
  (D346).
- Fuera del repositorio: el paquete en el repositorio privado de la entrega, con su instructivo, que lleva las cuentas
  iniciales.

**Verificación.**
- `pruebas/por_tramos.py` (la prueba completa, 88 tramos): 1,573 de 1,574, 50 min. La única falla es la conocida del
  Excel de `originales/`. Después del cambio del mensaje del GPS, su tramo otra vez: 27 de 27.
- `npm test`: 122 de 122 (una nueva: el JSON roto y el de 120 KB). En una de las corridas falló la de las dos
  Administraciones que se editan al mismo tiempo; corregida, 122 de 122 y la serie de acceso 3 veces seguidas, 24 de 24.
- Antes y después:
  - el JSON roto, con el lector global y el manejador sólo dentro del módulo, respondía la página de Express en HTML;
    ahora `{"codigo":"JSON_INVALIDO", …}`;
  - el bloqueo mutuo, reproducido en la base con dos conexiones: con `FOR UPDATE`, «se ha detectado un deadlock»; con
    `FOR NO KEY UPDATE`, las dos siguen;
  - el instalador por la entrada estándar con un renglón agregado a mano: el empaquetador se detiene.
- `pruebas/prueba_conexion.py`: 138 de 138; con la copia que se entrega (`--app`), 141 de 141.
- `pruebas/auditoria.py`: 154 comprobaciones (dos nuevas: el instalador por la entrada estándar al día, y los casos del
  instructivo que lo deben nombrar), 0 hallazgos.
- El ensayo de instalación en limpio con el paquete y su instructivo (el guion de la auditoría, adaptado a la entrada
  estándar, al sello y al vaciado): 82 de 82. En las primeras corridas, lo que falló era del propio ensayo: la copia
  local de `sia-backend` no traía el commit, el orden de las huellas cambiaba al restaurar, y la cookie, acotada a
  `/srp/api`, no viajaba si se le hablaba al backend directo. Al terminar, la base local quedó idéntica.
- El fragmento en un nginx real (1.26), con una regla general para `/api/` como la del SIA: `nginx -t` sin errores, las
  cabeceras en cada ruta del SRP y `/api/srp/` con 404.
- Una revisión independiente del instructivo, hecha por un revisor que no lo escribió, como lo seguiría quien instala:
  19 observaciones, todas atendidas; el manifiesto, 124 de 124, y el diff aplica limpio.
- La entrega, bajada otra vez de GitHub por su etiqueta: 124 de 124 archivos con su suma.
- GitHub: la corrida del bloque 265 (40933489062), en verde.

**Siguiente paso.** Que Liber le dé acceso al SIA al repositorio privado `srp-sia` y le avise de la etiqueta
`entrega-2026-10-29`. Con el sistema instalado, la prueba en campo y el vaciado.

## Bloque 267 — El sello del vaciado sin salidas y la actualización a la 1.0.1 (31-10-2026)

**Versión 1.0.1.** El SIA instaló la 1.0.0 el 30-10-2026. Al probarla con el backend corriendo encontró que el sello
del vaciado tenía una salida, y pidió una 1.0.1 antes de la prueba en campo. Lo programado va en D347.

| Qué | Antes | Ahora |
|---|---|---|
| Un envío sin la cabecera `X-SRP-Sello` después del vaciado | Entraba como recibido (`400 SIN_OPERACIONES` con una lista vacía: el servicio lo procesaba) | `409 SELLO_DISTINTO`, con el sello vigente, igual que uno con el sello de antes. Antes del vaciado, se atiende como siempre |
| Dónde guarda el teléfono el sello | En el almacenamiento del navegador, aparte de la cola: si se perdía y la cola no, al entrar tomaba el sello nuevo sin compararlo y mandaba lo de la prueba con él | En la misma base que la cola (migración 12); si el navegador pierde una, pierde la otra |
| Con qué sello viaja cada operación | Con el que conocía el teléfono al enviar | Con el que estaba vigente cuando se capturó. Un envío lleva un solo sello |
| El vaciado en el teléfono | Borraba la cola y anotaba el sello nuevo por separado | Las dos cosas en una transacción |
| La base del teléfono | Versión 11 | Versión 12: el almacén `ajustes`, con el sello |
| El paquete | El de la 1.0.0, para instalar | El de la 1.0.1, que actualiza la 1.0.0 ya instalada: 8 archivos de la aplicación y `sello.ts`; la base, nada |

**Qué cambió.**
- `servidor/src/modulos/srp/sello.ts`: sin cabecera, se rechaza si el servidor ya se vació (la constancia de
  `srp.sello.nota` ya no es «Instalación»).
- `js/almacen.js` (migración 12, el almacén `ajustes`, `vaciarCapturas` con el sello, `leerAjuste` y `ponerAjuste`),
  `js/sesion.js` (el sello en memoria, del almacén; `cargarSello`), `js/app.js` (lo carga al abrir), `js/cola.js`
  (cada operación con su sello; un envío, un sello; la fotografía con el suyo), `js/servidor.js` (`opciones.sello`),
  `js/config.js` (base del teléfono 12).
- Las pruebas: `servidor/pruebas/acceso.test.js` (sin sello, después del vaciado, no entra),
  `servidor/pruebas/vaciado.test.js` (deja el sello como estaba), `pruebas/apoyo_servidor.mjs` (el sello con su
  constancia), `pruebas/prueba_conexion.py` (dos casos nuevos del teléfono), `pruebas/prueba.py` (la migración 12 y la
  versión 12 de la base) y `pruebas/ensayo_instalacion.py` (sin sello antes y después del vaciado, y `--anterior`, que
  prueba la actualización).
- `VERSION`, las 65 marcas de `index.html`, la etapa de `js/config.js`, el README y `docs/MEJORAS.md`.
- Documentos: el README del servidor (el sello), `docs/PLAN-TRASPASO-SIA.md`, `docs/FASE2-Y-TRASPASO.md`,
  `docs/ALINEACION-SIA.md`, `docs/DECISIONES.md` (D347) y el seguimiento de `docs/AUDITORIA-2026-10-27.md`.
- Fuera del repositorio: el paquete de la 1.0.1 en el repositorio privado de la entrega, con la etiqueta
  `entrega-2026-10-31` y su instructivo con la sección «Actualizar de la 1.0.0 a la 1.0.1»; la guía de proyectos para
  el SIA (la skill), con el sello sin salidas y cómo se arma una actualización.

**Verificación.**
- `npm test`: 122 de 122. La del sello revisa además que, después del vaciado, lo que llega sin sello no entre. Antes
  de corregir respondía `400 SIN_OPERACIONES` (el servicio lo procesaba); ahora, `409 SELLO_DISTINTO`.
- `pruebas/prueba_conexion.py`: 141 de 141, con tres nuevas: el sello vive en la base del teléfono con la cola y cada
  operación lleva el suyo; un teléfono que pierde el almacenamiento del navegador y conserva la cola entra después del
  vaciado, borra lo suyo y no lo manda; y lo capturado con el sello de antes viaja con él aunque el teléfono ya tenga
  el nuevo, y no entra. Con la copia que se entrega (`--app`), 144 de 144. Antes y después: la misma prueba con la
  aplicación de la 1.0.0 se detiene en el teléfono que pierde el almacenamiento del navegador: no se entera del vaciado,
  no borra ni avisa. Al cortarse, la prueba dejó el sello de la simulación en la base local: ahora su limpieza también
  lo deja como estaba.
- `pruebas/por_tramos.py` (la prueba completa, 88 tramos): 1,574 de 1,575, 61 min; la única falla es la conocida del
  Excel de `originales/`. La corrida pasó la medianoche y el tramo 58 se detuvo: el 1 de noviembre «este mes» todavía
  no tiene jornadas en Supervisión. Con la fecha del 31-10 pasaba; ahora la prueba pasa al mes anterior si el mes en
  curso está vacío, como ya hacía con el año en enero (`mes_con_datos`). Los tres tramos que usan el mes, otra vez el
  1 de noviembre: 36 de 36. Antes, seis comprobaciones esperaban la versión 11 de la base del teléfono.
- `pruebas/auditoria.py`: 154 comprobaciones, 0 hallazgos.
- El ensayo de instalación con el paquete y su instructivo: 88 de 88, seis nuevas. Sobre lo que dejó la entrega
  anterior, el diff de la actualización aplica limpio y deja `sia-backend` idéntico a los archivos completos de la
  1.0.1, y deshecho vuelve a su commit; entre las dos entregas cambian sólo `app` y `backend`; antes del vaciado, lo que
  llega sin sello se atiende, y después no. Al terminar, la base local quedó idéntica.
- El diff de la actualización sobre el `main` actual del SIA, que ya trae el SRP con sus 38 archivos idénticos a los de
  la entrega anterior: aplica limpio, `npm run typecheck` sin errores y `npm run build` con la regla nueva.
- La entrega, bajada otra vez de GitHub por su etiqueta: 125 de 125 archivos con su suma.
- GitHub: la corrida del bloque 266 (40948963207), en verde.

**Siguiente paso.** Que el SIA aplique la 1.0.1 (etiqueta `entrega-2026-10-31`, sección «Actualizar de la 1.0.0 a la
1.0.1»). Con eso, la prueba en campo y el vaciado.

## Bloque 268 — El cabo de apoyo registra desde la ficha; las jornadas que le pasaron, en otro color (21-11-2026)

**Versión 1.0.2.** El SIA aplicó la 1.0.1 el 03-11-2026, y el 19-11-2026 el equipo hizo la primera prueba en campo con
la aplicación conectada a su servidor: 14 teléfonos y 93 registros. Este es el primer bloque de lo que pidió. El plan de
los bloques que siguen y las respuestas de Liber van en D348.

| Qué | Antes | Ahora |
|---|---|---|
| «Registrar árbol» en la ficha de una compartida, para su cabo de apoyo | No estaba; el siguiente paso decía «los registran la Coordinación y sus cabos de apoyo». Con otra jornada abierta, Nuevo registro se quedaba en ella | Está mientras la jornada está abierta, y lo lleva a Nuevo registro con la compartida activa |
| La jornada que le pasaron a quien entró (relevo o cabo de apoyo), en la lista de Jornadas | Igual que las demás | Franja y fondo verde azulado y, arriba, «Relevo: ahora registra usted» o «Compartida: usted es cabo de apoyo» |
| La prueba del vaciado en `pruebas/prueba_conexion.py` | Se detenía: al volver la señal la aplicación envía sola, encuentra el vaciado y recarga la página mientras la prueba pedía otro envío | Acepta esa recarga; cualquier otro error la sigue deteniendo |

**Qué cambió.**
- `js/jornadas.js`: en la ficha, quien registra incluye al cabo de apoyo vigente de la jornada abierta; en la lista, la
  marca `data-asignada` y la etiqueta, también en la etiqueta para lectores de pantalla.
- `css/estilos.css`: `--asignada` y `--asignada-fondo`, con el tono del modo sol, y las reglas de la tarjeta y la etiqueta.
- Las pruebas: `pruebas/prueba.py` (ctx105: el cabo de apoyo tiene el botón y lo lleva a registrar; la lista marca la
  compartida y el relevo, y la Coordinación no ve marcada la suya; el siguiente paso lo lee quien sólo mira) y
  `pruebas/prueba_conexion.py` (el botón, con el servidor; `enviar_ante_vaciado` en los dos envíos tras el vaciado).
- `VERSION`, las 65 marcas de `index.html`, la etapa de `js/config.js`, el README y `docs/MEJORAS.md` (M565 y M566
  hechas; M567 a M575, lo que sigue del plan).
- `docs/DECISIONES.md` (D348).
- Fuera del repositorio: la muestra aprobada, en `servidor/local/muestras-b268/`.

**Verificación.**
- `pruebas/por_tramos.py`, los tramos de jornadas, relevo y compartida (37, 42, 76, 80, 84, 85, 86 y 88): 103 de 103.
  Antes y después: el tramo 88 con la ficha de la 1.0.1 se detiene donde espera el botón.
- `pruebas/prueba_conexion.py`: 142 de 142, con la nueva del botón del cabo de apoyo. Antes de corregir la prueba del
  vaciado se detuvo dos veces en el mismo envío; la aplicación hacía lo correcto.
- `pruebas/auditoria_css.py`: 0 hallazgos. `pruebas/auditoria.py`: 154 comprobaciones, 0 hallazgos.
- La lista ya programada, a 360 px, en modo normal y en modo sol: las dos jornadas marcadas, sin desborde ni errores.
- Sin la prueba completa de 88 tramos: la corre GitHub con la subida, y se corre aquí antes de la entrega.
- GitHub: la corrida del bloque 267 (41282776595), en verde.

**Siguiente paso.** Que la Administración baje «Puntos duplicados» a 3 m en Parámetros. Después, el bloque 269: lo que
cambian los demás perfiles, al día (M567), y el aviso del relevo (M568).

## Bloque 269 — Lo de los demás, al día cada 2 minutos, y el relevo sin «El servidor no aceptó» (21-11-2026)

**Versión 1.0.3.** Segundo bloque de lo que pidió la prueba en campo del 19-11-2026. Lo decidido va en D349.

| Qué | Antes | Ahora |
|---|---|---|
| Lo que hacen los demás perfiles | Se bajaba sólo al entrar o al abrir la aplicación | Llega solo: cada 2 minutos para cabos y Coordinación, al volver a la aplicación y con «Actualizar» |
| Cuánto baja cada vez | Todo lo enviado del alcance (1.25 KB por árbol: unos 11 MB para una institución de 8,681 árboles) | Sólo lo que la bitácora anota desde la vez anterior: unos cuantos bytes si no hay nada nuevo |
| A qué hora está lo que se ve | No se decía | Franja en Jornadas y Registros: «Al día a las…», «Buscando lo nuevo…» o «Sin señal: lo de los demás, hasta las…» |
| Un relevo cuando la jornada cambió después de que el teléfono de la Coordinación la trajo | El servidor lo rechazaba por versión vieja: «El servidor no aceptó 1 cambio»; con «Revisar › Enviar otra vez» llegaba | La ventana lo trae al día y, si aun así cambió sin cambiar quién registra, el relevo sale solo con la versión vigente |

**Qué cambió.**
- `servidor/src/modulos/srp/consultas.ts`: `?cambios=<marca>` en `/jornadas` y `/plantaciones`, la `marca` en cada respuesta,
  los árboles de las jornadas con relevo o cabos de apoyo, `eliminadas` y `completo`. La base no cambia.
- `js/remoto.js`: la marca, `novedades()` (sólo lo que cambió), `cargar({ silencioso })`, el reloj y los demás disparos
  (`vigilar`), lo que se repinta sin mover a nadie y la franja (`pintarAlDia`). `js/config.js` (`ACTUALIZAR_MS`), `js/app.js`
  (arranca el reloj), `js/jornadas.js` (`conLoNuevo`; la ventana del relevo trae la jornada al día), `js/cola.js` (el relevo
  guarda quién registraba y se reenvía una vez si sigue igual), `index.html` y `css/estilos.css` (la franja).
- Las pruebas: `servidor/pruebas/recepcion.test.js` (sólo lo que cambió), `pruebas/prueba_conexion.py` (el relevo con la
  jornada cambiada antes y con la ventana abierta; lo de la Coordinación llega al cabo sin volver a entrar, «Actualizar» y
  sin señal; el reloj alargado en la prueba, para que un aviso no llegue solo a media corrida), `pruebas/apoyo_servidor.mjs`
  (`tocar_jornada`; `leer` dice el relevo) y `pruebas/prueba.py` (la sustitución del tramo 43, sin esperas fijas).
- Lo que encontró la prueba al programarlo: lo del último minuto llega dos veces, porque la marca se adelanta un minuto,
  y «Actualizar» decía «ya se ve lo nuevo» sin que hubiera nada. Ahora cuenta como nuevo, y repinta, sólo lo que es
  distinto de lo que el teléfono ya tiene.
- `servidor/README.md` (las consultas con `cambios`), `docs/MEJORAS.md` (M567 y M568 hechas) y `docs/DECISIONES.md` (D349).
- Fuera del repositorio: la muestra aprobada, en `servidor/local/muestras-b269/`.

**Verificación.**
- `npm test`: 123 de 123, con la nueva de sólo lo que cambió. La primera corrida de las de recepción dejó en verde las 33
  pruebas pero falló al limpiar: en la base local la llave «cambiada por» de las credenciales se revisaba antes que la
  que las borra en cascada, porque se había vuelto a crear en otro orden. Una instalación nueva, como la del SIA, las
  crea en el orden correcto; `npm test` reinstaló el esquema y quedó bien.
- `pruebas/prueba_conexion.py`: 148 de 148, con seis nuevas: los dos relevos con la jornada cambiada (antes de abrir la
  ventana y con ella abierta), lo de la Coordinación que llega al cabo pidiendo sólo lo que cambió (dos consultas con
  `cambios`) y con el aviso del relevo, «Actualizar» sin nada nuevo y sin señal, y la jornada del relevo cerrada para lo
  que sigue. Antes y después: con la 1.0.2, los dos relevos quedan rechazados con `VERSION_VIEJA`.
- `pruebas/por_tramos.py`, los tramos de jornadas, relevo, compartida y Registros (37, 42, 43, 76, 80, 84, 85, 86 y 88): 115
  de 115.
- `pruebas/auditoria_css.py`: 0 hallazgos. `pruebas/auditoria.py`: 154 comprobaciones, 0 hallazgos.
- GitHub: la corrida del bloque 268 (44970851478) salió en rojo, 1,567 comprobaciones con 1 falla: en el tramo 43, al
  sustituir un árbol plantado hoy, la ventana de la sustitución no se abrió (texto vacío y el tramo detenido). No toca
  lo que cambió en el 268 y aquí pasa 12 de 12, también a la misma hora (19:43 en la Ciudad). La comprobación esperaba
  tiempos fijos (1.8 s tras recargar y 1.5 s tras abrir Registros); ahora espera a que terminen los avisos de entrada y
  a que haya un árbol que sustituir.

**Siguiente paso.** El bloque 270: el aviso de duplicado al guardar sólo con la misma especie (M569), el pin (M570), las
colonias apagadas (M571) y la fotografía con dos botones (M572).

## Bloque 270 — El duplicado por especie, la mira, las colonias apagadas y la foto con dos botones (21-11-2026)

**Versión 1.0.4.** Tercer y último bloque de correcciones de lo que pidió la prueba en campo del 19-11-2026. Lo decidido
va en D350.

| Qué | Antes | Ahora |
|---|---|---|
| Aviso de posible duplicado al guardar | Con un árbol de cualquier especie a menos de «Puntos duplicados» | Sólo de la misma especie, como la revisión de la jornada |
| El punto del árbol en el mapa | Pin de gota de 24 × 32 px y la etiqueta flotante «Ubicación del árbol» | Mira de 16 px con el punto exacto al centro, en una caja de 44 px para arrastrarla; sin etiqueta flotante |
| Las colonias de la jornada en los mapas de campo | Encendidas, y se recordaba si alguien las apagaba | Apagadas al abrir la aplicación; encendidas, siguen hasta cerrarla; la opacidad se recuerda |
| La fotografía | Un botón, «Agregar fotografía», con el menú del teléfono (en un Cubot sólo abría las fotos) | «Tomar foto» (la cámara de atrás) y «Galería», con una línea que dice cuál es cuál |

**Qué cambió.**
- `js/formulario.js` (el duplicado con `SRP.jornadas.claveEspecie`; los dos selectores de la foto), `js/mapa.js` (la mira,
  su anclaje al centro y el nombre en `aria-label`), `js/prioritarias.js` (empiezan apagadas), `js/iconos.js` (el icono
  `imagen`), `index.html` (los dos botones de la foto) y `css/estilos.css` (la mira, los dos botones y su línea; sin las
  reglas de la ayuda del botón único).
- Las pruebas, en `pruebas/prueba.py`: los dos selectores con su `capture`, lado a lado y la cámara que carga como la
  galería; la mira (color, tamaño, punto al centro, sin `title`); las colonias apagadas al abrir y otra vez al volver a
  abrir, con la opacidad que se eligió; el duplicado de otra especie que no avisa. Las secciones de dos colonias y de la
  opacidad encienden la capa primero, como lo haría la persona.
- `VERSION`, las 65 marcas de `index.html`, la etapa de `js/config.js`, el README, `docs/MEJORAS.md` (M569 a M572 hechas)
  y `docs/DECISIONES.md` (D350).
- Fuera del repositorio: las muestras, en `servidor/local/muestras-b270/`: la del pin más grande, que no era lo que
  pedía el equipo, la del pin más chico y la de la foto.

**Verificación.**
- `pruebas/por_tramos.py`, los tramos de la foto, el mapa, las colonias y el duplicado (1, 4, 44, 45, 46, 65, 68, 78 y
  88): 768 de 768. La primera corrida del tramo 1 dio una falla: una comprobación vieja pedía que la caja del pin midiera
  24 px o menos; ahora revisa que la mira visible lo cumpla y que la caja sea de 44 px para el dedo.
- `pruebas/prueba_conexion.py`: 148 de 148: la fotografía de cada árbol sigue subiendo por «Galería».
- `pruebas/auditoria_css.py`: 0 hallazgos (antes de quitarlas, las reglas de la ayuda del botón único quedaban sin uso).
  `pruebas/auditoria.py`: 154 comprobaciones, 0 hallazgos.
- La pantalla ya programada, a 360 px: la mira sobre el satélite y la foto sin y con fotografía, sin desborde ni errores.
- GitHub: la corrida del bloque 269 (44977395607), en verde: 1,579 comprobaciones sin fallas, y el tramo 43, con las esperas
  nuevas, 12 de 12.

**Siguiente paso.** El bloque 271: los dos manuales al día con lo de los bloques 268 a 270 (M575). El manual del personal
todavía dice «Agregar fotografía».

## Bloque 271 — Los manuales al día con la prueba en campo, y «Puntos duplicados» en 3 m (21-11-2026)

**Versión 1.0.5.** Los dos manuales quedan al día con lo de los bloques 268 a 270. Al hacerlo, la captura de Parámetros
enseñaba 4 m de arranque en «Puntos duplicados»; Liber eligió dejar 3 m en el código. Lo decidido va en D351.

| Qué | Antes | Ahora |
|---|---|---|
| «Puntos duplicados» de arranque | 4 m | 3 m, en la aplicación y en el servidor; si la Administración ya lo cambió, se queda su valor |
| Manual del personal | El de la 1.0.0, con «Agregar fotografía», el pin, las colonias encendidas y el aviso del relevo «al entrar» | El de la 1.0.5, 38 páginas: GPS y modelos con baja precisión en la prueba, «Al día» y cuánto tarda, la mira, las colonias apagadas, la foto con dos botones, el duplicado por especie, el cabo de apoyo con su color y «Registrar árbol» (dos capturas nuevas) |
| Manual de la Administración | El de la 1.0.0 | El de la 1.0.5, 24 páginas: «Puntos duplicados» en 3 m, la franja «Al día» y cuánto tarda lo de otra persona |
| Registro de la prueba en campo | No había | `docs/PRUEBA-CAMPO-2026-11-19.md`: la precisión por teléfono y qué bloque atendió cada observación |

**Qué cambió.**
- `js/config.js` y `servidor/src/modulos/srp/parametros.ts`: `JORNADA.DUPLICADO_M` en 3.
- `docs/manual/manual-personal.html` (secciones 2, 4, 7, 10, 14 y 18) y `docs/manual/manual-administracion.html` (7, 8,
  11 y 12); `herramientas/manual_personal.py` toma dos capturas nuevas del cabo de apoyo (`p32-jornadas-apoyo`,
  `p33-registrar-apoyo`). Las demás capturas de los dos manuales se tomaron otra vez con la 1.0.5, y los dos PDF se
  armaron de nuevo.
- Las pruebas que daban por hecho los 4 m: `pruebas/prueba.py`, `pruebas/prueba_conexion.py`,
  `servidor/pruebas/parametros.test.js` y `servidor/pruebas/duplicados.test.js` (el árbol que cae dentro del piso, a
  2 m en lugar de 3).
- `servidor/README.md` (el piso de 3 m), `docs/PRUEBA-CAMPO-2026-11-19.md`, `VERSION`, las 65 marcas de `index.html`, la
  etapa de `js/config.js`, el README, `docs/MEJORAS.md` (M575 y M576 hechas) y `docs/DECISIONES.md` (D351).

**Verificación.**
- `npm test`: 123 de 123. La primera corrida dio 2 fallas, de las pruebas que esperaban los 4 m; corregidas.
- `pruebas/por_tramos.py`, los tramos del recorrido principal y del duplicado (1 y 2): 674 de 674.
- `pruebas/prueba_conexion.py`: 148 de 148 (la primera corrida, 1 falla: Parámetros esperaba «El de arranque es 4 m»).
- Los dos PDF, página por página: las portadas dicen «Versión del sistema: 1.0.5» y la fecha; las capturas enseñan la
  mira, los dos botones de la foto, «Al día a las…» en Registros y Jornadas, y Parámetros con «Puntos duplicados 3 m» y
  «El de arranque es 3»; ninguna enseña placas ni cuentas que no sean de ejemplo.
- GitHub: la corrida del bloque 270 (44983419596), en verde: 1,584 comprobaciones sin fallas.

**Siguiente paso.** El bloque 272: la entrega de la 1.0.5 al SIA, como actualización de la 1.0.1 (la aplicación,
`consultas.ts` y `parametros.ts`; la base no cambia), con su ensayo de instalación y los manuales nuevos.

## Bloque 272 — La entrega 1.0.5 al SIA, que actualiza la 1.0.1 (22-11-2026)

**Versión 1.0.5, sin cambios en la aplicación.** La entrega de lo que pidió la prueba en campo, como actualización de la
1.0.1 que el SIA aplicó el 03-11-2026. Lo decidido va en D352.

| Qué | 1.0.1 (instalada) | 1.0.5 (esta entrega) |
|---|---|---|
| La aplicación | La 1.0.1 | 12 archivos distintos: la búsqueda de lo nuevo, el relevo, el cabo de apoyo, la mira, las colonias, la foto y los 3 m |
| `sia-backend` | El módulo de la 1.0.1 (`8654381`) | `consultas.ts` y `parametros.ts`, por `backend/srp-1.0.1-a-1.0.5.diff` |
| La base, variables, servidor web, datos de arranque | — | Nada |
| `manual/` | Los de la 1.0.0 | Los de la 1.0.5 |

**Qué cambió.**
- Fuera de este repositorio: la entrega en `C:/sia-rev/tmp/b272/srp-sia-1.0.5` (125 archivos, con su manifiesto, su ZIP
  y su suma) y su instructivo, con «Actualizar de la 1.0.1 a la 1.0.5» al principio; los guiones con que se armó
  (`armar_backend.py`, `armar_actualizacion.py`, `parche_leeme.py`), en la misma carpeta; el correo para el SIA, en
  `servidor/local/borradores/correo-1.0.5.md`.
- `pruebas/prueba.py`: la lista de Parámetros con datos de prueba esperaba «4 m» (lo encontró la corrida de GitHub del
  bloque 271).
- `docs/PLAN-TRASPASO-SIA.md`, `docs/FASE2-Y-TRASPASO.md`, `docs/ALINEACION-SIA.md` y `servidor/README.md`, al día con la
  entrega; `docs/DECISIONES.md` (D352).

**Verificación.**
- El ensayo de instalación con el paquete y su instructivo (`pruebas/ensayo_instalacion.py --anterior` con la entrega
  1.0.1): 88 de 88. Sobre la entrega anterior, el diff de la actualización aplica limpio y deja `sia-backend` idéntico,
  byte por byte, a los archivos completos de ésta, y deshecho vuelve a su commit; entre las dos entregas cambian sólo
  `app/`, `backend/` y `manual/`. Al terminar, la base local quedó idéntica.
- El diff de la actualización sobre el `main` actual del SIA (`038ff09`): aplica limpio, toca sólo sus dos archivos,
  `npm run typecheck` sin errores y `npm run build` termina.
- `pruebas/prueba_conexion.py --app` con la aplicación del paquete: 151 de 151.
- El empaquetador: 125 archivos en el manifiesto, sin nada de prueba ni nada que parezca un secreto; los dos avisos ya
  revisados de entregas anteriores.
- La entrega en `srp-sia` (commit `950e10c`, etiqueta `entrega-2026-11-22`), bajada otra vez de GitHub por su etiqueta:
  125 de 125 archivos con su suma, idéntica a la carpeta del paquete.
- `pruebas/por_tramos.py`, la prueba completa (88 tramos): 1,583 de 1,584; la única falla es la conocida del Excel de
  `originales/`. El tramo 88 se detuvo porque el servidor local de la aplicación se apagó a media corrida; solo, 14 de 14.
- GitHub: la corrida del bloque 271 (44991575186) salió en rojo: 937 comprobaciones, 5 fallas. Una era de la lista de
  Parámetros, que esperaba 4 m: corregida. Las otras, en el tramo 1 (la ventana de revisión no se abrió a tiempo y el
  tramo se detuvo) y en el 44 (la paginación), pasan aquí con el mismo código (647 de 647 y 25 de 25, también en la prueba completa): la corrida de esta subida lo
  confirmará.

**Siguiente paso.** Que Liber mande el correo al SIA (la entrega ya está en `srp-sia`, etiqueta `entrega-2026-11-22`).
Con la 1.0.5 instalada, otra prueba corta en campo y el vaciado. Después, la segunda etapa (1.1.0): girar el mapa y el
mapa base (M573, M574).

## Bloque 273 — La clave de especie que no se repite, el catálogo de especies al 04-12-2026 y el comentario del folio (04-12-2026)

**Versión 1.0.6.** Dos trabajos del mismo día, hechos en dos sesiones, en un solo bloque. Liber preguntó cómo se forman
los identificadores del sistema y, de la respuesta, pidió corregir dos cosas: que la clave de una especie eliminada
podía volver a darse y que el comentario del folio estaba desactualizado (D353). Y la Secretaría pidió 7 cambios de
nombre y 4 altas en el catálogo de especies, que llegan al SIA con un guion (D354).

| Qué | Antes | Ahora |
|---|---|---|
| Clave de una especie nueva | La mayor en uso + 1, calculada en el teléfono y aceptada tal cual por el servidor: eliminada la última, su clave volvía a darse | La da el servidor al guardar: la mayor entre el catálogo y la bitácora, + 1. Ninguna se vuelve a dar; si no es la que se mostró, el aviso lo dice |
| Dos altas de especie al mismo tiempo | La segunda: «Esa clave ya está en uso», en un campo que no se puede escribir | Cada una con su clave, y el aviso dice cuál quedó |
| Comentario de `js/folio.js` | «Aquí NO se emite ningún folio… Hasta entonces `folio` es nulo en todos» | Quién lo emite (el servidor, al recibir el árbol), cuándo se queda PROVISIONAL y qué hace el archivo |
| Catálogo de especies | 79, del libro del 05-10-2026 | 83, del libro del 04-12-2026: 7 nombres científicos al día y 4 altas fuera de la paleta |

**Qué cambió: la clave de especie.**
- `servidor/src/modulos/srp/catalogos.ts`: `siguienteClaveEspecie` cuenta también las claves que anotó la bitácora;
  `datosDe` la da siempre en un alta, sin tomar la que manda la aplicación; la ruta de alta lee la bitácora bajo el
  mismo bloqueo de la tabla, que también espera a una eliminación en curso. Sale la revisión «Esa clave ya está en uso»
  de especies, que ya no puede pasar.
- `js/catalogos.js`: la misma regla con la bitácora del teléfono (con datos de prueba), la clave definitiva al guardar
  y el aviso «La especie quedó con la clave ESP-0085: la ESP-0084 ya se había usado.» `js/almacen.js`:
  `SRP.bitacora.clavesDeEspecies`.
- `datos/esquema.json` → `datos/DICCIONARIO-DATOS.md`: la derivación de `especies.clave`. `servidor/README.md`.

**Qué cambió: el folio.** Sólo los comentarios de `js/folio.js` (la cabecera, el de `CAMPOS` y el de la emisión
simulada), al día con lo que hace el servidor desde la recepción (`asignarFolio`). El código no cambió.

**Qué cambió: el catálogo de especies.**
- Fuente nueva: `originales/16._Registro_plantaciones_catalogos_04_12_2026.xlsx` (sha256
  `acf41406571f9e0f1f603f8dfd9958648ae22663d0b61b003a100a97416c2099`), 13 columnas en el formato de siempre, filas por
  nombre científico. Es la versión final del día: ya trae el fruto comestible de las cuatro altas (en su columna, en su
  nota y en el diccionario: «17 “Sí” y 66 “No”»). Sale del libro del 05-10-2026, que Liber anotó el 04-12-2026 con la
  columna «Modificacion solciitada» y que queda en `originales/` como antecedente (sha256
  `7e982e51c9f1bf7be963372376d1295ca17ba1318ecdf8d7b5299b7e316f4208`).
- Cambios de nombre (Liber decidió el limón y el níspero; el nombre común no cambia en ninguna): ESP-0003 *Bauhinia
  variegata* → *Bauhinia* sp. (id_enciclovida 142049, la ficha del género; id_snib vacío); ESP-0045 *Melaleuca citrina*
  → *Melaleuca* sp. (143450; id_snib vacío; conserva Exótica-Invasora por precaución); ESP-0015 *Citrus x
  aurantiifolia* → *Citrus x limon* (170943, 35133ANGIO; otros nombres de su ficha); ESP-0032 y ESP-0033 *Cupressus* →
  *Hesperocyparis lusitanica* y *macrocarpa* (id de CONABIO sin cambio); ESP-0074 *Vachellia farnesiana* → *Acacia
  farnesiana* (id 155101, el nombre de CONABIO); ESP-0077 *Rhaphiolepis bibas* → *Eriobotrya japonica* (id 279829 sin
  cambio).
- Altas, fuera de la paleta (están en vivero y se van a plantar): ESP-0080 Amate amarillo, *Ficus petiolaris*;
  ESP-0081 Cazahuate blanco, *Ipomoea arborescens*; ESP-0082 Coralillo, *Cojoba arborea*; ESP-0083 Parota,
  *Enterolobium cyclocarpum*. Datos de sus fichas de EncicloVida, consultadas el 04-12-2026
  (`enciclovida.mx/especies/{id}.json`); los IdCAT coinciden con los que dio Liber. El fruto comestible lo dio Liber
  el mismo día: «Sí» el Amate amarillo y «No» las otras tres. La Parota queda en «No» porque el libro marca «No» cuando
  lo que se come es la semilla o la vaina, como los guajes.
- Cuentas: 83 especies; 76 de la paleta y 7 fuera; fruto 17 «Sí» y 66 «No» (ninguna «Por determinar»); distribución 55
  Nativa, 20 Exótica, 6 Endémica y 2 Exótica-Invasora; 15 notas. La siguiente clave es ESP-0084.
- `herramientas/generar_especies.py` (fuente y versión 2026-12-04), `assets/catalogos/catalogo-especies.js`
  regenerado, el README (sección «Catálogo de especies»), `datos/MAPEO-CAMPOS.md` y `datos/esquema.json`
  (`referencias.id_especie` y la capa del catálogo) → `datos/DICCIONARIO-DATOS.md`. El SQL no cambia; el comentario de
  `srp.especies` que dice «79 de arranque» se deja para no meter un cambio de base en la próxima entrega.
- `servidor/db/srp/especies-2026-12-04.sql`, el guion que lleva estos cambios a la base del SIA (D354), con su prueba
  `servidor/pruebas/especies-2026-12-04.test.js`, que ya corre al final de `npm test`; `servidor/README.md`.

**Pruebas que cambiaron.** `servidor/pruebas/catalogos.test.js` (la regla contra la aplicación, y alta, eliminación y
otra alta por la ruta), `pruebas/prueba_conexion.py` (lo mismo desde la pantalla, con el aviso), `pruebas/prueba.py`
(con datos de prueba; además, la clave nueva esperada pasa a ESP-0084, los conteos a 83, el fruto a 17 «Sí» y la
lista de especies de la plantilla de carga masiva a `$A$2:$A$84`), `servidor/pruebas/esquema.test.js` y
`servidor/pruebas/datos.test.js` (83 especies, 17 con fruto comestible). Y una espera de `prueba_conexion.py`: después
de «Deshacer carga» esperaba 6 segundos fijos antes de volver a elegir el mismo archivo; ahora espera el aviso «Carga
deshecha…», que la aplicación pone cuando ya trajo otra vez lo del servidor, como ya hacía con «Última carga». Con el
equipo más lento, en 6 segundos el teléfono aún tenía los 4 árboles y el archivo salía como «ya está en el sistema».

**Otros.** `VERSION`, las 65 marcas de `index.html`, la etapa de `js/config.js`, el README y `docs/DECISIONES.md` (D353
y D354).

**Verificación.**
- `npm run typecheck`, sin errores. `servidor/pruebas/catalogos.test.js`: 12 de 12, con la prueba nueva.
- `pruebas/prueba_conexion.py`: 150 de 150. Con el servidor, la especie eliminada (ESP-0084) se vuelve a mostrar en el
  formulario, el servidor da ESP-0085 y el aviso lo dice. Al terminar, la base local quedó con sus 83 especies y sin
  rastro de la prueba en la bitácora.
- `npm test` completo en `servidor/`: 128 de 128 (esquema 13, datos 8, la suite principal 100, vaciado 3 y el guion de
  especies 4). Al terminar, la base local quedó con sus 83 especies (la mayor, ESP-0083) y sin renglones de prueba.
- `pruebas/auditoria.py`: 154 comprobaciones, 0 hallazgos.
- `pruebas/prueba.py`, con el catálogo final (fruto incluido): 0 fallas de 1585, sin errores en consola.
- `pruebas/prueba_conexion.py` con el catálogo final: 150 de 150 en 518 s, con la laptop todavía con batería (traer
  todo tardó 4.8 s, con los mismos 18,372 árboles). Antes se había caído por tiempo, no por el código, en corridas en
  las que traer todo tardó hasta 8.3 s (3.4 s en la primera que pasó): cuatro veces en la espera fija de 6 s tras
  «Deshacer carga», que ahora espera el aviso «Carga deshecha…», y una vez en los 30 s que se dan a la página para
  recargarse tras el vaciado. Esa espera no se cambió, y esta vez alcanzó.

**Para el SIA.** Va en la próxima entrega: `catalogos.ts`, la aplicación y el guion de especies; el esquema de la base
no cambia. Los datos de arranque no tocan las especies ya instaladas (`ON CONFLICT DO NOTHING`), así que allá el
catálogo nuevo llega con el guion. El día del cambio, en este orden: respaldo de la base → `vaciar-tras-prueba.sql` →
`especies-2026-12-04.sql` (con el correo de una cuenta de la Administración global, que no va al repositorio) → vaciar
`SRP_FOTOS_DIR`. El instructivo de la entrega debe decirlo así.

**Siguiente paso.** Los mismos del bloque 272, más llevar esto al SIA con la siguiente entrega.

## Bloque 274 — El mapa de Google del SIA en el proyecto, y la entrega 1.0.7 (06-12-2026)

**Versión 1.0.7.** La entrega del bloque 273 iba a ser la 1.0.6, pero al armarla apareció que el SIA ya había publicado
su propia 1.0.6 el 01-12-2026: el mapa base de Google sin cuenta, por decisión de la Secretaría de ese día. Liber
decidió conservar el mapa de Google y entregar todo como 1.0.7, encima de la 1.0.6 del SIA. Lo decidido va en D355 (el
mapa) y D356 (la entrega).

| Qué | 1.0.6 del SIA (publicada) | 1.0.7 (esta entrega) |
|---|---|---|
| El mapa en pantalla | Google sin cuenta; Esri si se quita | El mismo: `mapa.js`, `croquis.js` y la política de seguridad, idénticos |
| La aplicación | La 1.0.5 más el mapa | 7 archivos distintos: la clave de especie y el catálogo de 83 especies |
| `sia-backend` | El módulo de la 1.0.5 (`642b02f`) | `catalogos.ts`, por `backend/srp-1.0.6-a-1.0.7.diff` |
| La base | — | El esquema no cambia; `especies-2026-12-04.sql`, el día del vaciado |
| Datos de arranque | 79 especies | 83 especies, para una instalación nueva |
| Servidor web, variables, `manual/` | — | Nada |

**Qué cambió en el proyecto: el mapa de Google.** Traído de la etiqueta `entrega-2026-12-01` de `srp-sia`:
- `js/mapa.js`, `js/croquis.js` y `servidor/servidor-web/srp-cabeceras.conf`, tal cual.
- `js/config.js`: `MAPA.GOOGLE` (llave, sesión, `SIN_CUENTA` con `lyrs=y` y `lyrs=m`), los comentarios de `CAPAS` y
  `CAPAS_CALLES` y `CREDITO_ESRI` en lugar de `CREDITO_PROVEEDOR`; la etapa es la del proyecto.
- `index.html`: la política de seguridad con los dominios de Google (`mt0`–`mt3.google.com` y `tile.googleapis.com`) y
  su comentario.
- `pruebas/prueba.py`: los créditos y las capas esperan Google sin cuenta en los mapas de captura, revisión, detalle y
  jornada, y una prueba nueva pone `SIN_CUENTA: null` y espera las tres capas de Esri con «Powered by Esri», Vantor y
  OpenStreetMap, y «Calles: Esri» en el plano; al reponerlo vuelve Google. El crédito en computadora: si cabe en un
  renglón, como el de Google, no esconde nada; el largo de Esri se despliega al tocarlo.
- El README (sección «Mapa»), `docs/FASE2-Y-TRASPASO.md`, `docs/PLAN-TRASPASO-SIA.md` y `docs/MEJORAS.md` (M574, en
  curso): el mapa en pantalla es de Google, con el riesgo de sus términos.

**Qué cambió en el proyecto: la entrega.**
- Fuera de este repositorio: la entrega en `C:/sia-rev/tmp/b274/srp-sia-1.0.7` (126 archivos, con su manifiesto, su
  ZIP y su suma) y su instructivo, que parte del LEEME de la 1.0.6 del SIA y abre con «Actualizar de la 1.0.6 a la
  1.0.7»; los guiones con que se armó (`armar_backend.py`, `armar_actualizacion.py`, `leeme_107.py`), en la misma
  carpeta; el correo para el SIA, en `servidor/local/borradores/correo-1.0.7.md`.
- `pruebas/ensayo_instalacion.py`: el ensayo corre también el guion de especies con psql, después del vaciado, como lo
  dice el instructivo, y comprueba que el LEEME traiga su orden con `-v cuenta=`.
- `docs/PLAN-TRASPASO-SIA.md`, `docs/FASE2-Y-TRASPASO.md`, `docs/ALINEACION-SIA.md` y `servidor/README.md`, al día con la
  entrega; `docs/DECISIONES.md` (D355 y D356).

**Otros.** `VERSION`, las 65 marcas de `index.html`, la etapa de `js/config.js` y el README.

**Verificación.**
- `pruebas/auditoria.py`: 154 comprobaciones, 0 hallazgos (compara la política de seguridad de `index.html` con la de
  `srp-cabeceras.conf`: las dos son las del SIA).
- `pruebas/prueba.py` completa, con `pruebas/por_tramos.py` en tres corridas: los tramos del mapa (1, 2 y 44), 701 de
  701; los otros 85, 884 de 885. La que falló (tramo 77) esperaba que, en computadora, el crédito del mapa de la
  jornada se desplegara al tocarlo: el de Esri no cabía en un renglón, pero el de Google sí, y entonces no hay nada que
  desplegar. La prueba ahora dice eso: si cabe, que no esconda nada; y con `SIN_CUENTA: null`, el crédito largo de
  Esri se despliega. Otra vez, 11 de 11. En total, 1,587 de 1,587 (eran 1,585: entran las dos de Esri).
- `pruebas/prueba_conexion.py --app` con la aplicación del paquete: 153 de 153. La copia abre en «Versión 1.0.7», con
  Google sin cuenta de arranque.
- El ensayo de instalación con el paquete y su instructivo (`pruebas/ensayo_instalacion.py --anterior` con la 1.0.6 del
  SIA, sacada de `entrega-2026-12-01`): 100 de 100. Sobre la 1.0.6, el diff de la actualización aplica limpio y deja
  `sia-backend` idéntico, byte por byte, a los archivos completos de ésta, y deshecho vuelve a su commit; entre las dos
  entregas cambian sólo `app/`, `backend/`, `db/` y `datos/`. El guion de especies, después del vaciado: en la
  instalación nueva no cambia nada; sobre las 79 especies de la 1.0.6, sin cuenta o con una que no es de la
  Administración global no toca nada, con una especie de la prueba en ESP-0080 se detiene y dice cuál, y eliminada ésta
  cambia 7 y agrega 4, con 11 renglones de bitácora; la siguiente alta queda con ESP-0084. Al terminar, la base local
  quedó idéntica.
- El diff de la actualización es el mismo, byte por byte, que se probó sobre el `main` actual del SIA (`c113b68`, sin
  cambios después de `git fetch`): aplica limpio, toca sólo `catalogos.ts`, `npm run typecheck` sin errores y
  `npm run build` termina, con su propio `npm ci`.
- La aplicación del paquete frente a la de la 1.0.6 del SIA: `js/mapa.js` y `js/croquis.js` idénticos; `index.html`,
  sólo las marcas `?v=`; `js/config.js`, sólo la etapa. `servidor-web/` idéntico.
- El empaquetador: 126 archivos en el manifiesto, sin nada de prueba ni nada que parezca un secreto; los dos avisos ya
  revisados de entregas anteriores.
- `npm test` en `servidor/` no se volvió a correr: el módulo no cambió desde el bloque 273 (128 de 128).
- La entrega en `srp-sia` (commit `5cdb99a`, encima de la 1.0.6 del SIA, etiqueta `entrega-2026-12-06`), bajada otra vez
  de GitHub por su etiqueta: 126 de 126 archivos con su suma, idéntica a la carpeta del paquete. Ya con el instructivo
  del servidor en cero (abajo).

**El servidor en cero con esta entrega.** Ya armada la entrega, Liber pidió que con ella el servidor quede en cero,
porque lanza el sistema oficialmente. El instructivo cambió: la actualización es el código y, en seguida, el vaciado y
el catálogo de especies, con una hora acordada con la Secretaría; «La prueba real y el vaciado» y «Lo que falta antes de
operar» lo dicen igual. Otra vez empaquetado (126 archivos) y el ensayo en seco con el paquete y su instructivo: 43 de 43.
El vaciado y el guion de especies son los mismos que el ensayo completo ya corrió.

**Siguiente paso.** Que Liber mande el correo al SIA (la entrega va en `srp-sia`, etiqueta `entrega-2026-12-06`) y
acuerde la hora del vaciado. Antes de capturar datos reales, el respaldo de la carpeta de fotografías y la restauración
de prueba, que el SIA puso como condición. Ver en campo si el mapa de Google basta (M574).

## Bloque 275 — El informe del día: un PDF con todas las jornadas de un día y su mapa (08-12-2026)

**Sin versión nueva: sale con la 1.0.8.** Liber notó que no había cómo descargar en un solo PDF todas las jornadas de un
día con su mapa. Se le presentó una propuesta (página privada de Claude) y decidió sus cinco preguntas el mismo día; la
quinta: que salga al SIA con la 1.0.8, junto con la renumeración de folios del inventario. Mientras, el trabajo vive en
la rama `informe-del-dia` y las marcas siguen en 1.0.7. Lo decidido va en D357; la mejora, en M577.

**Qué hace.** En Jornadas, con «Hoy» o «Un día» y al menos una jornada, el botón «Informe del día (PDF)» bajo el total.
Entran las jornadas que enseña la lista, con sus filtros. El PDF: una portada (membrete, título, el día en letra, de
quién es y los filtros; cinco cifras; el mapa con un marcador numerado por jornada sobre satélite de Esri; la lista con
lugar, cabo, árboles de la meta, estado del reporte y la hoja donde empieza cada una; las notas) y, detrás, la hoja de
cada jornada cerrada con árboles, la misma del reporte. Las abiertas, en el mapa y la lista como «En curso», sin hoja y
fuera de las cifras; las cerradas sin reporte, con la franja dorada «Reporte de la jornada pendiente»; las de carga
masiva, sin franja, como «Carga masiva». Con más de 15 jornadas, antes de armarlo, el aviso que sugiere filtrar por
institución o alcaldía («Filtrar primero» abre «Más filtros»). No escribe nada: no marca reportes ni toca la bitácora.

**Qué cambió.**
- `js/informe-dia.js` (nuevo, `SRP.informeDia`): el botón, el aviso de muchas jornadas, el orden y el número de cada
  jornada, las cifras, el mapa, la portada, las hojas y el nombre del archivo
  (`Informe_del_dia_AAAA-MM-DD[_institución][_alcaldía][_programa][_tipo][_cabo].pdf`).
- `js/reportes.js`: el cuerpo de `generar` pasó a `dibujarHoja` (con `encabezado` y `pendiente` opcionales) y el pie a
  `ponerPie`; `distribucionDe` y `TITULO`. El reporte de una jornada sale igual que antes.
- `js/croquis.js`: `generar(registros, op)` con `op.lema`; puntos con `etiqueta` (su número) y `hueco` (en curso: blanco
  con borde guinda y sombra).
- `js/jornadas.js` (pinta el botón con la lista), `js/app.js` (lo inicia), `index.html` (el botón y el guion) y
  `css/estilos.css` (`.btn-informe-dia` y `--croquis-sombra`).
- `pruebas/prueba.py`: siete comprobaciones en el recorrido de los reportes: el botón sólo con un día, el PDF con su
  portada y la hoja de las tres jornadas, la franja en las dos sin reporte, que no marca ningún reporte y que el botón
  queda libre.
- Los manuales: en el del personal, «El informe del día» al final de la sección 9 y una línea en la 17 (Dirección); en
  el de la Administración, una línea en la 11. Sus PDF se regeneran al armar la 1.0.8.
- `README.md` (la lista de archivos), `docs/DECISIONES.md` (D357) y `docs/MEJORAS.md` (M577, en curso).

**Verificación.**
- En el navegador, con los datos de demostración: un día de 9 jornadas cerradas (dos sin reporte) da 27 hojas y 1.7 MB
  en unos 7 s; el número de hoja de cada jornada en la portada coincide con la hoja donde empieza. Un día con una
  cerrada y tres abiertas: 4 hojas, las tres en curso con su marcador blanco. Un cabo: sólo la suya, sin la columna
  «Cabo», y su nombre en el archivo. Una jornada de carga masiva: «Carga masiva», sin franja. El aviso de más de 15 y
  «Filtrar primero» (abre «Más filtros» con el foco). El botón no aparece con «Todas», con un periodo de un día ni en
  un día sin jornadas. En el teléfono, el botón va bajo «Ordenar», del ancho de su texto.
- `pruebas/por_tramos.py` con los tramos 1, 7 y 8 (el recorrido inicial, con los reportes y las siete comprobaciones
  nuevas; los informes por periodo; la demostración): 693 de 693. Los tramos que revisan el reporte de una jornada,
  que ahora dibuja `dibujarHoja` (9, 10, 11, 12, 15, 18, 48, 53 y 55, éste el de la Dirección): 96 de 96. La prueba
  completa se corre al armar la 1.0.8.
- La Dirección de una alcaldía (Iztapalapa) saca el informe sólo con su jornada: 3 hojas.

**Revisado por Liber.** Vio dos muestras con datos de demostración (un día con nueve jornadas cerradas, dos con el
reporte pendiente; otro con una cerrada y tres en curso) y respondió el mismo día: «el informe es correcto».

**Siguiente paso.** Juntar esta rama con la renumeración de folios cuando llegue el inventario (hacia el 22-12-2026) y
armar con las dos la 1.0.8: la prueba completa, los PDF de los manuales y la entrega al SIA.
- `pruebas/auditoria.py`: 154 comprobaciones, 0 hallazgos (la primera vez halló el color de la sombra escrito en el
  código; pasó a `--croquis-sombra`).

## Bloque 276 — La fotografía del detalle del registro, en grande al tocarla (09-12-2026)

**Sin versión nueva: sale con la 1.0.8.** Liber lo notó en su teléfono con la 1.0.7: en «Detalle del registro» la
fotografía se ve chica y tocarla no hace nada. Pidió sumarlo al paquete de la 1.0.8. Va en la misma rama que el informe
del día (`informe-del-dia`), que junta lo de la 1.0.8. Lo decidido va en D358; la mejora, en M578.

**Qué cambió.**
- `js/registros.js`: en el detalle, la fotografía es un botón («Ver la fotografía en grande», con «Ver en grande»
  debajo) que abre el visor de Fotografías encima de la ficha.
- `js/galeria.js`: `abrir(r, op)`; con `op.desdeDetalle`, sin «Ver detalle».
- `css/estilos.css`: `.revision-foto-boton` y `.revision-foto-lupa`.
- `pruebas/prueba.py`: cuatro comprobaciones en el recorrido de Fotografías: «Ver en grande» en la ficha; tocarla abre
  el visor con «Descargar» y sin «Ver detalle»; al cerrarlo se vuelve a la ficha con el foco en la fotografía; desde
  Fotografías sigue «Ver detalle».
- El manual del personal (sección 8, «El detalle»), `docs/DECISIONES.md` (D358) y `docs/MEJORAS.md` (M578).

**Verificación.**
- En el navegador, en tamaño de teléfono (375 × 812), con los datos de demostración y un árbol con fotografía: la ficha
  enseña la fotografía con «Ver en grande»; al tocarla se abre a todo el ancho, con sus datos y «Descargar»; la × regresa
  a la ficha.
- Prueba completa por tramos, junto con el bloque 277: las cuatro comprobaciones nuevas de la foto grande, en el tramo 1,
  pasan (659 de 659). `pruebas/auditoria.py`: 154 comprobaciones, 0 hallazgos.

## Bloque 277 — Filtros en el teléfono: los periodos en un renglón y «Más filtros» corto y plegado (09-12-2026)

**Sin versión nueva: sale con la 1.0.8.** Liber, en su iPhone: en Supervisión los cinco botones de periodo se veían muy
apretados («Un periodo» en dos renglones) y el acordeón decía «Más filtros: quién registró, tipo de jornada, programa,
alcaldía e institución». Pidió sólo «Más filtros». Después mandó la misma pantalla de Registros: lo mismo, y además
«Más filtros» le salía desplegado. Va en la rama `informe-del-dia`, con lo demás de la 1.0.8. Lo decidido va en D359;
la mejora, en M579.

**Qué cambió.**
- `css/estilos.css`: `.chips.chips-periodo` (Jornadas, Registros, Fotografías) y `.chips.chips-cinco` (Supervisión)
  en flex: cada periodo del ancho de su texto, en una línea, y lo que sobra se reparte; 6 px entre botones. Con una
  sola clase, la regla general `.chips` (más abajo en el archivo) la ganaba: por eso van con las dos. El bloque es igual
  al de `.jornada-marcas` y la auditoría de estilos pide unirlos: van en una sola regla.
- `js/util.js`: `textoMasFiltros(n)`: «Más filtros» o «Más filtros (n)».
- `js/supervision.js`, `js/jornadas.js`, `js/registros.js` y `js/filtros.js` (Fotografías y las demás listas con la
  zona de filtros): el resumen del acordeón con esa función, en lugar de la lista de lo que ofrece o de lo elegido.
- `js/app.js`: `mostrarVista` pliega los «Más filtros» de la sección a la que se entra. Al abrir la app ya salían
  plegados; lo que Liber vio es que, abierto una vez, seguía abierto al volver (la app sigue en memoria en el teléfono).
- `pruebas/prueba.py`: las nueve comprobaciones que esperaban el texto largo esperan «Más filtros» o «Más filtros
  (1)»; nuevas: a 390 y a 360 px, los periodos de Supervisión, Registros y Jornadas en un renglón, y «Más filtros» de
  Registros, abierto a mano, plegado al volver a la sección.
- `docs/DECISIONES.md` (D359), `docs/MEJORAS.md` (M579) y `docs/manual/manual-personal.html`: en Registros, que el
  plegado dice cuántos hay elegidos («Más filtros (2)») y que las fichas dicen cuáles; lo que hay dentro de «Más
  filtros» no cambia. Las capturas y los PDF de los manuales se toman otra vez al armar la 1.0.8.

**Verificación.**
- Con un navegador limpio en tamaño de iPhone (393 × 852) y de un Android angosto (360 × 780), con los datos de
  demostración: los periodos de Supervisión, Registros, Jornadas y Fotografías en un renglón, de 46 px de alto como
  máximo; «Un periodo» en una línea. El acordeón dice «Más filtros» y, con una alcaldía elegida, «Más filtros (1)» con
  la ficha arriba. En Registros, abierto a mano, se va a Supervisión y se vuelve: plegado, con la alcaldía aún elegida.
- Tramo 43 (la misma zona de filtros en todos los módulos): 19 comprobaciones, 0 fallas.
- `pruebas/auditoria.py`: 154 comprobaciones, 0 hallazgos (la primera vez, uno: el bloque repetido de `.jornada-marcas`).
- Prueba completa por tramos (`pruebas/por_tramos.py`, 45 min): 88 tramos, 1605 comprobaciones, 4 fallas, todas de
  pruebas que esperaban lo de antes: el texto largo de «Más filtros» (tramos 1 y 39) y los atajos de ancho igual
  (tramo 1). Ahora esperan «Más filtros», «Más filtros (1)» con la ficha de lo elegido, la caja «Quién registró»
  dentro del acordeón y los atajos en un renglón. Corridos otra vez, los tramos 1 y 39: 675 de 675.

## Bloque 278 — La 1.0.8 sin los folios del inventario: la carga masiva lista para el histórico (10-12-2026)

**Versión 1.0.8.** La tabla del último número por UGA del inventario va a tardar, y con ella la renumeración de los
folios que iba en la 1.0.8. Liber pidió entregar ya lo demás para que el SIA lo instale (D361): el informe del día
(bloque 275), la fotografía del detalle en grande (276), los filtros en el teléfono (277) y, de este bloque, la carga
masiva lista para el histórico de Reforestación Urbana (D360) y, pedida por Liber el 11-12, «Ayuda y manual»: el manual
en PDF y un correo de contacto para todas las cuentas (D362). Los folios y la renumeración de todos los registros van
en una segunda entrega; el histórico se carga cuando el área confirme el guayabo, sin esperarla.

**Qué cambió.**
- `js/carga.js`: `MAX_RENGLONES` de 5,000 a 6,000; al guardar una carga con datos de prueba, anota sus jornadas en
  `SRP.ref`.
- `js/referencias.js`: `SRP.ref.cargas`, `anotarCargas` y `institucionDeCarga`: la institución de una jornada de carga
  masiva, de las jornadas del teléfono (anotadas al abrir y al cargar) o de lo enviado en memoria.
- `js/permisos.js`: `alcanza`, en el alcance «de la institución», toma para el árbol de una carga la institución de su
  jornada, antes que la de quien lo capturó.
- `servidor/src/modulos/srp/permisos.ts`: `alcanceSql` lo pide a la base con la jornada del árbol
  (`COALESCE` de la institución de la jornada de carga y la regla de antes); `autoresDeCarga`, para la regla en memoria.
- `servidor/src/modulos/srp/recepcion-apoyo.ts`: `autoresDe`, en un árbol de una carga, da a quien responde de él la
  institución de su jornada: editar, eliminar, restaurar, sustituir, mover y la fotografía siguen la misma regla.
- Pruebas:
  - `servidor/pruebas/permisos.test.js`: dos jornadas de carga subidas por la Administración, una de la
    institución A y otra de la Secretaría, con su árbol cada una; la regla de la aplicación (`js/permisos.js` en
    su contexto, con `institucionDeCarga`) frente a la del servidor con árboles de carga; lo que consulta cada
    cuenta, y los nombres que ve la dirección de A (también la Administración, que subió su carga).
  - `servidor/pruebas/cargas.test.js`: la coordinación de la institución del archivo ve los árboles y su jornada
    y edita uno; la de la Secretaría no ve ninguno y no puede editarlo. Su limpieza aplaza la revisión de llaves
    antes de quitar las cuentas, como la de permisos: con cuatro cuentas, borrarlas a la vez chocaba con la llave
    de quién cambió cada contraseña y dejaba los datos de la prueba en la base local.
  - `pruebas/prueba.py`: la plantilla con listas hasta el renglón 6001 y «6,000 renglones» en sus
    instrucciones; después de cargar, la coordinación de la institución de la jornada alcanza sus tres árboles y
    la de la Secretaría ninguno, también al abrir otra vez.
- «Ayuda y manual» (D362):
  - `js/ayuda.js` (nuevo): la ventana; el manual del personal para todos y el de la Administración para ella, pedidos
    con la marca de la versión y entregados como los reportes (compartir en el teléfono, descargar en la computadora),
    con la versión en el nombre del archivo; el correo con su enlace y «Copiar el correo»; los mensajes, dentro de la
    ventana.
  - `index.html`: la opción del menú de la cuenta, la tarjeta «Ayuda y manuales» de Configuración (con su resumen: si
    ya hay correo de contacto) y la ventana `dlg-ayuda`; `js/app.js`, `js/configuracion.js`, `css/estilos.css`.
  - `js/config.js`: `AYUDA`, con la ruta de los dos manuales y `CORREO`, vacío hasta que Liber lo dé.
  - `herramientas/preparar_produccion.py`: copia los dos PDF a `docs/manual/` de la copia y revisa que sean los que pide
    la configuración; `pruebas/auditoria.py` le da los manuales a su clon de prueba.
  - `pruebas/prueba.py`: tramo nuevo (ctx106): el cabo abre la ayuda desde su menú y descarga el manual del personal (el
    mismo PDF del proyecto, con la versión en el nombre), sin el de la Administración ni el apartado del correo; con
    correo, su enlace con la versión en el asunto y «Copiar el correo»; la Administración global la abre desde
    Configuración con los dos manuales; sin señal, la ventana dice que hace falta y el botón vuelve a quedar listo.
    La de Configuración cuenta siete tarjetas.
- `docs/manual/manual-administracion.html`: «Hasta 6,000 renglones», que los árboles de una carga los ven la
  coordinación y la dirección de su institución, y la tarjeta «Ayuda y manuales»; `docs/manual/manual-personal.html`,
  «Ayuda y manual» en el botón de la persona.
- `VERSION`, las 66 marcas de `index.html`, la etapa de `js/config.js` y el README; `docs/ALINEACION-SIA.md`,
  `docs/FASE2-Y-TRASPASO.md`, `docs/PLAN-TRASPASO-SIA.md` y `servidor/README.md`, al día con la 1.0.8; D360, D361,
  D362, M580 y M581.

**Verificación.**
- `npm test` en `servidor/`: 129 de 129 (eran 128: entra la de la carga por institución). La base local quedó como
  estaba (18,359 árboles, ninguna carga ni cuenta de prueba); antes se quitaron a mano los restos de dos corridas
  cuya limpieza falló, con la misma lógica de la prueba.
- `pruebas/auditoria.py`: 154 comprobaciones, 0 hallazgos.
- Prueba completa por tramos (`pruebas/por_tramos.py`), con «Ayuda y manual»: 89 tramos, 1,614 comprobaciones, 0 fallas
  (antes de la ayuda, 88 tramos y 1,606). El primer tramo se detuvo una vez por tiempo, a mitad de la corrida, sin
  ninguna falla; solo, pasó sus 659 en 7 minutos, como siempre. El tramo de la ayuda pasa también en WebKit.
- Los dos manuales, rehechos con la 1.0.8 (38 y 24 páginas): «Versión del sistema: 1.0.8», las capturas nuevas y
  «Ayuda y manual» en el menú de la cuenta.
- El paquete (`C:/sia-rev/tmp/b278/srp-sia-1.0.8`, 129 archivos): la actualización sobre `3cf4f91` aplica limpio, deja
  los 22 archivos del módulo idénticos a `backend/completos/` y se deshace; `npm ci`, typecheck y build. La prueba de
  conexión con su `app/`: 153 de 153 (una corrida anterior se detuvo una vez esperando un envío, y al repetirla pasó).
  El ensayo de instalación con `--anterior` la 1.0.7: 94 de 94, y la base local quedó idéntica. La primera corrida se
  detuvo en el paso del catálogo de especies: estaba escrito para la 1.0.7, que agregaba especies, y sin especies
  nuevas no tenía clave que probar. `pruebas/ensayo_instalacion.py` ahora comprueba en ese caso que el guion no cambia
  nada sobre lo que tiene el SIA y sigue.
- La entrega en `srp-sia` (commit `8f0b093` encima de la 1.0.7, etiqueta `entrega-2026-12-11`), con el visto bueno de
  Liber el 11-12-2026, bajada otra vez de GitHub por su etiqueta en dos copias (con y sin conversión de saltos de
  renglón): 129 de 129 archivos con su suma e idéntica a la carpeta del paquete. Va sin correo de contacto en «Ayuda y
  manual» (`SRP.CONFIG.AYUDA.CORREO` vacío): ponerlo después pide otra versión de la aplicación. El correo para Marcos
  lo manda Liber.

## Bloque 279 — El Guayabo japónico fuera de la paleta, y los 20 guayabos del histórico (15-12-2026)

**Sin versión nueva: entra en la 1.0.9.** Liber mandó la última versión del catálogo de especies: sólo cambia la paleta
vegetal de ESP-0059, *Psidium cattleyanum*, de «Sí» a «No». Al revisarla salió que los 20 *Psidium cattleianum* del
histórico, que esperaban confirmación del área para darse de alta como ESP-0084, son esa misma especie con la grafía
anterior (D363).

**Qué cambió: el catálogo (rama `catalogo-2026-12-15`).**
- `originales/catalogo_especies_recibido_15_12_2026.xlsx`, tal como llegó (sha256
  `66228539300cf6f21be33309b56065211847c3aa1cc6e387cdd1915c4ae6ebb3`). Comparado celda por celda con el del 04-12-2026:
  una celda distinta.
- Fuente nueva: `originales/16._Registro_plantaciones_catalogos_15_12_2026.xlsx` (sha256
  `df48d256398aad45f2d01cedea6e3e0817db62b089e7d792fb4f11cf6116cf3e`). Es el recibido, con los textos y la cuenta de
  `paleta_vegetal` al día en «diccionario_datos» y «catalogos», que seguían diciendo 76 y siete: la aplicación publica
  esas hojas al descargar el catálogo. La hoja «especies» es idéntica a la recibida.
- Cuentas: 83 especies; 75 de la paleta y 8 fuera; fruto 17 «Sí» y 66 «No». La siguiente clave sigue en ESP-0084.
- `herramientas/generar_especies.py` (fuente y versión 2026-12-15), `assets/catalogos/catalogo-especies.js` regenerado,
  el README, `datos/MAPEO-CAMPOS.md` y `datos/esquema.json` → `datos/DICCIONARIO-DATOS.md`.
- El comentario de `srp.especies.paleta_vegetal` en la base sigue diciendo «Sí en las 76 del catálogo original»: se deja
  para no meter un cambio de base en la próxima entrega, como el de «79 de arranque» (bloque 273).
- Un teléfono con datos de prueba ya sembrados conserva la paleta que tenía: el catálogo nuevo se ve al restablecerlos.
  Con datos reales manda el servidor.

**Qué cambió: el histórico (rama `carga-historicos`, puesta al día con la 1.0.8).**
- `herramientas/normalizar_historico.py`: *Psidium cattleianum* → *Psidium cattleyanum* en `NOMBRES_ANTERIORES`.
- Archivo para la carga del 15-12: 5,239 árboles (SEDEMA 3,738 y Green Cover 1,501), 16 fuera y ninguno en espera. Son
  los 5,219 del 10-12, idénticos renglón por renglón, más los 20. `docs/CARGA-HISTORICOS.md` al día.

**Pruebas que cambiaron.** `pruebas/prueba.py` (ocho fuera de la paleta y el libro del 15-12),
`servidor/pruebas/datos.test.js` (8 fuera) y `pruebas/ensayo_instalacion.py`: si la entrega edita una especie y no
agrega ninguna, el paso del catálogo se detenía porque buscaba una clave nueva. Ahora hace el cambio como la
Administración, desde Catálogos, y comprueba que el catálogo queda igual que los datos de arranque y con su renglón en la
bitácora.

**Verificación.**
- `pruebas/por_tramos.py`: 89 tramos, 1,614 comprobaciones, 0 fallas. `pruebas/auditoria.py`: 154, 0 hallazgos.
  `npm test` en `servidor/`: sin fallas.
- El ensayo de instalación, con un paquete desechable (el 1.0.8 con los datos de arranque de hoy) y `--anterior` la
  1.0.7: 96 de 96. La edición quedó como «ESP-0059 Campos: paleta_vegetal» y la base local, idéntica.
- El archivo del histórico: 5,239 renglones listos, 0 errores y 0 avisos en la revisión. Cargado de verdad en la base
  local en 34 segundos, 198 jornadas, 20 árboles en ESP-0059, todos con folio y UGA; volver a subirlo los reconoce;
  deshecho, la base quedó con los mismos conteos y secuencias.

**Qué falta.** En el SIA, que la Administración ponga «No» en la paleta de ESP-0059 (Catálogos › Especies) y, con la
1.0.8 o la entrega que la incluya, subir el histórico.

## Bloque 280 — Lo que se reportó en campo, y todo lo acumulado en la 1.0.9 (15-12-2026)

**Versión 1.0.9.** Una brigada reportó con la 1.0.7 cuatro fallas: los árboles «desaparecen» (tenía 21 y veía 1), el mapa no
acerca lo suficiente y el GPS manda el punto lejos, al buscar una especie sale otra, y a veces la app no deja entrar. Las
tres primeras se reprodujeron antes de corregir. Liber pidió mandar todo lo acumulado en una sola entrega: la 1.0.9 junta
la 1.0.8, que no llegó a instalarse, el catálogo del 15-12-2026 y la carga de históricos (bloque 279) y este bloque (D364).
Los folios del inventario y el correo de contacto van en la segunda entrega.

**Qué cambió.**
- `js/remoto.js`: si lo enviado no llega al abrir, se vuelve a pedir solo (10, 20, 40 y 60 segundos, al volver a la app o
  la señal, después de un envío y con «Traer ahora»), por tramos de 500; guarda en el teléfono los árboles propios de la
  jornada abierta donde se registra, y la jornada; al cerrar sesión descarta lo que venía en camino. `cargar({ deNuevo })`
  espera la descarga en curso y trae otra vez.
- `js/jornada-activa.js`, `js/conexion.js`, `js/jornadas.js`, `js/informe-dia.js`, `index.html`, `css/estilos.css`: la
  cuenta que dice «en este teléfono», la franja «Todavía no llega lo enviado», la pastilla «Incompleto», y cerrar la
  jornada, su reporte y el informe del día con la cuenta a medias, que avisan o esperan.
- `js/servidor.js`, `js/envio.js`, `js/config.js`: 60 segundos para lo que sube y 100 para lo que baja.
- `js/cola.js`: `soltarEnviado` (antes `soltarAjenas`): al cerrar sesión sale del teléfono todo lo ya enviado, también la
  jornada propia, y sólo se queda lo que espera envío. Lo encontró la prueba de conexión.
- `index.html`, `js/app.js`: «Mostrar contraseña» al entrar (`verClave`, la misma de la pantalla de cambiarla); empieza
  oculta cada vez. Lo pidió Liber al conocer la causa.
- `js/carga.js`: después de cargar un archivo o de deshacer una carga se trae todo otra vez. Antes, si en ese momento
  venía una descarga en camino, la lista podía seguir enseñando una carga ya deshecha hasta la siguiente actualización.
- `js/mapa.js`: acercamiento hasta 22; el mapa sigue a la lectura del GPS salvo que la persona lo haya arrastrado; una
  ubicación de más de ±100 m no coloca el árbol.
- `js/referencias.js`, `js/formulario.js`: al buscar, primero la especie que se llama como lo escrito.
- `js/sesion.js`, `js/app.js`, `servidor/src/modulos/srp/acceso.ts`: la app reintenta cuatro veces si el servidor está
  ocupado y lo dice; lo que no es del correo ni de la contraseña no los marca en rojo; el mensaje de una entrada fallida
  avisa de la espera de 15 minutos tras cinco intentos.
- `js/demostracion.js`, sólo en la versión de prueba: «Quitar datos de demostración» espera a que acabe el envío simulado
  que esté en curso. Si no, el envío volvía a escribir al final lo que ya se había quitado.
- `js/jornada-activa.js`: dos toques en «Cambiar de jornada» abren la ventana una sola vez. Con el teléfono lento, el
  segundo la volvía a abrir encima del formulario. Es de antes; salió en la prueba completa, con la máquina cargada.
- Pruebas:
  - `pruebas/prueba.py`: tramo nuevo (ctx107) con el mapa, el GPS, la ubicación aproximada, la búsqueda,
    «Mostrar contraseña» y el doble toque. En los tramos 29, 42 y 44, las esperas fijas que fallaban con
    la máquina cargada pasan a esperar a que la página termine.
  - `pruebas/ensayo_instalacion.py`: el puerto de la base se elige con `SRP_ENSAYO_PUERTO`.
  - `pruebas/prueba_conexion.py`: entrada con el servidor ocupado; «Lo enviado que no llega al abrir»; lo que queda en el
    teléfono al cerrar sesión. Los puertos y la base se eligen con variables, para no chocar con otra corrida.
  - `servidor/pruebas/acceso.test.js`: el mensaje nuevo, con los intentos y los minutos de los parámetros.
- Los dos manuales, rehechos con la 1.0.9 (38 y 25 páginas): «Si ve menos árboles de los que registró», la ubicación
  precisa, el acercamiento del mapa y qué hacer si no deja entrar.
- `VERSION`, las marcas de `index.html`, la etapa de `js/config.js` y el README; `docs/ALINEACION-SIA.md`,
  `docs/FASE2-Y-TRASPASO.md`, `docs/PLAN-TRASPASO-SIA.md` y `servidor/README.md`, al día; D364 y M583 a M587.

**La entrada, con lo que respondió el SIA.** Revisó sus registros en sólo lectura. Una persona falló cuatro veces, al quinto
intento su cuenta quedó en espera 15 minutos, como está previsto, y siguió intentando más de veinte veces; entró en cuanto
se cumplieron. El mensaje de antes no decía nada de la espera: el nuevo la explica siempre, sin decir si ése es el caso,
que es también lo que sugirió el SIA. Su servidor no rechazó a nadie y no cambió ningún límite. «Los saca» era abrir la app
en navegadores distintos, cada uno con su sesión: el manual del personal lo explica.

**Verificación.**
- Prueba completa por tramos (`pruebas/por_tramos.py`), con el código final: 90 tramos, 1,626 comprobaciones, ningún tramo
  detenido y 1 falla, en el tramo 8 (datos de demostración). Se reprodujo a propósito, con 25 registros a medio enviar:
  falla sin el arreglo de `js/demostracion.js` y pasa con él. Los tramos que usan esa función se repitieron solos: sin fallas; el 29, la primera
  vez, leyó Supervisión antes de que calculara, y con la espera por condición pasa.
- De las dos corridas completas anteriores, una se detuvo en el tramo 1 (simulaba un GPS de ±139 m, que con la regla nueva
  ya no coloca el árbol: pasa a ±95 m) y en el 44, y la otra en el 42 y el 44. El 42 y el 44 se compararon con el código de
  antes, alternados, y también fallaban: era la lentitud de la máquina. De ahí salieron el arreglo del doble toque, que se
  probó sin él y con él, y las esperas por condición.
- `pruebas/prueba_conexion.py`: 164 comprobaciones, 0 fallas. `pruebas/auditoria.py`: 154, 0 hallazgos.
- `npm test` en `servidor/`: 129 de 129; typecheck sin errores.
- El paquete 1.0.9 (129 archivos, actualización sobre `3cf4f91`, el `main` del SIA): toca sólo `acceso.ts`, `permisos.ts` y
  `recepcion-apoyo.ts`; typecheck y build sin errores. El ensayo de instalación con `--anterior` la 1.0.7: 96 de 96, en una
  base temporal aparte. La conexión con su propia `app/`: 167 de 167. `db/`, `deploy/` y `servidor-web/`, idénticos a la 1.0.7.

**La entrega.** Con el visto bueno de Liber, el paquete está en `SedemaOficina/srp-sia` desde el 15-12-2026: commit
`429af1c`, etiqueta `entrega-2026-12-15`. Bajado otra vez: 129 de 129 sumas, idéntico a lo ensayado, y la actualización
aplica limpio sobre `3cf4f91`.

**En GitHub.** La prueba completa sobre `8ec7b1c`, con el arreglo de `js/demostracion.js`: 90 tramos, 1,626 comprobaciones,
0 fallas.

**En el SIA (16-12-2026).** El SIA instaló la 1.0.9. Comprobado desde fuera, sin cuenta: los 80 archivos de la aplicación
publicada son idénticos al paquete, y en el repositorio del SIA lo son los 22 del módulo. Una entrada fallida a propósito
respondió el mensaje nuevo, que sólo manda el servidor de esta versión. El histórico se cargó ese día: 5,239 árboles en 198
jornadas (`docs/CARGA-HISTORICOS.md`).

**Qué falta.** En una entrega posterior, los folios del inventario. «No» en la paleta de ESP-0059, puesto por Liber en el SIA el
16-12-2026; el correo de contacto va en la 1.0.10.

## Bloque 281 — La entrada nueva, con la meta y el correo de soporte (16-12-2026)

Liber eligió la opción B de tres muestras y aprobó la frase de la meta (D365).

- `index.html`, `css/estilos.css`, `js/app.js`: la ventana con un formulario a la vez (`pasoAcceso`), la meta, «Mostrar
  contraseña» en una casilla, también al cambiar la temporal, y el correo en «¿No puede entrar?», con «Copiar correo».
- `herramientas/ciudad_entrada.py` (nuevo) arma `assets/ciudad-entrada.png` con el contorno de la capa de UGA.
- `js/ayuda.js` y `js/config.js`: el correo de soporte, que dio Liber, en la entrada y en «Ayuda y manual».
- `pruebas/prueba.py`: la entrada en cuatro tamaños. Además, la prueba completa de GitHub sobre `main` falló en el tramo 83:
  buscaba un cruce sólo en la primera calle de la lista, que con los datos de demostración de ese día es una autopista
  sin cruces. Era de la prueba, no de la aplicación: ahora busca en todas.

## Bloque 282 — El correo de las cuentas, apagado (16-12-2026)

Las pantallas que necesita el servidor del correo que escribe el SIA, con el contrato que mandó el 13-12-2026 (D368).

- `js/correo-cuentas.js` (nuevo), `index.html`, `js/app.js`: «¿Olvidó su contraseña?» y «Tengo un código».
- `js/usuarios.js`: la casilla «Enviar invitación por correo» del alta y «Enviar invitación» en la tuerca.
- `js/config.js`: el interruptor `AUTENTICACION.CORREO_CUENTAS`, en `false`.
- Pruebas: en `pruebas/prueba.py`, un tramo nuevo (ctx108) contra un servidor simulado con cada respuesta del contrato, y
  apagado; salió de ahí que con el servidor ocupado se decía «sin conexión». En `pruebas/prueba_conexion.py`, Usuarios con el
  servidor de hoy, que no conoce la invitación y regresa la temporal de siempre, y con las respuestas del contrato.
- `servidor/` no cambia.

## Bloque 283 — Nombres y cargos, escritos igual (16-12-2026)

`js/usuarios.js` (`nombrePropio`, `cargoNormal`, `cargosUsados`), `index.html` y `css/estilos.css`: la regla que aprobó Liber
(D366), con «Se guardará así: …» y los cargos que ya hay como propuesta. Sólo en la aplicación.

## Bloque 284 — «Carga de históricos» (16-12-2026)

`js/referencias.js` (`quienRegistro`) y todo lo que enseña, agrupa o filtra por quién registró: indicadores, Supervisión,
Registros, Jornadas, Fotografías, Usuarios, el informe del día, los informes, Excel y el reporte (D367). Los datos, los
permisos y la bitácora no cambian.

## Bloque 285 — La versión 1.0.10 (16-12-2026)

**Versión 1.0.10.** Sólo la aplicación y los manuales: ni el servidor ni la base cambian. `VERSION`, las marcas de
`index.html`, la etapa de `js/config.js`, el README y los documentos; D365 a D368 y M588 a M591; los dos manuales, rehechos.
Con permiso de Liber se apagó la página de prueba de GitHub: juntar en `main` ya no publica nada.

**Verificación.**
- La aplicación completa, en 91 tramos: 1,635 comprobaciones, una falla y un tramo detenido, los dos de la prueba: contaba dos
  confirmaciones en `js/usuarios.js` y «Enviar invitación» es la tercera, y en Supervisión esperaba un tiempo fijo que no
  alcanza con la máquina ocupada; ahora espera la tabla. Los dos tramos, repetidos: 659 de 659 y 7 de 7.
- La conexión: la primera corrida falló porque el servidor responde `NO_EXISTE` igual si falta la cuenta que si falta la ruta;
  «Enviar invitación» ahora revisa si la cuenta sigue en la lista. Después, 167 de 167, y 170 de 170 con la `app/` del paquete.
- El módulo, 129 de 129, y typecheck sin errores; la auditoría de consistencia, 154 sin hallazgos; la de estilos, 0.
- El paquete 1.0.10 (87 archivos en el manifiesto): sólo `app/`, 18 archivos cambian y 2 son nuevos, y `manual/`. El ensayo, con el
  paquete de la 1.0.9 y esta `app/` encima, en una base temporal: 96 de 96. En el navegador, el paso de la 1.0.9 a la 1.0.10,
  sin red y de regreso, sin errores.

**Entrega.** Subida a `srp-sia` el 16-12-2026, con la etiqueta `entrega-2026-12-16`, y comprobada al bajarla.

**Qué falta.** Que el SIA la instale. En el SIA, corregir los nombres y cargos de las cuentas
que ya están, abriéndolas y guardándolas. En la versión siguiente, encender el correo de las cuentas con el servidor del SIA y
poner la regla de nombres en `cuentas.ts`. Los folios del inventario, cuando responda su equipo.

## Bloque 286 — Quién plantó y el reporte opcional (17-12-2026)

Rama `version-1.0.11`. Dos cambios que pidió Liber y aprobó con capturas (`docs/propuestas/instituciones/`).

**Qué se construyó.**
- **La Coordinación de la Secretaría consulta todo y modifica lo suyo** (D369). `consulta: 'todos'` en el perfil de la
  Coordinación cuando su institución es la Secretaría (`js/permisos.js`, `permisos.ts`); `SRP.permisos.ve`/`alcanceVista` y
  `ve` del servidor sirven para consultar, y `alcanza`/`puede` siguen decidiendo lo que se modifica. `alcanceSql` lo aplica a
  jornadas, árboles, fotografías y nombres de cuentas. «Qué atender» sólo le pide lo que puede atender.
- **Quién plantó** en Supervisión (grupos cerrados de inicio, al tocar una institución queda lo suyo), la barra y la lista
  con porcentajes en Registros, y la etiqueta de color de cada institución en las tarjetas de Registros y de Jornadas, sólo
  para quien ve más de una institución. Reemplaza la tabla «Por institución» de Supervisión; los informes PDF y Excel
  conservan su desglose.
- **El reporte de la jornada es opcional** (D370): tres pasos (Registrar, Cerrar, Revisar), sin «Sin reporte todavía» en
  tarjetas, filtros ni «Qué atender», ni por persona en Supervisión; «Generar reporte» sigue en la ficha, como botón secundario.
  El teléfono suelta la jornada cerrada sin reporte al día siguiente de cerrarla. El informe del día dice «sin generar».

**Pruebas.** Permisos del servidor con la regla nueva y una prueba propia de «consulta sí, modificación no»; la de cargas
(D360) cambia: la Secretaría ahora consulta lo de otra institución. En la aplicación, los tramos que daban por hecho el
reporte obligatorio, los cuatro pasos y la tabla «Por institución» se ajustaron a lo aprobado.

**Versión 1.0.11 (18-12-2026).** `VERSION`, las marcas de `index.html`, la etapa de `js/config.js`, el README y los dos manuales,
rehechos con la aplicación nueva. Paquete armado en `servidor/local/srp-sia` (91 archivos en el manifiesto): `app/`, `manual/` y
`backend/srp-1.0.10-a-1.0.11.diff` con `permisos.ts` y `cuentas.ts` completos; el diff se aplicó sobre el módulo de la 1.0.10 y
dejó los dos archivos idénticos. A diferencia de la 1.0.10, **esta versión sí toca el backend**: antes de entregar hay que
avisar a Marcos y, si el `git apply --check` falla en su `sia-backend`, pedirle esos dos archivos. Sin subir a `srp-sia` todavía.

## Bloque 287 — «Más filtros» a todo el ancho (19-12-2026)

Rama `claude/filtros-ancho-1af485`. **Aprobado por Liber con capturas el 20-12-2026.** Lo decidió el 18-12-2026: en computadora, «Más filtros» de Supervisión, Jornadas y
Registros se veía a poco más de media pantalla (44rem, el ancho de un formulario) y sus listas se partían en dos o tres renglones.

**Qué cambió** (sólo `css/estilos.css` y una clase en `index.html`; nada en `js/`).
- **El panel va a todo el ancho de la vista** desde 1024 px, con el tope de las pantallas de tabla (78rem, 1248 px). La regla 3
  del sistema de ancho dice ahora eso en lugar de «los filtros miden lo que un formulario».
- **Cada lista pide 8rem en lugar de 9rem** (`.filtros-listas`), y su `min-width` de `.campo-corto` ya no estorba dentro de la
  rejilla. Así las seis listas de Registros caben en un renglón desde 1024 px; las cinco de Supervisión y Jornadas también.
  Desde y Hasta conservan su mínimo de 9rem.
- **Jornadas, opción C**: el buscador, «Pendientes» y los cuatro periodos en un solo renglón (`.filtros-con-buscador`, una fila
  flexible que se parte sola). Cuando no caben, por debajo de unos 1100 px, los periodos bajan a su renglón (opción B), sin
  agregar otro corte de ancho a la hoja. Los renglones de «Un día» y «Un periodo» van debajo, con el mismo espacio de 16 px.
- **Supervisión y Registros**: sólo el ancho; su primer renglón ya estaba bien. **En el teléfono no cambia nada.**

**Revisado** en el navegador a 1024, 1090, 1110, 1280 y 1920 px y a 375 px, con capturas de antes y después para Liber.
`pruebas/auditoria_css.py`: 0 hallazgos.

**Prueba nueva** (ctx110, tramo 93 si se une con la de selección de texto): el panel mide lo mismo que su zona de filtros y
entre 900 y 1248 px a 1024, 1280 y 1920 px, con sus listas en un renglón; en Jornadas, el primer renglón junto a 1110 px o más y
los periodos debajo a 1090 y 1024 px; «Un periodo» abre debajo; en el teléfono, listas de dos en dos y nada se sale de lado.


## Bloque 288 — Los bosques urbanos, y con ellos los filtros, la selección de texto y «Mi cuenta» (20-12-2026)

Rama `bosques-urbanos` (D371, `docs/PLAN-BOSQUES-URBANOS.md`). **Versión 1.0.12**, sobre la 1.0.11 que el SIA tiene instalada.

**Qué se hizo, en ocho piezas.**
1. La base: tabla `srp.bosques` con los 13 polígonos, `bosque_id` en árboles y en áreas, `area_id` en jornadas, la función
   `srp.bosque(lat, lng)` y los disparadores que deducen el bosque del punto. Dentro de un bosque el árbol no recibe calle
   (`calle_estado = 'bosque'`).
2. Los datos de los 13 polígonos (`originales/bosques_urbanos_shp.zip`, con `herramientas/generar_bosques.py`).
3. La migración de la base ya instalada: `servidor/db/srp/migracion-2-bosques.sql` (guiones 11, 12 y 13 en una transacción).
4. El servidor: el área con su bosque (validado), el área en la jornada, los bosques sin polígono en `GET /catalogos` y el área-bosque
   que sólo planta Reforestación Urbana.
5. La aplicación: «Bosque urbano» al agregar un área, el área en la jornada y en su reporte, «Por bosque» en Supervisión, informe y
   CSV, y el aviso en «Qué atender».
6. La versión de prueba: la capa ligera de los bosques, la derivación en el navegador y la calle apagada.
7. Las pruebas: SQL y JavaScript dan el mismo bosque en los 13 polígonos; permisos de `srp_api`; y `pruebas/ensayo_migracion.py`,
   que instala la 1.0.11 desde su commit, le aplica la migración y compara la huella del esquema con la de una instalación nueva
   (609 renglones cada una, sin diferencias).
8. Esta: manuales, versión y paquete.

**Lo que se unió en la misma entrega** (Liber, 20-12-2026: «las tres»): los filtros a todo el ancho (bloque 287), la selección de
texto en listas (`SRP.util.esSeleccion`) y **«Mi cuenta»**, nueva, aprobada por Liber con captura el 20-12-2026: primera opción del
menú de la persona, datos sólo para leer, con «¿Algún dato está mal?» y «¿Olvidó su contraseña?». Sólo aplicación: no toca el
servidor.

**Lo que se corrigió al unir.** La suite larga del navegador dio una falla: la opción nueva del menú de la cuenta no llevaba icono
(la prueba pide uno por opción); ahora lleva el de la persona. Y la prueba de validación de catálogos del servidor cargaba
`js/util.js` sin documento: ahora recibe uno vacío, porque `util.js` escucha el puntero para distinguir un clic de una selección.

**Documentos.** Los dos manuales, con «Mi cuenta», «Áreas y bosques urbanos» (Administración) y «Por bosque» (Supervisión), rehechos
con la 1.0.12; `DICCIONARIO-DATOS.md` y `MAPEO-CAMPOS.md` con los campos nuevos (`desde_migracion: 2`); D371 en `DECISIONES.md`.

**El paquete** (`servidor/local/srp-sia-1.0.12`, 94 archivos en el manifiesto, sin subir a `srp-sia` todavía): `base/` con la
migración, `app/`, `manual/` y `backend/` con tres archivos del módulo (`catalogos.ts`, `errores.ts` y `recepcion-jornadas.ts`). El
diff se armó contra `sia-backend` `6130b38` (el `main` de hoy), aplica limpio, deja los tres archivos idénticos a los completos, se
revierte limpio y pasa `npm run typecheck` en una copia desechable. **Esta entrega toca la base y el backend: antes de entregar hay
que avisar a Marcos** (la migración va primero, luego el backend, luego la aplicación).

**Pruebas.** `npm test` del servidor: 13, 8, 107, 3 y 4 pruebas en verde (las seis corridas del script); auditoría de consistencia,
152 comprobaciones sin hallazgos; auditoría de la hoja de estilos, sin hallazgos. **Suite larga del navegador (`pruebas/prueba.py`): 1,662
comprobaciones, 0 fallas** (la primera corrida sobre lo unido dio una, el icono de «Mi cuenta», ya corregida; dos corridas se cortaron por
el navegador, no por la aplicación).

**Pendiente fuera del código.** Marcos debe borrar con SQL con guarda las dos instituciones que se dieron de alta por error en
producción («Bosque de Chapultepec» y «Bosque de San Juan de Aragón»; sin cuentas, desactivadas); Liber debe revisar el catálogo de
especies de los bosques; y falta saber si `territorio` ya trae una capa de bosques.

## Bloque 289 — El correo de las cuentas, encendido (22-12-2026, 1.0.13)

- **Qué.** `CORREO_CUENTAS` en true (D372). Ante CORREO_BLOQUEADO al invitar se muestra sólo el mensaje del servidor. Texto de
  «Mi cuenta» y del cambio de contraseña temporal, y los dos manuales. Se quitó el bloque repetido de `js/referencias.js`.
- **Encontrado al encenderlo.** La casilla «Enviar invitación por correo» salía a todo el ancho: `.campo label` y `.campo input`
  ganaban a la regla de la casilla. Nunca se había mostrado.
- **Para la próxima rama nueva.** Las pruebas del servidor necesitan `servidor/local/datos-app.json`, que no está en git: sin él
  `datos.test.js` se omite y caen 7 pruebas de recepción y fotografías.
- **Entrega.** Sólo la aplicación (9 archivos cambian); paquete en `servidor/local/srp-sia-1.0.13`, sin subir.

## Bloque 290 — Supervisión en pestañas (23-12-2026, 1.0.14)

- **Qué.** El detalle de Supervisión y de Mi avance va en pestañas (Quién plantó, Dónde, Qué se plantó, Calidad del dato o
  Mis registros), con un mapa a la vez, listas cortas, avisos cortos en «Qué atender» y las descargas arriba (D373).
- **Aviso de bosques.** Las jornadas de carga masiva ya no cuentan como «en bosque, de otra cuenta».
- **Encontrado.** En pantallas de más de 700 px todos los desgloses nacían abiertos (unos 8,800 px de alto).
- **Entrega.** Sólo la aplicación.

## Bloque 291 — El mapa oculto, el paginador y la norma de la hoja (23-12-2026, dentro de la 1.0.14)

- **Mapa.** Un mapa de Supervisión oculto antes de encuadrarse quedaba con acercamiento infinito («Invalid LatLng»); ahora
  sólo se encuadra el que se ve (`SRP.mapa.encuadrarVisible`). Lo marcaba GitHub desde la 1.0.12.
- **Paginador.** Se salía de la pantalla si se angostaba después de dibujarse; baja de renglón.
- **Hoja de estilos.** Las reglas de las pestañas no cumplían la norma (#id, un corte de 500 px, @media fuera de su
  sección). Se corrigieron antes de que el SIA instalara la 1.0.14 (etiqueta entrega-2026-12-23b). Antes de entregar se corren también
  `auditoria_css.py`, `auditoria.py` y `revisar.py`, no sólo la suite.
