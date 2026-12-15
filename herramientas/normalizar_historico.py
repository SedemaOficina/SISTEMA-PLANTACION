"""Normaliza el histórico de plantaciones que manda un área y arma el archivo para la carga masiva.

Lee el archivo tal como llegó (no lo modifica) y aplica, en este orden, las reglas que decidió la Secretaría el
10-12-2026 (docs/CARGA-HISTORICOS.md):
  1. Textos sin espacios de más.
  2. Especies con su nombre del catálogo: los que tuvo antes pasan al actual (NOMBRES_ANTERIORES).
     Una especie que no está en el catálogo ni tiene regla queda EN ESPERA y no entra al archivo.
  3. Renglones idénticos en todo: queda uno.
  4. Mismo punto (seis decimales) con fechas distintas: es una reposición; queda sólo lo de la fecha más reciente.
  5. Mismo punto y misma fecha con varios árboles: el primero conserva la coordenada y los demás se acomodan en
     espiral a unos 20 cm entre sí (siempre igual para el mismo archivo).
  6. Coordenada con cuatro decimales o menos: entra, y se anota como aproximada.
Lo demás (punto dentro de la Ciudad, fecha, programa, institución) lo revisa la carga misma.

Salidas:
  - el archivo para la carga: hoja «Árboles» con los siete encabezados de la carga y «Renglón original», que la
    carga ignora y sirve para rastrear cada árbol hasta el archivo recibido;
  - la lista de cambios (Excel): resumen con los conteos de control y una hoja por cada tipo de cambio.

Uso:  python herramientas/normalizar_historico.py <recibido.xlsx> <archivo para la carga.xlsx> <lista de cambios.xlsx>
                                                  [--alta "Nombre científico" …]
  --alta: especies que se dieron de alta en el catálogo del SIA después del último libro y que, por eso, no están
          todavía en assets/catalogos/; con ella sus renglones entran al archivo en lugar de quedar en espera.
"""
import argparse, collections, datetime, json, math, os, subprocess, unicodedata, warnings
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill

warnings.filterwarnings('ignore', category=UserWarning, module='openpyxl')
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Nombres que tuvo antes una especie del catálogo → el que tiene hoy (mismo id de especie). Un nombre que no está en el
# catálogo se busca primero en las notas de discrepancia del libro: puede ser uno de éstos, y no una especie que falte (D363)
NOMBRES_ANTERIORES = {
    'Vachellia farnesiana': 'Acacia farnesiana',      # ESP-0074, cambió el 04-12-2026 a petición de la Secretaría
    'Citrus x aurantiifolia': 'Citrus x limon',       # ESP-0015, cambió el 04-12-2026: el limón del vivero es el real
    'Psidium cattleianum': 'Psidium cattleyanum',     # ESP-0059, la misma especie con la grafía anterior
}
ENCABEZADOS = ['Latitud', 'Longitud', 'Nombre científico', 'Fecha de plantación', 'Programa', 'Tipo de institución', 'Institución']
SEPARACION_M = 0.20          # distancia entre árboles del mismo punto
ANGULO_DORADO = math.pi * (3 - math.sqrt(5))
LETRA = 'Arial'


def norm(t):
    t = unicodedata.normalize('NFD', str(t if t is not None else '')).encode('ascii', 'ignore').decode()
    return ' '.join(t.lower().split())


def limpio(v):
    return ' '.join(v.split()) if isinstance(v, str) else v


def decimales(x):
    s = repr(float(x))
    return 0 if 'e' in s else len(s.split('.')[-1].rstrip('0'))


def catalogo():
    js = r"""
    const vm = require('vm'), fs = require('fs');
    const ctx = {}; ctx.window = ctx; vm.createContext(ctx);
    vm.runInContext(fs.readFileSync(process.argv[1], 'utf8'), ctx);
    process.stdout.write(JSON.stringify(ctx.SRP.CATALOGO_ESPECIES.especies));
    """
    salida = subprocess.run(['node', '-e', js, os.path.join(RAIZ, 'assets', 'catalogos', 'catalogo-especies.js')],
                            capture_output=True, check=True).stdout
    return {norm(e['nombre_cientifico']): e for e in json.loads(salida.decode('utf-8'))}


def espiral(lat, lng, k):
    """El k-ésimo árbol extra alrededor de (lat, lng): espiral de Vogel, a SEPARACION_M·√k del centro."""
    r, a = SEPARACION_M * math.sqrt(k), k * ANGULO_DORADO
    dlat = r * math.sin(a) / 111320.0
    dlng = r * math.cos(a) / (111320.0 * math.cos(math.radians(lat)))
    return round(lat + dlat, 6), round(lng + dlng, 6)


