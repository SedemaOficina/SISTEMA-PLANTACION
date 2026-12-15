"""Arma la plantilla en Excel que se manda a las áreas para reunir el histórico de plantaciones.

Es el insumo de la carga masiva (Configuración › Carga masiva, js/carga.js): las siete columnas que la carga
exige llevan el mismo encabezado que su plantilla, así que el archivo, ya revisado, se puede subir tal cual.
Además trae lo que ayuda a revisarlo antes de cargar:
  - «Nombre común»: como conoce el área a la especie; sirve para comprobar el nombre científico.
  - «Árboles en este punto»: por si el área sólo tiene una coordenada para varios árboles (la carga toma
    como repetidos dos renglones con el mismo punto, especie y fecha).
  - «Observaciones».
  - Dos columnas que se llenan solas: el nombre común que tiene en el catálogo la especie elegida y una
    revisión del renglón con lo que le falta, con las mismas reglas de la carga.
  - La hoja «Datos del envío»: quién manda, de dónde salen los datos y en qué formato vienen las coordenadas.
Las listas (especies, programas, instituciones) salen de los catálogos del proyecto. En el SIA la
Administración puede haber agregado instituciones después del arranque: la carga vuelve a revisar todo
contra los catálogos vivos, así que una institución que no esté aquí sólo sale marcada para revisarla.

Uso:  python herramientas/plantilla_historicos.py [salida.xlsx]
      (por omisión, servidor/local/historicos/Plantilla_historico_plantaciones_SRP.xlsx, fuera de git)
"""
import datetime, json, os, re, subprocess, sys, unicodedata
from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDA = os.path.join(RAIZ, 'servidor', 'local', 'historicos', 'Plantilla_historico_plantaciones_SRP.xlsx')

# Lo que la carga masiva exige, leído del código para que la plantilla no se quede atrás
def leer(ruta):
    with open(os.path.join(RAIZ, ruta), encoding='utf-8') as f:
        return f.read()

CONFIG, CARGA, REFS = leer('js/config.js'), leer('js/carga.js'), leer('js/referencias.js')
FECHA_MINIMA = datetime.date.fromisoformat(re.search(r"FECHA_MINIMA:\s*'(\d{4}-\d{2}-\d{2})'", CONFIG).group(1))
PROGRAMA_SOLICITUD = re.search(r"PROGRAMA_SOLICITUD:\s*'([^']+)'", CONFIG).group(1)
MAX_RENGLONES = int(re.search(r'MAX_RENGLONES:\s*(\d+)', CARGA).group(1))
TITULOS = dict(re.findall(r"clave: '(\w+)', titulo: '([^']+)'", CARGA))
TIPOS = re.findall(r"'([^']+)'", re.search(r'TIPOS_INSTITUCION:\s*\[([^\]]+)\]', REFS).group(1))
assert set(TITULOS) == {'lat', 'lng', 'cientifico', 'fecha', 'programa', 'tipo', 'institucion'}, TITULOS

# Los catálogos son JavaScript: node los evalúa y los devuelve en JSON
NODE = r"""
const vm = require('vm'), fs = require('fs');
const ctx = {}; ctx.window = ctx; vm.createContext(ctx);
for (const f of process.argv.slice(1)) vm.runInContext(fs.readFileSync(f, 'utf8'), ctx, { filename: f });
process.stdout.write(JSON.stringify({ especies: ctx.SRP.CATALOGO_ESPECIES, arranque: ctx.SRP.CATALOGOS_ARRANQUE }));
"""
salida_node = subprocess.run(['node', '-e', NODE, os.path.join(RAIZ, 'assets', 'catalogos', 'catalogo-especies.js'),
                              os.path.join(RAIZ, 'assets', 'catalogos', 'catalogos-arranque.js')],
                             capture_output=True, check=True).stdout
CATALOGOS = json.loads(salida_node.decode('utf-8'))

def orden(t):
    return unicodedata.normalize('NFD', str(t)).encode('ascii', 'ignore').decode().casefold()

