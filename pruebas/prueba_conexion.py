"""PRUEBA DE LA CONEXIÓN CON EL SERVIDOR: la aplicación con datos reales, en un navegador, contra el servicio
local, como quedará en el SIA: la aplicación y su servicio en el mismo sitio (pruebas/servir.py reenvía /api/).

Arranca el servicio (servidor/dist/iniciar.js) y el servidor de la aplicación en puertos propios, crea sus
cuentas en la base local y al terminar las quita. La aplicación se abre con ES_FICTICIO en false sólo para
esta prueba: el archivo no cambia.

Comprueba: que con datos reales no hay nada de prueba en la pantalla; entrar con correo y contraseña, y los
mensajes del servicio al no poder; que al entrar bajan la cuenta, los catálogos, las cuentas que se ven y los
parámetros; que lo enviado llega del servidor y se ve sin guardarse en el teléfono, con sus fotografías,
que se piden al servidor al verlas o descargarlas, y la que no llegó no se ve rota; los avisos cuando no
llega, sin señal o porque el servidor falló; que al volver a abrir se entra sin esperar y la sesión se
confirma; que sin señal se entra igual, con los últimos parámetros; que un cambio de la cuenta en el servidor
llega; que una sesión vencida pide la contraseña sin perder lo guardado; la contraseña temporal, que se cambia por
una propia antes de entrar; que «Cerrar
sesión» cierra también la del servicio y suelta lo enviado; cuánto tarda la Administración en traer todo; y el
envío real: una jornada y sus árboles capturados en la pantalla llegan al servidor y vuelven con su folio, con su
fotografía; lo capturado sin señal sale al volver; una corrección viaja como cambio; lo que el servidor no acepta
se queda con su motivo; al cerrar la jornada y entregar su reporte, sale del teléfono; la sesión que vence a
medio árbol no saca a nadie del formulario; y lo que el servidor no aceptó se resuelve desde la pantalla: la
franja y la marca lo dicen, y en «Revisar» se envía otra vez, se queda lo del servidor, se corrige, se elimina
o se descarta; y los catálogos de la Administración: dar de alta, renombrar, desactivar y eliminar van al
servidor, que cuenta el uso de cada valor y dice lo que no acepta, y sin conexión nada cambia; y lo que dice la
bitácora del servidor: el historial de un árbol que ya salió del teléfono y el Registro de cambios; y Parámetros,
que la Administración cambia en el servidor para todos los teléfonos; y la bandeja de posibles duplicados:
la tarjeta, cada pareja con su mapa y sus dos árboles, y «Es el mismo árbol» o «Son distintos»; y la carga
masiva: el archivo sube al servidor por tandas, los árboles vuelven con folio y se ven, «Deshacer carga» los
quita de la vista, el mismo archivo se puede volver a cargar y sin conexión no se carga nada; y Usuarios: el alta
da una contraseña temporal que se ve una vez y con la que la cuenta nueva entra a escribir una propia, editar,
«Restablecer contraseña», desactivar, eliminar una cuenta sin uso —que el Registro de cambios sigue nombrando
por su correo—, y sin conexión nada cambia; y el relevo de una jornada que cambió en el servidor después de que el
teléfono la trajo, que llega sin «El servidor no aceptó»; y lo que hace la Coordinación, que llega al cabo sin volver
a entrar, pidiendo sólo lo que cambió, con la franja «Al día» y «Actualizar»; y la señal débil: el servidor ocupado al
entrar, y lo enviado que no llega al abrir, que se dice, no baja la cuenta de la jornada y se vuelve a pedir solo.

Uso, desde la carpeta del proyecto (con la base local cargada):  python pruebas/prueba_conexion.py [--app <carpeta>]
Los puertos 3109 y 8098 se cambian con SRP_PUERTO_API y SRP_PUERTO_APP, y la base, con las variables PG…, para no
chocar con otra corrida.
Con --app corre sobre la copia que se publica en el SIA (herramientas/preparar_produccion.py), que ya viene con
datos reales y sin los archivos de prueba, y comprueba además que no los pide.
"""
import datetime
import email.utils
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import uuid
from PIL import Image
from playwright.sync_api import sync_playwright

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERVIDOR = os.path.join(RAIZ, 'servidor')
COPIA = os.path.abspath(sys.argv[sys.argv.index('--app') + 1]) if '--app' in sys.argv else None
PUERTO_API, PUERTO_APP = int(os.environ.get('SRP_PUERTO_API', 3109)), int(os.environ.get('SRP_PUERTO_APP', 8098))
BASE = 'http://127.0.0.1:%d/' % PUERTO_APP
CLAVE = 'Conexion de prueba 2026'
HOY = time.strftime('%Y-%m-%d')
CORRIDA = str(int(time.time()))
cuenta = lambda nombre, perfil, **x: dict(id=str(uuid.uuid4()), correo='%s.conexion.prueba.%s@ejemplo.local' % (nombre, CORRIDA),
                                          nombre='Prueba %s Conexión' % nombre.capitalize(), perfil=perfil, organizacion_id='o-sedema', clave=CLAVE, **x)
CABO = cuenta('cabo', 'CABO')
TEMPORAL = cuenta('temporal', 'CABO', temporal=True)
ADMIN = cuenta('admin', 'ADMIN')
COORD = cuenta('coord', 'COORDINADOR')
APOYO = cuenta('apoyo', 'CABO')
LENTO = cuenta('lento', 'CABO')
CUENTAS = [CABO, TEMPORAL, ADMIN, COORD, APOYO, LENTO]

resultados = []


def ok(cond, texto):
    resultados.append(('OK    ' if cond else 'FALLA ') + texto)


def apoyo(orden, datos):
    r = subprocess.run(['node', os.path.join('pruebas', 'apoyo_servidor.mjs'), orden], input=json.dumps(datos), capture_output=True,
                       text=True, encoding='utf-8', cwd=RAIZ, timeout=120)
    salida = json.loads(r.stdout or '{}')
    if salida.get('ok') is False:
        raise RuntimeError('apoyo_servidor %s: %s %s' % (orden, salida.get('error'), r.stderr))
    return salida


def esperar_puerto(puerto, segundos=30):
    fin = time.time() + segundos
    while time.time() < fin:
        with socket.socket() as s:
            if s.connect_ex(('127.0.0.1', puerto)) == 0:
                return True
        time.sleep(0.2)
    return False


# La aplicación como irá al SIA: con datos reales. La copia para el SIA ya viene así
def config_real(route):
    """La aplicación con datos reales. El reloj que busca lo nuevo cada dos minutos se alarga: un aviso de relevo que
    llegara solo a media prueba taparía los botones. La prueba que lo revisa pide lo nuevo ella misma."""
    r = route.fetch()
    texto = r.text()
    assert ('ES_FICTICIO: false,' if COPIA else 'ES_FICTICIO: true,') in texto
    assert 'ACTUALIZAR_MS: 120000,' in texto
    route.fulfill(response=r, body=texto.replace('ES_FICTICIO: true,', 'ES_FICTICIO: false,').replace('ACTUALIZAR_MS: 120000,', 'ACTUALIZAR_MS: 36000000,'))


def abrir(pg):
    pg.goto(BASE)
    pg.wait_for_selector('html[data-listo]')


def entrar(pg, correo, clave):
    pg.fill('#acceso-correo', correo)
    pg.fill('#acceso-clave', clave)
    pg.click('#form-acceso button[type="submit"]')
    pg.wait_for_function("() => !document.getElementById('navegacion').hidden || !document.getElementById('acceso-errores').hidden || !document.getElementById('form-temporal').hidden", timeout=30000)


def dentro(pg):
    return pg.evaluate("() => !document.getElementById('navegacion').hidden && !!SRP.sesion.usuario")


def iniciar_jornada(pg, nombre, fecha=None):
    """Declara una jornada desde Nuevo registro, como la persona: hoy, o la fecha que se diga."""
    pg.evaluate("SRP.app.mostrarVista('registrar')")
    pg.wait_for_timeout(500)
    if pg.is_hidden('#panel-iniciar-jornada'):
        pg.click('#btn-jornada-cambiar'); pg.wait_for_timeout(200); pg.click('#btn-cambiar-nueva'); pg.wait_for_timeout(300)
    pg.fill('#ini-nombre', nombre)
    pg.fill('#ini-fecha', fecha or HOY)
    pg.select_option('#ini-programa', 'p-refor')
    pg.fill('#ini-meta', '10')
    pg.click('#btn-ini-detectar'); pg.wait_for_timeout(900)   # la jornada se ubica antes de iniciarla
    pg.click('#btn-iniciar-jornada')
    pg.wait_for_timeout(600)
    return pg.evaluate("SRP.activa.jornada && SRP.activa.jornada.id")


def registrar(pg, foto=None):
    """Captura un ahuehuete de principio a fin en la jornada activa y devuelve su identificador."""
    pg.evaluate("SRP.app.mostrarVista('registrar')")
    pg.wait_for_timeout(400)
    pg.click('#btn-ubicacion'); pg.wait_for_timeout(800)
    pg.fill('#campo-especie', 'ahuehu'); pg.wait_for_timeout(200)
    pg.dispatch_event('.combo-opcion[data-id="ESP-0070"]', 'mousedown'); pg.wait_for_timeout(150)
    if foto: pg.set_input_files('#foto-archivo', foto); pg.wait_for_timeout(900)
    pg.click('#form-plantacion button[type=submit]'); pg.wait_for_timeout(800)
    if pg.is_visible('#dlg-confirmar'): pg.click('#btn-confirmar-si'); pg.wait_for_timeout(800)
    if pg.is_visible('#dlg-resumen'): pg.click('#btn-resumen-guardar'); pg.wait_for_timeout(700)
    return pg.evaluate("SRP.formulario.estado.ultimoGuardado")


def corregir(pg, id, comentarios):
    """Corrige los comentarios de un árbol desde su edición, como la persona."""
    pg.evaluate("async id => SRP.formulario.editar(await SRP.almacen.uno('plantaciones', id))", id)
    pg.wait_for_timeout(600)
    pg.fill('#campo-comentarios', comentarios)
    pg.click('#form-plantacion button[type=submit]'); pg.wait_for_timeout(800)
    if pg.is_visible('#dlg-resumen'): pg.click('#btn-resumen-guardar'); pg.wait_for_timeout(700)


# Lo que tiene el teléfono de un registro, sin lo enviado en memoria
LOCAL = """async id => ({ jornada: await SRP.almacen.unoLocal('jornadas', id) || null, arbol: await SRP.almacen.unoLocal('plantaciones', id) || null })"""


def guardar_sin_cambios(pg, id):
    """Abre «Corregir» un árbol y guarda sin tocar nada, como la persona."""
    pg.evaluate("async id => SRP.formulario.editar(await SRP.almacen.uno('plantaciones', id))", id)
    pg.wait_for_timeout(600)
    pg.click('#form-plantacion button[type=submit]'); pg.wait_for_timeout(800)
    if pg.is_visible('#dlg-resumen'): pg.click('#btn-resumen-guardar'); pg.wait_for_timeout(700)


def eliminar_arbol(pg, id):
    pg.evaluate("async id => { SRP.registros.eliminar(await SRP.almacen.uno('plantaciones', id)); }", id)
    pg.wait_for_timeout(600)
    if pg.is_visible('#dlg-confirmar'): pg.click('#btn-confirmar-si'); pg.wait_for_timeout(800)


def cerrar_y_reportar(pg, id):
    pg.evaluate("async id => { const j = await SRP.almacen.uno('jornadas', id); if (j.estatus === 'abierta') await SRP.activa.cambiarEstatus(j, 'cerrada'); }", id)
    pg.wait_for_timeout(400)
    pg.evaluate("async id => { const j = await SRP.almacen.uno('jornadas', id); await SRP.reportes.marcarGenerado(j, null); }", id)
    pg.wait_for_timeout(400)


def esperar_cola(pg, quedan=0, espera=30000):
    """Espera a que la cola baje a `quedan` operaciones y a que no haya envío en curso."""
    pg.wait_for_function("n => SRP.cola.ops.length <= n && !SRP.envio.enviando", arg=quedan, timeout=espera)
    pg.wait_for_timeout(300)


def enviar_ante_vaciado(pg):
    """Pide el envío justo al volver la señal, con el servidor ya vaciado. La aplicación también envía sola al volver la
    señal: si ese envío encuentra el vaciado primero, borra lo del teléfono y recarga la página a media orden. Esa
    recarga es lo esperado; cualquier otro error, no."""
    try:
        pg.evaluate("() => SRP.envio.enviar({ manual: true })")
    except Exception as e:
        if 'Execution context was destroyed' not in str(e):
            raise


def esperar_remoto(pg, estados=('listo',), espera=90000):
    pg.wait_for_function("e => e.includes(SRP.remoto.estado)", arg=list(estados), timeout=espera)


# Una jornada y dos árboles de hoy, mandados al servidor como los mandará el teléfono. El primero lleva su
# fotografía, que se sube aparte; el segundo dice tener una que nunca llegó
JPEG = '/9j/4AAQSkZJRgABAQEASABIAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////wgALCAABAAEBAREA/8QAFBABAAAAAAAAAAAAAAAAAAAAAP/aAAgBAQABPxA='
CREAR = """async (jpeg) => {
  const hoy = new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Mexico_City' }).format(new Date());
  const programa = SRP.ref.deTipo('programa', true).find(p => p.id !== SRP.CONFIG.PROGRAMA_SOLICITUD).id;
  const especie = SRP.ref.deTipo('especie', true)[0].id;
  const j = crypto.randomUUID();
  const fotos = [crypto.randomUUID(), crypto.randomUUID()];
  const arbol = (lat, foto_id) => ({ tipo: 'registro.crear', datos: { id: crypto.randomUUID(), jornada_id: j, lat, lng: -99.1332, punto_origen: 'mapa', especie_id: especie, fecha_plantacion: hoy, comentarios: '', foto_id } });
  const r = await SRP.servidor.pedir('POST', '/envios', { operaciones: [
    { tipo: 'jornada.crear', datos: { id: j, nombre: 'Jornada de la prueba de conexión', programa_id: programa, lat: 19.4326, lng: -99.1332, punto_origen: 'manual', fecha: hoy, arboles_previstos: 2 } },
    arbol(19.43262, fotos[0]), arbol(19.43266, fotos[1])] });
  const bin = Uint8Array.from(atob(jpeg), c => c.charCodeAt(0));
  const f = await fetch(SRP.CONFIG.API + '/fotos/' + fotos[0], { method: 'PUT', credentials: 'same-origin', headers: { 'content-type': 'image/jpeg' }, body: bin });
  return r.ok ? r.datos.resultados.map(x => x.estado).concat(f.status) : r;
}"""

# Árboles en una jornada ya iniciada, mandados como los mandaría otro teléfono: [jornada, cuántos, desde cuál]. Dice cuántos recibió
MANDAR = """async ([j, n, de]) => { const hoy = new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Mexico_City' }).format(new Date());
  const esp = SRP.ref.deTipo('especie', true), ops = [];
  for (let i = de; i < de + n; i++) ops.push({ tipo: 'registro.crear', datos: { id: crypto.randomUUID(), jornada_id: j, lat: 19.357 + i * 0.00004, lng: -99.06, punto_origen: 'mapa', especie_id: esp[i].id, fecha_plantacion: hoy, comentarios: '', foto_id: null } });
  const r = await SRP.servidor.pedir('POST', '/envios', { operaciones: ops }); return r.ok ? r.datos.resultados.filter(x => x.estado === 'recibido').length : r; }"""
# La cuenta de la jornada en Nuevo registro, sus puntos en el mapa, la franja de lo que no ha llegado y la pastilla
CUENTA_JORNADA = """async () => { const f = document.getElementById('registrar-remoto'), p = document.getElementById('conexion');
  return { jornada: SRP.activa.jornada && SRP.activa.jornada.id, cuenta: document.querySelector('.franja-jornada-avance').textContent, mapa: document.getElementById('mapa-plantados-texto').textContent,
    puntos: document.querySelectorAll('.punto-plantado').length, franja: f.hidden ? null : f.textContent.replace(/\\s+/g, ' ').trim(), pastilla: p.textContent.trim(), dato: p.dataset.estado,
    locales: (await SRP.almacen.todosLocales('plantaciones')).length }; }"""

# Las miniaturas de Mis registros: la imagen (oculta, cargada, del servidor) y la miniatura vacía
MINIATURAS = """async () => { SRP.app.mostrarVista('registros'); await new Promise(r => setTimeout(r, 1500));
  return [...document.querySelectorAll('#lista-registros > li')].map(li => { const img = li.querySelector('img.registro-miniatura'), vacia = li.querySelector('.registro-sin-foto');
    return { img: img ? [img.hidden, img.naturalWidth > 0, img.getAttribute('src').startsWith('/srp/api/fotos/')] : null, vacia: vacia ? !vacia.hidden : null }; })
    .sort((a, b) => String(a.img && a.img[0]).localeCompare(String(b.img && b.img[0]))); }"""

# La franja de arriba, la marca de la tarjeta de un árbol y la ventana de lo que el servidor no aceptó
FRANJA = """() => { const f = document.getElementById('franja-envio');
  return { ver: !f.hidden, texto: f.textContent.trim().replace(/\\s+/g, ' '), boton: document.getElementById('btn-franja-enviar').textContent.trim() }; }"""
MARCA = """async id => { SRP.app.mostrarVista('registros'); await new Promise(r => setTimeout(r, 900)); SRP.registros.aplicarAtajo('todos'); await new Promise(r => setTimeout(r, 900));
  const li = document.querySelector('#lista-registros li[data-id="' + id + '"]'); return li ? li.querySelector('.registro-estado').textContent : null; }"""
RECHAZOS = """() => [...document.querySelectorAll('#lista-rechazos > li')].map(li => ({ n: li.dataset.n, titulo: li.querySelector('h3').textContent,
  que: li.querySelector('.rechazo-que').textContent, porque: li.querySelector('.rechazo-porque').textContent,
  botones: [...li.querySelectorAll('button')].map(b => b.textContent.trim()), id: SRP.cola.ops.find(o => String(o.n) === li.dataset.n).registro_id }))"""


def revisar(pg):
    """Abre «Revisar» desde la franja, como la persona, y devuelve lo que dice la ventana."""
    pg.click('#btn-franja-enviar')
    pg.wait_for_selector('#dlg-rechazos[open]')
    pg.wait_for_timeout(300)
    return pg.evaluate(RECHAZOS)


def rechazados(pg, n, espera=30000):
    pg.wait_for_function("n => SRP.cola.rechazadas().length === n && !SRP.envio.enviando", arg=n, timeout=espera)
    pg.wait_for_timeout(300)


# La cola como la tiene la memoria, la pastilla y su etiqueta
COLA = "() => SRP.cola.ops.map(o => o.tipo + (o.version === null ? ' (sin versión)' : ''))"
PASTILLA = "() => { const p = document.getElementById('conexion'); return [p.textContent.trim().replace(/\\s+/g, ' '), p.getAttribute('aria-label')]; }"
# La jornada con otro nombre, guardada como lo hace su edición
RENOMBRAR = """async ([id, nombre]) => { const j = await SRP.almacen.unoLocal('jornadas', id);
  await SRP.almacen.guardarConBitacora('jornadas', Object.assign({}, j, { nombre }), SRP.bitacora.entrada('EDITADO', 'jornada', id, 'Campos: nombre'), 'jornada.editar'); }"""
# Otro teléfono de la misma cuenta elimina la jornada en el servidor, sin pasar por la cola de éste
ELIMINAR_EN_SERVIDOR = """async id => { const j = await SRP.almacen.unoLocal('jornadas', id);
  const r = await SRP.servidor.pedir('POST', '/envios', { operaciones: [{ tipo: 'jornada.eliminar', datos: { id, version: SRP.cola.version('jornadas', j) } }] });
  return r.ok ? r.datos.resultados[0].estado : r.mensaje; }"""
# El teléfono sin espacio una vez, al poner un árbol con lo que respondió el servidor
SIN_ESPACIO_UNA_VEZ = """() => { const antes = SRP.almacen.ponerLocal;
  SRP.almacen.ponerLocal = function (t, o) {
    if (t !== 'plantaciones') return antes.call(this, t, o);
    SRP.almacen.ponerLocal = antes;
    return Promise.reject(new DOMException('El teléfono se quedó sin espacio', 'QuotaExceededError')); }; }"""
# Una jornada cerrada y reportada con un árbol cuya alta anotó otra pestaña: está en el almacén y no en la memoria.
# El árbol se queda mientras su alta espere; la jornada, que no espera nada suyo, sale como siempre
LIMPIAR_AJENO = """async hoy => { const u = SRP.sesion.usuario, j = crypto.randomUUID(), a = crypto.randomUUID(), n = 999999;
  const hay = async () => !!(await SRP.almacen.unoLocal('plantaciones', a));
  await SRP.almacen.ponerLocal('jornadas', { id: j, nombre: 'De otra pestaña', estatus: 'cerrada', reporte_en: new Date().toISOString(), cabo_id: u.id, fecha: hoy });
  await SRP.almacen.ponerLocal('plantaciones', { id: a, jornada_id: j, estatus: 'eliminado', cabo_id: u.id });
  // De otra cuenta, para que un envío de en medio no la tome: limpiar no mira de quién es
  await SRP.almacen.ponerLocal('envios', { n, tipo: 'registro.crear', tabla: 'plantaciones', registro_id: a, usuario_id: 'otra-cuenta', version: null, rechazo: null });
  await SRP.cola.limpiar();
  const conAlta = await hay();
  await SRP.almacen.quitarLocal('envios', n);
  await SRP.cola.limpiar();
  return [conAlta, await hay()]; }"""
