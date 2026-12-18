/* INFORME DEL DÍA (bloque 275, D357). Un solo PDF con todas las jornadas de un día: una portada con las cifras,
   el mapa con un marcador por jornada y la lista de las jornadas con la hoja donde empieza cada una; detrás, la
   hoja de cada jornada cerrada, que es la misma del reporte de la jornada (SRP.reportes.dibujarHoja).

   DE DÓNDE SALE. De Jornadas, con «Hoy» o «Un día»: entran las jornadas que la lista enseña, con todos sus
   filtros, y cada perfil saca lo que ya ve. No hay permiso nuevo.

   LO QUE DECIDIÓ LIBER (08-12-2026):
     1 las jornadas abiertas van en el mapa y en la lista como «en curso», sin hojas y fuera de las cifras;
     2 una cerrada sin reporte generado (o cuyo reporte dejó de estar vigente) entra con su hoja, armada con lo
       que la jornada tiene, y la franja dorada «Reporte de la jornada sin generar» (una de carga masiva no tiene
       reporte de campo que generar: entra con su hoja, sin franja, como «Carga masiva»);
     3 en el mapa, un marcador numerado por jornada sobre la imagen de satélite, como el croquis; los árboles se
       ven en el croquis de cada jornada;
     4 sólo un día; con más de AVISO_JORNADAS jornadas se sugiere filtrar por institución o alcaldía;
     5 sale al SIA sin esperar a la renumeración de folios (D361): con la 1.0.9, que incluye la 1.0.8 (D364).

   NO ESCRIBE NADA. Descargarlo no marca ningún reporte como generado ni toca la jornada ni la bitácora: el
   reporte de cada jornada se sigue generando desde su ficha. No lleva folio, como el reporte.

   LA HOJA DE CADA JORNADA EN LA PORTADA. La portada se dibuja primero, pero la hoja donde empieza cada jornada
   sólo se sabe al dibujarlas: la celda «Hoja» queda vacía, se anota dónde quedó y se escribe al final. */
window.SRP = window.SRP || {};

