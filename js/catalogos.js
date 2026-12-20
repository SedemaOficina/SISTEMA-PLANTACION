/* EDITOR DE CATÁLOGOS (sólo Administración global).
   Regla: un valor con uso no se elimina, se desactiva. Todo cambio va a la bitácora.

   ESPECIES. El catálogo es el real del SIA (assets/catalogos/catalogo-especies.js): la clave es el
   id_especie ESP-0000, se asigna en consecutivo, no se edita y no se vuelve a dar, ni la de una especie
   que se eliminó (la recuerda la bitácora); nombre común y científico son
   obligatorios; tipo de distribución con los cuatro valores del SNIB; otros nombres comunes,
   forma de crecimiento, id SNIB e id EncicloVida son opcionales y viajan con la especie. Género y
   epíteto se derivan del nombre científico al guardar.

   VEHÍCULOS. La placa es el nombre y lo que se elige en el cierre del reporte; modelo y tipo
   son obligatorios y se ponen solos al elegirla. La clave es la placa sin espacios, se fija al
   darla de alta y no se muestra: dos placas que sólo difieren en espacios son la misma.

   INSTITUCIONES (tipo `organizacion`). A cuál pertenece cada cuenta y cuál ejecutó cada jornada.
   Aquí, y sólo aquí, la Administración agrega a solicitud dependencias de gobierno, empresas y
   organizaciones civiles, las renombra y las desactiva (desactivar corta el acceso de sus cuentas);
   no se eliminan. El tipo se elige al agregarla y no cambia; la clave la pone el sistema. Las 16
   alcaldías ya vienen dadas de alta: sólo se activan y desactivan. La Secretaría no se desactiva.

   SOLICITANTES (tipo `solicitante`). Quién solicita una jornada; se eligen al iniciar o editar
   una jornada. Llevan nombre y tipo (los de SRP.ref.TIPOS_SOLICITANTE), que agrupa la lista; la
   clave la pone el sistema. Se agregan, se editan y se desactivan; sin uso, se eliminan. No son
   instituciones: no tienen cuentas ni ejecutan jornadas.

   CON DATOS REALES los catálogos viven en el servidor. Cada cambio va allá, que lo revisa con las
   mismas reglas y lo anota en su bitácora; el teléfono guarda el renglón que le devuelve. El uso de
   cada valor también lo cuenta el servidor, con todos los registros. Sin conexión se consulta lo
   guardado, pero nada cambia. */
window.SRP = window.SRP || {};