# La ventana de confirmar: título, pregunta, puntos y botones a la vista
CONFIRMAR = """() => ({ titulo: document.getElementById('dlg-confirmar-titulo').textContent, pregunta: document.getElementById('dlg-confirmar-texto').textContent,
    puntos: [...document.querySelectorAll('#dlg-confirmar-puntos li')].map(li => li.textContent),
    botones: [...document.querySelectorAll('#dlg-confirmar .acciones button:not([hidden])')].map(b => b.textContent.trim()) })"""
# La franja de la hora del teléfono
RELOJ = "() => { const f = document.getElementById('franja-reloj'); return [!f.hidden, f.textContent.trim().replace(/\\s+/g, ' ')]; }"
MESES = ['ENE', 'FEB', 'MAR', 'ABR', 'MAY', 'JUN', 'JUL', 'AGO', 'SEP', 'OCT', 'NOV', 'DIC']
fecha_corta = lambda iso: iso[8:10] + '-' + MESES[int(iso[5:7]) - 1] + '-' + iso[:4]
# Lo que no sale aunque hay conexión: la pastilla y la guía, como si llevara más del tiempo de aviso
ATORADO = """async () => { SRP.cola.sinSalir.set(-1, Date.now() - (SRP.CONFIG.MINUTOS_ENVIO_ATORADO + 1) * 60000);
  await SRP.conexion.refrescar(); await SRP.envio.pintarGuia();
  const r = [document.getElementById('conexion').dataset.estado, document.getElementById('senal-cola-texto').textContent];
  SRP.cola.sinSalir.delete(-1); await SRP.conexion.refrescar(); return r; }"""


# El historial que enseña el detalle de un árbol, renglón por renglón
HISTORIAL = """async id => { await SRP.registros.verDetalle(await SRP.almacen.uno('plantaciones', id)); await new Promise(r => setTimeout(r, 800));
  const t = [...document.querySelectorAll('#dlg-detalle-cuerpo .historial li')].map(li => li.textContent); document.getElementById('dlg-detalle').close(); return t; }"""

# El Registro de cambios de Configuración: cuántos dice y sus primeros renglones
CAMBIOS = """async () => { SRP.app.mostrarVista('cambios'); await new Promise(r => setTimeout(r, 1500));
  return { cuenta: document.getElementById('cmb-cuenta').textContent, renglones: [...document.querySelectorAll('#cmb-lista > li')].slice(0, 4).map(li => li.textContent) }; }"""


# Parámetros: cada renglón con su valor, si tiene «Editar» y lo que dice de su cambio
PARAMETROS = """async () => { SRP.app.mostrarVista('parametros'); await new Promise(r => setTimeout(r, 1500));
  return Object.fromEntries([...document.querySelectorAll('#cfg-parametros .cfg-valor')].map(f => [f.querySelector('dt').textContent,
    { valor: f.querySelector('.cfg-cifra').textContent, editar: !!f.querySelector('button[data-parametro]'), cambio: [...f.querySelectorAll('.cfg-que')].map(d => d.textContent).find(t => t.startsWith('Cambiado')) || '' }])); }"""
DEL_SERVIDOR = """async () => Object.fromEntries(((await SRP.servidor.pedir('GET', '/parametros')).datos || []).map(p => [p.clave, p.valor]))"""


# La bandeja de posibles duplicados: cuántas dice y cada pareja
BANDEJA = """async estado => { SRP.app.mostrarVista('duplicados'); const s = document.getElementById('dup-mostrar');
  if (s.value !== estado) { s.value = estado; s.dispatchEvent(new Event('change')); } await new Promise(r => setTimeout(r, 2500));
  return { vista: SRP.app.vista, cuenta: document.getElementById('dup-cuenta').textContent, vacio: document.getElementById('dup-vacio').hidden ? '' : document.getElementById('dup-vacio').textContent,
    parejas: [...document.querySelectorAll('#dup-lista > li')].map(li => ({ id: Number(li.dataset.pareja), cabeza: li.querySelector('.dup-cabeza').textContent,
      mapa: !!li.querySelector('.dup-mapa.leaflet-container'), mapaRol: (li.querySelector('.dup-mapa') || { getAttribute: () => '' }).getAttribute('role'), arboles: [...li.querySelectorAll('.dup-arboles section')].map(x => x.textContent),
      botones: [...li.querySelectorAll('button[data-resolver]')].map(b => b.textContent.trim()), revisada: (li.querySelector('.dup-revisada') || {}).textContent || '' })) }; }"""


# Usuarios: las acciones del menú de una cuenta, la cuenta como la tiene el servidor y la ventana de la temporal
MENU_DE = """id => { const tr = document.querySelector('#tabla-usuarios tr[data-id="' + id + '"]');
  return tr ? [...tr.querySelectorAll('.menu-opcion')].map(b => b.dataset.accion) : null; }"""
CUENTA_SRV = """async correo => { const r = await SRP.servidor.pedir('GET', '/cuentas');
  return r.ok ? r.datos.filas.find(u => u.correo === correo) || null : 'sin respuesta'; }"""
VENTANA_TEMPORAL = """() => { const t = id => document.getElementById(id).textContent;
  return { abierta: document.getElementById('dlg-clave-temporal').open, titulo: t('clave-temporal-titulo'), intro: t('clave-temporal-intro'),
    valor: t('clave-temporal-valor'), vence: t('clave-temporal-vence') }; }"""
AVISO = "() => document.getElementById('aviso').hidden ? '' : document.getElementById('aviso').textContent"


def accion_usuario(pg, id, accion):
    pg.click('#tabla-usuarios tr[data-id="%s"] .btn-tuerca' % id)
    pg.click('#tabla-usuarios .menu-acciones:not([hidden]) button[data-accion="%s"]' % accion)


def alta_usuario(pg, nombre, correo):
    pg.click('#btn-usr-agregar'); pg.wait_for_selector('#dlg-usuario[open]')
    pg.select_option('#usr-tipo-org', 'Alcaldía')
    pg.select_option('#usr-organizacion', label='Iztapalapa')
    pg.fill('#usr-nombre-completo', nombre); pg.fill('#usr-correo', correo); pg.fill('#usr-cargo', 'Cabo de prueba')
    pg.select_option('#usr-perfil', 'CABO')
    pg.click('#btn-usr-guardar')


# Lo que dice el servidor de los lotes de carga masiva
LOTES = """async () => ((await SRP.servidor.pedir('GET', '/cargas')).datos.filas || []).map(k => ({ id: k.id, estado: k.estado, archivo: k.archivo, arboles: k.arboles, jornadas: k.jornadas }))"""
# Los árboles de un lote que se ven en el teléfono, con su folio
DEL_LOTE = """lote => { const js = new Set([...SRP.remoto.jornadas.values()].filter(j => j.carga_id === lote).map(j => j.id));
  return [...SRP.remoto.plantaciones.values()].filter(r => js.has(r.jornada_id)).map(r => r.folio); }"""


def editar_parametro(pg, nombre, valores):
    """Abre «Editar» de un parámetro, escribe sus valores y guarda, como la persona."""
    pg.click('#cfg-parametros button[data-parametro="%s"]' % nombre)
    pg.wait_for_selector('#dlg-parametro[open]')
    for i, v in enumerate(valores):
        if pg.evaluate("id => document.getElementById(id).tagName", 'par-valor-%d' % i) == 'SELECT':
            pg.select_option('#par-valor-%d' % i, str(v))
        else:
            pg.fill('#par-valor-%d' % i, str(v))
    pg.click('#btn-par-guardar')
    pg.wait_for_timeout(1500)


# Lo que enseña una sección: su franja, su total y el aviso de Supervisión
VISTA = """async v => { SRP.app.mostrarVista(v); await new Promise(r => setTimeout(r, 700));
  const f = document.getElementById(v + '-remoto'), total = document.getElementById(v + '-total'), sup = document.getElementById('supervision-remoto');
  return { franja: f && f.classList.contains('franja-remoto') && !f.hidden ? f.textContent : null, total: total ? total.textContent : null,
    aviso: !sup.hidden ? sup.textContent : null }; }"""


