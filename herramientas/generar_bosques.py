# GENERA LOS DATOS DE LOS BOSQUES URBANOS: los 13 polígonos del Decreto (Áreas de Valor Ambiental, grupo «Bosque Urbano»).
#
# Los bosques viven en el esquema del SRP (srp.bosques), no en territorio: son el catálogo propio del SRP, decisión de
# Liber del 19-12-2026 (D371). El guion que crea la tabla es servidor/db/srp/11-srp-bosques.sql; éste escribe sólo los
# datos, servidor/db/srp/12-srp-bosques-datos.sql, y la copia ligera para la versión de prueba,
# assets/capas/capa-bosques.js.
#
# Fuente: bosques_urbanos_shp.zip (originales/, que no viaja con el repositorio), recibido de Liber el 19-12-2026.
#   sha256 1a1e8f2c4f9c5f2a8f9eea13395fc734ee9b41da1c73b769e3c9736eb9d10342
# Trae 13 áreas en WGS84 (EPSG:4326), válidas y sin traslapes; campos id, nombre, grupo y fuente («Decreto»).
#
# Uso:  python -I herramientas/generar_bosques.py [ruta del bosques_urbanos_shp.zip]
# Valida la entrega antes de escribir (13 áreas, claves únicas, geometrías válidas y sin traslapes, todo dentro de la
# CDMX, sumas de control) y, si algo no cuadra, se detiene y no escribe nada.
import hashlib, json, os, shutil, sys, tempfile, zipfile
import shapefile
from shapely.geometry import shape, MultiPolygon
from shapely import wkt as _wkt

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.join(AQUI, '..')
FUENTE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, '..', 'originales', 'bosques_urbanos_shp.zip')
SUMA = '1a1e8f2c4f9c5f2a8f9eea13395fc734ee9b41da1c73b769e3c9736eb9d10342'
VERSION_CAPA = '2026-12-19'
DECIMALES = 6                      # ~11 cm, por debajo de la exactitud de cualquier capa de límites
CAJA_CDMX = (-99.37, 19.04, -98.94, 19.60)

# Identificador estable y clave de cada bosque, por el id del archivo. La clave es [A-Z0-9_]{2,30}.
CLAVES = {
    '1': ('bq-alameda-del-sur', 'ALAMEDA_DEL_SUR'),
    '2': ('bq-chapultepec', 'CHAPULTEPEC'),
    '3': ('bq-nativitas', 'NATIVITAS'),
    '4': ('bq-san-luis-tlaxialtemalco', 'SAN_LUIS_TLAXIALTEMALCO'),
    '5': ('bq-canal-nacional', 'CANAL_NACIONAL'),
    '6': ('bq-cerro-de-zacatepetl', 'CERRO_ZACATEPETL'),
    '7': ('bq-gran-canal', 'GRAN_CANAL'),
    '8': ('bq-jardin-lopez-velarde', 'JARDIN_LOPEZ_VELARDE'),
    '9': ('bq-loreto-y-pena-pobre', 'LORETO_Y_PENA_POBRE'),
    '10': ('bq-cuitlahuac', 'CUITLAHUAC'),
    '11': ('bq-parque-lineal-vicente-guerrero', 'PARQUE_LINEAL_V_GUERRERO'),
    '12': ('bq-san-juan-de-aragon', 'SAN_JUAN_DE_ARAGON'),
    '13': ('bq-tepepolco', 'TEPEPOLCO'),
}
HECTAREAS_TOTAL = 1311.7           # suma de control: 866.8 + 159.8 + 126.5 + … redondeada a una décima


def parar(msg):
    print('SE DETIENE, no se escribió nada:', msg)
    sys.exit(1)


def leer():
    with open(FUENTE, 'rb') as f:
        if hashlib.sha256(f.read()).hexdigest() != SUMA:
            parar('el archivo no es el que se recibió el 19-12-2026 (otra suma de verificación)')
    tmp = tempfile.mkdtemp(prefix='bosques_')
    try:
        with zipfile.ZipFile(FUENTE) as z:
            z.extractall(tmp)
        sf = shapefile.Reader(os.path.join(tmp, 'bosques_urbanos.shp'), encoding='utf-8')
        campos = [c[0] for c in sf.fields[1:]]
        filas = []
        for sr in sf.iterShapeRecords():
            a = dict(zip(campos, sr.record))
            g = shape(sr.shape.__geo_interface__)
            filas.append((a, g if isinstance(g, MultiPolygon) else MultiPolygon([g])))
        sf.close()
        return filas
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def redondear(g):
    return _wkt.loads(_wkt.dumps(g, rounding_precision=DECIMALES))