SRP.informeDia = {
  TITULO: 'Informe del día de plantación',
  AVISO_JORNADAS: 15,
  PENDIENTE: 'Reporte de la jornada sin generar. Esta hoja se armó con lo que la jornada tiene hasta ahora: los datos del cierre pueden faltar o cambiar.',
  armando: false,

  el(id) { return document.getElementById(id); },

  iniciar() {
    this.el('btn-jornadas-informe').innerHTML = SRP.ICONOS.svg('descargar', 'medio') + '<span>Informe del día (PDF)</span>';
    this.el('btn-jornadas-informe').addEventListener('click', () => this.pedir());
  },

  // El día que se ve en Jornadas: sólo con «Hoy» o «Un día»; un periodo, aunque sea de un día, no tiene informe del día
  dia() { const f = SRP.jornadas.filtro; return f.dia && !f.desde && !f.hasta ? f.dia : ''; },

  // Jornadas lo llama cada vez que pinta su lista: el botón está sólo con un día elegido y alguna jornada
  pintarBoton() { this.el('btn-jornadas-informe').hidden = !this.dia() || !SRP.jornadas.lista.length; },

  async pedir() {
    if (this.armando) return;
    const dia = this.dia();
    if (!dia) return;
    // El informe es de todas las jornadas del día: sin lo enviado saldría incompleto, y no se arma
    if (!SRP.remoto.listo()) {
      SRP.util.anunciar('Todavía no llega del servidor lo enviado: el informe saldría incompleto. Espere a que llegue o toque «Traer ahora».', 'aviso');
      return;
    }
    // Lo más reciente: desde que se pintó la lista, el envío pudo traer árboles, cierres o reportes
    await SRP.jornadas.pintarLista(true);
    const lista = SRP.jornadas.lista.slice();
    if (!lista.length) { SRP.util.anunciar('No hay jornadas del ' + SRP.util.formatearFecha(dia) + ' con estos filtros.', 'aviso'); return; }
    if (lista.length > this.AVISO_JORNADAS && !(await this.confirmarMuchas(lista.length))) return;
    this.armando = true;
    const libre = SRP.util.ocupado(this.el('btn-jornadas-informe'), 'Armando el informe…', 'descargar');
    const zona = this.el('principal');
    zona.setAttribute('aria-busy', 'true');
    try { await this.generar(dia, lista); }
    catch (err) { SRP.util.avisarError(err, 'armar el informe del día'); }   // sin esto se quedaría «Armando…»
    finally { libre(); zona.removeAttribute('aria-busy'); SRP.util.quitarAviso(); this.armando = false; }
  },

  /* Muchas jornadas: muchas hojas y varios minutos (cada croquis espera su imagen). Se sugiere un informe por
     institución o por alcaldía; «Filtrar primero» abre los filtros. Devuelve si se arma de todos modos. */
  async confirmarMuchas(n) {
    const r = await SRP.app.elegir({ titulo: 'Un informe de ' + n + ' jornadas',
      pregunta: 'Con tantas jornadas el informe tiene muchas hojas y armarlo puede tardar varios minutos.',
      nota: 'Conviene filtrar por institución o por alcaldía en «Más filtros» y sacar un informe de cada una.',
      boton: 'Armarlo de todos modos', icono: 'palomita', cancelar: 'Filtrar primero' });
    if (r === 'si') return true;
    SRP.jornadas.plegarFiltros(true);
    const mas = this.el('jornada-mas-filtros');
    mas.open = true;
    mas.querySelector('summary').focus();
    return false;
  },

  /* Las jornadas en el orden del informe: primero las cerradas y después las que siguen abiertas, cada grupo por
     su hora de inicio. Ése es su número en la lista y en el mapa. `g`: la jornada tal como está guardada. */
  async filas(lista) {
    const salida = [];
    for (const j of lista) {
      const g = (await SRP.jornadas.jornadaGuardada(j)) || {};
      const abierta = (g.estatus || j.estatus) === 'abierta';
      const conHoja = !abierta && j.registros.length > 0;
      // Una jornada de carga masiva no tiene reporte de campo que generar (como en los indicadores): no queda pendiente
      const cargada = !!g.carga_id && !g.reporte_en;
      salida.push({ j, g, abierta, conHoja, cargada, pendiente: conHoja && !g.reporte_en && !cargada });
    }
    const hora = f => String(f.g.fecha_inicio || f.j.fecha_inicio || '');
    const por = (a, b) => hora(a).localeCompare(hora(b)) || SRP.jornadas.nombreSitio(a.j).localeCompare(SRP.jornadas.nombreSitio(b.j), 'es');
    const ordenadas = salida.filter(f => !f.abierta).sort(por).concat(salida.filter(f => f.abierta).sort(por));
    ordenadas.forEach((f, i) => { f.n = i + 1; });
    return ordenadas;
  },

  // Cinco cifras, como las del reporte; sólo de las jornadas cerradas (decisión 1)
  cifras(filas) {
    const num = n => Number(n).toLocaleString('es-MX');
    const cerradas = filas.filter(f => !f.abierta), enCurso = filas.length - cerradas.length;
    const regs = [].concat(...cerradas.map(f => f.j.registros));
    const alcaldias = new Set(regs.map(r => SRP.ref.alcaldia(r.alcaldia)).filter(Boolean)).size;
    return [
      { valor: num(regs.length), texto: regs.length === 1 ? 'árbol plantado' : 'árboles plantados' },
      { valor: num(cerradas.length), texto: cerradas.length === 1 ? 'jornada cerrada' : 'jornadas cerradas' },
      { valor: num(enCurso), texto: 'en curso' },
      { valor: num(alcaldias), texto: alcaldias === 1 ? 'alcaldía' : 'alcaldías' },
      { valor: regs.length ? SRP.reportes.distribucionDe(regs).nativasPct + ' %' : '—', texto: 'nativas o endémicas' }
    ];
  },

  // Un punto por jornada con árboles, en el promedio de sus árboles; las jornadas sin árboles no tienen dónde ir
  puntosMapa(filas) {
    return filas.filter(f => f.j.registros.length).map(f => {
      const rs = f.j.registros;
      return { id: 'jornada-' + f.j.id, lat: rs.reduce((s, r) => s + r.lat, 0) / rs.length, lng: rs.reduce((s, r) => s + r.lng, 0) / rs.length, etiqueta: f.n, hueco: f.abierta };
    });
  },

  // Qué dice la columna «Reporte» de cada jornada
  estado(f) { return f.abierta ? 'En curso' : !f.j.registros.length ? 'Sin árboles' : f.cargada ? 'Carga masiva' : f.pendiente ? 'Sin generar' : 'Generado'; },

  // Los filtros de Jornadas que valen además del día, como los dicen sus fichas
  textoFiltros() { return SRP.jornadas.fichas().filter(([k]) => k !== 'periodo').map(([, t]) => t).join(' · '); },

  /* «Informe_del_dia_2026-12-15.pdf», con la institución, la alcaldía, el programa, el tipo de jornada y el cabo
     cuando se filtró por ellos (o el cabo que lo saca, que sólo ve las suyas), como los informes por periodo */
  nombreArchivo(dia) {
    const f = SRP.jornadas.filtro, u = SRP.sesion.usuario;
    const limpio = t => String(t).normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^A-Za-z0-9]+/g, '_').replace(/^_+|_+$/g, '');
    const org = f.organizacion ? SRP.ref.catalogoPorId[f.organizacion] : null;
    const cabo = f.cabo ? SRP.ref.nombreUsuario(f.cabo) : SRP.permisos.de(u).alcance === 'propios' ? SRP.util.nombreCompleto(u) : '';
    return ['Informe_del_dia', dia, org ? limpio(org.clave || org.nombre) : '', f.alcaldia ? limpio(f.alcaldia) : '',
      f.programa ? limpio(SRP.ref.nombreCatalogo(f.programa)) : '', f.compartida ? limpio(SRP.jornadas.COMPARTIDA[f.compartida]) : '',
      cabo ? limpio(cabo) : ''].filter(Boolean).join('_') + '.pdf';
  },

  /* ---------- El documento ---------- */

  async generar(dia, lista) {
    if (!window.jspdf) { SRP.util.anunciar('No se pudo cargar el generador de PDF.', 'alerta'); return; }
    const R = SRP.reportes, C = R.colores();
    const filas = await this.filas(lista);
    const conHoja = filas.filter(f => f.conHoja);
    SRP.util.anunciar('Armando la portada del informe…', 'aviso', { fijo: true });
    const logo = await R.cargarLogo();
    const doc = new window.jspdf.jsPDF({ unit: 'mm', format: 'letter', compress: true });
    const F = await R.prepararPDF(doc, this.TITULO + ' · ' + SRP.util.formatearFecha(dia));
    const celdas = await this.portada(doc, F, logo, dia, filas);
    // Cada jornada cerrada con árboles, en hoja nueva, con la hoja de su reporte
    const inicio = {};
    for (let k = 0; k < conHoja.length; k++) {
      const f = conHoja[k];
      SRP.util.anunciar('Armando la jornada ' + (k + 1) + ' de ' + conHoja.length + '…', 'aviso', { fijo: true });
      doc.addPage();
      inicio[f.j.id] = doc.getNumberOfPages();
      await R.dibujarHoja(doc, F, logo, f.j.registros, Object.keys(f.g).length ? f.g : (f.j.dato || {}), f.j.fecha, f.j,
        { encabezado: 'Informe del día ' + SRP.util.formatearFecha(dia) + ' · N.º ' + f.n, pendiente: f.pendiente ? this.PENDIENTE : '' });
    }
    // Ya se sabe dónde empieza cada una: se escribe en la lista de la portada
    celdas.forEach(c => {
      if (!inicio[c.id]) return;
      doc.setPage(c.pagina);
      doc.setFont(F, 'normal'); doc.setFontSize(8.5); doc.setTextColor(...C.tinta);
      doc.text(String(inicio[c.id]), c.x + c.w - 1.6, c.y + c.h / 2, { align: 'right', baseline: 'middle' });
    });
    R.ponerPie(doc, F);
    const nombre = this.nombreArchivo(dia);
    const entregado = await R.entregarArchivo(doc.output('blob'), nombre, this.TITULO);
    if (entregado === 'cancelado') return;
    // No se toca ninguna jornada: el informe no cuenta como reporte generado
    const letra = doc.letraIncompleta ? ' ' + R.AVISO_LETRA : '';
    SRP.util.anunciar((entregado === 'descarga' ? 'Informe del día descargado: ' + nombre + '.' : 'Informe del día compartido.') + letra, letra ? 'aviso' : 'exito');
  },

  /* LA PORTADA: membrete y título como el reporte; el día, de quién es y los filtros; cinco cifras; el mapa con un
     marcador por jornada; la lista de las jornadas; y las notas. Devuelve dónde quedó la celda «Hoja» de cada
     jornada, para escribirla al final. */
  async portada(doc, F, logo, dia, filas) {
    const R = SRP.reportes, C = R.colores(), u = SRP.sesion.usuario;
    const ancho = doc.internal.pageSize.getWidth(), alto = doc.internal.pageSize.getHeight(), M = 18, util = ancho - 2 * M;
    const letra = (estilo, tam, color) => { doc.setFont(F, estilo); doc.setFontSize(tam); doc.setTextColor(...color); };
    let y = 0, num = 0;
    const salto = (necesario) => { if (y + necesario > alto - 20) { doc.addPage(); y = 20; } };
    const seccion = (titulo, minimo) => {
      salto(11 + (minimo || 14));
      doc.setFillColor(...C.guinda); doc.roundedRect(M, y, util, 7.2, 1.2, 1.2, 'F');
      letra('bold', 9.5, C.blanco); doc.text((++num) + '.  ' + titulo.toUpperCase(), M + 3.5, y + 4.9);
      y += 10.5;
    };
    const nota = (t, estilo) => {
      letra(estilo || 'italic', 7.5, C.gris);
      const l = doc.splitTextToSize(t, util); salto(l.length * 3.4 + 2); doc.text(l, M, y); y += l.length * 3.4 + 1.6;
    };

    // Membrete y título, como el reporte de la jornada
    if (logo) { const h = 9.3; doc.addImage(R.logoJPEG(logo), 'JPEG', M, 12, h * logo.naturalWidth / logo.naturalHeight, h); }
    doc.setDrawColor(...C.guinda); doc.setLineWidth(0.5); doc.line(M, 26, ancho - M, 26);
    letra('bold', 14, C.guinda);
    doc.text(this.TITULO.toUpperCase(), ancho / 2, 34.5, { align: 'center' });
    // El día en letra, de quién es lo que se informa y los filtros que valen además del día
    letra('normal', 10, C.gris);
    y = 41;
    [SRP.util.fechaLarga(dia), SRP.informes.alcance(), this.textoFiltros()].filter(Boolean)
      .forEach(t => doc.splitTextToSize(t, util).forEach(l => { doc.text(l, ancho / 2, y, { align: 'center' }); y += 5; }));
    y += 2;

    // Cinco cifras, del mismo tamaño que las del reporte
    const cifras = this.cifras(filas), hueco = 3, wc = (util - hueco * (cifras.length - 1)) / cifras.length;
    cifras.forEach((c, i) => {
      const x = M + i * (wc + hueco);
      doc.setDrawColor(...C.linea); doc.setLineWidth(0.3); doc.roundedRect(x, y, wc, 16, 1.5, 1.5, 'S');
      letra('bold', 15, C.guinda); doc.text(c.valor, x + wc / 2, y + 7.8, { align: 'center' });
      letra('normal', 7.5, C.gris); doc.text(c.texto, x + wc / 2, y + 12.8, { align: 'center' });
    });
    y += 22;

    /* El mapa, a cuatro quintos del ancho: así la lista de un día de trabajo normal cabe en la misma hoja. Con
       pocas jornadas juntas se acerca hasta ver las calles; con jornadas en toda la Ciudad, se aleja */
    const puntos = this.puntosMapa(filas);
    const lema = 'Un marcador por jornada, con su número de la lista' + (puntos.some(p => p.hueco) ? '; en blanco, las que siguen en curso' : '') + '.';
    const mapa = puntos.length && SRP.croquis ? await SRP.croquis.generar(puntos, { lema }) : null;
    if (mapa) {
      const anchoImg = util * 0.8, altoImg = anchoImg * SRP.croquis.ALTO / SRP.croquis.ANCHO, xImg = M + (util - anchoImg) / 2;
      seccion('Mapa de las jornadas', altoImg + 8);
      doc.addImage(mapa.datos, mapa.formato, xImg, y, anchoImg, altoImg, undefined, 'FAST');
      doc.setDrawColor(...C.linea); doc.setLineWidth(0.3); doc.rect(xImg, y, anchoImg, altoImg);
      y += altoImg + 4;
      nota(mapa.nota);
      y += 2;
    }

    // La lista: número del mapa, jornada, dónde, quién (si quien lo saca ve a otros), árboles, reporte y hoja
    seccion('Jornadas del día', 20);
    const conCabo = SRP.permisos.de(u).alcance !== 'propios';
    const cab = ['N.º', 'Jornada', 'Lugar'].concat(conCabo ? ['Registró'] : [], ['Árboles', 'Reporte', 'Hoja']);
    const iArb = cab.indexOf('Árboles'), iRep = cab.indexOf('Reporte'), iHoja = cab.indexOf('Hoja');
    const body = filas.map(f => {
      const meta = SRP.jornadas.previstosDe(Object.keys(f.g).length ? f.g : f.j), n = f.j.registros.length;
      return [String(f.n), SRP.jornadas.nombreSitio(f.j), SRP.jornadas.lugarDe(f.j) || '—']
        .concat(conCabo ? [SRP.ref.nombreUsuario(SRP.ref.quienRegistro(f.j))] : [], [n + (meta !== null ? ' de ' + meta : ''), this.estado(f), f.conHoja ? '' : '—']);
    });
    const celdas = [], derecha = { halign: 'right' };
    doc.autoTable({
      head: [cab.map((c, k) => [0, iArb, iHoja].includes(k) ? { content: c, styles: derecha } : c)], body,
      startY: y, margin: { left: M, right: M, bottom: 22, top: 20 },
      styles: { font: F, fontSize: 8.5, cellPadding: 1.6, textColor: C.tinta, lineColor: C.linea, valign: 'middle' },
      headStyles: { fillColor: C.guinda, textColor: 255, fontStyle: 'bold' },
      alternateRowStyles: { fillColor: C.fila },
      columnStyles: Object.assign({ 0: { cellWidth: 10, halign: 'right' }, 1: { minCellWidth: 40 }, 2: { cellWidth: conCabo ? 38 : 50 },
        [iArb]: { cellWidth: 19, halign: 'right' }, [iRep]: { cellWidth: 22 }, [iHoja]: { cellWidth: 12, halign: 'right' } }, conCabo ? { 3: { cellWidth: 32 } } : {}),
      // Las jornadas en curso, en gris y cursiva; «Pendiente», en ámbar
      didParseCell: d => {
        if (d.section !== 'body') return;
        const f = filas[d.row.index];
        if (f.abierta) { d.cell.styles.textColor = C.gris; d.cell.styles.fontStyle = 'italic'; }
        else if (d.column.index === iRep && f.pendiente) { d.cell.styles.textColor = C.atencion; d.cell.styles.fontStyle = 'bold'; }
      },
      didDrawCell: d => {
        if (d.section === 'body' && d.column.index === iHoja && filas[d.row.index].conHoja) {
          celdas.push({ id: filas[d.row.index].j.id, pagina: doc.internal.getCurrentPageInfo().pageNumber, x: d.cell.x, y: d.cell.y, w: d.cell.width, h: d.cell.height });
        }
      }
    });
    y = doc.lastAutoTable.finalY + 4;

    // Las notas, juntas: si no caben en lo que queda de la hoja, pasan todas a la siguiente
    const notas = ['Cuentan sólo las jornadas cerradas.' + (filas.some(f => f.abierta) ? ' Las que siguen abiertas van en el mapa y en la lista como «en curso», sin hojas: todavía pueden cambiar.' : ''),
      filas.some(f => f.pendiente) ? 'Una jornada sin su reporte generado lleva su hoja con una franja dorada: se armó con lo que la jornada tiene hasta ahora.' : '',
      filas.some(f => f.cargada) ? 'Las jornadas de carga masiva no tienen reporte de campo: su hoja lleva lo que se cargó.' : '',
      filas.some(f => !f.j.registros.length) ? 'Las jornadas sin árboles no tienen marcador en el mapa ni hoja.' : '',
      'Cifra de ejemplares registrados en el sistema. No equivale necesariamente al total plantado.',
      'La hoja de cada jornada es la de su reporte. Descargar este informe no cuenta como reporte generado.',
      'Generado por ' + SRP.util.nombreCompleto(u) + ' (' + SRP.permisos.de(u).etiqueta + ').'].filter(Boolean);
    letra('italic', 7.5, C.gris);
    salto(notas.reduce((s, t) => s + doc.splitTextToSize(t, util).length * 3.4 + 1.6, 0) + (SRP.CONFIG.ES_FICTICIO ? 6 : 0));
    notas.forEach(t => nota(t));
    if (SRP.CONFIG.ES_FICTICIO) { letra('bold', 8, C.ficticio); doc.text('Documento de prueba con datos ficticios. Sin validez oficial.', M, y + 2); }
    return celdas;
  }
};
