/* RECEPCIÓN: el servidor recibe jornadas y árboles como los manda el teléfono. Los vuelve a ubicar, pone
   autor, institución y programa, asigna el folio por celda sin repetirlo nunca, y rechaza con los mensajes
   de los formularios de la aplicación. Recibe también ediciones, eliminaciones, restauraciones,
   sustituciones y cambios de jornada, sin escribir sobre una versión vieja. Reenviar no duplica nada.
   Crea sus cuentas, programas, jornadas y árboles, y al terminar los quita. */
import { test, before, after } from 'node:test';
import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import { conectar, limpiar } from './apoyo.js';
import { leerConfig, crearGrupo, crearApp, derivar, MONTAJE } from '../dist/independiente.js';

const CORRIDA = Date.now();
const CLAVE = 'Recepcion de prueba 2026';
const uuid = () => crypto.randomUUID();
const cuenta = (nombre, perfil, organizacion_id) => ({ id: uuid(), nombre, perfil, organizacion_id, correo: nombre.toLowerCase() + '.recepcion.prueba.' + CORRIDA + '@ejemplo.local' });
const INST = 'o-prueba-rec-' + CORRIDA;
const COORD = cuenta('coordinador', 'COORDINADOR', 'o-sedema');
const CABO = cuenta('cabo', 'CABO', 'o-sedema');
const CABO2 = cuenta('otrocabo', 'CABO', 'o-sedema');
const CABO3 = cuenta('cabotres', 'CABO', 'o-sedema');
const EXTERNO = cuenta('externo', 'CABO', INST);
const DIRECTIVO = cuenta('directivo', 'DIRECTIVO', 'o-sedema');
const CUENTAS = [COORD, CABO, CABO2, CABO3, EXTERNO, DIRECTIVO];
const PROG = 'p-prueba-rec-' + CORRIDA, PROG2 = 'p-prueba-rec-2-' + CORRIDA, PROG_EMP = 'p-prueba-rec-emp-' + CORRIDA, SOLICITUD = 'p-solicitud';
const SOLICITANTE = 's-prueba-rec-' + CORRIDA;
const VEHICULO = { id: 'v-prueba-rec-' + CORRIDA, placa: 'PR ' + String(CORRIDA).slice(-6) };
const PUNTO = { lat: 19.432600, lng: -99.133200 };
const MESES = ['ENE', 'FEB', 'MAR', 'ABR', 'MAY', 'JUN', 'JUL', 'AGO', 'SEP', 'OCT', 'NOV', 'DIC'];

// Hoy y otros días en la Ciudad de México, como los ve el servidor
const diaDe = (fecha) => new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Mexico_City' }).format(fecha);
const HOY = diaDe(new Date());
const dias = (n) => diaDe(new Date(Date.now() + n * 86_400_000));
const fechaCorta = (iso) => { const [a, m, d] = iso.split('-'); return d + '-' + MESES[Number(m) - 1] + '-' + a; };

let admin, grupo, servidor, base, ESPECIE, creoSolicitud = false, creoReforParaLimpiar = null;
const config = leerConfig({ SRP_COOKIE_SEGURA: 'no' });

before(async () => {
  admin = await conectar();
  await admin.query('GRANT srp_api TO CURRENT_USER WITH INHERIT FALSE, SET TRUE');
  ESPECIE = (await admin.query('SELECT id FROM srp.especies WHERE activo ORDER BY id LIMIT 1')).rows[0].id;
  await admin.query('BEGIN');
  await admin.query('SET CONSTRAINTS ALL DEFERRED');
  await admin.query(`INSERT INTO srp.instituciones VALUES ('o-sedema', 'SEDEMA', 'Secretaría del Medio Ambiente', true, NULL, now(), NULL, NULL, 'Gobierno de la CDMX') ON CONFLICT DO NOTHING`);
  await admin.query(`INSERT INTO srp.instituciones VALUES ($1, $2, $3, true, NULL, now(), NULL, NULL, 'Empresa privada')`, [INST, 'PRUEBA_REC_' + CORRIDA, 'Empresa de prueba de recepción ' + CORRIDA]);
  await admin.query(`INSERT INTO srp.areas VALUES ('a-sia', 'SIA', 'Sistema de Información Ambiental', true, NULL, now(), NULL, NULL) ON CONFLICT DO NOTHING`);
  await admin.query(`INSERT INTO srp.programas VALUES ($1, $2, $3, true, NULL, now(), NULL, NULL, '{}')`, [PROG, 'PRUEBA_REC_' + CORRIDA, 'Programa de prueba de recepción ' + CORRIDA]);
  await admin.query(`INSERT INTO srp.programas VALUES ($1, $2, $3, true, NULL, now(), NULL, NULL, '{}')`, [PROG2, 'PRUEBA_REC_2_' + CORRIDA, 'Otro programa de prueba ' + CORRIDA]);
  await admin.query(`INSERT INTO srp.programas VALUES ($1, $2, $3, true, NULL, now(), NULL, NULL, '{Empresa privada}')`, [PROG_EMP, 'PRUEBA_REC_EMP_' + CORRIDA, 'Programa de empresas de prueba ' + CORRIDA]);
  creoSolicitud = (await admin.query(`INSERT INTO srp.programas VALUES ($1, 'SOLICITUD_ESPECIAL', 'Solicitud especial', true, NULL, now(), NULL, NULL, '{}') ON CONFLICT DO NOTHING`, [SOLICITUD])).rowCount === 1;
  await admin.query(`INSERT INTO srp.solicitantes VALUES ($1, $2, $3, true, NULL, now(), NULL, NULL, 'Vecinos')`, [SOLICITANTE, 'PRUEBA_REC_' + CORRIDA, 'Vecinos de prueba ' + CORRIDA]);
  await admin.query(`INSERT INTO srp.vehiculos VALUES ($1, $2, $3, true, NULL, now(), NULL, NULL, 'Modelo de prueba', 'Pipa')`, [VEHICULO.id, VEHICULO.placa.replace(' ', ''), VEHICULO.placa]);
  const derivada = await derivar(CLAVE);
  for (const u of CUENTAS) {
    await admin.query(`INSERT INTO srp.usuarios VALUES ($1, $2, $3, $4, $5, $6, $7, true, now(), $1, NULL, NULL)`,
      [u.id, u.correo, 'Prueba ' + u.nombre, u.organizacion_id, u.organizacion_id === 'o-sedema' ? 'a-sia' : null, u.perfil, u.perfil]);
    await admin.query(`INSERT INTO srp.credenciales VALUES ($1, $2, false, NULL, 0, NULL, now(), $1)`, [u.id, derivada]);
  }
  await admin.query('COMMIT');
  grupo = crearGrupo({ rol: 'srp_api' });
  servidor = crearApp({ pool: grupo, config, proxy: 0 }).listen(0);
  await new Promise((r) => servidor.once('listening', r));
  base = 'http://127.0.0.1:' + servidor.address().port + MONTAJE;
});

after(async () => {
  servidor && servidor.close();
  grupo && await grupo.end();
  const ids = CUENTAS.map((u) => u.id);
  await limpiar(admin, async () => {
    const jornadas = (await admin.query('SELECT id FROM srp.jornadas WHERE cabo_id = ANY($1::uuid[])', [ids])).rows.map((r) => r.id);
    const arboles = (await admin.query('SELECT id FROM srp.plantaciones WHERE jornada_id = ANY($1::uuid[])', [jornadas])).rows.map((r) => r.id);
    await admin.query('ALTER TABLE srp.folios DISABLE TRIGGER folios_inmutables');
    await admin.query('DELETE FROM srp.folios WHERE plantacion_id = ANY($1::uuid[])', [arboles]);
    await admin.query('ALTER TABLE srp.folios ENABLE TRIGGER folios_inmutables');
    await admin.query('DELETE FROM srp.plantaciones WHERE id = ANY($1::uuid[])', [arboles]);
    await admin.query('DELETE FROM srp.jornadas WHERE id = ANY($1::uuid[])', [jornadas]);
    for (const t of ['bitacora', 'bitacora_acceso']) await admin.query(`ALTER TABLE srp.${t} DISABLE TRIGGER bitacora_inmutable`);
    await admin.query('DELETE FROM srp.bitacora WHERE usuario_id = ANY($1::uuid[])', [ids]);
    await admin.query('DELETE FROM srp.bitacora_acceso WHERE usuario_id = ANY($1::uuid[])', [ids]);
    for (const t of ['bitacora', 'bitacora_acceso']) await admin.query(`ALTER TABLE srp.${t} ENABLE TRIGGER bitacora_inmutable`);
    await admin.query('DELETE FROM srp.usuarios WHERE id = ANY($1::uuid[])', [ids]);
    await admin.query('DELETE FROM srp.programas WHERE id = ANY($1)', [[PROG, PROG2, PROG_EMP, ...(creoSolicitud ? [SOLICITUD] : []), ...(creoReforParaLimpiar ? [creoReforParaLimpiar] : [])]]);
    await admin.query('DELETE FROM srp.solicitantes WHERE id = $1', [SOLICITANTE]);
    await admin.query('DELETE FROM srp.vehiculos WHERE id = $1', [VEHICULO.id]);
    await admin.query('DELETE FROM srp.instituciones WHERE id = $1', [INST]);
  });
});

// Un teléfono con su sesión, que manda operaciones
async function telefono(u) {
  const r = await fetch(base + '/acceso/entrar', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ correo: u.correo, contrasena: CLAVE }) });
  assert.equal(r.status, 200);
  const cookie = (r.headers.get('set-cookie') || '').split(';')[0];
  const enviar = async (operaciones) => {
    const x = await fetch(base + '/envios', { method: 'POST', headers: { cookie, 'content-type': 'application/json' }, body: JSON.stringify({ operaciones }) });
    return { estado: x.status, datos: await x.json() };
  };
  const una = async (tipo, datos) => (await enviar([{ tipo, datos }])).datos.resultados[0];
  const pedir = async (ruta) => { const x = await fetch(base + ruta, { headers: { cookie } }); return { estado: x.status, datos: await x.json() }; };
  return { enviar, una, pedir };
}

// Como los arma el teléfono, con lo que el servidor no debe creerle
const jornada = (extra = {}) => ({ id: uuid(), nombre: 'Jornada de prueba de recepción', ubicacion: 'Parque de prueba', programa_id: PROG, ...PUNTO,
  punto_origen: 'gps', gps_precision_m: 4.6, fecha: HOY, comentarios: '', arboles_previstos: 10, fecha_inicio: new Date().toISOString(),
  alcaldia: 'Inventada', cabo_id: uuid(), organizacion_id: 'o-otra', estatus: 'cerrada', ...extra });
const arbol = (jornadaId, extra = {}) => ({ id: uuid(), jornada_id: jornadaId, ...PUNTO, punto_origen: 'gps', gps_precision_m: 5, especie_id: ESPECIE, especie_otra: '',
  fecha_plantacion: HOY, comentarios: 'Árbol de prueba', fecha_registro: new Date().toISOString(),
  programa_id: 'p-otro', folio: 'XXX-000-00001', uga: 'ZZZ-999', alcaldia: 'Inventada', cabo_id: uuid(), estatus: 'eliminado', ...extra });

// Capturado claramente después de lo último que hizo el servidor: la misma hora, al milisegundo, cuenta como «antes»
const despuesDeAhora = () => ({ fecha_registro: new Date(Date.now() + 2000).toISOString() });

const ubicado = async () => (await admin.query('SELECT * FROM srp.derivar($1, $2)', [PUNTO.lat, PUNTO.lng])).rows[0];
const consecutivo = (folio) => Number(folio.slice(-5));
let J1, A1, A2;

