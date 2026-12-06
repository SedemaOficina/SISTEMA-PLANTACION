-- EL CATÁLOGO DE ESPECIES DEL 04-12-2026. Se corre UNA vez, justo después de vaciar-tras-prueba.sql: el vaciado conserva
-- los catálogos, y los datos de arranque no tocan las especies que ya están, así que una base ya instalada sólo recibe
-- estos cambios con este guion. Lo corre quien administra la base, con psql directo:
--
--   psql -d <base> -v ON_ERROR_STOP=on -v cuenta=<correo> < especies-2026-12-04.sql
--
-- <correo> es el de la cuenta de la Administración global que pidió los cambios: quedan a su nombre en el Registro de
-- cambios de la aplicación, igual que si los hubiera hecho en Catálogos › Especies. Sin «-v cuenta=…», o con un correo
-- que no es de una cuenta activa de la Administración global, se detiene sin tocar nada.
--
-- Cambia el nombre científico de siete especies (el nombre común no cambia):
--   ESP-0003 Pata de vaca   Bauhinia variegata      → Bauhinia sp.               (no se sabe la especie del vivero)
--   ESP-0015 Limón          Citrus x aurantiifolia  → Citrus x limon             (el limón del vivero)
--   ESP-0032 Cedro blanco   Cupressus lusitanica    → Hesperocyparis lusitanica  (el nombre que usa el personal)
--   ESP-0033 Cedro limón    Cupressus macrocarpa    → Hesperocyparis macrocarpa  (el nombre que usa el personal)
--   ESP-0045 Calistemo      Melaleuca citrina       → Melaleuca sp.              (no se sabe la especie del vivero)
--   ESP-0074 Huizache       Vachellia farnesiana    → Acacia farnesiana          (el nombre que usa el personal)
--   ESP-0077 Níspero        Rhaphiolepis bibas      → Eriobotrya japonica        (el nombre que usa el personal)
-- Agrega cuatro, fuera de la paleta vegetal, porque hay ejemplares en vivero que se van a plantar:
--   ESP-0080 Amate amarillo (Ficus petiolaris), ESP-0081 Cazahuate blanco (Ipomoea arborescens),
--   ESP-0082 Coralillo (Cojoba arborea) y ESP-0083 Parota (Enterolobium cyclocarpum).
-- Quedan igual que en assets/catalogos/catalogo-especies.js (libro 16._Registro_plantaciones_catalogos_04_12_2026.xlsx);
-- una prueba lo compara. Por qué cambió cada una está en la nota_discrepancia de ese libro.
--
-- Antes de cambiar nada revisa que las siete tengan su nombre de antes y que las cuatro claves y sus nombres estén
-- libres; si algo no cuadra, se detiene sin tocar nada y dice qué encontró. Si ya se había corrido, lo dice y no cambia
-- nada. Va en una sola transacción. Los teléfonos reciben el catálogo nuevo la próxima vez que abren la aplicación con
-- conexión.

\set ON_ERROR_STOP on
\if :{?cuenta}
\else
  DO $$ BEGIN RAISE EXCEPTION 'No se cambió nada: falta -v cuenta=<correo de la Administración global>'; END $$;
  \quit
\endif
BEGIN;
-- Mientras corre, nadie más da de alta ni edita especies (lo mismo que hace el servidor en cada alta)
LOCK TABLE srp.especies IN SHARE ROW EXCLUSIVE MODE;
-- La cuenta vale sólo dentro de esta transacción
SELECT set_config('srp.cuenta_especies', :'cuenta', true);

