-- INSTALACIÓN COMPLETA DEL ESQUEMA srp POR LA ENTRADA ESTÁNDAR, en una sola transacción: o queda todo o no queda
-- nada. Trae juntos, en el orden de instalar.sql, los guiones 01 a 13: por la entrada estándar, `\ir` no encuentra los
-- archivos. Lo corre quien administra la base, desde cualquier carpeta. Requiere PostGIS y el esquema territorio con
-- su rol territorio_lectura.
--
--   psql -d <base> -v ON_ERROR_STOP=on < srp-instalar-por-stdin.sql
--
-- NO SE EDITA: lo arma el SRP a partir de los guiones (herramientas/instalar_por_stdin.py), y la entrega se detiene si
-- no coinciden. Después siguen los pasos de la cuenta srp_api, al principio de 10-srp-rol-y-grants.sql.

\set ON_ERROR_STOP on
BEGIN;

-- ═══ 01-srp-esquema.sql ═══
-- ESQUEMA srp · Sistema de Registro de Plantaciones. Lo corre quien administra la base, dentro de
-- instalar.sql. Requiere PostGIS y el esquema compartido territorio (alcaldías, colonias y malla UGA),
-- que el SRP sólo lee.
--
-- Una instalación nunca escribe sobre otra: si el esquema ya tiene sus tablas, se detiene sin tocar
-- nada. Los cambios posteriores van como migraciones numeradas, anotadas en srp.migraciones.

DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_extension WHERE extname = 'postgis') THEN
    RAISE EXCEPTION 'PostGIS no está instalado en esta base: lo instala quien la administra antes del SRP';
  END IF;
  IF to_regclass('territorio.alcaldia') IS NULL OR to_regclass('territorio.malla_uga_1km') IS NULL
     OR to_regclass('territorio.colonias_iecm_2022') IS NULL THEN
    RAISE EXCEPTION 'Falta el esquema territorio (alcaldia, malla_uga_1km, colonias_iecm_2022): el SRP lo lee, no lo crea';
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'territorio_lectura') THEN
    RAISE EXCEPTION 'Falta el rol territorio_lectura: con él la cuenta del SRP lee territorio';
  END IF;
  IF to_regclass('srp.migraciones') IS NOT NULL THEN
    RAISE EXCEPTION 'El esquema srp ya está instalado (versión %): los cambios van como migración, no como instalación',
      (SELECT max(version) FROM srp.migraciones);
  END IF;
  -- Las funciones del SRP toman al crearse la ruta de búsqueda de esta transacción (SET search_path FROM CURRENT):
  -- se fija aquí, para que no dependa de la sesión de quien instala. El esquema srp y el de PostGIS, nada más.
  PERFORM set_config('search_path', 'srp, ' || (SELECT quote_ident(n.nspname) FROM pg_extension e JOIN pg_namespace n ON n.oid = e.extnamespace
                                                 WHERE e.extname = 'postgis'), true);
END $$;

CREATE SCHEMA IF NOT EXISTS srp;

COMMENT ON SCHEMA srp IS 'Sistema de Registro de Plantaciones (SRP): jornadas y árboles plantados, catálogos, cuentas y bitácora.';

-- Nadie más usa el esquema salvo a quien se le concede en 10-srp-rol-y-grants.sql
REVOKE ALL ON SCHEMA srp FROM PUBLIC;

-- Qué versiones del esquema están aplicadas. La instalación es la 1; cada migración agrega la suya.
CREATE TABLE srp.migraciones (
  version      integer      NOT NULL,
  nombre       text         NOT NULL,
  aplicada_en  timestamptz  NOT NULL DEFAULT now(),
  CONSTRAINT migraciones_pk PRIMARY KEY (version)
);
COMMENT ON TABLE srp.migraciones IS 'Versiones del esquema aplicadas, en orden. La instalación es la 1.';

-- El sello de los datos: nace con la instalación y cambia cuando el servidor se vacía (vaciar-tras-prueba.sql). Cada
-- teléfono lo recibe al entrar y lo manda con lo que envía: si el del servidor es más nuevo, el servicio no acepta lo
-- que manda y el teléfono borra lo que guardaba, para que los datos de la prueba no vuelvan al servidor limpio. Empieza
-- con la fecha y la hora en UTC, así que ordenarlos como texto es ordenarlos en el tiempo: si un día se restaura un
-- respaldo de antes del vaciado, el sello del servidor queda más viejo que el de los teléfonos y nadie borra nada.
-- `nota` deja la constancia de cuándo se instaló o se vació, y qué se borró.
CREATE FUNCTION srp.sello_nuevo() RETURNS text LANGUAGE sql VOLATILE SET search_path = pg_catalog, pg_temp AS $$
  SELECT to_char(clock_timestamp() AT TIME ZONE 'UTC', 'YYYYMMDD"T"HH24MISS.US') || '-' || substr(md5(random()::text), 1, 8)
$$;
CREATE TABLE srp.sello (
  unico  boolean      NOT NULL DEFAULT true,
  valor  text         NOT NULL,
  desde  timestamptz  NOT NULL DEFAULT now(),
  nota   text         NOT NULL,
  CONSTRAINT sello_pk PRIMARY KEY (unico),
  CONSTRAINT sello_uno CHECK (unico)
);
COMMENT ON TABLE srp.sello IS 'Un solo renglón: el sello de los datos del servidor, ordenable en el tiempo. Cambia al vaciarlo después de la prueba; nota dice qué pasó.';
INSERT INTO srp.sello (valor, nota) VALUES (srp.sello_nuevo(), 'Instalación');

-- ═══ 02-srp-tablas.sql ═══
-- TABLAS DEL SRP. Generado por herramientas/generar_sql.py a partir de datos/esquema.json
-- (versión del esquema 2026-12-20): no se edita a mano. Lo corre quien administra la base, dentro de
-- instalar.sql, después de 01-srp-esquema.sql.

CREATE TABLE srp.plantaciones (
  id                         uuid           NOT NULL,
  estatus                    text           NOT NULL,
  cabo_id                    uuid           NOT NULL,
  lat                        numeric(9,6)   NOT NULL,
  lng                        numeric(9,6)   NOT NULL,
  punto_origen               text           NOT NULL,
  gps_precision_m            integer        NULL,
  folio                      char(13)       NULL,
  especie_id                 text           NULL,
  especie_otra               text           NOT NULL,
  alcaldia_cve               char(5)        NULL,
  alcaldia                   text           NULL,
  colonia_cve                text           NULL,
  colonia                    text           NULL,
  uga                        char(7)        NULL,
  uga_borde_m                integer        NULL,
  capa_version               text           NULL,
  programa_id                text           NOT NULL,
  fecha_plantacion           date           NOT NULL,
  jornada_id                 uuid           NOT NULL,
  sustituye_id               uuid           NULL,
  motivo_sustitucion         text           NULL,
  motivo_sustitucion_otro    varchar(120)   NOT NULL,
  sustituido_por_id          uuid           NULL,
  sitio_plantacion           text           NOT NULL DEFAULT 'suelo',
  comentarios                varchar(500)   NOT NULL,
  foto_base64                text           NULL,
  foto_id                    uuid           NULL,
  fecha_registro             timestamptz    NOT NULL,
  fecha_ultima_edicion       timestamptz    NULL,
  editado_por_id             uuid           NULL,
  calle_estado               text           NULL,
  calle_clave                text           NULL,
  calle_version              text           NULL,
  calle                      text           NULL,
  calle_entre_1              text           NULL,
  calle_entre_2              text           NULL,
  calle_esquina              text           NULL,
  vialidad_red               text           NULL,
  vialidad_tipo              text           NULL,
  calle_atiende              text           NULL,
  calle_llave                text           NULL,
  calle_distancia_m          integer        NULL,
  CONSTRAINT plantaciones_pk PRIMARY KEY (id),
  CONSTRAINT plantaciones_estatus_valido CHECK (estatus IN ('activo', 'eliminado', 'sustituido')),
  CONSTRAINT plantaciones_punto_origen_valido CHECK (punto_origen IN ('gps', 'mapa', 'manual', 'ajustado')),
  CONSTRAINT plantaciones_motivo_sustitucion_valido CHECK (motivo_sustitucion IN ('VANDALISMO', 'IMPACTO_VEHICULAR', 'ROBO', 'MUERTE', 'OTRO')),
  CONSTRAINT plantaciones_sitio_plantacion_valido CHECK (sitio_plantacion IN ('suelo', 'maceton')),
  CONSTRAINT plantaciones_calle_estado_valido CHECK (calle_estado IN ('ok', 'lejos', 'bosque')),
  CONSTRAINT plantaciones_vialidad_red_valido CHECK (vialidad_red IN ('primaria', 'secundaria', 'carretera o camino')),
  CONSTRAINT plantaciones_folio_unico UNIQUE (folio),
  CONSTRAINT plantaciones_folio_patron CHECK (folio ~ '^[A-Z]{3}-\d{3}-\d{5}$'),
  CONSTRAINT plantaciones_especie_id_patron CHECK (especie_id ~ '^ESP-\d{4}$'),
  CONSTRAINT plantaciones_especie_o_escrita CHECK (especie_id IS NOT NULL OR especie_otra <> ''),
  CONSTRAINT plantaciones_motivo_otro CHECK (motivo_sustitucion IS DISTINCT FROM 'OTRO' OR motivo_sustitucion_otro <> ''),
  CONSTRAINT plantaciones_gps_precision CHECK (gps_precision_m IS NULL OR gps_precision_m >= 0),
  CONSTRAINT plantaciones_uga_borde CHECK (uga_borde_m IS NULL OR uga_borde_m >= 0),
  CONSTRAINT plantaciones_calle_distancia CHECK (calle_distancia_m IS NULL OR calle_distancia_m BETWEEN 0 AND 40),
  CONSTRAINT plantaciones_calle_ok CHECK (calle_estado IS DISTINCT FROM 'ok' OR (calle_clave IS NOT NULL AND calle IS NOT NULL AND calle_distancia_m IS NOT NULL)),
  CONSTRAINT plantaciones_calle_lejos CHECK (calle_estado IS DISTINCT FROM 'lejos' OR num_nonnulls(calle_clave, calle, calle_entre_1, calle_entre_2, calle_esquina, vialidad_red, vialidad_tipo, calle_atiende, calle_llave, calle_distancia_m) = 0),
  CONSTRAINT plantaciones_calle_por_calcular CHECK (calle_estado IS NOT NULL OR num_nonnulls(calle_version, calle_clave, calle, calle_entre_1, calle_entre_2, calle_esquina, vialidad_red, vialidad_tipo, calle_atiende, calle_llave, calle_distancia_m) = 0)
);
CREATE INDEX plantaciones_estatus ON srp.plantaciones (estatus);
CREATE INDEX plantaciones_jornada_id ON srp.plantaciones (jornada_id);

CREATE TABLE srp.usuarios (
  id                         uuid           NOT NULL,
  correo                     text           NOT NULL,
  nombre_completo            text           NOT NULL,
  organizacion_id            text           NOT NULL,
  area_id                    text           NULL,
  cargo_rol                  text           NOT NULL,
  perfil                     text           NOT NULL,
  activo                     boolean        NOT NULL,
  fecha_creacion             timestamptz    NOT NULL,
  creado_por_id              uuid           NOT NULL,
  fecha_ultima_edicion       timestamptz    NULL,
  editado_por_id             uuid           NULL,
  CONSTRAINT usuarios_pk PRIMARY KEY (id),
  CONSTRAINT usuarios_correo_unico UNIQUE (correo),
  CONSTRAINT usuarios_perfil_valido CHECK (perfil IN ('CABO', 'COORDINADOR', 'DIRECTIVO', 'ADMIN')),
  CONSTRAINT usuarios_correo_minusculas CHECK (correo = lower(correo) AND correo LIKE '%_@_%')
);

CREATE TABLE srp.programas (
  id                         text           NOT NULL,
  clave                      text           NOT NULL,
  nombre                     text           NOT NULL,
  activo                     boolean        NOT NULL,
  creado_por_id              uuid           NULL,
  fecha_creacion             timestamptz    NOT NULL,
  editado_por_id             uuid           NULL,
  fecha_ultima_edicion       timestamptz    NULL,
  tipos_organizacion         varchar(30)[]  NOT NULL,
  CONSTRAINT programas_pk PRIMARY KEY (id),
  CONSTRAINT programas_clave_unico UNIQUE (clave),
  CONSTRAINT programas_nombre_unico UNIQUE (nombre),
  CONSTRAINT programas_tipos_organizacion_validos CHECK (tipos_organizacion <@ ARRAY['Alcaldía', 'Gobierno de la CDMX', 'Empresa privada', 'Organización civil']::varchar(30)[])
);

CREATE TABLE srp.areas (
  id                         text           NOT NULL,
  clave                      text           NOT NULL,
  nombre                     text           NOT NULL,
  activo                     boolean        NOT NULL,
  creado_por_id              uuid           NULL,
  fecha_creacion             timestamptz    NOT NULL,
  editado_por_id             uuid           NULL,
  fecha_ultima_edicion       timestamptz    NULL,
  CONSTRAINT areas_pk PRIMARY KEY (id),
  CONSTRAINT areas_clave_unico UNIQUE (clave),
  CONSTRAINT areas_nombre_unico UNIQUE (nombre)
);

CREATE TABLE srp.especies (
  id                         text           NOT NULL,
  clave                      text           NOT NULL,
  nombre                     text           NOT NULL,
  activo                     boolean        NOT NULL,
  creado_por_id              uuid           NULL,
  fecha_creacion             timestamptz    NOT NULL,
  editado_por_id             uuid           NULL,
  fecha_ultima_edicion       timestamptz    NULL,
  nombre_cientifico          varchar(140)   NOT NULL,
  otros_nombres_comunes      varchar(400)   NOT NULL,
  tipo_distribucion          text           NOT NULL,
  formadecrecimiento         varchar(100)   NOT NULL,
  paleta_vegetal             text           NOT NULL,
  fruto_comestible           text           NOT NULL,
  id_snib                    varchar(16)    NULL,
  id_enciclovida             integer        NULL,
  CONSTRAINT especies_pk PRIMARY KEY (id),
  CONSTRAINT especies_nombre_unico UNIQUE (nombre),
  CONSTRAINT especies_nombre_cientifico_unico UNIQUE (nombre_cientifico),
  CONSTRAINT especies_tipo_distribucion_valido CHECK (tipo_distribucion IN ('Nativa', 'Endémica', 'Exótica', 'Exótica-Invasora')),
  CONSTRAINT especies_paleta_vegetal_valido CHECK (paleta_vegetal IN ('Sí', 'No')),
  CONSTRAINT especies_fruto_comestible_valido CHECK (fruto_comestible IN ('Sí', 'No', 'Por determinar')),
  CONSTRAINT especies_id_patron CHECK (id ~ '^ESP-\d{4}$' AND clave = id)
);

CREATE TABLE srp.vehiculos (
  id                         text           NOT NULL,
  clave                      text           NOT NULL,
  nombre                     text           NOT NULL,
  activo                     boolean        NOT NULL,
  creado_por_id              uuid           NULL,
  fecha_creacion             timestamptz    NOT NULL,
  editado_por_id             uuid           NULL,
  fecha_ultima_edicion       timestamptz    NULL,
  modelo                     varchar(40)    NOT NULL,
  tipo_vehiculo              varchar(30)    NOT NULL,
  CONSTRAINT vehiculos_pk PRIMARY KEY (id),
  CONSTRAINT vehiculos_clave_unico UNIQUE (clave),
  CONSTRAINT vehiculos_nombre_unico UNIQUE (nombre)
);

CREATE TABLE srp.instituciones (
  id                         text           NOT NULL,
  clave                      text           NOT NULL,
  nombre                     text           NOT NULL,
  activo                     boolean        NOT NULL,
  creado_por_id              uuid           NULL,
  fecha_creacion             timestamptz    NOT NULL,
  editado_por_id             uuid           NULL,
  fecha_ultima_edicion       timestamptz    NULL,
  tipo_organizacion          varchar(30)    NOT NULL,
  CONSTRAINT instituciones_pk PRIMARY KEY (id),
  CONSTRAINT instituciones_clave_unico UNIQUE (clave),
  CONSTRAINT instituciones_nombre_unico UNIQUE (nombre),
  CONSTRAINT instituciones_tipo_organizacion_valido CHECK (tipo_organizacion IN ('Alcaldía', 'Gobierno de la CDMX', 'Empresa privada', 'Organización civil'))
);

CREATE TABLE srp.solicitantes (
  id                         text           NOT NULL,
  clave                      text           NOT NULL,
  nombre                     text           NOT NULL,
  activo                     boolean        NOT NULL,
  creado_por_id              uuid           NULL,
  fecha_creacion             timestamptz    NOT NULL,
  editado_por_id             uuid           NULL,
  fecha_ultima_edicion       timestamptz    NULL,
  tipo_solicitante           varchar(30)    NOT NULL,
  CONSTRAINT solicitantes_pk PRIMARY KEY (id),
  CONSTRAINT solicitantes_clave_unico UNIQUE (clave),
  CONSTRAINT solicitantes_nombre_unico UNIQUE (nombre),
  CONSTRAINT solicitantes_tipo_solicitante_valido CHECK (tipo_solicitante IN ('Dependencia de gobierno', 'Alcaldía', 'Congreso', 'Empresa', 'Organización civil', 'Escuela', 'Vecinos'))
);

CREATE TABLE srp.bitacora (
  id                         uuid           NOT NULL,
  fecha                      timestamptz    NOT NULL,
  usuario_id                 uuid           NOT NULL,
  usuario_nombre             text           NOT NULL,
  perfil                     text           NOT NULL,
  accion                     text           NOT NULL,
  entidad                    text           NOT NULL,
  entidad_id                 text           NOT NULL,
  detalle                    text           NOT NULL,
  CONSTRAINT bitacora_pk PRIMARY KEY (id),
  CONSTRAINT bitacora_perfil_valido CHECK (perfil IN ('CABO', 'COORDINADOR', 'DIRECTIVO', 'ADMIN')),
  CONSTRAINT bitacora_accion_valido CHECK (accion IN ('CREADO', 'EDITADO', 'ELIMINADO', 'RESTAURADO', 'SUSTITUIDO', 'RELEVO', 'APOYO', 'ACTIVADO', 'DESACTIVADO', 'FOLIO_ASIGNADO')),
  CONSTRAINT bitacora_entidad_valido CHECK (entidad IN ('plantacion', 'usuario', 'catalogo', 'jornada', 'carga'))
);
CREATE INDEX bitacora_entidad_id ON srp.bitacora (entidad_id);

CREATE TABLE srp.jornadas (
  id                         uuid           NOT NULL,
  nombre                     text           NOT NULL,
  ubicacion                  text           NOT NULL,
  programa_id                text           NOT NULL,
  lat                        numeric(9,6)   NULL,
  lng                        numeric(9,6)   NULL,
  punto_origen               text           NULL,
  gps_precision_m            integer        NULL,
  alcaldia_cve               text           NULL,
  alcaldia                   text           NULL,
  colonia_cve                text           NULL,
  colonia                    text           NULL,
  fecha                      date           NOT NULL,
  comentarios                text           NOT NULL,
  cabo_id                    uuid           NOT NULL,
  organizacion_id            text           NOT NULL,
  estatus                    text           NOT NULL,
  fecha_inicio               timestamptz    NOT NULL,
  fecha_cierre               timestamptz    NULL,
  encargado_id               uuid           NULL,
  relevo_id                  uuid           NULL,
  relevos                    jsonb          NOT NULL,
  solicitante_id             text           NULL,
  solicitante_otro           text           NOT NULL,
  solicitud_descripcion      text           NOT NULL,
  editado_por_id             uuid           NULL,
  fecha_ultima_edicion       timestamptz    NULL,
  arboles_previstos          integer        NOT NULL,
  puntos_revisados           uuid[]         NOT NULL,
  reporte_en                 timestamptz    NULL,
  carga_id                   uuid           NULL,
  personal                   text           NOT NULL,
  apoyo                      text           NOT NULL,
  observaciones              text           NOT NULL,
  chofer                     text           NOT NULL,
  vehiculo_modelo            text           NOT NULL,
  vehiculo_placa             text           NOT NULL,
  vehiculo_tipo              text           NOT NULL,
  vehiculo_id                text           NULL,
  hora                       varchar(5)     NOT NULL,
  cabos_apoyo                jsonb          NOT NULL DEFAULT '[]'::jsonb,
  CONSTRAINT jornadas_pk PRIMARY KEY (id),
  CONSTRAINT jornadas_estatus_valido CHECK (estatus IN ('abierta', 'cerrada')),
  CONSTRAINT jornadas_arboles_previstos_rango CHECK (arboles_previstos BETWEEN 1 AND 9999),
  CONSTRAINT jornadas_hora_formato CHECK (hora = '' OR hora ~ '^([01]\d|2[0-3]):[0-5]\d$'),
  CONSTRAINT jornadas_relevos_lista CHECK (jsonb_typeof(relevos) = 'array'),
  CONSTRAINT jornadas_cabos_apoyo_lista CHECK (jsonb_typeof(cabos_apoyo) = 'array'),
  CONSTRAINT jornadas_cabos_apoyo_forma CHECK (NOT (cabos_apoyo @? '$[*] ? (@.type() != "object" || !exists(@.cabo_id) || @.cabo_id.type() != "string" || !(@.cabo_id like_regex "^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$") || !exists(@.desde) || !exists(@.por_id) || (exists(@.fin) && @.fin != null && @.fin != "terminado" && @.fin != "quitado"))'))
);
CREATE INDEX jornadas_cabo_id ON srp.jornadas (cabo_id);

