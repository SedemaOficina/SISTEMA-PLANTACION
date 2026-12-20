/* EL ESQUEMA srp: se crea y se destruye en limpio, sus tablas son las del diccionario de datos, sus
   reglas rechazan lo inválido y la cuenta del servicio, srp_api, tiene sólo los permisos que necesita,
   con territorio de sólo lectura.
   Corre contra la base local de desarrollo: al empezar la deja sin el esquema y al terminar lo vuelve a
   instalar y a cargar con lo que haya (npm run cargar -- rehacer). */
import { test, before, after } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { execFileSync, spawnSync } from 'node:child_process';
import { conectar, instalar, destruir, codigoDeError, RAIZ } from './apoyo.js';
import { verificar } from '../dist/independiente.js';
import { sqlDeArranque } from '../datos-arranque.js';

const ESQUEMA = JSON.parse(fs.readFileSync(path.join(RAIZ, 'datos', 'esquema.json'), 'utf8'));
const PROPIAS_DEL_SERVIDOR = ['bitacora_acceso', 'bosques', 'capa_prioritarias', 'capas', 'cargas', 'credenciales', 'duplicados', 'folio_secuencias', 'folios', 'fotografias', 'migraciones', 'parametros', 'prioridades', 'sello', 'sesiones'];
const PERMISO_DENEGADO = '42501', VIOLA_CHECK = '23514', VIOLA_FORANEA = '23503', VIOLA_UNICO = '23505', LO_IMPIDE_UN_DISPARADOR = 'P0001';

// El tipo del diccionario como lo escribe PostgreSQL (format_type)
function tipoPg(t) {
  const lista = t.endsWith('[]'), base = lista ? t.slice(0, -2) : t;
  if (t === 'objeto[]') return 'jsonb';
  const m = base.match(/^(\w+)(\(.+\))?$/);
  const nombre = { varchar: 'character varying', char: 'character', timestamptz: 'timestamp with time zone' }[m[1]] || m[1];
  return nombre + (m[2] || '') + (lista ? '[]' : '');
}

let c;
before(async () => {
  c = await conectar();
  await destruir(c);
});
after(async () => {
  try {
    await c.query('ROLLBACK').catch(() => {});
  } finally {
    await c.end();
  }
  execFileSync(process.execPath, [path.join(RAIZ, 'servidor', 'cargar.js'), 'rehacer'], { stdio: 'ignore' });
});

test('la instalación crea el esquema completo en una sola transacción', async () => {
  await instalar(c);
  const { rows } = await c.query("SELECT tablename, tableowner = current_user AS de_quien_instala FROM pg_tables WHERE schemaname = 'srp' ORDER BY tablename");
  const esperadas = Object.keys(ESQUEMA.tablas).concat(PROPIAS_DEL_SERVIDOR).sort();
  assert.deepEqual(rows.map(r => r.tablename), esperadas);
  assert.ok(rows.every(r => r.de_quien_instala), 'todas las tablas son de quien instala, como en el SIA');
});

test('cada tabla tiene los campos del diccionario, en su orden, con su tipo y sus nulos', async () => {
  for (const [tabla, info] of Object.entries(ESQUEMA.tablas)) {
    const { rows } = await c.query(
      `SELECT a.attname AS campo, format_type(a.atttypid, a.atttypmod) AS tipo, NOT a.attnotnull AS nulo
         FROM pg_attribute a WHERE a.attrelid = $1::regclass AND a.attnum > 0 AND NOT a.attisdropped ORDER BY a.attnum`, ['srp.' + tabla]);
    assert.deepEqual(rows, info.campos.map(x => ({ campo: x.campo, tipo: tipoPg(x.tipo), nulo: x.nulo })), 'tabla ' + tabla);
  }
});

test('quedan anotadas las versiones 1 (instalación) y 2 (bosques) y una segunda instalación falla sin dejar nada a medias', async () => {
  const v = await c.query('SELECT version FROM srp.migraciones');
  assert.deepEqual(v.rows, [{ version: 1 }, { version: 2 }]);
  await assert.rejects(instalar(c), /ya está instalado/);
  const n = await c.query("SELECT count(*)::int AS n FROM pg_tables WHERE schemaname = 'srp'");
  assert.equal(n.rows[0].n, Object.keys(ESQUEMA.tablas).length + PROPIAS_DEL_SERVIDOR.length);
});