ESPECIES = sorted(CATALOGOS['especies']['especies'], key=lambda e: orden(e['nombre_cientifico']))
VERSION_ESPECIES = CATALOGOS['especies']['meta']['version']
PROGRAMAS = sorted([p for p in CATALOGOS['arranque']['programas'] if p['id'] != PROGRAMA_SOLICITUD], key=lambda p: orden(p['nombre']))
INSTITUCIONES = sorted(CATALOGOS['arranque']['instituciones'],
                       key=lambda o: (TIPOS.index(o['tipo_organizacion']), orden(o['nombre'])))

def uso_programa(p):
    tipos = [t for t in TIPOS if t in (p.get('tipos_organizacion') or [])]
    return ' · '.join(['SEDEMA'] + tipos) if tipos else 'Sólo SEDEMA'

# ---------- Estilo ----------
LETRA = 'Arial'
VERDE, VERDE_CLARO, GRIS, AMARILLO = '1F5C3A', 'D9EAD3', 'D9D9D9', 'FFF2CC'
BORDE = Border(*(Side(style='thin', color='BFBFBF'),) * 4)

def relleno(color):
    return PatternFill('solid', start_color=color, end_color=color)

def encabezado(celda, color=VERDE, blanco=True):
    celda.font = Font(name=LETRA, bold=True, color='FFFFFF' if blanco else '000000')
    celda.fill = relleno(color)
    celda.alignment = Alignment(wrap_text=True, vertical='center')
    celda.border = BORDE

def tabla(hoja, columnas, filas, inicio=1):
    """columnas: [(título, ancho)]; escribe encabezados y filas con letra y bordes."""
    for i, (titulo, ancho) in enumerate(columnas, 1):
        encabezado(hoja.cell(inicio, i, titulo))
        hoja.column_dimensions[hoja.cell(inicio, i).column_letter].width = ancho
    for r, fila in enumerate(filas, inicio + 1):
        for c, valor in enumerate(fila, 1):
            celda = hoja.cell(r, c, valor)
            celda.font = Font(name=LETRA)
            celda.alignment = Alignment(wrap_text=True, vertical='top')
            celda.border = BORDE
    return inicio + len(filas)

wb = Workbook()
wb._named_styles['Normal'].font = Font(name=LETRA, size=10)

# ---------- Hojas de listas (van primero en el código porque las demás las nombran) ----------
ULT_ESP = len(ESPECIES) + 1
ULT_PROG = len(PROGRAMAS) + 1
ULT_INST = len(INSTITUCIONES) + 1
RANGO_ESP = "'Especies'!$A$2:$A$%d" % ULT_ESP
RANGO_COMUN = "'Especies'!$B$2:$B$%d" % ULT_ESP
RANGO_PROG = "'Programas'!$A$2:$A$%d" % ULT_PROG
RANGO_TIPO = "'Instituciones'!$A$2:$A$%d" % ULT_INST
RANGO_INST = "'Instituciones'!$B$2:$B$%d" % ULT_INST