def main():
    subprocess.run('npm run build', cwd=SERVIDOR, shell=True, check=True, capture_output=True)
    apoyo('preparar', {'cuentas': CUENTAS})
    # El sello de los datos como está: la prueba lo cambia para simular el vaciado y al final lo deja igual, aunque se corte
    sello_inicial = apoyo('sello', {})
    fotos = tempfile.mkdtemp(prefix='srp-conexion-fotos-')
    entorno = dict(os.environ, SRP_PUERTO=str(PUERTO_API), SRP_COOKIE_SEGURA='no', SRP_ROL='srp_api', SRP_PROXY='1', SRP_FOTOS_DIR=fotos)
    servicio = subprocess.Popen(['node', os.path.join('dist', 'iniciar.js')], cwd=SERVIDOR, env=entorno, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    app = subprocess.Popen([sys.executable, os.path.join('pruebas', 'servir.py'), str(PUERTO_APP), '--api', 'http://127.0.0.1:%d' % PUERTO_API]
                           + (['--raiz', COPIA] if COPIA else []), cwd=RAIZ, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        if not (esperar_puerto(PUERTO_API) and esperar_puerto(PUERTO_APP)):
            raise RuntimeError('el servicio o el servidor de la aplicación no arrancaron')
        with sync_playwright() as p:
            b = p.chromium.launch()
            ctx = b.new_context(service_workers='block', geolocation={'latitude': 19.357, 'longitude': -99.06, 'accuracy': 5}, permissions=['geolocation'])
            ctx.route('**/js/config.js*', config_real)
            pg = ctx.new_page()
            errores, pedidos = [], []
            pg.on('pageerror', lambda e: errores.append(str(e)))
            pg.on('request', lambda r: pedidos.append((r.method, r.url.split('/srp/api')[-1])) if '/srp/api/' in r.url else None)

            # Con datos reales, nada de prueba
            abrir(pg)
            # En la copia para el SIA los bloques de prueba ni siquiera existen; en la versión de prueba, ocultos
            v = pg.evaluate("""() => { const visto = id => !!document.getElementById(id) && !document.getElementById(id).hidden;
                return { proveedor: SRP.CONFIG.AUTENTICACION.PROVEEDOR, base: SRP.CONFIG.DB_NOMBRE, prueba: visto('acceso-prueba'), banda: visto('banda-ficticio'),
                  acceso: visto('vista-acceso') }; }""")
            ok(v == {'proveedor': 'servidor', 'base': 'srp_sia', 'prueba': False, 'banda': False, 'acceso': True},
               'con datos reales se entra con el servidor, en la base real, sin «Usuario ficticio» ni la franja de datos de prueba: %s' % v)
            if COPIA:
                s = pg.evaluate("() => [typeof SRP.DATOS_FICTICIOS, typeof SRP.CATALOGO_VEHICULOS, typeof SRP.prueba, typeof SRP.demo, typeof SRP.espejo, !!SRP.CATALOGOS_ARRANQUE]")
                ok(s == ['undefined', 'undefined', 'undefined', 'undefined', 'undefined', True],
                   'la copia para el SIA no carga las cuentas de prueba, los vehículos de prueba, las herramientas de prueba, la demostración ni el espejo de campos: %s' % s)
                vistos = pg.evaluate("""() => ['banda-ficticio', 'btn-sin-senal', 'btn-datos-prueba', 'btn-cambiar-perfil', 'acceso-prueba', 'espejo-campos', 'dlg-prueba', 'espejo-cierre']
                  .filter(id => document.getElementById(id))""")
                ok(vistos == [], 'la copia para el SIA no trae, ni escondidos, los bloques de la versión de prueba: %s' % vistos)
                frases = ['Entrar como usuario de prueba', 'Datos de prueba', 'Cambiar usuario (pruebas)', 'Simular sin señal (pruebas)', 'Lo que viaja a la base de datos', 'Datos ficticios de prueba']
                dichas = sorted('%s: %s' % (os.path.relpath(os.path.join(d, n), COPIA), x) for d, _, ns in os.walk(COPIA) for n in ns if n.endswith(('.html', '.js', '.css'))
                                for x in frases if x in open(os.path.join(d, n), encoding='utf-8', errors='replace').read())
                ok(dichas == [], 'ningún archivo de la copia dice lo de la versión de prueba: %s' % dichas)

            # Lo que el servicio no acepta, con su mensaje
            entrar(pg, CABO['correo'], 'Otra contraseña 2026')
            ok(not dentro(pg) and 'Correo o contraseña incorrectos' in pg.inner_text('#acceso-errores'), 'una contraseña equivocada no entra, con el mensaje del servicio')
            ctx.route('**/srp/api/**', lambda r: r.abort())
            entrar(pg, CABO['correo'], CLAVE)
            ok(not dentro(pg) and 'hace falta conexión con el servidor' in pg.inner_text('#acceso-errores'), 'sin conexión con el servidor no se puede entrar la primera vez, y se dice')
            ctx.unroute('**/srp/api/**')
            # Pasado el tope de entradas fallidas desde una conexión, el servicio pide esperar (lo prueba el servidor), y se dice
            ctx.route('**/srp/api/acceso/entrar', lambda r: r.fulfill(status=429, content_type='application/json', body=json.dumps(
                {'codigo': 'DEMASIADOS_INTENTOS', 'mensaje': 'Hubo demasiados intentos fallidos desde esta conexión. Espere 15 minutos e intente de nuevo.'})))
            entrar(pg, CABO['correo'], CLAVE)
            ok(not dentro(pg) and 'desde esta conexión. Espere 15 minutos' in pg.inner_text('#acceso-errores'), 'pasado el tope de entradas fallidas desde una conexión, se dice que espere')
            ctx.unroute('**/srp/api/acceso/entrar')
            # Muchas personas entrando a la vez: el servidor web pide esperar (503 o 429, sin respuesta del servicio). Se intenta otra vez solo y entra
            turnos = {'van': 0, 'rechazar': 2}
            def ocupado(r):
                turnos['van'] += 1
                if turnos['van'] <= turnos['rechazar']:
                    r.fulfill(status=503 if turnos['van'] % 2 else 429, content_type='text/html', body='<html><h1>ocupado</h1></html>')
                else:
                    r.continue_()
            ctx.route('**/srp/api/acceso/entrar', ocupado)
            pg.evaluate("() => { SRP.sesion.ESPERAS_ENTRAR_MS = [900, 900, 900, 900]; }")
            pg.fill('#acceso-correo', CABO['correo']); pg.fill('#acceso-clave', CLAVE); pg.click('#form-acceso button[type="submit"]'); pg.wait_for_timeout(500)
            boton = pg.inner_text('#form-acceso button[type="submit"]'); aviso = pg.evaluate("() => document.getElementById('aviso').textContent")
            pg.wait_for_function("() => !document.getElementById('navegacion').hidden", timeout=30000)
            ok(dentro(pg) and turnos['van'] == 3 and 'intentando otra vez' in boton and 'Se intenta otra vez solo' in aviso,
               'con el servidor ocupado al entrar, la app lo dice, vuelve a intentar sola y entra: %s intentos, %s' % (turnos['van'], boton))
            pg.evaluate("() => { SRP.sesion.cerrar(); SRP.app.mostrarAcceso(); }"); pg.wait_for_timeout(800)
            # Si sigue ocupado, lo dice sin culpar al correo ni a la contraseña, y el botón vuelve
            turnos.update(van=0, rechazar=99)
            pg.fill('#acceso-correo', CABO['correo']); pg.fill('#acceso-clave', CLAVE); pg.click('#form-acceso button[type="submit"]')
            pg.wait_for_function("() => !document.getElementById('acceso-errores').hidden && !document.querySelector('#form-acceso button[type=submit]').disabled", timeout=30000)
            o = pg.evaluate("() => [document.getElementById('acceso-errores').textContent, document.getElementById('acceso-correo').getAttribute('aria-invalid'), document.querySelector('#form-acceso button[type=submit]').textContent.trim()]")
            ok(not dentro(pg) and turnos['van'] == 5 and 'no es por su correo ni su contraseña' in o[0] and 'Falta corregir' not in o[0] and o[1] != 'true' and o[2] == 'Entrar',
               'si el servidor sigue ocupado, se dice sin marcar ningún campo, y se puede volver a tocar «Entrar»: %s' % o)
            ctx.unroute('**/srp/api/acceso/entrar')
            # Con una contraseña temporal, antes de entrar se escribe una propia
            entrar(pg, TEMPORAL['correo'], CLAVE)
            t = pg.evaluate("() => [document.getElementById('form-acceso').hidden, !document.getElementById('form-temporal').hidden, document.getElementById('temporal-quien').textContent]")
            ok(not dentro(pg) and t[0] and t[1] and TEMPORAL['nombre'] in t[2], 'con una contraseña temporal no se entra: se pide escribir una propia: %s' % t)
            ERROR_TEMPORAL = "() => (document.getElementById('temporal-errores').hidden ? '' : document.getElementById('temporal-errores').textContent)"
            for nueva, otra, espera in [('Corta 1', 'Corta 1', 'al menos 10 caracteres'), ('Solo letras aqui', 'Solo letras aqui', 'letras y números'),
                                        ('Arbol nuevo 2026', 'Arbol nuevo 2027', 'no coinciden')]:
                pg.fill('#temporal-nueva', nueva); pg.fill('#temporal-otra', otra); pg.click('#btn-temporal-guardar'); pg.wait_for_timeout(300)
                e = pg.evaluate(ERROR_TEMPORAL)
                ok(espera in e and not dentro(pg), 'una contraseña nueva que no cumple se dice en su campo y no se manda: %s' % e)
            # Salir sin cambiarla cierra la sesión que abrió el servicio para cambiarla
            pg.click('#btn-temporal-salir'); pg.wait_for_timeout(1200)
            ok(not pg.evaluate("() => document.getElementById('form-acceso').hidden") and apoyo('sesiones', {'id': TEMPORAL['id']})['abiertas'] == 0,
               '«Salir sin cambiarla» vuelve a la entrada y cierra la sesión que abrió el servicio')
            entrar(pg, TEMPORAL['correo'], CLAVE)
            pg.fill('#temporal-nueva', 'Arbol nuevo 2026'); pg.fill('#temporal-otra', 'Arbol nuevo 2026'); pg.click('#btn-temporal-guardar')
            pg.wait_for_function("() => !document.getElementById('navegacion').hidden", timeout=30000)
            aviso = pg.evaluate("() => document.getElementById('aviso').textContent")
            ok(dentro(pg) and 'su contraseña quedó cambiada' in aviso, 'con una propia que cumple, entra: %s' % aviso)
            pg.evaluate("() => { SRP.sesion.cerrar(); SRP.app.mostrarAcceso(); }"); pg.wait_for_timeout(800)
            entrar(pg, TEMPORAL['correo'], CLAVE)
            vieja = not dentro(pg) and 'Correo o contraseña incorrectos' in pg.inner_text('#acceso-errores')
            entrar(pg, TEMPORAL['correo'], 'Arbol nuevo 2026')
            ok(vieja and dentro(pg), 'desde entonces la temporal ya no sirve y la propia sí')
            pg.evaluate("() => { SRP.sesion.cerrar(); SRP.app.mostrarAcceso(); }"); pg.wait_for_timeout(800)

            # Entrar: bajan la cuenta y los catálogos
            pedidos.clear()
            entrar(pg, CABO['correo'], CLAVE)
            d = pg.evaluate("""async () => ({ nombre: document.getElementById('usuario-nombre').textContent, sesion: localStorage.getItem(SRP.CONFIG.CLAVE_SESION),
                especies: SRP.ref.deTipo('especie', true).length, instituciones: (await SRP.almacen.todos('instituciones')).length,
                cuenta: (await SRP.almacen.uno('usuarios', SRP.sesion.usuario.id) || {}).correo })""")
            ok(dentro(pg) and d['nombre'] == CABO['nombre'] and d['sesion'] == CABO['id'] and d['cuenta'] == CABO['correo'],
               'con correo y contraseña se entra, y la cuenta queda guardada en el teléfono: %s' % d)
            ok(d['especies'] > 50 and d['instituciones'] > 5, 'al entrar bajan los catálogos del servidor: %d especies activas, %d instituciones' % (d['especies'], d['instituciones']))
            ok([x for x in pedidos if x[1] == '/acceso/entrar'] and [x for x in pedidos if x[1] == '/catalogos'], 'pidió entrar y los catálogos: %s' % pedidos)
            galleta = [c for c in ctx.cookies() if c['name'] == 'sia_srp_sesion']
            ok(len(galleta) == 1 and galleta[0]['httpOnly'] and galleta[0]['path'] == '/srp/api' and galleta[0]['sameSite'] == 'Strict',
               'la sesión es una cookie sólo HTTP, del mismo sitio y sólo para la API: la aplicación no la puede leer')
            ok(pg.evaluate("() => document.cookie.includes('sia_srp_sesion')") is False, 'y en efecto, document.cookie no la trae')
            esperar_remoto(pg)
            c = pg.evaluate("async () => (await SRP.almacen.todosLocales('usuarios')).map(u => [u.id, 'correo' in u])")
            ok(c == [[CABO['id'], True]], 'el cabo baja sólo las cuentas que ve —aquí, la suya— y sólo la suya trae correo: %s' % c)

            # Lo enviado llega del servidor y se ve, sin guardarse en el teléfono
            ok(pg.evaluate(CREAR, JPEG) == ['recibido'] * 3 + [201], 'el cabo manda al servidor una jornada y dos árboles, y la fotografía del primero')
            abrir(pg)
            esperar_remoto(pg)
            v = pg.evaluate(VISTA, 'registros')
            n = pg.evaluate("async () => [(await SRP.almacen.todosLocales('plantaciones')).length, (await SRP.almacen.todosLocales('jornadas')).length, (await SRP.almacen.todos('plantaciones')).length]")
            ok(v['total'] == 'Total: 2 registros' and v['franja'] is None and n == [2, 1, 2],
               'al abrir, lo enviado llega del servidor y se ve en Mis registros; su jornada abierta y los árboles que registró en ella se guardan para seguir sin señal (D364): %s, %s' % (v, n))
            v = pg.evaluate(VISTA, 'jornadas')
            ok(v['total'] == '1 jornada · 2 árboles', 'y en Jornadas: %s' % v['total'])

            # Las fotografías de lo enviado se piden al servidor; la que no llegó no se ve rota
            m = pg.evaluate(MINIATURAS)
            ok(m == [{'img': [False, True, True], 'vacia': False}, {'img': [True, False, True], 'vacia': True}],
               'en Mis registros, la fotografía del servidor se ve, y en lugar de la que nunca llegó queda la miniatura vacía: %s' % m)
            g = pg.evaluate("""async () => { SRP.app.mostrarVista('galeria'); await new Promise(r => setTimeout(r, 1500));
              const r = [...SRP.remoto.plantaciones.values()].find(x => x.foto_id && document.querySelector('.galeria-foto img[src$="' + x.foto_id + '"]:not([hidden])'));
              const b = r ? await SRP.foto.bytes(r) : null;
              return { cuadros: [...document.querySelectorAll('#galeria-rejilla > li')].filter(li => !li.hidden).length, bytes: b ? b.datos.length : null, tipo: b && b.tipo,
                locales: (await SRP.almacen.todosLocales('plantaciones')).filter(x => x.foto_base64).length }; }""")
            ok(g == {'cuadros': 1, 'bytes': len(__import__('base64').b64decode(JPEG)), 'tipo': 'image/jpeg', 'locales': 0},
               'en Fotografías se ve la del servidor, se descarga entera y la fotografía no queda en el teléfono; la que no llegó no ocupa cuadro: %s' % g)

            # Los parámetros del servidor valen en el teléfono, y se quedan para abrir sin señal
            apoyo('parametro', {'clave': 'JORNADA.DUPLICADO_M', 'valor': 7, 'id': CABO['id']})
            abrir(pg)
            esperar_remoto(pg)
            ok(pg.evaluate("() => SRP.CONFIG.JORNADA.DUPLICADO_M") == 7, 'un parámetro cambiado en el servidor llega al teléfono')

            # Sin señal: sólo lo del teléfono, con su aviso, y los últimos parámetros
            ctx.route('**/srp/api/**', lambda r: r.abort())
            abrir(pg)
            esperar_remoto(pg, ('sin-senal',))
            v = pg.evaluate(VISTA, 'registros')
            ok(v['franja'] and 'Sin señal' in v['franja'] and 'Se ve sólo lo que guarda este teléfono' in v['franja'] and 'aparece solo cuando la señal alcance' in v['franja'] and v['total'] == 'Total: 2 registros en este teléfono',
               'sin señal, Mis registros dice por qué no se ve todo lo enviado y enseña sólo lo del teléfono, con la jornada abierta: %s' % v)
            v = pg.evaluate(VISTA, 'supervision')
            oculto = pg.evaluate("() => getComputedStyle(document.getElementById('sup-nota')).display")
            ok(v['aviso'] and 'Sin señal' in v['aviso'] and 'Mi avance se arma con lo que ya envió' in v['aviso'] and oculto == 'none',
               'y Mi avance enseña sólo su aviso, en lugar de las cifras: %s' % v['aviso'])
            ok(pg.evaluate("() => SRP.CONFIG.JORNADA.DUPLICADO_M") == 7, 'sin señal se abre con los últimos parámetros del servidor')
            ctx.unroute('**/srp/api/**')

            # El servidor falla al dar lo enviado: se dice distinto
            ctx.route('**/srp/api/jornadas*', lambda r: r.fulfill(status=500, content_type='application/json', body='{"codigo":"ERROR","mensaje":"Falla de prueba."}'))
            abrir(pg)
            esperar_remoto(pg, ('error',))
            v = pg.evaluate(VISTA, 'registros')
            ok(v['franja'] and 'No se pudo traer lo enviado' in v['franja'], 'si el servidor falla, la franja lo dice: %s' % v['franja'])
            ctx.unroute('**/srp/api/jornadas*')

            # ---------- El envío real, capturando en la pantalla ----------
            foto = os.path.join(fotos, 'prueba-arbol.jpg')   # se va con la carpeta de la prueba
            Image.new('RGB', (64, 48), (40, 120, 60)).save(foto, 'JPEG')
            abrir(pg)
            esperar_remoto(pg)
            jid = iniciar_jornada(pg, 'Jornada del envío real')
            esperar_cola(pg)
            ok(apoyo('leer', {'id': jid})['jornada'] == {'estatus': 'abierta', 'reporte': False, 'nombre': 'Jornada del envío real', 'relevo_id': None} and pg.evaluate(LOCAL, jid)['jornada'],
               'la jornada iniciada en la pantalla llega al servidor y se queda en el teléfono, porque está abierta')
            a1 = registrar(pg, foto)
            esperar_cola(pg)
            srv = apoyo('leer', {'id': a1})
            loc = pg.evaluate(LOCAL, a1)
            ok(srv['arbol'] and re.match(r'^[A-Z]{3}-\d{3}-\d{5}$', srv['arbol']['folio'] or '') and loc['arbol'] and loc['arbol']['folio'] == srv['arbol']['folio'] and srv['fotos'] == 1,
               'el árbol registrado llega al servidor con su fotografía, y el folio que asignó el servidor vuelve al teléfono: %s' % srv['arbol'])
            ok(loc['arbol'] and loc['arbol'].get('calle_estado') in ('ok', 'lejos') and loc['arbol'].get('calle_version') == '1.0.0',
               'y también la calle que le puso el servidor, con la versión de la capa: %s' % (loc['arbol'] and [loc['arbol'].get(k) for k in ('calle_estado', 'calle', 'calle_version')]))
            franja =pg.evaluate("() => document.getElementById('franja-guardado-envio') && document.getElementById('franja-guardado-envio').textContent")
            ok(franja and franja.startswith('enviado '), 'la franja «Guardado» dice que se envió: %s' % franja)

            # Sin señal se queda en la cola, y sale al volver
            ctx.route('**/srp/api/**', lambda r: r.abort())
            a2 = registrar(pg)
            pg.wait_for_timeout(800)
            c = pg.evaluate("""() => ({ estado: SRP.cola.estado('%s'), cola: SRP.cola.ops.length, pastilla: document.getElementById('conexion').textContent.trim() })""" % a2)
            ok(c['estado'] == 'por_enviar' and c['cola'] == 1 and 'por enviar' in c['pastilla'], 'sin conexión, el árbol queda por enviar y la pastilla lo cuenta: %s' % c)
            ctx.unroute('**/srp/api/**')
            pg.evaluate("() => SRP.envio.enviar({ manual: true })")
            esperar_cola(pg)
            ok(apoyo('leer', {'id': a2})['arbol'] is not None and pg.evaluate("() => SRP.cola.ops.length") == 0, 'al volver la conexión sale solo lo que esperaba')

            # Una corrección viaja como cambio de ese árbol
            corregir(pg, a1, 'Corregido en el teléfono')
            esperar_cola(pg)
            ok(apoyo('leer', {'id': a1})['arbol']['comentarios'] == 'Corregido en el teléfono', 'la corrección de un árbol enviado llega al servidor')

            # Lo que el servidor no acepta se queda con su motivo: otra persona cambió el árbol antes
            apoyo('tocar', {'id': a2, 'comentarios': 'Cambiado por otra persona', 'por': ADMIN['id']})
            corregir(pg, a2, 'Cambiado en el teléfono')
            rechazados(pg, 1)
            x = pg.evaluate("() => { const o = SRP.cola.ops.find(o => o.rechazo); return { codigo: o.rechazo.codigo, aviso: document.getElementById('aviso').textContent, estado: SRP.cola.estado(o.registro_id) }; }")
            ok(x['codigo'] == 'VERSION_VIEJA' and 'Alguien más cambió este registro' in x['aviso'] and 'Revisar' in x['aviso'] and x['estado'] == 'rechazado' and apoyo('leer', {'id': a2})['arbol']['comentarios'] == 'Cambiado por otra persona',
               'si alguien cambió el árbol antes, el servidor no escribe encima: el cambio se queda en el teléfono con su motivo, y se dice: %s' % x)

            # ---------- Lo que el servidor no aceptó, resuelto desde la pantalla ----------
            # La franja roja y la marca de la tarjeta lo dicen; «Revisar» abre la ventana
            marca = pg.evaluate(MARCA, a2)
            f = pg.evaluate(FRANJA)
            ok(f['ver'] and f['texto'].startswith('El servidor no aceptó 1 cambio. Siguen guardados en el teléfono') and f['boton'] == 'Revisar' and marca and 'No se pudo enviar' in marca,
               'la franja de arriba dice que el servidor no aceptó un cambio, con «Revisar», y la tarjeta del árbol dice «No se pudo enviar»: %s · %s' % (f, marca))
            folio2 = pg.evaluate(LOCAL, a2)['arbol']['folio']
            v = revisar(pg)
            ok(len(v) == 1 and v[0]['titulo'] == 'Ahuehuete · ' + folio2 and v[0]['que'] == 'Corrección: comentarios' and v[0]['porque'].startswith('Por qué: Alguien más cambió este registro antes')
               and v[0]['botones'] == ['Enviar mi cambio otra vez', 'Quedarme con lo del servidor'],
               'la ventana dice de qué árbol es el cambio, qué se cambió y por qué no se aceptó, con «Enviar mi cambio otra vez» y «Quedarme con lo del servidor»: %s' % v)
            pg.click('#lista-rechazos button[data-accion="reenviar"]')
            esperar_cola(pg)
            loc = pg.evaluate(LOCAL, a2)['arbol']
            ok(apoyo('leer', {'id': a2})['arbol']['comentarios'] == 'Cambiado en el teléfono' and loc['comentarios'] == 'Cambiado en el teléfono'
               and pg.evaluate("() => !document.getElementById('dlg-rechazos').open") and not pg.evaluate(FRANJA)['ver'],
               '«Enviar mi cambio otra vez» lo aplica sobre lo que hay ahora en el servidor; la ventana se cierra y la franja se va')

            # «Quedarme con lo del servidor»: el teléfono toma lo que dejó la otra persona
            apoyo('tocar', {'id': a2, 'comentarios': 'Lo dejó otra persona', 'por': ADMIN['id']})
            corregir(pg, a2, 'Otro cambio en el teléfono')
            rechazados(pg, 1)
            revisar(pg)
            pg.click('#lista-rechazos button[data-accion="servidor"]')
            esperar_cola(pg)
            loc = pg.evaluate(LOCAL, a2)['arbol']
            ok(apoyo('leer', {'id': a2})['arbol']['comentarios'] == 'Lo dejó otra persona' and loc['comentarios'] == 'Lo dejó otra persona' and pg.evaluate("() => SRP.cola.ops.length") == 0,
               '«Quedarme con lo del servidor» deja el árbol como lo cambió la otra persona, también en el teléfono, y su cambio sale de la cola: %s' % loc['comentarios'])

            # Uno más, que se queda sin resolver para lo que sigue
            apoyo('tocar', {'id': a2, 'comentarios': 'Otra vez otra persona', 'por': ADMIN['id']})
            corregir(pg, a2, 'Cambio que se queda')
            rechazados(pg, 1)

            # Al cerrar la jornada y entregar su reporte, lo recibido sale del teléfono; lo rechazado se queda
            pg.evaluate("async id => { const j = await SRP.almacen.uno('jornadas', id); await SRP.activa.cambiarEstatus(j, 'cerrada'); }", jid)
            esperar_cola(pg, 1)
            pg.evaluate("async id => { const j = await SRP.almacen.uno('jornadas', id); await SRP.reportes.marcarGenerado(j, null); }", jid)
            esperar_cola(pg, 1)
            srv = apoyo('leer', {'id': jid})['jornada']
            loc = pg.evaluate("""async ([j, a1, a2]) => ({ jornada: !!(await SRP.almacen.unoLocal('jornadas', j)), a1: !!(await SRP.almacen.unoLocal('plantaciones', a1)),
              a2: !!(await SRP.almacen.unoLocal('plantaciones', a2)), seVe: !!(await SRP.almacen.uno('plantaciones', a1)) })""", [jid, a1, a2])
            ok(srv == {'estatus': 'cerrada', 'reporte': True, 'nombre': 'Jornada del envío real', 'relevo_id': None} and loc == {'jornada': False, 'a1': False, 'a2': True, 'seVe': True},
               'cerrada y con su reporte, la jornada sale del teléfono con lo recibido, y se sigue viendo como enviado; el árbol con un cambio rechazado se queda: %s' % loc)

            # El historial de un árbol que ya salió del teléfono lo cuenta el servidor
            h = pg.evaluate(HISTORIAL, a1)
            ok(len(h) >= 3 and ': creado por' in h[0] and ': folio asignado por el servidor' in h[1] and any(': editado por' in x and 'comentarios' in x for x in h[2:]),
               'el historial de un árbol que ya salió del teléfono lo trae el servidor: alta, folio y corrección, en orden: %s' % h)

            # Dos altas con datos que el servidor no acepta: el punto quedó fuera de la Ciudad
            j2 = iniciar_jornada(pg, 'Jornada de los rechazos')
            esperar_cola(pg, 1)
            # Sin señal para el teléfono, que entonces no intenta enviar: lo que se mueve en su almacén viaja en el alta
            ctx.set_offline(True)
            b1, b2 = registrar(pg), registrar(pg)
            pg.evaluate("""async ids => { for (const id of ids) { const r = await SRP.almacen.unoLocal('plantaciones', id);
              await SRP.almacen.ponerLocal('plantaciones', Object.assign({}, r, { lat: 20.6, lng: -98.9 })); } }""", [b1, b2])
            ctx.set_offline(False)
            pg.evaluate("() => SRP.envio.enviar({ manual: true })")
            rechazados(pg, 3)
            f = pg.evaluate(FRANJA)
            v = {x['id']: x for x in revisar(pg)}
            ok(f['texto'].startswith('El servidor no aceptó 3 cambios.') and len(v) == 3 and all(v[b]['titulo'] == 'Ahuehuete · nuevo, sin folio' and v[b]['que'] == 'Alta del árbol, en la jornada «Jornada de los rechazos»'
               and v[b]['porque'] == 'Por qué: El punto está fuera de la Ciudad de México. Revise las coordenadas.' and v[b]['botones'] == ['Corregir', 'Eliminar este registro'] for b in (b1, b2)),
               'un alta con datos que no pasan dice el motivo del servidor, con «Corregir» y «Eliminar este registro»: %s' % ([f['texto']] + [v.get(b) for b in (b1, b2)],))

            # «Corregir» abre el árbol en el formulario; al guardarlo, se vuelve a enviar
            pg.click('#lista-rechazos li[data-n="%s"] button[data-accion="corregir"]' % v[b1]['n'])
            pg.wait_for_timeout(700)
            editando = pg.evaluate("() => [SRP.app.vista, SRP.formulario.estado.editando && SRP.formulario.estado.editando.id, document.getElementById('dlg-rechazos').open]")
            pg.click('#btn-ubicacion'); pg.wait_for_timeout(900)
            pg.click('#form-plantacion button[type=submit]'); pg.wait_for_timeout(800)
            if pg.is_visible('#dlg-confirmar'): pg.click('#btn-confirmar-si'); pg.wait_for_timeout(800)
            if pg.is_visible('#dlg-resumen'): pg.click('#btn-resumen-guardar'); pg.wait_for_timeout(700)
            pg.wait_for_function("id => !SRP.cola.de(id).length && !SRP.envio.enviando", arg=b1, timeout=30000)
            srv = apoyo('leer', {'id': b1})['arbol']
            ok(editando == ['registrar', b1, False] and srv and re.match(r'^[A-Z]{3}-\d{3}-\d{5}$', srv['folio'] or '') and pg.evaluate("() => SRP.cola.rechazadas().length") == 2,
               '«Corregir» abre el árbol en el formulario y, corregido, se envía solo y vuelve con su folio: %s · %s' % (editando, srv))

            # «Eliminar este registro» lo quita del teléfono con su historial, después de confirmar
            revisar(pg)
            pg.click('#lista-rechazos li[data-n="%s"] button[data-accion="eliminar"]' % v[b2]['n'])
            pg.wait_for_selector('#dlg-confirmar[open]')
            confirma = pg.evaluate("() => [document.getElementById('dlg-confirmar-texto').textContent, document.getElementById('dlg-confirmar-nota').textContent]")
            pg.click('#btn-confirmar-si')
            pg.wait_for_function("id => !SRP.cola.de(id).length", arg=b2, timeout=10000)
            pg.wait_for_timeout(500)
            quedo = pg.evaluate("""async id => ({ arbol: !!(await SRP.almacen.uno('plantaciones', id)), historial: (await SRP.almacen.porIndiceLocal('bitacora', 'entidad_id', id)).length,
              ventana: document.getElementById('dlg-rechazos').open, items: document.querySelectorAll('#lista-rechazos > li').length })""", b2)
            ok(confirma[0] == '¿Eliminar el Ahuehuete de este teléfono?' and 'No se puede deshacer' in confirma[1] and quedo == {'arbol': False, 'historial': 0, 'ventana': True, 'items': 1}
               and apoyo('leer', {'id': b2})['arbol'] is None,
               '«Eliminar este registro» pide confirmación y lo quita del teléfono con su historial; nunca llegó al servidor, y la ventana sigue con lo que falta: %s · %s' % (confirma, quedo))
            pg.click('#dlg-rechazos .dialogo-cerrar')

            # Una corrección de la jornada que el servidor no acepta: la tarjeta lo dice, y «Descartar mi cambio»
            pg.evaluate("""async id => { const j = await SRP.almacen.unoLocal('jornadas', id);
              await SRP.almacen.guardarConBitacora('jornadas', Object.assign({}, j, { nombre: '' }), SRP.bitacora.entrada('EDITADO', 'jornada', id, 'Campos: nombre'), 'jornada.editar'); }""", j2)
            rechazados(pg, 2)
            pg.evaluate("SRP.app.mostrarVista('jornadas')"); pg.wait_for_timeout(1200)
            tarjeta = pg.evaluate("id => { const li = document.querySelector('#lista-jornadas li[data-clave=\"' + id + '\"]'); return li ? li.querySelector('.jornada-marcas').textContent : null; }", j2)
            v = {x['id']: x for x in revisar(pg)}
            ok(tarjeta and 'No se pudo enviar' in tarjeta and v[j2]['titulo'] == 'Jornada «sin nombre»' and v[j2]['que'] == 'Corrección: nombre' and v[j2]['botones'] == ['Corregir', 'Descartar mi cambio'],
               'la tarjeta de la jornada dice «No se pudo enviar», y la ventana ofrece «Corregir» y «Descartar mi cambio»: %s · %s' % (tarjeta, v.get(j2)))
            pg.click('#lista-rechazos li[data-n="%s"] button[data-accion="descartar"]' % v[j2]['n'])
            pg.wait_for_selector('#dlg-confirmar[open]')
            pg.click('#btn-confirmar-si')
            pg.wait_for_function("id => !SRP.cola.de(id).length", arg=j2, timeout=10000)
            pg.wait_for_timeout(500)
            loc = pg.evaluate(LOCAL, j2)['jornada']
            f = pg.evaluate(FRANJA)
            ok(loc and loc['nombre'] == 'Jornada de los rechazos' and apoyo('leer', {'id': j2})['jornada']['nombre'] == 'Jornada de los rechazos' and f['texto'].startswith('El servidor no aceptó 1 cambio.'),
               '«Descartar mi cambio» deja la jornada en el teléfono como la tiene el servidor, y la franja cuenta lo que falta: %s · %s' % (loc and loc['nombre'], f['texto']))
            pg.click('#dlg-rechazos .dialogo-cerrar')
            # Cerrada y con su reporte, sale del teléfono con su árbol
            pg.evaluate("async id => { const j = await SRP.almacen.uno('jornadas', id); await SRP.activa.cambiarEstatus(j, 'cerrada'); }", j2)
            esperar_cola(pg, 1)
            pg.evaluate("async id => { const j = await SRP.almacen.uno('jornadas', id); await SRP.reportes.marcarGenerado(j, null); }", j2)
            esperar_cola(pg, 1)

            # ---------- La cola de envío: nada se queda atorado ni se pierde ----------
            # Queda en la cola el cambio rechazado de a2, sin resolver
            j3 = iniciar_jornada(pg, 'Jornada de la cola')
            esperar_cola(pg, 1)
            c1 = registrar(pg)
            esperar_cola(pg, 1)
            # Sin señal, una corrección que deja todo igual y después eliminar el árbol: al volver la señal, la eliminación llega
            ctx.route('**/srp/api/**', lambda r: r.abort())
            guardar_sin_cambios(pg, c1)
            eliminar_arbol(pg, c1)
            cola = pg.evaluate(COLA)
            ctx.unroute('**/srp/api/**')
            pg.evaluate("() => SRP.envio.enviar({ manual: true })")
            esperar_cola(pg, 1)
            ok(apoyo('leer', {'id': c1})['arbol']['estatus'] == 'eliminado' and pg.evaluate("id => SRP.cola.de(id).length", c1) == 0,
               'una corrección que al final dejó todo igual, sin señal, no atora lo que sigue: la eliminación del árbol llega al servidor: %s' % cola)
            # Lo mismo con la jornada: el nombre cambiado y vuelto a dejar, y luego cerrarla. La pastilla cuenta la jornada
            ctx.route('**/srp/api/**', lambda r: r.abort())
            pg.evaluate(RENOMBRAR, [j3, 'Otro nombre']); pg.evaluate(RENOMBRAR, [j3, 'Jornada de la cola'])
            pg.evaluate("async id => { const j = await SRP.almacen.uno('jornadas', id); await SRP.activa.cambiarEstatus(j, 'cerrada'); }", j3)
            pg.wait_for_timeout(800)
            pastilla = pg.evaluate(PASTILLA)
            ctx.unroute('**/srp/api/**')
            pg.evaluate("() => SRP.envio.enviar({ manual: true })")
            esperar_cola(pg, 1)
            ok(apoyo('leer', {'id': j3})['jornada']['estatus'] == 'cerrada' and pastilla[0].endswith('· 2 por enviar') and '1 registro y 1 jornada por enviar' in pastilla[1],
               'con la jornada: el cierre llega, y mientras espera la pastilla la cuenta: %s' % pastilla)

            # La respuesta de una corrección se pierde, aunque el servidor la aplicó, y se corrige otra vez: llega la segunda, sin un falso rechazo
            j4 = iniciar_jornada(pg, 'Jornada de la cola, otra')
            esperar_cola(pg, 1)
            c2 = registrar(pg)
            esperar_cola(pg, 1)
            ctx.route('**/srp/api/envios', lambda r: (r.fetch(), r.abort()))
            corregir(pg, c2, 'Primera corrección')
            pg.wait_for_function("id => SRP.cola.de(id).some(o => o.enviado) && !SRP.envio.enviando", arg=c2, timeout=30000)
            ctx.unroute('**/srp/api/envios')
            aplicada = apoyo('leer', {'id': c2})['arbol']['comentarios']
            ctx.route('**/srp/api/**', lambda r: r.abort())
            corregir(pg, c2, 'Segunda corrección')
            cola = pg.evaluate(COLA)
            ctx.unroute('**/srp/api/**')
            pg.evaluate("() => SRP.envio.enviar({ manual: true })")
            esperar_cola(pg, 1)
            ok(aplicada == 'Primera corrección' and apoyo('leer', {'id': c2})['arbol']['comentarios'] == 'Segunda corrección' and pg.evaluate("() => SRP.cola.rechazadas().length") == 1,
               'la corrección que salió sin respuesta vuelve a salir igual y la segunda va aparte: llega, sin «se cambió desde otro teléfono»: %s' % cola)

            # Un «correcto» que no es del servicio —un portal de wifi— a la subida de la fotografía: se queda en la cola y llega después
            ctx.route('**/srp/api/fotos/**', lambda r: r.fulfill(status=200, content_type='text/html', body='<html><body>Portal de la red</body></html>')
                      if r.request.method == 'PUT' else r.continue_())
            c3 = registrar(pg, foto)
            pg.wait_for_function("id => SRP.cola.de(id).every(o => o.tipo === 'foto') && !SRP.envio.enviando", arg=c3, timeout=30000)
            pg.wait_for_timeout(500)
            quedo, sin = pg.evaluate("id => SRP.cola.de(id).map(o => o.tipo)", c3), apoyo('leer', {'id': c3})['fotos']
            ctx.unroute('**/srp/api/fotos/**')
            pg.evaluate("() => SRP.envio.enviar({ manual: true })")
            esperar_cola(pg, 1)
            ok(quedo == ['foto'] and sin == 0 and apoyo('leer', {'id': c3})['fotos'] == 1,
               'una respuesta «200» que no es del servicio no da la fotografía por subida: se queda en la cola y llega cuando contesta el servicio')

            # Sin espacio al poner en el teléfono lo que respondió el servidor: el árbol sigue en la cola y, al volver a enviar, recibe su folio
            ctx.route('**/srp/api/**', lambda r: r.abort())
            c4 = registrar(pg)
            pg.wait_for_timeout(1000); pg.wait_for_function("() => !SRP.envio.enviando", timeout=30000)
            ctx.unroute('**/srp/api/**')
            pg.evaluate(SIN_ESPACIO_UNA_VEZ)
            error = pg.evaluate("async () => { try { await SRP.envio.enviar({ manual: true }); return ''; } catch (e) { return e.name; } }")
            sigue = pg.evaluate("id => SRP.cola.de(id).length", c4)
            pg.evaluate("() => SRP.envio.enviar({ manual: true })")
            esperar_cola(pg, 1)
            srv, loc = apoyo('leer', {'id': c4})['arbol'], pg.evaluate(LOCAL, c4)['arbol']
            ok(error == 'QuotaExceededError' and sigue == 1 and srv['folio'] and loc['folio'] == srv['folio'],
               'sin espacio al recibir la respuesta, el árbol no sale de la cola, y con espacio recibe su folio: %s · %s' % (srv['folio'], loc['folio']))

            # La jornada se elimina en el servidor, desde otro teléfono, mientras el cabo sigue registrando en ella
            j5 = iniciar_jornada(pg, 'Jornada que se elimina')
            esperar_cola(pg, 1)
            eliminada = pg.evaluate(ELIMINAR_EN_SERVIDOR, j5)
            c5 = registrar(pg)
            rechazados(pg, 2)
            v = {x['id']: x for x in revisar(pg)}
            sigue = [pg.evaluate(LOCAL, j5)['jornada'] is None, pg.evaluate("() => SRP.activa.jornada && SRP.activa.jornada.id") != j5]
            ok(eliminada == 'recibido' and c5 in v and v[c5]['que'] == 'Alta del árbol, en la jornada «Jornada que se elimina»'
               and v[c5]['porque'] == 'Por qué: Esa jornada se eliminó en el servidor. Páselo a otra jornada suya para enviarlo.'
               and v[c5]['botones'] == ['Pasar a otra jornada', 'Eliminar este registro'] and sigue == [True, True],
               'un árbol de una jornada eliminada en el servidor no se queda esperando: va a «Revisar» con el motivo, y la jornada sale del teléfono: %s · %s' % (v.get(c5), sigue))
            pg.click('#dlg-rechazos .dialogo-cerrar')
            j6 = iniciar_jornada(pg, 'Jornada a la que pasa')
            esperar_cola(pg, 2)
            revisar(pg)
            pg.click('#lista-rechazos li[data-n="%s"] button[data-accion="mover"]' % v[c5]['n'])
            pg.wait_for_selector('#dlg-mover-jornada[open]')
            destinos = pg.evaluate("() => [...document.querySelectorAll('#lista-mover-jornadas button[data-id]')].map(b => b.dataset.id)")
            pg.click('#lista-mover-jornadas button[data-id="%s"]' % j6)
            pg.wait_for_function("id => !SRP.cola.de(id).length && !SRP.envio.enviando", arg=c5, timeout=30000)
            srv = apoyo('leer', {'id': c5})['arbol']
            abiertas = [apoyo('leer', {'id': d})['jornada']['estatus'] == 'abierta' for d in destinos]
            ok({j4, j6} <= set(destinos) and all(abiertas) and srv and srv['jornada_id'] == j6 and re.match(r'^[A-Z]{3}-\d{3}-\d{5}$', srv['folio'] or ''),
               '«Pasar a otra jornada» ofrece sólo las abiertas del cabo y, elegida una, el árbol llega en ella con su folio: %s · %d destinos, abiertas %s' % (srv, len(destinos), abiertas))

            # Guardar en una jornada que ya se cerró dice que está cerrada, no que falta permiso
            pg.evaluate("SRP.app.mostrarVista('registrar')"); pg.wait_for_timeout(500)
            activa = pg.evaluate("() => SRP.activa.jornada.id")
            pg.evaluate("async id => { const j = await SRP.almacen.unoLocal('jornadas', id); await SRP.almacen.ponerLocal('jornadas', Object.assign({}, j, { estatus: 'cerrada' })); }", activa)
            registrar(pg)
            aviso = pg.evaluate(AVISO)
            pg.evaluate("async id => { const j = await SRP.almacen.unoLocal('jornadas', id); await SRP.almacen.ponerLocal('jornadas', Object.assign({}, j, { estatus: 'abierta' })); }", activa)
            pg.evaluate("() => { SRP.formulario.limpiar(true); return SRP.activa.preparar(); }")
            ok('Esta jornada ya está cerrada: inicie otra en Nuevo registro o reábrala en Jornadas.' in aviso, 'guardar en una jornada ya cerrada lo dice así: %s' % aviso)

            # Lo que limpia el teléfono lo decide lo que espera en su almacén, no lo que esta pestaña tiene en memoria
            x = pg.evaluate(LIMPIAR_AJENO, HOY)
            ok(x == [True, False], 'con un alta en el almacén que esta pestaña no tiene en memoria, el árbol de una jornada reportada se queda; sin ella, sale: %s' % x)

            # Lo que no sale aunque hay conexión pone la pastilla en rojo, y la guía dice qué hacer
            w = pg.evaluate(ATORADO)
            ok(w[0] == 'atraso' and 'no salen desde hace más de 30 minutos, aunque hay conexión' in w[1], 'lo que lleva más de 30 minutos sin salir con conexión se ve: %s' % w)

            # ---------- Una pestaña a la vez ----------
            otra = ctx.new_page()
            otra.on('pageerror', lambda e: errores.append(str(e)))
            abrir(otra)
            pg.wait_for_selector('#dlg-turno[open]', timeout=10000)
            t = [pg.evaluate("() => [SRP.turno.mia(), document.getElementById('dlg-turno-titulo').textContent, document.getElementById('btn-turno-usar').textContent.trim()]"),
                 otra.evaluate("() => [SRP.turno.mia(), document.getElementById('dlg-turno').open, !!SRP.sesion.usuario]")]
            envio = pg.evaluate("() => SRP.envio.enviar({ manual: true })")
            pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
            ok(t == [[False, 'El SRP se abrió en otra pestaña', 'Usar aquí'], [True, False, True]] and envio is None and pg.evaluate("() => document.getElementById('dlg-turno').open"),
               'al abrir el SRP en otra pestaña, la de antes se detiene con su aviso, que no se cierra con Escape, y ya no envía: %s' % t)
            with pg.expect_navigation():
                pg.click('#btn-turno-usar')
            pg.wait_for_selector('html[data-listo]')
            otra.wait_for_selector('#dlg-turno[open]', timeout=10000)
            ok(pg.evaluate("() => SRP.turno.mia() && !document.getElementById('dlg-turno').open && !!SRP.sesion.usuario") and otra.evaluate("() => !SRP.turno.mia()"),
               '«Usar aquí» trae el trabajo a esa pestaña y la otra se detiene')
            otra.close()
            esperar_remoto(pg)

            # ---------- Las fechas ----------
            # Ninguna antes del 01-OCT-2024, cuando empezó el programa: tampoco el año tecleado con dos cifras
            pg.evaluate("SRP.app.mostrarVista('registrar')"); pg.wait_for_timeout(500)
            if pg.is_hidden('#panel-iniciar-jornada'):
                pg.click('#btn-jornada-cambiar'); pg.wait_for_timeout(200); pg.click('#btn-cambiar-nueva'); pg.wait_for_timeout(300)
            pg.fill('#ini-nombre', 'Jornada de las fechas'); pg.select_option('#ini-programa', 'p-refor'); pg.fill('#ini-meta', '5')
            pg.click('#btn-ini-detectar'); pg.wait_for_timeout(900)
            pg.fill('#ini-fecha', '0026-10-19'); pg.click('#btn-iniciar-jornada'); pg.wait_for_timeout(500)
            e = pg.evaluate("() => (document.getElementById('ini-fecha-error') || {}).textContent || ''")
            ok(e.strip() == 'La fecha no puede ser anterior al 01-OCT-2024, cuando empezó el programa.' and pg.is_visible('#panel-iniciar-jornada'),
               'una fecha con el año de dos cifras (0026) no inicia la jornada: lo dice en su campo: %s' % e)
            # Una de hace más de 30 días se confirma: «Corregirla» vuelve al campo, «Sí, es correcta» la inicia
            vieja = (datetime.date.fromisoformat(HOY) - datetime.timedelta(days=40)).isoformat()
            pg.fill('#ini-fecha', vieja); pg.click('#btn-iniciar-jornada'); pg.wait_for_selector('#dlg-confirmar[open]')
            c = pg.evaluate(CONFIRMAR)
            pg.click('#btn-confirmar-no'); pg.wait_for_timeout(400)
            corregir_fecha = [pg.is_visible('#panel-iniciar-jornada'), pg.evaluate("() => document.activeElement.id")]
            pg.click('#btn-iniciar-jornada'); pg.wait_for_selector('#dlg-confirmar[open]'); pg.click('#btn-confirmar-si'); pg.wait_for_timeout(900)
            j7 = pg.evaluate("SRP.activa.jornada && SRP.activa.jornada.id")
            esperar_cola(pg, 1)
            ok(c == {'titulo': '¿La fecha es correcta?', 'pregunta': 'El %s fue hace 40 días.' % fecha_corta(vieja), 'puntos': [], 'botones': ['Sí, es correcta', 'Corregirla']}
               and corregir_fecha == [True, 'ini-fecha'] and pg.evaluate(LOCAL, j7)['jornada']['fecha'] == vieja and apoyo('leer', {'id': j7})['jornada']['estatus'] == 'abierta',
               'una fecha de hace más de 30 días pregunta si es correcta; «Corregirla» vuelve al campo y «Sí, es correcta» inicia la jornada: %s · %s' % (c, corregir_fecha))
            # Sus árboles llevan esa fecha sin volver a preguntar
            c7 = registrar(pg)
            esperar_cola(pg, 1)
            ok(c7 and pg.evaluate(LOCAL, c7)['arbol']['fecha_plantacion'] == vieja and apoyo('leer', {'id': c7})['arbol'] is not None,
               'el árbol de esa jornada lleva su fecha y llega, sin volver a preguntar')

            # La carga masiva tampoco acepta fechas antes del programa ni años absurdos: la revisión, sin cargar nada
            g = pg.evaluate("""() => SRP.carga.revisar([['Latitud', 'Longitud', 'Nombre científico', 'Fecha de plantación', 'Programa', 'Tipo de institución', 'Institución'],
                [19.3571, -99.0601, 'Fraxinus uhdei', '2024-09-30', 'Reforestación Urbana', 'Alcaldía', 'Iztapalapa'],
                [19.3572, -99.0602, 'Fraxinus uhdei', '19/10/1026', 'Reforestación Urbana', 'Alcaldía', 'Iztapalapa'],
                [19.3573, -99.0603, 'Fraxinus uhdei', 1, 'Reforestación Urbana', 'Alcaldía', 'Iztapalapa']], {}).problemas.filter(p => p.columna === 'Fecha de plantación').map(p => p.problema)""")
            ok(len(g) == 3 and all('es anterior al 01-OCT-2024, cuando empezó el programa.' in x for x in g),
               'la carga masiva rechaza el 30-SEP-2024, el año 1026 y el número 1 de Excel (31-DIC-1899): %s' % g)

            # La hora del teléfono que no cuadra con la del servidor se dice arriba, con cuánto y qué hacer
            def servidor_adelantado(route):
                r = route.fetch()
                cabeceras = dict(r.headers); cabeceras['date'] = email.utils.formatdate(time.time() + 3 * 86400, usegmt=True)
                route.fulfill(response=r, headers=cabeceras)
            ctx.route('**/srp/api/acceso/yo', servidor_adelantado)
            pg.evaluate("() => SRP.servidor.pedir('GET', '/acceso/yo')"); pg.wait_for_timeout(300)
            f1 = pg.evaluate(RELOJ)
            ctx.unroute('**/srp/api/acceso/yo')
            pg.evaluate("() => SRP.servidor.pedir('GET', '/acceso/yo')"); pg.wait_for_timeout(300)
            f2 = pg.evaluate(RELOJ)
            ok(f1 == [True, 'La hora de este teléfono está mal: va 3 días atrasada. Corríjala en los ajustes del teléfono: las fechas de los registros se toman de ella.'] and f2[0] is False,
               'con la hora del teléfono 3 días atrás de la del servidor, la franja lo dice; con la hora bien, se va: %s · %s' % (f1, f2))

            # «Hoy» es el de la Ciudad de México aunque el teléfono esté en otra zona; con la aplicación abierta de un
            # día para otro, el árbol de la mañana lleva la fecha de hoy y su campo se ve
            ayer = (datetime.date.fromisoformat(HOY) - datetime.timedelta(days=1)).isoformat()
            ctx3 = b.new_context(service_workers='block', timezone_id='Asia/Tokyo', geolocation={'latitude': 19.357, 'longitude': -99.06, 'accuracy': 5}, permissions=['geolocation'])
            ctx3.route('**/js/config.js*', config_real)
            ctx3.clock.install(time=datetime.datetime.fromisoformat(ayer + 'T23:50:00-06:00'))
            p3 = ctx3.new_page()
            p3.on('pageerror', lambda e: errores.append(str(e)))
            abrir(p3)
            zona = p3.evaluate("() => [SRP.util.fechaHoy(), SRP.envio.hora(new Date().toISOString())]")
            ok(zona == [ayer, '23:50'], 'con el teléfono en la zona de Tokio, «hoy» y la hora son los de la Ciudad de México: %s' % zona)
            entrar(p3, CABO['correo'], CLAVE)
            j8 = iniciar_jornada(p3, 'Jornada de medianoche', ayer)
            esperar_cola(p3)
            d1 = registrar(p3)
            esperar_cola(p3)
            p3.clock.fast_forward('01:00:00')
            # Sin salir de Nuevo registro, como queda la aplicación de noche
            p3.click('#btn-ubicacion'); p3.wait_for_timeout(900)
            p3.fill('#campo-especie', 'ahuehu'); p3.wait_for_timeout(200)
            p3.dispatch_event('.combo-opcion[data-id="ESP-0070"]', 'mousedown'); p3.wait_for_timeout(150)
            p3.click('#form-plantacion button[type=submit]'); p3.wait_for_timeout(800)
            if p3.is_visible('#dlg-confirmar'): p3.click('#btn-confirmar-si'); p3.wait_for_timeout(800)
            if p3.is_visible('#dlg-resumen'): p3.click('#btn-resumen-guardar'); p3.wait_for_timeout(700)
            d2 = p3.evaluate("SRP.formulario.estado.ultimoGuardado")
            esperar_cola(p3)
            m = [p3.evaluate(LOCAL, d1)['arbol']['fecha_plantacion'], p3.evaluate(LOCAL, d2)['arbol']['fecha_plantacion'], p3.is_visible('#caja-fecha-arbol'), p3.evaluate("() => SRP.util.fechaHoy()")]
            ok(d2 != d1 and m == [ayer, HOY, True, HOY] and apoyo('leer', {'id': d2})['arbol'] is not None,
               'el árbol de antes de medianoche lleva la fecha de ayer y el de después la de hoy, con su campo a la vista; llega: %s' % m)
            ctx3.close()

            # Las jornadas de esta parte, cerradas y con su reporte, salen del teléfono con sus árboles
            for j in (j3, j4, j6, j7):
                cerrar_y_reportar(pg, j)
            esperar_cola(pg, 1)

            # La sesión que vence a medio árbol no saca a nadie del formulario
            pg.evaluate("SRP.app.mostrarVista('registrar')")
            pg.wait_for_timeout(500)
            pg.fill('#campo-comentarios', 'A medias')
            pg.evaluate("() => SRP.sesion.perdida('Su sesión venció.')")
            sigue = pg.evaluate("() => [SRP.app.vista, !!SRP.sesion.usuario, document.getElementById('aviso').textContent]")
            ok(sigue[0] == 'registrar' and sigue[1] and 'Termine el árbol' in sigue[2], 'si la sesión vence con un árbol a medias, se avisa y no se pierde lo capturado: %s' % sigue)
            pg.evaluate("() => { SRP.formulario.limpiar(); SRP.sesion.perdida('Su sesión venció.'); }")
            ok(not dentro(pg), 'y sin árbol a medias, se pide entrar de nuevo')
            entrar(pg, CABO['correo'], CLAVE)

            # Volver a abrir: se entra sin esperar y se confirma la sesión
            pedidos.clear()
            abrir(pg)
            pg.wait_for_timeout(1500)
            ok(dentro(pg) and ('GET', '/acceso/yo') in pedidos, 'al volver a abrir se entra con la sesión guardada y el servidor la confirma')

            # Sin señal se entra igual
            ctx.route('**/srp/api/**', lambda r: r.abort())
            abrir(pg)
            pg.wait_for_timeout(1500)
            ok(dentro(pg) and pg.evaluate("() => !!SRP.sesion.usuario"), 'sin conexión con el servidor se abre igual, con la última sesión')
            ctx.unroute('**/srp/api/**')

            # Un cambio de la cuenta en el servidor llega al confirmar
            apoyo('renombrar', {'id': CABO['id'], 'nombre': CABO['nombre'] + ' Renombrada'})
            abrir(pg)
            pg.wait_for_function("n => document.getElementById('usuario-nombre').textContent === n", arg=CABO['nombre'] + ' Renombrada', timeout=10000)
            ok(True, 'un cambio de la cuenta en el servidor llega al teléfono al volver a abrir')

            # Sesión vencida: se vuelve a pedir la contraseña y lo guardado se queda
            apoyo('vencer', {'id': CABO['id']})
            abrir(pg)
            pg.wait_for_function("() => !document.getElementById('vista-acceso').hidden", timeout=10000)
            aviso = pg.evaluate("() => [...document.querySelectorAll('.aviso')].map(a => a.textContent).join(' ')")
            guardado = pg.evaluate("async () => ({ sesion: localStorage.getItem(SRP.CONFIG.CLAVE_SESION), instituciones: (await SRP.almacen.todos('instituciones')).length })")
            ok('Su sesión venció' in aviso and guardado['sesion'] is None and guardado['instituciones'] > 5,
               'con la sesión vencida en el servidor se vuelve a pedir la contraseña, se dice por qué y lo guardado se queda: %s' % guardado)
            entrar(pg, CABO['correo'], CLAVE)
            ok(dentro(pg), 'y se vuelve a entrar con la contraseña')

            # Con algo sin enviar, «Cerrar sesión» lo dice antes y ofrece enviarlo: aquí, el cambio rechazado de a2
            pg.click('#btn-cuenta'); pg.click('#btn-cerrar-sesion')
            pg.wait_for_selector('#dlg-confirmar[open]')
            c = pg.evaluate(CONFIRMAR)
            pg.click('#btn-confirmar-no'); pg.wait_for_timeout(400)
            cancelar = dentro(pg)
            pg.click('#btn-cuenta'); pg.click('#btn-cerrar-sesion')
            pg.wait_for_selector('#dlg-confirmar[open]')
            pg.click('#btn-confirmar-otro'); pg.wait_for_timeout(2500)
            ok(c == {'titulo': 'Cerrar sesión', 'pregunta': 'Tiene 1 registro sin enviar.',
                     'puntos': ['Se quedan en este teléfono y se envían cuando usted vuelva a entrar aquí.', 'Si entra otra persona, no se envían con su cuenta.'],
                     'botones': ['Enviar ahora', 'Cerrar sesión de todos modos', 'Cancelar']} and cancelar and dentro(pg),
               'con algo sin enviar, «Cerrar sesión» lo dice y ofrece enviarlo; «Cancelar» se queda, y si no sale todo, «Enviar ahora» tampoco cierra: %s' % c)

            # Cerrar sesión cierra también la del servicio
            antes = apoyo('sesiones', {'id': CABO['id']})
            pg.click('#btn-cuenta')
            pg.click('#btn-cerrar-sesion')
            pg.wait_for_selector('#dlg-confirmar[open]')
            pg.click('#btn-confirmar-si')
            pg.wait_for_timeout(1500)
            despues = apoyo('sesiones', {'id': CABO['id']})
            # La sesión de antes de la prueba de la sesión vencida sigue abierta en el servidor: se cuenta una menos
            ok(not dentro(pg) and antes['abiertas'] >= 1 and despues['abiertas'] == antes['abiertas'] - 1, '«Cerrar sesión» cierra también la sesión en el servidor: %s → %s' % (antes, despues))
            ok(pg.evaluate("() => [SRP.remoto.plantaciones.size, SRP.remoto.jornadas.size, SRP.remoto.estado]") == [0, 0, 'sin-cargar'], 'y suelta lo enviado que tenía en memoria')
            q = pg.evaluate("""async () => { const cola = new Set((await SRP.almacen.todosLocales('envios')).map(o => o.registro_id)), r = await SRP.almacen.todosLocales('plantaciones');
              return [cola.size, r.filter(x => !cola.has(x.id)).length]; }""")
            ok(q[0] == 1 and q[1] == 0, 'en el teléfono sólo queda lo que espera envío: %s' % q)
            abrir(pg)
            ok(not dentro(pg), 'y al volver a abrir se pide entrar')

            # La Administración: todas las cuentas, con correo, y todo lo enviado; cuánto tarda en llegar
            entrar(pg, ADMIN['correo'], CLAVE)
            t0 = time.time()
            esperar_remoto(pg)
            segundos = time.time() - t0
            a = pg.evaluate("""async () => ({ cuentas: (await SRP.almacen.todosLocales('usuarios')).filter(u => typeof u.correo === 'string').length,
                arboles: SRP.remoto.plantaciones.size, jornadas: SRP.remoto.jornadas.size,
                locales: (await SRP.almacen.todosLocales('plantaciones')).filter(r => !SRP.cola.de(r.id).length).length })""")
            ok(a['cuentas'] > 20 and a['arboles'] > 17000 and a['jornadas'] > 1000 and a['locales'] == 0,
               'la Administración baja todas las cuentas con su correo y trae todo lo enviado en %.1f s, sin guardarlo (en el teléfono sólo queda lo que espera envío): %s' % (segundos, a))

            # ---------- Los catálogos de la Administración, en el servidor ----------
            AREA = 'Área de la prueba de conexión ' + CORRIDA
            pg.evaluate("SRP.app.mostrarVista('catalogos')"); pg.wait_for_timeout(600)
            pg.click('#cat-tipos .chip[data-tipo="area"]'); pg.wait_for_timeout(1200)
            uso_sia = pg.evaluate("() => { const tr = document.querySelector('#tabla-catalogo tr[data-id=\"a-sia\"]'); return tr && tr.querySelector('td[data-etiqueta=\"Uso\"]').textContent; }")
            pg.click('#btn-cat-agregar'); pg.wait_for_timeout(300)
            pg.fill('#cat-nombre', AREA)
            clave = pg.input_value('#cat-clave')
            pg.click('#btn-cat-guardar')
            pg.wait_for_function("() => !document.getElementById('dlg-catalogo').open", timeout=15000)
            pg.wait_for_timeout(800)
            srv = apoyo('catalogo', {'tabla': 'areas', 'clave': clave})['fila']
            CATALOGO = """id => { const c = SRP.ref.catalogoPorId[id], tr = document.querySelector('#tabla-catalogo tr[data-id="' + id + '"]');
              return { local: c ? { nombre: c.nombre, activo: c.activo } : null, uso: tr ? tr.querySelector('td[data-etiqueta="Uso"]').textContent : null }; }"""
            loc = pg.evaluate(CATALOGO, srv and srv['id'])
            ok(srv and srv['nombre'] == AREA and srv['creado_por_id'] == ADMIN['id'] and loc == {'local': {'nombre': AREA, 'activo': True}, 'uso': 'Sin uso'} and uso_sia and 'cuenta' in uso_sia,
               'un área dada de alta en Catálogos llega al servidor y queda en el teléfono; el uso lo cuenta el servidor: %s · %s · %s' % (srv and srv['nombre'], loc, uso_sia))

            # Renombrar
            pg.click('#tabla-catalogo tr[data-id="%s"] .c-titulo' % srv['id']); pg.wait_for_timeout(300)
            pg.fill('#cat-nombre', AREA + ' renombrada')
            pg.click('#btn-cat-guardar')
            pg.wait_for_function("() => !document.getElementById('dlg-catalogo').open", timeout=15000)
            pg.wait_for_timeout(600)
            ok(apoyo('catalogo', {'tabla': 'areas', 'clave': clave})['fila']['nombre'] == AREA + ' renombrada' and pg.evaluate(CATALOGO, srv['id'])['local']['nombre'] == AREA + ' renombrada',
               'renombrarla también llega al servidor')

            # Otra Administración la cambia mientras ésta la edita: no escribe encima, y el formulario trae lo de la otra
            pg.click('#tabla-catalogo tr[data-id="%s"] .c-titulo' % srv['id']); pg.wait_for_timeout(300)
            pg.evaluate("([id, nombre]) => SRP.servidor.pedir('PUT', '/catalogos/areas/' + id, { nombre })", [srv['id'], AREA + ' por otra persona'])
            pg.fill('#cat-nombre', AREA + ' encima'); pg.click('#btn-cat-guardar'); pg.wait_for_timeout(2500)
            v = pg.evaluate("() => [document.getElementById('dlg-catalogo').open, document.getElementById('cat-nombre').value, document.getElementById('cat-version').hidden ? '' : document.getElementById('cat-version').textContent]")
            ok(v == [True, AREA + ' por otra persona', 'Alguien más cambió este valor mientras usted lo editaba. El formulario ya tiene lo que guardó la otra persona: revíselo y vuelva a hacer su cambio.'] and apoyo('catalogo', {'tabla': 'areas', 'clave': clave})['fila']['nombre'] == AREA + ' por otra persona',
               'si otra Administración cambió el valor mientras se editaba, no se escribe encima: el formulario trae lo de la otra persona y lo dice: %s' % v)
            # Con lo que trae, se vuelve a guardar
            pg.fill('#cat-nombre', AREA + ' renombrada'); pg.click('#btn-cat-guardar')
            pg.wait_for_function("() => !document.getElementById('dlg-catalogo').open", timeout=15000); pg.wait_for_timeout(600)
            ok(apoyo('catalogo', {'tabla': 'areas', 'clave': clave})['fila']['nombre'] == AREA + ' renombrada', 'y con lo que trae el formulario, el cambio se guarda')

            # Lo que el servidor no acepta se dice en el formulario: otra persona ya dio de alta ese nombre
            OTRA = 'Otra área de la prueba ' + CORRIDA
            apoyo('otro_valor', {'tabla': 'areas', 'id': str(uuid.uuid4()), 'clave': 'OTRA_PRUEBA_' + CORRIDA, 'nombre': OTRA, 'por': ADMIN['id']})
            pg.click('#btn-cat-agregar'); pg.wait_for_timeout(300)
            pg.fill('#cat-nombre', OTRA)
            pg.click('#btn-cat-guardar'); pg.wait_for_timeout(1500)
            e = pg.evaluate("() => [document.getElementById('dlg-catalogo').open, (document.getElementById('cat-nombre-error') || {}).textContent || '']")
            ok(e[0] and 'Ya existe un valor con ese nombre' in e[1], 'si otra persona ya dio de alta ese nombre, el servidor no lo acepta y el formulario lo dice en su campo: %s' % e)
            pg.click('#dlg-catalogo .dialogo-cerrar')

            # Sin conexión nada cambia, y se dice
            ctx.route('**/srp/api/**', lambda r: r.abort())
            pg.evaluate("id => { SRP.catalogos.cambiarEstado(SRP.ref.catalogoPorId[id]); }", srv['id']); pg.wait_for_timeout(1200)
            aviso = pg.evaluate("() => document.getElementById('aviso').textContent")
            ok('Sin conexión con el servidor: el catálogo no cambió' in aviso and pg.evaluate(CATALOGO, srv['id'])['local']['activo'] and apoyo('catalogo', {'tabla': 'areas', 'clave': clave})['fila']['activo'],
               'sin conexión, desactivar no cambia nada y se dice: %s' % aviso)
            ctx.unroute('**/srp/api/**')

            # Desactivar y eliminar
            pg.evaluate("id => { SRP.catalogos.cambiarEstado(SRP.ref.catalogoPorId[id]); }", srv['id']); pg.wait_for_timeout(1500)
            ok(apoyo('catalogo', {'tabla': 'areas', 'clave': clave})['fila']['activo'] is False and pg.evaluate(CATALOGO, srv['id'])['local']['activo'] is False,
               'desactivarla llega al servidor')
            pg.evaluate("id => { SRP.catalogos.eliminar(SRP.ref.catalogoPorId[id]); }", srv['id'])
            pg.wait_for_selector('#dlg-confirmar[open]', timeout=15000)
            pg.fill('#confirmar-palabra', 'ELIMINAR'); pg.click('#btn-confirmar-si')
            pg.wait_for_timeout(1500)
            ok(apoyo('catalogo', {'tabla': 'areas', 'clave': clave})['fila'] is None and pg.evaluate(CATALOGO, srv['id'])['local'] is None,
               'y eliminarla, sin uso, la quita del servidor y del teléfono')

            # El Registro de cambios lo trae la bitácora del servidor: el teléfono no anota los de catálogos
            c = pg.evaluate(CAMBIOS)
            ok(c['renglones'] and 'Eliminación del área' in c['renglones'][0] and AREA + ' renombrada' in c['renglones'][0] and 'Desactivación' in c['renglones'][1]
               and 'Edición' in c['renglones'][2] and 'Por ' + ADMIN['nombre'] in c['renglones'][0],
               'el Registro de cambios trae de la bitácora del servidor lo que se hizo con el área, lo más reciente primero: %s · %s' % (c['cuenta'], c['renglones'][:3]))
            ctx.route('**/srp/api/**', lambda r: r.abort())
            pg.evaluate(CAMBIOS)
            aviso = pg.evaluate("() => document.getElementById('aviso').textContent")
            ok('se ven sólo los cambios hechos en este equipo' in aviso, 'sin conexión, el Registro de cambios dice que sólo ve lo de este equipo: %s' % aviso)
            ctx.unroute('**/srp/api/**')

            # La clave de una especie eliminada no se vuelve a dar: el teléfono, que ya no la ve, la muestra; el servidor da la que sigue y se dice
            pg.evaluate("SRP.app.mostrarVista('catalogos')"); pg.wait_for_timeout(600)
            pg.click('#cat-tipos .chip[data-tipo="especie"]'); pg.wait_for_timeout(1200)
            def alta_especie(nombre, cientifico):
                pg.click('#btn-cat-agregar'); pg.wait_for_timeout(300)
                mostrada = pg.input_value('#cat-clave')
                pg.fill('#cat-nombre', nombre); pg.fill('#cat-cientifico', cientifico)
                pg.click('#cat-paleta-botones .chip[data-valor="No"]'); pg.click('#cat-fruto-botones .chip[data-valor="No"]')
                pg.click('#btn-cat-guardar')
                pg.wait_for_function("() => !document.getElementById('dlg-catalogo').open", timeout=15000); pg.wait_for_timeout(800)
                return mostrada
            ESPECIE = 'Especie de la prueba de conexión ' + CORRIDA
            m1 = alta_especie(ESPECIE, 'Genus conexion' + CORRIDA)
            e1 = apoyo('catalogo', {'tabla': 'especies', 'clave': m1})['fila']
            ok(e1 and e1['id'] == m1 and e1['nombre'] == ESPECIE and pg.evaluate(CATALOGO, m1)['local'] is not None,
               'una especie dada de alta llega al servidor con la clave que mostró el formulario: %s' % m1)
            pg.evaluate("id => { SRP.catalogos.eliminar(SRP.ref.catalogoPorId[id]); }", m1)
            pg.wait_for_selector('#dlg-confirmar[open]', timeout=15000)
            pg.fill('#confirmar-palabra', 'ELIMINAR'); pg.click('#btn-confirmar-si'); pg.wait_for_timeout(1500)
            m2 = alta_especie(ESPECIE + ' otra', 'Genus otra' + CORRIDA)
            siguiente = 'ESP-%04d' % (int(m1[4:]) + 1)
            e2 = apoyo('catalogo', {'tabla': 'especies', 'clave': siguiente})['fila']
            aviso = pg.evaluate("() => document.getElementById('aviso').textContent")
            ok(m2 == m1 and apoyo('catalogo', {'tabla': 'especies', 'clave': m1})['fila'] is None and e2 and e2['nombre'] == ESPECIE + ' otra'
               and pg.evaluate(CATALOGO, siguiente)['local'] is not None and 'La especie quedó con la clave %s: la %s ya se había usado.' % (siguiente, m1) in aviso,
               'eliminada la última especie, el formulario vuelve a mostrar su clave (%s), pero el servidor da la que sigue (%s) y se dice: %s' % (m2, e2 and e2['id'], aviso))

            # ---------- Parámetros, que cambia la Administración en el servidor ----------
            pg.evaluate("SRP.app.mostrarVista('configuracion')"); pg.wait_for_timeout(1200)
            tarjeta = pg.evaluate("() => document.querySelector('#cfg-tarjetas [data-resumen=\"parametros\"]').textContent")
            par = pg.evaluate(PARAMETROS)
            dup = par['Puntos duplicados']
            ok(tarjeta == '11 valores · 1 cambiado' and all(x['editar'] for x in par.values()) and dup['valor'] == '7 m'
               and dup['cambio'].startswith('Cambiado el ') and 'por ' + CABO['nombre'] + ' Renombrada. El de arranque es 3 m.' in dup['cambio'],   # la cuenta se renombró antes
               'Parámetros: cada valor con «Editar»; el que no es el de arranque dice cuándo, quién y cuál era; la tarjeta los cuenta: %s · %s' % (tarjeta, dup))

            # Un valor: llega al servidor, este teléfono lo usa al momento y la pantalla dice quién lo cambió
            editar_parametro(pg, 'Margen del límite de la Ciudad', [150])
            par = pg.evaluate(PARAMETROS)
            srv = pg.evaluate(DEL_SERVIDOR)
            ok(srv['MAPA.MARGEN_AMBITO_M'] == 150 and pg.evaluate("() => SRP.CONFIG.MAPA.MARGEN_AMBITO_M") == 150 and par['Margen del límite de la Ciudad']['valor'] == '150 m'
               and 'por ' + ADMIN['nombre'] + '. El de arranque es 100 m.' in par['Margen del límite de la Ciudad']['cambio'] and not pg.evaluate("() => document.getElementById('dlg-parametro').open"),
               'cambiar un parámetro lo guarda en el servidor, este teléfono lo usa al momento y la pantalla dice quién lo cambió: %s' % par['Margen del límite de la Ciudad'])

            # Los que guardan dos valores, y los que se eligen de una lista
            editar_parametro(pg, 'Tamaño de la fotografía', [1024, 768])
            editar_parametro(pg, 'Renglones por página', [25, 50])
            srv = pg.evaluate(DEL_SERVIDOR)
            ok([srv['FOTO.ANCHO_MAX'], srv['FOTO.ALTO_MAX'], srv['LISTA_PAGINA'], srv['LISTA_PAGINA_ANCHA']] == [1024, 768, 25, 50]
               and pg.evaluate("() => [SRP.CONFIG.FOTO.ANCHO_MAX, SRP.CONFIG.LISTA_PAGINA]") == [1024, 25],
               'el tamaño de la fotografía y los renglones por página cambian sus dos valores: %s' % [srv['FOTO.ANCHO_MAX'], srv['FOTO.ALTO_MAX'], srv['LISTA_PAGINA'], srv['LISTA_PAGINA_ANCHA']])

            # Fuera de su rango no se manda; lo que sólo sabe el servidor vuelve en su campo
            pg.evaluate(PARAMETROS)
            editar_parametro(pg, 'Puntos duplicados', [0])
            e1 = pg.evaluate("() => [document.getElementById('dlg-parametro').open, (document.getElementById('par-valor-0-error') || {}).textContent || '']")
            pg.click('#dlg-parametro .dialogo-cerrar')
            apoyo('parametro', {'clave': 'MAPA.PRECISION_ACEPTABLE_M', 'valor': 12, 'id': ADMIN['id']})   # otra persona, mientras tanto
            editar_parametro(pg, 'Precisión buena', [20])
            e2 = pg.evaluate("() => [document.getElementById('dlg-parametro').open, (document.getElementById('par-valor-0-error') || {}).textContent || '']")
            pg.click('#dlg-parametro .dialogo-cerrar')
            srv = pg.evaluate(DEL_SERVIDOR)
            ok(e1[0] and 'Va de 1 m a 50 m' in e1[1] and e2[0] and 'La precisión buena tiene que ser menor que la aceptable' in e2[1] and srv['JORNADA.DUPLICADO_M'] == 7 and srv['MAPA.PRECISION_BUENA_M'] == 10,
               'un valor fuera de su rango no se manda, y lo que sólo sabe el servidor —otra persona cambió la precisión aceptable— vuelve en su campo: %s · %s' % (e1, e2))

            # El Registro de cambios lo dice como parámetro
            c = pg.evaluate(CAMBIOS)
            ok(any('Edición del parámetro Margen del límite de la Ciudad' in x and '100 → 150 m' in x for x in c['renglones'] + [c['cuenta']]) or
               any('Edición del parámetro Margen del límite de la Ciudad' in x for x in pg.evaluate("() => [...document.querySelectorAll('#cmb-lista > li')].map(li => li.textContent)")),
               'el Registro de cambios dice el cambio del parámetro: %s' % c['renglones'][:2])

            # Sin conexión se consultan, sin «Editar», y se dice
            ctx.route('**/srp/api/**', lambda r: r.abort())
            par = pg.evaluate(PARAMETROS)
            aviso = pg.evaluate("() => document.getElementById('aviso').textContent")
            ok(not any(x['editar'] for x in par.values()) and 'los parámetros se consultan, pero no se pueden cambiar' in aviso,
               'sin conexión, Parámetros sólo se consulta y lo dice: %s' % aviso)
            ctx.unroute('**/srp/api/**')

            # ---------- La bandeja de posibles duplicados ----------
            p1 = apoyo('pareja', {'llego': a2, 'cercano': a1, 'distancia': 2.1})['id']
            p2 = apoyo('pareja', {'llego': b1, 'cercano': a1, 'distancia': 3.4})['id']
            pg.evaluate("SRP.app.mostrarVista('configuracion')"); pg.wait_for_timeout(1500)
            tarjeta = pg.evaluate("() => { const t = document.querySelector('.cfg-tarjeta[data-ir=\"duplicados\"]'); return [t.hidden, t.querySelector('.cfg-resumen').textContent]; }")
            pg.click('.cfg-tarjeta[data-ir="duplicados"]'); pg.wait_for_timeout(2500)
            d = pg.evaluate(BANDEJA, 'pendientes')
            uno = next((x for x in d['parejas'] if x['id'] == p1), None)
            ok(tarjeta == [False, '2 parejas por revisar'] and d['vista'] == 'duplicados' and d['cuenta'] == '2 parejas por revisar' and len(d['parejas']) == 2 and uno
               and uno['mapa'] and uno['mapaRol'] == 'group' and len(uno['arboles']) == 2 and uno['arboles'][0].startswith('Llegó después') and uno['arboles'][1].startswith('Ya estaba')
               and 'Ahuehuete' in uno['arboles'][0] and 'Jornada del envío real' in uno['arboles'][0] and 'se detectó el' in uno['cabeza']
               and uno['botones'] == ['Es el mismo árbol', 'Son distintos'],
               'la tarjeta dice cuántas parejas faltan y la bandeja enseña cada una con su mapa (un grupo con su nombre), sus dos árboles y la decisión: %s · %s' % (tarjeta, uno))

            # «Abrir en Registros» abre la ficha del árbol
            pg.click('#dup-lista li[data-pareja="%s"] button[data-abrir="%s"]' % (p1, a2)); pg.wait_for_timeout(1500)
            ficha = pg.evaluate("() => [document.getElementById('dlg-detalle').open, document.getElementById('dlg-detalle').textContent.includes('Ahuehuete')]")
            pg.evaluate("() => document.getElementById('dlg-detalle').close()")
            ok(ficha == [True, True], '«Abrir en Registros» abre la ficha de ese árbol: %s' % ficha)

            # «Es el mismo árbol» y «Son distintos» quedan en el servidor
            pg.click('#dup-lista li[data-pareja="%s"] button[data-resolver="mismo"]' % p1); pg.wait_for_timeout(2500)
            aviso = pg.evaluate("() => document.getElementById('aviso').textContent")
            d = pg.evaluate(BANDEJA, 'pendientes')
            ok(d['cuenta'] == '1 pareja por revisar' and [x['id'] for x in d['parejas']] == [p2] and 'elimine uno de los dos desde su ficha en Registros' in aviso,
               '«Es el mismo árbol» la quita de las que faltan y dice cómo seguir: %s · %s' % (d['cuenta'], aviso))
            r = pg.evaluate(BANDEJA, 'revisados')
            rev = next((x for x in r['parejas'] if x['id'] == p1), None)
            ok(rev and 'Revisada' in rev['revisada'] and 'por ' + ADMIN['nombre'] in rev['revisada'] and 'es el mismo árbol' in rev['revisada'] and not rev['botones'],
               'en «Revisadas» se ve cuándo, quién y qué decidió, sin botones: %s' % (rev and rev['revisada']))
            pg.evaluate(BANDEJA, 'pendientes')
            pg.click('#dup-lista li[data-pareja="%s"] button[data-resolver="distintos"]' % p2); pg.wait_for_timeout(2500)
            d = pg.evaluate(BANDEJA, 'pendientes')
            srv = pg.evaluate("async () => ((await SRP.servidor.pedir('GET', '/duplicados?estado=revisados')).datos.filas || []).map(x => [x.id, x.resolucion])")
            ok(d['cuenta'] == '0 parejas por revisar' and 'No hay parejas por revisar' in d['vacio'] and [p1, 'mismo'] in srv and [p2, 'distintos'] in srv,
               '«Son distintos» también queda en el servidor, y sin pendientes la bandeja lo dice: %s · %s' % (d['cuenta'], srv))

            # ---------- La carga masiva, con el servidor ----------
            archivo = os.path.join(fotos, 'carga-%s.csv' % CORRIDA)   # se va con la carpeta de la prueba
            with open(archivo, 'w', encoding='utf-8', newline='') as f:
                f.write('Latitud,Longitud,Nombre científico,Fecha de plantación,Programa,Tipo de institución,Institución\n')
                for i in range(4):
                    f.write('%.6f,%.6f,Taxodium mucronatum,2024-11-10,Reforestación Urbana,Alcaldía,Iztapalapa\n' % (19.35 + (int(CORRIDA) % 997) / 100000 + i * 0.0001, -99.07 - i * 0.0001))
            nombre = os.path.basename(archivo)
            pg.evaluate("SRP.app.mostrarVista('carga')"); pg.wait_for_timeout(1500)
            pg.set_input_files('#carga-archivo', archivo); pg.wait_for_timeout(2500)
            boton = pg.inner_text('#btn-carga-cargar')
            pg.click('#btn-carga-cargar'); pg.wait_for_selector('#dlg-confirmar[open]'); pg.click('#btn-confirmar-si')
            pg.wait_for_function("() => (document.getElementById('carga-hecha').textContent || '').startsWith('Última carga')", timeout=60000)
            pg.wait_for_timeout(1500)
            lote = next((k for k in pg.evaluate(LOTES) if k['archivo'] == nombre), None)
            folios = pg.evaluate(DEL_LOTE, lote and lote['id'])
            lista = pg.evaluate("() => [...document.querySelectorAll('#carga-lotes > li')].map(li => li.textContent)")
            ok(boton.strip() == 'Cargar 4 árboles' and lote and (lote['estado'], lote['arboles'], lote['jornadas']) == ('completa', 4, 1)
               and len(folios) == 4 and all(re.match(r'^[A-Z]{3}-\d{3}-\d{5}$', x or '') for x in folios) and lista and nombre in lista[0] and 'Deshacer carga' in lista[0],
               'la carga masiva sube al servidor por tandas: los árboles vuelven con su folio y se ven, y el lote aparece en «Cargas hechas»: %s · %s' % (lote, folios))

            # Con una carga hecha, otro archivo se avisa antes: la carga histórica es de una sola vez
            otro_archivo = os.path.join(fotos, 'carga-otra-%s.csv' % CORRIDA)
            with open(otro_archivo, 'w', encoding='utf-8', newline='') as f:
                f.write('Latitud,Longitud,Nombre científico,Fecha de plantación,Programa,Tipo de institución,Institución\n')
                for i in range(2):
                    f.write('%.6f,%.6f,Taxodium mucronatum,2024-11-11,Reforestación Urbana,Alcaldía,Iztapalapa\n' % (19.36 + (int(CORRIDA) % 997) / 100000 + i * 0.0001, -99.08 - i * 0.0001))
            pg.set_input_files('#carga-archivo', otro_archivo); pg.wait_for_timeout(2500)
            pg.click('#btn-carga-cargar'); pg.wait_for_selector('#dlg-confirmar[open]')
            c = pg.evaluate(CONFIRMAR)
            pg.click('#btn-confirmar-no'); pg.wait_for_timeout(500)
            ok(c['titulo'].startswith('Ya hay ') and c['pregunta'].endswith('¿Cargar este archivo también?') and c['puntos'][0] == 'Lo que ya está en el sistema no se vuelve a cargar.'
               and c['botones'] == ['Cargar', 'Cancelar'] and not [x for x in pg.evaluate(LOTES) if x['archivo'] == os.path.basename(otro_archivo)],
               'con una carga ya hecha, cargar otro archivo pregunta antes, y «Cancelar» no carga nada: %s' % c)
            # Un histórico de un árbol por día estrena muchas jornadas: las tandas se arman por peso y caben en lo que recibe el servidor
            g = pg.evaluate("""() => { const j = [], a = [];
              for (let i = 0; i < 300; i++) { const id = crypto.randomUUID(); j.push({ id, organizacion_id: crypto.randomUUID(), programa_id: 'p-refor', fecha: '2025-01-01' });
                a.push({ id: crypto.randomUUID(), jornada_id: id, renglon: 10000 + i, lat: 19.123456, lng: -99.123456, especie_id: 'ESP-0070', fecha_plantacion: '2025-01-01', revisado: false }); }
              const t = SRP.carga.tandas(a, j);
              return { tandas: t.length, maximo: Math.max(...t.map(x => JSON.stringify({ archivo: 'archivo-de-prueba.xlsx', jornadas: x.jornadas, arboles: x.arboles }).length)),
                arboles: t.reduce((s, x) => s + x.arboles.length, 0), jornadas: t.reduce((s, x) => s + x.jornadas.length, 0) }; }""")
            ok(g['tandas'] > 1 and g['maximo'] < 100 * 1024 and g['arboles'] == 300 and g['jornadas'] == 300,
               '300 árboles en 300 jornadas se parten en tandas que caben en los 100 KB del servidor: %s' % g)

            # «Deshacer carga» lo quita de la vista; el mismo archivo se puede volver a cargar
            pg.click('#carga-lotes button[data-lote="%s"]' % lote['id']); pg.wait_for_selector('#dlg-confirmar[open]')
            pg.fill('#confirmar-palabra', 'DESHACER'); pg.click('#btn-confirmar-si')
            # El aviso sale cuando el teléfono ya trajo otra vez lo del servidor; antes, el archivo aún «ya estaría»
            pg.wait_for_function("() => (document.getElementById('carga-hecha').textContent || '').startsWith('Carga deshecha')", timeout=60000)
            k = next((x for x in pg.evaluate(LOTES) if x['id'] == lote['id']), {})
            folios = pg.evaluate(DEL_LOTE, lote['id'])
            lista = pg.evaluate("() => [...document.querySelectorAll('#carga-lotes > li')].map(li => li.textContent)")
            pg.set_input_files('#carga-archivo', archivo); pg.wait_for_timeout(2500)
            otra_vez = pg.inner_text('#btn-carga-cargar')
            visto = [len(folios), lista[0][-60:]]
            ok(k.get('estado') == 'deshecha' and folios == [] and 'Deshecha el' in lista[0] and otra_vez.strip() == 'Cargar 4 árboles',
               '«Deshacer carga» la quita de la vista y del teléfono, y el mismo archivo se puede volver a cargar: %s · %s · %s' % (k, otra_vez, visto))

            # Mientras otra carga sube, ésta espera y se dice; no llega nada
            otro_lote = str(uuid.uuid4())
            r = pg.evaluate("""lote => { const a0 = SRP.carga.revision.listos[0], j = { id: crypto.randomUUID(), organizacion_id: a0.org.id, programa_id: a0.programa.id, fecha: a0.fecha };
              return SRP.servidor.pedir('PUT', '/cargas/' + lote + '/tandas/1', { archivo: 'otra-carga.csv', jornadas: [j],
                arboles: [{ id: crypto.randomUUID(), jornada_id: j.id, renglon: 2, lat: a0.lat + 0.002, lng: a0.lng, especie_id: a0.especie.id, fecha_plantacion: a0.fecha, revisado: false }] }).then(r => r.ok); }""", otro_lote)
            pg.click('#btn-carga-cargar'); pg.wait_for_selector('#dlg-confirmar[open]'); pg.click('#btn-confirmar-si'); pg.wait_for_timeout(3000)
            aviso = pg.evaluate("() => document.getElementById('aviso').textContent")
            pg.evaluate("lote => SRP.servidor.pedir('DELETE', '/cargas/' + lote)", otro_lote)
            ok(r and 'Hay otra carga subiendo: la de ' + ADMIN['nombre'] + ', del archivo «otra-carga.csv». Espere a que termine e intente de nuevo. No se cargó nada.' in aviso
               and not [x for x in pg.evaluate(LOTES) if x['archivo'] == nombre and x['estado'] != 'deshecha'],
               'mientras otra carga sube, ésta espera y lo dice, sin cargar nada: %s' % aviso)

            # Sin conexión no se carga nada, y se dice
            ctx.route('**/srp/api/**', lambda r: r.abort())
            pg.click('#btn-carga-cargar'); pg.wait_for_selector('#dlg-confirmar[open]'); pg.click('#btn-confirmar-si'); pg.wait_for_timeout(3000)
            aviso = pg.evaluate("() => document.getElementById('aviso').textContent")
            ctx.unroute('**/srp/api/**')
            ok('Se perdió la conexión con el servidor: no se cargó nada' in aviso and not [x for x in pg.evaluate(LOTES) if x['archivo'] == nombre and x['estado'] != 'deshecha'],
               'sin conexión, la carga no sube nada y lo dice: %s' % aviso)

            # ---------- Usuarios, con el servidor ----------
            ctx.grant_permissions(['clipboard-read', 'clipboard-write'], origin=BASE.rstrip('/'))
            pg.evaluate("SRP.app.mostrarVista('usuarios')"); pg.wait_for_timeout(2000)
            menus = [pg.evaluate(MENU_DE, x['id']) for x in (ADMIN, CABO)]
            nota = pg.inner_text('#usr-nota-eliminar')
            ok(menus[0] == ['editar'] and menus[1] == ['editar', 'invitar', 'restablecer', 'estado'] and 'o que ya entró al sistema, no se elimina' in nota and 'a su cargo' not in nota,
               'en Usuarios, la cuenta propia sólo se edita; otra, ya con uso, ofrece «Restablecer contraseña» y no «Eliminar», y la nota dice que una que ya entró no se elimina: %s' % menus)
            NUEVA = {'nombre': 'Prueba Alta Conexión', 'correo': 'alta.conexion.prueba.%s@ejemplo.local' % CORRIDA}
            alta_usuario(pg, NUEVA['nombre'], NUEVA['correo'])
            pg.wait_for_selector('#dlg-clave-temporal[open]', timeout=30000)
            v = pg.evaluate(VENTANA_TEMPORAL)
            srv = pg.evaluate(CUENTA_SRV, NUEVA['correo'])
            ok(v['titulo'] == 'Cuenta creada' and NUEVA['nombre'] in v['intro'] and NUEVA['correo'] in v['intro'] and len(v['valor']) >= 10 and v['vence'] == '72 horas'
               and srv and srv.get('perfil') == 'CABO' and srv.get('cargo_rol') == 'Cabo de prueba' and not pg.evaluate("() => document.getElementById('dlg-usuario').open"),
               'el alta va al servidor y la ventana «Cuenta creada» enseña la contraseña temporal y cuándo vence: %s · %s' % ({**v, 'valor': len(v['valor'])}, srv and srv.get('cargo_rol')))
            pg.click('#btn-clave-temporal-copiar'); pg.wait_for_timeout(500)
            copiada = pg.evaluate("() => navigator.clipboard.readText()")
            boton = pg.inner_text('#btn-clave-temporal-copiar')
            pg.click('#btn-clave-temporal-listo'); pg.wait_for_timeout(800)
            NUEVA['id'] = srv['id']
            ok(copiada == v['valor'] and boton.strip() == 'Copiada' and not pg.evaluate("() => document.getElementById('dlg-clave-temporal').open")
               and pg.evaluate(MENU_DE, NUEVA['id']) == ['editar', 'invitar', 'restablecer', 'estado', 'eliminar'],
               '«Copiar» la copia y lo dice; «Listo» cierra, y la cuenta nueva, sin uso, se puede eliminar: %s' % boton)

            # La invitación por correo (D368), primero apagada. Encendida con el servidor de hoy, que no la conoce, el alta enseña la
            # temporal de siempre y «Enviar invitación» dice que no está disponible; después, con las respuestas del contrato del SIA
            pg.evaluate("() => { SRP.CONFIG.AUTENTICACION.CORREO_CUENTAS = false; SRP.app.mostrarVista('usuarios'); }"); pg.wait_for_timeout(1500)
            pg.click('#btn-usr-agregar'); pg.wait_for_selector('#dlg-usuario[open]')
            apagada = [pg.is_hidden('#caja-usr-invitar'), 'invitar' not in pg.evaluate(MENU_DE, NUEVA['id'])]
            pg.click('#btn-usr-cerrar'); pg.evaluate("() => { SRP.CONFIG.AUTENTICACION.CORREO_CUENTAS = true; SRP.app.mostrarVista('usuarios'); }"); pg.wait_for_timeout(1500)
            INVITADA = {'nombre': 'Prueba Invitada Conexión', 'correo': 'invitada.conexion.prueba.%s@ejemplo.local' % CORRIDA}
            mandado = []
            ctx.on('request', lambda r: mandado.append([r.url.split('/srp/api')[-1], r.post_data and json.loads(r.post_data).get('invitar')]) if r.method == 'POST' and '/srp/api/cuentas' in r.url else None)
            alta_usuario(pg, INVITADA['nombre'], INVITADA['correo']); pg.wait_for_selector('#dlg-clave-temporal[open]', timeout=30000)
            hoy = pg.evaluate(VENTANA_TEMPORAL); pg.click('#btn-clave-temporal-listo'); pg.wait_for_timeout(800)
            INVITADA['id'] = pg.evaluate(CUENTA_SRV, INVITADA['correo'])['id']
            def invitar(estado=None, cuerpo=None):
                if estado: ctx.route('**/srp/api/cuentas/*/invitar', lambda r: r.fulfill(status=estado, content_type='application/json', body=json.dumps(cuerpo)))
                accion_usuario(pg, INVITADA['id'], 'invitar'); pg.wait_for_selector('#dlg-confirmar[open]'); pregunta = pg.inner_text('#dlg-confirmar')
                pg.evaluate("() => { document.getElementById('aviso').textContent = ''; }"); pg.click('#btn-confirmar-si'); pg.wait_for_function("() => document.getElementById('aviso').textContent", timeout=30000)
                if estado: ctx.unroute('**/srp/api/cuentas/*/invitar')
                return pregunta, pg.evaluate(AVISO)
            pregunta, falta = invitar()
            ok(apagada == [True, True] and mandado[0] == ['/cuentas', True] and hoy['titulo'] == 'Cuenta creada' and len(hoy['valor']) >= 10 and INVITADA['correo'] in pregunta and 'Esta función todavía no está disponible' in falta,
               'apagada no se ofrece la invitación; encendida con el servidor de hoy, el alta da la temporal de siempre y «Enviar invitación» dice que no está disponible: %s · %s' % (apagada, falta))
            ENCOLADA = {'invitacion': {'encolada': True, 'vence': '72 horas'}}
            dichos = [invitar(200, ENCOLADA)[1], invitar(409, {'codigo': 'CORREO_BLOQUEADO', 'mensaje': 'Ese correo no recibe mensajes.'})[1],
                      invitar(409, {'codigo': 'CUENTA_INACTIVA', 'mensaje': 'La cuenta está desactivada.'})[1]]
            # Si otra Administración la eliminó mientras tanto, el servidor ya no la tiene en su lista
            def sin_invitada(r):
                real = r.fetch().json(); real['filas'] = [u for u in real['filas'] if u['id'] != INVITADA['id']]
                r.fulfill(status=200, content_type='application/json', body=json.dumps(real))
            ctx.route('**/srp/api/cuentas', sin_invitada); dichos.append(invitar(404, {'codigo': 'NO_EXISTE', 'mensaje': 'Esa cuenta no existe.'})[1]); pg.wait_for_timeout(800)
            ya_no = pg.evaluate(MENU_DE, INVITADA['id']); ctx.unroute('**/srp/api/cuentas')
            ok('Se envió una invitación a ' + INVITADA['correo'] + '. Vence en 72 horas.' in dichos[0] and 'Ese correo no recibe mensajes.' in dichos[1] and 'Restablecer' not in dichos[1] and 'La cuenta está desactivada.' in dichos[2] and 'Esa cuenta no existe.' in dichos[3] and ya_no is None,
               '«Enviar invitación» dice lo que respondió el servidor; si el correo no recibe, muestra su mensaje sin añadidos: %s' % dichos)
            # El alta con invitación no enseña contraseña; sin marcar la casilla, la de siempre. La cuenta de la invitación la pone el servidor de verdad
            def con_invitacion(r):
                cuerpo = json.loads(r.request.post_data); real = r.fetch().json()
                r.fulfill(status=201, content_type='application/json', body=json.dumps({'usuario': real['usuario'], **ENCOLADA} if cuerpo.get('invitar') else real))
            ctx.route('**/srp/api/cuentas', lambda r: con_invitacion(r) if r.request.method == 'POST' else r.continue_())
            CON = 'coninvitacion.prueba.%s@ejemplo.local' % CORRIDA
            alta_usuario(pg, 'Prueba Con Invitación', CON); pg.wait_for_function("() => document.getElementById('aviso').textContent.includes('invitación')", timeout=30000)
            dicho = [pg.evaluate(AVISO), pg.evaluate("() => document.getElementById('dlg-clave-temporal').open")]; pg.wait_for_timeout(800)
            pg.click('#btn-usr-agregar'); pg.wait_for_selector('#dlg-usuario[open]'); pg.click('#caja-usr-invitar label'); sin = [pg.is_visible('#caja-usr-invitar'), pg.is_checked('#usr-invitar')]; pg.click('#btn-usr-cerrar')
            ctx.unroute('**/srp/api/cuentas')
            ok('Cuenta creada. Se envió una invitación a ' + CON + '. Vence en 72 horas.' in dicho[0] and dicho[1] is False and sin == [True, False],
               'el alta con invitación dice a qué correo se envió y no enseña contraseña; la casilla se puede quitar: %s · %s' % (dicho, sin))
            for correo in (INVITADA['correo'], CON):
                pg.evaluate("id => SRP.servidor.pedir('DELETE', '/cuentas/' + id)", pg.evaluate(CUENTA_SRV, correo)['id'])
            pg.evaluate("() => { SRP.CONFIG.AUTENTICACION.CORREO_CUENTAS = false; }"); pg.evaluate("async () => { await SRP.remoto.bajarCuentas(); await SRP.ref.recargar(); SRP.app.mostrarVista('usuarios'); }"); pg.wait_for_timeout(1500)

            # La cuenta nueva entra con su temporal, en otro teléfono, y se le pide escribir una propia
            ctx2 = b.new_context(service_workers='block')
            ctx2.route('**/js/config.js*', config_real)
            pg2 = ctx2.new_page()
            abrir(pg2)
            entrar(pg2, NUEVA['correo'], v['valor'])
            t = pg2.evaluate("() => [!document.getElementById('form-temporal').hidden, document.getElementById('temporal-quien').textContent]")
            ok(not dentro(pg2) and t[0] and NUEVA['nombre'] in t[1], 'la cuenta nueva entra con la temporal y se le pide escribir una propia: %s' % t)

            # Editar va al servidor
            pg.click('#tabla-usuarios tr[data-id="%s"] .c-titulo' % NUEVA['id']); pg.wait_for_selector('#dlg-usuario[open]')
            correo_fijo = pg.evaluate("() => document.getElementById('usr-correo').readOnly")
            pg.fill('#usr-cargo', 'Cabo de prueba, editado'); pg.click('#btn-usr-guardar'); pg.wait_for_timeout(2000)
            srv = pg.evaluate(CUENTA_SRV, NUEVA['correo'])
            ok(correo_fijo and srv and srv.get('cargo_rol') == 'Cabo de prueba, editado' and 'Cuenta actualizada' in pg.evaluate(AVISO)
               and pg.evaluate("id => SRP.ref.usuarioPorId[id].cargo_rol", NUEVA['id']) == 'Cabo de prueba, editado',
               'editar una cuenta va al servidor y cambia en el teléfono; el correo no se edita: %s' % (srv and srv.get('cargo_rol')))

            # Otra Administración la cambia mientras ésta la edita: no escribe encima, y el formulario trae lo de la otra
            pg.click('#tabla-usuarios tr[data-id="%s"] .c-titulo' % NUEVA['id']); pg.wait_for_selector('#dlg-usuario[open]')
            pg.evaluate("""id => { const u = SRP.ref.usuarioPorId[id];
              return SRP.servidor.pedir('PUT', '/cuentas/' + id, { nombre_completo: u.nombre_completo, organizacion_id: u.organizacion_id, area_id: u.area_id,
                cargo_rol: 'Cambiado por otra persona', perfil: u.perfil }); }""", NUEVA['id'])
            pg.fill('#usr-cargo', 'Encima'); pg.click('#btn-usr-guardar'); pg.wait_for_timeout(2500)
            ve = pg.evaluate("() => [document.getElementById('dlg-usuario').open, document.getElementById('usr-cargo').value, document.getElementById('usr-version').hidden ? '' : document.getElementById('usr-version').textContent]")
            ok(ve == [True, 'Cambiado por otra persona', 'Alguien más cambió esta cuenta mientras usted la editaba. El formulario ya tiene lo que guardó la otra persona: revíselo y vuelva a hacer su cambio.'] and pg.evaluate(CUENTA_SRV, NUEVA['correo']).get('cargo_rol') == 'Cambiado por otra persona',
               'si otra Administración cambió la cuenta mientras se editaba, no se escribe encima: el formulario trae lo de la otra persona y lo dice: %s' % ve)
            pg.fill('#usr-cargo', 'Cabo de prueba, editado'); pg.click('#btn-usr-guardar'); pg.wait_for_timeout(2000)
            ok(pg.evaluate("() => !document.getElementById('dlg-usuario').open") and pg.evaluate(CUENTA_SRV, NUEVA['correo']).get('cargo_rol') == 'Cabo de prueba, editado',
               'y con lo que trae el formulario, el cambio se guarda')

            # «Restablecer contraseña»: confirma, da otra temporal y la de antes deja de servir
            accion_usuario(pg, NUEVA['id'], 'restablecer'); pg.wait_for_selector('#dlg-confirmar[open]')
            c = pg.evaluate("() => [document.getElementById('dlg-confirmar-titulo').textContent, document.getElementById('dlg-confirmar-texto').textContent, document.getElementById('btn-confirmar-si').textContent]")
            pg.click('#btn-confirmar-si'); pg.wait_for_selector('#dlg-clave-temporal[open]', timeout=30000)
            v2 = pg.evaluate(VENTANA_TEMPORAL)
            pg.click('#btn-clave-temporal-listo'); pg.wait_for_timeout(500)
            ok(c[0] == 'Restablecer contraseña' and NUEVA['nombre'] in c[1] and c[2].strip() == 'Restablecer' and v2['titulo'] == 'Contraseña restablecida'
               and NUEVA['nombre'] in v2['intro'] and v2['valor'] and v2['valor'] != v['valor'],
               '«Restablecer contraseña» pregunta antes y enseña la temporal nueva: %s · %s' % (c, v2['titulo']))
            pg2.click('#btn-temporal-salir'); pg2.wait_for_timeout(1200)
            entrar(pg2, NUEVA['correo'], v['valor'])
            vieja = pg2.inner_text('#acceso-errores')
            entrar(pg2, NUEVA['correo'], v2['valor'])
            ok('Correo o contraseña incorrectos' in vieja and not pg2.evaluate("() => document.getElementById('form-temporal').hidden"),
               'con la temporal de antes ya no se entra; con la nueva, sí: %s' % vieja[:60])

            # Desactivar cierra su sesión y se deshace desde el aviso
            accion_usuario(pg, NUEVA['id'], 'estado'); pg.wait_for_timeout(2000)
            aviso = pg.evaluate(AVISO)
            srv = pg.evaluate(CUENTA_SRV, NUEVA['correo'])
            fuera = apoyo('sesiones', {'id': NUEVA['id']})
            ok('desactivada: se cerró su sesión y ya no puede entrar' in aviso and srv.get('activo') is False and fuera.get('abiertas') == 0,
               'desactivar va al servidor, cierra su sesión y lo dice: %s · %s' % (aviso, fuera))
            pg.click('#aviso .aviso-accion'); pg.wait_for_timeout(2000)
            srv = pg.evaluate(CUENTA_SRV, NUEVA['correo'])
            ok(srv.get('activo') is True and 'activada' in pg.evaluate(AVISO), '«Deshacer» la vuelve a activar en el servidor: %s' % srv.get('activo'))

            # Una cuenta que ya entró no se elimina; una sin uso, sí
            pg.evaluate("SRP.app.mostrarVista('usuarios')"); pg.wait_for_timeout(1500)
            menu = pg.evaluate(MENU_DE, NUEVA['id'])
            pg.evaluate("id => SRP.usuarios.eliminar(SRP.ref.usuarioPorId[id])", NUEVA['id']); pg.wait_for_timeout(1500)
            aviso = pg.evaluate(AVISO)
            ok('eliminar' not in menu and 'No se puede eliminar: ya entró al sistema. Desactive la cuenta' in aviso,
               'una cuenta que ya entró no ofrece «Eliminar», y si se intenta, se dice por qué: %s · %s' % (menu, aviso))
            OTRA = {'nombre': 'Prueba Sin Uso Conexión', 'correo': 'sinuso.conexion.prueba.%s@ejemplo.local' % CORRIDA}
            alta_usuario(pg, OTRA['nombre'], OTRA['correo'])
            pg.wait_for_selector('#dlg-clave-temporal[open]', timeout=30000); pg.click('#btn-clave-temporal-listo'); pg.wait_for_timeout(800)
            OTRA['id'] = pg.evaluate(CUENTA_SRV, OTRA['correo'])['id']
            accion_usuario(pg, OTRA['id'], 'eliminar'); pg.wait_for_selector('#dlg-confirmar[open]')
            pg.fill('#confirmar-palabra', OTRA['correo']); pg.click('#btn-confirmar-si')
            # La lista se vuelve a pintar cuando el servidor dice qué usa cada cuenta
            pg.wait_for_function("() => document.getElementById('aviso').textContent.includes('Cuenta eliminada')", timeout=30000)
            pg.wait_for_function("id => !document.querySelector('#tabla-usuarios tr[data-id=\"' + id + '\"]')", arg=OTRA['id'], timeout=30000)
            quedo = [pg.evaluate(CUENTA_SRV, OTRA['correo']), pg.evaluate(MENU_DE, OTRA['id'])]
            ok(quedo == [None, None], 'eliminar una cuenta sin uso la quita del servidor y de la lista: %s' % quedo)
            # El Registro de cambios nombra por su correo a la cuenta que ya no está
            pg.evaluate("SRP.app.mostrarVista('cambios')"); pg.wait_for_timeout(2500)
            cambios = pg.inner_text('#vista-cambios')
            ok('Alta de la cuenta ' + OTRA['correo'] in cambios and 'Eliminación de la cuenta ' + OTRA['correo'] in cambios and 'cuenta cuenta' not in cambios,
               'el Registro de cambios nombra por su correo a una cuenta que ya se eliminó')
            pg.evaluate("SRP.app.mostrarVista('usuarios')"); pg.wait_for_timeout(1500)

            # Sin conexión no cambia nada: el formulario sigue abierto con lo escrito
            ctx.route('**/srp/api/**', lambda r: r.abort())
            alta_usuario(pg, 'Prueba Sin Red Conexión', 'sinred.conexion.prueba.%s@ejemplo.local' % CORRIDA)
            pg.wait_for_function("() => document.getElementById('aviso').textContent.includes('Sin conexión')", timeout=30000)
            aviso = pg.evaluate(AVISO)
            abierto = pg.evaluate("() => [document.getElementById('dlg-usuario').open, document.getElementById('usr-nombre-completo').value]")
            ctx.unroute('**/srp/api/**')
            pg.evaluate("() => document.getElementById('dlg-usuario').close()")
            ok('Sin conexión con el servidor: la cuenta no se guardó' in aviso and abierto == [True, 'Prueba Sin Red Conexión']
               and pg.evaluate(CUENTA_SRV, 'sinred.conexion.prueba.%s@ejemplo.local' % CORRIDA) is None,
               'sin conexión el alta no se guarda, se dice y el formulario sigue abierto: %s' % aviso)
            ctx2.close()

            # La jornada compartida, con el servidor: la Coordinación la abre y le agrega un cabo de apoyo; el cabo la recibe
            # al entrar, con su aviso, registra y termina su parte; la Coordinación, al cerrar, la trae al día
            def telefono_de(cuenta_):
                c_ = b.new_context(service_workers='block', geolocation={'latitude': 19.357, 'longitude': -99.06, 'accuracy': 5}, permissions=['geolocation'])
                c_.route('**/js/config.js*', config_real)
                p_ = c_.new_page(); e_ = []
                p_.on('pageerror', lambda e: e_.append(str(e)))
                abrir(p_); entrar(p_, cuenta_['correo'], CLAVE); esperar_remoto(p_); p_.wait_for_timeout(1500)
                return c_, p_, e_
            ctxC, pgC, errC = telefono_de(COORD)
            jc = iniciar_jornada(pgC, 'Jornada compartida con el servidor')
            esperar_cola(pgC)
            pgC.evaluate("async id => { SRP.app.mostrarVista('jornadas'); await SRP.jornadas.abrir(id); }", jc); pgC.wait_for_timeout(1500)
            pgC.click('#btn-jornada-apoyos'); pgC.wait_for_selector('#dlg-apoyos[open]')
            pgC.click('#apoyos-cabos .chip[data-id="%s"]' % APOYO['id']); pgC.click('#btn-apoyos-guardar')
            esperar_cola(pgC)
            ok(apoyo('apoyos', {'id': jc})['apoyos'] == [[APOYO['id'], None]], 'la Coordinación agrega un cabo de apoyo a su jornada y llega al servidor')
            ctxA, pgA, errA = telefono_de(APOYO)
            aviso = pgA.evaluate("() => document.getElementById('dlg-confirmar').open ? document.getElementById('dlg-confirmar-titulo').textContent : null")
            if aviso: pgA.click('#btn-confirmar-si'); pgA.wait_for_timeout(400)
            activa = pgA.evaluate("() => SRP.activa.jornada && SRP.activa.jornada.id")
            ok(aviso == 'Jornada compartida' and activa == jc, 'el cabo de apoyo, al entrar, lee el aviso y la jornada compartida queda activa: %s' % [aviso, activa == jc])
            # En la ficha de la compartida tiene «Registrar árbol» aunque su jornada activa sea otra (prueba en campo del 19-11-2026)
            pgA.evaluate("async id => { SRP.activa.jornada = null; SRP.app.mostrarVista('jornadas'); await SRP.jornadas.abrir(id); }", jc); pgA.wait_for_timeout(1200)
            boton = pgA.is_visible('#btn-jornada-faltante')
            if boton: pgA.click('#btn-jornada-faltante'); pgA.wait_for_timeout(700)
            ficha = pgA.evaluate("() => [SRP.app.vista, SRP.activa.jornada && SRP.activa.jornada.id]")
            ok(boton and ficha[0] == 'registrar' and ficha[1] == jc, 'el cabo de apoyo tiene «Registrar árbol» en la ficha de la compartida y lo lleva a registrar en ella: %s' % [boton, ficha[0], ficha[1] == jc])
            registrar(pgA)
            esperar_cola(pgA)
            pgA.evaluate("SRP.app.mostrarVista('registrar')"); pgA.wait_for_timeout(500)
            pgA.click('#btn-jornada-cerrar'); pgA.wait_for_selector('#dlg-confirmar[open]'); pgA.click('#btn-confirmar-si')
            esperar_cola(pgA)
            s = apoyo('apoyos', {'id': jc})
            ok(s['apoyos'] == [[APOYO['id'], 'terminado']] and s['arboles'] == [APOYO['id']] and pgA.evaluate("id => SRP.almacen.unoLocal('jornadas', id).then(j => !j)", jc),
               'su árbol llega a su nombre, «Terminar mi parte» llega al servidor y la jornada sale de su teléfono: %s' % s)
            c = pgC.evaluate("async id => { const j = await SRP.almacen.uno('jornadas', id); const x = await SRP.activa.confirmacionCierre(j); return [x.puntos, (await SRP.activa.registrosDe(await SRP.almacen.uno('jornadas', id))).length]; }", jc)
            ok(not any('no ha terminado su parte' in p for p in c[0]) and c[1] == 1, 'al cerrar, la Coordinación trae la jornada al día: el cabo ya terminó y su árbol está: %s' % c)
            # Desde el formulario y sin señal, la jornada nace compartida: al volver la señal salen su alta y su cabo de apoyo, en orden
            ctxC.route('**/srp/api/**', lambda r: r.abort())
            pgC.evaluate("SRP.app.mostrarVista('registrar')"); pgC.wait_for_timeout(500)
            if pgC.is_hidden('#panel-iniciar-jornada'):
                pgC.click('#btn-jornada-cambiar'); pgC.wait_for_timeout(200); pgC.click('#btn-cambiar-nueva'); pgC.wait_for_timeout(300)
            pgC.fill('#ini-nombre', 'Compartida desde el formulario'); pgC.fill('#ini-fecha', HOY); pgC.select_option('#ini-programa', 'p-refor'); pgC.fill('#ini-meta', '10')
            pgC.click('#btn-ini-detectar'); pgC.wait_for_timeout(900)
            pgC.click('#ini-quien .chip[data-quien="varios"]'); pgC.click('#ini-apoyos .chip[data-id="%s"]' % APOYO['id'])
            pgC.click('#btn-iniciar-jornada'); pgC.wait_for_timeout(800)
            jf = pgC.evaluate("SRP.activa.jornada && SRP.activa.jornada.id")
            enCola = pgC.evaluate("id => SRP.cola.de(id).map(o => o.tipo + (o.agregar ? ' ' + o.agregar.length : ''))", jf)
            ctxC.unroute('**/srp/api/**')
            pgC.evaluate("() => SRP.envio.enviar({ manual: true })")
            esperar_cola(pgC)
            sf = apoyo('apoyos', {'id': jf})
            ok(enCola == ['jornada.crear', 'jornada.compartir 1'] and sf['apoyos'] == [[APOYO['id'], None]] and pgC.is_visible('#btn-franja-apoyos'),
               'desde el formulario y sin señal, la jornada nace compartida: al volver la señal llegan su alta y su cabo de apoyo, en orden: %s' % [enCola, sf['apoyos']])
            # La compartida en campo (bloque 2). El cabo de apoyo guarda la jornada en su teléfono y registra sin señal aunque
            # la aplicación se cierre; la Coordinación lo quita y la cierra: sus árboles esperan en su teléfono, con su aviso,
            # y llegan solos cuando la reabre
            ctxB, pgB, errB = telefono_de(APOYO)
            if pgB.evaluate("() => document.getElementById('dlg-confirmar').open"): pgB.click('#btn-confirmar-si'); pgB.wait_for_timeout(400)
            guardada = pgB.evaluate("id => SRP.almacen.unoLocal('jornadas', id).then(j => !!j)", jf)
            ctxB.route('**/srp/api/**', lambda r: r.abort())
            pgB.reload(); pgB.wait_for_selector('html[data-listo]'); pgB.wait_for_timeout(1500)
            if pgB.evaluate("() => document.getElementById('dlg-confirmar').open"): pgB.click('#btn-confirmar-si'); pgB.wait_for_timeout(400)
            pgB.evaluate("async () => { SRP.app.mostrarVista('registrar'); await SRP.activa.preparar(); }"); pgB.wait_for_timeout(500)
            sinSenal = pgB.evaluate("() => SRP.activa.jornada && SRP.activa.jornada.id")
            ok(guardada and sinSenal == jf, 'el cabo de apoyo guarda la compartida en su teléfono: al abrir sin señal sigue siendo su jornada activa: %s' % [guardada, sinSenal == jf])
            registrar(pgB); registrar(pgB)
            pgC.evaluate("async id => { const j = await SRP.almacen.uno('jornadas', id); await SRP.jornadas.guardarApoyos(j, []); }", jf)
            esperar_cola(pgC)
            pgC.evaluate("async id => { const j = await SRP.almacen.uno('jornadas', id); await SRP.activa.cambiarEstatus(j, 'cerrada'); }", jf)
            esperar_cola(pgC)
            ctxB.unroute('**/srp/api/**')
            pgB.evaluate("() => SRP.envio.enviar({ manual: true })")
            pgB.wait_for_function("() => !SRP.envio.enviando && SRP.cola.enEspera().length > 0", timeout=30000); pgB.wait_for_timeout(1500)
            e = pgB.evaluate("""() => ({ espera: SRP.cola.enEspera(), rechazos: SRP.cola.rechazadas().length, activa: SRP.activa.jornada && SRP.activa.jornada.id,
              texto: document.querySelector('#registrar-espera .franja-remoto-texto').textContent, visible: !document.getElementById('registrar-espera').hidden })""")
            ok(e['espera'] == [{'jornada': 'Compartida desde el formulario', 'n': 2}] and e['rechazos'] == 0 and e['activa'] != jf and e['visible']
               and 'Sus 2 árboles se enviarán cuando la reabra' in e['texto'],
               'con la compartida cerrada, los árboles del cabo esperan en su teléfono, sin «Revisar», y Nuevo registro dice que llegarán al reabrir: %s' % e)
            pgC.evaluate("async id => { const j = await SRP.almacen.uno('jornadas', id); await SRP.activa.cambiarEstatus(j, 'abierta'); }", jf)
            esperar_cola(pgC)
            pgB.evaluate("() => SRP.envio.enviar({ manual: true })"); esperar_cola(pgB)
            s2 = apoyo('apoyos', {'id': jf})
            ok(s2['arboles'].count(APOYO['id']) == 2 and pgB.evaluate("() => SRP.cola.enEspera().length") == 0 and pgB.is_hidden('#registrar-espera'),
               'al reabrir, los árboles capturados antes de que lo quitaran llegan a la compartida, a su nombre: %s' % s2)
            # Una respuesta vacía al bajar las listas no las borra; sin listas de antes, no se entra y se dice sin nombres internos
            n0 = pgB.evaluate("SRP.almacen.todos('especies').then(x => x.length)")
            ctxB.route('**/srp/api/catalogos', lambda r: r.fulfill(status=200, content_type='application/json', body='{}'))
            r0 = pgB.evaluate("SRP.remoto.bajarCatalogos()"); pgB.wait_for_timeout(900)
            n1 = pgB.evaluate("SRP.almacen.todos('especies').then(x => x.length)")
            ok(r0.get('conservados') and n1 == n0 > 0 and 'Se conservan las que ya tenía' in pgB.evaluate(AVISO), 'una respuesta vacía al bajar las listas no las borra, y se avisa: %s' % [n0, n1])
            ctxN = b.new_context(service_workers='block'); ctxN.route('**/js/config.js*', config_real)
            ctxN.route('**/srp/api/catalogos', lambda r: r.fulfill(status=200, content_type='application/json', body='{"especies": "x"}'))
            pgN = ctxN.new_page(); abrir(pgN); entrar(pgN, APOYO['correo'], CLAVE)
            caja = pgN.inner_text('#acceso-errores')
            ok('El servidor respondió algo que no se entiende al bajar las listas' in caja and 'Falta corregir' not in caja and 'forEach' not in caja,
               'sin listas de antes y con una respuesta dañada, no se entra y se dice sin nombres internos: %s' % caja[:120])
            ok(not errB, 'sin errores en el teléfono del cabo de apoyo: %s' % errB[:2])
            ctxN.close(); ctxB.close()
            ok(not errC and not errA, 'sin errores en los dos teléfonos: %s' % (errC + errA)[:2])
            ctxC.close(); ctxA.close()

            # El relevo con el servidor, con la jornada cambiada después de que el teléfono de la Coordinación la trajo (prueba
            # en campo del 19-11-2026: «El servidor no aceptó 1 cambio», aunque el relevo llegaba). La ventana del relevo la
            # trae al día; y si cambia mientras la ventana está abierta, sin cambiar quién registra, el relevo sale igual
            ctxT, pgT, errT = telefono_de(CABO)
            jr = iniciar_jornada(pgT, 'Jornada del relevo con el servidor'); esperar_cola(pgT)
            ctxR, pgR, errR = telefono_de(COORD)
            def relevar(destino, tocar_antes, tocar_abierta):
                if tocar_antes: apoyo('tocar_jornada', {'id': jr, 'comentarios': tocar_antes, 'por': CABO['id']})
                pgR.evaluate("async id => { SRP.app.mostrarVista('jornadas'); await SRP.jornadas.abrir(id); }", jr); pgR.wait_for_timeout(1200)
                pgR.click('#btn-jornada-relevo'); pgR.wait_for_selector('#dlg-relevo[open]'); pgR.wait_for_timeout(800)
                if tocar_abierta: apoyo('tocar_jornada', {'id': jr, 'comentarios': tocar_abierta, 'por': CABO['id']})
                pgR.select_option('#relevo-quien', destino); pgR.click('#btn-relevo-hacer')
                # La cola queda vacía, o con lo que el servidor no aceptó
                pgR.wait_for_function("() => !SRP.envio.enviando && SRP.cola.ops.every(o => o.rechazo)", timeout=30000); pgR.wait_for_timeout(300)
                return [pgR.evaluate("() => SRP.cola.rechazadas().map(o => o.rechazo.codigo)"), apoyo('leer', {'id': jr})['jornada']['relevo_id']]
            r1 = relevar(APOYO['id'], 'La editó su titular antes de abrir el relevo', None)
            ok(r1 == [[], APOYO['id']], 'el relevo de una jornada que su titular cambió después de que la Coordinación la trajo llega sin «El servidor no aceptó»: %s' % r1)
            r2 = relevar(CABO['id'], None, 'La editó su titular con la ventana del relevo abierta')
            ok(r2 == [[], None], 'y si cambia con la ventana abierta, sin cambiar quién registra, el relevo que se la devuelve al titular también llega: %s' % r2)
            # Lo que hace la Coordinación llega al teléfono del cabo sin volver a entrar: se pide sólo lo que cambió desde la
            # vez anterior y el cabo lee el aviso del relevo. «Actualizar» y la falta de señal se dicen en la franja
            pedidos = []
            pgT.on('request', lambda r: pedidos.append(r.url) if '/srp/api/jornadas' in r.url or '/srp/api/plantaciones' in r.url else None)
            pgT.evaluate("() => document.querySelectorAll('dialog[open]').forEach(d => d.close())")
            pgT.evaluate("SRP.app.mostrarVista('jornadas')"); pgT.wait_for_timeout(800)
            franja = pgT.evaluate("() => { const c = document.getElementById('jornadas-al-dia'); return [c.hidden, c.dataset.estado, c.querySelector('.al-dia-texto').textContent]; }")
            r3 = relevar(APOYO['id'], None, None)
            pgT.evaluate("() => { SRP.remoto.novedades('reloj'); }")
            # Lo que llegó se guarda antes de abrir el aviso: se espera a la ventana, o a que ya no haya avisos por enseñar
            pgT.wait_for_function("id => !SRP.remoto.buscando && (SRP.remoto.uno('jornadas', id) || {}).relevo_id", arg=jr, timeout=30000)
            try: pgT.wait_for_function("() => document.getElementById('dlg-confirmar').open", timeout=8000)
            except Exception: pass   # la comprobación de abajo lo dice
            titulo = pgT.evaluate("() => document.getElementById('dlg-confirmar').open ? document.getElementById('dlg-confirmar-titulo').textContent : null")
            if titulo: pgT.click('#btn-confirmar-si'); pgT.wait_for_timeout(500)
            llego = pgT.evaluate("id => (SRP.remoto.uno('jornadas', id) || {}).relevo_id", jr)
            solo = [u for u in pedidos if 'cambios=' in u]
            ok(franja[0] is False and franja[1] == 'al-dia' and franja[2].startswith('Al día a las') and r3 == [[], APOYO['id']] and llego == APOYO['id']
               and titulo == 'Relevo de cabo' and len(solo) == 2 and pgR.evaluate("SRP.remoto.automatico()"),
               'lo que hace la Coordinación llega al cabo sin volver a entrar, pidiendo sólo lo que cambió, con el aviso del relevo: %s' % [franja, titulo, llego == APOYO['id'], len(solo)])
            pgT.click('#jornadas-al-dia .al-dia-boton')
            pgT.wait_for_function("() => !SRP.remoto.buscando && document.getElementById('aviso').textContent.includes('Al día')", timeout=30000)
            boton = pgT.evaluate(AVISO)
            ctxT.set_offline(True)
            pgT.click('#jornadas-al-dia .al-dia-boton')
            pgT.wait_for_function("() => document.getElementById('jornadas-al-dia').dataset.estado === 'sin-senal'", timeout=30000)
            sin = pgT.evaluate("document.querySelector('#jornadas-al-dia .al-dia-texto').textContent")
            ctxT.set_offline(False)
            ok('no hay nada nuevo' in boton and sin.startswith('Sin señal: lo de los demás, hasta las'),
               '«Actualizar» dice si llegó algo, y sin señal la franja dice hasta qué hora está lo de los demás: %s' % [boton, sin])
            # La jornada del relevo se cierra: abierta, el aviso del relevo le saldría al cabo de apoyo al entrar más adelante
            pgR.evaluate("async id => { const j = await SRP.almacen.uno('jornadas', id); await SRP.activa.cambiarEstatus(j, 'cerrada'); }", jr)
            esperar_cola(pgR)
            ok(apoyo('leer', {'id': jr})['jornada']['estatus'] == 'cerrada', 'la jornada del relevo queda cerrada para lo que sigue')
            ok(not errT and not errR, 'sin errores en los teléfonos del relevo: %s' % (errT + errR)[:2])
            ctxT.close(); ctxR.close()

            # El servidor se vacía después de la prueba: cambia su sello. El teléfono que manda con el de antes borra lo suyo
            # y lo dice; lo que tenía pendiente no llega al servidor limpio. Y quien entra después, igual
            ctxV = b.new_context(service_workers='block', geolocation={'latitude': 19.357, 'longitude': -99.06, 'accuracy': 5}, permissions=['geolocation'])
            ctxV.route('**/js/config.js*', config_real)
            pgV = ctxV.new_page(); errV = []; pgV.on('pageerror', lambda e: errV.append(str(e)))
            abrir(pgV); entrar(pgV, APOYO['correo'], CLAVE)
            pgV.evaluate("() => document.querySelectorAll('dialog[open]').forEach(d => d.close())")
            sello_antes = apoyo('sello', {}); sello0 = sello_antes['valor']
            ok(dentro(pgV) and pgV.evaluate("SRP.sesion.selloServidor()") == sello0, 'al entrar, el teléfono anota el sello de los datos del servidor')
            # Cada envío lleva hasta su tope de peso (80 KB; el backend del SIA corta el JSON en 100 KB): con un tope chico,
            # tres árboles salen en varios envíos y llegan todos
            envios = []
            pgV.on('request', lambda r: envios.append(len(r.post_data_buffer or b'')) if r.method == 'POST' and r.url.endswith('/srp/api/envios') else None)
            iniciar_jornada(pgV, 'Jornada de los envíos por peso'); esperar_cola(pgV)
            ctxV.set_offline(True)
            tres = [registrar(pgV) for _ in range(3)]
            pgV.evaluate("() => { SRP.cola.LOTE_BYTES = 1500; }")
            del envios[:]
            ctxV.set_offline(False)
            pgV.evaluate("() => SRP.envio.enviar({ manual: true })"); esperar_cola(pgV)
            tope = pgV.evaluate("() => { const t = SRP.cola.LOTE_BYTES; SRP.cola.LOTE_BYTES = 80000; return t; }")
            llegaron = [apoyo('leer', {'id': x})['arbol'] for x in tres]
            ok(tope == 1500 and len(envios) >= 2 and all(a and a['folio'] for a in llegaron),
               'cada envío lleva hasta su tope de peso: tres árboles salieron en %d envíos (%s bytes) y llegaron todos' % (len(envios), envios))
            jv = iniciar_jornada(pgV, 'Jornada antes del vaciado'); esperar_cola(pgV)
            ctxV.set_offline(True)
            rv = registrar(pgV)
            apoyo('sello', {'valor': 'sello-vaciado-%s' % CORRIDA})
            ctxV.set_offline(False)
            enviar_ante_vaciado(pgV)
            pgV.wait_for_function("() => !!sessionStorage.getItem('srp_aviso_vaciado') || document.getElementById('aviso').textContent.includes('se vació')", timeout=30000)
            pgV.wait_for_selector('html[data-listo]'); pgV.wait_for_function("() => document.getElementById('aviso').textContent.includes('se vació')", timeout=30000)
            v1 = pgV.evaluate("""async () => ({ aviso: document.getElementById('aviso').textContent, arboles: (await SRP.almacen.todosLocales('plantaciones')).filter(x => !SRP.remoto.plantaciones.has(x.id)).length,
              jornadas: (await SRP.almacen.todosLocales('jornadas')).filter(x => !SRP.remoto.jornadas.has(x.id)).length, cola: (await SRP.almacen.todos('envios')).length, sello: SRP.sesion.selloServidor(),
              dentro: !!SRP.sesion.usuario })""")
            # La prueba no vacía el servidor: lo de una jornada abierta vuelve a bajar. Se cuenta lo que no viene de él
            ok(v1['aviso'].strip().startswith('El servidor se vació después de la prueba: se borró lo que guardaba este teléfono.') and v1['arboles'] == 0 and v1['jornadas'] == 0
               and v1['cola'] == 0 and v1['sello'] == 'sello-vaciado-%s' % CORRIDA and v1['dentro'],
               'el teléfono que envía con el sello de antes borra lo que guardaba, sigue dentro y lo dice: %s' % {k: v1[k] for k in ('arboles', 'jornadas', 'cola', 'dentro')})
            ok(apoyo('leer', {'id': rv})['arbol'] is None, 'lo que tenía pendiente no llegó al servidor limpio')
            # Quien sale con algo guardado y entra después del vaciado: se borra al entrar, sin recargar
            ctxV.set_offline(True)
            iniciar_jornada(pgV, 'Jornada guardada al salir')
            pgV.evaluate("() => { SRP.sesion.olvidar(); SRP.app.mostrarAcceso(); }")
            apoyo('sello', {'valor': 'sello-vaciado-2-%s' % CORRIDA})
            ctxV.set_offline(False)
            entrar(pgV, APOYO['correo'], CLAVE)
            pgV.wait_for_function("() => document.getElementById('aviso').textContent.includes('se vació')", timeout=30000)
            v2 = pgV.evaluate("async () => [(await SRP.almacen.todosLocales('jornadas')).filter(x => !SRP.remoto.jornadas.has(x.id)).length, (await SRP.almacen.todos('envios')).length, SRP.sesion.selloServidor(), !!SRP.sesion.usuario]")
            ok(v2 == [0, 0, 'sello-vaciado-2-%s' % CORRIDA, True], 'quien entra después del vaciado con algo guardado lo pierde al entrar, y se le dice: %s' % v2)
            # Cada operación lleva el sello con que se anotó y viaja con él: un teléfono que pierde lo que guarda el navegador
            # (la sesión, los borradores) y conserva la cola no manda lo de la prueba al servidor vaciado
            iniciar_jornada(pgV, 'Jornada del teléfono sin navegador'); esperar_cola(pgV)
            ctxV.set_offline(True)
            rv3 = registrar(pgV)
            s3 = pgV.evaluate("() => [SRP.sesion.sello, SRP.cola.ops.length > 0 && SRP.cola.ops.every(o => o.sello === SRP.sesion.sello), localStorage.getItem(SRP.CONFIG.CLAVE_SELLO_SERVIDOR)]")
            ok(s3[0] == 'sello-vaciado-2-%s' % CORRIDA and s3[1] and s3[2] is None,
               'el sello vive en la base del teléfono, con la cola, y cada operación lleva el suyo: %s' % s3)
            apoyo('sello', {'valor': 'sello-vaciado-3-%s' % CORRIDA})
            pgV.evaluate("() => localStorage.clear()")
            ctxV.set_offline(False)
            pgV.reload(); pgV.wait_for_selector('html[data-listo]')
            entrar(pgV, APOYO['correo'], CLAVE)
            pgV.wait_for_function("() => document.getElementById('aviso').textContent.includes('se vació')", timeout=30000)
            pgV.evaluate("() => document.querySelectorAll('dialog[open]').forEach(d => d.close())")
            v3 = pgV.evaluate("async () => [(await SRP.almacen.todosLocales('plantaciones')).filter(x => !SRP.remoto.plantaciones.has(x.id)).length, (await SRP.almacen.todos('envios')).length, SRP.sesion.selloServidor(), !!SRP.sesion.usuario]")
            ok(v3 == [0, 0, 'sello-vaciado-3-%s' % CORRIDA, True] and apoyo('leer', {'id': rv3})['arbol'] is None,
               'quien pierde lo del navegador y conserva la cola entra después del vaciado: se borra lo suyo y no llega al servidor: %s' % v3)
            # Aunque el teléfono tome el sello nuevo sin borrar —como hacía la versión anterior—, lo anotado con el de antes
            # viaja con el suyo y no entra
            iniciar_jornada(pgV, 'Jornada del sello tomado sin comparar'); esperar_cola(pgV)
            ctxV.set_offline(True)
            rv4 = registrar(pgV)
            apoyo('sello', {'valor': 'sello-vaciado-4-%s' % CORRIDA})
            pgV.evaluate("async () => { SRP.sesion.sello = 'sello-vaciado-4-%s'; await SRP.almacen.ponerAjuste('sello_servidor', SRP.sesion.sello); }" % CORRIDA)
            ctxV.set_offline(False)
            enviar_ante_vaciado(pgV)
            pgV.wait_for_function("() => !!sessionStorage.getItem('srp_aviso_vaciado') || document.getElementById('aviso').textContent.includes('se vació')", timeout=30000)
            pgV.wait_for_selector('html[data-listo]'); pgV.wait_for_function("() => document.getElementById('aviso').textContent.includes('se vació')", timeout=30000)
            v4 = pgV.evaluate("async () => [(await SRP.almacen.todosLocales('plantaciones')).filter(x => !SRP.remoto.plantaciones.has(x.id)).length, (await SRP.almacen.todos('envios')).length, !!SRP.sesion.usuario]")
            ok(v4 == [0, 0, True] and apoyo('leer', {'id': rv4})['arbol'] is None,
               'lo anotado con el sello de antes viaja con el suyo aunque el teléfono ya tenga el nuevo: no entra y se borra: %s' % v4)
            apoyo('sello', {'valor': sello0, 'nota': sello_antes['nota']})
            ok(not errV, 'sin errores en el teléfono del vaciado: %s' % errV[:2])
            ctxV.close()

            # ---------- Lo enviado que no llega al abrir (reportes de campo del 15-12-2026) ----------
            # Antes, si la descarga fallaba una vez al abrir, la cuenta bajaba —21 árboles se veían como 1— hasta cerrar y volver a abrir
            ctxL = b.new_context(viewport={'width': 390, 'height': 844}, service_workers='block', geolocation={'latitude': 19.357, 'longitude': -99.06, 'accuracy': 5}, permissions=['geolocation'], timezone_id='America/Mexico_City')
            ctxL.route('**/js/config.js*', config_real)
            pgL = ctxL.new_page(); errL = []
            pgL.on('pageerror', lambda e: errL.append(str(e)))
            abrir(pgL); entrar(pgL, LENTO['correo'], CLAVE); esperar_remoto(pgL)
            iniciar_jornada(pgL, 'Jornada que no llega'); esperar_cola(pgL)
            jl = pgL.evaluate("() => SRP.activa.jornada.id")
            ok(pgL.evaluate(MANDAR, [jl, 5, 0]) == 5, 'otro teléfono con la misma cuenta manda 5 árboles de esa jornada')
            abrir(pgL); esperar_remoto(pgL)
            pgL.evaluate("SRP.app.mostrarVista('registrar')"); pgL.wait_for_timeout(900)
            l0 = pgL.evaluate(CUENTA_JORNADA)
            ok(l0['cuenta'] == '5 de 10 árboles' and l0['puntos'] == 5 and l0['franja'] is None and 'Al día' in l0['pastilla'] and l0['locales'] == 5,
               'con todo al día se ven los 5, y los de la jornada abierta quedan en el teléfono: %s' % l0)
            # Se cierra la aplicación, entran 3 más y al abrir la descarga falla, aunque el teléfono tiene conexión
            pgL.evaluate(MANDAR, [jl, 3, 5])
            cortar = lambda r: r.abort('timedout')
            ctxL.route('**/srp/api/plantaciones*', cortar)
            abrir(pgL); pgL.evaluate("SRP.app.mostrarVista('registrar')"); esperar_remoto(pgL, ('sin-senal',)); pgL.wait_for_timeout(700)
            l1 = pgL.evaluate(CUENTA_JORNADA)
            ok(l1['cuenta'] == '5 de 10 árboles en este teléfono' and l1['puntos'] == 5 and 'en este teléfono' in l1['mapa'] and l1['franja'] and 'Todavía no llega lo enviado' in l1['franja'] and 'no se perdieron' in l1['franja']
               and 'Incompleto' in l1['pastilla'] and l1['dato'] == 'falta',
               'si lo enviado no llega, la cuenta no baja, dice «en este teléfono», la franja lo explica y la pastilla no dice «Al día»: %s' % l1)
            v = pgL.evaluate(VISTA, 'registros')
            ok(v['franja'] and 'Se ve sólo lo que guarda este teléfono' in v['franja'], 'Mis registros también lo dice: %s' % v['franja'])
            # Cerrar la jornada y sacar su reporte con la cuenta a medias se avisa
            ctxL.route('**/srp/api/jornadas/*', cortar)
            CIERRE = "async () => JSON.stringify(await SRP.activa.confirmacionCierre(SRP.activa.jornada))"
            c1 = pgL.evaluate(CIERRE)
            ctxL.unroute('**/srp/api/jornadas/*', cortar)
            c2 = pgL.evaluate(CIERRE)
            ok('Se cuentan sólo los árboles de este teléfono' in c1 and 'Se cuentan sólo' not in c2 and '8' in c2 and pgL.evaluate("() => SRP.remoto.falta()"),
               'al cerrar la jornada sin lo enviado, se trae al menos esa jornada y se cuentan sus 8; si tampoco llega, la confirmación lo dice: %s' % c2[:200])
            # «Traer ahora», que sigue sin poder: lo dice y no toca lo que se está capturando
            pgL.evaluate("SRP.app.mostrarVista('registrar')"); pgL.wait_for_timeout(500); pgL.fill('#campo-comentarios', 'a medias')
            pgL.click('#registrar-remoto .franja-remoto-boton'); pgL.wait_for_function("() => document.getElementById('aviso').textContent.includes('Todavía no llega lo enviado')", timeout=15000)
            ok(pgL.evaluate("() => SRP.remoto.falta()"), '«Traer ahora» sin señal dice que se seguirá intentando solo')
            # La señal vuelve: llega solo, sin cerrar la aplicación ni cambiar de pantalla, y no se pierde lo escrito
            ctxL.unroute('**/srp/api/plantaciones*', cortar)
            esperar_remoto(pgL); pgL.wait_for_timeout(900)
            l2 = pgL.evaluate(CUENTA_JORNADA)
            ok(l2['cuenta'] == '8 de 10 árboles' and l2['puntos'] == 8 and l2['franja'] is None and 'Al día' in l2['pastilla'] and pgL.input_value('#campo-comentarios') == 'a medias',
               'al volver la señal llega solo: se ven los 8 sin volver a abrir, con lo que se estaba escribiendo: %s' % l2)
            pgL.fill('#campo-comentarios', '')
            # Una descarga que se queda a medias se da por perdida y se vuelve a pedir: antes se quedaba en «Trayendo…» para siempre
            m1 = pgL.evaluate("""async () => { const C = SRP.CONFIG, ms = C.ESPERA_SERVIDOR_MS, real = window.fetch; C.ESPERA_SERVIDOR_MS = 200;
              window.fetch = (u, o) => Promise.resolve(new Response(new ReadableStream({ start(c) { c.enqueue(new TextEncoder().encode('{"filas": [')); o.signal.addEventListener('abort', () => c.error(new DOMException('x', 'AbortError'))); } }), { status: 200, headers: { 'content-type': 'application/json' } }));
              const t = Date.now(), r = await Promise.race([SRP.servidor.pedir('GET', '/plantaciones?limite=1'), new Promise(s => setTimeout(() => s('colgada'), 8000))]);
              window.fetch = real; C.ESPERA_SERVIDOR_MS = ms; return [r === 'colgada' ? r : r.ok === true && !!r.datos, Date.now() - t]; }""")
            ok(m1[0] is False and 800 <= m1[1] < 4000, 'una respuesta que se corta a medias no se queda esperando: %s' % m1)
            # En otro teléfono, la misma cuenta sigue en su jornada aunque después se quede sin señal
            ctxM = b.new_context(viewport={'width': 390, 'height': 844}, service_workers='block', geolocation={'latitude': 19.357, 'longitude': -99.06, 'accuracy': 5}, permissions=['geolocation'], timezone_id='America/Mexico_City')
            ctxM.route('**/js/config.js*', config_real)
            pgM = ctxM.new_page(); pgM.on('pageerror', lambda e: errL.append(str(e)))
            abrir(pgM); entrar(pgM, LENTO['correo'], CLAVE); esperar_remoto(pgM); pgM.wait_for_timeout(600)
            ctxM.route('**/srp/api/**', cortar)
            abrir(pgM); pgM.evaluate("SRP.app.mostrarVista('registrar')"); esperar_remoto(pgM, ('sin-senal',)); pgM.wait_for_timeout(900)
            l3 = pgM.evaluate(CUENTA_JORNADA)
            ok(l3['jornada'] == jl and l3['cuenta'] == '8 de 10 árboles en este teléfono', 'en un segundo teléfono con la misma cuenta, sin señal, sigue la jornada abierta con sus árboles: %s' % l3)
            # Al salir no queda nada de lo enviado en el teléfono
            pgM.evaluate("() => { SRP.sesion.cerrar(); SRP.app.mostrarAcceso(); }"); pgM.wait_for_timeout(900)
            ok(pgM.evaluate("async () => [(await SRP.almacen.todosLocales('plantaciones')).length, (await SRP.almacen.todosLocales('jornadas')).length]") == [0, 0], 'al cerrar sesión no queda en el teléfono nada de lo enviado')
            ctxM.close()
            ok(not errL, 'sin errores en el teléfono de la señal débil: %s' % errL[:2])
            ctxL.close()

            ok(not errores, 'sin errores en la página: %s' % errores)
            ctx.close()
            b.close()
    finally:
        servicio.terminate()
        app.terminate()
        apoyo('quitar', {'ids': [u['id'] for u in CUENTAS]})
        apoyo('sello', sello_inicial)
        shutil.rmtree(fotos, ignore_errors=True)
    print('\n'.join(resultados))
    fallas = [r for r in resultados if r.startswith('FALLA')]
    print('\n%d comprobaciones, %d fallas' % (len(resultados), len(fallas)))
    sys.exit(1 if fallas else 0)


if __name__ == '__main__':
    main()
