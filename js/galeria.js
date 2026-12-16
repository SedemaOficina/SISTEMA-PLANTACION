/* FOTOGRAFÍAS: GALERÍA PARA COORDINACIÓN Y ADMINISTRACIÓN.

   PARA QUÉ. Quien coordina o administra necesita ver las fotografías de los árboles registrados
   y llevárselas: para un informe, para revisar un sitio o para responder una solicitud. La
   galería enseña las fotografías de los registros activos que alcanza quien entró (las de su
   institución o todas), con la zona de filtros compartida (js/filtros.js): buscar, periodo y, en «Más
   filtros», jornada, quién registró, especie, programa, alcaldía e institución.

   QUÉ SE PUEDE HACER. Tocar una fotografía la abre grande con los datos del árbol (especie,
   fecha, cabo, folio, lugar) y dos salidas: «Descargar» esa foto y «Ver registro». Arriba,
   «Descargar todas» arma un ZIP con las fotografías filtradas, cada una con nombre legible:
   Foto_<folio o identificador>_<fecha>_<especie>.jpg. El ZIP se arma aquí, sin biblioteca:
   las fotografías ya son JPEG y no se comprimen más (modo «almacenar»). En teléfono se
   comparte con las apps del dispositivo; en computadora se descarga.

   El cabo no tiene galería: sus fotografías las ve en cada registro. */
window.SRP = window.SRP || {};