-- Llaves foráneas, cuando ya existen todas las tablas. Lo que está en uso no se elimina (se
-- desactiva), así que ninguna borra en cascada.
ALTER TABLE srp.plantaciones ADD CONSTRAINT plantaciones_cabo_id_fk FOREIGN KEY (cabo_id) REFERENCES srp.usuarios (id) DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE srp.plantaciones ADD CONSTRAINT plantaciones_especie_id_fk FOREIGN KEY (especie_id) REFERENCES srp.especies (id) DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE srp.plantaciones ADD CONSTRAINT plantaciones_programa_id_fk FOREIGN KEY (programa_id) REFERENCES srp.programas (id) DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE srp.plantaciones ADD CONSTRAINT plantaciones_jornada_id_fk FOREIGN KEY (jornada_id) REFERENCES srp.jornadas (id) DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE srp.plantaciones ADD CONSTRAINT plantaciones_sustituye_id_fk FOREIGN KEY (sustituye_id) REFERENCES srp.plantaciones (id) DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE srp.plantaciones ADD CONSTRAINT plantaciones_sustituido_por_id_fk FOREIGN KEY (sustituido_por_id) REFERENCES srp.plantaciones (id) DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE srp.plantaciones ADD CONSTRAINT plantaciones_editado_por_id_fk FOREIGN KEY (editado_por_id) REFERENCES srp.usuarios (id) DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE srp.usuarios ADD CONSTRAINT usuarios_organizacion_id_fk FOREIGN KEY (organizacion_id) REFERENCES srp.instituciones (id) DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE srp.usuarios ADD CONSTRAINT usuarios_area_id_fk FOREIGN KEY (area_id) REFERENCES srp.areas (id) DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE srp.usuarios ADD CONSTRAINT usuarios_creado_por_id_fk FOREIGN KEY (creado_por_id) REFERENCES srp.usuarios (id) DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE srp.usuarios ADD CONSTRAINT usuarios_editado_por_id_fk FOREIGN KEY (editado_por_id) REFERENCES srp.usuarios (id) DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE srp.programas ADD CONSTRAINT programas_creado_por_id_fk FOREIGN KEY (creado_por_id) REFERENCES srp.usuarios (id) DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE srp.programas ADD CONSTRAINT programas_editado_por_id_fk FOREIGN KEY (editado_por_id) REFERENCES srp.usuarios (id) DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE srp.areas ADD CONSTRAINT areas_creado_por_id_fk FOREIGN KEY (creado_por_id) REFERENCES srp.usuarios (id) DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE srp.areas ADD CONSTRAINT areas_editado_por_id_fk FOREIGN KEY (editado_por_id) REFERENCES srp.usuarios (id) DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE srp.especies ADD CONSTRAINT especies_creado_por_id_fk FOREIGN KEY (creado_por_id) REFERENCES srp.usuarios (id) DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE srp.especies ADD CONSTRAINT especies_editado_por_id_fk FOREIGN KEY (editado_por_id) REFERENCES srp.usuarios (id) DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE srp.vehiculos ADD CONSTRAINT vehiculos_creado_por_id_fk FOREIGN KEY (creado_por_id) REFERENCES srp.usuarios (id) DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE srp.vehiculos ADD CONSTRAINT vehiculos_editado_por_id_fk FOREIGN KEY (editado_por_id) REFERENCES srp.usuarios (id) DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE srp.instituciones ADD CONSTRAINT instituciones_creado_por_id_fk FOREIGN KEY (creado_por_id) REFERENCES srp.usuarios (id) DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE srp.instituciones ADD CONSTRAINT instituciones_editado_por_id_fk FOREIGN KEY (editado_por_id) REFERENCES srp.usuarios (id) DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE srp.solicitantes ADD CONSTRAINT solicitantes_creado_por_id_fk FOREIGN KEY (creado_por_id) REFERENCES srp.usuarios (id) DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE srp.solicitantes ADD CONSTRAINT solicitantes_editado_por_id_fk FOREIGN KEY (editado_por_id) REFERENCES srp.usuarios (id) DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE srp.jornadas ADD CONSTRAINT jornadas_programa_id_fk FOREIGN KEY (programa_id) REFERENCES srp.programas (id) DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE srp.jornadas ADD CONSTRAINT jornadas_cabo_id_fk FOREIGN KEY (cabo_id) REFERENCES srp.usuarios (id) DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE srp.jornadas ADD CONSTRAINT jornadas_organizacion_id_fk FOREIGN KEY (organizacion_id) REFERENCES srp.instituciones (id) DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE srp.jornadas ADD CONSTRAINT jornadas_encargado_id_fk FOREIGN KEY (encargado_id) REFERENCES srp.usuarios (id) DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE srp.jornadas ADD CONSTRAINT jornadas_relevo_id_fk FOREIGN KEY (relevo_id) REFERENCES srp.usuarios (id) DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE srp.jornadas ADD CONSTRAINT jornadas_solicitante_id_fk FOREIGN KEY (solicitante_id) REFERENCES srp.solicitantes (id) DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE srp.jornadas ADD CONSTRAINT jornadas_editado_por_id_fk FOREIGN KEY (editado_por_id) REFERENCES srp.usuarios (id) DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE srp.jornadas ADD CONSTRAINT jornadas_vehiculo_id_fk FOREIGN KEY (vehiculo_id) REFERENCES srp.vehiculos (id) DEFERRABLE INITIALLY IMMEDIATE;

