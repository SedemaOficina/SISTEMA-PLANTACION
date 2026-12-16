# Carga de históricos

Los árboles plantados antes de usar el sistema entran una sola vez por **Configuración › Carga masiva**
(`js/carga.js` en la aplicación, `cargas.ts` en el servidor; decisiones D196, D199, D309 y D318). Este documento
dice qué se pide a las áreas, con qué archivo y qué se hace al recibirlo. Empezó el 08-12-2026, con el sistema ya
en el SIA con datos reales.

## Lo mínimo por árbol

La carga exige siete datos por renglón; sin uno de ellos el renglón no entra.

| Dato | Regla de la carga |
|---|---|
| Latitud y longitud | Grados decimales; el punto debe caer en la Ciudad (la longitud sin signo se toma como negativa). |
| Nombre científico | Debe estar en el catálogo de especies, sin autor. Antes de dar de alta una que falta, se busca en las notas de discrepancia del libro de especies: puede ser el nombre anterior de una que ya está (D363). |
| Fecha de plantación | Desde `FECHA_MINIMA` (01-10-2024, inicio del programa) hasta hoy. |
| Programa | Del catálogo, salvo «Solicitud especial», que pide solicitante y descripción. |
| Tipo de institución e institución | Del catálogo; la institución, del tipo elegido. |

Lo que las áreas suelen tener (especie, nombre común, coordenada y fecha) cubre cuatro de los siete: **programa,
tipo de institución e institución** hay que pedirlos o completarlos al revisar (casi siempre son los mismos para todo
un envío). El nombre común no se carga, pero sirve para comprobar el científico.

Otras reglas que conviene decir al pedir los datos:
- Un renglón por árbol. Dos renglones con el mismo punto, especie y fecha se rechazan como repetidos.
- Hasta 6,000 renglones en total (`MAX_RENGLONES`, desde la 1.0.8; D360), en una sola carga.
- Lo cargado queda a nombre de quien carga, en jornadas cerradas marcadas como carga histórica, y cada árbol recibe
  folio. Deshacer una carga la oculta, pero sus folios no se vuelven a usar.

## La plantilla para las áreas

`herramientas/plantilla_historicos.py` arma `servidor/local/historicos/Plantilla_historico_plantaciones_SRP.xlsx`
(fuera de git). Lee del código la fecha mínima, el máximo de renglones, los encabezados de la carga y los tipos de
institución, y de `assets/catalogos/` las especies, los programas y las instituciones. Se vuelve a correr cuando cambia
un catálogo:

```
python herramientas/plantilla_historicos.py [salida.xlsx]
```

Hojas:
- **Árboles** (primera, porque `js/excel.js` lee la primera hoja del libro): las siete columnas con el mismo
  encabezado que la plantilla de la aplicación, más «Nombre común», «Árboles en este punto» y «Observaciones», que la
  carga ignora. Listas para elegir especie, programa, tipo e institución, con aviso que deja seguir (lo que no está en
  la lista se revisa después). Dos columnas grises que se llenan solas: el nombre común que tiene en el catálogo la
  especie elegida y la **Revisión** del renglón, con las reglas de la carga («Completo» o lo que falta).
- **Instrucciones** (la que se ve al abrir): qué llenar, con un renglón de ejemplo, y las reglas.
- **Datos del envío**: quién manda, de dónde salen los datos, el periodo, el formato de las coordenadas y si cada
  árbol tiene la suya; con un resumen de renglones completos y por revisar. Sirve también de constancia de la fuente.
- **Especies** (83, con otros nombres comunes y clave), **Programas** e **Instituciones**: las listas válidas.

Las instituciones son las de arranque; si en el SIA se agregaron otras, una que no esté sale marcada para revisarla
y la carga la reconoce si ya existe allá.

### Cómo se probó (08-12-2026)

Una copia con 14 renglones (uno bueno, especie mal escrita, sólo nombre común, coordenadas UTM, fecha anterior, fecha
imposible, programa e institución equivocados, un par repetido, cantidad 3, sólo una nota, longitud sin signo,
coordenada con coma, fecha futura) se recalculó en Excel: 0 errores de fórmula y la Revisión de cada renglón dijo lo
esperado. La plantilla vacía también recalcula sin errores. La misma copia, guardada por Excel y sin guardar, se subió
a la carga masiva de la aplicación en modo de prueba: la leyó entera (13 renglones; el de sólo una nota no cuenta),
5 listos y 8 con error, los mismos que marca la Revisión. Dos diferencias, a propósito: la plantilla pide punto
decimal aunque la carga acepta coma, y la carga ignora «Árboles en este punto».

## Al recibir los archivos

1. Guardar el original sin tocar en `originales/historicos/` con su suma sha256 y los datos del envío.
2. Normalizar a la plantilla de la carga: especies (por nombre científico, común, otros nombres y los nombres
   anteriores del catálogo), instituciones y programas; coordenadas en UTM o grados-minutos-segundos a grados
   decimales; fechas; renglones con «Árboles en este punto» mayor que 1, separados como dice «Decidido».