test('la cuenta del servicio no tiene ningún permiso directo fuera de srp, y lee territorio por su rol de grupo', async () => {
  const r = await c.query(`SELECT
    (SELECT count(*) FROM information_schema.role_table_grants WHERE grantee = 'srp_api' AND table_schema <> 'srp')::int AS fuera,
    (SELECT rolinherit FROM pg_roles WHERE rolname = 'srp_api') AS hereda,
    (SELECT rolsuper OR rolcreaterole OR rolcreatedb FROM pg_roles WHERE rolname = 'srp_api') AS privilegiada,
    pg_has_role('srp_api', 'territorio_lectura', 'MEMBER') AS lee_territorio,
    (SELECT 'statement_timeout=50s' = ANY(rolconfig) FROM pg_roles WHERE rolname = 'srp_api') AS consultas_con_tope`);
  assert.deepEqual(r.rows[0], { fuera: 0, hereda: true, privilegiada: false, lee_territorio: true, consultas_con_tope: true });
});

test('la cuenta del servicio sólo opera datos; la bitácora sólo crece', async () => {
  await c.query('GRANT srp_api TO CURRENT_USER WITH INHERIT FALSE, SET TRUE');
  await c.query('BEGIN');
  await c.query('SET LOCAL ROLE srp_api');
  const ahora = new Date().toISOString();
  const admin = '00000000-0000-4000-8000-000000000001';
  // Una cadena completa: institución, cuenta, catálogos, jornada y árbol
  await c.query("INSERT INTO srp.instituciones VALUES ('o-sedema', 'SEDEMA', 'Secretaría del Medio Ambiente', true, NULL, $1, NULL, NULL, 'Gobierno de la CDMX')", [ahora]);
  await c.query("INSERT INTO srp.areas VALUES ('a-sia', 'SIA', 'Sistema de Información Ambiental', true, NULL, $1, NULL, NULL)", [ahora]);
  await c.query("INSERT INTO srp.usuarios VALUES ($1, 'administracion@ejemplo.local', 'Administración Ejemplo', 'o-sedema', 'a-sia', 'Administración global', 'ADMIN', true, $2, $1, NULL, NULL)", [admin, ahora]);
  await c.query("INSERT INTO srp.programas VALUES ('p-refor', 'REFORESTACION_URBANA', 'Reforestación Urbana', true, NULL, $1, NULL, NULL, '{Alcaldía}')", [ahora]);
  await c.query("INSERT INTO srp.especies VALUES ('ESP-0029', 'ESP-0029', 'Fresno', true, NULL, $1, NULL, NULL, 'Fraxinus uhdei', '', 'Nativa', 'Árbol', 'Sí', 'No', NULL, NULL)", [ahora]);
  const jornada = '00000000-0000-4000-8000-0000000000a1';
  await c.query(`INSERT INTO srp.jornadas VALUES ($1, 'Jornada de prueba', '', 'p-refor', NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, '2026-10-05', '', $2,
    'o-sedema', 'abierta', $3, NULL, NULL, NULL, '[]', NULL, '', '', NULL, NULL, 10, '{}', NULL, NULL, '', '', '', '', '', '', '', NULL, '')`, [jornada, admin, ahora]);
  const arbol = (id, extra = {}) => {
    const v = Object.assign({ especie_id: 'ESP-0029', especie_otra: '', folio: null, estatus: 'activo', sustituye_id: null, sustituido_por_id: null, motivo: null }, extra);
    return c.query(`INSERT INTO srp.plantaciones VALUES ($1, $2, $3, 19.432600, -99.133200, 'gps', 5, $4, $5, $6, NULL, NULL, NULL, NULL, NULL, NULL, NULL,
      'p-refor', '2026-10-05', $7, $8, $9, '', $10, 'suelo', '', NULL, NULL, $11, NULL, NULL)`,
      [id, v.estatus, admin, v.folio, v.especie_id, v.especie_otra, jornada, v.sustituye_id, v.motivo, v.sustituido_por_id, ahora]);
  };
  await arbol('00000000-0000-4000-8000-0000000000b1', { folio: 'CUH-001-00001' });
  await c.query("INSERT INTO srp.bitacora VALUES (gen_random_uuid(), $1, $2, 'Administración Ejemplo', 'ADMIN', 'CREADO', 'plantacion', 'x', '')", [ahora, admin]);

  // Un árbol perdido y su sustituto se señalan entre sí: se escriben juntos y se comprueban al confirmar
  await c.query('SET CONSTRAINTS ALL DEFERRED');
  await arbol('00000000-0000-4000-8000-0000000000b2', { estatus: 'sustituido', sustituido_por_id: '00000000-0000-4000-8000-0000000000b3' });
  await arbol('00000000-0000-4000-8000-0000000000b3', { sustituye_id: '00000000-0000-4000-8000-0000000000b2', motivo: 'ROBO' });
  await c.query('SET CONSTRAINTS ALL IMMEDIATE');

  // Las reglas rechazan lo inválido
  assert.equal(await codigoDeError(c, "UPDATE srp.plantaciones SET estatus = 'perdido'"), VIOLA_CHECK, 'estatus fuera de la lista');
  assert.equal(await codigoDeError(c, "UPDATE srp.plantaciones SET folio = 'CUH-1-1' WHERE folio IS NULL"), VIOLA_CHECK, 'folio con otro formato');
  assert.equal(await codigoDeError(c, "UPDATE srp.plantaciones SET especie_id = NULL, especie_otra = ''"), VIOLA_CHECK, 'sin especie ni especie escrita');
  assert.equal(await codigoDeError(c, "UPDATE srp.plantaciones SET especie_id = 'ESP-9999'"), VIOLA_FORANEA, 'especie que no existe');
  assert.equal(await codigoDeError(c, "UPDATE srp.plantaciones SET motivo_sustitucion = 'OTRO' WHERE sustituye_id IS NOT NULL"), VIOLA_CHECK, 'motivo OTRO sin escribirlo');
  assert.equal(await codigoDeError(c, "UPDATE srp.jornadas SET hora = '25:00'"), VIOLA_CHECK, 'hora inválida');
  assert.equal(await codigoDeError(c, "UPDATE srp.jornadas SET hora = '14:30'"), null, 'hora válida');
  assert.equal(await codigoDeError(c, "UPDATE srp.jornadas SET arboles_previstos = 0"), VIOLA_CHECK, 'cero árboles previstos');
  assert.equal(await codigoDeError(c, "UPDATE srp.usuarios SET correo = 'Mayusculas@ejemplo.local'"), VIOLA_CHECK, 'correo con mayúsculas');
  assert.equal(await codigoDeError(c, "UPDATE srp.programas SET tipos_organizacion = '{Cooperativa}'"), VIOLA_CHECK, 'tipo de institución inexistente');
  assert.equal(await codigoDeError(c, "UPDATE srp.especies SET paleta_vegetal = 'Tal vez'"), VIOLA_CHECK, 'paleta vegetal fuera de la lista');
  assert.equal(await codigoDeError(c, "INSERT INTO srp.areas VALUES ('a-otra', 'SIA', 'Otra', true, NULL, now(), NULL, NULL)"), VIOLA_UNICO, 'clave repetida');
  assert.equal(await codigoDeError(c, "DELETE FROM srp.especies WHERE id = 'ESP-0029'"), VIOLA_FORANEA, 'una especie en uso no se elimina');

  // Un folio no cambia ni se anula; lo que se congela con él sólo se agrega, y una celda no pasa de 99,999
  const folio = "INSERT INTO srp.folios (plantacion_id, folio, folio_uga, folio_capa_version, folio_lat, folio_lng) VALUES ('00000000-0000-4000-8000-0000000000b1', 'CUH-001-00001', 'CUH-001', 'uga=x', 19.4326, -99.1332)";
  assert.equal(await codigoDeError(c, folio), null, 'registrar un folio');
  assert.equal(await codigoDeError(c, "UPDATE srp.plantaciones SET folio = NULL WHERE folio IS NOT NULL"), LO_IMPIDE_UN_DISPARADOR, 'anular un folio');
  assert.equal(await codigoDeError(c, "UPDATE srp.plantaciones SET folio = 'CUH-001-00002' WHERE folio IS NOT NULL"), LO_IMPIDE_UN_DISPARADOR, 'cambiar un folio');
  assert.equal(await codigoDeError(c, 'UPDATE srp.folios SET folio_lat = 0'), PERMISO_DENEGADO, 'editar lo congelado');
  assert.equal(await codigoDeError(c, 'DELETE FROM srp.folios'), PERMISO_DENEGADO, 'borrar un folio');
  assert.equal(await codigoDeError(c, "INSERT INTO srp.folio_secuencias VALUES ('CUH-001', 100000)"), VIOLA_CHECK, 'pasar del tope de la celda');
  // El registro de una fotografía sólo se agrega: no se cambia ni se borra
  assert.equal(await codigoDeError(c, "INSERT INTO srp.fotografias (id, plantacion_id, tipo, bytes, sha256, recibida_por_id) VALUES (gen_random_uuid(), '00000000-0000-4000-8000-0000000000b1', 'image/jpeg', 10, repeat('a', 64), $1)", [admin]), null, 'registrar una fotografía');
  assert.equal(await codigoDeError(c, "INSERT INTO srp.fotografias (id, plantacion_id, tipo, bytes, sha256, recibida_por_id) VALUES (gen_random_uuid(), '00000000-0000-4000-8000-0000000000b1', 'image/gif', 10, repeat('a', 64), $1)", [admin]), VIOLA_CHECK, 'una imagen de otro tipo');
  assert.equal(await codigoDeError(c, 'UPDATE srp.fotografias SET bytes = 1'), PERMISO_DENEGADO, 'cambiar el registro de una fotografía');
  assert.equal(await codigoDeError(c, 'DELETE FROM srp.fotografias'), PERMISO_DENEGADO, 'borrar el registro de una fotografía');
  assert.equal(await codigoDeError(c, 'DELETE FROM srp.cargas'), PERMISO_DENEGADO, 'borrar un lote de carga masiva');

  // Lo que la cuenta del servicio no puede hacer
  assert.equal(await codigoDeError(c, "UPDATE srp.bitacora SET detalle = 'cambiado'"), PERMISO_DENEGADO, 'editar la bitácora');
  assert.equal(await codigoDeError(c, 'DELETE FROM srp.bitacora'), PERMISO_DENEGADO, 'borrar la bitácora');
  assert.equal(await codigoDeError(c, "INSERT INTO srp.bitacora_acceso (evento, usuario_id, ip, agente) VALUES ('ENTRADA', $1, '127.0.0.1', 'Prueba')", [admin]), null, 'anotar una entrada');
  assert.equal(await codigoDeError(c, "UPDATE srp.bitacora_acceso SET evento = 'SALIDA'"), PERMISO_DENEGADO, 'editar el registro de entradas');
  assert.equal(await codigoDeError(c, 'DELETE FROM srp.bitacora_acceso'), PERMISO_DENEGADO, 'borrar el registro de entradas');
  assert.equal(await codigoDeError(c, 'TRUNCATE srp.plantaciones'), PERMISO_DENEGADO, 'vaciar una tabla');
  assert.equal(await codigoDeError(c, 'DELETE FROM srp.plantaciones'), PERMISO_DENEGADO, 'borrar un árbol: se marca eliminado');
  assert.equal(await codigoDeError(c, 'DELETE FROM srp.sesiones'), PERMISO_DENEGADO, 'borrar sesiones: se cierran');
  assert.equal(await codigoDeError(c, 'DELETE FROM srp.credenciales'), PERMISO_DENEGADO, 'borrar contraseñas');
  assert.equal(await codigoDeError(c, 'CREATE TABLE srp.otra (x int)'), PERMISO_DENEGADO, 'crear tablas');
  assert.equal(await codigoDeError(c, 'DROP TABLE srp.plantaciones'), PERMISO_DENEGADO, 'borrar tablas');
  assert.equal(await codigoDeError(c, 'ALTER TABLE srp.plantaciones ADD COLUMN x int'), PERMISO_DENEGADO, 'cambiar tablas');
  assert.equal(await codigoDeError(c, "INSERT INTO srp.migraciones VALUES (2, 'x')"), PERMISO_DENEGADO, 'anotar versiones');
  assert.equal(await codigoDeError(c, 'CREATE TABLE public.otra (x int)'), PERMISO_DENEGADO, 'crear tablas fuera del esquema');

  // territorio se lee y se usa para derivar, pero no se escribe
  assert.equal(await codigoDeError(c, 'SELECT count(*) FROM territorio.alcaldia'), null, 'leer territorio');
  assert.equal(await codigoDeError(c, 'SELECT * FROM srp.derivar(19.4326, -99.1332)'), null, 'derivar sobre territorio');
  assert.equal(await codigoDeError(c, "UPDATE territorio.alcaldia SET nombre = 'x'"), PERMISO_DENEGADO, 'escribir en territorio');
  assert.equal(await codigoDeError(c, 'DELETE FROM territorio.colonias_iecm_2022'), PERMISO_DENEGADO, 'borrar en territorio');
  assert.equal(await codigoDeError(c, 'DELETE FROM srp.capa_prioritarias'), PERMISO_DENEGADO, 'cambiar la capa propia');
  await c.query('ROLLBACK');
  await c.query('REVOKE srp_api FROM CURRENT_USER');
});