-- Para quien administre la base: qué es cada tabla y cada campo, tomado del diccionario de datos
COMMENT ON TABLE srp.plantaciones IS 'Un renglón por ejemplar plantado. Es el registro individual de campo; todo lo demás (partes, tableros, cifra pública) se construye encima.';
COMMENT ON COLUMN srp.plantaciones.id IS 'UUID v4; Se fija al abrir la ficha de revisión y es el que se guarda (idPrevisto); no cambia al editar. En Fase 2 es la clave de idempotencia del envío (R4)';
COMMENT ON COLUMN srp.plantaciones.estatus IS 'estatus_plantacion; Nace `activo`; «Eliminar» lo marca `eliminado`, nunca borra (Norma 7.4). Un registro eliminado sigue contando en el uso de catálogos y cuentas. «Sustituir» lo marca `sustituido` al guardar su sustituto: deja de contar como plantado y conserva su historial';
COMMENT ON COLUMN srp.plantaciones.cabo_id IS '→ usuarios.id; Quien captura. Al editar se conserva: el autor no cambia de manos aunque corrija un coordinador o la administración';
COMMENT ON COLUMN srp.plantaciones.lat IS 'Grados decimales WGS84, 6 decimales, dentro de CONFIG.MAPA.LIMITES; Del botón de ubicación, de tocar el mapa o de la captura a mano; se cambia moviendo el punto, no tecleando. Fuera del ámbito de la CDMX el punto se rechaza';
COMMENT ON COLUMN srp.plantaciones.lng IS 'Ídem; Ídem. Al guardar en GeoJSON el orden es [lng, lat]';
COMMENT ON COLUMN srp.plantaciones.punto_origen IS 'punto_origen; Lo determina la acción con la que se colocó el punto, no una elección. Es la prueba de cómo se obtuvo la coordenada cuando no hay fotografía';
COMMENT ON COLUMN srp.plantaciones.gps_precision_m IS 'Metros, entero; null salvo con GPS; Existe si y sólo si punto_origen = gps: al mover el punto a mano se borra. La auditoría lo comprueba. En Fase 2 alimenta la regla de duplicados';
COMMENT ON COLUMN srp.plantaciones.folio IS '`AAA-000-00000` (SRP.folio.PATRON): clave de la celda UGA y consecutivo de la celda; UNIQUE. AAA es el prefijo de la celda, no la alcaldía del árbol (difieren en el 4.3 % del territorio); Con datos reales, nulo en toda la Fase 1: lo asigna el servidor una sola vez al sincronizar (R3), es inmutable (R7) y no lleva la especie ni el año. El consecutivo sale de una secuencia perpetua por celda, nunca de MAX+1 (R5–R6). Con datos de prueba lo llena el servidor simulado, marcado «(simulado)» en pantalla y en cada renglón del PDF; su secuencia vive en cada teléfono y dos teléfonos pueden repetir números. Sin alcaldía o con capas incompletas no se emite';
COMMENT ON COLUMN srp.plantaciones.especie_id IS '→ especies.id (id_especie ESP-0000); Obligatoria salvo con «Otra especie», donde queda nula. El registro guarda sólo la clave; género, epíteto, distribución, forma de crecimiento, id_snib e id_enciclovida se obtienen del catálogo';
COMMENT ON COLUMN srp.plantaciones.especie_otra IS 'Texto libre; '''' salvo con «Otra especie»; Obligatoria cuando especie_id es nula. Se vacía al elegir una especie del catálogo';
COMMENT ON COLUMN srp.plantaciones.alcaldia_cve IS 'alcaldia_cve; Derivada del punto contra la capa de alcaldías. Llave para unir con el esquema territorio del SIA. Nula si el punto cae en un hueco de la capa (se avisa, no se impide guardar)';
COMMENT ON COLUMN srp.plantaciones.alcaldia IS 'Nombre de la alcaldía según la capa; Copia del nombre para leerse sin cargar la capa. Se rederiva cada vez que el punto se mueve; se puede rederivar en lote si la capa cambia (capa_version). Un punto dentro del margen del límite toma la alcaldía más cercana';
COMMENT ON COLUMN srp.plantaciones.colonia_cve IS 'colonia_cve; Nula fuera de la zona urbana (suelo de conservación): no es defecto. En solape gana la colonia más pequeña';
COMMENT ON COLUMN srp.plantaciones.colonia IS 'Nombre como viene en la capa, mayúsculas y tipo entre paréntesis; Capa definitiva (IECM 2022): las colonias del IECM son la unidad oficial de reporte';
COMMENT ON COLUMN srp.plantaciones.uga IS 'uga; Celda vigente del punto. Su prefijo es el de la celda y NO la alcaldía del punto (difieren en el 4.3 % del territorio); la alcaldía sale de su propia capa. Cambia si el punto se corrige; la celda con que se asignó el folio la congela el servidor (S-02)';
COMMENT ON COLUMN srp.plantaciones.uga_borde_m IS 'Metros enteros ≥ 0; nulo sin celda; Distancia del punto al borde de su celda UGA, al derivar. Si es menor que gps_precision_m, la celda del folio podría ser la vecina: el servidor la decide con la regla que fije el SIA';
COMMENT ON COLUMN srp.plantaciones.capa_version IS '`alcaldias=v;uga=v;colonias=v`; Con qué versión de cada capa se derivó; permite rehacer alcaldia/colonia/uga cuando el SIA entregue las capas definitivas';
COMMENT ON COLUMN srp.plantaciones.programa_id IS '→ programas.id; Es el de su jornada: se toma al registrar, cambia cuando cambia el de la jornada —también en los eliminados, en la misma transacción— y al mover el árbol toma el de su jornada nueva';
COMMENT ON COLUMN srp.plantaciones.fecha_plantacion IS 'AAAA-MM-DD, ≤ hoy; El día en que se plantó el árbol, entre la fecha de su jornada y hoy. Arranca con la fecha de la jornada el día en que la jornada se inicia y con la de hoy los días siguientes; lo elegido se conserva para el árbol siguiente de la misma jornada. Un sustituto lleva la fecha de la sustitución, no anterior a la plantación del árbol perdido. Si cambia la fecha de la jornada, la toman los árboles del día de inicio (también los eliminados, en la misma transacción); al mover el árbol a otra jornada, la de la jornada nueva si era del día de inicio, y si no conserva la suya (nunca antes del inicio de la jornada nueva); al restaurarlo, la suya, salvo que la jornada empiece después';
COMMENT ON COLUMN srp.plantaciones.jornada_id IS '→ jornadas.id; La jornada activa al registrar. Cambia sólo con «Mover a otra jornada» en Jornadas, que también ajusta fecha_plantacion y programa_id';
COMMENT ON COLUMN srp.plantaciones.sustituye_id IS '→ plantaciones.id; Sólo en el árbol que reemplaza a uno perdido; nulo en los demás. Se registra en la jornada del árbol perdido';
COMMENT ON COLUMN srp.plantaciones.motivo_sustitucion IS 'motivo_sustitucion; Obligatorio en un sustituto; nulo en los demás';
COMMENT ON COLUMN srp.plantaciones.motivo_sustitucion_otro IS 'Texto libre ≤ 120; '''' salvo con motivo OTRO; Obligatorio cuando motivo_sustitucion es OTRO';
COMMENT ON COLUMN srp.plantaciones.sustituido_por_id IS '→ plantaciones.id; Sólo en el árbol perdido, junto con estatus `sustituido`. Si se elimina el sustituto, vuelve a nulo y el árbol a `activo`';
COMMENT ON COLUMN srp.plantaciones.sitio_plantacion IS 'sitio_plantacion; Cada árbol nuevo empieza en `suelo`; el sustituto toma el del árbol que reemplaza y la carga masiva pone `suelo`. Los árboles guardados antes de existir el campo quedan en `suelo` (migración 11 del teléfono); el servidor pone `suelo` si una versión anterior de la aplicación no lo manda';
COMMENT ON COLUMN srp.plantaciones.comentarios IS 'Texto libre ≤ 500; '''' si no se escribe; Entra al reporte PDF en «Comentarios por ejemplar», al final, sólo los árboles que lo tienen. Un registro sin la llave se lee como «Sin comentarios»';
COMMENT ON COLUMN srp.plantaciones.foto_base64 IS 'data:image/jpeg;base64,… ya comprimida (≤ 800×600, calidad 0.7); Incrustada en el registro en Fase 1. En Fase 2 sale a archivo, como en los otros módulos del SIA (pendiente «Dónde viven las fotografías»)';
COMMENT ON COLUMN srp.plantaciones.foto_id IS 'UUID v4; null sin foto; Identificador de la imagen, para cuando viva como archivo';
COMMENT ON COLUMN srp.plantaciones.fecha_registro IS 'ISO 8601 con zona (-06:00); Cuándo se guardó por primera vez. Distinta de fecha_plantacion';
COMMENT ON COLUMN srp.plantaciones.fecha_ultima_edicion IS 'ISO 8601; Nula hasta la primera edición; también se pone al eliminar';
COMMENT ON COLUMN srp.plantaciones.editado_por_id IS '→ usuarios.id; Quién hizo la última edición (o la eliminación)';
COMMENT ON COLUMN srp.plantaciones.calle_estado IS 'calle_estado; Lo pone el servidor al recibir el árbol y cada vez que se corrige el punto, con la capa territorio.calles: `ok` si hay un tramo a 40 m o menos, `lejos` si no, `bosque` si el punto está dentro de un bosque urbano (sin calle, aunque haya una vialidad junto). Nulo mientras no se calcula: un árbol sin enviar, o un servidor que todavía no tiene la capa. Con datos de prueba lo pone el servidor simulado, con la copia ligera de la capa (assets/calles/)';
COMMENT ON COLUMN srp.plantaciones.calle_clave IS 'Clave INEGI del tramo, de 19 dígitos, válida para su calle_version; El tramo más cercano. Una clave sólo vale para su versión de la capa: con otra versión se pasa por territorio.calles_equivalencia';
COMMENT ON COLUMN srp.plantaciones.calle_version IS 'Versión vigente de territorio.calles con que se calculó, como `1.0.0`: la de territorio.version_capa del SIA o, si no la registró, la del paquete (srp.version_calles); CALL srp.recalcular_calles() vuelve a calcular, por tandas, los árboles sin calle o de otra versión, después de instalar o actualizar la capa';
COMMENT ON COLUMN srp.plantaciones.calle IS 'Nombre del tramo (`nombre` de la capa); «calle sin nombre» si no tiene; Sólo con calle_estado = ok; si no, nulo, como los demás campos de la calle';
COMMENT ON COLUMN srp.plantaciones.calle_entre_1 IS 'La calle de una esquina del tramo (`entre_1`); nula si el tramo no tiene salida por ese lado; Con una sola esquina, o con la misma calle en las dos, la pantalla dice «a la altura de»';
COMMENT ON COLUMN srp.plantaciones.calle_entre_2 IS 'La calle de la otra esquina (`entre_2`)';
COMMENT ON COLUMN srp.plantaciones.calle_esquina IS 'Otra calle casi igual de cerca: a menos de 4 m más que la del tramo; Avisa que el árbol podría contarse en la otra calle';
COMMENT ON COLUMN srp.plantaciones.vialidad_red IS 'vialidad_red; `red_vial` del tramo';
COMMENT ON COLUMN srp.plantaciones.vialidad_tipo IS 'En la red primaria, «Vía primaria» o «Vía de acceso controlado» (`tipo_via`); nulo en las demás';
COMMENT ON COLUMN srp.plantaciones.calle_atiende IS 'Quién atiende el tramo (`atiende`): «Gobierno de CDMX», «Alcaldía X», «Alcaldías X y Y», «Concesión», «Gobierno Federal» o «Particular»; Todo tramo de la capa lo dice; si faltara, la pantalla dice «quién la atiende, por confirmar», nunca «de la alcaldía»';
COMMENT ON COLUMN srp.plantaciones.calle_llave IS 'Nombre para comparar (`llave`): sin tipo, acentos ni mayúsculas; nulo sin nombre; En el informe y en Supervisión, una misma calle es su llave dentro de la alcaldía del árbol';
COMMENT ON COLUMN srp.plantaciones.calle_distancia_m IS 'Metros enteros del árbol al tramo, de 0 a 40';
COMMENT ON TABLE srp.usuarios IS 'Cuentas del sistema. Una por persona; el perfil decide qué puede hacer (js/permisos.js, fuente única).';
COMMENT ON COLUMN srp.usuarios.id IS 'UUID v4; en el servidor, también la primera cuenta, que crea el SIA. Sólo la versión de prueba usa identificadores como `u-admin-1`';
COMMENT ON COLUMN srp.usuarios.correo IS 'Correo válido, en minúsculas, único; Identifica la cuenta y sirve para entrar; no se puede cambiar después. No tiene que ser institucional';
COMMENT ON COLUMN srp.usuarios.nombre_completo IS 'Texto, hasta 160: nombre y al menos un apellido; Un solo campo. Sustituye a nombre, apellido_paterno y apellido_materno: al abrir, las cuentas que los tenían se unen aquí (js/almacen.js normalizar)';
COMMENT ON COLUMN srp.usuarios.organizacion_id IS '→ instituciones.id; La institución de la cuenta. En el alta se elige primero el tipo (Alcaldía, Gobierno de la CDMX, Empresa privada, Organización civil) y luego la institución de la lista; las que falten las agrega la Administración en Catálogos › Instituciones, a solicitud. Sólo SEDEMA (o-sedema) tiene área y ADMIN; las cuentas de fuera son CABO o COORDINADOR, y el cabo depende de un coordinador de su misma institución. Al abrir, las cuentas sin institución quedan en SEDEMA';
COMMENT ON COLUMN srp.usuarios.area_id IS '→ areas.id (DGSANPAVA, Oficina de la Secretaría, Sistema de Información Ambiental, DGEIRA); Obligatoria en cuentas de SEDEMA; nula en las de otras organizaciones';
COMMENT ON COLUMN srp.usuarios.cargo_rol IS 'Texto libre; Descriptivo; no gobierna permisos';
COMMENT ON COLUMN srp.usuarios.perfil IS 'perfil; Decide alcance y acciones. Una cuenta de administración no puede quitarse a sí misma el perfil ADMIN. Un perfil desconocido queda sin permisos y se avisa. ADMIN sólo en SEDEMA; fuera, CABO, COORDINADOR o DIRECTIVO';
COMMENT ON COLUMN srp.usuarios.activo IS 'true/false; Inactiva no puede entrar; sus registros se conservan a su nombre. Con registros a su nombre no se elimina, se desactiva';
COMMENT ON COLUMN srp.usuarios.fecha_creacion IS 'ISO 8601; Cuándo se dio de alta la cuenta; mismo nombre que en catálogos';
COMMENT ON COLUMN srp.usuarios.creado_por_id IS '→ usuarios.id; Quién dio de alta la cuenta; mismo nombre que en catálogos';
COMMENT ON COLUMN srp.usuarios.fecha_ultima_edicion IS 'ISO 8601';
COMMENT ON COLUMN srp.usuarios.editado_por_id IS '→ usuarios.id';
COMMENT ON TABLE srp.programas IS 'Los programas de plantación. La jornada elige uno y sus árboles lo toman. Cada programa dice qué tipos de institución, además de la Secretaría, pueden usarlo.';
COMMENT ON COLUMN srp.programas.id IS 'UUID v4; los de arranque: p-refor, p-centro, p-palmeras, p-compensaciones; Es lo que guardan plantaciones.programa_id y jornadas.programa_id';
COMMENT ON COLUMN srp.programas.clave IS '`[A-Z0-9_]{2,30}`, única; Se sugiere del nombre, editable antes de guardar, fija después';
COMMENT ON COLUMN srp.programas.nombre IS 'Texto, único';
COMMENT ON COLUMN srp.programas.activo IS 'true/false; Inactivo deja de ofrecerse; los registros que ya lo usan no cambian. Con uso no se elimina';
COMMENT ON COLUMN srp.programas.creado_por_id IS '→ usuarios.id';
COMMENT ON COLUMN srp.programas.fecha_creacion IS 'ISO 8601';
COMMENT ON COLUMN srp.programas.editado_por_id IS '→ usuarios.id';
COMMENT ON COLUMN srp.programas.fecha_ultima_edicion IS 'ISO 8601';
COMMENT ON COLUMN srp.programas.tipos_organizacion IS 'Lista de tipo_organizacion; [] = sólo SEDEMA; Los tipos de institución que, además de SEDEMA, pueden elegir el programa al iniciar o editar una jornada; SEDEMA puede usar todos. Lo marca la Administración. Un programa nuevo empieza vacío. De arranque: Reforestación Urbana, Alcaldía, Gobierno de la CDMX y Organización civil; Centro Histórico, Gobierno de la CDMX; Palmeras, Empresa privada; Compensaciones, Territorios de Paz, Utopías y Solicitud especial, vacío. Al abrir, un programa sin el dato recibe el de arranque o, si lo agregó la Administración, vacío';
COMMENT ON TABLE srp.areas IS 'Las áreas de la Secretaría a las que pertenece una cuenta. Las cuentas de otras instituciones no llevan área.';
COMMENT ON COLUMN srp.areas.id IS 'UUID v4; las de arranque: a-dgsanpava, a-oficina, a-sia, a-dgeira; Es lo que guarda usuarios.area_id';
COMMENT ON COLUMN srp.areas.clave IS '`[A-Z0-9_]{2,30}`, única; Se sugiere del nombre, editable antes de guardar, fija después';
COMMENT ON COLUMN srp.areas.nombre IS 'Texto, único';
COMMENT ON COLUMN srp.areas.activo IS 'true/false; Inactivo deja de ofrecerse; los registros que ya lo usan no cambian. Con uso no se elimina';
COMMENT ON COLUMN srp.areas.creado_por_id IS '→ usuarios.id';
COMMENT ON COLUMN srp.areas.fecha_creacion IS 'ISO 8601';
COMMENT ON COLUMN srp.areas.editado_por_id IS '→ usuarios.id';
COMMENT ON COLUMN srp.areas.fecha_ultima_edicion IS 'ISO 8601';
COMMENT ON TABLE srp.especies IS 'El catálogo de especies: el real del SIA, 79 de arranque, más las que agregue la Administración. Lleva los datos taxonómicos, si pertenece a la paleta vegetal de la Secretaría, si su fruto es comestible y las llaves externas al SNIB y a EncicloVida.';
COMMENT ON COLUMN srp.especies.id IS 'id_especie; Es la propia clave ESP-0000. Es lo que guarda plantaciones.especie_id';
COMMENT ON COLUMN srp.especies.clave IS 'id_especie; Consecutivo ESP-0000 que asigna el sistema; nunca se escribe ni se reutiliza';
COMMENT ON COLUMN srp.especies.nombre IS 'Texto, único; Es el nombre_comun del catálogo del SIA: la etiqueta de campo';
COMMENT ON COLUMN srp.especies.activo IS 'true/false; Inactivo deja de ofrecerse; los registros que ya lo usan no cambian. Con uso no se elimina';
COMMENT ON COLUMN srp.especies.creado_por_id IS '→ usuarios.id; null en las especies del SIA';
COMMENT ON COLUMN srp.especies.fecha_creacion IS 'ISO 8601; en las especies del SIA, la fecha de corte';
COMMENT ON COLUMN srp.especies.editado_por_id IS '→ usuarios.id';
COMMENT ON COLUMN srp.especies.fecha_ultima_edicion IS 'ISO 8601';
COMMENT ON COLUMN srp.especies.nombre_cientifico IS 'Género + epíteto, sin autoría ni subgénero; único; Validado: inicial mayúscula y al menos dos palabras';
COMMENT ON COLUMN srp.especies.otros_nombres_comunes IS 'Nombres separados por coma y espacio; '''' si no hay; Un mismo nombre puede señalar a varias especies: la búsqueda las ofrece todas, nunca resuelve sola';
COMMENT ON COLUMN srp.especies.tipo_distribucion IS 'tipo_distribucion; Campo del SNIB; sustituye a Nativa/Introducida';
COMMENT ON COLUMN srp.especies.formadecrecimiento IS 'Árbol · Arbusto · Palma · Liana · Hierba · Sufrútice, varios separados por coma y espacio; '''' si no hay; Literal de la ficha técnica';
COMMENT ON COLUMN srp.especies.paleta_vegetal IS 'paleta_vegetal; Obligatorio al dar de alta. Sí en las 76 del catálogo original; No en las que se dieron de alta fuera de la paleta. Estar fuera no impide registrar árboles';
COMMENT ON COLUMN srp.especies.fruto_comestible IS 'fruto_comestible; Obligatorio al dar de alta: Sí, No o Por determinar, sin valor por omisión. Captura manual del área técnica; no sale de CONABIO';
COMMENT ON COLUMN srp.especies.id_snib IS 'Número + ANGIO o GIMNO (IdCAT); Llave externa al Catálogo Taxonómico de la Biota; puede venir vacía (Quercus rubra)';
COMMENT ON COLUMN srp.especies.id_enciclovida IS 'Entero; Llave para reconsultar la ficha (enciclovida.mx/especies/{id}.json); más completa que el IdCAT';
COMMENT ON TABLE srp.vehiculos IS 'Los vehículos de las cuadrillas. Se eligen en el cierre de la jornada, que copia placa, modelo y tipo. En la versión de prueba llevan placas ficticias; los reales se cargan en el servidor.';
COMMENT ON COLUMN srp.vehiculos.id IS '«v-» más la placa sin espacios en los de arranque; UUID v4 en los que se agreguen; Es lo que guarda jornadas.vehiculo_id';
COMMENT ON COLUMN srp.vehiculos.clave IS 'La placa sin espacios ni guiones; única; Sale de la placa al darlo de alta y no se muestra; dos placas que sólo difieren en espacios son la misma';
COMMENT ON COLUMN srp.vehiculos.nombre IS 'Texto, único; Es la placa, en mayúsculas: «PRU 005». Se copia a jornadas.vehiculo_placa';
COMMENT ON COLUMN srp.vehiculos.activo IS 'true/false; Inactivo deja de ofrecerse; los registros que ya lo usan no cambian. Con uso no se elimina';
COMMENT ON COLUMN srp.vehiculos.creado_por_id IS '→ usuarios.id; null en los vehículos de arranque';
COMMENT ON COLUMN srp.vehiculos.fecha_creacion IS 'ISO 8601';
COMMENT ON COLUMN srp.vehiculos.editado_por_id IS '→ usuarios.id';
COMMENT ON COLUMN srp.vehiculos.fecha_ultima_edicion IS 'ISO 8601';
COMMENT ON COLUMN srp.vehiculos.modelo IS 'Texto, inicial mayúscula: «Dodge», «Internacional»; Obligatorio. Se copia a jornadas.vehiculo_modelo al elegir la placa en el cierre';
COMMENT ON COLUMN srp.vehiculos.tipo_vehiculo IS 'Texto, inicial mayúscula: Pipa · Pick up · Doble cabina · Estacas · Redilas · Grúa; se proponen los que ya hay; Obligatorio. Agrupa la lista de placas del cierre y se copia a jornadas.vehiculo_tipo';
COMMENT ON TABLE srp.instituciones IS 'Las instituciones que ejecutan plantaciones y tienen cuentas: la Secretaría, las 16 alcaldías, otras dependencias, empresas y organizaciones civiles. De ellas depende el alcance de un directivo de fuera de la Secretaría.';
COMMENT ON COLUMN srp.instituciones.id IS 'UUID v4; las de arranque: o-sedema, o-paot, o-sobse, o-green-cover, o-reforestamos, o-alc-09002…o-alc-09017; Es lo que guardan usuarios.organizacion_id y jornadas.organizacion_id';
COMMENT ON COLUMN srp.instituciones.clave IS '`[A-Z0-9_]{2,30}`, única; La pone el sistema a partir del nombre y no se muestra';
COMMENT ON COLUMN srp.instituciones.nombre IS 'Texto, único; Único entre todas; las alcaldías sin la palabra «Alcaldía» (la pone la pantalla)';
COMMENT ON COLUMN srp.instituciones.activo IS 'true/false; Inactivo deja de ofrecerse; los registros que ya lo usan no cambian. Con uso no se elimina';
COMMENT ON COLUMN srp.instituciones.creado_por_id IS '→ usuarios.id';
COMMENT ON COLUMN srp.instituciones.fecha_creacion IS 'ISO 8601';
COMMENT ON COLUMN srp.instituciones.editado_por_id IS '→ usuarios.id';
COMMENT ON COLUMN srp.instituciones.fecha_ultima_edicion IS 'ISO 8601';
COMMENT ON COLUMN srp.instituciones.tipo_organizacion IS 'tipo_organizacion; Obligatorio: se elige al agregarla en Catálogos (nunca Alcaldía: las 16 son fijas) y no cambia. Las alcaldías se guardan sin la palabra «Alcaldía» en el nombre';
COMMENT ON TABLE srp.solicitantes IS 'Quién solicita una jornada. No son quienes plantan ni tienen cuentas: por eso van aparte de las instituciones.';
COMMENT ON COLUMN srp.solicitantes.id IS 'UUID v4; los de arranque: s-alc-09002…s-alc-09017, s-oficina-secretaria, s-sobse, s-segiagua, s-jefatura, s-diputados; Es lo que guarda jornadas.solicitante_id';
COMMENT ON COLUMN srp.solicitantes.clave IS '`[A-Z0-9_]{2,30}`, única; La pone el sistema a partir del nombre y no se muestra';
COMMENT ON COLUMN srp.solicitantes.nombre IS 'Texto, único; Único entre todos; las alcaldías sin la palabra «Alcaldía»: su tipo las agrupa en la lista';
COMMENT ON COLUMN srp.solicitantes.activo IS 'true/false; Inactivo deja de ofrecerse; los registros que ya lo usan no cambian. Con uso no se elimina';
COMMENT ON COLUMN srp.solicitantes.creado_por_id IS '→ usuarios.id';
COMMENT ON COLUMN srp.solicitantes.fecha_creacion IS 'ISO 8601';
COMMENT ON COLUMN srp.solicitantes.editado_por_id IS '→ usuarios.id';
COMMENT ON COLUMN srp.solicitantes.fecha_ultima_edicion IS 'ISO 8601';
COMMENT ON COLUMN srp.solicitantes.tipo_solicitante IS 'tipo_solicitante; Obligatorio. Agrupa la lista «Quién lo solicita» y la tabla del catálogo. Se elige al agregarlo y se puede corregir después';
COMMENT ON TABLE srp.bitacora IS 'Quién, cuándo y qué, en cada alta, edición, eliminación, activación y desactivación (Norma 7.7). Sólo se escribe; se lee en el historial del detalle de cada registro.';
COMMENT ON COLUMN srp.bitacora.id IS 'UUID v4';
COMMENT ON COLUMN srp.bitacora.fecha IS 'ISO 8601';
COMMENT ON COLUMN srp.bitacora.usuario_id IS '→ usuarios.id';
COMMENT ON COLUMN srp.bitacora.usuario_nombre IS 'Nombre completo; Copia a propósito: si la cuenta se elimina, el historial sigue diciendo quién actuó';
COMMENT ON COLUMN srp.bitacora.perfil IS 'perfil; Con qué perfil actuó en ese momento';
COMMENT ON COLUMN srp.bitacora.accion IS 'accion_bitacora';
COMMENT ON COLUMN srp.bitacora.entidad IS 'entidad_bitacora';
COMMENT ON COLUMN srp.bitacora.entidad_id IS 'id de la tabla correspondiente; Se escribe en la misma transacción que el dato (guardarConBitacora)';
COMMENT ON COLUMN srp.bitacora.detalle IS 'Texto; '''' si no aplica; En una edición, la lista de campos que cambiaron';
COMMENT ON TABLE srp.jornadas IS 'Una jornada de plantación: se declara antes de registrar el primer árbol. Agrupa los registros, lleva la conciliación y la revisión, y guarda los datos de cierre del reporte.';
COMMENT ON COLUMN srp.jornadas.id IS 'UUID; Se fija al iniciar la jornada';
COMMENT ON COLUMN srp.jornadas.nombre IS 'Texto libre, hasta 120; Obligatorio al iniciar: el parque, la calle o el sitio. Es el nombre de la tarjeta en Jornadas y el «Jornada:» del reporte';
COMMENT ON COLUMN srp.jornadas.ubicacion IS 'Texto libre, hasta 200; '''' si no se escribe; Calle y número, entre calles o tramo, en «Dirección de la jornada». Va al reporte bajo el nombre de la jornada';
COMMENT ON COLUMN srp.jornadas.programa_id IS '→ programas.id; Obligatorio al iniciar. Sus árboles lo toman siempre: al registrar, al cambiarlo aquí y al moverlos a esta jornada. SEDEMA elige todos; las demás instituciones, los que tienen marcado su tipo en programas.tipos_organizacion. Con un solo programa posible viene ya elegido. El programa «Solicitud especial» (id p-solicitud) marca la jornada que atiende una solicitud de otra instancia: con él se piden quién lo solicita y la descripción. Es un valor del catálogo: la Administración puede renombrarlo o desactivarlo; el sistema lo reconoce por su id';
COMMENT ON COLUMN srp.jornadas.lat IS 'Grados decimales WGS84, 6 decimales; nulo sin ubicación; Latitud del punto de la jornada: detectado con el GPS al iniciar o escrito a mano cuando no hubo señal. No es la de ningún árbol';
COMMENT ON COLUMN srp.jornadas.lng IS 'Grados decimales WGS84, 6 decimales; nulo sin ubicación; siempre negativa; Longitud del punto de la jornada';
COMMENT ON COLUMN srp.jornadas.punto_origen IS '''gps'' o ''manual''; nulo sin ubicación; Cómo se obtuvo el punto de la jornada: con «Detectar ubicación» (gps) o escribiendo las coordenadas cuando no hubo señal en el sitio (manual). Lo determina la acción, no una elección';
COMMENT ON COLUMN srp.jornadas.gps_precision_m IS 'Metros enteros; nulo sin detección o con el punto escrito a mano; Margen del GPS al detectar. Existe sólo si punto_origen es gps';
COMMENT ON COLUMN srp.jornadas.alcaldia_cve IS 'cvegeo INEGI (09012); nulo sin detección o en hueco; Derivada de la capa de alcaldías con el punto detectado';
COMMENT ON COLUMN srp.jornadas.alcaldia IS 'Nombre de la alcaldía; nulo sin detección; Va a la franja de la jornada, a Jornadas y al reporte. No sustituye a la alcaldía de cada árbol';
COMMENT ON COLUMN srp.jornadas.colonia_cve IS 'CVEUT IECM; nulo sin detección o donde la capa no tiene colonia; Derivada de la capa de colonias con el punto detectado';
COMMENT ON COLUMN srp.jornadas.colonia IS 'Nombre de la colonia; nulo sin detección; Va a la franja, a Jornadas y al reporte';
COMMENT ON COLUMN srp.jornadas.fecha IS 'AAAA-MM-DD, no posterior a hoy; Día en que empieza la jornada. Sus árboles llevan cada uno su fecha de plantación, desde este día: una jornada puede durar varios días. Al cambiarla, la toman los árboles plantados el día de inicio; no puede quedar después de un árbol plantado otro día';
COMMENT ON COLUMN srp.jornadas.comentarios IS 'Texto libre, hasta 500; '''' si no se escribe; Van al reporte como «Comentarios de la jornada»';
COMMENT ON COLUMN srp.jornadas.cabo_id IS '→ usuarios.id; Titular: quien inició la jornada. No cambia con un relevo; cada árbol queda a nombre de quien lo capturó';
COMMENT ON COLUMN srp.jornadas.organizacion_id IS '→ instituciones.id; La institución que ejecuta la jornada: la de quien la inicia. Se fija al iniciar y no cambia aunque la cuenta cambie de organización. Al abrir, las jornadas sin organización quedan en SEDEMA (asignarOrganizacion). Las de otras instituciones no llevan chófer ni vehículo';
COMMENT ON COLUMN srp.jornadas.estatus IS 'estatus_jornada; Se cierra desde la franja o la revisión; se reabre desde la revisión o con «Registrar árbol»';
COMMENT ON COLUMN srp.jornadas.fecha_inicio IS 'ISO 8601; Ordena las jornadas del día: «Jornada 2 de 3»';
COMMENT ON COLUMN srp.jornadas.fecha_cierre IS 'ISO 8601; Nulo mientras está abierta';
COMMENT ON COLUMN srp.jornadas.encargado_id IS '→ usuarios.id; Para un cabo es él mismo (no se pregunta ni se muestra en el cierre; el reporte lo imprime); quien ve a varias personas lo elige sólo entre los cabos con registros ese día';
COMMENT ON COLUMN srp.jornadas.relevo_id IS '→ usuarios.id; El cabo que registra en lugar del titular: lo elige la coordinación entre los cabos activos de la institución de la jornada, con la jornada abierta. Nulo: registra el titular. Sólo quien registra en la jornada (este cabo o, sin relevo, el titular) agrega árboles en ella';
COMMENT ON COLUMN srp.jornadas.relevos IS '[{ cabo_id → usuarios.id, fecha ISO 8601, por_id → usuarios.id }]; [] sin relevos; Cada relevo hecho, también el que devuelve la jornada al titular: a quién se pasó, cuándo y quién lo hizo. Quien estuvo en un relevo sigue viendo la jornada y todos sus árboles, aunque sólo edita los suyos';
COMMENT ON COLUMN srp.jornadas.solicitante_id IS '→ solicitantes.id; Quién solicita la jornada, del catálogo de solicitantes (Catálogos › Solicitantes), que es aparte del de instituciones. No es quien ejecuta (organizacion_id): quien solicita no es quien planta. Nulo si la jornada es de otro programa o si la instancia no está en el catálogo. Obligatorio, este o solicitante_otro, con el programa «Solicitud especial»';
COMMENT ON COLUMN srp.jornadas.solicitante_otro IS 'Texto ≤ 120; '''' si no aplica; El nombre de la instancia que solicita cuando no está en el catálogo («Otra instancia»). Vacío con solicitante_id o en una jornada de otro programa';
COMMENT ON COLUMN srp.jornadas.solicitud_descripcion IS 'Texto ≤ 500, en varios renglones; '''' si no aplica; De qué se trata la solicitud; obligatoria con el programa «Solicitud especial». Vacía en una jornada de otro programa. Admite varios renglones: ahí cabe la referencia del oficio, si la hay';
COMMENT ON COLUMN srp.jornadas.editado_por_id IS '→ usuarios.id; nulo sin ediciones; Nulo hasta la primera edición, como en las demás tablas';
COMMENT ON COLUMN srp.jornadas.fecha_ultima_edicion IS 'ISO 8601; nulo sin ediciones; Nulo hasta la primera edición, como en las demás tablas';
COMMENT ON COLUMN srp.jornadas.arboles_previstos IS 'Entero 1–9999; Obligatorio al iniciar: cuántos árboles se van a plantar. Jornadas compara los registrados contra los previstos (faltan o sobran) y el reporte los imprime';
COMMENT ON COLUMN srp.jornadas.puntos_revisados IS '→ plantaciones.id; [] si nadie ha revisado; Puntos con aviso (duplicado, lejos, precisión) que alguien confirmó como correctos; el aviso deja de contarse, no se borra. Al mover un árbol a otra jornada su marca sale de ésta';
COMMENT ON COLUMN srp.jornadas.reporte_en IS 'ISO 8601; nulo si no se ha generado o si dejó de estar vigente; Se fija cuando el PDF se entrega (se descarga o se comparte), no al abrir la vista previa. Vuelve a nulo, con constancia en la bitácora, si la jornada se reabre o si uno de sus árboles se elimina, restaura, edita, mueve o sustituye: el reporte se genera de nuevo';
COMMENT ON COLUMN srp.jornadas.carga_id IS 'UUID v4 del lote de carga masiva; nulo en las jornadas iniciadas en campo; Lo pone la carga masiva de Configuración: todas las jornadas de un mismo archivo llevan la misma clave, que también es el entidad_id del renglón «carga» de la bitácora. Una jornada con carga_id no se cuenta como «sin reporte» en Supervisión';
COMMENT ON COLUMN srp.jornadas.personal IS 'Texto libre; Sólo en jornadas de SEDEMA; en las de otras instituciones no se pide y queda vacío';
COMMENT ON COLUMN srp.jornadas.apoyo IS 'Texto libre, varias líneas; Sólo en jornadas de SEDEMA; en las de otras instituciones no se pide y queda vacío';
COMMENT ON COLUMN srp.jornadas.observaciones IS 'Texto libre; Aquí se explica a mano una diferencia contra los árboles previstos';
COMMENT ON COLUMN srp.jornadas.chofer IS 'Texto libre; Sólo en jornadas de SEDEMA; en las de otras instituciones no se pide y queda vacío';
COMMENT ON COLUMN srp.jornadas.vehiculo_modelo IS 'Copia de vehiculos.modelo del vehículo elegido; '''' sin vehículo; Se copia del catálogo al guardar el cierre; no se escribe a mano. La migración 4 quita lo escrito a mano y el campo `vehiculo` de versiones anteriores';
COMMENT ON COLUMN srp.jornadas.vehiculo_placa IS 'Copia de vehiculos.nombre (la placa) del vehículo elegido; '''' sin vehículo; Se copia del catálogo al guardar el cierre; no se escribe a mano';
COMMENT ON COLUMN srp.jornadas.vehiculo_tipo IS 'Copia de vehiculos.tipo_vehiculo del vehículo elegido; '''' sin vehículo; Se copia del catálogo al guardar el cierre; no se escribe a mano';
COMMENT ON COLUMN srp.jornadas.vehiculo_id IS '→ vehiculos.id; El vehículo del catálogo; nulo sin vehículo. Con él se cuentan los que más usa cada encargado. Sólo del catálogo: sin «Otro vehículo»';
COMMENT ON COLUMN srp.jornadas.hora IS 'HH:MM, de 00:00 a 23:59; '''' si no se elige; La aplicación no arma la vista previa del reporte sin ella; '''' en las jornadas que todavía no tienen datos de cierre y en las anteriores a esta regla';
COMMENT ON COLUMN srp.jornadas.cabos_apoyo IS '[{ cabo_id → usuarios.id, desde ISO 8601, por_id → usuarios.id, hasta ISO 8601 o nulo, fin «terminado», «quitado» o nulo }]; [] en una jornada de un solo cabo; Jornada compartida: la abre la Coordinación, que queda como titular, y le agrega cabos activos de su institución, que registran a la vez. Un cabo de apoyo vigente (sin hasta) registra hasta que toca «Terminar mi parte» (fin «terminado») o la Coordinación lo quita (fin «quitado»); volver a marcarlo lo deja vigente otra vez. Cada cabo aparece una vez. Quien fue cabo de apoyo sigue viendo la jornada y todos sus árboles, pero sólo corrige los suyos; no cambia los datos de la jornada ni la cierra';

-- ═══ 03-srp-acceso.sql ═══
-- ACCESO Y BITÁCORA: contraseñas, sesiones y la bitácora que no se edita ni se borra. Contraseñas y
-- sesiones son propias del servidor: el teléfono nunca las recibe, por eso no van en la tabla usuarios,
-- que es la misma del teléfono. Tienen la forma del módulo `acceso` del SIA. Lo corre quien administra la
-- base, dentro de instalar.sql.