3. Juntar los envíos de todas las áreas en un solo archivo (una sola carga, hasta 6,000 árboles).
4. Probar el archivo en la base local antes de producción.
5. Dar de alta en Catálogos lo que falte (especies, instituciones) y cargar en el SIA.

## Decidido

- **Fecha mínima (08-12-2026).** Todo el histórico es posterior al 01-10-2024 (lo confirmó la Secretaría), así que la
  regla de la carga no cambia: un renglón anterior es un error de captura y se consulta con el área.
- **Una coordenada para varios árboles (Liber, 10-12-2026).** Se separan al normalizar. Un renglón con «Árboles en
  este punto» igual a N se vuelve N renglones con la misma especie, fecha, programa e institución:
  - el primero conserva la coordenada; los demás se acomodan en espiral alrededor de él, a unos 20 cm entre sí (con
    50 árboles, a menos de 1.5 m del centro). Es lo justo para que la carga no los tome como repetidos, porque compara
    el punto a seis decimales (unos 10 cm);
  - el acomodo sale siempre igual para el mismo renglón, así que subir dos veces el mismo archivo se sigue
    reconociendo como «Ya está en el sistema»;
  - en el mapa se ven en el sitio, cuentan en las cifras y cada uno recibe su folio. La lista de posibles duplicados
    no los marca, porque sólo compara árboles de otra institución y otra jornada;
  - su ubicación es la del sitio, no la de cada árbol. La constancia del envío, en `originales/historicos/`, lista qué
    renglones salieron de un punto compartido y cuántos árboles dio cada uno.
  No cambia el sistema ni el servidor del SIA. La plantilla ya pide eso: un renglón por punto y cuántos árboles tiene.
- **Cuándo se carga (Liber, 10-12-2026; cambió el mismo día, D361).** Con la 1.0.8, sin esperar a los folios del
  inventario. Primero se había decidido cargarlo después de la versión con folios definitivos, pero esa renumeración
  se fue a una entrega posterior: el histórico entra con folio provisional y la renumeración lo incluirá como a todo
  lo demás. La otra condición, que el área confirmara *Psidium cattleianum*, se quitó el 15-12-2026 (D363).

## Primer envío: Reforestación Urbana (10-12-2026)

Llegó por WhatsApp el 10-12-2026, del área responsable de Reforestación Urbana. El original, su suma y la constancia
de quién lo mandó están en `originales/historicos/2026-12-10_reforestacion/`, que no se publica. Vino en la plantilla
de carga de la aplicación (siete columnas), con la lista de especies anterior al 04-12-2026, y sin fotografías.
Trae 5,255 renglones: SEDEMA 3,753 y Green Cover (empresa privada, programa Palmeras) 1,502.

### Lo que decidió la Secretaría, una por una (10-12-2026)

| Hallazgo | Renglones | Decisión |
|---|---|---|
| Más de 5,000 renglones, el límite de la carga | 5,255 | Un solo archivo: la 1.0.8 sube el límite a 6,000 (`MAX_RENGLONES`, D360). El servidor no limita el total, porque va por tandas |
| *Vachellia farnesiana* | 176 | Es el nombre que tuvo ESP-0074 hasta el 04-12-2026: pasa a *Acacia farnesiana* |
| *Citrus x aurantiifolia* | 1 | Es el nombre que tuvo ESP-0015 hasta el 04-12-2026: pasa a *Citrus x limon* |
| *Psidium cattleianum* | 20 | Es ESP-0059, el Guayabo japónico, con la grafía anterior: pasa a *Psidium cattleyanum* (15-12-2026, D363). El 10-12 se dio por una especie que faltaba y quedó en espera; no se da de alta nada |
| Dos renglones idénticos en todo | 2 | Queda uno |
| Mismo punto con fechas distintas | 15 pares | Es una reposición: queda sólo el de la fecha más reciente |
| Mismo punto y misma fecha, distinta especie | 2 pares | Se separan en espiral, como se decidió arriba |
| Coordenada con cuatro decimales o menos (de 10 a 110 m) | 79 | Se cargan y quedan anotadas en la lista de cambios |
| Green Cover tendrá cuentas | 1,502 | En la 1.0.8 los árboles de una carga son de la institución de su jornada (D360): la Coordinación de Green Cover ve y corrige su histórico, y ve como quien lo registró el nombre de la cuenta que subió el archivo |

El Guayabo japónico está fuera de la paleta vegetal desde el 15-12-2026. Eso no cambia la carga: la paleta sólo avisa.

### Cómo se normaliza

`herramientas/normalizar_historico.py` lee el archivo tal como llegó, sin modificarlo, y aplica esas reglas en este
orden: espacios, especie, idénticos, reposiciones, espiral y coordenadas aproximadas. Deja dos archivos:

- **el archivo para la carga**, con los siete encabezados más «Renglón original», que la carga ignora y que sirve para
  rastrear cada árbol hasta el archivo recibido;
- **la lista de cambios**, en Excel: el resumen y una hoja por cada tipo de cambio (cambios, fuera, en espera y
  coordenada aproximada). Comprueba que recibidos = para la carga + fuera + en espera.

Una especie dada de alta en el SIA después del último libro, que todavía no está en `assets/catalogos/`, se indica con
`--alta "Nombre científico"`. Lo demás (punto dentro de la Ciudad, fechas, programa e institución) lo revisa la carga.
Este primer archivo no traía la columna «Árboles en este punto» de nuestra plantilla. Cuando un área la use, el
normalizador tendrá que repartir esos árboles en espiral antes de cargar.

```
python herramientas/normalizar_historico.py "originales/historicos/2026-12-10_reforestacion/Historico Plantaciones_10_12_2026.xlsx" servidor/local/historicos/2026-12-15/Carga_historica_SRP_2026-12-15.xlsx originales/historicos/2026-12-10_reforestacion/Lista_de_cambios_2026-12-15.xlsx
```

### Conteos de control (15-12-2026)

| | Árboles |
|---|---|
| Recibidos | 5,255 |
| Fuera: idéntico a otro renglón | 1 |
| Fuera: reposición (había otro árbol después en el mismo punto) | 15 |
| En espera | 0 |
| **Para la carga** | **5,239**: SEDEMA 3,738 y Green Cover 1,501 |
| Cambios hechos | 200: 197 de especie, 2 separados en espiral y 1 de espacios |
| Jornadas que forma la carga | 198: SEDEMA 113 (del 12-02 al 30-11-2026) y Green Cover 85 (del 17-10-2025 al 11-09-2026), de 1 a 149 árboles |

Son los 5,219 árboles del archivo del 10-12-2026, idénticos renglón por renglón, más los 20 guayabos. Se usa el archivo
del 15-12; el del 10-12 y su lista de cambios se conservan como antecedente.

### Cómo se probó (10-12-2026)

- **La revisión de la carga, en modo de prueba:** 5,219 renglones listos, 0 errores y 0 avisos; 198 jornadas.
- **La carga de verdad, en la base local**, por la pantalla de Carga masiva con una cuenta de Administración y con el
  límite subido sólo en la página:
  - tardó 51 segundos y el lote quedó completo con 5,219 árboles y 198 jornadas;
  - todos los árboles tienen folio, UGA y sitio «suelo», y ninguno tiene foto;
  - las jornadas quedaron cerradas, con su institución, nombre y fechas;
  - volver a subir el mismo archivo reconoce los 5,219 como «ya estaban en el sistema» y no carga nada;
  - «Deshacer carga» los quitó;
  - al terminar, la prueba quitó su cuenta, sus árboles y su lote, y regresó las secuencias de folio a como estaban.
    La base quedó con los mismos conteos que antes.

### Cómo se probó el archivo del 15-12-2026

Con los mismos guiones y la aplicación tal como va (límite de 6,000, sin subirlo en la página):

- **La revisión, en modo de prueba:** 5,239 renglones listos, 0 errores y 0 avisos; 198 jornadas.
- **La carga de verdad, en la base local:** 34 segundos; el lote quedó completo con 5,239 árboles y 198 jornadas (SEDEMA
  3,738 árboles en 113; Green Cover 1,501 en 85), todos con folio y UGA; 20 en ESP-0059. Volver a subir el archivo
  reconoce los 5,239 como «ya estaban en el sistema»; «Deshacer carga» los quitó, y la base quedó con los mismos
  conteos y secuencias de folio.

### En el SIA: cargado el 16-12-2026, con la 1.0.9

Lo subió la Administración global a la 1:20 p. m. «Cargas hechas» muestra un solo lote, completo: **5,239 árboles en 198
jornadas de 2 instituciones**, igual que la tabla de conteos y que la prueba en la base local. El archivo no se vuelve a
subir; los folios son provisionales hasta la renumeración con el inventario (D361).

Los pasos que se siguieron, que sirven para otro envío:

1. Catálogos › Especies: en ESP-0059 (Guayabo japónico), poner «No» en la paleta vegetal (D363). La carga no depende de
   esto.
2. Configuración › Carga masiva: elegir el archivo para la carga. La revisión debe decir los árboles listos de la tabla
   de arriba, 0 renglones con error y 198 jornadas cerradas de 2 instituciones, del 17-OCT-2025 al 30-NOV-2026.
3. «Cargar»: el lote debe quedar «completo» con los mismos árboles y jornadas.
4. Comparar «Cargas hechas» con la tabla de conteos y anotar aquí el resultado.
