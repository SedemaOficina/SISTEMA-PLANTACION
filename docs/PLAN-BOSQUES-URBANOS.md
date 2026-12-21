# Bosques urbanos en el SRP — plan del bloque

Rama `bosques-urbanos`, parte de la 1.0.11 (entrega-2026-12-18). Decidido con Liber el 19-12-2026 (D371). Lo que sigue es el
plan; se marca lo hecho.

## Para qué

El SRP nació para reforestación en calles y excluía los bosques urbanos. Los bosques (San Juan de Aragón, Chapultepec y
los demás del Decreto) también plantan, y lo que plantan no se contaba. Liber necesita **cifras por bosque** y una cuenta
**por persona** que diga a qué bosque pertenece.

## Qué se decidió

1. **Un bosque es un ÁREA de la Secretaría**, no una institución. Así cuenta en los totales de SEDEMA, la Coordinación lo
   ve como suyo y la jornada lleva personal, chófer y vehículo. (Se descartó crear instituciones: se vería como gente de
   fuera. Las dos que se dieron de alta por error en producción las borra Marcos con SQL.)
2. **Los polígonos viven en el esquema del SRP** (`srp.bosques`), no en `territorio`. Son los 13 del Decreto (Áreas de Valor
   Ambiental, grupo «Bosque Urbano»), 1,311.8 ha; el original está en `originales/bosques_urbanos_shp.zip`
   (sha256 `1a1e8f2c…d10342`) y los datos salen de `herramientas/generar_bosques.py`. Chapultepec va como UN bosque (sus
   cuatro secciones juntas).
3. **El bosque de un árbol se deduce del punto**, como alcaldía y colonia: nadie lo escribe. Dentro de un polígono el árbol
   no recibe calle (`calle_estado = 'bosque'`), que es lo que evita contar como arbolado de banqueta lo que está dentro.
4. **El área se queda en la jornada** al abrirla (`jornadas.area_id`), como ya se queda la institución: quien cambie de área
   no se lleva sus árboles viejos.
5. **Programa:** las cuentas de un bosque usan solo Reforestación Urbana (regla por área).
6. **Especies:** las que falten las revisa Liber; se suman como la del 04-12 (libro en `originales/`, claves ESP que no se
   repiten, guion para el SIA). No entra nada sin su lista.

## Piezas