# ---------- Árboles ----------
ULT = MAX_RENGLONES + 1
# (clave, título, ancho, tipo: obligatorio | opcional | auto, nota del encabezado)
COLUMNAS = [
    ('lat', TITULOS['lat'], 13, 'obligatorio', 'Grados decimales, con punto. En la Ciudad va de 19.0 a 19.6.'),
    ('lng', TITULOS['lng'], 13, 'obligatorio', 'Grados decimales, con punto y signo menos. En la Ciudad va de -99.4 a -98.9.'),
    ('cientifico', TITULOS['cientifico'], 30, 'obligatorio', 'Elíjalo de la lista (hoja «Especies»), sin autor. Si la especie no está, escríbala como la tenga.'),
    ('comun', 'Nombre común', 22, 'opcional', 'Como conocen la especie en el área. Sirve para comprobar el nombre científico.'),
    ('fecha', TITULOS['fecha'], 14, 'obligatorio', 'Día/mes/año, desde el %s hasta hoy.' % FECHA_MINIMA.strftime('%d/%m/%Y')),
    ('programa', TITULOS['programa'], 22, 'obligatorio', 'Elíjalo de la lista (hoja «Programas»).'),
    ('tipo', TITULOS['tipo'], 20, 'obligatorio', ', '.join(TIPOS[:-1]) + ' u ' + TIPOS[-1] + '.'),
    ('institucion', TITULOS['institucion'], 36, 'obligatorio', 'Quién plantó. Elíjala de la lista (hoja «Instituciones»); en alcaldías, sólo el nombre.'),
    ('cantidad', 'Árboles en este punto', 11, 'opcional', 'Vacío si el renglón es un solo árbol. Sólo si tienen una coordenada para varios árboles de la misma especie y fecha, escriba cuántos.'),
    ('obs', 'Observaciones', 34, 'opcional', 'Lo que ayude a revisar: coordenada o fecha aproximada, sitio, folio interno…'),
    ('comun_cat', 'Nombre común en el catálogo', 24, 'auto', 'Se llena solo: el nombre común que tiene en el catálogo la especie elegida. Compárelo con el suyo.'),
    ('revision', 'Revisión', 70, 'auto', 'Se llena sola: dice qué le falta al renglón. Listo cuando dice «Completo».'),
    ('calculo', 'Cálculo interno', 10, 'auto', 'No tocar.'),
]
L = {clave: chr(ord('A') + i) for i, (clave, *_resto) in enumerate(COLUMNAS)}

arb = wb.active
arb.title = 'Árboles'
for i, (clave, titulo, ancho, tipo, nota) in enumerate(COLUMNAS, 1):
    celda = arb.cell(1, i, titulo)
    if tipo == 'obligatorio':
        encabezado(celda)
    elif tipo == 'opcional':
        encabezado(celda, VERDE_CLARO, blanco=False)
    else:
        encabezado(celda, GRIS, blanco=False)
    celda.comment = Comment(nota, 'SRP', width=260, height=90)
    arb.column_dimensions[L[clave]].width = ancho
arb.row_dimensions[1].height = 32
arb.freeze_panes = 'A2'
arb.auto_filter.ref = 'A1:%s1' % L['revision']
arb.column_dimensions[L['calculo']].hidden = True