def normalizar(recibido, altas=()):
    especies = catalogo()
    for nombre in altas:
        especies[norm(nombre)] = {'nombre_cientifico': nombre, 'clave': 'alta en el SIA', 'nombre': ''}
    ws = load_workbook(recibido, read_only=True).worksheets[0]
    filas = list(ws.iter_rows(values_only=True))
    enc = [limpio(x) for x in filas[0]][:7]
    assert enc == ENCABEZADOS, 'Encabezados inesperados: %r' % enc
    renglones, cambios, fuera, espera, aproximadas = [], [], [], [], []
    for n, f in enumerate(filas[1:], 2):
        f = list(f[:7]) + [None] * (7 - len(f[:7]))
        if all(v is None or str(v).strip() == '' for v in f):
            continue
        r = {'n': n, 'lat': f[0], 'lng': f[1], 'especie': f[2], 'fecha': f[3], 'programa': f[4], 'tipo': f[5], 'inst': f[6]}
        # 1. Espacios
        for k in ('especie', 'programa', 'tipo', 'inst'):
            if isinstance(r[k], str) and limpio(r[k]) != r[k]:
                cambios.append((n, 'Espacios', k, repr(r[k]), limpio(r[k]), 'Espacios de más'))
                r[k] = limpio(r[k])
        if isinstance(r['fecha'], datetime.datetime):
            r['fecha'] = r['fecha'].date()
        # 2. Especie
        if r['especie'] in NOMBRES_ANTERIORES:
            nuevo = NOMBRES_ANTERIORES[r['especie']]
            e = especies[norm(nuevo)]
            cambios.append((n, 'Especie', 'Nombre científico', r['especie'], nuevo,
                            'Nombre anterior de %s (%s)' % (e['clave'], e['nombre'])))
            r['especie'] = nuevo
        e = especies.get(norm(r['especie']))
        if not e:
            espera.append((n, r['especie'], r['fecha'], r['programa'], r['inst'], 'No está en el catálogo: falta confirmarla y darla de alta'))
            continue
        r['especie'] = e['nombre_cientifico']
        renglones.append(r)

    # 3. Idénticos: queda el primero
    vistos, unicos = {}, []
    for r in renglones:
        k = (r['lat'], r['lng'], r['especie'], r['fecha'], r['programa'], r['tipo'], r['inst'])
        if k in vistos:
            fuera.append((r['n'], 'Idéntico al renglón %d' % vistos[k], r))
        else:
            vistos[k] = r['n']
            unicos.append(r)

    # 4. Mismo punto, fechas distintas: queda lo más reciente
    por_punto = collections.defaultdict(list)
    for r in unicos:
        por_punto[(round(r['lat'], 6), round(r['lng'], 6))].append(r)
    quedan = []
    for r in unicos:
        grupo = por_punto[(round(r['lat'], 6), round(r['lng'], 6))]
        ultima = max(g['fecha'] for g in grupo)
        if r['fecha'] < ultima:
            nuevo = [g['n'] for g in grupo if g['fecha'] == ultima]
            fuera.append((r['n'], 'Reposición: en el mismo punto se plantó después (renglón %s, %s)'
                          % (', '.join(map(str, nuevo)), ultima.strftime('%d-%m-%Y')), r))
        else:
            quedan.append(r)

    # 5. Mismo punto y misma fecha: espiral alrededor del primero
    por_punto = collections.defaultdict(list)
    for r in quedan:
        por_punto[(round(r['lat'], 6), round(r['lng'], 6))].append(r)
    for grupo in por_punto.values():
        for k, r in enumerate(grupo[1:], 1):
            antes = (r['lat'], r['lng'])
            r['lat'], r['lng'] = espiral(grupo[0]['lat'], grupo[0]['lng'], k)
            cambios.append((r['n'], 'Separado', 'Latitud y longitud', '%.6f, %.6f' % antes, '%.6f, %.6f' % (r['lat'], r['lng']),
                            'Mismo punto y fecha que el renglón %d: a %.2f m de él' % (grupo[0]['n'], SEPARACION_M * math.sqrt(k))))
    puntos = collections.Counter((round(r['lat'], 6), round(r['lng'], 6), r['especie'], r['fecha']) for r in quedan)
    assert max(puntos.values()) == 1, 'Quedaron renglones repetidos tras separar'

    # 6. Coordenadas aproximadas
    for r in quedan:
        d = min(decimales(r['lat']), decimales(r['lng']))
        if d <= 4:
            aproximadas.append((r['n'], r['lat'], r['lng'], d, '≈ %d m' % (110 if d <= 3 else 11), r['inst']))
    return {'recibidos': len(renglones) + len(espera), 'quedan': quedan, 'cambios': cambios, 'fuera': fuera,
            'espera': espera, 'aproximadas': aproximadas}