test('una jornada y sus árboles llegan en un solo envío: el servidor los ubica, pone autor, institución y programa, y da folio', async () => {
  const t = await telefono(CABO);
  J1 = jornada();
  A1 = arbol(J1.id);
  A2 = arbol(J1.id);
  const r = await t.enviar([{ tipo: 'jornada.crear', datos: J1 }, { tipo: 'registro.crear', datos: A1 }, { tipo: 'registro.crear', datos: A2 }]);
  assert.equal(r.estado, 200);
  assert.deepEqual(r.datos.resultados.map((x) => [x.id, x.estado]), [[J1.id, 'recibido'], [A1.id, 'recibido'], [A2.id, 'recibido']]);
  const [j, a1, a2] = r.datos.resultados.map((x) => x.fila);
  const u = await ubicado();
  assert.deepEqual([j.cabo_id, j.encargado_id, j.organizacion_id, j.estatus, j.alcaldia, j.colonia, j.relevos, j.fecha],
    [CABO.id, CABO.id, 'o-sedema', 'abierta', u.alcaldia, u.colonia, [], HOY]);
  for (const a of [a1, a2]) {
    assert.deepEqual([a.cabo_id, a.estatus, a.programa_id, a.alcaldia, a.uga, a.capa_version, a.especie_id], [CABO.id, 'activo', PROG, u.alcaldia, u.uga, u.capa_version, ESPECIE]);
    assert.match(a.folio, new RegExp('^' + u.uga + '-\\d{5}$'), 'el folio es de la celda del punto');
    assert.ok(!('foto_base64' in a));
  }
  assert.equal(consecutivo(a2.folio), consecutivo(a1.folio) + 1, 'el consecutivo de la celda sólo avanza');
  // Lo que se congela con el folio, y la bitácora como la anota la aplicación
  const f = (await admin.query('SELECT folio, folio_uga, folio_capa_version, folio_lat::float8 AS lat, folio_lng::float8 AS lng FROM srp.folios WHERE plantacion_id = $1', [A1.id])).rows[0];
  assert.deepEqual(f, { folio: a1.folio, folio_uga: u.uga, folio_capa_version: u.capa_version, lat: PUNTO.lat, lng: PUNTO.lng });
  const bit = (await admin.query('SELECT entidad_id, accion, detalle FROM srp.bitacora WHERE entidad_id = ANY($1) ORDER BY entidad_id, accion', [[J1.id, A1.id]])).rows;
  assert.deepEqual(bit.filter((b) => b.entidad_id === J1.id).map((b) => [b.accion, b.detalle]), [['CREADO', 'Jornada «Jornada de prueba de recepción» del ' + fechaCorta(HOY)]]);
  assert.deepEqual(bit.filter((b) => b.entidad_id === A1.id).map((b) => [b.accion, b.detalle]), [['CREADO', ''], ['FOLIO_ASIGNADO', 'Folio ' + a1.folio]]);
});

test('reenviar lo ya recibido no duplica nada: la respuesta es la misma, con el mismo folio', async () => {
  const t = await telefono(CABO);
  const antes = (await admin.query('SELECT ultimo FROM srp.folio_secuencias WHERE celda = $1', [(await ubicado()).uga])).rows[0].ultimo;
  const r = await t.enviar([{ tipo: 'jornada.crear', datos: J1 }, { tipo: 'registro.crear', datos: A1 }, { tipo: 'registro.crear', datos: A2 }]);
  assert.ok(r.datos.resultados.every((x) => x.estado === 'recibido' && x.repetido));
  const folios = (await admin.query('SELECT id, folio FROM srp.plantaciones WHERE jornada_id = $1 ORDER BY folio', [J1.id])).rows;
  assert.equal(folios.length, 2);
  assert.deepEqual(r.datos.resultados.slice(1).map((x) => x.fila.folio).sort(), folios.map((x) => x.folio));
  assert.equal((await admin.query('SELECT ultimo FROM srp.folio_secuencias WHERE celda = $1', [(await ubicado()).uga])).rows[0].ultimo, antes, 'la secuencia no avanzó');
  // El mismo id con otro autor no se toma como suyo
  assert.equal((await (await telefono(CABO2)).una('registro.crear', A1)).codigo, 'YA_EXISTE');
});

test('el folio de una celda no se repite, aun con envíos al mismo tiempo', async () => {
  const t = await telefono(CABO);
  const r = await Promise.all(Array.from({ length: 12 }, () => t.una('registro.crear', arbol(J1.id))));
  const folios = r.map((x) => x.fila.folio);
  assert.equal(new Set(folios).size, 12, 'doce folios distintos');
  const numeros = folios.map(consecutivo).sort((a, b) => a - b);
  assert.equal(numeros[11] - numeros[0], 11, 'sin huecos cuando nada falla');
});

test('la jornada se rechaza con los mensajes del formulario de la aplicación', async () => {
  const t = await telefono(CABO);
  const mala = await t.una('jornada.crear', jornada({ nombre: '  ', lat: undefined, programa_id: '', arboles_previstos: 0, fecha: dias(2) }));
  assert.deepEqual([mala.estado, mala.codigo, mala.errores], ['rechazado', 'DATOS_INVALIDOS', [
    ['nombre', 'Escriba el nombre de la jornada: el parque, la calle o el sitio.'],
    ['lat', 'Ubique la jornada: use «Detectar ubicación de la jornada» o capture las coordenadas a mano.'],
    ['programa_id', 'Elija el programa de la jornada.'],
    ['arboles_previstos', 'Escriba cuántos árboles se van a plantar: un número entero mayor que cero.'],
    ['fecha', 'La fecha no puede ser posterior a hoy.'],
  ]]);
  assert.deepEqual((await t.una('jornada.crear', jornada({ lat: 25.0, lng: -100.0 }))).errores, [['lat', 'El punto está fuera de la Ciudad de México. Revise las coordenadas.']]);
  // Nada antes del 01-OCT-2024, cuando empezó el programa: tampoco el año tecleado con dos cifras. Una fecha imposible no truena
  const NO_ANTES = 'La fecha no puede ser anterior al 01-OCT-2024, cuando empezó el programa.';
  for (const fecha of ['0026-10-19', '1900-01-01', '2024-09-30']) assert.deepEqual((await t.una('jornada.crear', jornada({ fecha }))).errores, [['fecha', NO_ANTES]], fecha);
  assert.equal((await t.una('jornada.crear', jornada({ fecha: '2024-10-01' }))).estado, 'recibido', 'el día en que empezó, sí');
  for (const fecha of ['2026-13-45', '2026-00-00']) assert.deepEqual((await t.una('jornada.crear', jornada({ fecha }))).errores, [['fecha', 'Indique la fecha de la jornada.']], fecha);
  // Una empresa sólo usa los programas marcados para su tipo de institución
  const ext = await telefono(EXTERNO);
  assert.deepEqual((await ext.una('jornada.crear', jornada())).errores, [['programa_id', 'Ese programa no está disponible para su institución.']]);
  const suya = await ext.una('jornada.crear', jornada({ programa_id: PROG_EMP }));
  assert.deepEqual([suya.estado, suya.fila.organizacion_id], ['recibido', INST]);
  // Solicitud especial: quién lo solicita y de qué se trata; con otro programa, los tres van vacíos
  assert.deepEqual((await t.una('jornada.crear', jornada({ programa_id: SOLICITUD }))).errores, [['solicitante_id', 'Elija quién lo solicita.']]);
  assert.deepEqual((await t.una('jornada.crear', jornada({ programa_id: SOLICITUD, solicitante_id: SOLICITANTE }))).errores, [['solicitud_descripcion', 'Escriba de qué se trata la solicitud.']]);
  const otra = await t.una('jornada.crear', jornada({ programa_id: SOLICITUD, solicitante_id: null, solicitante_otro: ' Vecinos de la colonia ', solicitud_descripcion: 'Compensación' }));
  assert.deepEqual([otra.estado, otra.fila.solicitante_id, otra.fila.solicitante_otro, otra.fila.solicitud_descripcion], ['recibido', null, 'Vecinos de la colonia', 'Compensación']);
  const sin = await t.una('jornada.crear', jornada({ solicitante_id: SOLICITANTE, solicitante_otro: 'x', solicitud_descripcion: 'y' }));
  assert.deepEqual([sin.fila.solicitante_id, sin.fila.solicitante_otro, sin.fila.solicitud_descripcion], [null, '', '']);
});

test('el árbol se rechaza con los mensajes del formulario: fecha entre el inicio de la jornada y hoy, especie y ubicación', async () => {
  const t = await telefono(CABO);
  const J = jornada({ fecha: dias(-3) });
  assert.equal((await t.una('jornada.crear', J)).estado, 'recibido');
  const errores = async (extra) => (await t.una('registro.crear', arbol(J.id, extra))).errores;
  assert.deepEqual(await errores({ fecha_plantacion: dias(-4) }), [['fecha_plantacion', 'La fecha de plantación no puede ser anterior al inicio de la jornada (' + fechaCorta(dias(-3)) + ').']]);
  assert.deepEqual(await errores({ fecha_plantacion: dias(1) }), [['fecha_plantacion', 'La fecha de plantación no puede ser posterior a hoy.']]);
  assert.deepEqual(await errores({ fecha_plantacion: '2026-02-30' }), [['fecha_plantacion', 'Indique la fecha de plantación.']]);
  assert.deepEqual(await errores({ fecha_plantacion: '2026-13-45' }), [['fecha_plantacion', 'Indique la fecha de plantación.']], 'una fecha imposible no truena');
  assert.deepEqual(await errores({ especie_id: null, especie_otra: ' ' }), [['especie_id', 'Elija una especie de la lista o la opción «Otra especie».']]);
  assert.deepEqual(await errores({ especie_id: 'ESP-9999' }), [['especie_id', 'Elija una especie de la lista o la opción «Otra especie».']]);
  assert.deepEqual(await errores({ lat: null }), [['lat', 'Falta la ubicación: use el botón de ubicación, toque el mapa o capture coordenadas.']]);
  assert.deepEqual(await errores({ lat: 25.0, lng: -100.0 }), [['lat', 'El punto está fuera de la Ciudad de México. Revise las coordenadas.']]);
  const escrita = await t.una('registro.crear', arbol(J.id, { especie_id: null, especie_otra: '  Ahuehuete raro ', fecha_plantacion: dias(-1) }));
  assert.deepEqual([escrita.estado, escrita.fila.especie_id, escrita.fila.especie_otra, escrita.fila.fecha_plantacion], ['recibido', null, 'Ahuehuete raro', dias(-1)]);
});

