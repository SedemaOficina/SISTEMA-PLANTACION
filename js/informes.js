/* INFORMES POR PERIODO: semanal, mensual, anual o de un rango, de todo lo que alcanza quien lo pide o de una
   alcaldía, en PDF con membrete y en CSV para Excel. Salen del mismo modelo que la pestaña
   Supervisión (SRP.indicadores): lo que se imprime es lo que se ve. El reporte de cada jornada
   (reportes.js) es el documento de campo; éste, el de seguimiento. */
window.SRP = window.SRP || {};

SRP.informes = {
  // Qué informe es, dicho por su periodo y su alcaldía
  titulo(m) {
    const t = { semana: 'Informe semanal de plantación', mes: 'Informe mensual de plantación', anio: 'Informe anual de plantación' }[m.periodo.tipo] || 'Informe de plantación';
    // Con institución elegida, también se dice: «Informe anual de plantación · Alcaldía Iztapalapa»
    return t + (m.filtros.organizacion ? ' · ' + SRP.ref.nombreOrganizacion(m.filtros.organizacion) : '') + (m.filtros.alcaldia ? ' · Alcaldía ' + m.filtros.alcaldia : '');
  },

  /* DE CUÁNDO A CUÁNDO, SIEMPRE CON FECHAS. «Año 2026» o «Todo el registro» no dicen qué días cubre
     el informe: aquí se dice «Periodo: del 01-ENE-2026 al 31-DIC-2026». «Todo el registro» va del
     primer árbol o jornada a hoy. Si el periodo termina después de hoy, se dice el corte. */
  fechasPeriodo(m) {
    const p = m.periodo, hoy = SRP.util.fechaHoy();
    if (p.tipo !== 'todo') return { desde: p.desde, hasta: p.hasta };
    const f = (m.detalle || []).map(x => x.fecha).concat((m.jornadas || []).map(j => j.fecha)).filter(Boolean).sort();
    return { desde: f[0] || hoy, hasta: hoy };
  },
  // `corto`: sin el corte, para el pie de página
  textoPeriodo(m, corto) {
    const F = t => SRP.util.formatearFecha(t), hoy = SRP.util.fechaHoy(), { desde, hasta } = this.fechasPeriodo(m);
    return 'Periodo: ' + (desde === hasta ? F(desde) : 'del ' + F(desde) + ' al ' + F(hasta)) + (!corto && hasta > hoy ? ' (corte al ' + F(hoy) + ')' : '');
  },

  /* «Informe_semanal_2026-09-21_al_2026-09-27_Coyoacan.pdf»: sin acentos ni espacios. Si todo es de un
     solo cabo —el cabo que lo descarga o el filtro «Quién registró»—, su nombre va al final, para
     reconocer el archivo sin abrirlo; con varios cabos no lleva nombre. */
  nombreArchivo(m, prefijo, ext) {
    const p = m.periodo;
    const limpio = t => String(t).normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^A-Za-z0-9]+/g, '_').replace(/^_+|_+$/g, '');
    const cuando = p.tipo === 'mes' ? p.desde.slice(0, 7) : p.tipo === 'anio' ? p.desde.slice(0, 4) : p.tipo === 'todo' ? 'todo' : p.desde + '_al_' + p.hasta;   // el nombre conserva su forma corta; las fechas van dentro
    const tipo = { semana: '_semanal', mes: '_mensual', anio: '_anual' }[p.tipo] || '';
    const f = m.filtros, u = SRP.sesion.usuario;
    const org = f.organizacion ? SRP.ref.catalogoPorId[f.organizacion] : null;
    const cabo = f.cabo ? SRP.ref.nombreUsuario(f.cabo) : SRP.permisos.de(u).alcance === 'propios' ? SRP.util.nombreCompleto(u) : '';
    return [prefijo + tipo, cuando, org ? limpio(org.clave || org.nombre) : '', f.alcaldia ? limpio(f.alcaldia) : '', f.compartida ? limpio(SRP.jornadas.COMPARTIDA[f.compartida]) : '',
      f.programa ? limpio(SRP.ref.nombreCatalogo(f.programa)) : '',
      cabo ? limpio(cabo) : ''].filter(Boolean).join('_') + '.' + ext;
  },

  // De quién es lo que se informa
  alcance() {
    const u = SRP.sesion.usuario, a = SRP.permisos.de(u).alcance;
    if (a === 'propios') return 'Cabo: ' + SRP.util.nombreCompleto(u);
    if (u.perfil === 'COORDINADOR') return (SRP.permisos.alcanceVista(u) === 'todos' ? 'Toda la Ciudad · ' : '') + 'Coordinación: ' + SRP.util.nombreCompleto(u) + ' · ' + ((SRP.ref.organizacionDe(u) || {}).nombre || 'su institución');
    if (a === 'institucion') return ((SRP.ref.organizacionDe(u) || {}).nombre || 'Su institución') + ' (dirección)';
    return 'Toda la Ciudad (' + (u.perfil === 'DIRECTIVO' ? 'dirección' : 'administración') + ')';
  },

  /* ---------- PDF ---------- */

  async pdf(m) {
    if (!m) return;
    if (!window.jspdf) { SRP.util.anunciar('No se pudo cargar el generador de PDF.', 'alerta'); return; }
    const R = SRP.reportes, C = R.colores();
    const logo = await R.cargarLogo();
    const doc = new window.jspdf.jsPDF({ unit: 'mm', format: 'letter', compress: true });
    const F = await R.prepararPDF(doc, this.titulo(m));
    const ancho = doc.internal.pageSize.getWidth(), alto = doc.internal.pageSize.getHeight(), M = 20, util = ancho - 2 * M;
    const num = n => n == null ? '—' : Number(n).toLocaleString('es-MX');
    const cabo = SRP.permisos.de(SRP.sesion.usuario).alcance === 'propios';
    let y;
    const salto = (necesario) => { if (y + necesario > alto - 19) { doc.addPage(); y = 25; } };
    const titulo = (t) => {
      // Un título no se queda solo al pie de la página: va con el encabezado y el primer renglón de su tabla
      salto(28);
      doc.setFont(F, 'bold'); doc.setFontSize(9); doc.setTextColor(...C.guinda);
      doc.text(t.toUpperCase(), M, y);
      doc.setDrawColor(...C.dorado); doc.setLineWidth(0.2); doc.line(M, y + 1.5, ancho - M, y + 1.5);
      y += 3;
    };
    /* Tabla con los estilos del reporte de la jornada. `op.derecha`: columnas de cifras, alineadas a
       la derecha también en el encabezado y el total; `op.pie`: el renglón de total; `op.columnas`:
       estilos por columna (anchos, cursiva). */
    const tabla = (cab, filas, op) => {
      op = op || {};
      const der = op.derecha || [];
      const celda = (v, k) => der.includes(k) ? { content: v, styles: { halign: 'right' } } : v;
      doc.autoTable({
        head: [cab.map(celda)], body: filas.map(f => f.map(celda)), foot: op.pie ? [op.pie.map(celda)] : undefined,
        startY: y, margin: { left: M, right: M, bottom: 22 }, showFoot: 'lastPage',
        styles: { font: F, fontSize: 8.5, cellPadding: 1.6, textColor: C.tinta },
        headStyles: { fillColor: C.guinda, textColor: 255, fontStyle: 'bold' },
        alternateRowStyles: { fillColor: C.fila },
        footStyles: { fillColor: C.total, textColor: C.tinta, fontStyle: 'bold' },
        columnStyles: op.columnas || {}
      });
      y = doc.lastAutoTable.finalY + 7;
    };
    // Un porcentaje que se redondea a cero con árboles no es cero: se dice «menos de 1 %»
    const pc = (pct, n) => (n > 0 && !pct ? 'menos de 1' : String(pct || 0)) + ' %';
    const nota = (t) => {
      doc.setFont(F, 'italic'); doc.setFontSize(8); doc.setTextColor(...C.gris);
      const l = doc.splitTextToSize(t, util); salto(l.length * 3.6 + 2); doc.text(l, M, y); y += l.length * 3.6 + 2;
      doc.setFont(F, 'normal');
    };

    // Membrete, como el reporte de la jornada
    if (logo) { const h = 9.3; doc.addImage(R.logoJPEG(logo), 'JPEG', M, 14, h * logo.naturalWidth / logo.naturalHeight, h); }
    doc.setDrawColor(...C.guinda); doc.setLineWidth(0.4); doc.line(M, 30, ancho - M, 30);
    doc.setFont(F, 'bold'); doc.setFontSize(14); doc.setTextColor(...C.guinda);
    doc.text(doc.splitTextToSize(this.titulo(m).toUpperCase(), util), ancho / 2, 40, { align: 'center' });
    doc.setFont(F, 'normal'); doc.setFontSize(10); doc.setTextColor(...C.gris);
    // El nombre del periodo cuando lo tiene (mes, año, todo) y, siempre, sus fechas
    const lineas = [['mes', 'anio', 'todo'].includes(m.periodo.tipo) ? m.periodo.etiqueta : '', this.textoPeriodo(m), this.alcance(),
      [m.filtros.compartida ? SRP.jornadas.fichaCompartida(m.filtros.compartida) : '', m.filtros.programa ? 'Programa: ' + SRP.ref.nombreCatalogo(m.filtros.programa) : '',
        m.filtros.cabo ? 'Registró: ' + SRP.ref.nombreUsuario(m.filtros.cabo) : ''].filter(Boolean).join(' · ')].filter(Boolean);
    lineas.forEach((t, i) => doc.text(t, ancho / 2, 47 + i * 5, { align: 'center' }));
    y = 47 + lineas.length * 5 + 5;

    const c = m.cifras, q = m.calidad;
    titulo('Resumen');
    tabla(['Indicador', 'Valor'], [
      [cabo && c.conOtros ? 'Árboles que registró (jornadas cerradas)' : 'Árboles plantados (jornadas cerradas)', num(c.arboles)],
      ['Jornadas cerradas', num(c.jornadas)],
      ['Jornadas en curso (no se cuentan hasta cerrarse)', num(c.enCurso)],
      [c.conOtros ? 'Avance contra lo previsto en sus jornadas, con todos los que registraron' : 'Avance contra lo previsto en las jornadas', c.avance == null ? 'Sin cantidad prevista' : c.avance + ' % (' + num(c.arbolesConMeta) + ' de ' + num(c.meta) + ')'],
      cabo ? null : ['Cabos que trabajaron', num(c.cabosActivos) + ' de ' + num(c.cabosAsignados)],
      ['Árboles por jornada', c.promedio == null ? '—' : String(c.promedio)],
      q.sustitutos ? ['Sustitutos plantados (incluidos arriba)', num(q.sustitutos) + ': ' + q.sustitutosMotivo.map(([t, n]) => t + ' ' + num(n)).join(', ')] : null,
      ['Especies distintas', num(c.especies) + (c.nativasPct == null ? '' : ' (' + c.nativasPct + ' % de los árboles son nativos o endémicos)')],
      ['Alcaldías y colonias', num(c.alcaldias) + (c.alcaldias === 1 ? ' alcaldía · ' : ' alcaldías · ') + num(c.colonias) + (c.colonias === 1 ? ' colonia' : ' colonias')],
      ['Con fotografía', num(q.conFoto) + (q.conFotoPct == null ? '' : ' (' + q.conFotoPct + ' %)')],
      ['Ubicados con GPS', num(q.gps) + (q.gpsPct == null ? '' : ' (' + q.gpsPct + ' %)') + (q.precisionMediana == null ? '' : ', precisión típica ±' + Math.round(q.precisionMediana) + ' m')]
    ].filter(Boolean), { columnas: { 0: { cellWidth: 95 } } });

    if (m.atender.length) {
      titulo('Qué atender');
      tabla(['Pendiente', 'Jornadas'], m.atender.map(a => [a.texto, String(a.n)]), { derecha: [1] });
    }
    const unidad = { dia: 'Día', semana: 'Semana (desde el lunes)', mes: 'Mes', anio: 'Año' }[m.serie.unidad];
    titulo('Árboles plantados ' + { dia: 'por día', semana: 'por semana', mes: 'por mes', anio: 'por año' }[m.serie.unidad]);
    tabla([unidad, 'Jornadas cerradas', 'Árboles'], m.serie.casillas.map(x => [x.etiqueta, num(x.jornadas), num(x.arboles)]), { derecha: [1, 2], pie: ['Total', num(c.jornadas), num(c.arboles)] });
    // Lo de las alcaldías, PAOT, SOBSE y empresas suma al total; aquí se dice quién lo plantó
    if (!cabo && !m.filtros.organizacion && m.porOrganizacion.length > 1) {
      titulo('Por institución');
      tabla(['Institución', 'Tipo', 'Árboles', '% del total', 'Jornadas'], SRP.supervision.conPct(m.porOrganizacion, c.arboles).map(x => [x.organizacion, x.tipo, num(x.arboles), pc(x.pct, x.arboles), num(x.jornadas)]),
        { derecha: [2, 3, 4], pie: ['Total', '', num(c.arboles), '100 %', ''] });
    }
    // «Quién registró»: las coordinaciones también registran, no sólo los cabos
    if (!cabo && !m.filtros.cabo) {
      const pl = (n, uno, varios) => n + ' ' + (n === 1 ? uno : varios);
      titulo('Por quién registró');
      tabla(['Quién registró', 'Jornadas', 'Árboles', 'De lo previsto', 'Última', 'Pendientes'], m.porCabo.map(x => [x.nombre, num(x.jornadas), num(x.arboles),
        x.avance == null ? '—' : x.avance + ' %', x.ultima ? SRP.util.formatearFecha(x.ultima) : '—',
        [x.abiertasViejas ? pl(x.abiertasViejas, 'abierta de antes', 'abiertas de antes') : '', x.sinRevisar ? x.sinRevisar + ' sin revisar' : '', 
          x.eliminados ? pl(x.eliminados, 'eliminado', 'eliminados') : '', x.editados ? pl(x.editados, 'editado', 'editados') : ''].filter(Boolean).join(', ') || '—']), { derecha: [1, 2, 3] });
    }
    if (m.filtros.alcaldia) {
      titulo('Por colonia');
      tabla(['Colonia', 'Árboles', '% del total', 'Jornadas'], SRP.supervision.conPct(m.porColonia, c.arboles).map(x => [x.colonia, num(x.arboles), pc(x.pct, x.arboles), num(x.jornadas)]), { derecha: [1, 2, 3] });
    } else {
      titulo('Por alcaldía');
      tabla(['Alcaldía', 'Árboles', '% del total', 'Jornadas', 'Colonias'], SRP.supervision.conPct(m.porAlcaldia, c.arboles).map(x => [x.clave, num(x.arboles), pc(x.pct, x.arboles), num(x.jornadas), num(x.colonias)]), { derecha: [1, 2, 3, 4] });
    }
    if (c.arbolesEnBosques) {
      titulo('Por bosque');
      tabla(['Bosque', 'Árboles', '% del total', 'Jornadas'], m.porBosque.map(x => [x.clave, num(x.arboles), SRP.indicadores.textoPct1(x.arboles, c.arboles), num(x.jornadas)]), { derecha: [1, 2, 3] });
      nota('Cada árbol cuenta en el bosque donde quedó plantado, no por la cuenta que lo registró.');
    }
    const k = m.calles;
    if (k.porCalle.length || k.lejos || k.bosque) {
      // Las calles, como en Supervisión: con un decimal, cada una redondeada por sí sola
      const K = SRP.calles, P1 = n => SRP.indicadores.textoPct1(n, c.arboles);
      titulo('Por red vial');
      tabla(['Red vial', 'Quién la atiende', 'Calles', 'Árboles', '% del total'], k.porRed.map(x => [K.TITULO[x.red], K.quienes(x.atiende), num(x.calles), num(x.arboles), P1(x.arboles)])
        .concat(k.lejos ? [['Sin calle cercana', '—', '—', num(k.lejos), P1(k.lejos)]] : [], k.bosque ? [['Dentro de un bosque urbano', '—', '—', num(k.bosque), P1(k.bosque)]] : [],
          k.porAsignar ? [['Calle por asignar', '—', '—', num(k.porAsignar), P1(k.porAsignar)]] : []), { derecha: [2, 3, 4] });
      const tramos = x => x.tramos.length ? x.tramos.slice(0, 3).join('; ') + (x.tramos.length > 3 ? '; y ' + (x.tramos.length - 3) + ' más' : '') : '—';
      k.porRed.forEach(r => {
        const todas = k.porCalle.filter(x => x.red === r.red);
        const LIM = 15, resto = todas.slice(LIM), nResto = resto.reduce((s, x) => s + x.arboles, 0);
        titulo(K.TITULO[r.red] + ' · ' + K.quienes(r.atiende));
        tabla(['Calle', 'Entre calles', m.filtros.alcaldia ? 'Colonia' : 'Alcaldía', 'Árboles', '% del total', 'Jornadas'],
          todas.slice(0, LIM).map(x => [x.calle, tramos(x), m.filtros.alcaldia ? K.colonias(x.colonias) : x.alcaldia, num(x.arboles), P1(x.arboles), num(x.jornadas)])
            .concat(resto.length ? [['Otras ' + num(resto.length) + ' calles', '', '', num(nResto), P1(nResto), '']] : []),
          { derecha: [3, 4, 5], columnas: { 0: { cellWidth: 40 }, 1: { cellWidth: 56 } } });
      });
      nota(K.nota(k.versiones) + ' En el PDF van las 15 calles con más árboles de cada red; la lista completa, en la tabla para Excel.');
    }
    if (m.prioridad && m.prioridad.total) {
      const p = m.prioridad, P = SRP.indicadores.pct;
      titulo('Por prioridad de la colonia');
      tabla(['Prioridad de reforestación', 'Árboles', '% del total'], p.niveles.map(x => [x.texto, num(x.n), pc(P(x.n, p.total), x.n)])
        .concat(p.sin ? [['Sin dato en la capa', num(p.sin), pc(P(p.sin, p.total), p.sin)]] : []), { derecha: [1, 2], pie: ['Total', num(p.total), '100 %'] });
    }
    titulo('Por especie');
    tabla(['Especie', 'Nombre científico', 'Distribución', 'Árboles', '% del total'], SRP.supervision.conPct(m.porEspecie, c.arboles).map(x => [x.comun, x.cientifico, x.distribucion || '—', num(x.arboles), pc(x.pct, x.arboles)]),
      { derecha: [3, 4], pie: ['Total', '', '', num(c.arboles), '100 %'], columnas: { 1: { fontStyle: 'italic' } } });
    titulo('Por programa');
    tabla(['Programa', 'Árboles', '% del total', 'Jornadas'], SRP.supervision.conPct(m.porPrograma, c.arboles).map(x => [x.clave, num(x.arboles), pc(x.pct, x.arboles), num(x.jornadas)]), { derecha: [1, 2, 3] });
    if (m.solicitudes.jornadas) {
      const pe = m.solicitudes, P = SRP.indicadores.pct;
      titulo('Solicitudes');
      tabla(['Quién lo solicitó', 'Jornadas', 'Árboles', '% del total'], pe.solicitantes.map(x => [x.solicitante, num(x.jornadas), num(x.arboles), pc(P(x.arboles, c.arboles), x.arboles)]),
        { derecha: [1, 2, 3], pie: ['Total a solicitud de otra instancia', num(pe.jornadas), num(pe.arboles), pc(P(pe.arboles, c.arboles), pe.arboles)] });
    }
    titulo('Jornadas cerradas del periodo');
    const conPri = SRP.prioritarias.hay();
    tabla(['Fecha', 'Jornada', cabo ? 'Lugar' : 'Quién registró'].concat(conPri ? ['Prioridad'] : [], ['Árboles', 'Reporte']), m.jornadas.map(j => [SRP.util.formatearFecha(j.fecha), j.nombre + (j.solicitante ? ' (solicita ' + j.solicitante + ')' : ''), cabo ? j.lugar : j.cabo]
      .concat(conPri ? [j.prioridad] : [], [num(j.arboles) + (j.meta ? ' de ' + num(j.meta) : ''), j.reporte ? 'Generado' : 'Pendiente'])),
      // «17 de 17» en un renglón: la columna de árboles mide lo que su cifra más larga
      { derecha: [conPri ? 4 : 3], columnas: { [conPri ? 4 : 3]: { cellWidth: 20 }, [conPri ? 5 : 4]: { cellWidth: 19 } } });
    titulo('Trazabilidad');
    if (m.trazabilidad.eliminados || m.trazabilidad.editados) tabla(['Movimiento en el periodo', 'Árboles'], [['Eliminados', num(m.trazabilidad.eliminados)], ['Ediciones', num(m.trazabilidad.editados)]], { derecha: [1] });
    else nota('Sin árboles eliminados ni editados en el periodo.');

    // Las notas del final, juntas: si no caben en lo que queda de la página, pasan todas a la siguiente
    salto(30);
    nota('Cuentan sólo las jornadas cerradas: una jornada abierta todavía puede cambiar. La semana va de lunes a domingo. Los árboles eliminados y editados se cuentan aparte, como constancia, y no cambian la cifra de árboles.');
    nota('Cifra de ejemplares registrados en el sistema. No equivale necesariamente al total plantado. Reúne lo capturado en este equipo.');
    if (SRP.CONFIG.ES_FICTICIO) { doc.setTextColor(...C.ficticio); doc.setFontSize(8); salto(6); doc.text('Documento de prueba con datos ficticios. Sin validez oficial.', M, y); y += 5; }
    doc.setFontSize(8); doc.setTextColor(...C.gris); salto(5);
    doc.text('Generado por ' + SRP.util.nombreCompleto(SRP.sesion.usuario) + ' (' + SRP.permisos.de(SRP.sesion.usuario).etiqueta + ').', M, y);

    const paginas = doc.getNumberOfPages();
    // El pie de cada página repite el periodo: una hoja suelta dice de cuándo es
    const sello = 'SEDEMA, Sistema de Registro de Plantaciones. Generado el ' + SRP.util.formatearFechaHora(new Date().toISOString()), periodoPie = this.textoPeriodo(m, true);
    for (let p = 1; p <= paginas; p++) {
      doc.setPage(p);
      doc.setDrawColor(...C.dorado); doc.setLineWidth(0.4); doc.line(M, alto - 16, ancho - M, alto - 16);
      doc.setFontSize(8); doc.setTextColor(...C.gris);
      doc.text(sello, M, alto - 11);
      doc.text(periodoPie, M, alto - 6);
      doc.text('Página ' + p + ' de ' + paginas, ancho / 2, alto - 6, { align: 'center' });
    }
    const nombre = this.nombreArchivo(m, 'Informe', 'pdf');
    this.ultimo = { nombre, paginas };
    const r = await R.entregarArchivo(doc.output('blob'), nombre, this.titulo(m));
    const letra = doc.letraIncompleta ? ' ' + R.AVISO_LETRA : '';
    if (r !== 'cancelado') SRP.util.anunciar((r === 'descarga' ? 'Informe generado y descargado: ' + nombre + '.' : 'Informe generado y compartido.') + letra, letra ? 'aviso' : 'exito');
  },

  /* ---------- CSV ---------- */

  /* Un renglón por árbol de las jornadas cerradas del periodo, con los filtros puestos: lo que
     cuenta el informe, para abrirlo en Excel. Separado por comas, con BOM para que Excel lea los
     acentos, y cada campo entre comillas. Un texto que empieza como fórmula («=», «+», «-», «@»,
     tabulador o retorno) lleva un apóstrofo delante: Excel lo muestra como texto y no lo calcula.
     Las cifras —la longitud es negativa— quedan como están. */
  COLUMNAS: [['folio', 'Folio'], ['fecha', 'Fecha de plantación'], ['jornada', 'Jornada'], ['compartida', 'Jornada compartida'], ['organizacion', 'Institución que ejecuta'], ['cabo', 'Quién registró'], ['programa', 'Programa'], ['especie', 'Especie'],
    ['cientifico', 'Nombre científico'], ['distribucion', 'Distribución'], ['sitio', 'Sitio de plantación'], ['alcaldia', 'Alcaldía'], ['colonia', 'Colonia'],
    ['bosque', 'Bosque urbano'], ['calle', 'Calle'], ['entreCalles', 'Entre calles'], ['redVial', 'Red vial'], ['atiende', 'Quién atiende la calle'], ['uga', 'Celda UGA'],
    ['lat', 'Latitud'], ['lng', 'Longitud'], ['origen', 'Origen del punto'], ['precision', 'Precisión GPS (m)'], ['foto', 'Con fotografía'], ['reporte', 'Reporte de la jornada'], ['sustituto', 'Sustituto'], ['motivo', 'Motivo de la sustitución'],
    ['solicitante', 'Quién lo solicita'], ['solicitudDescripcion', 'Descripción de la solicitud']],

  texto(m) {
    const campo = v => {
      let t = String(v == null ? '' : v);
      if (/^[=+\-@\t\r]/.test(t) && !/^-?\d+(\.\d+)?$/.test(t)) t = "'" + t;
      return '"' + t.replace(/"/g, '""') + '"';
    };
    return '﻿' + [this.COLUMNAS.map(c => campo(c[1])).join(',')].concat(m.detalle.map(d => this.COLUMNAS.map(c => campo(d[c[0]])).join(','))).join('\r\n') + '\r\n';
  },

  async csv(m) {
    if (!m) return;
    const nombre = this.nombreArchivo(m, 'Arboles', 'csv');
    const r = await SRP.reportes.entregarArchivo(new Blob([this.texto(m)], { type: 'text/csv;charset=utf-8' }), nombre, 'Árboles del periodo');
    if (r !== 'cancelado') SRP.util.anunciar((m.detalle.length === 1 ? '1 árbol' : m.detalle.length + ' árboles') + ' en ' + nombre + '.', 'exito');
  }
};

// Si algo falla al armar un informe, se dice qué no se pudo hacer
SRP.util.proteger(SRP.informes, { pdf: 'generar el informe', csv: 'descargar la tabla' });
