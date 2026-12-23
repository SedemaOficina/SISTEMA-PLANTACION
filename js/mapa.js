/* MAPA: ubicación del árbol.
   Pan con dos dedos (gestureHandling) para no pelear con el desplazamiento de la página;
   acercar y alejar con los botones +/−. Si el mapa base no carga, el punto se puede
   colocar igual o capturarse a mano (Norma 6.8 y 6.10). */
window.SRP = window.SRP || {};

SRP.mapa = {
  mapa: null, marcador: null, lat: null, lng: null, alCambiar: null,
  origen: null, precision: null, margen: null,
  vigilancia: null, finAfinado: null,   // lectura continua del GPS mientras se afina
  avisos: {},                           // avisos que conviven bajo el mapa: imagen, territorio

  /* DE DÓNDE SALIÓ EL PUNTO.
     Cuando la fotografía es opcional —y en campo la mayoría de los registros no va a
     llevarla—, la coordenada carga con el peso de la prueba. Y no todas las coordenadas
     valen lo mismo: una tomada con el aparato en la mano junto al árbol no es lo mismo que
     una señalada en el mapa desde una oficina tres días después. El sistema ya sabe cuál de
     las cuatro fue; lo que faltaba era guardarlo. Es un dato que sólo existe en el instante
     de la captura: si no se escribe entonces, no se reconstruye nunca. */
  ORIGENES: {
    gps:      'GPS del teléfono',
    mapa:     'Señalado en el mapa',
    manual:   'Capturado a mano',
    ajustado: 'Ajustado arrastrando el pin'
  },

  /* La precisión acompaña al origen y sólo tiene sentido con él: se guarda únicamente
     cuando el punto viene del GPS, así que nunca puede leerse como el margen de error de un
     punto que en realidad se señaló con el dedo. La auditoría comprueba esa regla. */
  textoOrigen(origen, precision) {
    const etiqueta = SRP.mapa.ORIGENES[origen];
    if (!etiqueta) return 'No registrado';
    return etiqueta + (origen === 'gps' && precision != null ? ' (±' + Math.round(precision) + ' m)' : '');
  },

  /* La mira del punto del árbol: un aro chico con el punto exacto al centro, que tapa poco de la imagen al ajustarlo (en
     la prueba en campo del 19-11-2026 el pin de gota estorbaba). Su caja de 44 px es el área para arrastrarla con el
     dedo. Icono propio e incrustado: el de Leaflet se descarga de un servidor externo. Sus colores los pone la hoja
     (.pin-halo, .pin-aro, .pin-punto), no el código */
  ICONO_SVG: '<svg width="44" height="44" viewBox="0 0 44 44" aria-hidden="true">' +
    '<circle class="pin-halo" cx="22" cy="22" r="8" stroke-width="5"/>' +
    '<circle class="pin-aro" cx="22" cy="22" r="8" stroke-width="2.5"/>' +
    '<circle class="pin-punto" cx="22" cy="22" r="2.4" stroke-width="1.2"/></svg>',

  iniciar(alCambiar) {
    this.alCambiar = alCambiar;
    if (typeof L === 'undefined') {
      this.estado('No se pudo cargar el mapa. Capture las coordenadas a mano.', 'alerta');
      return;
    }
    const c = SRP.CONFIG.MAPA;
    this.mapa = L.map('mapa', {
      center: c.CENTRO, zoom: c.ZOOM_INICIAL, minZoom: c.ZOOM_MIN, maxZoom: c.ZOOM_MAX,
      maxBounds: c.LIMITES, maxBoundsViscosity: 1, gestureHandling: true
    });
    this.ponerCredito(this.mapa);
    // Sólo la capa de imagen avisa si no carga: las de nombres son complemento, y su ausencia
    // no impide colocar el punto. El aviso va en su propio renglón, para no tapar la precisión
    let fallas = 0;
    this.ponerBase(this.mapa, { alCrearBase: (capaLeaflet) => {
      fallas = 0; this.aviso('imagen', null);
      capaLeaflet.on('tileerror', () => {
        fallas += 1;
        if (fallas === 3) this.aviso('imagen', 'La imagen del mapa no cargó. Puede acercar el mapa y tocar donde está el árbol, o capturar coordenadas a mano.');
      });
      capaLeaflet.on('tileload', () => { if (fallas >= 3) { fallas = 0; this.aviso('imagen', null); } });
    } });
    // El centro de la mira marca la coordenada exacta: el anclaje va en él
    this.icono = L.divIcon({ className: 'pin', html: this.ICONO_SVG, iconSize: [44, 44], iconAnchor: [22, 22] });
    this.mapa.on('click', (e) => this.alTocar(e.latlng));
    // Si la persona mueve o acerca el mapa mientras el GPS afina, se respeta (encuadrarGps)
    this.mapa.on('dragstart', () => { this.arrastrado = true; });
    this.mapa.on('zoomstart', () => { if (!this.encuadrando) this.acercado = true; });
    this.capaPlantados = L.layerGroup().addTo(this.mapa);
    const ver = document.getElementById('btn-plantado-ver');
    ver.innerHTML = SRP.ICONOS.svg('ver', 'chico') + '<span>Ver</span>';
    ver.setAttribute('aria-label', 'Ver el registro de este árbol');
    ver.addEventListener('click', () => { const r = this.plantados[this.elegido]; if (r) SRP.registros.verDetalle(r.registro); });
    // El polígono de la colonia de la jornada activa, con el color de su prioridad; un botón sobre el mapa lo apaga
    SRP.prioritarias.control(() => this.mapa, { grupo: 'campo', simple: true, leyenda: document.getElementById('mapa-simbologia'),
      intervenidas: () => { const j = SRP.activa && SRP.activa.jornada; return j ? SRP.prioritarias.coloniaDeJornada(Object.values(this.plantados).map(p => p.registro), j) : {}; } });
  },

  /* ---------- Mapa base: satélite o calles ---------- */

  /* Todos los mapas usan el mismo mapa base, el que la persona eligió con el botón de capas:
     «satelite» (imagen con nombres de calles y lugares) o «calles» (sólo el plano). Se recuerda en
     el dispositivo. `op`: { capa: opciones de Leaflet para cada capa, alCrearBase(capa) }.
     PROVEEDOR (config.js, MAPA.GOOGLE). Con llave, la API de Google, que pide una sesión por la red:
     el mapa base se pinta un momento después que el mapa, y si no llega va Esri. Sin llave, Google
     sin cuenta; si eso también se quita (SIN_CUENTA: null), Esri. */
  CLAVE_BASE: 'srp_mapa_base',
  bases: new Map(),
  base: null,
  baseElegida() {
    if (!this.base) { try { this.base = localStorage.getItem(this.CLAVE_BASE); } catch (e) { /* sin almacenamiento: vale la de arranque */ } }
    return this.base === 'calles' ? 'calles' : 'satelite';
  },
  ponerBase(m, op) {
    const reg = { capas: [], op: op || {}, vuelta: 0, proveedor: null };
    this.bases.set(m, reg);
    // Un mapa quitado (la ficha se cerró) se suelta: la sesión que aún venga en camino ya no lo pinta
    m.on('unload', () => { clearTimeout(reg.esperaVista); if (this.bases.get(m) === reg) this.bases.delete(m); });
    this.vigilarConexion();
    this.pintarBase(m);
  },
  async pintarBase(m) {
    const reg = this.bases.get(m), c = SRP.CONFIG.MAPA;
    if (!reg) return;
    const tipo = this.baseElegida(), vuelta = ++reg.vuelta;
    const sesion = await this.sesionGoogle(tipo);
    // Mientras llegaba la sesión se eligió otra base o se cerró el mapa: esta vuelta ya no vale
    if (reg.vuelta !== vuelta || this.bases.get(m) !== reg) return;
    reg.capas.forEach(capa => m.removeLayer(capa));
    this.soltarCreditoGoogle(m, reg);
    // Con llave, la API de Google; sin llave, Google sin cuenta (config.js explica el riesgo); si no, Esri
    const libre = !sesion && !c.GOOGLE.LLAVE && c.GOOGLE.SIN_CUENTA ? c.GOOGLE.SIN_CUENTA[tipo] : null;
    reg.proveedor = sesion ? 'google' : libre ? 'google-sin-cuenta' : 'esri';
    m.attributionControl.setPrefix(this.PREFIJO + ' | ' + (sesion || libre ? c.GOOGLE.CREDITO_PROVEEDOR : c.CREDITO_ESRI));
    const defs = sesion ? [this.capaGoogle(sesion)] : libre ? [libre] : (tipo === 'calles' ? c.CAPAS_CALLES : c.CAPAS);
    reg.capas = defs.map(def => {
      const capa = L.tileLayer(def.url, Object.assign({ attribution: def.atribucion, maxZoom: c.ZOOM_MAX, maxNativeZoom: sesion || libre ? c.GOOGLE.ZOOM_NATIVO : c.ZOOM_NATIVO }, def.opciones || {}, reg.op.capa || {}));
      if (def.base && reg.op.alCrearBase) reg.op.alCrearBase(capa);
      return capa.addTo(m);
    });
    if (sesion) this.seguirCreditoGoogle(m, reg, sesion);
  },
  // Cambia el mapa base de todos los mapas abiertos; los que ya no están en pantalla se sueltan
  cambiarBase(base) {
    this.base = base === 'calles' ? 'calles' : 'satelite';
    try { localStorage.setItem(this.CLAVE_BASE, this.base); } catch (e) { /* sin almacenamiento: vale mientras la página siga abierta */ }
    this.bases.forEach((reg, m) => { if (m._container && document.body.contains(m._container)) this.pintarBase(m); else this.bases.delete(m); });
  },
  // Un mapa que se quedó en Esri porque no había red vuelve a Google en cuanto la hay
  vigilarConexion() {
    if (this._vigila) return;
    this._vigila = true;
    window.addEventListener('online', () => {
      if (!SRP.CONFIG.MAPA.GOOGLE.LLAVE) return;
      this.bases.forEach((reg, m) => { if (reg.proveedor === 'esri') this.pintarBase(m); });
    });
  },

  /* ---------- Google: sesión, mosaicos y crédito ---------- */

  /* Las peticiones a Google dicen el origen del sitio (sin la ruta): la llave está restringida a
     ese dominio y, con el «no-referrer» del resto del SRP, Google la rechazaría. */
  REFERENTE_GOOGLE: 'strict-origin',
  CLAVE_SESION: 'srp_google_sesion_',
  _memoria: {},     // la sesión vigente de cada tipo, por si el dispositivo no deja guardar
  _pedidas: {},     // la petición en curso de cada tipo: varios mapas a la vez piden una sola

  // Devuelve { session, vence, llave } o null (sin llave, sin red o Google la negó: va Esri)
  sesionGoogle(tipo) {
    const g = SRP.CONFIG.MAPA.GOOGLE;
    if (!g.LLAVE || typeof fetch !== 'function') return Promise.resolve(null);
    const vigente = this.sesionGuardada(tipo);
    if (vigente) return Promise.resolve(vigente);
    if (!this._pedidas[tipo]) {
      this._pedidas[tipo] = this.pedirSesion(tipo).then(s => { delete this._pedidas[tipo]; return s; });
    }
    return this._pedidas[tipo];
  },
  sesionGuardada(tipo) {
    const g = SRP.CONFIG.MAPA.GOOGLE;
    let s = this._memoria[tipo];
    if (!s) { try { s = JSON.parse(localStorage.getItem(this.CLAVE_SESION + tipo) || 'null'); } catch (e) { s = null; } }
    // La de otra llave no sirve; la que está por vencer tampoco
    if (!s || s.llave !== g.LLAVE || !s.session || !(s.vence - Date.now() > g.RENOVAR_ANTES_MS)) return null;
    this._memoria[tipo] = s;
    return s;
  },
  async pedirSesion(tipo) {
    const g = SRP.CONFIG.MAPA.GOOGLE, ctrl = new AbortController();
    const t = setTimeout(() => ctrl.abort(), g.ESPERA_MS);
    try {
      const r = await fetch(g.URL_SESION + '?key=' + encodeURIComponent(g.LLAVE), {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(Object.assign({ language: g.IDIOMA, region: g.REGION }, g.SESIONES[tipo])),
        referrerPolicy: this.REFERENTE_GOOGLE, cache: 'no-store', signal: ctrl.signal
      });
      if (!r.ok) { console.warn('[SRP] Google no dio la sesión del mapa (' + r.status + '); se usa Esri.'); return null; }
      const d = await r.json();
      if (!d || !d.session) return null;
      // `expiry` son segundos desde 1970, en texto. Si no viniera, la sesión se usa sólo hoy
      const vence = Number(d.expiry) * 1000 || Date.now() + 2 * g.RENOVAR_ANTES_MS;
      const s = { session: d.session, vence, llave: g.LLAVE };
      this._memoria[tipo] = s;
      try { localStorage.setItem(this.CLAVE_SESION + tipo, JSON.stringify(s)); } catch (e) { /* sin almacenamiento: vale mientras la página siga abierta */ }
      return s;
    } catch (e) {
      return null;   // sin red o se agotó la espera
    } finally {
      clearTimeout(t);
    }
  },
  capaGoogle(sesion) {
    const g = SRP.CONFIG.MAPA.GOOGLE;
    return {
      url: g.URL_MOSAICO + '?session=' + encodeURIComponent(sesion.session) + '&key=' + encodeURIComponent(g.LLAVE),
      atribucion: '', base: true, opciones: { referrerPolicy: this.REFERENTE_GOOGLE }
    };
  },

  /* El crédito de los datos de Google depende de lo que se ve: se le pregunta cada vez que el mapa
     se detiene (con una pausa, para no preguntar en cada arrastre) y se cambia en el pie del mapa. */
  seguirCreditoGoogle(m, reg, sesion) {
    const g = SRP.CONFIG.MAPA.GOOGLE;
    reg.sesion = sesion;
    const preguntar = async () => {
      if (this.bases.get(m) !== reg || reg.sesion !== sesion) return;
      const b = m.getBounds();
      const url = g.URL_VISTA + '?session=' + encodeURIComponent(sesion.session) + '&key=' + encodeURIComponent(g.LLAVE) +
        '&zoom=' + Math.round(m.getZoom()) + '&north=' + b.getNorth().toFixed(5) + '&south=' + b.getSouth().toFixed(5) +
        '&east=' + b.getEast().toFixed(5) + '&west=' + b.getWest().toFixed(5);
      if (url === reg.urlVista) return;
      reg.urlVista = url;
      try {
        const r = await fetch(url, { referrerPolicy: this.REFERENTE_GOOGLE, cache: 'no-store' });
        if (!r.ok) return;
        const d = await r.json();
        if (this.bases.get(m) !== reg || reg.sesion !== sesion) return;
        if (reg.textoGoogle) m.attributionControl.removeAttribution(reg.textoGoogle);
        reg.textoGoogle = d && d.copyright ? SRP.mapa.escapar(String(d.copyright)) : null;
        if (reg.textoGoogle) m.attributionControl.addAttribution(reg.textoGoogle);
      } catch (e) { reg.urlVista = null; /* sin red: se vuelve a preguntar en el siguiente movimiento */ }
    };
    reg.alMover = () => { clearTimeout(reg.esperaVista); reg.esperaVista = setTimeout(preguntar, 400); };
    m.on('moveend resize', reg.alMover);
    preguntar();
  },
  soltarCreditoGoogle(m, reg) {
    if (reg.alMover) m.off('moveend resize', reg.alMover);
    clearTimeout(reg.esperaVista);
    if (reg.textoGoogle) m.attributionControl.removeAttribution(reg.textoGoogle);
    reg.alMover = reg.textoGoogle = reg.urlVista = reg.sesion = null;
  },
  // El crédito entra al pie como HTML: lo que manda Google va como texto
  escapar(t) { return t.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); },

  /* CRÉDITO DEL MAPA, en todos los mapas: Leaflet, el del proveedor («Google Maps» o
     «Powered by Esri», que ninguno permite ocultar) y el de los datos que se ven. En teléfono va
     en un renglón que termina en «…»; al tocarlo se ve completo. El del proveedor lo pone
     pintarBase, porque depende de cuál respondió. */
  PREFIJO: '<a href="https://leafletjs.com" target="_blank" rel="noopener">Leaflet</a>',
  ponerCredito(m) {
    m.attributionControl.setPrefix(this.PREFIJO);
    const credito = m.attributionControl.getContainer();
    credito.setAttribute('title', 'Toque para ver el crédito completo');
    credito.addEventListener('click', (e) => {
      if (e.target.closest('a')) return;
      credito.classList.toggle('credito-abierto');
    });
  },

  /* TOCAR EL MAPA. A zoom 12 cada toque abarca unos 36 m: el árbol quedaba donde cayó el
     dedo, no donde está. Por debajo de ZOOM_TOQUE el primer toque acerca el mapa ahí mismo, y el
     punto se coloca con el siguiente. */
  alTocar(latlng) {
    const z = SRP.CONFIG.MAPA.ZOOM_TOQUE;
    if (this.mapa.getZoom() < z) {
      this.mapa.setView(latlng, z);
      this.estado('Se acercó el mapa: toque otra vez justo donde está el árbol.');
      return;
    }
    this.colocar(latlng.lat, latlng.lng, 'Punto colocado en el mapa.', { origen: 'mapa' });
  },

  /* LOS ÁRBOLES YA REGISTRADOS EN LA JORNADA. Mientras se registra, cada árbol de la jornada se ve
     en el mapa como un punto: verde, o morado si es un sustituto. El marcador de gota queda sólo
     para el árbol que se está ubicando. Al pasar el cursor, o al tocarlo en el teléfono, el punto
     dice qué árbol es; elegirlo deja bajo el mapa su renglón con «Ver». Tocar un punto no
     mueve el marcador: el toque es del punto, no del mapa. */
  capaPlantados: null, plantados: {}, elegido: null, jornadaVista: null,

  // La especie y, cuando ya lo tiene, el folio. Sin folio no se dice nada más: «PROVISIONAL» en el mapa alarmaba
  textoPlantado(r) {
    return SRP.ref.especieDe(r).comun + (SRP.folio.valido(r.folio) ? ' · ' + r.folio : '');
  },

  /* El folio llega del servidor después de guardar: las etiquetas de los puntos se ponen al día con lo
     que ya está en la base, sin volver a pintar el mapa. */
  async refrescarFolios() {
    for (const [id, p] of Object.entries(this.plantados)) {
      const r = await SRP.almacen.uno('plantaciones', id);
      if (!r || r.folio === p.registro.folio) continue;
      p.registro = r;
      p.marcador.setTooltipContent(SRP.util.escapar(this.textoPlantado(r)));
      const e = p.marcador.getElement();
      if (e) e.setAttribute('aria-label', 'Árbol ya registrado: ' + this.textoPlantado(r) + '. Pulse para elegirlo.');
    }
    this.pintarRenglonPlantados();
  },

  pintarPlantados(registros, jornadaId) {
    if (!this.mapa || !this.capaPlantados) return;
    Object.values(this.plantados).forEach(p => p.marcador.unbindTooltip());
    this.capaPlantados.clearLayers();
    this.plantados = {};
    registros.filter(r => r.lat != null && r.lng != null).forEach(r => {
      const tono = r.sustituye_id ? 'sust' : 'ok';
      const icono = L.divIcon({ className: 'punto-plantado', html: '<span data-tono="' + tono + '"></span>', iconSize: [22, 22], iconAnchor: [11, 11] });
      const m = L.marker([r.lat, r.lng], { icon: icono, keyboard: true, riseOnHover: true })
        .bindTooltip(SRP.util.escapar(this.textoPlantado(r)), { direction: 'top', offset: [0, -8], className: 'etiqueta-plantado' })
        .on('click', () => this.elegirPlantado(r.id));
      m.addTo(this.capaPlantados);
      const e = m.getElement();
      if (e) e.setAttribute('aria-label', 'Árbol ya registrado: ' + this.textoPlantado(r) + '. Pulse para elegirlo.');
      this.plantados[r.id] = { marcador: m, registro: r };
    });
    // El punto elegido sigue elegido si aún está; su etiqueta se vuelve a abrir al tocarlo
    SRP.prioritarias.refrescar();
    if (!this.plantados[this.elegido]) this.elegido = null;
    else { const e = this.plantados[this.elegido].marcador.getElement(); if (e) e.classList.add('elegido'); }
    this.pintarRenglonPlantados();
    // La primera vez que se ve la jornada, el mapa encuadra lo ya plantado; después no se mueve solo
    const puntos = Object.values(this.plantados).map(p => p.marcador.getLatLng());
    if (!puntos.length) this.jornadaVista = null;
    else if (jornadaId !== this.jornadaVista && this.lat === null) {
      setTimeout(() => {
        // Con el mapa escondido no hay qué encuadrar: se hará la próxima vez que se pinte a la vista
        if (this.lat !== null || document.getElementById('mapa').offsetParent === null) return;
        this.mapa.invalidateSize();
        this.mapa.fitBounds(L.latLngBounds(puntos), { padding: [40, 40], maxZoom: SRP.CONFIG.MAPA.ZOOM_ENCUADRE, animate: false });
        this.jornadaVista = jornadaId || null;
      }, 80);
    }
  },

  elegirPlantado(id) {
    this.elegido = this.plantados[id] ? id : null;
    Object.entries(this.plantados).forEach(([k, p]) => {
      const e = p.marcador.getElement(); if (e) e.classList.toggle('elegido', k === this.elegido);
      if (k === this.elegido) p.marcador.openTooltip(); else p.marcador.closeTooltip();
    });
    this.pintarRenglonPlantados();
  },

  // Bajo el mapa: sin punto elegido, cuántos hay y cómo consultarlos; con uno elegido, cuál es y su acceso
  pintarRenglonPlantados() {
    const caja = document.getElementById('mapa-plantados');
    if (!caja) return;
    const n = Object.keys(this.plantados).length;
    caja.hidden = !n;
    const p = this.plantados[this.elegido], esc = SRP.util.escapar, arboles = n === 1 ? '1 árbol' : n + ' árboles';
    // Mientras lo enviado no llega, se dice que son los de este teléfono (js/remoto.js)
    const cuantos = SRP.remoto.falta() ? arboles + ' de esta jornada en este teléfono.'
      : arboles + (n === 1 ? ' ya registrado' : ' ya registrados') + ' en esta jornada' + (SRP.remoto.viene() ? '; trayendo los demás ya enviados…' : '.');
    document.getElementById('btn-plantado-ver').hidden = !p;
    document.getElementById('mapa-plantados-texto').innerHTML = p
      ? '<i class="punto-muestra" data-tono="' + (p.registro.sustituye_id ? 'sust' : 'ok') + '" aria-hidden="true"></i><span><strong>' + esc(SRP.ref.especieDe(p.registro).comun) + '</strong>' + (SRP.folio.valido(p.registro.folio) ? ' · ' + esc(p.registro.folio) : '') +
        ' · plantado el ' + esc(SRP.util.formatearFecha(p.registro.fecha_plantacion)) + (p.registro.sustituye_id ? ' · sustituto' : '') + '</span>'
      : '<i class="punto-muestra" data-tono="ok" aria-hidden="true"></i><span>' + cuantos + ' Toque un punto para ver cuál es.</span>';
  },

  // Renglón de avisos bajo la precisión: cada tipo se pone o se quita sin borrar los demás
  aviso(tipo, texto) {
    this.avisos[tipo] = texto || null;
    const p = document.getElementById('mapa-aviso');
    if (!p) return;
    const t = Object.values(this.avisos).filter(Boolean);
    p.textContent = t.join(' ');
    p.hidden = !t.length;
  },

  // Mientras se busca la señal, el botón avisa que está trabajando
  marcarBuscando(buscando) {
    const b = document.getElementById('btn-ubicacion');
    if (!b) return;
    b.disabled = buscando;
    b.setAttribute('aria-busy', String(buscando));
    if (buscando) b.innerHTML = SRP.ICONOS.svg('ubicacion', 'medio') + '<span>Buscando señal…</span>';
    else this.refrescarBotonUbicacion();
  },

  /* EL BOTÓN CAMBIA CON EL ESTADO DEL PUNTO.
     Sin punto es la acción principal de la pantalla: azul relleno, icono de ubicación, y
     dice que va a registrarlo. Con punto puesto ya no se está capturando sino corrigiendo:
     neutro y la palabra «Actualizar». El icono es el mismo de ubicación en los dos estados:
     el color no va solo porque el texto cambia (Norma 8.4). Así nadie vuelve a pulsarlo
     creyendo que aún no hay punto. */
  aparienciaBotonUbicacion() {
    return this.lat === null
      ? { clase: 'btn btn-primario btn-ancho', icono: 'ubicacion', texto: 'Registrar ubicación del punto' }
      : { clase: 'btn btn-editar btn-ancho',   icono: 'ubicacion', texto: 'Actualizar ubicación con mi posición' };
  },

  refrescarBotonUbicacion() {
    const b = document.getElementById('btn-ubicacion');
    if (!b || b.disabled) return;
    const a = this.aparienciaBotonUbicacion();
    b.className = a.clase;
    b.innerHTML = SRP.ICONOS.svg(a.icono, 'medio') + '<span>' + a.texto + '</span>';
  },

  /* GUÍA DEL MAPA. No es obvio que el marcador se arrastra ni que las coordenadas se actualizan
     solas. Sin punto, la línea bajo el mapa dice cómo ponerlo; con punto, una segunda línea dice
     cómo ajustarlo. Una sola línea de ayuda a la vez, la que sirve en ese momento. */
  GUIA_SIN_PUNTO: 'Toque el mapa donde está el árbol o use «Registrar ubicación del punto».',
  pintarGuia() {
    const g = document.getElementById('mapa-guia');
    if (g) g.hidden = this.lat === null;
  },

  estado(texto, tipo) {
    const p = document.getElementById('mapa-estado');
    p.textContent = texto;
    p.dataset.tipo = tipo || 'normal';
  },

  /* Nivel de la precisión del GPS: buena, aceptable o baja, con su consejo. El color
     acompaña a la palabra; nunca la sustituye. */
  nivelPrecision(m) {
    const c = SRP.CONFIG.MAPA;
    if (m <= c.PRECISION_BUENA_M) return { nivel: 'buena', texto: 'Precisión buena', consejo: '' };
    if (m <= c.PRECISION_ACEPTABLE_M) return { nivel: 'aceptable', texto: 'Precisión aceptable', consejo: 'Revise en el mapa que el punto esté en el árbol; si no, arrástrelo hasta él.' };
    return { nivel: 'baja', texto: 'Precisión baja', consejo: 'Espere unos segundos al aire libre y vuelva a ubicar o arrastre el punto hasta el árbol.' };
  },

  /* La franja bajo el mapa con la insignia de precisión y el círculo del margen sobre el mapa.
     Mientras el GPS se sigue escuchando, lo dice en lugar del consejo, con los segundos que faltan: no hace falta
     esperarlo. La cuenta cambia cada segundo sólo a la vista; el lector de pantalla oye «hasta 30 s» una vez, no un
     número por segundo. Si se acabó el tiempo y la precisión sigue baja, dice qué hacer */
  mostrarPrecision(m) {
    const n = this.nivelPrecision(m), tope = Math.round(SRP.CONFIG.MAPA.GPS_AFINAR_MS / 1000);
    const p = document.getElementById('mapa-estado');
    p.dataset.tipo = 'normal';
    const consejo = this.vigilancia != null ? 'Afinando la lectura del GPS (<span aria-hidden="true">faltan <span data-faltan>' + this.faltanAfinado() + '</span> s</span>' +
        '<span class="oculto-visual">hasta ' + tope + ' s</span>). Mientras, puede llenar lo demás.'
      : this.sinMejora && n.nivel === 'baja' ? 'El GPS no mejoró en ' + tope + ' s. Vaya a un lugar abierto y toque «Actualizar ubicación con mi posición», o arrastre el punto hasta el árbol.'
      : n.consejo;
    p.innerHTML = '<span class="precision" data-nivel="' + n.nivel + '"><span class="precision-punto" aria-hidden="true"></span>' +
      n.texto + ' · ±' + Math.round(m) + ' m</span>' + (consejo ? ' <span class="precision-consejo">' + consejo + '</span>' : '');
    this.dibujarMargen(m, n.nivel);
  },
  faltanAfinado() { return Math.max(1, Math.ceil((this.inicioAfinado + SRP.CONFIG.MAPA.GPS_AFINAR_MS - Date.now()) / 1000)); },

  /* Círculo con el margen del GPS: se ve cuánto terreno cabe en «±m». Sólo existe para puntos del GPS. El trazo de
     2.5 px va sobre un halo blanco de 1 px a cada lado: se distingue sobre la imagen de satélite y sobre el mapa de calles */
  dibujarMargen(m, nivel) {
    if (this.margen) { this.margen.remove(); this.margen = null; }
    if (!this.mapa || m == null || this.lat == null) return;
    // Los mismos tres colores de la insignia de precisión, leídos de la hoja de estilos
    const color = SRP.util.color({ buena: 'exito', aceptable: 'editar', baja: 'error' }[nivel]), punto = [this.lat, this.lng];
    this.margen = L.layerGroup([
      L.circle(punto, { radius: m, color: SRP.util.color('fondo'), weight: 4.5, fill: false, interactive: false }),
      L.circle(punto, { radius: m, color, weight: 2.5, fillColor: color, fillOpacity: 0.12, interactive: false })
    ]).addTo(this.mapa);
  },

  /* Coloca el punto y deja constancia de cómo llegó ahí.
     `op`: { origen, precision, centrar, seguir }. El origen es obligatorio en la práctica: sin él el
     registro no puede decir de dónde salió su coordenada. Devuelve false si cae fuera del ámbito. */
  colocar(lat, lng, mensaje, op) {
    op = op || {};
    if (!SRP.derivacion.dentroDelAmbito(lat, lng)) {
      this.estado('El punto está fuera de la Ciudad de México. Ubíquelo dentro del territorio.', 'alerta');
      return false;
    }
    // Un punto puesto a mano (tocar, arrastrar, teclear) manda: el GPS deja de moverlo
    if (op.origen !== 'gps') this.detenerAfinado();
    this.lat = Number(lat.toFixed(6));
    this.lng = Number(lng.toFixed(6));
    this.origen = op.origen || null;
    SRP.util.quitarErrorCampo(document.getElementById('btn-ubicacion'));   // «Registre la ubicación» ya se cumplió
    // Sólo el GPS tiene precisión. Al mover el punto a mano, el margen del aparato deja de
    // describirlo, así que se borra en vez de quedarse mintiendo sobre la coordenada nueva.
    this.precision = op.origen === 'gps' && op.precision != null ? Math.round(op.precision) : null;
    if (this.mapa) {
      if (!this.marcador) {
        // Siempre por encima de los puntos de los árboles ya registrados
        /* Sin «title»: el navegador lo mostraba como etiqueta flotante encima de la imagen, junto al punto. El nombre queda
           para el lector de pantalla */
        this.marcador = L.marker([this.lat, this.lng], { icon: this.icono, draggable: true, keyboard: true, zIndexOffset: 1000 }).addTo(this.mapa);
        const elMarcador = this.marcador.getElement();
        if (elMarcador) elMarcador.setAttribute('aria-label', 'Ubicación del árbol');
        this.marcador.on('dragend', () => {
          const p = this.marcador.getLatLng();
          this.colocar(p.lat, p.lng, 'Punto ajustado.', { origen: 'ajustado' });
        });
      } else {
        this.marcador.setLatLng([this.lat, this.lng]);
      }
      if (op.centrar) this.mapa.setView([this.lat, this.lng], Math.max(this.mapa.getZoom(), SRP.CONFIG.MAPA.ZOOM_PUNTO));
      if (op.seguir) this.encuadrarGps(this.precision);
    }
    // Sin la coordenada: la franja dice qué pasó, y el dato vive en su campo del formulario.
    // Con GPS la franja es la insignia de precisión; en cualquier otro caso el margen se borra
    if (this.precision != null) this.mostrarPrecision(this.precision);
    else { this.estado(mensaje); this.dibujarMargen(null); }
    this.refrescarBotonUbicacion();
    this.pintarGuia();
    SRP.prioritarias.refrescar();
    if (this.alCambiar) this.alCambiar(this.lat, this.lng);
    return true;
  },

  /* EL MAPA SIGUE AL PUNTO DEL GPS. Cada lectura mejor puede mover el punto decenas de metros: si el mapa se queda en la
     primera, el punto sale de la pantalla y parece que el GPS «lo mandó lejos» (reportes de campo del 15-12-2026). Con
     una lectura que sirve se acerca a ZOOM_GPS. Si la persona arrastró el mapa, ya no se mueve; si sólo lo acercó o lo
     alejó, se conserva su acercamiento y el mapa se mueve nada más cuando el punto queda fuera de la vista */
  arrastrado: false, acercado: false, encuadrando: false,
  encuadrarGps(m) {
    if (!this.mapa || this.lat === null || this.arrastrado) return;
    const c = SRP.CONFIG.MAPA, punto = [this.lat, this.lng];
    if (this.acercado && this.mapa.getBounds().pad(-0.15).contains(punto)) return;
    const z = this.acercado ? this.mapa.getZoom() : Math.max(this.mapa.getZoom(), m != null && m <= c.PRECISION_ACEPTABLE_M ? c.ZOOM_GPS : c.ZOOM_PUNTO);
    this.encuadrando = true;
    try { this.mapa.setView(punto, z, { animate: false }); } finally { this.encuadrando = false; }
  },

  /* EL GPS SE AFINA. Una sola lectura puede ser de ±80 m. El punto aparece con la primera y el
     GPS se sigue escuchando hasta GPS_AFINAR_MS: cada lectura más precisa mueve el punto; una peor
     no. Se detiene al llegar a «buena», al vencer el tiempo, al revisar o guardar, o en cuanto la
     persona coloca el punto a mano. Una ubicación aproximada (PRECISION_APROXIMADA_M) no coloca el
     árbol: se sigue esperando al GPS y, si no llega, se dice cómo darle al navegador la precisa. */
  ubicar() {
    if (!navigator.geolocation) {
      this.estado('Este teléfono no ofrece ubicación. Toque el mapa o capture coordenadas.', 'alerta');
      return;
    }
    this.detenerAfinado();
    this.estado('Obteniendo su ubicación…');
    this.marcarBuscando(true);
    this.arrastrado = false; this.acercado = false;
    const c = SRP.CONFIG.MAPA, tope = Math.max(c.PRECISION_APROXIMADA_M, c.PRECISION_ACEPTABLE_M);
    let mejor = null, aproximada = null;
    const lectura = (pos) => {
      const acc = pos.coords.accuracy;
      if (mejor === null && acc > tope) {
        // Sin colocar el árbol, el mapa se acerca a la zona: sirve para tocar dónde está
        if (aproximada === null && this.mapa && SRP.derivacion.dentroDelAmbito(pos.coords.latitude, pos.coords.longitude)) {
          this.encuadrando = true;
          try { this.mapa.setView([pos.coords.latitude, pos.coords.longitude], Math.max(this.mapa.getZoom(), 15), { animate: false }); } finally { this.encuadrando = false; }
        }
        aproximada = Math.round(acc);
        this.estado('El teléfono dio una ubicación aproximada (±' + aproximada.toLocaleString('es-MX') + ' m), que no sirve para el árbol. Esperando al GPS…');
        return;
      }
      if (mejor !== null && !(acc < mejor)) return;
      const primera = mejor === null;
      mejor = acc;
      if (primera) this.marcarBuscando(false);
      this.colocar(pos.coords.latitude, pos.coords.longitude, 'Ubicación obtenida.', { origen: 'gps', precision: acc, seguir: true });
      if (acc <= c.PRECISION_BUENA_M) this.detenerAfinado();
    };
    const error = (err) => {
      // Con punto ya puesto, una falla pasajera (sin señal un momento, tiempo agotado) no detiene la
      // escucha: el GPS la reporta y sigue; sólo quitar el permiso la termina
      if (mejor !== null) { if (err.code === 1) this.detenerAfinado(); return; }
      // Con una aproximada se sigue esperando al GPS hasta que se acabe el tiempo
      if (aproximada !== null && err.code !== 1) return;
      this.detenerAfinado();
      this.marcarBuscando(false);
      const motivo = err.code === 1 ? 'no se concedió el permiso de ubicación'
        : err.code === 3 ? 'la señal tardó demasiado' : 'no hay señal de ubicación';
      this.estado('No se obtuvo la ubicación: ' + motivo + '. Toque el mapa o capture coordenadas.', 'alerta');
    };
    this.vigilancia = navigator.geolocation.watchPosition(lectura, error, { enableHighAccuracy: true, timeout: c.GPS_ESPERA_MS, maximumAge: 0 });
    // Si no llega ninguna lectura, el tiempo de espera de la primera decide; si ya llegó, se afina hasta aquí
    this.inicioAfinado = Date.now();
    this.finAfinado = setTimeout(() => {
      if (mejor !== null) { this.detenerAfinado(true); return; }
      if (aproximada === null) return;
      this.detenerAfinado();
      this.marcarBuscando(false);
      this.estado('El teléfono sólo da una ubicación aproximada (±' + aproximada.toLocaleString('es-MX') + ' m). En los ajustes del teléfono, dé al navegador la ubicación precisa, o toque el mapa donde está el árbol.', 'alerta');
    }, c.GPS_AFINAR_MS);
    // La cuenta de los segundos que faltan, cada segundo, aunque no llegue otra lectura
    this.relojAfinado = setInterval(() => { const s = document.querySelector('#mapa-estado [data-faltan]'); if (s) s.textContent = this.faltanAfinado(); }, 1000);
  },

  // `porTiempo`: se acabó el tiempo de afinar sin llegar a precisión buena
  detenerAfinado(porTiempo) {
    const estaba = this.vigilancia != null;
    if (estaba && navigator.geolocation) navigator.geolocation.clearWatch(this.vigilancia);
    this.vigilancia = null;
    this.sinMejora = !!porTiempo;
    clearTimeout(this.finAfinado); this.finAfinado = null;
    clearInterval(this.relojAfinado); this.relojAfinado = null;
    if (estaba && this.origen === 'gps' && this.precision != null) this.mostrarPrecision(this.precision);
  },

  limpiar() {
    this.detenerAfinado();
    this.aviso('territorio', null);
    if (this.marcador) { this.marcador.remove(); this.marcador = null; }
    this.dibujarMargen(null);
    this.lat = null; this.lng = null;
    this.origen = null; this.precision = null;
    this.refrescarBotonUbicacion();
    this.pintarGuia();
  },

  // Leaflet necesita recalcular su tamaño cuando su contenedor pasa de oculto a visible
  refrescar() { if (this.mapa) setTimeout(() => this.mapa.invalidateSize(), 50); },

  /* Mapa de sólo lectura con un punto, para las fichas: confirma de un vistazo que el árbol
     está donde debe. Devuelve la instancia; quien la abre se encarga de destruirla al cerrar,
     porque un mapa vivo dentro de un diálogo oculto sigue contando como mapa. */
  estatico(idContenedor, lat, lng) {
    if (typeof L === 'undefined') return null;
    const c = SRP.CONFIG.MAPA;
    const m = L.map(idContenedor, {
      center: [lat, lng], zoom: c.ZOOM_PUNTO, zoomControl: false,
      dragging: false, scrollWheelZoom: false, doubleClickZoom: false, touchZoom: false, keyboard: false
    });
    this.ponerCredito(m);   // también en las fichas: la imagen es la misma
    this.ponerBase(m);
    // Sin teclado: en un mapa fijo el marcador es parte de la imagen, no un botón sin nombre
    L.marker([lat, lng], { icon: this.icono, interactive: false, keyboard: false }).addTo(m);
    this.ajustarLuego(m, 60);
    return m;
  },

  /* Encuadra sólo un mapa que se ve. Oculto mide cero: Leaflet le pondría un acercamiento infinito y al volver a verse
     daría «Invalid LatLng». Dice si encuadró. */
  encuadrarVisible(m, limites, opciones) {
    m.invalidateSize();
    const t = m.getContainer();
    if (!t.clientWidth || !t.clientHeight) return false;
    m.fitBounds(limites, opciones);
    return true;
  },

  /* El tamaño de un mapa recién creado se ajusta cuando su contenedor ya tiene el suyo. Si el mapa se quita
     antes (la ficha se cerró), el ajuste ya no corre: sobre un mapa quitado y oculto, Leaflet da error. */
  ajustarLuego(m, ms) {
    const t = setTimeout(() => m.invalidateSize(), ms);
    m.once('unload', () => clearTimeout(t));
  }
};