test('un valor del catálogo que se desactivó se nombra en el rechazo: especie, programa, solicitante y vehículo', async () => {
  const ESP_OFF = 'ESP-8' + String(CORRIDA).slice(-3);
  await admin.query(`INSERT INTO srp.especies SELECT (jsonb_populate_record(NULL::srp.especies, to_jsonb(e) || jsonb_build_object('id', $1::text, 'clave', $1::text, 'nombre', $2::text, 'nombre_cientifico', $2::text || ' sp.', 'activo', false))).*
    FROM srp.especies e WHERE id = $3`, [ESP_OFF, 'Especie retirada ' + CORRIDA, ESPECIE]);
  try {
    const t = await telefono(CABO);
    const J = jornada({ fecha: dias(-1) });
    assert.equal((await t.una('jornada.crear', J)).estado, 'recibido');
    assert.deepEqual((await t.una('registro.crear', arbol(J.id, { especie_id: ESP_OFF }))).errores,
      [['especie_id', 'La especie «Especie retirada ' + CORRIDA + '» se desactivó en el catálogo: elija otra de la lista o la opción «Otra especie».']]);
    const { J: C } = await conArbol(t);
    let version = (await admin.query("SELECT to_jsonb(j) ->> 'fecha_inicio' AS v FROM srp.jornadas j WHERE id = $1", [C.id])).rows[0].v;
    version = (await t.una('jornada.cerrar', { id: C.id, version })).version;
    await admin.query('UPDATE srp.programas SET activo = false WHERE id = $1', [PROG2]);
    await admin.query('UPDATE srp.solicitantes SET activo = false WHERE id = $1', [SOLICITANTE]);
    await admin.query('UPDATE srp.vehiculos SET activo = false WHERE id = $1', [VEHICULO.id]);
    assert.deepEqual((await t.una('jornada.crear', jornada({ programa_id: PROG2 }))).errores,
      [['programa_id', 'El programa «Otro programa de prueba ' + CORRIDA + '» se desactivó en el catálogo: elija otro.']]);
    assert.deepEqual((await t.una('jornada.crear', jornada({ programa_id: SOLICITUD, solicitante_id: SOLICITANTE, solicitud_descripcion: 'Compensación' }))).errores,
      [['solicitante_id', '«Vecinos de prueba ' + CORRIDA + '» se desactivó en el catálogo de solicitantes: elija otro.']]);
    assert.deepEqual((await t.una('jornada.cierre', { id: C.id, version, vehiculo_id: VEHICULO.id })).errores,
      [['vehiculo_id', 'El vehículo «' + VEHICULO.placa + '» se desactivó en el catálogo: elija otro.']]);
    // Lo que no existe sigue diciendo que se elija de la lista
    assert.deepEqual((await t.una('registro.crear', arbol(J.id, { especie_id: 'ESP-9999' }))).errores, [['especie_id', 'Elija una especie de la lista o la opción «Otra especie».']]);
  } finally {
    await admin.query('UPDATE srp.programas SET activo = true WHERE id = $1', [PROG2]);
    await admin.query('UPDATE srp.solicitantes SET activo = true WHERE id = $1', [SOLICITANTE]);
    await admin.query('UPDATE srp.vehiculos SET activo = true WHERE id = $1', [VEHICULO.id]);
    await admin.query('DELETE FROM srp.especies WHERE id = $1', [ESP_OFF]);
  }
});

test('sólo quien tiene la jornada a su cargo registra en ella, y sólo quien registra inicia jornadas', async () => {
  const otro = await telefono(CABO2);
  const ajeno = arbol(J1.id);
  assert.deepEqual(await otro.una('registro.crear', ajeno), { id: ajeno.id, estado: 'rechazado', codigo: 'SIN_PERMISO', mensaje: 'No tiene permiso para registrar en esta jornada.' });
  const J = jornada();
  assert.deepEqual(await (await telefono(DIRECTIVO)).una('jornada.crear', J), { id: J.id, estado: 'rechazado', codigo: 'SIN_PERMISO', mensaje: 'No tiene permiso para iniciar jornadas.' });
  // Un árbol cuya jornada todavía no llega se recibirá después de ella
  assert.equal((await otro.una('registro.crear', arbol(uuid()))).codigo, 'JORNADA_PENDIENTE');
});

test('una operación rechazada no detiene a las demás del envío', async () => {
  const t = await telefono(CABO);
  const bueno = arbol(J1.id), malo = arbol(J1.id, { especie_id: null, especie_otra: '' });
  const r = await t.enviar([{ tipo: 'registro.crear', datos: malo }, { tipo: 'operacion.inventada', datos: { id: uuid() } }, { tipo: 'registro.crear', datos: bueno }]);
  assert.deepEqual(r.datos.resultados.map((x) => [x.estado, x.codigo ?? null]), [['rechazado', 'DATOS_INVALIDOS'], ['rechazado', 'OPERACION_DESCONOCIDA'], ['recibido', null]]);
  assert.equal(r.datos.resultados[1].mensaje, 'El servidor no reconoce la operación «operacion.inventada».');
});

test('el envío se revisa antes de procesarse: con sesión, con operaciones y no más de cien', async () => {
  const t = await telefono(CABO);
  assert.deepEqual([(await t.enviar([])).estado, (await t.enviar([])).datos.codigo], [400, 'SIN_OPERACIONES']);
  const muchas = Array.from({ length: 101 }, () => ({ tipo: 'registro.crear', datos: arbol(J1.id) }));
  assert.deepEqual([(await t.enviar(muchas)).estado, (await t.enviar(muchas)).datos.codigo], [413, 'DEMASIADAS']);
  const sin = await fetch(base + '/envios', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ operaciones: [] }) });
  assert.equal(sin.status, 401);
});

test('al llegar una celda a 99,999 deja de dar folios: el árbol se recibe y queda PROVISIONAL, sin reiniciar el contador', async () => {
  const t = await telefono(CABO);
  const celda = (await ubicado()).uga;
  const antes = (await admin.query('SELECT ultimo FROM srp.folio_secuencias WHERE celda = $1', [celda])).rows[0].ultimo;
  await admin.query('UPDATE srp.folio_secuencias SET ultimo = 99999 WHERE celda = $1', [celda]);
  let r;
  try {
    r = await t.una('registro.crear', arbol(J1.id));
    assert.deepEqual([r.estado, r.fila.folio, r.aviso], ['recibido', null, 'La celda ' + celda + ' llegó al tope de 99,999 folios: el árbol queda PROVISIONAL hasta que el SIA decida cómo seguir.']);
    assert.equal((await admin.query('SELECT ultimo FROM srp.folio_secuencias WHERE celda = $1', [celda])).rows[0].ultimo, 99999);
  } finally {
    // Sólo en la base local: la celda vuelve a donde estaba
    await admin.query('UPDATE srp.folio_secuencias SET ultimo = $2 WHERE celda = $1', [celda, antes]);
  }
  // Cuando la celda vuelve a dar folios, el árbol PROVISIONAL recibe el suyo al editarlo
  const e = await t.una('registro.editar', { id: r.fila.id, version: r.version, cambios: { comentarios: 'Ya con folio' } });
  assert.deepEqual([e.estado, e.fila.folio], ['recibido', celda + '-' + String(antes + 1).padStart(5, '0')]);
  assert.deepEqual((await bitacora(r.fila.id)).map((b) => b[0]), ['CREADO', 'EDITADO', 'FOLIO_ASIGNADO']);
});

test('un folio emitido no cambia ni se borra, ni siquiera para quien administra la base', async () => {
  await admin.query('BEGIN');
  try {
    await assert.rejects(admin.query('UPDATE srp.plantaciones SET folio = NULL WHERE id = $1', [A1.id]), /no cambia ni se anula/);
  } finally { await admin.query('ROLLBACK'); }
  await admin.query('BEGIN');
  try {
    await assert.rejects(admin.query('UPDATE srp.folios SET folio_lat = 0 WHERE plantacion_id = $1', [A1.id]), /no se edita ni se borra/);
  } finally { await admin.query('ROLLBACK'); }
  await admin.query('BEGIN');
  try {
    await assert.rejects(admin.query('DELETE FROM srp.folios WHERE plantacion_id = $1', [A1.id]), /no se edita ni se borra/);
  } finally { await admin.query('ROLLBACK'); }
});

test('los textos llevan los largos del formulario de la aplicación', async () => {
  const t = await telefono(CABO);
  const larga = await t.una('jornada.crear', jornada({ nombre: 'n'.repeat(121), ubicacion: 'u'.repeat(201), comentarios: 'c'.repeat(501) }));
  assert.deepEqual(larga.errores, [['nombre', 'El nombre lleva hasta 120 caracteres.'], ['ubicacion', 'La dirección lleva hasta 200 caracteres.'],
    ['comentarios', 'Los comentarios llevan hasta 500 caracteres.']]);
  const { J, A, version } = await conArbol(t);
  assert.deepEqual((await t.una('registro.editar', { id: A.id, version, cambios: { especie_id: null, especie_otra: 'e'.repeat(121) } })).errores,
    [['especie_id', 'El nombre de la especie lleva hasta 120 caracteres.']]);
  assert.deepEqual((await t.una('jornada.editar', { id: J.id, version: J.fecha_inicio, cambios: { nombre: 'n'.repeat(121) } })).errores,
    [['nombre', 'El nombre lleva hasta 120 caracteres.']]);
});

/* ---------- Lo que se le hace a un árbol que ya está en el servidor ---------- */

// Una jornada con un árbol, ya recibidos; devuelve los dos como quedaron y la versión del árbol
async function conArbol(t, extraJornada = {}, extraArbol = {}) {
  const J = jornada(extraJornada);
  const A = arbol(J.id, { fecha_plantacion: J.fecha, ...extraArbol });
  const r = await t.enviar([{ tipo: 'jornada.crear', datos: J }, { tipo: 'registro.crear', datos: A }]);
  assert.ok(r.datos.resultados.every((x) => x.estado === 'recibido'), JSON.stringify(r.datos));
  return { J: r.datos.resultados[0].fila, A: r.datos.resultados[1].fila, version: r.datos.resultados[1].version };
}
const bitacora = async (id) => (await admin.query('SELECT accion, detalle FROM srp.bitacora WHERE entidad_id = $1 ORDER BY fecha, accion', [id])).rows.map((b) => [b.accion, b.detalle]);

test('editar aplica sólo lo que cambió sobre lo vigente: el territorio se recalcula, el folio no cambia y una versión vieja no escribe', async () => {
  const t = await telefono(CABO);
  const { A, version } = await conArbol(t);
  const otro = { lat: 19.350000, lng: -99.160000 };
  const r = await t.una('registro.editar', { id: A.id, version, cambios: { ...otro, comentarios: '  Corregido  ' } });
  assert.equal(r.estado, 'recibido', JSON.stringify(r));
  const u2 = (await admin.query('SELECT * FROM srp.derivar($1, $2)', [otro.lat, otro.lng])).rows[0];
  assert.deepEqual([r.fila.comentarios, r.fila.alcaldia, r.fila.uga, r.fila.folio, r.fila.editado_por_id], ['Corregido', u2.alcaldia, u2.uga, A.folio, CABO.id]);
  assert.notEqual(r.version, version);
  assert.equal(Number((await admin.query('SELECT folio_lat FROM srp.folios WHERE plantacion_id = $1', [A.id])).rows[0].folio_lat), PUNTO.lat, 'lo congelado con el folio no se mueve');
  const editado = (await bitacora(A.id)).find((b) => b[0] === 'EDITADO')[1];
  assert.match(editado, /^Campos: lat, lng, comentarios\. Punto: 19\.432600, -99\.133200 → 19\.350000, -99\.160000\. Territorio recalculado: alcaldia .+; uga /);
  // Reenviar el mismo cambio no lo repite
  const otraVez = await t.una('registro.editar', { id: A.id, version, cambios: { ...otro, comentarios: 'Corregido' } });
  assert.deepEqual([otraVez.estado, otraVez.repetido], ['recibido', true]);
  // Otro cambio sobre la versión de antes no escribe: devuelve lo vigente, con su versión
  const viejo = await t.una('registro.editar', { id: A.id, version, cambios: { comentarios: 'Escrito sobre lo viejo' } });
  assert.deepEqual([viejo.estado, viejo.codigo, viejo.fila.comentarios, viejo.version], ['rechazado', 'VERSION_VIEJA', 'Corregido', r.version]);
  assert.equal((await t.una('registro.editar', { id: A.id, cambios: { comentarios: 'Sin versión' } })).codigo, 'VERSION_VIEJA');
  // Con la versión vigente, las reglas del formulario
  const mala = await t.una('registro.editar', { id: A.id, version: r.version, cambios: { fecha_plantacion: dias(1), especie_id: null, especie_otra: '' } });
  assert.deepEqual(mala.errores, [['especie_id', 'Elija una especie de la lista o la opción «Otra especie».'], ['fecha_plantacion', 'La fecha de plantación no puede ser posterior a hoy.']]);
  assert.equal((await t.una('registro.editar', { id: uuid(), version, cambios: {} })).codigo, 'NO_EXISTE');
  // Una corrección que al final dejó todo igual llega vacía: se reconoce y trae la versión vigente, que toma el cambio siguiente
  const vacia = await t.una('registro.editar', { id: A.id, version, cambios: {} });
  assert.deepEqual([vacia.estado, vacia.repetido, vacia.version], ['recibido', true, r.version]);
});