-- antes: el nombre científico que debe tener hoy; vacío en las altas
CREATE TEMP TABLE especies_2026_12_04 (
  id text PRIMARY KEY, antes text, nombre text, nombre_cientifico text, otros_nombres_comunes text, tipo_distribucion text,
  formadecrecimiento text, paleta_vegetal text, fruto_comestible text, id_snib text, id_enciclovida integer
) ON COMMIT DROP;
INSERT INTO especies_2026_12_04 VALUES
  ('ESP-0003', 'Bauhinia variegata', 'Pata de vaca', 'Bauhinia sp.', 'Pata de vaca asiática, Orquídea de pobre', 'Exótica', 'Árbol, Arbusto', 'Sí', 'No', NULL, 142049),
  ('ESP-0015', 'Citrus x aurantiifolia', 'Limón', 'Citrus x limon', 'Limón real, Limón agrio', 'Exótica', 'Árbol, Arbusto', 'Sí', 'Sí', '35133ANGIO', 170943),
  ('ESP-0032', 'Cupressus lusitanica', 'Cedro blanco', 'Hesperocyparis lusitanica', 'Ciprés mexicano, Ciprés, Cedro, Tascate', 'Nativa', 'Árbol, Arbusto', 'Sí', 'No', '19282GIMNO', 155213),
  ('ESP-0033', 'Cupressus macrocarpa', 'Cedro limón', 'Hesperocyparis macrocarpa', 'Ciprés Monterrey, Ciprés, Macrocarpa', 'Nativa', 'Árbol', 'Sí', 'No', '35817GIMNO', 171613),
  ('ESP-0045', 'Melaleuca citrina', 'Calistemo', 'Melaleuca sp.', 'Escobillón rojo, Escobillón australiano, Escobillón rojo australiano, Cepillo limpia botellas', 'Exótica-Invasora', 'Árbol', 'Sí', 'No', NULL, 143450),
  ('ESP-0074', 'Vachellia farnesiana', 'Huizache', 'Acacia farnesiana', 'Espino blanco, Aroma, Huizache blanco, Acacia', 'Nativa', 'Árbol, Arbusto', 'Sí', 'No', '19170ANGIO', 155101),
  ('ESP-0077', 'Rhaphiolepis bibas', 'Níspero', 'Eriobotrya japonica', 'Níspero japonés', 'Exótica', 'Árbol, Arbusto', 'No', 'Sí', '279829ANGIO', 279829),
  ('ESP-0080', NULL, 'Amate amarillo', 'Ficus petiolaris', 'Amate, Higuerón, Palo amarillo, Palo María', 'Endémica', 'Árbol, Arbusto', 'No', 'Sí', '29837ANGIO', 165718),
  ('ESP-0081', NULL, 'Cazahuate blanco', 'Ipomoea arborescens', 'Casahuate blanco, Cazahuate, Palo blanco, Palo bobo, Palo santo', 'Nativa', 'Árbol', 'No', 'No', '27766ANGIO', 163665),
  ('ESP-0082', NULL, 'Coralillo', 'Cojoba arborea', 'Frijolillo, Cola de mico, Barba de jolote, Camaronero, Tamarindillo', 'Nativa', 'Árbol', 'No', 'No', '36035ANGIO', 171829),
  ('ESP-0083', NULL, 'Parota', 'Enterolobium cyclocarpum', 'Guanacaste, Orejón, Oreja de elefante, Nacaste, Conacaste', 'Nativa', 'Árbol', 'No', 'No', '19210ANGIO', 155141);

DO $$
DECLARE
  correo_dado text := lower(btrim(coalesce(current_setting('srp.cuenta_especies', true), '')));
  actor srp.usuarios;
  r record;
  total integer;
  hechas integer;
  campos text;
  n_editadas integer := 0;
  n_altas integer := 0;