SRP.catalogos = {
  tipo: 'programa', editando: null, usos: {},
  claveTocada: false,   // deja de sugerir en cuanto la persona escribe su propia clave
  clavesUsadas: [],     // claves de especie que recuerda la bitácora, aunque la especie ya no exista
  ETIQUETA: { programa: 'programa', area: 'área', especie: 'especie', vehiculo: 'vehículo', organizacion: 'institución', solicitante: 'solicitante' },
  CAMPOS_ESPECIE: ['cat-cientifico', 'cat-distribucion', 'cat-otros-nombres', 'cat-forma', 'cat-paleta', 'cat-fruto', 'cat-snib', 'cat-enciclovida'],
  // Respuestas admitidas, las mismas del libro de origen del catálogo
  PALETA: ['Sí', 'No'],
  FRUTO: ['Sí', 'No', 'Por determinar'],
  CAMPOS_VEHICULO: ['cat-modelo', 'cat-tipo-vehiculo'],
  CAMPOS_TIPO: ['cat-tipo-org', 'cat-tipo-sol', 'cat-bosque'],
  // El tipo de una institución o de un solicitante, y el orden de sus tipos
  tipoDe(c) { return c.tipo === 'solicitante' ? c.tipo_solicitante || '' : c.tipo_organizacion || ''; },
  tiposDe(tipo) { return tipo === 'solicitante' ? SRP.ref.TIPOS_SOLICITANTE : SRP.ref.TIPOS_INSTITUCION; },
  // En el catálogo una alcaldía va sólo con su nombre: que es alcaldía lo dice su tipo
  nombreDe(c) { return c.nombre; },
  // Una alcaldía no se renombra ni se desactiva: son las 16 de la Ciudad
  esFija(c) { return c.tipo === 'organizacion' && c.tipo_organizacion === 'Alcaldía'; },
  // La placa sin espacios ni guiones: así se comparan «1234AB» y «1234 AB»
  clavePlaca(placa) { return String(placa || '').toUpperCase().replace(/[^A-Z0-9]/g, ''); },

  el(id) { return document.getElementById(id); },
  real() { return SRP.remoto.activo(); },
  tabla() { return SRP.almacen.TABLA_DE_TIPO[this.tipo]; },

  iniciar() {
    this.el('cat-tipos').addEventListener('click', (e) => {
      const b = e.target.closest('.chip'); if (!b) return;
      this.tipo = b.dataset.tipo;
      this.el('cat-tipos').querySelectorAll('.chip').forEach(c => c.setAttribute('aria-pressed', String(c === b)));
      this.el('cat-buscar').value = '';
      this.el('cat-filtro-tipo').value = '';
      this.el('cat-filtro-especie').value = '';
      this.preparar();
    });
    this.el('cat-buscar').addEventListener('input', () => this.pintar());
    this.el('cat-filtro-tipo').addEventListener('change', () => this.pintar());
    this.el('cat-filtro-especie').addEventListener('change', () => this.pintar());
    // La clave se propone a partir del nombre mientras nadie la edite a mano (no en especies: consecutivo fijo)
    this.el('cat-nombre').addEventListener('input', (e) => {
      // La placa se escribe y se ve en mayúsculas
      if (this.tipo === 'vehiculo') { const pos = e.target.selectionStart; e.target.value = e.target.value.toUpperCase(); e.target.setSelectionRange(pos, pos); return; }
      if (this.editando || this.claveTocada || this.tipo === 'especie') return;
      this.el('cat-clave').value = this.claveLibre(SRP.util.claveDesdeNombre(this.el('cat-nombre').value));
    });
    // La clave siempre se guarda y se ve en mayúsculas, se escriba como se escriba
    this.el('cat-clave').addEventListener('input', (e) => {
      this.claveTocada = true;
      const pos = e.target.selectionStart;
      e.target.value = e.target.value.toUpperCase().replace(/[^A-Z0-9_]/g, '_');
      e.target.setSelectionRange(pos, pos);
    });
    this.el('btn-cat-agregar').addEventListener('click', () => this.abrirFormulario(null));
    SRP.ICONOS.poner(this.el('btn-cat-excel'), 'descargar', 'medio');
    this.el('btn-cat-excel').addEventListener('click', () => this.descargarEspecies());
    SRP.ICONOS.poner(this.el('btn-cat-escritas'), 'ver', 'medio');
    this.el('btn-cat-escritas').addEventListener('click', () => SRP.app.mostrarVista('revision-especies'));
    this.el('cat-forma-botones').addEventListener('click', (e) => {
      const b = e.target.closest('.chip'); if (b) this.alternarForma(b.dataset.forma);
    });
    ['cat-paleta-botones', 'cat-fruto-botones'].forEach(id => this.el(id).addEventListener('click', (e) => {
      const b = e.target.closest('.chip'); if (b) this.elegirRespuesta(this.el(id), b.dataset.valor);
    }));
    this.el('cat-tipos-org-botones').addEventListener('click', (e) => {
      const b = e.target.closest('.chip'); if (b) b.setAttribute('aria-pressed', String(b.getAttribute('aria-pressed') !== 'true'));
    });
    this.el('form-catalogo').addEventListener('submit', (e) => { e.preventDefault(); this.guardar(); });
    this.el('tabla-catalogo').addEventListener('click', (e) => {
      // Tocar la tarjeta (fuera de la tuerca) abre la edición
      if (!e.target.closest('.c-acciones, thead')) {
        const tr = e.target.closest('tr[data-id]');
        if (tr && SRP.util.esSeleccion(e, tr)) return;   // seleccionar texto para copiarlo no abre nada
        if (tr && !this.esFija(SRP.ref.catalogoPorId[tr.dataset.id])) { this.abrirFormulario(SRP.ref.catalogoPorId[tr.dataset.id]); return; }
      }
      const b = e.target.closest('button[data-accion]'); if (!b) return;
      const item = SRP.ref.catalogoPorId[b.dataset.id];
      if (b.dataset.accion === 'editar') this.abrirFormulario(item);
      if (b.dataset.accion === 'estado') this.cambiarEstado(item);
      if (b.dataset.accion === 'eliminar') this.eliminar(item);
    });
  },

  async preparar() {
    // Árboles (también los eliminados: siguen en el historial), jornadas y cuentas que lo usan.
    // Con datos reales los cuenta el servidor; si no responde, el uso no se sabe (null)
    this.usos = this.real() ? await this.usosDelServidor() : await SRP.ref.usosDe('catalogos');
    if (this.tipo === 'especie') this.clavesUsadas = await SRP.bitacora.clavesDeEspecies();
    // Buscar en especies, instituciones y solicitantes; estos dos también por tipo
    const esOrg = this.tipo === 'organizacion', esSol = this.tipo === 'solicitante', conTipo = esOrg || esSol;
    this.el('caja-cat-buscar').hidden = this.tipo !== 'especie' && !conTipo;
    this.el('cat-buscar-etiqueta').textContent = esOrg ? 'Buscar institución' : esSol ? 'Buscar solicitante' : 'Buscar especie';
    this.el('cat-buscar').placeholder = esOrg ? 'Nombre o clave' : esSol ? 'Nombre' : 'Nombre o clave ESP';
    this.el('caja-cat-filtro-tipo').hidden = !conTipo;
    this.el('cat-filtro-tipo-etiqueta').textContent = esSol ? 'Tipo de solicitante' : 'Tipo de institución';
    if (conTipo) { const sel = this.el('cat-filtro-tipo'), antes = sel.value; sel.innerHTML = SRP.util.opciones('Todos', this.tiposDe(this.tipo).map(t => [t, t])); sel.value = antes; }
    this.el('btn-cat-excel').hidden = this.tipo !== 'especie';
    this.el('caja-cat-filtro-especie').hidden = this.tipo !== 'especie';
    // Lo escrito en «Otra especie» se consulta desde aquí, con su cuenta a la vista
    this.el('btn-cat-escritas').hidden = this.tipo !== 'especie';
    if (this.tipo === 'especie') SRP.especiesRevision.cuantas().then(n => { this.el('btn-cat-escritas-texto').textContent = 'Especies escritas (' + n.toLocaleString('es-MX') + ')'; });
    this.el('btn-cat-agregar').innerHTML = SRP.ICONOS.svg('mas', 'medio') + '<span>Agregar ' + this.ETIQUETA[this.tipo] + '</span>';
    this.el('cat-nota-org').hidden = this.tipo !== 'organizacion';
    this.el('cat-nota-sol').hidden = !esSol;
    this.pintar();
  },

  pintar() {
    const esc = SRP.util.escapar;
    const q = SRP.util.normalizar(this.el('cat-buscar').value);
    const esEspecie = this.tipo === 'especie', esVehiculo = this.tipo === 'vehiculo', esOrg = this.tipo === 'organizacion', esPrograma = this.tipo === 'programa';
    // Instituciones y solicitantes llevan tipo y no muestran clave
    const esSol = this.tipo === 'solicitante', conTipo = esOrg || esSol, tipos = this.tiposDe(this.tipo);
    const textoOrg = (c) => this.tipoDe(c);
    // «12 árboles y 3 jornadas», «2 cuentas», «Sin uso»; «Sin dato» si el servidor no lo dijo
    const textoUso = (id) => !this.usos ? 'Sin dato' : SRP.ref.textoUsos(this.usos[id]) || 'Sin uso';
    const tipoOrg = conTipo ? this.el('cat-filtro-tipo').value : '';
    const coincide = c => !q || (conTipo ? [this.nombreDe(c), c.clave].some(t => SRP.util.normalizar(t).includes(q)) : SRP.ref.especieCoincide(c, q));
    // Instituciones y solicitantes, agrupados por tipo (en el orden de los tipos) y por nombre dentro de cada uno
    // Especies: sólo las de fruto comestible o sólo las de fuera de la paleta vegetal
    const marca = esEspecie ? this.el('cat-filtro-especie').value : '';
    const conMarca = c => !marca || (marca === 'fruto' ? c.fruto_comestible === 'Sí' : c.paleta_vegetal === 'No');
    const items = SRP.ref.deTipo(this.tipo, false).filter(c => coincide(c) && conMarca(c) && (!tipoOrg || this.tipoDe(c) === tipoOrg));
    if (conTipo) items.sort((a, b) => tipos.indexOf(this.tipoDe(a)) - tipos.indexOf(this.tipoDe(b)) ||
      this.nombreDe(a).localeCompare(this.nombreDe(b), 'es'));
    const cab = '<thead><tr><th scope="col">' + (esEspecie ? 'Nombre común' : esVehiculo ? 'Placa' : 'Nombre') + '</th>' +
      (esEspecie ? '<th scope="col">Nombre científico</th><th scope="col">Distribución</th>' : '') +
      (conTipo ? '<th scope="col">Tipo</th>' : '') +
      (esVehiculo ? '<th scope="col">Modelo</th><th scope="col">Tipo</th>' : conTipo ? '' : '<th scope="col">Clave</th>') +
      (esPrograma ? '<th scope="col">Quién lo usa</th>' : '') +
      '<th scope="col">Estado</th><th scope="col">Uso</th><th scope="col">Acciones</th></tr></thead>';
    const filas = items.map(c => {
      const uso = this.usos ? SRP.ref.totalUsos(this.usos[c.id]) : null;
      // Acciones en el menú de la tuerca; Eliminar sólo si se sabe que no tiene uso
      // Instituciones: se renombran y se desactivan, no se eliminan; las alcaldías sólo se activan y
      // desactivan. La Secretaría no se desactiva: sus cuentas administran el sistema
      const fija = this.esFija(c);
      const items = fija ? [] : [{ accion: 'editar', texto: esOrg ? 'Renombrar' : 'Editar', icono: 'lapiz' }];
      if (!SRP.ref.esSedema(c.id)) items.push({ accion: 'estado', texto: c.activo ? 'Desactivar' : 'Activar', icono: c.activo ? 'cerrar' : 'palomita' });
      if (uso === 0 && !esOrg) items.push({ accion: 'eliminar', texto: 'Eliminar', icono: 'basura', peligro: true });
      // data-etiqueta: en teléfono cada renglón se muestra como ficha con su etiqueta
      // Sólo se marca lo inactivo: casi todo está activo y marcarlo en cada renglón no distingue nada
      const estado = c.activo ? '' : '<span class="estado-texto" data-activo="false">Inactivo</span>';
      // Clases c-*: en teléfono la fila es una tarjeta compacta: título, científico, un
      // renglón de resumen y la tuerca arriba a la derecha; el resto de celdas se oculta ahí
      // Marcas de la especie: fuera de la paleta vegetal (advertencia) y fruto comestible
      const marcas = esEspecie ? this.marcasEspecie(c) : '';
      return '<tr data-id="' + SRP.util.escapar(c.id) + '"' + (fija ? ' data-fija="true"' : '') + '><td class="c-titulo" data-etiqueta="Nombre">' + esc(this.nombreDe(c)) + marcas + (c.bosque_id ? '<small class="tabla-detalle">Bosque urbano: ' + esc(SRP.derivacion.nombreBosque(c.bosque_id)) + '</small>' : '') + '</td>' +
        (esEspecie ? '<td class="c-sub" data-etiqueta="Científico"><i>' + esc(c.nombre_cientifico) + '</i>' +
          (c.otros_nombres_comunes ? '<small class="tabla-detalle">También: ' + esc(c.otros_nombres_comunes) + '</small>' : '') +
          '</td><td class="c-movil-oculta" data-etiqueta="Distribución">' + esc(c.tipo_distribucion || '') + '</td>' : '') +
        (conTipo ? '<td class="c-movil-oculta" data-etiqueta="Tipo">' + esc(textoOrg(c)) + '</td>' : '') +
        (esVehiculo ? '<td class="c-movil-oculta" data-etiqueta="Modelo">' + esc(c.modelo || '') + '</td><td class="c-movil-oculta" data-etiqueta="Tipo">' + esc(c.tipo_vehiculo || '') + '</td>'
          : conTipo ? '' : '<td class="c-movil-oculta" data-etiqueta="Clave">' + esc(c.clave) + '</td>') +
        (esPrograma ? '<td class="c-movil-oculta" data-etiqueta="Quién lo usa">' + esc(SRP.ref.textoUsoPrograma(c)) + '</td>' : '') +
        '<td class="c-movil-oculta" data-etiqueta="Estado">' + estado + '</td>' +
        '<td class="c-movil-oculta" data-etiqueta="Uso">' + textoUso(c.id) + '</td>' +
        '<td class="c-acciones" data-etiqueta="Acciones">' + (items.length ? SRP.ICONOS.menuAcciones(c.id, c.nombre, items) : '<span class="nota">Fija</span>') + '</td>' +
        '<td class="c-resumen">' + estado + '<span>' + (esVehiculo ? [esc(c.modelo || ''), esc(c.tipo_vehiculo || ''), textoUso(c.id)]
          : [conTipo ? '' : esc(c.clave), esEspecie ? esc(c.tipo_distribucion || '') : '', conTipo ? esc(textoOrg(c)) : '', esPrograma ? esc(SRP.ref.textoUsoPrograma(c)) : '', textoUso(c.id)]).filter(Boolean).join(' · ') + '</span></td></tr>';
    }).join('');
    this.el('tabla-catalogo').innerHTML = cab + '<tbody>' + (filas || '<tr><td colspan="8">Sin resultados.</td></tr>') + '</tbody>';
    SRP.util.ordenable(this.el('tabla-catalogo'));
    // Cuántos hay y cuántos coinciden
    const nombres = { programa: ['programa', 'programas'], area: ['área', 'áreas'], especie: ['especie', 'especies'], vehiculo: ['vehículo', 'vehículos'], organizacion: ['institución', 'instituciones'], solicitante: ['solicitante', 'solicitantes'] }[this.tipo];
    const total = SRP.ref.deTipo(this.tipo, false).length;
    const pal = (n) => n === 1 ? nombres[0] : nombres[1];
    // Y cuántos están inactivos: «79 especies · 3 inactivas»
    const inactivos = SRP.ref.deTipo(this.tipo, false).filter(c => !c.activo).length;
    const femenino = this.tipo === 'area' || this.tipo === 'especie' || this.tipo === 'organizacion';
    this.el('cat-cuenta').textContent = (q || tipoOrg || marca ? items.length + ' de ' + total + ' ' + pal(total) : total + ' ' + pal(total)) +
      (inactivos ? ' · ' + inactivos + ' ' + (femenino ? (inactivos === 1 ? 'inactiva' : 'inactivas') : (inactivos === 1 ? 'inactivo' : 'inactivos')) : '');
  },

  /* FORMA DE CRECIMIENTO CON BOTONES. Una especie puede tener varias (Árbol, Arbusto), así
     que cada botón se marca o desmarca por su cuenta. El texto se guarda separado por comas, en
     el orden de la lista; una forma que ya traiga el catálogo y no esté en la lista se conserva
     como botón. */
  FORMAS: ['Árbol', 'Arbusto', 'Palma', 'Sufrútice', 'Liana', 'Hierba'],

  pintarFormas() {
    const actuales = this.el('cat-forma').value.split(',').map(t => t.trim()).filter(Boolean);
    const todas = this.FORMAS.concat(actuales.filter(f => !this.FORMAS.includes(f)));
    this.el('cat-forma-botones').innerHTML = todas.map(f =>
      '<button type="button" class="chip" data-forma="' + SRP.util.escapar(f) + '" aria-pressed="' + actuales.includes(f) + '">' + SRP.util.escapar(f) + '</button>').join('');
  },

  alternarForma(forma) {
    const orden = [...this.el('cat-forma-botones').querySelectorAll('.chip')].map(b => b.dataset.forma);
    const actuales = new Set(this.el('cat-forma').value.split(',').map(t => t.trim()).filter(Boolean));
    if (actuales.has(forma)) actuales.delete(forma); else actuales.add(forma);
    this.el('cat-forma').value = orden.filter(f => actuales.has(f)).join(', ');
    this.el('cat-forma-botones').querySelectorAll('.chip').forEach(b => b.setAttribute('aria-pressed', String(actuales.has(b.dataset.forma))));
  },

  /* PALETA VEGETAL Y FRUTO COMESTIBLE: una respuesta por pregunta. Al dar de alta no hay ninguna
     marcada: las dos son obligatorias y se eligen a propósito. El campo oculto guarda la elegida. */
  pintarRespuestas(grupo, valores, actual) {
    const esc = SRP.util.escapar;
    grupo.innerHTML = valores.map(v => '<button type="button" class="chip" data-valor="' + esc(v) + '" aria-pressed="' + (v === actual) + '">' + esc(v) + '</button>').join('');
    this.el(grupo.dataset.campo).value = actual;
  },
  elegirRespuesta(grupo, valor) {
    grupo.querySelectorAll('.chip').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.valor === valor)));
    const campo = this.el(grupo.dataset.campo);
    campo.value = valor;
    SRP.util.quitarErrorCampo(campo);
  },
  // En la lista: «Fuera de la paleta» sólo cuando lo es (las demás sí son de ella) y «Fruto comestible»
  marcasEspecie(c) {
    const m = [];
    if (c.paleta_vegetal === 'No') m.push('<span class="marca-especie marca-fuera">Fuera de la paleta</span>');
    if (c.fruto_comestible === 'Sí') m.push('<span class="marca-especie marca-fruto">Fruto comestible</span>');
    return m.length ? '<span class="marcas-especie">' + m.join('') + '</span>' : '';
  },

  /* EL CATÁLOGO DE ESPECIES EN EXCEL, con la forma del libro de origen del SIA: la hoja «especies»
     con sus once columnas y nombres de campo, y las hojas «diccionario_datos» y «catalogos». Así el
     archivo que sale de aquí se revisa y se vuelve a cargar con las mismas herramientas que el
     original. Van todas las especies, también las inactivas y las dadas de alta en el sistema. */
  CAMPOS_ORIGEN: ['id_especie', 'genero', 'especie', 'nombre_cientifico', 'nombre_comun', 'otros_nombres_comunes', 'tipo_distribucion', 'id_snib', 'formadecrecimiento', 'paleta_vegetal', 'fruto_comestible', 'id_enciclovida', 'nota_discrepancia'],
  librosEspecies() {
    const meta = (SRP.CATALOGO_ESPECIES && SRP.CATALOGO_ESPECIES.meta) || {}, notas = meta.notas_discrepancia || {}, anchos = meta.anchos || [];
    // En el orden del libro de origen: por nombre científico, carácter por carácter
    const cientifico = e => String(e.nombre_cientifico || '');
    const especies = SRP.ref.deTipo('especie', false).slice().sort((a, b) => cientifico(a) < cientifico(b) ? -1 : cientifico(a) > cientifico(b) ? 1 : 0);
    const filas = especies.map(e => {
      const cientifico = String(e.nombre_cientifico || '').trim(), corte = cientifico.indexOf(' ');
      return [e.clave, corte < 0 ? cientifico : cientifico.slice(0, corte), corte < 0 ? '' : cientifico.slice(corte + 1), cientifico, e.nombre, e.otros_nombres_comunes || '',
        e.tipo_distribucion || '', e.id_snib || '', e.formadecrecimiento || '', e.paleta_vegetal || '', e.fruto_comestible || '', e.id_enciclovida == null ? '' : e.id_enciclovida, notas[e.clave] || ''];
    });
    const hojas = [{ nombre: 'especies', columnas: this.CAMPOS_ORIGEN.map((titulo, i) => ({ titulo, ancho: anchos[i] || 16 })), filas }];
    // Las hojas de referencia, como en el original; la cuenta de especies por valor se dice con el catálogo de hoy
    const ref = meta.hojas_referencia || {};
    const cuenta = (campo, valor) => especies.filter(e => campo === 'formadecrecimiento' ? String(e[campo] || '').split(',').map(t => t.trim()).includes(valor) : e[campo] === valor).length;
    ['diccionario_datos', 'catalogos'].forEach(n => {
      if (!ref[n]) return;
      const contados = ['tipo_distribucion', 'formadecrecimiento', 'paleta_vegetal', 'fruto_comestible'];
      const filasRef = n === 'catalogos' ? ref[n].filas.map(f => contados.includes(f[0]) && f[1] ? [f[0], f[1], cuenta(f[0], f[1]), f[3]] : f) : ref[n].filas;
      hojas.push({ nombre: n, columnas: ref[n].columnas, filas: filasRef, filtro: false });
    });
    return hojas;
  },
  async descargarEspecies() {
    await SRP.reportes.entregarArchivo(SRP.excel.armar(this.librosEspecies()), 'CGO_ESPECIES_REFORESTACION_URBANA_' + SRP.util.fechaHoy() + '.xlsx', 'Catálogo de especies');
  },

  // Los tipos de institución marcados en el formulario de programa, en el orden fijo de los tipos
  tiposMarcados() {
    return [...this.el('cat-tipos-org-botones').querySelectorAll('.chip[aria-pressed="true"]')].map(b => b.dataset.tipo);
  },

  // Si la clave propuesta ya existe, agrega _2, _3… hasta encontrar una libre
  claveLibre(base) { return this.claveLibreDe(this.tipo, base); },
  claveLibreDe(tipo, base) {
    if (!base) return '';
    const usadas = SRP.ref.catalogos.filter(c => c.tipo === tipo).map(c => c.clave);
    if (!usadas.includes(base)) return base;
    for (let n = 2; n < 100; n++) {
      const tope = base.slice(0, 30 - String(n).length - 1);
      if (!usadas.includes(tope + '_' + n)) return tope + '_' + n;
    }
    return base;
  },

  /* Siguiente id_especie: consecutivo después del mayor que se haya dado nunca, sin importar el orden alfabético.
     Cuenta también las claves que recuerda la bitácora: la de una especie eliminada no se vuelve a dar. */
  siguienteClaveEspecie() {
    const n = SRP.ref.catalogos.filter(c => c.tipo === 'especie').map(c => c.clave).concat(this.clavesUsadas)
      .filter(c => /^ESP-\d{4}$/.test(c))
      .reduce((m, c) => Math.max(m, parseInt(c.slice(4), 10)), 0);
    return 'ESP-' + String(n + 1).padStart(4, '0');
  },

  /* Lo que se dice al guardar. La clave de una especie nueva la da el sistema al guardar; si no es la que se mostró
     (otra Administración dio esa misma, o se usó en una especie que ya se eliminó), se dice cuál quedó. */
  avisarGuardado(mostrada, item, nueva) {
    if (nueva && item.tipo === 'especie' && item.clave !== mostrada) SRP.util.anunciar('La especie quedó con la clave ' + item.clave + ': la ' + mostrada + ' ya se había usado.', 'aviso');
    else SRP.util.anunciarSilencioso('Catálogo actualizado.');   // la lista ya cambió a la vista
  },

  abrirFormulario(item, cambiadoPorOtra) {
    this.editando = item;
    SRP.util.avisoEn(this.el('cat-version'), cambiadoPorOtra ? 'Alguien más cambió este valor mientras usted lo editaba. El formulario ya tiene lo que guardó la otra persona: revíselo y vuelva a hacer su cambio.' : '');
    this.claveTocada = false;
    const esEspecie = this.tipo === 'especie', esVehiculo = this.tipo === 'vehiculo';
    this.el('dlg-catalogo-titulo').textContent = this.tipo === 'organizacion' && item ? 'Renombrar institución' : (item ? 'Editar ' : 'Agregar ') + this.ETIQUETA[this.tipo];
    this.el('etq-cat-nombre-texto').textContent = esEspecie ? 'Nombre común' : esVehiculo ? 'Placa' : 'Nombre';
    document.querySelectorAll('.solo-especie').forEach(n => { n.hidden = !esEspecie; });
    document.querySelectorAll('.solo-vehiculo').forEach(n => { n.hidden = !esVehiculo; });
    document.querySelectorAll('.solo-organizacion').forEach(n => { n.hidden = this.tipo !== 'organizacion'; });
    document.querySelectorAll('.solo-solicitante').forEach(n => { n.hidden = this.tipo !== 'solicitante'; });
    // Áreas: el bosque urbano que es, si lo es. Se ofrecen los que ningún otro área lleva (a lo más una por bosque)
    document.querySelectorAll('.solo-area').forEach(n => { n.hidden = this.tipo !== 'area'; });
    if (this.tipo === 'area') {
      const tomados = new Set(SRP.ref.deTipo('area', false).filter(a => a.bosque_id && (!item || a.id !== item.id)).map(a => a.bosque_id));
      const todos = ((SRP.CAPAS && SRP.CAPAS.bosques && SRP.CAPAS.bosques.geojson.features) || []).map(f => f.properties).sort((a, b) => a.clave.localeCompare(b.clave));
      this.el('cat-bosque').innerHTML = SRP.util.opciones('No es un bosque', todos.filter(b => !tomados.has(b.id)).map(b => [b.id, b.nombre]));
      this.el('cat-bosque').value = item ? item.bosque_id || '' : '';
    }
    /* Solicitantes: el tipo se elige de la lista y se puede corregir después. «Alcaldía» no se
       ofrece: las dieciséis ya están en el catálogo y no hay más que agregar; sólo lo conserva la
       que ya lo es. */
    const esAlcaldia = !!item && item.tipo_solicitante === 'Alcaldía';
    this.el('cat-tipo-sol').innerHTML = SRP.util.opciones('Seleccione el tipo', SRP.ref.TIPOS_SOLICITANTE.filter(t => t !== 'Alcaldía' || esAlcaldia).map(t => [t, t]));
    this.el('cat-tipo-sol').value = item ? item.tipo_solicitante || '' : '';
    document.querySelectorAll('.solo-programa').forEach(n => { n.hidden = this.tipo !== 'programa'; });
    // Un programa nuevo empieza sólo para la Secretaría; la Administración marca quién más lo usa
    const tiposPrograma = item ? item.tipos_organizacion || [] : [];
    this.el('cat-tipos-org-botones').innerHTML = SRP.ref.TIPOS_INSTITUCION.map(t =>
      '<button type="button" class="chip" data-tipo="' + SRP.util.escapar(t) + '" aria-pressed="' + tiposPrograma.includes(t) + '">' + SRP.util.escapar(t) + '</button>').join('');
    // Al agregar se elige el tipo, nunca Alcaldía (son fijas); al renombrar se ve y no se cambia
    this.el('cat-tipo-org').value = item ? item.tipo_organizacion || '' : '';
    this.el('cat-tipo-org').disabled = !!item;
    this.el('cat-tipo-org').querySelector('option[value="Alcaldía"]').hidden = !item;
    // La clave de vehículos, instituciones y solicitantes la pone el sistema y no se muestra
    document.querySelectorAll('.no-vehiculo').forEach(n => { n.hidden = esVehiculo || this.tipo === 'organizacion' || this.tipo === 'solicitante'; });
    this.el('cat-nombre').setAttribute('autocapitalize', esVehiculo ? 'characters' : 'sentences');
    this.el('cat-modelo').value = item ? item.modelo || '' : '';
    this.el('cat-tipo-vehiculo').value = item ? item.tipo_vehiculo || '' : '';
    // Los tipos que ya hay se proponen al escribir (Pipa, Estacas, Redilas…)
    const tipos = [...new Set(SRP.ref.deTipo('vehiculo', false).map(v => v.tipo_vehiculo).filter(Boolean))].sort((a, b) => a.localeCompare(b, 'es'));
    this.el('cat-tipos-vehiculo').innerHTML = tipos.map(t => '<option value="' + SRP.util.escapar(t) + '"></option>').join('');
    this.el('cat-nombre').value = item ? item.nombre : '';
    // La clave es estable: los registros se unen por ella. En especies es el consecutivo ESP-0000 y nunca se escribe
    this.el('cat-clave').value = item ? item.clave : (esEspecie ? this.siguienteClaveEspecie() : '');
    this.el('cat-clave').readOnly = !!item || esEspecie;
    this.el('cat-clave-ayuda').textContent = esEspecie
      ? 'Consecutivo del catálogo de especies; la asigna el sistema.'
      : 'Se sugiere a partir del nombre. Puede cambiarla ahora; después ya no.';
    this.el('cat-cientifico').value = item ? item.nombre_cientifico || '' : '';
    this.el('cat-distribucion').value = item ? item.tipo_distribucion || 'Nativa' : 'Nativa';
    this.el('cat-otros-nombres').value = item ? item.otros_nombres_comunes || '' : '';
    this.el('cat-forma').value = item ? item.formadecrecimiento || '' : '';
    this.pintarFormas();
    this.pintarRespuestas(this.el('cat-paleta-botones'), this.PALETA, item ? item.paleta_vegetal || '' : '');
    this.pintarRespuestas(this.el('cat-fruto-botones'), this.FRUTO, item ? item.fruto_comestible || '' : '');
    this.el('cat-snib').value = item ? item.id_snib || '' : '';
    this.el('cat-enciclovida').value = item && item.id_enciclovida !== null && item.id_enciclovida !== undefined ? String(item.id_enciclovida) : '';
    this.el('cat-errores').hidden = true;
    SRP.util.erroresEnCampos([], ['cat-nombre', 'cat-clave'].concat(this.CAMPOS_TIPO, this.CAMPOS_ESPECIE, this.CAMPOS_VEHICULO));
    if (SRP.espejo) SRP.espejo.enFormulario(this.el('form-catalogo'), SRP.almacen.TABLA_DE_TIPO[this.tipo], item || null);
    this.el('dlg-catalogo').showModal();
  },

  // Los largos máximos, los mismos que el servidor y que el maxlength de cada campo
  LARGOS: { nombre: 120, nombre_cientifico: 140, otros_nombres_comunes: 400, modelo: 40, tipo_vehiculo: 30 },

  validar(datos) {
    const errores = [], L = this.LARGOS, largoNombre = 'El nombre lleva hasta ' + L.nombre + ' caracteres.';
    const mismos = SRP.ref.deTipo(this.tipo, false).filter(c => !this.editando || c.id !== this.editando.id);
    const norm = SRP.util.normalizar;
    if (this.tipo === 'vehiculo') {
      const clave = this.clavePlaca(datos.nombre);
      if (!datos.nombre) errores.push(['cat-nombre', 'Escriba la placa.']);
      else if (!/^[A-Z0-9][A-Z0-9 -]{2,10}[A-Z0-9]$/.test(datos.nombre) || !/\d/.test(datos.nombre)) errores.push(['cat-nombre', 'La placa lleva de 4 a 12 letras y números, con espacios o guiones: «1234 AB».']);
      else if (mismos.some(c => this.clavePlaca(c.nombre) === clave)) errores.push(['cat-nombre', 'Ya existe un vehículo con esa placa.']);
      if (!datos.modelo) errores.push(['cat-modelo', 'Escriba el modelo.']);
      else if (datos.modelo.length > L.modelo) errores.push(['cat-modelo', 'El modelo lleva hasta ' + L.modelo + ' caracteres.']);
      if (!datos.tipo_vehiculo) errores.push(['cat-tipo-vehiculo', 'Escriba el tipo de vehículo.']);
      else if (datos.tipo_vehiculo.length > L.tipo_vehiculo) errores.push(['cat-tipo-vehiculo', 'El tipo de vehículo lleva hasta ' + L.tipo_vehiculo + ' caracteres.']);
      return errores;
    }
    // Área: si es un bosque urbano, que exista y que ningún otro área lo lleve ya
    if (this.tipo === 'area' && datos.bosque_id) {
      const hay = ((SRP.CAPAS && SRP.CAPAS.bosques && SRP.CAPAS.bosques.geojson.features) || []).some(f => f.properties.id === datos.bosque_id);
      if (!hay) errores.push(['cat-bosque', 'Ese bosque no existe.']);
      else if (mismos.some(c => c.bosque_id === datos.bosque_id)) errores.push(['cat-bosque', 'Ese bosque ya es otra área.']);
    }
    // Institución: tipo al agregarla (nunca Alcaldía), nombre único entre todas; una alcaldía no se renombra
    if (this.tipo === 'organizacion') {
      if (!this.editando && !datos.tipo_organizacion) errores.push(['cat-tipo-org', 'Elija el tipo de institución.']);
      else if (!this.editando && datos.tipo_organizacion === 'Alcaldía') errores.push(['cat-tipo-org', 'Las alcaldías ya están dadas de alta: actívela en la lista.']);
      if (!datos.nombre) errores.push(['cat-nombre', 'Escriba el nombre.']);
      else if (datos.nombre.length > L.nombre) errores.push(['cat-nombre', largoNombre]);
      else if (mismos.some(c => norm(c.nombre) === norm(datos.nombre))) errores.push(['cat-nombre', 'Ya existe una institución con ese nombre.']);
      if (this.editando && this.esFija(this.editando)) errores.push(['cat-nombre', 'Las alcaldías no se renombran.']);
      return errores;
    }
    // Solicitante: nombre único y tipo de la lista; la clave la pone el sistema
    if (this.tipo === 'solicitante') {
      if (!datos.nombre) errores.push(['cat-nombre', 'Escriba el nombre.']);
      else if (datos.nombre.length > L.nombre) errores.push(['cat-nombre', largoNombre]);
      else if (mismos.some(c => norm(c.nombre) === norm(datos.nombre))) errores.push(['cat-nombre', 'Ya existe un solicitante con ese nombre.']);
      if (!SRP.ref.TIPOS_SOLICITANTE.includes(datos.tipo_solicitante)) errores.push(['cat-tipo-sol', 'Elija el tipo de solicitante.']);
      return errores;
    }
    if (!datos.nombre) errores.push(['cat-nombre', 'Escriba el nombre.']);
    else if (datos.nombre.length > L.nombre) errores.push(['cat-nombre', largoNombre]);
    else if (mismos.some(c => norm(c.nombre) === norm(datos.nombre))) errores.push(['cat-nombre', 'Ya existe un valor con ese nombre.']);
    if (!this.editando) {
      if (this.tipo === 'especie') { if (!/^ESP-\d{4}$/.test(datos.clave)) errores.push(['cat-clave', 'La clave de especie es ESP-0000.']); }
      else if (!/^[A-Z0-9_]{2,30}$/.test(datos.clave)) errores.push(['cat-clave', 'La clave debe tener de 2 a 30 caracteres: mayúsculas, números o guion bajo.']);
      else if (mismos.some(c => c.clave === datos.clave)) errores.push(['cat-clave', 'Esa clave ya está en uso.']);
    }
    if (this.tipo === 'especie') {
      if (!datos.nombre_cientifico) errores.push(['cat-cientifico', 'Escriba el nombre científico.']);
      else if (datos.nombre_cientifico.length > L.nombre_cientifico) errores.push(['cat-cientifico', 'El nombre científico lleva hasta ' + L.nombre_cientifico + ' caracteres.']);
      else if (!/^[A-ZÁÉÍÓÚ][a-záéíóú-]+ \S+/.test(datos.nombre_cientifico)) errores.push(['cat-cientifico', 'El nombre científico lleva género con inicial mayúscula y epíteto: «Quercus rugosa».']);
      else if (mismos.some(c => norm(c.nombre_cientifico) === norm(datos.nombre_cientifico))) errores.push(['cat-cientifico', 'Ya existe una especie con ese nombre científico.']);
      if (String(datos.otros_nombres_comunes || '').length > L.otros_nombres_comunes) errores.push(['cat-otros-nombres', 'Otros nombres comunes lleva hasta ' + L.otros_nombres_comunes + ' caracteres.']);
      if (!this.PALETA.includes(datos.paleta_vegetal)) errores.push(['cat-paleta', 'Diga si la especie pertenece a la paleta vegetal de la Secretaría.']);
      if (!this.FRUTO.includes(datos.fruto_comestible)) errores.push(['cat-fruto', 'Diga si su fruto es comestible; si aún no se sabe, elija «Por determinar».']);
      if (datos.id_enciclovida !== null && !Number.isInteger(datos.id_enciclovida)) errores.push(['cat-enciclovida', 'El id de EncicloVida es un número entero.']);
      if (datos.id_snib && !/^\d+(ANGIO|GIMNO)$/.test(datos.id_snib)) errores.push(['cat-snib', 'El id SNIB es un número seguido de ANGIO o GIMNO: «26796ANGIO».']);
    }
    return errores;
  },

  async guardar() {
    if (!SRP.permisos.exigir('catalogo.administrar')) return;
    const limpio = (id) => this.el(id).value.trim().replace(/\s+/g, ' ');
    const enciclovida = limpio('cat-enciclovida');
    const datos = {
      nombre: limpio('cat-nombre'),
      clave: this.el('cat-clave').value.trim().toUpperCase(),
      nombre_cientifico: limpio('cat-cientifico'),
      tipo_distribucion: this.el('cat-distribucion').value,
      otros_nombres_comunes: limpio('cat-otros-nombres').split(',').map(t => t.trim()).filter(Boolean).join(', '),
      formadecrecimiento: limpio('cat-forma').split(',').map(t => t.trim()).filter(Boolean).join(', '),
      paleta_vegetal: this.el('cat-paleta').value,
      fruto_comestible: this.el('cat-fruto').value,
      id_snib: limpio('cat-snib').toUpperCase() || null,
      id_enciclovida: enciclovida === '' ? null : (/^\d+$/.test(enciclovida) ? parseInt(enciclovida, 10) : NaN),
      // Vehículos: la placa en mayúsculas; el tipo con inicial mayúscula, como los demás
      modelo: limpio('cat-modelo'),
      tipo_vehiculo: (t => t ? t.charAt(0).toUpperCase() + t.slice(1) : '')(limpio('cat-tipo-vehiculo')),
      tipo_organizacion: this.el('cat-tipo-org').value,
      tipo_solicitante: this.el('cat-tipo-sol').value,
      bosque_id: this.el('cat-bosque').value || null
    };
    // La clave de una institución nueva la pone el sistema a partir del nombre; no se muestra
    if (this.tipo === 'organizacion') datos.clave = this.editando ? this.editando.clave : this.claveLibre(SRP.util.claveDesdeNombre(datos.nombre) || 'INSTITUCION');
    if (this.tipo === 'solicitante') datos.clave = this.editando ? this.editando.clave : this.claveLibre(SRP.util.claveDesdeNombre(datos.nombre) || 'SOLICITANTE');
    if (this.tipo === 'vehiculo') { datos.nombre = datos.nombre.toUpperCase(); datos.clave = this.editando ? this.editando.clave : this.clavePlaca(datos.nombre); }
    // La de una especie nueva se calcula otra vez al guardar (con datos reales, la da el servidor)
    const mostrada = datos.clave, nueva = !this.editando;
    if (this.tipo === 'especie' && nueva && !this.real()) { this.clavesUsadas = await SRP.bitacora.clavesDeEspecies(); datos.clave = this.siguienteClaveEspecie(); }
    const errores = this.validar(datos);
    if (SRP.util.resumenErrores(this.el('cat-errores'), errores, ['cat-nombre', 'cat-clave'].concat(this.CAMPOS_TIPO, this.CAMPOS_ESPECIE, this.CAMPOS_VEHICULO))) return;
    const u = SRP.sesion.usuario;
    const ahora = SRP.util.ahoraISO();
    const extra = this.tipo === 'especie' ? {
      nombre_cientifico: datos.nombre_cientifico,
      tipo_distribucion: datos.tipo_distribucion, otros_nombres_comunes: datos.otros_nombres_comunes,
      formadecrecimiento: datos.formadecrecimiento, paleta_vegetal: datos.paleta_vegetal, fruto_comestible: datos.fruto_comestible,
      id_snib: datos.id_snib, id_enciclovida: datos.id_enciclovida
    } : this.tipo === 'vehiculo' ? { modelo: datos.modelo, tipo_vehiculo: datos.tipo_vehiculo }
      : this.tipo === 'organizacion' ? { tipo_organizacion: this.editando ? this.editando.tipo_organizacion : datos.tipo_organizacion }
      : this.tipo === 'solicitante' ? { tipo_solicitante: datos.tipo_solicitante }
      : this.tipo === 'area' ? { bosque_id: datos.bosque_id }
      : this.tipo === 'programa' ? { tipos_organizacion: this.tiposMarcados() } : {};
    if (this.real()) { await this.guardarEnServidor(Object.assign({}, datos, extra)); return; }
    let item, entrada;
    if (this.editando) {
      const previo = this.editando;
      const valores = Object.assign({ nombre: datos.nombre }, extra);
      const cambiados = Object.keys(valores).filter(k => String(previo[k] ?? '') !== String(valores[k] ?? ''));
      item = Object.assign({}, previo, valores, { editado_por_id: u.id, fecha_ultima_edicion: ahora });
      entrada = SRP.bitacora.entrada('EDITADO', 'catalogo', item.id, 'Campos: ' + (cambiados.join(', ') || 'ninguno'));
    } else {
      // En especies el id es la propia clave ESP-0000: es la llave del catálogo del SIA
      const id = this.tipo === 'especie' ? datos.clave : SRP.util.generarId();
      item = Object.assign({
        id, tipo: this.tipo, clave: datos.clave, nombre: datos.nombre, activo: true,
        creado_por_id: u.id, fecha_creacion: ahora, editado_por_id: null, fecha_ultima_edicion: null
      }, extra);
      entrada = SRP.bitacora.entrada('CREADO', 'catalogo', item.id, this.tipo + ' ' + item.clave);
    }
    await SRP.almacen.guardarCatalogo(item, entrada);
    this.el('dlg-catalogo').close();
    await SRP.ref.recargar();
    this.avisarGuardado(mostrada, item, nueva);
    this.preparar();
  },

  /* Desactivar se deshace: no pregunta, lo dice el aviso y ofrece «Deshacer».
     `deshaciendo`: viene de «Deshacer» del aviso; no se vuelve a ofrecer deshacer */
  async cambiarEstado(item, deshaciendo) {
    if (!SRP.permisos.exigir('catalogo.administrar')) return;
    if (SRP.ref.esSedema(item.id) && item.activo) { SRP.util.anunciar('La Secretaría no se desactiva: sus cuentas administran el sistema.', 'aviso'); return; }
    const activar = !item.activo;
    let nuevo = Object.assign({}, item, { activo: activar, editado_por_id: SRP.sesion.usuario.id, fecha_ultima_edicion: SRP.util.ahoraISO() });
    if (this.real()) {
      const r = await SRP.servidor.pedir('POST', '/catalogos/' + SRP.almacen.TABLA_DE_TIPO[item.tipo] + '/' + encodeURIComponent(item.id) + '/estado', { activo: activar });
      if (!r.ok) { this.noSePudo(r); return; }
      nuevo = await this.ponerDelServidor(item.tipo, r.datos);
    } else {
      await SRP.almacen.guardarCatalogo(nuevo, SRP.bitacora.entrada(activar ? 'ACTIVADO' : 'DESACTIVADO', 'catalogo', item.id));
    }
    await SRP.ref.recargar();
    const org = item.tipo === 'organizacion';
    const nombre = org ? SRP.ref.nombreOrganizacion(item.id) : item.nombre;
    SRP.util.anunciar(activar ? '«' + nombre + '» ' + (org ? 'activada: sus cuentas vuelven a entrar.' : 'activado.')
      : '«' + nombre + '» ' + (org ? 'desactivada: sus cuentas ya no entran; sus registros se conservan.' : 'desactivado: ya no se ofrece en los formularios; los registros que lo usan no cambian.'),
      'exito', deshaciendo ? null : { deshacer: () => this.cambiarEstado(nuevo, true) });
    this.preparar();
  },

  async eliminar(item) {
    if (!SRP.permisos.exigir('catalogo.administrar')) return;
    await this.preparar();                        // recuenta el uso justo antes de decidir
    if (!this.usos) { this.noSePudo({ sinRed: true }); return; }
    const usos = this.usos[item.id];
    if (SRP.ref.totalUsos(usos)) {
      SRP.util.anunciar('No se puede eliminar: aparece en ' + SRP.ref.textoUsos(usos) + '. Desactívelo: eso sí se deshace.', 'aviso');
      return;
    }
    const ok = await SRP.app.confirmar({ titulo: 'Eliminar del catálogo', pregunta: '¿Eliminar «' + item.nombre + '»?',
      puntos: ['No aparece en ningún árbol, jornada ni cuenta.', 'La bitácora conserva la constancia.', 'Si sólo debe dejar de ofrecerse, desactívelo: eso sí se deshace.'],
      irreversible: true, boton: 'Eliminar', icono: 'basura', escribir: 'ELIMINAR' });
    if (!ok) return;
    if (this.real()) {
      const tabla = SRP.almacen.TABLA_DE_TIPO[item.tipo];
      const r = await SRP.servidor.pedir('DELETE', '/catalogos/' + tabla + '/' + encodeURIComponent(item.id));
      if (!r.ok) { this.noSePudo(r); return; }
      await SRP.almacen.quitarLocal(tabla, item.id);
    } else {
      await SRP.almacen.borrarCatalogo(item,
        SRP.bitacora.entrada('ELIMINADO', 'catalogo', item.id, item.tipo + ' ' + item.clave + ': ' + item.nombre));
    }
    await SRP.ref.recargar();
    SRP.util.anunciar('Valor eliminado.');
    this.preparar();
  },

  /* ---------- Con datos reales: el servidor ---------- */

  // Quién usa cada valor del catálogo a la vista, contado en el servidor; null si no respondió
  async usosDelServidor() {
    const r = await SRP.servidor.pedir('GET', '/catalogos/' + this.tabla() + '/usos');
    return r.ok ? r.datos || {} : null;
  },

  // Los campos del servidor y los del formulario donde se dice su error
  CAMPO_DEL_SERVIDOR: {
    nombre: 'cat-nombre', clave: 'cat-clave', nombre_cientifico: 'cat-cientifico', otros_nombres_comunes: 'cat-otros-nombres', tipo_distribucion: 'cat-distribucion', paleta_vegetal: 'cat-paleta',
    fruto_comestible: 'cat-fruto', id_snib: 'cat-snib', id_enciclovida: 'cat-enciclovida', modelo: 'cat-modelo', tipo_vehiculo: 'cat-tipo-vehiculo',
    tipo_organizacion: 'cat-tipo-org', tipo_solicitante: 'cat-tipo-sol', bosque_id: 'cat-bosque', tipos_organizacion: 'cat-tipos-org-botones'
  },

  // El alta o la edición va al servidor; si no la acepta, sus motivos van en el formulario, que sigue abierto
  async guardarEnServidor(cuerpo) {
    const ruta = '/catalogos/' + this.tabla();
    const libre = SRP.util.ocupado(this.el('btn-cat-guardar'), 'Guardando…', 'disco');
    let r;
    // La edición lleva la versión del valor: si otra Administración lo cambió mientras tanto, no escribe encima
    const e = this.editando, version = e ? e.fecha_ultima_edicion || e.fecha_creacion || null : null;
    try { r = e ? await SRP.servidor.pedir('PUT', ruta + '/' + encodeURIComponent(e.id), Object.assign({ version }, cuerpo)) : await SRP.servidor.pedir('POST', ruta, cuerpo); }
    finally { libre(); }
    if (!r.ok && r.codigo === 'VERSION_VIEJA') { await this.recargarCambiado(e); return; }
    if (!r.ok) {
      const errores = (r.errores || []).map(([campo, texto]) => [this.CAMPO_DEL_SERVIDOR[campo] || 'cat-nombre', texto]);
      if (errores.length) SRP.util.resumenErrores(this.el('cat-errores'), errores, ['cat-nombre', 'cat-clave'].concat(this.CAMPOS_TIPO, this.CAMPOS_ESPECIE, this.CAMPOS_VEHICULO));
      else this.noSePudo(r);
      return;
    }
    const item = await this.ponerDelServidor(this.tipo, r.datos);
    this.el('dlg-catalogo').close();
    await SRP.ref.recargar();
    this.avisarGuardado(cuerpo.clave, item, !e);
    this.preparar();
  },

  // Otra Administración cambió el valor mientras éste se editaba: el formulario se vuelve a llenar con lo que guardó
  async recargarCambiado(previo) {
    await SRP.remoto.bajarCatalogos();
    await SRP.ref.recargar();
    const item = SRP.ref.catalogos.find(c => c.tipo === previo.tipo && c.id === previo.id);
    if (item) this.abrirFormulario(item, true);
  },

  // El renglón que devolvió el servidor, guardado en el teléfono con los demás catálogos
  async ponerDelServidor(tipo, fila) {
    const item = Object.assign({ tipo }, fila);
    const { tabla, fila: renglon } = SRP.almacen.filaCatalogo(item);
    await SRP.almacen.ponerLocal(tabla, renglon);
    return item;
  },

  noSePudo(r) {
    SRP.util.anunciar(r.sinRed ? 'Sin conexión con el servidor: el catálogo no cambió. Intente de nuevo cuando haya señal.' : r.mensaje, 'aviso');
  }
};

// Acciones que escriben en el teléfono: si fallan, se dice qué no se pudo hacer
SRP.util.proteger(SRP.catalogos, { guardar: 'guardar el catálogo', cambiarEstado: 'cambiar el estado del catálogo', eliminar: 'eliminar del catálogo' });