f0 = 'DATE(%d,%d,%d)' % (FECHA_MINIMA.year, FECHA_MINIMA.month, FECHA_MINIMA.day)
for r in range(2, ULT + 1):
    c = {k: '%s%d' % (L[k], r) for k in L}
    rango = lambda k: '$%s$2:$%s$%d' % (L[k], L[k], ULT)
    coord = ('IF(OR({lat}="",{lng}=""),"Falta latitud o longitud. ",'
             'IF(OR(NOT(ISNUMBER({lat})),NOT(ISNUMBER({lng}))),"Latitud o longitud no es número (use punto decimal). ",'
             'IF(OR({lat}<19,{lat}>19.6,ABS({lng})<98.9,ABS({lng})>99.4),"El punto queda fuera de la Ciudad. ","")))')
    especie = ('IF(AND(TRIM({cientifico})="",TRIM({comun})=""),"Falta la especie. ",'
               'IF(TRIM({cientifico})="","Sin nombre científico: lo revisaremos con el común. ",'
               'IF(COUNTIF(%s,TRIM({cientifico}))=0,"La especie no está en la lista: la revisaremos. ","")))' % RANGO_ESP)
    fecha = ('IF({fecha}="","Falta la fecha. ",IF(NOT(ISNUMBER({fecha})),"Fecha no reconocida (use día/mes/año). ",'
             'IF({fecha}<%s,"Fecha anterior al %s, inicio del programa. ",IF({fecha}>TODAY(),"Fecha posterior a hoy. ",""))))'
             % (f0, FECHA_MINIMA.strftime('%d/%m/%Y')))
    programa = ('IF(TRIM({programa})="","Falta el programa. ",'
                'IF(COUNTIF(%s,TRIM({programa}))=0,"El programa no está en la lista. ",""))' % RANGO_PROG)
    tipo = ('IF(TRIM({tipo})="","Falta el tipo de institución. ",'
            'IF(COUNTIF(%s,TRIM({tipo}))=0,"El tipo de institución no está en la lista. ",""))' % RANGO_TIPO)
    inst = ('IF(TRIM({institucion})="","Falta la institución. ",'
            'IF(COUNTIFS(%s,TRIM({tipo}),%s,TRIM({institucion}))=0,"La institución no está en la lista de ese tipo: la revisaremos. ",""))'
            % (RANGO_TIPO, RANGO_INST))
    cantidad = ('IF({cantidad}="","",IF(NOT(ISNUMBER({cantidad})),"«Árboles en este punto» debe ser un número. ",'
                'IF(OR({cantidad}<1,{cantidad}<>INT({cantidad})),"«Árboles en este punto» debe ser un entero de 1 en adelante. ","")))')
    repetido = ('IF(AND(ISNUMBER({lat}),ISNUMBER({lng}),TRIM({cientifico})<>"",ISNUMBER({fecha})),'
                'IF(COUNTIFS(%s,{lat},%s,{lng},%s,{cientifico},%s,{fecha})>1,'
                '"Mismo punto, especie y fecha que otro renglón: si son varios árboles, deje uno y anote cuántos en «Árboles en este punto». ",""),"")'
                % (rango('lat'), rango('lng'), rango('cientifico'), rango('fecha')))
    partes = [coord, especie, fecha, programa, tipo, inst, cantidad, repetido]
    arb[c['calculo']] = '=' + '&'.join(p.format(**c) for p in partes)
    arb[c['revision']] = '=IF(COUNTA({lat}:{obs})=0,"",IF({calculo}="","Completo",TRIM({calculo})))'.format(**c)
    arb[c['comun_cat']] = ('=IF(TRIM({cientifico})="","",IFERROR(INDEX(%s,MATCH(TRIM({cientifico}),%s,0)),"No está en la lista"))'
                           % (RANGO_COMUN, RANGO_ESP)).format(**c)
    arb[c['lat']].number_format = arb[c['lng']].number_format = '0.000000'
    arb[c['fecha']].number_format = 'dd/mm/yyyy'
    for k in ('lat', 'lng', 'cientifico', 'comun', 'fecha', 'programa', 'tipo', 'institucion', 'cantidad', 'obs'):
        arb[c[k]].font = Font(name=LETRA)          # lo que se escriba o pegue sale en la letra del libro
    for k in ('comun_cat', 'revision', 'calculo'):
        arb[c[k]].font = Font(name=LETRA, color='595959')

# Avisos al escribir: dejan seguir (estilo «advertencia»), porque lo que no está en las listas se revisa después
def validacion(rango, aviso, **kw):
    dv = DataValidation(allow_blank=True, showErrorMessage=True, errorStyle='warning',
                        errorTitle='Revise el dato', error=aviso + ' Puede dejarlo así: lo revisaremos.', **kw)
    dv.add(rango)
    arb.add_data_validation(dv)

col = lambda k: '%s2:%s%d' % (L[k], L[k], ULT)
validacion(col('lat'), 'La latitud en la Ciudad va de 19.0 a 19.6, en grados decimales.', type='decimal', operator='between', formula1='19', formula2='19.6')
validacion(col('lng'), 'La longitud en la Ciudad va de -99.4 a -98.9, en grados decimales.', type='decimal', operator='between', formula1='-99.4', formula2='-98.9')
validacion(col('cientifico'), 'La especie no está en la lista de la hoja «Especies».', type='list', formula1=RANGO_ESP)
validacion(col('fecha'), 'La fecha va del %s a hoy.' % FECHA_MINIMA.strftime('%d/%m/%Y'), type='date', operator='between', formula1=f0, formula2='TODAY()')
validacion(col('programa'), 'El programa no está en la lista de la hoja «Programas».', type='list', formula1=RANGO_PROG)
validacion(col('tipo'), 'El tipo de institución no está en la lista.', type='list', formula1='"%s"' % ','.join(TIPOS))
validacion(col('institucion'), 'La institución no está en la lista de la hoja «Instituciones».', type='list', formula1=RANGO_INST)
validacion(col('cantidad'), 'Escriba un número entero de 1 en adelante.', type='whole', operator='greaterThanOrEqual', formula1='1')