| # | Pieza | Estado |
|---|---|---|
| 1 | Datos: los 13 polígonos validados → `servidor/db/srp/12-srp-bosques-datos.sql` | **hecho** |
| 2 | Tabla `srp.bosques`, `areas.bosque_id`, `jornadas.area_id`, `plantaciones.bosque_id`, disparador que deduce el bosque y apaga la calle, `capas` acepta `bosques` → `11-srp-bosques.sql`, y el ajuste de lo existente y la versión 2 en `13-srp-bosques-ajuste.sql`; ya en `instalar.sql` y en el instalador por stdin | **hecho** (probado en `srp_local`: instalación nueva y migración de la base con datos, ambas dentro de una transacción que se deshizo) |
| 3 | Guion de migración para la base ya instalada (el SIA tiene la 1.0.11): `servidor/db/srp/migracion-2-bosques.sql` = 11 + 12 + 13 en una sola transacción, sin `\ir`, armado por `herramientas/instalar_por_stdin.py` y vigilado por `pruebas/auditoria.py`. Probado en `srp_local` (con ROLLBACK): sube a la versión 2, 72 árboles pasan a `bosque`, y una segunda corrida se detiene sola. Falta lo que va con el paquete (LEEME, `empaquetar.py`, ensayo con `--anterior`): pieza 8 | **hecho** |
| 4 | Servidor: catálogo de áreas con su bosque (`areas.bosque_id`, validado: existe, activo, uno por área), `area_id` en la jornada al abrirla, bosques (sin polígono) en `GET /catalogos`, y el área-bosque sólo planta Reforestación Urbana (`p-refor`). Las cifras «por bosque» salen del campo `plantaciones.bosque_id` (por polígono, D371): el servidor ya lo entrega en cada árbol; las cuentas por bosque las arma la aplicación en la pieza 5. `datos/esquema.json` (v2026-12-20) lleva los campos nuevos con `desde_migracion: 2`, que la instalación no crea y la migración sí | **hecho** (typecheck y las 6 corridas de `npm test` en verde; pruebas nuevas en recepcion y catalogos) |
| 5 | Aplicación: «Agregar área» en Catálogos, el área en la jornada, «Por bosque» en Supervisión, informe, CSV e indicadores; aviso en «Qué atender»; reporte de jornada con su área | **hecho** (falta la prueba larga del navegador, `pruebas/prueba.py`) |
| 6 | Versión de prueba: `assets/capas/capa-bosques.js` (copia ligera), derivación del bosque en `js/derivacion.js`, calle apagada en `js/calles.js`; el servidor simulado y las fichas lo dicen igual; `servidor/pruebas/bosques.test.js` comprueba que SQL y JS dan lo mismo en los 13 | **hecho** |
| 7 | Pruebas: SQL y JS dan lo mismo en los 13 polígonos (puntos dentro, en el borde y a 5 m afuera), permisos de `srp_api`, migración sobre la 1.0.11 con huella idéntica a la instalación nueva (`pruebas/ensayo_migracion.py`) | **hecho** |
| 8 | Documentos, manuales, versión 1.0.12 y paquete (`servidor/local/srp-sia-1.0.12`, 94 archivos, sin subir a `srp-sia`): el diff para `sia-backend` (base `6130b38`) aplica limpio y pasa typecheck. **Antes de entregar se avisa a Marcos** | **hecho** (falta el aviso a Marcos y la subida, con permiso de Liber) |

## Cómo quedó la pieza 2

- **Un solo juego de guiones para instalar y migrar.** 11 (tablas, funciones, disparadores, permisos), 12 (los 13 polígonos) y 13
  (ajuste y versión 2). 11 se detiene si no está la versión 1 o si ya está la 2.
- **`02-srp-tablas.sql` no se tocó**: lo genera `generar_sql.py` desde `datos/esquema.json`. Las columnas nuevas entran por
  `ALTER`. Cuando se haga la pieza 4/5, `esquema.json` debe reflejarlas para que la aplicación las conozca.
- **`srp.calle` ahora decide primero el bosque**: la función de 09 se renombró `calle_via`, intacta, y `srp.calle` contesta
  `bosque` (sin calle) si el punto cae dentro de uno. Así el disparador y `recalcular_calles` no cambian.
- **En la copia de pruebas** (18,359 árboles): 72 caen dentro de un bosque y pasan a `bosque`; 648 de 1,372 jornadas reciben área.

## Lo que se vigila

- **Migración, no reinstalación.** Es el primer cambio de esquema desde la 1.0.0: la base del SIA ya tiene datos. El
  `instalar.sql` se actualiza para instalaciones nuevas y un guion aparte lleva la base instalada a lo mismo, en una sola
  transacción y con comprobación previa.
- **Tres franjas largas** (Canal Nacional, Gran Canal, Parque Lineal Vicente Guerrero): un árbol dentro queda sin calle
  aunque la vialidad esté junto. Es lo decidido.
- **Un punto en el borde** cuenta como dentro; si cae en dos polígonos gana la clave menor (no hay traslapes hoy).
- **GPS bajo el dosel** mide 23–30 m de error: un árbol cerca del borde puede caer del lado equivocado. El aviso «por
  revisar» es para eso.
- **Dos implementaciones** (SQL del SIA y servidor simulado de la versión de prueba) que deben dar lo mismo; una prueba
  las compara.
- No se mezcla con la versión que enciende las pantallas del correo (sólo aplicación, otra conversación).
