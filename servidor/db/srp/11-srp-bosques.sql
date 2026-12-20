-- LOS BOSQUES URBANOS: la tabla de sus polígonos, el bosque de cada árbol y la calle apagada dentro de ellos. Lo corre
-- quien administra la base, dentro de instalar.sql, después de 10-srp-rol-y-grants.sql (la cuenta srp_api ya existe).
-- Es también el primer cambio de esquema después de la instalación: la base que ya tiene la versión 1 lo recibe con
-- migracion-2-bosques.sql, que corre éste y los dos siguientes (12 los datos, 13 el ajuste de lo que ya existe) dentro de
-- una sola transacción. Decidido el 19-12-2026 (D371).
--
-- Qué decide:
--   · Un bosque es un ÁREA de la Secretaría (srp.areas.bosque_id lo une a su polígono), no una institución.
--   · El polígono vive aquí, en el esquema del SRP, no en territorio: el SRP lo usa y lo mantiene.
--   · El bosque de un árbol se deduce del punto, como la alcaldía y la colonia: nadie lo escribe. Un punto en el borde
--     cuenta como dentro; si cayera en dos polígonos gana la clave menor.
--   · Dentro de un bosque el árbol no recibe calle (calle_estado = 'bosque'): sin eso, un árbol a 30 m de la vialidad
--     que rodea el bosque se contaría como arbolado de banqueta.
--   · La jornada se queda con el área de quien la abre (jornadas.area_id), como ya se queda con la institución.

DO $$
BEGIN
  IF to_regclass('srp.migraciones') IS NULL OR NOT EXISTS (SELECT 1 FROM srp.migraciones WHERE version = 1) THEN
    RAISE EXCEPTION 'El esquema srp no está instalado (falta la versión 1): primero se instala, después los bosques';
  END IF;
  IF EXISTS (SELECT 1 FROM srp.migraciones WHERE version >= 2) THEN
    RAISE EXCEPTION 'Los bosques ya están aplicados (versión %): no se vuelven a correr', (SELECT max(version) FROM srp.migraciones);
  END IF;
END $$;

CREATE TABLE srp.bosques (
  id         text                          NOT NULL,
  clave      text                          NOT NULL,
  nombre     text                          NOT NULL,
  grupo      text                          NOT NULL,
  fuente     text                          NOT NULL,
  activo     boolean                       NOT NULL,
  geom       geometry(MultiPolygon, 4326)  NOT NULL,
  CONSTRAINT bosques_pk PRIMARY KEY (id),
  CONSTRAINT bosques_clave_unico UNIQUE (clave),
  CONSTRAINT bosques_nombre_unico UNIQUE (nombre),
  CONSTRAINT bosques_geom_valida CHECK (ST_IsValid(geom))
);
CREATE INDEX bosques_geom ON srp.bosques USING gist (geom);
COMMENT ON TABLE srp.bosques IS 'Los bosques urbanos del Decreto (Áreas de Valor Ambiental, grupo Bosque Urbano), con su polígono. Los carga quien administra la base (12-srp-bosques-datos.sql); la aplicación sólo los lee.';

-- La capa propia acepta también la de bosques, con su versión
ALTER TABLE srp.capas DROP CONSTRAINT capas_nombre_valido;
ALTER TABLE srp.capas ADD CONSTRAINT capas_nombre_valido CHECK (nombre IN ('prioritarias', 'bosques'));

-- El área de la Secretaría que es un bosque; un bosque, a lo más un área
ALTER TABLE srp.areas ADD COLUMN bosque_id text NULL;
ALTER TABLE srp.areas ADD CONSTRAINT areas_bosque_id_fk FOREIGN KEY (bosque_id) REFERENCES srp.bosques (id) DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE srp.areas ADD CONSTRAINT areas_bosque_id_unico UNIQUE (bosque_id);
COMMENT ON COLUMN srp.areas.bosque_id IS 'Si el área es un bosque urbano, su polígono en srp.bosques; nulo en las demás.';

-- El área con la que se abrió la jornada
ALTER TABLE srp.jornadas ADD COLUMN area_id text NULL;
ALTER TABLE srp.jornadas ADD CONSTRAINT jornadas_area_id_fk FOREIGN KEY (area_id) REFERENCES srp.areas (id) DEFERRABLE INITIALLY IMMEDIATE;
CREATE INDEX jornadas_area_id ON srp.jornadas (area_id);
COMMENT ON COLUMN srp.jornadas.area_id IS 'El área de la cuenta que abrió la jornada, tomada al abrirla (como organizacion_id): quien cambie de área no se lleva sus jornadas. Nulo en las de instituciones de fuera, que no tienen área.';

-- El bosque donde cayó el árbol, deducido del punto
ALTER TABLE srp.plantaciones ADD COLUMN bosque_id text NULL;
ALTER TABLE srp.plantaciones ADD CONSTRAINT plantaciones_bosque_id_fk FOREIGN KEY (bosque_id) REFERENCES srp.bosques (id) DEFERRABLE INITIALLY IMMEDIATE;
CREATE INDEX plantaciones_bosque_id ON srp.plantaciones (bosque_id) WHERE bosque_id IS NOT NULL;
COMMENT ON COLUMN srp.plantaciones.bosque_id IS 'El bosque urbano que contiene el punto del árbol (el borde cuenta como dentro); nulo fuera de ellos. Lo pone la base al recibir el árbol y al corregir el punto; lo que mande el teléfono no cuenta.';