rev = col('revision')
primera = '%s2' % L['revision']
arb.conditional_formatting.add(rev, FormulaRule(formula=['%s="Completo"' % primera], fill=relleno('E2EFDA'), font=Font(name=LETRA, color='375623')))
arb.conditional_formatting.add(rev, FormulaRule(formula=['AND(%s<>"",%s<>"Completo")' % (primera, primera)], fill=relleno(AMARILLO), font=Font(name=LETRA, color='7F6000')))
arb.conditional_formatting.add(col('comun_cat'), FormulaRule(formula=['%s2="No está en la lista"' % L['comun_cat']], fill=relleno(AMARILLO)))

# ---------- Especies, Programas, Instituciones ----------
esp = wb.create_sheet('Especies')
tabla(esp, [('Nombre científico', 32), ('Nombre común', 24), ('Otros nombres comunes', 48), ('Clave', 11), ('Paleta vegetal', 9)],
      [[e['nombre_cientifico'], e['nombre'], e.get('otros_nombres_comunes') or '', e['clave'], e.get('paleta_vegetal') or ''] for e in ESPECIES])
esp.freeze_panes = 'A2'
esp.auto_filter.ref = 'A1:E%d' % ULT_ESP

prog = wb.create_sheet('Programas')
tabla(prog, [('Programa', 28), ('Quién puede usarlo', 60)], [[p['nombre'], uso_programa(p)] for p in PROGRAMAS])

inst = wb.create_sheet('Instituciones')
tabla(inst, [('Tipo de institución', 22), ('Institución', 62)], [[o['tipo_organizacion'], o['nombre']] for o in INSTITUCIONES])
inst.freeze_panes = 'A2'
inst.auto_filter.ref = 'A1:B%d' % ULT_INST

# ---------- Datos del envío ----------
env = wb.create_sheet('Datos del envío', 1)
env.column_dimensions['A'].width = 40
env.column_dimensions['B'].width = 50
env.column_dimensions['C'].width = 46
env['A1'] = 'Datos del envío'
env['A1'].font = Font(name=LETRA, bold=True, size=14, color=VERDE)
env['A2'] = 'Llene la columna amarilla. Nos ayuda a revisar el archivo y a dejar constancia de dónde salen los datos.'
env['A2'].font = Font(name=LETRA, italic=True, color='595959')
FORMATOS = ['Grados decimales (19.432608, -99.133209)', 'UTM zona 14 Norte (metros)', 'Grados, minutos y segundos', 'Otro o no sé']
POR_ARBOL = ['Sí: una coordenada por árbol', 'No: una coordenada por sitio o jornada', 'Algunos sí y otros no']
preguntas = [
    ('Área o institución que envía', ''),
    ('Persona que llenó el archivo', ''),
    ('Correo o teléfono', ''),
    ('Fecha de envío', 'Día/mes/año.'),
    ('¿De dónde salen los datos?', 'Por ejemplo: bitácoras de campo, una base de datos, reportes de jornada, un mapa.'),
    ('Periodo que cubren (de … a …)', 'Por ejemplo: de marzo de 2025 a noviembre de 2026.'),
    ('Formato de las coordenadas', 'Elija de la lista. Si no son grados decimales, no las convierta: las convertimos nosotros.'),
    ('¿Cada árbol tiene su propia coordenada?', 'Elija de la lista.'),
    ('Comentarios', ''),
]
encabezado(env.cell(4, 1, 'Dato'))
encabezado(env.cell(4, 2, 'Respuesta'))
encabezado(env.cell(4, 3, 'Ayuda'), GRIS, blanco=False)
for i, (pregunta, ayuda) in enumerate(preguntas, 5):
    a, b = env.cell(i, 1, pregunta), env.cell(i, 2)
    a.font = Font(name=LETRA, bold=True)
    a.alignment = Alignment(wrap_text=True, vertical='top')
    b.fill = relleno(AMARILLO)
    a.border = b.border = BORDE
    b.alignment = Alignment(wrap_text=True, vertical='top')
    h = env.cell(i, 3, ayuda)
    h.font = Font(name=LETRA, italic=True, color='595959')
    h.alignment = Alignment(wrap_text=True, vertical='top')
    h.border = BORDE
    env.row_dimensions[i].height = 30