SRP.galeria = {
  zona: null,
  get filtro() { return this.zona.filtro; },
  jornadasPorId: {},
  fotos: [],
  pagina: 1,
  actual: null,

  el(id) { return document.getElementById(id); },

  iniciar() {
    const jor = r => this.jornadasPorId[r.jornada_id] || null;
    const org = r => (jor(r) && jor(r).organizacion_id) || (SRP.ref.usuarioPorId[r.cabo_id] || {}).organizacion_id || '';
    const OTRA = '__otra';
    this.zona = SRP.zonaFiltros.crear({
      raiz: 'galeria-filtros', p: 'galeria', todas: 'Todas',
      buscar: { etiqueta: 'Buscar', marcador: 'Especie, jornada o colonia', texto: r => { const e = SRP.ref.especieDe(r); return [e.comun, e.cientifico, jor(r) && jor(r).nombre, r.colonia].filter(Boolean).join(' '); } },
      fecha: r => r.fecha_plantacion,
      listas: [
        // Las jornadas con fotografías en las fechas elegidas, la más reciente arriba
        { clave: 'jornada', etiqueta: 'Jornada', vacio: 'Todas', conPeriodo: true, valor: r => r.jornada_id,
          nombre: id => { const j = this.jornadasPorId[id]; return j ? j.nombre + ' · ' + SRP.util.formatearFecha(j.fecha) : 'Jornada'; },
          orden: (a, b) => { const x = this.jornadasPorId[a] || {}, y = this.jornadasPorId[b] || {}; return String(y.fecha).localeCompare(String(x.fecha)) || String(y.fecha_inicio).localeCompare(String(x.fecha_inicio)); } },
        { clave: 'cabo', etiqueta: 'Quién registró', ficha: 'Registró', vacio: 'Todos', personas: true, valor: r => SRP.ref.quienRegistro(r) },
        { clave: 'especie', etiqueta: 'Especie', vacio: 'Todas', valor: r => r.especie_id || OTRA, nombre: id => id === OTRA ? 'Otra especie' : SRP.ref.nombreCatalogo(id) },
        { clave: 'programa', etiqueta: 'Programa', vacio: 'Todos', valor: r => r.programa_id, nombre: id => SRP.ref.nombreCatalogo(id) },
        { clave: 'alcaldia', etiqueta: 'Alcaldía', vacio: 'Todas', valor: r => SRP.ref.alcaldia(r.alcaldia) }
      ],
      org,
      alCambiar: () => this.pintar()
    });
    // Fotografías vive dentro de Supervisión, que para el cabo es «Mi avance»: se vuelve a ella
    this.el('btn-galeria-volver').addEventListener('click', () => SRP.app.mostrarVista('supervision'));
    this.el('galeria-vacio').addEventListener('click', (e) => {
      const b = e.target.closest('button[data-vacio]'); if (!b) return;
      if (b.dataset.vacio === 'registrar') { SRP.app.mostrarVista('registrar'); return; }
      this.zona.reiniciar(false);
    });
    this.el('galeria-rejilla').addEventListener('click', (e) => {
      const b = e.target.closest('button[data-id]'); if (!b) return;
      const r = this.fotos.find(x => x.id === b.dataset.id); if (r) this.abrir(r);
    });
    this.el('btn-galeria-zip').addEventListener('click', () => this.descargarTodas());
    this.el('btn-foto-descargar').addEventListener('click', () => { if (this.actual) this.descargar(this.actual); });
    this.el('btn-foto-registro').addEventListener('click', () => {
      if (!this.actual) return;
      this.el('dlg-foto').close();
      SRP.registros.verDetalle(this.actual);
    });
    this.el('btn-foto-cerrar').addEventListener('click', () => this.el('dlg-foto').close());
    this.el('btn-galeria-zip').innerHTML = SRP.ICONOS.svg('descargar', 'medio') + '<span>Descargar todas</span>';
    this.el('btn-foto-descargar').innerHTML = SRP.ICONOS.svg('descargar', 'medio') + '<span>Descargar</span>';
    this.el('btn-foto-registro').innerHTML = SRP.ICONOS.svg('ver', 'medio') + '<span>Ver detalle</span>';
  },

  /* ---------- Datos ---------- */

  async conFoto() {
    const u = SRP.sesion.usuario;
    return (await SRP.almacen.porIndice('plantaciones', 'estatus', 'activo'))
      .filter(r => SRP.foto.fuente(r) && SRP.permisos.alcanza(u, r, SRP.ref.usuarioPorId))   // sólo imágenes válidas, o del servidor
      .sort((a, b) => b.fecha_plantacion.localeCompare(a.fecha_plantacion) || b.fecha_registro.localeCompare(a.fecha_registro));
  },

  async preparar() {
    // El cabo ve y descarga sólo sus fotografías, y vuelve a «Mi avance»
    const propias = SRP.permisos.de(SRP.sesion.usuario).alcance === 'propios';
    this.el('btn-galeria-volver').lastChild.textContent = propias ? 'Mi avance' : 'Supervisión';
    await this.pintar();
  },

  aplicarAtajo(atajo) { this.zona.aplicarAtajo(atajo); },

  async pintar() {
    const f = this.filtro;
    this.jornadasPorId = Object.fromEntries((await SRP.almacen.todos('jornadas')).map(j => [j.id, j]));
    this.fotos = SRP.util.ordenar(this.zona.usar(await this.conFoto()), 'fotografias');
    SRP.util.pintarOrden(this.el('galeria-orden'), 'fotografias', () => { this.pagina = 1; this.pintar(); });
    const esc = SRP.util.escapar;
    /* Por páginas, como Registros y Jornadas: sólo se cargan las imágenes de la página que se ve. La
       cuenta, el peso y «Descargar todas» siguen siendo de todo lo filtrado. Otro filtro vuelve a la primera. */
    const clave = JSON.stringify(f);
    if (clave !== this._claveFiltro) { this._claveFiltro = clave; this.pagina = 1; }
    const info = SRP.util.paginar(this.fotos, this.pagina, 'galeria-paginas');
    this.pagina = info.pagina;
    SRP.util.pintarPaginador(this.el('galeria-paginas'), info, 'fotografía', 'fotografías', (p) => {
      this.pagina = p; this.pintar(); SRP.util.subirA(this.el('galeria-cuenta'));
    });
    // El cabo sólo ve sus fotografías: su nombre no se le repite en cada una
    const propias = SRP.permisos.de(SRP.sesion.usuario).alcance === 'propios';
    this.el('galeria-rejilla').innerHTML = info.items.map(r => {
      const e = SRP.ref.especieDe(r);
      const j = r.jornada_id && this.jornadasPorId[r.jornada_id];
      return '<li><button type="button" class="galeria-foto" data-id="' + SRP.util.escapar(r.id) + '" aria-label="' + esc(e.comun) + ', ' + esc(SRP.util.formatearFecha(r.fecha_plantacion)) + (j ? ', ' + esc(j.nombre) : '') + (propias ? '' : ', ' + esc(SRP.ref.nombreUsuario(r.cabo_id))) + '">' +
        '<img ' + SRP.foto.atributos(r) + ' alt="" loading="lazy">' +
        '<span class="galeria-pie">' + esc(e.comun) + '<br>' + (j ? '<span class="galeria-jornada">' + esc(j.nombre) + '</span> · ' : '') + esc(SRP.util.formatearFecha(r.fecha_plantacion)) + '</span></button></li>';
    }).join('');
    const n = this.fotos.length;
    // El peso se sabe de las que guarda el teléfono; las del servidor no se bajan para pesarlas
    const peso = this.fotos.reduce((s, r) => s + SRP.foto.pesoDe(SRP.util.fotoSegura(r.foto_base64) || ''), 0);
    this.el('galeria-cuenta').textContent = n ? (n === 1 ? '1 fotografía' : n + ' fotografías') + (peso ? ' · ' + SRP.foto.formatearPeso(peso) : '') : '';
    this.el('btn-galeria-zip').disabled = !n;
    const vacio = this.el('galeria-vacio');
    vacio.hidden = n > 0;
    // Estado vacío con salida: con filtros, quitarlos; sin fotografías, ir a registrar
    if (!n) vacio.innerHTML = this.zona.activo()
      ? SRP.util.htmlVacio('camara', 'No hay fotografías con estos filtros.', 'Pruebe con otra jornada, otro día u otra persona.', [{ accion: 'todas', texto: 'Ver todas' }])
      : SRP.util.htmlVacio('camara', 'Todavía no hay fotografías.', 'Aparecen aquí las que se agregan a los registros; la fotografía es opcional.',
          [SRP.permisos.de(SRP.sesion.usuario).registrar ? { accion: 'registrar', texto: 'Registrar árbol', clase: 'btn-primario', icono: 'mas' } : null]);
  },

  /* ---------- Una fotografía ---------- */

  /* `op.desdeDetalle`: la abre la ficha del registro (D358). Va encima de ella, así que sin «Ver detalle»: al
     cerrarla, la ficha sigue ahí */
  async abrir(r, op) {
    this.actual = r;
    this.el('btn-foto-registro').hidden = !!(op && op.desdeDetalle);
    const esc = SRP.util.escapar;
    const e = SRP.ref.especieDe(r);
    const jornada = r.jornada_id ? await SRP.almacen.uno('jornadas', r.jornada_id) : null;
    this.el('dlg-foto-titulo').textContent = e.comun;
    const img = this.el('dlg-foto-img'), src = SRP.foto.fuente(r);
    img.hidden = false;
    img.src = src;
    img.toggleAttribute('data-foto-servidor', !src.startsWith('data:'));
    this.el('dlg-foto-img').alt = 'Fotografía del ' + e.comun + ' registrado el ' + SRP.util.formatearFecha(r.fecha_plantacion);
    /* Sin folio, como el detalle del registro. Quién registró, sólo a quien ve las fotografías de varias
       personas: el cabo ve sólo las suyas */
    const propias = SRP.permisos.de(SRP.sesion.usuario).alcance === 'propios';
    this.el('dlg-foto-datos').innerHTML = [
      ['Jornada', jornada ? jornada.nombre : 'Sin jornada'],
      ['Fecha de plantación', SRP.util.formatearFecha(r.fecha_plantacion)],
      propias ? null : ['Registró', SRP.ref.nombreUsuario(SRP.ref.quienRegistro(r))],
      ['Lugar', [SRP.ref.alcaldia(r.alcaldia), r.colonia ? SRP.ref.colonia(r.colonia) : ''].filter(Boolean).join(', ')],
      ['Archivo', this.nombreFoto(r) + (SRP.util.fotoSegura(r.foto_base64) ? ' · ' + SRP.foto.formatearPeso(SRP.foto.pesoDe(r.foto_base64)) : '')]
    ].filter(Boolean).map(([k, v]) => '<div class="revision-fila revision-fila-sola"><dt>' + k + '</dt><dd>' + esc(v) + '</dd></div>').join('');
    this.el('dlg-foto').showModal();
  },

  // Nombre legible y seguro para cualquier sistema de archivos: Foto_CUH-021-00001_2026-09-23_Fresno.jpg, con la extensión de su tipo
  EXTENSION: { 'image/jpeg': '.jpg', 'image/png': '.png', 'image/webp': '.webp' },
  nombreFoto(r, tipo) {
    const e = SRP.ref.especieDe(r);
    const limpio = t => String(t || '').normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^A-Za-z0-9-]+/g, '_').replace(/^_+|_+$/g, '');
    const clave = SRP.folio.valido(r.folio) ? r.folio : r.id.slice(0, 8);
    return 'Foto_' + limpio(clave) + '_' + r.fecha_plantacion + '_' + limpio(e.comun).slice(0, 30) + (this.EXTENSION[String(tipo || '').split(';')[0]] || '.jpg');
  },

  async descargar(r) {
    const b = await SRP.foto.bytes(r);
    if (!b) { SRP.util.anunciar('No se pudo bajar la fotografía del servidor. Intente de nuevo con señal.', 'alerta'); return; }
    const blob = new Blob([b.datos], { type: b.tipo });
    const res = await SRP.reportes.entregarArchivo(blob, this.nombreFoto(r, b.tipo), 'Fotografía del registro');
    if (res !== 'cancelado') SRP.util.anunciarSilencioso('Fotografía descargada.');
  },

  async descargarTodas() {
    if (!SRP.permisos.exigir('galeria.descargar')) return;
    if (!this.fotos.length) return;
    const b = this.el('btn-galeria-zip');
    // Armar el ZIP puede tardar con muchas fotografías: el botón cambia de texto y queda con
    // aria-busy mientras dura, para que no parezca colgado.
    const libre = SRP.util.ocupado(b, 'Armando…');
    try {
      // El armado es síncrono y ocupa el hilo: se cede un cuadro para que «Armando…» se pinte antes
      await new Promise(r => requestAnimationFrame(() => setTimeout(r, 0)));
      // Las del servidor se piden de seis en seis; las que no llegan se cuentan y se dicen
      const nombres = new Set(), entradas = [];
      let faltan = 0;
      for (let i = 0; i < this.fotos.length; i += 6) {
        const lote = this.fotos.slice(i, i + 6);
        const bytes = await Promise.all(lote.map(r => SRP.foto.bytes(r)));
        lote.forEach((r, k) => {
          if (!bytes[k]) { faltan++; return; }
          let n = this.nombreFoto(r, bytes[k].tipo);
          if (nombres.has(n)) n = n.replace(/(\.\w+)$/, '_' + r.id.slice(0, 6) + '$1');   // dos árboles de la misma especie sin folio
          nombres.add(n);
          entradas.push({ nombre: n, datos: bytes[k].datos, fecha: new Date(r.fecha_registro || Date.now()) });
        });
      }
      if (!entradas.length) throw new Error('ninguna fotografía llegó del servidor; intente de nuevo con señal');
      const blob = SRP.zip.armar(entradas);
      const f = this.filtro;
      const limpio = t => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^A-Za-z0-9]+/g, '_').replace(/^_|_$/g, '');
      const j = f.jornada && this.jornadasPorId[f.jornada];
      /* Con una jornada elegida, el ZIP lleva su nombre y su fecha. Si las fotografías son de un solo cabo
         —las suyas, las de quien se eligió en «Quién registró» o las de una jornada—, también su nombre */
      const u = SRP.sesion.usuario;
      const cabo = f.cabo ? SRP.ref.nombreUsuario(f.cabo) : SRP.permisos.de(u).alcance === 'propios' ? SRP.util.nombreCompleto(u) : j ? SRP.ref.nombreUsuario(SRP.ref.quienRegistro(j)) : '';
      const nombre = 'Fotografias_SRP' + (j ? '_' + limpio(j.nombre).slice(0, 40) + '_' + j.fecha : (f.dia ? '_' + f.dia : '')) + (cabo ? '_' + limpio(cabo) : '') + '.zip';
      const res = await SRP.reportes.entregarArchivo(blob, nombre, 'Fotografías de los registros');
      if (res !== 'cancelado') SRP.util.anunciar((entradas.length === 1 ? '1 fotografía' : entradas.length + ' fotografías') + ' en ' + nombre + ' (' + SRP.foto.formatearPeso(blob.size) + ').' +
        (faltan ? ' ' + (faltan === 1 ? '1 no se pudo bajar' : faltan + ' no se pudieron bajar') + ' del servidor.' : ''), faltan ? 'aviso' : undefined);
    } catch (err) {
      SRP.util.anunciar('No se pudo armar el archivo: ' + err.message, 'alerta');
    } finally {
      libre();
    }
  }
};

