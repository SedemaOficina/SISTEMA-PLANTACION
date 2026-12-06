/* FOLIO DEL EJEMPLAR — nomenclatura adoptada y lo que de ella vive en el teléfono.

   FORMA: AAA-000-00000, 13 caracteres fijos, dos segmentos congelados al asignar:
     AAA-000    celda UGA del punto, por cruce contra la malla vigente al alta (EXT-000 si el
                punto queda fuera de la malla, dentro del margen del límite). AAA es el PREFIJO
                DE LA CELDA, no la alcaldía del árbol: difieren en el 4.3 % del territorio (un
                árbol en Milpa Alta puede llevar TLP-040). La alcaldía es su propio campo
     00000      consecutivo de la celda, de una tabla de secuencias PERPETUA y MONOTÓNICA:
                no se reinicia por ejercicio, administración ni versión del sistema (R5–R6)
   El origen del registro y el ejercicio no van en el folio: son campos de la base.
   La clave de especie NO forma parte del folio: un ejemplar se reidentifica cuantas veces haga
   falta sin que su folio cambie.

   QUIÉN LO EMITE. El servidor, una sola vez, al recibir el árbol y en la misma transacción (R3),
   con el UUID del registro como clave de idempotencia (R4): asignarFolio, en
   servidor/src/modulos/srp/recepcion-apoyo.ts. Toma el consecutivo de la tabla de secuencias por
   celda de la base y guarda aparte la celda, la versión de las capas y el punto con que lo
   asignó (R8). El teléfono no emite folios: el registro nace con el folio en nulo y la pantalla
   dice PROVISIONAL (R1) hasta que el servidor responde con el suyo; de un registro PROVISIONAL
   no sale ningún rótulo, placa ni reporte definitivo (R2). En el servidor también se queda
   PROVISIONAL el árbol cuyo territorio no se pudo ubicar (sin alcaldía o sin las tres capas;
   recibe su folio cuando se corrige el punto) y el de una celda que llegó al tope (R6).

   QUÉ HACE ESTE ARCHIVO. El patrón, la validación y lo que la pantalla enseña donde va el folio,
   con las mismas reglas que aplica el servidor. Con datos de prueba, además, simula la emisión
   (abajo), para ver el folio sin servidor. */
window.SRP = window.SRP || {};

SRP.folio = {
  PATRON: /^[A-Z]{3}-\d{3}-\d{5}$/,
  LARGO: 13,
  TECHO: 99999,   // consecutivo máximo por celda; al llegar aquí la celda no admite más folios (R6)
  PROVISIONAL: 'PROVISIONAL',

  // Los campos del registro que llena el folio: sólo él. Lo que se congela al asignarlo (R8) lo guarda el servidor aparte
  CAMPOS: ['folio'],

  valido(f) { return typeof f === 'string' && this.PATRON.test(f); },

  /* ¿Se le puede emitir folio? Con alcaldía y con las tres capas en su capa_version. Sin
     ellas el territorio está pendiente: no es lo mismo que un punto fuera de la malla (EXT-000). */
  puedeEmitir(r) {
    return !!(r && r.alcaldia && typeof r.capa_version === 'string' && ['alcaldias=', 'uga=', 'colonias='].every(k => r.capa_version.includes(k)));
  },

  /* Arma un folio a partir de sus partes. Sólo valida y compone: el consecutivo lo da la tabla
     de secuencias del servidor (R5), nunca MAX(folio)+1 ni un conteo de registros. La celda
     EXT-000 es la reservada para un punto fuera de la malla. Un consecutivo fuera de 1–99999 se
     rechaza: el desbordamiento se atiende con la regla de R6, no recortando ni reiniciando. */
  armar(uga, consecutivo) {
    const celda = uga && /^[A-Z]{3}-\d{3}$/.test(uga) ? uga : 'EXT-000';
    const n = Number(consecutivo);
    if (!Number.isInteger(n) || n < 1 || n > this.TECHO) throw new Error('Consecutivo fuera de rango para la celda ' + celda + ': ' + consecutivo);
    const f = celda + '-' + String(n).padStart(5, '0');
    if (!this.valido(f)) throw new Error('Folio mal formado: ' + f);
    return f;
  },

  // Lo que la pantalla enseña donde va el folio: el folio, o la leyenda mientras no exista
  texto(registro) {
    return registro && this.valido(registro.folio) ? registro.folio : this.PROVISIONAL;
  },

  /* ---------- SERVIDOR SIMULADO: sólo con datos de prueba ----------
     Para ver el folio en pantalla, lista, detalle y PDF sin servidor, con datos ficticios se
     simula la emisión como la hace el servidor: al haber conexión, cada registro sin folio
     recibe el suyo, una sola vez, con el consecutivo de una secuencia por celda que sólo avanza
     (R5–R6). La secuencia vive en este teléfono: dos teléfonos de prueba pueden repetir números,
     que es justo lo que el servidor real evita. Con ES_FICTICIO en false nada de esto corre. */
  simulado() { return !!SRP.CONFIG.ES_FICTICIO; },

  leerSecuencias() {
    try { return JSON.parse(localStorage.getItem(SRP.CONFIG.CLAVE_SECUENCIAS_PRUEBA) || '{}'); } catch (e) { return {}; }
  },

  // Lee e incrementa: nunca MAX(folio)+1 ni conteo de registros (R5–R6)
  siguiente(celda) {
    const s = this.leerSecuencias();
    const n = (s[celda] || 0) + 1;
    if (n > this.TECHO) throw new Error('La celda ' + celda + ' llegó al tope de ' + this.TECHO + ' folios (R6)');
    s[celda] = n;
    try { localStorage.setItem(SRP.CONFIG.CLAVE_SECUENCIAS_PRUEBA, JSON.stringify(s)); } catch (e) { /* sin persistencia */ }
    return n;
  },

  // Emite el folio de los registros de prueba que no lo tienen, en el orden en que se registraron
  async emitirPendientes() {
    if (!this.simulado() || !SRP.conexion.enLinea() || !SRP.sesion.usuario || !SRP.almacen.db) return 0;
    const pendientes = (await SRP.almacen.todos('plantaciones'))
      .filter(r => !this.valido(r.folio) && this.puedeEmitir(r))
      .sort((a, b) => String(a.fecha_registro).localeCompare(String(b.fecha_registro)));
    for (const r of pendientes) {
      // Si la sesión se cierra a medio envío (salir, cambiar de perfil, quitar la cuenta de
      // demostración con que se entró), se para aquí: lo que falta sale en el próximo envío
      if (!SRP.sesion.usuario) break;
      const celda = r.uga && /^[A-Z]{3}-\d{3}$/.test(r.uga) ? r.uga : 'EXT-000';
      const folio = this.armar(celda, this.siguiente(celda));
      const nuevo = Object.assign({}, r, { folio });
      await SRP.almacen.guardarConBitacora('plantaciones', nuevo,
        SRP.bitacora.entrada('FOLIO_ASIGNADO', 'plantacion', r.id, 'Folio ' + folio + ' (simulado, datos de prueba)'));
    }
    return pendientes.length;
  },

  // Cómo se escribe el folio junto a su aviso: el folio, o «PROVISIONAL» si aún no tiene
  textoLargo(registro) {
    if (!this.valido(registro.folio)) return this.PROVISIONAL;
    return registro.folio;
  }
};

// Acciones que escriben en el teléfono: si fallan, se dice qué no se pudo hacer
SRP.util.proteger(SRP.folio, { emitirPendientes: 'asignar los folios' });