test('al eliminar una cuenta sin registros se van su contraseña y sus sesiones, también cuando la elimina la cuenta del servicio', async () => {
  await c.query('GRANT srp_api TO CURRENT_USER WITH INHERIT FALSE, SET TRUE');
  await c.query('BEGIN');
  const id = '00000000-0000-4000-8000-000000000002';
  await c.query("INSERT INTO srp.instituciones VALUES ('o-x', 'X', 'Institución X', true, NULL, now(), NULL, NULL, 'Empresa privada')");
  await c.query("INSERT INTO srp.usuarios VALUES ($1, 'cabo@ejemplo.local', 'Cabo Ejemplo', 'o-x', NULL, 'Cabo', 'CABO', true, now(), $1, NULL, NULL)", [id]);
  await c.query("INSERT INTO srp.credenciales VALUES ($1, 'scrypt$x', true, now() + interval '1 day', 0, NULL, now(), $1)", [id]);
  await c.query("INSERT INTO srp.sesiones (testigo_resumen, usuario_id, expira_en) VALUES (repeat('a', 64), $1, now() + interval '1 day')", [id]);
  assert.equal(await codigoDeError(c, "INSERT INTO srp.sesiones (testigo_resumen, usuario_id, expira_en) VALUES ('no-es-un-resumen', $1, now())", [id]), VIOLA_CHECK, 'el resumen del testigo es sha256 en hexadecimal');
  assert.equal(await codigoDeError(c, "UPDATE srp.sesiones SET cerrada_en = now()"), VIOLA_CHECK, 'una sesión cerrada dice por qué');
  // srp_api no borra contraseñas ni sesiones, pero al borrar la cuenta la base se las lleva
  await c.query('SET LOCAL ROLE srp_api');
  await c.query('DELETE FROM srp.usuarios WHERE id = $1', [id]);
  await c.query('RESET ROLE');
  const r = await c.query('SELECT (SELECT count(*) FROM srp.credenciales)::int + (SELECT count(*) FROM srp.sesiones)::int AS n');
  assert.equal(r.rows[0].n, 0);
  await c.query('ROLLBACK');
  await c.query('REVOKE srp_api FROM CURRENT_USER');
});

