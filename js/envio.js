/* ENVÍO AL SERVIDOR: real con datos reales, simulado con datos de prueba.

   CON DATOS REALES lo que se envía es la cola de js/cola.js, y el servidor confirma la recepción y da el
   folio. Con datos de prueba se simula la cola completa: cada registro nace «por enviar», se envía solo en
   cuanto hay señal y el servidor simulado confirma la recepción y le asigna el folio. Nada sale del teléfono:
   la «recepción» se anota en este dispositivo. Lo que se ve es lo mismo en los dos casos.

   ESTADOS DE UN REGISTRO:
     por_enviar   guardado en el teléfono, nunca enviado (sin folio)
     cambios      enviado, pero editado después: los cambios esperan su envío
     recibido     el servidor confirmó la recepción (con folio)

   CUÁNDO SE ENVÍA, SIN QUE NADIE TOQUE NADA: al guardar, al entrar, al volver la señal, al
   volver a la app y cada minuto mientras haya pendientes. «Enviar ahora» lo fuerza.

   CÓMO SE AVISA:
     · la pastilla del encabezado: «Con conexión · Al día», «Sin conexión · 3 por enviar»,
       «Enviando 3…»; se pone en rojo si hay atraso
     · la franja «Guardado» del formulario: enviado con su hora de recepción, o por enviar
     · la franja de atraso: «Hoy es miércoles 23 de septiembre. Tiene 5 registros sin enviar
       desde el lunes 21…», o al final de la jornada, los de hoy sin enviar
     · con datos reales, la misma franja dice antes lo que el servidor no aceptó, con «Revisar»
     · la tarjeta («Por enviar», «No se pudo enviar») y el detalle (fila «Envío»)

   «SIMULAR SIN SEÑAL». Interruptor del menú de cuenta, sólo en pruebas: hace que la aplicación
   se comporte como sin conexión (pastilla, cola, franja) sin poner el teléfono en modo avión.
   No apaga el mapa: los mosaicos siguen llegando si hay red. */
window.SRP = window.SRP || {};

