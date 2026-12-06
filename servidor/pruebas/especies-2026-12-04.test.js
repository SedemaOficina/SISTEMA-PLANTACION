/* EL GUION DEL CATÁLOGO DE ESPECIES DEL 04-12-2026 (db/srp/especies-2026-12-04.sql), el que se corre en el SIA después
   del vaciado: sin una cuenta de la Administración global no toca nada; con ella deja las once especies igual que el
   catálogo de la aplicación, cada cambio con su renglón en la bitácora a nombre de esa cuenta; correrlo otra vez no
   cambia nada; si encuentra algo que no espera, se detiene sin tocar nada. Corre contra la base local: pone las once
   especies como están hoy en el SIA (las del libro del 05-10-2026) y al terminar la vuelve a cargar. */
import { test, before, after } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { conectar, RAIZ, SQL } from './apoyo.js';
import { delaApp } from '../datos-arranque.js';

const rehacer = () => execFileSync(process.execPath, [path.join(RAIZ, 'servidor', 'cargar.js'), 'rehacer'], { stdio: 'ignore' });
const CATALOGO = delaApp('assets/catalogos/catalogo-especies.js').CATALOGO_ESPECIES.especies;
const NUEVAS = ['ESP-0080', 'ESP-0081', 'ESP-0082', 'ESP-0083'];
// Las siete como estaban en el libro del 05-10-2026, que es como están en el SIA
const ANTES = {
  'ESP-0003': ['Bauhinia variegata', 'Pata de vaca asiática, Orquídea de pobre', '53076ANGIO', 188780],
  'ESP-0015': ['Citrus x aurantiifolia', 'Lima chichona, Limón agrio, Limón liso, Limón real, Lima de castilla', '35131ANGIO', 170941],
  'ESP-0032': ['Cupressus lusitanica', 'Ciprés mexicano, Ciprés, Cedro, Tascate', '19282GIMNO', 155213],
  'ESP-0033': ['Cupressus macrocarpa', 'Ciprés Monterrey, Ciprés, Macrocarpa', '35817GIMNO', 171613],
  'ESP-0045': ['Melaleuca citrina', 'Escobillón rojo, Escobillón australiano, Escobillón rojo australiano, Cepillo limpia botellas', '232294ANGIO', 232294],
  'ESP-0074': ['Vachellia farnesiana', 'Espino blanco, Aroma, Huizache blanco, Acacia', '19170ANGIO', 155101],
  'ESP-0077': ['Rhaphiolepis bibas', 'Níspero japonés', '279829ANGIO', 279829],
};
const CAMPOS = ['nombre', 'nombre_cientifico', 'otros_nombres_comunes', 'tipo_distribucion', 'formadecrecimiento', 'paleta_vegetal',
  'fruto_comestible', 'id_snib', 'id_enciclovida', 'activo'];
let c, admin, cabo;

/* El guion como lo corre psql con «-v cuenta=…»: sin sus órdenes de psql (las líneas que empiezan con «\» y la rama de
   cuando falta la variable, que psql salta si viene) y con la cuenta dada, o ninguna */
