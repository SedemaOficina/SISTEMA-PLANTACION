/* SUPERVISIÓN Y «MI AVANCE». Lo que se ha plantado en un periodo, dicho con los indicadores de
   SRP.indicadores: la coordinación ve su institución, la administración todo y el cabo lo suyo,
   con la misma pantalla. Para la coordinación y la administración es la primera sección al entrar
   y trae dentro las Fotografías; el cabo la encuentra al final de su barra como «Mi avance».
   Todo se calcula; nada se teclea. Los informes en PDF y CSV salen de este mismo modelo. */
window.SRP = window.SRP || {};

SRP.supervision = {
  periodo: null,
  filtros: { alcaldia: '', programa: '', cabo: '', compartida: '', organizacion: '' },
  FILTROS: ['alcaldia', 'programa', 'cabo', 'compartida', 'organizacion'],
  datos: null,
  modelo: null,
  mapa: null,
  usuarioId: null,

  el(id) { return document.getElementById(id); },
  esCabo() { return SRP.permisos.de(SRP.sesion.usuario).alcance === 'propios'; },
  // Sólo la Administración ve varias instituciones: el filtro y el desglose son suyos
  veOrganizaciones() { return SRP.permisos.alcanceVista(SRP.sesion.usuario) === 'todos'; },
  titulo() { return this.esCabo() ? 'Mi avance' : 'Supervisión'; },

  iniciar() {
    const I = SRP.ICONOS;
    I.poner(this.el('sup-anterior'), 'anterior', 'medio');
    I.poner(this.el('sup-siguiente'), 'siguiente', 'medio');
    I.poner(this.el('btn-sup-fotos'), 'camara', 'medio');
    I.poner(this.el('btn-sup-pdf'), 'descargar', 'medio');
    I.poner(this.el('btn-sup-csv'), 'tabla', 'medio');
    this.el('sup-tipos').addEventListener('click', (e) => {
      const b = e.target.closest('.chip[data-tipo]'); if (!b) return;
      const t = b.dataset.tipo;
      if (t === 'rango') {
        const p = this.periodo;
        this.el('sup-desde').value = p.desde || SRP.util.fechaHoy();
        this.el('sup-hasta').value = p.hasta || SRP.util.fechaHoy();
        this.periodo = SRP.indicadores.periodo('rango', this.el('sup-desde').value, this.el('sup-hasta').value);
      } else {
        // Al cambiar de tipo, el periodo que contiene al que se estaba viendo (o hoy)
        const ref = this.periodo && this.periodo.desde && this.periodo.hasta < SRP.util.fechaHoy() ? this.periodo.hasta : SRP.util.fechaHoy();
        this.periodo = SRP.indicadores.periodo(t, ref);
      }
      this.pintar();
    });
    this.el('sup-anterior').addEventListener('click', () => { this.periodo = SRP.indicadores.mover(this.periodo, -1); this.pintar(); });
    this.el('sup-siguiente').addEventListener('click', () => { this.periodo = SRP.indicadores.mover(this.periodo, 1); this.pintar(); });
    this.el('form-sup-rango').addEventListener('submit', (e) => {
      e.preventDefault();
      const d = this.el('sup-desde').value, h = this.el('sup-hasta').value;
      if (!d || !h) { SRP.util.anunciar('Elija las dos fechas del rango.', 'alerta'); return; }
      this.periodo = SRP.indicadores.periodo('rango', d, h);
      this.pintar();
    });
    this.FILTROS.forEach(k => this.el('sup-' + k).addEventListener('change', () => {
      this.filtros[k] = this.el('sup-' + k).value;
      this.pintar();
    }));
    // «Quitar filtros» deja las listas como al entrar (el periodo no es un filtro: siempre hay uno); cada ficha quita lo suyo
    this.el('btn-sup-quitar').addEventListener('click', () => {
      const antes = Object.assign({}, this.filtros);
      this.filtros = { alcaldia: '', programa: '', cabo: '', compartida: '', organizacion: '' };
      this.FILTROS.forEach(k => { this.el('sup-' + k).value = ''; });
      this.pintar();
      SRP.util.anunciar('Filtros quitados.', 'exito', { deshacer: () => { this.filtros = antes; this.pintar(); } });
    });
    this.el('sup-fichas').addEventListener('click', (e) => {
      const b = e.target.closest('button[data-quitar]'); if (!b) return;
      if (b.dataset.quitar === 'institucion') this.filtros.organizacion = ''; else this.filtros[b.dataset.quitar] = '';
      this.pintar();
      SRP.util.anunciarSilencioso('Filtro quitado.');
    });
    this.el('sup-cuerpo').addEventListener('click', (e) => this.alTocar(e));
    this.el('sup-cuerpo').addEventListener('keydown', (e) => this.alTeclear(e));
    // «toggle» no burbujea: se escucha en la captura
    this.el('sup-cuerpo').addEventListener('toggle', (e) => this.alPlegar(e), true);
    this.el('btn-sup-fotos').addEventListener('click', () => SRP.app.mostrarVista('galeria'));
    // Informes por periodo: del mismo modelo que se ve
    this.el('btn-sup-pdf').addEventListener('click', () => SRP.informes.pdf(this.modelo));
    this.el('btn-sup-csv').addEventListener('click', () => SRP.informes.csv(this.modelo));

  },

  async preparar() {
    const u = SRP.sesion.usuario, cabo = this.esCabo();
    this.el('titulo-supervision').textContent = this.titulo();
    // La única regla que no se ve en las cifras: las jornadas abiertas no cuentan todavía
    this.el('sup-nota').textContent = 'Sólo cuentan las jornadas cerradas.';
    this.el('btn-sup-fotos').hidden = !SRP.permisos.de(u).galeria;
    // La tabla para Excel es de quien supervisa; el cabo se lleva su informe en PDF
    this.el('btn-sup-csv').hidden = cabo;
    this.el('caja-sup-cabo').hidden = cabo;
    this.el('caja-sup-organizacion').hidden = !this.veOrganizaciones();
    // Quien entra con otra cuenta empieza en la semana en curso y sin filtros: no hereda el año
    // ni la alcaldía que dejó la cuenta anterior en este mismo dispositivo
    if (this.usuarioId !== u.id) {
      this.usuarioId = u.id; this.periodo = null; this.pestana = null; this.donde = null; this.todo = false; this.el('sup-acciones').open = false; this.filtros = { alcaldia: '', programa: '', cabo: '', compartida: '', organizacion: '' };
      /* Tampoco ve, mientras se lee lo suyo, las cifras ni las listas de la cuenta anterior: otra
         institución no debe leer ni por un instante los nombres de quien no le corresponde */
      this.datos = null; this.modelo = null;
      ['sup-alcaldia', 'sup-programa', 'sup-cabo', 'sup-compartida', 'sup-organizacion'].forEach(id => { const lista = this.el(id); if (lista) lista.innerHTML = ''; });
      // Los mapas se retiran antes de vaciar el cuerpo, como al repintar
      this.quitarMapas();
      this.el('sup-cuerpo').innerHTML = '';
      this.el('btn-sup-pdf').disabled = true; this.el('btn-sup-csv').disabled = true;
    }
    if (!this.periodo) this.periodo = SRP.indicadores.periodo('semana');
    const datos = await SRP.indicadores.cargar();
    /* Con mucho volumen la lectura tarda: si mientras tanto se salió o se cambió de cuenta, lo leído
       es de otra persona y no se pinta */
    if (!SRP.sesion.usuario || SRP.sesion.usuario.id !== u.id) return;
    this.datos = datos;
    this.pintar();
  },

  // Alcaldías de una jornada: las de sus árboles y, sin árboles, la suya
  alcaldiasDe(j) { return [...new Set(j.registros.map(r => r.alcaldia).concat(j.registros.length ? [] : [j.dato && j.dato.alcaldia]).filter(Boolean))]; },

  // ¿Pasa los filtros, salvo los de `excluir`? Los mismos criterios que SRP.indicadores.calcular
  cumple(j, excluir) {
    const f = this.filtros, x = k => !excluir || !excluir.has(k), org = SRP.indicadores.organizacionDe(j);
    return (!f.organizacion || !x('organizacion') || org === f.organizacion) &&
      (!f.cabo || !x('cabo') || (j.personas || [j.cabo_id]).includes(f.cabo)) && (!f.programa || !x('programa') || (j.dato && j.dato.programa_id) === f.programa) &&
      (!f.compartida || !x('compartida') || SRP.jornadas.siCompartida(j.dato) === f.compartida) &&
      (!f.alcaldia || !x('alcaldia') || this.alcaldiasDe(j).includes(f.alcaldia));
  },

  /* Las listas traen sólo lo que hay en las jornadas de la cuenta, y cada una lo que queda con las
     demás elegidas (SRP.util.facetas). Lo elegido se queda en su lista aunque deje de tener resultados. */
  llenarFiltros() {
    const f = this.filtros, d = this.datos, ver = this.veOrganizaciones(), org = j => SRP.indicadores.organizacionDe(j);
    const valores = { alcaldia: j => this.alcaldiasDe(j), programa: j => j.dato && j.dato.programa_id, cabo: j => j.personas || [j.cabo_id], compartida: j => SRP.jornadas.siCompartida(j.dato), organizacion: org };
    if (!ver) { delete valores.organizacion; f.organizacion = ''; }
    const fac = SRP.util.facetas(d.jornadas, (j, ex) => this.cumple(j, ex), valores);
    SRP.util.llenarLista(this.el('sup-alcaldia'), 'Todas', [...fac.alcaldia].map(a => [a, a]), f, 'alcaldia');
    SRP.jornadas.llenarCompartida(this.el('sup-compartida'), fac.compartida, f);
    SRP.util.llenarLista(this.el('sup-programa'), 'Todos', [...fac.programa].map(id => [id, SRP.ref.nombreCatalogo(id)]), f, 'programa', id => SRP.ref.nombreCatalogo(id));
    // También los cabos que no trabajaron, si son de la institución elegida: así se ve quién falta
    const delaOrg = id => { const o = (SRP.ref.usuarioPorId[id] || {}).organizacion_id || SRP.CONFIG.ORGANIZACION_SEDEMA; return !f.organizacion || o === f.organizacion; };
    this.el('sup-cabo').innerHTML = SRP.util.opciones('Todos', SRP.util.paresPersonas([...fac.cabo].concat(d.cabos.filter(delaOrg), f.cabo || [])));
    this.el('sup-cabo').value = f.cabo;
    if (ver) SRP.util.llenarInstituciones(this.el('sup-organizacion'), fac.organizacion, f);
  },

  // El periodo y los filtros en pantalla; luego, el cuerpo con el modelo recién calculado
  pintar() {
    // Mientras se leen los datos de la cuenta no hay qué pintar: los controles esperan
    if (!this.datos) return;
    const p = this.periodo, I = SRP.indicadores;
    this.el('sup-tipos').querySelectorAll('.chip').forEach(c => c.setAttribute('aria-pressed', String(c.dataset.tipo === p.tipo)));
    this.el('sup-etiqueta').textContent = p.etiqueta;
    this.el('sup-anterior').hidden = p.tipo === 'todo';
    this.el('sup-siguiente').hidden = p.tipo === 'todo';
    this.el('sup-siguiente').disabled = !I.hayPosterior(p);
    this.el('form-sup-rango').hidden = p.tipo !== 'rango';
    const f = this.filtros;
    this.llenarFiltros();
    const dichos = [f.cabo ? SRP.ref.nombreUsuario(f.cabo) : '', f.compartida ? SRP.jornadas.COMPARTIDA[f.compartida].toLowerCase() : '', f.programa ? SRP.ref.nombreCatalogo(f.programa) : '', f.alcaldia,
      f.organizacion ? SRP.ref.nombreOrganizacion(f.organizacion) : ''].filter(Boolean);
    this.el('sup-filtros-texto').textContent = SRP.util.textoMasFiltros(dichos.length);
    this.el('btn-sup-quitar').hidden = !dichos.length;
    SRP.util.pintarFichas(this.el('sup-fichas'), [f.cabo ? ['cabo', 'Registró: ' + SRP.ref.nombreUsuario(f.cabo)] : null,
      f.compartida ? ['compartida', SRP.jornadas.fichaCompartida(f.compartida)] : null,
      f.programa ? ['programa', 'Programa: ' + SRP.ref.nombreCatalogo(f.programa)] : null, f.alcaldia ? ['alcaldia', 'Alcaldía: ' + f.alcaldia] : null,
      f.organizacion ? ['institucion', 'Institución: ' + SRP.ref.nombreOrganizacion(f.organizacion)] : null].filter(Boolean));
    this.modelo = I.calcular(this.datos, p, f);
    const cuerpo = this.el('sup-cuerpo');
    // Los mapas se retiran antes de repintar: una pestaña oculta no vuelve a dibujar el suyo
    this.quitarMapas();
    cuerpo.innerHTML = this.html(this.modelo);
    // Sin jornadas cerradas no hay informe que dar; sin árboles, no hay tabla
    this.el('btn-sup-pdf').disabled = !this.modelo.cifras.jornadas;
    this.el('btn-sup-csv').disabled = !this.modelo.cifras.arboles;
    this.mostrar();
  },

  /* ---------- El cuerpo ---------- */

  html(m) {
    const esc = SRP.util.escapar, c = m.cifras, cabo = this.esCabo(), P = SRP.indicadores.pct;
    const num = n => n == null ? '—' : Number(n).toLocaleString('es-MX');
    const cifra = (valor, texto, sub) => '<div class="sup-cifra"><b>' + valor + '</b><span>' + texto + '</span>' + (sub ? '<small>' + sub + '</small>' : '') + '</div>';
    const apartado = (id, titulo, cuerpo) => '<section class="bloque sup-apartado" aria-labelledby="' + id + '"><h2 id="' + id + '" class="titulo-bloque">' + titulo + '</h2>' + cuerpo + '</section>';
    /* Cada desglose dice su dato principal bajo el título. Van repartidos en pestañas: se ve una a la vez */
    const seccion = (clave, id, titulo, resumen, cuerpo) => '<section class="bloque sup-apartado sup-seccion" data-seccion="' + clave + '" aria-labelledby="' + id + '">' +
      '<h2 id="' + id + '" class="titulo-bloque">' + titulo + '</h2><p class="sup-resumen">' + resumen + '</p><div class="sup-seccion-cuerpo">' + cuerpo + '</div></section>';
    // Lo de cada pestaña, en el orden en que se ven
    const de = { quien: '', donde: {}, que: '', calidad: '' };
    const barra = (n, max) => '<svg class="sup-esp-barra" viewBox="0 0 100 6" preserveAspectRatio="none" aria-hidden="true" focusable="false"><rect width="' + Math.max(1, n * 100 / Math.max(1, max)).toFixed(1) + '" height="6"></rect></svg>';
    const conBarra = (texto, n, lista) => ({ html: esc(texto) + barra(n, Math.max(1, ...lista.map(x => x.arboles))) });
    const primero = lista => lista.length ? esc(lista[0].organizacion || lista[0].colonia || lista[0].clave) + ' ' + lista[0].pct + ' %' : '';
    const plural = (n, uno, varios) => num(n) + ' ' + (n === 1 ? uno : varios);
    /* Sin jornadas cerradas en el periodo, el mismo aviso corto para todos: un tablero en ceros no dice
       nada. Se conserva lo que sí dice algo: cuántas siguen en curso y qué atender */
    if (!c.arboles && !c.jornadas) {
      const curso = c.enCurso ? ' ' + (c.enCurso === 1 ? 'Hay 1 jornada en curso' : 'Hay ' + num(c.enCurso) + ' jornadas en curso') + ': cuenta al cerrarse.' : '';
      return '<div class="vacio">' + SRP.util.htmlVacio('avance', 'Sin jornadas cerradas en este periodo',
        (cabo ? 'Cuando cierre una jornada, aquí verá cuántos árboles plantó.' : 'Cuando se cierren jornadas, aquí se verá cuánto se plantó.') + curso, []) + '</div>' + this.htmlAtender(m);
    }
    // «Previstos»: lo que se dijo al iniciar cada jornada; no es la meta del programa
    // Con los árboles de otros cabos en sus jornadas, lo previsto lo dice: es de la jornada, no sólo suyo
    const previsto = cifra(c.avance == null ? '—' : c.avance + ' %', 'de lo previsto', !c.meta ? 'sin cantidad prevista'
      : c.conOtros ? 'sus jornadas, con todos los que registraron: ' + num(c.arbolesConMeta) + ' de ' + num(c.meta) + ' previstos' : num(c.arbolesConMeta) + ' de ' + num(c.meta) + ' previstos en las jornadas');
    let h = '<div class="sup-cifras" data-cifras="' + (cabo ? 3 : 4) + '">' + (cabo
      ? cifra(num(c.arboles), c.conOtros ? (c.arboles === 1 ? 'árbol suyo' : 'árboles suyos') : c.arboles === 1 ? 'árbol plantado' : 'árboles plantados', c.promedio == null ? '' : String(c.promedio) + ' por jornada') + previsto +
        cifra(num(c.jornadas), c.jornadas === 1 ? 'jornada cerrada' : 'jornadas cerradas', c.enCurso ? num(c.enCurso) + ' en curso' : '')
      : cifra(num(c.arboles), c.arboles === 1 ? 'árbol plantado' : 'árboles plantados', 'en ' + plural(c.jornadas, 'jornada cerrada', 'jornadas cerradas')) + previsto +
        cifra(num(c.cabosActivos) + ' de ' + num(c.cabosAsignados), 'cabos trabajaron', c.promedio == null ? '' : String(c.promedio) + ' árboles por jornada') +
        cifra(num(c.enCurso), c.enCurso === 1 ? 'jornada en curso' : 'jornadas en curso', c.enCurso ? 'no se cuentan hasta cerrarse' : '')) +
      '</div>';
    h += this.htmlAtender(m);
    de.quien = this.htmlQuienPlanto(m);
    // La unidad va en el título: son árboles plantados
    h += apartado('sup-t-avance', 'Árboles plantados ' + { dia: 'por día', semana: 'por semana', mes: 'por mes', anio: 'por año' }[m.serie.unidad], this.htmlSerie(m.serie));
    if (!cabo && !m.filtros.cabo) {
      // Pendiente es lo que alguien tiene que hacer; eliminados y ediciones son constancia y van en «Calidad del dato»
      const pendientes = x => [x.abiertasViejas ? x.abiertasViejas + ' abierta' + (x.abiertasViejas === 1 ? '' : 's') + ' de antes' : '', x.sinRevisar ? x.sinRevisar + ' sin revisar' : ''].filter(Boolean).join(' · ');
      const enlace = x => ({ html: '<button type="button" class="enlace-fila" data-cabo="' + esc(x.cabo_id) + '">' + esc(x.nombre) + '</button>' });
      const marca = x => { const t = pendientes(x); return t ? { html: '<span class="sup-pendiente">' + esc(t) + '</span>' } : 'Nada pendiente'; };
      // Quien no tuvo jornadas en el periodo va aparte, en un renglón que se abre: así la lista dice quién trabajó
      // Primero quien registró más recientemente
      const activos = m.porCabo.filter(x => x.jornadas || x.arboles).sort((a, b) => String(b.ultima || '').localeCompare(String(a.ultima || '')) || b.arboles - a.arboles), sin = m.porCabo.filter(x => !x.jornadas && !x.arboles);
      const conPend = m.porCabo.filter(x => pendientes(x)).length;
      de.quien += seccion('cabos', 'sup-t-cabos', 'Por quién registró', num(activos.length) + ' con jornadas en el periodo' + (conPend ? ' · ' + num(conPend) + ' con pendientes' : ''),
        (activos.length ? this.tabla(['Quién registró', 'Árboles', 'De lo previsto', 'Jornadas', 'Última', 'Pendientes'],
          activos.map(x => [enlace(x), num(x.arboles), x.avance == null ? '—' : x.avance + ' %', num(x.jornadas), x.ultima ? SRP.util.formatearFecha(x.ultima) : 'Sin jornadas', marca(x)]), [1, 2, 3], 'cabos', 'sup-tabla-cabos')
          : '<p class="nota">Nadie cerró jornadas en este periodo.</p>') +
        (sin.length ? '<details class="desplegable sup-sin-jornadas"><summary><span>' + num(sin.length) + ' sin jornadas en el periodo</span></summary>' +
          this.tabla(['Quién registró', 'Pendientes'], sin.map(x => [enlace(x), marca(x)]), [], null, 'sup-tabla-cabos') + '</details>' : ''));
    }
    const alcs = this.conPct(m.porAlcaldia, c.arboles), cols = this.conPct(m.porColonia, c.arboles);
    de.donde.alcaldias = seccion('alcaldias', 'sup-t-alcaldias', m.filtros.alcaldia ? 'Colonias de ' + esc(m.filtros.alcaldia) : 'Por alcaldía',
      m.filtros.alcaldia ? plural(c.colonias, 'colonia', 'colonias') + (cols.length ? ' · ' + primero(cols) : '')
        : (c.alcaldias === 1 && alcs.length ? esc(alcs[0].clave) : plural(c.alcaldias, 'alcaldía', 'alcaldías')) + ' · ' + plural(c.colonias, 'colonia', 'colonias') + (c.alcaldias > 1 ? ' · ' + primero(alcs) : ''),
      '<div class="sup-dos"><div><div id="sup-mapa" class="sup-mapa" role="group" aria-label="Mapa de la Ciudad de México con las alcaldías según los árboles plantados. Las mismas cifras están en la tabla de al lado"></div>' +
      '<p class="nota sup-leyenda">Más intenso, más árboles. Toque una alcaldía para ver su cifra.</p></div><div>' +
      (m.filtros.alcaldia
        ? this.tabla(['Colonia', 'Árboles', '% del total', 'Jornadas'], cols.map(x => [conBarra(x.colonia, x.arboles, cols), num(x.arboles), x.pct + ' %', num(x.jornadas)]), [1, 2, 3], 'colonias')
        : this.tabla(['Alcaldía', 'Árboles', '% del total', 'Jornadas', 'Colonias'], alcs.map(x => [conBarra(x.clave, x.arboles, alcs), num(x.arboles), x.pct + ' %', num(x.jornadas), num(x.colonias)]), [1, 2, 3, 4])) + '</div></div>');
    /* Por calle: cuántos árboles en cada red vial, con quién la atiende, y una lista de cada red con entre qué calles
       quedaron (las cuadras seguidas, juntas) y su alcaldía o colonia */
    const k = m.calles;
    /* Por bosque: los árboles que cayeron dentro de cada bosque urbano (por su polígono, sin importar quién los registró).
       Sólo aparece si hay alguno en el periodo; los bosques sin árboles salen en cero */
    if (c.arbolesEnBosques) {
      const bq = this.conPct(m.porBosque, c.arboles);
      de.donde.bosques = seccion('bosques', 'sup-t-bosques', 'Por bosque', plural(c.bosques, 'bosque', 'bosques') + ' · ' + plural(c.arbolesEnBosques, 'árbol', 'árboles'),
        this.tabla(['Bosque', 'Árboles', '% del total', 'Jornadas'], bq.map(x => [conBarra(x.clave, x.arboles, bq), num(x.arboles), SRP.indicadores.textoPct1(x.arboles, c.arboles), num(x.jornadas)]), [1, 2, 3], 'bosques') +
        '<p class="nota">Cada árbol cuenta en el bosque donde quedó plantado, no por la cuenta que lo registró. Un árbol dentro de un bosque no se cuenta en «Por calle».</p>');
    }
    if (k.porCalle.length || k.lejos || k.bosque) {
      const K = SRP.calles;
      const bajo = x => [x.tramos.slice(0, 2).join('; ') + (x.tramos.length > 2 ? '; y ' + (x.tramos.length - 2) + ' más' : ''), m.filtros.alcaldia ? K.colonias(x.colonias) : x.alcaldia].filter(Boolean);
      /* Cada calle es una parte chica del total: su porcentaje va con un decimal, redondeado por sí solo, y la red
         con el mismo redondeo; así se distingue la calle con 84 árboles de la que tiene 3 */
      const P1 = (n, total) => SRP.indicadores.textoPct1(n, total);
      const lista = r => {
        const cs = k.porCalle.filter(x => x.red === r.red);
        return '<p class="sup-subtitulo">' + esc(K.TITULO[r.red] + ' · ' + K.quienes(r.atiende)) + '</p>' +
          this.tabla(['Calle', 'Árboles', '% del total', 'Jornadas'], cs.map(x => [{ html: esc(x.calle) + bajo(x).map(t => '<small class="sup-tramos">' + esc(t) + '</small>').join('') + barra(x.arboles, cs[0].arboles) },
            num(x.arboles), P1(x.arboles, c.arboles), num(x.jornadas)]), [1, 2, 3], 'calles-' + r.red.split(' ')[0]);
      };
      const filas = k.porRed.map(x => [K.TITULO[x.red], K.quienes(x.atiende), num(x.calles), num(x.arboles), P1(x.arboles, c.arboles)])
        .concat(k.lejos ? [['Sin calle cercana', '—', '—', num(k.lejos), P1(k.lejos, c.arboles)]] : [], k.bosque ? [['Dentro de un bosque urbano', '—', '—', num(k.bosque), P1(k.bosque, c.arboles)]] : [],
          k.porAsignar ? [['Calle por asignar', '—', '—', num(k.porAsignar), P1(k.porAsignar, c.arboles)]] : []);
      de.donde.calles = seccion('calles', 'sup-t-calles', 'Por calle', k.porRed.map(x => plural(x.arboles, 'árbol', 'árboles') + ' en ' + K.TITULO[x.red].toLowerCase()).join(' · ') || (k.lejos ? plural(k.lejos, 'árbol', 'árboles') + ' sin calle cercana' : plural(k.bosque, 'árbol', 'árboles') + ' dentro de un bosque'),
        this.tabla(['Red vial', 'Quién la atiende', 'Calles', 'Árboles', '% del total'], filas, [2, 3, 4]) + k.porRed.map(lista).join('') + '<p class="nota">' + esc(K.nota(k.versiones)) + '</p>');
    }
    /* Por prioridad de la colonia: cuántos árboles quedaron en colonias de cada nivel del modelo de priorización,
       con el mapa de las colonias (más intenso, más prioridad) */
    if (m.prioridad) {
      const p = m.prioridad, nCol = Object.keys(p.colonias || {}).length;
      const filas = p.niveles.map(x => [x.texto, num(x.n), (P(x.n, p.total) || 0) + ' %']).concat(p.sin ? [['Sin dato en la capa', num(p.sin), (P(p.sin, p.total) || 0) + ' %']] : []);
      // Cada nivel por separado, sólo los que tienen árboles: «2 en muy alta · 1 en muy baja»
      const porNivel = p.niveles.filter(x => x.n).map(x => num(x.n) + ' en ' + x.texto.toLowerCase()).concat(p.sin ? [num(p.sin) + ' sin dato'] : []);
      de.donde.prioridad = seccion('prioridad', 'sup-t-prioridad', 'Por prioridad de la colonia', p.total ? porNivel.join(' · ') : 'Sin árboles en el periodo',
        '<p class="sup-prioridad-lema">' + (p.total ? '<b>' + num(p.total) + (p.total === 1 ? ' árbol' : ' árboles') + '</b> en ' + (nCol === 1 ? '1 colonia' : num(nCol) + ' colonias') + ': ' + SRP.util.enumerar(porNivel.map((t, i) => i === 0 ? t.replace(' en ', ' en prioridad ') : t)) + '.' : 'Sin árboles en el periodo.') + '</p>' +
        '<div class="sup-dos"><div><div id="sup-mapa-prioridad" class="sup-mapa" role="group" aria-label="Mapa de las colonias con árboles, con el color de su prioridad de reforestación. Las cifras por nivel están en la tabla de al lado"></div>' +
        '<p class="nota pri-leyenda">' + SRP.prioritarias.htmlLeyenda() + '</p>' +
        '<p id="sup-prioridad-colonias" class="nota">' + (nCol ? (nCol === 1 ? 'Se pinta la colonia' : 'Se pintan las ' + num(nCol) + ' colonias') + ' donde hay árboles, con el color de su prioridad; pase el cursor sobre una colonia, o tóquela, para ver cuántos árboles.' : 'Ninguna colonia con árboles en lo filtrado.') + '</p></div><div>' +
        this.tabla(['Prioridad', 'Árboles', '% del total'], filas, [1, 2]) +
        '<p class="nota">Según el modelo de priorización de colonias (capa ' + esc(SRP.prioritarias.version()) + '). Cada árbol cuenta en la prioridad de la colonia donde quedó plantado; los límites de la capa son aproximados.</p></div></div>');
    }
    /* Por especie: tabla y gráfica juntas. La barra compara con la especie más plantada (sin
       carril de fondo, para que no se lea como «lleno»); la cantidad y el % del total van al lado. */
    const esps = this.conPct(m.porEspecie, c.arboles);
    de.que += seccion('especies', 'sup-t-especies', 'Por especie', plural(c.especies, 'especie', 'especies') + (c.nativasPct == null ? '' : ' · ' + c.nativasPct + ' % nativas'),
      this.tabla(['Especie', 'Árboles', '% del total', 'Distribución'],
        esps.map(x => [{ html: esc(x.comun) + (x.cientifico ? '<small><i>' + esc(x.cientifico) + '</i></small>' : '') + barra(x.arboles, Math.max(1, ...esps.map(y => y.arboles))) },
          num(x.arboles), x.pct + ' %', x.distribucion || '—']), [1, 2], 'especies'));
    const progs = this.conPct(m.porPrograma, c.arboles);
    de.que += seccion('programas', 'sup-t-programas', 'Por programa', progs.length === 1 ? esc(progs[0].clave) + ' · ' + plural(progs[0].arboles, 'árbol', 'árboles') : plural(progs.length, 'programa', 'programas') + (progs.length ? ' · ' + primero(progs) : ''),
      this.tabla(['Programa', 'Árboles', '% del total', 'Jornadas'], progs.map(x => [x.clave, num(x.arboles), x.pct + ' %', num(x.jornadas)]), [1, 2, 3]));
    /* Solicitudes: cuánto de lo plantado fue a solicitud de otra instancia y de quién. Es
       información de quien supervisa, y sólo aparece si hubo alguno en el periodo */
    if (!cabo && m.solicitudes.jornadas) {
      const pe = m.solicitudes;
      de.que += seccion('solicitudes', 'sup-t-solicitudes', 'Solicitudes', plural(pe.jornadas, 'jornada', 'jornadas') + ' · ' + (P(pe.arboles, c.arboles) || 0) + ' % de los árboles',
        '<p class="sup-solicitudes-lema"><b>' + num(pe.jornadas) + ' de ' + num(c.jornadas) + '</b> ' + (c.jornadas === 1 ? 'jornada' : 'jornadas') + ' y <b>' + num(pe.arboles) + ' de ' + num(c.arboles) + '</b> árboles (' + (P(pe.arboles, c.arboles) || 0) + ' %) fueron a solicitud de otra instancia.</p>' +
        this.tabla(['Quién lo solicitó', 'Árboles', '% del total', 'Jornadas'], pe.solicitantes.map(x => [x.solicitante, num(x.arboles), (P(x.arboles, c.arboles) || 0) + ' %', num(x.jornadas)]), [1, 2, 3]));
    }
    /* Calidad del dato. Al cabo le sirve lo que depende de su captura —ubicación y fotografía—;
       eliminados y ediciones son constancia para quien supervisa */
    const q = m.calidad;
    de.calidad = seccion('calidad', 'sup-t-calidad', cabo ? 'Mis registros' : 'Calidad del dato',
      (q.gpsPct == null ? '' : q.gpsPct + ' % con GPS · ') + (q.conFotoPct == null ? 'Sin árboles' : q.conFotoPct + ' % con fotografía') + (!cabo && m.trazabilidad.eliminados ? ' · ' + plural(m.trazabilidad.eliminados, 'eliminado', 'eliminados') : ''),
      '<dl class="sup-calidad">' +
      '<div><dt>Con fotografía</dt><dd>' + num(q.conFoto) + ' de ' + num(c.arboles) + (q.conFotoPct == null ? '' : ' (' + q.conFotoPct + ' %)') + '</dd></div>' +
      '<div><dt>Ubicados con GPS</dt><dd>' + num(q.gps) + ' de ' + num(c.arboles) + (q.gpsPct == null ? '' : ' (' + q.gpsPct + ' %)') + (q.precisionMediana == null ? '' : ' · precisión típica ±' + Math.round(q.precisionMediana) + ' m') + '</dd></div>' +
      '<div><dt>Señalados en el mapa o a mano</dt><dd>' + num(q.mapa) + ' en el mapa · ' + num(q.aMano) + ' a mano</dd></div>' +
      '<div><dt>Sustitutos plantados</dt><dd>' + (q.sustitutos ? num(q.sustitutos) + ' · ' + q.sustitutosMotivo.map(([t, n]) => esc(t) + ' ' + num(n)).join(' · ') : 'Ninguno') + '</dd></div>' +
      (cabo ? '</dl>' : '<div><dt>Eliminados en el periodo</dt><dd>' + num(m.trazabilidad.eliminados) + '</dd></div>' +
        '<div><dt>Ediciones en el periodo</dt><dd>' + num(m.trazabilidad.editados) + '</dd></div></dl>' +
        '<p class="nota">Eliminados y editados no cambian la cifra de árboles: se cuentan aparte, como constancia.</p>'));
    h += this.htmlPestanas(de);
    // Las jornadas del periodo se revisan en su pestaña, con el mismo periodo y los mismos filtros
    if (c.jornadas) h += '<button type="button" class="btn btn-texto sup-ver-jornadas" data-ver-jornadas>' + (cabo ? 'Ver mis jornadas del periodo' : 'Ver las jornadas del periodo') + ' en Jornadas</button>';
    return h;
  },

  /* PESTAÑAS: quién, dónde, qué y la calidad del dato. En «Dónde», además, un desglose a la vez, para que haya un solo
     mapa a la vista. Lo elegido se respeta al cambiar de periodo o de filtro. `todo` las enseña juntas: lo usan las
     pruebas */
  PESTANAS: [['quien', 'Quién plantó'], ['donde', 'Dónde'], ['que', 'Qué se plantó'], ['calidad', 'Calidad del dato']],
  DONDE: [['alcaldias', 'Alcaldía'], ['bosques', 'Bosque'], ['calles', 'Calle'], ['prioridad', 'Prioridad']],
  pestana: null,
  donde: null,
  todo: false,
  // Los grupos de «Quién plantó» empiezan cerrados
  gruposAbiertos: new Set(),
  htmlPestanas(de) {
    const donde = this.DONDE.filter(([k]) => de.donde[k]);
    const titulo = k => k === 'calidad' && this.esCabo() ? 'Mis registros' : this.PESTANAS.find(x => x[0] === k)[1];
    const hay = this.PESTANAS.map(x => x[0]).filter(k => k === 'donde' ? donde.length : de[k]);
    if (!hay.includes(this.pestana)) this.pestana = hay[0];
    if (!donde.some(([k]) => k === this.donde)) this.donde = donde.length ? donde[0][0] : null;
    const cuerpo = k => k !== 'donde' ? de[k]
      : '<div class="chips sup-donde" role="group" aria-label="Desglose por lugar">' + donde.map(([d, t]) => '<button type="button" class="chip" data-donde="' + d + '" aria-pressed="' + (d === this.donde) + '">' + t + '</button>').join('') + '</div>' +
        donde.map(([d]) => de.donde[d]).join('');
    return '<div class="sup-pestanas" role="tablist" aria-label="Detalle del periodo">' + hay.map(k => '<button type="button" role="tab" id="sup-tab-' + k + '" data-pestana="' + k + '" aria-controls="sup-panel-' + k + '">' + titulo(k) + '</button>').join('') + '</div>' +
      hay.map(k => '<div role="tabpanel" id="sup-panel-' + k + '" class="sup-panel" data-panel="' + k + '" aria-labelledby="sup-tab-' + k + '">' + cuerpo(k) + '</div>').join('');
  },
  // ¿Se ve ese desglose?
  abierta(clave) {
    if (this.todo) return true;
    if (this.DONDE.some(([k]) => k === clave)) return this.pestana === 'donde' && this.donde === clave;
    return true;
  },
  // Enseña la pestaña y el desglose elegidos, y dibuja sólo el mapa que queda a la vista
  mostrar() {
    const c = this.el('sup-cuerpo');
    c.querySelectorAll('[data-pestana]').forEach(b => { const si = b.dataset.pestana === this.pestana; b.setAttribute('aria-selected', String(si)); b.tabIndex = si ? 0 : -1; });
    c.querySelectorAll('[data-panel]').forEach(p => { p.hidden = !this.todo && p.dataset.panel !== this.pestana; });
    c.querySelectorAll('[data-donde]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.donde === this.donde)));
    this.DONDE.forEach(([k]) => { const s = c.querySelector('[data-seccion="' + k + '"]'); if (s) s.hidden = !this.todo && k !== this.donde; });
    this.quitarMapas();
    // Un mapa no se dibuja mientras está oculto: no tiene tamaño
    if (this.abierta('alcaldias')) this.pintarMapa();
    if (this.abierta('prioridad')) this.pintarMapaPrioridad();
  },
  // En las pestañas, las flechas pasan de una a otra
  alTeclear(e) {
    const t = e.target.closest('[data-pestana]');
    if (!t || !['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(e.key)) return;
    e.preventDefault();
    const todas = [...t.parentNode.children], i = todas.indexOf(t), n = todas.length;
    const b = todas[e.key === 'Home' ? 0 : e.key === 'End' ? n - 1 : (i + (e.key === 'ArrowRight' ? 1 : n - 1)) % n];
    this.pestana = b.dataset.pestana; this.mostrar(); b.focus();
  },
  alPlegar(e) {
    const d = e.target;
    if (d.matches && d.matches('details[data-grupo]')) { if (d.open) this.gruposAbiertos.add(d.dataset.grupo); else this.gruposAbiertos.delete(d.dataset.grupo); }
  },
  // Retira un mapa (o los dos) y lo suelta de la capa de colonias prioritarias
  quitarMapas(cual) {
    (cual ? [cual] : ['mapa', 'mapaPrioridad']).forEach(k => {
      if (!this[k]) return;
      SRP.prioritarias.soltar(this[k]); this[k].remove(); this[k] = null;
    });
  },
  abrirTodo() { this.todo = true; this.pintar(); },

  /* QUIÉN PLANTÓ, para quien ve más de una institución: el total por grupo, cerrado de inicio, y dentro cada
     institución; tocarla deja sólo lo suyo. Lo de fuera suma al total de la Ciudad */
  GRUPOS: [['gobierno', 'Gobierno de la Ciudad', ['sedema', 'gobierno']], ['empresa', 'Empresas privadas', ['empresa']], ['civil', 'Organizaciones civiles', ['civil']], ['otra', 'Otras instituciones', ['otra']]],
  htmlQuienPlanto(m) {
    if (!this.veOrganizaciones() || m.filtros.organizacion || m.porOrganizacion.length < 2) return '';
    const esc = SRP.util.escapar, num = n => Number(n).toLocaleString('es-MX'), total = m.cifras.arboles;
    const id = x => x.clave;
    const grupos = this.GRUPOS.map(([clave, nombre, clases]) => {
      const lista = m.porOrganizacion.filter(x => clases.includes(SRP.ref.claseInstitucion(id(x))));
      return { clave, nombre, lista, arboles: lista.reduce((s, x) => s + x.arboles, 0) };
    }).filter(g => g.lista.length);
    const pg = SRP.reportes.porcentajes(grupos.map(g => g.arboles), total), po = SRP.reportes.porcentajes(m.porOrganizacion.map(x => x.arboles), total);
    const pct = x => po[m.porOrganizacion.indexOf(x)];
    return '<section class="bloque sup-apartado sup-quien" aria-labelledby="sup-t-quien"><h2 id="sup-t-quien" class="titulo-bloque">Quién plantó</h2>' +
      grupos.map((g, i) => '<details class="sup-grupo" data-grupo="' + g.clave + '"' + (this.gruposAbiertos.has(g.clave) ? ' open' : '') + '><summary><span>' + g.nombre + '</span><b>' + num(g.arboles) + '</b><b>' + pg[i] + ' %</b></summary><ul>' +
        g.lista.map(x => '<li><button type="button" class="sup-inst" data-org="' + esc(id(x)) + '"><span>' + esc(x.organizacion) + '</span><span>' + num(x.arboles) + '</span><span>' + pct(x) + ' %</span></button></li>').join('') +
        '</ul></details>').join('') + '</section>';
  },

  // Lo que alguien tiene que hacer, con las jornadas a las que lleva
  htmlAtender(m) {
    if (!m.atender.length) return '';
    const esc = SRP.util.escapar;
    const porId = {}; this.datos.jornadas.forEach(j => { porId[j.id] = j; });
    return '<section class="bloque sup-atender" aria-labelledby="sup-t-atender"><h2 id="sup-t-atender" class="titulo-bloque">' + SRP.ICONOS.svg('info', 'medio') + '<span>Qué atender</span></h2><ul>' +
      m.atender.map(a => '<li><details class="desplegable"><summary>' + esc(a.corto) + '</summary><p class="nota">' + esc(a.texto) + '.</p><ul class="sup-jornadas">' +
        a.ids.map(id => porId[id]).filter(Boolean).map(j => '<li><button type="button" class="enlace-fila" data-jornada="' + esc(j.id) + '"><span class="sup-j-nombre">' + esc(j.nombre) + '</span>' +
          '<span class="sup-j-datos">' + esc(SRP.util.formatearFecha(j.fecha)) + (this.esCabo() ? '' : ' · ' + esc(SRP.ref.nombreUsuario(SRP.ref.quienRegistro(j)))) + '</span></button></li>').join('') +
        '</ul></details></li>').join('') + '</ul></section>';
  },

  /* Tabla corta, la misma en teléfono y computadora (no se vuelve tarjetas: caben tres o cuatro
     columnas). `cifras`: columnas alineadas a la derecha. Una celda { html } ya viene escapada. */
  tabla(cab, filas, cifras, clave, clase) {
    const esc = SRP.util.escapar;
    if (!filas.length) return '<p class="nota">Sin datos en este periodo.</p>';
    const cl = k => (cifras || []).includes(k) ? ' class="cifra"' : '';
    return '<div class="sup-tabla-caja"><table class="sup-tabla' + (clase ? ' ' + clase : '') + '" data-columnas="' + cab.length + '"><thead><tr>' + cab.map((t, k) => '<th' + cl(k) + ' scope="col">' + esc(t) + '</th>').join('') + '</tr></thead><tbody>' +
      filas.map((f, i) => '<tr' + (clave ? this.extra(clave, i, filas.length) : '') + '>' + f.map((v, k) => '<td' + cl(k) + ' data-etiqueta="' + esc(cab[k]) + '">' + (v && v.html !== undefined ? v.html : esc(v)) + '</td>').join('') + '</tr>').join('') +
      '</tbody></table></div>' + (clave ? this.botonMas(clave, filas.length) : '');
  },

  /* % del total, entero, para las listas que reparten todo el total (alcaldías, especies, programas): suman 100 y
     cantidades iguales llevan el mismo %. Una lista que es sólo una parte del total, como las calles de una red, no
     lo usa: el sobrante se repartiría entre muy pocas */
  conPct(lista, total) {
    const p = SRP.reportes.porcentajes(lista.map(x => x.arboles), total);
    return lista.map((x, i) => Object.assign({}, x, { pct: p[i] }));
  },

  /* LISTAS LARGAS. Se ven las primeras 5 (en «Por quién registró», las 3 más recientes). Hasta 30 renglones, un botón
     las enseña completas; con más, como las colonias o las calles de un año, se suman de diez en diez sin recalcular.
     Al final, el mismo botón vuelve a las primeras. */
  CORTE: 5,
  corte(clave) { return clave === 'cabos' ? 3 : this.CORTE; },
  completa(clave, n) { return clave === 'cabos' || n <= 30; },
  extra(clave, i, n) { const k = this.corte(clave); return n > k && i >= k ? ' data-extra="' + clave + '" data-orden="' + i + '" hidden' : ''; },
  botonMas(clave, n) {
    if (n <= this.corte(clave)) return '';
    return '<button type="button" class="btn btn-texto sup-mas" data-mas="' + clave + '" data-total="' + n + '" data-vistas="' + this.corte(clave) + '">' + this.textoMas(clave, n, this.corte(clave)) + '</button>';
  },
  textoMas(clave, n, vistas) {
    const num = v => Number(v).toLocaleString('es-MX');
    if (vistas >= n) return 'Ver menos';
    return this.completa(clave, n) ? 'Ver la lista completa (' + num(n) + ')' : 'Mostrar ' + Math.min(10, n - vistas) + ' más (' + vistas + ' de ' + num(n) + ')';
  },
  alternarMas(b) {
    const clave = b.dataset.mas, n = Number(b.dataset.total), antes = Number(b.dataset.vistas);
    const vistas = antes >= n ? this.corte(clave) : this.completa(clave, n) ? n : Math.min(n, antes + 10);
    this.el('sup-cuerpo').querySelectorAll('[data-extra="' + clave + '"]').forEach(x => { x.hidden = Number(x.dataset.orden) >= vistas; });
    b.dataset.vistas = String(vistas);
    b.textContent = this.textoMas(clave, n, vistas);
  },

  /* La gráfica de barras: dibujo SVG con sus colores en la hoja (.sup-barra) y, para el lector de
     pantalla, la misma serie como tabla. Sin librerías: cabe en unas líneas y funciona sin señal. */
  htmlSerie(s) {
    const esc = SRP.util.escapar;
    if (!s.casillas.length) return '<p class="nota">Sin datos en este periodo.</p>';
    const max = Math.max(1, ...s.casillas.map(c => c.arboles));
    const n = s.casillas.length, W = 100 / n;
    const etiquetas = n <= 14 ? 1 : Math.ceil(n / 7);
    const barras = s.casillas.map((c, i) => {
      const alto = Math.round(c.arboles * 100 / max);
      return '<g><rect class="sup-barra" x="' + (i * W + W * 0.15).toFixed(2) + '%" y="' + (100 - alto) + '%" width="' + (W * 0.7).toFixed(2) + '%" height="' + alto + '%"></rect></g>';
    }).join('');
    return '<figure class="sup-grafica"><div class="sup-grafica-lienzo"><svg aria-hidden="true" focusable="false" preserveAspectRatio="none">' + barras + '</svg></div>' +
      '<div class="sup-grafica-cifras" aria-hidden="true">' + s.casillas.map(c => '<span>' + (c.arboles || '') + '</span>').join('') + '</div>' +
      '<div class="sup-grafica-ejes">' + s.casillas.map((c, i) => '<span>' + (i % etiquetas === 0 ? esc(c.etiqueta) : '') + '</span>').join('') + '</div>' +
      '<table class="oculto-visual"><caption>Árboles plantados</caption><thead><tr><th>Periodo</th><th>Árboles</th><th>Jornadas</th></tr></thead><tbody>' +
      s.casillas.map(c => '<tr><td>' + esc(c.etiqueta) + '</td><td>' + c.arboles + '</td><td>' + c.jornadas + '</td></tr>').join('') + '</tbody></table></figure>';
  },

  /* El mapa por alcaldía: las 16 demarcaciones de la capa, más intensas cuantos más árboles. Sin
     mosaicos: se ve igual sin señal. El color lo pone la hoja según el nivel (.sup-nivel-0 a 4). */
  pintarMapa() {
    const caja = this.el('sup-mapa');
    this.quitarMapas('mapa');
    if (!caja || !window.L || !SRP.CAPAS || !SRP.CAPAS.alcaldias) return;
    const cuenta = {}; this.modelo.porAlcaldia.forEach(a => { cuenta[a.clave] = a.arboles; });
    const max = Math.max(0, ...Object.values(cuenta));
    const nivel = n => !n ? 0 : Math.min(4, 1 + Math.floor(3 * n / Math.max(1, max)));
    this.mapa = L.map(caja, { zoomControl: false, dragging: false, scrollWheelZoom: false, doubleClickZoom: false, touchZoom: false, boxZoom: false, keyboard: false, zoomSnap: 0.1 });
    const elegida = this.filtros.alcaldia;
    // Sin mapa base: el único crédito es el de la capa de alcaldías
    const capa = L.geoJSON(SRP.CAPAS.alcaldias.geojson, {
      attribution: 'Alcaldías: SIA con base en INEGI',
      style: f => ({ className: 'sup-alcaldia sup-nivel-' + nivel(cuenta[f.properties.nombre]) + (elegida && f.properties.nombre === elegida ? ' sup-elegida' : ''), weight: 1 }),
      onEachFeature: (f, l) => {
        const n = cuenta[f.properties.nombre] || 0;
        l.bindTooltip(f.properties.nombre + ': ' + n + (n === 1 ? ' árbol' : ' árboles'), { sticky: false, direction: 'center' });
      }
    }).addTo(this.mapa);
    const m = this.mapa;
    setTimeout(() => { if (this.mapa === m) { m.invalidateSize(); m.fitBounds(capa.getBounds(), { padding: [6, 6] }); } }, 30);
  },

  /* El mapa de colonias por prioridad: sin mosaicos, como el de alcaldías, con el contorno de las
     alcaldías encima. Se pintan sólo las colonias donde se plantó en lo filtrado, con el color de su
     prioridad: una sola rampa de color; cuántos árboles, en la etiqueta de cada colonia y en la tabla. Con una alcaldía elegida, se acerca a ella. */
  pintarMapaPrioridad() {
    const caja = this.el('sup-mapa-prioridad');
    this.quitarMapas('mapaPrioridad');
    if (!caja || !window.L || !SRP.prioritarias.hay()) return;
    this.mapaPrioridad = L.map(caja, { zoomControl: false, dragging: false, scrollWheelZoom: false, doubleClickZoom: false, touchZoom: false, boxZoom: false, keyboard: false, zoomSnap: 0.1 });
    // Aquí la capa es el mapa mismo: no se apaga entera, pero sí cada nivel, y se regula su opacidad
    SRP.prioritarias.control(() => this.mapaPrioridad, { grupo: 'supervision', interruptor: false, interactiva: true,
      intervenidas: (this.modelo && this.modelo.prioridad && this.modelo.prioridad.colonias) || {} });
    const elegida = this.filtros.alcaldia;
    const alc = L.geoJSON(SRP.CAPAS.alcaldias.geojson, { interactive: false, style: () => ({ className: 'pri-contorno', weight: 1 }) }).addTo(this.mapaPrioridad);
    let caja2 = alc.getBounds();
    if (elegida) alc.eachLayer(l => { if (l.feature.properties.nombre === elegida) caja2 = l.getBounds(); });
    const m = this.mapaPrioridad;
    setTimeout(() => { if (this.mapaPrioridad === m) { m.invalidateSize(); m.fitBounds(caja2, { padding: [6, 6] }); } }, 30);
  },

  alTocar(e) {
    const tab = e.target.closest('button[data-pestana]');
    if (tab) { this.pestana = tab.dataset.pestana; this.mostrar(); return; }
    const lugar = e.target.closest('button[data-donde]');
    if (lugar) { this.donde = lugar.dataset.donde; this.mostrar(); return; }
    const mas = e.target.closest('button[data-mas]');
    if (mas) { this.alternarMas(mas); return; }
    if (e.target.closest('button[data-ver-jornadas]')) { this.verJornadas(); return; }
    const inst = e.target.closest('button[data-org]');
    if (inst) { this.filtros.organizacion = inst.dataset.org; this.pintar(); return; }
    const b = e.target.closest('button[data-jornada], button[data-cabo]'); if (!b) return;
    if (b.dataset.jornada) {
      // Jornadas abre esa ficha al prepararse, y ajusta su filtro si la dejaba fuera
      SRP.jornadas.actual = b.dataset.jornada;
      SRP.jornadas.volverAlDetalle = true;
      SRP.app.mostrarVista('jornadas');
      return;
    }
    // Las jornadas de ese cabo, en Jornadas
    SRP.jornadas.filtro.cabo = b.dataset.cabo;
    SRP.app.mostrarVista('jornadas');
  },

  // Jornadas, con el periodo y los filtros que se están viendo aquí
  verJornadas() {
    const J = SRP.jornadas, p = this.periodo, f = this.filtros;
    Object.assign(J.filtro, { texto: '', revision: '', dia: '', desde: p.desde || '', hasta: p.hasta || '',
      cabo: f.cabo, compartida: f.compartida, programa: f.programa, alcaldia: f.alcaldia, organizacion: f.organizacion });
    J.diaAbierto = false; J.periodoAbierto = p.tipo !== 'todo';
    J.el('jornada-buscar').value = ''; J.el('jornada-revision').value = ''; J.el('jornada-dia').value = '';
    J.el('jornada-desde').value = p.desde || ''; J.el('jornada-hasta').value = p.hasta || '';
    SRP.app.mostrarVista('jornadas');
  }
};