fila_formato = 5 + [p for p, _ in preguntas].index('Formato de las coordenadas')
fila_arbol = 5 + [p for p, _ in preguntas].index('¿Cada árbol tiene su propia coordenada?')
fila_fecha = 5 + [p for p, _ in preguntas].index('Fecha de envío')
env.cell(fila_fecha, 2).number_format = 'dd/mm/yyyy'
assert all(',' not in o for o in POR_ARBOL)
dv = DataValidation(type='list', formula1='"%s"' % ','.join(POR_ARBOL), allow_blank=True)
dv.add('B%d' % fila_arbol)
env.add_data_validation(dv)
# Las opciones de formato llevan comas, que una lista en línea tomaría como separador: van en una columna escondida
for i, o in enumerate(FORMATOS, 1):
    env.cell(i, 26, o)          # columna Z
env.column_dimensions['Z'].hidden = True
dv = DataValidation(type='list', formula1='$Z$1:$Z$%d' % len(FORMATOS), allow_blank=True)
dv.add('B%d' % fila_formato)
env.add_data_validation(dv)

res = 5 + len(preguntas) + 1
env.cell(res, 1, 'Resumen (se llena solo)').font = Font(name=LETRA, bold=True, color=VERDE)
A = "'Árboles'!"
# Un renglón con datos es el que tiene algo en la «Revisión» (cualquier dato escrito, aunque falten otros)
renglones = 'COUNTIF({a}${r}$2:${r}${u},"?*")'.format(a=A, r=L['revision'], u=ULT)
cant = "{a}${q}$2:${q}${u}".format(a=A, q=L['cantidad'], u=ULT)
resumen = [
    ('Renglones con datos', '=' + renglones),
    ('Árboles (contando «Árboles en este punto»)', '=%s+SUMIF(%s,">1")-COUNTIF(%s,">1")' % (renglones, cant, cant)),
    ('Renglones completos', '=COUNTIF({a}${r}$2:${r}${u},"Completo")'.format(a=A, r=L['revision'], u=ULT)),
    ('Renglones con algo por revisar', '=COUNTIF({a}${r}$2:${r}${u},"?*")-COUNTIF({a}${r}$2:${r}${u},"Completo")'.format(a=A, r=L['revision'], u=ULT)),
]
for i, (texto, formula) in enumerate(resumen, res + 1):
    a, b = env.cell(i, 1, texto), env.cell(i, 2, formula)
    a.font = Font(name=LETRA)
    b.font = Font(name=LETRA, bold=True)
    b.number_format = '#,##0'
    b.alignment = Alignment(horizontal='left')
    a.border = b.border = BORDE

# ---------- Instrucciones ----------
ins = wb.create_sheet('Instrucciones', 1)
ins.column_dimensions['A'].width = 24
ins.column_dimensions['B'].width = 15
ins.column_dimensions['C'].width = 70
ins.column_dimensions['D'].width = 30
ins.sheet_view.showGridLines = False
ejemplo = next((e for e in ESPECIES if e['nombre_cientifico'] == 'Fraxinus uhdei'), ESPECIES[0])
sedema = next(o for o in INSTITUCIONES if o['id'] == 'o-sedema')
refor = next((p for p in PROGRAMAS if p['id'] == 'p-refor'), PROGRAMAS[0])
fila = 1