-- Una contraseña por cuenta. Nunca se guarda en claro: sólo el resultado de un algoritmo de derivación
-- lento y con sal, con sus parámetros en el mismo texto para poder subirlos después sin perder las
-- contraseñas que ya existen.
CREATE TABLE srp.credenciales (
  usuario_id          uuid         NOT NULL,
  derivada            text         NOT NULL,
  temporal            boolean      NOT NULL,
  temporal_expira_en  timestamptz  NULL,
  intentos_fallidos   integer      NOT NULL DEFAULT 0,
  bloqueada_hasta     timestamptz  NULL,
  cambiada_en         timestamptz  NOT NULL,
  cambiada_por_id     uuid         NOT NULL,
  CONSTRAINT credenciales_pk PRIMARY KEY (usuario_id),
  CONSTRAINT credenciales_intentos CHECK (intentos_fallidos >= 0),
  CONSTRAINT credenciales_temporal_expira CHECK (temporal OR temporal_expira_en IS NULL)
);
COMMENT ON TABLE srp.credenciales IS 'La contraseña de cada cuenta, derivada con sal; nunca en claro. La da y la restablece sólo la Administración global, como temporal de un solo uso.';
COMMENT ON COLUMN srp.credenciales.derivada IS 'Algoritmo, parámetros, sal y resultado en un solo texto.';
COMMENT ON COLUMN srp.credenciales.temporal IS 'Verdadero mientras sea la temporal que dio la Administración: el primer acceso obliga a cambiarla.';
COMMENT ON COLUMN srp.credenciales.intentos_fallidos IS 'Intentos seguidos sin entrar; se anota cada uno antes de verificar y vuelve a 0 al entrar.';
COMMENT ON COLUMN srp.credenciales.bloqueada_hasta IS 'Tras varios intentos fallidos la cuenta no entra hasta esta hora.';
COMMENT ON COLUMN srp.credenciales.cambiada_por_id IS 'La propia cuenta o la Administración global que la restableció.';

-- Una sesión por equipo en que se entra. Del lado del teléfono viaja un testigo al azar en una cookie
-- sólo HTTP; aquí se guarda únicamente su resumen sha256 en hexadecimal, de modo que quien lea la tabla
-- no pueda usarla.
CREATE TABLE srp.sesiones (
  id                 uuid         NOT NULL DEFAULT gen_random_uuid(),
  testigo_resumen    text         NOT NULL,
  usuario_id         uuid         NOT NULL,
  creada_en          timestamptz  NOT NULL DEFAULT now(),
  ultima_actividad   timestamptz  NOT NULL DEFAULT now(),
  expira_en          timestamptz  NOT NULL,
  cerrada_en         timestamptz  NULL,
  motivo_cierre      text         NULL,
  agente             text         NOT NULL DEFAULT '',
  CONSTRAINT sesiones_pk PRIMARY KEY (id),
  CONSTRAINT sesiones_testigo_unico UNIQUE (testigo_resumen),
  CONSTRAINT sesiones_testigo_resumen CHECK (testigo_resumen ~ '^[0-9a-f]{64}$'),
  CONSTRAINT sesiones_motivo_valido CHECK (motivo_cierre IN ('SALIDA', 'VENCIDA', 'CUENTA_DESACTIVADA', 'INSTITUCION_DESACTIVADA', 'CONTRASENA_CAMBIADA', 'CONTRASENA_RESTABLECIDA')),
  CONSTRAINT sesiones_cierre CHECK ((cerrada_en IS NULL) = (motivo_cierre IS NULL))
);
CREATE INDEX sesiones_usuario_id ON srp.sesiones (usuario_id);
COMMENT ON TABLE srp.sesiones IS 'Sesiones abiertas y cerradas. Se guarda el resumen del testigo, no el testigo. Al desactivar una cuenta o su institución, o al cambiar o restablecer la contraseña, se cierran sus sesiones.';
COMMENT ON COLUMN srp.sesiones.agente IS 'Navegador y equipo desde donde se entró, para que la persona reconozca sus sesiones.';

-- EL REGISTRO DE ENTRADAS Y SALIDAS, como `acceso.bitacora` del SIA: cada intento de entrar, logrado o
-- no, cada bloqueo, cada salida y cada cambio de contraseña, con la procedencia de la petición. Es para
-- el forense, no identifica a nadie: la dirección es la que llega al servidor. Lo que la Administración
-- hace con las cuentas (altas, restablecimientos, activaciones) va en srp.bitacora.
CREATE TABLE srp.bitacora_acceso (
  id                 bigint       GENERATED ALWAYS AS IDENTITY,
  momento            timestamptz  NOT NULL DEFAULT now(),
  evento             text         NOT NULL,
  usuario_id         uuid         NULL,
  correo_intentado   text         NULL,
  ip                 inet         NULL,
  agente             text         NULL,
  CONSTRAINT bitacora_acceso_pk PRIMARY KEY (id),
  CONSTRAINT bitacora_acceso_evento CHECK (evento IN ('ENTRADA', 'ENTRADA_FALLIDA', 'BLOQUEO', 'SALIDA', 'CONTRASENA_CAMBIADA')),
  CONSTRAINT bitacora_acceso_correo_intentado CHECK (correo_intentado IS NULL OR length(correo_intentado) <= 254),
  CONSTRAINT bitacora_acceso_quien CHECK (usuario_id IS NULL OR correo_intentado IS NULL),
  CONSTRAINT bitacora_acceso_agente CHECK (agente IS NULL OR length(agente) <= 400)
);
CREATE INDEX bitacora_acceso_usuario_id ON srp.bitacora_acceso (usuario_id, momento);
-- Las entradas fallidas recientes de una misma dirección, que el servicio cuenta antes de verificar nada
CREATE INDEX bitacora_acceso_ip ON srp.bitacora_acceso (ip, momento);
COMMENT ON TABLE srp.bitacora_acceso IS 'Entradas, intentos fallidos, bloqueos, salidas y cambios de contraseña, con su procedencia. Sólo crece; se guarda un año (srp.recortar_acceso).';
COMMENT ON COLUMN srp.bitacora_acceso.usuario_id IS 'La cuenta del intento, si el correo existe. Una cuenta que ya intentó entrar no se elimina: se desactiva.';
COMMENT ON COLUMN srp.bitacora_acceso.correo_intentado IS 'Sólo cuando el correo no tiene cuenta: el identificador no sirve para el forense y el correo sí. Lo que no tiene forma de correo se anota como «(no es un correo)».';
COMMENT ON COLUMN srp.bitacora_acceso.ip IS 'Dirección de origen de la petición, como la da el módulo común de procedencia del SIA.';
ALTER TABLE srp.bitacora_acceso ADD CONSTRAINT bitacora_acceso_usuario_id_fk FOREIGN KEY (usuario_id) REFERENCES srp.usuarios (id) ON DELETE RESTRICT;

-- Al eliminar una cuenta (sólo se puede si no tiene registros) se van con ella su contraseña y sus sesiones
ALTER TABLE srp.credenciales ADD CONSTRAINT credenciales_usuario_id_fk FOREIGN KEY (usuario_id) REFERENCES srp.usuarios (id) ON DELETE CASCADE;
ALTER TABLE srp.credenciales ADD CONSTRAINT credenciales_cambiada_por_id_fk FOREIGN KEY (cambiada_por_id) REFERENCES srp.usuarios (id) DEFERRABLE INITIALLY IMMEDIATE;
ALTER TABLE srp.sesiones ADD CONSTRAINT sesiones_usuario_id_fk FOREIGN KEY (usuario_id) REFERENCES srp.usuarios (id) ON DELETE CASCADE;

-- LAS BITÁCORAS SÓLO CRECEN: la de los cambios y la de las entradas. La cuenta del servicio ya no puede
-- editarlas ni borrarlas por sus permisos; los disparadores lo impiden también a quien administra la
-- base, aunque sea por error. La única excepción es el recorte de un año del registro de entradas, que
-- hace srp.recortar_acceso(), abajo: sólo borra lo que tiene más de un año, y sólo desde esa función.
CREATE FUNCTION srp.bitacora_inmutable() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF TG_OP = 'DELETE' AND TG_TABLE_NAME = 'bitacora_acceso' THEN
    IF current_setting('srp.recorte_anual', true) = 'si' AND OLD.momento < now() - interval '1 year' THEN
      RETURN OLD;
    END IF;
  END IF;
  RAISE EXCEPTION 'La bitácora del SRP no se edita ni se borra (%)', TG_TABLE_NAME;
END $$;
CREATE TRIGGER bitacora_inmutable BEFORE UPDATE OR DELETE ON srp.bitacora
  FOR EACH ROW EXECUTE FUNCTION srp.bitacora_inmutable();
CREATE TRIGGER bitacora_sin_vaciar BEFORE TRUNCATE ON srp.bitacora
  FOR EACH STATEMENT EXECUTE FUNCTION srp.bitacora_inmutable();
CREATE TRIGGER bitacora_inmutable BEFORE UPDATE OR DELETE ON srp.bitacora_acceso
  FOR EACH ROW EXECUTE FUNCTION srp.bitacora_inmutable();
CREATE TRIGGER bitacora_sin_vaciar BEFORE TRUNCATE ON srp.bitacora_acceso
  FOR EACH STATEMENT EXECUTE FUNCTION srp.bitacora_inmutable();

/* UN AÑO DE REGISTRO DE ENTRADAS Y DE SESIONES. El registro de entradas y las sesiones que ya terminaron
   (cerradas o vencidas) se guardan un año y se borran solos: el servicio llama a esta función una vez al día.
   Corre con los permisos de quien instaló el esquema, porque la cuenta del servicio no borra ninguna de las dos
   tablas; sólo ella puede llamarla, y sólo borra lo que tiene más de un año. Si el SIA fija otro plazo para sus
   sistemas, se cambia aquí. Devuelve cuántos renglones borró de cada una. */
CREATE FUNCTION srp.recortar_acceso(OUT entradas integer, OUT sesiones integer)
  LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, pg_temp
AS $$
BEGIN
  PERFORM set_config('srp.recorte_anual', 'si', true);
  DELETE FROM srp.bitacora_acceso WHERE momento < now() - interval '1 year';
  GET DIAGNOSTICS entradas = ROW_COUNT;
  PERFORM set_config('srp.recorte_anual', '', true);
  DELETE FROM srp.sesiones WHERE coalesce(cerrada_en, expira_en) < now() - interval '1 year';
  GET DIAGNOSTICS sesiones = ROW_COUNT;
END $$;
COMMENT ON FUNCTION srp.recortar_acceso() IS 'Borra el registro de entradas y las sesiones terminadas de hace más de un año. La llama el servicio una vez al día.';

-- El Registro de cambios de Configuración lee la bitácora por tipo, de lo más reciente a lo más antiguo, por
-- páginas: así no recorre la de todos los árboles
CREATE INDEX bitacora_entidad_fecha ON srp.bitacora (entidad, fecha, id);

-- ═══ 04-srp-sobre-territorio.sql ═══
-- EL SRP SOBRE territorio: la derivación de alcaldía, colonia y celda UGA de un punto, el folio que se
-- arma con esa celda, la única capa que es propia del programa y la prioridad que se congela con ella. Lo
-- corre quien administra la base, dentro de instalar.sql.
--
-- Alcaldías, colonias del IECM y malla UGA viven en el esquema compartido territorio, de sólo lectura:
-- existirían aunque el SRP no existiera, así que el SRP no guarda copia. Las colonias prioritarias para
-- reforestar sí son del programa: viven aquí, con su propia geometría, porque son otro marco de colonias
-- (2,243, no las 1,837 del IECM).

-- Qué versión de la capa propia está cargada
CREATE TABLE srp.capas (
  nombre       text         NOT NULL,
  version      text         NOT NULL,
  fecha_corte  text         NOT NULL,
  origen       text         NOT NULL,
  elementos    integer      NOT NULL,
  cargada_en   timestamptz  NOT NULL DEFAULT now(),
  CONSTRAINT capas_pk PRIMARY KEY (nombre),
  CONSTRAINT capas_nombre_valido CHECK (nombre IN ('prioritarias'))
);
COMMENT ON TABLE srp.capas IS 'Versión cargada de la capa propia del SRP, la misma de assets/capas/ en la aplicación.';

CREATE TABLE srp.capa_prioritarias (
  id         integer                       NOT NULL,
  colonia    text                          NOT NULL,
  alcaldia   text                          NOT NULL,
  prioridad  smallint                      NOT NULL,
  geom       geometry(MultiPolygon, 4326)  NOT NULL,
  CONSTRAINT capa_prioritarias_pk PRIMARY KEY (id),
  CONSTRAINT capa_prioritarias_prioridad CHECK (prioridad BETWEEN 0 AND 4)
);
CREATE INDEX capa_prioritarias_geom ON srp.capa_prioritarias USING gist (geom);
COMMENT ON TABLE srp.capa_prioritarias IS 'Colonias prioritarias para reforestar, prioridad 0 (muy baja) a 4 (muy alta). Modelo de priorización propio del programa.';

-- El punto de un árbol o de una jornada. Las tablas guardan latitud y longitud, como el teléfono; el
-- punto se calcula y tiene su índice espacial, sin agregar campos a las tablas.
CREATE FUNCTION srp.punto(lat numeric, lng numeric) RETURNS geometry
  LANGUAGE sql IMMUTABLE PARALLEL SAFE SET search_path FROM CURRENT
  AS $$ SELECT ST_SetSRID(ST_MakePoint(lng::float8, lat::float8), 4326) $$;
CREATE INDEX plantaciones_punto ON srp.plantaciones USING gist (srp.punto(lat, lng));
CREATE INDEX jornadas_punto ON srp.jornadas USING gist (srp.punto(lat, lng));

/* DERIVACIÓN TERRITORIAL: las mismas reglas que la aplicación (js/derivacion.js), sobre territorio.
   · Alcaldía (territorio.alcaldia): la que contiene el punto; el borde cuenta como dentro. Si ninguna
     lo contiene pero hay una a `margen_m` metros o menos, la más cercana, y `fuera_m` dice a cuántos
     metros quedó (al menos 1). La clave es cvegeo ('09015').
   · Celda UGA (territorio.malla_uga_1km): la que lo contiene, y a cuántos metros de su borde cayó.
   · Colonia (territorio.colonias_iecm_2022): entre las que lo contienen, la más pequeña; si no cae en
     ninguna, nula. El nombre va sin espacios dobles, como en la aplicación.
   · Donde dos polígonos empatan (un punto sobre un borde compartido) gana la clave menor, igual que en
     la aplicación, que lleva sus capas en orden de clave.
   · capa_version: la versión vigente de cada capa en territorio.version_capa, con los nombres que
     escribe la aplicación.
   Las distancias se miden sobre el elipsoide; la aplicación usa una proyección local, así que pueden
   diferir en uno o dos metros. */
CREATE FUNCTION srp.derivar(lat numeric, lng numeric, margen_m integer DEFAULT 100)
  RETURNS TABLE (alcaldia_cve text, alcaldia text, colonia_cve text, colonia text, uga text,
                 uga_borde_m integer, capa_version text, dentro boolean, fuera_m integer)
  LANGUAGE sql STABLE PARALLEL SAFE SET search_path FROM CURRENT
AS $$
  WITH p AS (SELECT srp.punto(lat, lng) AS g),
  a AS (
    SELECT x.cvegeo::text AS cve, x.nombre::text AS nombre, NULL::float8 AS d FROM territorio.alcaldia x, p
     WHERE ST_Intersects(x.geom, p.g) ORDER BY x.cvegeo LIMIT 1),
  cerca AS (
    SELECT x.cvegeo::text, x.nombre::text, ST_Distance(x.geom::geography, p.g::geography) FROM territorio.alcaldia x, p
     WHERE NOT EXISTS (SELECT 1 FROM a) AND ST_DWithin(x.geom::geography, p.g::geography, margen_m)
     ORDER BY 3, x.cvegeo LIMIT 1),
  alc AS (SELECT * FROM a UNION ALL SELECT * FROM cerca),
  u AS (
    SELECT x.clave::text AS clave, ST_Distance(ST_Boundary(x.geom)::geography, p.g::geography) AS d
      FROM territorio.malla_uga_1km x, p
     WHERE ST_Intersects(x.geom, p.g) ORDER BY x.clave LIMIT 1),
  col AS (
    SELECT x.cveut::text AS clave, btrim(regexp_replace(x.ut, ' {2,}', ' ', 'g')) AS nombre
      FROM territorio.colonias_iecm_2022 x, p
     WHERE ST_Intersects(x.geom, p.g) ORDER BY ST_Area(x.geom), x.cveut LIMIT 1),
  vigente AS (
    SELECT DISTINCT ON (v.capa) v.capa, v.version FROM territorio.version_capa v
     WHERE v.vigente AND v.capa IN ('alcaldia', 'malla_uga_1km', 'colonias_iecm_2022')
     ORDER BY v.capa, v.cargada_en DESC),
  ver AS (
    SELECT string_agg(n.app || '=' || v.version, ';' ORDER BY n.orden) AS v
      FROM vigente v JOIN (VALUES ('alcaldia', 'alcaldias', 1), ('malla_uga_1km', 'uga', 2), ('colonias_iecm_2022', 'colonias', 3))
        AS n(capa, app, orden) USING (capa))
  SELECT alc.cve, alc.nombre, col.clave, col.nombre, u.clave, round(u.d)::integer, ver.v,
         alc.cve IS NOT NULL, CASE WHEN alc.d IS NULL THEN 0 ELSE greatest(1, round(alc.d))::integer END
    FROM ver LEFT JOIN alc ON true LEFT JOIN u ON true LEFT JOIN col ON true
$$;
COMMENT ON FUNCTION srp.derivar(numeric, numeric, integer) IS 'Alcaldía, colonia y celda UGA de un punto sobre territorio, con las mismas reglas que la aplicación (js/derivacion.js).';

-- EL FOLIO DEL EJEMPLAR: AAA-000-00000, la celda UGA del punto y un consecutivo de esa celda. Lo asigna el
-- servidor una sola vez, al recibir el árbol, en la misma transacción (R3), con el id del árbol como
-- clave (R4). El consecutivo sale de una secuencia por celda, perpetua y que sólo avanza: se lee y se
-- incrementa en un solo paso, nunca con MAX(folio)+1 ni contando árboles (R5). Los huecos se aceptan;
-- repetir un número, no. Al llegar a 99,999 la celda deja de dar folios y el árbol queda PROVISIONAL hasta
-- que el SIA decida (R6). Un folio no cambia ni se anula (R7). EXT-000 es la celda de un punto fuera de la
-- malla.
CREATE TABLE srp.folio_secuencias (
  celda    char(7)  NOT NULL,
  ultimo   integer  NOT NULL,
  CONSTRAINT folio_secuencias_pk PRIMARY KEY (celda),
  CONSTRAINT folio_secuencias_celda CHECK (celda ~ '^[A-Z]{3}-\d{3}$'),
  CONSTRAINT folio_secuencias_rango CHECK (ultimo BETWEEN 1 AND 99999)
);
COMMENT ON TABLE srp.folio_secuencias IS 'El último consecutivo dado en cada celda UGA. Sólo avanza: no se reinicia por ejercicio, administración ni versión.';

-- Lo que se congela al asignar el folio (R8): la celda, la versión de las capas y el punto con que se
-- asignó. Son datos del servidor: el teléfono sólo recibe el folio. Nada de esto se edita ni se borra.
CREATE TABLE srp.folios (
  plantacion_id        uuid          NOT NULL,
  folio                char(13)      NOT NULL,
  folio_uga            char(7)       NOT NULL,
  folio_capa_version   text          NOT NULL,
  folio_lat            numeric(9,6)  NOT NULL,
  folio_lng            numeric(9,6)  NOT NULL,
  asignado_en          timestamptz   NOT NULL DEFAULT now(),
  CONSTRAINT folios_pk PRIMARY KEY (plantacion_id),
  CONSTRAINT folios_folio_unico UNIQUE (folio),
  CONSTRAINT folios_folio_patron CHECK (folio ~ '^[A-Z]{3}-\d{3}-\d{5}$' AND left(folio, 7) = folio_uga)
);
COMMENT ON TABLE srp.folios IS 'Cada folio emitido, con la celda, la versión de capas y el punto congelados al asignarlo (R8).';
ALTER TABLE srp.folios ADD CONSTRAINT folios_plantacion_id_fk FOREIGN KEY (plantacion_id) REFERENCES srp.plantaciones (id) ON DELETE RESTRICT;

CREATE FUNCTION srp.folio_inmutable() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF TG_TABLE_NAME = 'plantaciones' THEN
    IF OLD.folio IS NOT NULL AND NEW.folio IS DISTINCT FROM OLD.folio THEN
      RAISE EXCEPTION 'El folio % no cambia ni se anula', OLD.folio;
    END IF;
    RETURN NEW;
  END IF;
  RAISE EXCEPTION 'Un folio emitido no se edita ni se borra';
END $$;
CREATE TRIGGER plantaciones_folio_inmutable BEFORE UPDATE OF folio ON srp.plantaciones
  FOR EACH ROW EXECUTE FUNCTION srp.folio_inmutable();
CREATE TRIGGER folios_inmutables BEFORE UPDATE OR DELETE ON srp.folios
  FOR EACH ROW EXECUTE FUNCTION srp.folio_inmutable();
CREATE TRIGGER folios_sin_vaciar BEFORE TRUNCATE ON srp.folios
  FOR EACH STATEMENT EXECUTE FUNCTION srp.folio_inmutable();

-- LA PRIORIDAD DE LA COLONIA donde cae un punto, sobre la capa propia: la del polígono que lo contiene; si se
-- enciman, la del más pequeño, como en la aplicación (js/prioritarias.js). Sin colonia de la capa, ninguna fila.
CREATE FUNCTION srp.prioridad(lat numeric, lng numeric)
  RETURNS TABLE (colonia_id integer, prioridad smallint)
  LANGUAGE sql STABLE PARALLEL SAFE SET search_path FROM CURRENT
AS $$
  SELECT x.id, x.prioridad FROM srp.capa_prioritarias x
   WHERE ST_Intersects(x.geom, srp.punto(lat, lng))
   ORDER BY ST_Area(x.geom), x.id LIMIT 1
$$;
COMMENT ON FUNCTION srp.prioridad(numeric, numeric) IS 'Prioridad (0 muy baja a 4 muy alta) de la colonia de la capa propia donde cae el punto.';