BEGIN
  SELECT * INTO actor FROM srp.usuarios WHERE correo = correo_dado;
  IF NOT FOUND OR actor.perfil <> 'ADMIN' OR NOT actor.activo THEN
    RAISE EXCEPTION 'No se cambió nada: «%» no es una cuenta activa de la Administración global', correo_dado;
  END IF;

  -- Ya corrido: las once ya dicen lo que este guion pondría
  SELECT count(*) INTO total FROM especies_2026_12_04;
  SELECT count(*) INTO hechas FROM especies_2026_12_04 n JOIN srp.especies e USING (id)
   WHERE e.nombre = n.nombre AND e.nombre_cientifico = n.nombre_cientifico;
  IF hechas = total THEN
    RAISE NOTICE 'El catálogo ya tenía estos cambios: no se cambió nada.';
    RETURN;
  END IF;

  -- Antes de tocar nada: cada una como se espera
  FOR r IN SELECT n.id, n.antes, n.nombre, e.nombre AS nombre_hoy, e.nombre_cientifico AS cientifico_hoy
             FROM especies_2026_12_04 n LEFT JOIN srp.especies e USING (id) ORDER BY n.id LOOP
    IF r.antes IS NOT NULL AND r.cientifico_hoy IS NULL THEN
      RAISE EXCEPTION 'No se cambió nada: no existe la especie % (%)', r.id, r.antes;
    ELSIF r.antes IS NOT NULL AND (r.cientifico_hoy <> r.antes OR r.nombre_hoy <> r.nombre) THEN
      RAISE EXCEPTION 'No se cambió nada: % es «%» (%), y este guion espera «%» (%). Revisar a mano.',
        r.id, r.nombre_hoy, r.cientifico_hoy, r.nombre, r.antes;
    ELSIF r.antes IS NULL AND r.cientifico_hoy IS NOT NULL THEN
      RAISE EXCEPTION 'No se cambió nada: la clave % ya es de «%» (%). Si es una especie de la prueba sin árboles, eliminarla en Catálogos › Especies y volver a correr este guion.',
        r.id, r.nombre_hoy, r.cientifico_hoy;
    END IF;
  END LOOP;
  FOR r IN SELECT n.id, n.nombre, n.nombre_cientifico, e.id AS otra, e.nombre AS su_nombre, e.nombre_cientifico AS su_cientifico
             FROM especies_2026_12_04 n JOIN srp.especies e ON e.id <> n.id AND (e.nombre = n.nombre OR e.nombre_cientifico = n.nombre_cientifico)
            ORDER BY n.id LOOP
    RAISE EXCEPTION 'No se cambió nada: % sería «%» (%), pero ese nombre ya lo tiene % «%» (%). Revisar a mano.',
      r.id, r.nombre, r.nombre_cientifico, r.otra, r.su_nombre, r.su_cientifico;
  END LOOP;

  -- Las siete ediciones y las cuatro altas, cada una con su renglón en la bitácora, como las anota el servidor
  FOR r IN SELECT n.*, to_jsonb(e) AS previo FROM especies_2026_12_04 n LEFT JOIN srp.especies e USING (id) ORDER BY n.id LOOP
    IF r.antes IS NOT NULL THEN
      campos := array_to_string(array_remove(ARRAY[
        CASE WHEN r.previo->>'nombre' IS DISTINCT FROM r.nombre THEN 'nombre' END,
        CASE WHEN r.previo->>'nombre_cientifico' IS DISTINCT FROM r.nombre_cientifico THEN 'nombre_cientifico' END,
        CASE WHEN r.previo->>'otros_nombres_comunes' IS DISTINCT FROM r.otros_nombres_comunes THEN 'otros_nombres_comunes' END,
        CASE WHEN r.previo->>'tipo_distribucion' IS DISTINCT FROM r.tipo_distribucion THEN 'tipo_distribucion' END,
        CASE WHEN r.previo->>'formadecrecimiento' IS DISTINCT FROM r.formadecrecimiento THEN 'formadecrecimiento' END,
        CASE WHEN r.previo->>'paleta_vegetal' IS DISTINCT FROM r.paleta_vegetal THEN 'paleta_vegetal' END,
        CASE WHEN r.previo->>'fruto_comestible' IS DISTINCT FROM r.fruto_comestible THEN 'fruto_comestible' END,
        CASE WHEN r.previo->>'id_snib' IS DISTINCT FROM r.id_snib THEN 'id_snib' END,
        CASE WHEN r.previo->>'id_enciclovida' IS DISTINCT FROM r.id_enciclovida::text THEN 'id_enciclovida' END], NULL), ', ');
      UPDATE srp.especies SET nombre = r.nombre, nombre_cientifico = r.nombre_cientifico, otros_nombres_comunes = r.otros_nombres_comunes,
             tipo_distribucion = r.tipo_distribucion, formadecrecimiento = r.formadecrecimiento, paleta_vegetal = r.paleta_vegetal,
             fruto_comestible = r.fruto_comestible, id_snib = r.id_snib, id_enciclovida = r.id_enciclovida,
             editado_por_id = actor.id, fecha_ultima_edicion = now()
       WHERE id = r.id;
      INSERT INTO srp.bitacora (id, fecha, usuario_id, usuario_nombre, perfil, accion, entidad, entidad_id, detalle)
        VALUES (gen_random_uuid(), clock_timestamp(), actor.id, actor.nombre_completo, actor.perfil, 'EDITADO', 'catalogo', r.id,
                'Campos: ' || coalesce(nullif(campos, ''), 'ninguno'));
      n_editadas := n_editadas + 1;
    ELSE
      INSERT INTO srp.especies (id, clave, nombre, activo, creado_por_id, fecha_creacion, nombre_cientifico, otros_nombres_comunes,
                                tipo_distribucion, formadecrecimiento, paleta_vegetal, fruto_comestible, id_snib, id_enciclovida)
        VALUES (r.id, r.id, r.nombre, true, actor.id, now(), r.nombre_cientifico, r.otros_nombres_comunes,
                r.tipo_distribucion, r.formadecrecimiento, r.paleta_vegetal, r.fruto_comestible, r.id_snib, r.id_enciclovida);
      INSERT INTO srp.bitacora (id, fecha, usuario_id, usuario_nombre, perfil, accion, entidad, entidad_id, detalle)
        VALUES (gen_random_uuid(), clock_timestamp(), actor.id, actor.nombre_completo, actor.perfil, 'CREADO', 'catalogo', r.id,
                'especie ' || r.id);
      n_altas := n_altas + 1;
    END IF;
  END LOOP;

  RAISE NOTICE 'Catálogo de especies al día: % especies cambiadas y % nuevas, a nombre de % (%).',
    n_editadas, n_altas, actor.nombre_completo, actor.correo;
END $$;

COMMIT;

-- Lo que debe quedar: las once como en el catálogo de la aplicación, y cuántas especies hay en total. Las que se dieron de
-- alta en la base (también las de la prueba en campo, que el vaciado conserva) se listan aparte para revisarlas.
SELECT id, nombre, nombre_cientifico, paleta_vegetal, fruto_comestible
  FROM srp.especies WHERE id IN ('ESP-0003', 'ESP-0015', 'ESP-0032', 'ESP-0033', 'ESP-0045', 'ESP-0074', 'ESP-0077',
                                 'ESP-0080', 'ESP-0081', 'ESP-0082', 'ESP-0083')
 ORDER BY id;
SELECT count(*) AS especies, count(*) FILTER (WHERE activo) AS activas FROM srp.especies;
SELECT id, nombre, nombre_cientifico, activo, fecha_creacion
  FROM srp.especies WHERE creado_por_id IS NOT NULL AND id NOT IN ('ESP-0080', 'ESP-0081', 'ESP-0082', 'ESP-0083')
 ORDER BY id;
