/* MI CUENTA: la ventana de sólo lectura con los datos de la cuenta que tiene la sesión —nombre, correo con el que
   entra, cargo, institución, área (si tiene; si es un bosque urbano, se dice) y perfil—, para que cada persona sepa
   con qué cuenta está y qué decirle a la Administración si algo está mal. Se abre desde el menú de la cuenta, primera
   opción, para todas las cuentas.

   No edita nada: los datos los cambia la Administración en Usuarios, y hoy el sistema no tiene «Cambiar contraseña»
   por dentro; quien la olvidó pide que se la restablezcan. Cuando se encienda el correo de las cuentas, el texto de la
   contraseña debe mencionar «¿Olvidó su contraseña?» de la entrada. */
window.SRP = window.SRP || {};

SRP.miCuenta = {
  el(id) { return document.getElementById(id); },

  iniciar() {
    this.el('btn-mi-cuenta').addEventListener('click', () => { SRP.app.menuCuenta(false); this.abrir(); });
    this.el('btn-mi-cuenta-cerrar').addEventListener('click', () => this.el('dlg-mi-cuenta').close());
  },

  // Los renglones que se muestran: [etiqueta, texto]; el área y el bosque, sólo si los hay
  filas(u) {
    const area = u.area_id ? SRP.ref.catalogoPorId[u.area_id] : null;
    return [
      ['Nombre', SRP.util.nombreCompleto(u)],
      ['Correo con el que entra', u.correo || ''],
      ['Cargo', u.cargo_rol || ''],
      ['Institución', SRP.ref.nombreOrganizacion(u.organizacion_id || SRP.CONFIG.ORGANIZACION_SEDEMA)],
      ['Área', area ? area.nombre : ''],
      ['Bosque urbano', area && area.bosque_id ? SRP.derivacion.nombreBosque(area.bosque_id) : ''],
      ['Perfil', SRP.permisos.de(u).etiqueta]
    ].filter(([, v]) => v);
  },

  abrir() {
    const u = SRP.sesion.usuario;
    if (!u) return;
    const esc = SRP.util.escapar;
    this.el('mi-cuenta-datos').innerHTML = this.filas(u).map(([k, v]) => '<div class="mi-cuenta-fila"><dt>' + esc(k) + '</dt><dd>' + esc(v) + '</dd></div>').join('');
    this.el('mi-cuenta-contacto').hidden = !SRP.ayuda.ponerCorreo(this.el('mi-cuenta-correo'), 'Mi cuenta en el Sistema de Registro de Plantaciones');
    this.el('dlg-mi-cuenta').showModal();
  }
};