-- LA PRIORIDAD CONGELADA: la de cada árbol y cada jornada al recibirlos, con la versión de la capa con que se
-- calculó. Si la capa cambia, lo ya recibido conserva la suya, y un reporte regenerado dice la misma. Sólo se
-- vuelve a calcular si se corrige el punto. Sin colonia de la capa, la prioridad queda vacía: «Sin dato».
CREATE TABLE srp.prioridades (
  id              bigint       GENERATED ALWAYS AS IDENTITY,
  plantacion_id   uuid         NULL,
  jornada_id      uuid         NULL,
  colonia_id      integer      NULL,
  prioridad       smallint     NULL,
  capa_version    text         NOT NULL,
  congelada_en    timestamptz  NOT NULL DEFAULT now(),
  CONSTRAINT prioridades_pk PRIMARY KEY (id),
  CONSTRAINT prioridades_plantacion_unica UNIQUE (plantacion_id),
  CONSTRAINT prioridades_jornada_unica UNIQUE (jornada_id),
  CONSTRAINT prioridades_de_uno CHECK ((plantacion_id IS NULL) <> (jornada_id IS NULL)),
  CONSTRAINT prioridades_rango CHECK (prioridad BETWEEN 0 AND 4),
  CONSTRAINT prioridades_juntas CHECK ((colonia_id IS NULL) = (prioridad IS NULL))
);
COMMENT ON TABLE srp.prioridades IS 'La prioridad de la colonia de cada árbol y de cada jornada, congelada al recibirlos con la versión de la capa.';
-- Es de un árbol o de una jornada, y se va con él
ALTER TABLE srp.prioridades ADD CONSTRAINT prioridades_plantacion_id_fk FOREIGN KEY (plantacion_id) REFERENCES srp.plantaciones (id) ON DELETE CASCADE;
ALTER TABLE srp.prioridades ADD CONSTRAINT prioridades_jornada_id_fk FOREIGN KEY (jornada_id) REFERENCES srp.jornadas (id) ON DELETE CASCADE;

-- ═══ 05-srp-fotografias.sql ═══
-- LAS FOTOGRAFÍAS, fuera de la base. Cada una es un archivo en la carpeta que define el SIA para el SRP
-- (SRP_FOTOS_DIR), fuera de lo que se publica, nombrado por su id, que es el `foto_id` de su árbol. Aquí queda
-- sólo su registro: de qué árbol es, qué tipo de imagen, cuánto pesa, su huella y quién la mandó. Una
-- fotografía no se cambia: una nueva lleva otro id. Lo corre quien administra la base, dentro de instalar.sql.
--
-- El respaldo de la base no incluye los archivos: la carpeta se respalda aparte.

CREATE TABLE srp.fotografias (
  id                uuid         NOT NULL,
  plantacion_id     uuid         NOT NULL,
  tipo              text         NOT NULL,
  bytes             integer      NOT NULL,
  sha256            text         NOT NULL,
  recibida_en       timestamptz  NOT NULL DEFAULT now(),
  recibida_por_id   uuid         NOT NULL,
  CONSTRAINT fotografias_pk PRIMARY KEY (id),
  CONSTRAINT fotografias_tipo CHECK (tipo IN ('image/jpeg', 'image/png', 'image/webp')),
  CONSTRAINT fotografias_bytes CHECK (bytes > 0),
  CONSTRAINT fotografias_sha256 CHECK (sha256 ~ '^[0-9a-f]{64}$')
);
CREATE INDEX fotografias_plantacion_id ON srp.fotografias (plantacion_id);
CREATE INDEX fotografias_recibida_en ON srp.fotografias (recibida_en);
-- Al llegar una fotografía se busca su árbol por el foto_id
CREATE INDEX plantaciones_foto_id ON srp.plantaciones (foto_id) WHERE foto_id IS NOT NULL;
COMMENT ON TABLE srp.fotografias IS 'El registro de cada fotografía recibida; el archivo vive fuera de la base, en la carpeta del SRP, y se respalda aparte.';
COMMENT ON COLUMN srp.fotografias.id IS 'El foto_id del árbol, y el nombre de su archivo.';
COMMENT ON COLUMN srp.fotografias.sha256 IS 'La huella del archivo: un reenvío con la misma huella es la misma fotografía.';
ALTER TABLE srp.fotografias ADD CONSTRAINT fotografias_plantacion_id_fk FOREIGN KEY (plantacion_id) REFERENCES srp.plantaciones (id) ON DELETE RESTRICT;
ALTER TABLE srp.fotografias ADD CONSTRAINT fotografias_recibida_por_id_fk FOREIGN KEY (recibida_por_id) REFERENCES srp.usuarios (id) ON DELETE RESTRICT;

-- ═══ 06-srp-parametros.sql ═══
-- LOS PARÁMETROS: los valores con que el sistema revisa puntos, GPS y envíos (distancias de los avisos de
-- jornada, niveles de precisión, margen del límite de la Ciudad, espera del GPS, hora de atraso, reintento de
-- envío, tamaño de la fotografía y renglones por página). Sus valores de arranque, sus rangos y su
-- descripción viven en el módulo (src/modulos/srp/parametros.ts); aquí sólo los que la Administración global
-- cambió, para todos los teléfonos a la vez. Lo corre quien administra la base, dentro de instalar.sql.

CREATE TABLE srp.parametros (
  clave                  text           NOT NULL,
  valor                  numeric        NOT NULL,
  editado_por_id         uuid           NOT NULL,
  fecha_ultima_edicion   timestamptz    NOT NULL,
  CONSTRAINT parametros_pk PRIMARY KEY (clave),
  CONSTRAINT parametros_clave CHECK (clave ~ '^[A-Z_]+(\.[A-Z_]+)?$')
);
COMMENT ON TABLE srp.parametros IS 'Los parámetros que la Administración global cambió; los demás valen lo de arranque, que dice el módulo.';
COMMENT ON COLUMN srp.parametros.clave IS 'El nombre que tiene en la configuración de la aplicación: JORNADA.DUPLICADO_M, MAPA.GPS_ESPERA_MS…';
ALTER TABLE srp.parametros ADD CONSTRAINT parametros_editado_por_id_fk FOREIGN KEY (editado_por_id) REFERENCES srp.usuarios (id) ON DELETE RESTRICT;

-- ═══ 07-srp-duplicados.sql ═══
-- LOS POSIBLES DUPLICADOS. Al recibir un árbol, el servidor busca otro árbol activo de la misma especie a menos de
-- la incertidumbre combinada de los dos puntos: la suma de sus precisiones, nunca menos que el piso que dice el
-- parámetro de puntos duplicados. Si es de la misma institución, se lo avisa a quien lo mandó. Si es de otra, recibe el
-- árbol de todos modos y anota la pareja en la bandeja que atiende la Administración global: ninguna de las
-- dos instituciones ve esa marca ni los datos de la otra. Lo corre quien administra la base, dentro de
-- instalar.sql.

-- La peor precisión registrada, que da el tamaño de la búsqueda, sale de este índice sin recorrer la tabla
CREATE INDEX plantaciones_gps_precision_m ON srp.plantaciones (gps_precision_m);

-- LA ESPECIE DE UN ÁRBOL, para comparar: la del catálogo o, si se escribió en «Otra especie», ese texto sin
-- acentos, mayúsculas ni espacios en los extremos, como lo compara la aplicación (js/jornadas.js)
CREATE FUNCTION srp.especie_clave(especie_id text, especie_otra text)
  RETURNS text LANGUAGE sql IMMUTABLE PARALLEL SAFE
AS $$
  SELECT coalesce(nullif(especie_id, ''), 'otra:' || lower(btrim(regexp_replace(normalize(coalesce(especie_otra, ''), NFD), '[\u0300-\u036f]', '', 'g'))))
$$;
COMMENT ON FUNCTION srp.especie_clave(text, text) IS 'La especie de un árbol para compararla: su id del catálogo, u «otra:» y lo escrito sin acentos ni mayúsculas.';

-- LOS VECINOS DE UN ÁRBOL que podrían ser el mismo: el más cercano de su institución y el más cercano de otra,
-- activos, de la misma especie y a menos de la incertidumbre combinada. Un árbol distinto a pocos metros es lo
-- normal en una banqueta o un parque; el mismo árbol registrado dos veces casi siempre lleva la misma especie.
-- Quedan fuera los de su misma jornada, que el teléfono revisa con sus propios avisos. La institución de un
-- árbol es la de quien lo capturó. Si el árbol no está activo, ninguna fila.
CREATE FUNCTION srp.vecinos(arbol uuid, piso_m numeric)
  RETURNS TABLE (misma_institucion boolean, cercano_id uuid, distancia_m numeric, umbral_m numeric)
  LANGUAGE sql STABLE PARALLEL SAFE SET search_path FROM CURRENT
AS $$
  WITH x AS (
    SELECT p.id, p.jornada_id, srp.punto(p.lat, p.lng) AS g, coalesce(p.gps_precision_m, 0) AS pr, u.organizacion_id AS org,
           srp.especie_clave(p.especie_id, p.especie_otra) AS especie
      FROM srp.plantaciones p JOIN srp.usuarios u ON u.id = p.cabo_id
     WHERE p.id = arbol AND p.estatus = 'activo'
  ),
  -- La caja que se busca en el índice del punto alcanza al vecino de peor precisión. En la Ciudad un grado mide
  -- más de 100 km, así que dividir los metros entre 100,000 da una caja un poco mayor que la necesaria
  caja AS (
    SELECT ST_Expand(x.g, greatest(x.pr + coalesce((SELECT max(gps_precision_m) FROM srp.plantaciones), 0), piso_m) / 100000.0) AS b FROM x
  ),
  cerca AS (
    SELECT uy.organizacion_id = x.org AS misma, y.id,
           ST_Distance(x.g::geography, srp.punto(y.lat, y.lng)::geography) AS d,
           greatest(x.pr + coalesce(y.gps_precision_m, 0), piso_m) AS umbral
      FROM x, caja, srp.plantaciones y JOIN srp.usuarios uy ON uy.id = y.cabo_id
     WHERE srp.punto(y.lat, y.lng) && caja.b
       AND y.estatus = 'activo' AND y.id <> x.id AND y.jornada_id IS DISTINCT FROM x.jornada_id
       AND srp.especie_clave(y.especie_id, y.especie_otra) = x.especie
  )
  SELECT DISTINCT ON (misma) misma, id, round(d::numeric, 1), round(umbral::numeric, 1)
    FROM cerca WHERE d < umbral
   ORDER BY misma, d, id
$$;
COMMENT ON FUNCTION srp.vecinos(uuid, numeric) IS 'El árbol activo más cercano de la misma institución y el de otra, de otra jornada y de la misma especie, a menos de la suma de las precisiones de los dos puntos (con piso).';

-- LA BANDEJA: cada pareja de árboles de la misma especie y de instituciones distintas que podrían ser el mismo,
-- una sola vez. La
-- Administración global la revisa y dice si es el mismo árbol o son distintos; una revisión no se cambia. Un
-- árbol que se elimina deja de estar pendiente, porque ya no cuenta dos veces.
CREATE TABLE srp.duplicados (
  id               bigint        GENERATED ALWAYS AS IDENTITY,
  plantacion_id    uuid          NOT NULL,
  cercano_id       uuid          NOT NULL,
  distancia_m      numeric(9,1)  NOT NULL,
  umbral_m         numeric(9,1)  NOT NULL,
  detectado_en     timestamptz   NOT NULL DEFAULT now(),
  resolucion       text          NULL,
  nota             text          NOT NULL DEFAULT '',
  revisado_por_id  uuid          NULL,
  revisado_en      timestamptz   NULL,
  CONSTRAINT duplicados_pk PRIMARY KEY (id),
  CONSTRAINT duplicados_pareja_distinta CHECK (plantacion_id <> cercano_id),
  CONSTRAINT duplicados_resolucion CHECK (resolucion IN ('mismo', 'distintos')),
  CONSTRAINT duplicados_revision CHECK ((resolucion IS NULL) = (revisado_por_id IS NULL) AND (resolucion IS NULL) = (revisado_en IS NULL)),
  CONSTRAINT duplicados_nota CHECK (length(nota) <= 500)
);
CREATE UNIQUE INDEX duplicados_pareja ON srp.duplicados (least(plantacion_id, cercano_id), greatest(plantacion_id, cercano_id));
CREATE INDEX duplicados_cercano_id ON srp.duplicados (cercano_id);
CREATE INDEX duplicados_pendientes ON srp.duplicados (id) WHERE resolucion IS NULL;
COMMENT ON TABLE srp.duplicados IS 'Parejas de árboles de instituciones distintas que podrían ser el mismo: la bandeja de revisión de la Administración global.';
COMMENT ON COLUMN srp.duplicados.plantacion_id IS 'El árbol que llegó.';
COMMENT ON COLUMN srp.duplicados.cercano_id IS 'El de otra institución que ya estaba cerca.';
COMMENT ON COLUMN srp.duplicados.resolucion IS 'mismo: los dos registros son un solo árbol; distintos: son dos árboles. Vacío mientras está pendiente.';
-- La pareja se va con sus árboles
ALTER TABLE srp.duplicados ADD CONSTRAINT duplicados_plantacion_id_fk FOREIGN KEY (plantacion_id) REFERENCES srp.plantaciones (id) ON DELETE CASCADE;
ALTER TABLE srp.duplicados ADD CONSTRAINT duplicados_cercano_id_fk FOREIGN KEY (cercano_id) REFERENCES srp.plantaciones (id) ON DELETE CASCADE;
ALTER TABLE srp.duplicados ADD CONSTRAINT duplicados_revisado_por_id_fk FOREIGN KEY (revisado_por_id) REFERENCES srp.usuarios (id) ON DELETE RESTRICT;

-- ═══ 08-srp-cargas.sql ═══
-- LA CARGA MASIVA DEL HISTÓRICO: cada lote que sube la Administración global desde un archivo.
--
-- Un lote llega en tandas: cada tanda guarda sus árboles y sus jornadas con su folio, pero nada del lote se ve
-- mientras no esté completo. Al confirmar que llegaron todas, el lote se ve entero. Deshacerlo lo oculta: sus
-- árboles quedan eliminados y sus jornadas dejan de verse. No se borra nada, porque un árbol con folio no se
-- borra (R8): su folio no se vuelve a usar.

CREATE TABLE srp.cargas (
  id               uuid          NOT NULL,
  estado           text          NOT NULL DEFAULT 'subiendo',
  archivo          text          NOT NULL,
  arboles          integer       NOT NULL DEFAULT 0,
  jornadas         integer       NOT NULL DEFAULT 0,
  instituciones    integer       NOT NULL DEFAULT 0,
  creada_por_id    uuid          NOT NULL,
  creada_en        timestamptz   NOT NULL DEFAULT now(),
  completa_en      timestamptz   NULL,
  deshecha_por_id  uuid          NULL,
  deshecha_en      timestamptz   NULL,
  CONSTRAINT cargas_pk PRIMARY KEY (id),
  CONSTRAINT cargas_estado_valido CHECK (estado IN ('subiendo', 'completa', 'deshecha')),
  CONSTRAINT cargas_deshecha_con_quien CHECK ((estado = 'deshecha') = (deshecha_por_id IS NOT NULL AND deshecha_en IS NOT NULL))
);
COMMENT ON TABLE srp.cargas IS 'Cada lote de carga masiva: subiendo (no se ve), completa (se ve) o deshecha (oculta, con sus árboles eliminados). La clave es el carga_id de sus jornadas.';
COMMENT ON COLUMN srp.cargas.estado IS 'subiendo: llegan sus tandas y nada se ve; completa: se ve entero; deshecha: oculto, sus árboles eliminados';
ALTER TABLE srp.cargas ADD CONSTRAINT cargas_creada_por_id_fk FOREIGN KEY (creada_por_id) REFERENCES srp.usuarios (id);
ALTER TABLE srp.cargas ADD CONSTRAINT cargas_deshecha_por_id_fk FOREIGN KEY (deshecha_por_id) REFERENCES srp.usuarios (id);
CREATE INDEX jornadas_carga_id_idx ON srp.jornadas (carga_id) WHERE carga_id IS NOT NULL;

-- Lo que no se ve: las jornadas de un lote que no está completo, y sus árboles
CREATE FUNCTION srp.de_carga_oculta(carga uuid) RETURNS boolean
  LANGUAGE sql STABLE PARALLEL SAFE SET search_path FROM CURRENT
AS $$
  SELECT carga IS NOT NULL AND EXISTS (SELECT 1 FROM srp.cargas k WHERE k.id = carga AND k.estado <> 'completa')
$$;
COMMENT ON FUNCTION srp.de_carga_oculta(uuid) IS 'Si una jornada con ese carga_id no se ve: su lote todavía sube o se deshizo. Sin lote registrado, se ve.';

-- ═══ 09-srp-calles.sql ═══
-- LA CALLE DE CADA ÁRBOL, sobre territorio.calles (la capa de calles de la Ciudad de México, paquete calles-cdmx).
-- Lo corre quien administra la base, dentro de instalar.sql.
--
-- La capa vive en territorio, de sólo lectura, como las alcaldías y las colonias: el SRP no guarda copia. Puede
-- no estar instalada todavía: entonces los árboles quedan sin calle (calle_estado nulo) y nada falla. Después
-- de instalar la capa, o una versión nueva, quien administra la base corre una vez, fuera de una transacción:
--
--   CALL srp.recalcular_calles();
--
-- y cada árbol sin calle, o calculado con otra versión, recibe la suya.

/* LA VERSIÓN VIGENTE DE LA CAPA: la que el SIA tiene por vigente en territorio.version_capa, como las alcaldías,
   las colonias y la malla UGA (04-srp-sobre-territorio.sql). Si el SIA todavía no la registró ahí, la del propio
   paquete de calles (territorio.calles_version). Nula si no hay ninguna. */
CREATE FUNCTION srp.version_calles() RETURNS text
  LANGUAGE plpgsql STABLE PARALLEL SAFE SET search_path FROM CURRENT
AS $$
DECLARE
  v text;
BEGIN
  SELECT x.version INTO v FROM territorio.version_capa x WHERE x.capa = 'calles' AND x.vigente ORDER BY x.cargada_en DESC LIMIT 1;
  IF v IS NULL AND to_regclass('territorio.calles_version') IS NOT NULL THEN
    SELECT x.version INTO v FROM territorio.calles_version x ORDER BY x.instalada DESC LIMIT 1;
  END IF;
  RETURN v;
END $$;
COMMENT ON FUNCTION srp.version_calles() IS 'La versión vigente de territorio.calles: la de territorio.version_capa y, si el SIA no la ha registrado ahí, la del paquete de calles.';

/* LA CALLE DE UN PUNTO: el tramo más cercano, a 40 m o menos, con las mismas reglas que el servidor simulado de
   la versión de prueba (js/calles.js calcular).
   · Entre los 12 tramos más cercanos en grados, el de menor distancia sobre el elipsoide; si empatan, la clave
     menor. A más de 40 m: «lejos», sin tramo.
   · Esquina: otro tramo de otra calle (otra llave) a menos de 4 m más que el elegido; el más cercano de ellos.
   · Un tramo sin nombre se llama «calle sin nombre», como sugiere la capa.
   · calle_version: la versión vigente de la capa (srp.version_calles).
   Sin la capa, o sin punto, una fila vacía: el árbol queda por calcular. */
CREATE FUNCTION srp.calle(lat numeric, lng numeric)
  RETURNS TABLE (calle_estado text, calle_clave text, calle_version text, calle text, calle_entre_1 text, calle_entre_2 text,
                 calle_esquina text, vialidad_red text, vialidad_tipo text, calle_atiende text, calle_llave text, calle_distancia_m integer)
  LANGUAGE plpgsql STABLE PARALLEL SAFE SET search_path FROM CURRENT
AS $$
#variable_conflict use_column
DECLARE
  p geometry;
  v text;
BEGIN
  IF lat IS NULL OR lng IS NULL OR to_regclass('territorio.calles') IS NULL THEN
    RETURN QUERY SELECT NULL::text, NULL::text, NULL::text, NULL::text, NULL::text, NULL::text, NULL::text, NULL::text, NULL::text, NULL::text, NULL::text, NULL::integer;
    RETURN;
  END IF;
  p := srp.punto(lat, lng);
  v := srp.version_calles();
  RETURN QUERY
  WITH cerca AS (
    SELECT c.clave, c.nombre, c.entre_1, c.entre_2, c.red_vial, c.tipo_via, c.atiende, c.llave, ST_Distance(c.geom::geography, p::geography) AS m
      FROM territorio.calles c ORDER BY c.geom <-> p LIMIT 12),
  t AS (SELECT * FROM cerca x WHERE x.m <= 40 ORDER BY x.m, x.clave LIMIT 1),
  e AS (
    SELECT coalesce(x.nombre, 'calle sin nombre') AS nombre FROM cerca x, t
     WHERE x.clave <> t.clave AND x.llave IS DISTINCT FROM t.llave AND x.m - t.m < 4 ORDER BY x.m, x.clave LIMIT 1)
  SELECT CASE WHEN t.clave IS NULL THEN 'lejos' ELSE 'ok' END, t.clave, v,
         CASE WHEN t.clave IS NULL THEN NULL ELSE coalesce(t.nombre, 'calle sin nombre') END, t.entre_1, t.entre_2, e.nombre,
         t.red_vial, t.tipo_via, t.atiende, t.llave, round(t.m)::integer
    FROM (SELECT 1) uno LEFT JOIN t ON true LEFT JOIN e ON true;
END $$;
COMMENT ON FUNCTION srp.calle(numeric, numeric) IS 'La calle de un punto sobre territorio.calles: el tramo más cercano a 40 m o menos, entre qué calles va, su red vial y quién la atiende. Vacía si la capa no está instalada.';

-- Al recibir un árbol y al corregir su punto, la base pone su calle: vale aunque alguien escriba sin pasar por la
-- aplicación, y lo que mande el teléfono en esos campos no cuenta
CREATE FUNCTION srp.poner_calle() RETURNS trigger
  LANGUAGE plpgsql SET search_path FROM CURRENT
AS $$
BEGIN
  SELECT x.calle_estado, x.calle_clave, x.calle_version, x.calle, x.calle_entre_1, x.calle_entre_2, x.calle_esquina, x.vialidad_red, x.vialidad_tipo,
         x.calle_atiende, x.calle_llave, x.calle_distancia_m
    INTO NEW.calle_estado, NEW.calle_clave, NEW.calle_version, NEW.calle, NEW.calle_entre_1, NEW.calle_entre_2, NEW.calle_esquina, NEW.vialidad_red,
         NEW.vialidad_tipo, NEW.calle_atiende, NEW.calle_llave, NEW.calle_distancia_m
    FROM srp.calle(NEW.lat, NEW.lng) x;
  RETURN NEW;