test('eliminar y restaurar se deshacen entre sí, cada uno sobre la versión vigente; el reporte de la jornada deja de estar vigente', async () => {
  const t = await telefono(CABO);
  const { J, A, version } = await conArbol(t, { fecha: dias(-2) });
  await admin.query('UPDATE srp.jornadas SET reporte_en = now() WHERE id = $1', [J.id]);
  const e = await t.una('registro.eliminar', { id: A.id, version });
  assert.deepEqual([e.estado, e.fila.estatus, e.fila.folio], ['recibido', 'eliminado', A.folio]);
  assert.deepEqual(e.otras.map((o) => [o.tabla, o.fila.id, o.fila.reporte_en]), [['jornadas', J.id, null]]);
  assert.equal((await t.una('registro.eliminar', { id: A.id, version })).repetido, true, 'un reenvío no se repite');
  assert.equal((await t.una('registro.editar', { id: A.id, version: e.version, cambios: { comentarios: 'x' } })).codigo, 'NO_ACTIVO');
  // Si la jornada ahora empieza después, al restaurarlo toma su fecha
  await admin.query('UPDATE srp.jornadas SET fecha = $2 WHERE id = $1', [J.id, dias(-1)]);
  const r = await t.una('registro.restaurar', { id: A.id, version: e.version });
  assert.deepEqual([r.estado, r.fila.estatus, r.fila.fecha_plantacion], ['recibido', 'activo', dias(-1)]);
  assert.deepEqual((await bitacora(A.id)).filter((b) => ['ELIMINADO', 'RESTAURADO'].includes(b[0])), [['ELIMINADO', ''], ['RESTAURADO', 'Se deshizo la eliminación']]);
  assert.ok((await bitacora(J.id)).some((b) => b[1] === 'Su reporte deja de estar vigente: se eliminó un árbol'));
});

test('la sustitución entra en la jornada del original con su folio y lo deja sustituido; eliminar el sustituto lo devuelve, y restaurarlo lo vuelve a sustituir', async () => {
  const t = await telefono(CABO);
  const { J, A } = await conArbol(t, { fecha: dias(-2) });
  const especie = (await admin.query('SELECT nombre FROM srp.especies WHERE id = $1', [ESPECIE])).rows[0].nombre;
  const S = { id: uuid(), sustituye_id: A.id, motivo_sustitucion: 'OTRO', motivo_sustitucion_otro: ' Lo atropelló una grúa ', fecha_plantacion: HOY, ...PUNTO,
    punto_origen: 'gps', gps_precision_m: 3, especie_id: ESPECIE, comentarios: 'Árbol de prueba', fecha_registro: new Date().toISOString() };
  // Primero las reglas del diálogo de sustitución
  const errores = async (extra) => (await t.una('registro.sustituir', { ...S, id: uuid(), ...extra })).errores;
  assert.deepEqual(await errores({ motivo_sustitucion: '' }), [['motivo_sustitucion', 'Elija por qué se sustituye.']]);
  assert.deepEqual(await errores({ motivo_sustitucion_otro: '' }), [['motivo_sustitucion_otro', 'Escriba el motivo.']]);
  assert.deepEqual(await errores({ fecha_plantacion: dias(-3) }), [['fecha_plantacion', 'La fecha de la sustitución no puede ser anterior a la plantación del árbol perdido (' + fechaCorta(dias(-2)) + ').']]);
  const r = await t.una('registro.sustituir', S);
  assert.equal(r.estado, 'recibido', JSON.stringify(r));
  assert.deepEqual([r.fila.sustituye_id, r.fila.jornada_id, r.fila.programa_id, r.fila.motivo_sustitucion, r.fila.motivo_sustitucion_otro, r.fila.fecha_plantacion],
    [A.id, J.id, PROG, 'OTRO', 'Lo atropelló una grúa', HOY]);
  assert.match(r.fila.folio, /^[A-Z]{3}-\d{3}-\d{5}$/, 'el sustituto tiene su propio folio');
  assert.deepEqual(r.otras.map((o) => [o.fila.id, o.fila.estatus, o.fila.sustituido_por_id]), [[A.id, 'sustituido', S.id]]);
  assert.deepEqual((await bitacora(S.id)).find((b) => b[0] === 'CREADO'), ['CREADO', 'Sustituye a ' + especie + ' (' + A.folio + '): Otro: Lo atropelló una grúa']);
  assert.deepEqual((await bitacora(A.id)).find((b) => b[0] === 'SUSTITUIDO'), ['SUSTITUIDO', 'Sustituido por ' + especie + ': Otro: Lo atropelló una grúa']);
  assert.equal((await t.una('registro.sustituir', { ...S, id: uuid() })).codigo, 'NO_SUSTITUIBLE', 'no se sustituye dos veces');
  // Eliminar el sustituto devuelve al original; restaurarlo lo vuelve a sustituir
  const e = await t.una('registro.eliminar', { id: S.id, version: r.version });
  assert.deepEqual(e.otras.map((o) => [o.fila.id, o.fila.estatus, o.fila.sustituido_por_id]), [[A.id, 'activo', null]]);
  const v = await t.una('registro.restaurar', { id: S.id, version: e.version });
  assert.deepEqual(v.otras.map((o) => [o.fila.id, o.fila.estatus, o.fila.sustituido_por_id]), [[A.id, 'sustituido', S.id]]);
  assert.deepEqual((await bitacora(A.id)).filter((b) => ['RESTAURADO', 'SUSTITUIDO'].includes(b[0])).map((b) => b[1]).sort(), [
    'Se eliminó su sustituto: vuelve a contar como plantado', 'Sustituido por ' + especie + ': Otro: Lo atropelló una grúa', 'Vuelve su sustituto: Otro: Lo atropelló una grúa']);
});

test('el sitio de plantación: suelo si no llega, macetón si se elige, se corrige y el sustituto sin sitio toma el del árbol que reemplaza', async () => {
  const t = await telefono(CABO);
  const { J, A, version } = await conArbol(t);
  assert.equal(A.sitio_plantacion, 'suelo', 'una versión anterior de la aplicación no lo manda: queda en suelo');
  const M = arbol(J.id, { sitio_plantacion: 'maceton' });
  assert.equal((await t.una('registro.crear', M)).fila.sitio_plantacion, 'maceton');
  assert.deepEqual((await t.una('registro.crear', arbol(J.id, { sitio_plantacion: 'azotea' }))).errores, [['sitio_plantacion', 'Elija si se plantó en suelo o en macetón.']]);
  // Se corrige como cualquier dato, y la bitácora lo dice
  const r = await t.una('registro.editar', { id: A.id, version, cambios: { sitio_plantacion: 'maceton' } });
  assert.deepEqual([r.estado, r.fila.sitio_plantacion], ['recibido', 'maceton']);
  assert.equal((await bitacora(A.id)).find((b) => b[0] === 'EDITADO')[1], 'Campos: sitio_plantacion');
  assert.deepEqual((await t.una('registro.editar', { id: A.id, version: r.version, cambios: { sitio_plantacion: 'azotea' } })).errores, [['sitio_plantacion', 'Elija si se plantó en suelo o en macetón.']]);
  // El sustituto de un árbol en macetón, de una versión que no manda el sitio, va al mismo macetón
  const S = await t.una('registro.sustituir', { id: uuid(), sustituye_id: A.id, motivo_sustitucion: 'ROBO', fecha_plantacion: HOY, ...PUNTO,
    punto_origen: 'gps', gps_precision_m: 3, especie_id: ESPECIE, comentarios: '', fecha_registro: new Date().toISOString() });
  assert.deepEqual([S.estado, S.fila.sitio_plantacion], ['recibido', 'maceton']);
  // En la base, sólo esos dos valores
  await assert.rejects(admin.query("UPDATE srp.plantaciones SET sitio_plantacion = 'azotea' WHERE id = $1", [M.id]), (e) => e.code === '23514');
});

/* La calle necesita territorio.calles en la base local: el paquete calles-cdmx, instalado con su instalar.sql.
   Puntos de la capa 1.0.0: en medio del Zócalo no hay calle a 40 m; los otros dos, uno en una calle de Benito Juárez
   y otro en Periférico. */
const EN_PARROQUIA = { lat: 19.369020, lng: -99.168670 }, EN_PERIFERICO = { lat: 19.315500, lng: -99.078000 };
const CAMPOS_CALLE = ['calle_estado', 'calle_clave', 'calle_version', 'calle', 'calle_entre_1', 'calle_entre_2', 'calle_esquina', 'vialidad_red', 'vialidad_tipo', 'calle_atiende', 'calle_llave', 'calle_distancia_m'];

test('la calle de cada árbol: la pone la base al recibirlo y al corregir su punto, sin lo que mande el teléfono; sin la capa queda por calcular y srp.recalcular_calles() la pone', async () => {
  assert.ok((await admin.query("SELECT to_regclass('territorio.calles') AS t")).rows[0].t, 'la base local necesita territorio.calles: instale el paquete calles-cdmx');
  const t = await telefono(CABO);
  const { J, A, version } = await conArbol(t);
  assert.deepEqual([A.calle_estado, A.calle, A.calle_version], ['lejos', null, '1.0.0'], 'en medio del Zócalo no hay calle a 40 m');
  // Lo que mande el teléfono en esos campos no cuenta
  const P = await t.una('registro.crear', arbol(J.id, { ...EN_PARROQUIA, calle_estado: 'ok', calle: 'Calle inventada', calle_atiende: 'Nadie' }));
  assert.deepEqual(CAMPOS_CALLE.map((k) => P.fila[k]), ['ok', '0901400010051900024', '1.0.0', 'Calle Parroquia', 'Eje 2 Poniente (Gabriel Mancera)', 'Calle López Cotilla', null,
    'secundaria', null, 'Alcaldía Benito Juárez', 'parroquia', 7]);
  // Corregir el punto la vuelve a calcular; corregir otra cosa no la toca
  const r = await t.una('registro.editar', { id: A.id, version, cambios: { ...EN_PERIFERICO, punto_origen: 'mapa', gps_precision_m: null } });
  assert.deepEqual([r.estado, r.fila.calle_estado, r.fila.calle, r.fila.vialidad_red, r.fila.calle_atiende], ['recibido', 'ok', 'Periférico (Canal de Garay)', 'primaria', 'Gobierno de CDMX']);
  const r2 = await t.una('registro.editar', { id: A.id, version: r.version, cambios: { comentarios: 'Otra cosa' } });
  assert.deepEqual([r2.estado, r2.fila.calle], ['recibido', 'Periférico (Canal de Garay)']);
  // Sin la capa, la base no falla: el árbol queda por calcular, y recalcular avisa que falta la capa
  await admin.query('BEGIN');
  try {
    await admin.query('ALTER TABLE territorio.calles RENAME TO calles_sin_instalar');
    assert.ok(Object.values((await admin.query('SELECT * FROM srp.calle($1, $2)', [EN_PARROQUIA.lat, EN_PARROQUIA.lng])).rows[0]).every((v) => v === null));
    await admin.query('SAVEPOINT recalcular');
    await assert.rejects(admin.query('CALL srp.recalcular_calles()'), /no está instalada/);
    await admin.query('ROLLBACK TO SAVEPOINT recalcular');
  } finally {
    await admin.query('ROLLBACK');
  }
  // Con la capa, recalcular pone la calle a los que no la tienen o la tienen de otra versión, y deja a los demás
  await admin.query('UPDATE srp.plantaciones SET (' + CAMPOS_CALLE.join(', ') + ') = (' + CAMPOS_CALLE.map(() => 'NULL').join(', ') + ') WHERE id = $1', [P.fila.id]);
  await admin.query("UPDATE srp.plantaciones SET calle_version = '0.9.0' WHERE id = $1", [A.id]);
  assert.equal((await admin.query('CALL srp.recalcular_calles()')).rows[0].calculados, 2);
  assert.deepEqual((await admin.query('SELECT calle, calle_version FROM srp.plantaciones WHERE id = ANY($1) ORDER BY calle', [[A.id, P.fila.id]])).rows.map((x) => [x.calle, x.calle_version]),
    [['Calle Parroquia', '1.0.0'], ['Periférico (Canal de Garay)', '1.0.0']]);
  assert.equal((await admin.query('CALL srp.recalcular_calles()')).rows[0].calculados, 0, 'otra vez, nada que hacer');
  // La base sólo admite sus valores
  await assert.rejects(admin.query("UPDATE srp.plantaciones SET vialidad_red = 'terciaria' WHERE id = $1", [A.id]), (e) => e.code === '23514');
});