/* ZIP SIN COMPRIMIR (método «almacenar»), suficiente para fotografías JPEG que ya vienen
   comprimidas. Formato PKZIP: encabezado local + datos por archivo, directorio central y fin de
   directorio. CRC-32 con tabla. Fechas en formato DOS. */
SRP.zip = {
  _tabla: null,

  tabla() {
    if (this._tabla) return this._tabla;
    const t = new Uint32Array(256);
    for (let n = 0; n < 256; n++) {
      let c = n;
      for (let k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1;
      t[n] = c >>> 0;
    }
    return (this._tabla = t);
  },

  crc32(bytes) {
    const t = this.tabla();
    let c = 0xFFFFFFFF;
    for (let i = 0; i < bytes.length; i++) c = t[(c ^ bytes[i]) & 0xFF] ^ (c >>> 8);
    return (c ^ 0xFFFFFFFF) >>> 0;
  },

  fechaDos(d) {
    const hora = (d.getHours() << 11) | (d.getMinutes() << 5) | (d.getSeconds() >> 1);
    const fecha = ((d.getFullYear() - 1980) << 9) | ((d.getMonth() + 1) << 5) | d.getDate();
    return { hora, fecha };
  },

  // entradas: [{ nombre, datos: Uint8Array, fecha: Date }] → Blob
  armar(entradas) {
    const enc = new TextEncoder();
    const partes = [];
    const central = [];
    let desplazamiento = 0;
    const u16 = (v) => [v & 0xFF, (v >>> 8) & 0xFF];
    const u32 = (v) => [v & 0xFF, (v >>> 8) & 0xFF, (v >>> 16) & 0xFF, (v >>> 24) & 0xFF];
    entradas.forEach(e => {
      const nombre = enc.encode(e.nombre);
      const crc = this.crc32(e.datos);
      const { hora, fecha } = this.fechaDos(e.fecha || new Date());
      const local = new Uint8Array([
        0x50, 0x4B, 0x03, 0x04, ...u16(20), ...u16(0x0800), ...u16(0), ...u16(hora), ...u16(fecha),
        ...u32(crc), ...u32(e.datos.length), ...u32(e.datos.length), ...u16(nombre.length), ...u16(0)
      ]);
      partes.push(local, nombre, e.datos);
      central.push(new Uint8Array([
        0x50, 0x4B, 0x01, 0x02, ...u16(20), ...u16(20), ...u16(0x0800), ...u16(0), ...u16(hora), ...u16(fecha),
        ...u32(crc), ...u32(e.datos.length), ...u32(e.datos.length), ...u16(nombre.length), ...u16(0), ...u16(0),
        ...u16(0), ...u16(0), ...u32(0), ...u32(desplazamiento)
      ]), nombre);
      desplazamiento += local.length + nombre.length + e.datos.length;
    });
    const tamCentral = central.reduce((s, p) => s + p.length, 0);
    const fin = new Uint8Array([
      0x50, 0x4B, 0x05, 0x06, ...u16(0), ...u16(0), ...u16(entradas.length), ...u16(entradas.length),
      ...u32(tamCentral), ...u32(desplazamiento), ...u16(0)
    ]);
    return new Blob([...partes, ...central, fin], { type: 'application/zip' });
  }
};