test('la primera cuenta se da con un guion que sólo imprime el SQL; la contraseña no toca la base, y no se da dos veces', async () => {
  const guion = path.join(RAIZ, 'servidor', 'deploy', 'srp-cuenta-inicial.mjs');
  const correr = () => {
    const r = spawnSync(process.execPath, [guion, 'Primera.Admin@Ejemplo.Local', 'Primera  Administración', 'Coordinación del SIA'], { encoding: 'utf8' });
    return { sql: r.stdout, temporal: (r.stderr.match(/: ([a-z2-9]{4}-[a-z2-9]{4}-[a-z2-9]{4})$/m) || [])[1] };
  };
  const { sql, temporal } = correr();
  assert.ok(temporal, 'la temporal sale por la salida de errores');
  assert.ok(!sql.includes(temporal), 'el SQL lleva el resumen, nunca la contraseña');
  await c.query(sql);
  const u = (await c.query("SELECT u.correo, u.nombre_completo, u.perfil, c.derivada, c.temporal, c.temporal_expira_en > now() + interval '71 hours' AS vence_en_72 FROM srp.usuarios u JOIN srp.credenciales c ON c.usuario_id = u.id WHERE u.perfil = 'ADMIN'")).rows;
  assert.equal(u.length, 1);
  assert.deepEqual([u[0].correo, u[0].nombre_completo, u[0].temporal, u[0].vence_en_72], ['primera.admin@ejemplo.local', 'Primera Administración', true, true]);
  assert.match(u[0].derivada, /^scrypt\$16384\$8\$1\$/);
  assert.equal(await verificar(temporal, u[0].derivada), true, 'el resumen corresponde a la temporal que se entrega');
  // Una segunda vez se niega, y no deja nada a medias
  await assert.rejects(c.query(correr().sql), /Ya hay una cuenta de Administración global/);
  await c.query('ROLLBACK');
  assert.equal((await c.query("SELECT count(*)::int AS n FROM srp.usuarios WHERE perfil = 'ADMIN'")).rows[0].n, 1);
});