test('la versión de la calle es la que el SIA tiene por vigente; corregir el punto deja la calle en la bitácora; la base sólo admite calles completas', async () => {
  const t = await telefono(CABO);
  const { A, version } = await conArbol(t);
  // Manda la versión vigente de territorio.version_capa; si el SIA no tiene una vigente, la del paquete de calles
  await admin.query('BEGIN');
  try {
    await admin.query("INSERT INTO territorio.version_capa (capa, version, fuente, filas, vigente) VALUES ('calles', '1.1.0', 'Prueba del SRP', 1, true)");
    assert.equal((await admin.query('SELECT calle_version FROM srp.calle($1, $2)', [EN_PARROQUIA.lat, EN_PARROQUIA.lng])).rows[0].calle_version, '1.1.0');
    await admin.query("UPDATE territorio.version_capa SET vigente = false WHERE capa = 'calles'");
    assert.equal((await admin.query('SELECT srp.version_calles() AS v')).rows[0].v, '1.0.0', 'la que ya no es vigente no cuenta');
  } finally {
    await admin.query('ROLLBACK');
  }
  // Corregir el punto deja en la bitácora de qué calle a qué calle pasó
  const r = await t.una('registro.editar', { id: A.id, version, cambios: { ...EN_PARROQUIA, punto_origen: 'mapa', gps_precision_m: null } });
  assert.equal(r.estado, 'recibido', JSON.stringify(r));
  assert.match((await bitacora(A.id)).find((b) => b[0] === 'EDITADO')[1], /Calle: sin calle a 40 m → Calle Parroquia, a 7 m$/);
  // La base sólo admite una calle completa: «ok» con su tramo a 40 m o menos, «lejos» sin tramo, y sin calcular, todo vacío
  for (const [cambio, regla] of [['calle = NULL', 'ok sin nombre'], ['calle_distancia_m = 41', 'a más de 40 m'], ["calle_estado = 'lejos'", 'lejos con tramo'], ['calle_estado = NULL', 'por calcular con tramo']]) {
    await assert.rejects(admin.query(`UPDATE srp.plantaciones SET ${cambio} WHERE id = $1`, [A.id]), (e) => e.code === '23514', regla);
  }
});

test('sustituir un árbol eliminado: quien lo alcanza lo recibe al día; los demás, el rechazo por permiso y ningún dato', async () => {
  const t = await telefono(CABO), ext = await telefono(EXTERNO), otro = await telefono(CABO2);
  const { A, version } = await conArbol(t, {}, { comentarios: 'Comentario que sólo ve quien alcanza el árbol' });
  assert.equal((await t.una('registro.eliminar', { id: A.id, version })).estado, 'recibido');
  const S = { sustituye_id: A.id, motivo_sustitucion: 'ROBO', fecha_plantacion: HOY, ...PUNTO, punto_origen: 'gps', gps_precision_m: 3, especie_id: ESPECIE,
    comentarios: '', fecha_registro: new Date().toISOString() };
  for (const [quien, nombre] of [[ext, 'un cabo de otra institución'], [otro, 'un cabo de la misma institución que no lo alcanza']]) {
    const r = await quien.una('registro.sustituir', { ...S, id: uuid() });
    assert.deepEqual([r.codigo, r.fila, r.otras], ['SIN_PERMISO', undefined, undefined], nombre);
  }
  const propio = await t.una('registro.sustituir', { ...S, id: uuid() });
  assert.deepEqual([propio.codigo, propio.otras.map((o) => o.fila.id)], ['NO_SUSTITUIBLE', [A.id]]);
});

test('la lista de cabos de apoyo mal formada es un error de datos, y el nombre de la jornada llega sin caracteres que volteen el texto', async () => {
  const coord = await telefono(COORD);
  const J = jornada({ nombre: 'Parque \u202Eollebab \u2066Norte\u2069' });
  const creada = await coord.una('jornada.crear', J);
  assert.deepEqual([creada.estado, creada.fila.nombre], ['recibido', 'Parque ollebab Norte']);
  for (const agregar of ['texto', null, {}, ['no-es-un-id'], [CABO.id.toUpperCase()]]) {
    const r = await coord.una('jornada.compartir', { id: J.id, agregar });
    assert.deepEqual([r.codigo, r.errores], ['DATOS_INVALIDOS', [['cabos_apoyo', 'Elija cabos activos de la institución de la jornada.']]], JSON.stringify(agregar));
  }
  assert.equal((await coord.una('jornada.compartir', { id: J.id, quitar: 'todos' })).codigo, 'DATOS_INVALIDOS');
  // Y en la base, cada cabo de apoyo es un objeto con su cuenta, desde cuándo y quién lo puso
  for (const lista of [['x'], [{ cabo_id: 'no-es-un-id', desde: 'x', por_id: 'y' }], [{ cabo_id: CABO.id, por_id: COORD.id }], [{ cabo_id: CABO.id, desde: 'x', por_id: COORD.id, fin: 'otro' }]]) {
    await assert.rejects(admin.query('UPDATE srp.jornadas SET cabos_apoyo = $2 WHERE id = $1', [J.id, JSON.stringify(lista)]), (e) => e.code === '23514', JSON.stringify(lista));
  }
});

test('mover lleva el árbol a otra jornada del mismo cabo, con la fecha y el programa de esa jornada; la de origen pierde su marca de revisado', async () => {
  const t = await telefono(CABO);
  const { J, A, version } = await conArbol(t, { fecha: dias(-3), nombre: 'Jornada de origen' });
  const D = jornada({ fecha: dias(-1), nombre: 'Jornada de destino', programa_id: PROG2 });
  assert.equal((await t.una('jornada.crear', D)).estado, 'recibido');
  await admin.query('UPDATE srp.jornadas SET puntos_revisados = ARRAY[$2::uuid] WHERE id = $1', [J.id, A.id]);
  const m = await t.una('registro.mover', { id: A.id, version, jornada_id: D.id });
  assert.deepEqual([m.estado, m.fila.jornada_id, m.fila.fecha_plantacion, m.fila.programa_id, m.fila.folio], ['recibido', D.id, dias(-1), PROG2, A.folio]);
  assert.deepEqual(m.otras.map((o) => [o.fila.id, o.fila.puntos_revisados]), [[J.id, []]]);
  assert.deepEqual((await bitacora(A.id)).find((b) => b[0] === 'EDITADO'), ['EDITADO', 'Movido a la jornada «Jornada de destino»; toma su fecha y su programa']);
  assert.deepEqual((await bitacora(J.id)).find((b) => b[0] === 'EDITADO'), ['EDITADO', 'Sale un punto revisado: se movió a «Jornada de destino»']);
  assert.equal((await t.una('registro.mover', { id: A.id, version, jornada_id: D.id })).repetido, true, 'un reenvío no se repite');
  const ajena = jornada({ nombre: 'Jornada de otro cabo' });
  assert.equal((await (await telefono(CABO2)).una('jornada.crear', ajena)).estado, 'recibido');
  assert.equal((await t.una('registro.mover', { id: A.id, version: m.version, jornada_id: ajena.id })).codigo, 'OTRO_CABO');
});

test('cada quien cambia lo de su alcance: la coordinación, lo de los cabos de su institución; otro cabo y la dirección, nada', async () => {
  const t = await telefono(CABO);
  const { A, version } = await conArbol(t);
  const ajeno = await (await telefono(CABO2)).una('registro.editar', { id: A.id, version, cambios: { comentarios: 'x' } });
  assert.deepEqual([ajeno.codigo, ajeno.mensaje], ['SIN_PERMISO', 'No tiene permiso para editar este registro.']);
  assert.equal((await (await telefono(DIRECTIVO)).una('registro.eliminar', { id: A.id, version })).codigo, 'SIN_PERMISO');
  const coord = await (await telefono(COORD)).una('registro.editar', { id: A.id, version, cambios: { comentarios: 'Lo corrige la coordinación' } });
  assert.deepEqual([coord.estado, coord.fila.comentarios, coord.fila.editado_por_id, coord.fila.cabo_id], ['recibido', 'Lo corrige la coordinación', COORD.id, CABO.id]);
});

/* ---------- La vida de la jornada ---------- */

test('editar la jornada: sus árboles del día de inicio toman la fecha nueva y todos el programa nuevo; no puede empezar después de un árbol de otro día', async () => {
  const t = await telefono(CABO);
  const { J, A } = await conArbol(t, { fecha: dias(-3) });
  const B = (await t.una('registro.crear', arbol(J.id, { fecha_plantacion: dias(-2) }))).fila;
  const version = (await admin.query("SELECT to_jsonb(j) ->> 'fecha_inicio' AS v FROM srp.jornadas j WHERE id = $1", [J.id])).rows[0].v;
  const errores = async (cambios) => (await t.una('jornada.editar', { id: J.id, version, cambios })).errores;
  assert.deepEqual(await errores({ nombre: ' ', arboles_previstos: 0 }), [['nombre', 'Escriba el nombre de la jornada.'], ['arboles_previstos', 'Escriba cuántos árboles se van a plantar: un entero mayor que cero.']]);
  assert.deepEqual(await errores({ fecha: dias(-1) }), [['fecha', 'Hay árboles de esta jornada plantados el ' + fechaCorta(dias(-2)) + ': la jornada no puede empezar después de ese día.']]);
  const r = await t.una('jornada.editar', { id: J.id, version, cambios: { nombre: 'Jornada renombrada', programa_id: PROG2, fecha: dias(-2) } });
  assert.equal(r.estado, 'recibido', JSON.stringify(r));
  assert.deepEqual([r.fila.nombre, r.fila.programa_id, r.fila.fecha], ['Jornada renombrada', PROG2, dias(-2)]);
  const porId = Object.fromEntries(r.otras.map((o) => [o.fila.id, o.fila]));
  assert.deepEqual([porId[A.id].fecha_plantacion, porId[A.id].programa_id, porId[B.id].fecha_plantacion, porId[B.id].programa_id], [dias(-2), PROG2, dias(-2), PROG2]);
  const programa = 'Otro programa de prueba ' + CORRIDA;
  assert.deepEqual((await bitacora(J.id)).find((b) => b[0] === 'EDITADO'), ['EDITADO', 'Campos: nombre, programa_id, fecha']);
  assert.deepEqual((await bitacora(A.id)).find((b) => b[0] === 'EDITADO'), ['EDITADO', 'Por cambio de la jornada: fecha ' + fechaCorta(dias(-2)) + ' y programa ' + programa]);
  assert.deepEqual((await bitacora(B.id)).find((b) => b[0] === 'EDITADO'), ['EDITADO', 'Por cambio de la jornada: programa ' + programa]);
  // Sobre la versión de antes no escribe; el mismo cambio otra vez, tampoco
  assert.equal((await t.una('jornada.editar', { id: J.id, version, cambios: { comentarios: 'Escrito sobre lo viejo' } })).codigo, 'VERSION_VIEJA');
  assert.equal((await t.una('jornada.editar', { id: J.id, version, cambios: { nombre: 'Jornada renombrada' } })).repetido, true);
});

