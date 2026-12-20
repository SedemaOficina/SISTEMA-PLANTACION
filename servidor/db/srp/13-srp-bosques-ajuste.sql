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