test('los datos de arranque entran en la base recién instalada con un solo guion, y repetirlo no cambia nada', async () => {
  const csv = path.join(os.tmpdir(), 'srp-vehiculos-prueba.csv');
  fs.writeFileSync(csv, 'placa,modelo,tipo\nPRU 901,Ford,Pick up\n"PRU 902",Dodge,Estacas\n');
  const sql = sqlDeArranque({ vehiculos: csv });
  assert.ok(!/^\\/m.test(sql), 'sin órdenes de psql: también corre desde Node');
  const huella = async () => (await c.query(`SELECT md5(string_agg(t, '|' ORDER BY t)) AS h FROM (
    SELECT 'p' || x::text AS t FROM srp.programas x UNION ALL SELECT 'a' || x::text FROM srp.areas x
    UNION ALL SELECT 'i' || x::text FROM srp.instituciones x UNION ALL SELECT 's' || x::text FROM srp.solicitantes x
    UNION ALL SELECT 'e' || x::text FROM srp.especies x UNION ALL SELECT 'v' || x::text FROM srp.vehiculos x
    UNION ALL SELECT 'c' || id || ST_AsText(geom) FROM srp.capa_prioritarias UNION ALL SELECT 'k' || nombre || version || elementos FROM srp.capas) q`)).rows[0].h;
  await c.query(sql);
  const r = (await c.query(`SELECT
    (SELECT count(*) FROM srp.programas)::int AS programas, (SELECT count(*) FROM srp.areas)::int AS areas,
    (SELECT count(*) FROM srp.instituciones)::int AS instituciones, (SELECT count(*) FROM srp.instituciones WHERE NOT activo)::int AS inactivas,
    (SELECT count(*) FROM srp.instituciones WHERE tipo_organizacion = 'Alcaldía' AND NOT activo)::int AS alcaldias_inactivas,
    (SELECT count(*) FROM srp.solicitantes)::int AS solicitantes, (SELECT string_agg(id, ',' ORDER BY id) FROM srp.solicitantes WHERE activo) AS solicitantes_activos,
    (SELECT count(*) FROM srp.especies)::int AS especies, (SELECT string_agg(nombre, ',' ORDER BY nombre) FROM srp.vehiculos) AS vehiculos,
    (SELECT count(*) FROM srp.capa_prioritarias)::int AS colonias, (SELECT elementos FROM srp.capas WHERE nombre = 'prioritarias') AS capa,
    (SELECT tipos_organizacion FROM srp.programas WHERE id = 'p-centro') AS centro,
    (SELECT nombre FROM srp.instituciones WHERE id = 'o-sedema') AS sedema,
    (SELECT count(*) FROM srp.programas WHERE creado_por_id IS NOT NULL OR fecha_creacion < now() - interval '1 hour')::int AS con_autor`)).rows[0];
  assert.deepEqual(r, { programas: 7, areas: 4, instituciones: 21, inactivas: 16, alcaldias_inactivas: 16, solicitantes: 21,
    solicitantes_activos: 's-jefatura,s-oficina-secretaria,s-sobse', especies: 83, vehiculos: 'PRU 901,PRU 902', colonias: 2243, capa: 2243,
    centro: ['Gobierno de la CDMX'], sedema: 'Secretaría del Medio Ambiente (SEDEMA)', con_autor: 0 });
  // Cada colonia se ubica: la prioridad de un punto conocido sale de la capa recién cargada
  assert.ok((await c.query('SELECT prioridad FROM srp.prioridad(19.4326, -99.1332)')).rows.length === 1, 'la capa ubica un punto del Centro');
  const antes = await huella();
  await c.query(sql);
  assert.equal(await huella(), antes, 'la segunda vez no agrega ni cambia nada');
  fs.rmSync(csv);
});

