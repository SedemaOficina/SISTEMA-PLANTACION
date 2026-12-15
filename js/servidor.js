/* EL SERVIDOR: cómo habla la aplicación con el servicio del SRP, en CONFIG.API del mismo sitio. Sólo con
   datos reales; con datos de prueba nada sale del teléfono.

   Cada pedido devuelve, sin lanzar nunca:
     { ok: true, datos }                          lo que respondió el servicio, siempre en JSON
     { ok: false, sinRed: true, mensaje }         no hubo respuesta del servicio: sin señal, el servicio caído,
                                                  tardó más de ESPERA_SERVIDOR_MS —más al subir y al bajar lo
                                                  que pesa—, o contestó otro (una página
                                                  de mantenimiento, el portal de una red wifi). Lo capturado
                                                  sigue aquí
     { ok: false, estado, codigo, mensaje, errores }   el servicio no aceptó el pedido; el mensaje es para
                                                  la persona y el código, para la aplicación

   La sesión es una cookie sólo HTTP que guarda el navegador: la aplicación no la ve ni la toca. Si el
   servicio ya no la reconoce (SIN_SESION o SESION_…), se avisa a SRP.sesion, que pide volver a entrar sin
   perder lo capturado.

   Lo que se envía lleva el sello de los datos (X-SRP-Sello): lo de la cola, el que estaba vigente cuando se
   anotó (js/cola.js); lo demás, el que conoce el teléfono. Si el servidor se vació después de la prueba,
   responde SELLO_DISTINTO: no es un rechazo de lo enviado sino que ya no va, y SRP.sesion borra lo que
   guardaba el teléfono. */
window.SRP = window.SRP || {};

SRP.servidor = {
  /* Con señal lenta, lo que pesa tarda: una fotografía o un envío se da por perdido en 3 veces ESPERA_SERVIDOR_MS, y lo
     que baja tiene 5 desde que empezó a llegar. Con los 20 s de siempre, un teléfono a 100 kbps nunca terminaba de subir
     una fotografía; y sin límite al bajar, una descarga a medias se quedaba en «Trayendo lo enviado…» para siempre */
  VECES_SUBIR: 3, VECES_BAJAR: 5,

  // `opciones.sello`: el de lo que se envía, si no es el que conoce el teléfono; null, sin sello
  pedir(metodo, ruta, cuerpo, opciones) {
    return this.mandar(metodo, ruta, cuerpo === undefined ? undefined : JSON.stringify(cuerpo), cuerpo === undefined ? null : 'application/json', opciones);
  },

  // Una fotografía, tal cual: sus bytes y su tipo
  subir(ruta, datos, tipo, opciones) { return this.mandar('PUT', ruta, datos, tipo, opciones); },

  async mandar(metodo, ruta, cuerpo, tipo, opciones) {
    const C = SRP.CONFIG, ctrl = new AbortController();
    const sello = metodo === 'GET' ? null : opciones && 'sello' in opciones ? opciones.sello : SRP.sesion.selloServidor();
    const pesa = metodo === 'PUT' || ruta === '/envios';
    let reloj = setTimeout(() => ctrl.abort(), C.ESPERA_SERVIDOR_MS * (pesa ? this.VECES_SUBIR : 1));
    let r;
    try {
      r = await fetch(C.API + ruta, {
        method: metodo, credentials: 'same-origin', cache: 'no-store', signal: ctrl.signal,
        headers: Object.assign(tipo ? { 'content-type': tipo } : {}, sello ? { 'x-srp-sello': sello } : {}), body: cuerpo
      });
    } catch (e) {
      return { ok: false, sinRed: true, mensaje: 'No hay conexión con el servidor. Lo capturado se guarda en este equipo.' };
    } finally {
      clearTimeout(reloj);
    }
    let datos = null;
    reloj = setTimeout(() => ctrl.abort(), C.ESPERA_SERVIDOR_MS * this.VECES_BAJAR);
    try { datos = await r.json(); } catch (e) { /* sin cuerpo, se cortó a medias o no es del servicio */ }
    clearTimeout(reloj);
    // La hora del servicio, para avisar si la del teléfono está mal (js/reloj.js); la de otro no cuenta
    if (datos && typeof datos === 'object') SRP.reloj.anotar(r.headers.get('date'));
    // El servicio siempre contesta en JSON: un «correcto» sin él lo dio otro, y no confirma nada
    if (r.ok && (datos === null || typeof datos !== 'object')) return { ok: false, sinRed: true, mensaje: 'El servidor no respondió. Lo capturado se guarda en este equipo.' };
    if (r.ok) return { ok: true, estado: r.status, datos };
    // El servidor web contesta por el servicio cuando éste no responde: es como no tener conexión
    if (r.status >= 502 && r.status <= 504) return { ok: false, sinRed: true, estado: r.status, mensaje: 'El servidor no responde por ahora. Lo capturado se guarda en este equipo.' };
    const codigo = (datos && datos.codigo) || 'ERROR';
    const mensaje = (datos && datos.mensaje) || 'El servidor no pudo atender el pedido (error ' + r.status + ').';
    if (r.status === 401 && ruta !== '/acceso/entrar' && (codigo === 'SIN_SESION' || codigo.startsWith('SESION_'))) SRP.sesion.perdida(mensaje);
    // Como sin conexión: lo enviado no pasa a «Revisar»; se borra con lo demás del teléfono
    if (r.status === 409 && codigo === 'SELLO_DISTINTO') { SRP.sesion.servidorVaciado(datos.sello, true); return { ok: false, sinRed: true, mensaje }; }
    return { ok: false, estado: r.status, codigo, mensaje, errores: (datos && datos.errores) || [] };
  }
};