def hoja(wb, nombre, encabezados, filas, anchos):
    h = wb.create_sheet(nombre)
    h.append(encabezados)
    for c in h[1]:
        c.font = Font(name=LETRA, bold=True, color='FFFFFF')
        c.fill = PatternFill('solid', start_color='1F5C3A', end_color='1F5C3A')
        c.alignment = Alignment(wrap_text=True, vertical='center')
    for f in filas:
        h.append(list(f))
    for i, a in enumerate(anchos):
        h.column_dimensions[chr(65 + i)].width = a
    for fila in h.iter_rows(min_row=2):
        for c in fila:
            c.font = Font(name=LETRA)
            if isinstance(c.value, datetime.date):
                c.number_format = 'dd/mm/yyyy'
    h.freeze_panes = 'A2'
    if filas:
        h.auto_filter.ref = h.dimensions
    return h


def escribir(res, recibido, destino, lista):
    # El archivo para la carga: «Árboles» primero, como lo lee la carga masiva
    wb = Workbook(); h = wb.active; h.title = 'Árboles'
    h.append(ENCABEZADOS + ['Renglón original'])
    for r in res['quedan']:
        h.append([r['lat'], r['lng'], r['especie'], r['fecha'], r['programa'], r['tipo'], r['inst'], r['n']])
    for fila in h.iter_rows(min_row=2):
        fila[0].number_format = fila[1].number_format = '0.000000'
        fila[3].number_format = 'dd/mm/yyyy'
    for c, a in zip('ABCDEFGH', (12, 12, 32, 16, 22, 22, 40, 12)):
        h.column_dimensions[c].width = a
    os.makedirs(os.path.dirname(os.path.abspath(destino)), exist_ok=True)
    wb.save(destino)

    # La lista de cambios
    q = res['quedan']
    por_inst = collections.Counter(r['inst'] for r in q)
    motivos = collections.Counter(m.split(':')[0] for n, m, r in res['fuera'])
    resumen = [
        ('Archivo recibido', os.path.basename(recibido)),
        ('Renglones recibidos', res['recibidos']),
        ('Quedan para la carga', len(q)),
    ] + [('   ' + k, v) for k, v in sorted(por_inst.items())] + [
        ('Fuera', len(res['fuera'])),
    ] + [('   ' + k, v) for k, v in sorted(motivos.items())] + [
        ('En espera (especie sin confirmar)', len(res['espera'])),
        ('Cambios hechos', len(res['cambios'])),
    ] + [('   ' + k, v) for k, v in sorted(collections.Counter(c[1] for c in res['cambios']).items())] + [
        ('Coordenadas aproximadas (4 decimales o menos)', len(res['aproximadas'])),
        ('Fechas', '%s a %s' % (min(r['fecha'] for r in q).strftime('%d-%m-%Y'), max(r['fecha'] for r in q).strftime('%d-%m-%Y'))),
        ('Normalizado', datetime.date.today().strftime('%d-%m-%Y')),
    ]
    assert res['recibidos'] == len(q) + len(res['fuera']) + len(res['espera']), 'Las cuentas no cuadran'
    wb = Workbook(); wb.remove(wb.active)
    hoja(wb, 'Resumen', ['Concepto', 'Valor'], resumen, (46, 50))
    hoja(wb, 'Cambios', ['Renglón original', 'Tipo', 'Columna', 'Antes', 'Después', 'Motivo'], res['cambios'], (10, 12, 20, 28, 28, 60))
    hoja(wb, 'Fuera', ['Renglón original', 'Motivo', 'Latitud', 'Longitud', 'Nombre científico', 'Fecha', 'Programa', 'Institución'],
         [(n, m, r['lat'], r['lng'], r['especie'], r['fecha'], r['programa'], r['inst']) for n, m, r in res['fuera']], (10, 60, 12, 12, 28, 12, 20, 36))
    hoja(wb, 'En espera', ['Renglón original', 'Nombre científico', 'Fecha', 'Programa', 'Institución', 'Motivo'], res['espera'], (10, 26, 12, 22, 36, 50))
    hoja(wb, 'Coordenada aproximada', ['Renglón original', 'Latitud', 'Longitud', 'Decimales', 'Precisión', 'Institución'], res['aproximadas'], (10, 12, 12, 10, 10, 36))
    os.makedirs(os.path.dirname(os.path.abspath(lista)), exist_ok=True)
    wb.save(lista)
    return resumen


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('recibido'); ap.add_argument('destino'); ap.add_argument('lista')
    ap.add_argument('--alta', action='append', default=[])
    a = ap.parse_args()
    res = normalizar(a.recibido, a.alta)
    for k, v in escribir(res, a.recibido, a.destino, a.lista):
        print('%-48s %s' % (k, v))
