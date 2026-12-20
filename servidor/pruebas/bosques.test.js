/* LOS BOSQUES URBANOS, EN DOS LUGARES: la base (srp.bosque, srp.calle) y la versión de prueba de la aplicación (js/derivacion.js
   bosqueDe, con assets/capas/capa-bosques.js) deben dar lo mismo en todo punto. Se prueba en los 13 polígonos: un punto dentro,
   un vértice del borde, uno a 5 m adentro y uno a 5 m afuera. Los puntos los pone la base, redondeados a seis decimales como
   viajan del teléfono. Corre contra la base local de desarrollo y no escribe nada. */
import { test, before, after } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { conectar, RAIZ } from './apoyo.js';

let c;
before(async () => { c = await conectar(); });
after(async () => { await c.end(); });

// La aplicación sin pantalla: el cruce punto-en-polígono, la capa de bosques y la derivación, tal cual
function aplicacion() {
  const ctx = { console };
  ctx.window = ctx;
  vm.createContext(ctx);
  for (const f of ['vendor/turf-pip.min.js', 'assets/capas/capa-bosques.js', 'js/derivacion.js']) vm.runInContext(fs.readFileSync(path.join(RAIZ, f), 'utf8'), ctx, { filename: f });
  return ctx.SRP;
}

test('la capa de la aplicación trae los mismos 13 bosques y las mismas coordenadas que la base', async () => {
  const SRP = JSON.parse(JSON.stringify({ CAPAS: aplicacion().CAPAS }));
  const base = (await c.query('SELECT id, clave, nombre, ST_AsGeoJSON(geom, 6) AS g FROM srp.bosques ORDER BY id')).rows;
  const capa = SRP.CAPAS.bosques.geojson.features.map((f) => f.properties).sort((a, b) => (a.id < b.id ? -1 : 1));
  assert.deepEqual(base.map(({ id, clave, nombre }) => ({ id, clave, nombre })), capa);
  const version = (await c.query("SELECT version FROM srp.capas WHERE nombre = 'bosques'")).rows[0].version;
  assert.equal(SRP.CAPAS.bosques.meta.version, version);
  for (const f of SRP.CAPAS.bosques.geojson.features) {
    const g = JSON.parse(base.find((b) => b.id === f.properties.id).g);
    assert.deepEqual(f.geometry.coordinates, g.coordinates, f.properties.id);
  }
});

test('el bosque y la calle de un punto son los mismos en la base y en la versión de prueba: dentro, en el borde, a 5 m adentro y a 5 m afuera', async () => {
  const SRP = aplicacion();
  const { rows } = await c.query(`
    WITH b AS (SELECT id, geom, geom::geography AS geo FROM srp.bosques),
    p AS (
      SELECT id, 'centro' AS donde, ST_PointOnSurface(geom) AS pt FROM b
      UNION ALL SELECT id, 'borde', (ST_DumpPoints(ST_Boundary(geom))).geom FROM b
      UNION ALL SELECT id, 'a 5 m adentro', (ST_DumpPoints(ST_Boundary(ST_Buffer(geo, -5)::geometry))).geom FROM b
      UNION ALL SELECT id, 'a 5 m afuera', (ST_DumpPoints(ST_Boundary(ST_Buffer(geo, 5)::geometry))).geom FROM b)
    SELECT id AS esperado_de, donde, ST_Y(pt)::numeric(9,6) AS lat, ST_X(pt)::numeric(9,6) AS lng FROM p ORDER BY id, donde`);
  assert.ok(rows.length > 13 * 4, 'hay puntos de las cuatro clases');
  let enBorde = 0, dentro = 0, fuera = 0, distintos = [];
  for (const r of rows) {
    const lat = Number(r.lat), lng = Number(r.lng);
    const sql = (await c.query('SELECT srp.bosque($1, $2) AS b, (SELECT calle_estado FROM srp.calle($1, $2)) AS e', [r.lat, r.lng])).rows[0];
    const js = SRP.derivacion.bosqueDe(lat, lng);
    if ((js ? js.id : null) !== sql.b) distintos.push([r.esperado_de, r.donde, lat, lng, js && js.id, sql.b]);
    assert.equal(sql.e === 'bosque', sql.b !== null, 'la calle se apaga justo donde hay bosque: ' + r.donde);
    if (r.donde === 'borde') enBorde++; else if (r.donde === 'a 5 m adentro') dentro++; else if (r.donde === 'a 5 m afuera') fuera++;
  }
  assert.deepEqual(distintos, [], 'la base y la aplicación deben coincidir en cada punto');
  assert.ok(enBorde && dentro && fuera);
  // Dos casos claros, con nombre
  assert.equal(SRP.derivacion.bosqueDe(19.4326, -99.1332), null, 'el Zócalo no es un bosque');
  const centro = rows.find((r) => r.esperado_de === 'bq-chapultepec' && r.donde === 'centro');
  assert.equal(SRP.derivacion.bosqueDe(Number(centro.lat), Number(centro.lng)).id, 'bq-chapultepec');
  assert.equal(SRP.derivacion.nombreBosque('bq-chapultepec'), 'Bosque de Chapultepec (1a, 2a, 3a y 4a secciones)');
});

test('la cuenta del servicio sólo lee los bosques: no los crea, cambia ni borra', async () => {
  const p = async (t, privilegio) => (await c.query('SELECT has_table_privilege($1, $2, $3) AS si', ['srp_api', t, privilegio])).rows[0].si;
  assert.equal(await p('srp.bosques', 'SELECT'), true);
  for (const privilegio of ['INSERT', 'UPDATE', 'DELETE', 'TRUNCATE']) assert.equal(await p('srp.bosques', privilegio), false, privilegio + ' en srp.bosques');
  for (const f of ['srp.bosque(numeric,numeric)', 'srp.calle(numeric,numeric)']) {
    const r = await c.query("SELECT has_function_privilege('srp_api', to_regprocedure($1), 'EXECUTE') AS si", [f]);
    assert.equal(r.rows[0].si, true, f);
  }
});
