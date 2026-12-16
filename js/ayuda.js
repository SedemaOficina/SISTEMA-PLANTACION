/* AYUDA: la ventana con el manual en PDF y el correo para reportar fallas o pedir mantenimiento (D362).
   Todas las cuentas la abren desde el menú de la cuenta («Ayuda y manual»); la Administración global, también
   desde su tarjeta de Configuración. Cada perfil descarga el manual del personal; la Administración global,
   además, el suyo.

   LOS MANUALES son los de esta versión: los arman herramientas/manual_personal.py y manual_administracion.py,
   viajan con la aplicación (herramientas/preparar_produccion.py los copia) y se piden con la marca de la versión
   (?v=), así que una versión nueva trae los suyos y nadie descarga uno viejo. La primera vez se piden a la red;
   el service worker guarda el que se bajó, y desde ahí se descarga también sin señal, hasta la versión siguiente.
   No se guardan de antemano: son varios megas que no todos van a usar.

   EL CORREO es SRP.CONFIG.AYUDA.CORREO. Vacío, la ventana no lo muestra. Es el mismo de «¿No puede entrar?» en la
   pantalla de entrada (SRP.app.iniciarContacto).

   Los mensajes van dentro de la ventana, no en el aviso de abajo: mientras la ventana está abierta, lo de
   atrás queda tapado. */
window.SRP = window.SRP || {};

SRP.ayuda = {
  el(id) { return document.getElementById(id); },

  // Lo que se descarga: la ruta en la aplicación, el nombre del archivo (con la versión, para saber cuál se tiene)
  manuales() {
    const A = SRP.CONFIG.AYUDA, v = SRP.CONFIG.VERSION;
    return {
      personal: { ruta: A.MANUAL_PERSONAL, nombre: 'Manual-Personal-SRP-' + v + '.pdf', titulo: 'Manual del personal del SRP' },
      administracion: { ruta: A.MANUAL_ADMINISTRACION, nombre: 'Manual-Administracion-SRP-' + v + '.pdf', titulo: 'Manual de la Administración del SRP' }
    };
  },

  iniciar() {
    const I = SRP.ICONOS;
    this.el('btn-manual-personal').innerHTML = I.svg('descargar', 'medio') + '<span>Manual del personal (PDF)</span>';
    this.el('btn-manual-administracion').innerHTML = I.svg('descargar', 'medio') + '<span>Manual de la Administración (PDF)</span>';
    this.el('btn-ayuda-copiar').innerHTML = I.svg('correo', 'medio') + '<span>Copiar el correo</span>';
    this.el('btn-ayuda').addEventListener('click', () => { SRP.app.menuCuenta(false); this.abrir(); });
    this.el('btn-ayuda-cerrar').addEventListener('click', () => this.el('dlg-ayuda').close());
    this.el('btn-manual-personal').addEventListener('click', (e) => this.descargar(e.currentTarget, 'personal'));
    this.el('btn-manual-administracion').addEventListener('click', (e) => this.descargar(e.currentTarget, 'administracion'));
    this.el('btn-ayuda-copiar').addEventListener('click', () => this.copiar());
  },

  abrir() {
    const u = SRP.sesion.usuario, p = u ? SRP.permisos.de(u) : {};
    // La Administración global es quien administra cuentas y catálogos, como en Configuración
    this.el('btn-manual-administracion').hidden = !(p.catalogos && p.usuarios);
    this.el('ayuda-contacto').hidden = !this.ponerCorreo(this.el('ayuda-correo'), 'Sistema de Registro de Plantaciones');
    this.el('ayuda-version').textContent = SRP.CONFIG.VERSION;
    this.estado('');
    this.el('dlg-ayuda').showModal();
  },

  correo() { return (SRP.CONFIG.AYUDA.CORREO || '').trim(); },

  // Escribe el correo en un enlace, con su asunto y la versión; false si la configuración no lo trae
  ponerCorreo(enlace, asunto) {
    const correo = this.correo();
    if (!correo) return false;
    enlace.textContent = correo;
    enlace.href = 'mailto:' + correo + '?subject=' + encodeURIComponent(asunto + ', versión ' + SRP.CONFIG.VERSION);
    return true;
  },

  estado(texto, tipo) {
    const e = this.el('ayuda-estado');
    e.textContent = texto;
    e.dataset.tipo = tipo || '';
    e.hidden = !texto;
  },

  async descargar(boton, cual) {
    const m = this.manuales()[cual];
    const libre = SRP.util.ocupado(boton, 'Descargando…', 'descargar');
    this.estado('');
    try {
      const r = await fetch(m.ruta + '?v=' + encodeURIComponent(SRP.CONFIG.VERSION));
      if (!r.ok) throw new Error('HTTP ' + r.status);
      const blob = await r.blob();
      const entregado = await SRP.reportes.entregarArchivo(blob.type === 'application/pdf' ? blob : new Blob([blob], { type: 'application/pdf' }), m.nombre, m.titulo);
      if (entregado !== 'cancelado') this.estado(entregado === 'descarga' ? 'Manual descargado: ' + m.nombre + '.' : 'Manual compartido.', 'exito');
    } catch (err) {
      this.estado('No se pudo descargar el manual. La primera vez necesita señal: inténtelo de nuevo cuando la tenga.', 'alerta');
    } finally {
      libre();
    }
  },

  async copiarCorreo() {
    const correo = this.correo();
    try {
      await navigator.clipboard.writeText(correo);
      return { ok: true, texto: 'Correo copiado: ' + correo + '.' };
    } catch (err) {
      return { ok: false, texto: 'No se pudo copiar. Mantenga el dedo sobre el correo para seleccionarlo.' };
    }
  },

  async copiar() {
    const r = await this.copiarCorreo();
    this.estado(r.texto, r.ok ? 'exito' : 'alerta');
  }
};