END $$;
CREATE TRIGGER plantaciones_calle_alta BEFORE INSERT ON srp.plantaciones
  FOR EACH ROW EXECUTE FUNCTION srp.poner_calle();
CREATE TRIGGER plantaciones_calle_punto BEFORE UPDATE OF lat, lng ON srp.plantaciones
  FOR EACH ROW WHEN (NEW.lat IS DISTINCT FROM OLD.lat OR NEW.lng IS DISTINCT FROM OLD.lng) EXECUTE FUNCTION srp.poner_calle();

/* Después de instalar la capa, o una versión nueva: calcula la calle de cada árbol sin calle o de otra versión, por
   tandas de 2,000 árboles, y confirma cada tanda. Si se interrumpe, lo confirmado se queda; se vuelve a correr y
   sigue con lo que falta. Es un procedimiento, no una función, para poder confirmar por tandas: se llama con CALL
   fuera de una transacción abierta, y no lleva su propia ruta de búsqueda porque un procedimiento que confirma no
   puede tenerla; todo lo que usa va con su esquema. Avisa cuántos lleva y devuelve cuántos calculó. */
CREATE PROCEDURE srp.recalcular_calles(INOUT calculados integer DEFAULT 0)
  LANGUAGE plpgsql
AS $$
DECLARE
  v text;
  n integer;
BEGIN
  IF pg_catalog.to_regclass('territorio.calles') IS NULL THEN
    RAISE EXCEPTION 'territorio.calles no está instalada: primero se instala la capa de calles';
  END IF;
  calculados := 0;
  LOOP
    -- La versión se vuelve a leer en cada tanda: si cambia a la mitad, se sigue con la nueva y el ciclo termina
    v := srp.version_calles();
    UPDATE srp.plantaciones x
       SET (calle_estado, calle_clave, calle_version, calle, calle_entre_1, calle_entre_2, calle_esquina, vialidad_red, vialidad_tipo,
            calle_atiende, calle_llave, calle_distancia_m) = (SELECT * FROM srp.calle(x.lat, x.lng))
     WHERE x.id IN (SELECT y.id FROM srp.plantaciones y WHERE y.calle_version IS DISTINCT FROM v LIMIT 2000);
    GET DIAGNOSTICS n = ROW_COUNT;
    EXIT WHEN n = 0;
    calculados := calculados + n;
    COMMIT;
    RAISE NOTICE 'Calle calculada: % árboles', calculados;
  END LOOP;
END $$;
COMMENT ON PROCEDURE srp.recalcular_calles(integer) IS 'Calcula, por tandas de 2,000 confirmadas una por una, la calle de los árboles sin calle o calculados con otra versión de territorio.calles. La corre quien administra la base, con CALL, después de instalar o actualizar la capa.';

-- ═══ 10-srp-rol-y-grants.sql ═══
-- LA CUENTA DEL SERVICIO · srp_api, con lo mínimo para operar. Lo corre quien administra la base, al
-- final de instalar.sql, y anota la versión 1 del esquema.
--
-- La cuenta se crea SIN contraseña. Después, fuera de este guion:
--   1. quien administra la base le pone contraseña de forma interactiva (\password srp_api en psql),
--      para que no quede en ningún registro;
--   2. se habilita su entrada cifrada en la configuración de acceso de PostgreSQL;
--   3. se anotan SRP_DB_USER y SRP_DB_PASS en el archivo de entorno del backend;
--   4. y sólo entonces se despliega el backend con el módulo: sin sus variables, el módulo no arranca.
-- La contraseña nunca va en este guion ni en el repositorio.
--
-- Lo que puede:
--   · Usar el esquema srp, sin crear nada en él ni fuera de él.
--   · Leer, agregar y cambiar renglones de las tablas de datos. Borra sólo lo que el sistema permite
--     borrar: un valor de catálogo o una cuenta sin uso, y una jornada sin árboles. Al borrar una cuenta,
--     la base se lleva su contraseña y sus sesiones; la cuenta del servicio no las borra por su cuenta, y
--     un árbol nunca se borra: se marca eliminado.
--   · Cada consulta suya termina en 50 segundos o se cancela: el servidor web corta la API al minuto, y
--     así nada sigue corriendo en la base después.
--   · Registrar los lotes de carga masiva y marcarlos completos o deshechos; no los borra.
--   · A las bitácoras (la de cambios y la de entradas), sólo leerlas y agregarles renglones.
--   · Avanzar la secuencia de folios de cada celda y agregar folios; un folio emitido no lo cambia ni lo borra.
--   · Registrar fotografías; no las cambia ni las borra.
--   · Leer y cambiar los parámetros.
--   · Congelar la prioridad de la colonia de cada árbol y cada jornada al recibirlos.
--   · Buscar los vecinos de un árbol, anotar en la bandeja los posibles duplicados entre instituciones y
--     marcarlos revisados; no los borra.
--   · Leer territorio, por el rol de grupo territorio_lectura, y la capa propia de prioritarias.
--   · Calcular la calle de un árbol; volver a calcular la de todos lo hace quien administra la base.
--   · Recortar una vez al día el registro de entradas y las sesiones de hace más de un año, sólo con la función
--     que lo hace (srp.recortar_acceso).
-- Lo que no puede: crear, cambiar o borrar tablas; editar o borrar la bitácora; anotar versiones del
-- esquema; escribir en territorio; ver otros esquemas del SIA.

DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'srp_api') THEN
    -- INHERIT: sin él, el permiso de territorio_lectura no le llega
    CREATE ROLE srp_api LOGIN INHERIT
      NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS
      CONNECTION LIMIT 20;
  END IF;
END $$;

ALTER ROLE srp_api SET search_path = srp, public;
ALTER ROLE srp_api SET statement_timeout = '50s';

REVOKE CREATE ON SCHEMA public FROM srp_api;

GRANT USAGE ON SCHEMA srp TO srp_api;

GRANT SELECT, INSERT, UPDATE ON srp.plantaciones, srp.credenciales, srp.sesiones TO srp_api;
GRANT SELECT, INSERT, UPDATE, DELETE ON
  srp.jornadas, srp.usuarios,
  srp.programas, srp.areas, srp.especies, srp.vehiculos, srp.instituciones, srp.solicitantes
TO srp_api;

GRANT SELECT, INSERT ON srp.bitacora, srp.bitacora_acceso TO srp_api;

-- El folio: la secuencia de cada celda avanza; los folios emitidos sólo se agregan
GRANT SELECT, INSERT, UPDATE ON srp.folio_secuencias TO srp_api;
GRANT SELECT, INSERT ON srp.folios TO srp_api;

-- El registro de las fotografías sólo crece: una fotografía no se cambia
GRANT SELECT, INSERT ON srp.fotografias TO srp_api;

-- La prioridad congelada: se agrega al recibir y se vuelve a calcular si se corrige el punto
GRANT SELECT, INSERT, UPDATE ON srp.prioridades TO srp_api;

-- La bandeja de posibles duplicados: se anota al recibir y la Administración la revisa
GRANT SELECT, INSERT, UPDATE ON srp.duplicados TO srp_api;

-- Los lotes de carga masiva: se registran, se completan y se deshacen; ninguno se borra
GRANT SELECT, INSERT, UPDATE ON srp.cargas TO srp_api;

-- Los parámetros: la Administración los cambia; volver al valor de arranque es escribirlo
GRANT SELECT, INSERT, UPDATE ON srp.parametros TO srp_api;
GRANT SELECT ON srp.migraciones TO srp_api;
-- El sello de los datos, sólo para leerlo: lo cambia el guion de vaciado, que corre quien administra la base
GRANT SELECT ON srp.sello TO srp_api;

-- La capa propia sólo se lee: la carga quien administra la base
GRANT SELECT ON srp.capas, srp.capa_prioritarias TO srp_api;
REVOKE ALL ON FUNCTION srp.punto(numeric, numeric), srp.derivar(numeric, numeric, integer), srp.prioridad(numeric, numeric), srp.especie_clave(text, text), srp.vecinos(uuid, numeric), srp.de_carga_oculta(uuid), srp.calle(numeric, numeric), srp.version_calles(), srp.recortar_acceso(), srp.sello_nuevo() FROM PUBLIC;
GRANT EXECUTE ON FUNCTION srp.punto(numeric, numeric), srp.derivar(numeric, numeric, integer), srp.prioridad(numeric, numeric), srp.especie_clave(text, text), srp.vecinos(uuid, numeric), srp.de_carga_oculta(uuid), srp.calle(numeric, numeric), srp.version_calles(), srp.recortar_acceso() TO srp_api;
-- Volver a calcular la calle de todos los árboles es de quien administra la base, después de instalar la capa
REVOKE ALL ON PROCEDURE srp.recalcular_calles(integer) FROM PUBLIC;

-- territorio, de sólo lectura, como cualquier módulo del SIA
GRANT territorio_lectura TO srp_api;

INSERT INTO srp.migraciones (version, nombre)
VALUES (1, 'Instalación de la versión 1.0.0: diez tablas del SRP, contraseñas, sesiones, registro de entradas, prioritarias, derivación sobre territorio, folio, fotografías, parámetros, prioridad congelada, posibles duplicados, lotes de carga masiva, la calle de cada árbol, la jornada compartida y el sello de los datos')
ON CONFLICT (version) DO NOTHING;

/*
  VERIFICACIÓN · como srp_api, no como quien administra la base. En psql, conectado como quien la administra:
      SET ROLE srp_api;
      SELECT current_user;                                       -- srp_api: si dice otra cuenta, NO siga
  y al terminar, RESET ROLE. (También sirve entrar como srp_api desde el servidor de aplicaciones.)

  Debe funcionar:
      SELECT count(*) FROM srp.plantaciones;
      SELECT count(*) FROM territorio.alcaldia;                  -- 16, por territorio_lectura
      SELECT * FROM srp.derivar(19.4326, -99.1332);              -- Cuauhtémoc, su colonia y su celda
      SELECT * FROM srp.calle(19.4326, -99.1332);                -- su calle, si territorio.calles está instalada
      SELECT srp.version_calles();                               -- la versión vigente de la capa de calles
      SELECT has_table_privilege('srp.bitacora', 'INSERT');      -- t
      SELECT has_table_privilege('srp.bitacora_acceso', 'INSERT');  -- t
      SELECT rolconfig FROM pg_roles WHERE rolname = 'srp_api';  -- trae statement_timeout=50s

  Debe fallar (permiso denegado); si alguna pasa, la cuenta quedó abierta de más. Cada una va en su propia transacción
  que se deshace: si por error se corre como quien administra la base, no cambia nada:
      BEGIN; UPDATE srp.bitacora SET detalle = 'x'; ROLLBACK;
      BEGIN; DELETE FROM srp.bitacora; ROLLBACK;
      BEGIN; DELETE FROM srp.bitacora_acceso; ROLLBACK;
      BEGIN; DELETE FROM srp.folios; ROLLBACK;
      BEGIN; DELETE FROM srp.fotografias; ROLLBACK;
      BEGIN; DELETE FROM srp.duplicados; ROLLBACK;
      BEGIN; DELETE FROM srp.cargas; ROLLBACK;
      BEGIN; DELETE FROM srp.plantaciones; ROLLBACK;
      BEGIN; DELETE FROM srp.sesiones; ROLLBACK;
      BEGIN; TRUNCATE srp.plantaciones; ROLLBACK;
      BEGIN; CREATE TABLE srp.otra (x int); ROLLBACK;
      BEGIN; CREATE TABLE public.otra (x int); ROLLBACK;
      BEGIN; INSERT INTO srp.migraciones VALUES (2, 'x'); ROLLBACK;
      CALL srp.recalcular_calles();                              -- solo: confirma por tandas y no corre dentro de BEGIN
      BEGIN; UPDATE territorio.alcaldia SET nombre = 'x'; ROLLBACK;

  Y el control global, que debe dar 0: ningún permiso directo fuera de srp
      SELECT count(*) FROM information_schema.role_table_grants
       WHERE grantee = 'srp_api' AND table_schema <> 'srp';
*/

-- ═══ 11-srp-bosques.sql ═══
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

-- ═══ 12-srp-bosques-datos.sql ═══
-- LOS DATOS DE LOS BOSQUES URBANOS: los 13 polígonos del Decreto (Áreas de Valor Ambiental, grupo «Bosque Urbano»).
-- Lo genera herramientas/generar_bosques.py; no se edita a mano. Va después de 11-srp-bosques.sql (las tablas), dentro de instalar.sql.
-- Fuente: bosques_urbanos_shp.zip, recibido el 19-12-2026 (sha256 1a1e8f2c4f9c5f2a8f9eea13395fc734ee9b41da1c73b769e3c9736eb9d10342).
-- Versión de la capa: 2026-12-19. Son 13 áreas y 1311.8 hectáreas.