def texto(valor, negritas=False, tam=10, color='000000', alto=None, cursiva=False):
    global fila
    celda = ins.cell(fila, 1, valor)
    celda.font = Font(name=LETRA, bold=negritas, size=tam, color=color, italic=cursiva)
    celda.alignment = Alignment(wrap_text=True, vertical='top')
    ins.merge_cells(start_row=fila, start_column=1, end_row=fila, end_column=4)
    if alto:
        ins.row_dimensions[fila].height = alto
    fila += 1

texto('Histórico de plantaciones de arbolado urbano', True, 16, VERDE, 24)
texto('Plantilla para reunir los árboles plantados antes de usar el Sistema de Registro de Plantaciones (SRP) '
      'de la Secretaría del Medio Ambiente.', tam=10, color='595959', alto=28)
fila += 1
texto('Qué le pedimos', True, 12, VERDE)
for t in ['1. Llene la hoja «Datos del envío»: quién manda el archivo y de dónde salen los datos.',
          '2. En la hoja «Árboles», escriba o pegue un renglón por cada árbol plantado. No cambie los encabezados ni el nombre de las hojas.',
          '3. Revise la columna «Revisión»: cada renglón debe decir «Completo». Lo que dice «la revisaremos» se puede enviar así.',
          '4. Regrese este mismo archivo, en Excel, con «Árboles» como primera hoja (así lo lee el sistema).']:
    texto(t, alto=28)
fila += 1
texto('Lo que necesitamos de cada árbol', True, 12, VERDE)
filas_tabla = [
    (TITULOS['lat'], 'Sí', 'Grados decimales, con punto. En la Ciudad va de 19.0 a 19.6.', 19.432608),
    (TITULOS['lng'], 'Sí', 'Grados decimales, con punto y signo menos. En la Ciudad va de -99.4 a -98.9.', -99.133209),
    (TITULOS['cientifico'], 'Sí *', 'Elíjalo de la lista (hoja «Especies»), sin autor. Si la especie no está, escríbala como la tenga.', ejemplo['nombre_cientifico']),
    ('Nombre común', 'Recomendado', 'Como conocen la especie en el área. Sirve para comprobar el nombre científico.', ejemplo['nombre']),
    (TITULOS['fecha'], 'Sí', 'Día/mes/año, desde el %s (inicio del programa) hasta hoy.' % FECHA_MINIMA.strftime('%d/%m/%Y'), datetime.date(2025, 3, 15)),
    (TITULOS['programa'], 'Sí', 'Con qué programa se plantó. Elíjalo de la lista (hoja «Programas»).', refor['nombre']),
    (TITULOS['tipo'], 'Sí', ', '.join(TIPOS[:-1]) + ' u ' + TIPOS[-1] + '.', sedema['tipo_organizacion']),
    (TITULOS['institucion'], 'Sí', 'Quién plantó. Elíjala de la lista (hoja «Instituciones»); en alcaldías, sólo el nombre. Si no está, escríbala completa.', sedema['nombre']),
    ('Árboles en este punto', 'Sólo si aplica', 'Déjelo vacío si el renglón es un solo árbol. Sólo si tienen una coordenada para varios árboles de la misma especie y fecha, escriba cuántos.', ''),
    ('Observaciones', 'No', 'Lo que ayude a revisar: coordenada o fecha aproximada, sitio, folio interno…', 'Camellón, frente al número 120'),
]
inicio = fila
for i, t in enumerate(['Columna', '¿Obligatorio?', 'Qué escribir', 'Ejemplo'], 1):
    encabezado(ins.cell(fila, i, t))