test('las bitácoras sólo crecen: ni quien administra la base edita, borra o vacía la de cambios ni la de entradas', async () => {
  await c.query('BEGIN');
  await c.query("INSERT INTO srp.bitacora (id, fecha, usuario_id, usuario_nombre, perfil, accion, entidad, entidad_id, detalle) VALUES (gen_random_uuid(), now(), gen_random_uuid(), 'Prueba', 'ADMIN', 'CREADO', 'usuario', 'x', '')");
  await c.query("INSERT INTO srp.bitacora_acceso (evento, correo_intentado, ip, agente) VALUES ('ENTRADA_FALLIDA', 'nadie@ejemplo.local', '127.0.0.1', 'Prueba')");
  for (const tabla of ['srp.bitacora', 'srp.bitacora_acceso']) {
    const columna = tabla === 'srp.bitacora' ? 'detalle' : 'agente';
    assert.equal(await codigoDeError(c, `UPDATE ${tabla} SET ${columna} = 'cambiado'`), LO_IMPIDE_UN_DISPARADOR, 'editar ' + tabla);
    assert.equal(await codigoDeError(c, 'DELETE FROM ' + tabla), LO_IMPIDE_UN_DISPARADOR, 'borrar ' + tabla);
    assert.equal(await codigoDeError(c, 'TRUNCATE ' + tabla), LO_IMPIDE_UN_DISPARADOR, 'vaciar ' + tabla);
  }
  // El renglón es de una cuenta o de un correo intentado, no de los dos; el evento, uno de la lista
  assert.equal(await codigoDeError(c, "INSERT INTO srp.bitacora_acceso (evento) VALUES ('OTRO')"), VIOLA_CHECK, 'evento fuera de la lista');
  await c.query('ROLLBACK');
});