test('cerrar y reabrir; los datos de cierre y el reporte son de una jornada cerrada, y reabrirla deja sin vigencia el reporte', async () => {
  const t = await telefono(CABO);
  const { J } = await conArbol(t);
  let version = (await admin.query("SELECT to_jsonb(j) ->> 'fecha_inicio' AS v FROM srp.jornadas j WHERE id = $1", [J.id])).rows[0].v;
  assert.equal((await t.una('jornada.cierre', { id: J.id, version, personal: 'Cuadrilla 1' })).codigo, 'NO_CERRADA');
  assert.equal((await t.una('jornada.reporte', { id: J.id, version })).codigo, 'NO_CERRADA');
  const cerrada = await t.una('jornada.cerrar', { id: J.id, version });
  assert.deepEqual([cerrada.estado, cerrada.fila.estatus, !!cerrada.fila.fecha_cierre], ['recibido', 'cerrada', true]);
  assert.equal((await t.una('jornada.cerrar', { id: J.id, version })).repetido, true, 'un reenvío no se repite');
  assert.equal((await t.una('registro.crear', arbol(J.id))).codigo, 'JORNADA_CERRADA', 'en una jornada cerrada no se registra: el árbol espera a que la reabran');
  version = cerrada.version;
  assert.deepEqual((await t.una('jornada.cierre', { id: J.id, version, hora: '25:00' })).errores, [['hora', 'Escriba la hora como 14:30.']]);
  const cierre = await t.una('jornada.cierre', { id: J.id, version, personal: ' Cuadrilla 1 ', observaciones: 'Sin novedad', hora: '14:30', vehiculo_id: VEHICULO.id, encargado_id: CABO2.id });
  assert.deepEqual([cierre.estado, cierre.fila.personal, cierre.fila.hora, cierre.fila.vehiculo_placa, cierre.fila.vehiculo_modelo, cierre.fila.vehiculo_tipo, cierre.fila.encargado_id],
    ['recibido', 'Cuadrilla 1', '14:30', VEHICULO.placa, 'Modelo de prueba', 'Pipa', CABO.id], 'el encargado de un cabo es él mismo; el vehículo se copia del catálogo');
  const reporte = await t.una('jornada.reporte', { id: J.id, version: cierre.version });
  assert.ok(reporte.fila.reporte_en, 'el reporte queda entregado');
  assert.equal((await t.una('jornada.reporte', { id: J.id, version: cierre.version })).repetido, true);
  const reabierta = await t.una('jornada.reabrir', { id: J.id, version: reporte.version });
  assert.deepEqual([reabierta.fila.estatus, reabierta.fila.fecha_cierre, reabierta.fila.reporte_en], ['abierta', null, null]);
  assert.deepEqual((await bitacora(J.id)).filter((b) => b[0] === 'EDITADO').map((b) => b[1]),
    ['Jornada cerrada', 'Datos de cierre del reporte', 'Reporte generado', 'Jornada reabierta; su reporte deja de estar vigente']);
  // Personal, apoyo, chófer y vehículo, sólo en las jornadas de la Secretaría
  const ext = await telefono(EXTERNO);
  const E = jornada({ programa_id: PROG_EMP });
  const ce = await ext.una('jornada.cerrar', { id: E.id, version: (await ext.una('jornada.crear', E)).version });
  assert.deepEqual((await ext.una('jornada.cierre', { id: E.id, version: ce.version, chofer: 'Alguien' })).errores,
    [['personal', 'Personal, apoyo, chófer y vehículo sólo se piden en las jornadas de la Secretaría.']]);
});

test('el relevo pasa la jornada a un cabo de la institución, que desde entonces registra en ella; el titular no, hasta que se la devuelven', async () => {
  const t = await telefono(CABO);
  const { J } = await conArbol(t);
  const coord = await telefono(COORD);
  const version = (await admin.query("SELECT to_jsonb(j) ->> 'fecha_inicio' AS v FROM srp.jornadas j WHERE id = $1", [J.id])).rows[0].v;
  assert.equal((await t.una('jornada.relevo', { id: J.id, version, cabo_id: CABO3.id })).mensaje, 'No tiene permiso para pasar esta jornada a otro cabo.');
  assert.deepEqual((await coord.una('jornada.relevo', { id: J.id, version, cabo_id: EXTERNO.id })).errores, [['cabo_id', 'Elija el cabo que sigue registrando.']], 'sólo a un cabo de la institución de la jornada');
  const r = await coord.una('jornada.relevo', { id: J.id, version, cabo_id: CABO3.id });
  assert.equal(r.estado, 'recibido', JSON.stringify(r));
  const ultimo = r.fila.relevos[r.fila.relevos.length - 1];
  assert.deepEqual([r.fila.relevo_id, r.fila.cabo_id, ultimo.cabo_id, ultimo.por_id], [CABO3.id, CABO.id, CABO3.id, COORD.id]);
  assert.match(ultimo.fecha, /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z$/);
  assert.equal((await (await telefono(CABO3)).una('registro.crear', arbol(J.id))).estado, 'recibido', 'registra quien la recibió');
  assert.equal((await t.una('registro.crear', arbol(J.id))).mensaje, 'No tiene permiso para registrar en esta jornada.', 'el titular ya no');
  const vuelve = await coord.una('jornada.relevo', { id: J.id, version: r.version, cabo_id: CABO.id });
  assert.equal(vuelve.fila.relevo_id, null);
  assert.deepEqual((await bitacora(J.id)).filter((b) => b[0] === 'RELEVO').map((b) => b[1]),
    ['Registra Prueba cabotres en lugar de Prueba cabo; titular: Prueba cabo', 'Registra Prueba cabo en lugar de Prueba cabotres: vuelve el titular']);
});

test('la jornada compartida: la Coordinación que la abrió agrega cabos de apoyo de su institución, que registran a la vez y terminan su parte, sin cambiarla ni cerrarla', async () => {
  const coord = await telefono(COORD), c1 = await telefono(CABO), c2 = await telefono(CABO2), c3 = await telefono(CABO3);
  const J = jornada({ nombre: 'Jornada compartida de prueba' });
  const creada = await coord.una('jornada.crear', J);
  assert.equal(creada.estado, 'recibido', JSON.stringify(creada));
  assert.deepEqual(creada.fila.cabos_apoyo, []);
  // Sólo la Coordinación que la abrió elige a sus cabos de apoyo, y sólo cabos activos de la institución de la jornada
  assert.equal((await c1.una('jornada.compartir', { id: J.id, agregar: [CABO.id] })).mensaje, 'No tiene permiso para elegir los cabos de apoyo de esta jornada.');
  assert.deepEqual((await coord.una('jornada.compartir', { id: J.id, agregar: [EXTERNO.id] })).errores, [['cabos_apoyo', 'Elija cabos activos de la institución de la jornada.']]);
  const r = await coord.una('jornada.compartir', { id: J.id, agregar: [CABO.id, CABO2.id] });
  assert.equal(r.estado, 'recibido', JSON.stringify(r));
  assert.deepEqual(r.fila.cabos_apoyo.map((a) => [a.cabo_id, a.por_id, a.hasta, a.fin]), [[CABO.id, COORD.id, null, null], [CABO2.id, COORD.id, null, null]]);
  assert.match(r.fila.cabos_apoyo[0].desde, /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z$/);
  // Registran a la vez la Coordinación y sus cabos de apoyo; quien no es de la jornada, no
  const regs = [[coord, arbol(J.id)], [c1, arbol(J.id)], [c2, arbol(J.id)]];
  assert.deepEqual(await Promise.all(regs.map(async ([t, a]) => (await t.una('registro.crear', a)).estado)), ['recibido', 'recibido', 'recibido']);
  assert.equal((await c3.una('registro.crear', arbol(J.id))).mensaje, 'No tiene permiso para registrar en esta jornada.');
  // El cabo de apoyo no cambia los datos de la jornada ni la cierra
  const vigente = (await admin.query("SELECT to_jsonb(j) ->> 'fecha_ultima_edicion' AS v FROM srp.jornadas j WHERE id = $1", [J.id])).rows[0].v;
  assert.equal((await c1.una('jornada.editar', { id: J.id, version: vigente, cambios: { nombre: 'Otro nombre' } })).codigo, 'SIN_PERMISO');
  assert.equal((await c1.una('jornada.cerrar', { id: J.id, version: vigente })).codigo, 'SIN_PERMISO');
  // «Terminar mi parte»: deja de registrar, y la versión de la jornada no cambia
  const t1 = await c1.una('jornada.terminar', { id: J.id });
  assert.equal(t1.estado, 'recibido', JSON.stringify(t1));
  assert.equal(Date.parse(t1.version), Date.parse(vigente), 'lo que la Coordinación tenga por enviar no choca con esto');
  assert.deepEqual(t1.fila.cabos_apoyo.map((a) => [a.cabo_id, a.fin]), [[CABO.id, 'terminado'], [CABO2.id, null]]);
  assert.equal((await c1.una('jornada.terminar', { id: J.id })).repetido, true, 'un reenvío no se repite');
  const tarde1 = await c1.una('registro.crear', arbol(J.id, despuesDeAhora()));
  assert.deepEqual([tarde1.codigo, tarde1.fin], ['FUERA_DE_LA_JORNADA', 'terminado']);
  assert.match(tarde1.mensaje, /^Este árbol se capturó después de que usted terminó su parte en «Jornada compartida de prueba», a las \d\d:\d\d\. Páselo a otra jornada o elimínelo\.$/);
  assert.equal((await c3.una('jornada.terminar', { id: J.id })).codigo, 'SIN_PERMISO', 'quien no es de apoyo no termina nada');
  // La Coordinación lo vuelve a agregar y quita al otro: viaja lo que cambió
  const v = await coord.una('jornada.compartir', { id: J.id, agregar: [CABO.id], quitar: [CABO2.id] });
  assert.deepEqual(v.fila.cabos_apoyo.map((a) => [a.cabo_id, a.fin, a.hasta === null]), [[CABO.id, null, true], [CABO2.id, 'quitado', false]]);
  assert.equal((await c2.una('registro.crear', arbol(J.id, despuesDeAhora()))).codigo, 'FUERA_DE_LA_JORNADA', 'al que quitaron');
  assert.equal((await coord.una('jornada.compartir', { id: J.id, agregar: [CABO.id] })).repetido, true, 'lo que ya está así no cambia nada');
  // La jornada al día, sola: la Coordinación y quien fue de apoyo la ven con todos sus árboles; otra cuenta, no
  const ver = async (t) => { const x = await t.pedir('/jornadas/' + J.id); return [x.estado, x.datos.jornada ? x.datos.plantaciones.length : null]; };
  assert.deepEqual([await ver(coord), await ver(c2), (await ver(c3))[0]], [[200, 3], [200, 3], 404]);
  assert.deepEqual((await bitacora(J.id)).filter((b) => b[0] === 'APOYO').map((b) => b[1]),
    ['Agrega: Prueba cabo, Prueba otrocabo', 'Terminó su parte: 1 árbol', 'Agrega: Prueba cabo; Quita: Prueba otrocabo']);
});