SRP.envio = {
  enviando: null,     // la promesa del envío en curso: dos disparos seguidos no envían dos veces
  enCurso: 0,         // cuántos registros van en el envío en curso (para la pastilla)

  el(id) { return document.getElementById(id); },
  simulado() { return !!SRP.CONFIG.ES_FICTICIO; },
  real() { return !this.simulado() && SRP.cola.activa(); },
  activo() { return this.simulado() || this.real(); },
  // «(simulado)» sólo cuando lo es
  marca() { return this.simulado() ? ' (simulado)' : ''; },

  /* ---------- Lo que el servidor simulado «recibió» (vive en este dispositivo) ---------- */

  leer() {
    let e;
    try { e = JSON.parse(localStorage.getItem(SRP.CONFIG.CLAVE_ENVIOS_PRUEBA) || '{}'); } catch (err) { e = {}; }
    return { recibidos: e.recibidos || {}, cambios: e.cambios || [], ultimo: e.ultimo || null };
  },

  escribir(e) {
    try { localStorage.setItem(SRP.CONFIG.CLAVE_ENVIOS_PRUEBA, JSON.stringify(e)); } catch (err) { /* sin persistencia */ }
  },

  // `e` se pasa cuando se evalúan muchos registros seguidos, para leer una sola vez
  estado(r, e) {
    if (this.real()) return SRP.cola.estado(r.id);
    if (!SRP.folio.valido(r.folio)) return 'por_enviar';
    e = e || this.leer();
    return e.cambios.includes(r.id) ? 'cambios' : 'recibido';
  },

  // Cuándo lo confirmó el servidor; null si no se sabe
  recibidoEn(r, e) {
    if (this.real()) return SRP.cola.recibidos.get(r.id) || null;
    return (e || this.leer()).recibidos[r.id] || null;
  },

  // Una edición de un registro ya enviado vuelve a la cola
  marcarCambios(id) {
    if (!this.simulado()) return;
    const e = this.leer();
    if (!e.cambios.includes(id)) e.cambios.push(id);
    this.escribir(e);
  },

  // La cola del dispositivo: todos los registros de prueba activos que esperan envío
  async cola() {
    if (!SRP.almacen.db) return [];
    const e = this.simulado() ? this.leer() : null;
    return (await SRP.almacen.porIndiceLocal('plantaciones', 'estatus', 'activo'))
      .filter(r => this.activo() && this.estado(r, e) !== 'recibido')
      .sort((a, b) => String(a.fecha_registro).localeCompare(String(b.fecha_registro)));
  },

  // Los pendientes que alcanza quien entró: es la cifra que se le enseña
  async pendientesPropios() {
    const mios = await SRP.conexion.registrosPropios();
    if (mios === null) return null;
    const e = this.simulado() ? this.leer() : null;
    return mios.filter(r => this.activo() && this.estado(r, e) !== 'recibido');
  },

  /* Con datos reales también esperan cambios de jornadas —el cierre, el reporte—, que no son árboles: cuentan
     aparte. { registros, jornadas, total }, o null sin sesión. */
  async pendientesTodos() {
    const pend = await this.pendientesPropios();
    if (pend === null) return null;
    const u = SRP.sesion.usuario;
    const jornadas = this.real() ? new Set(SRP.cola.ops.filter(o => o.tabla === 'jornadas' && o.usuario_id === u.id).map(o => o.registro_id)).size : 0;
    return { registros: pend.length, jornadas, total: pend.length + jornadas, lista: pend };
  },

  // «3 registros», «1 registro y 1 jornada», «2 jornadas»
  textoPendientes(p) {
    const partes = [];
    if (p.registros) partes.push(p.registros === 1 ? '1 registro' : p.registros + ' registros');
    if (p.jornadas) partes.push(p.jornadas === 1 ? '1 jornada' : p.jornadas + ' jornadas');
    return partes.join(' y ');
  },

  /* ---------- Señal simulada ---------- */

  sinSenalForzada() {
    if (!this.simulado()) return false;
    try { return localStorage.getItem(SRP.CONFIG.CLAVE_SIN_SENAL_PRUEBA) === '1'; } catch (err) { return false; }
  },

  forzarSinSenal(sin) {
    try { localStorage.setItem(SRP.CONFIG.CLAVE_SIN_SENAL_PRUEBA, sin ? '1' : '0'); } catch (err) { /* sin persistencia */ }
    this.el('btn-sin-senal').setAttribute('aria-checked', String(sin));
    window.dispatchEvent(new Event(sin ? 'offline' : 'online'));
  },

  /* ---------- Enviar ---------- */

  esperar(ms) { return new Promise(res => setTimeout(res, ms)); },

  /* Envía la cola completa. `op.manual`: lo pidió la persona («Enviar ahora») y se le contesta
     aunque no haya nada que enviar. `op.silencioso`: quien llama dice el resultado en su pantalla
     (el diálogo de guardado), así que aquí no se pone aviso flotante. */
  enviar(op) {
    op = op || {};
    // Sólo envía la pestaña que tiene el turno (js/turno.js)
    if (!this.activo() || !SRP.sesion.usuario || !SRP.almacen.db || !SRP.turno.mia()) return Promise.resolve(null);
    // Un envío a la vez: quien llega mientras hay uno en curso recibe el mismo resultado. La marca se
    // pone antes de cualquier espera, para que dos avisos seguidos de «volvió la señal» no envíen dos veces
    if (this.enviando) return this.enviando;
    const p = this._enviar(op);
    this.enviando = p;
    const soltar = () => { if (this.enviando === p) this.enviando = null; };
    p.then(soltar, soltar);
    // Si algo salió, la señal alcanza: se vuelve a pedir lo enviado que no había llegado
    p.then(res => { if (res && res.enviados && SRP.remoto.falta()) SRP.remoto.reintentar('envio'); }, () => {});
    return p;
  },

  // Con datos reales, después de cada cambio: un momento después, para juntar los que llegan seguidos
  pronto() {
    if (!this.real()) return;
    clearTimeout(this._pronto);
    this._pronto = setTimeout(() => { if (SRP.conexion.enLinea()) this.enviar({ silencioso: true }); }, 400);
  },

  async _enviar(op) {
    if (this.real()) return this._enviarReal(op);
    const cola = await this.cola();
    const n = cola.length;
    if (!n) {
      if (op.manual) SRP.util.anunciar('No hay registros por enviar: todo está en el servidor.', 'aviso');
      return { enviados: 0, pendientes: 0 };
    }
    if (!SRP.conexion.enLinea()) {
      await SRP.conexion.refrescar();   // el indicador dice cuántos esperan, también sin señal
      if (op.manual) SRP.util.anunciar('Sin conexión. ' + this.textoCuenta(n) + ' en el teléfono y ' + (n === 1 ? 'se enviará solo' : 'se enviarán solos') + ' cuando haya señal.', 'aviso');
      return { enviados: 0, pendientes: n };
    }
    const envio = (async () => {
      this.enCurso = n;
      await SRP.conexion.refrescar();
      await this.esperar(SRP.CONFIG.DEMORA_ENVIO_PRUEBA_MS);
      // La señal puede irse a medio envío: nada se da por recibido sin confirmación
      if (!SRP.conexion.enLinea()) return { enviados: 0, pendientes: n, cortado: true };
      await SRP.folio.emitirPendientes();
      try { await SRP.calles.asignarPendientes(); } catch (e) { /* la calle llega con el siguiente envío */ }
      const e = this.leer();
      const ahora = SRP.util.ahoraISO();
      const ids = cola.map(r => r.id);
      ids.forEach(id => { e.recibidos[id] = ahora; });
      e.cambios = e.cambios.filter(id => !ids.includes(id));
      e.ultimo = ahora;
      this.escribir(e);
      return { enviados: n, pendientes: 0, hora: ahora };
    })();
    let res;
    try { res = await envio; } finally { this.enCurso = 0; }
    await this.alCambiar();
    // Si el envío fue automático, su aviso no tapa un «Deshacer» a la vista
    const fondo = { secundario: !op.manual };
    if (res.cortado) SRP.util.anunciar('Se perdió la señal durante el envío. ' + this.textoCuenta(n) + ' en el teléfono; ' + (n === 1 ? 'se enviará' : 'se enviarán') + ' cuando vuelva.', 'aviso', fondo);
    else if (!op.silencioso) SRP.util.anunciar((n === 1 ? '1 registro enviado' : n + ' registros enviados') + ' al servidor (simulado). Recepción confirmada.', undefined, fondo);
    return res;
  },

  /* Con datos reales: lo de la cola de quien tiene la sesión. Lo que el servidor no acepta se queda con su
     motivo y se dice. */
  async _enviarReal(op) {
    const u = SRP.sesion.usuario;
    const hay = SRP.cola.ops.some(o => o.usuario_id === u.id && !o.rechazo);
    if (!hay) {
      const r = SRP.cola.rechazadas().length;
      if (op.manual) SRP.util.anunciar(r ? 'No hay nada más por enviar. El servidor no aceptó ' + this.textoCambios(r) + ': toque «Revisar», en la franja de arriba.'
        : 'No hay registros por enviar: todo está en el servidor.', 'aviso');
      return { enviados: 0, pendientes: (await this.cola()).length };
    }
    if (!SRP.conexion.enLinea()) {
      const n = (await this.cola()).length;
      await SRP.conexion.refrescar();
      if (op.manual) SRP.util.anunciar('Sin conexión. ' + this.textoCuenta(Math.max(n, 1)) + ' en el teléfono y ' + (n === 1 ? 'se enviará solo' : 'se enviarán solos') + ' cuando haya señal.', 'aviso');
      return { enviados: 0, pendientes: n };
    }
    this.enCurso = Math.max((await this.cola()).length, 1);
    await SRP.conexion.refrescar();
    let res;
    try { res = await SRP.cola.enviar(); } finally { this.enCurso = 0; }
    await this.alCambiar();
    SRP.mapa.refrescarFolios();
    // Sin la jornada activa, que se eliminó en el servidor, «Nuevo registro» pide elegir o iniciar otra
    const eliminadas = res.eliminadas.filter(Boolean);
    if (eliminadas.length && SRP.app.vista === 'registrar' && !SRP.formulario.estado.editando) await SRP.activa.preparar();
    // Una compartida que cerraron, o de la que el cabo ya salió: se trae al día y deja Nuevo registro si ya no registra en ella
    const salida = await SRP.activa.alSalirDeCompartidas(res);
    const n = res.enviados.size, pendientes = (await this.cola()).length;
    const fondo = { secundario: !op.manual };
    if (salida) SRP.util.anunciar(salida, 'aviso', fondo);
    else if (eliminadas.length && !res.rechazados) SRP.util.anunciar((eliminadas.length === 1 ? 'La jornada «' + eliminadas[0] + '» se eliminó' : 'Las jornadas «' + eliminadas.join('», «') + '» se eliminaron') +
      ' en el servidor: ya no ' + (eliminadas.length === 1 ? 'está' : 'están') + ' en este teléfono.', 'aviso', fondo);
    else if (res.cortado) SRP.util.anunciar('Se perdió la señal durante el envío. ' + this.textoCuenta(Math.max(pendientes, 1)) + ' en el teléfono; ' + (pendientes === 1 ? 'se enviará' : 'se enviarán') + ' cuando vuelva.', 'aviso', fondo);
    else if (res.error) SRP.util.anunciar('No se pudo enviar: ' + res.error, 'aviso', fondo);
    else if (res.rechazados) SRP.util.anunciar('El servidor no aceptó ' + this.textoCambios(res.rechazados) + '.' + (res.rechazados === 1 ? ' ' + this.motivoRechazo() + ' Revíselo' : ' Revíselos') + ' con «Revisar», arriba.', 'alerta', fondo);
    else if (n && !op.silencioso) SRP.util.anunciar((n === 1 ? '1 registro enviado' : n + ' registros enviados') + ' al servidor. Recepción confirmada.', undefined, fondo);
    return { enviados: n, pendientes, hora: SRP.util.ahoraISO() };
  },

  // El motivo del último cambio que el servidor no aceptó, como lo dice la ventana «Revisar»
  motivoRechazo() {
    const o = SRP.cola.rechazadas().sort((a, b) => String(b.rechazo.en).localeCompare(String(a.rechazo.en)))[0];
    return o ? SRP.rechazos.porque(o) : '';
  },

  textoCuenta(n) { return n === 1 ? 'El registro sigue guardado' : 'Los ' + n + ' registros siguen guardados'; },
  textoCambios(n) { return n === 1 ? '1 cambio' : n + ' cambios'; },

  // Todo lo que enseña el estado del envío se pone al día junto
  async alCambiar() {
    await SRP.conexion.refrescar();
    await this.pintarFranja();
    if (SRP.app.vista === 'registros') await SRP.registros.refrescarEnvio();
  },

  /* ---------- Fechas y horas para los avisos ---------- */

  // El día de una marca de tiempo, en la Ciudad de México, como «hoy»
  diaLocal(iso) { return SRP.util.diaDe(new Date(iso)); },

  // 'AAAA-MM-DD' -> 'miércoles 23 de septiembre'
  diaEnLetra(aaaammdd) {
    const [a, m, d] = aaaammdd.split('-').map(Number);
    return new Date(a, m - 1, d).toLocaleDateString('es-MX', { weekday: 'long', day: 'numeric', month: 'long' }).replace(',', '');
  },

  // La hora en la Ciudad de México, como el día
  hora(iso) {
    const o = { hour: '2-digit', minute: '2-digit', hourCycle: 'h23' };
    try { return new Date(iso).toLocaleTimeString('es-MX', Object.assign({ timeZone: SRP.CONFIG.ZONA }, o)); } catch (e) { return new Date(iso).toLocaleTimeString('es-MX', o); }
  },

  // Cómo se dice cuándo: «hoy a las 11:42», «el lunes 21 de septiembre a las 18:05»
  cuando(iso) {
    const dia = this.diaLocal(iso);
    return (dia === SRP.util.fechaHoy() ? 'hoy' : 'el ' + this.diaEnLetra(dia)) + ' a las ' + this.hora(iso);
  },

  /* ---------- Atraso ---------- */

  /* Hay atraso cuando algo espera envío desde un día anterior, o cuando ya pasó la hora de cierre
     de la jornada y hay pendientes de hoy. */
  atraso(pendientes) {
    if (!pendientes || !pendientes.length) return null;
    const hoy = SRP.util.fechaHoy();
    const dias = pendientes.map(r => this.diaLocal(r.fecha_registro)).sort();
    const viejos = dias.filter(d => d < hoy);
    if (viejos.length) return { tipo: 'dias', n: pendientes.length, desde: viejos[0] };
    if (Number(this.hora(SRP.util.ahoraISO()).slice(0, 2)) >= SRP.CONFIG.HORA_CIERRE_JORNADA) return { tipo: 'cierre', n: pendientes.length };
    return null;
  },

  /* Lo que el servidor no aceptó va antes que el atraso: no se envía solo, y el botón lleva a revisarlo.
     Si no, el atraso, con «Enviar ahora». */
  async pintarFranja() {
    const franja = this.el('franja-envio');
    if (!franja) return;
    const boton = this.el('btn-franja-enviar');
    const motivo = (m, icono, texto) => {
      if (franja.dataset.motivo === m) return;
      franja.dataset.motivo = m;
      boton.innerHTML = SRP.ICONOS.svg(icono, 'medio') + '<span>' + texto + '</span>';
    };
    const r = this.real() && SRP.sesion.usuario ? SRP.cola.rechazadas().length : 0;
    if (r) {
      motivo('rechazo', 'ver', 'Revisar');
      franja.hidden = false;
      this.el('franja-envio-texto').innerHTML = '<strong>El servidor no aceptó ' + this.textoCambios(r) + '.</strong> Siguen guardados en el teléfono; ' +
        (r === 1 ? 'revíselo para que no se quede' : 'revíselos para que no se queden') + ' sin enviar.';
      return;
    }
    const pend = this.activo() && SRP.sesion.usuario ? await this.pendientesPropios() : null;
    const a = this.atraso(pend);
    franja.hidden = !a;
    if (!a) return;
    motivo('atraso', 'senal', 'Enviar ahora');
    const hoy = this.diaEnLetra(SRP.util.fechaHoy());
    const cuenta = a.n === 1 ? '1 registro sin enviar' : a.n + ' registros sin enviar';
    const texto = a.tipo === 'dias'
      ? 'Hoy es ' + hoy + '. Tiene ' + cuenta + ' desde el ' + this.diaEnLetra(a.desde) + '.'
      : 'Son las ' + this.hora(SRP.util.ahoraISO()) + ' y tiene ' + cuenta + ' de hoy.';
    const consejo = SRP.conexion.enLinea()
      ? ' Hay conexión: toque «Enviar ahora».'
      : ' Busque señal o una red wifi antes de terminar: ' + (a.n === 1 ? 'se enviará solo' : 'se enviarán solos') + '. No borre los datos del navegador.';
    this.el('franja-envio-texto').innerHTML = '<strong>' + SRP.util.escapar(texto) + '</strong>' + SRP.util.escapar(consejo);
  },

  /* ---------- Guía «¿Qué hacer sin internet?» ---------- */

  async pintarGuia() {
    const caja = this.el('senal-cola');
    if (!caja || !this.activo()) return;
    this.el('senal-destino').innerHTML = '<strong>Sus registros se guardan primero en este teléfono</strong> y se envían solos al servidor en cuanto hay señal; ' +
      'no tiene que hacer nada.' + (this.simulado() ? ' En pruebas el servidor es simulado: nada sale del teléfono.' : '');
    // Con envío, lo que importa al cambiar de teléfono es no dejar nada sin enviar
    this.el('senal-cambio').innerHTML = '<strong>Si va a cambiar de teléfono</strong>, antes envíe lo pendiente: la pastilla de arriba debe decir «Al día».';
    // Sólo si hay algo en cola: cuántos y de qué días, del más reciente al más antiguo; las jornadas, aparte
    const p = await this.pendientesTodos();
    caja.hidden = !(p && p.total);
    if (caja.hidden) return;
    const pend = p.lista, partes = [];
    if (pend.length) {
      const porDia = {};
      pend.forEach(r => { const d = r.fecha_plantacion || this.diaLocal(r.fecha_registro); porDia[d] = (porDia[d] || 0) + 1; });
      const dias = Object.keys(porDia).sort().reverse().map(d => SRP.util.formatearFecha(d) + ' (' + porDia[d] + ')');
      const lista = dias.length > 1 ? dias.slice(0, -1).join(', ') + ' y ' + dias[dias.length - 1] : dias[0];
      partes.push((pend.length === 1 ? '1 registro por enviar' : pend.length + ' registros por enviar') + ': ' + lista + '.');
    }
    if (p.jornadas) partes.push((p.jornadas === 1 ? '1 jornada' : p.jornadas + ' jornadas') + ' por enviar.');
    // Lo que no sale aunque hay conexión no se arregla esperando
    if (this.real() && SRP.conexion.enLinea() && SRP.cola.atorada()) {
      partes.push('Hay cambios que no salen desde hace más de ' + SRP.CONFIG.MINUTOS_ENVIO_ATORADO + ' minutos, aunque hay conexión. Toque «Enviar ahora»; si siguen sin salir, avise a su coordinación.');
    }
    this.el('senal-cola-texto').textContent = partes.join(' ');
  },

  /* ---------- Arranque ---------- */

  /* Botón con estado de espera: texto a «Enviando…», aria-busy y deshabilitado mientras
     dura la operación, para que un envío con demora (o sin señal, que tarda en confirmar que no
     salió) no parezca un botón que no respondió. Vuelve a su texto e icono originales al terminar,
     pase lo que pase. */
  async conBoton(b, fn) {
    if (!b || b.disabled) return;
    const libre = SRP.util.ocupado(b, 'Enviando…');
    try { await fn(); }
    finally { libre(); }
  },

  iniciar() {
    if (!this.activo()) return;
    // «Simular sin señal» sólo existe en pruebas
    if (this.simulado()) {
      const b = this.el('btn-sin-senal');
      b.hidden = false;
      b.setAttribute('aria-checked', String(this.sinSenalForzada()));
      b.addEventListener('click', () => { SRP.app.menuCuenta(false); this.forzarSinSenal(!this.sinSenalForzada()); });
    }
    this.el('btn-enviar-ahora').addEventListener('click', async () => {
      await this.conBoton(this.el('btn-enviar-ahora'), async () => {
        await this.enviar({ manual: true });
        await this.pintarGuia();
      });
    });
    this.el('btn-franja-enviar').addEventListener('click', () => {
      if (this.el('franja-envio').dataset.motivo === 'rechazo') SRP.rechazos.abrir();
      else this.conBoton(this.el('btn-franja-enviar'), () => this.enviar({ manual: true }));
    });
    this.el('conexion').addEventListener('click', () => this.pintarGuia());
    // Al volver a la app (del fondo o de otra) y cada minuto: reintento y franja al día
    document.addEventListener('visibilitychange', () => { if (!document.hidden) this.enviar(); });
    setInterval(() => { this.enviar(); this.pintarFranja(); }, SRP.CONFIG.REINTENTO_ENVIO_MS);
  },

  // Al entrar: primero se intenta el envío de lo pendiente; lo que no salga queda en la franja
  async alEntrar() {
    if (!this.activo()) return;
    await this.pintarFranja();
    const pend = await this.pendientesPropios();
    const espera = this.real() && SRP.cola.ops.some(o => o.usuario_id === SRP.sesion.usuario.id && !o.rechazo);
    if (((pend && pend.length) || espera) && SRP.conexion.enLinea()) {
      const res = await this.enviar({ silencioso: true });
      if (res && res.enviados) SRP.util.anunciar('Se enviaron ' + (res.enviados === 1 ? '1 registro que estaba pendiente' : res.enviados + ' registros que estaban pendientes') + this.marca() + '.');
    }
  }
};