-- Dentro de un bosque no hay calle: el estado nuevo no lleva ninguno de sus datos (la versión sí, como en «lejos»)
ALTER TABLE srp.plantaciones DROP CONSTRAINT plantaciones_calle_estado_valido;
ALTER TABLE srp.plantaciones ADD CONSTRAINT plantaciones_calle_estado_valido CHECK (calle_estado IN ('ok', 'lejos', 'bosque'));
ALTER TABLE srp.plantaciones ADD CONSTRAINT plantaciones_calle_bosque CHECK (calle_estado IS DISTINCT FROM 'bosque' OR (bosque_id IS NOT NULL AND num_nonnulls(calle_clave, calle, calle_entre_1, calle_entre_2, calle_esquina, vialidad_red, vialidad_tipo, calle_atiende, calle_llave, calle_distancia_m) = 0));
COMMENT ON COLUMN srp.plantaciones.calle_estado IS 'calle_estado; Lo pone el servidor al recibir el árbol y cada vez que se corrige el punto, con la capa territorio.calles: `ok` si hay un tramo a 40 m o menos, `lejos` si no, `bosque` si el punto está dentro de un bosque urbano (sin calle, aunque haya una vialidad junto). Nulo mientras no se calcula: un árbol sin enviar, o un servidor que todavía no tiene la capa. Con datos de prueba lo pone el servidor simulado, con la copia ligera de la capa (assets/calles/)';

/* EL BOSQUE DE UN PUNTO: el que lo contiene, con el borde como dentro; si cayera en dos, la clave menor. Nulo si no cae
   en ninguno o si falta el punto. */
CREATE FUNCTION srp.bosque(lat numeric, lng numeric) RETURNS text
  LANGUAGE sql STABLE PARALLEL SAFE SET search_path FROM CURRENT
  AS $$ SELECT b.id FROM srp.bosques b WHERE lat IS NOT NULL AND lng IS NOT NULL AND ST_Covers(b.geom, srp.punto(lat, lng)) ORDER BY b.clave LIMIT 1 $$;
COMMENT ON FUNCTION srp.bosque(numeric, numeric) IS 'El bosque urbano que contiene el punto (el borde cuenta como dentro; si cayera en dos, la clave menor), o nulo.';

/* LA CALLE, CON EL BOSQUE POR DELANTE. La función de calle de 09-srp-calles.sql pasa a llamarse calle_via, intacta; la
   que todos llaman (el disparador, el procedimiento que recalcula, la aplicación) sigue siendo srp.calle y ahora
   contesta «bosque», sin calle, si el punto cae dentro de uno. La versión de la capa de calles va igual. */
ALTER FUNCTION srp.calle(numeric, numeric) RENAME TO calle_via;
COMMENT ON FUNCTION srp.calle_via(numeric, numeric) IS 'La calle de un punto sobre territorio.calles, sin mirar los bosques: el tramo más cercano a 40 m o menos. La llama srp.calle.';
CREATE FUNCTION srp.calle(lat numeric, lng numeric)
  RETURNS TABLE (calle_estado text, calle_clave text, calle_version text, calle text, calle_entre_1 text, calle_entre_2 text,
                 calle_esquina text, vialidad_red text, vialidad_tipo text, calle_atiende text, calle_llave text, calle_distancia_m integer)
  LANGUAGE plpgsql STABLE PARALLEL SAFE SET search_path FROM CURRENT
AS $$
#variable_conflict use_column
BEGIN
  IF srp.bosque(lat, lng) IS NOT NULL THEN
    RETURN QUERY SELECT 'bosque'::text, NULL::text, srp.version_calles(), NULL::text, NULL::text, NULL::text, NULL::text, NULL::text, NULL::text, NULL::text, NULL::text, NULL::integer;
    RETURN;
  END IF;
  RETURN QUERY SELECT * FROM srp.calle_via(lat, lng);
END $$;
COMMENT ON FUNCTION srp.calle(numeric, numeric) IS 'La calle de un punto: «bosque», sin calle, si cae dentro de un bosque urbano; si no, el tramo más cercano de territorio.calles a 40 m o menos (srp.calle_via). Vacía si la capa no está instalada.';

-- El bosque se pone al recibir el árbol y al corregir su punto, como la calle
CREATE FUNCTION srp.poner_bosque() RETURNS trigger
  LANGUAGE plpgsql SET search_path FROM CURRENT
AS $$
BEGIN
  NEW.bosque_id := srp.bosque(NEW.lat, NEW.lng);
  RETURN NEW;
END $$;
CREATE TRIGGER plantaciones_bosque_alta BEFORE INSERT ON srp.plantaciones
  FOR EACH ROW EXECUTE FUNCTION srp.poner_bosque();
CREATE TRIGGER plantaciones_bosque_punto BEFORE UPDATE OF lat, lng ON srp.plantaciones
  FOR EACH ROW WHEN (NEW.lat IS DISTINCT FROM OLD.lat OR NEW.lng IS DISTINCT FROM OLD.lng) EXECUTE FUNCTION srp.poner_bosque();

-- Permisos de la cuenta del servicio: los bosques sólo se leen; la carga la hace quien administra la base
GRANT SELECT ON srp.bosques TO srp_api;
REVOKE ALL ON FUNCTION srp.bosque(numeric, numeric), srp.calle(numeric, numeric), srp.calle_via(numeric, numeric), srp.poner_bosque() FROM PUBLIC;
GRANT EXECUTE ON FUNCTION srp.bosque(numeric, numeric), srp.calle(numeric, numeric), srp.calle_via(numeric, numeric) TO srp_api;