INSERT INTO srp.bosques (id, clave, nombre, grupo, fuente, activo, geom) VALUES
  ('bq-alameda-del-sur', 'ALAMEDA_DEL_SUR', 'Alameda del Sur', 'AVA · Bosque Urbano', 'Decreto', true,
   ST_SetSRID(ST_GeomFromText('MULTIPOLYGON (((-99.121453 19.311358, -99.120974 19.311333, -99.121493 19.309623, -99.120616 19.309371, -99.121023 19.308023, -99.121809 19.308076, -99.121973 19.308147, -99.122432 19.308178, -99.122603 19.308127, -99.122828 19.308138, -99.122904 19.308101, -99.123069 19.307683, -99.124086 19.307835, -99.123801 19.311108, -99.122912 19.311305, -99.122391 19.311361, -99.121746 19.311363, -99.121453 19.311358)))'), 4326)),
  ('bq-chapultepec', 'CHAPULTEPEC', 'Bosque de Chapultepec (1a, 2a, 3a y 4a secciones)', 'AVA · Bosque Urbano', 'Decreto', true,
   ST_SetSRID(ST_GeomFromText('MULTIPOLYGON (((-99.212948 19.396343, -99.212818 19.395837, -99.213117 19.395552, -99.213107 19.395368, -99.212998 19.395042, -99.212495 19.395171, -99.212115 19.395461, -99.211451 19.39566, -99.211655 19.396579, -99.211467 19.396641, -99.211248 19.395627, -99.211341 19.395607, -99.211287 19.395429, -99.211657 19.395377, -99.211636 19.395321, -99.211976 19.395201, -99.211933 19.395084, -99.212268 19.394958, -99.212833 19.394655, -99.212639 19.394316, -99.213061 19.39408, -99.213017 19.39396, -99.213436 19.393831, -99.213531 19.393755, -99.213471 19.393529, -99.213837 19.393397, -99.213864 19.393465, -99.214076 19.393394, -99.21411 19.393476, -99.214215 19.393433, -99.214336 19.393352, -99.214319 19.393236, -99.214549 19.393183, -99.21465 19.393101, -99.214606 19.392984, -99.214829 19.392888, -99.214909 19.392806, -99.214882 19.392713, -99.215225 19.392575, -99.215542 19.392333, -99.215576 19.392171, -99.215485 19.392054, -99.215607 19.392008, -99.215804 19.39202, -99.215801 19.391966, -99.215641 19.391236, -99.215353 19.390335, -99.215529 19.390306, -99.215504 19.390195, -99.2157 19.390169, -99.215828 19.389865, -99.216034 19.389607, -99.216096 19.389455, -99.216077 19.389136, -99.21642 19.389071, -99.216514 19.388963, -99.216532 19.388697, -99.216238 19.388737, -99.216226 19.388547, -99.216303 19.388535, -99.216294 19.388463, -99.216654 19.38837, -99.216827 19.388065, -99.216824 19.387982, -99.216956 19.387959, -99.216941 19.387909, -99.21729 19.387842, -99.218056 19.38736, -99.218287 19.387295, -99.218357 19.387227, -99.218341 19.387192, -99.218539 19.387073, -99.218524 19.38702, -99.218698 19.386978, -99.218652 19.386777, -99.219084 19.386879, -99.219713 19.387178, -99.219317 19.387323, -99.218883 19.387366, -99.218742 19.387462, -99.218595 19.387685, -99.217847 19.388306, -99.217711 19.388563, -99.217651 19.389076, -99.217409 19.389223, -99.217282 19.389893, -99.217824 19.389886, -99.217911 19.389418, -99.21827 19.389456, -99.219133 19.389295, -99.21915 19.39005, -99.219304 19.390074, -99.219424 19.389511, -99.219742 19.389298, -99.22027 19.389309, -99.220286 19.389588, -99.220677 19.38957, -99.220698 19.389409, -99.220865 19.389299, -99.221248 19.389196, -99.221525 19.388855, -99.221789 19.388808, -99.221863 19.389279, -99.221623 19.389902, -99.221697 19.390352, -99.222918 19.390184, -99.223252 19.389736, -99.223924 19.389294, -99.224285 19.389168, -99.224407 19.389068, -99.224898 19.388436, -99.225124 19.388318, -99.225694 19.387727, -99.225244 19.387357, -99.225265 19.387249, -99.225385 19.387208, -99.225663 19.386993, -99.226687 19.386577, -99.22743 19.386115, -99.227957 19.385702, -99.22841 19.385529, -99.228492 19.38578, -99.229125 19.385628, -99.229178 19.385767, -99.229411 19.385694, -99.229426 19.385746, -99.229711 19.385746, -99.229711 19.385791, -99.229886 19.38581, -99.22989 19.385742, -99.230257 19.385784, -99.23058 19.385731, -99.230556 19.385505, -99.230937 19.385448, -99.231489 19.385188, -99.231614 19.385403, -99.231946 19.385134, -99.232043 19.384977, -99.232617 19.384877, -99.233965 19.385022, -99.234846 19.384994, -99.234932 19.385102, -99.23491 19.385187, -99.234361 19.385402, -99.234338 19.385267, -99.233935 19.385327, -99.233401 19.385521, -99.232652 19.385596, -99.232549 19.385486, -99.232357 19.385592, -99.232277 19.385556, -99.232043 19.385688, -99.232093 19.385766, -99.231847 19.385936, -99.231897 19.386012, -99.231161 19.386445, -99.231319 19.386689, -99.231685 19.386938, -99.232617 19.386189, -99.232805 19.386071, -99.23295 19.386042, -99.233171 19.386408, -99.233458 19.386148, -99.233784 19.386489, -99.233974 19.386327, -99.234319 19.38669, -99.232014 19.388743, -99.231217 19.389215, -99.230756 19.389676, -99.230975 19.38993, -99.23086 19.390023, -99.231255 19.390543, -99.231545 19.390397, -99.231747 19.390841, -99.23249 19.390645, -99.232458 19.390542, -99.232648 19.390338, -99.232905 19.390169, -99.232935 19.390215, -99.233025 19.390154, -99.232999 19.390106, -99.233358 19.389844, -99.233243 19.389721, -99.23401 19.389314, -99.23439 19.389418, -99.234493 19.389391, -99.234525 19.389239, -99.235762 19.387574, -99.236392 19.387521, -99.236958 19.387542, -99.237098 19.387449, -99.237167 19.387466, -99.237683 19.38706, -99.238495 19.386078, -99.238876 19.385834, -99.239639 19.385507, -99.240584 19.385189, -99.240661 19.385116, -99.240555 19.385006, -99.239954 19.385159, -99.239137 19.385169, -99.238805 19.3847, -99.238624 19.384631, -99.238418 19.384626, -99.2369 19.385278, -99.236799 19.385099, -99.236657 19.385128, -99.236521 19.385095, -99.23651 19.385009, -99.237065 19.384829, -99.237039 19.384727, -99.237839 19.384494, -99.237809 19.384396, -99.238262 19.384222, -99.238258 19.383985, -99.238447 19.383841, -99.238824 19.383753, -99.239719 19.383763, -99.239854 19.384049, -99.240305 19.383917, -99.240464 19.384088, -99.239573 19.384271, -99.239656 19.384688, -99.240754 19.38461, -99.240999 19.385022, -99.241301 19.384864, -99.241015 19.384486, -99.240585 19.384181, -99.240752 19.384109, -99.24139 19.384593, -99.241771 19.384485, -99.242055 19.384296, -99.242171 19.384048, -99.242469 19.383737, -99.242632 19.383291, -99.242689 19.383308, -99.242598 19.383691, -99.242875 19.383558, -99.243136 19.383226, -99.243314 19.383095, -99.243408 19.383231, -99.243496 19.383219, -99.243705 19.383103, -99.243725 19.383134, -99.24429 19.38297, -99.244489 19.382822, -99.244565 19.382634, -99.244647 19.382609, -99.244735 19.382669, -99.245116 19.382649, -99.245212 19.382597, -99.245213 19.382549, -99.245381 19.382516, -99.245437 19.382393, -99.24575 19.382226, -99.245731 19.382196, -99.246262 19.381795, -99.246127 19.381619, -99.246207 19.381436, -99.246256 19.381399, -99.246298 19.381456, -99.246396 19.3814, -99.246455 19.381327, -99.246426 19.38127, -99.246755 19.381126, -99.246828 19.380965, -99.246984 19.380935, -99.247121 19.380764, -99.247147 19.380792, -99.24742 19.380675, -99.247434 19.380736, -99.247655 19.38077, -99.247648 19.380714, -99.247741 19.380698, -99.247725 19.380542, -99.248345 19.38058, -99.248597 19.380693, -99.248784 19.380859, -99.248921 19.381084, -99.248977 19.381293, -99.248966 19.381484, -99.248855 19.381728, -99.248216 19.382311, -99.246402 19.383597, -99.245731 19.383967, -99.244661 19.384445, -99.244313 19.384695, -99.244079 19.384958, -99.243492 19.3859, -99.243228 19.386114, -99.243031 19.385844, -99.243135 19.385748, -99.24281 19.385269, -99.242494 19.385253, -99.242457 19.385124, -99.242291 19.385167, -99.242337 19.385329, -99.24211 19.385344, -99.242084 19.385264, -99.241576 19.38529, -99.241523 19.38512, -99.239864 19.386379, -99.239354 19.386957, -99.23921 19.38731, -99.239543 19.388059, -99.23975 19.388388, -99.239799 19.388695, -99.239496 19.389017, -99.239285 19.388827, -99.239129 19.388846, -99.238909 19.388632, -99.238368 19.38891, -99.238484 19.38919, -99.238152 19.389398, -99.238008 19.389602, -99.237971 19.389877, -99.237561 19.390334, -99.237382 19.390664, -99.237197 19.390739, -99.23727 19.391077, -99.237825 19.391401, -99.238353 19.391818, -99.238423 19.391791, -99.238553 19.392058, -99.238553 19.392376, -99.238458 19.392613, -99.238084 19.392998, -99.23777 19.393238, -99.237551 19.39329, -99.237369 19.393273, -99.236467 19.392917, -99.236152 19.392844, -99.235364 19.392974, -99.235285 19.392572, -99.235023 19.392669, -99.234762 19.392841, -99.234435 19.392813, -99.234213 19.393114, -99.233907 19.39328, -99.2337 19.39349, -99.232836 19.393883, -99.232446 19.394795, -99.231096 19.39477, -99.22956 19.39523, -99.229518 19.395051, -99.229377 19.394982, -99.22915 19.39497, -99.229162 19.394814, -99.228696 19.394694, -99.228381 19.394729, -99.227958 19.394896, -99.22771 19.394902, -99.227511 19.395109, -99.226599 19.395, -99.226594 19.394774, -99.226468 19.394625, -99.226323 19.39429, -99.226165 19.394243, -99.225743 19.394267, -99.225403 19.394202, -99.225189 19.394052, -99.224873 19.393915, -99.224299 19.393785, -99.223625 19.393809, -99.223565 19.393757, -99.223284 19.393809, -99.223181 19.393624, -99.223434 19.393571, -99.223891 19.393565, -99.224287 19.393444, -99.22427 19.393202, -99.223824 19.39297, -99.223307 19.39279, -99.223053 19.392481, -99.222671 19.392334, -99.222549 19.392227, -99.222307 19.392304, -99.222359 19.392415, -99.222304 19.392511, -99.221777 19.392478, -99.221769 19.392419, -99.221356 19.392508, -99.221373 19.392595, -99.220944 19.392675, -99.220599 19.392969, -99.220384 19.393065, -99.219857 19.393106, -99.219799 19.392992, -99.219872 19.392782, -99.220044 19.392655, -99.220076 19.392543, -99.219961 19.392568, -99.219659 19.392281, -99.219745 19.392201, -99.219835 19.392133, -99.220848 19.391774, -99.221909 19.391498, -99.221872 19.39135, -99.221589 19.391358, -99.22117 19.39125, -99.22022 19.391128, -99.219999 19.391166, -99.219537 19.391364, -99.219006 19.391447, -99.218742 19.391576, -99.218477 19.391589, -99.217714 19.391489, -99.217502 19.391532, -99.216877 19.391973, -99.2165 19.392153, -99.215983 19.392628, -99.216097 19.392755, -99.216478 19.392691, -99.216517 19.39291, -99.216808 19.392854, -99.216884 19.393021, -99.216866 19.393089, -99.217008 19.393126, -99.217081 19.393119, -99.217115 19.392982, -99.217252 19.392921, -99.217212 19.393097, -99.216871 19.393387, -99.217492 19.393795, -99.217738 19.393629, -99.217585 19.393437, -99.217667 19.393411, -99.217656 19.393369, -99.217804 19.39336, -99.217819 19.393435, -99.21802 19.393419, -99.21808 19.393462, -99.217998 19.393615, -99.217917 19.394514, -99.217826 19.394366, -99.217591 19.394351, -99.21684 19.393962, -99.216916 19.394515, -99.216771 19.394516, -99.216616 19.394383, -99.216587 19.394415, -99.216649 19.394525, -99.216485 19.394574, -99.216629 19.394808, -99.216794 19.394709, -99.21702 19.394954, -99.217472 19.394978, -99.21754 19.395051, -99.217475 19.395094, -99.217628 19.395327, -99.217555 19.395351, -99.217365 19.395115, -99.216958 19.395059, -99.216795 19.394987, -99.216575 19.395458, -99.216694 19.395682, -99.216711 19.395843, -99.216677 19.39588, -99.216474 19.395756, -99.21541 19.395404, -99.215364 19.395525, -99.215258 19.395484, -99.214714 19.39501, -99.214503 19.394909, -99.214287 19.394944, -99.213959 19.395162, -99.21408 19.395321, -99.214354 19.395177, -99.214401 19.395265, -99.214301 19.39531, -99.214394 19.395492, -99.214651 19.395412, -99.215044 19.395501, -99.215134 19.39592, -99.214751 19.395878, -99.214355 19.395969, -99.214152 19.396066, -99.213582 19.396576, -99.213251 19.396273, -99.213253 19.396709, -99.21334 19.396792, -99.212778 19.397291, -99.21242 19.397453, -99.212291 19.396996, -99.212952 19.396424, -99.212948 19.396343)), ((-99.176251 19.423163, -99.17606 19.422774, -99.175822 19.42282, -99.175688 19.422693, -99.176174 19.422458, -99.176526 19.421834, -99.176392 19.421563, -99.17643 19.421247, -99.176401 19.421093, -99.176887 19.421327, -99.177573 19.421327, -99.177593 19.422827, -99.177556 19.423008, -99.17747 19.423179, -99.17728 19.423279, -99.176679 19.423207, -99.176251 19.423163)), ((-99.216741 19.428017, -99.216464 19.427556, -99.216673 19.427448, -99.216882 19.427267, -99.217111 19.426923, -99.217366 19.425856, -99.21747 19.425052, -99.218136 19.424301, -99.218716 19.423451, -99.219181 19.422167, -99.219171 19.421968, -99.21899 19.421688, -99.21898 19.421598, -99.219075 19.421408, -99.219094 19.421245, -99.218903 19.420884, -99.218817 19.420568, -99.218911 19.419854, -99.219129 19.41932, -99.219377 19.418949, -99.220508 19.417692, -99.220842 19.417845, -99.221204 19.417845, -99.221594 19.417645, -99.221727 19.417483, -99.221813 19.417329, -99.221851 19.417121, -99.22185 19.416958, -99.221736 19.416579, -99.221764 19.416181, -99.221934 19.415485, -99.222238 19.414771, -99.222381 19.414545, -99.222333 19.414472, -99.222352 19.414382, -99.222769 19.412746, -99.224214 19.410801, -99.224375 19.410647, -99.224356 19.410584, -99.224537 19.410313, -99.224918 19.410204, -99.225603 19.409769, -99.225936 19.409407, -99.226221 19.408937, -99.226517 19.409244, -99.225103 19.411091, -99.224986 19.411089, -99.22491 19.411198, -99.224929 19.411297, -99.224197 19.41231, -99.223759 19.41279, -99.223427 19.413531, -99.223294 19.41401, -99.22319 19.414733, -99.222819 19.414698, -99.222553 19.415539, -99.222525 19.41581, -99.222573 19.415873, -99.222649 19.415846, -99.223315 19.415465, -99.223553 19.415393, -99.223905 19.415085, -99.224619 19.414687, -99.224562 19.41456, -99.225066 19.414415, -99.226361 19.414196, -99.227304 19.414132, -99.228304 19.414131, -99.228162 19.414619, -99.227105 19.414683, -99.226429 19.41482, -99.225782 19.415019, -99.225305 19.414939, -99.224391 19.415084, -99.223867 19.415302, -99.223715 19.415528, -99.223125 19.415945, -99.222973 19.415854, -99.222745 19.41609, -99.222373 19.41628, -99.22246 19.416623, -99.222336 19.416723, -99.222451 19.417003, -99.223603 19.416685, -99.224288 19.41625, -99.224374 19.41635, -99.223394 19.417083, -99.222937 19.41721, -99.222975 19.417273, -99.222642 19.418078, -99.222643 19.418168, -99.220624 19.418659, -99.220357 19.418795, -99.22012 19.419102, -99.219968 19.419482, -99.219997 19.419789, -99.22013 19.420015, -99.22054 19.420258, -99.220626 19.420466, -99.220408 19.420927, -99.220932 19.421225, -99.220904 19.421442, -99.221114 19.421496, -99.220791 19.422382, -99.220229 19.422256, -99.2202 19.422392, -99.220238 19.422401, -99.220049 19.423133, -99.219878 19.42344, -99.219849 19.423413, -99.219764 19.423549, -99.219897 19.423711, -99.219679 19.423992, -99.219488 19.423884, -99.219374 19.424046, -99.219279 19.42401, -99.219174 19.424191, -99.219288 19.424254, -99.219089 19.424589, -99.218908 19.424481, -99.218718 19.424833, -99.218556 19.425231, -99.218642 19.425276, -99.218547 19.425521, -99.218604 19.425701, -99.218471 19.425828, -99.218319 19.426217, -99.218025 19.426633, -99.217949 19.426814, -99.21792 19.42704, -99.217969 19.427509, -99.217569 19.427727, -99.217492 19.427573, -99.217312 19.427673, -99.217273 19.427592, -99.217093 19.4277, -99.21714 19.427782, -99.216741 19.428017)), ((-99.180302 19.426032, -99.180187 19.425581, -99.180168 19.425066, -99.178672 19.425004, -99.178682 19.424859, -99.179281 19.424081, -99.179357 19.423657, -99.178585 19.423522, -99.178442 19.42345, -99.178261 19.423215, -99.178096 19.420965, -99.17821 19.420712, -99.178391 19.420639, -99.178506 19.420657, -99.178524 19.420458, -99.178924 19.420151, -99.179323 19.41949, -99.179523 19.419418, -99.180321 19.417348, -99.180521 19.417076, -99.180978 19.416642, -99.182549 19.416397, -99.182959 19.416288, -99.185634 19.415219, -99.189927 19.413, -99.191231 19.412429, -99.191955 19.412221, -99.192326 19.412021, -99.192336 19.41194, -99.193449 19.411279, -99.194182 19.410917, -99.197761 19.408907, -99.198389 19.408563, -99.198551 19.40859, -99.198989 19.408354, -99.199027 19.408201, -99.199789 19.407802, -99.199931 19.407793, -99.200398 19.407566, -99.201578 19.406914, -99.201597 19.40696, -99.201711 19.406896, -99.201683 19.406851, -99.202663 19.406317, -99.203034 19.406244, -99.203249 19.4105, -99.205228 19.416903, -99.205165 19.416695, -99.20587 19.416595, -99.20666 19.415961, -99.206745 19.415599, -99.206821 19.415482, -99.207182 19.415039, -99.207458 19.414894, -99.207744 19.415029, -99.208011 19.41492, -99.208145 19.415101, -99.208192 19.414893, -99.208649 19.414883, -99.208983 19.415037, -99.209154 19.415, -99.209345 19.415108, -99.209392 19.415253, -99.209649 19.414973, -99.209744 19.41471, -99.209735 19.41462, -99.209877 19.414313, -99.209848 19.414249, -99.209924 19.414014, -99.210057 19.41387, -99.210028 19.413354, -99.209847 19.412921, -99.209885 19.41283, -99.209656 19.412496, -99.209646 19.412406, -99.209455 19.412289, -99.209388 19.412108, -99.209331 19.412099, -99.209778 19.411123, -99.209777 19.410616, -99.209967 19.410426, -99.210053 19.410146, -99.210138 19.410038, -99.210119 19.40992, -99.2103 19.409595, -99.209928 19.409206, -99.209927 19.409053, -99.210355 19.408248, -99.210469 19.408203, -99.210593 19.408257, -99.210783 19.40813, -99.210773 19.407696, -99.210887 19.407425, -99.210992 19.407371, -99.211001 19.407289, -99.210916 19.407208, -99.21102 19.406684, -99.211372 19.406195, -99.211543 19.406087, -99.211533 19.405843, -99.211619 19.405761, -99.212066 19.405643, -99.212285 19.405408, -99.212446 19.40511, -99.212856 19.404847, -99.21296 19.40473, -99.21317 19.404639, -99.213664 19.404069, -99.214064 19.404032, -99.214131 19.40396, -99.214207 19.403725, -99.214359 19.403562, -99.21433 19.403463, -99.214425 19.403255, -99.214358 19.402713, -99.21468 19.401926, -99.214242 19.401782, -99.213937 19.401475, -99.212868 19.399859, -99.213991 19.399243, -99.2152 19.398699, -99.218313 19.397719, -99.219084 19.397619, -99.219161 19.397718, -99.221988 19.396712, -99.222397 19.396675, -99.222502 19.396521, -99.222597 19.396503, -99.223159 19.396647, -99.22334 19.3968, -99.223531 19.3968, -99.223446 19.396999, -99.223399 19.397776, -99.223581 19.398355, -99.223563 19.399096, -99.22361 19.399105, -99.224664 19.396699, -99.225464 19.396834, -99.225588 19.396924, -99.226055 19.397059, -99.226532 19.397682, -99.226247 19.398098, -99.225867 19.398406, -99.225838 19.398596, -99.225896 19.398695, -99.226296 19.399038, -99.225792 19.39959, -99.226307 19.399869, -99.226564 19.399887, -99.226839 19.399173, -99.226963 19.399146, -99.227144 19.399001, -99.227201 19.398856, -99.227162 19.398766, -99.227458 19.39872, -99.227505 19.398675, -99.227467 19.398521, -99.2278 19.398422, -99.227533 19.398115, -99.22758 19.397853, -99.227761 19.397834, -99.227971 19.397897, -99.228084 19.397518, -99.227837 19.397464, -99.227817 19.397247, -99.228179 19.396858, -99.228265 19.397174, -99.228236 19.397282, -99.228322 19.3973, -99.228494 19.397463, -99.228703 19.397453, -99.228694 19.39739, -99.228837 19.397363, -99.229008 19.397028, -99.229208 19.397606, -99.229475 19.397353, -99.229341 19.396929, -99.230626 19.396565, -99.230636 19.396602, -99.231007 19.396411, -99.230959 19.396276, -99.231968 19.395922, -99.23194 19.396094, -99.231293 19.396501, -99.230941 19.396854, -99.230807 19.396755, -99.230598 19.397044, -99.230046 19.39747, -99.23017 19.397578, -99.229723 19.398013, -99.229276 19.398112, -99.229238 19.398058, -99.229 19.398294, -99.228515 19.399017, -99.227297 19.400085, -99.227041 19.40023, -99.226879 19.400239, -99.226774 19.400312, -99.226736 19.400411, -99.226527 19.400493, -99.226488 19.400411, -99.226327 19.400457, -99.226193 19.400584, -99.225784 19.400683, -99.225689 19.400656, -99.225584 19.40053, -99.225469 19.400512, -99.225069 19.400476, -99.22505 19.400576, -99.224889 19.400676, -99.224784 19.400576, -99.224717 19.400631, -99.224679 19.400784, -99.224708 19.400829, -99.224194 19.401155, -99.223928 19.401571, -99.223957 19.40177, -99.223661 19.401707, -99.223528 19.40178, -99.223395 19.40178, -99.223385 19.401717, -99.223214 19.401762, -99.223005 19.401952, -99.223062 19.402015, -99.222929 19.402287, -99.222844 19.402847, -99.222559 19.403155, -99.222425 19.403218, -99.222254 19.40339, -99.222216 19.403562, -99.222264 19.403616, -99.22254 19.403679, -99.22314 19.403651, -99.223131 19.403714, -99.223236 19.403723, -99.223255 19.403642, -99.223683 19.403623, -99.223702 19.403569, -99.223969 19.403424, -99.224416 19.403369, -99.224445 19.403243, -99.224597 19.403107, -99.22513 19.402935, -99.225425 19.402726, -99.226529 19.402345, -99.226624 19.402146, -99.226824 19.402101, -99.226986 19.401974, -99.226909 19.401486, -99.227014 19.401351, -99.227432 19.401233, -99.227528 19.401142, -99.227489 19.401097, -99.227594 19.401007, -99.227537 19.400961, -99.228431 19.400228, -99.228507 19.400319, -99.228983 19.399875, -99.228954 19.399839, -99.229068 19.39973, -99.229049 19.399703, -99.229497 19.399486, -99.229592 19.399386, -99.229869 19.399766, -99.230078 19.39991, -99.230773 19.399692, -99.231278 19.399384, -99.231411 19.399393, -99.231487 19.399339, -99.231487 19.399257, -99.231582 19.399167, -99.231372 19.399059, -99.231363 19.398932, -99.231429 19.398733, -99.231572 19.398932, -99.231715 19.398995, -99.232172 19.398669, -99.232124 19.398597, -99.232429 19.398343, -99.232476 19.398398, -99.232695 19.398072, -99.233114 19.397891, -99.233228 19.397755, -99.233208 19.397511, -99.233265 19.39733, -99.233684 19.397447, -99.233808 19.397095, -99.233903 19.397031, -99.233846 19.396977, -99.233883 19.396471, -99.233949 19.396245, -99.233911 19.395956, -99.233768 19.395938, -99.233929 19.395061, -99.234424 19.395142, -99.234263 19.395883, -99.234378 19.395982, -99.234635 19.396, -99.23471 19.395675, -99.234615 19.395602, -99.234891 19.395078, -99.235472 19.395312, -99.235282 19.395665, -99.235558 19.395926, -99.235654 19.395836, -99.23572 19.395908, -99.236148 19.395582, -99.236016 19.396161, -99.236673 19.395808, -99.236644 19.395771, -99.237377 19.395273, -99.237814 19.395074, -99.238157 19.394658, -99.238528 19.394929, -99.238329 19.395128, -99.238243 19.39511, -99.238091 19.395173, -99.238138 19.395209, -99.237882 19.395535, -99.237796 19.395454, -99.237587 19.395562, -99.237548 19.395526, -99.237406 19.395671, -99.237092 19.395798, -99.237149 19.395906, -99.236645 19.396196, -99.236559 19.39607, -99.236292 19.39616, -99.236083 19.396296, -99.23615 19.396369, -99.235988 19.396522, -99.235807 19.396315, -99.235616 19.396442, -99.235578 19.396604, -99.235483 19.39674, -99.235369 19.396668, -99.235359 19.396541, -99.234912 19.396578, -99.234902 19.396695, -99.234512 19.396859, -99.234417 19.396823, -99.234331 19.396868, -99.234265 19.396832, -99.234198 19.396859, -99.234312 19.396967, -99.234179 19.397193, -99.234208 19.397221, -99.233989 19.39742, -99.234208 19.397609, -99.234009 19.397799, -99.234085 19.398197, -99.233828 19.398089, -99.233571 19.398324, -99.233438 19.398207, -99.232962 19.398659, -99.23302 19.398713, -99.232886 19.398912, -99.232705 19.398768, -99.232477 19.398958, -99.232449 19.399238, -99.232411 19.399265, -99.232192 19.399157, -99.232001 19.399338, -99.232116 19.399446, -99.231821 19.399646, -99.231792 19.399619, -99.230755 19.400036, -99.230479 19.400307, -99.229841 19.400516, -99.23007 19.400678, -99.230147 19.401193, -99.229889 19.400778, -99.229613 19.400661, -99.229356 19.400769, -99.228937 19.401068, -99.228832 19.401023, -99.228509 19.401204, -99.228338 19.401476, -99.22829 19.401458, -99.228233 19.401638, -99.228138 19.401593, -99.228071 19.401747, -99.2281 19.401783, -99.227472 19.402308, -99.226368 19.402906, -99.22612 19.402897, -99.226073 19.402852, -99.22514 19.403242, -99.225264 19.403314, -99.225483 19.40316, -99.225873 19.403385, -99.225978 19.403349, -99.226426 19.403376, -99.226826 19.403773, -99.226826 19.403827, -99.227103 19.403944, -99.227112 19.403998, -99.227274 19.403998, -99.227351 19.40417, -99.227389 19.40407, -99.227655 19.404052, -99.227836 19.403934, -99.228151 19.403961, -99.228189 19.403907, -99.22816 19.403807, -99.228522 19.404015, -99.227666 19.405073, -99.227114 19.40483, -99.227342 19.40436, -99.227075 19.404252, -99.226855 19.404089, -99.22658 19.404487, -99.226342 19.404415, -99.226285 19.404912, -99.222705 19.405802, -99.222182 19.406255, -99.221724 19.405975, -99.221011 19.406636, -99.221468 19.406924, -99.221174 19.407241, -99.219899 19.40839, -99.219633 19.409068, -99.21951 19.409258, -99.219443 19.409195, -99.21912 19.409629, -99.219186 19.409774, -99.21953 19.410008, -99.219206 19.410316, -99.218215 19.409947, -99.217929 19.40992, -99.215739 19.410393, -99.215092 19.410484, -99.214787 19.410593, -99.214054 19.410711, -99.214037 19.412618, -99.212982 19.413794, -99.213544 19.414299, -99.213135 19.414706, -99.214164 19.41466, -99.214078 19.415004, -99.213459 19.415104, -99.213383 19.414914, -99.21305 19.414996, -99.212926 19.414905, -99.212678 19.415105, -99.212526 19.415032, -99.211974 19.415187, -99.210603 19.415758, -99.209784 19.416256, -99.20908 19.416754, -99.208252 19.417568, -99.207777 19.418183, -99.20715 19.419322, -99.206568 19.419088, -99.205561 19.418452, -99.205507 19.418478, -99.205431 19.418659, -99.204651 19.4194, -99.203871 19.419844, -99.20369 19.420414, -99.202502 19.422186, -99.202769 19.422304, -99.203035 19.422294, -99.202741 19.422864, -99.202532 19.42347, -99.20238 19.423578, -99.202532 19.423831, -99.202896 19.424743, -99.203335 19.426117, -99.203165 19.426885, -99.203108 19.426957, -99.202431 19.426859, -99.201384 19.427032, -99.201308 19.427366, -99.201727 19.427655, -99.202128 19.427862, -99.202776 19.428024, -99.202862 19.428096, -99.20289 19.428232, -99.202635 19.429371, -99.202568 19.429434, -99.202492 19.429443, -99.201596 19.429056, -99.199585 19.42801, -99.199661 19.427892, -99.199136 19.427594, -99.199051 19.427703, -99.198231 19.427279, -99.197697 19.426972, -99.19764 19.426909, -99.19763 19.426765, -99.197068 19.426666, -99.197049 19.426729, -99.196392 19.426703, -99.194249 19.426859, -99.194049 19.426759, -99.193544 19.426724, -99.193363 19.426796, -99.193258 19.426896, -99.193106 19.426923, -99.19202 19.426743, -99.191981 19.426328, -99.192076 19.425921, -99.191628 19.425894, -99.191428 19.425958, -99.19139 19.425877, -99.185601 19.428377, -99.185182 19.428468, -99.182545 19.4296, -99.181868 19.428995, -99.181457 19.4282, -99.181114 19.427984, -99.181333 19.427604, -99.180942 19.427216, -99.180398 19.426294, -99.180302 19.426032)))'), 4326)),
  ('bq-nativitas', 'NATIVITAS', 'Bosque de Nativitas', 'AVA · Bosque Urbano', 'Decreto', true,
   ST_SetSRID(ST_GeomFromText('MULTIPOLYGON (((-99.094149 19.249389, -99.094121 19.249202, -99.094166 19.24917, -99.094693 19.249291, -99.094545 19.249947, -99.094385 19.249816, -99.094202 19.249543, -99.094149 19.249389)), ((-99.097104 19.250588, -99.096461 19.250433, -99.096415 19.250449, -99.09643 19.250495, -99.094933 19.250131, -99.094614 19.250005, -99.095101 19.248033, -99.095227 19.24797, -99.09536 19.247992, -99.095863 19.24816, -99.096346 19.248386, -99.096819 19.248501, -99.098214 19.248569, -99.098722 19.248517, -99.101017 19.247582, -99.101392 19.24739, -99.101712 19.247106, -99.102183 19.246381, -99.102307 19.246283, -99.102903 19.246807, -99.102966 19.246895, -99.102878 19.246979, -99.103141 19.247225, -99.099365 19.250842, -99.099445 19.250973, -99.099261 19.25109, -99.097218 19.250606, -99.097104 19.250588)))'), 4326)),
  ('bq-san-luis-tlaxialtemalco', 'SAN_LUIS_TLAXIALTEMALCO', 'Bosque de San Luis Tlaxialtemalco', 'AVA · Bosque Urbano', 'Decreto', true,
   ST_SetSRID(ST_GeomFromText('MULTIPOLYGON (((-99.027834 19.258996, -99.028099 19.258451, -99.028186 19.258388, -99.029817 19.258518, -99.030881 19.258281, -99.030455 19.259699, -99.028654 19.2596, -99.027701 19.25938, -99.027844 19.259001, -99.027834 19.258996)))'), 4326)),
  ('bq-canal-nacional', 'CANAL_NACIONAL', 'Canal Nacional', 'AVA · Bosque Urbano', 'Decreto', true,
   ST_SetSRID(ST_GeomFromText('MULTIPOLYGON (((-99.133545 19.356249, -99.130603 19.353409, -99.13052 19.353485, -99.130515 19.353335, -99.12903 19.351872, -99.128506 19.351555, -99.128092 19.351459, -99.128086 19.351576, -99.12779 19.351561, -99.12779 19.351461, -99.125654 19.351419, -99.125654 19.351369, -99.124382 19.351334, -99.124373 19.351609, -99.123851 19.351599, -99.123741 19.351586, -99.123742 19.3514, -99.122914 19.351389, -99.122613 19.351247, -99.121448 19.351195, -99.120837 19.351061, -99.12058 19.350967, -99.120134 19.350707, -99.119822 19.350328, -99.118213 19.347831, -99.117225 19.346185, -99.116597 19.344991, -99.116139 19.344231, -99.115611 19.34359, -99.114369 19.340862, -99.114268 19.340548, -99.114011 19.338745, -99.113713 19.337241, -99.11205 19.334438, -99.111563 19.33391, -99.110309 19.33308, -99.110102 19.332853, -99.109941 19.332606, -99.109522 19.331425, -99.109082 19.330821, -99.10785 19.32889, -99.107492 19.328406, -99.107515 19.328379, -99.106147 19.32697, -99.105418 19.326094, -99.1041 19.324869, -99.102091 19.323804, -99.100962 19.323091, -99.100349 19.32253, -99.099257 19.321256, -99.099099 19.320919, -99.098927 19.320062, -99.099029 19.319528, -99.099172 19.316389, -99.100015 19.306365, -99.100766 19.299978, -99.10084 19.300066, -99.10083 19.300425, -99.100751 19.300419, -99.100743 19.3006, -99.100805 19.300606, -99.100311 19.306072, -99.100197 19.306064, -99.100171 19.30637, -99.100264 19.306378, -99.100039 19.309293, -99.100011 19.309538, -99.099922 19.309535, -99.09991 19.309745, -99.09999 19.30975, -99.099955 19.310606, -99.09986 19.312065, -99.09983 19.312154, -99.099783 19.312153, -99.099726 19.312666, -99.099807 19.312672, -99.099604 19.315407, -99.099547 19.315413, -99.099535 19.315505, -99.09953 19.315636, -99.099572 19.315655, -99.099554 19.31619, -99.099381 19.319711, -99.099265 19.320289, -99.099272 19.320542, -99.099524 19.320765, -99.100002 19.321606, -99.100758 19.322469, -99.101049 19.322717, -99.101379 19.322657, -99.101648 19.323162, -99.102639 19.323749, -99.103669 19.324228, -99.104568 19.324762, -99.105749 19.325998, -99.10607 19.326395, -99.106251 19.326407, -99.106194 19.326591, -99.106287 19.32663, -99.106298 19.326715, -99.106626 19.327058, -99.107001 19.327368, -99.106948 19.327413, -99.106968 19.327446, -99.107256 19.327646, -99.107436 19.327962, -99.107685 19.328237, -99.107796 19.328235, -99.108188 19.328804, -99.109921 19.33145, -99.110176 19.332268, -99.110378 19.332671, -99.110636 19.332919, -99.111639 19.333548, -99.112336 19.334234, -99.112859 19.335057, -99.112841 19.335247, -99.113108 19.335824, -99.113225 19.335947, -99.113947 19.33722, -99.114581 19.340664, -99.115734 19.343299, -99.116466 19.344195, -99.117547 19.346273, -99.117758 19.34641, -99.117848 19.346404, -99.118372 19.347233, -99.118588 19.347725, -99.119344 19.348939, -99.119474 19.349092, -99.119583 19.349073, -99.119634 19.349439, -99.120134 19.350235, -99.120291 19.350162, -99.120677 19.350499, -99.120922 19.350609, -99.121523 19.350719, -99.126803 19.350815, -99.126826 19.350873, -99.126905 19.350898, -99.128163 19.350935, -99.128802 19.351061, -99.129224 19.351297, -99.130066 19.35205, -99.130587 19.352177, -99.130688 19.352268, -99.130778 19.352464, -99.134275 19.355929, -99.134197 19.355994, -99.134181 19.356062, -99.134238 19.356076, -99.134218 19.356155, -99.133594 19.356239, -99.133545 19.356249)))'), 4326)),
  ('bq-cerro-de-zacatepetl', 'CERRO_ZACATEPETL', 'Cerro de Zacatepetl', 'AVA · Bosque Urbano', 'Decreto', true,
   ST_SetSRID(ST_GeomFromText('MULTIPOLYGON (((-99.200657 19.310449, -99.200546 19.310436, -99.19964 19.309822, -99.199234 19.309694, -99.198864 19.309711, -99.196707 19.310212, -99.196273 19.310149, -99.195876 19.309894, -99.195656 19.309531, -99.195471 19.308509, -99.195361 19.308349, -99.194851 19.30795, -99.19474 19.307643, -99.194766 19.307478, -99.195074 19.306801, -99.195257 19.30562, -99.195403 19.3053, -99.195632 19.305001, -99.19617 19.304582, -99.19746 19.303715, -99.197833 19.303617, -99.198209 19.303613, -99.19843 19.303666, -99.198718 19.303831, -99.199181 19.304475, -99.199116 19.305394, -99.198918 19.306001, -99.199113 19.306759, -99.200331 19.307821, -99.201475 19.309179, -99.201607 19.309484, -99.201578 19.309538, -99.200657 19.310449)))'), 4326)),
  ('bq-gran-canal', 'GRAN_CANAL', 'Gran Canal (Ave Fénix)', 'AVA · Bosque Urbano', 'Decreto', true,
   ST_SetSRID(ST_GeomFromText('MULTIPOLYGON (((-99.106361 19.43736, -99.106436 19.437162, -99.106561 19.437197, -99.106454 19.437124, -99.107098 19.436078, -99.107119 19.436004, -99.107081 19.435947, -99.107644 19.435376, -99.10814 19.434986, -99.108318 19.435346, -99.107737 19.435932, -99.107438 19.436314, -99.107383 19.436276, -99.106997 19.436868, -99.106897 19.437113, -99.106959 19.437136, -99.106894 19.4373, -99.106791 19.437269, -99.10688 19.437335, -99.106869 19.437377, -99.105927 19.439846, -99.105474 19.439696, -99.10631 19.437514, -99.106361 19.43736)), ((-99.102716 19.447088, -99.10537 19.439965, -99.10583 19.440108, -99.10364 19.445959, -99.103498 19.44632, -99.103433 19.446289, -99.103099 19.447161, -99.102716 19.447088)), ((-99.101463 19.449747, -99.101516 19.449603, -99.10162 19.449637, -99.101642 19.449577, -99.10173 19.449605, -99.102118 19.448539, -99.102036 19.448513, -99.102514 19.447219, -99.103035 19.447332, -99.102969 19.447542, -99.103051 19.447568, -99.102904 19.447959, -99.10309 19.448021, -99.102898 19.448554, -99.102786 19.44861, -99.102764 19.448671, -99.102565 19.448606, -99.102509 19.44866, -99.102418 19.449138, -99.102165 19.449703, -99.102156 19.449776, -99.102363 19.449846, -99.102291 19.450041, -99.101684 19.449826, -99.101463 19.449747)))'), 4326)),
  ('bq-jardin-lopez-velarde', 'JARDIN_LOPEZ_VELARDE', 'Jardín López Velarde', 'AVA · Bosque Urbano', 'Decreto', true,
   ST_SetSRID(ST_GeomFromText('MULTIPOLYGON (((-99.156927 19.411649, -99.156877 19.411106, -99.156449 19.410831, -99.155039 19.410848, -99.155304 19.407572, -99.156485 19.407514, -99.156895 19.409273, -99.157352 19.409184, -99.157942 19.411573, -99.157831 19.41162, -99.157718 19.411188, -99.157305 19.411203, -99.157417 19.411633, -99.156927 19.411649)))'), 4326)),
  ('bq-loreto-y-pena-pobre', 'LORETO_Y_PENA_POBRE', 'Loreto y Peña Pobre', 'AVA · Bosque Urbano', 'Decreto', true,
   ST_SetSRID(ST_GeomFromText('MULTIPOLYGON (((-99.182906 19.29706, -99.182848 19.296989, -99.182738 19.297011, -99.182446 19.296922, -99.183225 19.295584, -99.184476 19.295757, -99.184735 19.295925, -99.184336 19.296196, -99.18367 19.296859, -99.182906 19.29706)))'), 4326)),
  ('bq-cuitlahuac', 'CUITLAHUAC', 'Parque Cuitláhuac Sur y Norte', 'AVA · Bosque Urbano', 'Decreto', true,
   ST_SetSRID(ST_GeomFromText('MULTIPOLYGON (((-99.048548 19.362039, -99.044065 19.361173, -99.043673 19.361026, -99.04318 19.360931, -99.041956 19.36088, -99.040823 19.360988, -99.040585 19.360765, -99.040755 19.353086, -99.040902 19.352568, -99.041402 19.351736, -99.041709 19.351667, -99.04198 19.351821, -99.042487 19.352003, -99.048714 19.353047, -99.048832 19.353183, -99.048559 19.361831, -99.048548 19.362039)), ((-99.040592 19.362159, -99.040574 19.362039, -99.047872 19.363408, -99.048227 19.363913, -99.047638 19.36559, -99.04749 19.368391, -99.047381 19.368671, -99.047267 19.368807, -99.046981 19.368949, -99.046793 19.368957, -99.040706 19.366613, -99.040481 19.366279, -99.040538 19.362751, -99.040584 19.362481, -99.040592 19.362159)))'), 4326)),
  ('bq-parque-lineal-vicente-guerrero', 'PARQUE_LINEAL_V_GUERRERO', 'Parque Lineal Vicente Guerrero', 'AVA · Bosque Urbano', 'Decreto', true,
   ST_SetSRID(ST_GeomFromText('MULTIPOLYGON (((-99.060932 19.345831, -99.060952 19.34574, -99.060992 19.34575, -99.0608 19.348199, -99.060331 19.3503, -99.060101 19.351025, -99.060017 19.35108, -99.059875 19.351082, -99.059763 19.351005, -99.059726 19.350883, -99.060226 19.348536, -99.060609 19.347223, -99.060921 19.345878, -99.060932 19.345831)), ((-99.059847 19.351191, -99.059656 19.35122, -99.059585 19.35132, -99.059662 19.350996, -99.059784 19.351113, -99.059927 19.351156, -99.060153 19.35107, -99.060084 19.351374, -99.059896 19.351201, -99.059847 19.351191)), ((-99.059776 19.351251, -99.059915 19.351277, -99.060003 19.351368, -99.059968 19.351847, -99.058062 19.360197, -99.057993 19.360296, -99.057863 19.360359, -99.057647 19.360319, -99.057561 19.360215, -99.057534 19.360082, -99.059475 19.351797, -99.0596 19.351397, -99.059724 19.351264, -99.059776 19.351251)), ((-99.057719 19.360463, -99.057569 19.36047, -99.057429 19.36054, -99.057498 19.360245, -99.057594 19.360357, -99.057764 19.360427, -99.058026 19.360354, -99.057956 19.360661, -99.05789 19.36055, -99.057756 19.360473, -99.057719 19.360463)), ((-99.057379 19.36296, -99.056883 19.362924, -99.057388 19.360693, -99.057538 19.360541, -99.057754 19.360543, -99.057875 19.36064, -99.057923 19.360793, -99.057408 19.362973, -99.057379 19.36296)), ((-99.056962 19.362944, -99.057336 19.362989, -99.057393 19.363055, -99.05718 19.363802, -99.057006 19.363958, -99.056812 19.363918, -99.056734 19.363785, -99.056809 19.363286, -99.056881 19.363001, -99.056936 19.362949, -99.056962 19.362944)), ((-99.056834 19.364045, -99.056564 19.364123, -99.056674 19.363811, -99.056729 19.363927, -99.056874 19.364017, -99.057011 19.364021, -99.057154 19.363946, -99.057076 19.364269, -99.057026 19.364148, -99.056894 19.364059, -99.056834 19.364045)), ((-99.056732 19.364114, -99.05693 19.364155, -99.057026 19.36433, -99.056713 19.365704, -99.056692 19.366021, -99.056742 19.366427, -99.059223 19.373697, -99.05946 19.374695, -99.059422 19.37487, -99.059291 19.37498, -99.059061 19.374962, -99.058932 19.374834, -99.058429 19.373219, -99.056156 19.366573, -99.056092 19.366043, -99.056153 19.365481, -99.056559 19.364231, -99.056668 19.364136, -99.056732 19.364114)), ((-99.059256 19.376171, -99.058961 19.37501, -99.059247 19.375072, -99.059437 19.374982, -99.059542 19.374868, -99.059835 19.376004, -99.059677 19.375987, -99.059286 19.376146, -99.059256 19.376171)), ((-99.059731 19.376038, -99.059857 19.376089, -99.059811 19.37617, -99.059298 19.376342, -99.059297 19.376192, -99.059731 19.376038)), ((-99.059478 19.377031, -99.059357 19.376511, -99.05991 19.376326, -99.060046 19.376942, -99.059928 19.376842, -99.059738 19.376826, -99.059559 19.376932, -99.059493 19.377035, -99.059478 19.377031)), ((-99.059734 19.376916, -99.059839 19.376906, -99.059954 19.376965, -99.060081 19.377253, -99.060627 19.378894, -99.060773 19.37959, -99.060867 19.380351, -99.060843 19.382516, -99.060705 19.381318, -99.059701 19.377879, -99.059555 19.377142, -99.059613 19.376998, -99.059696 19.376931, -99.059734 19.376916)))'), 4326)),
  ('bq-san-juan-de-aragon', 'SAN_JUAN_DE_ARAGON', 'San Juan de Aragón', 'AVA · Bosque Urbano', 'Decreto', true,
   ST_SetSRID(ST_GeomFromText('MULTIPOLYGON (((-99.062585 19.461933, -99.062798 19.461576, -99.063694 19.461271, -99.06583 19.460736, -99.066092 19.460623, -99.069009 19.45861, -99.069144 19.458625, -99.069749 19.458188, -99.069688 19.458117, -99.07177 19.456514, -99.072144 19.456243, -99.072211 19.456331, -99.074191 19.454759, -99.075056 19.45413, -99.075363 19.453977, -99.075592 19.453787, -99.075568 19.453758, -99.076849 19.452826, -99.077025 19.452769, -99.077364 19.452505, -99.077345 19.45248, -99.078086 19.45207, -99.078257 19.452149, -99.078914 19.453003, -99.078809 19.453788, -99.078671 19.453949, -99.078603 19.454445, -99.078655 19.454678, -99.078638 19.454899, -99.078551 19.455148, -99.078412 19.455344, -99.078804 19.455781, -99.078909 19.455784, -99.079315 19.456402, -99.07973 19.456786, -99.079984 19.457201, -99.080169 19.457739, -99.080519 19.463132, -99.08047 19.463395, -99.080313 19.463597, -99.080051 19.46372, -99.077894 19.464074, -99.077362 19.464205, -99.073488 19.466154, -99.073234 19.466234, -99.07295 19.466257, -99.0638 19.46418, -99.063369 19.463884, -99.062515 19.462936, -99.062573 19.462653, -99.062469 19.4625, -99.062458 19.462393, -99.062568 19.461969, -99.062585 19.461933)))'), 4326)),
  ('bq-tepepolco', 'TEPEPOLCO', 'Tepepolco', 'AVA · Bosque Urbano', 'Decreto', true,
   ST_SetSRID(ST_GeomFromText('MULTIPOLYGON (((-99.027525 19.374488, -99.02781 19.374354, -99.028181 19.374488, -99.028334 19.374659, -99.028334 19.374935, -99.028515 19.37523, -99.028886 19.375468, -99.029048 19.375801, -99.027515 19.376096, -99.027068 19.375763, -99.026849 19.375106, -99.027011 19.374735, -99.027249 19.374592, -99.027525 19.374488)), ((-99.029436 19.379809, -99.02841 19.379425, -99.02835 19.37941, -99.028255 19.379562, -99.02816 19.379612, -99.02788 19.379493, -99.027785 19.379306, -99.027619 19.379363, -99.0275 19.379324, -99.027297 19.37919, -99.027193 19.378821, -99.027104 19.378673, -99.026932 19.378598, -99.026099 19.378705, -99.025965 19.378589, -99.025894 19.378087, -99.025947 19.377599, -99.026536 19.376814, -99.027113 19.376403, -99.027589 19.376225, -99.028666 19.375981, -99.029046 19.376028, -99.028761 19.376534, -99.028279 19.376808, -99.028214 19.377218, -99.027904 19.377242, -99.027916 19.377504, -99.028077 19.377742, -99.02863 19.377676, -99.029439 19.37789, -99.029843 19.377801, -99.030444 19.377783, -99.030355 19.377343, -99.030605 19.377236, -99.031265 19.37723, -99.031771 19.377391, -99.031711 19.377593, -99.031253 19.378259, -99.031893 19.378199, -99.032298 19.378061, -99.032797 19.378014, -99.032935 19.378066, -99.03304 19.37799, -99.033269 19.378004, -99.033288 19.378156, -99.03323 19.378304, -99.033326 19.378409, -99.03334 19.378509, -99.033121 19.378485, -99.032997 19.378566, -99.032774 19.378789, -99.032436 19.378961, -99.032169 19.379327, -99.031679 19.379655, -99.03137 19.379722, -99.030418 19.379791, -99.029817 19.37974, -99.029653 19.379785, -99.029436 19.379809)))'), 4326));