test('la compartida en campo: llega lo capturado antes de salir, un reenvío no deshace lo de otro, se termina aunque ya se cerrara, sin relevo, y sólo la Coordinación mueve sus árboles', async () => {
  const coord = await telefono(COORD), c1 = await telefono(CABO), c2 = await telefono(CABO2);
  const J = jornada({ nombre: 'Compartida en campo' });
  assert.equal((await coord.una('jornada.crear', J)).estado, 'recibido');
  const r = await coord.una('jornada.compartir', { id: J.id, agregar: [CABO.id, CABO2.id], desde: { [CABO.id]: null, [CABO2.id]: null } });
  assert.equal(r.estado, 'recibido', JSON.stringify(r));
  const desdeDe = (fila, id) => fila.cabos_apoyo.find((a) => a.cabo_id === id).desde;
  // El cabo 1 captura sin señal; mientras, la Coordinación lo quita. Lo capturado antes llega; lo de después, no
  const antes = new Date(Date.now() - 60_000).toISOString();
  const q = await coord.una('jornada.compartir', { id: J.id, quitar: [CABO.id], desde: { [CABO.id]: desdeDe(r.fila, CABO.id) } });
  assert.equal(q.fila.cabos_apoyo.find((a) => a.cabo_id === CABO.id).fin, 'quitado');
  const tarde = await c1.una('registro.crear', arbol(J.id, { fecha_registro: antes }));
  assert.equal(tarde.estado, 'recibido', 'capturado antes de que lo quitaran: ' + JSON.stringify(tarde));
  const despues = await c1.una('registro.crear', arbol(J.id, despuesDeAhora()));
  assert.deepEqual([despues.codigo, despues.jornada, despues.fin], ['FUERA_DE_LA_JORNADA', 'Compartida en campo', 'quitado'], 'capturado después');
  assert.match(despues.mensaje, /^Este árbol se capturó después de que la Coordinación cerró su participación en «Compartida en campo», a las \d\d:\d\d\. Páselo a otra jornada o elimínelo\.$/);
  // El primer «agregar», reenviado con lo que conocía el teléfono, no vuelve a poner al que ya quitaron
  assert.equal((await coord.una('jornada.compartir', { id: J.id, agregar: [CABO.id, CABO2.id], desde: { [CABO.id]: null, [CABO2.id]: null } })).repetido, true);
  // El cabo 2 termina su parte; la Coordinación lo vuelve a marcar; el «terminar» reenviado no lo termina otra vez
  const desde2 = desdeDe(r.fila, CABO2.id);
  assert.equal((await c2.una('jornada.terminar', { id: J.id, desde: desde2 })).estado, 'recibido');
  const otraVez = await coord.una('jornada.compartir', { id: J.id, agregar: [CABO2.id], desde: { [CABO2.id]: desde2 } });
  assert.deepEqual(otraVez.fila.cabos_apoyo.find((a) => a.cabo_id === CABO2.id).fin, null, 'volver a marcar a quien terminó');
  assert.equal((await c2.una('jornada.terminar', { id: J.id, desde: desde2 })).repetido, true);
  assert.equal(vigenteEn(await jornadaEnBase(J.id), CABO2.id), true, 'sigue vigente');
  // En una compartida no hay relevo
  const version = (await admin.query("SELECT to_jsonb(j) ->> 'fecha_ultima_edicion' AS v FROM srp.jornadas j WHERE id = $1", [J.id])).rows[0].v;
  assert.equal((await coord.una('jornada.relevo', { id: J.id, version, cabo_id: CABO2.id })).codigo, 'SIN_PERMISO');
  // El árbol del cabo de apoyo sólo lo pasa a otra jornada la Coordinación
  const propia = jornada({ nombre: 'Jornada propia del cabo' });
  assert.equal((await c1.una('jornada.crear', propia)).estado, 'recibido');
  const mover = (t, v) => t.una('registro.mover', { id: tarde.fila.id, version: v, jornada_id: propia.id });
  assert.equal((await mover(c1, tarde.version)).codigo, 'COMPARTIDA');
  assert.equal((await mover(coord, tarde.version)).estado, 'recibido');
  // Si el cierre llega antes que su «Terminar mi parte», el cabo queda terminado, no vigente en una jornada cerrada
  const v2 = (await admin.query("SELECT to_jsonb(j) ->> 'fecha_ultima_edicion' AS v FROM srp.jornadas j WHERE id = $1", [J.id])).rows[0].v;
  assert.equal((await coord.una('jornada.cerrar', { id: J.id, version: v2 })).estado, 'recibido');
  // Lo que el cabo capturó mientras estaba, y llega con la jornada ya cerrada, espera: se recibe al reabrirla
  const enEspera = arbol(J.id, { fecha_registro: new Date(Date.now() - 30_000).toISOString() });
  const cerrada = await c2.una('registro.crear', enEspera);
  assert.deepEqual([cerrada.codigo, cerrada.jornada], ['JORNADA_CERRADA', 'Compartida en campo']);
  const desde3 = desdeDe(otraVez.fila, CABO2.id);
  assert.equal((await c2.una('jornada.terminar', { id: J.id, desde: desde3 })).estado, 'recibido');
  assert.equal(vigenteEn(await jornadaEnBase(J.id), CABO2.id), false);
  const v3 = (await admin.query("SELECT to_jsonb(j) ->> 'fecha_ultima_edicion' AS v FROM srp.jornadas j WHERE id = $1", [J.id])).rows[0].v;
  assert.equal((await coord.una('jornada.reabrir', { id: J.id, version: v3 })).estado, 'recibido');
  assert.equal((await c2.una('registro.crear', enEspera)).estado, 'recibido', 'al reabrirla, llega lo capturado mientras estaba');
  assert.deepEqual((await bitacora(J.id)).filter((b) => b[0] === 'APOYO').map((b) => b[1]),
    ['Agrega: Prueba cabo, Prueba otrocabo', 'Quita: Prueba cabo', 'Terminó su parte: 0 árboles', 'Agrega: Prueba otrocabo', 'Terminó su parte: 0 árboles']);
});

test('una compartida con cabos de apoyo trabajando no se elimina: el rechazo dice quiénes; sin ellos, sí', async () => {
  const coord = await telefono(COORD);
  const J = jornada({ nombre: 'Compartida vacía' });
  assert.equal((await coord.una('jornada.crear', J)).estado, 'recibido');
  const r = await coord.una('jornada.compartir', { id: J.id, agregar: [CABO.id], desde: { [CABO.id]: null } });
  const e = await coord.una('jornada.eliminar', { id: J.id, version: r.version });
  assert.deepEqual([e.codigo, e.mensaje], ['CON_APOYOS', 'No se puede eliminar: Prueba cabo no ha terminado su parte y puede tener árboles sin enviar. ' +
    'Primero quite a Prueba cabo en «Cabos de apoyo», o espere a que termine.']);
  const q = await coord.una('jornada.compartir', { id: J.id, quitar: [CABO.id], desde: { [CABO.id]: r.fila.cabos_apoyo[0].desde } });
  assert.equal((await coord.una('jornada.eliminar', { id: J.id, version: q.version })).estado, 'recibido');
});

const jornadaEnBase = async (id) => (await admin.query('SELECT cabos_apoyo FROM srp.jornadas WHERE id = $1', [id])).rows[0];
const vigenteEn = (j, id) => j.cabos_apoyo.some((a) => a.cabo_id === id && !a.hasta);

test('los puntos revisados son árboles de la jornada, y la bitácora dice cuáles por su folio', async () => {
  const t = await telefono(CABO);
  const { J, A } = await conArbol(t);
  const v0 = (await admin.query("SELECT to_jsonb(j) ->> 'fecha_inicio' AS v FROM srp.jornadas j WHERE id = $1", [J.id])).rows[0].v;
  assert.deepEqual((await t.una('jornada.revisar', { id: J.id, version: v0, puntos_revisados: [uuid()] })).errores, [['puntos_revisados', 'Los puntos revisados son árboles de esta jornada.']]);
  const r = await t.una('jornada.revisar', { id: J.id, version: v0, puntos_revisados: [A.id] });
  assert.deepEqual(r.fila.puntos_revisados, [A.id]);
  const d = await t.una('jornada.revisar', { id: J.id, version: r.version, puntos_revisados: [] });
  assert.deepEqual(d.fila.puntos_revisados, []);
  assert.deepEqual((await bitacora(J.id)).filter((b) => b[0] === 'EDITADO').map((b) => b[1]), ['Punto revisado: está bien (' + A.folio + ')', 'Se deshizo la revisión del punto ' + A.folio]);
});

test('una jornada sólo se elimina sin árboles, y los eliminados también cuentan', async () => {
  const t = await telefono(CABO);
  const V = jornada({ nombre: 'Jornada vacía' });
  const creada = await t.una('jornada.crear', V);
  const { J, A, version } = await conArbol(t);
  const vj = (await admin.query("SELECT to_jsonb(j) ->> 'fecha_inicio' AS v FROM srp.jornadas j WHERE id = $1", [J.id])).rows[0].v;
  assert.equal((await t.una('jornada.eliminar', { id: J.id, version: vj })).mensaje, 'No se puede eliminar: tiene árboles registrados. Muévalos o elimínelos primero.');
  await t.una('registro.eliminar', { id: A.id, version });
  assert.equal((await t.una('jornada.eliminar', { id: J.id, version: vj })).mensaje,
    'No se puede eliminar: guarda 1 árbol eliminado, que se conserva como constancia. Si ya no se usará, ciérrela.');
  const e = await t.una('jornada.eliminar', { id: V.id, version: creada.version });
  assert.equal(e.estado, 'recibido');
  assert.equal((await admin.query('SELECT count(*)::int AS n FROM srp.jornadas WHERE id = $1', [V.id])).rows[0].n, 0);
  assert.deepEqual((await bitacora(V.id)).find((b) => b[0] === 'ELIMINADO'), ['ELIMINADO', 'Jornada «Jornada vacía» eliminada (sin árboles)']);
  assert.equal((await t.una('jornada.eliminar', { id: V.id, version: creada.version })).repetido, true, 'un reenvío no se repite');
  // Lo que llega después para la jornada eliminada ya no la espera: se dice que se eliminó
  assert.equal((await t.una('registro.crear', arbol(V.id))).codigo, 'JORNADA_ELIMINADA', 'un árbol para ella');
  assert.equal((await t.una('jornada.cerrar', { id: V.id, version: creada.version })).codigo, 'JORNADA_ELIMINADA', 'un cambio de ella');
  const activo = await conArbol(t);
  assert.equal((await t.una('registro.mover', { id: activo.A.id, version: activo.version, jornada_id: V.id })).codigo, 'JORNADA_ELIMINADA', 'mover un árbol a ella');
  assert.equal((await t.una('registro.crear', arbol(uuid()))).codigo, 'JORNADA_PENDIENTE', 'la que todavía no llega se sigue esperando');
});

