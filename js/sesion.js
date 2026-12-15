/* SESIÓN (capa de autenticación aparte, Norma 1.5).
   Quién está dentro queda anotado en el dispositivo (localStorage) y su cuenta en el almacén: así el
   teléfono abre sin señal con la última sesión. Hay dos formas de entrar, según AUTENTICACION en config.js:

     simulado   con datos de prueba: basta un correo dado de alta; la contraseña no se verifica
     servidor   con datos reales: el servicio verifica correo y contraseña y abre la sesión con una cookie
                que la aplicación no ve. Al entrar bajan los catálogos y la cuenta, lo mínimo para abrir, y
                las cuentas que se ven y los parámetros; lo enviado se trae aparte (js/remoto.js).
                Al abrir con una sesión anotada se entra sin esperar y, si hay señal, se confirma con el
                servicio: si ya no la reconoce, se vuelve a pedir la contraseña sin perder lo capturado.
                Quien entra con una contraseña temporal escribe una propia antes de seguir: hasta entonces el
                servicio no le deja hacer nada más. */
window.SRP = window.SRP || {};

SRP.sesion = {
  usuario: null,
  temporal: null,   // { cuenta, actual }: entró con una contraseña temporal y todavía no escribe la suya
  confirmada: false,   // el servidor ya reconoció la sesión desde que se abrió la aplicación
  sello: null,      // el sello de los datos del servidor que conoce este teléfono, del almacén

  delServidor() { return SRP.CONFIG.AUTENTICACION.PROVEEDOR === 'servidor'; },

  async leer() {
    let id = null;
    try { id = localStorage.getItem(SRP.CONFIG.CLAVE_SESION); } catch (e) { /* almacenamiento bloqueado */ }
    if (!id) return null;
    const u = await SRP.almacen.uno('usuarios', id);
    // Una cuenta cuya institución se desactivó deja de entrar también con la sesión abierta
    this.usuario = u && u.activo && SRP.ref.accesoOrganizacion(SRP.ref.organizacionDe(u)).ok ? u : null;
    return this.usuario;
  },

  iniciar(usuario) {
    this.usuario = usuario;
    try { localStorage.setItem(SRP.CONFIG.CLAVE_SESION, usuario.id); } catch (e) { /* sin persistencia */ }
  },

  // Sale de la sesión en este dispositivo; lo capturado se queda en el almacén y lo enviado se suelta
  olvidar() {
    this.usuario = null;
    this.confirmada = false;
    SRP.remoto.vaciar();
    try { localStorage.removeItem(SRP.CONFIG.CLAVE_SESION); } catch (e) { /* nada que borrar */ }
  },

  // «Cerrar sesión» para todos; «Cambiar de perfil» (sólo pruebas) también pasa por aquí
  cerrar() {
    // El servicio cierra la suya; sin señal, vence sola. Lo enviado que guardaba el teléfono, se suelta
    if (this.delServidor() && this.usuario) { SRP.servidor.pedir('POST', '/acceso/salir'); SRP.cola.soltarEnviado(); }
    this.olvidar();
  },

  async autenticar(correo, clave, alEsperar) {
    return this.delServidor() ? this.autenticarEnServidor(correo, clave, alEsperar) : this.autenticarSimulado(correo);
  },

  /* ACCESO SIMULADO (versión de prueba).
     La contraseña NO se verifica: comprobarla en el navegador es seguridad aparente, porque
     cualquiera puede leer el código de la página. Lo único que se comprueba es que el correo
     corresponda a una cuenta dada de alta y activa, que es lo que permite probar el flujo y los
     perfiles. La verificación real la hace el servidor. */
  autenticarSimulado(correo) {
    // Con datos reales el acceso simulado no abre: cualquier contraseña serviría
    if (!SRP.CONFIG.ES_FICTICIO) {
      return { ok: false, motivo: 'El acceso simulado no abre con datos reales: se entra con las cuentas del servidor.' };
    }
    const buscado = SRP.util.normalizar(correo);
    const u = SRP.ref.usuarios.find(x => SRP.util.normalizar(x.correo) === buscado);
    if (!u) return { ok: false, motivo: 'Ese correo no está dado de alta. Solicite su cuenta a la Administración del sistema.' };
    if (!u.activo) return { ok: false, motivo: 'Esa cuenta está desactivada. Consulte con la Administración del sistema.' };
    const acceso = SRP.ref.accesoOrganizacion(SRP.ref.organizacionDe(u));
    if (!acceso.ok) return acceso;
    this.iniciar(u);
    return { ok: true, usuario: u };
  },

  /* ACCESO CON EL SERVIDOR. El mensaje de un rechazo es el del servicio: no dice si el correo existe. Con muchas personas
     entrando a la vez, el servidor web puede pedir que se espere (429 o 503, sin respuesta del servicio): no es un dato
     mal escrito, así que se vuelve a intentar solo, cada vez un poco después, y se avisa con `alEsperar`. Nada se marca
     en un campo (`general`): el servicio no dice si falló el correo o la contraseña, y lo demás no es de ninguno */
  ESPERAS_ENTRAR_MS: [1500, 3000, 5000, 8000],
  servidorOcupado(r) { return !r.ok && ([502, 503, 504].includes(r.estado) || (r.estado === 429 && r.codigo !== 'DEMASIADOS_INTENTOS')); },
  async autenticarEnServidor(correo, clave, alEsperar) {
    const entrar = () => SRP.servidor.pedir('POST', '/acceso/entrar', { correo, contrasena: clave });
    let r = await entrar();
    for (const ms of this.ESPERAS_ENTRAR_MS) {
      if (!this.servidorOcupado(r)) break;
      if (alEsperar) alEsperar();
      await new Promise(ya => setTimeout(ya, ms * (0.7 + Math.random() * 0.6)));
      r = await entrar();
    }
    if (this.servidorOcupado(r)) {
      return { ok: false, general: true, motivo: 'El servidor está ocupado o no responde por ahora; no es por su correo ni su contraseña. Espere un minuto y toque «Entrar» otra vez.' };
    }
    if (!r.ok) {
      return { ok: false, general: true,
        motivo: r.sinRed ? 'Para entrar hace falta conexión con el servidor. Intente de nuevo cuando tenga señal.' : r.mensaje };
    }
    await this.revisarSello(r.datos.sello, false);
    // Con una temporal, primero escribe una propia; la de ahora hace falta para cambiarla
    if (r.datos.debeCambiar) {
      this.temporal = { cuenta: r.datos.usuario, actual: clave };
      return { ok: false, temporal: true, cuenta: r.datos.usuario };
    }
    return this.abrir(r.datos.usuario);
  },

  // Lo mínimo para abrir: los catálogos y la propia cuenta. Si no bajan y no hay unos de antes, no se entra
  async abrir(cuenta) {
    let u;
    try {
      const catalogos = await SRP.remoto.bajarCatalogos();
      if (!catalogos.ok && !(await SRP.almacen.todos('instituciones')).length) {
        SRP.servidor.pedir('POST', '/acceso/salir');
        return { ok: false, motivo: catalogos.mensaje, general: true };
      }
      u = await this.ponerAlDia(cuenta);
    } catch (err) {
      // No se pudo guardar lo que bajó (p. ej. sin espacio): la sesión que abrió el servidor no se queda colgada
      SRP.servidor.pedir('POST', '/acceso/salir');
      throw err;
    }
    this.iniciar(u);
    this.confirmada = true;
    // Lo enviado llega mientras tanto, sin detener la entrada
    SRP.remoto.cargar();
    return { ok: true, usuario: u };
  },

  /* La contraseña propia en lugar de la temporal. El servicio la revisa con sus reglas y deja abierta sólo
     esta sesión; después se entra como siempre. */
  async cambiarTemporal(nueva) {
    const t = this.temporal;
    if (!t) return { ok: false, motivo: 'Vuelva a entrar con su contraseña temporal.' };
    const r = await SRP.servidor.pedir('POST', '/acceso/contrasena', { actual: t.actual, nueva });
    if (!r.ok) return { ok: false, motivo: r.sinRed ? 'Para cambiarla hace falta conexión con el servidor. Intente de nuevo cuando tenga señal.' : r.mensaje };
    this.temporal = null;
    return this.abrir(t.cuenta);
  },

  // Sale sin cambiarla: la sesión que abrió el servicio se cierra
  salirDeTemporal() {
    if (this.temporal) SRP.servidor.pedir('POST', '/acceso/salir');
    this.temporal = null;
  },

  /* Las cuentas que se ven y los parámetros, y la propia cuenta como la tiene el servicio, que siempre queda
     aunque la lista no baje */
  async ponerAlDia(cuenta) {
    await SRP.remoto.bajarCuentas();
    await SRP.remoto.bajarParametros();
    const u = Object.assign({}, await SRP.almacen.unoLocal('usuarios', cuenta.id), cuenta);
    await SRP.almacen.guardarConBitacora('usuarios', u);
    await SRP.ref.recargar();
    return u;
  },

  /* Al abrir con una sesión anotada: si hay señal, el servicio dice si la sigue reconociendo y cómo está la
     cuenta, se pone al día lo que se queda en el teléfono y se trae lo enviado. Sin señal se sigue con lo del
     almacén, lo enviado se avisa que falta y se vuelve a intentar solo (js/remoto.js). `o`: cómo se trae lo enviado */
  async confirmar(o) {
    if (!this.delServidor() || !this.usuario) return;
    const r = await SRP.servidor.pedir('GET', '/acceso/yo');
    if (!r.ok) {
      // Si la sesión ya no vale, SRP.servidor ya avisó
      if (this.usuario) SRP.remoto.noLlego(r);
      return;
    }
    if (!this.usuario) return;   // cerró sesión mientras llegaba
    // El servidor se vació después de la prueba: lo de este teléfono se borra y la pantalla vuelve a empezar
    if (await this.revisarSello(r.datos.sello, true)) return;
    // La Administración le dio una temporal: se entra con ella para escribir una propia
    if (r.datos.debeCambiar) { this.perdida('Su contraseña ahora es temporal: entre con ella para escribir una propia.'); return; }
    const antes = this.usuario;
    let u;
    try {
      await SRP.remoto.bajarCatalogos();
      u = await this.ponerAlDia(r.datos.usuario);
    } catch (err) {
      // No se pudo guardar lo que bajó (p. ej. sin espacio): se sigue con lo que había y lo enviado se trae de todos modos
      u = Object.assign({}, antes, r.datos.usuario);
    }
    if (!this.usuario) return;
    this.usuario = u;
    this.confirmada = true;
    // Si la Administración le cambió el perfil, la institución o el nombre, se vuelve a entrar con lo nuevo
    if (['perfil', 'organizacion_id', 'nombre_completo', 'activo'].some(k => antes[k] !== u[k])) SRP.app.entrar();
    return SRP.remoto.cargar(o);
  },

  /* EL SELLO DE LOS DATOS DEL SERVIDOR (servidor/src/modulos/srp/sello.ts). Llega al entrar y al confirmar la
     sesión, y viaja con lo que se envía. Cambia cuando el servidor se vacía después de la prueba en campo: lo que
     guarda este teléfono es de la prueba y se borra, en lugar de reenviarlo al servidor limpio. Se guarda en la misma
     base que la cola (js/almacen.js): si el navegador pierde una, pierde la otra, y el teléfono no puede quedarse con
     lo de la prueba sin el sello con que lo capturó. */
  AVISO_VACIADO: 'El servidor se vació después de la prueba: se borró lo que guardaba este teléfono.',
  async cargarSello() {
    this.sello = await SRP.almacen.leerAjuste('sello_servidor');
    // Donde lo guardaba la versión anterior: la migración 12 ya lo trajo, y una base nueva no debe volver a tomarlo
    try { localStorage.removeItem(SRP.CONFIG.CLAVE_SELLO_SERVIDOR); } catch (e) { /* sin almacenamiento del navegador */ }
  },
  selloServidor() { return this.sello; },

  /* Devuelve true si el servidor se vació y se borró lo de este teléfono; la primera vez sólo lo anota. El sello empieza
     con la fecha y la hora: sólo uno más nuevo que el guardado es un vaciado. Uno más viejo es un respaldo de antes del
     vaciado: no se borra nada y se conserva el guardado, así lo pendiente se recibe */
  async revisarSello(sello, recargar) {
    if (!sello) return false;
    const antes = this.sello;
    if (antes && sello > antes) { await this.servidorVaciado(sello, recargar); return true; }
    if (!antes) {
      this.sello = sello;
      try { await SRP.almacen.ponerAjuste('sello_servidor', sello); } catch (e) { /* se anota la próxima vez */ }
    }
    return false;
  },

  /* Se borran los árboles, las jornadas, la bitácora, lo pendiente de enviar y los borradores; se quedan la sesión,
     las cuentas y los catálogos. Con `recargar` la pantalla vuelve a empezar, porque lo que estaba a la vista ya no
     existe, y el aviso se da al abrir; al entrar no hace falta. */
  async servidorVaciado(sello, recargar) {
    if (this._vaciando) return;
    this._vaciando = true;
    await SRP.almacen.vaciarCapturas(sello);
    if (sello) this.sello = sello;
    SRP.remoto.vaciar();
    try {
      [SRP.formulario.CLAVE_BORRADOR, SRP.activa.CLAVE_BORRADOR, SRP.reportes.CLAVE_BORRADOR, SRP.activa.CLAVE_EXCESO].forEach(k => localStorage.removeItem(k));
    } catch (e) { /* sin almacenamiento: no había borradores */ }
    if (!recargar) { this._vaciando = false; SRP.util.anunciar(this.AVISO_VACIADO, 'aviso'); return; }
    try { sessionStorage.setItem(SRP.CONFIG.CLAVE_AVISO_VACIADO, '1'); } catch (e) { /* se recarga sin aviso */ }
    location.reload();
  },

  // Al abrir después de recargar por un servidor vaciado, el aviso una vez
  avisarVaciado() {
    let hay = false;
    try { hay = sessionStorage.getItem(SRP.CONFIG.CLAVE_AVISO_VACIADO) === '1'; sessionStorage.removeItem(SRP.CONFIG.CLAVE_AVISO_VACIADO); } catch (e) { return; }
    if (hay) setTimeout(() => SRP.util.anunciar(this.AVISO_VACIADO, 'aviso'), 600);
  },

  /* El servicio ya no reconoce la sesión: se vuelve a pedir la contraseña; lo capturado se queda. Con un árbol
     a medias no se saca a nadie del formulario: se avisa, y al guardarlo, el envío que sigue vuelve aquí */
  perdida(mensaje) {
    if (!this.usuario) return;
    if (SRP.app.vista === 'registrar' && SRP.formulario.aMedias()) {
      SRP.util.anunciar(mensaje + ' Termine el árbol: al guardarlo se le pedirá entrar.', 'aviso');
      return;
    }
    SRP.formulario.limpiar(true);
    this.olvidar();
    SRP.app.mostrarAcceso();
    SRP.util.anunciar(mensaje, 'aviso');
  }
};