fila += 1
for columna, obligatorio, que, ej in filas_tabla:
    for i, v in enumerate([columna, obligatorio, que, ej], 1):
        celda = ins.cell(fila, i, v)
        celda.font = Font(name=LETRA, bold=(i == 1))
        celda.alignment = Alignment(wrap_text=True, vertical='top', horizontal='left')
        celda.border = BORDE
        if i == 4 and isinstance(v, float):
            celda.number_format = '0.000000'
        if i == 4 and isinstance(v, datetime.date):
            celda.number_format = 'dd/mm/yyyy'
    ins.row_dimensions[fila].height = 28
    fila += 1
texto('* Si sólo tienen el nombre común, escríbanlo en «Nombre común» y dejen vacío el científico: lo revisaremos.', cursiva=True, color='595959', alto=16)
fila += 1
texto('Reglas para que cada árbol se pueda cargar', True, 12, VERDE)
reglas = [
    '• Un renglón por árbol, con la coordenada del árbol (no la de la colonia ni la del parque).',
    '• Coordenadas en grados decimales, como las da el GPS del teléfono o Google Maps. Si las tienen en UTM o en grados, minutos y segundos, '
    'no las conviertan a mano: escríbanlas como las tienen (la X o el este en «Longitud», la Y o el norte en «Latitud») y márquenlo en «Datos del envío».',
    '• Fecha completa: día, mes y año. Si sólo saben el mes, pongan el día 1 y anótenlo en «Observaciones».',
    '• Dos renglones con el mismo punto, la misma especie y la misma fecha se toman como el mismo árbol. Para varios árboles en un mismo punto, '
    'dejen un renglón y anoten cuántos en «Árboles en este punto».',
    '• Hasta %s árboles en total.' % format(MAX_RENGLONES, ',d'),
    '• Las columnas grises se llenan solas: «Nombre común en el catálogo» muestra cómo se llama en el catálogo la especie elegida, para compararla '
    'con la suya, y «Revisión» dice qué le falta al renglón.',
]
for t in reglas:
    texto(t, alto=42 if len(t) > 150 else 28)
fila += 1
texto('Qué pasa después', True, 12, VERDE)
texto('Revisamos el archivo, normalizamos especies e instituciones y les consultamos lo que no quede claro. Los árboles se cargan una sola vez '
      'al sistema, en jornadas cerradas marcadas como carga histórica, y cada uno recibe su folio.', alto=42)
fila += 1
texto('Catálogo de especies: versión %s (%d especies). Plantilla generada el %s.'
      % (VERSION_ESPECIES, len(ESPECIES), datetime.date.today().strftime('%d/%m/%Y')), cursiva=True, color='808080')

# Las hojas para leer o imprimir: horizontales y a lo ancho de una página
for h in (ins, env, esp, prog, inst):
    h.page_setup.orientation = 'landscape'
    h.sheet_properties.pageSetUpPr.fitToPage = True
    h.page_setup.fitToWidth = 1
    h.page_setup.fitToHeight = 0

# «Árboles» va primera porque la carga masiva lee la primera hoja del libro; al abrir, se ve «Instrucciones»
assert [h.title for h in wb.worksheets] == ['Árboles', 'Instrucciones', 'Datos del envío', 'Especies', 'Programas', 'Instituciones']
wb.active = 1
for i, h in enumerate(wb.worksheets):
    h.sheet_properties.tabColor = {'Instrucciones': VERDE, 'Datos del envío': 'BF9000', 'Árboles': VERDE}.get(h.title, '808080')
    h.sheet_view.tabSelected = (i == 1)

salida = sys.argv[1] if len(sys.argv) > 1 else SALIDA
os.makedirs(os.path.dirname(os.path.abspath(salida)), exist_ok=True)
wb.save(salida)
print('Plantilla:', salida)
print('  especies %d (versión %s), programas %d, instituciones %d, renglones %d, desde %s'
      % (len(ESPECIES), VERSION_ESPECIES, len(PROGRAMAS), len(INSTITUCIONES), MAX_RENGLONES, FECHA_MINIMA.isoformat()))