test('una cuenta que ya intentó entrar no se elimina: su registro de entradas la sostiene, y se desactiva', async () => {
  await c.query('BEGIN');
  const id = '00000000-0000-4000-8000-000000000003';
  await c.query("INSERT INTO srp.instituciones VALUES ('o-x', 'X', 'Institución X', true, NULL, now(), NULL, NULL, 'Empresa privada')");
  await c.query("INSERT INTO srp.usuarios VALUES ($1, 'entro@ejemplo.local', 'Cabo Que Entró', 'o-x', NULL, 'Cabo', 'CABO', true, now(), $1, NULL, NULL)", [id]);
  await c.query("INSERT INTO srp.bitacora_acceso (evento, usuario_id) VALUES ('ENTRADA', $1)", [id]);
  assert.equal(await codigoDeError(c, "INSERT INTO srp.bitacora_acceso (evento, usuario_id, correo_intentado) VALUES ('ENTRADA_FALLIDA', $1, 'entro@ejemplo.local')", [id]), VIOLA_CHECK, 'cuenta y correo a la vez');
  assert.equal(await codigoDeError(c, 'DELETE FROM srp.usuarios WHERE id = $1', [id]), VIOLA_FORANEA);
  await c.query('ROLLBACK');
});

test('las funciones del SRP llevan su ruta de búsqueda fija, sin la de quien instala; recalcular las calles es sólo de quien administra la base', async () => {
  const f = (await c.query("SELECT p.proname, p.prokind, p.proconfig FROM pg_proc p JOIN pg_namespace n ON n.oid = p.pronamespace WHERE n.nspname = 'srp' ORDER BY 1")).rows;
  const rutas = f.flatMap((x) => (x.proconfig || []).filter((v) => v.startsWith('search_path=')).map((v) => [x.proname, v]));
  assert.ok(rutas.length >= 9, rutas.length + ' funciones con ruta');
  assert.deepEqual(rutas.filter(([, v]) => !/^search_path=(srp, \w+|pg_catalog, pg_temp)$/.test(v)), [], 'sin "$user" ni otros esquemas');
  assert.deepEqual(f.filter((x) => x.prokind === 'p').map((x) => [x.proname, x.proconfig]), [['recalcular_calles', null]], 'un procedimiento que confirma por tandas no lleva ruta propia');
  await c.query('GRANT srp_api TO CURRENT_USER WITH INHERIT FALSE, SET TRUE');
  await c.query('BEGIN');
  await c.query('SET LOCAL ROLE srp_api');
  assert.equal(await codigoDeError(c, 'CALL srp.recalcular_calles()'), PERMISO_DENEGADO);
  await c.query('ROLLBACK');
});