INSERT INTO srp.capas (nombre, version, fecha_corte, origen, elementos)
VALUES ('bosques', '2026-12-19', '2026-12-19', 'Decreto de Áreas de Valor Ambiental, grupo Bosque Urbano (bosques_urbanos_shp.zip)', 13);

-- ═══ 13-srp-bosques-ajuste.sql ═══
-- LO QUE YA EXISTÍA, AJUSTADO A LOS BOSQUES, y la versión 2 del esquema. Va después de 12-srp-bosques-datos.sql, dentro de
-- instalar.sql y de migracion-2-bosques.sql. En una instalación nueva las tablas están vacías y no cambia nada; en la
-- base que ya tiene registros:
--   1. A cada árbol se le pone el bosque donde cae (nulo casi siempre).
--   2. Al que cae en un bosque se le quita la calle («bosque»): sin eso quedaría contado como arbolado de banqueta. Su
--      folio, su fecha de edición y su bitácora no cambian: la calle y el bosque se derivan, no los capturó nadie.
--   3. A cada jornada se le pone el área de la cuenta que la abrió, que es la de ahora; para las que ya estaban es lo
--      más cercano a la verdad y no hay otro dato.

UPDATE srp.plantaciones SET bosque_id = srp.bosque(lat, lng) WHERE srp.bosque(lat, lng) IS NOT NULL;

UPDATE srp.plantaciones x
   SET (calle_estado, calle_clave, calle_version, calle, calle_entre_1, calle_entre_2, calle_esquina, vialidad_red, vialidad_tipo,
        calle_atiende, calle_llave, calle_distancia_m) = (SELECT * FROM srp.calle(x.lat, x.lng))
 WHERE x.bosque_id IS NOT NULL;

UPDATE srp.jornadas j SET area_id = u.area_id FROM srp.usuarios u WHERE u.id = j.cabo_id AND u.area_id IS NOT NULL AND j.area_id IS NULL;

INSERT INTO srp.migraciones (version, nombre)
VALUES (2, 'Bosques urbanos: los 13 polígonos del Decreto en srp.bosques, el bosque de cada árbol deducido del punto, la calle apagada dentro de ellos y el área de la jornada')
ON CONFLICT (version) DO NOTHING;

COMMIT;