async function correr(cuenta) {
  const sql = fs.readFileSync(path.join(SQL, 'especies-2026-12-04.sql'), 'utf8')
    .replace(/^\\else\n[\s\S]*?^\\endif\n/m, '').split('\n').filter(l => !l.trim().startsWith('\\')).join('\n')
    .replace(":'cuenta'", cuenta == null ? 'NULL' : "'" + String(cuenta).replace(/'/g, "''") + "'");
  try {
    return await c.query(sql);
  } catch (e) {
    await c.query('ROLLBACK').catch(() => {});
    throw e;
  }
}

// Las once como están hoy en el SIA: las siete con su nombre de antes y sin las cuatro altas
async function comoEnElSia() {
  await c.query('DELETE FROM srp.especies WHERE id = ANY($1)', [NUEVAS]);
  for (const [id, [cientifico, otros, snib, enciclovida]] of Object.entries(ANTES)) {
    await c.query(`UPDATE srp.especies SET nombre_cientifico = $2, otros_nombres_comunes = $3, id_snib = $4, id_enciclovida = $5,
      editado_por_id = NULL, fecha_ultima_edicion = NULL WHERE id = $1`, [id, cientifico, otros, snib, enciclovida]);
  }
}

const especies = async () => (await c.query(`SELECT ${CAMPOS.join(', ')}, id, creado_por_id, editado_por_id FROM srp.especies ORDER BY id`)).rows;
const bitacora = async () => (await c.query(`SELECT usuario_id, usuario_nombre, perfil, accion, entidad_id, detalle FROM srp.bitacora
  WHERE entidad = 'catalogo' AND entidad_id ~ '^ESP-' ORDER BY fecha, entidad_id`)).rows;

before(async () => {
  c = await conectar();
  if (!Number((await c.query("SELECT count(*) AS n FROM srp.usuarios WHERE perfil = 'ADMIN' AND activo")).rows[0].n)) {
    await c.end(); rehacer(); c = await conectar();
  }
  admin = (await c.query("SELECT id, correo, nombre_completo FROM srp.usuarios WHERE perfil = 'ADMIN' AND activo ORDER BY correo LIMIT 1")).rows[0];
  cabo = (await c.query("SELECT correo FROM srp.usuarios WHERE perfil = 'CABO' AND activo ORDER BY correo LIMIT 1")).rows[0];
  await comoEnElSia();
});
after(async () => {
  await c.end();
  rehacer();
});

test('sin cuenta, o con una que no es de la Administración global, no cambia nada', async () => {
  const antes = [await especies(), await bitacora()];
  await assert.rejects(correr(null), /no es una cuenta activa de la Administración global/);
  await assert.rejects(correr('nadie@ejemplo.mx'), /no es una cuenta activa de la Administración global/);
  await assert.rejects(correr(cabo.correo), /no es una cuenta activa de la Administración global/);
  assert.deepEqual([await especies(), await bitacora()], antes);
});

test('deja todo el catálogo igual que el de la aplicación, con cada cambio en la bitácora a nombre de la cuenta', async () => {
  const bitacoraAntes = (await bitacora()).length;
  await correr(admin.correo.toUpperCase() + ' ');   // el correo se toma sin mayúsculas ni espacios
  const filas = await especies();
  assert.equal(filas.length, CATALOGO.length);
  assert.equal(filas.length, 83);
  for (const e of CATALOGO) {
    const f = filas.find(x => x.id === e.id);
    assert.deepEqual(CAMPOS.map(k => f[k]), CAMPOS.map(k => (k === 'id_snib' ? e[k] || null : e[k])), e.id);
  }
  const de = id => filas.find(x => x.id === id);
  assert.ok(Object.keys(ANTES).every(id => de(id).editado_por_id === admin.id), 'las siete quedan editadas por la cuenta');
  assert.ok(NUEVAS.every(id => de(id).creado_por_id === admin.id), 'las cuatro quedan dadas de alta por la cuenta');
  const nuevos = (await bitacora()).slice(bitacoraAntes);
  assert.deepEqual(nuevos.map(b => [b.accion, b.entidad_id, b.detalle]), [
    ['EDITADO', 'ESP-0003', 'Campos: nombre_cientifico, id_snib, id_enciclovida'],
    ['EDITADO', 'ESP-0015', 'Campos: nombre_cientifico, otros_nombres_comunes, id_snib, id_enciclovida'],
    ['EDITADO', 'ESP-0032', 'Campos: nombre_cientifico'],
    ['EDITADO', 'ESP-0033', 'Campos: nombre_cientifico'],
    ['EDITADO', 'ESP-0045', 'Campos: nombre_cientifico, id_snib, id_enciclovida'],
    ['EDITADO', 'ESP-0074', 'Campos: nombre_cientifico'],
    ['EDITADO', 'ESP-0077', 'Campos: nombre_cientifico'],
    ['CREADO', 'ESP-0080', 'especie ESP-0080'],
    ['CREADO', 'ESP-0081', 'especie ESP-0081'],
    ['CREADO', 'ESP-0082', 'especie ESP-0082'],
    ['CREADO', 'ESP-0083', 'especie ESP-0083'],
  ]);
  assert.ok(nuevos.every(b => b.usuario_id === admin.id && b.usuario_nombre === admin.nombre_completo && b.perfil === 'ADMIN'));
});

test('correrlo otra vez no cambia nada', async () => {
  const antes = [await especies(), await bitacora()];
  await correr(admin.correo);
  assert.deepEqual([await especies(), await bitacora()], antes);
});

test('si una clave nueva ya está ocupada, o una especie no dice lo que se espera, se detiene sin tocar nada', async () => {
  await comoEnElSia();
  await c.query(`INSERT INTO srp.especies (id, clave, nombre, activo, creado_por_id, fecha_creacion, nombre_cientifico, otros_nombres_comunes,
    tipo_distribucion, formadecrecimiento, paleta_vegetal, fruto_comestible) VALUES ('ESP-0080', 'ESP-0080', 'Especie de prueba', true, $1, now(),
    'Genus prueba', '', 'Exótica', '', 'No', 'Por determinar')`, [admin.id]);
  let antes = [await especies(), await bitacora()];
  await assert.rejects(correr(admin.correo), /la clave ESP-0080 ya es de «Especie de prueba» \(Genus prueba\)/);
  assert.deepEqual([await especies(), await bitacora()], antes);
  await c.query("DELETE FROM srp.especies WHERE id = 'ESP-0080'");
  await c.query("UPDATE srp.especies SET nombre_cientifico = 'Cupressus otra' WHERE id = 'ESP-0032'");
  antes = [await especies(), await bitacora()];
  await assert.rejects(correr(admin.correo), /ESP-0032 es «Cedro blanco» \(Cupressus otra\), y este guion espera «Cedro blanco» \(Cupressus lusitanica\)/);
  assert.deepEqual([await especies(), await bitacora()], antes);
  await c.query("UPDATE srp.especies SET nombre_cientifico = 'Cupressus lusitanica' WHERE id = 'ESP-0032'");
  await c.query("UPDATE srp.especies SET nombre = 'Parota' WHERE id = 'ESP-0050'");
  antes = [await especies(), await bitacora()];
  await assert.rejects(correr(admin.correo), /ESP-0083 sería «Parota» \(Enterolobium cyclocarpum\), pero ese nombre ya lo tiene ESP-0050/);
  assert.deepEqual([await especies(), await bitacora()], antes);
});