test('el registro de entradas y las sesiones terminadas se guardan un año: sólo la función del recorte borra lo anterior', async () => {
  await c.query('BEGIN');
  const id = '00000000-0000-4000-8000-000000000004';
  await c.query("INSERT INTO srp.instituciones VALUES ('o-y', 'Y', 'Institución Y', true, NULL, now(), NULL, NULL, 'Empresa privada')");
  await c.query("INSERT INTO srp.usuarios VALUES ($1, 'anual@ejemplo.local', 'Cabo Anual', 'o-y', NULL, 'Cabo', 'CABO', true, now(), $1, NULL, NULL)", [id]);
  for (const [dias, letra] of [[400, 'a'], [300, 'b']]) {
    await c.query(`INSERT INTO srp.bitacora_acceso (momento, evento, usuario_id) VALUES (now() - interval '${dias} days', 'ENTRADA', $1)`, [id]);
    await c.query(`INSERT INTO srp.sesiones (testigo_resumen, usuario_id, creada_en, ultima_actividad, expira_en, cerrada_en, motivo_cierre)
      VALUES (repeat($2, 64), $1, now() - interval '${dias + 1} days', now() - interval '${dias} days', now() - interval '${dias - 10} days', now() - interval '${dias} days', 'SALIDA')`, [id, letra]);
  }
  // Ni quien administra la base lo borra a mano, ni la cuenta del servicio
  assert.equal(await codigoDeError(c, 'DELETE FROM srp.bitacora_acceso WHERE usuario_id = $1', [id]), LO_IMPIDE_UN_DISPARADOR);
  await c.query('GRANT srp_api TO CURRENT_USER WITH INHERIT FALSE, SET TRUE');
  await c.query('SET LOCAL ROLE srp_api');
  assert.equal(await codigoDeError(c, 'DELETE FROM srp.bitacora_acceso'), PERMISO_DENEGADO);
  assert.equal(await codigoDeError(c, 'DELETE FROM srp.sesiones'), PERMISO_DENEGADO);
  // La función del recorte sí, y sólo lo de hace más de un año
  assert.deepEqual((await c.query('SELECT * FROM srp.recortar_acceso()')).rows[0], { entradas: 1, sesiones: 1 });
  await c.query('RESET ROLE');
  const quedan = (await c.query('SELECT (SELECT count(*) FROM srp.bitacora_acceso WHERE usuario_id = $1)::int AS entradas, (SELECT count(*) FROM srp.sesiones WHERE usuario_id = $1)::int AS sesiones', [id])).rows[0];
  assert.deepEqual(quedan, { entradas: 1, sesiones: 1 }, 'lo de hace menos de un año se queda');
  await c.query('ROLLBACK');
});

test('destruir deja la base sin el esquema ni su cuenta, con territorio intacto, y se puede volver a instalar', async () => {
  await destruir(c);
  const r = await c.query(`SELECT (SELECT count(*) FROM pg_namespace WHERE nspname = 'srp')::int AS esquemas,
    (SELECT count(*) FROM pg_roles WHERE rolname IN ('srp_api', 'srp_propietario', 'srp_servicio'))::int AS cuentas,
    (SELECT count(*) FROM pg_namespace WHERE nspname = 'territorio')::int AS territorio`);
  assert.deepEqual(r.rows[0], { esquemas: 0, cuentas: 0, territorio: 1 });
  await instalar(c);
  await destruir(c);
});
