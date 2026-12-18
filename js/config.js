/* CONFIGURACIÓN ÚNICA DEL SISTEMA
   Todo valor que cambie entre ambientes vive aquí (Norma 1.6). Si al publicar en otro
   sitio hay que tocar otro archivo, el diseño está mal. */
window.SRP = window.SRP || {};

// La versión se lee de la marca ?v= con que index.html pide este archivo: un solo lugar
// donde escribirla (Norma 10.2). Si falta la marca, se dice, porque sin ella el navegador
// puede estar sirviendo una mezcla de versiones.
SRP.CONFIG = {
  VERSION: (function () {
    const src = document.currentScript ? document.currentScript.src : '';
    const m = src.match(/[?&]v=([^&]+)/);
    return m ? decodeURIComponent(m[1]) : 'sin marca de versión';
  })(),
  ETAPA: 'Bloque 286',

  // Mientras sea true: aviso visible de datos ficticios y herramientas de prueba
  // (cambiar de perfil, restablecer datos). En producción debe ser false.
  ES_FICTICIO: true,

  /* La versión de prueba y la real guardan en bases distintas del navegador: los datos de prueba
     nunca se mezclan con los reales ni se envían como reales. El nombre se fija abajo, según
     ES_FICTICIO. */
  DB_NOMBRE_PRUEBA: 'srp_db',
  DB_NOMBRE_REAL: 'srp_sia',

  /* SELLO DE LOS DATOS DE PRUEBA. Se cambia cada vez que cambian los datos ficticios o el
     significado de alguno de sus campos. El dispositivo guarda el sello con el que sembró; si
     no coincide con este, vuelve a sembrar. Sin esto, un teléfono que ya había abierto el
     sistema se quedaría con los datos anteriores (por ejemplo, con perfiles que ya no existen). */
  SELLO_DATOS: '2026-10-17-centro-historico',    // qué cambió en los datos de prueba con este sello
  /* REINICIO DE LOS DATOS DE PRUEBA. Un teléfono con un sello anterior a éste vuelve a empezar aunque
     tenga capturas: todo lo que hay en los teléfonos es de prueba. Con sellos
     posteriores se vuelve a conservar lo capturado. Se comparan como texto: uno nuevo debe ordenar
     después del anterior («2026-09-30b-…» va después de «2026-09-30-…»). */
  SELLO_REINICIO: '2026-09-30b-coordinacion',
  CLAVE_SELLO: 'srp_sello_datos',
  DB_VERSION: 12,   // 2: tabla jornadas; 3: índice de árboles por jornada; 4: vehículo sólo del catálogo; 5: campos depurados y renombrados; 6: sin marca de prueba ni campos sin uso; 7: capa de colonias definitiva; 8: cada catálogo en su tabla; 9: la solicitud es un programa, sin origen de la jornada; 10: la cola de envío; 11: el sitio de plantación; 12: el sello del servidor con la cola
  CLAVE_SESION: 'srp_sesion_usuario_id',
  CLAVE_CONTRASTE: 'srp_contraste',
  CLAVE_APOYOS_VISTO: 'srp_apoyos_instrucciones_vistas',
  CLAVE_SELLO_SERVIDOR: 'srp_sello_servidor',   // donde estaba el sello de los datos del servidor: la migración 12 lo lleva al almacén
  CLAVE_AVISO_VACIADO: 'srp_aviso_vaciado',     // tras recargar por un servidor vaciado, se avisa una vez   // «Cómo funciona una jornada compartida» ya se leyó una vez
  CLAVE_SECUENCIAS_PRUEBA: 'srp_secuencias_folio_prueba',   // secuencias del servidor simulado
  // Envío simulado: lo «recibido» por el servidor de prueba y el interruptor «Simular sin señal»
  CLAVE_ENVIOS_PRUEBA: 'srp_envios_prueba',
  CLAVE_SIN_SENAL_PRUEBA: 'srp_sin_senal_prueba',
  DEMORA_ENVIO_PRUEBA_MS: 1200,     // lo que tarda el «envío», para que se vea «Enviando…»
  REINTENTO_ENVIO_MS: 60000,        // reintento mientras haya pendientes
  ACTUALIZAR_MS: 120000,            // con datos reales, cada cuánto se busca lo que hicieron los demás (js/remoto.js)
  HORA_CIERRE_JORNADA: 17,          // desde esta hora, lo de hoy sin enviar ya es atraso
  MINUTOS_ENVIO_ATORADO: 30,        // con conexión, lo que no sale en este tiempo pone la pastilla en rojo
  // Las fechas: el programa empezó en octubre de 2024 y ninguna jornada ni árbol es de antes; en campo, una fecha
  // de más días atrás se confirma; «hoy» es el de la Ciudad de México; la hora del teléfono que difiere de la del
  // servidor más que esto se avisa
  FECHA_MINIMA: '2024-10-01',
  DIAS_AVISO_FECHA: 30,
  ZONA: 'America/Mexico_City',
  MINUTOS_RELOJ: 10,
  // Revisión de jornadas: umbrales de los avisos y de la partición por sitio, en metros
  /* DUPLICADO_M: 3 m, de la misma especie. Eran 4 m: en la prueba en campo del 19-11-2026 se avisaban árboles plantados
     a 3 m. Menos quedaría dentro del ruido del GPS. La Administración lo cambia en Parámetros */
  JORNADA: { DUPLICADO_M: 3, FUERA_M: 150, SEPARAR_M: 500 },

  /* La Secretaría en el catálogo de instituciones. Sólo sus cuentas tienen área y Administración
     global; no se desactiva. Las de las demás instituciones (alcaldías, PAOT, SOBSE, empresas,
     organizaciones civiles) son cabos o coordinadores de su propia institución: registran lo suyo, y
     quien coordina ve a sus cabos, nunca lo de otra institución. */
  ORGANIZACION_SEDEMA: 'o-sedema',
  // El programa que marca una jornada como solicitud de otra instancia: con él se piden quién lo solicita y la descripción
  PROGRAMA_SOLICITUD: 'p-solicitud',


  // Acceso: con datos de prueba, simulado; con datos reales, las cuentas del servidor (correo y
  // contraseña). El proveedor se fija abajo, según ES_FICTICIO.
  AUTENTICACION: {
    PROVEEDOR: 'simulado',
    /* EL CORREO DE LAS CUENTAS (js/correo-cuentas.js): «¿Olvidó su contraseña?», «Tengo un código» y la invitación al dar de
       alta. Apagado mientras el servidor del SIA no tenga esas rutas: nada de eso se ve. Para encenderlo, true (D368) */
    CORREO_CUENTAS: false
  },

  /* EL SERVICIO DEL SRP, en el mismo sitio que la aplicación: el servidor web del SIA reenvía /api/ a su
     backend, y en desarrollo pruebas/servir.py hace lo mismo. Un pedido sin respuesta en ESPERA_SERVIDOR_MS
     se da por sin conexión: lo capturado sigue en el teléfono. */
  API: '/srp/api',
  // Lo menos que mide una contraseña propia: la del servicio, salvo que el SIA la cambie (entonces él dice la suya)
  CONTRASENA_MINIMA: 10,
  ESPERA_SERVIDOR_MS: 20000,

  MAPA: {
    CENTRO: [19.4326, -99.1332],        // [latitud, longitud]: orden de Leaflet, no de GeoJSON
    ZOOM_INICIAL: 12,
    ZOOM_MIN: 10,
    /* Hasta dónde se acerca cualquier mapa. Era 19: ahí dos árboles a 3 m quedan a 10 píxeles y sus puntos se enciman; a 21
       quedan a 42 (reportes de campo del 15-12-2026, plantación en tresbolillo). ZOOM_NATIVO es hasta dónde hay imagen
       de Esri; más cerca se agranda la última. El de Google va con sus capas, abajo */
    ZOOM_MAX: 22,
    ZOOM_NATIVO: 19,
    ZOOM_PUNTO: 17,
    ZOOM_GPS: 19,          // al ubicar con buena lectura, se ve el árbol y sus vecinos
    ZOOM_ENCUADRE: 19,     // encuadrar lo ya plantado no se acerca más que esto
    LIMITES: [[19.04, -99.37], [19.60, -98.94]],   // caja de la ciudad: límite del mapa y primer filtro del ámbito
    // El ámbito es la unión de las alcaldías más este margen: el GPS de un árbol plantado junto
    // al límite puede caer unos metros afuera; ese punto toma la alcaldía más cercana y se avisa
    MARGEN_AMBITO_M: 100,

    /* MAPA BASE EN PANTALLA: Google Map Tiles API (decisión de SEDEMA, 01-12-2026, sabiendo que
       se cobra por uso: 100,000 mosaicos al mes sin costo y después por cada mil).
       «satelite» es la imagen con calles y nombres encima (lo que Google llama híbrido): en campo
       el árbol se ubica por lo que se ve —la banqueta, el camellón, el árbol vecino—, pero sin los
       nombres nadie sabe dónde está parado. «calles» es sólo el plano.
       LLAVE: la crea SEDEMA en su proyecto de Google Cloud, con su cuenta de facturación. Va a la
       vista en el navegador, como en todo mapa web; la protegen sus restricciones en Google Cloud:
       sólo la Map Tiles API y sólo el dominio del SIA. Por eso las peticiones a Google sí dicen el
       sitio (sólo el origen, sin la ruta), aunque el resto del SRP no lo diga.
       Sin llave, el mapa usa Google sin cuenta (SIN_CUENTA, abajo). Con llave, si Google no da la
       sesión (llave mal restringida, cuota agotada), vuelve a las capas de Esri: no se queda sin mapa.
       Si cambia el dominio de Google, se cambia también en la política de seguridad de
       index.html y de servidor-web/srp-cabeceras.conf (img-src y connect-src). */
    GOOGLE: {
      LLAVE: '',
      IDIOMA: 'es-419',
      REGION: 'MX',
      URL_SESION: 'https://tile.googleapis.com/v1/createSession',
      URL_MOSAICO: 'https://tile.googleapis.com/v1/2dtiles/{z}/{x}/{y}',   // x antes que y: al revés que Esri
      URL_VISTA: 'https://tile.googleapis.com/tile/v1/viewport',
      // Lo que se pide para cada mapa base; cada uno es su propia sesión
      SESIONES: {
        satelite: { mapType: 'satellite', layerTypes: ['layerRoadmap'], overlay: false },
        calles: { mapType: 'roadmap' }
      },
      /* La sesión dura unas dos semanas (Google lo dice en `expiry` y puede cambiarlo). Se guarda en
         el dispositivo y se pide otra cuando le falta menos que esto, para no estrenarla a medias. */
      RENOVAR_ANTES_MS: 24 * 60 * 60 * 1000,
      ESPERA_MS: 10000,
      // Hasta dónde hay imagen de Google en toda la ciudad (revisado el 15-12-2026 en 40 puntos)
      ZOOM_NATIVO: 21,
      // Google pide su logotipo; donde no cabe, el texto «Google Maps» [pendiente: el logotipo oficial]
      CREDITO_PROVEEDOR: 'Google Maps',

      /* SIN CUENTA (decisión del 01-12-2026): mientras LLAVE esté vacía, el mapa en pantalla usa los
         mosaicos que usa la propia página de Google Maps. NO es un servicio público: no tiene llave,
         contrato ni soporte, y usarlo así va contra los términos de Google. Puede dejar de responder
         o bloquearse sin aviso; entonces el mapa se queda sin imagen (el punto se coloca igual o a
         mano). Salidas: poner LLAVE (Map Tiles API, arriba) o poner aquí null para volver a Esri.
         Los dominios mt0–mt3 van en img-src de index.html y de servidor-web/srp-cabeceras.conf.
         lyrs: y = satélite con calles y nombres, m = plano de calles. */
      SIN_CUENTA: {
        satelite: { url: 'https://{s}.google.com/vt/lyrs=y&x={x}&y={y}&z={z}&hl=es-419&gl=MX',
          atribucion: 'Imagen y datos del mapa: © Google', base: true, opciones: { subdomains: ['mt0', 'mt1', 'mt2', 'mt3'] } },
        calles: { url: 'https://{s}.google.com/vt/lyrs=m&x={x}&y={y}&z={z}&hl=es-419&gl=MX',
          atribucion: 'Datos del mapa: © Google', base: true, opciones: { subdomains: ['mt0', 'mt1', 'mt2', 'mt3'] } }
      }
    },

    /* CAPAS DE ESRI, en orden de dibujo: la imagen de satélite abajo y, encima, capas
       transparentes con los nombres de calles y lugares. Se usan en el croquis del PDF siempre
       (las políticas de Google no permiten copiar sus mosaicos a un documento) y en pantalla sólo
       si Google no está disponible. Su uso gratuito tiene límites que hay que confirmar (LEEME). */
    CAPAS: [
      /* Créditos tal como los declara cada servicio en su copyrightText (consultado el 24-09-2026),
         con «y» en lugar de «and». Se muestran en todos los mapas, con «Powered by Esri», y en el pie
         del croquis del PDF. */
      { url: 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
        atribucion: 'Imagen: Esri, Vantor, Earthstar Geographics y GIS User Community',
        base: true },
      { url: 'https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Transportation/MapServer/tile/{z}/{y}/{x}',
        atribucion: 'Vías: Esri, HERE, Garmin, © OpenStreetMap contributors', base: false },
      { url: 'https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}',
        atribucion: 'Lugares: Esri, HERE, Garmin, © OpenStreetMap contributors y GIS User Community', base: false }
    ],
    /* «Calles» de Esri: sólo si Google no está disponible. Crédito según su copyrightText
       (consultado el 05-10-2026). */
    CAPAS_CALLES: [
      { url: 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}',
        atribucion: 'Calles: Esri, HERE, Garmin, USGS, Intermap, INCREMENT P, NRCan, Esri Japan, METI, Esri China (Hong Kong), Esri Korea, Esri (Thailand), NGCC, © OpenStreetMap contributors y GIS User Community',
        base: true }
    ],
    CREDITO_ESRI: 'Powered by Esri',
    GPS_ESPERA_MS: 15000,
    /* El GPS se escucha hasta este tiempo, contado desde que se toca el botón, y se queda con la mejor
       lectura; para antes si llega a «buena». Eran 8 s: en la prueba en campo (25-10-2026) tres Android se
       quedaron en ±23–30 m sin mejorar. Un teléfono que aún no toma satélites da primero la ubicación por
       red y puede tardar medio minuto en afinar. El punto ya está puesto y se puede guardar en cualquier momento. */
    GPS_AFINAR_MS: 30000,
    // Colocar el punto tocando el mapa pide este acercamiento o más: a zoom 12 un toque abarca ~36 m
    ZOOM_TOQUE: 17,
    /* Niveles de la precisión del GPS que se muestran junto al mapa. Con ±10 m el punto cae
       en la misma banqueta; hasta ±30 m sirve si se revisa en el mapa; más allá conviene esperar o
       ajustar a mano. Son una guía para el cabo: no impiden guardar. */
    PRECISION_BUENA_M: 10,
    PRECISION_ACEPTABLE_M: 30,
    /* Más allá de esto no es una lectura del GPS sino una ubicación aproximada: la de la red, o la del teléfono que sólo
       da al navegador la ubicación «aproximada» (±2 km). El árbol no se coloca con ella */
    PRECISION_APROXIMADA_M: 100
  },

  FOTO: { ANCHO_MAX: 800, ALTO_MAX: 600, CALIDAD: 0.7 },

  /* AYUDA (menú de la cuenta › «Ayuda y manual»; la Administración global, también en Configuración: js/ayuda.js).
     Los manuales en PDF son los de esta versión: los arman herramientas/manual_personal.py y
     manual_administracion.py, y herramientas/preparar_produccion.py los copia a la aplicación con esta misma ruta.
     CORREO: a dónde escribir por una falla, mantenimiento o cualquier otra situación con el sistema; lo ven todas
     las cuentas. Vacío, la ventana no lo muestra (D362). */
  AYUDA: {
    MANUAL_PERSONAL: 'docs/manual/Manual-Personal-SRP.pdf',
    MANUAL_ADMINISTRACION: 'docs/manual/Manual-Administracion-SRP.pdf',
    CORREO: 'soporte.sedema.cdmx@gmail.com'
  },

  LISTA_PAGINA: 10,
  // En computadora caben más renglones: las listas empiezan de 25 en 25
  LISTA_PAGINA_ANCHA: 25,
  // Fotografías se ven en rejilla: caben más por página
  PAGINA_POR_LISTA: { 'galeria-paginas': 25 },
  TAMANOS_PAGINA: [10, 25, 50, 100],   // lo que ofrece «Resultados por página»
  // Por qué se sustituyó un árbol: clave que se guarda y texto que se ve. «Otro» pide escribirlo
  MOTIVOS_SUSTITUCION: [['VANDALISMO', 'Vandalismo'], ['IMPACTO_VEHICULAR', 'Impacto vehicular'], ['ROBO', 'Robo'], ['MUERTE', 'Muerte'], ['OTRO', 'Otro']],
  // Dónde quedó plantado el árbol: clave que se guarda y texto que se ve. Casi siempre es en suelo: cada árbol nuevo empieza ahí
  SITIOS_PLANTACION: [['suelo', 'Suelo'], ['maceton', 'Macetón']]
};

// La base de esta versión: la de prueba o la real, nunca la misma
SRP.CONFIG.DB_NOMBRE = SRP.CONFIG.ES_FICTICIO ? SRP.CONFIG.DB_NOMBRE_PRUEBA : SRP.CONFIG.DB_NOMBRE_REAL;
// Con datos reales se entra con las cuentas del servidor, nunca con el acceso simulado
if (!SRP.CONFIG.ES_FICTICIO) SRP.CONFIG.AUTENTICACION.PROVEEDOR = 'servidor';