def main():
    filas = leer()
    if len(filas) != 13:
        parar('se esperaban 13 áreas y hay %d' % len(filas))
    ids = [a['id'] for a, _ in filas]
    if sorted(ids, key=int) != [str(i) for i in range(1, 14)] or set(ids) != set(CLAVES):
        parar('los id del archivo no son 1…13')
    import pyproj, shapely.ops as so
    tr = pyproj.Transformer.from_crs('EPSG:4326', 'EPSG:32614', always_xy=True)
    salida, capa, ha = [], [], 0.0
    for a, g in sorted(filas, key=lambda x: int(x[0]['id'])):
        g = redondear(g)
        if not g.is_valid:
            parar('geometría no válida: %s' % a['nombre'])
        x0, y0, x1, y1 = g.bounds
        if not (CAJA_CDMX[0] < x0 and x1 < CAJA_CDMX[2] and CAJA_CDMX[1] < y0 and y1 < CAJA_CDMX[3]):
            parar('fuera de la Ciudad de México: %s' % a['nombre'])
        ha += so.transform(tr.transform, g).area / 1e4
        pid, clave = CLAVES[a['id']]
        salida.append((pid, clave, a['nombre'], a['grupo'].replace('\ufffd', '–'), a['fuente'], g))
    for i in range(len(salida)):
        for j in range(i + 1, len(salida)):
            if salida[i][5].intersection(salida[j][5]).area > 1e-10:
                parar('se traslapan %s y %s' % (salida[i][2], salida[j][2]))
    if abs(ha - HECTAREAS_TOTAL) > 0.2:
        parar('la suma de hectáreas es %.1f y se esperaban %.1f' % (ha, HECTAREAS_TOTAL))

    def q(s):
        return "'" + s.replace("'", "''") + "'"
    sql = ['-- LOS DATOS DE LOS BOSQUES URBANOS: los 13 polígonos del Decreto (Áreas de Valor Ambiental, grupo «Bosque Urbano»).',
           '-- Lo genera herramientas/generar_bosques.py; no se edita a mano. Va después de 11-srp-bosques.sql (las tablas), dentro de instalar.sql.',
           '-- Fuente: bosques_urbanos_shp.zip, recibido el 19-12-2026 (sha256 %s).' % SUMA,
           '-- Versión de la capa: %s. Son %d áreas y %.1f hectáreas.' % (VERSION_CAPA, len(salida), ha), '',
           'INSERT INTO srp.bosques (id, clave, nombre, grupo, fuente, activo, geom) VALUES']
    for k, (pid, clave, nombre, grupo, fuente, g) in enumerate(salida):
        sql.append('  (%s, %s, %s, %s, %s, true,\n   ST_SetSRID(ST_GeomFromText(%s), 4326))%s' % (
            q(pid), q(clave), q(nombre), q(grupo), q(fuente), q(g.wkt), ',' if k < len(salida) - 1 else ';'))
    # La versión cargada de la capa, como la de las colonias prioritarias (srp.capas)
    sql += ['', "INSERT INTO srp.capas (nombre, version, fecha_corte, origen, elementos)",
            "VALUES ('bosques', %s, %s, %s, %d);" % (q(VERSION_CAPA), q('2026-12-19'),
                                                      q('Decreto de Áreas de Valor Ambiental, grupo Bosque Urbano (bosques_urbanos_shp.zip)'), len(salida))]
    destino = os.path.join(RAIZ, 'servidor', 'db', 'srp', '12-srp-bosques-datos.sql')
    with open(destino, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(sql) + '\n')
    print('escrito', os.path.normpath(destino), '·', len(salida), 'bosques ·', round(ha, 1), 'ha')

    # La copia ligera para la aplicación (la versión de prueba deriva el bosque con ella y las pantallas toman de ella el nombre),
    # con las mismas coordenadas que el SQL: las dos implementaciones deben dar lo mismo
    from shapely.geometry import mapping
    def listas(o):
        return [listas(x) for x in o] if isinstance(o, (list, tuple)) else o
    capa = {'meta': {'origen': 'Decreto de Áreas de Valor Ambiental, grupo Bosque Urbano: 13 bosques urbanos de la Ciudad de México (bosques_urbanos_shp.zip, recibido el 19-12-2026)',
                     'version': VERSION_CAPA, 'fecha_corte': '2026-12-19', 'crs': 'EPSG:4326 (longitud, latitud)', 'features': len(salida),
                     'generado_por': 'generar_bosques.py a partir de originales/bosques_urbanos_shp.zip'},
            'geojson': {'type': 'FeatureCollection', 'features': [
                {'type': 'Feature', 'properties': {'id': pid, 'clave': clave, 'nombre': nombre},
                 'geometry': {'type': 'MultiPolygon', 'coordinates': listas(mapping(g)['coordinates'])}} for pid, clave, nombre, _gr, _fu, g in salida]}}
    js = ('/* CAPA BOSQUES — GENERADA, NO EDITAR A MANO.\n   Sale de originales/bosques_urbanos_shp.zip con herramientas/generar_bosques.py: los 13 bosques urbanos del Decreto, con las\n'
          '   mismas coordenadas (6 decimales) que el servidor (servidor/db/srp/12-srp-bosques-datos.sql). Para cambiarla, cambiar el original y volver a generar. */\n'
          'window.SRP = window.SRP || {}; SRP.CAPAS = SRP.CAPAS || {};\n'
          'SRP.CAPAS.bosques = ' + json.dumps(capa, ensure_ascii=False, separators=(',', ':')) + ';\n')
    dest_js = os.path.join(RAIZ, 'assets', 'capas', 'capa-bosques.js')
    with open(dest_js, 'w', encoding='utf-8', newline='\n') as f:
        f.write(js)
    print('escrito', os.path.normpath(dest_js), '·', len(js) // 1024, 'KB')


if __name__ == '__main__':
    main()
