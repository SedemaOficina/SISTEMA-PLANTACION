/* EL CORREO DE LAS CUENTAS (D368). En la entrada: «¿Olvidó su contraseña?», que pide un código, y «Tengo un código», con el
   que se pone la contraseña; sirve igual para el código de una invitación. En Usuarios, la invitación (js/usuarios.js).
   Los correos los arma y los manda el servidor.

   APAGADO mientras el servidor no tenga esas rutas: lo decide SRP.CONFIG.AUTENTICACION.CORREO_CUENTAS. Apagado no se ve
   nada, y la dirección con #codigo —a donde lleva el botón del correo— abre la entrada de siempre.

   Qué responde el servidor: POST /acceso/olvide contesta lo mismo exista o no la cuenta, así que aquí tampoco se dice.
   POST /acceso/codigo no abre sesión: después se entra como siempre. Las reglas de la contraseña las revisa él, y su
   mensaje va en el campo. Se decide por `codigo`; el `mensaje` se muestra tal cual. */
window.SRP = window.SRP || {};

SRP.correoCuentas = {
  ESPERA_OTRO_MS: 60000,          // entre un código y otro: lo que pide el servidor
  ANCLA: '#codigo',
  SIN_FUNCION: 'Esta función todavía no está disponible.',
  desde: 0,                       // cuándo se puede pedir otro
  reloj: null,

  el(id) { return document.getElementById(id); },
  hay() { return SRP.CONFIG.AUTENTICACION.CORREO_CUENTAS === true && SRP.sesion.delServidor(); },

  iniciar() {
    if (!this.hay()) return;
    this.el('acceso-enlaces').hidden = false;
    this.el('btn-acceso-olvide').addEventListener('click', () => this.abrirOlvide(this.el('acceso-correo').value.trim()));
    this.el('btn-acceso-codigo').addEventListener('click', () => this.abrirCodigo(this.el('acceso-correo').value.trim()));
    document.querySelectorAll('[data-volver]').forEach(b => b.addEventListener('click', () => this.volver(this.correoEscrito())));
    this.el('form-olvide').addEventListener('submit', (e) => { e.preventDefault(); this.pedir(); });
    this.el('form-codigo').addEventListener('submit', (e) => { e.preventDefault(); this.guardar(); });
    this.el('btn-codigo-otro').addEventListener('click', () => this.pedirOtro());
    // Copiado del correo llega con espacios: se quitan al escribirlo, no al enviarlo, para que se vea lo que se manda
    this.el('codigo-numero').addEventListener('input', (e) => {
      const limpio = e.target.value.replace(/\s+/g, '');
      if (limpio !== e.target.value) e.target.value = limpio;
    });
    // El botón del correo, con el sistema ya abierto en esa pestaña
    window.addEventListener('hashchange', () => this.alAbrir());
  },

  // La dirección con #codigo abre esa pantalla. Con una sesión abierta no se interrumpe: se dice qué hacer
  alAbrir() {
    if (location.hash !== this.ANCLA) return;
    try { history.replaceState(history.state, '', location.pathname + location.search); } catch (e) { /* sin historial */ }
    if (!this.hay()) return;
    if (SRP.sesion.usuario) SRP.util.anunciar('En este equipo hay una sesión abierta. Para usar el código, ciérrela y toque «Tengo un código».', 'aviso');
    else this.abrirCodigo('');
  },

  correoEscrito() { return this.el(this.el('form-olvide').hidden ? 'codigo-correo' : 'olvide-correo').value.trim(); },

  volver(correo) {
    SRP.app.mostrarAcceso();
    this.el('form-codigo').reset();   // ninguna contraseña escrita se queda en la pantalla
    this.el('acceso-correo').value = correo || '';
    this.el(correo ? 'acceso-clave' : 'acceso-correo').focus();
  },

  abrirOlvide(correo) {
    SRP.app.pasoAcceso('form-olvide');
    this.limpiar('olvide-errores', ['olvide-correo']);
    this.el('olvide-correo').value = correo;
    this.el('olvide-correo').focus();
  },

  CAMPOS: ['codigo-correo', 'codigo-numero', 'codigo-nueva', 'codigo-otra'],
  // `aviso`: lo que respondió el servidor al pedir el código
  abrirCodigo(correo, aviso) {
    SRP.app.pasoAcceso('form-codigo');
    this.el('form-codigo').reset();
    SRP.app.verClave('chk-codigo-mostrar', false);
    this.limpiar('codigo-errores', this.CAMPOS);
    this.avisar(aviso || '');
    this.el('codigo-correo').value = correo;
    this.contar();
    this.el(correo ? 'codigo-numero' : 'codigo-correo').focus();
  },

  limpiar(caja, campos) { this.el(caja).hidden = true; SRP.util.erroresEnCampos([], campos); },
  avisar(texto) { const a = this.el('codigo-aviso'); a.hidden = !texto; a.textContent = texto; },

  // Lo que impide seguir y no es de un campo. La ruta que el servidor no tiene contesta 404
  motivo(r) {
    if (SRP.sesion.servidorOcupado(r)) return 'El servidor está ocupado por ahora. Espere un minuto e intente de nuevo.';
    if (r.sinRed) return 'Hace falta conexión con el servidor. Intente de nuevo cuando tenga señal.';
    if (r.estado === 404) return this.SIN_FUNCION;
    return r.mensaje;
  },

  revisarCorreo(correo) {
    return !correo ? 'Escriba su correo.' : /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(correo) ? '' : 'Escriba un correo válido.';
  },

  // El código, para el correo que se diga; si el servidor lo acepta, el siguiente espera un minuto
  async solicitar(correo, boton, texto) {
    const libre = SRP.util.ocupado(boton, texto, 'correo');
    let r;
    try { r = await SRP.servidor.pedir('POST', '/acceso/olvide', { correo }); } finally { libre(); }
    if (r.ok) this.desde = Date.now() + this.ESPERA_OTRO_MS;
    return r;
  },

  async pedir() {
    const correo = this.el('olvide-correo').value.trim(), falta = this.revisarCorreo(correo), boton = this.el('btn-olvide-enviar');
    if (SRP.util.resumenErrores(this.el('olvide-errores'), falta ? [['olvide-correo', falta]] : [], ['olvide-correo']) || boton.disabled) return;
    const r = await this.solicitar(correo, boton, 'Enviando…');
    if (!r.ok) { SRP.app.noSePudoEntrar(this.el('olvide-errores'), ['olvide-correo'], null, this.motivo(r), 'No se pudo pedir el código'); return; }
    this.abrirCodigo(correo, r.datos.mensaje);
  },

  async pedirOtro() {
    const correo = this.el('codigo-correo').value.trim(), falta = this.revisarCorreo(correo), caja = this.el('codigo-errores');
    if (SRP.util.resumenErrores(caja, falta ? [['codigo-correo', falta]] : [], this.CAMPOS)) return;
    this.avisar('');
    const r = await this.solicitar(correo, this.el('btn-codigo-otro'), 'Pidiendo…');
    this.contar();
    if (!r.ok) { SRP.app.noSePudoEntrar(caja, this.CAMPOS, null, this.motivo(r), 'No se pudo pedir el código'); return; }
    // El nuevo anula los anteriores: el escrito ya no sirve
    this.avisar(r.datos.mensaje);
    this.el('codigo-numero').value = '';
    this.el('codigo-numero').focus();
  },

  // «Pedir otro código» dice cuánto falta y se enciende solo
  contar() {
    const b = this.el('btn-codigo-otro'), pinta = () => {
      const faltan = Math.ceil((this.desde - Date.now()) / 1000);
      b.disabled = faltan > 0;
      b.textContent = faltan > 0 ? 'Pedir otro código en ' + faltan + ' s' : 'Pedir otro código';
      if (faltan <= 0) clearInterval(this.reloj);
    };
    clearInterval(this.reloj);
    this.reloj = setInterval(pinta, 1000);
    pinta();
  },

  async guardar() {
    const v = id => this.el(id).value, caja = this.el('codigo-errores'), boton = this.el('btn-codigo-guardar');
    const correo = v('codigo-correo').trim(), codigo = v('codigo-numero').replace(/\s+/g, ''), nueva = v('codigo-nueva'), otra = v('codigo-otra');
    const errores = [], falta = this.revisarCorreo(correo);
    if (falta) errores.push(['codigo-correo', falta]);
    if (!/^\d{6}$/.test(codigo)) errores.push(['codigo-numero', codigo ? 'El código lleva 6 números.' : 'Escriba el código que le llegó por correo.']);
    if (!nueva) errores.push(['codigo-nueva', 'Escriba su contraseña nueva.']);
    if (!otra) errores.push(['codigo-otra', 'Escríbala otra vez.']);
    else if (nueva && otra !== nueva) errores.push(['codigo-otra', 'Las dos no coinciden: escríbalas igual.']);
    if (SRP.util.resumenErrores(caja, errores, this.CAMPOS) || boton.disabled) return;
    const libre = SRP.util.ocupado(boton, 'Guardando…', 'candado');
    let r;
    try { r = await SRP.servidor.pedir('POST', '/acceso/codigo', { correo, codigo, nueva }); } finally { libre(); }
    if (r.ok) {
      this.desde = 0;
      this.volver(correo);
      SRP.util.anunciar('Listo. Ya puede entrar con su contraseña nueva.', 'exito');
      return;
    }
    this.avisar('');
    const campo = { CODIGO_INVALIDO: 'codigo-numero', NUEVA_INVALIDA: 'codigo-nueva' }[r.codigo];
    if (campo) SRP.util.resumenErrores(caja, [[campo, r.mensaje + (r.codigo === 'CODIGO_INVALIDO' ? ' Revíselo o toque «Pedir otro código».' : '')]], this.CAMPOS);
    else SRP.app.noSePudoEntrar(caja, this.CAMPOS, null, this.motivo(r), 'La contraseña no cambió');
  }
};
