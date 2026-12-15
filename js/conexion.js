/* CONEXIÓN Y TRABAJO SIN SEÑAL. Lo capturado se protege en el servidor, con su cola de envío;
   el teléfono no guarda respaldos aparte.

   QUÉ SE LE DICE A QUIEN REGISTRA, Y POR QUÉ. La aplicación funciona sin señal: el GPS, la
   captura, el guardado y el reporte en PDF viven en el teléfono. Este módulo pone a la vista qué
   pasa con esos registros: el estado de la conexión, cuántos registros guarda este dispositivo o
   esperan envío, y qué hacer con ellos (borrar los datos del navegador pierde lo que no se ha
   enviado).

   LA CUENTA VA EN LA PASTILLA. La pastilla del encabezado se ve en todas las pantallas, así que
   lleva la cuenta («Con conexión · 4 guardados») y al tocarla abre la guía, como la cola de envío
   de KoboToolbox, sin su barra lateral. La franja «Guardado» del formulario dice además si el
   árbol ya salió o cuántos esperan, sin pedir otro clic. */
window.SRP = window.SRP || {};

SRP.conexion = {
  el(id) { return document.getElementById(id); },

  iniciar() {
    this.registrarWorker();
    // Al volver la señal se envía la cola; con ella, el servidor simulado emite los folios
    window.addEventListener('online', async () => {
      await this.refrescar();
      await SRP.envio.pintarFranja();
      SRP.envio.enviar();
      SRP.calles.asignarRecibidas();
    });
    window.addEventListener('offline', async () => { await this.refrescar(); await SRP.envio.pintarFranja(); });
    this.el('conexion').addEventListener('click', async () => { await this.pintarEstado(); this.el('dlg-senal').showModal(); });
    this.refrescar();
  },

  /* El worker se registra con la misma marca de versión de index.html: una versión nueva es un
     worker nuevo. Con file:// (doble clic) no hay worker y no pasa nada: la app abre igual. */
  worker: 'no aplica',
  registrarWorker() {
    if (!('serviceWorker' in navigator) || location.protocol === 'file:') return;
    this.worker = 'registrando';
    const habia = !!navigator.serviceWorker.controller;
    navigator.serviceWorker.register('sw.js?v=' + encodeURIComponent(SRP.CONFIG.VERSION))
      .then(() => { this.worker = 'registrado'; this.buscarVersionNueva(); }, () => { this.worker = 'error'; });
    // Otro worker tomó el control: la versión nueva ya está completa en el teléfono
    navigator.serviceWorker.addEventListener('controllerchange', () => { if (habia && this.versionNueva) this.aplicarVersionNueva(); });
    // Al volver a la app o recuperar la señal se vuelve a mirar si hay versión nueva
    window.addEventListener('online', () => this.buscarVersionNueva());
    document.addEventListener('visibilitychange', () => { if (!document.hidden) this.buscarVersionNueva(); });
    this.vigilarVersion();
    this.avisarActualizada();
  },

  /* Con la app abierta y al frente toda la mañana no hay regreso ni señal recuperada que la haga
     mirar: se pregunta además cada cierto tiempo. Es una consulta de pocos kilobytes; en segundo plano
     no se pregunta, ya se mirará al volver. */
  INTERVALO_VERSION: 15 * 60 * 1000,
  vigilarVersion() {
    clearInterval(this._vigilancia);
    this._vigilancia = setInterval(() => { if (!document.hidden) this.buscarVersionNueva(); }, this.INTERVALO_VERSION);
  },

  /* Tras recargar por una versión nueva se dice, una vez: la pantalla sólo parpadea y nadie sabría
     que cambió. La versión anterior se anota justo antes de recargar. */
  CLAVE_ANTERIOR: 'srp_version_anterior',
  actualizada: null,   // { de, a } cuando esta carga vino de una actualización
  avisarActualizada() {
    let de = null;
    try { de = sessionStorage.getItem(this.CLAVE_ANTERIOR); sessionStorage.removeItem(this.CLAVE_ANTERIOR); } catch (e) { return; }
    if (!de || de === SRP.CONFIG.VERSION) return;
    this.actualizada = { de, a: SRP.CONFIG.VERSION };
    setTimeout(() => SRP.util.anunciar('Se actualizó a la versión ' + SRP.CONFIG.VERSION + '.'), 600);
  },

  /* VERSIÓN NUEVA SIN QUEDARSE A MEDIAS. Mientras el teléfono trabaja con su versión guardada, se
     pregunta a la red qué versión está publicada. Si es otra, se pide instalar su worker: éste baja
     todos los archivos y sólo entonces toma el control. Si la descarga se corta, no cambia nada y se
     reintenta la próxima vez. */
  versionNueva: null,
  async buscarVersionNueva() {
    if (this._buscando || this.versionNueva || navigator.onLine === false) return;
    this._buscando = true;
    try {
      const r = await fetch('index.html?comprobar=' + Date.now(), { cache: 'no-store' });
      if (!r.ok) return;
      const m = (await r.text()).match(/js\/config\.js\?v=([^"&]+)/);
      const publicada = m ? decodeURIComponent(m[1]) : null;
      if (!publicada || publicada === SRP.CONFIG.VERSION) return;
      this.versionNueva = publicada;
      try { await navigator.serviceWorker.register('sw.js?v=' + encodeURIComponent(publicada)); }
      catch (e) { this.versionNueva = null; }   // no se pudo instalar: se reintenta después
    } catch (e) { /* sin señal: se reintenta después */ }
    finally { this._buscando = false; }
  },

  /* La versión nueva se aplica recargando, cuando no interrumpe nada. */
  aplicarVersionNueva() {
    if (this._aplicando) return;
    this._aplicando = true;
    const recargar = () => {
      // La pestaña sin el turno no se recarga sola: al recargar lo tomaría
      if (!SRP.turno.mia()) { this._aplicando = false; return; }
      const f = SRP.formulario;
      // Con una ventana abierta, un árbol a medias o una edición en curso se espera a que termine
      if (document.querySelector('dialog[open]') || (f && (f.aMedias() || f.estado.editando || f.estado.sustitucion))) { setTimeout(recargar, 1500); return; }
      try { sessionStorage.setItem(this.CLAVE_ANTERIOR, SRP.CONFIG.VERSION); } catch (e) { /* sin aviso: la versión cambia igual */ }
      location.reload();
    };
    recargar();
  },

  esIphoneEnNavegador() {
    const ios = /iPad|iPhone|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
    const instalada = navigator.standalone === true || (window.matchMedia && matchMedia('(display-mode: standalone)').matches);
    return ios && !instalada;
  },

  // Una vez por sesión, al entrar en un iPhone desde Safari: antes de capturar, no encima de la captura
  sugerirInstalar() {
    if (this._sugerido || !this.esIphoneEnNavegador()) return;
    this._sugerido = true;
    setTimeout(() => SRP.util.anunciar('En iPhone, agregue el SRP a la pantalla de inicio (Compartir › Agregar a inicio) para que Safari no borre lo capturado.', 'aviso'), 600);
  },

  /* La guía sólo advierte lo que pone en riesgo lo capturado: en un iPhone, abrir el SRP desde
     Safari sin agregarlo a la pantalla de inicio (Safari borra lo guardado a los 7 días sin uso). */
  async pintarEstado() {
    const caja = this.el('senal-estado'); if (!caja) return;
    const iphone = this.esIphoneEnNavegador();
    caja.hidden = !iphone;
    caja.innerHTML = iphone ? '<dt>En iPhone</dt><dd data-tono="aviso">' + SRP.util.escapar('Agregue el SRP a la pantalla de inicio (Compartir › Agregar a inicio): Safari borra lo guardado de los sitios que no se abren en 7 días.') + '</dd>' : '';
  },

  // «Simular sin señal» (pruebas) manda sobre lo que diga el teléfono
  enLinea() { return navigator.onLine !== false && !SRP.envio.sinSenalForzada(); },

  async refrescar() {
    const con = this.enLinea();
    const ind = this.el('conexion');
    if (SRP.envio.activo()) return this.refrescarEnvio(ind, con);
    const n = await this.contarGuardados();
    // En teléfono chico la palabra «guardados» se oculta por CSS (queda «Con conexión · 4»); la etiqueta accesible la dice completa
    const cuenta = n === null ? '' : ' · ' + n + '<span class="cx-palabra"> ' + (n === 1 ? 'guardado' : 'guardados') + '</span>';
    ind.innerHTML = SRP.ICONOS.svg(con ? 'senal' : 'sinSenal', 'medio') +
      '<span>' + (con ? 'Con conexión' : 'Sin conexión') + cuenta + '</span>';
    ind.dataset.estado = con ? 'con' : 'sin';
    ind.setAttribute('aria-label', (con ? 'Con conexión' : 'Sin conexión, puede seguir registrando') +
      (n === null ? '' : ', ' + n + ' registros guardados en este teléfono') + '. Abrir la guía de qué hacer sin internet');
  },

  /* La pastilla con el envío, real o simulado: en lugar de cuántos guarda el teléfono, cuántos
     esperan envío: árboles y, con datos reales, jornadas con un cambio por enviar. «Al día» cuando no
     queda nada y lo enviado ya llegó; «Incompleto», en dorado, si no ha llegado; rojo cuando hay atraso (días anteriores o pasada la hora de cierre) o cuando algo no
     sale aunque hay conexión; «Enviando 3…» mientras dura el envío. */
  async refrescarEnvio(ind, con) {
    const simulado = SRP.envio.simulado();
    const p = await SRP.envio.pendientesTodos();
    const pend = p && p.lista, n = p === null ? null : p.total;
    const enviando = SRP.envio.enCurso;
    const atraso = SRP.envio.atraso(pend) || (con && SRP.envio.real() && SRP.cola.atorada());
    /* Nada por enviar no basta para «Al día»: si lo enviado no ha llegado, lo que se ve está incompleto. Sin conexión es
       lo normal y se queda como estaba */
    const falta = con && SRP.remoto.falta(), viene = con && SRP.remoto.viene();
    let texto, etiqueta;
    if (enviando) {
      texto = 'Enviando ' + enviando + '…';
      etiqueta = 'Enviando ' + enviando + (enviando === 1 ? ' registro' : ' registros') + ' al servidor';
    } else {
      // «Al día» con un servidor simulado no es «enviado»: en pantallas anchas lo dice; en el
      // teléfono lo dicen la banda de datos ficticios, la etiqueta accesible y la guía
      const cuenta = n === null ? '' : n === 0 ? (falta ? ' · Incompleto' : viene ? ' · Trayendo…' : ' · Al día' + (simulado ? '<span class="cx-palabra"> (simulado)</span>' : '')) : ' · ' + n + '<span class="cx-palabra"> por enviar</span>';
      texto = (con ? 'Con conexión' : 'Sin conexión') + cuenta;
      etiqueta = (con ? 'Con conexión' : 'Sin conexión, puede seguir registrando') +
        (n === null ? '' : n === 0 ? ', todo enviado al servidor' + (simulado ? ' simulado' : '') : ', ' + SRP.envio.textoPendientes(p) + ' por enviar') +
        (atraso ? ', con atraso' : '') + (falta ? '. Lo que ya envió todavía no llega a este teléfono' : '');
    }
    ind.innerHTML = SRP.ICONOS.svg(con ? 'senal' : 'sinSenal', 'medio') + '<span>' + texto + '</span>';
    ind.dataset.estado = enviando ? 'enviando' : atraso ? 'atraso' : falta ? 'falta' : con ? 'con' : 'sin';
    ind.setAttribute('aria-label', etiqueta + '. Abrir la guía de qué hacer sin internet');
  },

  /* Cuántos registros guarda este dispositivo, en el alcance de quien entró: un cabo cuenta los
     suyos. null cuando todavía no hay sesión o almacén. */
  async contarGuardados() {
    const mios = await this.registrosPropios();
    return mios === null ? null : mios.length;
  },

  // Los registros activos que alcanza quien entró
  async registrosPropios() {
    if (!SRP.sesion.usuario || !SRP.almacen.db) return null;
    const u = SRP.sesion.usuario;
    // Los que guarda este teléfono, no lo enviado que se ve en memoria
    const todos = await SRP.almacen.porIndiceLocal('plantaciones', 'estatus', 'activo');
    return todos.filter(r => SRP.permisos.alcanza(u, r, SRP.ref.usuarioPorId));
  }
};