/* ---------- La prioridad de la colonia ---------- */

test('la prioridad de la colonia se congela al recibir el árbol y la jornada: si la capa cambia la conservan, y corregir el punto la recalcula', async () => {
  // Un punto dentro de una colonia de la capa propia
  const col = (await admin.query('SELECT id, prioridad, ST_Y(ST_PointOnSurface(geom)) AS lat, ST_X(ST_PointOnSurface(geom)) AS lng FROM srp.capa_prioritarias ORDER BY id LIMIT 1')).rows[0];
  const lugar = { lat: Number(col.lat.toFixed(6)), lng: Number(col.lng.toFixed(6)) };
  const t = await telefono(CABO);
  const { J, A, version } = await conArbol(t, lugar, lugar);
  const congelada = async (id) => (await admin.query(`SELECT CASE WHEN plantacion_id IS NULL THEN 'jornadas' ELSE 'plantaciones' END AS tabla, colonia_id, prioridad, capa_version
    FROM srp.prioridades WHERE plantacion_id = $1 OR jornada_id = $1`, [id])).rows[0];
  const capa = (await admin.query("SELECT version FROM srp.capas WHERE nombre = 'prioritarias'")).rows[0].version;
  assert.deepEqual(await congelada(A.id), { tabla: 'plantaciones', colonia_id: col.id, prioridad: col.prioridad, capa_version: capa });
  assert.deepEqual(await congelada(J.id), { tabla: 'jornadas', colonia_id: col.id, prioridad: col.prioridad, capa_version: capa });
  const otra = (col.prioridad + 1) % 5;
  await admin.query('UPDATE srp.capa_prioritarias SET prioridad = $2 WHERE id = $1', [col.id, otra]);
  try {
    // Lo ya recibido conserva la suya; lo nuevo toma la de la capa de hoy
    const B = (await t.una('registro.crear', arbol(J.id, lugar))).fila;
    assert.equal((await congelada(A.id)).prioridad, col.prioridad);
    assert.equal((await congelada(J.id)).prioridad, col.prioridad);
    assert.equal((await congelada(B.id)).prioridad, otra);
    // Cambiar sólo los comentarios no la toca; corregir el punto sí
    const e = await t.una('registro.editar', { id: A.id, version, cambios: { comentarios: 'Sin mover el punto' } });
    assert.equal((await congelada(A.id)).prioridad, col.prioridad);
    await t.una('registro.editar', { id: A.id, version: e.version, cambios: { lat: lugar.lat + 0.000001 } });
    assert.equal((await congelada(A.id)).prioridad, otra);
  } finally {
    await admin.query('UPDATE srp.capa_prioritarias SET prioridad = $2 WHERE id = $1', [col.id, col.prioridad]);
  }
});

test('lo raro que llega por la API no da error interno: una precisión imposible queda sin dato, el carácter nulo se quita y una hora del futuro es la del servidor', async () => {
  const t = await telefono(CABO);
  const J = jornada();
  assert.equal((await t.una('jornada.crear', J)).estado, 'recibido');
  const a = await t.una('registro.crear', arbol(J.id, { gps_precision_m: 9999999999, comentarios: 'con\u0000nulo', fecha_registro: '2999-01-01T00:00:00Z' }));
  assert.deepEqual([a.estado, a.fila.gps_precision_m, a.fila.comentarios], ['recibido', null, 'connulo'], JSON.stringify(a));
  assert.ok(Date.parse(a.fila.fecha_registro) <= Date.now() + 60000, 'la hora del futuro se cambió por la del servidor: ' + a.fila.fecha_registro);
});

test('sólo lo que cambió: con la marca de la consulta anterior llega lo que la bitácora anota desde entonces, con los árboles de una jornada recibida en relevo y las jornadas eliminadas', async () => {
  const cabo = await telefono(CABO), coord = await telefono(COORD), otro = await telefono(CABO3);
  // Cada consulta trae su marca, un minuto antes de la consulta. La prueba toma «ahora» para no contar lo de antes
  const marca = (await cabo.pedir('/jornadas?limite=1')).datos.marca;
  assert.match(marca, /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z$/);
  assert.match((await cabo.pedir('/plantaciones?limite=1')).datos.marca, /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z$/);
  const ahora = () => new Date(Date.now() - 5).toISOString();
  const desde = new Date(Date.parse(marca) + 60_000).toISOString();
  // Nada cambió: llega vacío, sin jornadas eliminadas y sin pedir que se traiga todo
  const v = (await cabo.pedir('/jornadas?cambios=' + desde)).datos;
  assert.deepEqual([v.filas, v.eliminadas, v.completo], [[], [], false]);
  // Una jornada y su árbol nuevos llegan, y no lo de antes
  const J = jornada(), A = arbol(J.id);
  const rj = await cabo.una('jornada.crear', J);
  assert.equal((await cabo.una('registro.crear', A)).estado, 'recibido');
  assert.deepEqual((await cabo.pedir('/jornadas?cambios=' + desde)).datos.filas.map((f) => f.id), [J.id]);
  assert.deepEqual((await cabo.pedir('/plantaciones?cambios=' + desde)).datos.filas.map((f) => f.id), [A.id]);
  // El cabo que recibe la jornada en relevo empieza a ver el árbol del titular: llega con la jornada
  const tras = ahora();
  assert.equal((await coord.una('jornada.relevo', { id: J.id, version: rj.version, cabo_id: CABO3.id })).estado, 'recibido');
  assert.deepEqual((await otro.pedir('/jornadas?cambios=' + tras)).datos.filas.map((f) => [f.id, f.relevo_id]), [[J.id, CABO3.id]]);
  assert.deepEqual((await otro.pedir('/plantaciones?cambios=' + tras)).datos.filas.map((f) => f.id), [A.id]);
  // Una jornada vacía que se elimina se dice aparte: ya no está para mandarla
  const E = jornada();
  const re = await cabo.una('jornada.crear', E);
  const antes = ahora();
  assert.equal((await cabo.una('jornada.eliminar', { id: E.id, version: re.version })).estado, 'recibido');
  const x = (await cabo.pedir('/jornadas?cambios=' + antes)).datos;
  assert.deepEqual([x.filas, x.eliminadas], [[], [E.id]]);
  // Una marca que no lo es se rechaza con su motivo
  const mal = await cabo.pedir('/jornadas?cambios=ayer');
  assert.deepEqual([mal.estado, mal.datos.codigo], [400, 'CONSULTA_INVALIDA']);
});

/* LOS BOSQUES URBANOS (D371): el bosque de un árbol sale de su punto y dentro de uno no hay calle; la jornada se queda con el
   área de quien la abre; un área que es bosque planta sólo bajo Reforestación Urbana. */
test('bosques urbanos: el bosque lo deduce la base del punto, dentro no hay calle, la jornada guarda el área y el bosque sólo planta Reforestación Urbana', async () => {
  const c0 = (await admin.query("SELECT ST_Y(ST_PointOnSurface(geom))::numeric(9,6) AS lat, ST_X(ST_PointOnSurface(geom))::numeric(9,6) AS lng FROM srp.bosques WHERE id = 'bq-chapultepec'")).rows[0];
  assert.ok(c0, 'la base local necesita los bosques (11 a 13 de db/srp)');
  const centro = { lat: Number(c0.lat), lng: Number(c0.lng) };
  const t = await telefono(CABO);
  // La jornada abierta por una cuenta de SEDEMA se queda con su área; la de una institución de fuera, sin área
  const { J, A, version } = await conArbol(t, {}, { ...centro, bosque_id: 'bq-inventado', calle_estado: 'ok', calle: 'Calle inventada' });
  assert.equal(J.area_id, 'a-sia');
  assert.equal((await (await telefono(EXTERNO)).una('jornada.crear', jornada({ programa_id: PROG_EMP }))).fila.area_id, null);
  // Una cuenta de una empresa que planta dentro de un bosque: el árbol se guarda y cuenta para el bosque, igual que el de cualquiera
  const ext = await conArbol(await telefono(EXTERNO), { programa_id: PROG_EMP }, centro);
  assert.deepEqual([ext.A.bosque_id, ext.A.calle_estado, ext.A.calle], ['bq-chapultepec', 'bosque', null]);
  // Dentro del bosque: el que dice la base, sin calle; lo que mande el teléfono no cuenta
  assert.deepEqual([A.bosque_id, A.calle_estado, A.calle, A.calle_clave, A.calle_distancia_m], ['bq-chapultepec', 'bosque', null, null, null]);
  // Corregir el punto a una calle fuera del bosque vuelve a calcular las dos cosas, y de regreso también
  const fuera = await t.una('registro.editar', { id: A.id, version, cambios: { ...EN_PARROQUIA, punto_origen: 'mapa', gps_precision_m: null } });
  assert.deepEqual([fuera.fila.bosque_id, fuera.fila.calle_estado, fuera.fila.calle], [null, 'ok', 'Calle Parroquia']);
  const dentro = await t.una('registro.editar', { id: A.id, version: fuera.version, cambios: { ...centro, punto_origen: 'mapa' } });
  assert.deepEqual([dentro.fila.bosque_id, dentro.fila.calle_estado, dentro.fila.calle], ['bq-chapultepec', 'bosque', null]);
  // El punto en el borde cuenta como dentro; y recalcular las calles no le pone calle a un árbol de bosque
  const borde = (await admin.query("SELECT ST_Y(v)::numeric(9,6) AS lat, ST_X(v)::numeric(9,6) AS lng FROM (SELECT (ST_DumpPoints(ST_Boundary(geom))).geom v FROM srp.bosques WHERE id = 'bq-san-juan-de-aragon') z LIMIT 1")).rows[0];
  assert.equal((await admin.query('SELECT srp.bosque($1, $2) AS b', [borde.lat, borde.lng])).rows[0].b, 'bq-san-juan-de-aragon');
  await admin.query("UPDATE srp.plantaciones SET calle_version = '0.9.0' WHERE id = $1", [A.id]);
  await admin.query('CALL srp.recalcular_calles()');
  assert.deepEqual((await admin.query('SELECT calle_estado, calle FROM srp.plantaciones WHERE id = $1', [A.id])).rows[0], { calle_estado: 'bosque', calle: null });
  // La base no admite un árbol «bosque» sin bosque, ni con calle
  await assert.rejects(admin.query("UPDATE srp.plantaciones SET bosque_id = NULL WHERE id = $1", [A.id]), (e) => e.code === '23514');
  await assert.rejects(admin.query("UPDATE srp.plantaciones SET calle = 'Una calle' WHERE id = $1", [A.id]), (e) => e.code === '23514');
  // Un área que es un bosque planta sólo bajo Reforestación Urbana
  const REFOR = 'p-refor';
  const creoRefor = (await admin.query(`INSERT INTO srp.programas VALUES ($1, 'REFOR_URBANA', 'Reforestación Urbana', true, NULL, now(), NULL, NULL, '{}') ON CONFLICT DO NOTHING`, [REFOR])).rowCount === 1;
  await admin.query("UPDATE srp.areas SET bosque_id = 'bq-chapultepec' WHERE id = 'a-sia'");
  try {
    const otro = await t.una('jornada.crear', jornada());
    assert.equal(otro.estado, 'rechazado', 'otro programa no');
    assert.equal(otro.errores[0][0], 'programa_id');
    const bien = await t.una('jornada.crear', jornada({ programa_id: REFOR }));
    assert.equal(bien.estado, 'recibido', JSON.stringify(bien));
  } finally {
    await admin.query("UPDATE srp.areas SET bosque_id = NULL WHERE id = 'a-sia'");
    if (creoRefor) creoReforParaLimpiar = REFOR;
  }
});
