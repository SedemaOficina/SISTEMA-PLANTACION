# RECORRIDO COMPLETO. El sistema arranca vacío: lo que hace falta para probar se captura aquí.
from playwright.sync_api import sync_playwright
import re, os, json, tempfile
# Dónde está la aplicación y dónde se dejan los archivos que la prueba descarga o fabrica. Se
# cambian con las variables SRP_BASE y SRP_SALIDA; sin ellas, el servidor local y una carpeta temporal
BASE=os.environ.get('SRP_BASE','http://127.0.0.1:8099/')
SALIDA=os.environ.get('SRP_SALIDA') or os.path.join(tempfile.gettempdir(),'srp_pruebas')
os.makedirs(SALIDA, exist_ok=True)
def sal(nombre): return os.path.join(SALIDA, nombre)
# La fecha de hoy se calcula: escrita a mano, la prueba caducaba al día siguiente (los
# registros «de hoy» dejaban de serlo y el filtro Hoy quedaba vacío)
import datetime
# SRP_HOY=AAAA-MM-DD corre la prueba como si ese fuera el día, en Python y en el navegador, a la hora de
# ahora: sirve para probar los bordes (un lunes, el día 1, el 1 de enero)
SRP_HOY=os.environ.get('SRP_HOY')
DESFASE=datetime.timedelta(0)
if SRP_HOY:
    _Fecha = datetime.date
    DESFASE = _Fecha.fromisoformat(SRP_HOY) - _Fecha.today()
    class _FechaMovida(_Fecha):
        @classmethod
        def today(cls):
            d = _Fecha.today() + DESFASE
            return cls(d.year, d.month, d.day)
    datetime.date = _FechaMovida
HOY=datetime.date.today().isoformat()
MESES=['ENE','FEB','MAR','ABR','MAY','JUN','JUL','AGO','SEP','OCT','NOV','DIC']
HOY_TXT=HOY[8:10]+'-'+MESES[int(HOY[5:7])-1]+'-'+HOY[0:4]   # como lo pinta SRP.util.formatearFecha
HOY_CHIP=HOY[8:10]+'-'+MESES[int(HOY[5:7])-1]+'-'+HOY[2:4]  # el atajo «Hoy», con el año en dos cifras
SRP_GPS='GPS del teléfono'
errores=[]; res=[]
def ok(c,m):
    res.append(('OK ' if c else 'FALLA ')+m)
    # Las fallas se dicen en cuanto ocurren, con el renglón de la prueba: una corrida que se
    # interrumpe no las pierde, y una falla de mensaje repetido («sin errores…») se ubica
    if not c:
        import inspect
        print(res[-1] + '  [renglón %d]' % inspect.currentframe().f_back.f_lineno, flush=True)

def esperar(pg, expr, ms):
    """Espera a que la expresión sea verdadera, preguntando desde aquí cada 200 ms. La expresión puede ser
    asíncrona (leer el almacén), y si no llega a cumplirse la comprobación que sigue lo dice."""
    for _ in range(max(1, ms // 200)):
        if pg.evaluate(expr): return True
        pg.wait_for_timeout(200)
    return bool(pg.evaluate(expr))

# La lista de Jornadas ya pintada: sus tarjetas son, en orden, las de la página de SRP.jornadas.lista. El filtro
# cambia al tocar, y la lista se pinta después de leer el almacén
JORNADAS_PINTADAS = ("(() => { const i = SRP.util.paginar(SRP.jornadas.lista, SRP.jornadas.pagina, 'jornadas-paginas').items, "
                     "d = [...document.querySelectorAll('#lista-jornadas .jornada')].map(x => x.dataset.clave); "
                     "return d.length === i.length && i.every((j, k) => j.clave === d[k]); })()")

# La ficha de una jornada terminó de abrirse: deja el foco en su título y sube al inicio. Antes, un menú abierto
# se iría con su tuerca fuera de la pantalla
FICHA_JORNADA = "document.activeElement === document.getElementById('jornada-titulo')"

def accion(pg, cont, cual, n=0):
    """Elige una acción de renglón: abre la tuerca del renglón y pulsa la opción.
    `cont` es un selector o un locator que contiene el renglón."""
    loc = (pg.locator(cont) if isinstance(cont, str) else cont).locator('button[data-accion=%s]' % cual).nth(n)
    loc.locator('xpath=ancestor::div[contains(@class,"acciones-menu")]').locator('.btn-tuerca').click()
    pg.wait_for_timeout(120)
    loc.click()

def abrir_sup(pg):
    # Los desgloses de Supervisión van plegados en el teléfono: las comprobaciones de su contenido los abren
    esperar(pg, "!!SRP.supervision.modelo", 8000)
    pg.evaluate("SRP.supervision.abrirTodo()"); pg.wait_for_timeout(400)

def anio_con_datos(pg, espera=1500):
    """Supervisión en «Año». A principios de enero el año en curso todavía no tiene jornadas cerradas y se
    ve vacío: entonces se pasa al anterior, para probar con datos cualquier día."""
    pg.click('#sup-tipos .chip[data-tipo=anio]'); pg.wait_for_timeout(espera)
    if not pg.evaluate("!!document.querySelector('#vista-supervision .sup-cifras')"): pg.click('#sup-anterior'); pg.wait_for_timeout(espera)

def mes_con_datos(pg, espera=1500):
    """Supervisión en «Mes», igual: el día 1 el mes en curso todavía no tiene jornadas y se pasa al anterior."""
    pg.click('#sup-tipos .chip[data-tipo=mes]'); pg.wait_for_timeout(espera)
    if not pg.evaluate("!!document.querySelector('#vista-supervision .sup-cifras')"): pg.click('#sup-anterior'); pg.wait_for_timeout(espera)

def confirmar_escribiendo(pg, texto):
    # Lo que no se deshace pide escribir una palabra: el botón no se activa hasta que coincide
    pg.fill('#confirmar-palabra', texto); pg.click('#btn-confirmar-si')

def abrir_filtros(pg):
    """En teléfono los filtros de Registros van plegados: se abren antes de usarlos."""
    if pg.is_visible('#btn-filtros') and pg.get_attribute('#btn-filtros','aria-expanded')!='true':
        pg.click('#btn-filtros'); pg.wait_for_timeout(150)

def getComputedStyle_punto(pagina):
    """Ancho del punto de color de la primera marca de estado a la vista."""
    return pagina.evaluate("(() => { const e = document.querySelector('.estado-texto'); return e ? getComputedStyle(e, '::before').width : null; })()")

def entrar_como(pagina, uid):
    """Entra con cualquier cuenta. La lista de prueba sólo ofrece una por rol: a las demás (de
    demostración, de otras instituciones) se les añade su opción para poder probar con ellas."""
    pagina.evaluate("id => { const s = document.getElementById('sel-usuario-prueba'); if (![...s.options].some(o => o.value === id)) s.add(new Option(id, id)); }", uid)
    pagina.select_option('#sel-usuario-prueba', uid); pagina.click('#btn-entrar-prueba')

def fecha_correcta(pg):
    """Una fecha de hace más de 30 días pregunta si es correcta: se responde que sí, como quien la eligió."""
    pg.wait_for_timeout(300)
    if pg.is_visible('#dlg-confirmar') and pg.inner_text('#dlg-confirmar-titulo') == '¿La fecha es correcta?':
        pg.click('#btn-confirmar-si'); pg.wait_for_timeout(500)

def aceptar_avisos(pagina, ms=20000):
    """Espera a que terminen los avisos de entrada (<html data-avisos="listos">) y acepta con «Entendido» los de relevo y
    de jornada compartida que salgan en el camino."""
    for _ in range(4):
        pagina.wait_for_function("""() => document.documentElement.dataset.avisos === 'listos' || (document.getElementById('dlg-confirmar').open
          && ['Jornada compartida', 'Relevo de cabo'].includes(document.getElementById('dlg-confirmar-titulo').textContent))""", timeout=ms)
        if not pagina.evaluate("document.getElementById('dlg-confirmar').open"): return
        pagina.click('#btn-confirmar-si'); pagina.wait_for_timeout(300)

def esperar_avisos(pagina, ms=20000):
    """Espera a que la página termine de revisar los avisos de entrada: o ya hay uno a la vista, o no hubo ninguno."""
    pagina.wait_for_function("() => document.documentElement.dataset.avisos === 'listos' || document.getElementById('dlg-confirmar').open", timeout=ms)

def iniciar_jornada(pg, nombre, fecha=None, comentarios='', programa='p-refor'):
    """Declara una jornada desde Nuevo registro. Si ya hay una activa, abre otra con «Cambiar de jornada»."""
    if not pg.is_visible('#vista-registrar'): pg.evaluate("SRP.app.mostrarVista('registrar')")
    # Con muchos datos Nuevo registro tarda en prepararse: se espera a que esté listo, no un tiempo fijo
    pg.wait_for_function("() => !document.getElementById('panel-iniciar-jornada').hidden || !document.getElementById('franja-jornada').hidden", timeout=20000)
    # Con otra activa, «Cambiar de jornada» e «Iniciar otra jornada». La franja puede estar repintándose: se vuelve a tocar
    if pg.is_hidden('#panel-iniciar-jornada'):
        a_la_vista = "() => [...document.querySelectorAll('#ini-nombre, #btn-cambiar-nueva')].some(e => e.offsetParent !== null)"
        for _ in range(10):
            if pg.evaluate(a_la_vista): break
            try: pg.click('#btn-jornada-cambiar', timeout=3000); pg.wait_for_function(a_la_vista, timeout=3000)
            except Exception: pass
        if pg.is_visible('#btn-cambiar-nueva'): pg.click('#btn-cambiar-nueva')
    pg.fill('#ini-nombre', nombre); pg.fill('#ini-fecha', fecha or HOY)
    pg.select_option('#ini-programa', programa)   # el programa es de la jornada
    pg.fill('#ini-meta', '10')                      # y la meta de árboles también
    if comentarios: pg.fill('#ini-comentarios', comentarios)
    pg.click('#btn-iniciar-jornada'); fecha_correcta(pg)
    # Con muchos datos, la jornada nueva tarda en quedar activa: se espera a que lo esté (si el formulario la rechaza, no llega)
    try: pg.wait_for_function("n => SRP.activa.jornada && SRP.activa.jornada.nombre === n", arg=nombre, timeout=20000)
    except Exception: pass
    return pg.evaluate("SRP.activa.jornada && SRP.activa.jornada.id")

def reporte_de(pg, nombre=None):
    """Abre el cierre del reporte de una jornada cerrada, como lo hace «Generar reporte» en su ficha de
    Jornadas: la más reciente, o la que contenga `nombre`. Devuelve cuántas cerradas había."""
    n = pg.evaluate("""async nombre => { const c = (await SRP.jornadas.jornadasAlcance()).filter(j => j.estatus === 'cerrada')
        .sort((a, b) => b.fecha.localeCompare(a.fecha) || String(b.fecha_inicio).localeCompare(String(a.fecha_inicio)));
      const j = nombre ? c.find(x => x.nombre.includes(nombre)) : c[0];
      if (j) await SRP.reportes.abrir(j.registros, j.fecha, j.cabo_id, j); return c.length; }""", nombre)
    pg.wait_for_timeout(500)
    con_hora(pg)
    return n


def con_hora(pg, hora='12:00'):
    """La hora de finalización es obligatoria: si el cierre la trae vacía, se escribe, como lo haría el cabo."""
    pg.evaluate("h => { const e = document.getElementById('cie-hora'); if (e && !e.value) e.value = h; }", hora)

def registrar(pg, busqueda, especie_id, programa='p-refor', fecha=None, foto=None):
    """Captura un árbol de principio a fin y devuelve el identificador con que se guardó.
    `busqueda` es lo que se teclea para que la especie salga en la lista. Con `fecha` distinta de
    la jornada activa, inicia una jornada de ese día (la fecha se hereda de la jornada)."""
    if not pg.is_visible('#vista-registrar'): pg.evaluate("SRP.app.mostrarVista('registrar')"); pg.wait_for_timeout(400)
    activa=pg.evaluate("SRP.activa.jornada && [SRP.activa.jornada.fecha, SRP.activa.jornada.programa_id]")
    if activa != [fecha or HOY, programa] or pg.is_visible('#panel-iniciar-jornada'):
        iniciar_jornada(pg, 'Jornada de prueba ' + (fecha or HOY), fecha or HOY, programa=programa)
    pg.click('#btn-ubicacion'); pg.wait_for_timeout(700)
    pg.fill('#campo-especie', busqueda); pg.wait_for_timeout(200)
    pg.dispatch_event('.combo-opcion[data-id="%s"]' % especie_id, 'mousedown'); pg.wait_for_timeout(150)
    # El programa es el de la jornada: para otro programa, otra jornada
    if foto: pg.set_input_files('#foto-archivo', foto); pg.wait_for_timeout(800)
    editando = pg.evaluate("SRP.formulario.estado.editando ? SRP.formulario.estado.editando.id : null")
    pg.click('#form-plantacion button[type=submit]'); pg.wait_for_timeout(800)
    # Una jornada que no es de hoy se confirma una vez
    if pg.is_visible('#dlg-confirmar'): pg.click('#btn-confirmar-si'); pg.wait_for_timeout(800)
    # Con precisión buena y sin avisos se guarda de una vez; si algo hay que revisar, la ficha pide confirmar
    if pg.is_visible('#dlg-resumen'): pg.click('#btn-resumen-guardar'); pg.wait_for_timeout(600)
    pg.wait_for_timeout(300)
    return editando or pg.evaluate("SRP.formulario.estado.ultimoGuardado")

# Cargar o recargar la app espera a que termine de arrancar (la marca data-listo que pone js/app.js), no
# un tiempo fijo: un navegador más lento o un equipo ocupado no adelantan la prueba
from playwright.sync_api import Page
_ir, _recargar = Page.goto, Page.reload
def _esperar_arranque(pg):
    # Se espera el elemento, no una consulta: en WebKit, una consulta a media navegación no regresa nunca
    try: pg.wait_for_selector('html[data-listo="true"]', state='attached', timeout=15000)
    except Exception: pass   # no arrancó (una prueba que la rompe a propósito): sigue la prueba
def _goto(self, url, *a, **k):
    r = _ir(self, url, *a, **k)
    if url.startswith(BASE): _esperar_arranque(self)
    return r
def _reload(self, *a, **k):
    r = _recargar(self, *a, **k)
    if self.url.startswith(BASE): _esperar_arranque(self)
    return r
Page.goto, Page.reload = _goto, _reload
# El motor del navegador: Chromium por omisión; SRP_MOTOR=webkit (el de Safari en iPhone) o firefox
MOTOR=os.environ.get('SRP_MOTOR','chromium')
# SRP_LENTO=4: cada página corre como en un equipo 4 veces más lento (sólo Chromium). Encuentra las esperas
# que alcanzan en un equipo rápido y no en otro
LENTO=float(os.environ.get('SRP_LENTO') or 0)
with sync_playwright() as p:
    b=getattr(p, MOTOR).launch()
    # Las ventanas de jornada completa y de árboles de más esperan respuesta. Casi ninguna prueba
    # trata de ellas: en cuanto abren se contestan solas —seguir registrando, registrar el árbol,
    # dejar lo previsto como estaba—. Las secciones que sí las prueban piden su contexto con `contexto_llano`.
    # La ubicación de la jornada es obligatoria. Casi ninguna prueba trata de ella: si se toca «Iniciar
    # jornada» sin punto, se captura a mano el del Zócalo, como lo haría quien la registra. Las que
    # prueban la regla lo apagan con window.__sinPuntoAutomatico.
    PUNTO_JORNADA = """document.addEventListener('click', (e) => {
      if (window.__sinPuntoAutomatico || !e.target.closest || !e.target.closest('#btn-iniciar-jornada')) return;
      if (!window.SRP || !SRP.activa || SRP.activa.punto) return;
      document.getElementById('ini-coord-lat').value = '19.432600'; document.getElementById('ini-coord-lng').value = '99.133200';
      SRP.activa.aplicarCoordenadas();
    }, true);"""
    # En el teléfono los filtros de Jornadas arrancan plegados; casi ninguna prueba trata de eso, así que
    # se abren al cargar, como si la persona tocara «Filtros». `window.__filtrosComoEnTelefono` lo apaga
    FILTROS_ABIERTOS = """document.addEventListener('DOMContentLoaded', () => {
      if (window.__filtrosComoEnTelefono) return;
      const p = document.getElementById('jornada-panel-filtros'); if (p) p.dataset.abierto = 'true';
    });"""
    # El modo sol arranca encendido; las pruebas corren con él apagado, como un teléfono donde se apagó (sus
    # colores son los que revisan). Su arranque se prueba en un contexto sin esto (contexto_sin_preferencias)
    MODO_SOL_APAGADO = """try { if (localStorage.getItem('srp_contraste') === null) localStorage.setItem('srp_contraste', 'normal'); } catch (e) {}"""
    _contexto_nuevo = b.new_context
    def _contexto_base(*a, **k):
        # Firefox no emula un teléfono (is_mobile): el resto de la prueba vale igual
        if MOTOR == 'firefox': k.pop('is_mobile', None)
        # El WebKit de Playwright en Windows se cae al recargar sin red con el service worker: en él se
        # bloquea, y lo de sin señal se prueba en Chromium
        if MOTOR == 'webkit': k.setdefault('service_workers', 'block')
        c = _contexto_nuevo(*a, **k)
        if LENTO > 1 and MOTOR == 'chromium': _frenar(c)
        return c
    # El freno va por una sesión propia del protocolo de Chromium. Con ella, el «sin red» de Playwright se pierde
    # al recargar: por eso también se manda por esa sesión
    def _frenar(c):
        sesiones, red = [], {'offline': False, 'latency': 0, 'downloadThroughput': -1, 'uploadThroughput': -1}
        def poner_red(s):
            try: s.send('Network.enable'); s.send('Network.emulateNetworkConditions', red)
            except Exception: pass   # la página ya se cerró
        def nueva(pg):
            s = c.new_cdp_session(pg); sesiones.append(s)
            s.send('Emulation.setCPUThrottlingRate', {'rate': LENTO})
            if red['offline']: poner_red(s)
        _sin_red = c.set_offline
        def sin_red(sin):
            _sin_red(sin); red['offline'] = bool(sin)
            for s in sesiones: poner_red(s)
        c.set_offline = sin_red
        c.on('page', nueva)
    def contexto_llano(*a, **k):
        c = _contexto_base(*a, **k)
        # Con SRP_HOY el reloj de la página también se mueve; el tiempo sigue corriendo desde ahí
        if SRP_HOY: c.clock.install(time=datetime.datetime.now(datetime.timezone.utc) + DESFASE)
        c.add_init_script(PUNTO_JORNADA)
        c.add_init_script(FILTROS_ABIERTOS)
        c.add_init_script(MODO_SOL_APAGADO)
        return c
    ATENDER_VENTANAS = """setInterval(() => {
      const c = document.getElementById('dlg-completa'); if (c && c.open) c.close();
      const d = document.getElementById('dlg-confirmar'); if (!d || !d.open) return;
      const t = d.textContent;
      if (t.includes('¿Lo registra de todos modos?')) d.close('si');
      else if (t.includes('¿Actualizar los árboles previstos')) d.close('no');
    }, 60);"""
    def _contexto(*a, **k):
        c = contexto_llano(*a, **k)
        c.add_init_script(ATENDER_VENTANAS)
        return c
    # Para las secciones que levantan una copia de la app con su propio servidor (el cambio de versión)
    import http.server as _hs, threading as _th, shutil as _sh, tempfile as _tf, functools as _ft
    _hs.ThreadingHTTPServer.request_queue_size = 256   # como pruebas/servir.py: sin conexiones rechazadas al abrir
    _app = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    # En Windows un enlace simbólico pide permisos de administrador; un enlace de directorio no
    def _enlazar(origen, destino):
        try: os.symlink(origen, destino)
        except OSError:
            import _winapi; _winapi.CreateJunction(origen, destino)
    # Antes de borrar la copia se quitan sus enlaces: así el borrado nunca alcanza las carpetas de la app
    def _desenlazar(raiz):
        for _d in ['js', 'css', 'vendor', 'assets']:
            r = os.path.join(raiz, _d)
            if os.path.islink(r): os.unlink(r)
            elif hasattr(os.path, 'isjunction') and os.path.isjunction(r): os.rmdir(r)
    b.new_context = _contexto
    ctx=b.new_context(viewport={'width':390,'height':844},geolocation={'latitude':19.432,'longitude':-99.133},
                      permissions=['geolocation'],accept_downloads=True,device_scale_factor=2)
    pg=ctx.new_page()
    pg.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and errores.append(m.text))
    pg.on('pageerror', lambda e: errores.append(str(e)))
    pg.goto(BASE); pg.wait_for_timeout(1200)

    # ---------- ACCESO ----------
    ok(pg.is_visible('#vista-acceso'),'la pantalla de acceso abre primero')
    # La marca se lee de index.html, no se escribe aquí: así la prueba no caduca en cada bloque
    MARCA=re.search(r'js/config\.js\?v=([\w.]+)', open(os.path.join(os.path.dirname(__file__), '..', 'index.html'), encoding='utf-8').read()).group(1)
    ok(MARCA in pg.inner_text('#version'),'la versión sale de la marca del archivo: '+pg.inner_text('#version'))
    # VERSIÓN EN PANTALLA (guía SIA, sección 8): VERSION y la marca dicen lo mismo, y la franja lo muestra
    VERSION=open(os.path.join(os.path.dirname(__file__), '..', 'VERSION'), encoding='utf-8').read().strip()
    ok(VERSION==MARCA,'el archivo VERSION (%s) y la marca ?v= (%s) dicen lo mismo' % (VERSION, MARCA))
    vtxt=pg.inner_text('#version-sia'); esperado=('Versión de prueba ' if VERSION.startswith('0.') else 'Versión ')+VERSION
    ok(pg.is_visible('#version-sia') and vtxt==esperado,'la versión se ve en pantalla desde el acceso: '+vtxt)
    vcaja=pg.evaluate("(() => { const r = document.getElementById('version-sia').getBoundingClientRect(); return { top: r.top, alto: r.height, ancho: r.width, fija: getComputedStyle(document.getElementById('version-sia')).position }; })()")
    ok(vcaja['fija']=='fixed' and vcaja['top']==0 and vcaja['alto']>=19 and vcaja['ancho']==390,'la franja de la versión va fija arriba, de orilla a orilla: %s' % vcaja)
    sinmarca=pg.evaluate("""() => [...document.querySelectorAll('script[src],link[rel=stylesheet][href]')]
        .map(e=>e.src||e.href).filter(u=>u.includes('127.0.0.1')&&!u.includes('?v=')).length""")
    ok(sinmarca==0,'todos los archivos propios llevan marca de versión')
    ok(pg.locator('#form-acceso .obligatorio').count()==2,'el acceso marca sus dos campos obligatorios con asterisco, sin leyenda aparte')
    faltan=pg.evaluate("""() => [...document.querySelectorAll('input[required],select[required]')]
        .filter(e=>{const l=document.querySelector('label[for='+CSS.escape(e.id)+']'); return !l||!l.querySelector('.obligatorio');})
        .map(e=>e.id)""")
    ok(faltan==[],'todo campo obligatorio lleva asterisco: faltan '+str(faltan))
    ok(pg.locator('#sel-usuario-prueba option').count()==7,'la entrada de prueba ofrece siete cuentas, una por rol: las cuatro de la Secretaría y directivo, coordinador y cabo de una alcaldía')

    pg.click('#form-acceso button[type=submit]'); pg.wait_for_timeout(150)
    ok(pg.locator('#acceso-errores li').count()==2,'el acceso vacío pide correo y contraseña')
    pg.fill('#acceso-correo','nadie@ejemplo.local'); pg.fill('#acceso-clave','x')
    pg.click('#form-acceso button[type=submit]'); pg.wait_for_timeout(150)
    ok('no está dado de alta' in pg.inner_text('#acceso-errores'),'un correo desconocido se rechaza')
    pg.fill('#acceso-correo','CABO@Ejemplo.Local'); pg.fill('#acceso-clave','loquesea')
    pg.click('#form-acceso button[type=submit]'); pg.wait_for_timeout(700)
    ok(pg.is_visible('#vista-registrar') and 'Fulana' in pg.inner_text('#usuario-nombre'),'se entra con el correo, sin importar mayúsculas')
    ok('Cabo' in pg.inner_text('#usuario-perfil'),'y el perfil dice Cabo: '+pg.inner_text('#usuario-perfil'))
    ok(pg.is_hidden('#menu-cuenta') and pg.is_visible('#btn-cuenta') and pg.locator('#btn-cuenta svg').count()==1,'la cuenta es un botón con icono; nombre y salidas van plegados')
    pg.click('#btn-cuenta'); pg.wait_for_timeout(150)
    ok(pg.get_attribute('#btn-cuenta','aria-expanded')=='true' and pg.is_visible('#usuario-nombre') and pg.is_visible('#btn-cerrar-sesion'),'al tocarlo muestra nombre, perfil y cerrar sesión')
    ok(pg.is_visible('#btn-cambiar-perfil'),'y cambiar de usuario, mientras haya datos de prueba')
    # Modo sol: interruptor en el menú; sube el contraste y se recuerda en el dispositivo
    ok(pg.get_attribute('#btn-contraste','role')=='switch' and pg.get_attribute('#btn-contraste','aria-checked')=='false','el menú ofrece «Modo sol»; en un teléfono donde se apagó, sigue apagado')
    pg.click('#btn-contraste'); pg.wait_for_timeout(150)
    sol=pg.evaluate("(() => ({ modo: document.documentElement.dataset.contraste, marcado: document.getElementById('btn-contraste').getAttribute('aria-checked'), texto: getComputedStyle(document.body).color, guardado: localStorage.getItem(SRP.CONFIG.CLAVE_CONTRASTE) }))()")
    ok(sol=={'modo':'alto','marcado':'true','texto':'rgb(0, 0, 0)','guardado':'alto'},'al activarlo el texto pasa a negro y la preferencia se guarda: %s' % sol)
    pg.click('#btn-contraste'); pg.wait_for_timeout(150)
    ok(pg.evaluate("document.documentElement.dataset.contraste") is None and pg.evaluate("localStorage.getItem(SRP.CONFIG.CLAVE_CONTRASTE)")=='normal','y se apaga igual')
    pg.mouse.move(1,1)   # el puntero quedaba sobre el botón de ubicación y pintaba su estado hover
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    ok(pg.is_hidden('#menu-cuenta'),'Escape cierra el menú de la cuenta')
    ok(pg.locator('#herramientas-prueba #btn-cambiar-perfil').count()==0,'no está duplicado al pie')

    # ---------- INICIAR JORNADA ----------
    ok(pg.is_visible('#panel-iniciar-jornada') and pg.is_hidden('#registrar-columnas'),'sin jornada abierta, Nuevo registro pide iniciar una antes del formulario')
    ok(pg.is_hidden('#btn-iniciar-cancelar'),'y sin jornada no hay «Cancelar»: no hay a dónde volver')
    ok(pg.input_value('#ini-fecha')=='' and pg.get_attribute('#ini-fecha','max')==HOY,'la fecha de la jornada arranca vacía y no admite futuro')
    pg.evaluate("window.__sinPuntoAutomatico = true")   # aquí se prueban los errores: sin punto automático
    pg.click('#btn-iniciar-jornada'); pg.wait_for_timeout(300)
    ok(pg.is_visible('#ini-errores') and 'nombre' in pg.inner_text('#ini-errores').lower() and 'fecha' in pg.inner_text('#ini-errores').lower(),'sin nombre ni fecha no se inicia: '+pg.inner_text('#ini-errores').replace('\n',' | '))
    pg.fill('#ini-nombre','Parque Hundido'); pg.fill('#ini-fecha','2030-01-01'); pg.click('#btn-iniciar-jornada'); pg.wait_for_timeout(300)
    ok('posterior a hoy' in pg.inner_text('#ini-errores'),'ni con fecha futura')
    pg.click('#btn-ini-hoy'); pg.wait_for_timeout(200)
    ok(pg.input_value('#ini-fecha')==HOY,'«Hoy» pone la fecha de un toque')
    # Detectar la ubicación de la jornada: el botón va antes del campo de ubicación, llena alcaldía y colonia y no toca lo escrito
    orden=pg.evaluate("[...document.querySelectorAll('#form-iniciar-jornada button, #form-iniciar-jornada input, #form-iniciar-jornada output')].map(e => e.id)")
    ok(orden.index('btn-ini-detectar') < orden.index('ini-ubicacion') and orden.index('ini-nombre') < orden.index('btn-ini-detectar'),'el botón «Detectar ubicación» está entre el nombre y el campo de ubicación: %s' % orden[:5])
    ok(pg.is_hidden('#ini-lugar') and 'btn-primario' in pg.get_attribute('#btn-ini-detectar','class') and 'Detectar ubicación' in pg.inner_text('#btn-ini-detectar'),'antes de detectar: nada de alcaldía ni colonia, botón azul con su icono')
    pg.evaluate("window.__sinPuntoAutomatico = false")
    pg.fill('#ini-ubicacion','Av. Insurgentes Sur 1500, Benito Juárez')
    pg.click('#btn-ini-detectar'); pg.wait_for_timeout(700)
    det=[pg.inner_text('#ini-lugar'), pg.inner_text('#ini-detectado'), pg.get_attribute('#btn-ini-detectar','class'), pg.input_value('#ini-ubicacion')]
    ok(det[0].startswith('Cuauhtémoc · Col. ') and 'detectada' in det[1] and 'Complete abajo' not in det[1] and 'btn-editar' in det[2] and det[3]=='Av. Insurgentes Sur 1500, Benito Juárez',
       'al tocarlo, un renglón con alcaldía y colonia, el aviso corto, el botón pasa a neutro con lápiz y lo escrito en Ubicación se conserva: %s' % det)
    pg.fill('#ini-comentarios','Jornada de prueba con la comunidad'); pg.click('#btn-iniciar-jornada'); pg.wait_for_timeout(400)
    ok('programa' in pg.inner_text('#ini-errores').lower() and 'plantar' in pg.inner_text('#ini-errores').lower(),'sin programa ni meta no se inicia la jornada')
    pg.select_option('#ini-programa','p-refor'); pg.fill('#ini-meta','25'); pg.click('#btn-iniciar-jornada'); pg.wait_for_timeout(600)
    ok(pg.is_hidden('#panel-iniciar-jornada') and pg.is_visible('#registrar-columnas') and pg.is_visible('#franja-jornada'),'con la jornada iniciada aparece el formulario con su franja')
    ok(pg.evaluate("SRP.formulario.programaDeJornada()")=='p-refor' and pg.evaluate("SRP.activa.jornada.programa_id")=='p-refor' and 'Reforestación' in pg.text_content('#franja-jornada'),'el programa de la jornada queda guardado, es el de sus árboles y se lee en la franja')
    ok(pg.evaluate("SRP.activa.jornada.arboles_previstos")==25 and '0 de 25' in pg.text_content('#franja-jornada') and 'JORNADA ACTIVA' in pg.text_content('#franja-jornada').upper() and pg.is_visible('#titulo-arbol') and pg.inner_text('#titulo-arbol')=='Nuevo árbol',
       'la meta queda en la jornada; el panel dice «Jornada activa» y «0 de 25», y el formulario empieza con su título «Nuevo árbol»: '+pg.text_content('#franja-jornada').replace('\n',' '))
    ok('Parque Hundido' in pg.text_content('#franja-jornada') and HOY_TXT in pg.text_content('#franja-jornada') and '0 de 25 árboles' in pg.text_content('#franja-jornada'),'la franja dice la jornada, su fecha y cuántos árboles lleva: '+pg.text_content('#franja-jornada').replace('\n',' '))
    jor=pg.evaluate("async () => { const j = (await SRP.almacen.todos('jornadas'))[0]; return [j.nombre, j.ubicacion, j.fecha, j.comentarios, j.estatus, j.cabo_id]; }")
    ok(jor==['Parque Hundido', 'Av. Insurgentes Sur 1500, Benito Juárez', HOY, 'Jornada de prueba con la comunidad', 'abierta', 'u-cabo-1'],'la jornada queda guardada con su ubicación, abierta y a nombre del cabo: %s' % jor)
    ok('Insurgentes' in pg.text_content('#franja-jornada') and 'Cuauhtémoc' in pg.text_content('#franja-jornada') and 'Alcaldía' not in pg.text_content('#franja-jornada'),'y la franja muestra la ubicación escrita y la colonia y alcaldía detectadas: '+pg.text_content('#franja-jornada').replace('\n',' '))
    geo=pg.evaluate("async () => { const j = (await SRP.almacen.todos('jornadas'))[0]; return [j.alcaldia, j.alcaldia_cve, !!j.colonia, !!j.colonia_cve, typeof j.lat, typeof j.gps_precision_m, j.punto_origen]; }")
    ok(geo[0]=='Cuauhtémoc' and geo[1] and geo[2] and geo[3] and geo[4]=='number' and geo[5]=='number' and geo[6]=='gps','la jornada guarda punto, precisión, alcaldía y colonia con sus claves, y que el punto vino del GPS: %s' % geo)
    # Sin ubicación la jornada no se registra: el error lo dice bajo el botón
    sin=pg.evaluate("""async () => { const previa = SRP.activa.jornada; SRP.activa.mostrarInicio(true); const antes = [document.getElementById('ini-lugar').hidden ? '—' : 'lleno', document.getElementById('btn-ini-detectar').className.includes('btn-primario')];
      document.getElementById('ini-nombre').value = 'Sin detectar'; document.getElementById('ini-programa').value = 'p-refor'; document.getElementById('ini-meta').value = '5'; document.getElementById('btn-ini-hoy').click(); await SRP.activa.iniciarJornada();
      const e = document.getElementById('btn-ini-detectar-error'); const r = [antes, !!e && e.textContent.includes('Ubique la jornada'), (await SRP.almacen.todos('jornadas')).some(j => j.nombre === 'Sin detectar')];
      SRP.activa.jornada = previa; await SRP.activa.preparar(); return r; }""")
    ok(sin==[['—',True],True,False],'al abrir otra vez el panel vuelve a los guiones, y sin ubicación la jornada no se registra: el error lo dice bajo el botón: %s' % sin)
    pg.wait_for_timeout(300)
    ok('Parque Hundido' in pg.text_content('#franja-jornada'),'y «Parque Hundido» sigue siendo la jornada activa')
    # Sin jornada no hay forma de registrar: el formulario no se ve, ni en computadora, y sus botones devuelven al inicio
    bloqueo=pg.evaluate("""async () => { const j = SRP.activa.jornada; SRP.activa.jornada = null; SRP.activa.mostrarInicio(true);
      const oculto = getComputedStyle(document.getElementById('registrar-columnas')).display === 'none';
      document.getElementById('btn-ubicacion').click(); const sigue = !document.getElementById('panel-iniciar-jornada').hidden;
      SRP.activa.jornada = j; await SRP.activa.preparar(); return [oculto, sigue]; }""")
    ok(bloqueo==[True,True],'sin jornada el formulario no se muestra ni responde: %s' % bloqueo)
    ok(pg.is_hidden('#campo-fecha'),'la fecha de plantación no se pide por árbol: se hereda de la jornada')

    # ---------- REGISTRAR ----------
    # A nombre de quién se registra lo dice el encabezado; no se repite como campo
    ok(pg.locator('#campo-cabo').count()==0,'la pantalla no repite el nombre de quien captura')
    ok(pg.locator('#form-plantacion .nota-obligatorio').count()==0,'ni la nota del asterisco en el formulario del árbol')
    ok(pg.evaluate("['campo-especie','campo-otra-especie'].every(i=>{const e=document.getElementById(i); return e.spellcheck===false && e.getAttribute('autocorrect')==='off' && e.getAttribute('autocapitalize')==='off';})"),
       'los nombres de especie no pasan por corrector ni mayúsculas automáticas')
    ok(pg.evaluate("document.getElementById('campo-especie').required"),
       'lo obligatorio lo anuncia el atributo required, no sólo el asterisco')
    orden=pg.evaluate("""()=>{const t=document.getElementById('vista-registrar').innerHTML;
        return [t.indexOf('btn-ubicacion'), t.indexOf('id="detalles-coord"'), t.indexOf('id="mapa"')];}""")
    ok(orden[0]<orden[1]<orden[2],'orden: botón de ubicación, captura a mano y luego el mapa')
    rev=pg.evaluate("(() => { const b=document.getElementById('btn-revisar'); const r=b.getBoundingClientRect(); const m=document.getElementById('form-plantacion').getBoundingClientRect(); return { verde: getComputedStyle(b).backgroundColor, icono: !!b.querySelector('svg'), alto: Math.round(r.height), ancho: Math.round(r.width), formulario: Math.round(m.width) }; })()")
    ok(rev['verde']=='rgb(30, 122, 70)' and rev['icono'] and rev['alto']>=56 and rev['ancho']>=rev['formulario']-2,
       '«Guardar» es verde, con disco, alto y de margen a margen en teléfono: %s' % rev)
    ok(pg.locator('.leaflet-marker-icon').count()==0,'la ubicación no se pide sola')
    # Aquí las teselas no cargan (la red de la sesión bloquea al proveedor) y ese aviso pisa al
    # inicial. Lo que se comprueba es lo que importa: el mapa nunca queda mudo sobre qué hacer.
    msj=pg.inner_text('#mapa-estado')
    ok(any(t in msj for t in ['Registrar ubicación del punto','Toque el mapa','capturar coordenadas']),
       'el mapa siempre dice cómo colocar el punto: '+msj[:60]+'…')
    capas=pg.evaluate("SRP.CONFIG.MAPA.CAPAS.map(c=>c.url)")
    ok('World_Imagery' in capas[0] and len(capas)==3,'la capa de abajo es satélite, con nombres encima')
    ok('Google Maps' in pg.text_content('.leaflet-control-attribution'),'se muestra la atribución del proveedor (Google sin cuenta, el de arranque)')
    cred=pg.evaluate("(() => { const a=document.querySelector('.leaflet-control-attribution'); const h1=a.getBoundingClientRect().height; a.click(); const h2=a.getBoundingClientRect().height; a.click(); return { un_renglon: h1 < 22, se_abre: h2 > h1, bandera: !!a.querySelector('svg') }; })()")
    ok(cred=={'un_renglon':True,'se_abre':True,'bandera':False},'en teléfono el crédito del mapa ocupa un renglón y al tocarlo se ve completo: %s' % cred)
    ok(pg.locator('#acceso-clave').count()==0 and pg.get_attribute('#campo-comentarios','autocomplete')=='off' and pg.get_attribute('#form-plantacion','autocomplete')=='off',
       'con sesión abierta no hay campo de contraseña en la página y los campos piden no autollenar')

    # ESCALA DE ÉNFASIS: una acción de apoyo nunca se pinta como la principal de la pantalla.
    # Eran las dos del mismo color y no se distinguía cuál era el camino normal.
    pg.mouse.move(0, 0); pg.wait_for_timeout(150)   # el color se mide sin el puntero encima
    enfasis=pg.evaluate("""() => {
      const c = e => getComputedStyle(e).color;
      const principal = document.getElementById('btn-ubicacion');
      return {
        principal_relleno: getComputedStyle(principal).backgroundColor,
        apoyo: c(document.querySelector('#detalles-coord summary')),
        gris: c(document.querySelector('.nota')),
        cerrar_caja: getComputedStyle(document.getElementById('btn-cerrar-sesion')).backgroundColor,
        cerrar_borde: getComputedStyle(document.getElementById('btn-cerrar-sesion')).borderTopWidth,
        cerrar_subrayado: getComputedStyle(document.getElementById('btn-cerrar-sesion')).textDecorationLine
      };
    }""")
    ok(enfasis['principal_relleno']=='rgb(27, 95, 170)','la acción principal es el acento azul relleno: '+enfasis['principal_relleno'])
    ok(enfasis['apoyo']==enfasis['gris'],'y la de apoyo va en gris, no en el acento: '+enfasis['apoyo'])
    ok(enfasis['cerrar_borde']=='0px' and enfasis['cerrar_caja'] in ('rgba(0, 0, 0, 0)','transparent') and 'underline' not in enfasis['cerrar_subrayado'],
       'cerrar sesión es un renglón de texto del menú de la cuenta, sin caja ni subrayado: %s' % enfasis)

    # Los datos del punto son campos del formulario, no un recuadro bajo el mapa
    ok(pg.locator('.ficha-datos').count()==0,'bajo el mapa no cuelga el recuadro de datos')
    ok(pg.inner_text('#dato-coordenadas')=='—' and pg.inner_text('#dato-alcaldia')=='—',
       'sin punto, los campos del punto están en blanco')
    ok(pg.locator('.campo-punto .campo-lectura').count()==4,
       'coordenadas, origen, alcaldía y colonia son cuatro campos de sólo lectura; la prioridad no va en el árbol')
    ok(pg.evaluate("['dato-coordenadas','dato-origen','dato-alcaldia','dato-colonia'].every(i=>document.querySelector('label[for='+i+']'))"),
       'y cada uno lleva su etiqueta, como cualquier campo')

    # ESPEJO DE CAMPOS (sólo en la versión de prueba; se elimina al cerrar la Etapa 1).
    # Lo que importa no es que pinte una tabla, sino que no pueda mentir: lo que enseña sale
    # del mismo objeto que escribe Guardar, y entre lo visible y el espejo no puede faltar
    # ningún campo del registro. Si alguien agrega uno nuevo y lo olvida, esto falla.
    ok(pg.is_visible('#espejo-campos'),'el espejo de campos aparece con datos de prueba')
    ok(pg.evaluate("!document.querySelector('#espejo-campos details').open && !document.getElementById('espejo-cierre').open"),'y sale plegado: «Campos que viajan a la base…» se abre sólo cuando se quiere revisar')
    cobertura=pg.evaluate("""() => {
      const registro = SRP.formulario.registroPrevisto();
      const enEspejo = [...document.querySelectorAll('#espejo-cuerpo .espejo-campo')].map(e=>e.textContent);
      const cubiertos = new Set([...SRP.espejo.VISIBLES, ...enEspejo]);
      return { faltan: Object.keys(registro).filter(k=>!cubiertos.has(k)),
               sobran: enEspejo.filter(k=>!(k in registro)),
               cuantos: enEspejo.length };
    }""")
    ok(cobertura['faltan']==[] and cobertura['sobran']==[],
       'ningun campo del registro queda sin enseñarse: faltan %s, sobran %s' % (cobertura['faltan'], cobertura['sobran']))
    ok(cobertura['cuantos']>=12,'el espejo lista los campos ocultos (%d)' % cobertura['cuantos'])
    ok(pg.locator('#espejo-bitacora tr').count()>=8,'y los de la bitácora, que se escribe sola al guardar')
    filaCabo=pg.locator('#espejo-cuerpo tr', has_text='cabo_id').text_content()   # plegado: se lee el contenido, no lo pintado
    ok('u-cabo-1' in filaCabo,'enseña el valor de verdad, no un ejemplo: '+filaCabo.replace(chr(9),' ')[:60])
    antes=pg.locator('#espejo-cuerpo tr', has_text='alcaldia_cve').text_content()   # plegado: se lee el contenido, no lo pintado
    ok('—' in antes,'sin punto, alcaldia_cve está vacío')

    pg.click('#btn-ubicacion'); pg.wait_for_timeout(800)
    despues=pg.locator('#espejo-cuerpo tr', has_text='alcaldia_cve').text_content()   # plegado: se lee el contenido, no lo pintado
    ok('09' in despues,'y se llena en cuanto hay punto, sin recargar: '+despues.replace(chr(9),' ')[:50])
    ok(pg.inner_text('#dato-alcaldia')=='Cuauhtémoc','el botón ubica y deriva la alcaldía real: '+pg.inner_text('#dato-alcaldia'))
    fic=pg.evaluate("(() => { const c=document.querySelector('.campo-punto .campo-triple .campo'); const r=document.querySelector('.campo-punto .campo-triple').getBoundingClientRect(); return { filas: getComputedStyle(c).display, sin_caja: getComputedStyle(document.getElementById('dato-alcaldia')).borderTopStyle, alto: Math.round(r.height) }; })()")
    ok(fic['filas']=='block' and fic['sin_caja']=='none' and fic['alto']<120,'en teléfono los datos del punto van en una ficha compacta, sin rótulos a la vista: %s' % fic)
    pg.focus('#campo-especie'); pg.wait_for_timeout(150)
    ok(pg.is_visible('#lista-especies') and pg.locator('#lista-especies .combo-opcion[aria-selected=true]').count()==0,'al abrir la lista de especies ninguna aparece elegida')
    pg.evaluate("document.getElementById('campo-especie').blur()"); pg.wait_for_timeout(250)
    ok(pg.inner_text('#dato-colonia')=='CENTRO IV','y la colonia real, como viene en la capa: '+pg.inner_text('#dato-colonia'))

    # CAPAS DEL SIA. Puntos conocidos, y los dos defectos de la capa anterior que la definitiva corrige.
    capas=pg.evaluate("""() => {
      const d=(la,lo)=>SRP.derivacion.derivar(la,lo);
      const t0=performance.now(); for (let i=0;i<100;i++) d(19.3+i*0.002,-99.2+i*0.002); const ms=(performance.now()-t0)/100;
      return {
        n:[SRP.CAPAS.alcaldias.geojson.features.length, SRP.CAPAS.uga.geojson.features.length],
        // Colonias: solape U HAB dentro de pueblo, suelo de conservación, colonia cuyo interior cae en otra alcaldía
        solapeCol:d(19.332484,-99.217506), conservacion:d(19.1867,-99.2422), cruzaAlc:d(19.31297,-99.046812),
        nCol:SRP.CAPAS.colonias.geojson.features.length,
        zocalo:d(19.4326,-99.1332), ajusco:d(19.2000,-99.2500), milpa:d(19.1000,-99.0200),
        hueco:d(19.483808,-99.149920),
        solape:[d(19.4406,-99.0895).alcaldia, d(19.4406,-99.0895).alcaldia],
        fuera:d(19.60,-99.37).alcaldia, ms:ms.toFixed(2),
        origen:SRP.CAPAS.alcaldias.meta.origen.includes('SIA') && SRP.CAPAS.uga.meta.origen.includes('SIA')
      };
    }""")
    ok(capas['n']==[16,1624],'cargan las 16 alcaldías y las 1,624 UGA del SIA: '+str(capas['n']))
    ok(capas['origen'],'y las capas dicen de dónde vienen')
    ok(capas['zocalo']['alcaldia']=='Cuauhtémoc' and capas['zocalo']['alcaldia_cve']=='09015','el Zócalo deriva Cuauhtémoc con su clave INEGI')
    ok(capas['zocalo']['uga'].startswith('CUH-'),'y una UGA de Cuauhtémoc: '+capas['zocalo']['uga'])
    ok(capas['ajusco']['alcaldia']=='Tlalpan' and capas['milpa']['alcaldia']=='Milpa Alta','el Ajusco es Tlalpan y el sur es Milpa Alta')
    ok(capas['hueco']['alcaldia']=='Gustavo A. Madero' and 'alcaldias=sia-2026-01-01' in capas['hueco']['capa_version'],
       'el punto que caía en el hueco de 1.2 ha ya deriva alcaldía con la capa definitiva: %s (%s)' % (capas['hueco']['alcaldia'], capas['hueco']['capa_version']))
    ok(capas['solape'][0]==capas['solape'][1]=='Venustiano Carranza','el antiguo solape GAM–VCA deriva una sola alcaldía')
    ok(capas['fuera'] is None,'fuera de la ciudad no deriva nada')
    ok(float(capas['ms'])<5,'derivar cuesta menos de 5 ms por punto (%s ms)' % capas['ms'])
    ok('alcaldias=' in capas['zocalo']['capa_version'] and 'uga=' in capas['zocalo']['capa_version'] and 'colonias=' in capas['zocalo']['capa_version'],
       'la versión guarda la de cada capa: '+capas['zocalo']['capa_version'])
    # Capa de colonias
    ok(capas['nCol']==1837,'la capa de colonias trae las 1,837 unidades territoriales del IECM')
    ok(capas['zocalo']['colonia']=='CENTRO IV' and capas['zocalo']['colonia_cve']=='15-040','el Zócalo deriva CENTRO IV con su clave CVEUT')
    ok(capas['solapeCol']['colonia_cve']=='08-017','en un solape gana la colonia más pequeña (U HAB dentro del pueblo): '+str(capas['solapeCol']['colonia']))
    ok(capas['conservacion']['colonia'] is None and capas['conservacion']['alcaldia']=='Tlalpan','en suelo de conservación hay alcaldía pero no colonia')
    ok(capas['cruzaAlc']['colonia_cve']=='07-010' and capas['cruzaAlc']['alcaldia']=='Tláhuac',
       'la alcaldía sale de su capa aunque la colonia diga otra demarcación: '+capas['cruzaAlc']['alcaldia'])
    ok(pg.inner_text('#dato-coordenadas').count('.')==2,'la coordenada se escribe en su campo: '+pg.inner_text('#dato-coordenadas'))
    ok(',' not in pg.inner_text('#mapa-estado'),'y no se repite bajo el mapa: '+pg.inner_text('#mapa-estado'))
    ok('Actualizar ubicación' in pg.inner_text('#btn-ubicacion'),'con punto puesto, el botón pasa a actualizar')
    # Con punto puesto no se captura: se corrige, y se ve como todo lo que se corrige
    corr=pg.evaluate("""() => {
      const b = document.getElementById('btn-ubicacion');
      return { clase: b.className, color: getComputedStyle(b).color,
               editar: getComputedStyle(document.documentElement).getPropertyValue('--editar').trim(),
               icono: b.innerHTML.includes(SRP.ICONOS.ubicacion.match(/d="([^"]+)"/)[1]),
               texto: b.textContent.trim() };
    }""")
    ok('btn-editar' in corr['clase'] and corr['color']=='rgb(30, 35, 39)' and corr['editar'].upper()=='#8A4B00',
       'y pasa a corregir: neutro con lápiz; el ámbar queda para «atención»: '+corr['color'])
    ok(corr['icono'] and corr['texto'].startswith('Actualizar'),
       'conserva el icono de ubicación y cambia el texto, porque el color nunca va solo')

    # DE DÓNDE SALIÓ EL PUNTO. Sin fotografía obligatoria, la coordenada es la prueba, y no
    # todas valen lo mismo. Se comprueba en los cuatro caminos por los que se puede colocar.
    ok(SRP_GPS in pg.inner_text('#dato-origen') and '±' in pg.inner_text('#dato-origen'),
       'el punto del GPS se guarda como tal, con su precisión: '+pg.inner_text('#dato-origen'))
    ok(pg.evaluate("SRP.mapa.origen")=='gps' and isinstance(pg.evaluate("SRP.mapa.precision"), int),
       'y la precisión queda en número, no sólo en el mensaje de pantalla')

    # Al capturar a mano, el margen del aparato deja de describir el punto y se borra
    pg.click('#detalles-coord summary'); pg.wait_for_timeout(200)
    ok(pg.is_visible('#coord-lat'),'el desplegable de captura manual abre al pulsarlo')
    pg.fill('#coord-lat','19.4400'); pg.fill('#coord-lng','-99.1400')
    pg.click('#btn-coord-aplicar'); pg.wait_for_timeout(500)
    ok(pg.evaluate("SRP.mapa.origen")=='manual' and pg.evaluate("SRP.mapa.precision") is None,
       'un punto capturado a mano no hereda la precisión del GPS')
    ok('mano' in pg.inner_text('#dato-origen'),'y lo dice en pantalla: '+pg.inner_text('#dato-origen'))

    # La regla que sostiene el dato: sólo el GPS tiene precisión, pase lo que pase
    invariante=pg.evaluate("""() => {
      const casos = [['gps', 12], ['mapa', 12], ['manual', 12], ['ajustado', 12]];
      const antes = { lat: SRP.mapa.lat, lng: SRP.mapa.lng, origen: SRP.mapa.origen, precision: SRP.mapa.precision };
      const malos = casos.filter(([origen, precision]) => {
        SRP.mapa.colocar(19.4326, -99.1332, 'prueba', { origen, precision });
        return (SRP.mapa.precision !== null) !== (origen === 'gps');
      }).map(c => c[0]);
      SRP.mapa.colocar(antes.lat, antes.lng, 'prueba', { origen: antes.origen, precision: antes.precision });
      return malos;
    }""")
    ok(invariante==[],'la precisión existe si y sólo si el punto vino del GPS; falla en '+str(invariante))

    # Precisión a la vista: insignia con palabra y margen, y círculo sobre el mapa
    prec=pg.evaluate("""() => {
      const antes = { lat: SRP.mapa.lat, lng: SRP.mapa.lng, origen: SRP.mapa.origen, precision: SRP.mapa.precision };
      const ver = (origen, precision) => {
        SRP.mapa.colocar(19.4326, -99.1332, 'Punto colocado.', { origen, precision });
        const i = document.querySelector('#mapa-estado .precision');
        return [i ? i.dataset.nivel : null, i ? i.textContent : '', !!SRP.mapa.margen,
                !!document.querySelector('#mapa-estado .precision-consejo')];
      };
      const r = { buena: ver('gps', 8), aceptable: ver('gps', 25), baja: ver('gps', 60), manual: ver('manual', null) };
      SRP.mapa.colocar(antes.lat, antes.lng, 'prueba', { origen: antes.origen, precision: antes.precision });
      return r;
    }""")
    ok(prec['buena'][:3]==['buena','Precisión buena · ±8 m',True] and not prec['buena'][3],'con ±8 m la precisión es buena, se escribe y se dibuja su círculo: %s' % prec['buena'])
    ok(prec['aceptable'][0]=='aceptable' and prec['aceptable'][3],'con ±25 m es aceptable y aconseja revisar el punto')
    ok(prec['baja'][0]=='baja' and prec['baja'][3],'con ±60 m es baja y dice qué hacer')
    ok(prec['manual'][0] is None and not prec['manual'][2],'un punto a mano no muestra insignia ni círculo')
    # El círculo: trazo de 2.5 px sobre un halo blanco de 1 px a cada lado, para verse sobre cualquier mapa
    c19=pg.evaluate("""() => { const antes = { lat: SRP.mapa.lat, lng: SRP.mapa.lng, origen: SRP.mapa.origen, precision: SRP.mapa.precision };
      SRP.mapa.colocar(19.4326, -99.1332, 'x', { origen: 'gps', precision: 20 });
      const capas = SRP.mapa.margen.getLayers().map(x => [x.options.weight, x.options.color, x.options.fill !== false]);
      SRP.mapa.colocar(antes.lat, antes.lng, 'prueba', { origen: antes.origen, precision: antes.precision });
      return [capas, SRP.util.color('fondo'), SRP.util.color('editar')]; }""")
    ok(c19[0]==[[4.5,c19[1],False],[2.5,c19[2],True]],'el círculo de precisión lleva un trazo de 2.5 px sobre un halo blanco de 1 px: %s' % c19[0])
    ok(pg.evaluate("getComputedStyle(document.querySelector('.barra-guardar')).position")=='sticky','Revisar y guardar va en una barra fija al pie')
    pg.set_viewport_size({'width':1280,'height':900}); pg.wait_for_timeout(300)
    col=pg.evaluate("(() => { const m=document.getElementById('mapa').getBoundingClientRect(), f=document.getElementById('form-plantacion').getBoundingClientRect(); return { debajo: f.top >= m.bottom, mismo_borde: Math.abs(f.left - document.querySelector('.registrar-ubicacion').getBoundingClientRect().left) < 2 }; })()")
    ok(col=={'debajo':True,'mismo_borde':True},'en computadora el formulario va debajo del mapa, en la misma columna: %s' % col)
    pg.set_viewport_size({'width':390,'height':844}); pg.wait_for_timeout(300)

    # Con la captura a mano desplegada no conviven dos formas de fijar el punto: el botón de
    # ubicación se oculta, y vuelve al cerrar el desplegable
    ok(not pg.is_visible('#btn-ubicacion'),'con la captura a mano abierta, el botón de ubicación se oculta')
    pg.click('#detalles-coord summary'); pg.wait_for_timeout(200)
    ok(pg.is_visible('#btn-ubicacion'),'y reaparece al cerrar el desplegable')
    pg.click('#btn-ubicacion'); pg.wait_for_timeout(800)   # se deja en GPS para lo que sigue

    # La fecha viene de la jornada
    ok(pg.input_value('#campo-fecha')==HOY,'la fecha de plantación ya viene puesta por la jornada')

    pg.fill('#campo-especie','fraxinus'); pg.wait_for_timeout(120)
    ok(pg.locator('.combo-opcion').count()==2 and 'Fresno' in pg.inner_text('#lista-especies'),'el autocompletado busca por nombre científico')
    # Catálogo real: 83 especies con clave ESP-0000, y se busca también por los otros nombres comunes
    ok(pg.evaluate("SRP.ref.deTipo('especie', true).length")==83 and pg.evaluate("SRP.CATALOGO_ESPECIES.meta.total")==83,'el catálogo es el real del SIA: 83 especies')
    pg.fill('#campo-especie','acecintle'); pg.wait_for_timeout(120)
    ok(pg.locator('.combo-opcion[data-id="ESP-0001"]').count()==1 and 'también: Acecintle' in pg.inner_text('#lista-especies'),'busca por otro nombre común y dice por cuál coincidió: '+pg.inner_text('.combo-opcion[data-id="ESP-0001"]').replace('\n',' '))
    pg.fill('#campo-especie','fresno'); pg.wait_for_timeout(120)
    ok(pg.locator('.combo-opcion[data-id^=ESP]').count()>=2,'un nombre que señala a varias especies las ofrece todas, no resuelve solo (%d)' % pg.locator('.combo-opcion[data-id^=ESP]').count())
    pg.fill('#campo-especie','fres'); pg.wait_for_timeout(120)
    pg.dispatch_event('.combo-opcion[data-id="ESP-0029"]','mousedown'); pg.wait_for_timeout(200)
    ok(pg.input_value('#campo-especie')=='Fresno (Fraxinus uhdei)','al elegir, el campo queda como en el catálogo')
    ok(pg.evaluate("document.activeElement.id")=='campo-especie','elegir especie deja el foco en la especie: no salta a otro campo')
    # El programa es el de la jornada: el formulario del árbol no lo tiene
    prog=pg.evaluate("({ campo: document.querySelectorAll('#campo-programa, #caja-programa, #programa-botones').length, valor: SRP.formulario.valores().programa_id })")
    ok(prog=={'campo':0,'valor':'p-refor'},'el programa es el de la jornada y el formulario del árbol no lo pregunta: %s' % prog)
    # El texto guía de los campos de fecha vacíos se comprueba en la fecha de la jornada
    vac=pg.evaluate("(() => { const e=document.getElementById('ini-fecha').closest('.envoltura-vacio'); return e ? e.querySelector('.texto-vacio').textContent : null; })()")
    ok(vac=='Seleccione la fecha','la fecha de la jornada lleva el texto guía «Seleccione la fecha»: %s' % vac)
    foco=pg.evaluate("(() => { const e=document.getElementById('campo-comentarios'); e.focus(); const c=getComputedStyle(e); const r=[c.outlineStyle, c.borderTopColor]; e.blur(); return r; })()")
    ok(foco==['none','rgb(27, 95, 170)'],'el foco de un campo de texto es borde azul, el mismo color de foco de toda la app: %s' % foco)

    from PIL import Image; Image.new('RGB',(2400,1800),(70,110,60)).save(sal('arbol.jpg'),quality=90)
    ok(pg.locator('input[type=file][accept^=image]').count()==2,'hay dos selectores de fotografía: «Tomar foto» y «Galería»')
    alin=pg.evaluate("(() => { const l=document.querySelector('fieldset.campo legend').getBoundingClientRect().left, e=document.querySelector('label[for=campo-especie]').getBoundingClientRect().left; return Math.round(l-e); })()")
    ok(alin==0,'la etiqueta «Fotografía» se alinea con las demás: %s px' % alin)
    nav=pg.evaluate("(() => { const n=document.getElementById('navegacion'); const r=n.getBoundingClientRect(); const b=document.querySelector('.barra-guardar').getBoundingClientRect(); return { fija: getComputedStyle(n).position, abajo: Math.round(innerHeight - r.bottom) <= 1, barra_encima: b.bottom <= r.top + 1 }; })()")
    ok(nav=={'fija':'fixed','abajo':True,'barra_encima':True},'en teléfono las secciones van abajo y la barra de guardar queda encima: %s' % nav)
    # Dos botones (prueba en campo del 19-11-2026: en un Android el menú del teléfono sólo abría las fotos guardadas)
    f_ = pg.evaluate("""() => ['etq-foto-camara', 'etq-foto'].map(id => { const l = document.getElementById(id), i = document.getElementById(l.htmlFor);
      return [l.textContent.trim(), i.getAttribute('accept'), i.getAttribute('capture'), !!l.querySelector('svg')]; })""")
    ok(f_==[['Tomar foto', 'image/*', 'environment', True], ['Galería', 'image/*', None, True]] and 'abre la cámara' in pg.inner_text('#foto-nota'),
       '«Tomar foto» abre la cámara de atrás y «Galería» las fotos guardadas, cada uno con su icono, y una línea dice cuál es cuál: %s' % f_)
    lado=pg.evaluate("(() => { const a = document.getElementById('etq-foto-camara').getBoundingClientRect(), b = document.getElementById('etq-foto').getBoundingClientRect(); return [Math.round(a.top) === Math.round(b.top), a.height >= 44 && b.height >= 44]; })()")
    ok(lado==[True, True],'los dos botones van lado a lado y del alto de un botón: %s' % lado)
    pg.evaluate("document.getElementById('aviso').hidden = true")
    pg.set_input_files('#foto-archivo', files=[{'name': 'notas.pdf', 'mimeType': 'application/pdf', 'buffer': b'%PDF-1.4\n' + b'0' * 100}])
    esperar(pg, "() => !document.getElementById('aviso').hidden", 6000)
    ok('El archivo no es una imagen.' in pg.evaluate("() => document.getElementById('aviso').textContent") and pg.is_hidden('#ficha-foto'),
       'un archivo que no es imagen se rechaza con su aviso y no queda como fotografía')
    pg.evaluate("document.getElementById('aviso').hidden = true")
    ok(pg.is_hidden('#ficha-foto'),'sin foto no hay ficha de archivo')
    pg.set_input_files('#foto-archivo',sal('arbol.jpg')); pg.wait_for_timeout(900)
    ok(pg.is_visible('#ficha-foto') and pg.inner_text('#foto-nombre')=='arbol.jpg','la ficha dice el nombre del archivo')
    ok(pg.evaluate("(() => { const z=document.getElementById('etq-foto'); return z.classList.contains('con-foto') && document.getElementById('etq-foto-camara').classList.contains('con-foto') && getComputedStyle(z).flexDirection==='row' && z.getBoundingClientRect().height < 70 && document.getElementById('foto-nota').hidden; })()"),
       'con foto cargada los dos botones quedan en un renglón para cambiarla, sin la línea que los explica')
    # La cámara carga igual que la galería
    pg.click('#btn-foto-quitar'); pg.wait_for_timeout(300)
    pg.set_input_files('#foto-camara',sal('arbol.jpg')); pg.wait_for_timeout(900)
    ok(pg.is_visible('#ficha-foto') and pg.inner_text('#foto-nombre')=='arbol.jpg','la foto tomada con la cámara se carga como la de la galería')
    ok(any(u in pg.inner_text('#foto-peso') for u in ['KB','MB','B']),'y cuánto pesa ya comprimida: '+pg.inner_text('#foto-peso'))
    dims=pg.evaluate("new Promise(r=>{const i=new Image();i.onload=()=>r([i.width,i.height]);i.src=document.getElementById('foto-vista').src})")
    ok(dims[0]<=800 and dims[1]<=800,'la foto se comprime a %sx%s'%tuple(dims))
    pg.click('#btn-foto-quitar'); pg.wait_for_timeout(300)
    ok(pg.is_hidden('#ficha-foto'),'la papelera quita la foto')
    pg.set_input_files('#foto-archivo',sal('arbol.jpg')); pg.wait_for_timeout(900)

    # Ficha de revisión: sólo se abre cuando hay algo que revisar. Con ±40 m la precisión es aceptable, no buena
    ctx.set_geolocation({'latitude':19.432,'longitude':-99.133,'accuracy':40}); pg.click('#btn-ubicacion'); pg.wait_for_timeout(700)
    pg.click('#form-plantacion button[type=submit]'); pg.wait_for_timeout(900)
    ok(pg.is_visible('#dlg-resumen') and pg.is_visible('#revision-avisos') and pg.locator('#revision-avisos li[data-tipo=precision]').count()==1,'con precisión aceptable la ficha de revisión se abre y dice por qué: '+pg.inner_text('#revision-avisos').replace('\n',' '))
    ok(pg.locator('#revision-mapa .leaflet-marker-icon').count()==1,'la ficha muestra el mapa con el punto')
    ok(pg.locator('.revision-fila', has_text='Fotografía').locator('img.revision-foto').count()==1,
       'y la fotografía, en su propio renglón al final')
    ok(pg.locator('#revision-lista').bounding_box()['y'] < pg.locator('img.revision-foto').bounding_box()['y'],
       'la fotografía va debajo de los datos, no encima')
    ok(pg.evaluate("getComputedStyle(document.querySelector('.revision-fila dt')).fontWeight")=='700',
       'las etiquetas de la ficha van en negritas')
    # Lo que se ve es chico; la caja, del tamaño de un dedo para arrastrarla
    pin_=pg.evaluate("(() => { const d = document.createElement('div'); d.className = 'pin'; d.innerHTML = SRP.mapa.ICONO_SVG; document.body.appendChild(d); const r = d.querySelector('.pin-halo').getBoundingClientRect(); d.remove(); return [Math.round(r.width), SRP.mapa.icono.options.iconSize[0]]; })()")
    ok(pin_[0]<=24 and pin_[1]>=44,
       'el punto del árbol es discreto (la mira mide %s px) y se arrastra con el dedo (caja de %s px)' % tuple(pin_))
    id1=pg.evaluate("SRP.formulario.estado.idPrevisto")
    ok(len(id1)>20 and pg.locator('#revision-lista .revision-id').count()==0 and 'Identificador' not in pg.inner_text('#revision-lista'),'el identificador queda fijado pero no se muestra en la ficha')
    ok(pg.locator('button[data-campo=punto]').count()==1,'sólo las coordenadas remiten al mapa')
    ok(pg.locator('.revision-fila', has_text='Alcaldía').locator('button').count()==0,'la alcaldía no se edita: sale del punto')
    ok(pg.inner_text('button[data-campo=especie]').strip()=='Editar','la ficha usa la palabra Editar')
    ok(HOY_TXT in pg.inner_text('#revision-lista'),'las fechas se leen con el mes en letras: '+HOY_TXT)
    ok(pg.locator('#revision-lista .folio-provisional').count()==0 and 'Folio' not in pg.inner_text('#revision-lista'),'la ficha no enseña el folio, igual que el detalle: lo pone el servidor')
    # Editar especie desde la ficha: el texto queda seleccionado y la lista ofrece todo, no sólo «Otra especie»
    pg.click('#revision-lista button[data-campo=especie]'); pg.wait_for_timeout(300)
    opc=pg.locator('#lista-especies .combo-opcion').count()
    ok(pg.evaluate("document.activeElement.id")=='campo-especie' and opc>=5 and pg.input_value('#campo-especie')!='',
       'Editar especie vuelve al campo con su texto y la lista completa (%d opciones)' % opc)
    pg.fill('#campo-especie','fres'); pg.wait_for_timeout(200)
    n_fres=pg.evaluate("SRP.ref.deTipo('especie', true).filter(e => SRP.ref.especieCoincide(e, 'fres')).length")+1
    ok(pg.locator('#lista-especies .combo-opcion').count()==n_fres,'y al teclear vuelve a filtrar (%d)' % pg.locator('#lista-especies .combo-opcion').count())
    pg.dispatch_event('.combo-opcion[data-id="ESP-0029"]','mousedown'); pg.wait_for_timeout(200)
    pg.click('#form-plantacion button[type=submit]'); pg.wait_for_timeout(800)
    pg.click('#btn-resumen-cerrar'); pg.wait_for_timeout(200)
    ok(not pg.is_visible('#dlg-resumen') and pg.locator('#btn-resumen-corregir').count()==0,'la ficha cierra con la × y no hay botón Corregir')
    pg.click('#form-plantacion button[type=submit]'); pg.wait_for_timeout(800)
    fijo=pg.evaluate("(() => { const d=document.getElementById('dlg-resumen'); d.scrollTop=600; const c=d.querySelector('.dialogo-cabecera').getBoundingClientRect(); const b=document.getElementById('btn-resumen-guardar').getBoundingClientRect(); const dr=d.getBoundingClientRect(); d.scrollTop=0; return { arriba: Math.round(c.top-dr.top), botonVisible: b.top>=dr.top && b.bottom<=dr.bottom, sticky: getComputedStyle(d.querySelector('.dialogo-cabecera')).position }; })()")
    ok(fijo['sticky']=='sticky' and fijo['botonVisible'] and fijo['arriba']<=8,'la cabecera queda fija arriba y Guardar a la vista aunque se desplace la ficha: %s' % fijo)
    pie=pg.evaluate('''() => { const d=document.getElementById('dlg-resumen'); const b=document.getElementById('btn-resumen-guardar');
      const p=b.closest('.dialogo-pie'); const br=b.getBoundingClientRect(), dr=d.getBoundingClientRect();
      return { pie: !!p && getComputedStyle(p).position==='sticky', ancho: br.width >= dr.width*0.8, abajo: br.top > dr.top + dr.height/2 }; }''')
    ok(all(pie.values()),'Guardar va al pie de la ficha, fijo y a todo el ancho: %s' % pie)
    orden=pg.evaluate("[...document.querySelectorAll('#revision-lista > .revision-fila dt')].map(x=>x.textContent)")
    ok(orden[0]=='Especie' and orden[-1]=='Fotografía' and 'Folio' not in orden and 'Cabo' not in orden and pg.locator('.revision-sistema').count()==0,
       'la ficha empieza por Especie y termina en Fotografía, sin folio ni «Cabo», como el detalle, y sin «Datos del sistema»: %s' % orden[-3:])
    dist=pg.inner_text('#revision-lista .revision-fila:first-child dd')
    ok('revision-distribucion' in pg.inner_html('#revision-lista .revision-fila:first-child dd') and any(t in dist for t in ['Nativa','Introducida','Endémica','Exótica']),'la fila de Especie dice también el tipo de distribución del catálogo: '+dist.replace('\n',' · '))
    ok(pg.locator('.revision-fila', has_text='Cómo se obtuvo').locator('.precision').count()==1,'«Cómo se obtuvo» muestra la insignia de precisión del GPS')
    apil=pg.evaluate("(() => { const d=document.getElementById('dlg-resumen'); const m=d.querySelector('.revision-mapa'); const cs=getComputedStyle(m); return { aislado: cs.isolation==='isolate' && cs.zIndex==='0', cab: parseInt(getComputedStyle(d.querySelector('.dialogo-cabecera')).zIndex), foco: document.activeElement.id, contiene: getComputedStyle(d).overscrollBehavior }; })()")
    ok(apil['aislado'] and apil['cab']>=2 and apil['foco']=='dlg-resumen-titulo' and apil['contiene']=='contain',
       'el mapa va aislado bajo la cabecera, el foco abre en el título y el desplazamiento no se encadena: %s' % apil)
    esp=pg.evaluate("""(() => { const cat = SRP.formulario.registroPrevisto();
      const campo = document.getElementById('campo-otra-especie'), previo = campo.value; campo.value = 'Especie escrita';
      const otra = SRP.formulario.valores.call(Object.assign({}, SRP.formulario, {estado: Object.assign({}, SRP.formulario.estado, {especieId: SRP.formulario.OTRA})}));
      campo.value = previo;
      return { estatusCat: 'especie_estatus' in cat, catId: cat.especie_id, estatusOtra: 'especie_estatus' in otra, otraId: otra.especie_id, otraTexto: otra.especie_otra }; })()""")
    ok(not esp['estatusCat'] and not esp['estatusOtra'] and esp['catId'] and esp['otraId'] is None and esp['otraTexto'],
       '«Otra especie» se reconoce por especie_id vacío y especie_otra escrita, sin estatus de especie aparte: %s' % esp)
    pg.click('button[data-campo=especie]'); pg.wait_for_timeout(400)
    ok(pg.is_hidden('#dlg-resumen') and pg.evaluate("document.activeElement.id")=='campo-especie','Editar cierra la ficha y lleva al campo')

    pg.click('#form-plantacion button[type=submit]'); pg.wait_for_timeout(900)
    pg.click('#btn-resumen-guardar'); pg.wait_for_timeout(700)
    ok(pg.is_hidden('#dlg-resumen') and pg.is_visible('#franja-guardado') and pg.locator('#dlg-guardado').count()==0 and pg.locator('#franja-jornada #franja-guardado').count()==1,'al guardar se cierra la ficha y aparece «Guardado» dentro del panel de la jornada, sin modal')
    ok('Guardado: Fresno' in pg.inner_text('#franja-guardado') and 'Cuauhtémoc' in pg.inner_text('#franja-guardado'),'la franja dice qué se guardó y dónde: '+pg.inner_text('#franja-guardado').replace('\n',' '))
    ok(pg.evaluate("SRP.formulario.estado.ultimoGuardado")==id1 and pg.evaluate("(async () => !!(await SRP.almacen.uno('plantaciones', '%s')))()" % id1),'se guardó con el identificador que fijó la ficha, y no se enseña')
    ok('enviando' in pg.inner_text('#franja-guardado-envio') and pg.text_content('#conexion').strip()=='Enviando 1…' and pg.get_attribute('#conexion','data-estado')=='enviando',
       'con señal el registro sale en seguida: la franja y la pastilla dicen «Enviando…»: '+pg.text_content('#conexion').strip())
    pg.wait_for_timeout(1600)
    ok('enviado hoy a las' in pg.inner_text('#franja-guardado-envio') and pg.get_attribute('#franja-guardado','data-envio')=='recibido',
       'y luego que el servidor confirmó la recepción, con la hora: '+pg.inner_text('#franja-guardado-envio'))
    ok(re.search(r'^[A-Z]{3}-\d{3}-\d{5}$', pg.inner_text('#franja-guardado-folio')) is not None,'con su folio: '+pg.inner_text('#franja-guardado-folio'))
    ok(pg.text_content('#conexion').strip()=='Con conexión · Al día (simulado)' and pg.get_attribute('#conexion','data-estado')=='con','la pastilla queda «Al día» y dice que el servidor es simulado')
    ok(pg.evaluate("document.activeElement.id")=='btn-ubicacion' and pg.is_visible('#btn-guardado-corregir') and pg.is_visible('#btn-guardado-ver'),'el formulario queda listo con el foco en ubicación, y la franja ofrece «Corregir» y «Ver»')
    ok(pg.locator('#especies-recientes .chip').count()==1 and 'Fresno' in pg.inner_text('#especies-recientes'),'la especie recién usada aparece como atajo encima del buscador')
    ctx.set_geolocation({'latitude':19.432,'longitude':-99.133,'accuracy':0})
    # Nada del árbol anterior sobrevive: un dato heredado se guarda sin que nadie lo note,
    # y la coordenada del árbol de antes se ve bien estando mal.
    restos=pg.evaluate("""() => ({
      especie: document.getElementById('campo-especie').value,
      otra: document.getElementById('caja-otra-especie').hidden ? '' : 'visible',
      programa: SRP.formulario.programaDeJornada(),
      fecha: document.getElementById('campo-fecha').value,
      lat_mano: document.getElementById('coord-lat').value,
      lng_mano: document.getElementById('coord-lng').value,
      coordenadas: document.getElementById('dato-coordenadas').textContent,
      alcaldia: document.getElementById('dato-alcaldia').textContent,
      colonia: document.getElementById('dato-colonia').textContent,
      foto: document.getElementById('ficha-foto').hidden ? '' : 'visible',
      errores: document.getElementById('resumen-errores').hidden ? '' : 'visible',
      marcadores: document.querySelectorAll('.leaflet-marker-icon:not(.punto-plantado)').length,
      punto: SRP.mapa.lat, territorio: SRP.formulario.estado.territorio,
      identificador: SRP.formulario.estado.idPrevisto
    })""")
    heredados={k: restos.pop(k) for k in ('programa','fecha')}
    sucios=[k for k,v in restos.items() if v not in ('', 0, None, '—')]
    ok(sucios==[] and heredados=={'programa':'p-refor','fecha':HOY},'el registro nuevo arranca en blanco salvo lo que hereda de la jornada (programa y fecha); con resto en: %s %s' % (sucios, heredados))

    # Validación
    pg.evaluate("document.getElementById('campo-fecha').value=''"); pg.click('#form-plantacion button[type=submit]'); pg.wait_for_timeout(300)
    ok(pg.locator('#resumen-errores li').count()==3 and 'fecha de plantación' in pg.inner_text('#resumen-errores').lower() and pg.is_visible('#caja-fecha-arbol'),'valida ubicación, especie y fecha de plantación (sin fecha, el campo se enseña aunque la jornada sea de hoy); el programa lo pone la jornada')
    pg.evaluate("document.getElementById('campo-fecha').value=SRP.activa.jornada.fecha")

    # Se capturan más árboles para poder probar listados y filtros
    ids=[id1]
    ids.append(registrar(pg,'ahuehu','ESP-0070'))                              # hoy
    ids.append(registrar(pg,'aile','ESP-0002',fecha='2026-08-10'))             # mes pasado
    ids.append(registrar(pg,'quiebra','ESP-0062',programa='p-centro',fecha='2026-07-05'))
    ok(len(set(ids))==4,'cada árbol recibe su propio identificador')
    # FOLIO: estructura sin emisión
    f=pg.evaluate("""() => ({
      v1: SRP.folio.valido('TLP-318-00001'), v2: SRP.folio.valido('TLP-318-1'), v3: SRP.folio.valido('tlp-318-00001'),
      v4: SRP.folio.valido('SRP-TLP-318-2026-00001'),
      a1: SRP.folio.armar('TLP-318', 7), a2: SRP.folio.armar(null, 12),
      texto: SRP.folio.texto({ folio: null }), largo: SRP.folio.armar('CUH-021', 99999).length,
      tope: (() => { try { SRP.folio.armar('CUH-021', 100000); return 'aceptado'; } catch (e) { return 'rechazado'; } })(),
      cero: (() => { try { SRP.folio.armar('CUH-021', 0); return 'aceptado'; } catch (e) { return 'rechazado'; } })() })""")
    ok(f['v1'] and not f['v2'] and not f['v3'],'el patrón del folio acepta la forma adoptada y rechaza las demás')
    ok(f['a1']=='TLP-318-00007' and f['a2']=='EXT-000-00012' and f['largo']==13,'armar rellena el consecutivo y usa EXT-000 fuera de la malla, en 13 caracteres: '+f['a1'])
    ok(not f['v4'],'un folio de 22 caracteres no es válido')
    ok(f['tope']=='rechazado' and f['cero']=='rechazado','un consecutivo fuera de 1–99 999 se rechaza en vez de recortarse o reiniciarse (R6)')
    ok(f['texto']=='PROVISIONAL','sin folio, la pantalla dice PROVISIONAL')
    guardado=pg.evaluate("id => SRP.almacen.uno('plantaciones', id)", ids[0])
    nace=pg.evaluate("(() => { const r = SRP.formulario.registroPrevisto(); return SRP.folio.CAMPOS.every(k => k in r && r[k] === null); })()")
    ok(nace and pg.evaluate("SRP.folio.CAMPOS")==['folio'],'el registro nace con el folio en nulo; lo que congela el servidor al asignarlo (R8) no se guarda en el teléfono')
    # Servidor simulado con datos de prueba: al guardar con conexión recibe folio, una vez, y se congela lo de R8
    ok(re.fullmatch(r'[A-Z]{3}-\d{3}-\d{5}', guardado['folio'] or '') is not None and guardado['folio'][:7]==guardado['uga']
       and not any(k in guardado for k in ('folio_uga','folio_capa_version','folio_lat','folio_lng')),'con datos de prueba el servidor simulado asigna el folio con la celda del punto, sin copiar al teléfono lo que congela el servidor: %s' % guardado['folio'])
    seq=pg.evaluate("(async () => { const b = await SRP.almacen.todos('bitacora'); const s = SRP.folio.leerSecuencias(); const todos = await SRP.almacen.todos('plantaciones'); return { bitacora: b.some(x => x.accion === 'FOLIO_ASIGNADO'), unicos: new Set(todos.filter(t=>t.folio).map(t=>t.folio)).size === todos.filter(t=>t.folio).length, secuencia: Object.values(s).reduce((a,n)=>a+n,0) >= todos.filter(t=>t.folio).length }; })()")
    ok(seq=={'bitacora':True,'unicos':True,'secuencia':True},'la asignación deja constancia, no repite folios y sale de la secuencia, no de contar registros (R5–R6): %s' % seq)
    ok(pg.evaluate("SRP.folio.textoLargo({folio:'TLP-318-00001'})")=='TLP-318-00001','el folio se escribe solo, sin «(simulado)»: la banda de datos ficticios ya lo dice')
    ok(not any(k in guardado for k in ('es_ficticio','especie_estatus','lat_original','lng_original','foto_nombre','foto_bytes')),'el árbol guardado no lleva marca de prueba, estatus de especie, punto original, nombre ni peso de foto: %s' % sorted(guardado.keys()))

    # ---------- REGISTROS ----------
    pg.click('.pestana[data-vista=registros]'); pg.wait_for_timeout(600)
    # Al entrar se ven todos y los filtros abiertos; «Filtros» los pliega en teléfono
    ok(pg.is_visible('#panel-filtros') and pg.get_attribute('#btn-filtros','aria-expanded')=='true' and pg.is_hidden('#filtros-cuenta')
       and pg.inner_text('#filtros-activos').strip()=='' and pg.get_attribute('.chip[data-atajo=todos]','aria-pressed')=='true'
       and 'Total: 4 ' in pg.inner_text('#registros-total'),'al entrar se ven todos los registros, sin filtro, y el panel de filtros abierto: '+pg.inner_text('#registros-total'))
    pg.click('#btn-filtros'); pg.wait_for_timeout(150)
    ok(pg.is_hidden('#panel-filtros') and pg.get_attribute('#btn-filtros','aria-expanded')=='false','«Filtros» pliega el panel en teléfono')
    pg.click('#btn-filtros'); pg.wait_for_timeout(150)
    tarj=pg.evaluate('''() => { const li=document.querySelector('#lista-registros .registro'); const t=li.querySelector('.btn-tuerca').getBoundingClientRect(); const r=li.getBoundingClientRect();
      return { arriba: t.top - r.top < 20, derecha: r.right - t.right < 20, alto: Math.round(r.height), mini: !!li.querySelector('.registro-miniatura'),
               provisional: document.getElementById('lista-registros').textContent.includes('PROVISIONAL') }; }''')
    ok(tarj['arriba'] and tarj['derecha'] and tarj['alto']<150 and tarj['mini'] and not tarj['provisional'],
       'cada registro es una tarjeta con miniatura y la tuerca arriba a la derecha, sin «PROVISIONAL» repetido: %s' % tarj)
    pg.click('#lista-registros .registro >> nth=0 >> .registro-especie'); pg.wait_for_timeout(500)
    det=pg.evaluate('''() => ({ abierto: document.getElementById('dlg-detalle').open,
      primero: document.querySelector('#dlg-detalle-cuerpo .revision-lista dt').textContent,
      sistema: !!document.querySelector('#dlg-detalle-cuerpo .revision-sistema'), folio: !!document.querySelector('#dlg-detalle-cuerpo .revision-lista .folio-provisional'),
      pie: !document.getElementById('detalle-pie').hidden && !!document.querySelector('#detalle-pie #btn-detalle-editar') })''')
    ok(det=={'abierto':True,'primero':'Especie','sistema':False,'folio':False,'pie':True},'tocar la tarjeta abre el detalle, que empieza por la especie, sin folio ni «Datos del sistema», y deja Editar al pie: %s' % det)
    pg.click('#btn-detalle-cerrar'); pg.wait_for_timeout(200)
    pg.click('.chip[data-atajo=hoy]'); pg.wait_for_timeout(300)
    ok(pg.is_hidden('#filtros-activos') and pg.inner_text('#filtros-cuenta')=='1','con el panel abierto no se repite la ficha «Hoy»; «Filtros» sí cuenta 1')
    pg.click('#btn-filtros'); pg.wait_for_timeout(150)
    ok(('Hoy, '+HOY_TXT) in pg.inner_text('#filtros-activos'),'con el panel plegado, «Hoy» aparece como ficha')
    pg.click('#filtros-activos button[data-quitar=periodo]'); pg.wait_for_timeout(300)
    ok('Total: 4 ' in pg.inner_text('#registros-total') and pg.inner_text('#filtros-activos').strip()=='' and pg.is_hidden('#filtros-cuenta'),
       'la × de la ficha quita el periodo y muestra todos: '+pg.inner_text('#registros-total'))
    abrir_filtros(pg)
    pg.click('.chip[data-atajo=hoy]'); pg.wait_for_timeout(300)
    hoy_txt=pg.text_content('#chip-hoy')
    ok(hoy_txt=='Hoy, '+HOY_CHIP,'el chip de hoy lleva la fecha con el mes en letras y el año en dos cifras (se lee con la coma oculta): '+hoy_txt)
    ok(pg.evaluate("getComputedStyle(document.querySelector('#chip-hoy .chip-sub')).display")=='block','y la fecha va en un segundo renglón para caber en un tercio del teléfono')
    ok(pg.locator('#filtro-atajos .chip[aria-pressed=true]').count()==1 and pg.locator('#filtro-atajos .chip[data-atajo=hoy][aria-pressed=true]').count()==1,'«Hoy» queda como único atajo marcado')
    ok('Total: 2 ' in pg.inner_text('#registros-total'),'sólo los de hoy: '+pg.inner_text('#registros-total'))
    # Acciones del renglón en el menú de la tuerca
    ok(pg.locator('#lista-registros .registro >> nth=0').locator('.btn-tuerca').count()==1 and pg.is_hidden('#lista-registros .menu-acciones >> nth=0'),'cada renglón lleva una tuerca y el menú arranca cerrado')
    pg.click('#lista-registros .btn-tuerca >> nth=0'); pg.wait_for_timeout(150)
    opc=pg.evaluate("""[...document.querySelectorAll('#lista-registros .menu-acciones:not([hidden]) .menu-opcion')].map(b=>b.dataset.accion+'/'+(b.querySelector('svg')?'icono':'-'))""")
    ok(opc==['ver/icono','editar/icono','sustituir/icono','eliminar/icono'],'al tocarla ofrece ver, editar, sustituir y eliminar con icono: %s' % opc)
    ok(pg.evaluate("document.activeElement.classList.contains('menu-opcion')"),'y el foco pasa a la primera opción')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    ok(pg.is_hidden('#lista-registros .menu-acciones >> nth=0'),'Escape cierra el menú de acciones')
    fila=pg.inner_text('#lista-registros .registro >> nth=0')
    ok('(' in fila and 'CENTRO IV' in fila,'cada renglón trae común (científico) y alcaldía, colonia: '+fila.replace(chr(10),' | ')[:90])
    # Espejo en el detalle: los campos guardados que la ficha no enseña
    accion(pg,'#lista-registros','ver'); pg.wait_for_timeout(500)
    campos=pg.evaluate("[...document.querySelectorAll('#dlg-detalle .espejo .espejo-ocultos .espejo-campo')].map(e=>e.textContent)")
    ok('colonia_cve' in campos and 'jornada_id' in campos and 'capa_version' in campos and 'uga' in campos and 'id' in campos and 'folio' in campos,
       'el detalle lleva su espejo con lo que no se ve: también el folio, la celda UGA, las capas y el identificador (%d campos)' % len(campos))
    # Todas las ventanas con cabecera fija: título, × y acción arriba
    cab=pg.evaluate("""() => ['dlg-detalle','dlg-cierre','dlg-catalogo','dlg-usuario','dlg-senal'].map(id => {
      const d=document.getElementById(id); const c=d.querySelector('.dialogo-cabecera');
      return id+':'+(!!c && getComputedStyle(c).position==='sticky' && !!c.querySelector('.dialogo-cerrar svg') && !d.querySelector('.acciones:not(.acciones-cabecera) .btn-secundario'));
    })""")
    ok(all(x.endswith('true') for x in cab),'las cinco ventanas llevan cabecera fija con × y sin Cancelar al pie: %s' % cab)
    ok(pg.is_visible('#btn-detalle-editar'),'el detalle ofrece Editar en la cabecera a quien puede editar')
    pg.click('#btn-detalle-cerrar'); pg.wait_for_timeout(200)
    col=pg.evaluate("getComputedStyle(document.querySelector('#lista-registros button[data-accion=eliminar]')).color")
    ok(col=='rgb(198, 40, 40)','la opción Eliminar va en rojo')
    pg.click('.chip[data-atajo=todos]'); pg.wait_for_timeout(300)
    ok('Total: 4 ' in pg.inner_text('#registros-total'),'«Todos» muestra los cuatro: '+pg.inner_text('#registros-total'))
    ok(pg.is_hidden('#registros-vacio'),'con registros no hay aviso de vacío')
    # Estado vacío con salida
    pg.click('.chip[data-atajo=periodo]'); pg.fill('#filtro-desde','2020-01-01'); pg.fill('#filtro-hasta','2020-01-31'); pg.click('#btn-filtrar'); pg.wait_for_timeout(300)
    ok(pg.is_visible('#registros-vacio') and pg.locator('#registros-vacio button[data-vacio=quitar]').count()==1 and pg.inner_text('#registros-total')=='',
       'un filtro sin resultados muestra el aviso con «Quitar filtros»: '+pg.inner_text('#registros-vacio').replace('\n',' '))
    pg.click('#registros-vacio button[data-vacio=quitar]'); pg.wait_for_timeout(300)
    ok('Total: 4 ' in pg.inner_text('#registros-total') and pg.is_hidden('#registros-vacio'),'«Quitar filtros» devuelve los cuatro')
    ok(pg.is_hidden('#caja-filtro-cabo'),'el cabo no tiene filtro por cabo')
    ok(pg.locator('#filtro-anio').count()==0 and pg.locator('#filtro-mes').count()==0,'no hay listas de año ni de mes: el mes y el año son periodos rápidos dentro de «Un periodo»')
    ok(pg.is_hidden('#filtro-desde'),'el rango viene plegado')
    pg.click('.chip[data-atajo=periodo]'); pg.wait_for_timeout(200)
    ok(pg.is_visible('#filtro-desde') and pg.get_attribute('.chip[data-atajo=periodo]','aria-expanded')=='true','«Un periodo» abre Desde/Hasta')
    ok(pg.is_visible('#filtro-mas-filtros') and pg.locator('#filtro-especie').count()==1,'y el acordeón «Más filtros» sigue con especie, programa y alcaldía')
    ok(pg.evaluate("document.activeElement.id")!='filtro-desde','y no mueve el foco a Desde')
    pg.fill('#filtro-desde','2026-07-01'); pg.wait_for_timeout(200)
    ok(pg.evaluate("document.activeElement.id")!='filtro-hasta','al elegir Desde, el foco no pasa a Hasta')
    pg.fill('#filtro-hasta','2026-07-31'); pg.wait_for_timeout(300)
    ok(pg.evaluate("SRP.registros.filtro.desde")=='','y al elegir Hasta no se aplica solo')
    ok(pg.locator('#filtro-atajos .chip[aria-pressed=true]').count()==1 and pg.get_attribute('.chip[data-atajo=periodo]','aria-pressed')=='true',
       'con «Un periodo» abierto sólo él queda marcado; no parecen elegidos dos atajos')
    pg.click('#btn-filtrar'); pg.wait_for_timeout(300)
    ok('Total: 1 ' in pg.inner_text('#registros-total') and pg.get_attribute('.chip[data-atajo=periodo]','aria-pressed')=='true','el rango entra con «Aplicar»: '+pg.inner_text('#registros-total'))
    pg.fill('#filtro-desde','2026-09-30'); pg.fill('#filtro-hasta','2026-09-01'); pg.click('#btn-filtrar'); pg.wait_for_timeout(300)
    ok('posterior' in pg.inner_text('#aviso'),'un rango invertido se rechaza')
    pg.fill('#filtro-desde','2026-08-01'); pg.fill('#filtro-hasta','2026-08-31'); pg.click('#btn-filtrar'); pg.wait_for_timeout(300)
    ok('Total: 1 ' in pg.inner_text('#registros-total'),'el rango de agosto trae uno')
    ok(pg.evaluate("SRP.util.textoPeriodo(SRP.registros.filtro)")=='Agosto de 2026','un mes completo se nombra por su mes en la ficha')
    ok(pg.get_attribute('.chip[data-atajo=periodo]','aria-pressed')=='true','y «Un periodo» queda marcado mientras haya rango')
    # El mes y el año, dentro de «Un periodo»: llenan Desde y Hasta y aplican
    ok([c for c in pg.eval_on_selector_all('#filtro-periodo .chip','b=>b.map(x=>x.dataset.rapido)')]==['mes','mes-pasado','anio'],'dentro de «Un periodo» están Este mes, Mes pasado y Este año')
    pg.click('#filtro-periodo [data-rapido=anio]'); pg.wait_for_timeout(300)
    hoy_a=pg.evaluate("SRP.util.fechaHoy().slice(0, 4)")
    # Los del año en curso: cuatro casi todo el año; en enero, el de agosto ya es del año anterior
    n_a=pg.evaluate("SRP.registros.visibles.filter(r => r.fecha_plantacion.startsWith(SRP.util.fechaHoy().slice(0, 4))).length")
    ok(n_a>=1 and ('Total: %d ' % n_a) in pg.inner_text('#registros-total') and pg.input_value('#filtro-desde')==hoy_a+'-01-01' and pg.input_value('#filtro-hasta')==hoy_a+'-12-31'
       and pg.get_attribute('#filtro-periodo [data-rapido=anio]','aria-pressed')=='true' and pg.locator('#filtro-atajos .chip[aria-pressed=true]').count()==1,
       '«Este año» llena Desde y Hasta con el año en curso y deja los de ese año: '+pg.inner_text('#registros-total'))
    pg.click('#filtro-periodo [data-rapido=mes]'); pg.wait_for_timeout(300)
    ok(pg.evaluate("SRP.registros.filtrados.every(r => r.fecha_plantacion.startsWith(SRP.util.fechaHoy().slice(0, 7)))") and pg.get_attribute('#filtro-periodo [data-rapido=mes]','aria-pressed')=='true'
       and pg.get_attribute('#filtro-periodo [data-rapido=anio]','aria-pressed')=='false','«Este mes» deja sólo los del mes en curso, y sólo él queda marcado')
    pg.click('#filtro-periodo [data-rapido=mes-pasado]'); pg.wait_for_timeout(300)
    import datetime as _dt, calendar as _cal
    _h=_dt.date.fromisoformat(pg.evaluate("SRP.util.fechaHoy()")); _a, _m = (_h.year, _h.month-1) if _h.month > 1 else (_h.year-1, 12)
    mp_esperado=['%d-%02d-01' % (_a, _m), '%d-%02d-%02d' % (_a, _m, _cal.monthrange(_a, _m)[1])]
    mp=[pg.input_value('#filtro-desde'), pg.input_value('#filtro-hasta'), pg.evaluate("SRP.util.textoPeriodo(SRP.registros.filtro)"), pg.evaluate("SRP.util.nombreMes('%d-%02d')" % (_a, _m))]
    ok(mp[:2]==mp_esperado and mp[2]==mp[3],'«Mes pasado» llena el mes anterior completo y la ficha lo nombra: %s' % mp)
    # Reiniciar vuelve al estado de entrada: Hoy, sin rango
    pg.click('#btn-reiniciar-filtros'); pg.wait_for_timeout(300)
    ok(pg.locator('#filtro-atajos .chip[data-atajo=todos][aria-pressed=true]').count()==1 and pg.input_value('#filtro-desde')=='',
       '«Quitar filtros» vuelve a Todos y limpia el rango')
    ok('Total: 4 ' in pg.inner_text('#registros-total'),'y lista todos: '+pg.inner_text('#registros-total'))
    ok(pg.is_hidden('#filtro-desde'),'y Reiniciar pliega Desde/Hasta')
    ok([c for c in pg.eval_on_selector_all('#filtro-atajos .chip','b=>b.map(x=>x.dataset.atajo)')]==['todos','hoy','dia','periodo'],'los atajos son Todos, Hoy, Un día y Un periodo, en ese orden, como en Jornadas')
    # «Un día»: una sola fecha, sin repetirla en Desde y Hasta
    abrir_filtros(pg)
    pg.click('#filtro-atajos [data-atajo=dia]'); pg.wait_for_timeout(300)
    ok(pg.is_visible('#filtro-un-dia') and pg.is_hidden('#filtro-periodo') and pg.get_attribute('#filtro-atajos [data-atajo=dia]','aria-pressed')=='true',
       '«Un día» muestra una sola fecha y esconde el rango')
    pg.fill('#filtro-dia','2026-08-10'); pg.dispatch_event('#filtro-dia','change'); pg.wait_for_timeout(400)
    ok(pg.inner_text('#registros-total').startswith('Total: 1 registro') and 'ago' in pg.inner_text('#lista-registros').lower() or '10-AGO-2026' in pg.inner_text('#lista-registros'),
       'al elegir la fecha se filtra en el acto, sin «Aplicar»: '+pg.inner_text('#registros-total'))
    pg.click('#btn-filtros'); pg.wait_for_timeout(200)
    ok('10-AGO-2026' in pg.inner_text('#filtros-activos'),'y la ficha del filtro dice la fecha elegida')
    abrir_filtros(pg)
    pg.click('#filtro-atajos [data-atajo=todos]'); pg.wait_for_timeout(300)
    ok(pg.is_hidden('#filtro-un-dia') and pg.input_value('#filtro-dia')=='','«Todos» cierra «Un día» y lo limpia')
    pg.mouse.move(1,1); pg.wait_for_timeout(300)   # el fondo del atajo tiene transición de .15 s
    est=pg.evaluate('''() => {
      const g = e => getComputedStyle(e);
      const act = document.querySelector('#filtro-atajos .chip[aria-pressed=true]');
      const chips = [...document.querySelectorAll('#filtro-atajos .chip')].map(c => Math.round(c.getBoundingClientRect().top));
      const sel = document.getElementById('filtro-especie'), fec = document.getElementById('filtro-desde');
      return {
        suave: g(act).backgroundColor === 'rgb(27, 95, 170)' && g(act).color === 'rgb(255, 255, 255)',
        renglon: chips.length === 4 && new Set(chips).size === 1,   // D359: cada uno de su ancho, todos en un renglón
        lista: g(sel).appearance === 'none' && g(sel).backgroundImage.includes('svg'),
        fecha: g(fec).backgroundImage.includes('svg'),
        reiniciar: !!document.querySelector('.grupo-cab #btn-reiniciar-filtros'),
        aplicar: document.getElementById('btn-filtrar').classList.contains('btn-primario')
      };
    }''')
    ok(all(est.values()),'estilo de filtros: atajo activo relleno con el acento, atajos en un renglón, lista y fecha con su cuadrito, «Reiniciar» en el encabezado y «Aplicar» como acción principal: '+str(est))
    pg.click('.chip[data-atajo=periodo]'); pg.wait_for_timeout(200)
    pg.fill('#filtro-desde','2026-08-01'); pg.fill('#filtro-hasta','2026-08-31'); pg.click('#btn-filtrar'); pg.wait_for_timeout(300)
    pg.click('.chip[data-atajo=todos]'); pg.wait_for_timeout(300)
    ok(pg.input_value('#filtro-desde')=='','y un atajo limpia el rango')

    # ---------- EL REPORTE SE GENERA EN LA FICHA DE LA JORNADA ----------
    ok(pg.locator('.pestana[data-vista=reportes]').count()==0 and pg.locator('#vista-reportes').count()==0 and pg.evaluate("(() => { SRP.app.mostrarVista('reportes'); return SRP.app.vista; })()")=='jornadas',
       'no hay pestaña ni pantalla de Reportes; pedirla lleva a Jornadas')
    pg.evaluate("async () => { for (const j of await SRP.activa.abiertas()) await SRP.activa.cambiarEstatus(j, 'cerrada'); SRP.activa.jornada = null; }"); pg.wait_for_timeout(300)
    pg.evaluate("SRP.app.mostrarVista('registros')"); pg.wait_for_timeout(300)
    ok(pg.locator('#vista-registros #btn-pdf').count()==0 and pg.locator('#vista-registros #aviso-envio').count()==0,'Registros no lleva el reporte ni el bloque del dispositivo')
    ok(pg.locator('#lista-registros .registro-jornada').count()==pg.locator('#lista-registros .registro').count() and any('Jornada de prueba' in t for t in pg.eval_on_selector_all('#lista-registros .registro-jornada','l=>l.map(x=>x.textContent)')),'cada tarjeta de Registros dice a qué jornada pertenece el árbol')
    pg.click('.pestana[data-vista=jornadas]'); pg.wait_for_timeout(800)
    pg.evaluate("SRP.jornadas.aplicarAtajo('todas')"); pg.wait_for_timeout(600)
    n_sin=pg.evaluate("SRP.jornadas.lista.filter(j => j.estatus === 'cerrada' && j.registros.length && !j.dato.reporte_en).length")
    ok(n_sin>=1 and pg.locator('#jornada-reporte').count()==0 and not any('reporte' in t.lower() for t in pg.eval_on_selector_all('#jornada-revision option','l=>l.map(o=>o.textContent)')),
       'el reporte es opcional: «Pendientes» no lo pide y las %d cerradas sin reporte no quedan como pendientes' % n_sin)
    ok(not any('Sin reporte' in t for t in pg.eval_on_selector_all('#lista-jornadas .insignia-reporte','l=>l.map(x=>x.textContent)')),'ninguna tarjeta dice «Sin reporte todavía»')
    ok(pg.evaluate("(() => { SRP.app.mostrarVista('galeria'); return SRP.app.vista; })()")=='galeria','el cabo abre sus fotografías')
    pg.evaluate("SRP.app.mostrarVista('jornadas')"); pg.wait_for_timeout(500)
    # Cualquier día, no sólo hoy: la jornada de ese día genera su reporte desde su ficha
    j10=pg.evaluate("(() => { const j = SRP.jornadas._todas.find(x => x.fecha === '2026-08-10' && x.estatus === 'cerrada'); return j ? j.clave : null; })()")
    pg.evaluate("c => SRP.jornadas.abrir(c)", j10); pg.wait_for_timeout(900)
    pg.evaluate("SRP.jornadas.irAlReporte()"); pg.wait_for_timeout(500)
    ok(pg.is_visible('#vista-jornadas') and '10-AGO-2026' in pg.evaluate("SRP.reportes.contexto.jornada.nombre + ' · ' + SRP.util.formatearFecha(SRP.reportes.contexto.fecha) + (SRP.reportes.contexto.jornada.total > 1 ? ' · Jornada ' + SRP.reportes.contexto.jornada.n + ' de ' + SRP.reportes.contexto.jornada.total : '')"),'desde la ficha de la jornada se abre el cierre de su reporte, sin salir de Jornadas: '+pg.evaluate("SRP.reportes.contexto.jornada.nombre + ' · ' + SRP.util.formatearFecha(SRP.reportes.contexto.fecha) + (SRP.reportes.contexto.jornada.total > 1 ? ' · Jornada ' + SRP.reportes.contexto.jornada.n + ' de ' + SRP.reportes.contexto.jornada.total : '')"))
    pg.click('#btn-cierre-cerrar'); pg.wait_for_timeout(200)
    pg.evaluate("SRP.jornadas.cerrar()"); pg.wait_for_timeout(500)
    pg.evaluate("document.getElementById('jornada-mas-filtros').open = false")

    reporte_de(pg)
    ok(pg.is_visible('#dlg-cierre'),'«Generar reporte» abre el cierre del reporte antes de generar')
    espejoC=pg.evaluate("[...document.querySelectorAll('#espejo-cierre-cuerpo .espejo-campo')].map(e=>e.textContent)")
    ok('encargado_id' in espejoC and [c for c in espejoC if c!='encargado_id']==['id','nombre','ubicacion','fecha','comentarios','programa_id','cabo_id','estatus','organizacion_id','lat','lng','punto_origen','gps_precision_m','alcaldia_cve','alcaldia','colonia_cve','colonia','fecha_inicio','fecha_cierre','editado_por_id','fecha_ultima_edicion','arboles_previstos','puntos_revisados','reporte_en','relevo_id','relevos','cabos_apoyo','solicitante_id','solicitante_otro','solicitud_descripcion','carga_id','vehiculo_id','vehiculo_placa','vehiculo_modelo','vehiculo_tipo'],
       'el cierre lleva su espejo con los treinta y seis campos de la jornada que no se ven (al cabo tampoco el encargado), con la institución que ejecuta, el relevo, los cabos de apoyo, los datos de la solicitud y la clave de carga masiva, que no se capturan aquí, con el vehículo y sus tres datos copiados del catálogo: '+', '.join(espejoC))
    pg.fill('#cie-chofer','Mengano'); pg.wait_for_timeout(200)
    ok(pg.evaluate("SRP.reportes.cierrePrevisto().chofer")=='Mengano','y lo que se escribe entra al mismo objeto que se guarda')
    ok(pg.is_hidden('#caja-cie-encargado'), 'a un cabo no se le pregunta ni se le muestra el encargado: es él')
    ok(pg.evaluate("SRP.reportes.encargadoElegido() === SRP.sesion.usuario.id"), 'y queda él como encargado del reporte')
    ok('Parque Hundido' in pg.evaluate("SRP.reportes.contexto.jornada.nombre + ' · ' + SRP.util.formatearFecha(SRP.reportes.contexto.fecha) + (SRP.reportes.contexto.jornada.total > 1 ? ' · Jornada ' + SRP.reportes.contexto.jornada.n + ' de ' + SRP.reportes.contexto.jornada.total : '')") and pg.locator('#cie-sitio').count()==0,'el cierre es de la jornada y no pregunta el sitio: lo da el nombre de la jornada: '+pg.evaluate("SRP.reportes.contexto.jornada.nombre + ' · ' + SRP.util.formatearFecha(SRP.reportes.contexto.fecha) + (SRP.reportes.contexto.jornada.total > 1 ? ' · Jornada ' + SRP.reportes.contexto.jornada.n + ' de ' + SRP.reportes.contexto.jornada.total : '')"))
    pg.fill('#cie-chofer','Fulano de Tal')
    pg.fill('#cie-hora','14:30')
    # El vehículo sale sólo del catálogo
    pg.select_option('#cie-vehiculo','v-PRU005'); pg.wait_for_timeout(100)
    ok(pg.inner_text('#btn-cierre-generar').strip()=='Ver vista previa' and pg.evaluate("!!document.getElementById('btn-cierre-generar').closest('.dialogo-pie')"),
       'el cierre lleva «Ver vista previa» al pie')
    pg.click('#btn-cierre-generar'); pg.wait_for_timeout(500)
    prev=pg.inner_text('#previa-hoja')
    ok(pg.is_visible('#dlg-previa') and 'REPORTE DE LA JORNADA DE PLANTACIÓN' in prev.upper() and 'Nombre del cabo:' in prev and 'Nombre de la jornada: Parque Hundido' in prev
       and 'Comentarios al iniciar: Jornada de prueba con la comunidad' in prev and 'Chófer: Fulano de Tal' in prev and 'Hora de finalización: 14:30 h' in prev
       and 'TOTALES POR ESPECIE' in prev.upper() and 'Folio' not in prev and 'PROVISIONAL' not in prev,
       'antes del PDF se ve la vista previa con el cabo, los datos de la jornada, el personal, los totales, y sin folios: '+prev[:300].replace('\n',' | '))
    ok('Personal de apoyo' not in prev and 'DATOS DEL VEHÍCULO' in prev.upper(),'y como el PDF, un dato vacío no aparece')
    pg.click('#btn-previa-corregir'); pg.wait_for_timeout(400)
    ok(pg.is_visible('#dlg-cierre') and pg.input_value('#cie-chofer')=='Fulano de Tal','«Corregir datos» vuelve al formulario con lo escrito')
    # Sin campos de vehículo a mano: modelo, placa y tipo salen del catálogo
    ok(pg.locator('#cie-vehiculo_modelo, #cie-vehiculo_placa, #cie-vehiculo_tipo, #cie-vehiculo-otro').count()==0 and pg.locator('#cie-vehiculo option[value="__otro__"]').count()==0,
       'el cierre no trae «Otro vehículo» ni modelo, placa y tipo a mano')
    ok(pg.evaluate("getComputedStyle(document.getElementById('cie-personal')).backgroundColor")=='rgb(255, 255, 255)','los campos del cierre son cajas blancas con contorno, como los demás formularios: vacías no parecen desactivadas')
    pg.fill('#cie-hora',''); pg.click('#btn-hora-ahora'); pg.wait_for_timeout(100)
    ok(re.fullmatch(r'\d\d:\d\d', pg.input_value('#cie-hora')) is not None,'«Ahora» pone la hora actual en la hora de finalización: '+pg.input_value('#cie-hora'))
    pg.fill('#cie-hora','14:30')
    pg.fill('#cie-personal','Ana Uno\nBeto Dos'); pg.fill('#cie-apoyo','Carla Tres')
    pg.click('#btn-cierre-generar'); pg.wait_for_timeout(500)
    pers=pg.evaluate('''() => { const s=[...document.querySelectorAll('#previa-hoja .previa-apartado')].find(x=>x.querySelector('h3').textContent.endsWith('Personal'));
      return { etiquetas: [...s.querySelectorAll('.previa-dato > b')].map(x=>x.textContent), listas: [...s.querySelectorAll('.previa-lista')].map(u=>u.children.length),
               negritas: getComputedStyle(s.querySelector('.previa-dato > b')).fontWeight }; }''')
    ok(pers['etiquetas']==['Personal participante:','Personal de apoyo:','Chófer:'] and pers['listas']==[2] and int(pers['negritas'])>=700,
       'el personal va en su sección: participantes, apoyo y chófer, cada etiqueta en negritas y una persona por renglón: %s' % pers)
    ok(pg.evaluate("[...document.querySelectorAll('#previa-hoja tfoot td')].pop().classList.contains('cifra')"),'el Total se alinea a la derecha como las cifras')
    with pg.expect_download() as d: pg.click('#btn-previa-generar')
    d.value.save_as(sal('reporte_prueba.pdf'))
    peso=os.path.getsize(sal('reporte_prueba.pdf'))
    ok(peso>20000,'el reporte PDF se genera: '+d.value.suggested_filename)
    ok(peso<250000,'y pesa poco para compartirlo por mensajería: %d KB' % (peso//1024))
    ok(re.fullmatch(r'Reporte_[A-Za-z0-9_]+_'+HOY+r'\.pdf', d.value.suggested_filename) is not None and '_Ejemplo_' in d.value.suggested_filename,
       'el archivo se llama «Reporte», el nombre de quien responde y la fecha del reporte, sin acentos ni espacios: '+d.value.suggested_filename)

    # ---------- JORNADAS ----------
    # Una jornada de prueba de hace 3 días: 5 puntos, dos de la misma especie casi encimados y uno lejos
    J=pg.evaluate("""async () => { const u = SRP.sesion.usuario; const dia = new Date(Date.now()-3*86400000); const f = dia.getFullYear()+'-'+String(dia.getMonth()+1).padStart(2,'0')+'-'+String(dia.getDate()).padStart(2,'0');
      const pts = [[19.4326,-99.1332,'ESP-0070'],[19.4327,-99.1331,'ESP-0002'],[19.4328,-99.1330,'ESP-0070'],[19.432802,-99.133001,'ESP-0070'],[19.4360,-99.1300,'ESP-0002']];
      const ids = [];
      const jid = SRP.util.generarId();
      const ahora = SRP.util.ahoraISO();
      await SRP.almacen.guardarConBitacora('jornadas', Object.assign({ id: jid, nombre: 'Jardín de prueba', fecha: f, comentarios: '', cabo_id: u.id, estatus: 'cerrada', fecha_inicio: new Date(dia.getTime()+9*3600000).toISOString(), fecha_cierre: ahora,
        encargado_id: u.id, editado_por_id: u.id, fecha_ultima_edicion: ahora, arboles_previstos: null, puntos_revisados: [] }, Object.fromEntries(SRP.reportes.CAMPOS.map(k => [k, '']))), null);
      for (let i=0;i<pts.length;i++) { const id = SRP.util.generarId(); ids.push(id);
        const r = { id, jornada_id: jid, estatus: 'activo', cabo_id: u.id, lat: pts[i][0], lng: pts[i][1], punto_origen: 'gps', gps_precision_m: i===4 ? 45 : 6,
          alcaldia: 'Cuauhtémoc', alcaldia_cve: '09015', colonia: null, colonia_cve: null, uga: 'CUH-021', capa_version: SRP.derivacion.derivar(19.4326, -99.1332).capa_version, especie_id: pts[i][2], especie_otra: '', programa_id: 'p-refor', fecha_plantacion: f, comentarios: '', foto_id: null, foto_base64: null,
          fecha_registro: new Date(dia.getTime()+ (9*60+i*15)*60000).toISOString(), fecha_ultima_edicion: null, editado_por_id: null, folio: null };
        await SRP.almacen.guardarConBitacora('plantaciones', r, SRP.bitacora.entrada('CREADO','plantacion',id)); }
      return { f, ids, jid }; }""")
    pg.evaluate("SRP.app.mostrarVista('registros')"); pg.wait_for_timeout(300)
    pg.click('#navegacion [data-vista=jornadas]'); pg.wait_for_timeout(700)
    ok(pg.is_visible('#vista-jornadas') and pg.get_attribute('#navegacion [data-vista=jornadas]','aria-current')=='page' and pg.locator('#navegacion .pestana:visible').count()==4,
       '«Jornadas» es una sección del menú y abre su vista')
    ok(pg.eval_on_selector_all('#navegacion .pestana','b=>b.filter(x=>!x.hidden).map(x=>x.dataset.vista)')==['registrar','jornadas','registros','supervision'],'el orden es Nuevo registro, Jornadas, Registros, y «Mi avance» al final')
    pg.click('#btn-cuenta'); pg.wait_for_timeout(150)
    ok(pg.locator('#btn-contraste svg').count()==1 and pg.locator('#btn-cerrar-sesion svg').count()==1 and pg.locator('#menu-cuenta .menu-opcion:visible').count()==pg.locator('#menu-cuenta .menu-opcion:visible svg').count(),
       'cada opción del menú de la cuenta lleva icono: sol en Modo sol y puerta en Cerrar sesión')
    pg.keyboard.press('Escape'); pg.evaluate("SRP.app.menuCuenta(false)"); pg.wait_for_timeout(150)
    ok(pg.evaluate("(() => { const b=document.querySelector('#navegacion [data-vista=jornadas]'); const r=b.getBoundingClientRect(); return r.top > 700 && r.bottom <= 844; })()"),'y en teléfono va en la barra de abajo')
    ok([c for c in pg.eval_on_selector_all('#jornada-atajos .chip','b=>b.map(x=>x.dataset.atajo)')]==['todas','hoy','dia','periodo'],'con los atajos Todas, Hoy, Un día y Un periodo')
    ok(pg.is_visible('#jornada-mas-filtros') and not pg.evaluate("document.getElementById('jornada-mas-filtros').open") and pg.locator('#jornada-mas-filtros select').count()==5 and 'Más filtros' in pg.inner_text('#jornada-mas-filtros summary'),'quién registró, tipo de jornada, programa, alcaldía e institución van plegados en «Más filtros»')
    tarj=pg.locator('#lista-jornadas .jornada')
    ok(tarj.count()>=2 and re.match(r'^\d+ jornadas · \d+ árboles$', pg.inner_text('#jornadas-total')) is not None,'cada jornada es una ficha y el total dice jornadas y árboles: '+pg.inner_text('#jornadas-total'))
    t=[x for x in pg.eval_on_selector_all('#lista-jornadas .jornada','l=>l.map(x=>x.textContent)') if 'Jardín de prueba' in x]
    ok(len(t)==1 and '5 árboles' in t[0] and 'por revisar' in t[0] and 'Cuauhtémoc' in t[0] and 'Cerrada' in t[0] and 'sin cantidad prevista' in t[0],'la ficha dice nombre, estado, dónde y cuántos árboles y puntos por revisar: '+(t[0].replace('\n',' ') if t else '—'))
    orden=pg.evaluate("(() => { const b=document.querySelector('#lista-jornadas .jornada button'); return [...b.querySelectorAll('.jornada-sitio, .jornada-dia, .jornada-avance, .jornada-estatus, .jornada-lugar')].map(e => e.className.split(' ')[0]); })()")
    ok(orden==['jornada-sitio','jornada-dia','jornada-avance','jornada-estatus','jornada-lugar'],'orden de la tarjeta: nombre, cuándo, cuánto, estado, dónde: %s' % orden)
    etq=pg.evaluate("(() => { const b = document.querySelector('#lista-jornadas .jornada button'); return [b.querySelector('.jornada-avance-cifra').textContent.trim(), b.querySelector('.jornada-avance-especies').textContent.trim(), b.querySelectorAll('.jornada-cifra').length, b.querySelectorAll('svg.jornada-barra rect').length]; })()")
    ok(re.match(r'^\d+ de \d+ árbol', etq[0]) and re.match(r'^\d+ especies?$', etq[1]) and etq[2]==0 and etq[3]==1,'la tarjeta resume registrados frente a previstos en una línea con su barra, y las especies al lado: %s' % etq)
    ok(pg.locator('#lista-jornadas .jornada-estatus svg').count()==pg.locator('#lista-jornadas .jornada-estatus').count() and pg.evaluate("(() => { const de = n => { const t=document.createElement('div'); t.innerHTML=SRP.ICONOS.svg(n, 14); return t.querySelector('svg').innerHTML; }; const c=document.querySelector('#lista-jornadas .jornada-estatus[data-estatus=cerrada] svg'); const a=document.querySelector('#lista-jornadas .jornada-estatus[data-estatus=abierta] svg'); return c.innerHTML===de('candado') && (!a || a.innerHTML===de('candadoAbierto')); })()"),'toda etiqueta de estado lleva candado: abierto en Abierta, cerrado en Cerrada')
    hoyf=pg.evaluate("(() => { const c=[...document.querySelectorAll('#lista-jornadas .jornada')].find(l => l.textContent.includes('Jardín de prueba')); const h=[...document.querySelectorAll('#lista-jornadas .jornada')].find(l => l.querySelector('.jornada-dia b') && l.querySelector('.jornada-dia b').textContent==='Hoy'); return [getComputedStyle(c.querySelector('.jornada-estatus')).backgroundColor, c.querySelector('.jornada-avance-cifra').textContent.trim(), h ? h.querySelector('.jornada-estatus').textContent.trim() : null, h ? getComputedStyle(h.querySelector('.jornada-estatus')).backgroundColor : null]; })()")
    ok(hoyf[0]=='rgb(90, 98, 105)' and hoyf[1].startswith('5 ') and (hoyf[2]=='Abierta' or hoyf[2].startswith('Cerrada')) and hoyf[3] in ('rgb(27, 95, 170)','rgb(90, 98, 105)'),'«Cerrada» en gris y «Abierta» en azul con candado, las cifras cuadran, y la jornada de hoy lleva su etiqueta de estado: %s' % hoyf)
    verde=pg.evaluate("(() => { const s=document.createElement('span'); s.className='jornada-estatus'; s.dataset.estatus='abierta'; document.getElementById('lista-jornadas').appendChild(s); const c=getComputedStyle(s).backgroundColor; s.remove(); return c; })()")
    ok(verde=='rgb(27, 95, 170)','«Abierta» va en azul relleno: en curso, todavía no aprobada')
    pg.click('#lista-jornadas .jornada:has-text("Jardín de prueba") button'); pg.wait_for_timeout(900)
    ok(pg.is_visible('#jornada-detalle') and pg.is_hidden('#jornadas-lista-caja') and pg.evaluate("document.activeElement.id")=='jornada-titulo','tocar la tarjeta abre la revisión de la jornada y el foco va al título')
    ok(pg.locator('#jornada-mapa .pin-num').count()==5 and pg.locator('#jornada-lista .punto-jornada').count()==5,'el mapa tiene 5 puntos numerados y la lista los mismos 5')
    nums=pg.eval_on_selector_all('#jornada-mapa .pin-num span','s=>s.map(x=>x.textContent)')
    ok(sorted(nums,key=int)==['1','2','3','4','5'] and pg.eval_on_selector_all('#jornada-lista .punto-num','s=>s.map(x=>x.textContent)')==['1','2','3','4','5'],'numerados en el orden en que se registraron')
    lista=pg.inner_text('#jornada-lista')
    ok('Posible duplicado del 4' in lista and 'Posible duplicado del 3' in lista,'los dos ahuehuetes encimados se avisan como posible duplicado, uno del otro')
    ok(pg.locator('#jornada-lista [data-accion=bien].btn-exito-linea svg').count()==3 and pg.locator('#jornada-lista [data-accion=eliminar].btn-peligro-linea svg').count()==2 and pg.locator('#jornada-lista [data-accion=ver] svg').count()==5,
       'cada acción del punto lleva icono y color por significado: palomita verde, bote rojo, ojo')
    ok('Lejos del resto' in lista and 'Precisión baja' in lista,'el punto lejano se avisa como lejos del resto y con precisión baja: '+lista.replace('\n',' | ')[:400])
    tonos=pg.eval_on_selector_all('#jornada-lista .punto-num','s=>s.map(x=>x.dataset.tono)')
    ok(tonos==['','','rev','rev','err'],'los números llevan el color del aviso: %s' % tonos)
    ok(pg.get_attribute('#jornada-conciliacion','data-tono')=='neutro' and 'no tiene cantidad prevista' in pg.inner_text('#jornada-resultado') and 'Quedan 3 puntos por revisar' in pg.inner_text('#jornada-resultado') and pg.locator('#jornada-plantados').count()==0,
       'sin meta la conciliación lo dice, no pide el conteo de la cuadrilla, y dice cuántos puntos quedan por revisar')
    # La meta se escribe al iniciar la jornada; aquí se fija en el dato para probar la comparación
    pg.evaluate("async () => { const j = await SRP.almacen.uno('jornadas', '%s'); j.arboles_previstos = 4; await SRP.almacen.guardarConBitacora('jornadas', j, SRP.bitacora.entrada('EDITADO','jornada',j.id,'Meta 4')); await SRP.jornadas.abrir('%s'); }" % (J['jid'], J['jid'])); pg.wait_for_timeout(600)
    ok(pg.get_attribute('#jornada-conciliacion','data-tono')=='err' and 'Sobra 1 registro' in pg.inner_text('#jornada-resultado') and pg.inner_text('#jornada-meta')=='4','con meta 4 y 5 registrados avisa que sobra 1: '+pg.inner_text('#jornada-resultado'))
    # Tocar un punto lo marca en mapa y lista
    pg.click('#jornada-lista .punto-jornada[data-id="%s"] .punto-datos' % J['ids'][1]); pg.wait_for_timeout(300)
    ok(pg.locator('#jornada-lista .punto-jornada.elegido').count()==1 and pg.locator('#jornada-mapa .pin-num.elegido').count()==1 and pg.inner_text('#jornada-mapa .pin-num.elegido')=='2','tocar el punto 2 en la lista lo marca en la lista y en el mapa')
    # Eliminar el duplicado desde la jornada
    pg.click('#jornada-lista .punto-jornada[data-id="%s"] [data-accion=eliminar]' % J['ids'][3]); pg.wait_for_timeout(700)
    ok(pg.is_hidden('#dlg-confirmar') and 'eliminado' in pg.inner_text('#aviso') and pg.locator('#aviso .aviso-accion').count()==1,
       'eliminar un registro no pide confirmar: se deshace, así que el aviso dice cuál se eliminó y ofrece «Deshacer»: '+pg.inner_text('#aviso'))
    ok(pg.is_visible('#jornada-detalle') and pg.locator('#jornada-lista .punto-jornada').count()==4 and pg.locator('#jornada-mapa .pin-num').count()==4,'eliminar el duplicado deja la jornada en 4 puntos y sigue en la misma pantalla')
    ok(pg.get_attribute('#jornada-conciliacion','data-tono')=='rev' and pg.inner_text('#jornada-resultado').startswith('Cuadra: 4 previstos y 4 registrados'),'y ahora cuadra: '+pg.inner_text('#jornada-resultado'))
    ok('Posible duplicado' not in pg.inner_text('#jornada-lista'),'ya no hay aviso de duplicado')
    # «Está bien» sobre el lejano
    pg.click('#jornada-lista .punto-jornada[data-id="%s"] [data-accion=bien]' % J['ids'][4]); pg.wait_for_timeout(500)
    ok(pg.get_attribute('#jornada-conciliacion','data-tono')=='ok' and 'por revisar' not in pg.inner_text('#jornada-resultado') and 'Revisado' in pg.inner_text('#jornada-lista'),'«Está bien» deja el punto como revisado y la jornada en verde')
    rv=pg.evaluate("(id => { const i = [...document.querySelectorAll('#jornada-lista .punto-jornada')].findIndex(li => li.dataset.id === id); const n = document.querySelectorAll('#jornada-lista .punto-num')[i]; const p = document.querySelectorAll('#jornada-mapa .pin-num span')[i]; return [n.dataset.tono, p.dataset.tono, getComputedStyle(p).backgroundColor, getComputedStyle(p).borderRadius]; })('%s')" % J['ids'][4])
    ok(rv==['ok','ok','rgb(30, 122, 70)','50%'],'el punto revisado queda en verde, en la lista y en el mapa, y sigue siendo círculo: %s' % rv)
    # Ver el detalle y editar desde la jornada regresa a la jornada
    pg.click('#jornada-lista .punto-jornada[data-id="%s"] [data-accion=ver]' % J['ids'][0]); pg.wait_for_timeout(400)
    ok(pg.is_visible('#dlg-detalle'),'«Ver» abre el detalle del registro')
    pg.click('#btn-detalle-editar'); pg.wait_for_timeout(500)
    ok(pg.is_visible('#vista-registrar') and pg.get_attribute('#navegacion [data-vista=jornadas]','aria-current')=='page','Editar desde la jornada abre el formulario con Jornadas marcada')
    pg.click('#btn-cancelar-edicion'); pg.wait_for_timeout(600)
    ok(pg.is_visible('#vista-jornadas') and pg.is_visible('#jornada-detalle') and pg.locator('#jornada-lista .punto-jornada').count()==4,'y al cancelar se vuelve a la misma jornada')
    # La calle la pone el envío simulado, que baja la capa ligera por partes: se pide el envío y se espera a que la tengan los cuatro
    pg.evaluate("SRP.envio.enviar({ silencioso: true })")
    esperar(pg, "(async () => { const ids = %s; return (await SRP.almacen.todos('plantaciones')).filter(r => ids.includes(r.id)).every(r => r.calle_estado); })()" % json.dumps([J['ids'][i] for i in (0, 1, 2, 4)]), 30000)
    # Reporte de la jornada y regreso a la lista
    pg.click('#btn-jornada-reporte'); pg.wait_for_timeout(700); con_hora(pg)
    ok(pg.is_visible('#vista-jornadas') and pg.is_visible('#dlg-cierre') and 'Jardín de prueba' in pg.evaluate("SRP.reportes.contexto.jornada.nombre + ' · ' + SRP.util.formatearFecha(SRP.reportes.contexto.fecha) + (SRP.reportes.contexto.jornada.total > 1 ? ' · Jornada ' + SRP.reportes.contexto.jornada.n + ' de ' + SRP.reportes.contexto.jornada.total : '')"),'«Generar reporte» abre el cierre de esa jornada sin salir de Jornadas')
    pg.click('#btn-cierre-generar'); pg.wait_for_timeout(500)
    cif=pg.eval_on_selector_all('#previa-hoja .previa-cifra','l=>l.map(x=>x.innerText.replace(/\\s+/g," "))')
    ok(cif[:3]==['4 árboles plantados','4 previstos en la jornada','100 % de lo previsto'] and 'Nombre de la jornada: Jardín de prueba' in pg.inner_text('#previa-hoja .previa-responsable'),
       'y el reporte lleva las cifras contra lo previsto y, en la franja del cabo, el nombre de la jornada: %s' % cif)
    # Croquis de la jornada: en la vista previa y en el PDF, con los mismos números que la tabla.
    # Espera a que aparezca: con mosaicos lentos el croquis tarda hasta ESPERA_MS (8 s) antes de ir sin imagen
    esperar(pg, "!!document.querySelector('#previa-croquis img')", 10000)
    cro=pg.evaluate("(() => { const i=document.querySelector('#previa-croquis img'); return i ? { src: i.src.slice(0,22), alt: i.alt, nota: document.querySelector('#previa-croquis .previa-nota').textContent } : null; })()")
    ok(cro and cro['src'].startswith('data:image/') and '4 puntos' in cro['alt'] and 'orden de la tabla' in cro['nota'],'la vista previa trae el croquis de la jornada con los puntos numerados: %s' % (cro and cro['nota'][:80]))
    ok(cro and ('sin conexión' in cro['nota'] or 'Esri' in cro['nota']),'y el pie dice si lleva imagen de satélite o si se generó sin conexión')
    hoja=pg.inner_text('#previa-hoja')
    ok('Territorio derivado' not in hoja and pg.evaluate("SRP.reportes.vistaPrevia.registros.every(r => /sia-2026-01-01/.test(r.capa_version) && !/prueba/.test(r.capa_version))"),
       'el reporte no imprime con qué capas se derivó el territorio; cada árbol lo guarda, con capas definitivas')
    cab=pg.evaluate("[...document.querySelector('#previa-hoja table').querySelectorAll('thead th')].map(x => x.textContent)")
    fil=pg.evaluate("[...document.querySelector('#previa-hoja table tbody tr').children].map(x => x.textContent)")
    ok(cab==['N.º','Especie','Calle','Precisión'] and re.fullmatch(r'.+ \(.+\)', fil[1]) is not None and fil[2] == 'Sin calle a menos de 40 m'
       and re.fullmatch(r'±\d+ m|En el mapa|A mano', fil[3]) is not None and not re.search(r'19\.\d{4}', hoja),
       'la tabla de ejemplares trae número, especie con su nombre científico entre paréntesis, la calle (ya enviados; en medio del Zócalo no hay) y precisión, sin coordenadas, folio ni prioridad por árbol: %s' % fil)
    enc=pg.evaluate("(() => { const e = SRP.croquis.encuadre([{lat:19.4326,lng:-99.1332},{lat:19.4336,lng:-99.1322}]); const p = SRP.croquis.aPixel(19.4326,-99.1332,e.z); return { z: e.z, dentro: p.x-e.origenX > 0 && p.x-e.origenX < 1000 && p.y-e.origenY > 0 && p.y-e.origenY < 620 }; })()")
    ok(enc['dentro'] and 15 <= enc['z'] <= 20,'el encuadre deja todos los puntos dentro del lienzo: %s' % enc)
    with pg.expect_download() as dj: pg.click('#btn-previa-generar')
    dj.value.save_as(sal('reporte_jornada.pdf'))
    pj=os.path.getsize(sal('reporte_jornada.pdf'))
    ok(20000 < pj < 400000,'el PDF con croquis se genera y pesa poco: %d KB' % (pj//1024))
    reporte_de(pg, 'Jardín de prueba'); pg.click('#btn-cierre-generar'); pg.wait_for_timeout(500)
    pg.click('#btn-previa-cerrar') if pg.locator('#btn-previa-cerrar').count() else pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.click('#btn-jornada-volver'); pg.wait_for_timeout(600)
    ok(pg.is_visible('#jornadas-lista-caja') and pg.is_hidden('#jornada-detalle'),'tras generar el reporte se sigue en la ficha; «volver» abre la lista')
    pg.click('#jornada-atajos [data-atajo=dia]'); pg.fill('#jornada-dia', J['f']); pg.dispatch_event('#jornada-dia','change'); pg.wait_for_timeout(400)
    ok(pg.locator('#lista-jornadas .jornada').count()==1 and '4 de 4 árboles · completa' in ' '.join(pg.inner_text('#lista-jornadas .jornada-avance-cifra').split()) and pg.locator('#lista-jornadas .jornada-marcas .insignia-jornada[data-tono=rev]:not(.insignia-reporte)').count()==0,'«Un día» deja sólo esa jornada, ya revisada: '+pg.inner_text('#lista-jornadas .jornada-avance-cifra'))
    pg.click('#jornada-atajos [data-atajo=todas]'); pg.wait_for_timeout(300)
    # ---------- VARIAS JORNADAS EN UN DÍA ----------
    # El mismo cabo, hace 5 días: tres jornadas declaradas con 3, 2 y 1 árboles
    M=pg.evaluate("""async () => { const u = SRP.sesion.usuario; const dia = new Date(Date.now()-5*86400000); const f = dia.getFullYear()+'-'+String(dia.getMonth()+1).padStart(2,'0')+'-'+String(dia.getDate()).padStart(2,'0');
      const sitios = [['Parque de los Pericos', [[19.3600,-99.1790],[19.3601,-99.1789],[19.3602,-99.1788]]], ['Parque Hundido', [[19.3900,-99.1500],[19.3901,-99.1501]]], ['Parque Aeropuerto', [[19.4400,-99.1200]]]];
      const ids = [], jids = []; let k = 0; const ahora = SRP.util.ahoraISO();
      for (let s = 0; s < sitios.length; s++) {
        const jid = SRP.util.generarId(); jids.push(jid);
        await SRP.almacen.guardarConBitacora('jornadas', Object.assign({ id: jid, nombre: sitios[s][0], fecha: f, comentarios: '', cabo_id: u.id, estatus: 'cerrada', fecha_inicio: new Date(dia.getTime()+(9+s*3)*3600000).toISOString(), fecha_cierre: ahora,
          encargado_id: u.id, editado_por_id: u.id, fecha_ultima_edicion: ahora, arboles_previstos: null, puntos_revisados: [] }, Object.fromEntries(SRP.reportes.CAMPOS.map(x => [x, '']))), null);
        for (const [la, ln] of sitios[s][1]) { const id = SRP.util.generarId(); ids.push(id); k++;
          const r = { id, jornada_id: jid, estatus: 'activo', cabo_id: u.id, lat: la, lng: ln, punto_origen: 'gps', gps_precision_m: 6,
            alcaldia: 'Benito Juárez', alcaldia_cve: '09014', colonia: null, colonia_cve: null, uga: 'BJU-011', capa_version: SRP.derivacion.derivar(19.4326, -99.1332).capa_version, especie_id: 'ESP-0070', especie_otra: '', programa_id: 'p-refor', fecha_plantacion: f, comentarios: '', foto_id: null, foto_base64: null,
            fecha_registro: new Date(dia.getTime()+(9*60+k*40)*60000).toISOString(), fecha_ultima_edicion: null, editado_por_id: null, folio: null };
          await SRP.almacen.guardarConBitacora('plantaciones', r, SRP.bitacora.entrada('CREADO','plantacion',id)); } }
      return { f, ids, jids }; }""")
    pg.click('#navegacion [data-vista=jornadas]'); pg.wait_for_timeout(600)
    pg.click('#jornada-atajos [data-atajo=dia]'); pg.fill('#jornada-dia', M['f']); pg.dispatch_event('#jornada-dia','change'); pg.wait_for_timeout(500)
    esperar(pg, "document.querySelectorAll('#lista-jornadas .jornada').length === 3", 15000)   # la lista se repinta al filtrar
    tarjetas=pg.eval_on_selector_all('#lista-jornadas .jornada','l=>l.map(x=>x.textContent)')
    ok(len(tarjetas)==3 and 'Jornada 1 de 3' in tarjetas[0] and 'Parque de los Pericos' in tarjetas[0] and ('3 de ' in tarjetas[0] or '3 árboles' in tarjetas[0]) and 'Jornada 3 de 3' in tarjetas[2] and 'Parque Aeropuerto' in tarjetas[2],
       'tres jornadas declaradas el mismo día son tres tarjetas con su nombre, numeradas por hora de inicio: %d tarjetas' % len(tarjetas))
    # Filtros nuevos: «Un periodo» con Desde/Hasta + Aplicar; año y mes dentro de «Más filtros»
    pg.click('#jornada-atajos [data-atajo=periodo]'); pg.wait_for_timeout(200)
    ok(pg.is_visible('#jornada-periodo') and pg.is_hidden('#jornada-un-dia') and pg.get_attribute('#jornada-atajos [data-atajo=periodo]','aria-pressed')=='true','«Un periodo» abre Desde y Hasta y cierra «Un día»')
    pg.fill('#jornada-desde', M['f']); pg.fill('#jornada-hasta', M['f']); pg.click('#btn-jornada-filtrar')
    esperar(pg, "SRP.jornadas.filtro.desde === '%s' && document.querySelectorAll('#lista-jornadas .jornada').length === 3" % M['f'], 15000)
    ok(pg.locator('#lista-jornadas .jornada').count()==3 and pg.evaluate("SRP.jornadas.filtro.dia")=='' and pg.evaluate("SRP.jornadas.filtro.desde")==M['f'],'el rango Desde/Hasta deja las 3 jornadas de ese día y el filtro por día queda vacío: %d' % pg.locator('#lista-jornadas .jornada').count())
    # Año y mes no son listas: son periodos rápidos dentro de «Un periodo»
    ok(pg.locator('#caja-jornada-anio').count()==0 and pg.locator('#jornada-mes').count()==0,'Jornadas no lleva listas de año ni de mes')
    pg.click('#jornada-atajos [data-atajo=periodo]'); pg.wait_for_timeout(200)
    pg.click('#jornada-periodo [data-rapido=anio]')
    esperar(pg, "document.querySelector('#jornada-periodo [data-rapido=anio]').getAttribute('aria-pressed') === 'true' && " + JORNADAS_PINTADAS, 15000)
    ok(pg.is_visible('#jornada-periodo') and pg.get_attribute('#jornada-periodo [data-rapido=anio]','aria-pressed')=='true' and pg.locator('#jornada-atajos .chip[aria-pressed=true]').count()==1
       and pg.locator('#lista-jornadas .jornada').count()>=1 and pg.evaluate("SRP.jornadas.lista.every(j => j.fecha.startsWith(SRP.util.fechaHoy().slice(0, 4)))")
       and pg.evaluate("SRP.jornadas.filtro.desde")==pg.evaluate("SRP.util.fechaHoy().slice(0, 4)")+'-01-01',
       '«Este año», dentro de «Un periodo», llena Desde y Hasta con el año en curso y deja sus jornadas: %d' % pg.locator('#lista-jornadas .jornada').count())
    pg.click('#jornada-periodo [data-rapido=mes]')
    esperar(pg, "document.querySelector('#jornada-periodo [data-rapido=mes]').getAttribute('aria-pressed') === 'true' && " + JORNADAS_PINTADAS, 15000)
    ok(pg.get_attribute('#jornada-periodo [data-rapido=mes]','aria-pressed')=='true' and pg.evaluate("SRP.jornadas.lista.every(j => j.fecha.startsWith(SRP.util.fechaHoy().slice(0, 7)))"),'«Este mes» deja sólo las jornadas del mes en curso')
    pg.click('#jornada-atajos [data-atajo=todas]'); pg.wait_for_timeout(300)
    ok(pg.evaluate("SRP.jornadas.filtro.desde + SRP.jornadas.filtro.hasta")=='' and 'año' not in pg.inner_text('#jornada-mas-filtros summary'),'«Todas» quita el periodo, y «Más filtros» no menciona año ni mes: '+pg.inner_text('#jornada-mas-filtros summary'))
    pg.click('#jornada-atajos [data-atajo=dia]'); pg.fill('#jornada-dia', M['f']); pg.dispatch_event('#jornada-dia','change')
    esperar(pg, "document.querySelectorAll('#lista-jornadas .jornada').length === 3", 15000)
    pg.click('#lista-jornadas .jornada:nth-child(2) button')
    esperar(pg, "document.getElementById('jornada-titulo').textContent === 'Parque Hundido' && document.getElementById('jornada-registrados').textContent === '2' && " + FICHA_JORNADA, 15000)
    ok(pg.inner_text('#jornada-titulo')=='Parque Hundido' and 'Jornada 2 de 3' in pg.inner_text('#jornada-sub') and pg.inner_text('#jornada-registrados')=='2','la jornada 2 se revisa sola con su nombre: 2 registrados en esta jornada')
    pg.evaluate("async () => { const j = await SRP.almacen.uno('jornadas', '%s'); j.arboles_previstos = 2; await SRP.almacen.guardarConBitacora('jornadas', j, SRP.bitacora.entrada('EDITADO','jornada',j.id,'Meta 2')); await SRP.jornadas.abrir('%s'); }" % (M['jids'][1], M['jids'][1])); pg.wait_for_timeout(600)
    ok(pg.get_attribute('#jornada-conciliacion','data-tono')=='ok' and pg.inner_text('#jornada-meta')=='2','y su conciliación es la suya: cuadra 2 de 2')
    # Editar la jornada: nombre, meta y fecha; los árboles heredan la fecha nueva
    ok(pg.is_visible('#btn-jornada-editar') and pg.is_hidden('#btn-jornada-eliminar'),'la ficha ofrece «Editar jornada» y, con árboles, no ofrece eliminarla')
    pg.click('#btn-jornada-editar'); pg.wait_for_timeout(300)
    ok(pg.is_visible('#dlg-editar-jornada') and pg.input_value('#ej-nombre')=='Parque Hundido' and pg.input_value('#ej-meta')=='2' and pg.locator('#ej-programa option').count()>=2 and pg.input_value('#ej-fecha')==M['f'],'el diálogo trae los datos de la jornada: nombre, meta, programa y fecha')
    pg.fill('#ej-nombre',''); pg.click('#btn-ej-guardar'); pg.wait_for_timeout(300)
    ok(pg.is_visible('#ej-errores') and 'nombre' in pg.inner_text('#ej-errores').lower(),'sin nombre no guarda')
    otro_dia=(datetime.date.fromisoformat(M['f'])-datetime.timedelta(days=1)).isoformat()
    pg.fill('#ej-nombre','Parque Hundido, sección norte'); pg.select_option('#ej-programa','p-refor'); pg.fill('#ej-meta','3'); pg.fill('#ej-fecha',otro_dia); pg.dispatch_event('#ej-fecha','change'); pg.wait_for_timeout(200)
    ok(pg.is_visible('#ej-nota-fecha'),'al cambiar la fecha avisa que los árboles la heredan')
    pg.click('#btn-ej-guardar'); fecha_correcta(pg); pg.wait_for_timeout(900)
    ed=pg.evaluate("async () => { const j = await SRP.almacen.uno('jornadas', '%s'); const r = (await SRP.almacen.todos('plantaciones')).filter(x => x.jornada_id === j.id); return [j.nombre, j.arboles_previstos, j.fecha, r.map(x => x.fecha_plantacion), (await SRP.bitacora.deEntidad(j.id)).some(h => h.detalle && h.detalle.includes('Campos: nombre, programa_id, arboles_previstos, fecha'))]; }" % M['jids'][1])
    ok(ed[0]=='Parque Hundido, sección norte' and ed[1]==3 and ed[2]==otro_dia and all(f==otro_dia for f in ed[3]) and ed[4] and pg.inner_text('#jornada-titulo')=='Parque Hundido, sección norte' and pg.inner_text('#jornada-meta')=='3',
       'la jornada guarda nombre, meta y fecha, sus árboles toman la fecha, queda en el historial y la ficha se repinta: %s' % ed[:3])
    pg.click('#btn-jornada-editar'); pg.wait_for_timeout(300); pg.fill('#ej-nombre','Parque Hundido'); pg.fill('#ej-meta','2'); pg.fill('#ej-fecha',M['f']); pg.click('#btn-ej-guardar'); fecha_correcta(pg); pg.wait_for_timeout(900)
    ok(pg.inner_text('#jornada-titulo')=='Parque Hundido' and pg.evaluate("async () => (await SRP.almacen.uno('jornadas', '%s')).fecha" % M['jids'][1])==M['f'],'y se deja como estaba')
    # Eliminar una jornada vacía
    vacia=iniciar_jornada(pg, 'Jornada por error', M['f'])
    pg.evaluate("SRP.app.mostrarVista('jornadas')"); pg.wait_for_timeout(500)
    pg.evaluate("SRP.jornadas.aplicarAtajo('todas')"); pg.wait_for_timeout(300); pg.evaluate("SRP.jornadas.abrir('%s')" % vacia); pg.wait_for_timeout(600)
    ok(pg.is_visible('#btn-jornada-eliminar') and 'btn-peligro-linea' in pg.get_attribute('#btn-jornada-eliminar','class'),'una jornada sin árboles ofrece «Eliminar jornada» en rojo de contorno')
    pg.click('#btn-jornada-eliminar'); pg.wait_for_timeout(300)
    ok(pg.is_visible('#dlg-confirmar') and 'Eliminar jornada' in pg.inner_text('#btn-confirmar-si') and 'btn-peligro' in pg.get_attribute('#btn-confirmar-si','class'),'pide confirmar en rojo')
    ok(pg.get_attribute('#btn-confirmar-no','class').split().count('btn-cancelar')==1 and pg.locator('#btn-confirmar-no svg').count()==1,'«Cancelar» va en rojo de contorno con tache')
    conf=pg.evaluate("""() => ({ titulo: document.getElementById('dlg-confirmar-titulo').hidden ? null : document.getElementById('dlg-confirmar-titulo').textContent,
      puntos: document.querySelectorAll('#dlg-confirmar-puntos li').length, nota: document.getElementById('dlg-confirmar-nota').textContent,
      tono: document.getElementById('dlg-confirmar-nota').dataset.tono, icono: !!document.querySelector('#dlg-confirmar-nota svg'),
      etiqueta: document.getElementById('dlg-confirmar').getAttribute('aria-labelledby'), foco: document.activeElement.id })""")
    ok(conf=={'titulo':'Eliminar jornada','puntos':2,'nota':'No se puede deshacer.','tono':'alerta','icono':True,'etiqueta':'dlg-confirmar-titulo dlg-confirmar-texto','foco':'btn-confirmar-no'},
       'la confirmación es estructurada: título, pregunta, viñetas y «No se puede deshacer» en rojo con icono; el foco empieza en «Cancelar»: %s' % conf)
    pg.click('#btn-confirmar-si'); pg.wait_for_timeout(700)
    ok(pg.is_hidden('#jornada-detalle') and pg.evaluate("async () => !(await SRP.almacen.uno('jornadas', '%s'))" % vacia) and pg.evaluate("SRP.activa.jornada === null || SRP.activa.jornada.id !== '%s'" % vacia),'la jornada desaparece, vuelve a la lista y deja de ser la activa')
    pg.click('#jornada-atajos [data-atajo=dia]'); pg.fill('#jornada-dia', M['f']); pg.dispatch_event('#jornada-dia','change')
    esperar(pg, "document.querySelectorAll('#lista-jornadas .jornada').length === 3", 15000)
    pg.click('#lista-jornadas .jornada:nth-child(2) button')
    esperar(pg, "!!document.querySelector('#jornada-lista .punto-jornada[data-id=\"%s\"]') && %s" % (M['ids'][3], FICHA_JORNADA), 15000)
    # Mover un árbol de la jornada 2 a la 1
    pg.click('#jornada-lista .punto-jornada[data-id="%s"] .btn-tuerca' % M['ids'][3]); pg.wait_for_timeout(200)
    pg.click('#jornada-lista .punto-jornada[data-id="%s"] [data-accion=mover]' % M['ids'][3]); pg.wait_for_timeout(400)
    ok(pg.is_visible('#dlg-mover-jornada') and pg.locator('#lista-mover-jornadas button[data-id]').count()>=2 and 'Parque de los Pericos' in pg.inner_text('#lista-mover-jornadas'),'«Mover a otra jornada» ofrece las demás jornadas del cabo')
    pg.click('#lista-mover-jornadas button[data-id="%s"]' % M['jids'][0]); pg.wait_for_timeout(800)
    ok(pg.inner_text('#jornada-registrados')=='1' and pg.evaluate("async () => (await SRP.almacen.uno('plantaciones','%s')).jornada_id" % M['ids'][3])==M['jids'][0],'el árbol pasa a la jornada 1 y la 2 queda con 1')
    ok(pg.evaluate("async () => (await SRP.bitacora.deEntidad('%s')).some(h => h.detalle && h.detalle.includes('Movido a la jornada'))" % M['ids'][3]),'y el movimiento queda en el historial del registro')
    pg.click('#jornada-lista .punto-jornada[data-id="%s"] .btn-tuerca' % M['ids'][4]); pg.wait_for_timeout(200)
    pg.click('#jornada-lista .punto-jornada[data-id="%s"] [data-accion=mover]' % M['ids'][4]); pg.wait_for_timeout(300)
    pg.click('#btn-mover-cerrar'); pg.wait_for_timeout(200)
    # Reabrir y cerrar desde la revisión
    ok(pg.is_visible('#btn-jornada-estado') and 'Reabrir' in pg.inner_text('#btn-jornada-estado') and 'btn-editar' in pg.get_attribute('#btn-jornada-estado','class'),'una jornada cerrada ofrece «Reabrir jornada», neutro con lápiz')
    pg.click('#btn-jornada-estado'); pg.wait_for_timeout(600)
    ok('Cerrar jornada' in pg.inner_text('#btn-jornada-estado') and 'btn-primario' in pg.get_attribute('#btn-jornada-estado','class') and pg.locator('#btn-jornada-estado svg').count()==1 and 'abierta' in pg.inner_text('#jornada-sub') and pg.evaluate("SRP.activa.jornada && SRP.activa.jornada.id")==M['jids'][1],'reabrir la deja abierta y activa; «Cerrar jornada» es la acción principal con candado, no en verde')
    pg.click('#btn-jornada-estado'); pg.wait_for_timeout(300)
    ok('Queda pendiente' in pg.inner_text('#dlg-confirmar') and pg.locator('#dlg-confirmar-puntos li', has_text='por debajo de lo previsto').count()==1 and 'reabrir después' in pg.inner_text('#dlg-confirmar-nota'),'al cerrar, el diálogo dice lo que queda pendiente frente a la meta: '+pg.inner_text('#dlg-confirmar-texto'))
    pg.click('#btn-confirmar-si'); pg.wait_for_timeout(600)
    ok('Reabrir' in pg.inner_text('#btn-jornada-estado') and pg.evaluate("SRP.activa.jornada")is None,'y cerrarla la quita de activa')
    # «Cerrar jornada» desde la franja siempre llega a la ficha de esa jornada en Jornadas, aunque sea de otro día y el filtro esté en «Hoy»
    pg.evaluate("SRP.jornadas.aplicarAtajo('hoy')"); pg.wait_for_timeout(200)
    # Fechas relativas a hoy y distintas del día de «Parque Hundido» (hoy - 5): escritas a mano
    # (22 y 21 de septiembre) chocaban con ese día cuando la prueba corría el 26 o el 27
    OTRO1=(datetime.date.today()-datetime.timedelta(days=3)).isoformat(); OTRO2=(datetime.date.today()-datetime.timedelta(days=4)).isoformat()
    iniciar_jornada(pg, 'Jornada de ayer', OTRO1)
    pg.click('#btn-jornada-cerrar'); pg.wait_for_timeout(300); pg.click('#btn-confirmar-si'); pg.wait_for_timeout(800)
    d125=[pg.is_visible('#vista-jornadas'), pg.is_visible('#jornada-detalle'), pg.inner_text('#jornada-titulo'), pg.get_attribute('#jornada-atajos [data-atajo=dia]','aria-pressed'), pg.input_value('#jornada-dia')]
    ok(d125==[True, True, 'Jornada de ayer', 'true', OTRO1],'cerrar una jornada de otro día desde la franja abre su ficha en Jornadas y ajusta el filtro a ese día: %s' % d125)
    # Registrar en una jornada que no es de hoy se confirma; un árbol a medias no se pierde al cambiar de sección
    iniciar_jornada(pg, 'Jornada de anteayer', OTRO2)
    pg.click('#btn-ubicacion'); pg.wait_for_timeout(700); pg.fill('#campo-especie','ahuehu'); pg.wait_for_timeout(200); pg.dispatch_event('.combo-opcion[data-id="ESP-0070"]','mousedown'); pg.wait_for_timeout(150)
    pg.click('#form-plantacion button[type=submit]'); pg.wait_for_timeout(500)
    ok(pg.is_visible('#dlg-confirmar') and pg.inner_text('#dlg-confirmar-titulo')=='Jornada de otro día' and 'no es de hoy' in pg.inner_text('#dlg-confirmar-puntos') and '«Cambiar»' in pg.inner_text('#dlg-confirmar-puntos'),'guardar en una jornada de otro día pide confirmar y dice cómo iniciar la de hoy')
    pg.click('#btn-confirmar-no'); pg.wait_for_timeout(300)
    ok(pg.evaluate("SRP.formulario.aMedias()") and pg.evaluate("(async () => (await SRP.almacen.porIndice('plantaciones','estatus','activo')).filter(r => r.jornada_id === SRP.activa.jornada.id).length)()")==0,'cancelar no guarda y el árbol sigue a medias en pantalla')
    pg.click('.pestana[data-vista=jornadas]'); pg.wait_for_timeout(300)
    ok(pg.is_visible('#dlg-confirmar') and 'no se ha guardado' in pg.inner_text('#dlg-confirmar-texto') and 'btn-peligro' in pg.get_attribute('#btn-confirmar-si','class'),'salir con un árbol a medias pide confirmar en rojo')
    ok('La ubicación registrada.' in pg.inner_text('#dlg-confirmar-puntos') and 'La especie: ' in pg.inner_text('#dlg-confirmar-puntos') and pg.inner_text('#dlg-confirmar-nota')=='No se puede deshacer.',
       'y enumera lo que se perdería —ubicación, especie— y que no se deshace: '+pg.inner_text('#dlg-confirmar-puntos').replace(chr(10),' | '))
    pg.click('#btn-confirmar-no'); pg.wait_for_timeout(300)
    ok(pg.is_visible('#vista-registrar') and pg.input_value('#campo-especie')!='','«Cancelar» se queda en el formulario con lo capturado')
    pg.click('.pestana[data-vista=jornadas]'); pg.wait_for_timeout(300); pg.click('#btn-confirmar-si'); pg.wait_for_timeout(500)
    ok(pg.is_visible('#vista-jornadas') and not pg.evaluate("SRP.formulario.aMedias()"),'«Descartar» sale y limpia el formulario')
    pg.evaluate("async () => { const j = SRP.activa.jornada; await SRP.activa.cambiarEstatus(j, 'cerrada'); SRP.activa.jornada = null; }"); pg.wait_for_timeout(300)
    pg.evaluate("SRP.jornadas.aplicarAtajo('todas')"); pg.wait_for_timeout(300)
    pg.evaluate("SRP.jornadas.abrir('%s')" % M['jids'][1]); pg.wait_for_timeout(400)   # se vuelve a la jornada 2 para lo que sigue
    # Sistema de botones. El acento es azul; verde, rojo y ámbar significan; los filtros son píldoras
    d124=pg.evaluate('''() => { const g = e => getComputedStyle(e); const r = document.documentElement.style; const v = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim().toUpperCase();
      return { acento: v('--acento'), radio: g(document.getElementById('btn-jornada-reporte')).borderRadius, chip: g(document.querySelector('#jornada-atajos .chip')).borderRadius,
        apoyo: g(document.getElementById('btn-jornada-faltante')).borderColor, texto_sub: g(document.getElementById('btn-jornada-volver')).textDecorationLine,
        volver: getComputedStyle(document.getElementById('btn-jornada-volver'), '::before').borderLeftWidth }; }''')
    ok(d124['acento']=='#1B5FAA' and d124['radio']=='8px' and d124['chip']=='999px' and d124['apoyo']=='rgb(154, 163, 171)' and d124['texto_sub']=='none' and d124['volver']=='2px',
       'sistema de botones: acento azul, radio 8, filtros en píldora, apoyo con contorno gris, volver con chevron y sin subrayado: %s' % d124)
    # Reportes: una ficha por jornada cerrada y un PDF por jornada
    pg.click('#btn-jornada-reporte'); pg.wait_for_timeout(700)
    ok(pg.is_visible('#vista-jornadas') and pg.is_visible('#dlg-cierre'),'«Generar reporte» abre el cierre de la jornada 2 sin salir de Jornadas')
    pg.click('#btn-cierre-cerrar'); pg.wait_for_timeout(200)
    pg.evaluate("SRP.jornadas.cerrar()"); pg.wait_for_timeout(500)
    pg.evaluate("document.querySelector('#jornada-atajos [data-atajo=dia]').click()"); pg.fill('#jornada-dia', M['f']); pg.dispatch_event('#jornada-dia','change')
    esperar(pg, "document.querySelectorAll('#lista-jornadas .jornada').length === 3", 20000)   # si no llegan, la comprobación lo dice
    fichas=pg.eval_on_selector_all('#lista-jornadas .jornada','l=>l.map(x=>x.textContent)')
    f2=[f for f in fichas if 'Parque Hundido' in f]
    ok(len(fichas)==3 and len(f2)==1 and 'Jornada 2 de 3' in f2[0] and 'Sin reporte todavía' not in f2[0],'las tres jornadas cerradas de ese día tienen tarjeta; la 2 dice «Jornada 2 de 3» y no pide reporte')
    pg.evaluate("SRP.jornadas.aplicarAtajo('todas')"); pg.wait_for_timeout(400)
    pg.evaluate("async f => { const j = (await SRP.jornadas.jornadasAlcance()).find(x => x.nombre === 'Parque Hundido' && x.fecha === f); await SRP.reportes.abrir(j.registros, j.fecha, j.cabo_id, j); }", M['f']); pg.wait_for_timeout(500); con_hora(pg)
    ok('Parque Hundido' in pg.evaluate("SRP.reportes.contexto.jornada.nombre + ' · ' + SRP.util.formatearFecha(SRP.reportes.contexto.fecha) + (SRP.reportes.contexto.jornada.total > 1 ? ' · Jornada ' + SRP.reportes.contexto.jornada.n + ' de ' + SRP.reportes.contexto.jornada.total : '')") and 'Jornada 2 de 3' in pg.evaluate("SRP.reportes.contexto.jornada.nombre + ' · ' + SRP.util.formatearFecha(SRP.reportes.contexto.fecha) + (SRP.reportes.contexto.jornada.total > 1 ? ' · Jornada ' + SRP.reportes.contexto.jornada.n + ' de ' + SRP.reportes.contexto.jornada.total : '')") and pg.evaluate("SRP.reportes.contexto.registros.length")==1,'el cierre es de la jornada 2: '+pg.evaluate("SRP.reportes.contexto.jornada.nombre + ' · ' + SRP.util.formatearFecha(SRP.reportes.contexto.fecha) + (SRP.reportes.contexto.jornada.total > 1 ? ' · Jornada ' + SRP.reportes.contexto.jornada.n + ' de ' + SRP.reportes.contexto.jornada.total : '')"))
    pg.click('#btn-cierre-generar'); pg.wait_for_timeout(600)
    ok('Jornada 2 de 3' in pg.inner_text('#previa-hoja') and pg.locator('#previa-hoja tbody tr').count()>=1 and 'Nombre de la jornada: Parque Hundido' in pg.inner_text('#previa-hoja'),'la vista previa dice «Jornada 2 de 3» y su nombre, y sólo trae sus ejemplares')
    with pg.expect_download() as dm: pg.click('#btn-previa-generar')
    ok(dm.value.suggested_filename.endswith('_'+M['f']+'_J2.pdf'),'el archivo lleva el número de jornada: '+dm.value.suggested_filename)
    # Informe del día (D357): un PDF con las jornadas del día de la lista; no marca ningún reporte como generado
    pg.evaluate("SRP.jornadas.aplicarAtajo('todas')"); pg.wait_for_timeout(500)
    ok(pg.is_hidden('#btn-jornadas-informe'),'sin un día elegido, Jornadas no ofrece el informe del día')
    pg.evaluate("document.querySelector('#jornada-atajos [data-atajo=dia]').click()"); pg.fill('#jornada-dia', M['f']); pg.dispatch_event('#jornada-dia','change')
    esperar(pg, "!document.getElementById('btn-jornadas-informe').hidden", 10000)
    ok(pg.is_visible('#btn-jornadas-informe') and pg.inner_text('#btn-jornadas-informe').strip()=='Informe del día (PDF)','con «Un día» y jornadas, la lista ofrece «Informe del día (PDF)»')
    rep275="async ids => (await Promise.all(ids.map(id => SRP.almacen.uno('jornadas', id)))).map(j => j.reporte_en || null)"
    antes275=pg.evaluate(rep275, M['jids'])
    with pg.expect_download(timeout=120000) as d275: pg.click('#btn-jornadas-informe')
    d275.value.save_as(sal('informe_del_dia.pdf'))
    from pypdf import PdfReader as _Pdf275
    pdf275=_Pdf275(sal('informe_del_dia.pdf')); txt275=' '.join(' '.join((p.extract_text() or '') for p in pdf275.pages).split())
    ok(d275.value.suggested_filename.startswith('Informe_del_dia_'+M['f']) and 'INFORME DEL DÍA DE PLANTACIÓN' in txt275 and 'JORNADAS DEL DÍA' in txt275,'el informe del día se descarga con su portada: '+d275.value.suggested_filename)
    ok(txt275.count('REPORTE DE LA JORNADA DE PLANTACIÓN')==3 and len(pdf275.pages)>=4 and all(s in txt275 for s in ['Parque de los Pericos','Parque Hundido','Parque Aeropuerto']),
       'trae la hoja de cada una de las tres jornadas cerradas, detrás de la portada: %d hojas' % len(pdf275.pages))
    ok(txt275.count('Reporte de la jornada sin generar')==2 and 'Generado' in txt275 and 'Sin generar' in txt275,'las dos jornadas sin reporte generado llevan la franja «Reporte de la jornada sin generar»; la 2, «Generado» en la lista')
    ok(pg.evaluate(rep275, M['jids'])==antes275 and antes275.count(None)==2,'descargar el informe del día no marca ningún reporte como generado: %s' % antes275)
    ok('Informe del día descargado' in pg.inner_text('#aviso') and not pg.evaluate("SRP.informeDia.armando") and pg.is_enabled('#btn-jornadas-informe'),'al terminar lo avisa y el botón queda libre')
    pg.evaluate("SRP.jornadas.aplicarAtajo('todas')"); pg.wait_for_timeout(300)
    pg.evaluate("async () => { const tx = SRP.almacen.db.transaction(['plantaciones','jornadas'],'readwrite'); %s.forEach(id => tx.objectStore('plantaciones').delete(id)); %s.forEach(id => tx.objectStore('jornadas').delete(id)); await new Promise(r => tx.oncomplete = r); }" % (json.dumps(M['ids']), json.dumps(M['jids'])))

    # Los cuatro puntos de prueba se retiran para no alterar las cuentas que siguen
    pg.evaluate("async () => { const tx = SRP.almacen.db.transaction(['plantaciones','jornadas'],'readwrite'); %s.forEach(id => tx.objectStore('plantaciones').delete(id)); tx.objectStore('jornadas').delete('%s'); await new Promise(r => tx.oncomplete = r); }" % (json.dumps(J['ids']), J['jid']))
    pg.evaluate("SRP.app.mostrarVista('jornadas')"); pg.wait_for_timeout(300)

    # ---------- SIN SEÑAL ----------
    pg.evaluate("SRP.envio.alCambiar()"); pg.wait_for_timeout(400)   # lo cargado para Jornadas se retiró a mano: la pastilla se pone al día
    ok(pg.text_content('#conexion').strip().startswith('Con conexión · ') and pg.locator('#conexion svg').count()==1 and pg.get_attribute('#conexion','data-estado')=='con','el encabezado dice el estado de la conexión y del envío, con icono y color: '+pg.text_content('#conexion').strip())
    pg.click('#conexion'); pg.wait_for_timeout(200)
    ok(pg.is_visible('#dlg-senal'),'y tocar la pastilla abre la guía de qué hacer sin internet')
    pg.click('#btn-senal-cerrar'); pg.wait_for_timeout(200)
    ok(pg.locator('#aviso-envio').count()==0 and pg.locator('#btn-ayuda-senal').count()==0,'el bloque «Registros en este dispositivo» no existe')
    pg.click('#conexion'); pg.wait_for_timeout(200)
    ok(pg.is_visible('#dlg-senal') and pg.locator('#dlg-senal li').count()==5,'la ayuda «¿Qué hacer sin internet?» tiene cinco pasos')
    ok(pg.is_hidden('#senal-cola') and pg.is_hidden('#senal-estado') and 'se envían solos' in pg.inner_text('#senal-destino'),
       'sin nada en cola, la guía no muestra la cola ni el estado del teléfono; sólo explica que se envía solo')
    pg.click('#btn-senal-cerrar'); pg.wait_for_timeout(200)
    # El worker guarda la app: sin red, la página vuelve a abrir
    listo=pg.evaluate("""async () => { const r = await navigator.serviceWorker.ready; for (let i=0;i<50;i++){ const ks = await caches.keys(); if (ks.length) { const c = await caches.open(ks[0]); const k = await c.keys(); if (k.length > 20) return { nombre: ks[0], n: k.length }; } await new Promise(r => setTimeout(r, 200)); } return null; }""")
    ok(listo and listo['nombre']=='srp-'+MARCA and listo['n']>20,'el service worker guardó la app con la marca de versión: %s' % listo)
    ctx.set_offline(True)
    ok(pg.evaluate("SRP.folio.emitirPendientes()")==0,'sin conexión el servidor simulado no emite: lo capturado queda PROVISIONAL hasta que vuelva la señal')
    pg.reload(); pg.wait_for_timeout(1500)
    ok(pg.is_visible('#vista-registros') or pg.is_visible('#vista-registrar') or pg.is_visible('#form-acceso'),'sin red, la app vuelve a abrir desde el teléfono')
    ok(pg.evaluate("SRP.CONFIG.VERSION")==MARCA,'y es la misma versión')
    esperar(pg, "document.getElementById('conexion').dataset.estado === 'sin'", 10000)
    ok(pg.text_content('#conexion').strip().startswith('Sin conexión · ') and pg.get_attribute('#conexion','data-estado')=='sin','el encabezado avisa que no hay señal, en ámbar y con icono tachado: '+pg.text_content('#conexion').strip())
    # ---------- ENVÍO SIMULADO ----------
    # Un registro de ayer que nunca salió del teléfono
    rid=pg.evaluate("""async () => { const u = SRP.sesion.usuario; const base = (await SRP.almacen.porIndice('plantaciones','estatus','activo')).find(r => r.cabo_id === u.id);
      const ayer = new Date(Date.now() - 86400000).toISOString(); const id = SRP.util.generarId();
      const r = Object.assign({}, base, { id, folio: null, fecha_registro: ayer });
      await SRP.almacen.guardarConBitacora('plantaciones', r, SRP.bitacora.entrada('CREADO','plantacion',id)); await SRP.envio.alCambiar(); return id; }""")
    esperar(pg, "document.getElementById('conexion').dataset.estado === 'atraso' && !document.getElementById('franja-envio').hidden", 10000)
    ok(pg.text_content('#conexion').strip()=='Sin conexión · 1 por enviar' and pg.get_attribute('#conexion','data-estado')=='atraso',
       'sin señal la pastilla cuenta lo que espera envío y se pone en rojo si hay atraso: '+pg.text_content('#conexion').strip())
    fr=pg.inner_text('#franja-envio-texto')
    ok(pg.is_visible('#franja-envio') and fr.startswith('Hoy es ') and 'Tiene 1 registro sin enviar desde el ' in fr and 'Busque señal' in fr,'y la franja dice qué día es y desde cuándo no se envía: '+fr)
    est=pg.evaluate("() => { const b = document.getElementById('btn-franja-enviar'); b.click(); return [b.getAttribute('aria-busy'), b.textContent, b.disabled]; }")
    ok(est[0]=='true' and 'Enviando' in est[1] and est[2],'«Enviar ahora» dice «Enviando…», queda aria-busy y no admite otro toque mientras intenta: '+str(est))
    esperar(pg, "!document.getElementById('btn-franja-enviar').hasAttribute('aria-busy') && !document.getElementById('aviso').hidden", 10000)
    ok(pg.get_attribute('#btn-franja-enviar','aria-busy') is None and pg.inner_text('#btn-franja-enviar')=='Enviar ahora','y vuelve a su texto al terminar')
    ok('Sin conexión' in pg.inner_text('#aviso') and pg.get_attribute('#aviso','data-tipo')=='aviso','«Enviar ahora» sin señal explica, en ámbar, que se enviará solo: '+pg.inner_text('#aviso'))
    pg.evaluate("SRP.app.mostrarVista('registros')"); pg.wait_for_timeout(500)
    ok(pg.locator('#lista-registros li[data-id="%s"] .marca-envio' % rid).count()==1,'la tarjeta lleva la marca «Por enviar»')
    ctx.set_offline(False); pg.wait_for_timeout(300)
    ok(pg.text_content('#conexion').strip()=='Enviando 1…','al volver la señal sale solo, sin que nadie toque nada')
    pg.wait_for_timeout(1700)
    ok(pg.text_content('#conexion').strip()=='Con conexión · Al día (simulado)' and pg.is_hidden('#franja-envio'),'y la pastilla queda «Al día» y la franja se va')
    ok('1 registro enviado al servidor (simulado)' in pg.inner_text('#aviso'),'con aviso de recepción: '+pg.inner_text('#aviso'))
    li='#lista-registros li[data-id="%s"]' % rid
    ok(pg.locator(li+' .marca-envio').count()==0 and re.search(r'[A-Z]{3}-\d{3}-\d{5}', pg.inner_text(li+' .registro-estado .registro-folio')) is not None,'la tarjeta pierde la marca y muestra su folio, sin repintar la lista')
    pg.click(li); pg.wait_for_timeout(500)
    ok('Recibido por el servidor' not in pg.inner_text('#dlg-detalle-cuerpo') and 'folio asignado' in pg.inner_text('#dlg-detalle-cuerpo').lower(),'el detalle no trae el renglón de envío; el historial dice cuándo se le asignó folio')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    est=pg.evaluate("""async () => { SRP.envio.marcarCambios('%s'); const r = await SRP.almacen.uno('plantaciones','%s'); const a = SRP.envio.estado(r);
      const f = r.folio; await SRP.envio.enviar({ silencioso: true }); const r2 = await SRP.almacen.uno('plantaciones','%s'); return [a, SRP.envio.estado(r2), r2.folio === f]; }""" % (rid,rid,rid))
    ok(est==['cambios','recibido',True],'una edición posterior vuelve a la cola y se reenvía sin cambiar el folio (R7): %s' % est)
    # «Simular sin señal»: se comporta como sin conexión sin modo avión, y un corte a medio envío no da nada por recibido
    pg.click('#btn-cuenta'); pg.wait_for_timeout(150)
    ok(pg.is_visible('#btn-sin-senal') and pg.get_attribute('#btn-sin-senal','role')=='switch','el menú de cuenta trae «Simular sin señal (pruebas)»')
    pg.click('#btn-sin-senal'); pg.wait_for_timeout(300)
    ok(pg.text_content('#conexion').strip().startswith('Sin conexión') and pg.get_attribute('#btn-sin-senal','aria-checked')=='true','y al activarlo la app se comporta como sin señal')
    pg.click('#btn-cuenta'); pg.wait_for_timeout(150); pg.click('#btn-sin-senal'); pg.wait_for_timeout(300)
    cort=pg.evaluate("""async () => { SRP.envio.marcarCambios('%s'); const p = SRP.envio.enviar({ silencioso: true }); await new Promise(r => setTimeout(r, 200));
      localStorage.setItem(SRP.CONFIG.CLAVE_SIN_SENAL_PRUEBA, '1'); const res = await p; const r = await SRP.almacen.uno('plantaciones','%s');
      const est = SRP.envio.estado(r); SRP.envio.forzarSinSenal(false); await SRP.envio.esperar(1600); return [!!res.cortado, est]; }""" % (rid,rid))
    ok(cort==[True,'cambios'],'si la señal se va a medio envío, nada se da por recibido y el registro sigue en la cola: %s' % cort)
    # El registro de ayer era sólo para esta prueba: se retira para no alterar las cuentas que siguen
    pg.evaluate("async () => { const tx = SRP.almacen.db.transaction('plantaciones','readwrite'); tx.objectStore('plantaciones').delete('%s'); await new Promise(r => tx.oncomplete = r); }" % rid)
    pg.evaluate("SRP.app.mostrarVista('registrar')"); pg.wait_for_timeout(300)
    ctx.set_offline(True); pg.wait_for_timeout(200)
    pg.evaluate("SRP.app.mostrarVista('jornadas')"); pg.wait_for_timeout(500)
    ctx.set_offline(False); pg.wait_for_timeout(300)
    pg.evaluate("SRP.conexion.refrescar()"); pg.wait_for_timeout(300)
    # Sin respaldo en el teléfono: ni botón, ni restaurar, ni validador, ni fecha guardada
    import json
    pg.click('#btn-cuenta'); pg.wait_for_timeout(150)
    sin=pg.evaluate("""() => ({ boton: !!document.getElementById('btn-respaldo'), restaurar: !!document.getElementById('archivo-restaurar'),
        funciones: typeof SRP.conexion.respaldar + '/' + typeof SRP.conexion.restaurar + '/' + typeof SRP.conexion.textoUltimoRespaldo,
        validar: typeof SRP.validar, clave: 'CLAVE_ULTIMO_RESPALDO' in SRP.CONFIG, guardada: localStorage.getItem('srp_ultimo_respaldo'),
        menu: document.getElementById('menu-cuenta').innerText })""")
    ok(not sin['boton'] and not sin['restaurar'] and sin['funciones']=='undefined/undefined/undefined' and sin['validar']=='undefined'
       and not sin['clave'] and sin['guardada'] is None and 'respaldo' not in sin['menu'].lower(),
       'el respaldo del teléfono no existe: sin «Guardar respaldo», sin «Restaurar respaldo», sin validador ni fecha guardada: %s' % {k: v for k, v in sin.items() if k != 'menu'})
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    fic=pg.evaluate("""async () => { const j = await SRP.almacen.todos('jornadas'), b = await SRP.almacen.todos('bitacora');
        return j.length > 0 && b.length > 0 && !j.some(x => 'es_ficticio' in x) && !b.some(x => 'es_ficticio' in x); }""")
    ok(fic,'jornadas y bitácora no llevan marca de prueba: la versión de prueba vive en su propia base')
    # Lo escrito no se vuelve a pedir al regenerar el reporte de la misma jornada
    reporte_de(pg)
    gen=pg.evaluate("""async () => { const c = (await SRP.jornadas.jornadasAlcance()).filter(j => j.estatus === 'cerrada' && j.dato.reporte_en); return c.length; }""")
    ok(gen>=1,'la jornada con reporte lo guarda en su dato: %s con reporte' % gen)
    ok(pg.input_value('#cie-chofer')=='Fulano de Tal','al regenerar, el cierre ya viene escrito')
    ok(pg.input_value('#cie-hora')=='14:30' and pg.input_value('#cie-vehiculo')=='v-PRU005','con todos sus campos, el vehículo elegido incluido')
    ok(pg.evaluate("document.getElementById('cie-apoyo').tagName")=='TEXTAREA','personal de apoyo admite varias líneas')
    ok(pg.evaluate("[...document.querySelectorAll('#form-cierre .campo')][0].contains(document.getElementById('cie-encargado'))"),'el encargado es el primer campo del cierre (oculto para el cabo)')
    pg.click('#btn-cierre-cerrar'); pg.wait_for_timeout(300)
    # Los campos vacíos no se inventan: el cierre guardado no trae lo que no se escribió
    vacios=pg.evaluate("async () => { const c = (await SRP.almacen.todos('jornadas')).find(j => j.nombre === 'Parque Hundido' && j.fecha === SRP.util.fechaHoy()); return [c.observaciones, 'actividades' in c ? 'sobra' : '', document.getElementById('cie-actividades') ? 'campo' : '', c.chofer === 'Fulano de Tal' ? '' : 'sin cierre']; }")
    ok(all(v=='' for v in vacios),'y lo que no se escribió queda vacío, no inventado; y «Actividades» no existe: %s' % vacios)

    pg.click('.pestana[data-vista=registros]'); pg.wait_for_timeout(500)
    abrir_filtros(pg)
    accion(pg,'#lista-registros','ver'); pg.wait_for_timeout(900)
    ok(pg.locator('#detalle-mapa .leaflet-marker-icon').count()==1,'el detalle trae el mapa con el punto')
    ok(pg.evaluate("getComputedStyle(document.querySelector('#dlg-detalle-cuerpo dt')).fontWeight")=='700',
       'con las etiquetas en negritas')
    fila_foto=pg.locator('#dlg-detalle-cuerpo .revision-fila', has_text='Fotografía')
    con_foto=pg.evaluate("!!SRP.registros.detalleActual.foto_base64")
    ok(fila_foto.count()==(1 if con_foto else 0),'la fotografía tiene su propio renglón cuando la hay; sin ella, no hay renglón vacío')
    y_hist=pg.locator('#dlg-detalle .historial').bounding_box()['y']
    y_esp=pg.locator('#dlg-detalle-cuerpo .revision-fila', has_text='Especie').bounding_box()['y']
    y_foto=fila_foto.bounding_box()['y'] if con_foto else (y_esp + y_hist) / 2
    ok(y_esp < y_foto < y_hist,'orden: datos, fotografía y al final el historial')
    ok('Historial' in pg.inner_text('#dlg-detalle'),'el detalle trae el historial')
    ok('Identificador' not in pg.inner_text('#dlg-detalle-cuerpo .revision-lista') and pg.locator('#dlg-detalle .revision-sistema').count()==0,'y no enseña el identificador ni otros datos de la base')
    pg.click('#btn-detalle-cerrar'); pg.wait_for_timeout(300)
    ok(pg.evaluate("SRP.registros.mapaDetalle")is None,'al cerrar, su mapa se destruye')
    accion(pg,'#lista-registros','editar'); pg.wait_for_timeout(600)
    ok(pg.is_visible('#edicion-franja') and pg.is_hidden('#edicion-aviso'),'editar abre el formulario precargado, con la franja fija y sin otro aviso que lo repita')
    ed0=pg.evaluate("""() => { const f = document.getElementById('edicion-franja'), v = document.getElementById('vista-registrar'), m = getComputedStyle(document.getElementById('registrar-columnas'));
      return { franja: !f.hidden && f.textContent.startsWith('Editando registro'), fija: getComputedStyle(f).position, marco: [v.dataset.editando, m.borderTopStyle, m.borderTopWidth], boton: document.getElementById('btn-revisar').textContent.trim(),
        campo: getComputedStyle(document.getElementById('campo-especie')).borderTopStyle }; }""")
    ok(ed0=={'franja':True,'fija':'sticky','marco':['true','solid','2px'],'boton':'Guardar cambios','campo':'solid'},
       'la edición se distingue de la captura: franja fija «Editando registro», el formulario dentro de un marco de acento y el botón «Guardar cambios»; los campos no cambian: %s' % ed0)
    pg.evaluate("SRP.formulario.limpiar()"); pg.wait_for_timeout(200)
    ed1=pg.evaluate("[document.getElementById('edicion-franja').hidden, document.getElementById('vista-registrar').dataset.editando || '', document.getElementById('btn-revisar').textContent.trim(), getComputedStyle(document.getElementById('registrar-columnas')).borderTopWidth]")
    ok(ed1==[True,'','Guardar','0px'],'al salir de la edición, Nuevo registro vuelve a su apariencia y a «Guardar»: %s' % ed1)
    pg.evaluate("SRP.app.mostrarVista('registros')"); pg.wait_for_timeout(500); accion(pg,'#lista-registros','editar'); pg.wait_for_timeout(600)
    ok(pg.get_attribute('.pestana[data-vista=registros]','aria-current')=='page' and pg.get_attribute('.pestana[data-vista=registrar]','aria-current') is None,
       'al editar queda marcada la pestaña Registros, no «Nuevo registro»')
    # En edición el espejo cambia de cara: conserva al cabo original, anuncia EDITADO y
    # deja claro que la marca de edición se fija al guardar, no al abrir
    espejoEd=pg.evaluate("""() => ({
      cabo: [...document.querySelectorAll('#espejo-cuerpo tr')].find(t=>t.textContent.includes('cabo_id')).children[1].textContent,
      quien: SRP.sesion.usuario.id,
      accion: [...document.querySelectorAll('#espejo-bitacora tr')].find(t=>t.textContent.includes('accion')).children[1].textContent,
      edicion: [...document.querySelectorAll('#espejo-cuerpo tr')].find(t=>t.textContent.includes('fecha_ultima_edicion')).children[1].textContent
    })""")
    ok(pg.locator('#caja-programa').count()==0 and pg.evaluate("SRP.formulario.valores().programa_id")==pg.evaluate("SRP.formulario.estado.editando.programa_id"),'al editar tampoco se pide el programa: es el de su jornada')
    ok(espejoEd['accion']=='EDITADO' and 'al guardar' in espejoEd['edicion'],
       'en edición el espejo anuncia EDITADO, con la marca pendiente de fijar')
    pg.fill('#campo-especie','ahuehu'); pg.wait_for_timeout(150)
    pg.dispatch_event('.combo-opcion[data-id="ESP-0070"]','mousedown'); pg.wait_for_timeout(200)
    pg.click('#form-plantacion button[type=submit]'); pg.wait_for_timeout(800)
    pg.click('#btn-resumen-guardar'); pg.wait_for_timeout(700)
    pg.click('.chip[data-atajo=todos]'); pg.wait_for_timeout(300)
    accion(pg,'#lista-registros','ver'); pg.wait_for_timeout(400)
    ok('editado' in pg.inner_text('#dlg-detalle'),'el historial registra la edición')
    pg.click('#btn-detalle-cerrar'); pg.wait_for_timeout(200)
    # Se elimina un registro sin fotografía, para que la galería de más adelante conserve la suya
    accion(pg,pg.locator('#lista-registros .registro:has(.registro-sin-foto)'),'eliminar'); pg.wait_for_timeout(500)
    ok('Total: 3 ' in pg.inner_text('#registros-total'),'eliminar retira del listado: '+pg.inner_text('#registros-total'))
    av=pg.evaluate("(() => { const a=document.getElementById('aviso'); const r=a.getBoundingClientRect(); return { texto: a.querySelector('.aviso-texto').textContent, deshacer: !!a.querySelector('.aviso-accion'), cerrar: !!a.querySelector('.aviso-cerrar'), arriba: r.top < innerHeight/3 }; })()")
    ok(av['texto'].startswith('Registro de ') and 'eliminado' in av['texto'] and av['deshacer'] and av['cerrar'] and av['arriba'] and pg.is_hidden('#dlg-confirmar'),
       'sin confirmación, el aviso flotante dice qué registro se eliminó, va arriba, con × y «Deshacer»: %s' % av)
    pg.click('#aviso .aviso-accion'); pg.wait_for_timeout(500)
    ok('Total: 4 ' in pg.inner_text('#registros-total') and 'restaurado' in pg.inner_text('#aviso'),'«Deshacer» devuelve el registro eliminado: '+pg.inner_text('#registros-total'))
    ok(pg.evaluate("(async () => (await SRP.bitacora.deEntidad(SRP.registros.filtrados[0].id)).length >= 0)()") is True and
       pg.evaluate("(async () => { const b = await SRP.almacen.todos('bitacora'); return b.some(x => x.accion === 'RESTAURADO'); })()"),'y la bitácora deja constancia con RESTAURADO')
    accion(pg,pg.locator('#lista-registros .registro:has(.registro-sin-foto)'),'eliminar'); pg.wait_for_timeout(500)
    ok('Total: 3 ' in pg.inner_text('#registros-total'),'se vuelve a eliminar para seguir la prueba')
    abrir_filtros(pg)
    ok(pg.is_hidden('#btn-reiniciar-filtros'),'sin nada filtrado no se ofrece «Quitar filtros»')
    pg.click('#filtro-atajos .chip[data-atajo=periodo]'); pg.click('#filtro-periodo [data-rapido=mes]'); pg.wait_for_timeout(300)
    pg.click('#btn-reiniciar-filtros'); pg.wait_for_timeout(300)
    pg.click('#aviso .aviso-accion'); pg.wait_for_timeout(300)
    ok(pg.get_attribute('#filtro-periodo [data-rapido=mes]','aria-pressed')=='true','«Deshacer» de «Quitar filtros» devuelve el filtro anterior')
    pg.click('#filtro-atajos .chip[data-atajo=todos]'); pg.wait_for_timeout(300)
    ok('Total: 3 ' in pg.inner_text('#registros-total'),'y con «Todos» vuelven los tres')

    # ---------- COORDINADOR ----------
    pg.click('#btn-cuenta'); pg.click('#btn-cambiar-perfil'); pg.select_option('#sel-usuario-prueba','u-coord-1'); pg.click('#btn-entrar-prueba'); pg.wait_for_timeout(600)
    pg.click('.pestana[data-vista=registros]'); pg.wait_for_timeout(500)
    abrir_filtros(pg)
    pg.click('.chip[data-atajo=todos]'); pg.wait_for_timeout(300)
    ok('Total: 3 ' in pg.inner_text('#registros-total'),'el coordinador ve los de su cuadrilla: '+pg.inner_text('#registros-total'))
    ok('Fulana' in pg.inner_text('#lista-registros'),'con el nombre del cabo')
    ok(pg.locator('button[data-accion=editar]').count()>0 and pg.locator('button[data-accion=eliminar]').count()>0,'edita y elimina los de su cuadrilla')
    ok(pg.is_hidden('.pestana[data-vista=catalogos]') and pg.is_hidden('.pestana[data-vista=usuarios]'),'no ve Catálogos ni Usuarios')
    ok(not pg.evaluate("document.getElementById('caja-filtro-cabo').hidden") and pg.evaluate("!!document.getElementById('caja-filtro-cabo').closest('#filtro-mas-filtros')"),'sí tiene filtro por cabo, dentro de «Más filtros»: '+pg.inner_text('#filtro-mas-filtros summary'))
    # Galería de fotografías: coordinación y administración la ven; el cabo no
    # El coordinador cierra y reabre las jornadas de sus cabos
    pg.click('.pestana[data-vista=jornadas]'); pg.wait_for_timeout(600); pg.evaluate("SRP.jornadas.aplicarAtajo('todas')"); pg.wait_for_timeout(300)
    pg.click('#lista-jornadas .jornada button >> nth=0'); pg.wait_for_timeout(800)
    ok(pg.is_visible('#btn-jornada-estado') and pg.is_visible('#btn-jornada-editar') and pg.inner_text('#jornada-sub').find('Fulana')>=0,'en la jornada de un cabo, el coordinador ve Cerrar/Reabrir y Editar: '+pg.inner_text('#btn-jornada-estado'))
    era=pg.inner_text('#btn-jornada-estado')
    pg.click('#btn-jornada-estado'); pg.wait_for_timeout(300)
    if pg.is_visible('#dlg-confirmar'): pg.click('#btn-confirmar-si')
    pg.wait_for_timeout(700)
    ok(pg.inner_text('#btn-jornada-estado')!=era and pg.evaluate("SRP.activa.jornada === null || SRP.activa.jornada.cabo_id === SRP.sesion.usuario.id"),'cambia el estado de la jornada del cabo sin volverse la activa del coordinador')
    pg.click('#btn-jornada-estado'); pg.wait_for_timeout(300)
    if pg.is_visible('#dlg-confirmar'): pg.click('#btn-confirmar-si')
    pg.wait_for_timeout(700)
    ok(pg.inner_text('#btn-jornada-estado')==era,'y la deja como estaba')
    # Fotografías vive dentro de Supervisión
    pg.click('.pestana[data-vista=supervision]'); pg.wait_for_timeout(700)
    abrir_sup(pg)
    ok(pg.is_visible('#btn-sup-fotos'),'el coordinador ve las Fotografías, dentro de Supervisión')
    pg.click('#btn-sup-fotos'); pg.wait_for_timeout(600)
    ok(pg.get_attribute('.pestana[data-vista=supervision]','aria-current')=='page','y Supervisión queda marcada mientras las ve')
    ok(pg.is_visible('#vista-galeria') and pg.locator('#galeria-rejilla .galeria-foto').count()>=1,'la galería muestra las fotografías de su cuadrilla: %d' % pg.locator('#galeria-rejilla .galeria-foto').count())
    ok(pg.inner_text('#galeria-cuenta').startswith('1 fotograf') or pg.inner_text('#galeria-cuenta')[0].isdigit(),'con la cuenta y el peso: '+pg.inner_text('#galeria-cuenta'))
    pg.click('#galeria-rejilla .galeria-foto >> nth=0'); pg.wait_for_timeout(400)
    ok(pg.is_visible('#dlg-foto') and pg.get_attribute('#dlg-foto-img','src').startswith('data:image/') and 'Registró' in pg.inner_text('#dlg-foto-datos') and 'Foto_' in pg.inner_text('#dlg-foto-datos'),'tocar una la abre grande con los datos del árbol y el nombre del archivo')
    with pg.expect_download() as df: pg.click('#btn-foto-descargar')
    ok(re.fullmatch(r'Foto_[A-Za-z0-9-]+_\d{4}-\d{2}-\d{2}_[A-Za-z0-9_]+\.jpg', df.value.suggested_filename) is not None,'«Descargar» entrega la foto con nombre legible: '+df.value.suggested_filename)
    pg.click('#btn-foto-registro'); pg.wait_for_timeout(400)
    ok(pg.is_hidden('#dlg-foto') and pg.is_visible('#dlg-detalle'),'«Ver detalle» abre el detalle')
    # D358: en la ficha, tocar la fotografía la abre en grande, encima; sin «Ver detalle», y al cerrarla se vuelve a la ficha
    ok('Ver en grande' in pg.inner_text('#dlg-detalle-cuerpo [data-accion=foto-grande]'),'en la ficha, la fotografía dice «Ver en grande»')
    pg.click('#dlg-detalle-cuerpo [data-accion=foto-grande]'); pg.wait_for_timeout(400)
    ok(pg.is_visible('#dlg-foto') and pg.get_attribute('#dlg-foto-img','src').startswith('data:image/') and pg.is_hidden('#btn-foto-registro') and pg.is_visible('#btn-foto-descargar'),
       'tocar la fotografía de la ficha la abre en grande, con «Descargar» y sin «Ver detalle»')
    pg.click('#btn-foto-cerrar'); pg.wait_for_timeout(300)
    ok(pg.is_hidden('#dlg-foto') and pg.is_visible('#dlg-detalle') and pg.evaluate("document.activeElement.dataset.accion")=='foto-grande','al cerrarla se vuelve a la ficha, con el foco en la fotografía')
    pg.click('#btn-detalle-cerrar'); pg.wait_for_timeout(300)
    pg.click('#galeria-rejilla .galeria-foto >> nth=0'); pg.wait_for_timeout(400)
    ok(pg.is_visible('#btn-foto-registro'),'abierta desde Fotografías, la fotografía sigue con «Ver detalle»')
    pg.click('#btn-foto-cerrar'); pg.wait_for_timeout(300)
    with pg.expect_download() as dz: pg.click('#btn-galeria-zip')
    dz.value.save_as(sal('fotos_prueba.zip'))
    import zipfile
    with zipfile.ZipFile(sal('fotos_prueba.zip')) as z:
        nombres=z.namelist(); okzip=z.testzip() is None; primero=z.read(nombres[0])[:3]
    ok(dz.value.suggested_filename.startswith('Fotografias_SRP') and okzip and len(nombres)>=1 and primero==b'\xff\xd8\xff','«Descargar todas» arma un ZIP válido con las fotos en JPEG: %s' % nombres)
    # Por jornada: la lista trae las jornadas con fotos; elegir una filtra y nombra el ZIP con ella
    ok([c for c in pg.eval_on_selector_all('#galeria-atajos .chip','b=>b.map(x=>x.dataset.atajo)')]==['todas','hoy','dia','periodo'],'los atajos de Fotografías van en el orden Todas, Hoy, Un día, Un periodo')
    pg.click('#galeria-atajos [data-atajo=todas]'); pg.wait_for_timeout(300)
    opciones=pg.eval_on_selector('#galeria-jornada',"s=>[...s.options].map(o=>o.value)")
    ok(len(opciones)>=2 and opciones[0]=='' and not pg.is_disabled('#galeria-jornada'),'la lista de jornadas ofrece «Todas» y las jornadas con fotografías: %d' % (len(opciones)-1))
    pg.evaluate("document.getElementById('galeria-mas').open = true"); pg.select_option('#galeria-jornada', opciones[1]); pg.wait_for_timeout(400)
    nom=pg.evaluate("(async () => (await SRP.almacen.uno('jornadas','%s')).nombre)()" % opciones[1])
    ok(pg.locator('#galeria-rejilla .galeria-foto').count()>=1 and all(nom in t for t in pg.eval_on_selector_all('#galeria-rejilla .galeria-pie','l=>l.map(x=>x.textContent)')),'elegir una jornada deja sólo sus fotografías, y cada pie dice la jornada')
    with pg.expect_download() as dzj: pg.click('#btn-galeria-zip')
    ok(re.match(r'^Fotografias_SRP_[A-Za-z0-9_]+_\d{4}-\d{2}-\d{2}', dzj.value.suggested_filename) is not None,'el ZIP de una jornada lleva su nombre y su fecha: '+dzj.value.suggested_filename)
    pg.click('#galeria-atajos [data-atajo=hoy]'); pg.wait_for_timeout(300)
    ok(pg.evaluate("SRP.galeria.filtro.jornada")=='' and pg.input_value('#galeria-jornada')=='','cambiar de día limpia la jornada elegida')
    pg.click('.pestana[data-vista=registros]'); pg.wait_for_timeout(400)
    # Quien ve a varias personas elige el encargado del reporte, y sólo entre quienes registraron
    pg.click('.pestana[data-vista=jornadas]'); pg.wait_for_timeout(700)
    pg.evaluate("document.getElementById('jornada-mas-filtros').open = true"); pg.wait_for_timeout(100)
    ok(pg.is_visible('#caja-jornada-cabo') and pg.locator('#jornada-cabo option').count()>=2 and pg.locator('#jornada-cabo option[value=""]').count()==1 and pg.evaluate("SRP.jornadas._todas.filter(j => j.estatus === 'cerrada' && !SRP.jornadas.compartida(j.dato)).length")>=1,'el coordinador filtra por cabo y ve las jornadas cerradas de su cuadrilla')
    reporte_de(pg)
    ok(pg.is_visible('#caja-cie-encargado') and pg.is_visible('#cie-encargado'),
       'al coordinador se le ofrece la lista de cabos responsables')
    opciones=pg.eval_on_selector('#cie-encargado',"s=>[...s.options].map(o=>o.textContent.trim()).filter(Boolean)")
    ok(any('Fulana' in o for o in opciones),'con los cabos que registraron ese día: '+', '.join(opciones))
    pg.click('#btn-cierre-cerrar'); pg.wait_for_timeout(200)
    pg.click('.pestana[data-vista=registros]'); pg.wait_for_timeout(500)
    abrir_filtros(pg)
    pg.click('.chip[data-atajo=todos]'); pg.wait_for_timeout(300)
    # Al abrir para editar un registro ajeno, el espejo enseña que el autor no cambia de manos
    accion(pg,'#lista-registros','editar'); pg.wait_for_timeout(600)
    ajeno=pg.evaluate("""() => ({
      cabo: [...document.querySelectorAll('#espejo-cuerpo tr')].find(t=>t.textContent.includes('cabo_id')).children[1].textContent,
      editor: [...document.querySelectorAll('#espejo-cuerpo tr')].find(t=>t.textContent.includes('editado_por_id')).children[1].textContent,
      quien: SRP.sesion.usuario.id })""")
    ok(ajeno['cabo']=='u-cabo-1' and ajeno['quien']=='u-coord-1',
       'el coordinador edita y el registro sigue siendo del cabo: cabo_id='+ajeno['cabo'])
    ok(ajeno['editor'].startswith('u-coord-1'),'y quien edita queda en editado_por_id: '+ajeno['editor'])
    pg.click('#btn-cancelar-edicion'); pg.wait_for_timeout(400)

    # ---------- ADMINISTRACIÓN: catálogos ----------
    pg.click('#btn-cuenta'); pg.click('#btn-cambiar-perfil'); pg.select_option('#sel-usuario-prueba','u-admin-1'); pg.click('#btn-entrar-prueba'); pg.wait_for_timeout(600)
    ok(pg.is_hidden('.pestana[data-vista=registrar]'),'la administración no tiene pestaña Registrar')
    ok(pg.is_visible('#vista-supervision'),'y entra directamente a Supervisión')
    pg.evaluate("SRP.app.mostrarVista('registrar')"); pg.wait_for_timeout(300)
    ok(pg.is_visible('#vista-registros'),'ni la abre llamándola directamente')
    pg.click('.pestana[data-vista=configuracion]'); pg.wait_for_timeout(300); pg.click('.cfg-tarjeta[data-ir=catalogos]'); pg.wait_for_timeout(500)   # Catálogos, desde el menú de la cuenta
    ok(all(pg.locator('#tabla-catalogo tbody tr', has_text=n).locator('button[data-accion=eliminar]').count()==0 for n in ('Reforestación Urbana','Centro Histórico')),'un programa en uso no ofrece Eliminar')
    pg.click('#btn-cat-agregar'); pg.wait_for_timeout(300)
    pg.fill('#cat-nombre','Restauración Ecológica'); pg.wait_for_timeout(150)
    ok(pg.input_value('#cat-clave')=='RESTAURACION_ECOLOGICA','la clave se sugiere sin acentos: '+pg.input_value('#cat-clave'))
    pg.fill('#cat-nombre','Refor Urbana'); pg.wait_for_timeout(150)
    ok(pg.input_value('#cat-clave')=='REFOR_URBANA_2','una clave que chocaría recibe sufijo')
    pg.fill('#cat-clave','mi clave-propia'); pg.wait_for_timeout(150)
    ok(pg.input_value('#cat-clave')=='MI_CLAVE_PROPIA','la clave se fuerza a mayúsculas')
    pg.fill('#cat-nombre','Otro Programa'); pg.wait_for_timeout(150)
    ok(pg.input_value('#cat-clave')=='MI_CLAVE_PROPIA','y deja de sugerirse si se editó a mano')
    pg.click('#form-catalogo button[type=submit]'); pg.wait_for_timeout(500)
    ok('Otro Programa' in pg.inner_text('#tabla-catalogo'),'se agrega el programa nuevo')
    accion(pg, pg.locator('#tabla-catalogo tbody tr', has_text='Otro Programa'),'eliminar'); pg.wait_for_timeout(300); confirmar_escribiendo(pg, 'ELIMINAR'); pg.wait_for_timeout(400)
    ok('Otro Programa' not in pg.inner_text('#tabla-catalogo'),'y se elimina, porque no tiene uso')
    pg.click('#btn-cat-agregar'); pg.fill('#cat-nombre','Reforestación Urbana'); pg.fill('#cat-clave','REFOR_URBANA')
    pg.click('#form-catalogo button[type=submit]'); pg.wait_for_timeout(300)
    ok(pg.locator('#cat-errores li').count()==2,'se bloquean nombre y clave repetidos')
    pg.click('#btn-cat-cerrar'); pg.wait_for_timeout(200)
    pg.click('#cat-tipos .chip[data-tipo=especie]'); pg.wait_for_timeout(400)
    ok(pg.locator('#tabla-catalogo tbody tr').count()==83 and 'Distribución' in pg.inner_text('#tabla-catalogo thead'),'la tabla lista las 83 especies con su distribución')
    # Forma de crecimiento con botones de opción múltiple
    pg.click('#btn-cat-agregar'); pg.wait_for_timeout(300)
    ok(pg.locator('#cat-forma-botones .chip').count()==6 and pg.locator('#cat-forma-botones .chip[aria-pressed=true]').count()==0,'la forma de crecimiento se elige con seis botones, ninguno marcado al dar de alta')
    pg.click('#cat-forma-botones .chip[data-forma="Arbusto"]'); pg.click('#cat-forma-botones .chip[data-forma="Árbol"]'); pg.wait_for_timeout(100)
    ok(pg.input_value('#cat-forma')=='Árbol, Arbusto','se pueden marcar varias y se guardan en el orden de la lista: '+pg.input_value('#cat-forma'))
    pg.click('#btn-cat-cerrar'); pg.wait_for_timeout(200)
    pg.evaluate("document.querySelector('#tabla-catalogo th .th-orden').click()"); pg.wait_for_timeout(150)
    pg.evaluate("document.querySelector('#tabla-catalogo th .th-orden').click()"); pg.wait_for_timeout(150)
    ordn=pg.evaluate('''() => { const t=document.getElementById('tabla-catalogo'); const v=[...t.tBodies[0].rows].map(r=>r.cells[0].textContent.trim());
      const z=[...v].sort((a,b)=>b.localeCompare(a,'es',{sensitivity:'base'})); return { sort: t.querySelector('th').getAttribute('aria-sort'), bien: v.join('|')===z.join('|'),
      acciones: !document.querySelector('#tabla-catalogo th:last-child .th-orden'), fijo: getComputedStyle(t.querySelector('th')).position,
      activos: t.querySelectorAll('.estado-texto').length }; }''')
    ok(ordn=={'sort':'descending','bien':True,'acciones':True,'fijo':'sticky','activos':0},'la tabla se ordena por columna (dos toques: Z a A), el encabezado es fijo y lo activo no lleva marca: sólo se marca lo inactivo: %s' % ordn)
    ok(pg.evaluate("getComputedStyle(document.getElementById('vista-jornadas')).maxWidth===getComputedStyle(document.getElementById('vista-registros')).maxWidth"),'las vistas de lista miden lo mismo')
    pg.set_viewport_size({'width':1280,'height':900}); pg.wait_for_timeout(300)
    pg.set_viewport_size({'width':390,'height':844}); pg.wait_for_timeout(300)
    pg.evaluate("SRP.app.mostrarVista('catalogos')"); pg.wait_for_timeout(300)
    pg.fill('#cat-buscar','quercus'); pg.wait_for_timeout(200)
    ok(pg.locator('#tabla-catalogo tbody tr').count()==4,'el buscador de especies encuentra los cuatro Quercus')
    ok(pg.inner_text('#cat-cuenta').strip()=='4 de 83 especies','y el contador dice cuántos coinciden: '+pg.inner_text('#cat-cuenta'))
    pg.click('#tabla-catalogo tbody tr >> nth=0 >> .c-titulo'); pg.wait_for_timeout(300)
    ok(pg.is_visible('#dlg-catalogo') and pg.evaluate("!!document.getElementById('btn-cat-guardar').closest('.dialogo-pie')"),'tocar la tarjeta abre la edición, con Guardar al pie')
    pg.click('#btn-cat-cerrar'); pg.wait_for_timeout(200)
    pg.fill('#cat-buscar','yoyote'); pg.wait_for_timeout(200)
    n_yoyote=pg.evaluate("SRP.ref.deTipo('especie', false).filter(e => SRP.ref.especieCoincide(e, 'yoyote')).length")
    ok(pg.locator('#tabla-catalogo tbody tr').count()==n_yoyote and n_yoyote>=1 and 'Codo de fraile' in pg.inner_text('#tabla-catalogo tbody'),'y busca por los otros nombres comunes (%d con «Yoyote»)' % n_yoyote)
    pg.fill('#cat-buscar',''); pg.wait_for_timeout(200)
    # Alta de especie: clave consecutiva fija, campos del SNIB opcionales, género y epíteto derivados
    pg.click('#btn-cat-agregar'); pg.wait_for_timeout(200)
    ok(pg.input_value('#cat-clave')=='ESP-0084' and pg.evaluate("document.getElementById('cat-clave').readOnly"),'la clave de una especie nueva es el consecutivo ESP-0084 y no se escribe')
    pg.fill('#cat-nombre','Especie de prueba'); pg.fill('#cat-cientifico','quercus mala')
    pg.fill('#cat-snib','12345'); pg.fill('#cat-enciclovida','abc')
    pg.click('#form-catalogo button[type=submit]'); pg.wait_for_timeout(300)
    ok(pg.locator('#cat-errores li').count()==5,'rechaza científico sin mayúscula, id SNIB sin sufijo, id EncicloVida no numérico, y sin paleta vegetal ni fruto comestible elegidos (%d)' % pg.locator('#cat-errores li').count())
    pg.click('#cat-paleta-botones .chip[data-valor="No"]'); pg.click('#cat-fruto-botones .chip[data-valor="Por determinar"]')
    pg.fill('#cat-cientifico','Genus prueba'); pg.fill('#cat-snib','99999angio'); pg.fill('#cat-enciclovida','123456')
    pg.select_option('#cat-distribucion','Exótica'); pg.fill('#cat-otros-nombres','Nombre uno,  Nombre dos ,'); pg.fill('#cat-forma','Árbol, Arbusto')
    pg.click('#form-catalogo button[type=submit]'); pg.wait_for_timeout(400)
    nueva=pg.evaluate("SRP.ref.catalogoPorId['ESP-0084']")
    ok(nueva and nueva['id']=='ESP-0084' and nueva['clave']=='ESP-0084' and nueva['paleta_vegetal']=='No' and nueva['fruto_comestible']=='Por determinar' and nueva['nombre_cientifico']=='Genus prueba' and 'genero' not in nueva and 'especie' not in nueva and nueva['tipo_distribucion']=='Exótica'
       and nueva['otros_nombres_comunes']=='Nombre uno, Nombre dos' and nueva['id_snib']=='99999ANGIO' and nueva['id_enciclovida']==123456 and nueva['formadecrecimiento']=='Árbol, Arbusto',
       'la especie nueva se guarda con id = clave, su nombre científico (sin copiar género ni epíteto) y los campos del SNIB limpios: %s' % (nueva and {k:nueva.get(k) for k in ('id','nombre_cientifico','id_snib','id_enciclovida','otros_nombres_comunes')}))
    pg.fill('#cat-buscar','prueba'); pg.wait_for_timeout(200)
    accion(pg,'#tabla-catalogo','estado'); pg.wait_for_timeout(400)
    ok(pg.is_hidden('#dlg-confirmar') and 'desactivado' in pg.inner_text('#aviso') and pg.locator('#aviso .aviso-accion').count()==1,'desactivar un valor no pide confirmar: el aviso lo explica y ofrece «Deshacer»')
    ok(pg.locator('.estado-texto[data-activo=false]').count()>=1 and getComputedStyle_punto(pg)=='8px','una especie se puede desactivar, y su marca «Inactivo» lleva su punto')
    ok(pg.evaluate("(() => { const f=SRP.formulario; f.el('campo-especie').value='Genus prueba'; f.estado.especieId=null; f.filtrarEspecies(); const t=f.el('lista-especies').innerText; f.cerrarCombo(); f.el('campo-especie').value=''; return !t.includes('Genus prueba'); })()"),'y una especie inactiva no se ofrece en el formulario')
    pg.fill('#cat-buscar',''); pg.wait_for_timeout(200)
    # La clave de una especie eliminada no se vuelve a dar, aunque fuera la última: la recuerda la bitácora
    pg.click('#btn-cat-agregar'); pg.wait_for_timeout(200)
    sugerida=pg.input_value('#cat-clave')
    pg.fill('#cat-nombre','Especie para eliminar'); pg.fill('#cat-cientifico','Genus eliminanda')
    pg.click('#cat-paleta-botones .chip[data-valor="No"]'); pg.click('#cat-fruto-botones .chip[data-valor="No"]')
    pg.click('#form-catalogo button[type=submit]'); pg.wait_for_timeout(400)
    dada=pg.evaluate("id => !!SRP.ref.catalogoPorId[id]", sugerida)
    pg.evaluate("id => { SRP.catalogos.eliminar(SRP.ref.catalogoPorId[id]); }", sugerida); pg.wait_for_selector('#dlg-confirmar[open]', timeout=8000)
    confirmar_escribiendo(pg, 'ELIMINAR'); pg.wait_for_timeout(800)
    pg.click('#btn-cat-agregar'); pg.wait_for_timeout(300)
    otra=pg.input_value('#cat-clave')
    ok(re.match(r'^ESP-\d{4}$', sugerida) and dada and not pg.evaluate("id => !!SRP.ref.catalogoPorId[id]", sugerida) and otra=='ESP-%04d' % (int(sugerida[4:])+1),
       'eliminada la última especie (%s), el alta siguiente no vuelve a dar su clave: %s' % (sugerida, otra))
    pg.click('#btn-cat-cerrar'); pg.wait_for_timeout(200)

    # ---------- ADMINISTRACIÓN: usuarios ----------
    pg.click('.pestana[data-vista=configuracion]'); pg.wait_for_timeout(300); pg.click('.cfg-tarjeta[data-ir=usuarios]'); pg.wait_for_timeout(500)   # desde el menú de la cuenta
    ok(pg.locator('#tabla-usuarios tbody tr').count()==10 and pg.inner_text('#usr-paginas .paginador-texto')=='Mostrando 1–10 de 13 cuentas',
       'en el teléfono Usuarios va de 10 en 10: '+pg.inner_text('#usr-paginas .paginador-texto'))
    pg.select_option('#usr-paginas select[data-tam]', '25'); pg.wait_for_timeout(300)
    ok(pg.locator('#tabla-usuarios tbody tr').count()==13,'con 25 por página, la lista trae las trece cuentas')
    fila_yo=pg.locator('#tabla-usuarios tbody tr', has_text='Administración SIA')
    ok('usted' in fila_yo.inner_text(),'marca cuál es la cuenta propia')
    ok(fila_yo.locator('button[data-accion=estado]').count()==0,'que no puede desactivarse a sí misma')
    fila_cabo=pg.locator('#tabla-usuarios tbody tr', has_text='Fulana')
    ok(fila_cabo.locator('button[data-accion=eliminar]').count()==0,'una cuenta con registros no ofrece Eliminar')
    ok('Perengano' not in fila_cabo.inner_text(),'y ya no dice quién la coordina: la coordinación trabaja con todos los cabos de su institución')
    tarj=pg.evaluate('''() => { const t=document.getElementById('tabla-usuarios'); const tr=t.querySelector('tbody tr[data-id]'); const r=tr.getBoundingClientRect();
      const g=tr.querySelector('.btn-tuerca').getBoundingClientRect(); const pie=document.getElementById('btn-usr-guardar').closest('.dialogo-pie');
      return { alto: Math.round(r.height), tuerca_arriba: g.top - r.top < 24, cuenta: document.getElementById('usr-cuenta').textContent, pie: !!pie }; }''')
    ok(tarj['alto']<150 and tarj['tuerca_arriba'] and tarj['cuenta'].endswith('usuarios') and tarj['pie'],
       'en teléfono cada usuario es una tarjeta compacta con la tuerca arriba, hay contador y Guardar va al pie: %s' % tarj)
    # Atajos de estado en Usuarios
    n_act=pg.evaluate("SRP.ref.usuarios.filter(u=>u.activo).length"); n_tot=pg.evaluate("SRP.ref.usuarios.length")
    pg.click('#usr-estado .chip[data-estado=activos]'); pg.wait_for_timeout(200)
    ok(pg.locator('#tabla-usuarios tbody tr[data-id]').count()==n_act and pg.inner_text('#usr-cuenta').startswith('%d de %d' % (n_act, n_tot)),'«Activos» deja sólo las cuentas activas y el contador lo dice: '+pg.inner_text('#usr-cuenta'))
    pg.click('#usr-estado .chip[data-estado=inactivos]'); pg.wait_for_timeout(200)
    ok(pg.locator('#tabla-usuarios tbody tr[data-id]').count()==n_tot-n_act,'«Inactivos» deja sólo las desactivadas')
    pg.click('#usr-estado .chip[data-estado=todos]'); pg.wait_for_timeout(200)
    pg.click('#btn-usr-agregar'); pg.wait_for_timeout(300)
    pg.click('#form-usuario button[type=submit]'); pg.wait_for_timeout(200)
    ok(pg.locator('#usr-errores li').count()==4,'el alta vacía señala los cuatro campos obligatorios: tipo de institución, nombre completo, correo y cargo')
    pg.select_option('#usr-tipo-org','Gobierno de la CDMX'); pg.wait_for_timeout(150); pg.select_option('#usr-organizacion','o-sedema'); pg.wait_for_timeout(150)
    ok(pg.locator('#caja-usr-coordinador').count()==0 and pg.is_visible('#caja-usr-area'),'en la Secretaría aparece el área; el cabo ya no lleva coordinadores')
    pg.select_option('#usr-perfil','ADMIN'); pg.wait_for_timeout(200)
    ok(pg.locator('#usr-perfil option').count()==5 and pg.locator('#usr-perfil option[value=VIEWER]').count()==0 and pg.locator('#usr-perfil option[value=DIRECTIVO]').count()==1,'el perfil ofrece cuatro opciones, con Directivo; no existe Consulta')
    ok('No captura' in pg.inner_text('#usr-perfil-ayuda'),'se explica qué puede hacer cada perfil')
    pg.select_option('#usr-perfil','CABO'); pg.wait_for_timeout(200)
    pg.fill('#usr-nombre-completo','Sutana Nueva Ejemplo')
    pg.select_option('#usr-area','a-dgsanpava'); pg.wait_for_timeout(150)
    pg.fill('#usr-cargo','Cabo de cuadrilla')
    pg.fill('#usr-correo','correo-sin-arroba'); pg.click('#form-usuario button[type=submit]'); pg.wait_for_timeout(200)
    ok('correo válido' in pg.inner_text('#usr-errores'),'se rechaza un correo mal formado')
    pg.fill('#usr-correo','CABO@ejemplo.local'); pg.click('#form-usuario button[type=submit]'); pg.wait_for_timeout(200)
    ok('ya tiene cuenta' in pg.inner_text('#usr-errores'),'y un correo repetido')
    pg.fill('#usr-correo','sutana@ejemplo.local')
    pg.click('#form-usuario button[type=submit]'); pg.wait_for_timeout(500)
    ok('Sutana Nueva Ejemplo' in pg.inner_text('#tabla-usuarios'),'se da de alta la cuenta nueva')
    pg.click('#btn-cuenta'); pg.click('#btn-cambiar-perfil'); pg.fill('#acceso-correo','sutana@ejemplo.local'); pg.fill('#acceso-clave','x')
    pg.click('#form-acceso button[type=submit]'); pg.wait_for_timeout(700)
    ok('Sutana' in pg.inner_text('#usuario-nombre') and pg.is_hidden('.pestana[data-vista=usuarios]'),'la cuenta nueva entra y no ve Usuarios')
    pg.evaluate("SRP.app.mostrarVista('usuarios')"); pg.wait_for_timeout(300)
    ok(pg.is_visible('#vista-registros'),'ni la abre llamándola directamente')
    pg.click('#btn-cuenta'); pg.click('#btn-cambiar-perfil'); pg.select_option('#sel-usuario-prueba','u-admin-1'); pg.click('#btn-entrar-prueba'); pg.wait_for_timeout(500)
    pg.click('.pestana[data-vista=configuracion]'); pg.wait_for_timeout(300); pg.click('.cfg-tarjeta[data-ir=usuarios]'); pg.wait_for_timeout(500)
    f=pg.locator('#tabla-usuarios tbody tr', has_text='Sutana')
    accion(pg,f,'eliminar'); pg.wait_for_timeout(300)
    ok(pg.inner_text('#dlg-confirmar-titulo')=='Eliminar cuenta' and 'desactívela' in pg.inner_text('#dlg-confirmar-puntos') and pg.get_attribute('#dlg-confirmar-nota','data-tono')=='alerta',
       'eliminar una cuenta confirma, y ofrece la salida reversible: desactivarla')
    correo_s=pg.inner_text('#confirmar-palabra-etiqueta b')
    ok(pg.is_visible('#confirmar-palabra') and pg.is_disabled('#btn-confirmar-si') and '@' in correo_s and pg.evaluate("document.activeElement.id")=='confirmar-palabra','y pide escribir el correo de la cuenta: el botón espera, y el foco está en el campo: %s' % correo_s)
    pg.fill('#confirmar-palabra','otro@ejemplo.local'); pg.wait_for_timeout(100)
    d1=pg.is_disabled('#btn-confirmar-si'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    ok(d1 and pg.evaluate("document.getElementById('dlg-confirmar').open") and 'Sutana' in pg.inner_text('#tabla-usuarios'),'con otro correo no se activa, y Intro no elimina')
    pg.fill('#confirmar-palabra','  '+correo_s.upper()+' '); pg.wait_for_timeout(100)
    ok(not pg.is_disabled('#btn-confirmar-si'),'con el correo de la cuenta se activa, sin distinguir mayúsculas ni espacios de los lados')
    pg.click('#btn-confirmar-si'); pg.wait_for_timeout(500)
    ok('Sutana' not in pg.inner_text('#tabla-usuarios'),'se elimina una cuenta sin registros')
    f2=pg.locator('#tabla-usuarios tbody tr', has_text='Fulana')
    accion(pg,f2,'estado'); pg.wait_for_timeout(500)
    ok(pg.is_hidden('#dlg-confirmar') and 'ya no puede entrar' in pg.inner_text('#aviso') and pg.locator('#aviso .aviso-accion').count()==1,'desactivar una cuenta no pide confirmar: el aviso dice qué implica y ofrece «Deshacer»')
    ok('Inactivo' in pg.locator('#tabla-usuarios tbody tr', has_text='Fulana').inner_text(),'se desactiva una cuenta')
    pg.click('#btn-cuenta'); pg.click('#btn-cerrar-sesion'); pg.wait_for_timeout(400)
    ok(pg.is_visible('#vista-acceso') and pg.is_hidden('#encabezado-usuario'),'cerrar sesión devuelve al acceso')
    ok(pg.is_visible('#acceso-clave') and pg.get_attribute('#acceso-clave','autocomplete')=='current-password','y el campo de contraseña vuelve, con su autollenado de contraseña')
    pg.fill('#acceso-correo','cabo@ejemplo.local'); pg.fill('#acceso-clave','x')
    pg.click('#form-acceso button[type=submit]'); pg.wait_for_timeout(400)
    ok('desactivada' in pg.inner_text('#acceso-errores'),'y la cuenta desactivada ya no entra')

    # ---------- NOTIFICACIONES Y ESPERA ----------
    # La pantalla de acceso quedó rechazando una cuenta desactivada (la del cabo), sin sesión: se
    # entra con la del coordinador, que también registra y cierra jornadas.
    pg.select_option('#sel-usuario-prueba','u-coord-1'); pg.click('#btn-entrar-prueba'); pg.wait_for_timeout(500)
    iniciar_jornada(pg,'Jornada del tono aviso',HOY)
    ok(pg.get_attribute('#aviso','data-tipo')=='exito','iniciar una jornada es una confirmación: tono de éxito')
    pg.evaluate("SRP.util.anunciar('Jornada activa: prueba.','aviso')"); pg.wait_for_timeout(50)
    ok(pg.get_attribute('#aviso','data-tipo')=='aviso' and pg.locator('#aviso .aviso-icono svg').count()==1,'hay un tercer tono neutro «aviso», con su icono, distinto de éxito y alerta')
    borde=pg.evaluate("[getComputedStyle(document.getElementById('aviso')).borderLeftColor]")[0]
    pg.evaluate("SRP.util.anunciar('x')"); pg.wait_for_timeout(50)
    ok(borde!=pg.evaluate("getComputedStyle(document.getElementById('aviso')).borderLeftColor"),'y su filete es de otro color que el de éxito: '+borde)
    # La duración crece con el largo del mensaje: en verde, 'Ok.' dura 4.5 s; uno de ~150 caracteres, 7.5 s. El ámbar dura 6 s de base
    largo = 'Este es un mensaje de aviso bastante más largo para comprobar que la duración crece con el número de caracteres del texto mostrado, como debe ser.'
    pg.mouse.move(5,800)
    pg.evaluate("SRP.util.anunciar('Ok.')"); pg.wait_for_timeout(4800)
    ok(pg.is_hidden('#aviso'),'un aviso corto se cierra solo a los 4.5 s')
    pg.evaluate("SRP.util.anunciar('%s')" % largo); pg.wait_for_timeout(4800)
    ok(pg.is_visible('#aviso'),'uno largo sigue en pantalla a los 4.8 s: dura más porque tarda más en leerse')
    pg.wait_for_timeout(3000)
    ok(pg.is_hidden('#aviso'),'y se cierra solo poco después')
    # Con el puntero encima el tiempo se detiene; al quitarlo, corre lo que faltaba
    pg.evaluate("SRP.util.anunciar('Ok.')"); pg.wait_for_timeout(100)
    pg.hover('#aviso .aviso-texto'); pg.wait_for_timeout(5500)
    ok(pg.is_visible('#aviso'),'con el puntero encima no se cierra aunque pase su tiempo')
    pg.mouse.move(5,800); pg.wait_for_timeout(4800)
    ok(pg.is_hidden('#aviso'),'y al quitar el puntero se cierra cuando corre lo que le faltaba')

    # Doble toque en Guardar: dos toques seguidos, antes de que el primero termine, no deben
    # crear dos árboles. Se dispara el submit dos veces sin esperar entre uno y otro.
    pg.click('#btn-ubicacion'); pg.wait_for_timeout(700)
    pg.fill('#campo-especie','aile'); pg.wait_for_timeout(200)
    pg.dispatch_event('.combo-opcion[data-id="ESP-0002"]','mousedown'); pg.wait_for_timeout(150)
    n0 = pg.evaluate("async () => (await SRP.almacen.todos('plantaciones')).length")
    ok(pg.get_attribute('#btn-revisar','disabled') is None,'el botón Guardar empieza habilitado')
    # Se lee en el mismo instante del envío: el guardado local es tan rápido que un segundo paso ya lo ve de vuelta
    # El segundo toque va en el mismo instante, mientras el primero sigue en curso: después el formulario ya se movió de lugar
    desh=pg.evaluate("() => { const f = document.getElementById('form-plantacion'); f.requestSubmit(); const b = document.getElementById('btn-revisar'); const e = [b.disabled, b.getAttribute('aria-busy')]; b.click(); f.requestSubmit(); return e; }")
    ok(desh==[True,'true'],'al enviar, el botón Guardar queda deshabilitado de inmediato y con aria-busy: %s' % desh)
    pg.wait_for_timeout(900)
    if pg.is_visible('#dlg-resumen'): pg.click('#btn-resumen-guardar'); pg.wait_for_timeout(600)
    n1 = pg.evaluate("async () => (await SRP.almacen.todos('plantaciones')).length")
    ok(n1==n0+1,'el doble toque crea un solo árbol, no dos: '+str(n0)+' -> '+str(n1))

    # aria-busy en la generación de reportes y el ZIP de fotografías
    pg.evaluate("SRP.app.mostrarVista('jornadas')"); pg.wait_for_timeout(400)
    j = pg.locator('#lista-jornadas .jornada', has_text='Jornada del tono aviso')
    (j if j.count() else pg.locator('#lista-jornadas .jornada').first).locator('.jornada-boton').click()
    pg.wait_for_timeout(400)
    if pg.is_visible('#btn-jornada-estado') and pg.get_attribute('#btn-jornada-estado','hidden') is None:
        pg.click('#btn-jornada-estado'); pg.wait_for_timeout(300)
        if pg.is_visible('#dlg-confirmar'): pg.click('#btn-confirmar-si')
        pg.wait_for_timeout(500)   # cerrar la jornada para poder generar su reporte
    pg.evaluate("SRP.app.mostrarVista('jornadas')"); pg.wait_for_timeout(700); pg.evaluate("SRP.jornadas.aplicarAtajo('todas')"); pg.wait_for_timeout(500)
    reporte_de(pg,'Jornada del tono aviso') if pg.evaluate("SRP.jornadas._todas.some(j => j.estatus === 'cerrada' && j.nombre.includes('Jornada del tono aviso'))") else reporte_de(pg)
    pg.wait_for_timeout(400)
    if pg.is_visible('#dlg-cierre'):
        pg.fill('#cie-personal','Prueba'); pg.click('#form-cierre button[type=submit]'); pg.wait_for_timeout(600)
    ok(pg.is_visible('#dlg-previa'),'la vista previa del reporte se abre antes de generar el PDF')
    pg.evaluate("""() => { window.__ocupado = false; const m = document.getElementById('principal');
      new MutationObserver(() => { if (m.getAttribute('aria-busy') === 'true') window.__ocupado = true; }).observe(m, { attributes: true, attributeFilter: ['aria-busy'] }); }""")
    pg.click('#btn-previa-generar')
    ok(pg.evaluate("window.__ocupado || document.getElementById('principal').getAttribute('aria-busy') === 'true'"),'#principal queda aria-busy mientras se arma el PDF')
    esperar(pg, "!document.getElementById('principal').hasAttribute('aria-busy')", 8000)
    ok(pg.evaluate("document.getElementById('principal').hasAttribute('aria-busy')") is False,'y aria-busy se quita al terminar')
    # Cierre del ciclo: con puntos sin revisar, el aviso no dice «completa» sino qué falta
    ok('Reporte generado' in pg.inner_text('#aviso') and ('quedó completa' in pg.inner_text('#aviso') or 'Siguiente: revisar' in pg.inner_text('#aviso')),'al terminar el PDF el aviso cierra el ciclo: dice si la jornada quedó completa o qué falta: '+pg.inner_text('#aviso'))
    pg.wait_for_timeout(600)
    ok('reporte: hoy' in pg.inner_text('#lista-jornadas').lower(),'y la tarjeta de la jornada pasa a «Reporte: hoy» sin salir y volver')

    pg.evaluate("SRP.app.mostrarVista('galeria')"); pg.wait_for_timeout(500)
    if pg.locator('#galeria-rejilla li').count() > 0:
        estado=pg.evaluate("() => { const b = document.getElementById('btn-galeria-zip'); b.click(); return [b.getAttribute('aria-busy'), b.textContent, b.disabled]; }")
        ok(estado[0]=='true' and 'Armando' in estado[1] and estado[2],'el botón de ZIP dice «Armando…» y queda aria-busy mientras arma el archivo')
        pg.wait_for_timeout(1500)
        ok(pg.get_attribute('#btn-galeria-zip','aria-busy') is None and 'Descargar todas' in pg.inner_text('#btn-galeria-zip'),'y vuelve a su texto normal al terminar')

    # ---------- PASOS DE LA JORNADA ----------
    pg.evaluate("SRP.app.mostrarVista('registrar')"); pg.wait_for_timeout(500)
    if pg.is_hidden('#panel-iniciar-jornada'):
        pg.click('#btn-jornada-cambiar'); pg.wait_for_timeout(200); pg.click('#btn-cambiar-nueva'); pg.wait_for_timeout(300)
    AYER=(datetime.date.today()-datetime.timedelta(days=1)).isoformat()
    pg.fill('#ini-fecha',AYER); pg.dispatch_event('#ini-fecha','change'); pg.wait_for_timeout(100)
    corta=AYER[8:10]+'-'+['ENE','FEB','MAR','ABR','MAY','JUN','JUL','AGO','SEP','OCT','NOV','DIC'][int(AYER[5:7])-1]
    ok(pg.inner_text('#btn-iniciar-jornada').strip()=='Iniciar jornada del '+corta,'con una fecha que no es hoy, el botón lo dice: '+pg.inner_text('#btn-iniciar-jornada').strip())
    pg.click('#btn-ini-hoy'); pg.wait_for_timeout(100)
    ok(pg.inner_text('#btn-iniciar-jornada').strip()=='Iniciar jornada','y con hoy vuelve a «Iniciar jornada»')
    pg.fill('#ini-nombre','Jornada de los pasos'); pg.select_option('#ini-programa','p-refor'); pg.fill('#ini-meta','2')
    pg.click('#btn-iniciar-jornada'); pg.wait_for_timeout(700)
    est=lambda sel: pg.evaluate("[...document.querySelectorAll('%s .paso')].map(p => p.dataset.estado)" % sel)
    ok(est('#franja-pasos')==['actual','pendiente','pendiente'] and pg.locator('#franja-pasos [aria-current=step]').inner_text().startswith('Registrar'),
       'el panel de la jornada activa enseña los tres pasos, con «Registrar» como actual: '+str(est('#franja-pasos')))
    ok(pg.is_hidden('#franja-siguiente'),'mientras se registra no hay línea de «Siguiente»: el formulario está debajo')
    # Dos árboles en sitios distintos: ninguno queda marcado para revisar
    for k,(la,ln) in enumerate([(19.4321,-99.1331),(19.4324,-99.1335)]):
        ctx.set_geolocation({'latitude':la,'longitude':ln})
        pg.click('#btn-ubicacion'); pg.wait_for_timeout(700)
        pg.fill('#campo-especie',['aile','ahuehu'][k]); pg.wait_for_timeout(200)
        pg.dispatch_event('.combo-opcion[data-id="%s"]' % ['ESP-0002','ESP-0070'][k],'mousedown'); pg.wait_for_timeout(150)
        pg.click('#form-plantacion button[type=submit]'); pg.wait_for_timeout(900)
        if pg.is_visible('#dlg-resumen'): pg.click('#btn-resumen-guardar'); pg.wait_for_timeout(700)
    ctx.set_geolocation({'latitude':19.432,'longitude':-99.133})
    ok(est('#franja-pasos')==['hecho','actual','pendiente'] and pg.locator('#franja-pasos .paso[data-estado=hecho] svg').count()==1,
       'con la meta alcanzada «Registrar» queda hecho, con palomita, y el actual es «Cerrar»: '+str(est('#franja-pasos')))
    ok(pg.is_visible('#franja-siguiente') and pg.inner_text('#franja-siguiente').strip() == 'Siguiente: cerrar la jornada.' and '2 de 2' in pg.inner_text('#franja-jornada'),
       'y el panel dice «Siguiente: cerrar la jornada.»; la cuenta ya está arriba: '+pg.inner_text('#franja-siguiente'))
    pg.click('#btn-jornada-cerrar'); pg.wait_for_timeout(300); pg.click('#btn-confirmar-si'); pg.wait_for_timeout(1500)
    ok(pg.is_visible('#jornada-detalle') and 'cerrada' in pg.inner_text('#aviso') and 'Todo listo' in pg.inner_text('#aviso'),
       'al cerrar, la ficha abre y el aviso dice que todo está listo: '+pg.inner_text('#aviso'))
    ok(est('#jornada-pasos')==['hecho','hecho','hecho'],'en la ficha, sin puntos por revisar, los tres pasos quedan hechos: '+str(est('#jornada-pasos')))
    ok(pg.is_visible('#jornada-siguiente') and 'Todo listo' in pg.inner_text('#jornada-siguiente') and pg.is_visible('#btn-jornada-reporte') and 'Generar reporte' in pg.inner_text('#btn-jornada-reporte')
       and 'btn-secundario' in pg.get_attribute('#btn-jornada-reporte','class'),'el reporte es opcional: «Generar reporte» se ofrece como botón secundario y la línea dice «Todo listo»')
    ok(pg.evaluate("document.activeElement.id")=='jornada-siguiente','y el foco queda en esa línea, no en un botón de reporte')
    ok(pg.is_hidden('#btn-jornada-siguiente') and 'Registrar árbol' in pg.inner_text('#btn-jornada-faltante') and 'btn-secundario' in pg.get_attribute('#btn-jornada-faltante','class'),
       'cerrada, «Registrar árbol» queda como secundario')
    # Reabierta con la meta cumplida: «Cerrar jornada» pasa a la barra y el encabezado no la repite
    pg.click('#btn-jornada-estado'); pg.wait_for_timeout(700)
    ok(est('#jornada-pasos')==['hecho','actual','pendiente'] and pg.is_visible('#btn-jornada-siguiente') and 'Cerrar jornada' in pg.inner_text('#btn-jornada-siguiente')
       and pg.is_hidden('#btn-jornada-estado'),'reabierta con la meta cumplida, «Cerrar jornada» es el botón principal del pie y no se repite arriba')
    ok(pg.is_hidden('#btn-jornada-reporte') and 'Registrar árbol' in pg.inner_text('#btn-jornada-faltante'),'abierta no hay reporte, y registrar dice «Registrar árboles»')
    pg.click('#btn-jornada-siguiente'); pg.wait_for_timeout(300)
    ok(pg.is_visible('#dlg-confirmar') and '¿Cerrar la jornada' in pg.inner_text('#dlg-confirmar-texto'),'el botón del pie pide la misma confirmación que el del encabezado')
    pg.click('#btn-confirmar-si'); pg.wait_for_timeout(1000)
    ok(est('#jornada-pasos')==['hecho','hecho','hecho'],'y la cierra')
    # «Revisar»: se reabre con «Registrar árbol» y se registra un duplicado a propósito (misma
    # especie en el mismo punto que el segundo árbol)
    pg.click('#btn-jornada-faltante'); pg.wait_for_timeout(700)
    ok(pg.is_visible('#vista-registrar') and 'Jornada de los pasos' in pg.text_content('#franja-jornada-texto'),'«Registrar árbol» en una jornada cerrada la reabre y lleva a Nuevo registro')
    ctx.set_geolocation({'latitude':19.4324,'longitude':-99.1335})
    pg.click('#btn-ubicacion'); pg.wait_for_timeout(700)
    pg.fill('#campo-especie','ahuehu'); pg.wait_for_timeout(200)
    pg.dispatch_event('.combo-opcion[data-id="ESP-0070"]','mousedown'); pg.wait_for_timeout(150)
    pg.click('#form-plantacion button[type=submit]'); pg.wait_for_timeout(900)
    if pg.is_visible('#dlg-resumen'): pg.click('#btn-resumen-guardar'); pg.wait_for_timeout(700)
    ctx.set_geolocation({'latitude':19.432,'longitude':-99.133})
    pg.click('#btn-jornada-cerrar'); pg.wait_for_timeout(300); pg.click('#btn-confirmar-si'); pg.wait_for_timeout(1500)
    ok(est('#jornada-pasos')==['hecho','hecho','actual'] and 'Siguiente: revisar 2 puntos marcados' in pg.inner_text('#aviso'),
       'cerrada con un posible duplicado, el actual es «Revisar» y el aviso lo dice: '+pg.inner_text('#aviso'))
    ok('Siguiente: revisar' in pg.inner_text('#jornada-siguiente') and pg.is_visible('#btn-jornada-siguiente') and 'Revisar puntos' in pg.inner_text('#btn-jornada-siguiente')
       and pg.is_hidden('#btn-jornada-reporte'),'con puntos marcados el botón del pie es «Revisar puntos» y el reporte espera')
    ok(pg.evaluate("document.activeElement.id")=='btn-jornada-siguiente','al llegar desde «Cerrar jornada», el foco está en «Revisar puntos»')
    pg.click('#btn-jornada-siguiente'); pg.wait_for_timeout(700)
    ok(pg.evaluate("document.activeElement.dataset.accion")=='bien' and pg.locator('#jornada-lista .punto-jornada.elegido').count()==1,
       '«Revisar puntos» lleva al primer punto pendiente, lo marca en el mapa y deja el foco en «Está bien»')
    pg.keyboard.press('Enter'); pg.wait_for_timeout(800)
    ok(est('#jornada-pasos')[2]=='actual' and pg.evaluate("document.activeElement.id")=='btn-jornada-siguiente','tras el primero sigue en «Revisar» y el foco vuelve a «Revisar puntos»')
    pg.click('#btn-jornada-siguiente'); pg.wait_for_timeout(600); pg.keyboard.press('Enter'); pg.wait_for_timeout(800)
    ok(est('#jornada-pasos')==['hecho','hecho','hecho'] and 'Todo listo' in pg.inner_text('#aviso'),
       'al revisar el último, «Revisar» queda hecho y el aviso dice que todo está listo: '+pg.inner_text('#aviso'))
    ok(pg.evaluate("document.activeElement.id")=='jornada-siguiente','y el foco pasa a la línea «Todo listo», no se pierde')
    # El reporte cierra el ciclo
    pg.click('#btn-jornada-reporte'); pg.wait_for_timeout(900)
    if pg.is_visible('#dlg-cierre'): pg.fill('#cie-personal','Cuadrilla de prueba'); con_hora(pg); pg.click('#form-cierre button[type=submit]'); pg.wait_for_timeout(700)
    pg.click('#btn-previa-generar')
    esperar(pg, "!document.getElementById('principal').hasAttribute('aria-busy')", 8000)
    ok('quedó completa' in pg.inner_text('#aviso'),'al generar el PDF el aviso cierra el ciclo: «La jornada … quedó completa»: '+pg.inner_text('#aviso'))
    pg.evaluate("SRP.app.mostrarVista('jornadas')"); pg.wait_for_timeout(500)
    pg.evaluate("SRP.jornadas.aplicarAtajo('todas')"); pg.wait_for_timeout(400)
    pg.locator('#lista-jornadas .jornada', has_text='Jornada de los pasos').first.locator('.jornada-boton').click(); pg.wait_for_timeout(700)
    ok(est('#jornada-pasos')==['hecho']*3 and 'Todo listo: reporte generado' in pg.inner_text('#jornada-siguiente'),'en la ficha, los tres pasos hechos y «Todo listo: reporte generado hoy…»')
    ok(pg.inner_text('#btn-jornada-reporte').strip()=='Generar reporte' and 'btn-secundario' in pg.get_attribute('#btn-jornada-reporte','class') and 'M17.65 6.35' not in pg.inner_html('#btn-jornada-reporte'),'y el reporte se ofrece como «Generar reporte», sin ser el botón principal, aunque ya se haya generado')
    pg.set_viewport_size({'width':390,'height':844})
    tapa=pg.evaluate("""() => { const b = document.querySelector('.barra-jornada').getBoundingClientRect();
      const x = b.left + 20, y = b.bottom - 20; const e = document.elementFromPoint(x, y); return e ? !!e.closest('.barra-jornada') : true; }""")
    ok(tapa,'el mapa no se dibuja encima de la barra del pie (Leaflet aislado)')

    # ---------- CONFIRMACIONES ----------
    # Restablecer dice cuánto se pierde, con números; «Cancelar» no toca nada
    n_regs=pg.evaluate("(async () => (await SRP.almacen.todos('plantaciones')).filter(r => r.estatus !== 'eliminado').length)()")
    n_jor=pg.evaluate("(async () => (await SRP.almacen.todos('jornadas')).length)()")
    pg.evaluate("document.getElementById('btn-restablecer').click()"); pg.wait_for_timeout(500)
    pts=pg.inner_text('#dlg-confirmar-puntos') if pg.is_visible('#dlg-confirmar') else ''
    ok(pg.inner_text('#dlg-confirmar-titulo')=='Restablecer los datos de prueba' and ('Se borran %d registros y %d jornadas.' % (n_regs, n_jor)) in pts and 'Se cierra la sesión.' in pts
       and pg.get_attribute('#dlg-confirmar-nota','data-tono')=='alerta','restablecer confirma con números: cuántos registros y jornadas se borran: '+pts.replace(chr(10),' | '))
    pg.click('#btn-confirmar-no'); pg.wait_for_timeout(300)
    ok(pg.evaluate("(async () => (await SRP.almacen.todos('jornadas')).length)()")==n_jor and pg.is_visible('#encabezado-usuario'),'y «Cancelar» no borra nada ni cierra la sesión')
    # Un diálogo de pregunta simple (forma corta) no enseña título, viñetas ni nota
    pg.evaluate("() => { SRP.app.confirmar('¿Seguir?', 'Seguir', 'palomita'); }"); pg.wait_for_timeout(200)   # sin esperar la promesa: se resuelve al cerrar
    ok(pg.is_hidden('#dlg-confirmar-titulo') and pg.is_hidden('#dlg-confirmar-puntos') and pg.is_hidden('#dlg-confirmar-nota') and pg.get_attribute('#dlg-confirmar','aria-labelledby')=='dlg-confirmar-texto'
       and 'btn-exito' in pg.get_attribute('#btn-confirmar-si','class'),'la forma corta sigue sirviendo: sólo la pregunta y el botón')
    pg.click('#btn-confirmar-no'); pg.wait_for_timeout(200)
    # Quedan los tipos de confirmación que no se deshacen, más cerrar y otro día; ninguna para lo reversible.
    # En cuentas: eliminar y, con datos reales, restablecer la contraseña (la de antes deja de servir) y enviar
    # la invitación (manda un correo; apagada en la 1.0.10, D368)
    usos=pg.evaluate("""async () => { const r = await fetch('js/registros.js?x=' + Date.now()).then(x => x.text());
      const c = await fetch('js/catalogos.js?x=' + Date.now()).then(x => x.text()); const u = await fetch('js/usuarios.js?x=' + Date.now()).then(x => x.text());
      return [(r.match(/confirmar\\(/g) || []).length, (c.match(/confirmar\\(/g) || []).length, (u.match(/confirmar\\(/g) || []).length]; }""")
    ok(usos==[0,1,3],'lo reversible no confirma: registros 0; catálogo sólo al eliminar; cuentas al eliminar, al restablecer la contraseña y al enviar la invitación: %s' % usos)

    # ---------- CAMPOS ----------
    pg.evaluate("SRP.app.mostrarVista('registrar')"); pg.wait_for_timeout(500)
    if pg.is_hidden('#panel-iniciar-jornada'):
        pg.click('#btn-jornada-cambiar'); pg.wait_for_timeout(200); pg.click('#btn-cambiar-nueva'); pg.wait_for_timeout(300)
    pg.click('#btn-iniciar-jornada'); pg.wait_for_timeout(300)
    err=pg.evaluate("""() => ['ini-nombre','ini-programa','ini-meta','ini-fecha'].map(id => { const c = document.getElementById(id), m = document.getElementById(id + '-error');
      return [!!m && !m.hidden && !!m.querySelector('svg'), (c.getAttribute('aria-describedby') || '').split(' ').includes(id + '-error'), c.getAttribute('aria-invalid')]; })""")
    ok(all(e==[True,True,'true'] for e in err) and pg.locator('#ini-errores li').count()==4,'cada campo con error lo dice debajo, con icono, enlazado con aria-describedby; el resumen de arriba se queda: %s' % err)
    ok(pg.inner_text('#ini-meta-error')==pg.locator('#ini-errores li').nth(2).inner_text(),'el mensaje del campo es el mismo del resumen')
    pg.fill('#ini-nombre','J'); pg.wait_for_timeout(100)
    ok(pg.locator('#ini-nombre-error').count()==0 and pg.get_attribute('#ini-nombre','aria-invalid') is None and 'ini-nombre-error' not in (pg.get_attribute('#ini-nombre','aria-describedby') or ''),
       'al corregir el campo, su error se va en seguida, sin esperar a volver a enviar')
    pg.click('#btn-ini-hoy'); pg.wait_for_timeout(100)
    ok(pg.locator('#ini-fecha-error').count()==0,'«Hoy» también quita el error de la fecha')
    ok(pg.locator('#ini-meta-ayuda').count()==0 and 'ayuda' not in (pg.get_attribute('#ini-meta','aria-describedby') or '')
       and pg.locator('#ini-ubicacion-ayuda').count()==0 and pg.get_attribute('#ini-ubicacion','placeholder')=='Calle y número, entre calles o tramo',
       'la meta no lleva línea de ayuda; la dirección pide calle y número, entre calles o tramo, en su texto de ejemplo')
    # Contador: aparece al pasar del 80 %, dice el límite al llegar
    pg.fill('#ini-comentarios','x'*390); pg.wait_for_timeout(100)
    c1=pg.is_hidden('#ini-comentarios-contador')
    pg.fill('#ini-comentarios','x'*420); pg.wait_for_timeout(100)
    c2=pg.inner_text('#ini-comentarios-contador') if pg.is_visible('#ini-comentarios-contador') else ''
    pg.fill('#ini-comentarios','x'*600); pg.wait_for_timeout(100)
    c3=pg.inner_text('#ini-comentarios-contador'); lleno=pg.get_attribute('#ini-comentarios-contador','data-lleno')
    ok(c1 and c2=='420 / 500' and c3=='500 / 500 · llegó al límite' and lleno=='true','el contador aparece al pasar del 80 por ciento («420 / 500») y avisa al llegar al límite: '+str([c1,c2,c3]))
    ok(pg.locator('input[maxlength], textarea[maxlength]').count()==pg.locator('.contador').count(),'todos los campos con límite tienen su contador')
    # Formulario del árbol: el error de ubicación va bajo el botón y se va al tomarla
    pg.fill('#ini-comentarios',''); pg.fill('#ini-nombre','Jornada de los campos'); pg.select_option('#ini-programa','p-refor'); pg.fill('#ini-meta','5')
    pg.click('#btn-iniciar-jornada'); pg.wait_for_timeout(700)
    ok(pg.is_hidden('#ini-errores') and pg.locator('#panel-iniciar-jornada .campo-error').count()==0,'al iniciar bien, no queda ningún error pintado en el panel')
    pg.click('#form-plantacion button[type=submit]'); pg.wait_for_timeout(300)
    ok(pg.is_visible('#btn-ubicacion-error') and pg.evaluate("document.getElementById('btn-ubicacion').nextElementSibling.id")=='btn-ubicacion-error'
       and pg.get_attribute('#btn-ubicacion','aria-invalid') is None and pg.is_visible('#campo-especie-error'),'sin ubicación ni especie, cada error va bajo su control; el botón no se marca como campo inválido')
    pg.click('#btn-ubicacion'); pg.wait_for_timeout(700)
    ok(pg.locator('#btn-ubicacion-error').count()==0 and pg.is_visible('#campo-especie-error'),'al tomar la ubicación su error se va; el de la especie sigue')
    pg.fill('#campo-especie','aile'); pg.wait_for_timeout(200); pg.dispatch_event('.combo-opcion[data-id="ESP-0002"]','mousedown'); pg.wait_for_timeout(200)
    ok(pg.locator('#campo-especie-error').count()==0,'y al elegir la especie se va el suyo')
    pg.evaluate("SRP.formulario.limpiar()"); pg.wait_for_timeout(200)
    # «Hoy» en Editar jornada
    iniciar_jornada(pg,'Jornada de fecha equivocada',(datetime.date.today()-datetime.timedelta(days=1)).isoformat())
    pg.evaluate("SRP.app.mostrarVista('jornadas')"); pg.wait_for_timeout(500); pg.evaluate("SRP.jornadas.aplicarAtajo('todas')"); pg.wait_for_timeout(400)
    pg.locator('#lista-jornadas .jornada', has_text='Jornada de fecha equivocada').first.locator('.jornada-boton').click(); pg.wait_for_timeout(700)
    pg.click('#btn-jornada-editar'); pg.wait_for_timeout(300)
    ok(pg.is_visible('#btn-ej-hoy') and pg.is_hidden('#ej-nota-fecha'),'«Editar jornada» trae «Hoy» junto a la fecha')
    pg.click('#btn-ej-hoy'); pg.wait_for_timeout(150)
    ok(pg.input_value('#ej-fecha')==HOY and pg.is_visible('#ej-nota-fecha'),'«Hoy» corrige la fecha de un toque y avisa que los árboles la toman')
    pg.fill('#ej-nombre',''); pg.fill('#ej-meta',''); pg.click('#btn-ej-guardar'); pg.wait_for_timeout(300)
    ok(pg.is_visible('#ej-nombre-error') and pg.is_visible('#ej-meta-error') and pg.get_attribute('#ej-meta','aria-describedby')=='ej-meta-error' and pg.locator('#ej-meta-ayuda').count()==0,'en Editar jornada también: error bajo el campo; la meta sin línea de ayuda')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    pg.click('#btn-jornada-editar'); pg.wait_for_timeout(300)
    ok(pg.locator('#dlg-editar-jornada .campo-error').count()==0,'al volver a abrir el diálogo, los errores de antes ya no están')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)

    # ---------- TARJETAS, SECCIONES E ICONOS ----------
    tam=lambda: set(pg.evaluate("[...document.querySelectorAll('svg[width]')].filter(s => !s.closest('.leaflet-container')).map(s => s.getAttribute('width'))"))
    vistos=set()
    for v in ('registrar','jornadas','registros','galeria'):
        pg.evaluate("SRP.app.mostrarVista('%s')" % v); pg.wait_for_timeout(500); vistos|=tam()
    ok(vistos<={'16','20','24'},'los iconos usan sólo tres tamaños —16, 20 y 24— en todas las vistas: %s' % sorted(vistos))
    ok(pg.evaluate("SRP.ICONOS.tamano(18)")==20 and pg.evaluate("SRP.ICONOS.tamano(34)")==24 and pg.evaluate("SRP.ICONOS.tamano('chico')")==16,'un número suelto se lleva al escalón más cercano')
    # Ficha de jornada: subtítulos, cuenta de puntos y la barra de saltos en teléfono
    pg.evaluate("SRP.app.mostrarVista('jornadas')"); pg.wait_for_timeout(500); pg.evaluate("SRP.jornadas.aplicarAtajo('todas')"); pg.wait_for_timeout(400)
    tarjeta=pg.locator('#lista-jornadas .jornada', has_text='Jornada de los pasos').first
    ok(tarjeta.locator('.jornada-estatus svg').count()==1 and tarjeta.locator('.insignia-jornada').count()==tarjeta.locator('.insignia-jornada svg').count() and tarjeta.locator('.jornada-completa').count()==tarjeta.locator('.jornada-completa svg').count(),'el estado y cada marca de la tarjeta llevan su icono: el color no va solo')
    tarjeta.locator('.jornada-boton').click(); pg.wait_for_timeout(700)
    n_pts=pg.locator('#jornada-lista .punto-jornada').count()
    ok([pg.inner_text(h) for h in ('#sec-jornada-mapa','#sec-jornada-conciliacion')]==['Mapa','Conciliación'] and pg.inner_text('#sec-jornada-puntos')=='Puntos (%d)' % n_pts,
       'la ficha tiene subtítulos: Mapa, Conciliación y Puntos (%d)' % n_pts)
    ok(pg.is_visible('#jornada-saltos') and pg.evaluate("getComputedStyle(document.getElementById('jornada-saltos')).position")=='sticky','en teléfono, una barra fija arriba salta a cada sección')
    pg.click('#jornada-saltos [data-salto=sec-jornada-puntos]'); pg.wait_for_timeout(700)
    ok(pg.evaluate("document.activeElement.id")=='sec-jornada-puntos' and pg.evaluate("document.getElementById('sec-jornada-puntos').getBoundingClientRect().top < 200"),'«Puntos» lleva a la lista y deja el foco en su subtítulo')
    ok(pg.locator('#jornada-resultado svg').count()==1,'el resultado de la conciliación también lleva el icono de su tono')
    pg.set_viewport_size({'width':1280,'height':900}); pg.wait_for_timeout(200)
    ok(pg.is_hidden('#jornada-saltos'),'en computadora la barra de saltos no hace falta y no aparece')
    pg.set_viewport_size({'width':360,'height':740}); pg.wait_for_timeout(300)
    altos=pg.evaluate("[...document.querySelectorAll('.barra-jornada .btn')].filter(b => !b.hidden).map(b => { const r = document.createRange(); r.selectNodeContents(b.querySelector('span') || b); return [b.textContent.trim(), Math.round(b.getBoundingClientRect().height), r.getClientRects().length, b.scrollWidth <= b.clientWidth]; })")
    ok(altos and all(h<=50 and n==1 and cabe for _,h,n,cabe in altos),'a 360 px los botones de la barra del pie caben en un renglón, sin cortar la etiqueta: %s' % altos)
    pg.set_viewport_size({'width':390,'height':844}); pg.wait_for_timeout(200)
    # Registros: anatomía común —qué, cuándo, estado, dónde—
    pg.evaluate("SRP.app.mostrarVista('registros')"); pg.wait_for_timeout(600)
    orden=pg.evaluate("(() => { const d = document.querySelector('#lista-registros .registro .registro-datos'); return [...d.children].filter(x => !x.hidden).map(x => x.className.split(' ')[0]); })()")
    ok(orden[:3]==['registro-especie','registro-meta','registro-lugar'] and set(orden[3:])<={'insignia-inst'} and pg.locator('#lista-registros .registro-lugar svg').count()>=1,
       'la tarjeta de Registros sigue la anatomía común: especie, cuándo, estado (folio y envío), dónde con su icono: %s' % orden)
    # Jornadas: la tarjeta de una cerrada dice el estado de su reporte, con icono
    pg.evaluate("SRP.app.mostrarVista('jornadas')"); pg.wait_for_timeout(600); pg.evaluate("SRP.jornadas.aplicarAtajo('todas')"); pg.wait_for_timeout(500)
    ir=pg.evaluate("[...document.querySelectorAll('#lista-jornadas .jornada')].filter(l => l.querySelector('.jornada-estatus[data-estatus=cerrada]')).map(l => [l.querySelectorAll('.insignia-reporte svg').length, l.querySelector('.jornada-avance-cifra').textContent.trim()])")
    ok(ir and all(x[0]<=1 for x in ir) and any(x[0]==1 for x in ir),'la tarjeta de una jornada cerrada con árboles dice el estado de su reporte, con icono: %s' % ir[:3])
    # Cambiar de jornada: icono de intercambio, no el mapa
    pg.evaluate("SRP.app.mostrarVista('registrar')"); pg.wait_for_timeout(500)
    if pg.is_visible('#btn-jornada-cambiar'):
        ok(pg.inner_text('#btn-jornada-cambiar').strip()=='Cambiar jornada' and pg.get_attribute('#btn-jornada-cambiar','aria-label') is None
           and 'M6.99 11L3 15' in pg.inner_html('#btn-jornada-cambiar'),'«Cambiar jornada» lleva el icono de intercambio y su nombre es el que se lee')
    # Estados vacíos: icono, frase y acción en los cuatro listados
    pg.evaluate("SRP.app.mostrarVista('jornadas')"); pg.wait_for_timeout(400)
    pg.evaluate("SRP.jornadas.filtro.dia='2020-01-01'; SRP.jornadas.diaAbierto=true; SRP.jornadas.pintarLista()"); pg.wait_for_timeout(400)
    ok(pg.locator('#jornadas-vacio .vacio-icono svg').count()==1 and pg.locator('#jornadas-vacio button[data-vacio=todas]').count()==1,'Jornadas vacío: icono, frase y «Ver todas»')
    pg.click('#jornadas-vacio button[data-vacio=todas]'); pg.wait_for_timeout(500)
    ok(pg.is_hidden('#jornadas-vacio') and pg.locator('#lista-jornadas .jornada').count()>=1,'y «Ver todas» saca del vacío')
    pg.evaluate("SRP.app.mostrarVista('galeria')"); pg.wait_for_timeout(500)
    pg.evaluate("SRP.galeria.filtro.dia='2020-01-01'; SRP.galeria.diaAbierto=true; SRP.galeria.pintar()"); pg.wait_for_timeout(500)
    ok(pg.locator('#galeria-vacio .vacio-icono svg').count()==1 and pg.locator('#galeria-vacio button[data-vacio]').count()==1,'Fotografías vacío: el mismo patrón, con su acción')
    pg.click('#galeria-vacio button[data-vacio]'); pg.wait_for_timeout(600)
    ok(pg.is_hidden('#galeria-vacio'),'y la acción lo resuelve')

    # ---------- TABLAS Y ACCESIBILIDAD ----------
    # Atajos de teclado en la captura
    iniciar_jornada(pg,'Jornada de los atajos',HOY)
    registrar(pg,'aile','ESP-0002')
    ok(pg.locator('.atajo-pista').count()==0 and pg.get_attribute('#especies-recientes .chip','data-n') is None and 'Control+Enter' in pg.get_attribute('#btn-revisar','aria-keyshortcuts'),
       'sin pista de atajos en pantalla ni números en las recientes; Ctrl+Enter sólo queda en aria-keyshortcuts')
    n0=pg.evaluate("async () => (await SRP.almacen.todos('plantaciones')).length")
    pg.click('#btn-ubicacion'); pg.wait_for_timeout(700)
    pg.focus('#campo-especie'); pg.keyboard.press('1'); pg.wait_for_timeout(200)
    ok(pg.evaluate("SRP.formulario.estado.especieId")!='ESP-0002' or pg.input_value('#campo-especie')=='1','no hay atajos numéricos: «1» con el buscador vacío no elige especie')
    pg.fill('#campo-especie',''); pg.click('#especies-recientes .chip'); pg.wait_for_timeout(200)
    pg.keyboard.press('Control+Enter'); pg.wait_for_timeout(900)
    ok(pg.is_visible('#dlg-resumen'),'Ctrl+Enter guarda; aquí el árbol cae en el mismo punto y abre la ficha de revisión por posible duplicado')
    pg.keyboard.press('Control+Enter'); pg.wait_for_timeout(900)
    n1=pg.evaluate("async () => (await SRP.almacen.todos('plantaciones')).length")
    ok(pg.is_hidden('#dlg-resumen') and n1==n0+1,'y con la ficha abierta, Ctrl+Enter la confirma: un árbol más (%d → %d)' % (n0,n1))
    # Guardar no espera al envío: en cuanto el árbol queda en el teléfono, el botón vuelve
    ctx.set_geolocation({'latitude':19.4335,'longitude':-99.1345})
    pg.click('#btn-ubicacion'); pg.wait_for_timeout(700); pg.click('#especies-recientes .chip'); pg.wait_for_timeout(150)
    pg.focus('#campo-comentarios'); pg.keyboard.press('Control+Enter'); pg.wait_for_timeout(500)
    if pg.is_visible('#dlg-resumen'): pg.keyboard.press('Control+Enter'); pg.wait_for_timeout(400)
    ok(pg.get_attribute('#btn-revisar','disabled') is None and pg.inner_text('#btn-revisar').strip()=='Guardar' and pg.get_attribute('#franja-guardado','data-envio')=='enviando',
       'al guardar, «Guardar» vuelve en seguida aunque el envío siga en curso: la franja dice «enviando…»: '+str(pg.get_attribute('#franja-guardado','data-envio')))
    pg.wait_for_timeout(1500); ctx.set_geolocation({'latitude':19.432,'longitude':-99.133})
    pg.fill('#campo-especie','a1'); pg.wait_for_timeout(100)
    ok(pg.input_value('#campo-especie')=='a1','con texto en el buscador, los números se escriben normal')
    pg.evaluate("SRP.formulario.limpiar()")
    # Tablas: encabezado fijo en computadora, columna ordenada visible, cuenta con inactivos
    pg.click('#btn-cuenta'); pg.click('#btn-cambiar-perfil'); pg.select_option('#sel-usuario-prueba','u-admin-1'); pg.click('#btn-entrar-prueba'); pg.wait_for_timeout(700)
    pg.set_viewport_size({'width':1280,'height':800}); pg.wait_for_timeout(200)
    pg.evaluate("SRP.app.mostrarVista('catalogos')"); pg.wait_for_timeout(600); pg.click('[data-tipo=especie]'); pg.wait_for_timeout(600)
    fijo=pg.evaluate("""() => { const c = document.querySelector('#tabla-catalogo').closest('.tabla-caja'); const th = document.querySelector('#tabla-catalogo thead th');
      c.scrollTop = 600; return Math.abs(th.getBoundingClientRect().top - c.getBoundingClientRect().top) < 2 && c.scrollTop > 0; }""")
    ok(fijo,'en computadora el encabezado de la tabla se queda arriba al desplazarse')
    pg.click('#tabla-catalogo thead th .th-orden >> nth=0'); pg.wait_for_timeout(300)
    th=pg.evaluate("(() => { const t = document.querySelector('#tabla-catalogo thead th'); return [t.getAttribute('aria-sort'), getComputedStyle(t).backgroundColor, getComputedStyle(document.querySelector('#tabla-catalogo thead th:nth-child(2)')).backgroundColor]; })()")
    ok(th[0]=='ascending' and th[1]=='rgb(27, 95, 170)' and th[2]!=th[1],'la columna ordenada se distingue: fondo de acento, las demás no: %s' % th)
    ok(re.search(r'^\d+ especies · \d+ inactivas?$', pg.inner_text('#cat-cuenta').strip()) is not None,'la cuenta dice cuántas hay y cuántas están inactivas: '+pg.inner_text('#cat-cuenta'))
    pg.evaluate("SRP.app.mostrarVista('usuarios')"); pg.wait_for_timeout(500)
    ok(re.search(r'usuarios · \d+ inactivos?$', pg.inner_text('#usr-cuenta').strip()) is not None,'y en Usuarios también: '+pg.inner_text('#usr-cuenta'))
    pg.set_viewport_size({'width':390,'height':844}); pg.wait_for_timeout(200)
    # Modo sol en etiquetas y cifras
    pg.evaluate("SRP.app.mostrarVista('jornadas')"); pg.wait_for_timeout(500); pg.evaluate("SRP.jornadas.aplicarAtajo('todas')"); pg.wait_for_timeout(400)
    pg.click('#btn-cuenta'); pg.click('#btn-contraste'); pg.wait_for_timeout(300)
    sol=pg.evaluate("(() => { const gi = getComputedStyle(document.querySelector('#lista-jornadas .jornada-estatus')); return [gi.borderTopWidth, gi.fontWeight]; })()")
    ok(sol==['2px','700'],'el modo sol también marca las etiquetas: borde de 2 px y negritas: %s' % sol)
    if pg.is_hidden('#btn-contraste'): pg.click('#btn-cuenta')   # el menú sigue abierto tras el interruptor
    pg.click('#btn-contraste'); pg.wait_for_timeout(300); pg.keyboard.press('Escape')

    # ---------- REGISTRAR JORNADA ----------
    pg.click('#btn-cuenta'); pg.click('#btn-cambiar-perfil'); pg.select_option('#sel-usuario-prueba','u-coord-1'); pg.click('#btn-entrar-prueba'); pg.wait_for_timeout(700)
    pg.evaluate("SRP.app.mostrarVista('registrar')"); pg.wait_for_timeout(500)
    if pg.is_hidden('#panel-iniciar-jornada'):
        pg.click('#btn-jornada-cambiar'); pg.wait_for_timeout(200); pg.click('#btn-cambiar-nueva'); pg.wait_for_timeout(300)
    panel=pg.inner_text('#panel-iniciar-jornada')
    ok(pg.inner_text('#titulo-iniciar-jornada')=='Registrar jornada' and 'Registre los datos' not in panel and 'son obligatorios' not in panel and 'La gente trabaja' not in panel,
       'el panel se llama «Registrar jornada», sin párrafo de presentación ni línea de obligatorios')
    ok(pg.get_attribute('#ini-nombre','placeholder')=='p. ej. Parque Los Pericos' and pg.locator('#ini-nombre-ayuda').count()==0,
       'el nombre lleva su ejemplo dentro del campo, sin repetirlo debajo')
    ok(pg.inner_text('label[for=ini-ubicacion]')=='Dirección de la jornada' and pg.inner_text('label[for=ej-ubicacion]')=='Dirección de la jornada','«Ubicación de la jornada» pasa a «Dirección de la jornada», también al editarla')
    # Coordenadas a mano, como en «Registrar árbol»
    ok(pg.locator('#ini-detalles-coord').count()==1 and not pg.evaluate("document.getElementById('ini-detalles-coord').open"),'bajo «Detectar ubicación» está «Capturar coordenadas a mano», plegado')
    pg.click('#ini-detalles-coord summary'); pg.wait_for_timeout(150)
    pg.fill('#ini-coord-lat','hola'); pg.fill('#ini-coord-lng','-99.13'); pg.click('#btn-ini-coord-aplicar'); pg.wait_for_timeout(150)
    ok('Escriba la latitud y la longitud' in pg.inner_text('#ini-detectado') and pg.is_hidden('#ini-lugar'),'sin números válidos lo dice y no coloca nada')
    pg.fill('#ini-coord-lat','20.6'); pg.fill('#ini-coord-lng','-100.4'); pg.click('#btn-ini-coord-aplicar'); pg.wait_for_timeout(150)
    ok('fuera de la Ciudad de México' in pg.inner_text('#ini-detectado') and pg.is_hidden('#ini-lugar'),'fuera de la CDMX lo rechaza')
    pg.fill('#ini-coord-lat','19,4326'); pg.fill('#ini-coord-lng','-99.1332'); pg.click('#btn-ini-coord-aplicar'); pg.wait_for_timeout(200)
    ok(pg.inner_text('#ini-lugar').startswith('Cuauhtémoc') and 'a mano' in pg.inner_text('#ini-detectado') and 'Detectar de nuevo' in pg.inner_text('#btn-ini-detectar'),
       'con coordenadas válidas (también con coma decimal) deriva alcaldía y colonia como el GPS')
    pg.fill('#ini-nombre','Jornada sin señal'); pg.select_option('#ini-programa','p-refor'); pg.fill('#ini-meta','4'); pg.click('#btn-ini-hoy')
    pg.click('#btn-iniciar-jornada'); pg.wait_for_timeout(700)
    man=pg.evaluate("async () => { const j = (await SRP.almacen.todos('jornadas')).find(x => x.nombre === 'Jornada sin señal'); return j && [j.lat, j.lng, j.punto_origen, j.gps_precision_m, j.alcaldia]; }")
    ok(man==[19.4326,-99.1332,'manual',None,'Cuauhtémoc'],'la jornada guarda el punto escrito con origen «manual» y sin precisión: %s' % man)
    # Sin señal, el desplegable de coordenadas se abre solo
    pg.click('#btn-jornada-cambiar'); pg.wait_for_timeout(200); pg.click('#btn-cambiar-nueva'); pg.wait_for_timeout(300)
    ok(not pg.evaluate("document.getElementById('ini-detalles-coord').open") and pg.input_value('#ini-coord-lat')=='','al volver al panel, las coordenadas escritas se limpian')
    ctx.clear_permissions(); pg.click('#btn-ini-detectar'); pg.wait_for_timeout(700)
    ok(pg.evaluate("document.getElementById('ini-detalles-coord').open") and 'coordenadas a mano' in pg.inner_text('#ini-detectado'),'sin permiso o sin señal, «Capturar coordenadas a mano» se abre solo y el aviso lo sugiere')
    ctx.grant_permissions(['geolocation'])
    pg.click('#btn-iniciar-cancelar'); pg.wait_for_timeout(300)

    # ---------- REVISIÓN DE LA FICHA ----------
    # Jornada cerrada con un solo punto, de precisión baja (±95 m): una captura de campo. Con más de ±100 el árbol ya no se coloca (D364)
    iniciar_jornada(pg,'Jornada de un punto',HOY)
    ctx.set_geolocation({'latitude':19.4331,'longitude':-99.1341,'accuracy':95})
    pg.click('#btn-ubicacion'); pg.wait_for_timeout(800); pg.fill('#campo-especie','ahuehu'); pg.wait_for_timeout(200)
    pg.dispatch_event('.combo-opcion[data-id="ESP-0070"]','mousedown'); pg.wait_for_timeout(150)
    pg.click('#form-plantacion button[type=submit]'); pg.wait_for_timeout(900)
    if pg.is_visible('#dlg-resumen'): pg.click('#btn-resumen-guardar'); pg.wait_for_timeout(800)
    ctx.set_geolocation({'latitude':19.432,'longitude':-99.133})
    pg.click('#btn-jornada-cerrar'); pg.wait_for_timeout(300); pg.click('#btn-confirmar-si'); pg.wait_for_timeout(1500)
    txt=pg.inner_text('#jornada-resultado')
    ok('hay 1 punto.' in txt and 'Queda 1 punto por revisar.' in txt and '1 puntos' not in txt and 'Quedan 1' not in txt,'la conciliación concuerda en número: «hay 1 punto», «Queda 1 punto por revisar»: '+txt)
    alt=pg.evaluate("['btn-jornada-estado','btn-jornada-editar'].map(id => Math.round(document.getElementById(id).getBoundingClientRect().height))")
    ok(alt[0]==alt[1]==40,'«Reabrir jornada» y «Editar jornada» tienen la misma altura (antes 40 y 52 px): %s' % alt)
    ok('L 15 8 L 15 6' in pg.inner_html('#btn-jornada-estado') and 'M3 17.25' not in pg.inner_html('#btn-jornada-estado'),
       '«Reabrir jornada» lleva el candado abierto; el lápiz queda sólo para «Editar jornada»')
    uno=pg.evaluate("(() => { const r = { id: 'x1', lat: 19.43, lng: -99.13, punto_origen: 'gps', gps_precision_m: 5, especie_id: 'ESP-0002', programa_id: 'p-refor', cabo_id: SRP.sesion.usuario.id }; const m = SRP.reportes.modelo([r], { arboles_previstos: 1, nombre: 'Uno' }, SRP.util.fechaHoy(), null); return [m.cifras[0].texto, m.cifras[3].texto, m.cifras[2].valor]; })()")
    ok(uno==['árbol plantado','especie','100 %'],'en el reporte, «1 árbol plantado» y «1 especie», no «1 árboles»: %s' % uno)

    # ---------- SISTEMA DE ANCHO EN TABLETA Y COMPUTADORA ----------
    # Teléfono: la ficha sigue en una columna (el uso principal no cambia)
    pg.set_viewport_size({'width':390,'height':844}); pg.wait_for_timeout(300)
    tel=pg.evaluate("""() => ({ cuerpo: getComputedStyle(document.getElementById('ficha-cuerpo')).display, fija: getComputedStyle(document.getElementById('ficha-col-mapa')).position,
        detalle: getComputedStyle(document.getElementById('jornada-detalle')).display })""")
    ok(tel=={'cuerpo':'block','fija':'static','detalle':'block'},'en teléfono la ficha sigue en una columna: mapa, conciliación y puntos uno bajo otro: %s' % tel)
    # Computadora: ficha en dos columnas, mapa fijo, pasos y botones en un renglón, barra en un renglón
    pg.set_viewport_size({'width':1280,'height':800}); pg.wait_for_timeout(500)
    fic=pg.evaluate("""() => { const m=document.getElementById('jornada-mapa').getBoundingClientRect(), l=document.getElementById('ficha-col-lista').getBoundingClientRect(),
        c=document.getElementById('ficha-col-mapa').getBoundingClientRect(), p=document.getElementById('jornada-pasos').getBoundingClientRect(), a=document.querySelector('.jornada-acciones-cab').getBoundingClientRect();
        return { lado: l.left >= m.right, arriba: Math.abs(l.top - c.top) < 4, fija: getComputedStyle(document.getElementById('ficha-col-mapa')).position,
                 renglon: Math.abs((p.top + p.bottom) / 2 - (a.top + a.bottom) / 2) < 14 && a.left > p.left }; }""")
    ok(fic=={'lado':True,'arriba':True,'fija':'sticky','renglon':True},'en computadora la ficha va en dos columnas: mapa fijo a la izquierda, conciliación y puntos a la derecha; pasos y botones en un renglón: %s' % fic)
    bar=pg.evaluate("""() => { const bs=[...document.querySelectorAll('.barra-jornada .btn')].filter(b => !b.hidden && b.offsetParent).map(b => b.getBoundingClientRect());
        const s=document.getElementById('jornada-siguiente').getBoundingClientRect();
        const conTexto = s.width > 0;   // el renglón «Siguiente» sólo sale cuando agrega algo
        return { un_renglon: bs.every(b => Math.abs(b.top - bs[0].top) < 2) && (!conTexto || Math.abs(s.top + s.height / 2 - (bs[0].top + bs[0].height / 2)) < 16), texto_izq: !conTexto || s.right <= bs[0].left + 1, n: bs.length }; }""")
    ok(bar['un_renglon'] and bar['texto_izq'] and bar['n']>=1,'la barra del pie de la ficha: qué sigue a la izquierda y los botones a la derecha, en un renglón: %s' % bar)
    # Todas las vistas arrancan en el mismo borde y ninguna se centra
    bordes={}
    for v, h in (('jornadas','titulo-jornadas'),('registros','titulo-registros')):
        pg.evaluate("SRP.app.mostrarVista('%s')" % v); pg.wait_for_timeout(400)
        if v == 'jornadas' and pg.is_visible('#jornada-detalle'): pg.click('#btn-jornada-volver'); pg.wait_for_timeout(400)
        bordes[v]=pg.evaluate("Math.round(document.getElementById('%s').getBoundingClientRect().left)" % h)
    ok(len(set(bordes.values()))==1,'Jornadas y Registros arrancan en el mismo borde izquierdo: %s' % bordes)
    # Listas en rejilla de dos columnas en computadora, una en teléfono
    pg.evaluate("SRP.app.mostrarVista('jornadas')"); pg.wait_for_timeout(300); pg.evaluate("SRP.jornadas.aplicarAtajo('todas')"); pg.wait_for_timeout(500)
    col=lambda sel: pg.evaluate("getComputedStyle(document.querySelector('%s')).gridTemplateColumns.split(' ').length" % sel)
    cj=col('#lista-jornadas'); ancho_lista=pg.evaluate("Math.round(document.getElementById('lista-jornadas').getBoundingClientRect().width)")
    pg.evaluate("SRP.app.mostrarVista('registros')"); pg.wait_for_timeout(400); cr=col('#lista-registros')
    ok((cj,cr)==(2,2) and ancho_lista > 1000,'en computadora jornadas y registros van en tarjetas de dos en dos, a todo lo ancho: %s, %d px' % ((cj,cr),ancho_lista))
    pg.set_viewport_size({'width':390,'height':844}); pg.wait_for_timeout(300)
    ok(col('#lista-registros')==1,'en teléfono, una tarjeta por renglón')
    # Nuevo registro: panel de la jornada activa ordenado en tableta y computadora
    for ancho in (820, 1280):
        pg.set_viewport_size({'width':ancho,'height':900}); pg.wait_for_timeout(300)
        if ancho == 820: iniciar_jornada(pg,'Jornada de escritorio',HOY)
        else: pg.evaluate("SRP.app.mostrarVista('registrar')"); pg.wait_for_timeout(400)
        fr=pg.evaluate("""() => { const r=id => document.getElementById(id).getBoundingClientRect();
            const rot=r('franja-jornada-rotulo'), tx=r('franja-jornada-texto'), ce=r('btn-jornada-cerrar'), fr=r('franja-jornada'), ti=r('titulo-arbol'), co=r('registrar-columnas');
            return { rotulo_solo: rot.bottom <= tx.top + 1, cerrar_un_renglon: ce.height <= 44, botones_der: ce.right > fr.right - 40,
                     mismo_borde: Math.abs(fr.left - ti.left) < 2 && Math.abs(fr.left - co.left) < 2 }; }""")
        ok(fr=={'rotulo_solo':True,'cerrar_un_renglon':True,'botones_der':True,'mismo_borde':True},
           'a %d px el panel de la jornada lleva «Jornada activa» solo en su renglón, «Cerrar jornada» en una línea a la derecha, y panel, título y formulario en el mismo borde: %s' % (ancho, fr))
    gu=pg.evaluate("(() => { const b=document.getElementById('btn-revisar').getBoundingClientRect(), f=document.getElementById('form-plantacion').getBoundingClientRect(); return b.width >= f.width - 2; })()")
    ok(gu,'en computadora «Guardar» ocupa la columna de orilla a orilla')
    una=pg.evaluate("(() => { const u=document.querySelector('.registrar-ubicacion').getBoundingClientRect(), f=document.getElementById('form-plantacion').getBoundingClientRect(), v=document.getElementById('vista-registrar').getBoundingClientRect(), b=getComputedStyle(document.querySelector('.barra-guardar')); return { debajo: f.top >= u.bottom - 1, mismoAncho: Math.abs(u.width - f.width) < 2, centrada: Math.abs((v.left + v.right) / 2 - window.innerWidth / 2) < 12, ancho: Math.round(v.width), fija: b.position }; })()")
    ok(una['debajo'] and una['mismoAncho'] and una['centrada'] and 600 < una['ancho'] <= 820 and una['fija']=='sticky','en computadora Nuevo registro va en una columna centrada: los campos debajo del mapa, del mismo ancho, y «Guardar» fijo al pie: %s' % una)
    # Registrar jornada: una columna, el lugar arriba y el plan debajo
    pg.click('#btn-jornada-cambiar'); pg.wait_for_timeout(200); pg.click('#btn-cambiar-nueva'); pg.wait_for_timeout(300)
    ini=pg.evaluate("""() => { const a=document.querySelector('.ini-col-lugar').getBoundingClientRect(), b=document.querySelector('.ini-col-plan').getBoundingClientRect(), p=document.getElementById('panel-iniciar-jornada').getBoundingClientRect();
        return { una: b.top >= a.bottom - 1 && Math.abs(a.left - b.left) < 2 && Math.abs(a.width - b.width) < 2, ancho: Math.round(p.width), boton: document.getElementById('btn-iniciar-jornada').getBoundingClientRect().top >= b.top }; }""")
    ok(ini['una'] and 600 < ini['ancho'] <= 820 and ini['boton'],'en computadora «Registrar jornada» va en una columna: el lugar arriba; programa, meta, fecha y botón debajo: %s' % ini)
    pg.set_viewport_size({'width':390,'height':844}); pg.wait_for_timeout(300)
    ini=pg.evaluate("""() => { const a=document.querySelector('.ini-col-lugar').getBoundingClientRect(), b=document.querySelector('.ini-col-plan').getBoundingClientRect(); return b.top >= a.bottom - 1; }""")
    ok(ini,'en teléfono los mismos campos siguen uno bajo otro')
    pg.click('#btn-iniciar-cancelar'); pg.wait_for_timeout(300)
    # El mapa de la ficha no esconde puntos bajo los botones de acercar
    pg.click('#btn-ubicacion'); pg.wait_for_timeout(700); pg.fill('#campo-especie','aile'); pg.wait_for_timeout(200)
    pg.dispatch_event('.combo-opcion[data-id="ESP-0002"]','mousedown'); pg.wait_for_timeout(150); pg.click('#form-plantacion button[type=submit]'); pg.wait_for_timeout(900)
    if pg.is_visible('#dlg-resumen'): pg.click('#btn-resumen-guardar'); pg.wait_for_timeout(700)
    ctx.set_geolocation({'latitude':19.4345,'longitude':-99.1362}); pg.click('#btn-ubicacion'); pg.wait_for_timeout(700); pg.fill('#campo-especie','ahuehu'); pg.wait_for_timeout(200)
    pg.dispatch_event('.combo-opcion[data-id="ESP-0070"]','mousedown'); pg.wait_for_timeout(150); pg.click('#form-plantacion button[type=submit]'); pg.wait_for_timeout(900)
    if pg.is_visible('#dlg-resumen'): pg.click('#btn-resumen-guardar'); pg.wait_for_timeout(700)
    ctx.set_geolocation({'latitude':19.432,'longitude':-99.133})
    pg.evaluate("SRP.app.mostrarVista('jornadas')"); pg.wait_for_timeout(400); pg.evaluate("SRP.jornadas.aplicarAtajo('todas')"); pg.wait_for_timeout(400)
    pg.locator('#lista-jornadas .jornada', has_text='Jornada de escritorio').locator('.jornada-boton').click(); pg.wait_for_timeout(1200)
    tapa=pg.evaluate("""() => { const z=document.querySelector('#jornada-mapa .leaflet-control-zoom').getBoundingClientRect();
        return [...document.querySelectorAll('#jornada-mapa .leaflet-marker-icon')].filter(m => { const r=m.getBoundingClientRect(); return r.left < z.right && r.top < z.bottom && r.right > z.left && r.bottom > z.top; }).length; }""")
    ok(tapa==0,'en la ficha ningún punto queda bajo los botones de acercar: el encuadre deja margen arriba a la izquierda')

    # ---------- LOS PASOS COMO INDICADOR DE AVANCE ----------
    # Se arma una tira aparte con un estado fijo (dos hechos, «Revisar» actual) para medirla
    pas=pg.evaluate("""() => { const ol=document.createElement('ol'); ol.className='pasos'; document.getElementById('jornada-detalle').prepend(ol);
        ol.innerHTML=SRP.jornadas.htmlPasos({ hecho: { registrar: true, cerrar: false, revisar: false }, actual: 'cerrar' });
        const li=[...ol.children], m=li.map(l => l.querySelector('.paso-marca')), g=(x, q) => getComputedStyle(x, q);
        const r=li.map(l => l.getBoundingClientRect()), mr=m.map(x => x.getBoundingClientRect()), t=li.map(l => l.querySelector('.paso-texto').getBoundingClientRect());
        const out={ circulos: m.every(x => g(x).borderRadius === '50%' && Math.abs(x.offsetWidth - x.offsetHeight) < 1),
          sin_pildora: li.every(l => g(l).borderTopStyle === 'none' && g(l).backgroundColor === 'rgba(0, 0, 0, 0)'),
          un_renglon: r.every(x => Math.abs(x.top - r[0].top) < 1), nombre_abajo: t.every((x, i) => x.top >= mr[i].bottom - 1),
          actual: g(m[1]).backgroundColor, palomita: !!m[0].querySelector('svg') && !m[1].querySelector('svg') && !m[2].querySelector('svg'),
          numero: g(m[2], '::before').content, tramos: [1, 2].map(i => g(li[i], '::before').backgroundColor),
          lector: ol.innerText.replace(/\\s+/g, ' ').trim() };
        ol.remove(); return out; }""")
    ok(pas['circulos'] and pas['sin_pildora'] and pas['un_renglon'] and pas['nombre_abajo'],
       'los pasos no parecen fichas de filtro: un círculo por paso en un renglón y el nombre debajo, sin borde de píldora: %s' % {k: pas[k] for k in ('circulos','sin_pildora','un_renglon','nombre_abajo')})
    ok(pas['actual']=='rgb(27, 95, 170)' and pas['palomita'] and 'counter(paso)' in pas['numero'],
       'el actual va relleno en acento, los hechos con palomita y el que falta con su número: %s, %s' % (pas['actual'], pas['numero']))
    ok(pas['tramos'][0]=='rgb(30, 122, 70)' and pas['tramos'][1]!='rgb(30, 122, 70)',
       'el tramo que sale de un paso hecho va en verde; después del actual, en gris: %s' % pas['tramos'])
    ok(not any(c.isdigit() for c in pas['lector']) and 'Cerrar (paso actual)' in pas['lector'],
       'el lector de pantalla oye los nombres y su estado, sin los números de los círculos: «%s»' % pas['lector'])

    # ---------- «HOY» CON EL AÑO EN DOS CIFRAS ----------
    pg.set_viewport_size({'width':390,'height':844}); pg.wait_for_timeout(300)
    chips={}
    for v, c in (('registros','chip-hoy'),('jornadas','jornada-chip-hoy')):
        pg.evaluate("SRP.app.mostrarVista('%s')" % v); pg.wait_for_timeout(400)
        if v == 'jornadas' and pg.is_visible('#jornada-detalle'): pg.click('#btn-jornada-volver'); pg.wait_for_timeout(300)
        abrir_filtros(pg)
        chips[v]=pg.evaluate("""(() => { const s=document.querySelector('#%s .chip-sub'); const lh=parseFloat(getComputedStyle(s).lineHeight) || 16;
            return [s.textContent, s.getBoundingClientRect().height <= lh * 1.5]; })()""" % c)
    ok(all(t==HOY_CHIP and un for t, un in chips.values()),'en Registros y Jornadas «Hoy» dice %s en un solo renglón, sin partir el año: %s' % (HOY_CHIP, chips))
    ok(pg.evaluate("SRP.util.formatearFecha('2026-09-24')")=='24-SEP-2026','el resto de las fechas conserva el año completo')

    # ---------- BLINDAJE DE LOS DATOS EN EL TELÉFONO ----------
    pg.set_viewport_size({'width':390,'height':844}); pg.wait_for_timeout(200)
    cuenta=lambda: pg.evaluate("async () => { const n = async a => (await SRP.almacen.todos(a)).length; return [await n('plantaciones'), await n('jornadas'), await n('usuarios')]; }")
    antes=cuenta()
    # Un sello de datos nuevo (versión nueva) o perdido ya no vacía el teléfono si hay capturas
    pg.evaluate("() => { localStorage.setItem(SRP.CONFIG.CLAVE_SELLO, 'sello-viejo'); }"); pg.reload(); pg.wait_for_timeout(1500)
    d1=cuenta(); a1=pg.evaluate("SRP.almacen.arranque")
    pg.evaluate("() => { localStorage.removeItem(SRP.CONFIG.CLAVE_SELLO); }"); pg.reload(); pg.wait_for_timeout(1500)
    d2=cuenta(); a2=pg.evaluate("SRP.almacen.arranque")
    ok(antes[0]>0 and d1==antes and d2==antes and a1=='conservado' and a2=='conservado',
       'un sello de datos nuevo o perdido no borra lo capturado: árboles, jornadas y cuentas se conservan: %s → %s → %s' % (antes,d1,d2))
    # Una base de una versión posterior se rehace conservando lo que tenía
    pg.evaluate("""async () => { SRP.almacen.db.close(); await new Promise((ok, no) => { const r = indexedDB.open(SRP.CONFIG.DB_NOMBRE, SRP.CONFIG.DB_VERSION + 1);
        r.onupgradeneeded = () => {}; r.onsuccess = () => { r.result.close(); ok(); }; r.onerror = () => no(r.error); }); }""")
    pg.reload(); pg.wait_for_timeout(1800)
    d3=cuenta(); c3=pg.evaluate("SRP.almacen.conservados")
    ok(d3==antes and pg.evaluate("SRP.almacen.db.version")==pg.evaluate("SRP.CONFIG.DB_VERSION") and c3 and c3['arboles']==antes[0],
       'una base de versión posterior se rehace conservando todo y lo avisa: %s, %s' % (d3, c3))
    # Sin nada capturado, el sello nuevo sí vuelve a cargar los datos de ejemplo (teléfono nuevo)
    ctx9=b.new_context(viewport={'width':390,'height':844}); pg9=ctx9.new_page(); pg9.goto(BASE); pg9.wait_for_timeout(1200)
    a9=pg9.evaluate("SRP.almacen.arranque")
    pg9.evaluate("() => { localStorage.setItem(SRP.CONFIG.CLAVE_SELLO, 'sello-viejo'); }"); pg9.reload(); pg9.wait_for_timeout(1500)
    ok(a9=='sembrado' and pg9.evaluate("SRP.almacen.arranque")=='resembrado' and 'cuentas y los catálogos' in pg9.inner_text('#aviso'),
       'en un teléfono sin capturas, el sello nuevo recarga cuentas y catálogos y lo dice')
    ctx9.close()
    # Almacenamiento protegido: se pide al guardar un árbol
    pg.evaluate("() => { window.__persist = 0; navigator.storage.persist = async () => { window.__persist++; return true; }; navigator.storage.persisted = async () => window.__persist > 0; }")
    registrar(pg,'aile','ESP-0002')
    ok(pg.evaluate("window.__persist")>=1,'al guardar un árbol se pide al navegador que no borre lo guardado (storage.persist)')
    pg.click('#conexion'); pg.wait_for_timeout(400)
    est=pg.inner_text('#dlg-senal'); guia=est
    ok('Protegido' not in est and 'Abre sin señal' not in est and 'Espacio usado' not in est and 'respaldo' not in guia.lower() and 'No borre los datos del navegador' in guia,
       'la guía «¿Qué hacer sin internet?» no enseña protección, espacio ni si abre sin señal, ni habla de respaldos')
    pg.click('#btn-senal-cerrar'); pg.wait_for_timeout(200)
    # Al cerrar la jornada no se recuerda ningún respaldo
    pg.evaluate("SRP.app.mostrarVista('registrar')"); pg.wait_for_timeout(300)
    pg.click('#btn-jornada-cerrar'); pg.wait_for_timeout(400)
    nota=pg.inner_text('#dlg-confirmar-nota')
    ok('respaldo' not in nota.lower() and 'de todos modos' in nota,'al cerrar la jornada, la confirmación no pide guardar un respaldo: '+nota)
    pg.click('#btn-confirmar-no'); pg.wait_for_timeout(200)
    # Espacio lleno: las acciones que escriben lo dicen con palabras
    pg.evaluate("() => { window.__guardar = SRP.almacen.guardarConBitacora; SRP.almacen.guardarConBitacora = () => Promise.reject(new DOMException('lleno', 'QuotaExceededError')); }")
    # (con la cuenta de coordinación: una acción que le está permitida)
    pg.evaluate("() => { SRP.activa.cambiarEstatus(SRP.activa.jornada, SRP.activa.jornada.estatus).catch(() => {}); }"); pg.wait_for_timeout(300)
    ok('No se pudo cambiar el estado de la jornada: el teléfono se quedó sin espacio' in pg.inner_text('#aviso'),'una acción que falla por espacio lo dice: '+pg.inner_text('#aviso'))
    pg.click('#btn-ubicacion'); pg.wait_for_timeout(700); pg.fill('#campo-especie','aile'); pg.wait_for_timeout(200)
    pg.dispatch_event('.combo-opcion[data-id="ESP-0002"]','mousedown'); pg.wait_for_timeout(150)
    pg.click('#form-plantacion button[type=submit]'); pg.wait_for_timeout(700)
    if pg.is_visible('#dlg-resumen'): pg.click('#btn-resumen-guardar'); pg.wait_for_timeout(500)
    av=pg.inner_text('#aviso')
    ok('No se pudo guardar el árbol: el teléfono se quedó sin espacio' in av and 'Sus datos siguen en pantalla' in av and ': .' not in av and pg.evaluate("SRP.formulario.estado.especieId")=='ESP-0002',
       'guardar un árbol con el espacio lleno lo dice y conserva lo capturado (antes: «No se pudo guardar: .»): '+av)
    pg.evaluate("() => { SRP.almacen.guardarConBitacora = window.__guardar; }")
    if pg.is_visible('#dlg-resumen'): pg.click('#btn-resumen-cerrar'); pg.wait_for_timeout(200)
    pg.evaluate("SRP.formulario.limpiar()")
    prot=pg.evaluate("""() => [['catalogos','guardar'],['catalogos','cambiarEstado'],['catalogos','eliminar'],['usuarios','guardar'],['usuarios','cambiarEstado'],['usuarios','eliminar'],
        ['activa','iniciarJornada'],['activa','cambiarEstatus'],['jornadas','mover'],['jornadas','guardarEnJornada'],['jornadas','guardarEdicion'],['jornadas','eliminarJornada'],
        ['jornadas','marcarRevisado'],['registros','eliminar'],['registros','restaurar'],['reportes','aceptar'],['folio','emitirPendientes']]
        .filter(([m, f]) => !(SRP[m][f] && SRP[m][f].protegido)).map(x => x.join('.'))""")
    ok(prot==[],'las 17 acciones que escriben en el teléfono avisan si fallan: sin protección %s' % prot)
    # El PDF que falla no se queda en «Generando reporte…»
    pg.evaluate("() => { window.__generar = SRP.reportes.generar; SRP.reportes.generar = async () => { throw new Error('falla simulada del PDF'); }; SRP.reportes.vistaPrevia = { registros: [], cierre: {}, fecha: '', jornada: {} }; document.getElementById('btn-previa-generar').click(); }")
    pg.wait_for_timeout(400)
    ok('No se pudo generar el reporte' in pg.inner_text('#aviso') and pg.get_attribute('#principal','aria-busy') is None,'si el PDF falla, se dice y la pantalla deja de estar ocupada: '+pg.inner_text('#aviso'))
    pg.evaluate("() => { SRP.reportes.generar = window.__generar; SRP.reportes.vistaPrevia = null; }")
    # Red de seguridad: un fallo fuera de las acciones también se dice
    pg.evaluate("() => { setTimeout(() => Promise.reject(new Error('red de seguridad (prueba)')), 0); }"); pg.wait_for_timeout(400)
    ok('No se pudo completar la última acción' in pg.inner_text('#aviso'),'un fallo inesperado se avisa en pantalla y sigue en la consola para diagnosticarlo')
    errores[:]=[e for e in errores if 'red de seguridad (prueba)' not in e and 'falla simulada del PDF' not in e and 'lleno' not in e]
    # La × de la franja «Guardado» no lanza un error
    registrar(pg,'aile','ESP-0002')
    n0=len(errores)
    pg.click('#btn-guardado-cerrar'); pg.wait_for_timeout(300)
    ok(pg.is_hidden('#franja-guardado') and len(errores)==n0,'la × de la franja «Guardado» la oculta sin lanzar un error (antes: TypeError en cada toque)')

    # ---------- SEGURIDAD ----------
    csp=pg.evaluate("(document.querySelector('meta[http-equiv=\"Content-Security-Policy\"]') || {}).content || ''")
    ok("script-src 'self'" in csp and 'unsafe-inline' not in csp and "object-src 'none'" in csp and pg.evaluate("(document.querySelector('meta[name=referrer]') || {}).content")=='no-referrer',
       'la página declara su política de seguridad: sólo código propio, sin scripts en línea, y no dice desde dónde pide el mapa')
    # Defensa en profundidad: aunque un registro con id y foto maliciosos llegara a la base (p. ej. por sincronización en Fase 2), no se ejecuta
    base_p, base_j = pg.evaluate("async () => { const p = (await SRP.almacen.todos('plantaciones')).find(x => x.estatus === 'activo' && x.especie_id); return [p, await SRP.almacen.uno('jornadas', p.jornada_id)]; }")
    ctx10=b.new_context(viewport={'width':390,'height':844}); pg10=ctx10.new_page(); err10=[]
    pg10.on('pageerror', lambda e: err10.append(str(e))); pg10.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err10.append(m.text))
    pg10.goto(BASE); pg10.wait_for_timeout(1200)
    pg10.select_option('#sel-usuario-prueba','u-cabo-1'); pg10.click('#btn-entrar-prueba'); pg10.wait_for_timeout(600)
    pg10.evaluate("""async ([p, j]) => { j = Object.assign({}, j, { id: 'jr-b90', cabo_id: 'u-cabo-1', encargado_id: null, puntos_revisados: [] });
        p = Object.assign({}, p, { id: 'x"><img src=x onerror=window.__xss=3>', cabo_id: 'u-cabo-1', jornada_id: 'jr-b90', editado_por_id: null,
          foto_base64: 'data:image/jpeg;base64,AAAA" onerror="window.__xss=4', foto_id: 'f1' });
        const tx = SRP.almacen.db.transaction(['plantaciones', 'jornadas'], 'readwrite'); tx.objectStore('jornadas').put(j); tx.objectStore('plantaciones').put(p);
        await new Promise(r => tx.oncomplete = r); }""", [base_p, base_j])
    pg10.evaluate("SRP.app.mostrarVista('registros')"); pg10.wait_for_timeout(700)
    dx=pg10.evaluate("""() => ({ xss: window.__xss === undefined ? null : window.__xss, ids: [...document.querySelectorAll('#lista-registros .registro')].map(li => li.dataset.id),
        imgs: document.querySelectorAll('#lista-registros img[onerror]').length })""")
    ok(dx['xss'] is None and 'x"><img src=x onerror=window.__xss=3>' in dx['ids'] and dx['imgs']==0,'un id o una foto con código ya guardados se pintan como texto: el id queda entero en su atributo y la foto no se usa: %s' % dx)
    ok(not [e for e in err10 if 'Content Security Policy' in e or 'Refused' in e],'y la política de seguridad no tuvo nada que bloquear: el escapado ya lo resolvió')
    ctx10.close()
    # Modo de prueba apagado: el acceso simulado no abre con cualquier contraseña
    fuera=pg.evaluate("() => { SRP.CONFIG.ES_FICTICIO = false; const r = SRP.sesion.autenticar('cabo@ejemplo.local'); SRP.CONFIG.ES_FICTICIO = true; return r; }")
    ok(fuera['ok'] is False and 'El acceso simulado no abre con datos reales' in fuera['motivo'],'con ES_FICTICIO apagado, el acceso simulado no abre: '+fuera['motivo'])

    # ---------- INTEGRIDAD ----------
    # Revisión de integridad sobre lo capturado en toda la prueba, no sobre la base recién sembrada:
    # toda referencia existe, cada árbol tiene la fecha y el programa de su jornada y cada marca de
    # revisado es de un árbol de esa jornada
    INTEGRIDAD="""async () => {
      const T = {}; for (const t of SRP.almacen.ALMACENES.filter(x => x !== 'bitacora')) T[t] = await SRP.almacen.todos(t);
      const existentes = Object.fromEntries(Object.entries(T).map(([t, f]) => [t, new Set(f.map(x => x.id))]));
      const fallas = [];
      for (const [t, filas] of Object.entries(T)) for (const f of filas) {
        const rotas = SRP.ESQUEMA.tablas[t].filter(([c, , , , ref]) => ref && f[c] != null && !Array.isArray(f[c]) && !(existentes[ref] && existentes[ref].has(f[c]))).map(x => x[0]);
        if (rotas.length) fallas.push(t + ':' + f.id + ':' + rotas.join(','));
      }
      const jor = Object.fromEntries(T.jornadas.map(j => [j.id, j]));
      for (const r of T.plantaciones) { const j = jor[r.jornada_id]; if (j && (r.programa_id !== j.programa_id || r.fecha_plantacion !== j.fecha)) fallas.push('hereda:' + r.id); }
      for (const j of T.jornadas) for (const id of (j.puntos_revisados || [])) { const r = T.plantaciones.find(x => x.id === id); if (!r || r.jornada_id !== j.id) fallas.push('revisado:' + j.nombre + ':' + id); }
      return { fallas, arboles: T.plantaciones.length, jornadas: T.jornadas.length };
    }"""
    integ=pg.evaluate(INTEGRIDAD)
    ok(not integ['fallas'],'lo capturado en toda la prueba está íntegro: referencias, fecha y programa de la jornada, marcas de revisado: %s' % integ)

    ctx11=b.new_context(viewport={'width':390,'height':844},geolocation={'latitude':19.432,'longitude':-99.133},permissions=['geolocation'])
    pg11=ctx11.new_page(); err11=[]
    pg11.on('pageerror', lambda e: err11.append(str(e))); pg11.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err11.append(m.text))
    pg11.goto(BASE); pg11.wait_for_timeout(1200)
    def entrar11(uid):
        if not pg11.is_visible('#sel-usuario-prueba'):
            pg11.click('#btn-cuenta'); pg11.click('#btn-cambiar-perfil'); pg11.wait_for_timeout(200)
        entrar_como(pg11, uid); pg11.wait_for_timeout(700)
    def uno11(tabla, i): return pg11.evaluate("async () => await SRP.almacen.uno('%s', '%s')" % (tabla, i))
    def aviso11(): return pg11.inner_text('#aviso')
    entrar11('u-cabo-1')
    AYER=(datetime.date.fromisoformat(HOY)-datetime.timedelta(days=1)).isoformat()
    jA=iniciar_jornada(pg11,'Jornada B91 A',HOY)
    a1=registrar(pg11,'aile','ESP-0002'); a2=registrar(pg11,'aile','ESP-0002'); a3=registrar(pg11,'aile','ESP-0002')
    jB=iniciar_jornada(pg11,'Jornada B91 B',AYER)
    jC=iniciar_jornada(pg11,'Jornada B91 C',HOY); c1=registrar(pg11,'aile','ESP-0002')
    jD=iniciar_jornada(pg11,'Jornada B91 D',HOY)
    jE=iniciar_jornada(pg11,'Jornada B91 E',HOY)
    a3_viejo=uno11('plantaciones',a3)
    pg11.evaluate("async () => { for (const id of ['%s', '%s']) await SRP.registros.eliminar(await SRP.almacen.uno('plantaciones', id)); }" % (a3, c1)); pg11.wait_for_timeout(300)
    pg11.evaluate("SRP.util.anunciar('3 registros enviados al servidor (simulado). Recepción confirmada.', undefined, { secundario: true })")
    ok('eliminado' in aviso11() and pg11.locator('#aviso .aviso-accion').count()==1,'el aviso de un envío automático no tapa el «Deshacer» de lo que se acaba de eliminar')
    pg11.evaluate("async () => { const j = await SRP.almacen.uno('jornadas', '%s'); j.puntos_revisados = ['%s']; await SRP.almacen.guardarConBitacora('jornadas', j, null); }" % (jA, a1))
    # Cambiar el programa y la fecha de la jornada los cambia en todos sus árboles, también el eliminado
    pg11.evaluate("SRP.app.mostrarVista('jornadas')"); pg11.wait_for_timeout(500)
    pg11.evaluate("SRP.jornadas.aplicarAtajo('todas')"); pg11.wait_for_timeout(300); pg11.evaluate("SRP.jornadas.abrir('%s')" % jA); pg11.wait_for_timeout(600)
    pg11.click('#btn-jornada-editar'); pg11.wait_for_timeout(300)
    pg11.select_option('#ej-programa','p-centro'); pg11.wait_for_timeout(100)
    ok(pg11.is_visible('#ej-nota-programa'),'al cambiar el programa de la jornada avisa que sus árboles lo toman')
    pg11.fill('#ej-fecha',AYER); pg11.dispatch_event('#ej-fecha','change'); pg11.click('#btn-ej-guardar'); pg11.wait_for_timeout(900)
    prop=pg11.evaluate("""async () => (await SRP.almacen.todos('plantaciones')).filter(r => r.jornada_id === '%s').map(r => [r.id, r.estatus, r.programa_id, r.fecha_plantacion])""" % jA)
    ok(len(prop)==3 and all(x[2]=='p-centro' and x[3]==AYER for x in prop) and any(x[1]=='eliminado' for x in prop),
       'cambiar programa y fecha de la jornada los cambia en todos sus árboles, también en el eliminado: %s' % prop)
    hist=pg11.evaluate("async () => (await SRP.bitacora.deEntidad('%s')).map(h => h.detalle || '')" % a3)
    ok(any('Por cambio de la jornada' in h and 'Centro Histórico' in h for h in hist),'y queda en el historial de cada árbol')
    # Restaurar vuelve con los datos de su jornada, no con la copia de cuando se eliminó
    pg11.evaluate("async (r) => { await SRP.registros.restaurar(r); }", a3_viejo); pg11.wait_for_timeout(300)
    r3=uno11('plantaciones',a3)
    ok(r3['estatus']=='activo' and r3['programa_id']=='p-centro' and r3['fecha_plantacion']==AYER,'un árbol restaurado vuelve con la fecha y el programa actuales de su jornada: %s' % [r3['programa_id'], r3['fecha_plantacion']])
    # Mover: toma fecha y programa de la jornada nueva y su marca de revisado sale de la de origen
    pg11.evaluate("async () => { await SRP.jornadas.mover(await SRP.almacen.uno('plantaciones', '%s'), await SRP.almacen.uno('jornadas', '%s')); }" % (a1, jB)); pg11.wait_for_timeout(400)
    r1=uno11('plantaciones',a1); jA_d=uno11('jornadas',jA)
    ok(r1['jornada_id']==jB and r1['programa_id']=='p-refor' and r1['fecha_plantacion']==AYER and a1 not in jA_d['puntos_revisados'] and 'toma su fecha y su programa' in aviso11(),
       'mover un árbol le da la fecha y el programa de su jornada nueva y quita su marca de revisado de la de origen: %s' % aviso11())
    pg11.evaluate("async () => { await SRP.jornadas.mover(await SRP.almacen.uno('plantaciones', '%s'), { id: 'jr-ajena', cabo_id: 'u-coord-1', nombre: 'Ajena', fecha: '%s', programa_id: 'p-refor' }); }" % (a2, HOY)); pg11.wait_for_timeout(200)
    ok(uno11('plantaciones',a2)['jornada_id']==jA and 'mismo cabo' in aviso11(),'y no se mueve a la jornada de otro cabo')
    # Una jornada con un árbol eliminado no se elimina: el árbol sigue apuntando a ella
    pg11.evaluate("SRP.jornadas.abrir('%s')" % jC); pg11.wait_for_timeout(600)
    ok(pg11.locator('#jornada-lista .punto-jornada').count()==0 and pg11.is_hidden('#btn-jornada-eliminar'),'una jornada sin árboles a la vista pero con uno eliminado no ofrece «Eliminar jornada»')
    pg11.evaluate("SRP.jornadas.eliminarJornada()"); pg11.wait_for_timeout(300)
    ok(uno11('jornadas',jC) is not None and 'guarda 1 árbol eliminado' in aviso11() and pg11.is_hidden('#dlg-confirmar'),'y aunque se llame a la función, no se borra y dice por qué: '+aviso11())
    # Los permisos se exigen en la función, no sólo en el botón
    pg11.evaluate("async () => { await SRP.catalogos.cambiarEstado(SRP.ref.catalogoPorId['p-centro']); }"); pg11.wait_for_timeout(200)
    ok(uno11('programas','p-centro')['activo'] is True and 'No tiene permiso para administrar los catálogos' in aviso11(),'un cabo no desactiva un programa llamando la función: '+aviso11())
    pg11.evaluate("async () => { await SRP.usuarios.cambiarEstado(SRP.ref.usuarioPorId['u-admin-1']); }"); pg11.wait_for_timeout(200)
    ok(uno11('usuarios','u-admin-1')['activo'] is True and 'No tiene permiso para administrar las cuentas' in aviso11(),'ni la cuenta de administración')
    entrar11('u-coord-1')
    # La coordinación elimina lo de su cuadrilla, pero no lo de un cabo ajeno aunque llame a la función
    pg11.evaluate("async () => { await SRP.registros.eliminar({ id: 'pl-ajeno', cabo_id: 'u-fuera', especie_id: 'ESP-0002', fecha_plantacion: '2026-09-01' }); }"); pg11.wait_for_timeout(200)
    ok(uno11('plantaciones','pl-ajeno') is None and 'No tiene permiso para eliminar este registro' in aviso11(),'un coordinador no elimina un registro fuera de su cuadrilla llamando la función: '+aviso11())
    # La coordinación elimina las jornadas vacías de su cuadrilla
    pg11.evaluate("SRP.app.mostrarVista('jornadas')"); pg11.wait_for_timeout(500)
    pg11.evaluate("SRP.jornadas.aplicarAtajo('todas')"); pg11.wait_for_timeout(300); pg11.evaluate("SRP.jornadas.abrir('%s')" % jD); pg11.wait_for_timeout(600)
    ok(pg11.is_visible('#btn-jornada-eliminar'),'la coordinación ve «Eliminar jornada» en una jornada vacía de su cuadrilla')
    pg11.click('#btn-jornada-eliminar'); pg11.wait_for_timeout(300); pg11.click('#btn-confirmar-si'); pg11.wait_for_timeout(600)
    ok(uno11('jornadas',jD) is None,'y la elimina')
    # El uso se cuenta en todas las tablas
    entrar11('u-admin-1')
    pg11.evaluate("SRP.app.mostrarVista('catalogos')"); pg11.wait_for_timeout(500)
    pg11.click('#btn-cat-agregar'); pg11.wait_for_timeout(300); pg11.fill('#cat-nombre','Programa B91'); pg11.click('#form-catalogo button[type=submit]'); pg11.wait_for_timeout(500)
    pid=pg11.evaluate("SRP.ref.deTipo('programa').find(c => c.nombre === 'Programa B91').id")
    pg11.evaluate("async () => { const j = await SRP.almacen.uno('jornadas', '%s'); j.programa_id = '%s'; await SRP.almacen.guardarConBitacora('jornadas', j, null); await SRP.catalogos.preparar(); }" % (jE, pid)); pg11.wait_for_timeout(300)
    fila=pg11.locator('#tabla-catalogo tbody tr', has_text='Programa B91')
    ok('1 jornada' in fila.inner_text() and fila.locator('button[data-accion=eliminar]').count()==0,'un programa que sólo usa una jornada dice «1 jornada» y no ofrece Eliminar: '+fila.inner_text().replace('\n',' | '))
    ok('2 árboles y 1 jornada' in pg11.locator('#tabla-catalogo tbody tr', has_text='Centro Histórico').inner_text(),'el uso cuenta árboles y jornadas: «2 árboles y 1 jornada»')
    pg11.evaluate("async () => { await SRP.catalogos.eliminar(SRP.ref.catalogoPorId['%s']); }" % pid); pg11.wait_for_timeout(300)
    ok(uno11('programas',pid) is not None and 'aparece en 1 jornada' in aviso11(),'y aunque se llame a la función, no se borra: '+aviso11())
    pg11.evaluate("SRP.app.mostrarVista('usuarios')"); pg11.wait_for_timeout(500)
    ok('coordina a' not in pg11.locator('#tabla-usuarios tbody tr', has_text='coordinador@').inner_text() and 'coordinador:' not in pg11.locator('#tabla-usuarios tbody tr', has_text='Fulana').inner_text(),
       'las tarjetas ya no dicen cuántos cabos coordina cada quien ni quién coordina a cada cabo')
    integ11=pg11.evaluate(INTEGRIDAD)
    ok(not integ11['fallas'],'tras mover, restaurar, cambiar la jornada y los intentos de borrar, todo sigue íntegro: %s' % integ11)
    ok(not err11,'y sin errores en consola: %s' % err11[:2])
    ctx11.close()

    # ---------- TERRITORIO CONFIABLE ----------
    ctx12=b.new_context(viewport={'width':390,'height':844},geolocation={'latitude':19.4326,'longitude':-99.1332,'accuracy':60},permissions=['geolocation'])
    pg12=ctx12.new_page(); err12=[]
    pg12.on('pageerror', lambda e: err12.append(str(e))); pg12.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err12.append(m.text))
    pg12.goto(BASE); pg12.wait_for_timeout(1200)
    pg12.select_option('#sel-usuario-prueba','u-cabo-1'); pg12.click('#btn-entrar-prueba'); pg12.wait_for_timeout(700)
    # El ámbito es la unión de las alcaldías con 100 m de margen, no la caja
    amb=pg12.evaluate("""() => { const d = SRP.derivacion; const a = (la, lo) => d.dentroDelAmbito(la, lo);
      const borde = d.derivar(19.095827, -99.22707);
      return { neza: a(19.40, -99.015), huixquilucan: a(19.37, -99.30), naucalpan: a(19.478, -99.239), ecatepec: a(19.585, -99.060),
        zocalo: a(19.4326, -99.1332), margen: a(19.095827, -99.22707), lejos: a(19.094328, -99.228309), borde: [borde.alcaldia, borde.fuera_m],
        colocar: SRP.mapa.colocar(19.40, -99.015, 'x', { origen: 'manual' }), estado: document.getElementById('mapa-estado').textContent,
        completas: d.capasCompletas(), colonia: SRP.ref.colonia(d.derivar(19.502765, -99.157045).colonia), alcaldia: SRP.ref.alcaldia(null) }; }""")
    ok(not amb['neza'] and not amb['huixquilucan'] and not amb['naucalpan'] and not amb['ecatepec'] and amb['zocalo'],
       'Nezahualcóyotl, Huixquilucan, Naucalpan y Ecatepec no se aceptan; el Zócalo sí: %s' % {k: amb[k] for k in ('neza','huixquilucan','naucalpan','ecatepec','zocalo')})
    ok(amb['margen'] and not amb['lejos'] and amb['borde'][0]=='Tlalpan' and 30 <= amb['borde'][1] <= 45,
       'a 39 m fuera del límite se acepta con la alcaldía más cercana; a 250 m no: %s' % amb['borde'])
    ok(amb['colocar'] is False and 'fuera de la Ciudad de México' in amb['estado'],'colocar un punto en Nezahualcóyotl lo rechaza y lo dice')
    ok(amb['colonia']=='Sin colonia en la capa' and amb['alcaldia']=='Sin alcaldía (territorio pendiente)','los rótulos no afirman «fuera de zona urbana» ni «hueco entre polígonos»')
    ok(amb['completas'],'las tres capas y la biblioteca del cruce están cargadas')
    # Jornada y árbol junto al límite: el aviso va en su renglón, sin tapar la precisión
    pg12.evaluate("SRP.app.mostrarVista('registrar')"); pg12.wait_for_timeout(300)
    pg12.click('#btn-ini-hoy'); pg12.fill('#ini-nombre','Jornada B92'); pg12.select_option('#ini-programa','p-refor'); pg12.fill('#ini-meta','5')
    pg12.click('#ini-detalles-coord summary'); pg12.fill('#ini-coord-lat','19.095827'); pg12.fill('#ini-coord-lng','-99.22707'); pg12.click('#btn-ini-coord-aplicar'); pg12.wait_for_timeout(200)
    ok('fuera del límite' in pg12.inner_text('#ini-detectado') and pg12.inner_text('#ini-lugar').startswith('Tlalpan'),'la jornada junto al límite toma la alcaldía más cercana y lo dice')
    pg12.click('#btn-iniciar-jornada'); pg12.wait_for_timeout(600)
    # El GPS se sigue escuchando y se queda con la mejor lectura
    pg12.click('#btn-ubicacion'); pg12.wait_for_timeout(700)
    VISTO12 = "(() => { const c = document.getElementById('mapa-estado').cloneNode(true); c.querySelectorAll('.oculto-visual').forEach(x => x.remove()); return c.textContent; })()"
    g1=pg12.evaluate("[SRP.mapa.precision, SRP.mapa.vigilancia != null, " + VISTO12 + ", (document.querySelector('#mapa-estado .oculto-visual') || {}).textContent]")
    m1=re.search(r'Afinando la lectura del GPS \(faltan (\d+) s\)\. Mientras, puede llenar lo demás\.', g1[2])
    ok(g1[0]==60 and g1[1] and m1 and 28 <= int(m1.group(1)) <= 30 and g1[3]=='hasta 30 s',
       'con ±60 m el punto aparece y el GPS se sigue escuchando, con los segundos que faltan a la vista (el lector de pantalla oye «hasta 30 s»): %s' % g1[2])
    pg12.wait_for_timeout(2100)
    m1b=re.search(r'faltan (\d+) s', pg12.evaluate(VISTO12))
    ok(m1 and m1b and int(m1b.group(1)) < int(m1.group(1)), 'la cuenta baja cada segundo aunque no llegue otra lectura: %s → %s' % (m1 and m1.group(1), m1b and m1b.group(1)))
    ctx12.set_geolocation({'latitude':19.4330,'longitude':-99.1336,'accuracy':8}); pg12.wait_for_timeout(800)
    g2=pg12.evaluate("[SRP.mapa.lat, SRP.mapa.precision, SRP.mapa.vigilancia != null]")
    ok(g2==[19.433,8,False],'una lectura mejor mueve el punto y, al llegar a precisión buena, deja de escuchar: %s' % g2)
    ctx12.set_geolocation({'latitude':19.4340,'longitude':-99.1346,'accuracy':3}); pg12.wait_for_timeout(600)
    ok(pg12.evaluate("SRP.mapa.lat")==19.433,'y una lectura posterior ya no lo mueve')
    ok(pg12.inner_text('#dato-coordenadas')=='19.43300, -99.13360','la coordenada se lee con cinco decimales (~1 m): '+pg12.inner_text('#dato-coordenadas'))
    ctx12.set_geolocation({'latitude':19.4326,'longitude':-99.1332,'accuracy':60})
    pg12.click('#btn-ubicacion'); pg12.wait_for_timeout(600)
    pg12.evaluate("SRP.mapa.colocar(19.4328, -99.1334, 'Punto colocado en el mapa.', { origen: 'mapa' })")
    ctx12.set_geolocation({'latitude':19.4330,'longitude':-99.1336,'accuracy':5}); pg12.wait_for_timeout(800)
    ok(pg12.evaluate("[SRP.mapa.lat, SRP.mapa.origen, SRP.mapa.vigilancia]")==[19.4328,'mapa',None],'si la persona coloca el punto a mano, el GPS ya no lo mueve')
    # Si se acaba el tiempo y la precisión sigue baja, dice qué hacer (aquí, con el tiempo de afinar en 1.5 s)
    ctx12.set_geolocation({'latitude':19.4326,'longitude':-99.1332,'accuracy':60})
    pg12.evaluate("SRP.CONFIG.MAPA.GPS_AFINAR_MS = 1500"); pg12.click('#btn-ubicacion')
    pg12.wait_for_function("() => SRP.mapa.vigilancia == null && SRP.mapa.origen === 'gps'", timeout=15000)
    fin12 = pg12.evaluate(VISTO12); pg12.evaluate("SRP.CONFIG.MAPA.GPS_AFINAR_MS = 30000")
    ok('El GPS no mejoró en 2 s. Vaya a un lugar abierto y toque «Actualizar ubicación con mi posición», o arrastre el punto hasta el árbol.' in fin12 and 'Afinando' not in fin12,
       'al acabarse el tiempo con la precisión baja, dice qué hacer: %s' % fin12)
    # Tocar el mapa lejos acerca primero; con acercamiento suficiente coloca
    toque=pg12.evaluate("""() => { SRP.mapa.limpiar(); SRP.mapa.mapa.setZoom(12, { animate: false });
      SRP.mapa.alTocar({ lat: 19.4331, lng: -99.1337 }); const primero = [SRP.mapa.lat, SRP.mapa.mapa.getZoom(), document.getElementById('mapa-estado').textContent];
      SRP.mapa.alTocar({ lat: 19.4331, lng: -99.1337 }); return [primero, SRP.mapa.lat, SRP.mapa.origen]; }""")
    ok(toque[0][0] is None and toque[0][1]==17 and 'toque otra vez' in toque[0][2] and toque[1]==19.4331 and toque[2]=='mapa',
       'a zoom 12 el primer toque acerca el mapa y el segundo coloca el punto: %s' % toque)
    # El aviso de imagen caída no tapa la insignia de precisión
    pg12.evaluate("SRP.mapa.colocar(19.4326, -99.1332, 'x', { origen: 'gps', precision: 40 }); SRP.mapa.aviso('imagen', 'La imagen del mapa no cargó. Puede acercar el mapa y tocar donde está el árbol, o capturar coordenadas a mano.')")
    ok(pg12.locator('#mapa-estado .precision').count()==1 and pg12.is_visible('#mapa-aviso') and 'no cargó' in pg12.inner_text('#mapa-aviso'),'el aviso de la imagen y la precisión conviven, cada uno en su renglón')
    pg12.evaluate("SRP.mapa.aviso('imagen', null)")
    pg12.evaluate("SRP.mapa.colocar(19.095827, -99.22707, 'Punto capturado a mano.', { origen: 'manual' })"); pg12.wait_for_timeout(200)
    ok('fuera del límite' in pg12.inner_text('#mapa-aviso') and 'Tlalpan' in pg12.inner_text('#mapa-aviso') and pg12.inner_text('#dato-alcaldia')=='Tlalpan','un árbol junto al límite dice que toma la alcaldía más cercana')
    pg12.evaluate("SRP.mapa.colocar(19.4326, -99.1332, 'x', { origen: 'gps', precision: 6 })"); pg12.wait_for_timeout(150)
    ok('fuera del límite' not in pg12.inner_text('#mapa-aviso'),'y el aviso se va cuando el punto vuelve a la ciudad (el de la imagen, si la hay, se queda)')
    # Con precisión aceptable, el consejo dice cómo se corrige el punto
    pg12.evaluate("SRP.mapa.colocar(19.4326, -99.1332, 'x', { origen: 'gps', precision: 20 })"); pg12.wait_for_timeout(150)
    ok('si no, arrástrelo hasta él' in pg12.inner_text('#mapa-estado'),'con precisión aceptable, el consejo dice que el punto se arrastra hasta el árbol: '+pg12.inner_text('#mapa-estado'))
    pg12.evaluate("SRP.mapa.colocar(19.4326, -99.1332, 'x', { origen: 'gps', precision: 6 })"); pg12.wait_for_timeout(150)
    # Créditos completos en todos los mapas
    cred=pg12.inner_text('#mapa .leaflet-control-attribution')
    ok('Google Maps' in cred and 'Imagen y datos del mapa: © Google' in cred and 'Esri' not in cred,'el mapa de captura acredita a Google («Google Maps» y «© Google»): '+cred)
    # Se guarda un árbol y se revisa su detalle: celda, capas y cinco decimales
    pg12.fill('#campo-especie','aile'); pg12.wait_for_timeout(200); pg12.dispatch_event('.combo-opcion[data-id="ESP-0002"]','mousedown'); pg12.wait_for_timeout(150)
    pg12.click('#form-plantacion button[type=submit]'); pg12.wait_for_timeout(900)
    if pg12.is_visible('#dlg-resumen'):
        ok('Google Maps' in pg12.inner_text('#revision-mapa .leaflet-control-attribution'),'la ficha de revisión también muestra el crédito')
        pg12.click('#btn-resumen-guardar'); pg12.wait_for_timeout(700)
    rid12=pg12.evaluate("SRP.formulario.estado.ultimoGuardado")
    r12=pg12.evaluate("async () => await SRP.almacen.uno('plantaciones', '%s')" % rid12)
    ok(r12['uga'] and isinstance(r12['uga_borde_m'], int) and r12['uga_borde_m'] >= 0,'el registro guarda a cuántos metros del borde de su celda cayó: %s m' % r12['uga_borde_m'])
    pg12.evaluate("SRP.app.mostrarVista('registros')"); pg12.wait_for_timeout(600)
    pg12.evaluate("async () => SRP.registros.verDetalle(await SRP.almacen.uno('plantaciones', '%s'))" % rid12); pg12.wait_for_timeout(600)
    det=pg12.inner_text('#dlg-detalle-cuerpo')
    ok('Celda UGA' not in det and 'del borde de la celda' not in det and pg12.evaluate("SRP.ref.textoCapas('%s')" % r12['capa_version'].replace("'", "")) == 'Alcaldías sia-2026-01-01 · UGA sia-2026-09-22 · Colonias iecm-2022',
       'el detalle no dice la celda ni las capas: van a la base; la versión de las capas se sigue leyendo igual')
    ok('Google Maps' in pg12.inner_text('#detalle-mapa .leaflet-control-attribution'),'y su mapa lleva el crédito')
    pg12.click('#btn-detalle-cerrar'); pg12.wait_for_timeout(200)
    # El folio, sólo con territorio
    fol=pg12.evaluate("""async () => { const f = SRP.folio;
      const base = await SRP.almacen.uno('plantaciones', '%s');
      const sinAlc = Object.assign({}, base, { id: 'pl-b92-sin', alcaldia: null, alcaldia_cve: null, folio: null });
      const sinCapa = Object.assign({}, base, { id: 'pl-b92-capa', capa_version: 'alcaldias=sia-2026-01-01', uga: null, folio: null });
      for (const r of [sinAlc, sinCapa]) await SRP.almacen.guardarConBitacora('plantaciones', r, null);
      await f.emitirPendientes();
      const a = await SRP.almacen.uno('plantaciones', 'pl-b92-sin'), c = await SRP.almacen.uno('plantaciones', 'pl-b92-capa');
      const ext = (await SRP.almacen.todos('plantaciones')).filter(r => String(r.folio || '').startsWith('EXT-000')).length;
      for (const id of ['pl-b92-sin', 'pl-b92-capa']) { const tx = SRP.almacen.db.transaction('plantaciones', 'readwrite'); tx.objectStore('plantaciones').delete(id); await new Promise(r => tx.oncomplete = r); }
      return { sinAlc: a.folio, sinCapa: c.folio, ext, conFolio: f.valido((await SRP.almacen.uno('plantaciones', base.id)).folio) }; }""" % rid12)
    ok(fol['sinAlc'] is None and fol['sinCapa'] is None and fol['ext']==0 and fol['conFolio'],
       'sin alcaldía o con capas incompletas no se emite folio, y nunca EXT-000 por una capa ausente; el registro completo sí lo tiene: %s' % fol)
    # Si al editar cambia el territorio, queda en el historial
    pg12.evaluate("async () => SRP.formulario.editar(await SRP.almacen.uno('plantaciones', '%s'))" % rid12); pg12.wait_for_timeout(700)
    pg12.evaluate("SRP.mapa.colocar(19.3600, -99.1600, 'Punto capturado a mano.', { origen: 'manual' })"); pg12.wait_for_timeout(200)
    pg12.click('#form-plantacion button[type=submit]'); pg12.wait_for_timeout(900)
    if pg12.is_visible('#dlg-resumen'): pg12.click('#btn-resumen-guardar'); pg12.wait_for_timeout(700)
    hist12=pg12.evaluate("async () => (await SRP.bitacora.deEntidad('%s')).map(h => h.detalle || '').join(' | ')" % rid12)
    ok('Territorio recalculado' in hist12 and 'alcaldia' in hist12,'al editar, si el territorio cambia, el historial lo registra: '+hist12[-160:])
    ok(pg12.evaluate("SRP.CONFIG.JORNADA.DUPLICADO_M")==3,'el aviso de posible duplicado arranca en 3 m, lo que pidió la prueba en campo: por debajo del ruido del GPS no significaría nada')
    ok(not err12,'y sin errores en consola: %s' % err12[:2])
    ctx12.close()
    # Sin la capa de colonias la aplicación no abre, y no sugiere borrar los datos
    ctx13=b.new_context(viewport={'width':390,'height':844}); pg13=ctx13.new_page()
    pg13.route('**/capa-colonias.js*', lambda r: r.abort())
    pg13.goto(BASE); pg13.wait_for_timeout(1500)
    txt13=pg13.inner_text('body')
    ok('No se cargaron las capas del territorio' in txt13 and 'borre los datos' not in txt13 and 'antes de borrar nada' in txt13 and pg13.locator('#form-acceso').count()==0,
       'sin una capa la aplicación no abre, lo dice y no sugiere borrar los datos del sitio, donde viven los árboles: '+txt13[:120])
    ctx13.close()

    # ---------- ORDEN DEL CÓDIGO Y LOS TEXTOS ----------
    # La app abre y funciona sin el espejo de campos, retirado como dicen sus instrucciones
    import re as _re
    ctx14=b.new_context(viewport={'width':390,'height':844},geolocation={'latitude':19.4326,'longitude':-99.1332},permissions=['geolocation'])
    pg14=ctx14.new_page(); err14=[]
    pg14.on('pageerror', lambda e: err14.append(str(e))); pg14.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err14.append(m.text))
    def sin_espejo(route):
        r = route.fetch(); html = r.text()
        html = _re.sub(r'<section id="espejo-campos".*?</section>', '', html, flags=_re.S)
        html = _re.sub(r'<details id="espejo-cierre".*?</details>', '', html, flags=_re.S)
        html = _re.sub(r'<script src="js/espejo\.js[^"]*"></script>', '', html)
        route.fulfill(response=r, body=html)
    pg14.route(_re.compile(r'.*/(index\.html)?(\?.*)?$'), sin_espejo)
    pg14.route('**/js/espejo.js*', lambda r: r.abort())
    pg14.goto(BASE); pg14.wait_for_timeout(1500)
    ok(pg14.evaluate("!window.SRP.espejo && !document.getElementById('espejo-campos') && !document.getElementById('espejo-cierre')") and pg14.locator('#form-acceso').count()==1,
       'sin el espejo de campos (archivo, bloques y script) la app abre')
    pg14.select_option('#sel-usuario-prueba','u-cabo-1'); pg14.click('#btn-entrar-prueba'); pg14.wait_for_timeout(700)
    iniciar_jornada(pg14,'Jornada sin espejo',HOY)
    r14=registrar(pg14,'aile','ESP-0002')
    pg14.click('#btn-guardado-cerrar'); pg14.wait_for_timeout(200)
    ok(pg14.is_hidden('#franja-guardado'),'la × de la franja «Guardado» la oculta, sin error')
    pg14.evaluate("async () => SRP.registros.verDetalle(await SRP.almacen.uno('plantaciones', '%s'))" % r14); pg14.wait_for_timeout(500)
    ok(pg14.is_visible('#dlg-detalle') and 'Especie' in pg14.inner_text('#dlg-detalle-cuerpo'),'y registra un árbol y abre su detalle sin el espejo')
    pg14.click('#btn-detalle-cerrar'); pg14.wait_for_timeout(200)
    pg14.evaluate("SRP.app.mostrarVista('registrar')"); pg14.wait_for_timeout(300)
    pg14.click('#btn-jornada-cerrar'); pg14.wait_for_timeout(300); pg14.click('#btn-confirmar-si'); pg14.wait_for_timeout(1200)
    reporte_de(pg14,'Jornada sin espejo'); pg14.wait_for_timeout(300)
    ok(pg14.is_visible('#dlg-cierre') and pg14.inner_text('#dlg-cierre-titulo')=='Datos de cierre de la jornada','y abre los datos de cierre de la jornada')
    pg14.click('#btn-cierre-generar'); pg14.wait_for_timeout(800)
    ok(pg14.is_visible('#dlg-previa'),'y la vista previa del reporte')
    ok(not err14,'todo sin errores en consola: %s' % err14[:2])
    # Título legible en Nuevo registro, banda dentro del encabezado, etiquetas únicas
    acc=pg14.evaluate("""() => ({ h1: (() => { const h = document.getElementById('titulo-registrar'); return !h.hidden && h.classList.contains('oculto-visual') && h.textContent; })(),
      banda: !!document.querySelector('header #banda-ficticio'), quitar: document.getElementById('btn-reiniciar-filtros').textContent.trim(),
      faltante: document.getElementById('btn-jornada-faltante').textContent.trim() })""")
    ok(acc=={'h1':'Nuevo registro','banda':True,'quitar':'Quitar filtros','faltante':'Registrar árbol'},
       'Nuevo registro tiene título de primer nivel legible, la banda de prueba va dentro del encabezado y cada acción tiene un solo nombre: %s' % acc)
    ctx14.close()
    # La base sube a la versión 3 con el índice de árboles por jornada, sin perder nada
    ind=pg.evaluate("""() => { const r = {}; for (const n of SRP.almacen.db.objectStoreNames) r[n] = [...SRP.almacen.db.transaction(n).objectStore(n).indexNames].sort(); return { v: SRP.almacen.db.version, r }; }""")
    ok(ind['v']==12 and ind['r']['plantaciones']==['estatus','jornada_id'] and ind['r']['jornadas']==['cabo_id'] and ind['r']['envios']==['registro_id'] and ind['r']['ajustes']==[] and 'catalogos' not in ind['r'] and all(ind['r'][t]==[] for t in ['programas','areas','especies','vehiculos','instituciones','solicitantes']),
       'la base está en la versión 12, con cada catálogo en su tabla, con el índice de árboles por jornada, la cola de envío, el sello del servidor y sin los cinco índices que nadie consultaba: %s' % ind)
    # Y un teléfono con la base en la versión 2 sube a la 3 sin perder lo capturado
    ctx15=b.new_context(viewport={'width':390,'height':844}); pg15=ctx15.new_page()
    pg15.route('**/*.js*', lambda r: r.abort())
    pg15.goto(BASE); pg15.wait_for_timeout(500)
    pg15.evaluate("""() => new Promise((ok, no) => { const r = indexedDB.open('srp_db', 2);
      r.onupgradeneeded = () => { const db = r.result;
        const pl = db.createObjectStore('plantaciones', { keyPath: 'id' }); ['cabo_id', 'fecha_plantacion', 'estatus'].forEach(i => pl.createIndex(i, i));
        db.createObjectStore('usuarios', { keyPath: 'id' }); db.createObjectStore('catalogos', { keyPath: 'id' }).createIndex('tipo', 'tipo');
        db.createObjectStore('bitacora', { keyPath: 'id' }).createIndex('entidad_id', 'entidad_id');
        const jo = db.createObjectStore('jornadas', { keyPath: 'id' }); ['cabo_id', 'fecha', 'estatus'].forEach(i => jo.createIndex(i, i));
        pl.put({ id: 'pl-v2', jornada_id: 'jr-v2', estatus: 'activo', cabo_id: 'u-cabo-1' });
        jo.put({ id: 'jr-v2', cabo_id: 'u-cabo-1', fecha: '2026-09-20', estatus: 'cerrada' }); };
      r.onsuccess = () => { r.result.close(); ok(true); }; r.onerror = () => no(r.error); })""")
    pg15.unroute('**/*.js*'); pg15.reload(); pg15.wait_for_timeout(1500)
    v2=pg15.evaluate("async () => ({ v: SRP.almacen.db.version, arboles: (await SRP.almacen.porIndice('plantaciones', 'jornada_id', 'jr-v2')).map(r => r.id), jornadas: (await SRP.almacen.todos('jornadas')).map(j => j.id) })")
    ok(v2=={'v':12,'arboles':['pl-v2'],'jornadas':['jr-v2']},'una base en la versión 2 sube a la 12 conservando árboles y jornadas, y el índice nuevo los encuentra: %s' % v2)
    ctx15.close()

    # ---------- TUERCA, SUBIR AL INICIO Y ERRORES EN LA JORNADA ----------
    ctx16=b.new_context(viewport={'width':390,'height':844},geolocation={'latitude':19.4326,'longitude':-99.1332,'accuracy':5},permissions=['geolocation'])
    pg16=ctx16.new_page(); err16=[]
    pg16.on('pageerror', lambda e: err16.append(str(e))); pg16.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err16.append(m.text))
    pg16.goto(BASE); pg16.wait_for_timeout(1200)
    pg16.select_option('#sel-usuario-prueba','u-cabo-1'); pg16.click('#btn-entrar-prueba'); pg16.wait_for_timeout(700)
    iniciar_jornada(pg16,'Parque Los Pericos',HOY)
    # El 2 lejos del resto (como en una captura de campo) y el 6 encima del 1: un duplicado
    for la,lo in [(19.4326,-99.1332),(19.4376,-99.1332),(19.43265,-99.13325),(19.4327,-99.1331),(19.43275,-99.13305),(19.4326,-99.1332)]:
        pg16.evaluate("([la, lo]) => SRP.mapa.colocar(la, lo, 'x', { origen: 'gps', precision: 5 })", [la,lo]); pg16.wait_for_timeout(150)
        pg16.fill('#campo-especie','aile'); pg16.wait_for_timeout(150); pg16.dispatch_event('.combo-opcion[data-id="ESP-0002"]','mousedown'); pg16.wait_for_timeout(120)
        pg16.click('#form-plantacion button[type=submit]'); pg16.wait_for_timeout(700)
        if pg16.is_visible('#dlg-resumen'): pg16.click('#btn-resumen-guardar'); pg16.wait_for_timeout(600)
    pg16.wait_for_timeout(800)
    # El botón «Subir al inicio» sólo aparece abajo, y encima de la barra Guardar y de la navegación
    def subir16():
        return pg16.evaluate("""() => { const b = document.getElementById('btn-subir'), r = b.getBoundingClientRect();
          const barras = [...document.querySelectorAll('.vista:not([hidden]) .barra-guardar')].filter(x => x.offsetParent).map(x => x.getBoundingClientRect())
            .filter(x => x.bottom > innerHeight - 160).map(x => [x.top, x.bottom]);
          return { vis: b.dataset.visible, arriba: r.top, abajo: r.bottom, nav: document.getElementById('navegacion').getBoundingClientRect().top, barras, ancho: r.width, alto: r.height }; }""")
    pg16.evaluate("window.scrollTo(0, 0)"); pg16.wait_for_timeout(300)
    ok(subir16()['vis']=='no','arriba no se ve el botón «Subir al inicio»')
    pg16.evaluate("window.scrollTo(0, 1000)"); pg16.wait_for_timeout(400)
    s16=subir16()
    ok(s16['vis']=='si' and s16['ancho']==48 and s16['alto']==48 and s16['abajo']<=s16['nav'] and all(s16['abajo']<=t or s16['arriba']>=f for t, f in s16['barras']),
       'al bajar aparece, redondo, encima de la navegación y de la barra Guardar sin tapar sus botones: %s' % s16)
    pg16.click('#btn-subir'); esperar(pg16, "scrollY === 0 && document.activeElement.id === 'titulo-registrar'", 5000)
    ok(pg16.evaluate("scrollY")==0 and pg16.evaluate("document.activeElement.id")=='titulo-registrar','y lo lleva al inicio con el foco en el título de la sección')
    # Cambiar de sección desde abajo deja la sección nueva en su inicio; la pestaña actual sube
    pg16.evaluate("window.scrollTo(0, 5000)"); pg16.wait_for_timeout(300)
    pg16.click('.pestana[data-vista=registros]'); pg16.wait_for_timeout(700)
    y16=pg16.evaluate("scrollY")
    pg16.evaluate("window.scrollTo(0, 5000)"); pg16.wait_for_timeout(300)
    y16b=pg16.evaluate("scrollY")
    pg16.click('.pestana[data-vista=registros]'); pg16.wait_for_timeout(900)
    ok(y16==0 and y16b>0 and pg16.evaluate("scrollY")==0,'al cambiar de sección estando abajo, la nueva empieza arriba; tocar la pestaña actual también sube (%s, %s)' % (y16, y16b))
    t16=pg16.evaluate("[...document.querySelectorAll('#lista-registros .btn-tuerca')].map(b => { const r = b.getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height)]; })")
    ok(t16 and all(w==h==48 for w,h in t16),'la tuerca es un círculo en las tarjetas de Registros: %s' % t16[:2])
    # La ficha de la jornada: tuerca redonda y a la derecha, y el punto puesto por error se elimina desde ahí
    pg16.click('.pestana[data-vista=jornadas]'); pg16.wait_for_timeout(700)
    pg16.evaluate("window.scrollTo(0, 5000)"); pg16.wait_for_timeout(200)
    pg16.locator('#lista-jornadas .jornada-boton').first.click(); pg16.wait_for_timeout(1200)
    ok(pg16.evaluate("scrollY")==0,'la ficha de la jornada abre desde su inicio')
    t16=pg16.evaluate("[...document.querySelectorAll('#jornada-lista .btn-tuerca')].map(b => { const r = b.getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height), Math.round(innerWidth - r.right)]; })")
    ok(len(t16)==6 and all(w==h==48 for w,h,_ in t16) and len(set(d for *_,d in t16))==1,
       'en la lista de puntos la tuerca es un círculo de 48 px, alineada a la derecha en todos: %s' % t16[:2])
    li16=pg16.locator('#jornada-lista .punto-jornada').nth(1)
    ok('Lejos del resto' in li16.inner_text(),'el punto 2 quedó lejos del resto')
    li16.locator('.btn-tuerca').click(); pg16.wait_for_timeout(250)
    ok(li16.locator('.menu-opcion').all_inner_texts()==['Editar','Mover a otra jornada','Sustituir','Eliminar'],
       'su tuerca ofrece Editar, Mover a otra jornada, Sustituir y Eliminar, como en Registros: %s' % li16.locator('.menu-opcion').all_inner_texts())
    id16=li16.get_attribute('data-id')
    li16.locator('.menu-opcion[data-accion=eliminar]').click(); pg16.wait_for_timeout(900)
    est16=pg16.evaluate("async id => (await SRP.almacen.uno('plantaciones', id)).estatus", id16)
    ok(est16=='eliminado' and pg16.locator('#jornada-lista .punto-jornada').count()==5 and pg16.is_visible('#vista-jornadas') and 'Lejos' not in pg16.inner_text('#jornada-lista'),
       'y al eliminarlo sale de la jornada sin salir de la ficha, con su constancia (estatus %s)' % est16)
    pg16.click('#aviso .aviso-accion'); pg16.wait_for_timeout(900)
    ok(pg16.locator('#jornada-lista .punto-jornada').count()==6,'«Deshacer» lo devuelve a la jornada')
    # Un duplicado ya ofrece «Eliminar» en la fila: la tuerca no lo repite
    dup16=pg16.evaluate("""() => [...document.querySelectorAll('#jornada-lista .punto-jornada')].filter(li => li.querySelector('.punto-acciones > [data-accion=eliminar]'))
      .map(li => li.querySelectorAll('[data-accion=eliminar]').length)""")
    ok(dup16 and all(n==1 for n in dup16),'donde la fila ya trae «Eliminar» (duplicado), la tuerca no lo repite: %s' % dup16)
    # «Editar» desde la tuerca abre el árbol en el formulario y al cancelar vuelve a la jornada
    li16=pg16.locator('#jornada-lista .punto-jornada').nth(0); id16=li16.get_attribute('data-id')
    li16.locator('.btn-tuerca').click(); pg16.wait_for_timeout(250); li16.locator('.menu-opcion[data-accion=editar]').click(); pg16.wait_for_timeout(700)
    ok(pg16.is_visible('#vista-registrar') and pg16.evaluate("SRP.formulario.estado.editando && SRP.formulario.estado.editando.id")==id16,'«Editar» de la tuerca abre ese árbol en el formulario')
    pg16.click('#btn-cancelar-edicion'); pg16.wait_for_timeout(900)
    ok(pg16.is_visible('#jornada-detalle') and pg16.locator('#jornada-lista .punto-jornada').count()==6,'y al cancelar vuelve a la ficha de la jornada')
    esperar(pg16, "(window.scrollTo(0, 800), document.getElementById('btn-subir').dataset.visible === 'si')", 4000)
    s16=subir16()
    ok(s16['vis']=='si' and s16['barras'] and all(s16['abajo']<=t for t, f in s16['barras']) and s16['abajo']<=s16['nav'],'en la ficha el botón queda encima de la barra «Siguiente»: %s' % s16)
    pg16.click('#btn-jornada-volver'); pg16.wait_for_timeout(900)
    ok(pg16.evaluate("scrollY")==0,'y al volver a la lista de jornadas, también empieza arriba')
    # La coordinación elimina lo suyo y lo de sus cabos, no lo de fuera de su cuadrilla
    pg16.evaluate("SRP.app.menuCuenta(false)"); pg16.click('#btn-cuenta'); pg16.click('#btn-cambiar-perfil'); pg16.wait_for_timeout(200)
    pg16.select_option('#sel-usuario-prueba','u-coord-1'); pg16.click('#btn-entrar-prueba'); pg16.wait_for_timeout(700)
    iniciar_jornada(pg16,'Jornada de la coordinación',HOY)
    rc16=registrar(pg16,'aile','ESP-0002')
    pc16=pg16.evaluate("""async id => { const u = SRP.sesion.usuario; const todos = await SRP.almacen.todos('plantaciones');
      return { propio: SRP.permisos.puede('registro.eliminar', todos.find(r => r.id === id)), cabo: SRP.permisos.puede('registro.eliminar', todos.find(r => r.cabo_id === 'u-cabo-1')),
        fuera: SRP.permisos.puede('registro.eliminar', { cabo_id: 'u-fuera' }) }; }""", rc16)
    ok(pc16=={'propio':True,'cabo':True,'fuera':False},'la coordinación puede eliminar su árbol y el de su cabo, no uno de fuera de su cuadrilla: %s' % pc16)
    pg16.evaluate("async id => SRP.registros.eliminar(await SRP.almacen.uno('plantaciones', id))", rc16); pg16.wait_for_timeout(500)
    ok(pg16.evaluate("async id => (await SRP.almacen.uno('plantaciones', id)).estatus", rc16)=='eliminado','y al pedirlo, lo elimina')
    ok(not err16,'todo sin errores en consola: %s' % err16[:2])
    ctx16.close()

    # ---------- ESTILOS Y CÓDIGO REPETIDO ----------
    ctx18=b.new_context(viewport={'width':390,'height':844},geolocation={'latitude':19.4326,'longitude':-99.1332,'accuracy':5},permissions=['geolocation'])
    pg18=ctx18.new_page(); err18=[]
    pg18.on('pageerror', lambda e: err18.append(str(e))); pg18.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err18.append(m.text))
    pg18.goto(BASE); pg18.wait_for_timeout(1200)
    pg18.select_option('#sel-usuario-prueba','u-cabo-1'); pg18.click('#btn-entrar-prueba'); pg18.wait_for_timeout(700)
    pg18.evaluate("SRP.app.mostrarVista('registrar')"); pg18.wait_for_timeout(300)
    # Resumen de errores común: título, lista escapada con enlaces y el foco en la caja, en todos los formularios
    pg18.click('#btn-iniciar-jornada'); pg18.wait_for_timeout(300)
    re18=pg18.evaluate("(() => { const c = document.getElementById('ini-errores'); return { titulo: c.querySelector('h2') && c.querySelector('h2').textContent, enlaces: c.querySelectorAll('li a[href^=\"#ini-\"]').length, foco: document.activeElement.id }; })()")
    ok(re18['titulo']=='Falta corregir 4 datos' and re18['enlaces']==4 and re18['foco']=='ini-errores','el resumen de errores es el mismo en todos los formularios: título, enlaces a cada campo y el foco en la caja: %s' % re18)
    esc18=pg18.evaluate("""() => { const c = document.createElement('div'); document.body.appendChild(c);
      SRP.util.resumenErrores(c, [['x', '<b>raro</b>']], ['x']); const h = c.innerHTML; c.remove();
      return { escapado: h.includes('&lt;b&gt;raro&lt;/b&gt;'), opciones: SRP.util.opciones('Todos', [['a"b', '<x>']]) }; }""")
    ok(esc18['escapado'] and esc18['opciones']=='<option value="">Todos</option><option value="a&quot;b">&lt;x&gt;</option>','el resumen y las listas de opciones escapan el texto: %s' % esc18)
    oc18=pg18.evaluate("""() => { const b = document.getElementById('btn-iniciar-jornada'); const antes = b.innerHTML; const libre = SRP.util.ocupado(b, 'Guardando…', 'disco');
      const durante = [b.disabled, b.getAttribute('aria-busy'), b.textContent.trim()]; libre(); libre();
      return { durante, despues: [b.disabled, b.hasAttribute('aria-busy'), b.innerHTML === antes] }; }""")
    ok(oc18=={'durante':[True,'true','Guardando…'],'despues':[False,False,True]},'el botón ocupado es uno solo: dice qué hace, se deshabilita y vuelve como estaba: %s' % oc18)
    lu18=pg18.evaluate("[SRP.ref.lugar('Coyoacán', 'DEL CARMEN'), SRP.ref.lugar(['Coyoacán', 'Tlalpan'], ''), SRP.ref.lugar('', ''), SRP.activa.lugarDe({ alcaldia: 'Tlalpan', colonia: 'CENTRO' })]")
    ok(lu18==['Coyoacán · Col. DEL CARMEN','Coyoacán, Tlalpan','','Tlalpan · Col. CENTRO'],'el lugar se dice igual en la franja, la lista de jornadas y el reporte: %s' % lu18)
    # Colores: el código los lee de la hoja; el PDF y el croquis no cambian con el modo sol
    co18=pg18.evaluate("""() => { const antes = [SRP.util.rgb('pdf-guinda'), SRP.util.colorBase('gris'), SRP.util.color('gris')];
      document.getElementById('btn-contraste').click();
      const sol = [SRP.util.colorBase('gris'), SRP.util.color('gris')];
      document.getElementById('btn-contraste').click();
      return { antes, sol, pdf: SRP.reportes.colores().fila }; }""")
    ok(co18['antes']==[[157,33,72],'#5A6269','#5A6269'] and co18['sol']==['#5A6269','#2B2D2E'] and co18['pdf']==[247,241,243],
       'los colores salen de :root; el del PDF no cambia con el modo sol y el de pantalla sí: %s' % co18)
    # Atajos de fecha: un solo componente; en Registros «Un día» abre su fecha y queda marcado solo
    pg18.evaluate("SRP.app.mostrarVista('registros')"); pg18.wait_for_timeout(500)
    abrir_filtros(pg18)
    pg18.click('#filtro-atajos .chip[data-atajo=dia]'); pg18.wait_for_timeout(200)
    at18=pg18.evaluate("(() => { const c = document.getElementById('filtro-atajos'); return { marcados: [...c.querySelectorAll('.chip[aria-pressed=\"true\"]')].map(x => x.dataset.atajo), expandido: c.querySelector('[data-atajo=dia]').getAttribute('aria-expanded'), panel: !document.getElementById('filtro-un-dia').hidden }; })()")
    ok(at18=={'marcados':['dia'],'expandido':'true','panel':True},'la barra de atajos marca uno solo y abre el panel de «Un día»: %s' % at18)
    # El reporte tiene un solo modelo: la vista previa dice lo mismo que el PDF, advertencias incluidas
    iniciar_jornada(pg18,'Jornada del modelo',HOY)
    registrar(pg18,'aile','ESP-0002')
    pg18.evaluate("SRP.app.mostrarVista('registrar')"); pg18.wait_for_timeout(300)
    pg18.click('#btn-jornada-cerrar'); pg18.wait_for_timeout(300); pg18.click('#btn-confirmar-si'); pg18.wait_for_timeout(1200)
    reporte_de(pg18,'Jornada del modelo'); pg18.wait_for_timeout(300)
    pg18.click('#btn-cierre-generar'); pg18.wait_for_timeout(1000)
    mo18=pg18.evaluate("""() => { const v = SRP.reportes.vistaPrevia; const m = SRP.reportes.modelo(v.registros, v.cierre, v.fecha, v.jornada);
      const t = document.getElementById('previa-hoja').innerText;
      return { claves: Object.keys(m).length, advertencia: t.includes(m.advertencia), gps: t.includes(m.gps), nota: t.includes(m.notaTotales),
        datos: m.identificacion.every(([e, v]) => t.includes(e + ': ' + v.split('\\n')[0])), filas: m.ejemplares.filas.length }; }""")
    ok(mo18['advertencia'] and mo18['gps'] and mo18['nota'] and mo18['datos'] and mo18['filas']==1,'la vista previa pinta el mismo modelo que el PDF, con las advertencias del pie: %s' % mo18)
    # El pin de Nuevo registro toma su color de la hoja: azul de acción
    pin18=pg18.evaluate("(() => { const d = document.createElement('div'); d.className = 'pin'; d.innerHTML = SRP.mapa.ICONO_SVG; document.body.appendChild(d); const g = [getComputedStyle(d.querySelector('.pin-aro')).stroke, getComputedStyle(d.querySelector('.pin-punto')).fill]; d.remove(); return g; })()")
    ok(pin18==['rgb(27, 95, 170)', 'rgb(27, 95, 170)'],'la mira del mapa toma su color de la hoja, no del código: %s' % pin18)
    ok(not err18,'sin errores en consola: %s' % err18[:2])
    ctx18.close()

    # ---------- INDICADORES CON UN SOLO CÁLCULO ----------
    ctx17=b.new_context(viewport={'width':390,'height':844}); pg17=ctx17.new_page(); err17=[]
    pg17.on('pageerror', lambda e: err17.append(str(e)))
    pg17.goto(BASE); pg17.wait_for_timeout(1200)
    pg17.select_option('#sel-usuario-prueba','u-coord-1'); pg17.click('#btn-entrar-prueba'); pg17.wait_for_timeout(700)
    per=pg17.evaluate("""() => { const I = SRP.indicadores;
      const s = I.periodo('semana', '2026-09-25'), s2 = I.periodo('semana', '2026-09-21'), s3 = I.periodo('semana', '2026-09-27');
      return { semana: [s.desde, s.hasta], lunes: [s2.desde, s2.hasta], domingo: [s3.desde, s3.hasta], etiqueta: s.etiqueta,
        feb: [I.periodo('mes', '2026-02-10').desde, I.periodo('mes', '2026-02-10').hasta], bisiesto: I.periodo('mes', '2028-02-03').hasta,
        anio: [I.periodo('anio', '2026-07-01').desde, I.periodo('anio', '2026-07-01').hasta],
        antes: [I.mover(s, -1).desde, I.mover(s, -1).hasta], enero: I.mover(I.periodo('mes', '2026-12-05'), 1).desde,
        rango: [I.mover(I.periodo('rango', '2026-09-01', '2026-09-10'), 1).desde, I.mover(I.periodo('rango', '2026-09-01', '2026-09-10'), 1).hasta],
        todo: [I.periodo('todo').desde, I.periodo('todo').hasta, I.periodo('todo').etiqueta] }; }""")
    ok(per=={'semana':['2026-09-21','2026-09-27'],'lunes':['2026-09-21','2026-09-27'],'domingo':['2026-09-21','2026-09-27'],'etiqueta':'Semana del 21-SEP-2026 al 27-SEP-2026',
             'feb':['2026-02-01','2026-02-28'],'bisiesto':'2028-02-29','anio':['2026-01-01','2026-12-31'],'antes':['2026-09-14','2026-09-20'],'enero':'2027-01-01',
             'rango':['2026-09-11','2026-09-20'],'todo':['','','Todo el registro']},
       'periodos: la semana va de lunes a domingo, el mes y el año son de calendario (con bisiesto), se avanza y retrocede de uno en uno: %s' % per)
    # Datos sintéticos: el cálculo es puro, no lee la base
    ind=pg17.evaluate("""() => { const I = SRP.indicadores;
      const arbol = (id, j, alc, col, extra) => Object.assign({ id, jornada_id: j, cabo_id: '', lat: 19.35 + id.length * 1e-4, lng: -99.16, alcaldia: alc, colonia: col,
        especie_id: 'ESP-0002', programa_id: 'p-refor', punto_origen: 'gps', gps_precision_m: 6, fecha_registro: '2026-09-22T10:00:00Z' }, extra || {});
      const jor = (id, fecha, cabo, estatus, meta, regs, dato) => ({ id, clave: id, fecha, cabo_id: cabo, estatus, nombre: 'J ' + id, registros: regs.map(r => Object.assign(r, { cabo_id: cabo, fecha_plantacion: r.fecha_plantacion || fecha })),
        dato: Object.assign({ id, fecha, cabo_id: cabo, estatus, programa_id: 'p-refor', arboles_previstos: meta, puntos_revisados: [] }, dato || {}) });
      const hoy = SRP.util.fechaHoy();
      const datos = { cabos: ['u-cabo-1', 'u-cabo-9'], eliminados: [], ediciones: [], jornadas: [
        jor('J1', '2026-09-22', 'u-cabo-1', 'cerrada', 3, [arbol('a1', 'J1', 'Coyoacán', 'DEL CARMEN', { foto_id: 'f1' }), arbol('a2x', 'J1', 'Coyoacán', 'DEL CARMEN'), arbol('a3xx', 'J1', 'Tlalpan', 'CENTRO', { punto_origen: 'manual', gps_precision_m: null })], { reporte_en: '2026-09-22T20:00:00Z' }),
        jor('J2', '2026-09-24', 'u-cabo-9', 'cerrada', 5, [arbol('b1', 'J2', 'Coyoacán', 'SANTA CATARINA'), arbol('b2x', 'J2', 'Coyoacán', 'SANTA CATARINA', { gps_precision_m: 10 })]),
        jor('J3', '2026-09-25', 'u-cabo-1', 'abierta', 4, [arbol('c1', 'J3', 'Coyoacán', 'DEL CARMEN')]),
        jor('J4', '2026-09-15', 'u-cabo-1', 'cerrada', 4, [arbol('d1', 'J4', 'Coyoacán', ''), arbol('d2x', 'J4', 'Coyoacán', ''), arbol('d3xx', 'J4', 'Coyoacán', ''), arbol('d4xxx', 'J4', 'Coyoacán', '')], { reporte_en: 'x' }),
        jor('J5', '2020-01-01', 'u-cabo-9', 'abierta', 2, [])] };
      const s = I.periodo('semana', '2026-09-25');
      const H = '2026-09-25';   // «hoy» fijo: la prueba no depende del reloj
      const m = I.calcular(datos, s, {}, H);
      const tl = I.calcular(datos, s, { alcaldia: 'Tlalpan' }, H);
      const b9 = I.calcular(datos, s, { cabo: 'u-cabo-9' }, H);
      const r = I.calcular(datos, I.periodo('rango', '2026-09-14', '2026-09-27'), {}, H);
      return { arboles: m.cifras.arboles, jornadas: m.cifras.jornadas, enCurso: m.cifras.enCurso, meta: m.cifras.meta, avance: m.cifras.avance, promedio: m.cifras.promedio,
        cabos: [m.cifras.cabosActivos, m.cifras.cabosAsignados], alcaldias: m.porAlcaldia.map(a => [a.clave, a.arboles, a.jornadas, a.colonias]),
        foto: [m.calidad.conFoto, m.calidad.conFotoPct], gps: [m.calidad.gps, m.calidad.aMano, m.calidad.precisionMediana],
        atender: m.atender.map(a => [a.tipo, a.n]), tlalpan: [tl.cifras.arboles, tl.cifras.jornadas], cabo9: [b9.cifras.arboles, b9.porCabo.map(c => c.cabo_id)],
        porCabo: m.porCabo.map(c => [c.cabo_id, c.jornadas, c.arboles, c.avance, c.abiertasViejas]),
        serie: [m.serie.unidad, m.serie.casillas.length, m.serie.casillas.reduce((x, c) => x + c.arboles, 0), m.serie.casillas[1].arboles, m.serie.casillas[3].arboles],
        rango: [r.cifras.arboles, r.cifras.jornadas, r.serie.unidad, r.serie.casillas.length],
        mesSerie: [I.calcular(datos, I.periodo('mes', '2026-09-25'), {}, H).serie.unidad, I.calcular(datos, I.periodo('mes', '2026-09-25'), {}, H).serie.casillas.length],
        anioSerie: I.calcular(datos, I.periodo('anio', '2026-09-25'), {}, H).serie.casillas.length,
        detalle: [m.detalle.length, m.detalle[0].folio, m.detalle.filter(d => d.foto === 'Sí').length, m.detalle.map(d => d.alcaldia).sort().join()] }; }""")
    ok(ind['arboles']==5 and ind['jornadas']==2 and ind['enCurso']==1 and ind['meta']==8 and ind['avance']==63 and ind['promedio']==2.5,
       'en la semana cuentan sólo las jornadas cerradas: 5 árboles en 2 jornadas, 1 en curso aparte, 63 %% de la meta de 8: %s' % {k: ind[k] for k in ('arboles','jornadas','enCurso','meta','avance','promedio')})
    ok(ind['cabos']==[2,2] and ind['alcaldias']==[['Coyoacán',4,2,2],['Tlalpan',1,1,1]],'por cabo y por alcaldía, con sus colonias: %s %s' % (ind['cabos'], ind['alcaldias']))
    ok(ind['foto']==[1,20] and ind['gps']==[4,1,6],'calidad del dato: 1 de 5 con foto (20 %%), 4 con GPS, 1 a mano, precisión mediana 6 m: %s %s' % (ind['foto'], ind['gps']))
    ok(ind['atender']==[['abiertas',1]],'«Qué atender»: sólo la jornada abierta de un día anterior; el reporte es opcional y no se pide: %s' % ind['atender'])
    ok(ind['tlalpan']==[1,1] and ind['cabo9'][0]==2 and ind['cabo9'][1]==['u-cabo-9'],'con alcaldía o cabo, sólo lo suyo: %s %s' % (ind['tlalpan'], ind['cabo9']))
    ok(ind['porCabo']==[['u-cabo-1',1,3,100,0],['u-cabo-9',1,2,40,1]],'por cabo: jornadas, árboles, avance contra su meta y abiertas de días anteriores: %s' % ind['porCabo'])
    ok(ind['serie']==['dia',7,5,3,2],'la semana se grafica por día, de lunes a domingo: %s' % ind['serie'])
    ok(ind['detalle']==[5,'PROVISIONAL',1,'Coyoacán,Coyoacán,Coyoacán,Coyoacán,Tlalpan'],'el detalle para la tabla trae un renglón por árbol contado: %s' % ind['detalle'])
    ok(ind['rango']==[9,3,'dia',14] and ind['mesSerie'][0]=='semana' and ind['mesSerie'][1] in (5,6) and ind['anioSerie']==12,'un rango de dos semanas suma las dos; el mes va por semanas y el año por meses: %s %s %s' % (ind['rango'], ind['mesSerie'], ind['anioSerie']))
    # Con la base real: lo que alcanza cada perfil
    alc=pg17.evaluate("async () => { const d = await SRP.indicadores.cargar(); return { cabos: d.cabos, jornadas: d.jornadas.length >= 0, ed: Array.isArray(d.ediciones) }; }")
    ok(alc['cabos']==['u-cabo-1','u-cabo-alc','u-cabo-emp','u-cabo-gob','u-cabo-osc'] and alc['ed'],'la coordinación de la Secretaría consulta a los cabos de todas las instituciones: %s' % alc['cabos'])
    ok(not err17,'sin errores: %s' % err17[:2])
    ctx17.close()

    # ---------- SUPERVISIÓN Y MI AVANCE ----------
    import datetime as _dt
    AYER=(_dt.date.fromisoformat(HOY)-_dt.timedelta(days=1)).isoformat()
    ctx19=b.new_context(viewport={'width':390,'height':844},geolocation={'latitude':19.4326,'longitude':-99.1332,'accuracy':5},permissions=['geolocation'])
    pg19=ctx19.new_page(); err19=[]
    pg19.on('pageerror', lambda e: err19.append(str(e))); pg19.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err19.append(m.text))
    pg19.goto(BASE); pg19.wait_for_timeout(1200)
    def entrar19(uid):
        if not pg19.is_visible('#sel-usuario-prueba'):
            pg19.evaluate("SRP.app.menuCuenta(false)"); pg19.click('#btn-cuenta'); pg19.click('#btn-cambiar-perfil'); pg19.wait_for_timeout(200)
        entrar_como(pg19, uid); pg19.wait_for_timeout(900)
    entrar19('u-cabo-1')
    nav19=pg19.evaluate("[...document.querySelectorAll('#navegacion .pestana')].filter(b => !b.hidden).map(b => b.textContent.trim())")
    ok(nav19==['Nuevo registro','Jornadas','Registros','Mi avance'] and pg19.evaluate("SRP.app.vista")=='registrar',
       'el cabo entra a Nuevo registro y encuentra «Mi avance» al final de su barra: %s' % nav19)
    # Una jornada de hoy con dos árboles, cerrada; otra de ayer con uno, abierta
    iniciar_jornada(pg19,'Parque de hoy',HOY)
    registrar(pg19,'aile','ESP-0002'); pg19.evaluate("SRP.mapa.colocar(19.43275, -99.13305, 'x', { origen: 'gps', precision: 5 })")
    pg19.fill('#campo-especie','aile'); pg19.wait_for_timeout(150); pg19.dispatch_event('.combo-opcion[data-id="ESP-0002"]','mousedown'); pg19.wait_for_timeout(120)
    pg19.click('#form-plantacion button[type=submit]'); pg19.wait_for_timeout(800)
    if pg19.is_visible('#dlg-resumen'): pg19.click('#btn-resumen-guardar'); pg19.wait_for_timeout(600)
    pg19.click('#btn-jornada-cerrar'); pg19.wait_for_timeout(300); pg19.click('#btn-confirmar-si'); pg19.wait_for_timeout(1200)
    iniciar_jornada(pg19,'Camellón de ayer',AYER)
    registrar(pg19,'aile','ESP-0002',fecha=AYER)
    pg19.click('.pestana[data-vista=supervision]'); pg19.wait_for_timeout(900)
    abrir_sup(pg19)
    s19=pg19.evaluate("""() => ({ titulo: document.getElementById('titulo-supervision').textContent, semana: document.querySelector('#sup-tipos [aria-pressed=true]').dataset.tipo,
      etiqueta: document.getElementById('sup-etiqueta').textContent, cifras: [...document.querySelectorAll('.sup-cifra')].map(c => c.querySelector('b').textContent + ' ' + c.querySelector('span').textContent),
      siguiente: document.getElementById('sup-siguiente').disabled, atender: document.querySelector('.sup-atender') ? document.querySelector('.sup-atender').innerText : '',
      cabo: !document.getElementById('caja-sup-cabo').hidden, fotos: !document.getElementById('btn-sup-fotos').hidden, porCabo: !!document.querySelector('.sup-tabla-cabos') })""")
    ok(s19['titulo']=='Mi avance' and s19['semana']=='semana' and s19['etiqueta'].startswith('Semana del ') and s19['siguiente'],
       'Mi avance abre en la semana en curso, sin poder avanzar al futuro: %s' % {k: s19[k] for k in ('titulo','etiqueta','siguiente')})
    ok('2 árboles plantados' in s19['cifras'] and '100 % de lo previsto' not in s19['cifras'],'cuenta los 2 árboles de la jornada cerrada, no el de la abierta: %s' % s19['cifras'])
    ok('de días anteriores siguen abiertas' in s19['atender'] or '1 jornada de un día anterior sigue abierta' in s19['atender'],'«Qué atender» dice que la de ayer sigue abierta: %s' % s19['atender'][:120])
    ok(not s19['cabo'] and s19['fotos'] and not s19['porCabo'],'el cabo no filtra por cabo ni ve la tabla por cabo; sí tiene sus fotografías')
    # Periodos: anterior, mes, año, rango y todo
    pg19.click('#sup-anterior'); pg19.wait_for_timeout(300)
    ant=pg19.inner_text('#sup-etiqueta'); sig=pg19.is_disabled('#sup-siguiente')
    # De vuelta a la semana en curso: el mes y el año que siguen son los de hoy aunque la semana anterior
    # sea de otro mes o de otro año (un lunes 1)
    pg19.click('#sup-siguiente'); pg19.wait_for_timeout(300)
    pg19.click('#sup-tipos .chip[data-tipo=mes]'); pg19.wait_for_timeout(300)
    mes=pg19.inner_text('#sup-etiqueta')
    pg19.click('#sup-tipos .chip[data-tipo=anio]'); pg19.wait_for_timeout(300)
    anio=pg19.inner_text('#sup-etiqueta'); barras=pg19.locator('.sup-grafica svg rect').count()
    pg19.click('#sup-tipos .chip[data-tipo=rango]'); pg19.wait_for_timeout(300)
    rango_visible=pg19.is_visible('#form-sup-rango')
    pg19.fill('#sup-desde', AYER); pg19.fill('#sup-hasta', HOY); pg19.click('#btn-sup-rango'); pg19.wait_for_timeout(300)
    rango=pg19.inner_text('#sup-etiqueta')
    pg19.click('#sup-tipos .chip[data-tipo=todo]'); pg19.wait_for_timeout(300)
    todo=[pg19.inner_text('#sup-etiqueta'), pg19.is_hidden('#sup-anterior')]
    ok(ant!=s19['etiqueta'] and not sig and mes.split()[0] in ['Enero','Febrero','Marzo','Abril','Mayo','Junio','Julio','Agosto','Septiembre','Octubre','Noviembre','Diciembre']
       and anio=='Año '+HOY[:4] and barras==12 and rango_visible and rango.startswith('Del ') and todo==['Todo el registro',True],
       'se cambia de semana, mes (%s), año (12 barras), rango y todo: %s' % (mes, [ant, anio, barras, rango, todo]))
    # Filtro por alcaldía: la de los árboles y otra sin nada
    pg19.click('#sup-filtros summary'); pg19.wait_for_timeout(150)
    # La lista ya sólo ofrece alcaldías con jornadas; una sin nada se pone como la dejaría otro filtro
    ofrece19=pg19.evaluate("[...document.querySelectorAll('#sup-alcaldia option')].map(o => o.value).includes('Tlalpan')")
    pg19.evaluate("SRP.supervision.filtros.alcaldia = 'Tlalpan'; SRP.supervision.pintar()"); pg19.wait_for_timeout(300)
    vacio=pg19.inner_text('#sup-cuerpo'); filtros=pg19.inner_text('#sup-filtros-texto')
    ok(not ofrece19 and pg19.input_value('#sup-alcaldia')=='Tlalpan','la lista de alcaldías no ofrece las que no tienen jornadas, pero una ya elegida se conserva')
    pg19.click('#btn-sup-quitar'); pg19.wait_for_timeout(300)
    ok('Sin jornadas cerradas' in vacio and filtros=='Más filtros (1)' and pg19.inner_text('#sup-filtros-texto')=='Más filtros' and pg19.inner_text('.sup-cifra b >> nth=0')=='2',
       'con una alcaldía sin árboles lo dice; «Quitar filtros» vuelve a todo: %s' % filtros)
    mapa19=pg19.evaluate("[...document.querySelectorAll('#sup-mapa path.sup-alcaldia')].map(p => [...p.classList].find(c => c.startsWith('sup-nivel-'))).filter(c => c !== 'sup-nivel-0').length")
    ok(mapa19==1 and pg19.locator('#sup-mapa path.sup-alcaldia').count()==16,'el mapa pinta las 16 alcaldías y resalta la única con árboles: %d' % mapa19)
    ancho19=pg19.evaluate("[document.documentElement.scrollWidth, innerWidth]")
    ok(ancho19[0]<=ancho19[1],'Mi avance cabe en el teléfono sin desplazarse de lado: %s' % ancho19)
    # Desde «Qué atender» se llega a la jornada
    pg19.click('#sup-tipos .chip[data-tipo=semana]'); pg19.wait_for_timeout(300)
    pg19.click('.sup-atender summary'); pg19.wait_for_timeout(200)
    pg19.locator('.sup-atender button[data-jornada]').first.click(); pg19.wait_for_timeout(1200)
    ok(pg19.is_visible('#jornada-detalle') and 'Camellón de ayer' in pg19.inner_text('#jornada-titulo'),'desde «Qué atender» se abre la ficha de esa jornada: %s' % pg19.inner_text('#jornada-titulo'))
    # La coordinación entra a Supervisión, primera en su barra, con su cuadrilla
    entrar19('u-coord-1')
    nav19=pg19.evaluate("[...document.querySelectorAll('#navegacion .pestana')].filter(b => !b.hidden).map(b => b.textContent.trim())")
    ok(nav19==['Nuevo registro','Jornadas','Registros','Supervisión'] and pg19.evaluate("SRP.app.vista")=='supervision' and pg19.is_visible('#btn-sup-fotos'),
       'la coordinación entra a Supervisión, que va al final de su barra, después de Registros; Fotografías va dentro: %s' % nav19)
    c19=pg19.evaluate("[...document.querySelectorAll('.sup-tabla-cabos tbody tr')].map(t => t.innerText.replace(/\\s+/g, ' '))")
    ok(any('Fulana' in x for x in c19),'la tabla por cabo trae a su cabo: %s' % c19[:2])
    pg19.locator('.sup-tabla-cabos button[data-cabo]').first.click(); pg19.wait_for_timeout(900)
    ok(pg19.is_visible('#vista-jornadas') and pg19.evaluate("document.getElementById('jornada-cabo').value")=='u-cabo-1','tocar un cabo lleva a sus jornadas')
    pg19.click('.pestana[data-vista=supervision]'); pg19.wait_for_timeout(700)
    abrir_sup(pg19)
    pg19.click('#btn-sup-fotos'); pg19.wait_for_timeout(600)
    pg19.click('#btn-galeria-volver'); pg19.wait_for_timeout(600)
    ok(pg19.is_visible('#vista-supervision'),'de Fotografías se vuelve a Supervisión')
    # Administración: Catálogos y Usuarios, en el menú de la cuenta
    entrar19('u-admin-1')
    nav19=pg19.evaluate("[...document.querySelectorAll('#navegacion .pestana')].filter(b => !b.hidden).map(b => b.textContent.trim())")
    pg19.click('#btn-cuenta'); pg19.wait_for_timeout(200)
    menu19=[pg19.locator('#menu-cuenta [id^=btn-ir-]').count(), 'Configuración' in pg19.inner_text('#menu-cuenta')]
    pg19.evaluate("SRP.app.menuCuenta(false)")
    pg19.click('.pestana[data-vista=configuracion]'); pg19.wait_for_timeout(500); pg19.click('.cfg-tarjeta[data-ir=usuarios]'); pg19.wait_for_timeout(500)
    marca19=pg19.evaluate("[...document.querySelectorAll('#navegacion .pestana[aria-current]')].map(b => b.dataset.vista)")
    ancho19=pg19.evaluate("[...document.querySelectorAll('#navegacion .pestana')].filter(b => !b.hidden).every(b => b.scrollWidth <= b.clientWidth + 1) && document.documentElement.scrollWidth <= window.innerWidth")
    ok(nav19==['Supervisión','Jornadas','Registros','Configuración'] and menu19==[0,False] and pg19.is_visible('#vista-usuarios') and marca19==['configuracion'] and ancho19,
       'la administración tiene «Configuración» en la barra, junto a Registros, y no en el menú de la cuenta; dentro de Usuarios su pestaña sigue marcada y la barra cabe: %s %s %s %s' % (nav19, menu19, marca19, ancho19))
    pg19.set_viewport_size({'width':1280,'height':900}); pg19.click('.pestana[data-vista=supervision]'); pg19.wait_for_timeout(800)
    abrir_sup(pg19)
    cols=pg19.evaluate("getComputedStyle(document.querySelector('.sup-cifras')).gridTemplateColumns.split(' ').length")
    ok(cols==4,'en computadora las cifras van en un renglón de cuatro: %s' % cols)
    ok(not err19,'sin errores en consola: %s' % err19[:2])
    ctx19.close()

    # ---------- INFORMES POR PERIODO EN PDF Y CSV ----------
    import warnings as _w; _w.filterwarnings('ignore')
    from pypdf import PdfReader as _Pdf
    ctx20=b.new_context(viewport={'width':1280,'height':900},geolocation={'latitude':19.4326,'longitude':-99.1332,'accuracy':5},permissions=['geolocation'],accept_downloads=True)
    pg20=ctx20.new_page(); err20=[]
    pg20.on('pageerror', lambda e: err20.append(str(e))); pg20.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err20.append(m.text))
    pg20.goto(BASE); pg20.wait_for_timeout(1200)
    def entrar20(uid):
        if not pg20.is_visible('#sel-usuario-prueba'):
            pg20.evaluate("SRP.app.menuCuenta(false)"); pg20.click('#btn-cuenta'); pg20.click('#btn-cambiar-perfil'); pg20.wait_for_timeout(200)
        entrar_como(pg20, uid); pg20.wait_for_timeout(900)
    entrar20('u-cabo-1')
    iniciar_jornada(pg20,'Jardín del informe',HOY)
    registrar(pg20,'aile','ESP-0002'); pg20.evaluate("SRP.mapa.colocar(19.43275, -99.13305, 'x', { origen: 'gps', precision: 5 })")
    pg20.fill('#campo-especie','aile'); pg20.wait_for_timeout(150); pg20.dispatch_event('.combo-opcion[data-id="ESP-0002"]','mousedown'); pg20.wait_for_timeout(120)
    pg20.click('#form-plantacion button[type=submit]'); pg20.wait_for_timeout(800)
    if pg20.is_visible('#dlg-resumen'): pg20.click('#btn-resumen-guardar'); pg20.wait_for_timeout(600)
    pg20.click('#btn-jornada-cerrar'); pg20.wait_for_timeout(300); pg20.click('#btn-confirmar-si'); pg20.wait_for_timeout(1200)
    # Los informes por periodo viven en su propia pestaña (Mi avance para el cabo)
    pg20.click('.pestana[data-vista=supervision]'); pg20.wait_for_timeout(900)
    abrir_sup(pg20)
    ok(pg20.is_visible('#vista-supervision') and 'Mi avance' in pg20.inner_text('.pestana[data-vista=supervision]'),'los informes por periodo se generan en la pestaña Mi avance')
    def pdf20():
        with pg20.expect_download() as d: pg20.click('#btn-sup-pdf')
        ruta=sal('informe_prueba.pdf'); d.value.save_as(ruta)
        t=' '.join((p.extract_text() or '') for p in _Pdf(ruta).pages)
        return d.value.suggested_filename, ' '.join(t.split()), os.path.getsize(ruta)
    n1,t1,peso1=pdf20()
    ok(re.fullmatch(r'Informe_semanal_\d{4}-\d{2}-\d{2}_al_\d{4}-\d{2}-\d{2}_Fulana_de_Tal_Ejemplo\.pdf', n1) is not None and 'INFORME SEMANAL DE PLANTACIÓN' in t1 and 'Cabo: Fulana' in t1
       and 'POR QUIÉN REGISTRÓ' not in t1 and 'Árboles plantados' in t1 and peso1 < 200000,
       'el cabo descarga su informe semanal en PDF, con membrete y sin la tabla por cabo: %s (%d KB)' % (n1, peso1//1024))
    # La coordinación: informe mensual de una alcaldía, con sus colonias, y la tabla en CSV
    entrar20('u-coord-1')
    pg20.click('#sup-tipos .chip[data-tipo=mes]'); pg20.wait_for_timeout(300)
    pg20.click('#sup-filtros summary'); pg20.wait_for_timeout(150)
    pg20.select_option('#sup-alcaldia','Cuauhtémoc'); pg20.wait_for_timeout(400)
    n2,t2,_=pdf20()
    ok(n2=='Informe_mensual_'+HOY[:7]+'_Cuauhtemoc.pdf' and 'ALCALDÍA CUAUHTÉMOC' in t2 and 'POR COLONIA' in t2 and 'POR QUIÉN REGISTRÓ' in t2 and 'Fulana' in t2
       and 'Coordinación: Perengano' in t2 and 'Documento de prueba' in t2,
       'la coordinación descarga el informe mensual de una alcaldía, con sus colonias y la tabla por cabo: %s' % n2)
    with pg20.expect_download() as dc: pg20.click('#btn-sup-csv')
    dc.value.save_as(sal('arboles_prueba.csv'))
    csv20=open(sal('arboles_prueba.csv'), encoding='utf-8', newline='').read()
    lineas=csv20.lstrip('﻿').strip().split('\r\n')
    ok(dc.value.suggested_filename=='Arboles_mensual_'+HOY[:7]+'_Cuauhtemoc.csv' and csv20.startswith('﻿"Folio","Fecha de plantación"') and len(lineas)==3
       and all('"Cuauhtémoc"' in l and '"Jardín del informe"' in l for l in lineas[1:]),
       'y la tabla en CSV, un renglón por árbol, con acentos para Excel: %s, %d renglones' % (dc.value.suggested_filename, len(lineas)))
    esc20=pg20.evaluate("SRP.informes.texto({ detalle: [{ folio: 'a\"b', jornada: 'x, y' }] }).split('\\r\\n')[1]")
    ok(esc20.startswith('"a""b"') and '"x, y"' in esc20,'el CSV escapa comillas y comas: %s' % esc20[:30])
    pg20.evaluate("SRP.supervision.filtros.alcaldia = 'Tlalpan'; SRP.supervision.pintar()"); pg20.wait_for_timeout(400)   # sin jornadas: no se ofrece en la lista
    ok(pg20.is_disabled('#btn-sup-pdf') and pg20.is_disabled('#btn-sup-csv'),'sin jornadas cerradas no se ofrece informe ni tabla')
    ok(not err20,'sin errores en consola: %s' % err20[:2])
    ctx20.close()

    # ---------- Datos de demostración ----------
    import time as _t
    ctx21=b.new_context(viewport={'width':390,'height':844},accept_downloads=True)
    pg21=ctx21.new_page(); err21=[]
    pg21.on('pageerror', lambda e: err21.append(str(e))); pg21.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err21.append(m.text))
    pg21.goto(BASE); pg21.wait_for_timeout(1200)
    def entrar21(uid):
        if not pg21.is_visible('#sel-usuario-prueba'):
            if pg21.is_visible('#aviso .aviso-cerrar'): pg21.click('#aviso .aviso-cerrar'); pg21.wait_for_timeout(200)
            pg21.evaluate("SRP.app.menuCuenta(false)"); pg21.click('#btn-cuenta'); pg21.click('#btn-cambiar-perfil'); pg21.wait_for_timeout(200)
        entrar_como(pg21, uid)
        # Quien hoy es cabo de apoyo o recibió un relevo en la demostración lee su aviso al entrar
        aceptar_avisos(pg21)
    def estado21(): return pg21.inner_text('#demo-estado')
    def abrir_prueba21():
        # Un aviso flotante puede aparecer en cualquier momento y tapar el botón de la cuenta
        pg21.evaluate("document.getElementById('aviso').hidden = true; SRP.app.menuCuenta(false)")
        pg21.click('#btn-cuenta'); pg21.click('#btn-datos-prueba'); pg21.wait_for_timeout(400)
    ok(not pg21.is_visible('#caja-demo'),'en el acceso no se ofrecen los datos de demostración')
    entrar21('u-admin-1')
    # Algo propio antes de cargar: una jornada con un árbol, que la carga y el retiro no tocan
    pg21.evaluate("""async () => { const j = { id: 'propia-j1', nombre: 'Jornada propia', ubicacion: '', programa_id: 'p-refor', lat: 19.4326, lng: -99.1332, punto_origen: 'gps', gps_precision_m: 5,
      alcaldia_cve: '09015', alcaldia: 'Cuauhtémoc', colonia_cve: null, colonia: null, fecha: '%s', comentarios: '', cabo_id: 'u-cabo-1', estatus: 'abierta', fecha_inicio: new Date().toISOString(), fecha_cierre: null,
      encargado_id: 'u-cabo-1', editado_por_id: null, fecha_ultima_edicion: null, arboles_previstos: null, puntos_revisados: [], reporte_en: null,
      personal: '', apoyo: '', observaciones: '', chofer: '', vehiculo_modelo: '', vehiculo_placa: '', hora: '' };
      await SRP.almacen._tx(['jornadas'], 'readwrite', tx => tx.objectStore('jornadas').put(j)); }""" % HOY)
    abrir_prueba21()
    ok(pg21.is_visible('#caja-demo') and pg21.inner_text('.pie').strip().startswith('Sistema de Registro') and pg21.locator('.pie button').count()==0 and 'de enero de 2024 a hoy' in estado21() and pg21.inner_text('#btn-demo-cargar')=='Cargar datos de demostración' and pg21.is_disabled('#btn-demo-quitar'),
       'en el menú de la cuenta, «Datos de prueba» abre la demostración, con «Cargar» y «Quitar» (apagado, no hay nada que quitar); el pie sólo dice la versión')
    pg21.click('#btn-demo-cargar'); pg21.wait_for_timeout(300)
    dlg21=pg21.inner_text('#dlg-confirmar')
    ok('22,000 árboles' in dlg21 and 'otras instituciones' in dlg21 and 'jornadas compartidas' in dlg21 and 'no se toca' in dlg21,'antes de cargar se dice cuánto se agrega, que trae jornadas compartidas y relevos, y que lo capturado no se toca')
    t0=_t.time(); pg21.click('#btn-confirmar-si'); pg21.wait_for_timeout(300)
    ok(pg21.get_attribute('#btn-demo-cargar','aria-busy')=='true' and pg21.is_disabled('#btn-demo-quitar'),'mientras carga, el botón dice «Cargando…» y no se puede quitar')
    esperar(pg21,"document.getElementById('demo-estado').textContent.startsWith('Cargados')",90000)
    seg21=_t.time()-t0
    c21=pg21.evaluate("""async () => { const j=await SRP.almacen.todos('jornadas'), a=await SRP.almacen.todos('plantaciones'), u=await SRP.almacen.todos('usuarios'), bi=await SRP.almacen.todos('bitacora');
      const hoy=SRP.util.fechaHoy(), dj=j.filter(x=>SRP.demo.es(x.id)), da=a.filter(x=>SRP.demo.es(x.id)), anios={}, cabos={};
      da.forEach(x=>{anios[x.fecha_plantacion.slice(0,4)]=1}); dj.forEach(x=>{cabos[x.cabo_id]=1});
      return { j: dj.length, a: da.filter(x=>x.estatus==='activo').length, u: u.filter(x=>SRP.demo.es(x.id)).length, anios: Object.keys(anios).sort(), cabos: Object.keys(cabos).length,
        viejas: dj.filter(x=>x.estatus==='abierta' && x.fecha<hoy).length, deHoy: dj.filter(x=>x.estatus==='abierta' && x.fecha===hoy).length,
        sinAlcaldia: da.filter(x=>!x.alcaldia).length, sinFolio: da.filter(x=>x.fecha_plantacion<hoy && x.estatus==='activo' && !SRP.folio.valido(x.folio)).length,
        conFolioHoy: da.filter(x=>x.fecha_plantacion===hoy && x.folio).length, fotos: da.filter(x=>x.foto_base64).length, elim: da.filter(x=>x.estatus==='eliminado').length,
        bit: bi.filter(x=>SRP.demo.es(x.id)).length, sinReporte: dj.filter(x=>x.estatus==='cerrada' && !x.reporte_en).length,
        propia: !!j.find(x=>x.id==='propia-j1'), sembr: JSON.stringify(dj).search(/sembr|siembr/i) }; }""")
    # La demostración va de enero de 2024 al día de hoy: un año más con cada año que pasa
    ANIOS21=[str(a) for a in range(2024, int(HOY[:4])+1)]; ANT21=str(int(HOY[:4])-1)
    ok(c21['j']>=1200 and c21['a']>=15000 and c21['u']==16 and c21['anios']==ANIOS21 and c21['cabos']==26,
       'se cargan %d jornadas y %d árboles de 2024 a este año, registrados por 26 cuentas (20 cabos y 6 coordinaciones, de SEDEMA y de fuera), con 16 cuentas de demostración, en %.1f s' % (c21['j'],c21['a'],seg21))
    ok(c21['viejas']==2 and c21['deHoy']==4 and c21['sinReporte']>0 and c21['elim']>0 and c21['fotos']>0,
       'con lo que la supervisión debe encontrar: 2 jornadas abiertas de días anteriores, 4 de hoy (una compartida y una con relevo), %d sin reporte, %d eliminados, %d fotografías' % (c21['sinReporte'],c21['elim'],c21['fotos']))
    ok(c21['sinAlcaldia']==0 and c21['sinFolio']==0 and c21['bit']>c21['a'] and c21['propia'] and c21['sembr']==-1,
       'cada árbol con su territorio derivado, folio en lo anterior a hoy y su renglón de bitácora; lo propio sigue ahí')
    ok(not pg21.evaluate("document.getElementById('dlg-prueba').open") and 'Cargados: ' in estado21() and pg21.inner_text('#btn-demo-cargar')=='Volver a cargar' and not pg21.is_disabled('#btn-demo-quitar') and 'Cambiar usuario (pruebas)' in pg21.inner_text('#aviso'),
       'al terminar, la ventana se cierra para que se lea el aviso, y dice cuánto hay y ofrece «Volver a cargar» y «Quitar»: %s' % estado21()[:60])
    # Supervisión con volumen: la coordinación de prueba ve su cuadrilla; la de demostración, la suya
    pg21.evaluate("SRP.app.mostrarVista('supervision')"); pg21.wait_for_timeout(600)
    abrir_sup(pg21)
    pg21.click('#sup-tipos .chip[data-tipo=anio]'); pg21.wait_for_timeout(300); pg21.click('#sup-anterior'); pg21.wait_for_timeout(900)
    ok(pg21.inner_text('#sup-etiqueta')=='Año '+ANT21 and pg21.locator('.sup-tabla-cabos tbody tr').count()==26,'la administración ve el año anterior completo: sus 20 cabos activos —también los que no trabajaron ese año, como el de la empresa, que empezó en 2026: así se ve quién falta— y las 6 coordinaciones que registraron')
    LIS21="document.querySelectorAll('details[data-seccion=cabos] > .sup-seccion-cuerpo > .sup-tabla-caja tbody tr:not([hidden])').length"
    vis21=pg21.evaluate(LIS21)
    mas21=pg21.locator('button[data-mas=cabos]')
    ok(vis21==10 and mas21.count()==1 and re.fullmatch(r'Mostrar 10 más \(10 de [\d,]+\)', mas21.inner_text()) is not None,'de una lista larga —quienes tuvieron jornadas en el año— se ven los 10 primeros y «%s»' % (mas21.inner_text() if mas21.count() else '—'))
    mas21.click(); pg21.wait_for_timeout(200)
    ok(pg21.evaluate(LIS21)==20 and re.match(r'Mostrar \d+ más \(20 de ', mas21.inner_text()) is not None,'«Mostrar más» suma diez: %s' % mas21.inner_text())
    total21=int(mas21.get_attribute('data-total'))
    pg21.evaluate("(() => { const b = document.querySelector('button[data-mas=cabos]'); b.dataset.vistas = String(Number(b.dataset.total) - 1); b.click(); })()"); pg21.wait_for_timeout(200)
    todas21=pg21.evaluate(LIS21)
    ok(todas21==total21 and todas21>20 and mas21.inner_text()=='Mostrar sólo las primeras 10','al llegar al final se ven las %d y el botón ofrece «Mostrar sólo las primeras 10»' % todas21)
    mas21.click(); pg21.wait_for_timeout(200)
    ok(pg21.evaluate(LIS21)==10,'y las vuelve a ocultar')
    pg21.click('#sup-filtros summary'); pg21.wait_for_timeout(150); pg21.select_option('#sup-alcaldia','Gustavo A. Madero'); pg21.wait_for_timeout(700)
    col21=pg21.locator('button[data-mas=colonias]')
    ok(col21.count()==1 and pg21.evaluate("document.querySelectorAll('#sup-cuerpo .sup-tabla tbody tr[data-extra=colonias]').length")>5,'las colonias de una alcaldía también se cortan en 10: «%s»' % (col21.inner_text() if col21.count() else '—'))
    with pg21.expect_download() as d21: pg21.click('#btn-sup-pdf')
    d21.value.save_as(sal('demo_prueba.pdf'))
    from pypdf import PdfReader as _Pdf21
    txt21=' '.join(' '.join((p.extract_text() or '') for p in _Pdf21(sal('demo_prueba.pdf')).pages).split())
    ok(d21.value.suggested_filename=='Informe_anual_'+ANT21+'_Gustavo_A_Madero.pdf' and 'POR COLONIA' in txt21 and 'Marisol' in txt21,'el informe anual de una alcaldía sale con los datos de demostración: %s' % d21.value.suggested_filename)
    entrar21('u-coord-1'); esperar(pg21,"SRP.supervision.datos && SRP.sesion.usuario && SRP.supervision.datos.usuario.id === SRP.sesion.usuario.id",30000); pg21.wait_for_timeout(300)
    cab21=pg21.evaluate("SRP.supervision.datos.cabos.slice().sort()")
    ok(pg21.inner_text('#sup-etiqueta').startswith('Semana') and pg21.inner_text('#sup-filtros-texto')=='Más filtros',
       'quien entra con otra cuenta empieza en la semana en curso y sin filtros: no hereda el año ni la alcaldía de la cuenta anterior')
    SED21=['u-cabo-1','u-demo-c1','u-demo-c2','u-demo-c3','u-demo-c4','u-demo-c5','u-demo-c6']
    ok(set(SED21) <= set(cab21) and len(cab21) > len(SED21),'la coordinación de prueba ve a todos los cabos de la Secretaría, de cualquier cuadrilla, y los de las otras instituciones: %s' % cab21)
    entrar21('u-demo-k1'); esperar(pg21,"SRP.supervision.datos && SRP.sesion.usuario && SRP.supervision.datos.usuario.id === SRP.sesion.usuario.id",30000); pg21.wait_for_timeout(300)
    cab21=pg21.evaluate("SRP.supervision.datos.cabos.slice().sort()")
    ok(set(SED21) <= set(cab21) and pg21.is_visible('#vista-supervision'),'la coordinación de demostración entra a Supervisión con los cabos de su institución y los de las demás')
    entrar21('u-demo-c5')
    pg21.click('.pestana[data-vista=supervision]'); pg21.wait_for_timeout(500); pg21.click('#sup-tipos .chip[data-tipo=todo]'); pg21.wait_for_timeout(700)
    abrir_sup(pg21)
    ok(pg21.inner_text('#titulo-supervision')=='Mi avance' and int(pg21.inner_text('.sup-cifra b').replace(',',''))>500 and 'jornada de un día anterior sigue abierta' in pg21.inner_text('#sup-cuerpo'),
       'una cabo de demostración ve Mi avance de casi tres años y su jornada abierta de antes')
    # Quitar: lo de demostración se va; lo propio se queda, y también la jornada donde se registró un árbol propio
    pg21.evaluate("""async () => { const a = await SRP.almacen.uno('plantaciones','demo-a-000010'); await SRP.almacen._tx(['plantaciones'],'readwrite', tx => tx.objectStore('plantaciones').put(Object.assign({}, a, { id: 'propio-a1', folio: null }))); }""")
    ref21=pg21.evaluate("(async () => { const a=await SRP.almacen.uno('plantaciones','demo-a-000123'); return [a.lat,a.lng,a.especie_id,a.jornada_id,a.fecha_plantacion] })()")
    jc21=pg21.evaluate("(async () => (await SRP.almacen.uno('plantaciones','propio-a1')).jornada_id)()")
    abrir_prueba21(); pg21.click('#btn-demo-quitar'); pg21.wait_for_timeout(300)
    esperar(pg21, "document.getElementById('dlg-confirmar').open", 4000)   # con la base de demostración, contar lo que se va tarda
    ok('Lo que usted capturó se queda.' in pg21.inner_text('#dlg-confirmar') and 'cuentas de demostración' in pg21.inner_text('#dlg-confirmar'),'antes de quitar se dice qué se va y que lo capturado se queda')
    # Con un envío simulado a medias: lo que escribe al acabar no debe volver a poner lo que se quitó
    pg21.evaluate("""async () => { const l = (await SRP.almacen.todosLocales('plantaciones')).filter(x => SRP.demo.es(x.id) && x.estatus === 'activo').slice(0, 25).map(x => Object.assign({}, x, { folio: null }));
      await SRP.almacen.ponerLocales('plantaciones', l); const e = SRP.envio.leer(); l.forEach(x => { delete e.recibidos[x.id]; }); SRP.envio.escribir(e);
      const ms = SRP.CONFIG.DEMORA_ENVIO_PRUEBA_MS; SRP.CONFIG.DEMORA_ENVIO_PRUEBA_MS = 6000; window.envio21 = SRP.envio.enviar({ silencioso: true }); window.envio21.finally(() => { SRP.CONFIG.DEMORA_ENVIO_PRUEBA_MS = ms; }); }""")
    pg21.click('#btn-confirmar-si'); pg21.wait_for_timeout(300)
    esperar(pg21,"!document.getElementById('btn-demo-quitar').hasAttribute('aria-busy') && SRP.app.vista !== 'supervision'",20000)
    ok(pg21.is_visible('#vista-acceso') and not pg21.is_visible('#caja-demo'),'quien estaba dentro con una cuenta de demostración que se quitó vuelve al acceso')
    pg21.evaluate("() => window.envio21")
    esperar(pg21, "(async () => !(await SRP.almacen.todos('plantaciones')).some(x => SRP.demo.es(x.id)) && !(await SRP.almacen.todos('bitacora')).some(x => SRP.demo.es(x.id) || SRP.demo.es(x.entidad_id)) && !Object.keys(SRP.envio.leer().recibidos).some(id => SRP.demo.es(id)))()", 20000)
    q21=pg21.evaluate("""async () => { const j=await SRP.almacen.todos('jornadas'), a=await SRP.almacen.todos('plantaciones'), u=await SRP.almacen.todos('usuarios'), bi=await SRP.almacen.todos('bitacora');
      return { j: j.filter(x=>SRP.demo.es(x.id)).map(x=>x.id), a: a.filter(x=>SRP.demo.es(x.id)).length, propio: !!a.find(x=>x.id==='propio-a1'), propia: !!j.find(x=>x.id==='propia-j1'),
        u: u.filter(x=>SRP.demo.es(x.id)).map(x=>x.id).sort(), bit: bi.filter(x=>SRP.demo.es(x.id) || SRP.demo.es(x.entidad_id)).length,
        rec: Object.keys(SRP.envio.leer().recibidos).filter(id=>SRP.demo.es(id)).length, sel: [...document.querySelectorAll('#sel-usuario-prueba option')].map(o=>o.value).filter(v=>SRP.demo.es(v)).sort() } }""")
    ok(q21['a']==0 and q21['bit']==0 and q21['rec']==0 and q21['propio'] and q21['propia'],'se quitan los árboles, la bitácora y los envíos de demostración; la jornada y el árbol propios siguen: %s' % {k: q21[k] for k in ('a', 'bit', 'rec', 'propio', 'propia')})
    ok(q21['j']==[jc21] and q21['u']==['u-demo-c6'] and q21['sel']==[],
       'se conserva la jornada de demostración donde se registró un árbol propio, con quien registra en ella (las cuentas ya no guardan coordinación): %s, %s' % (q21['j'], q21['u']))
    entrar21('u-admin-1'); abrir_prueba21()
    ok(pg21.inner_text('#btn-demo-cargar')=='Recuperar datos de demostración' and pg21.is_disabled('#btn-demo-quitar') and 'de enero de 2024 a hoy' in estado21(),
       'después de quitarlos, la ventana ofrece «Recuperar datos de demostración»')
    pg21.click('#btn-demo-cargar'); pg21.wait_for_timeout(300); pg21.click('#btn-confirmar-si'); pg21.wait_for_timeout(500)
    esperar(pg21,"document.getElementById('demo-estado').textContent.startsWith('Cargados')",90000)
    ref21b=pg21.evaluate("(async () => { const a=await SRP.almacen.uno('plantaciones','demo-a-000123'); return [a.lat,a.lng,a.especie_id,a.jornada_id,a.fecha_plantacion] })()")
    n21=pg21.evaluate("SRP.demo.contar()")
    ok(ref21b==ref21 and n21['jornadas']==c21['j'] and n21['arboles']==c21['a'] and n21['cuentas']==16,'al recuperarlos vuelven iguales: mismas jornadas, mismos árboles en el mismo lugar (%d y %d)' % (n21['jornadas'],n21['arboles']))
    # Con datos reales no se carga nada
    ok(pg21.evaluate("(async () => { SRP.CONFIG.ES_FICTICIO = false; const r = await SRP.demo.cargar(); SRP.CONFIG.ES_FICTICIO = true; return r === null })()"),'con datos reales (ES_FICTICIO apagado) no se carga nada')
    ok(not err21,'sin errores en consola: %s' % err21[:2])
    ctx21.close()

    # ---------- La versión nueva llega con una recarga ----------
    # GitHub Pages manda la página con «Cache-Control: max-age=600»: el navegador podía servir la
    # copia vieja hasta 10 minutos aunque ya estuviera publicada la nueva. Se reproduce con un
    # servidor propio que manda esa cabecera y una copia de la app cuya página se cambia.
    raiz22 = _tf.mkdtemp()
    for _n in ['index.html', 'sw.js', 'manifest.webmanifest']: _sh.copy(os.path.join(_app, _n), raiz22)
    for _d in ['js', 'css', 'vendor', 'assets']: _enlazar(os.path.join(_app, _d), os.path.join(raiz22, _d))
    class _H22(_hs.SimpleHTTPRequestHandler):
        def end_headers(self):
            if self.path.split('?')[0] in ('/', '/index.html'): self.send_header('Cache-Control', 'max-age=600')
            super().end_headers()
        def log_message(self, *a): pass
    srv22 = _hs.ThreadingHTTPServer(('127.0.0.1', 8095), _ft.partial(_H22, directory=raiz22))
    _th.Thread(target=srv22.serve_forever, daemon=True).start()
    ctx22 = b.new_context(viewport={'width': 390, 'height': 844})
    pg22 = ctx22.new_page(); err22 = []
    pg22.on('pageerror', lambda e: err22.append(str(e)))
    B22 = 'http://127.0.0.1:8095/'
    pg22.goto(B22); pg22.wait_for_timeout(1500)
    ok(esperar(pg22, "!!(navigator.serviceWorker && navigator.serviceWorker.controller)", 20000), 'la copia con caché de 10 minutos queda con su service worker')
    pg22.goto(B22); pg22.wait_for_timeout(1200)
    antes22 = pg22.inner_text('.pie p')
    _idx = os.path.join(raiz22, 'index.html')
    _t = open(_idx, encoding='utf-8').read().replace('Sistema de Registro de Plantaciones. Versión', 'Sistema de Registro de Plantaciones (publicación nueva). Versión', 1)
    open(_idx, 'w', encoding='utf-8').write(_t)
    pg22.goto(B22); pg22.wait_for_timeout(1500)
    despues22 = pg22.inner_text('.pie p')
    ok('publicación nueva' not in antes22 and 'publicación nueva' in despues22,
       'publicada una versión nueva, basta abrir la app una vez para verla aunque el servidor diga que la página dura 10 minutos: «%s»' % despues22[:70])
    pg22.context.set_offline(True)
    pg22.goto(B22); pg22.wait_for_timeout(1500)
    ok('Sistema de Registro de Plantaciones' in pg22.inner_text('.pie p') and pg22.is_visible('#vista-registrar, #vista-acceso'), 'y sin señal sigue abriendo')
    pg22.context.set_offline(False)
    ok(not err22, 'sin errores en consola: %s' % err22[:2])
    ctx22.close(); srv22.shutdown(); _desenlazar(raiz22); _sh.rmtree(raiz22, ignore_errors=True)

    # ---------- Catálogo de vehículos en el reporte ----------
    from pypdf import PdfReader as _Pdf23
    ctx23=b.new_context(viewport={'width':390,'height':844},geolocation={'latitude':19.4326,'longitude':-99.1332,'accuracy':5},permissions=['geolocation'],accept_downloads=True)
    pg23=ctx23.new_page(); err23=[]
    pg23.on('pageerror', lambda e: err23.append(str(e))); pg23.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err23.append(m.text))
    pg23.goto(BASE); pg23.wait_for_timeout(1200)
    def entrar23(uid):
        pg23.evaluate("document.getElementById('aviso').hidden = true")   # un aviso no tapa el menú de la cuenta
        if not pg23.is_visible('#sel-usuario-prueba'):
            pg23.evaluate("SRP.app.menuCuenta(false)"); pg23.click('#btn-cuenta'); pg23.click('#btn-cambiar-perfil'); pg23.wait_for_timeout(200)
        entrar_como(pg23, uid); pg23.wait_for_timeout(900)
    def catalogo23(tipo):
        pg23.evaluate("document.getElementById('aviso').hidden = true")
        pg23.evaluate("SRP.app.menuCuenta(false)"); pg23.click('.pestana[data-vista=configuracion]'); pg23.wait_for_timeout(300); pg23.click('.cfg-tarjeta[data-ir=catalogos]'); pg23.wait_for_timeout(400)
        pg23.click('#cat-tipos .chip[data-tipo=%s]' % tipo); pg23.wait_for_timeout(400)
    entrar23('u-admin-1')
    catalogo23('vehiculo')
    ths23=[t.strip() for t in pg23.eval_on_selector_all('#tabla-catalogo thead th','l=>l.map(x=>x.textContent)')]
    ok(pg23.locator('#tabla-catalogo tbody tr[data-id]').count()==16 and ths23[:3]==['Placa','Modelo','Tipo'] and 'Clave' not in ths23 and pg23.inner_text('#cat-cuenta').startswith('16 vehículos'),
       'Catálogos › Vehículos trae los 16 de las cuadrillas, con placa, modelo y tipo: %s · %s' % (ths23[:3], pg23.inner_text('#cat-cuenta')))
    v23=pg23.evaluate("[SRP.ref.catalogoPorId['v-PRU006'], SRP.ref.catalogoPorId['v-PRU011'], SRP.ref.catalogoPorId['v-PRU003']]")
    ok(v23[0]['nombre']=='PRU 006' and v23[0]['modelo']=='Dodge' and v23[0]['tipo_vehiculo']=='Estacas' and 'es_ficticio' not in v23[0] and v23[1]['tipo_vehiculo']=='Grúa' and v23[2]['tipo_vehiculo']=='Pick up',
       'escritos como el resto de los catálogos: «PRU 006», «Dodge», «Estacas», «Grúa», «Pick up», con placas ficticias de prueba')
    pg23.click('#btn-cat-agregar'); pg23.wait_for_timeout(300)
    ok(pg23.inner_text('#dlg-catalogo-titulo')=='Agregar vehículo' and pg23.inner_text('#etq-cat-nombre-texto')=='Placa' and pg23.is_visible('#cat-modelo') and pg23.is_visible('#cat-tipo-vehiculo')
       and not pg23.is_visible('#cat-clave') and not pg23.is_visible('#cat-cientifico'), 'el alta pide placa, modelo y tipo; la clave no se escribe')
    tipos23=pg23.eval_on_selector_all('#cat-tipos-vehiculo option','l=>l.map(o=>o.value)')
    ok(tipos23==['Doble cabina','Estacas','Grúa','Pick up','Pipa','Redilas'],'al escribir el tipo se proponen los que ya hay: %s' % tipos23)
    pg23.click('#btn-cat-guardar'); pg23.wait_for_timeout(300)
    e23=pg23.inner_text('#cat-errores')
    ok('Escriba la placa' in e23 and 'Escriba el modelo' in e23 and 'Escriba el tipo' in e23,'sin datos, dice qué falta: placa, modelo y tipo')
    pg23.fill('#cat-nombre','pru005'); pg23.fill('#cat-modelo','Dodge'); pg23.fill('#cat-tipo-vehiculo','estacas'); pg23.click('#btn-cat-guardar'); pg23.wait_for_timeout(300)
    ok(pg23.input_value('#cat-nombre')=='PRU005' and 'Ya existe un vehículo con esa placa' in pg23.inner_text('#cat-errores'),
       'la placa se escribe en mayúsculas, y una que ya está no se repite aunque falte el espacio')
    pg23.fill('#cat-nombre','abc 1234'); pg23.fill('#cat-modelo','Toyota'); pg23.fill('#cat-tipo-vehiculo','pick up'); pg23.click('#btn-cat-guardar'); pg23.wait_for_timeout(600)
    n23=pg23.evaluate("SRP.ref.deTipo('vehiculo').find(v => v.nombre === 'ABC 1234') || null")
    ok(n23 is not None and n23['clave']=='ABC1234' and n23['modelo']=='Toyota' and n23['tipo_vehiculo']=='Pick up' and not pg23.is_visible('#dlg-catalogo') and pg23.inner_text('#cat-cuenta').startswith('17 vehículos'),
       'uno nuevo queda con su placa en mayúsculas, la clave sin espacios y el tipo con inicial mayúscula')
    # La cabo: sus jornadas anteriores con vehículo dan los frecuentes
    entrar23('u-cabo-1')
    pg23.evaluate("""async () => { const base = { ubicacion: '', programa_id: 'p-refor', lat: 19.43, lng: -99.13, punto_origen: 'gps', gps_precision_m: 5, alcaldia_cve: '09015', alcaldia: 'Cuauhtémoc', colonia_cve: null, colonia: null,
        comentarios: '', cabo_id: 'u-cabo-1', estatus: 'cerrada', fecha_cierre: '2026-09-01T14:00:00Z', encargado_id: 'u-cabo-1', editado_por_id: null, fecha_ultima_edicion: null,
        arboles_previstos: 5, puntos_revisados: [], reporte_en: '2026-09-01T15:00:00Z', personal: '', apoyo: '', observaciones: '', chofer: '', hora: '' };
      const v = id => { const c = SRP.ref.catalogoPorId[id]; return { vehiculo_id: id, vehiculo_placa: c.nombre, vehiculo_modelo: c.modelo, vehiculo_tipo: c.tipo_vehiculo }; };
      const js = [['jv1', '2026-09-01', 'v-PRU012'], ['jv2', '2026-09-02', 'v-PRU012'], ['jv3', '2026-09-03', 'v-PRU010']].map(([id, fecha, veh]) => Object.assign({}, base, { id, nombre: 'Anterior ' + id, fecha, fecha_inicio: fecha + 'T08:00:00Z' }, v(veh)));
      await SRP.almacen._tx(['jornadas'], 'readwrite', tx => js.forEach(j => tx.objectStore('jornadas').put(j))); }""")
    iniciar_jornada(pg23,'Jornada con camioneta',HOY)
    pg23.click('#btn-ubicacion'); pg23.wait_for_timeout(700)
    pg23.fill('#campo-especie','aile'); pg23.wait_for_timeout(200); pg23.dispatch_event('.combo-opcion[data-id="ESP-0002"]','mousedown'); pg23.wait_for_timeout(150)
    pg23.click('#form-plantacion button[type=submit]'); pg23.wait_for_timeout(800)
    if pg23.is_visible('#dlg-resumen'): pg23.click('#btn-resumen-guardar'); pg23.wait_for_timeout(600)
    pg23.click('#btn-jornada-cerrar'); pg23.wait_for_timeout(300); pg23.click('#btn-confirmar-si'); pg23.wait_for_timeout(1000)
    reporte_de(pg23,'Jornada con camioneta')
    grupos23=pg23.evaluate("[...document.querySelectorAll('#cie-vehiculo optgroup')].map(g => g.label)")
    ultimo23=pg23.evaluate("[...document.querySelectorAll('#cie-vehiculo option')].slice(-1)[0].textContent")
    ok(grupos23==['Doble cabina','Estacas','Grúa','Pick up','Pipa','Redilas'] and ultimo23!='Otro vehículo' and pg23.locator('#cie-vehiculo option[value="__otro__"]').count()==0 and pg23.input_value('#cie-vehiculo')=='',
       'en el cierre, las placas van agrupadas por tipo, sin «Otro vehículo»; empieza sin vehículo: %s' % grupos23)
    chips23=pg23.eval_on_selector_all('#cie-vehiculo-frecuentes .chip','l=>l.map(x=>x.dataset.id)')
    ok(chips23==['v-PRU012','v-PRU010'] and 'Estacas' in pg23.inner_text('#cie-vehiculo-frecuentes .chip[data-id="v-PRU012"]'),
       'arriba, a un toque, los que más ha usado la cabo, el más usado primero: %s' % chips23)
    pg23.click('#cie-vehiculo-frecuentes .chip[data-id="v-PRU012"]'); pg23.wait_for_timeout(200)
    ok(pg23.input_value('#cie-vehiculo')=='v-PRU012' and pg23.inner_text('#cie-vehiculo-ficha')=='Ford · Estacas'
       and pg23.get_attribute('#cie-vehiculo-frecuentes .chip[data-id="v-PRU012"]','aria-pressed')=='true','un toque elige la placa, y el modelo y el tipo se ponen solos: Ford · Estacas')
    pg23.select_option('#cie-vehiculo','v-PRU005'); pg23.wait_for_timeout(200)
    c23=pg23.evaluate("SRP.reportes.cierrePrevisto()")
    ok(pg23.inner_text('#cie-vehiculo-ficha')=='Dodge · Estacas' and [c23['vehiculo_id'],c23['vehiculo_placa'],c23['vehiculo_modelo'],c23['vehiculo_tipo']]==['v-PRU005','PRU 005','Dodge','Estacas'],
       'eligiendo en la lista pasa igual, y la jornada guarda el vehículo y la copia de sus tres datos')
    pg23.click('#btn-cierre-generar'); pg23.wait_for_timeout(600)
    ok(all(t in pg23.inner_text('#previa-hoja') for t in ['Tipo: Estacas','Modelo: Dodge','Placas: PRU 005']),'la vista previa trae los datos del vehículo: tipo, modelo y placas')
    with pg23.expect_download() as d23: pg23.click('#btn-previa-generar')
    d23.value.save_as(sal('reporte_vehiculo.pdf'))
    t23=' '.join(' '.join((p.extract_text() or '') for p in _Pdf23(sal('reporte_vehiculo.pdf')).pages).split())
    ok(all(t in t23 for t in ['Tipo:','Modelo:','Placas:','Estacas','Dodge','PRU 005']),'y el PDF también')
    g23=pg23.evaluate("(async () => { const j = (await SRP.almacen.todos('jornadas')).find(x => x.nombre === 'Jornada con camioneta'); return [j.vehiculo_id, j.vehiculo_placa, j.vehiculo_modelo, j.vehiculo_tipo]; })()")
    ok(g23==['v-PRU005','PRU 005','Dodge','Estacas'],'guardado en la jornada: %s' % g23)
    # Sin vehículo: los tres datos quedan vacíos
    reporte_de(pg23,'Jornada con camioneta')
    ok(pg23.input_value('#cie-vehiculo')=='v-PRU005' and pg23.inner_text('#cie-vehiculo-ficha')=='Dodge · Estacas','al regenerar, el vehículo ya viene elegido')
    pg23.select_option('#cie-vehiculo',''); pg23.wait_for_timeout(200)
    c23=pg23.evaluate("SRP.reportes.cierrePrevisto()")
    ok(c23['vehiculo_id'] is None and c23['vehiculo_placa']=='' and c23['vehiculo_modelo']=='' and c23['vehiculo_tipo']=='' and pg23.is_hidden('#cie-vehiculo-ficha'),'«Sin vehículo» guarda los tres datos vacíos')
    # Una jornada de antes del catálogo con la placa escrita a mano se reconoce si la placa está
    pg23.evaluate("SRP.reportes.prepararVehiculo({ vehiculo_placa: 'pru009', vehiculo_modelo: 'Camión' })"); pg23.wait_for_timeout(200)
    ok(pg23.input_value('#cie-vehiculo')=='v-PRU009' and pg23.inner_text('#cie-vehiculo-ficha')=='Internacional · Redilas','una placa escrita a mano antes del catálogo se reconoce: PRU009 → PRU 009, Internacional · Redilas')
    pg23.evaluate("SRP.reportes.prepararVehiculo({ vehiculo_placa: 'DEM-123', vehiculo_modelo: 'Camioneta de redilas' })"); pg23.wait_for_timeout(200)
    ok(pg23.input_value('#cie-vehiculo')=='' and 'DEM-123' not in pg23.inner_text('#dlg-cierre'),'y una que no está abre sin vehículo: lo escrito a mano no se ofrece')
    pg23.click('#btn-cierre-cerrar'); pg23.wait_for_timeout(200)
    # La coordinación ve los frecuentes del encargado de esa jornada
    entrar23('u-coord-1')
    reporte_de(pg23,'Jornada con camioneta')
    ok(pg23.input_value('#cie-encargado')=='u-cabo-1' and pg23.eval_on_selector_all('#cie-vehiculo-frecuentes .chip','l=>l.map(x=>x.dataset.id)')==['v-PRU012','v-PRU010'],
       'la coordinación ve los frecuentes del encargado de la jornada (la cabo)')
    pg23.click('#btn-cierre-cerrar'); pg23.wait_for_timeout(200)
    # Uso en el catálogo: un vehículo con jornadas no se elimina
    entrar23('u-admin-1'); catalogo23('vehiculo')
    uso23=pg23.inner_text('#tabla-catalogo tr[data-id="v-PRU012"]')
    acc23=pg23.eval_on_selector_all('#tabla-catalogo tr[data-id="v-PRU012"] button[data-accion]','l=>l.map(x=>x.dataset.accion)')
    ok('2 jornadas' in uso23 and 'eliminar' not in acc23 and 'estado' in acc23,'en Catálogos, el vehículo dice en cuántas jornadas se usó y no se elimina: se desactiva')
    # Un teléfono con capturas de la versión anterior recibe los vehículos sin perder nada
    antes23=pg23.evaluate("(async () => (await SRP.almacen.todos('jornadas')).length)()")
    pg23.evaluate("""async () => { localStorage.setItem(SRP.CONFIG.CLAVE_SELLO, 'sello-viejo');
      await SRP.almacen._tx(['vehiculos'], 'readwrite', tx => SRP.ref.deTipo('vehiculo').forEach(v => tx.objectStore('vehiculos').delete(v.id))); }""")
    pg23.reload(); pg23.wait_for_timeout(1800)
    m23=pg23.evaluate("(async () => ({ arranque: SRP.almacen.arranque, n: SRP.ref.deTipo('vehiculo').length, abc: !!SRP.ref.deTipo('vehiculo').find(v => v.nombre === 'ABC 1234'), jornadas: (await SRP.almacen.todos('jornadas')).length }))()")
    ok(m23['arranque']=='conservado' and m23['n']==16 and not m23['abc'] and m23['jornadas']==antes23,
       'un teléfono con capturas de la versión anterior recibe los 16 vehículos y conserva sus %d jornadas: %s' % (antes23, m23))
    # Los datos de demostración usan los vehículos del catálogo
    d23=pg23.evaluate("""(async () => { await SRP.demo.cargar(); const j = (await SRP.almacen.todos('jornadas')).filter(x => SRP.demo.es(x.id) && x.reporte_en && x.organizacion_id === 'o-sedema');
      const bien = j.filter(x => x.vehiculo_id && SRP.ref.catalogoPorId[x.vehiculo_id] && x.vehiculo_placa === SRP.ref.catalogoPorId[x.vehiculo_id].nombre && x.vehiculo_tipo === SRP.ref.catalogoPorId[x.vehiculo_id].tipo_vehiculo).length;
      const r = await SRP.demo.quitar(); return { total: j.length, bien }; })()""")
    ok(d23['total']>300 and d23['bien']==d23['total'],'los datos de demostración usan los vehículos del catálogo en cada reporte de la Secretaría: %d de %d' % (d23['bien'], d23['total']))
    ok(not err23,'sin errores en consola: %s' % err23[:2])
    ctx23.close()

    # ---------- El reporte de la jornada por secciones ----------
    from pypdf import PdfReader as _Pdf24
    ctx24=b.new_context(viewport={'width':390,'height':844},accept_downloads=True)
    pg24=ctx24.new_page(); err24=[]
    pg24.on('pageerror', lambda e: err24.append(str(e))); pg24.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err24.append(m.text))
    pg24.goto(BASE); pg24.wait_for_timeout(1200)
    pg24.select_option('#sel-usuario-prueba','u-admin-1'); pg24.click('#btn-entrar-prueba'); pg24.wait_for_timeout(900)
    ok(pg24.evaluate("[SRP.util.fechaLarga('2026-09-24'), SRP.util.fechaLarga('2026-01-04')]")==['Jueves 24 de septiembre de 2026','Domingo 4 de enero de 2026'],
       'la fecha del reporte sale completa: «Jueves 24 de septiembre de 2026»')
    # Una jornada de demostración con reporte, muchos árboles y observaciones
    pg24.evaluate("SRP.demo.cargar()"); pg24.evaluate("SRP.app.mostrarVista('jornadas')"); pg24.wait_for_timeout(1200)
    pg24.evaluate("SRP.jornadas.aplicarAtajo('todas')"); pg24.wait_for_timeout(800)
    jid24=pg24.evaluate("(() => { const l = SRP.jornadas._todas.filter(j => j.estatus === 'cerrada' && !SRP.jornadas.compartida(j.dato)).filter(j => j.registros.length >= 12 && j.dato && j.dato.vehiculo_id && j.dato.observaciones && j.dato.apoyo); return (l[0] || SRP.jornadas._todas.filter(j => j.estatus === 'cerrada' && !SRP.jornadas.compartida(j.dato)).find(j => j.registros.length >= 12 && ((j.dato && j.dato.organizacion_id) || 'o-sedema') === 'o-sedema')).id; })()")
    pg24.evaluate("(id => { const j = SRP.jornadas._todas.filter(j => j.estatus === 'cerrada' && !SRP.jornadas.compartida(j.dato)).find(x => x.id === id); SRP.reportes.abrir(j.registros, j.fecha, j.cabo_id, j); })('%s')" % jid24); pg24.wait_for_timeout(800)
    pg24.fill('#cie-hora','13:40'); pg24.click('#btn-cierre-generar'); pg24.wait_for_timeout(800)
    m24=pg24.evaluate("""(() => { const v = SRP.reportes.vistaPrevia; const m = SRP.reportes.modelo(v.registros, v.cierre, v.fecha, v.jornada);
      return { cabo: m.cabo, cifras: m.cifras.map(c => c.texto), ident: m.identificacion.map(x => x[0]), personal: m.personal.map(x => x[0]), vehiculo: m.vehiculo.map(x => x[0]),
        dia: m.identificacion.find(x => x[0] === 'Día de la jornada')[1], sumaPct: m.totales.reduce((s, t) => s + t.n, 0) === m.total && m.totales.every(t => t.pctTexto === SRP.indicadores.textoPct1(t.n, m.total)) &&
          (Math.round(m.totales.reduce((s, t) => s + t.pct, 0) * 10) === 1000 || (Math.abs(m.totales.reduce((s, t) => s + t.pct, 0) - 100) < 1 && m.notaTotales.includes('redondeado a un decimal'))),
        sumaDist: m.graficas.distribucion.reduce((s, d) => s + d.pct, 0), dist: m.graficas.distribucion.map(d => d.clave),
        h3: [...document.querySelectorAll('#previa-hoja .previa-apartado h3')].map(h => h.textContent) }; })()""")
    ok(m24['cabo'] and m24['cifras']==['árboles plantados','previstos en la jornada','de lo previsto','especies','nativas o endémicas'],'arriba, el nombre del cabo y cinco cifras: plantados, previstos, avance, especies y nativas o endémicas')
    ok(m24['ident'][:3]==['Nombre de la jornada','Día de la jornada','Alcaldía'] and 'Programa' in m24['ident'] and 'Árboles previstos' not in m24['ident'] and 'Hora de finalización' in m24['ident'] and 'Observaciones del cierre' in m24['ident']
       and re.fullmatch(r'(Lunes|Martes|Miércoles|Jueves|Viernes|Sábado|Domingo) \d{1,2} de [a-z]+ de 20\d\d', m24['dia']) is not None,
       'bajo el nombre del cabo, los datos de la jornada con el día completo; lo previsto va en las cifras: %s · %s' % (m24['dia'], m24['ident']))
    ok(m24['personal'][:2]==['Personal participante','Personal de apoyo'] and m24['vehiculo']==['Tipo','Modelo','Placas'],'el personal (con chófer) y el vehículo: tipo, modelo y placas')
    # El croquis primero, para que quepa en la primera página; personal y vehículo al final; la distribución, bajo los totales
    ok(m24['h3']==['1. Croquis de la jornada','2. Ejemplares plantados','3. Totales por especie','4. Personal','5. Datos del vehículo'],
       'las secciones van en el orden pedido y numeradas: %s' % m24['h3'])
    tot24=pg24.eval_on_selector_all('#previa-hoja .previa-apartado:nth-of-type(3) thead th','l=>l.map(x=>x.textContent)')
    pie24=pg24.eval_on_selector_all('#previa-hoja .previa-apartado:nth-of-type(3) tfoot td','l=>l.map(x=>x.textContent)')
    ok(tot24==['Especie','Distribución','Ejemplares','% del total'] and pie24[-1]=='100 %' and m24['sumaPct'] and 97<=m24['sumaDist']<=100,
       'los totales por especie traen su distribución y el porcentaje del total con un decimal; suman 100 o el reporte advierte el redondeo')
    gr24=pg24.evaluate("({ barras: document.querySelectorAll('#previa-hoja .previa-barra-fila').length, apilada: document.querySelectorAll('#previa-hoja .previa-apilada rect').length, meta: !!document.querySelector('#previa-hoja .previa-meta'), titulos: [...document.querySelectorAll('#previa-hoja .previa-grafica .previa-subtitulo')].map(e => e.textContent), leyenda: document.querySelector('#previa-hoja .previa-leyenda').textContent })")
    ok(gr24['barras']==0 and gr24['apilada']==len(m24['dist']) and not gr24['meta'] and gr24['titulos']==[] and 'Nativa:' in gr24['leyenda'] and 'Ejemplares por especie' not in pg24.inner_text('#previa-hoja'),'una sola gráfica, la distribución de las especies: el conteo por especie lo da la tabla de totales y el avance, la franja de cifras: %s' % gr24)
    ok(pg24.evaluate("getComputedStyle(document.querySelector('#previa-hoja .previa-dato b')).fontWeight")=='700','cada dato dice su nombre en negritas')
    ok(pg24.evaluate("document.querySelector('#previa-hoja').scrollWidth <= document.querySelector('#previa-hoja').clientWidth + 1"),'la vista previa no se sale de lado en el teléfono')
    with pg24.expect_download() as d24: pg24.click('#btn-previa-generar')
    d24.value.save_as(sal('reporte_secciones.pdf'))
    t24=' '.join(' '.join((p.extract_text() or '') for p in _Pdf24(sal('reporte_secciones.pdf')).pages).split())
    ok(all(x in t24 for x in ['REPORTE DE LA JORNADA DE PLANTACIÓN','Nombre del cabo:','Nombre de la jornada:','1. CROQUIS DE LA JORNADA','2. EJEMPLARES PLANTADOS',
       '3. TOTALES POR ESPECIE','Distribución de las especies','4. PERSONAL','5. DATOS DEL VEHÍCULO','Día de la jornada:','Placas:']) and '6. ' not in t24 and 'Ejemplares por especie' not in t24 and 'Avance contra lo previsto' not in t24 and 'Folio' not in t24,
       'el PDF trae la franja del cabo con los datos de la jornada y cinco secciones, con la distribución bajo los totales como única gráfica, sin folios')
    # El peso varía con la imagen del croquis, según el sitio de la jornada: entre 200 y 300 KB
    ok(os.path.getsize(sal('reporte_secciones.pdf')) < 350000,'y sigue pesando poco: %d KB' % (os.path.getsize(sal('reporte_secciones.pdf'))//1024))
    # El croquis encuadra todos los puntos llenando el lienzo, y aparta los que se enciman
    cr24=pg24.evaluate("""(() => { const C = SRP.croquis; const pts = [[19.4326,-99.1332],[19.43262,-99.13318],[19.43265,-99.13316],[19.43261,-99.13321],[19.4326,-99.1332]].map(([lat,lng]) => ({ lat, lng }));
      const e = C.encuadre(pts); const reales = pts.map(p => { const q = C.aPixel(p.lat, p.lng, e.z); return { x: q.x - e.origenX, y: q.y - e.origenY }; });
      const r = C.radio(pts.length); const pos = C.acomodar(reales, r); let min = 1e9;
      for (let i = 0; i < pos.length; i++) for (let k = i + 1; k < pos.length; k++) min = Math.min(min, Math.hypot(pos[i].x - pos[k].x, pos[i].y - pos[k].y));
      const lejos = [{ lat: 19.4326, lng: -99.1332 }, { lat: 19.4376, lng: -99.1282 }]; const e2 = C.encuadre(lejos);
      const a = C.aPixel(19.4376, -99.1332, e2.z), b2 = C.aPixel(19.4326, -99.1282, e2.z);
      return { z: e.z, min, r, dentro: pos.every(p => p.x > 0 && p.x < C.ANCHO && p.y > 0 && p.y < C.ALTO), llena: Math.round((b2.y - a.y) / (C.ALTO * (1 - 2 * C.MARGEN)) * 100), z2: e2.z }; })()""")
    ok(cr24['z']==20 and cr24['min'] >= 2*cr24['r'] and cr24['dentro'],'cinco árboles a un par de metros (dos en el mismo punto): ningún número se encima con otro (%d px entre centros, radio %d)' % (cr24['min'], cr24['r']))
    ok(cr24['llena']==100 and cr24['z2']!=int(cr24['z2']),'el encuadre usa el acercamiento exacto para que los puntos llenen el croquis: %s %%, nivel %.2f' % (cr24['llena'], cr24['z2']))
    pg24.evaluate("SRP.demo.quitar()")
    ok(not err24,'sin errores en consola: %s' % err24[:2])
    ctx24.close()

    # ---------- Comentarios por ejemplar, originales fuera del sitio y jsPDF al día ----------
    from pypdf import PdfReader as _Pdf24
    ctx25=b.new_context(viewport={'width':390,'height':844},accept_downloads=True)
    pg25=ctx25.new_page(); err25=[]
    pg25.on('pageerror', lambda e: err25.append(str(e))); pg25.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err25.append(m.text))
    pg25.goto(BASE); pg25.wait_for_timeout(1200)
    pg25.select_option('#sel-usuario-prueba','u-admin-1'); pg25.click('#btn-entrar-prueba'); pg25.wait_for_timeout(900)
    v25=pg25.evaluate("(() => { const J = window.jspdf.jsPDF; const d = new J(); return { v: J.version, tabla: typeof d.autoTable }; })()")
    ok(v25['v']=='4.2.1' and v25['tabla']=='function','jsPDF al día (%s) y la tabla del reporte sigue disponible' % v25['v'])
    st25=pg25.evaluate("fetch('assets/fuentes/UGA_CDMX.geojson', { cache: 'no-store' }).then(r => r.status)")
    ok(st25==404,'los archivos originales no están dentro del sitio (assets/fuentes da %s)' % st25)
    pg25.evaluate("SRP.demo.cargar()"); pg25.evaluate("SRP.app.mostrarVista('jornadas')"); pg25.wait_for_timeout(1200)
    pg25.evaluate("SRP.jornadas.aplicarAtajo('todas')"); pg25.wait_for_timeout(800)
    # Una jornada con varios árboles: sin comentarios, y luego con dos (uno de dos renglones y espacios de sobra)
    abrir25 = """(conComentarios => { const j = SRP.jornadas._todas.filter(j => j.estatus === 'cerrada' && !SRP.jornadas.compartida(j.dato)).find(x => x.registros.length >= 6 && ((x.dato && x.dato.organizacion_id) || 'o-sedema') === 'o-sedema');
      const regs = j.registros.map(r => Object.assign({}, r, { comentarios: '', sitio_plantacion: 'suelo' }));
      if (conComentarios) { regs[1].comentarios = '  Junto a la banqueta.\\n\\n Cepa   profunda. '; regs[4].comentarios = 'Tutor colocado.'; }
      SRP.reportes.abrir(regs, j.fecha, j.cabo_id, j); })"""
    pg25.evaluate(abrir25 + '(false)'); pg25.wait_for_timeout(700)
    pg25.fill('#cie-hora','12:10'); pg25.click('#btn-cierre-generar'); pg25.wait_for_timeout(800)
    sin25=pg25.evaluate("[...document.querySelector('#previa-hoja table').querySelectorAll('thead th')].map(x => x.textContent)")
    ok(sin25==['N.º','Especie','Calle','Precisión'],'sin comentarios en los árboles, la tabla de ejemplares no lleva la columna (la de la calle sí: la demostración la trae): %s' % sin25)
    pg25.evaluate("SRP.app.mostrarVista('jornadas')"); pg25.wait_for_timeout(600)
    pg25.evaluate(abrir25 + '(true)'); pg25.wait_for_timeout(700)
    pg25.fill('#cie-hora','12:10'); pg25.click('#btn-cierre-generar'); pg25.wait_for_timeout(800)
    con25=pg25.evaluate("""(() => { const t = document.querySelector('#previa-hoja table');
      return { cab: [...t.querySelectorAll('thead th')].map(x => x.textContent), filas: [...t.querySelectorAll('tbody tr')].map(tr => [...tr.children].map(td => td.innerText)),
        h3: [...document.querySelectorAll('#previa-hoja .previa-apartado h3')].map(h => h.textContent),
        ancho: document.querySelector('#previa-hoja').scrollWidth <= document.querySelector('#previa-hoja').clientWidth + 1 }; })()""")
    ok(con25['cab'][-1]=='Comentario' and not any('Comentarios por ejemplar' in h for h in con25['h3']),'los comentarios van en la tabla de ejemplares, en su columna, sin sección aparte: %s' % con25['cab'])
    ok(con25['filas'][1][-1]=='Junto a la banqueta.\nCepa profunda.' and con25['filas'][4][-1]=='Tutor colocado.' and con25['filas'][0][-1]=='',
       'cada árbol con su comentario en su renglón y el texto limpio: %s' % [f[-1] for f in con25['filas'][:5]])
    ok(con25['ancho'],'y la vista previa no se sale de lado en el teléfono')
    with pg25.expect_download() as d25: pg25.click('#btn-previa-generar')
    d25.value.save_as(sal('reporte_comentarios.pdf'))
    t25=' '.join(' '.join((p.extract_text() or '') for p in _Pdf24(sal('reporte_comentarios.pdf')).pages).split())
    ok('COMENTARIOS POR EJEMPLAR' not in t25 and 'Tutor colocado.' in t25 and 'Cepa profunda.' in t25 and t25.index('Tutor colocado.') < t25.index('TOTALES POR ESPECIE'),
       'el PDF, hecho con jsPDF 4.2.1, trae los comentarios en la tabla de ejemplares')
    pg25.evaluate("SRP.demo.quitar()")
    ok(not err25,'sin errores en consola: %s' % err25[:2])
    ctx25.close()

    # ---------- Colores por significado; lo institucional, sólo en el PDF ----------
    ctx26=b.new_context(viewport={'width':390,'height':844},accept_downloads=True)
    pg26=ctx26.new_page(); err26=[]
    pg26.on('pageerror', lambda e: err26.append(str(e))); pg26.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err26.append(m.text))
    pg26.goto(BASE); pg26.wait_for_timeout(1200)
    pg26.select_option('#sel-usuario-prueba','u-admin-1'); pg26.click('#btn-entrar-prueba'); pg26.wait_for_timeout(900)
    pg26.evaluate("SRP.demo.cargar()"); pg26.wait_for_timeout(800)
    # Ningún elemento de pantalla (fuera de la vista previa del reporte) se pinta con guinda o dorado
    barrer26 = """() => { const inst = ['rgb(157, 33, 72)', 'rgb(178, 142, 92)', 'rgb(122, 24, 56)']; const hallados = [];
      for (const e of document.querySelectorAll('body *')) {
        if (e.closest('#previa-hoja, .previa-hoja, #croquis, canvas')) continue;
        const r = e.getBoundingClientRect(); if (!r.width || !r.height) continue;
        const c = getComputedStyle(e);
        for (const k of ['color', 'backgroundColor', 'borderTopColor', 'borderLeftColor', 'borderBottomColor', 'fill', 'stroke', 'outlineColor'])
          if (inst.includes(c[k]) && !(k.startsWith('border') && c[k.replace('Color', 'Width')] === '0px') && !(k === 'outlineColor' && c.outlineStyle === 'none'))
            hallados.push((e.id || e.className.baseVal || e.className || e.tagName) + ':' + k);
      } return hallados; }"""
    hall26=[]
    for vista in ['registrar','jornadas','registros','catalogos','usuarios','supervision']:
        pg26.evaluate("SRP.app.mostrarVista('%s')" % vista); pg26.wait_for_timeout(700)
        hall26 += [vista+' › '+h for h in pg26.evaluate(barrer26)]
    pg26.evaluate("SRP.app.mostrarVista('jornadas')"); pg26.wait_for_timeout(600)
    pg26.locator('#lista-jornadas .jornada .jornada-boton').first.click(); pg26.wait_for_timeout(900)
    hall26 += ['detalle › '+h for h in pg26.evaluate(barrer26)]
    ok(not hall26,'en pantalla no queda guinda ni dorado: la identidad la da el logotipo: %s' % hall26[:6])
    # El semáforo de los puntos: siempre círculos; azul sólo para el elegido
    pin26=pg26.evaluate("""() => { const d = document.createElement('div'); d.innerHTML = ['', 'rev', 'err', 'ok'].map(t => '<div class="pin-num"><span data-tono="' + t + '">1</span></div><span class="punto-num" data-tono="' + t + '">1</span>').join('');
      document.body.appendChild(d); const g = e => getComputedStyle(e);
      const r = [...d.querySelectorAll('.pin-num span')].map((s, i) => [g(s).backgroundColor, g(s).color, g(s).borderRadius, g(d.querySelectorAll('.punto-num')[i]).backgroundColor]);
      d.querySelector('.pin-num').classList.add('elegido'); const sel = g(d.querySelector('.pin-num span')).outlineColor; d.remove(); return { r, sel }; }""")
    ok([x[0] for x in pin26['r']]==['rgb(255, 255, 255)','rgb(244, 166, 42)','rgb(198, 40, 40)','rgb(30, 122, 70)'] and all(x[2]=='50%' for x in pin26['r'])
       and [x[3] for x in pin26['r']]==[x[0] for x in pin26['r']] and pin26['sel']=='rgb(27, 95, 170)',
       'puntos del mapa y de la lista, siempre círculos: sin aviso blanco, por revisar ámbar, lejos rojo, revisado verde; el elegido con anillo azul: %s' % pin26)
    ley26=pg26.eval_on_selector_all('.leyenda-jornada > span','l=>l.map(x=>x.textContent.trim())')
    ok(ley26==['Correcto','Por revisar','Lejos del resto','Revisado','Sustituto'],'la leyenda del mapa dice los cuatro estados y el sustituto; el blanco es «Correcto»: %s' % ley26)
    mini26=pg26.evaluate("""(() => { const j = { registros: [{ id: 'a', lat: 19.40, lng: -99.10 }, { id: 'b', lat: 19.41, lng: -99.11 }, { id: 'c', lat: 19.42, lng: -99.12 }, { id: 'd', lat: 19.43, lng: -99.13 }] };
      const av = { b: [{ tipo: 'precision' }], c: [{ tipo: 'lejos' }], d: [{ tipo: 'lejos' }] };
      const t = document.createElement('div'); t.innerHTML = SRP.jornadas.miniatura(j, av, ['d']); return [...t.querySelectorAll('circle')].map(c => c.dataset.tono); })()""")
    ok(mini26==['','rev','err','ok'],'la miniatura de la tarjeta usa el mismo semáforo y refleja los revisados: %s' % mini26)
    # Contrastes de los colores de significado
    con26=pg26.evaluate("""() => { const v = n => getComputedStyle(document.documentElement).getPropertyValue('--' + n).trim();
      const L = h => { const c = h.replace('#', '').match(/../g).map(x => parseInt(x, 16) / 255).map(x => x <= .03928 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4); return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]; };
      const cr = (a, b) => { const x = L(v(a)), y = L(v(b)); return Math.round((Math.max(x, y) + .05) / (Math.min(x, y) + .05) * 100) / 100; };
      return { acento: cr('acento', 'fondo'), exito: cr('exito', 'fondo'), error: cr('error', 'fondo'), editar: cr('editar', 'editar-fondo'), gris: cr('gris', 'fondo'), ambar: cr('texto', 'atencion-relleno') }; }""")
    ok(all(x >= 4.5 for x in con26.values()),'cada color de significado pasa 4.5:1 con su fondo: %s' % con26)
    # Editar es neutro con lápiz; el ámbar queda para «atención»
    ed26=pg26.evaluate("(() => { const b = document.createElement('button'); b.className = 'btn btn-editar'; document.body.appendChild(b); const c = getComputedStyle(b); const r = [c.backgroundColor, c.color]; b.remove(); return r; })()")
    ok(ed26==['rgb(255, 255, 255)','rgb(30, 35, 39)'],'el botón de corregir es neutro: fondo blanco y texto oscuro: %s' % ed26)
    # El PDF conserva la paleta institucional; la gráfica de origen, colores lógicos
    col26=pg26.evaluate("(() => { const C = SRP.reportes.colores(); return { guinda: C.guinda, dorado: C.dorado, gris: C.gris, fila: C.fila, dist: C.dist }; })()")
    ok(col26['guinda']==[157,33,72] and col26['dorado']==[178,142,92] and col26['gris']==[85,88,90] and col26['fila']==[247,241,243]
       and col26['dist']=={'nativa':[30,122,70],'endemica':[20,83,45],'exotica':[178,142,92],'invasora':[198,40,40],'otra':[196,201,206]},
       'el PDF sigue en guinda, dorado y gris; la gráfica de origen va en verde, verde oscuro, dorado, rojo y gris claro: %s' % col26['dist'])
    pg26.evaluate("SRP.app.mostrarVista('jornadas')"); pg26.wait_for_timeout(800)
    pg26.evaluate("SRP.jornadas.aplicarAtajo('todas')"); pg26.wait_for_timeout(800)
    pg26.evaluate("(() => { const j = SRP.jornadas._todas.filter(j => j.estatus === 'cerrada' && !SRP.jornadas.compartida(j.dato)).find(x => x.registros.length >= 6 && ((x.dato && x.dato.organizacion_id) || 'o-sedema') === 'o-sedema'); SRP.reportes.abrir(j.registros, j.fecha, j.cabo_id, j); })()"); pg26.wait_for_timeout(700)
    pg26.fill('#cie-hora','12:10'); pg26.click('#btn-cierre-generar'); pg26.wait_for_timeout(800)
    pv26=pg26.evaluate("[getComputedStyle(document.querySelector('#previa-hoja .previa-titulo')).color, getComputedStyle(document.querySelector('#previa-hoja .previa-apartado h3')).backgroundColor]")
    ok(pv26==['rgb(157, 33, 72)','rgb(157, 33, 72)'],'la vista previa del reporte, que reproduce el PDF, sigue en guinda: %s' % pv26)
    pg26.evaluate("SRP.demo.quitar()")
    ok(not err26,'sin errores en consola: %s' % err26[:2])
    ctx26.close()

    # ---------- «Correcto», tuerca sin círculo y «Hoy» sin año ni mes ----------
    ctx27=b.new_context(viewport={'width':390,'height':844})
    pg27=ctx27.new_page(); err27=[]
    pg27.on('pageerror', lambda e: err27.append(str(e))); pg27.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err27.append(m.text))
    pg27.goto(BASE); pg27.wait_for_timeout(1200)
    pg27.select_option('#sel-usuario-prueba','u-admin-1'); pg27.click('#btn-entrar-prueba'); pg27.wait_for_timeout(900)
    pg27.evaluate("SRP.demo.cargar()"); pg27.wait_for_timeout(800)
    # Año y mes no son listas: son periodos rápidos dentro de «Un periodo»
    pg27.evaluate("SRP.app.mostrarVista('registros')"); pg27.wait_for_timeout(700)
    pg27.evaluate("document.querySelector('#filtro-periodo [data-rapido=mes]').click()"); pg27.wait_for_timeout(400)
    rm27=pg27.evaluate("(() => { const h = SRP.util.fechaHoy().slice(0, 7); return [document.querySelector('#filtro-periodo [data-rapido=mes]').getAttribute('aria-pressed'), SRP.registros.filtrados.every(r => r.fecha_plantacion.startsWith(h)), document.getElementById('caja-filtro-anio') === null]; })()")
    pg27.evaluate("document.querySelector('#filtro-periodo [data-rapido=anio]').click()"); pg27.wait_for_timeout(400)
    ra27=pg27.evaluate("(() => { const h = SRP.util.fechaHoy().slice(0, 4); return [document.querySelector('#filtro-periodo [data-rapido=anio]').getAttribute('aria-pressed'), SRP.registros.filtrados.length > 0 && SRP.registros.filtrados.every(r => r.fecha_plantacion.startsWith(h)), document.getElementById('filtro-mas-filtros-texto').textContent]; })()")
    pg27.evaluate("SRP.registros.aplicarAtajo('todos')"); pg27.wait_for_timeout(400)
    ok(rm27==['true',True,True] and ra27[0]=='true' and ra27[1] and ra27[2]=='Más filtros','en Registros, «Este mes» y «Este año» de «Un periodo» filtran el periodo en curso; el periodo no cuenta en «Más filtros»: %s · %s' % (rm27, ra27))
    pg27.evaluate("SRP.app.mostrarVista('jornadas')"); pg27.wait_for_timeout(700)
    # Bajo carga la vista tarda en tomar el atajo (va plegado en el teléfono): si no quedó marcado, se toca otra vez
    for _ in range(3):
        pg27.evaluate("document.querySelector('#jornada-periodo [data-rapido=mes]').click()")
        if esperar(pg27, "document.querySelector('#jornada-periodo [data-rapido=mes]').getAttribute('aria-pressed') === 'true'", 5000): break
    jm27=pg27.evaluate("(() => { const h = SRP.util.fechaHoy().slice(0, 7); return [document.querySelector('#jornada-periodo [data-rapido=mes]').getAttribute('aria-pressed'), SRP.jornadas.lista.every(j => j.fecha.startsWith(h)), document.getElementById('caja-jornada-anio') === null]; })()")
    pg27.evaluate("document.querySelector('#jornada-periodo [data-rapido=anio]').click()"); pg27.wait_for_timeout(500)
    esperar(pg27, "document.querySelector('#jornada-periodo [data-rapido=anio]').getAttribute('aria-pressed') === 'true'", 5000)   # bajo carga, la lista tarda en repintarse
    ja27=pg27.evaluate("(() => { const h = SRP.util.fechaHoy().slice(0, 4); return [document.querySelector('#jornada-periodo [data-rapido=anio]').getAttribute('aria-pressed'), SRP.jornadas.lista.length > 0 && SRP.jornadas.lista.every(j => j.fecha.startsWith(h)), document.getElementById('jornada-mas-filtros-texto').textContent]; })()")
    pg27.evaluate("SRP.jornadas.aplicarAtajo('todas')"); pg27.wait_for_timeout(500)
    ok(jm27==['true',True,True] and ja27[0]=='true' and ja27[1] and ja27[2]=='Más filtros','en Jornadas, igual: %s · %s' % (jm27, ja27))
    # La tuerca es sólo su icono: sin círculo ni contorno, con su área de toque
    pg27.locator('#lista-jornadas .jornada .jornada-boton').first.click(); pg27.wait_for_selector('#jornada-lista .btn-tuerca')
    tu27=pg27.evaluate("(() => { const b = document.querySelector('#jornada-lista .btn-tuerca'); const c = getComputedStyle(b); const r = b.getBoundingClientRect(); return [c.borderRadius, c.backgroundColor, c.borderTopColor, Math.round(r.width), Math.round(r.height)]; })()")
    ok(tu27[0]!='50%' and tu27[1]=='rgba(0, 0, 0, 0)' and tu27[2]=='rgba(0, 0, 0, 0)' and tu27[3]>=48 and tu27[4]>=48,'la tuerca es sólo su icono, sin círculo ni contorno, y se toca igual de fácil: %s' % tu27)
    pg27.evaluate("SRP.demo.quitar()")
    ok(not err27,'sin errores en consola: %s' % err27[:2])
    ctx27.close()

    # ---------- «previstos», Supervisión con % y de diez en diez, barras contra el total ----------
    ctx28=b.new_context(viewport={'width':390,'height':844})
    pg28=ctx28.new_page(); err28=[]
    pg28.on('pageerror', lambda e: err28.append(str(e))); pg28.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err28.append(m.text))
    pg28.goto(BASE); pg28.wait_for_timeout(1200)
    pg28.select_option('#sel-usuario-prueba','u-admin-1'); pg28.click('#btn-entrar-prueba'); pg28.wait_for_timeout(900)
    # Cantidades iguales, mismo porcentaje: 3 de 19 es 16 % siempre
    pc28=pg28.evaluate("SRP.reportes.porcentajes([3, 2, 2, 2, 2, 1, 1, 1, 1, 1, 1, 1, 1], 19)")
    ok(pc28[0]==16 and len(set(pc28[1:5]))==1 and len(set(pc28[5:]))==1 and 97<=sum(pc28)<=100,'cantidades iguales llevan el mismo porcentaje y 3 de 19 es 16 %%: %s' % pc28)
    pg28.evaluate("SRP.demo.cargar()")
    # El reporte: «Otras N especies» con su propio porcentaje y la barra medida contra el total
    pg28.evaluate("SRP.app.mostrarVista('jornadas')"); pg28.wait_for_timeout(2500)
    pg28.evaluate("SRP.jornadas.aplicarAtajo('todas')"); pg28.wait_for_timeout(1500)
    pg28.evaluate("(() => { const j = SRP.jornadas._todas.filter(j => j.estatus === 'cerrada' && !SRP.jornadas.compartida(j.dato)).find(x => new Set(x.registros.map(r => r.especie_id)).size > 10 && ((x.dato && x.dato.organizacion_id) || 'o-sedema') === 'o-sedema') || SRP.jornadas._todas.filter(j => j.estatus === 'cerrada' && !SRP.jornadas.compartida(j.dato)).find(x => x.registros.length >= 6 && ((x.dato && x.dato.organizacion_id) || 'o-sedema') === 'o-sedema'); SRP.reportes.abrir(j.registros, j.fecha, j.cabo_id, j); })()")
    pg28.wait_for_timeout(700); pg28.fill('#cie-hora','12:10'); pg28.click('#btn-cierre-generar'); pg28.wait_for_timeout(900)
    ot28=pg28.evaluate("""(() => { const v = SRP.reportes.vistaPrevia; const m = SRP.reportes.modelo(v.registros, v.cierre, v.fecha, v.jornada);
      return { sinBarras: !m.graficas.especies && !m.notaEspecies, especies: m.totales.length, suma: m.totales.reduce((s, t) => s + t.n, 0), total: m.total }; })()""")
    ok(ot28['sinBarras'] and ot28['suma']==ot28['total'] and 'La barra completa equivale' not in pg28.inner_text('#previa-hoja') and pg28.locator('#previa-hoja .previa-barra-fila').count()==0,
       'el reporte no trae la gráfica de ejemplares por especie: la tabla de totales lista todas las especies y suma el total: %s' % ot28)
    # Supervisión: «de lo previsto», unidad en la gráfica, % en las tablas y especies de diez en diez
    pg28.keyboard.press('Escape'); pg28.wait_for_timeout(300)
    pg28.evaluate("SRP.app.mostrarVista('supervision')"); pg28.wait_for_timeout(700)
    abrir_sup(pg28)
    pg28.click('#sup-tipos .chip[data-tipo=todo]'); pg28.wait_for_timeout(1200); pg28.wait_for_selector('#sup-t-avance',state='attached',timeout=30000)
    su28=pg28.evaluate("""(() => { const q = s => document.querySelector(s); const cab = id => [...document.querySelectorAll('details[data-seccion=' + id.replace('sup-t-', '') + '] thead th')].map(t => t.textContent);
      return { cifras: q('.sup-cifras').textContent, avance: q('#sup-t-avance').textContent, alc: cab('sup-t-alcaldias'), esp: cab('sup-t-especies'), prog: cab('sup-t-programas'),
        barras: document.querySelectorAll('details[data-seccion=especies] tbody tr:not([hidden]) .sup-esp-barra').length,
        filas: document.querySelectorAll('details[data-seccion=especies] tbody tr:not([hidden])').length,
        mas: (q('button[data-mas=especies]') || {}).textContent || '', nesp: SRP.supervision.modelo.porEspecie.length }; })()""")
    ok('de lo previsto' in su28['cifras'] and 'previstos en las jornadas' in su28['cifras'] and 'meta' not in su28['cifras'],'la cifra de avance dice «de lo previsto», no «meta»')
    ok(su28['avance'].startswith('Árboles plantados por'),'la gráfica de avance dice su unidad: %s' % su28['avance'][:40])
    ok('% del total' in su28['alc'] and '% del total' in su28['esp'] and '% del total' in su28['prog'],'las tablas por alcaldía, especie y programa dicen el %% del total: %s' % su28['esp'])
    ok(su28['barras']==su28['filas'] and (su28['nesp']<=10 or (su28['filas']==10 and su28['mas'].startswith('Mostrar '))),'por especie, tabla y gráfica juntas, de diez en diez: %d filas, «%s»' % (su28['filas'], su28['mas']))
    pg28.evaluate("SRP.demo.quitar()")
    ok(not err28,'sin errores en consola: %s' % err28[:2])
    ctx28.close()

    # ---------- El reporte con la franja del cabo, especie con nombre científico y precisión en color ----------
    ctx29=b.new_context(viewport={'width':390,'height':844})
    pg29=ctx29.new_page(); err29=[]
    pg29.on('pageerror', lambda e: err29.append(str(e))); pg29.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err29.append(m.text))
    pg29.goto(BASE); pg29.wait_for_timeout(1200)
    pg29.select_option('#sel-usuario-prueba','u-admin-1'); pg29.click('#btn-entrar-prueba'); pg29.wait_for_timeout(900)
    pg29.evaluate("SRP.demo.cargar()"); pg29.evaluate("SRP.app.mostrarVista('jornadas')"); pg29.wait_for_timeout(2500)
    pg29.evaluate("SRP.jornadas.aplicarAtajo('todas')"); pg29.wait_for_timeout(1500)
    pg29.evaluate("""(() => { const j = SRP.jornadas._todas.filter(j => j.estatus === 'cerrada' && !SRP.jornadas.compartida(j.dato)).find(x => x.registros.length >= 6 && ((x.dato && x.dato.organizacion_id) || 'o-sedema') === 'o-sedema');
      const regs = j.registros.map((r, i) => Object.assign({}, r, i === 0 ? { punto_origen: 'gps', gps_precision_m: 5 } : i === 1 ? { punto_origen: 'gps', gps_precision_m: 22 } : i === 2 ? { punto_origen: 'gps', gps_precision_m: 80 } : {}));
      SRP.reportes.abrir(regs, j.fecha, j.cabo_id, j); })()"""); pg29.wait_for_timeout(700)
    pg29.fill('#cie-hora','12:10'); pg29.click('#btn-cierre-generar'); pg29.wait_for_timeout(900)
    fr29=pg29.evaluate("(() => { const f = document.querySelector('#previa-hoja .previa-responsable'); return { texto: f.innerText, antesCifras: !!f.nextElementSibling && f.nextElementSibling.classList.contains('previa-cifras') }; })()")
    ok('Nombre del cabo:' in fr29['texto'] and 'Nombre de la jornada:' in fr29['texto'] and 'Día de la jornada:' in fr29['texto'] and 'Programa:' in fr29['texto'] and fr29['antesCifras'],
       'bajo el nombre del cabo, en la misma franja, los datos de la jornada; luego las cifras')
    pr29=pg29.evaluate("[...document.querySelectorAll('#previa-hoja table tbody tr')].slice(0, 3).map(tr => { const c = tr.querySelector('.previa-precision'); return [c.dataset.nivel, getComputedStyle(c).color]; })")
    ok([x[0] for x in pr29]==['buena','aceptable','baja'] and [x[1] for x in pr29]==['rgb(30, 122, 70)','rgb(138, 75, 0)','rgb(198, 40, 40)'],
       'la precisión va en color: verde buena, ámbar aceptable, rojo baja: %s' % pr29)
    ok('en rojo, más de' in pg29.inner_text('#previa-hoja'),'y una nota explica los colores')
    pg29.evaluate("SRP.demo.quitar()")
    ok(not err29,'sin errores en consola: %s' % err29[:2])
    ctx29.close()

    # ---------- Longitud con «−» fijo y pegar el par completo ----------
    ctx30=b.new_context(viewport={'width':390,'height':844})
    pg30=ctx30.new_page(); err30=[]
    pg30.on('pageerror', lambda e: err30.append(str(e))); pg30.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err30.append(m.text))
    pg30.goto(BASE); pg30.wait_for_timeout(1200)
    pg30.select_option('#sel-usuario-prueba','u-cabo-1'); pg30.click('#btn-entrar-prueba'); pg30.wait_for_timeout(900)
    u30=pg30.evaluate("""(() => { const C = SRP.util.coordenadas; return {
      num: [C.numero('19,4326'), C.numero(' 19.4326 '), Number.isNaN(C.numero('hola')), Number.isNaN(C.numero(''))],
      lng: [C.longitud('99.1332'), C.longitud('-99.1332'), C.longitud('\\u221299.1332'), C.longitud('99,1332')],
      par: [C.par('19.4326, -99.1332'), C.par('19.4326,-99.1332'), C.par('19,4326 -99,1332'), C.par('-99.1332, 19.4326'), C.par('19.4326; 99.1332'), C.par('19,4326'), C.par('19.4326'), C.par('hola')] }; })()""")
    ok(u30['num']==[19.4326,19.4326,True,True],'la latitud acepta coma decimal y espacios; lo que no es número no pasa: %s' % u30['num'])
    ok(u30['lng']==[-99.1332,-99.1332,-99.1332,-99.1332],'la longitud se guarda negativa con o sin signo, con «−» tipográfico o coma decimal: %s' % u30['lng'])
    ok(u30['par'][:5]==[[19.4326,-99.1332]]*5 and u30['par'][5:]==[None,None,None],'el par de Google Maps se reconoce con coma, punto y coma, espacio o al revés; un solo número no es par: %s' % u30['par'])
    # Registrar jornada: el «−» está a la vista y basta escribir el número
    pg30.evaluate("SRP.app.mostrarVista('registrar')"); pg30.wait_for_timeout(600)
    pg30.click('#ini-detalles-coord summary'); pg30.wait_for_timeout(150)
    sg30=pg30.evaluate("(() => { const i = document.getElementById('ini-coord-lng'); const s = i.parentElement.querySelector('.signo-fijo'); const r = s.getBoundingClientRect(), q = i.getBoundingClientRect(); return [s.textContent, i.placeholder, Math.abs(r.right - q.left) < 2 && Math.abs(r.top - q.top) < 2, i.getAttribute('inputmode')]; })()")
    ok(sg30==['−','99.133200',True,'decimal'],'«Longitud» lleva el «−» fijo pegado al campo y pide sólo el número: %s' % sg30)
    pg30.fill('#ini-coord-lat','19.4326'); pg30.fill('#ini-coord-lng','99.1332'); pg30.click('#btn-ini-coord-aplicar'); pg30.wait_for_timeout(250)
    ok(pg30.inner_text('#ini-lugar').startswith('Cuauhtémoc') and pg30.evaluate("SRP.activa.punto && SRP.activa.punto.lng")==-99.1332,'escribir 99.1332 sin signo coloca el punto en la ciudad (-99.1332): %s' % pg30.inner_text('#ini-lugar'))
    # Pegar el par en la latitud llena los dos campos
    pg30.fill('#ini-coord-lat',''); pg30.fill('#ini-coord-lng','')
    pg30.evaluate("(() => { const dt = new DataTransfer(); dt.setData('text/plain', '19.3500, -99.1620'); document.getElementById('ini-coord-lat').dispatchEvent(new ClipboardEvent('paste', { clipboardData: dt, bubbles: true, cancelable: true })); })()")
    pe30=[pg30.input_value('#ini-coord-lat'), pg30.input_value('#ini-coord-lng')]
    ok(pe30==['19.350000','99.162000'],'pegar «19.3500, -99.1620» en Latitud llena latitud y longitud: %s' % pe30)
    # Escribir el par en un solo campo y tocar «Colocar punto» también lo reparte. La longitud se vacía
    # antes: Safari reparte el par al salir de la latitud, y vaciarla después borraría lo repartido
    pg30.fill('#ini-coord-lng',''); pg30.fill('#ini-coord-lat','19.4326 -99.1332'); pg30.click('#btn-ini-coord-aplicar'); pg30.wait_for_timeout(250)
    ok(pg30.input_value('#ini-coord-lng')=='99.133200' and pg30.inner_text('#ini-lugar').startswith('Cuauhtémoc'),'el par escrito en un solo campo se reparte al colocar el punto')
    # La ayuda dice que se puede pegar el par y de dónde sale; el ejemplo mismo se pega bien
    ay30=[pg30.inner_text('#ini-coord-ayuda'), pg30.get_attribute('#ini-coord-lat','aria-describedby'), pg30.inner_text('#coord-ayuda')]
    ok('19.423212, -99.141426' in ay30[0] and 'Google Maps' in ay30[0] and ay30[1]=='ini-coord-ayuda' and ay30[2]==ay30[0],'bajo las coordenadas se dice que se puede pegar el par y cómo copiarlo de Google Maps, en los dos formularios')
    pg30.fill('#ini-coord-lat',''); pg30.fill('#ini-coord-lng','')
    pg30.evaluate("(() => { const dt = new DataTransfer(); dt.setData('text/plain', '19.42321270549791, -99.14142643765936'); document.getElementById('ini-coord-lng').dispatchEvent(new ClipboardEvent('paste', { clipboardData: dt, bubbles: true, cancelable: true })); })()")
    ok([pg30.input_value('#ini-coord-lat'), pg30.input_value('#ini-coord-lng')]==['19.423213','99.141426'],'el ejemplo de la ayuda, pegado en Longitud, llena los dos campos')
    ar30=pg30.evaluate("(() => { const i = document.getElementById('coord-lng'); return [i.parentElement.querySelector('.signo-fijo').textContent, i.placeholder]; })()")
    ok(ar30==['−','99.133200'],'«Nuevo árbol» lleva el mismo campo de longitud con «−» fijo: %s' % ar30)
    ok(not err30,'sin errores en consola: %s' % err30[:2])
    ctx30.close()

    # ---------- Confirmación «Registro exitoso» que se cierra sola ----------
    ctx31=b.new_context(viewport={'width':375,'height':667},geolocation={'latitude':19.432,'longitude':-99.133},permissions=['geolocation'])
    pg31=ctx31.new_page(); err31=[]
    pg31.on('pageerror', lambda e: err31.append(str(e))); pg31.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err31.append(m.text))
    pg31.goto(BASE); pg31.wait_for_timeout(1200)
    pg31.select_option('#sel-usuario-prueba','u-cabo-1'); pg31.click('#btn-entrar-prueba'); pg31.wait_for_timeout(900)
    iniciar_jornada(pg31,'Jornada de la confirmación',HOY)
    pg31.click('#btn-ubicacion'); pg31.wait_for_timeout(700)
    pg31.fill('#campo-especie','aile'); pg31.wait_for_timeout(200)
    pg31.dispatch_event('.combo-opcion[data-id="ESP-0002"]','mousedown'); pg31.wait_for_timeout(150)
    pg31.click('#form-plantacion button[type=submit]'); pg31.wait_for_timeout(350)
    # Cerca de la medianoche el reloj de la prueba y el de la app pueden estar en días distintos
    if pg31.is_visible('#dlg-confirmar'): pg31.click('#btn-confirmar-si'); pg31.wait_for_timeout(350)
    if pg31.is_visible('#dlg-resumen'): pg31.click('#btn-resumen-guardar'); pg31.wait_for_timeout(350)
    cf31=pg31.evaluate("""(() => { const c = document.getElementById('confirmacion-guardado'); const f = document.getElementById('franja-guardado').getBoundingClientRect();
      return { visible: !c.hidden, texto: c.innerText.replace(/\\s+/g, ' ').trim(), icono: !!c.querySelector('svg'), toques: getComputedStyle(c).pointerEvents,
        franja: f.top >= 0 && f.bottom <= innerHeight, foco: document.activeElement && document.activeElement.id }; })()""")
    ok(cf31['visible'] and cf31['texto']=='Registro exitoso Aile' and cf31['icono'] and cf31['toques']=='none','al guardar, al centro «Registro exitoso» con la especie y la palomita, sin atrapar los toques: %s' % cf31)
    ok(cf31['franja'] and cf31['foco']=='btn-ubicacion','la franja «Guardado» queda a la vista en un teléfono chico y el foco, listo para el siguiente árbol: %s' % cf31)
    pg31.wait_for_timeout(1100)
    ok(pg31.is_hidden('#confirmacion-guardado'),'la confirmación se cierra sola en un segundo, sin tocar nada')
    ok(not err31,'sin errores en consola: %s' % err31[:2])
    ctx31.close()

    # ---------- Del mapa a la lista, «Generar reporte» único y la × del aviso ----------
    ctx32=b.new_context(viewport={'width':375,'height':667})
    pg32=ctx32.new_page(); err32=[]
    pg32.on('pageerror', lambda e: err32.append(str(e))); pg32.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err32.append(m.text))
    pg32.goto(BASE); pg32.wait_for_timeout(1200)
    pg32.select_option('#sel-usuario-prueba','u-admin-1'); pg32.click('#btn-entrar-prueba'); pg32.wait_for_timeout(900)
    pg32.evaluate("SRP.demo.cargar()"); pg32.wait_for_timeout(800)
    pg32.evaluate("SRP.app.mostrarVista('jornadas')"); pg32.wait_for_selector('#lista-jornadas .jornada .jornada-boton')
    pg32.evaluate("(() => { const l = [...document.querySelectorAll('#lista-jornadas .jornada')].find(x => { const c = x.querySelector('.jornada-cifra b'); return x.querySelectorAll('.jornada-mini circle').length >= 8; }); (l || document.querySelector('#lista-jornadas .jornada')).querySelector('.jornada-boton').click(); })()")
    pg32.wait_for_timeout(1200)
    esperar(pg32, "!!document.getElementById('jornada-mapa').offsetParent", 6000)   # la ficha tarda con los datos de demostración recién cargados
    # Tocar en el mapa el último punto lleva la lista a ese árbol, a la vista y fuera de las barras fijas
    n32=pg32.locator('#jornada-mapa .pin-num').count()
    pg32.locator('#jornada-mapa').scroll_into_view_if_needed(); pg32.wait_for_timeout(300)
    pg32.evaluate("(() => { const ids = Object.keys(SRP.jornadas.marcadores); const m = SRP.jornadas.marcadores[ids[ids.length - 1]]; m.fire('click'); })()")
    pg32.wait_for_timeout(1200)
    li32=pg32.evaluate("""(() => { const li = document.querySelector('#jornada-lista .punto-jornada.elegido'); const r = li.getBoundingClientRect();
      const arriba = [...document.querySelectorAll('.saltos')].filter(x => x.offsetParent).reduce((m, x) => Math.max(m, x.getBoundingClientRect().bottom), 0);
      const pie = [...document.querySelectorAll('#vista-jornadas [class*=barra], #vista-jornadas .jornada-acciones-fijas')].filter(x => x.offsetParent && getComputedStyle(x).position === 'sticky').reduce((m, x) => Math.min(m, x.getBoundingClientRect().top), innerHeight);
      const nav = document.querySelector('.pestanas'); const abajo = Math.min(pie, nav && nav.offsetParent ? nav.getBoundingClientRect().top : innerHeight);
      return { num: li.querySelector('.punto-num').textContent, top: Math.round(r.top), bottom: Math.round(r.bottom), arriba: Math.round(arriba), abajo: Math.round(abajo) }; })()""")
    ok(li32['num']==str(n32) and li32['top']>=li32['arriba'] and li32['bottom']<=li32['abajo'],'tocar el último punto en el mapa deja ese árbol a la vista en la lista, sin barras encima: %s' % li32)
    # «Generar reporte» siempre, aunque la jornada ya tenga reporte
    pg32.evaluate("SRP.app.mostrarVista('jornadas')"); pg32.wait_for_timeout(800)
    pg32.evaluate("SRP.jornadas.aplicarAtajo('todas')"); pg32.wait_for_timeout(800)
    bt32=pg32.evaluate("""async () => { const j = SRP.jornadas._todas.find(x => x.estatus === 'cerrada' && x.dato.reporte_en && x.registros.length); if (!j) return null;
      await SRP.jornadas.abrir(j.clave); await new Promise(r => setTimeout(r, 900)); const b = document.getElementById('btn-jornada-reporte');
      const r = { texto: b.textContent.trim(), oculto: b.hidden, editar: b.classList.contains('btn-editar'), generados: SRP.jornadas._todas.filter(x => x.dato.reporte_en).length }; await SRP.jornadas.cerrar(); return r; }""")
    ok(bt32 and bt32['texto']=='Generar reporte' and not bt32['editar'] and bt32['generados']>0,'en la ficha de una jornada que ya tiene reporte el botón dice «Generar reporte», no «Regenerar»: %s' % bt32)
    ok(pg32.evaluate("document.body.innerText.includes('Regenerar')")==False,'la palabra «Regenerar» no aparece')
    # El aviso con «Deshacer» y texto largo: la × arriba a la derecha, «Deshacer» bajo el texto
    pg32.evaluate("SRP.util.anunciar('Punto 3 marcado como revisado. Siguiente: generar el reporte.', 'exito', { deshacer: () => {} })"); pg32.wait_for_timeout(200)
    av32=pg32.evaluate("""(() => { const a = document.getElementById('aviso').getBoundingClientRect(), x = document.querySelector('#aviso .aviso-cerrar').getBoundingClientRect(),
      t = document.querySelector('#aviso .aviso-texto').getBoundingClientRect(), d = document.querySelector('#aviso .aviso-accion').getBoundingClientRect();
      return { xArriba: x.top - a.top < 20, xDerecha: a.right - x.right < 16, deshacerAbajo: d.top >= t.bottom - 2 }; })()""")
    ok(all(av32.values()),'el aviso con «Deshacer» deja la × arriba a la derecha y «Deshacer» bajo el texto en un teléfono chico: %s' % av32)
    pg32.set_viewport_size({'width':1280,'height':800}); pg32.wait_for_timeout(200)
    av32b=pg32.evaluate("(() => { const a = document.getElementById('aviso').getBoundingClientRect(), x = document.querySelector('#aviso .aviso-cerrar').getBoundingClientRect(), d = document.querySelector('#aviso .aviso-accion').getBoundingClientRect(); return { fila: Math.abs(d.top + d.height / 2 - (x.top + x.height / 2)) < 4, xDerecha: a.right - x.right < 16 }; })()")
    ok(all(av32b.values()),'en computadora «Deshacer» y la × van en el mismo renglón, la × al final: %s' % av32b)
    pg32.evaluate("SRP.demo.quitar()")
    ok(not err32,'sin errores en consola: %s' % err32[:2])
    ctx32.close()

    # ---------- Guía del mapa según el momento ----------
    ctx33=b.new_context(viewport={'width':375,'height':667},geolocation={'latitude':19.432,'longitude':-99.133},permissions=['geolocation'])
    pg33=ctx33.new_page(); err33=[]
    pg33.on('pageerror', lambda e: err33.append(str(e))); pg33.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err33.append(m.text))
    pg33.goto(BASE); pg33.wait_for_timeout(1200)
    pg33.select_option('#sel-usuario-prueba','u-cabo-1'); pg33.click('#btn-entrar-prueba'); pg33.wait_for_timeout(900)
    iniciar_jornada(pg33,'Jornada de la guía',HOY)
    g0=[pg33.inner_text('#mapa-estado'), pg33.is_hidden('#mapa-guia')]
    ok(g0==['Toque el mapa donde está el árbol o use «Registrar ubicación del punto».',True],'sin punto, bajo el mapa se dice cómo ponerlo: %s' % g0)
    pg33.click('#btn-ubicacion'); pg33.wait_for_timeout(700)
    g1=[pg33.is_visible('#mapa-guia'), pg33.inner_text('#mapa-guia')]
    ok(g1[0] and g1[1].startswith('Arrastre el marcador') and 'se actualizan solas' in g1[1],'con el punto puesto, la guía dice que se puede arrastrar y que las coordenadas se actualizan solas: %s' % g1)
    pg33.evaluate("SRP.formulario.limpiar()"); pg33.wait_for_timeout(200)
    ok(pg33.is_hidden('#mapa-guia') and pg33.inner_text('#mapa-estado').startswith('Toque el mapa'),'al limpiar el formulario vuelve la guía para poner el punto')
    # «Colocar punto» separado de la ayuda y el aviso de error sin «par completo»
    pg33.click('#detalles-coord summary'); pg33.wait_for_timeout(200)
    sep33=pg33.evaluate("(() => { const a = document.getElementById('coord-ayuda').getBoundingClientRect(), b = document.getElementById('btn-coord-aplicar').getBoundingClientRect(); return Math.round(b.top - a.bottom); })()")
    ok(sep33>=16,'«Colocar punto» queda separado del texto de ayuda: %s px' % sep33)
    esp33=pg33.evaluate("(() => { const t = document.querySelector('.campo-punto .campo-triple').getBoundingClientRect(), e = document.getElementById('etq-especie').getBoundingClientRect(); return Math.round(e.top - t.bottom); })()")
    ok(esp33>=24,'«Especie» queda separada de la tabla de coordenadas, alcaldía y colonia: %s px' % esp33)
    pg33.fill('#coord-lat','hola'); pg33.fill('#coord-lng','99.13'); pg33.click('#btn-coord-aplicar'); pg33.wait_for_timeout(200)
    # La ficha «Revise antes de guardar» sin comentarios no enseña ese renglón; con comentario, sí
    pg33.fill('#coord-lat','19.4326'); pg33.fill('#coord-lng','99.1332'); pg33.click('#btn-coord-aplicar'); pg33.wait_for_timeout(300)
    pg33.fill('#campo-especie','aile'); pg33.wait_for_timeout(200); pg33.dispatch_event('.combo-opcion[data-id="ESP-0002"]','mousedown'); pg33.wait_for_timeout(900)
    pg33.fill('#campo-comentarios','')
    pg33.evaluate("SRP.formulario.revisar([])"); pg33.wait_for_timeout(600)
    rv33=pg33.is_visible('#dlg-resumen') and pg33.eval_on_selector_all('#revision-lista dt','l=>l.map(x=>x.textContent)')
    ok(rv33 and 'Comentarios' not in rv33 and 'Sin comentarios' not in pg33.inner_text('#revision-lista'),'sin comentarios, la ficha «Revise antes de guardar» no enseña ese renglón: %s' % rv33)
    if pg33.is_visible('#dlg-resumen'): pg33.keyboard.press('Escape'); pg33.wait_for_timeout(300)
    pg33.fill('#campo-comentarios','Junto a la banqueta.')
    pg33.evaluate("SRP.formulario.revisar([])"); pg33.wait_for_timeout(600)
    ok(pg33.is_visible('#dlg-resumen') and 'Junto a la banqueta.' in pg33.inner_text('#revision-lista'),'con comentario, el renglón sí aparece')
    if pg33.is_visible('#dlg-resumen'): pg33.keyboard.press('Escape'); pg33.wait_for_timeout(300)
    pg33.fill('#coord-lat','hola'); pg33.fill('#coord-lng','99.13'); pg33.click('#btn-coord-aplicar'); pg33.wait_for_timeout(200)
    ok(pg33.inner_text('#mapa-estado')=='Escriba la latitud y la longitud, por ejemplo 19.4326 y 99.1332, o pegue las dos juntas.','el aviso de error dice «pegue las dos juntas», no «el par completo»: %s' % pg33.inner_text('#mapa-estado'))
    ok(not err33,'sin errores en consola: %s' % err33[:2])
    ctx33.close()

    # ---------- Vehículo sólo del catálogo y la migración 4 ----------
    ctx34=b.new_context(viewport={'width':390,'height':844}); pg34=ctx34.new_page(); err34=[]
    pg34.on('pageerror', lambda e: err34.append(str(e)))
    pg34.route('**/*.js*', lambda r: r.abort())
    pg34.goto(BASE); pg34.wait_for_timeout(500)
    pg34.evaluate("""() => new Promise((ok, no) => { const r = indexedDB.open('srp_db', 3);
      r.onupgradeneeded = () => { const db = r.result;
        const pl = db.createObjectStore('plantaciones', { keyPath: 'id' }); ['estatus', 'jornada_id'].forEach(i => pl.createIndex(i, i));
        db.createObjectStore('usuarios', { keyPath: 'id' }); const ca = db.createObjectStore('catalogos', { keyPath: 'id' });
        db.createObjectStore('bitacora', { keyPath: 'id' }).createIndex('entidad_id', 'entidad_id');
        const jo = db.createObjectStore('jornadas', { keyPath: 'id' }); jo.createIndex('cabo_id', 'cabo_id');
        ca.put({ id: 'v-PRU009', tipo: 'vehiculo', nombre: 'PRU 009', modelo: 'Internacional', tipo_vehiculo: 'Redilas', activo: true });
        jo.put({ id: 'jr-a', cabo_id: 'u-cabo-1', fecha: '2026-09-20', estatus: 'cerrada', vehiculo_id: null, vehiculo_placa: 'pru009', vehiculo_modelo: 'Camión', vehiculo_tipo: '' });
        jo.put({ id: 'jr-b', cabo_id: 'u-cabo-1', fecha: '2026-09-21', estatus: 'cerrada', vehiculo_id: null, vehiculo_placa: 'DEM-715', vehiculo_modelo: 'Camioneta de red', vehiculo_tipo: '' });
        jo.put({ id: 'jr-c', cabo_id: 'u-cabo-1', fecha: '2026-09-22', estatus: 'cerrada', vehiculo: 'Pick up vieja' });
        jo.put({ id: 'jr-d', cabo_id: 'u-cabo-1', fecha: '2026-09-23', estatus: 'cerrada', vehiculo_id: 'v-PRU009', vehiculo_placa: 'PRU 009', vehiculo_modelo: 'Internacional', vehiculo_tipo: 'Redilas', chofer: 'Fulano' }); };
      r.onsuccess = () => { r.result.close(); ok(true); }; r.onerror = () => no(r.error); })""")
    pg34.unroute('**/*.js*'); pg34.reload(); pg34.wait_for_timeout(1500)
    m34=pg34.evaluate("""async () => { const j = {}; (await SRP.almacen.todos('jornadas')).forEach(x => { j[x.id] = [x.vehiculo_id || null, x.vehiculo_placa || '', x.vehiculo_modelo || '', x.vehiculo_tipo || '', 'vehiculo' in x]; });
      return { v: SRP.almacen.db.version, j, chofer: (await SRP.almacen.uno('jornadas', 'jr-d')).chofer }; }""")
    ok(m34['v']==12 and m34['j']['jr-a']==['v-PRU009','PRU 009','Internacional','Redilas',False],'la migración 4 enlaza con el catálogo la placa escrita a mano que sí está en él: %s' % m34['j']['jr-a'])
    ok(m34['j']['jr-b']==[None,'','','',False] and m34['j']['jr-c'][4]==False,'y quita lo escrito a mano que no está en el catálogo, y el `vehiculo` de versiones anteriores: %s · %s' % (m34['j']['jr-b'], m34['j']['jr-c']))
    ok(m34['j']['jr-d']==['v-PRU009','PRU 009','Internacional','Redilas',False] and m34['chofer']=='Fulano' and len(m34['j'])==4,'sin tocar las jornadas que ya tenían su vehículo del catálogo ni ningún otro dato')
    ok(not err34,'sin errores en consola: %s' % err34[:2])
    ctx34.close()

    # ---------- SIN RESPALDO EN EL TELÉFONO ----------
    ctx35=b.new_context(viewport={'width':390,'height':844}); pg35=ctx35.new_page(); err35=[]
    pg35.on('pageerror', lambda e: err35.append(str(e))); pg35.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err35.append(m.text))
    pg35.goto(BASE); pg35.wait_for_timeout(1000)
    pg35.select_option('#sel-usuario-prueba','u-cabo-1'); pg35.click('#btn-entrar-prueba'); pg35.wait_for_timeout(600)
    html35=pg35.content().lower()
    ok('respald' not in html35 and 'validar.js' not in html35 and pg35.is_hidden('#archivo-restaurar') ,
       'ni la pantalla ni el código cargado mencionan respaldos: sin botón, sin «Restaurar respaldo» y sin js/validar.js')
    ok(pg35.evaluate("typeof SRP.ESQUEMA.tablas.plantaciones")=='object' and pg35.evaluate("SRP.ref.usosDe ? 'si' : 'no'")=='si',
       'el esquema en el navegador sigue cargado: lo usa el conteo de uso de cuentas y catálogos')
    ok(not err35,'sin errores en consola: %s' % err35[:2])
    ctx35.close()

    # ---------- CAMPOS DEPURADOS Y RENOMBRADOS (migración 5) ----------
    ctx36=b.new_context(viewport={'width':390,'height':844}); pg36=ctx36.new_page(); err36=[]
    pg36.on('pageerror', lambda e: err36.append(str(e))); pg36.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err36.append(m.text))
    pg36.route('**/*.js*', lambda r: r.abort())
    pg36.goto(BASE); pg36.wait_for_timeout(500)
    pg36.evaluate("""() => new Promise((ok, no) => { const r = indexedDB.open('srp_db', 4);
      r.onupgradeneeded = () => { const db = r.result;
        const pl = db.createObjectStore('plantaciones', { keyPath: 'id' }); ['estatus', 'jornada_id'].forEach(i => pl.createIndex(i, i));
        const us = db.createObjectStore('usuarios', { keyPath: 'id' }); const ca = db.createObjectStore('catalogos', { keyPath: 'id' });
        db.createObjectStore('bitacora', { keyPath: 'id' }).createIndex('entidad_id', 'entidad_id');
        const jo = db.createObjectStore('jornadas', { keyPath: 'id' }); jo.createIndex('cabo_id', 'cabo_id');
        ca.put({ id: 'ESP-0001', tipo: 'especie', clave: 'ESP-0001', nombre: 'Negundo', nombre_cientifico: 'Acer negundo', genero: 'Acer', especie: 'negundo', nota_discrepancia: 'CORREGIDO.', activo: true });
        ca.put({ id: 'p-refor', tipo: 'programa', clave: 'REFOR', nombre: 'Reforestación', activo: true });
        us.put({ id: 'u-cabo-1', correo: 'cabo@ejemplo.local', nombre: 'Cabo', perfil: 'CABO', activo: true, fecha_alta: '2026-09-01T08:00:00-06:00', alta_por_id: 'u-admin-1' });
        jo.put({ id: 'jr-5a', cabo_id: 'u-cabo-1', fecha: '2026-09-20', estatus: 'cerrada', meta_arboles: 7, creado_por_id: 'u-cabo-1',
          fecha_inicio: '2026-09-20T09:00:00-06:00', fecha_creacion: '2026-09-20T09:00:00-06:00', editado_por_id: 'u-cabo-1', fecha_ultima_edicion: '2026-09-20T09:00:00-06:00',
          lat: 19.4326789123, lng: -99.1332123456, vehiculo_tipo: null, vehiculo_placa: '', vehiculo_modelo: '', chofer: 'Fulano' });
        jo.put({ id: 'jr-5b', cabo_id: 'u-cabo-1', fecha: '2026-09-21', estatus: 'cerrada', arboles_plantados: 3,
          fecha_inicio: '2026-09-21T09:00:00-06:00', editado_por_id: 'u-cabo-1', fecha_ultima_edicion: '2026-09-21T12:00:00-06:00' }); };
      r.onsuccess = () => { r.result.close(); ok(true); }; r.onerror = () => no(r.error); })""")
    pg36.unroute('**/*.js*'); pg36.reload(); pg36.wait_for_timeout(1500)
    m36=pg36.evaluate("""async () => { const e = await SRP.almacen.catalogo('ESP-0001'), a = await SRP.almacen.uno('jornadas', 'jr-5a'),
        b = await SRP.almacen.uno('jornadas', 'jr-5b'), u = await SRP.almacen.uno('usuarios', 'u-cabo-1');
      return { v: SRP.almacen.db.version, esp: Object.keys(e).filter(k => ['genero', 'especie', 'nota_discrepancia'].includes(k)), cientifico: e.nombre_cientifico,
        a: [a.arboles_previstos, 'meta_arboles' in a, 'creado_por_id' in a, 'fecha_creacion' in a, a.editado_por_id, a.fecha_ultima_edicion, a.vehiculo_tipo, a.lat, a.lng, a.chofer],
        b: [b.arboles_previstos, 'arboles_plantados' in b, b.editado_por_id, b.fecha_ultima_edicion],
        u: [u.fecha_creacion, u.creado_por_id, 'fecha_alta' in u, 'alta_por_id' in u] }; }""")
    ok(m36['v']==12 and m36['esp']==[] and m36['cientifico']=='Acer negundo','la migración 5 quita género, epíteto y nota de discrepancia de las especies y deja el nombre científico: %s' % m36)
    ok(m36['a']==[7,False,False,False,None,None,'',19.432679,-99.133212,'Fulano'],
       'en la jornada: la meta pasa a arboles_previstos, se quitan quién la creó y cuándo, una jornada sin editar queda sin datos de edición, el vehículo sin nulos y el punto con seis decimales: %s' % m36['a'])
    ok(m36['b']==[3,False,'u-cabo-1','2026-09-21T12:00:00-06:00'],'una jornada editada conserva quién y cuándo, y el conteo viejo pasa a arboles_previstos: %s' % m36['b'])
    ok(m36['u']==['2026-09-01T08:00:00-06:00','u-admin-1',False,False],'en las cuentas, fecha_alta y alta_por_id pasan a fecha_creacion y creado_por_id: %s' % m36['u'])
    ok(pg36.evaluate("typeof SRP.conexion.refrescarAvisoEnvio + '/' + typeof SRP.conexion.resumenFotos")=='undefined/undefined' and not pg36.query_selector('#cie-vehiculo_id'),
       'el código muerto y el campo oculto del vehículo no existen')
    ok(not err36,'sin errores en consola: %s' % err36[:2])
    ctx36.close()
    # Una jornada nueva nace con arboles_previstos y sin datos de edición
    pg.evaluate("SRP.app.mostrarVista('registrar')"); pg.wait_for_timeout(300)
    nueva_j=pg.evaluate("""async () => { const js = (await SRP.almacen.todos('jornadas')).filter(j => j.cabo_id === SRP.sesion.usuario.id).sort((a, b) => b.fecha_inicio.localeCompare(a.fecha_inicio));
      const j = js[0]; return j ? { previstos: 'arboles_previstos' in j, meta: 'meta_arboles' in j, creado: 'creado_por_id' in j, fc: 'fecha_creacion' in j } : null; }""")
    ok(nueva_j is not None and nueva_j['previstos'] and not nueva_j['meta'] and not nueva_j['creado'] and not nueva_j['fc'],'las jornadas guardan arboles_previstos y no llevan meta_arboles, creado_por_id ni fecha_creacion: %s' % nueva_j)


    # ---------- PAGINACIÓN, CIERRE Y FECHA ----------
    ctx37=b.new_context(viewport={'width':390,'height':844}); pg37=ctx37.new_page(); err37=[]
    pg37.on('pageerror', lambda e: err37.append(str(e))); pg37.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err37.append(m.text))
    pg37.goto(BASE); pg37.wait_for_timeout(1200)
    pg37.select_option('#sel-usuario-prueba','u-cabo-1'); pg37.click('#btn-entrar-prueba'); pg37.wait_for_timeout(600)
    # 23 jornadas cerradas de días pasados, con un árbol cada una
    pg37.evaluate("""async () => { const u = SRP.sesion.usuario, cv = SRP.derivacion.derivar(19.4326, -99.1332).capa_version;
      for (let i = 0; i < 23; i++) {
        const d = new Date(Date.now() - (i + 2) * 86400000), f = d.toISOString().slice(0, 10), jid = 'jr-p' + i, rid = 'pl-p' + i;
        const j = Object.assign({ id: jid, nombre: 'Página ' + i, ubicacion: '', programa_id: 'p-refor', lat: null, lng: null, punto_origen: null, gps_precision_m: null,
          alcaldia_cve: null, alcaldia: null, colonia_cve: null, colonia: null, fecha: f, comentarios: '', cabo_id: u.id, estatus: 'cerrada', fecha_inicio: d.toISOString(), fecha_cierre: d.toISOString(),
          encargado_id: u.id, editado_por_id: null, fecha_ultima_edicion: null, arboles_previstos: 1, puntos_revisados: [], reporte_en: null,
          vehiculo_id: null, vehiculo_placa: '', vehiculo_modelo: '', vehiculo_tipo: '' }, Object.fromEntries(SRP.reportes.CAMPOS.map(k => [k, ''])));
        const r = { id: rid, jornada_id: jid, estatus: 'activo', cabo_id: u.id, lat: 19.4326, lng: -99.1332, punto_origen: 'gps', gps_precision_m: 6,
          alcaldia: 'Cuauhtémoc', alcaldia_cve: '09015', colonia: null, colonia_cve: null, uga: 'CUH-021', uga_borde_m: 50, capa_version: cv, especie_id: 'ESP-0002', especie_otra: '', programa_id: 'p-refor', fecha_plantacion: f, comentarios: '', foto_id: null, foto_base64: null, fecha_registro: d.toISOString(), fecha_ultima_edicion: null, editado_por_id: null,
          folio: null };
        await SRP.almacen.guardarJuntos([{ almacen: 'jornadas', objeto: j, bitacora: SRP.bitacora.entrada('CREADO', 'jornada', jid, 'prueba') },
                                        { almacen: 'plantaciones', objeto: r, bitacora: SRP.bitacora.entrada('CREADO', 'plantacion', rid, 'prueba') }]);
      } }""")
    pg37.click('.pestana[data-vista=jornadas]'); pg37.wait_for_timeout(900)
    pg37.evaluate("document.querySelector('#jornada-atajos [data-atajo=todas]').click()"); pg37.wait_for_timeout(700)
    pj=lambda: [pg37.locator('#lista-jornadas > li').count(), pg37.inner_text('#jornadas-total'), pg37.inner_text('#jornadas-paginas .paginador-texto') if pg37.is_visible('#jornadas-paginas') else '']
    j1=pj()
    ok(j1[0]==10 and j1[1].startswith('23 jornadas · 23 árboles') and j1[2]=='Mostrando 1–10 de 23 jornadas',
       'Jornadas muestra 10 por página, con el total de todas arriba y «Mostrando 1–10 de 23 jornadas» abajo: %s' % j1)
    ok(pg37.is_disabled('#jornadas-paginas button[data-paso="-1"]') and pg37.eval_on_selector_all('#jornadas-paginas button[data-pagina]','l=>l.map(b=>b.textContent)')==['1','2','3'] and pg37.inner_text('#jornadas-paginas button[aria-current=page]')=='1'
       and 'Atrás' in pg37.inner_text('#jornadas-paginas button[data-paso="-1"]') and 'Siguiente' in pg37.inner_text('#jornadas-paginas button[data-paso="1"]'),
       'en la primera página «Atrás» está apagado, las páginas 1, 2 y 3 son botones y la actual va marcada')
    pg37.click('#jornadas-paginas button[data-paso="1"]'); pg37.wait_for_timeout(700)
    j2=pj()
    ok(j2[0]==10 and j2[2]=='Mostrando 11–20 de 23 jornadas' and pg37.inner_text('#jornadas-paginas button[aria-current=page]')=='2','«Siguiente» pasa a la página 2: %s' % j2)
    pg37.click('#jornadas-paginas button[data-pagina="3"]'); pg37.wait_for_timeout(700)
    j3=pj()
    ok(j3[0]==3 and j3[2]=='Mostrando 21–23 de 23 jornadas' and pg37.is_disabled('#jornadas-paginas button[data-paso="1"]'),'el botón de la última página lleva directo a la 3, con «Siguiente» apagado: %s' % j3)
    pg37.click('#lista-jornadas > li >> nth=0'); pg37.wait_for_timeout(700)
    pg37.click('#btn-jornada-volver'); pg37.wait_for_timeout(700)
    ok(pj()[2]=='Mostrando 21–23 de 23 jornadas','al volver del detalle de una jornada se conserva la página')
    pg37.select_option('#jornadas-paginas select[data-tam]','25'); pg37.wait_for_timeout(800)
    j4=pj()
    pg37.reload(); pg37.wait_for_timeout(1500); pg37.click('.pestana[data-vista=jornadas]'); pg37.wait_for_timeout(900)
    pg37.evaluate("document.querySelector('#jornada-atajos [data-atajo=todas]').click()"); pg37.wait_for_timeout(700)
    j5=pj()
    ok(j4[0]==23 and j4[2]=='Mostrando 1–23 de 23 jornadas' and j5[0]==23 and pg37.locator('#jornadas-paginas button[data-pagina]').count()==0 and pg37.is_visible('#jornadas-paginas select[data-tam]'),
       '«Resultados por página» cambia a 25 y vuelve a la primera; el teléfono lo recuerda y, con una sola página, sólo queda el selector: %s · %s' % (j4, j5))
    pg37.select_option('#jornadas-paginas select[data-tam]','10'); pg37.wait_for_timeout(800)
    # Registros y Reportes, con la misma paginación
    pg37.click('.pestana[data-vista=registros]'); pg37.wait_for_timeout(800)
    pg37.evaluate("document.querySelector('#filtro-atajos [data-atajo=todos]').click()"); pg37.wait_for_timeout(600)
    r1=[pg37.locator('#lista-registros > li').count(), pg37.inner_text('#registros-total'), pg37.inner_text('#registros-paginas .paginador-texto') if pg37.is_visible('#registros-paginas') else '']
    ok(r1[0]==10 and r1[1]=='Total: 23 registros' and r1[2]=='Mostrando 1–10 de 23 registros' and pg37.locator('#btn-mas').count()==0,'Registros también pagina de 10 en 10, sin «Mostrar más»: %s' % r1)
    pg37.click('.pestana[data-vista=jornadas]'); pg37.wait_for_timeout(900)
    pg37.evaluate("document.querySelector('#jornada-atajos [data-atajo=todas]').click()"); pg37.wait_for_timeout(600)
    pg37.click('#jornadas-paginas button[data-paso="1"]'); pg37.wait_for_timeout(600)
    t37=pg37.inner_text('#jornadas-paginas .paginador-texto')
    pg37.evaluate("document.querySelector('#jornada-atajos [data-atajo=todas]').click()"); pg37.wait_for_timeout(600)
    ok(t37.startswith('Mostrando 11–20 de ') and pg37.inner_text('#jornadas-paginas .paginador-texto')==t37,'volver a elegir el mismo filtro no regresa a la primera página: %s' % t37)
    pg37.evaluate("document.querySelector('#jornada-atajos [data-atajo=hoy]').click()"); pg37.wait_for_timeout(600)
    pg37.evaluate("document.querySelector('#jornada-atajos [data-atajo=todas]').click()"); pg37.wait_for_timeout(600)
    ok(pg37.inner_text('#jornadas-paginas .paginador-texto').startswith('Mostrando 1–10 de '),'un filtro distinto sí regresa a la primera página')
    # Datos de cierre: campos blancos, sin «Una por renglón», cajas que crecen con lo escrito
    reporte_de(pg37); pg37.wait_for_timeout(300)
    pg37.fill('#cie-personal', 'Uno\nDos\nTres\nCuatro\nCinco\nSeis'); pg37.wait_for_timeout(200)
    c37=pg37.evaluate("""() => { const t = document.getElementById('cie-personal'), a = document.getElementById('cie-apoyo');
      return { grises: document.querySelectorAll('.campos-grises').length, renglon: document.getElementById('dlg-cierre').innerText.includes('Una por renglón'),
        fondo: getComputedStyle(a).backgroundColor, sinBarra: t.scrollHeight <= t.clientHeight + 1, alta: t.clientHeight > a.clientHeight }; }""")
    ok(c37['grises']==0 and not c37['renglon'] and c37['fondo']=='rgb(255, 255, 255)' and c37['sinBarra'] and c37['alta'],
       'Datos de cierre: cajas blancas aunque estén vacías, sin «Una por renglón», y la caja crece con lo escrito en lugar de tener su propia barra: %s' % c37)
    pg37.keyboard.press('Escape'); pg37.wait_for_timeout(300)
    # Fecha de la jornada: al enfocarla, la guía propia se quita y no se encima con la del navegador
    pg37.evaluate("SRP.app.mostrarVista('registrar')"); pg37.wait_for_timeout(500)
    pg37.evaluate("document.getElementById('ini-fecha').value=''; document.getElementById('ini-fecha').dispatchEvent(new Event('input'))"); pg37.wait_for_timeout(200)
    antes37=pg37.evaluate("getComputedStyle(document.querySelector('#ini-fecha ~ .texto-vacio')).display")
    pg37.focus('#ini-fecha'); pg37.wait_for_timeout(200)
    foco37=pg37.evaluate("getComputedStyle(document.querySelector('#ini-fecha ~ .texto-vacio')).display")
    ok(antes37=='block' and foco37=='none','la fecha vacía dice «Elija la fecha» y, al enfocarla, esa guía se quita para no encimarse con dd/mm/aaaa: %s → %s' % (antes37, foco37))
    ok(not err37,'sin errores en consola: %s' % err37[:2])
    ctx37.close()


    # ---------- SIN MARCA DE PRUEBA, BASES SEPARADAS Y CAMPOS SIN USO ----------
    FOTO38='data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=='
    ctx38=b.new_context(viewport={'width':390,'height':844}); pg38=ctx38.new_page(); err38=[]
    pg38.on('pageerror', lambda e: err38.append(str(e))); pg38.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err38.append(m.text))
    pg38.route('**/*.js*', lambda r: r.abort())
    pg38.goto(BASE); pg38.wait_for_timeout(500)
    pg38.evaluate("""(foto) => new Promise((ok, no) => { const r = indexedDB.open('srp_db', 5);
      r.onupgradeneeded = () => { const db = r.result;
        const pl = db.createObjectStore('plantaciones', { keyPath: 'id' }); ['estatus', 'jornada_id'].forEach(i => pl.createIndex(i, i));
        const us = db.createObjectStore('usuarios', { keyPath: 'id' }); const ca = db.createObjectStore('catalogos', { keyPath: 'id' });
        const bi = db.createObjectStore('bitacora', { keyPath: 'id' }); bi.createIndex('entidad_id', 'entidad_id');
        const jo = db.createObjectStore('jornadas', { keyPath: 'id' }); jo.createIndex('cabo_id', 'cabo_id');
        ca.put({ id: 'ESP-0002', tipo: 'especie', clave: 'ESP-0002', nombre: 'Fresno', nombre_cientifico: 'Fraxinus uhdei', activo: true, es_ficticio: true });
        us.put({ id: 'u-cabo-1', correo: 'cabo@ejemplo.local', nombre: 'Cabo', perfil: 'CABO', activo: true, fecha_creacion: '2026-09-01T08:00:00-06:00', creado_por_id: 'u-admin-1', es_ficticio: true });
        jo.put({ id: 'jr-6', cabo_id: 'u-cabo-1', nombre: 'Seis', fecha: '2026-09-22', estatus: 'cerrada', arboles_previstos: 1, fecha_inicio: '2026-09-22T09:00:00-06:00', reporte_en: '2026-09-22T15:00:00-06:00', es_ficticio: true });
        pl.put({ id: 'pl-6', jornada_id: 'jr-6', estatus: 'activo', cabo_id: 'u-cabo-1', lat: 19.4326, lng: -99.1332, especie_id: 'ESP-0002', especie_otra: '', uga: 'CUH-021', folio: null,
          fecha_plantacion: '2026-09-22', foto_id: 'f-6', foto_base64: foto, es_ficticio: true, lat_original: 19.4326, lng_original: -99.1332,
          folio_uga: null, folio_capa_version: null, folio_lat: null, folio_lng: null, foto_nombre: 'IMG_0001.jpg', foto_bytes: 1234, especie_estatus: 'VALIDADA' });
        bi.put({ id: 'b-6', accion: 'CREADO', entidad: 'plantacion', entidad_id: 'pl-6', fecha: '2026-09-22T10:00:00-06:00', es_ficticio: true }); };
      r.onsuccess = () => { r.result.close(); ok(true); }; r.onerror = () => no(r.error); })""", FOTO38)
    pg38.unroute('**/*.js*'); pg38.reload(); pg38.wait_for_timeout(1500)
    m38=pg38.evaluate("""async () => { const fuera = ['es_ficticio','lat_original','lng_original','folio_uga','folio_capa_version','folio_lat','folio_lng','foto_nombre','foto_bytes','especie_estatus'];
      const p = await SRP.almacen.uno('plantaciones', 'pl-6'), j = await SRP.almacen.uno('jornadas', 'jr-6'), u = await SRP.almacen.uno('usuarios', 'u-cabo-1'),
        c = await SRP.almacen.catalogo('ESP-0002'), b = await SRP.almacen.uno('bitacora', 'b-6');
      return { v: SRP.almacen.db.version, quedan: [p, j, u, c, b].map(o => fuera.filter(k => k in o)).flat(),
        p: [p.lat, p.lng, p.especie_id, p.foto_id, p.foto_base64 ? 'foto' : ''], j: [j.nombre, j.reporte_en], u: u.nombre_completo, c: c.nombre_cientifico, b: b.accion,
        nombre: SRP.CONFIG.DB_NOMBRE, prueba: SRP.CONFIG.DB_NOMBRE_PRUEBA, real: SRP.CONFIG.DB_NOMBRE_REAL, ficticio: SRP.CONFIG.ES_FICTICIO,
        bases: indexedDB.databases ? (await indexedDB.databases()).map(d => d.name) : null }; }""")
    ok(m38['v']==12 and m38['quedan']==[],'la migración 6 quita la marca de prueba de todas las tablas y del árbol el punto original, los folio_*, el nombre y peso de la foto y el estatus de especie: %s' % m38['quedan'])
    ok(m38['p']==[19.4326,-99.1332,'ESP-0002','f-6','foto'] and m38['j']==['Seis','2026-09-22T15:00:00-06:00'] and m38['u']=='Cabo' and m38['c']=='Fraxinus uhdei' and m38['b']=='CREADO',
       'sin perder nada más: el árbol conserva punto, especie y foto; la jornada su reporte_en; la cuenta (con su nombre ya en un solo campo), la especie y la bitácora sus datos: %s' % {k: m38[k] for k in 'pjucb'})
    ok(m38['nombre']=='srp_db' and m38['prueba']=='srp_db' and m38['real']=='srp_sia' and m38['ficticio'] is True and (m38['bases'] is None or 'srp_sia' not in m38['bases']),
       'la versión de prueba guarda en srp_db y la real guardará en srp_sia: nunca conviven en un teléfono: %s' % {k: m38[k] for k in ('nombre','real','bases')})
    ok(pg38.evaluate("""(() => { const c = Object.assign({}, SRP.CONFIG, { ES_FICTICIO: false }); return c.ES_FICTICIO ? c.DB_NOMBRE_PRUEBA : c.DB_NOMBRE_REAL; })()""")=='srp_sia'
       and 'SRP.CONFIG.DB_NOMBRE = SRP.CONFIG.ES_FICTICIO ? SRP.CONFIG.DB_NOMBRE_PRUEBA : SRP.CONFIG.DB_NOMBRE_REAL' in open('js/config.js', encoding='utf-8').read(),
       'con ES_FICTICIO en false la base es srp_sia')
    ctx38.close()
    # Mover el punto al editar deja en la bitácora de dónde a dónde; Fotografías sigue diciendo el peso
    ctx38=b.new_context(viewport={'width':390,'height':844}); pg38=ctx38.new_page()
    pg38.on('pageerror', lambda e: err38.append(str(e))); pg38.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err38.append(m.text))
    pg38.goto(BASE); pg38.wait_for_timeout(1200)
    pg38.select_option('#sel-usuario-prueba','u-admin-1'); pg38.click('#btn-entrar-prueba'); pg38.wait_for_timeout(600)
    pg38.evaluate("""async (foto) => { const d = new Date(), f = SRP.util.ahoraISO().slice(0, 10), cv = SRP.derivacion.derivar(19.4326, -99.1332).capa_version;
      const j = Object.assign({ id: 'jr-m6', nombre: 'Mover punto', ubicacion: '', programa_id: 'p-refor', lat: null, lng: null, punto_origen: null, gps_precision_m: null,
          alcaldia_cve: null, alcaldia: null, colonia_cve: null, colonia: null, fecha: f, comentarios: '', cabo_id: 'u-cabo-1', estatus: 'cerrada', fecha_inicio: d.toISOString(), fecha_cierre: d.toISOString(),
          encargado_id: 'u-cabo-1', editado_por_id: null, fecha_ultima_edicion: null, arboles_previstos: 1, puntos_revisados: [], reporte_en: null,
          vehiculo_id: null, vehiculo_placa: '', vehiculo_modelo: '', vehiculo_tipo: '' }, Object.fromEntries(SRP.reportes.CAMPOS.map(k => [k, ''])));
      const r = { id: 'pl-m6', jornada_id: 'jr-m6', estatus: 'activo', cabo_id: 'u-cabo-1', lat: 19.4326, lng: -99.1332, punto_origen: 'gps', gps_precision_m: 6,
          alcaldia: 'Cuauhtémoc', alcaldia_cve: '09015', colonia: null, colonia_cve: null, uga: 'CUH-021', uga_borde_m: 50, capa_version: cv, especie_id: 'ESP-0002', especie_otra: '', programa_id: 'p-refor',
          fecha_plantacion: f, comentarios: '', foto_id: 'f-m6', foto_base64: foto, fecha_registro: d.toISOString(), fecha_ultima_edicion: null, editado_por_id: null, folio: null };
      await SRP.almacen.guardarJuntos([{ almacen: 'jornadas', objeto: j, bitacora: SRP.bitacora.entrada('CREADO', 'jornada', 'jr-m6', 'prueba') },
                                      { almacen: 'plantaciones', objeto: r, bitacora: SRP.bitacora.entrada('CREADO', 'plantacion', 'pl-m6', 'prueba') }]); }""", FOTO38)
    pg38.evaluate("SRP.app.mostrarVista('galeria')"); pg38.wait_for_timeout(700)
    pg38.evaluate("document.querySelector('#galeria-atajos [data-atajo=todas]').click()"); pg38.wait_for_timeout(600)
    cuenta38=pg38.inner_text('#galeria-cuenta')
    ok(' · ' in cuenta38 and (cuenta38.endswith(' B') or cuenta38.endswith('KB') or cuenta38.endswith('MB')),'Fotografías sigue diciendo cuánto pesan las fotos, calculado de la foto misma: '+cuenta38)
    pg38.evaluate("async () => SRP.formulario.editar(await SRP.almacen.uno('plantaciones', 'pl-m6'))"); pg38.wait_for_timeout(900)
    pg38.evaluate("SRP.mapa.colocar(19.4350, -99.1400, 'Punto colocado en el mapa.', { origen: 'mapa' })"); pg38.wait_for_timeout(500)
    pg38.evaluate("SRP.formulario.guardar()"); pg38.wait_for_timeout(1200)
    e38=pg38.evaluate("""async () => { const b = (await SRP.almacen.todos('bitacora')).filter(x => x.entidad_id === 'pl-m6' && x.accion === 'EDITADO'), p = await SRP.almacen.uno('plantaciones', 'pl-m6');
      return { detalle: b.length ? b[b.length - 1].detalle : '', lat: p.lat, lng: p.lng, sobran: ['lat_original', 'lng_original', 'es_ficticio', 'foto_nombre', 'foto_bytes', 'especie_estatus', 'folio_uga'].filter(k => k in p) }; }""")
    ok('Punto: 19.432600, -99.133200 → 19.435000, -99.140000' in e38['detalle'] and e38['lat']==19.435 and e38['sobran']==[],
       'al mover el punto de un árbol, la bitácora guarda de dónde a dónde y el árbol no vuelve a llevar punto original: %s' % e38)
    ok(not err38,'sin errores en consola: %s' % err38[:2])
    ctx38.close()


    # ---------- FECHA DE CIERRE A LA VISTA Y COLONIAS DEFINITIVAS ----------
    ctx39=b.new_context(viewport={'width':390,'height':844}, timezone_id='America/Mexico_City'); pg39=ctx39.new_page(); err39=[]
    pg39.on('pageerror', lambda e: err39.append(str(e))); pg39.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err39.append(m.text))
    pg39.route('**/*.js*', lambda r: r.abort())
    pg39.goto(BASE); pg39.wait_for_timeout(500)
    pg39.evaluate("""() => new Promise((ok, no) => { const r = indexedDB.open('srp_db', 6);
      r.onupgradeneeded = () => { const db = r.result;
        const pl = db.createObjectStore('plantaciones', { keyPath: 'id' }); ['estatus', 'jornada_id'].forEach(i => pl.createIndex(i, i));
        db.createObjectStore('usuarios', { keyPath: 'id' }); db.createObjectStore('catalogos', { keyPath: 'id' });
        db.createObjectStore('bitacora', { keyPath: 'id' }).createIndex('entidad_id', 'entidad_id');
        db.createObjectStore('jornadas', { keyPath: 'id' }).createIndex('cabo_id', 'cabo_id');
        pl.put({ id: 'pl-7a', jornada_id: 'jr-7', estatus: 'activo', cabo_id: 'u-cabo-1', lat: 19.4326, lng: -99.1332, colonia: 'CENTRO I', colonia_cve: '15-040',
          capa_version: 'alcaldias=sia-2026-01-01;uga=sia-2026-09-22;colonias=iecm-2022-prueba' });
        pl.put({ id: 'pl-7b', jornada_id: 'jr-7', estatus: 'activo', cabo_id: 'u-cabo-1', lat: 19.30, lng: -99.10, capa_version: null }); };
      r.onsuccess = () => { r.result.close(); ok(true); }; r.onerror = () => no(r.error); })""")
    pg39.unroute('**/*.js*'); pg39.reload(); pg39.wait_for_timeout(1500)
    m39=pg39.evaluate("""async () => { const a = await SRP.almacen.uno('plantaciones', 'pl-7a'), b = await SRP.almacen.uno('plantaciones', 'pl-7b');
      return { v: SRP.almacen.db.version, a: a.capa_version, colonia: a.colonia, b: b.capa_version, capa: SRP.CAPAS.colonias.meta.version,
        vigente: SRP.derivacion.derivar(19.4326, -99.1332).capa_version, texto: SRP.ref.textoCapas(a.capa_version) }; }""")
    ok(m39['v']==12 and m39['a']=='alcaldias=sia-2026-01-01;uga=sia-2026-09-22;colonias=iecm-2022' and m39['colonia']=='CENTRO I' and m39['b'] is None,
       'la migración 7 cambia sólo el nombre de la versión de colonias en lo ya derivado, sin tocar la colonia ni lo que no tenía capas: %s' % m39)
    ok(m39['capa']=='iecm-2022' and m39['vigente'].endswith('colonias=iecm-2022') and m39['texto']=='Alcaldías sia-2026-01-01 · UGA sia-2026-09-22 · Colonias iecm-2022',
       'la capa de colonias del IECM es la definitiva: su versión no dice «prueba» ni el detalle «capa de prueba»: %s' % m39['texto'])
    ctx39.close()
    ctx39=b.new_context(viewport={'width':360,'height':780}, timezone_id='America/Mexico_City'); pg39=ctx39.new_page()
    pg39.on('pageerror', lambda e: err39.append(str(e))); pg39.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err39.append(m.text))
    pg39.goto(BASE); pg39.wait_for_timeout(1200)
    pg39.select_option('#sel-usuario-prueba','u-cabo-1'); pg39.click('#btn-entrar-prueba'); pg39.wait_for_timeout(600)
    pg39.evaluate("""async () => { const u = SRP.sesion.usuario, cv = SRP.derivacion.derivar(19.4326, -99.1332).capa_version;
      const casos = [['jr-c1', 'Cierre mismo día', 'cerrada', '2026-09-22T15:40:00-06:00'], ['jr-c2', 'Cierre otro día', 'cerrada', '2026-09-23T10:05:00-06:00'],
                     ['jr-c3', 'Cierre sin hora', 'cerrada', null], ['jr-c4', 'Sigue abierta', 'abierta', null]];
      for (const [jid, nombre, estatus, cierre] of casos) {
        const j = Object.assign({ id: jid, nombre, ubicacion: '', programa_id: 'p-refor', lat: null, lng: null, punto_origen: null, gps_precision_m: null,
          alcaldia_cve: null, alcaldia: null, colonia_cve: null, colonia: null, fecha: '2026-09-22', comentarios: '', cabo_id: u.id, estatus, fecha_inicio: '2026-09-22T09:00:00-06:00', fecha_cierre: cierre,
          encargado_id: u.id, editado_por_id: null, fecha_ultima_edicion: null, arboles_previstos: 1, puntos_revisados: [], reporte_en: null,
          vehiculo_id: null, vehiculo_placa: '', vehiculo_modelo: '', vehiculo_tipo: '' }, Object.fromEntries(SRP.reportes.CAMPOS.map(k => [k, ''])));
        const r = { id: 'pl-' + jid, jornada_id: jid, estatus: 'activo', cabo_id: u.id, lat: 19.4326, lng: -99.1332, punto_origen: 'gps', gps_precision_m: 6,
          alcaldia: 'Cuauhtémoc', alcaldia_cve: '09015', colonia: null, colonia_cve: null, uga: 'CUH-021', uga_borde_m: 50, capa_version: cv, especie_id: 'ESP-0002', especie_otra: '', programa_id: 'p-refor',
          fecha_plantacion: '2026-09-22', comentarios: '', foto_id: null, foto_base64: null, fecha_registro: '2026-09-22T10:00:00-06:00', fecha_ultima_edicion: null, editado_por_id: null, folio: null };
        await SRP.almacen.guardarJuntos([{ almacen: 'jornadas', objeto: j, bitacora: SRP.bitacora.entrada('CREADO', 'jornada', jid, 'prueba') },
                                        { almacen: 'plantaciones', objeto: r, bitacora: SRP.bitacora.entrada('CREADO', 'plantacion', r.id, 'prueba') }]);
      } }""")
    pg39.click('.pestana[data-vista=jornadas]'); pg39.wait_for_timeout(900)
    pg39.evaluate("document.querySelector('#jornada-atajos [data-atajo=todas]').click()"); pg39.wait_for_timeout(700)
    pill=lambda nombre: pg39.locator('#lista-jornadas > li', has_text=nombre).locator('.jornada-estatus').inner_text().strip()
    c39=[pill('Cierre mismo día'), pill('Cierre otro día'), pill('Cierre sin hora'), pill('Sigue abierta')]
    ok(c39==['Cerrada a las 15:40','Cerrada el 23/09 a las 10:05','Cerrada','Abierta'],
       'la ficha de la jornada dice a qué hora se cerró, y el día si fue otro; sin hora guardada sólo «Cerrada»: %s' % c39)
    aria39=pg39.locator('#lista-jornadas > li', has_text='Cierre otro día').locator('.jornada-boton').get_attribute('aria-label')
    ok('cerrada el miércoles 23 de septiembre a las 10:05' in aria39,'el lector de pantalla también lo dice: '+aria39)
    pg39.locator('#lista-jornadas > li', has_text='Cierre mismo día').locator('.jornada-boton').click(); pg39.wait_for_timeout(800)
    sub39=pg39.inner_text('#jornada-sub'); hor39=pg39.inner_text('#jornada-horario')
    ok('cerrada el martes 22 de septiembre a las 15:40' in hor39 and 'cerrada' in sub39 and '15:40' not in sub39,
       'el horario de la ficha dice «cerrada el martes 22 de septiembre a las 15:40»; el renglón de arriba sólo «cerrada»: %s | %s' % (hor39, sub39))
    pg39.click('#btn-jornada-volver'); pg39.wait_for_timeout(600)
    anchos=pg39.evaluate("""() => { const d = document.documentElement; return [d.scrollWidth <= d.clientWidth,
      [...document.querySelectorAll('#lista-jornadas .jornada-estado')].every(e => e.scrollWidth <= e.clientWidth + 1)]; }""")
    ok(anchos==[True, True],'a 360 px la ficha con la fecha de cierre no se desborda: %s' % anchos)
    ok(not err39,'sin errores en consola: %s' % err39[:2])
    ctx39.close()


    # ---------- VEHÍCULOS DE PRUEBA CON PLACAS FICTICIAS ----------
    ctx40=b.new_context(viewport={'width':390,'height':844}); pg40=ctx40.new_page(); err40=[]
    pg40.on('pageerror', lambda e: err40.append(str(e))); pg40.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err40.append(m.text))
    pg40.goto(BASE); pg40.wait_for_timeout(1200)
    cat40=pg40.evaluate("""async () => (await SRP.almacen.catalogos()).filter(c => c.tipo === 'vehiculo').map(c => c.nombre).sort()""")
    ok(len(cat40)==16 and all(re.fullmatch(r'PRU \d{3}', x) for x in cat40),'un teléfono nuevo recibe 16 vehículos de prueba con placas ficticias «PRU 001» a «PRU 016»: %s' % cat40[:3])
    pg40.select_option('#sel-usuario-prueba','u-cabo-1'); pg40.click('#btn-entrar-prueba'); pg40.wait_for_timeout(600)
    # Un teléfono con capturas y vehículos de arranque de antes: al cambiar el sello se retiran
    pg40.evaluate("""async () => { const u = SRP.sesion.usuario, v = (id, placa, por) => ({ id, tipo: 'vehiculo', clave: placa.replace(/ /g, ''), nombre: placa, activo: true,
        creado_por_id: por, fecha_creacion: '2026-09-26T12:00:00-06:00', editado_por_id: null, fecha_ultima_edicion: null, modelo: 'Dodge', tipo_vehiculo: 'Estacas' });
      const j = Object.assign({ id: 'jr-v40', nombre: 'Con vehículo viejo', ubicacion: '', programa_id: 'p-refor', lat: null, lng: null, punto_origen: null, gps_precision_m: null,
          alcaldia_cve: null, alcaldia: null, colonia_cve: null, colonia: null, fecha: '2026-09-25', comentarios: '', cabo_id: u.id, estatus: 'cerrada', fecha_inicio: '2026-09-25T09:00:00-06:00', fecha_cierre: '2026-09-25T14:00:00-06:00',
          encargado_id: u.id, editado_por_id: null, fecha_ultima_edicion: null, arboles_previstos: 1, puntos_revisados: [], reporte_en: null,
          vehiculo_id: 'v-VIEJO2', vehiculo_placa: 'VIEJO 2', vehiculo_modelo: 'Dodge', vehiculo_tipo: 'Estacas' }, Object.fromEntries(SRP.reportes.CAMPOS.map(k => [k, ''])));
      const r = { id: 'pl-v40', jornada_id: 'jr-v40', estatus: 'activo', cabo_id: u.id, lat: 19.4326, lng: -99.1332, punto_origen: 'gps', gps_precision_m: 6, alcaldia: 'Cuauhtémoc', alcaldia_cve: '09015',
          colonia: null, colonia_cve: null, uga: 'CUH-021', uga_borde_m: 50, capa_version: SRP.derivacion.derivar(19.4326, -99.1332).capa_version, especie_id: 'ESP-0002', especie_otra: '', programa_id: 'p-refor',
          fecha_plantacion: '2026-09-25', comentarios: '', foto_id: null, foto_base64: null, fecha_registro: '2026-09-25T10:00:00-06:00', fecha_ultima_edicion: null, editado_por_id: null, folio: null };
      await SRP.almacen.guardarJuntos([{ almacen: 'jornadas', objeto: j, bitacora: SRP.bitacora.entrada('CREADO', 'jornada', 'jr-v40', 'prueba') },
                                      { almacen: 'plantaciones', objeto: r, bitacora: SRP.bitacora.entrada('CREADO', 'plantacion', 'pl-v40', 'prueba') }]);
      await SRP.almacen._tx(['vehiculos'], 'readwrite', (tx) => { const st = tx.objectStore('vehiculos');
        st.put(v('v-VIEJO1', 'VIEJO 1', null)); st.put(v('v-VIEJO2', 'VIEJO 2', null)); st.put(v('v-ALTA1', 'ALTA 1', 'u-admin-1')); st.delete('v-PRU003'); });
      localStorage.setItem(SRP.CONFIG.CLAVE_SELLO, 'sello-viejo'); }""")
    pg40.reload(); pg40.wait_for_timeout(1800)
    v40=pg40.evaluate("""async () => { const c = await SRP.almacen.catalogos(), por = id => c.find(x => x.id === id), j = await SRP.almacen.uno('jornadas', 'jr-v40');
      return { arranque: SRP.almacen.arranque, viejo1: !!por('v-VIEJO1'), viejo2: por('v-VIEJO2') ? por('v-VIEJO2').activo : 'sin', alta: por('v-ALTA1') ? por('v-ALTA1').activo : 'sin',
        pru: c.filter(x => x.tipo === 'vehiculo' && /^PRU \\d{3}$/.test(x.nombre)).length, jornada: [j.vehiculo_id, j.vehiculo_placa], arbol: !!(await SRP.almacen.uno('plantaciones', 'pl-v40')) }; }""")
    ok(v40['arranque']=='conservado' and v40['viejo1'] is False and v40['viejo2'] is False and v40['alta'] is True and v40['pru']==16 and v40['jornada']==['v-VIEJO2','VIEJO 2'] and v40['arbol'],
       'con capturas, el sello nuevo agrega los vehículos de prueba que falten, quita los de arranque viejos sin uso, desactiva el que usa una jornada (que conserva su copia) y no toca los dados de alta: %s' % v40)
    ok(not err40,'sin errores en consola: %s' % err40[:2])
    ctx40.close()


    # ---------- CORRECCIONES DE LA REVISIÓN DE PANTALLAS ----------
    ctx41=b.new_context(viewport={'width':390,'height':844}, timezone_id='America/Mexico_City'); pg41=ctx41.new_page(); err41=[]
    pg41.on('pageerror', lambda e: err41.append(str(e))); pg41.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err41.append(m.text))
    pg41.goto(BASE); pg41.wait_for_timeout(1200)
    acc41=pg41.evaluate("""(() => { const f = document.getElementById('form-acceso'), b = f.querySelector('button[type=submit]'), n = document.getElementById('acceso-ayuda');
      return { leyenda: document.body.innerHTML.includes('son obligatorios'), sep: Math.round(n.getBoundingClientRect().top - b.getBoundingClientRect().bottom) }; })()""")
    ok(not acc41['leyenda'] and acc41['sep']>=8,'sin la leyenda «Los campos marcados con * son obligatorios» en ninguna pantalla, y «¿No puede entrar?» no va pegado al botón: %s' % acc41)
    pg41.select_option('#sel-usuario-prueba','u-cabo-1'); pg41.click('#btn-entrar-prueba'); pg41.wait_for_timeout(700)
    pg41.evaluate("SRP.app.mostrarVista('registrar')"); pg41.wait_for_timeout(500)
    ok(pg41.locator('#panel-iniciar-jornada > .nota').count()==0,'Registrar jornada no lleva párrafo de presentación: el título basta')
    pg41.fill('#ini-nombre','Jardín de revisión'); o41=pg41.eval_on_selector_all('#ini-programa option','l=>l.map(o=>o.value).filter(Boolean)'); pg41.select_option('#ini-programa',o41[0]); pg41.fill('#ini-meta','3')
    pg41.evaluate("(f) => { const e = document.getElementById('ini-fecha'); e.value = f; e.dispatchEvent(new Event('input', {bubbles: true})); e.dispatchEvent(new Event('change', {bubbles: true})); }", HOY)
    pg41.click('#btn-iniciar-jornada'); pg41.wait_for_timeout(1200)
    ok(pg41.inner_text('#btn-jornada-cambiar').strip()=='Cambiar jornada','el botón de la franja dice «Cambiar jornada»')
    # Una especie tecleada sin elegirla de la lista también cuenta como árbol a medias
    pg41.fill('#campo-especie','Fres'); pg41.keyboard.press('Escape'); pg41.wait_for_timeout(300)
    pg41.evaluate("document.querySelector('.pestana[data-vista=registros]').click()"); pg41.wait_for_timeout(600)
    d41=[pg41.is_visible('#dlg-confirmar'), pg41.inner_text('#dlg-confirmar') if pg41.is_visible('#dlg-confirmar') else '']
    ok(d41[0] and 'La especie: Fres.' in d41[1],'con sólo la especie tecleada, salir de «Nuevo registro» pregunta antes de descartar el árbol: %s' % d41[1].replace('\n',' | ')[:160])
    pg41.click('#btn-confirmar-no'); pg41.wait_for_timeout(300)
    ok(pg41.evaluate("SRP.app.vista")=='registrar' and pg41.input_value('#campo-especie')=='Fres','al cancelar se queda en el árbol con lo escrito')
    pg41.evaluate("SRP.formulario.limpiar()"); pg41.wait_for_timeout(200)
    pg41.evaluate("document.getElementById('coord-lat').value = '19.43'"); 
    ok(pg41.evaluate("SRP.formulario.aMedias() && SRP.formulario.resumenAMedias().includes('Las coordenadas escritas.')"),'unas coordenadas escritas sin aplicar también cuentan')
    pg41.evaluate("SRP.formulario.limpiar()"); pg41.wait_for_timeout(200)
    ok(not pg41.evaluate("SRP.formulario.aMedias()"),'un formulario vacío no pregunta nada al salir')
    pg41.evaluate("SRP.app.mostrarVista('registros')"); pg41.wait_for_timeout(300); pg41.evaluate("SRP.app.mostrarVista('registrar')"); pg41.wait_for_timeout(700)
    # El folio del árbol guardado sin «(simulado)»
    pg41.evaluate("SRP.mapa.colocar(19.4326, -99.1332, 'Punto.', { origen: 'gps', precision: 5, centrar: true })"); pg41.wait_for_timeout(500)
    pg41.evaluate("SRP.formulario.elegirEspecie('ESP-0002')"); pg41.wait_for_timeout(200)
    pg41.click('#btn-revisar'); pg41.wait_for_timeout(1500)
    if pg41.is_visible('#dlg-resumen'): pg41.click('#btn-resumen-guardar'); pg41.wait_for_timeout(1500)
    g41=pg41.evaluate("document.getElementById('franja-guardado').hidden ? '' : document.getElementById('franja-guardado').textContent.replace(/\\s+/g, ' ')")
    ok('(simulado)' not in g41 and 'Guardado' in g41,'la franja «Guardado» no dice «(simulado)» junto al folio: %s' % g41.replace('\n',' | ')[:120])
    # La guía «¿Qué hacer sin internet?»: sólo la cola, con cuántos y de qué días
    pg41.evaluate("SRP.envio.forzarSinSenal(true)"); pg41.wait_for_timeout(300)
    pg41.evaluate("""async () => { const u = SRP.sesion.usuario, cv = SRP.derivacion.derivar(19.4326, -99.1332).capa_version, j = (await SRP.almacen.todos('jornadas'))[0];
      for (const [id, f] of [['pl-c1', '2026-09-27'], ['pl-c2', '2026-09-28'], ['pl-c3', '2026-09-28']]) {
        const r = { id, jornada_id: j.id, estatus: 'activo', cabo_id: u.id, lat: 19.4326, lng: -99.1332, punto_origen: 'gps', gps_precision_m: 6, alcaldia: 'Cuauhtémoc', alcaldia_cve: '09015',
          colonia: null, colonia_cve: null, uga: 'CUH-021', uga_borde_m: 50, capa_version: cv, especie_id: 'ESP-0002', especie_otra: '', programa_id: j.programa_id,
          fecha_plantacion: f, comentarios: '', foto_id: null, foto_base64: null, fecha_registro: f + 'T10:00:00-06:00', fecha_ultima_edicion: null, editado_por_id: null, folio: null };
        await SRP.almacen.guardarConBitacora('plantaciones', r, SRP.bitacora.entrada('CREADO', 'plantacion', id, 'prueba')); } }""")
    pg41.click('#conexion'); pg41.wait_for_timeout(700)
    s41=[pg41.is_visible('#senal-cola'), pg41.inner_text('#senal-cola-texto') if pg41.is_visible('#senal-cola') else '', pg41.is_hidden('#senal-estado'), pg41.inner_text('#dlg-senal')]
    hoy41=pg41.evaluate("SRP.util.formatearFecha(SRP.util.fechaHoy())")
    ok(s41[0] and (s41[1]=='3 registros por enviar: 28-SEP-2026 (2) y 27-SEP-2026 (1).' or s41[1]=='4 registros por enviar: %s (1), 28-SEP-2026 (2) y 27-SEP-2026 (1).' % hoy41) and s41[2] and 'Protegido' not in s41[3] and 'Espacio usado' not in s41[3] and 'Abre sin señal' not in s41[3],
       'con registros en cola, la guía dice cuántos y de qué días, del más reciente al más antiguo, sin el estado del teléfono: %s' % s41[1])
    pg41.click('#btn-senal-cerrar'); pg41.wait_for_timeout(200)
    pg41.evaluate("SRP.envio.forzarSinSenal(false)"); pg41.wait_for_timeout(300)
    ok(not err41,'sin errores en consola: %s' % err41[:2])
    ctx41.close()


    # ---------- PROGRAMAS NUEVOS ----------
    ctx42=b.new_context(viewport={'width':390,'height':844}); pg42=ctx42.new_page(); err42=[]
    pg42.on('pageerror', lambda e: err42.append(str(e)))
    pg42.goto(BASE); pg42.wait_for_timeout(1200)
    pg42.select_option('#sel-usuario-prueba','u-cabo-1'); pg42.click('#btn-entrar-prueba'); pg42.wait_for_timeout(700)
    pg42.evaluate("SRP.app.mostrarVista('registrar')"); pg42.wait_for_timeout(500)
    p42=pg42.eval_on_selector_all('#ini-programa option','l=>l.map(o=>o.textContent.trim()).filter(t => t && !t.startsWith("Seleccione"))')
    ok(p42==['Reforestación Urbana','Centro Histórico','Compensaciones','Palmeras','Territorios de Paz','Utopías','Solicitud especial'],'Iniciar jornada ofrece a SEDEMA los programas y «Solicitud especial» al final, con «Palmeras» y «Compensaciones» por separado y sin «Jornadas de voluntariado»: %s' % p42)
    g42=pg42.evaluate("""() => { const d = s => { const o = document.querySelector(s + ' option[value=""]'); return o ? [o.textContent, o.disabled, o.hidden, document.querySelector(s).value] : null; };
      return [d('#ini-programa'), d('#ini-solicitante')]; }""")
    ok(g42==[['Seleccione un programa',True,True,''],['Seleccione quién lo solicita',True,True,'']],'«Seleccione un programa» y «Seleccione quién lo solicita» sólo guían: se ven sin nada elegido y no son opciones de la lista: %s' % g42)
    # Un teléfono con capturas y el sello anterior los recibe sin perder lo capturado
    pg42.evaluate("""async () => { await SRP.almacen._tx(['programas'], 'readwrite', tx => { ['p-palmeras', 'p-compensaciones', 'p-territorios-paz', 'p-utopias'].forEach(id => tx.objectStore('programas').delete(id));
        SRP.almacen.ponerCatalogo(tx, Object.assign({}, SRP.ref.catalogoPorId['p-solicitud'], { nombre: 'Solicitud' })); });
      const u = SRP.sesion.usuario;
      await SRP.almacen.guardarConBitacora('plantaciones', { id: 'pl-p42', jornada_id: null, estatus: 'activo', cabo_id: u.id, lat: 19.4326, lng: -99.1332, especie_id: 'ESP-0002', programa_id: 'p-refor', fecha_plantacion: '2026-09-20', fecha_registro: '2026-09-20T10:00:00-06:00', folio: null }, SRP.bitacora.entrada('CREADO', 'plantacion', 'pl-p42', 'prueba'));
      localStorage.setItem(SRP.CONFIG.CLAVE_SELLO, 'sello-viejo'); }""")
    pg42.reload(); pg42.wait_for_timeout(1800)
    q42=pg42.evaluate("""async () => { const c = await SRP.almacen.catalogos(); return { arr: SRP.almacen.arranque, pal: c.some(x => x.id === 'p-palmeras'), vol: c.some(x => x.id === 'p-compensaciones'),
      paz: c.some(x => x.id === 'p-territorios-paz'), uto: c.some(x => x.id === 'p-utopias'), sol: (c.find(x => x.id === 'p-solicitud') || {}).nombre, arbol: !!(await SRP.almacen.uno('plantaciones', 'pl-p42')) }; }""")
    ok(q42=={'arr':'conservado','pal':True,'vol':True,'paz':True,'uto':True,'sol':'Solicitud especial','arbol':True},'un teléfono con capturas recibe los programas nuevos con el sello nuevo, «Solicitud» pasa a «Solicitud especial» y conserva lo capturado: %s' % q42)
    ok(not err42,'sin errores en consola: %s' % err42[:2])
    ctx42.close()


    # ---------- INSTITUCIONES (ALCALDÍAS, GOBIERNO DE LA CDMX, EMPRESAS, ORGANIZACIONES CIVILES) ----------
    ctx43=b.new_context(viewport={'width':390,'height':844}, timezone_id='America/Mexico_City', geolocation={'latitude':19.357,'longitude':-99.06}, permissions=['geolocation'])
    pg43=ctx43.new_page(); err43=[]
    pg43.on('pageerror', lambda e: err43.append(str(e))); pg43.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err43.append(m.text))
    pg43.goto(BASE); pg43.wait_for_timeout(1200)
    pg43.select_option('#sel-usuario-prueba','u-admin-1'); pg43.click('#btn-entrar-prueba'); pg43.wait_for_timeout(700)
    o43=pg43.evaluate("""(() => { const o = SRP.ref.deTipo('organizacion', false), por = {}; o.forEach(x => { por[x.tipo_organizacion] = (por[x.tipo_organizacion] || 0) + 1; });
      return { n: o.length, por, green: SRP.ref.catalogoPorId['o-green-cover'].nombre, refo: SRP.ref.catalogoPorId['o-reforestamos'].nombre,
        izp: [SRP.ref.catalogoPorId['o-alc-09007'].nombre, SRP.ref.nombreOrganizacion('o-alc-09007')], cuentas: SRP.ref.usuarios.length === 13 && SRP.ref.usuarios.every(u => u.nombre_completo && !('apellido_paterno' in u)),
        sobra: o.some(x => 'instrumento' in x || 'vigente_hasta' in x) }; })()""")
    ok(o43=={'n':21,'por':{'Gobierno de la CDMX':3,'Empresa privada':1,'Organización civil':1,'Alcaldía':16},'green':'Green Cover','refo':'Reforestamos México, A.C.','izp':['Iztapalapa','Alcaldía Iztapalapa'],'cuentas':True,'sobra':False},
       'de arranque vienen 21 instituciones en cuatro tipos —SEDEMA, PAOT, SOBSE, Green Cover, Reforestamos México y las 16 alcaldías, guardadas sin la palabra «Alcaldía»—; las trece cuentas con nombre completo: %s' % o43)
    # Catálogos › Instituciones: sólo renombrar y desactivar; alcaldías fijas; SEDEMA no se desactiva
    pg43.evaluate("SRP.app.mostrarVista('catalogos')"); pg43.wait_for_timeout(400)
    pg43.click('#cat-tipos .chip[data-tipo=organizacion]'); pg43.wait_for_timeout(500)
    fila=lambda t: pg43.locator('#tabla-catalogo tbody tr', has_text=t)
    t43=[pg43.inner_text('#cat-cuenta'), pg43.inner_text('#btn-cat-agregar').strip(), pg43.is_visible('#cat-nota-org'), pg43.inner_text('#cat-tipos .chip[data-tipo=organizacion]'),
         fila('Secretaría del Medio Ambiente').locator('button[data-accion=estado]').count(), fila('Iztapalapa').locator('button[data-accion]').count(),
         fila('Green Cover').locator('button[data-accion=editar]').count(), fila('Green Cover').locator('button[data-accion=estado]').count(), fila('Green Cover').locator('button[data-accion=eliminar]').count()]
    ok(t43==['21 instituciones · 14 inactivas','Agregar institución',True,'Instituciones',0,1,1,1,0],
       'la pestaña Instituciones agrega, renombra y desactiva; de las alcaldías sólo Iztapalapa y Coyoacán vienen activas y sólo se activan o desactivan; SEDEMA no se desactiva y ninguna se elimina: %s' % t43)
    # Una alcaldía inactiva se activa desde su tuerca, y se vuelve a ofrecer al dar de alta una cuenta
    accion(pg43, fila('Tlalpan'), 'estado'); pg43.wait_for_timeout(500)
    tl43=[pg43.evaluate("SRP.ref.catalogoPorId['o-alc-09012'].activo"), fila('Tlalpan').locator('button[data-accion]').evaluate_all('l=>l.map(b=>b.dataset.accion)')]
    accion(pg43, fila('Tlalpan'), 'estado'); pg43.wait_for_timeout(500)
    ok(tl43==[True, ['estado']] and pg43.evaluate("SRP.ref.catalogoPorId['o-alc-09012'].activo") is False,'una alcaldía se activa y se desactiva desde su tuerca; no se renombra ni se elimina: %s' % tl43)
    fila('Iztapalapa').click(); pg43.wait_for_timeout(300)
    ok(pg43.is_hidden('#dlg-catalogo'),'tocar una alcaldía no abre la edición')
    fila('Green Cover').click(); pg43.wait_for_timeout(300)
    r43=[pg43.inner_text('#dlg-catalogo-titulo'), pg43.is_hidden('#cat-clave'), pg43.is_disabled('#cat-tipo-org'), pg43.input_value('#cat-tipo-org')]
    pg43.fill('#cat-nombre','Reforestamos México, A.C.'); pg43.click('#form-catalogo button[type=submit]'); pg43.wait_for_timeout(300)
    dup43='Ya existe una institución con ese nombre' in pg43.inner_text('#cat-errores')
    pg43.fill('#cat-nombre','Green Cover México'); pg43.click('#form-catalogo button[type=submit]'); pg43.wait_for_timeout(500)
    ok(r43==['Renombrar institución',True,True,'Empresa privada'] and dup43 and pg43.evaluate("SRP.ref.catalogoPorId['o-green-cover'].nombre")=='Green Cover México',
       'renombrar una institución: sin clave a la vista, el tipo fijo, sin nombres repetidos: %s' % r43)
    pg43.evaluate("(async () => { const o = Object.assign({}, SRP.ref.catalogoPorId['o-green-cover'], { nombre: 'Green Cover' }); await SRP.almacen.guardarCatalogo(o, null); await SRP.ref.recargar(); SRP.catalogos.preparar(); })()"); pg43.wait_for_timeout(300)
    # Agregar una institución: sólo aquí, con su tipo (nunca Alcaldía) y la clave puesta por el sistema
    pg43.click('#btn-cat-agregar'); pg43.wait_for_timeout(300)
    ag43=[pg43.inner_text('#dlg-catalogo-titulo'), pg43.is_enabled('#cat-tipo-org'), pg43.eval_on_selector_all('#cat-tipo-org option:not([hidden])','l=>l.map(o=>o.value).filter(Boolean)'), pg43.is_hidden('#cat-clave')]
    pg43.fill('#cat-nombre','Viveros Ejemplo, S.A. de C.V.'); pg43.click('#form-catalogo button[type=submit]'); pg43.wait_for_timeout(300)
    sinTipo43='Elija el tipo de institución' in pg43.inner_text('#cat-errores')
    pg43.select_option('#cat-tipo-org','Empresa privada'); pg43.click('#form-catalogo button[type=submit]'); pg43.wait_for_timeout(500)
    n43=pg43.evaluate("(() => { const o = SRP.ref.deTipo('organizacion', false).find(x => x.nombre === 'Viveros Ejemplo, S.A. de C.V.'); return o ? [o.tipo_organizacion, o.clave, o.activo] : null; })()")
    ok(ag43==['Agregar institución',True,['Gobierno de la CDMX','Empresa privada','Organización civil'],True] and sinTipo43 and n43==['Empresa privada','VIVEROS_EJEMPLO_S_A_DE_C_V',True],
       'agregar una institución pide el tipo —sin Alcaldía— y el nombre; la clave la pone el sistema: %s %s' % (ag43, n43))
    # Dar de alta: tipo primero; la institución según el tipo; alcaldías sin repetir «Alcaldía»
    pg43.evaluate("SRP.app.mostrarVista('usuarios')"); pg43.wait_for_timeout(500)
    pg43.click('#btn-usr-agregar'); pg43.wait_for_timeout(300)
    orden43=pg43.evaluate("[...document.querySelectorAll('#form-usuario .campo > :is(input,select)')].map(e => e.id)")
    a43=[orden43[:6], pg43.is_hidden('#caja-usr-organizacion'), pg43.is_hidden('#caja-usr-area')]
    ok(a43[0]==['usr-tipo-org','usr-organizacion','usr-area','usr-nombre-completo','usr-correo','usr-cargo'] and a43[1] and a43[2],
       'el alta empieza por el tipo de institución; la institución y el área aparecen después, y el nombre va completo en un solo campo: %s' % a43)
    pg43.select_option('#usr-tipo-org','Alcaldía'); pg43.wait_for_timeout(200)
    al43=pg43.eval_on_selector_all('#usr-organizacion option','l=>l.map(o=>o.textContent)')
    ok(al43==['Seleccione la alcaldía','Coyoacán','Iztapalapa'] and pg43.inner_text('#etq-usr-organizacion').startswith('Alcaldía')
       and 'se activan en Catálogos' in pg43.inner_text('#usr-organizacion-ayuda'),
       'con «Alcaldía» salen sólo las activas, sin repetir la palabra, y se dice dónde activar las demás: %s' % al43)
    pg43.select_option('#usr-organizacion','o-alc-09007'); pg43.wait_for_timeout(200)
    b43=[pg43.is_hidden('#caja-usr-area'), pg43.eval_on_selector_all('#usr-perfil option','l=>l.map(o=>o.value).filter(Boolean)'), pg43.locator('#caja-usr-coordinador').count()==0]
    ok(b43==[True,['CABO','COORDINADOR','DIRECTIVO'],True],'una cuenta de alcaldía es de cabo, de coordinación o directiva, sin área y sin coordinadores: %s' % b43)
    pg43.fill('#usr-nombre-completo','Ramiro Iztapalapa Ejemplo'); pg43.fill('#usr-correo','cabo.izp@ejemplo.local'); pg43.fill('#usr-cargo','Cabo de cuadrilla')
    pg43.click('#form-usuario button[type=submit]'); pg43.wait_for_timeout(600)
    cizp=pg43.evaluate("SRP.ref.usuarios.find(u => u.correo === 'cabo.izp@ejemplo.local')")
    ok(pg43.is_hidden('#dlg-usuario') and cizp and [cizp['organizacion_id'], cizp['area_id'], cizp['perfil'], 'coordinadores_ids' in cizp, cizp['nombre_completo']]==['o-alc-09007',None,'CABO',False,'Ramiro Iztapalapa Ejemplo'],
       'se da de alta el cabo de la alcaldía: %s' % (cizp and [cizp['organizacion_id'], cizp['perfil'], cizp['nombre_completo']]))
    # En el alta sólo se elige: las instituciones nuevas se agregan en Catálogos
    pg43.click('#btn-usr-agregar'); pg43.wait_for_timeout(300)
    pg43.select_option('#usr-tipo-org','Empresa privada'); pg43.wait_for_timeout(200)
    em43=pg43.eval_on_selector_all('#usr-organizacion option','l=>l.map(o=>o.textContent).filter(t => !t.startsWith("Seleccione"))')
    ay43=pg43.is_visible('#usr-organizacion-ayuda') and 'Catálogos' in pg43.inner_text('#usr-organizacion-ayuda')
    pg43.select_option('#usr-organizacion', label='Viveros Ejemplo, S.A. de C.V.'); pg43.wait_for_timeout(200)
    pg43.fill('#usr-nombre-completo','Nadia Contratista Ejemplo'); pg43.fill('#usr-correo','nadia.viveros@ejemplo.local'); pg43.fill('#usr-cargo','Cabo de cuadrilla')
    pg43.click('#form-usuario button[type=submit]'); pg43.wait_for_timeout(600)
    ok(em43==['Green Cover','Viveros Ejemplo, S.A. de C.V.'] and ay43 and pg43.is_hidden('#dlg-usuario'),
       'en el alta la empresa se elige de la lista —sin «Agregar otra…»— y se avisa que las nuevas se agregan en Catálogos: %s' % em43)
    # Nombres y cargos escritos igual en todas las cuentas (D366): se ve cómo quedan antes de guardar, y se proponen los cargos que ya hay
    nc43=pg43.evaluate("""() => { const U = SRP.usuarios, n = t => U.nombrePropio(t), c = t => U.cargoNormal(t); return {
      n: [n('  MARÍA  DE LA LUZ PÉREZ-GIL '), n('juan de los santos y león'), n('De la Cruz Ana'), n('Fulana de Tal Ejemplo'), n('ÓSCAR ÑAÑEZ'), n('j. jesús ríos')],
      c: [c('TÉCNICO DE CAMPO'), c('Técnico De Campo'), c(' jud  de arbolado'), c('J.U.D. DE ARBOLADO'), c('Encargado del vivero Nezahualcóyotl'), c('JEFE DE ÁREA SEDEMA'), c('Enlace con la PAOT'), c('cabo'), c('')],
      dobles: U.cargosUsados().filter((x, i, l) => l.findIndex(y => SRP.util.normalizar(y) === SRP.util.normalizar(x)) !== i), igual: SRP.ref.usuarios.filter(u => n(u.nombre_completo) !== u.nombre_completo).map(u => u.nombre_completo) }; }""")
    ok(nc43=={'n':['María de la Luz Pérez-Gil','Juan de los Santos y León','De la Cruz Ana','Fulana de Tal Ejemplo','Óscar Ñañez','J. Jesús Ríos'],
              'c':['Técnico de campo','Técnico de campo','JUD de arbolado','J.U.D. de arbolado','Encargado del vivero Nezahualcóyotl','Jefe de área SEDEMA','Enlace con la PAOT','Cabo',''],
              'dobles':[],'igual':[]},
       'el nombre va con mayúscula inicial y sus partículas en minúscula; el cargo, sólo con la primera, y respeta las siglas: %s' % nc43)
    pg43.click('#btn-usr-agregar'); pg43.wait_for_timeout(300)
    pg43.fill('#usr-nombre-completo','Rosa Encino Ejemplo'); pg43.fill('#usr-cargo','Cabo de cuadrilla'); q43=[pg43.is_hidden('#usr-nombre-queda'), pg43.is_hidden('#usr-cargo-queda')]
    pg43.fill('#usr-nombre-completo','ROSA ENCINO DEL  MONTE'); pg43.fill('#usr-cargo','CABO DE CUADRILLA'); q43+=[pg43.inner_text('#usr-nombre-queda'), pg43.inner_text('#usr-cargo-queda'), 'Cabo de cuadrilla' in pg43.eval_on_selector_all('#usr-cargos option','l=>l.map(o=>o.value)')]
    pg43.select_option('#usr-tipo-org','Alcaldía'); pg43.select_option('#usr-organizacion','o-alc-09007'); pg43.fill('#usr-correo','Rosa.Encino@Ejemplo.local')
    pg43.click('#form-usuario button[type=submit]'); pg43.wait_for_timeout(600)
    q43+=pg43.evaluate("(() => { const u = SRP.ref.usuarios.find(x => x.correo === 'rosa.encino@ejemplo.local'); return [u.nombre_completo, u.cargo_rol]; })()")
    ok(q43==[True,True,'Se guardará así: Rosa Encino del Monte','Se guardará así: Cabo de cuadrilla',True,'Rosa Encino del Monte','Cabo de cuadrilla'],
       'al dar de alta se ve cómo quedarán el nombre y el cargo, y así se guardan: %s' % q43)
    pg43.evaluate("(async () => { const u = SRP.ref.usuarios.find(x => x.correo === 'rosa.encino@ejemplo.local'); await SRP.almacen.borrarConBitacora('usuarios', u.id, SRP.bitacora.entrada('ELIMINADO', 'usuario', u.id, u.correo)); await SRP.ref.recargar(); SRP.usuarios.preparar(); })()"); pg43.wait_for_timeout(400)
    emp43=pg43.evaluate("SRP.ref.usuarios.find(x => x.correo === 'nadia.viveros@ejemplo.local').organizacion_id")
    r43=pg43.evaluate("""(() => { SRP.usuarios.editando = null;
      const v = (d) => SRP.usuarios.validar(Object.assign({ nombre_completo: 'Ana Prueba', correo: 'nuevo' + Math.random() + '@ejemplo.local', cargo_rol: 'X', area_id: null, institucion_nueva: '' }, d)).map(e => e[1]);
      return { admin: v({ tipo_organizacion: 'Gobierno de la CDMX', organizacion_id: 'o-paot', perfil: 'ADMIN' }), coordP: v({ tipo_organizacion: 'Gobierno de la CDMX', organizacion_id: 'o-paot', perfil: 'COORDINADOR' }),
               coord: v({ tipo_organizacion: 'Gobierno de la CDMX', organizacion_id: 'o-paot', perfil: 'CABO', coordinadores_ids: ['u-coord-1'] }),
               area: v({ tipo_organizacion: 'Gobierno de la CDMX', organizacion_id: 'o-sedema', perfil: 'CABO' }), sinTipo: v({ tipo_organizacion: '', organizacion_id: '', perfil: 'CABO' }),
               sinAlc: v({ tipo_organizacion: 'Alcaldía', organizacion_id: '', perfil: 'CABO' }), unNombre: v({ tipo_organizacion: 'Alcaldía', organizacion_id: 'o-alc-09003', perfil: 'CABO', nombre_completo: 'Ana' }) }; })()""")
    FUERA='La Administración global es sólo de la Secretaría: fuera de ella, la cuenta es de cabo, de coordinación o directiva.'
    ok(r43=={'admin':[FUERA],'coordP':[],'coord':[],'area':['Elija el área.'],'sinTipo':['Elija el tipo de institución.'],
             'sinAlc':['Elija la alcaldía.'],'unNombre':['Escriba nombre y al menos un apellido.']},'las reglas de la cuenta: Administración sólo en SEDEMA, coordinación también fuera, sin coordinadores que revisar, área sólo en SEDEMA, tipo e institución obligatorios, nombre con apellido: %s' % r43)
    pg43.select_option('#usr-filtro-org','o-alc-09007'); pg43.wait_for_timeout(300)
    ok(pg43.inner_text('#usr-cuenta').startswith('4 de 15') and 'Alcaldía Iztapalapa' in pg43.inner_text('#tabla-usuarios tbody'),'Usuarios filtra por institución: %s' % pg43.inner_text('#usr-cuenta'))
    # El cabo de la alcaldía inicia una jornada: queda a nombre de la alcaldía, sin chófer ni vehículo
    pg43.click('#btn-cuenta'); pg43.click('#btn-cambiar-perfil'); pg43.wait_for_timeout(300)
    ok('Alcaldía Iztapalapa' in pg43.inner_text('#sel-usuario-prueba'),'la lista de prueba dice la institución de las cuentas de fuera')
    pg43.select_option('#sel-usuario-prueba',cizp['id']); pg43.click('#btn-entrar-prueba'); pg43.wait_for_timeout(700)
    jz=iniciar_jornada(pg43,'Camellón de la alcaldía')
    ok(pg43.evaluate("SRP.activa.jornada.organizacion_id")=='o-alc-09007','la jornada queda a nombre de la institución de quien la inicia')
    registrar(pg43,'aile','ESP-0002'); pg43.wait_for_timeout(300)
    pg43.evaluate("""async () => { const j = await SRP.almacen.uno('jornadas', '%s'); j.estatus = 'cerrada'; j.fecha_cierre = SRP.util.ahoraISO(); await SRP.almacen.guardarConBitacora('jornadas', j, null); }""" % jz); pg43.wait_for_timeout(300)
    reporte_de(pg43,'Camellón de la alcaldía')
    ok(pg43.is_visible('#dlg-cierre') and pg43.is_hidden('#caja-cie-chofer') and pg43.is_hidden('#caja-cie-vehiculo'),'el cierre de una jornada de la alcaldía no pide chófer ni vehículo')
    m43=pg43.evaluate("""async () => { const j = await SRP.almacen.uno('jornadas', '%s'); const regs = (await SRP.almacen.todos('plantaciones')).filter(r => r.jornada_id === j.id && r.estatus === 'activo');
      return SRP.reportes.modelo(regs, j, j.fecha, null).identificacion.map(x => x[0] + ': ' + x[1]); }""" % jz)
    ok('Institución que ejecuta: Alcaldía Iztapalapa' in m43 and not any('Contrato' in x for x in m43),'el reporte dice la institución que ejecuta: %s' % [x for x in m43 if 'Instit' in x])
    pg43.click('#btn-cierre-cerrar'); pg43.wait_for_timeout(200)
    # Institución desactivada: sus cuentas no entran, ni con la sesión abierta
    pg43.evaluate("""async () => { const o = Object.assign({}, SRP.catalogos ? SRP.ref.catalogoPorId['%s'] : null, { activo: false });
      await SRP.almacen.guardarCatalogo(o, null); await SRP.ref.recargar(); }""" % emp43)
    pg43.evaluate("""async () => { const u = Object.assign({}, SRP.sesion.usuario, { organizacion_id: '%s' }); await SRP.almacen.guardarConBitacora('usuarios', u, null); }""" % emp43)
    pg43.reload(); pg43.wait_for_timeout(1500)
    pg43.fill('#acceso-correo','nadia.viveros@ejemplo.local'); pg43.fill('#acceso-clave','x'); pg43.click('#form-acceso button[type=submit]'); pg43.wait_for_timeout(500)
    ok(pg43.is_visible('#form-acceso') and 'está desactivada' in pg43.inner_text('#acceso-errores') and 'Viveros' not in pg43.inner_text('#sel-usuario-prueba'),
       'con la institución desactivada sus cuentas no entran —tampoco con la sesión abierta— y se dice por qué: %s' % pg43.inner_text('#acceso-errores').replace('\n',' | ')[:140])
    # Al abrir: cuentas de antes con tres campos de nombre y sin institución; instituciones con tipos, contrato o vigencia de antes
    pg43.evaluate("""() => SRP.almacen._tx(['usuarios', 'jornadas', 'instituciones'], 'readwrite', tx => {
      tx.objectStore('usuarios').put({ id: 'u-viejo', correo: 'v@ejemplo.local', nombre: 'Vieja', apellido_paterno: 'Cuenta', apellido_materno: '', perfil: 'CABO', activo: true });
      tx.objectStore('jornadas').put({ id: 'j-vieja', cabo_id: 'u-viejo', fecha: '2026-09-01', estatus: 'cerrada', nombre: 'Jornada de antes' });
      tx.objectStore('instituciones').put({ id: 'o-vieja', clave: 'VIEJA', nombre: 'Institución de antes', activo: true, tipo_organizacion: 'Organismo público', instrumento: 'X', vigente_hasta: '2030-01-01' });
      SRP.almacen.ponerCatalogo(tx, Object.assign({}, SRP.ref.catalogoPorId['o-alc-09003'], { nombre: 'Alcaldía Coyoacán' })); })""")
    pg43.reload(); pg43.wait_for_timeout(1500)
    mg43=pg43.evaluate("""async () => { const u = await SRP.almacen.uno('usuarios', 'u-viejo'), j = await SRP.almacen.uno('jornadas', 'j-vieja'), o = await SRP.almacen.catalogo('o-vieja'), c = await SRP.almacen.catalogo('o-alc-09003');
      return { u: [u.organizacion_id, u.nombre_completo, 'nombre' in u, 'apellido_paterno' in u], j: j.organizacion_id, o: [o.tipo_organizacion, 'instrumento' in o, 'vigente_hasta' in o], c: c.nombre }; }""")
    ok(mg43=={'u':['o-sedema','Vieja Cuenta',False,False],'j':'o-sedema','o':['Gobierno de la CDMX',False,False],'c':'Coyoacán'},
       'al abrir se ponen al día las cuentas (institución y nombre completo), las jornadas y las instituciones de antes, sin borrar nada: %s' % mg43)
    # Áreas de la Secretaría: las cuatro; un teléfono con capturas y el catálogo anterior pasa sus cuentas a la nueva
    ar43=pg43.evaluate("SRP.ref.deTipo('area', false).map(a => a.nombre)")
    pg43.evaluate("""async () => { await SRP.almacen._tx(['areas', 'usuarios'], 'readwrite', tx => {
        SRP.almacen.ponerCatalogo(tx, { id: 'a-div', tipo: 'area', clave: 'DIV', nombre: 'Dirección de Infraestructura Verde', activo: true, creado_por_id: 'u-admin-1', fecha_creacion: '2026-09-01T09:00:00-06:00', editado_por_id: null, fecha_ultima_edicion: null });
        SRP.almacen.ponerCatalogo(tx, Object.assign({}, SRP.ref.catalogoPorId['a-sia'], { nombre: 'Coordinación del SIA' }));
        tx.objectStore('usuarios').put(Object.assign({}, SRP.ref.usuarioPorId['u-coord-1'], { area_id: 'a-div' })); });
      localStorage.setItem(SRP.CONFIG.CLAVE_SELLO, 'sello-viejo'); }""")
    pg43.reload(); pg43.wait_for_timeout(1500)
    rt43=pg43.evaluate("""async () => ({ arr: SRP.almacen.arranque, div: !!(await SRP.almacen.catalogo('a-div')), sia: (await SRP.almacen.catalogo('a-sia')).nombre,
      coord: (await SRP.almacen.uno('usuarios', 'u-coord-1')).area_id })""")
    ok(sorted(ar43)==['DGEIRA','DGSANPAVA','Oficina de la Secretaría','Sistema de Información Ambiental'] and rt43=={'arr':'conservado','div':False,'sia':'Sistema de Información Ambiental','coord':'a-dgsanpava'},
       'las áreas son DGSANPAVA, Oficina de la Secretaría, Sistema de Información Ambiental y DGEIRA; un teléfono con capturas pasa sus cuentas del área retirada a DGSANPAVA y renombra la del SIA: %s %s' % (ar43, rt43))
    ok(not err43,'sin errores en consola: %s' % err43[:2])
    ctx43.close()


    # ---------- SUPERVISIÓN E INFORMES POR INSTITUCIÓN ----------
    ctx44=b.new_context(viewport={'width':1280,'height':900}, timezone_id='America/Mexico_City', accept_downloads=True); pg44=ctx44.new_page(); err44=[]
    pg44.on('pageerror', lambda e: err44.append(str(e))); pg44.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err44.append(m.text))
    pg44.goto(BASE); pg44.wait_for_timeout(1200)
    def entrar44(uid):
        if not pg44.is_visible('#sel-usuario-prueba'):
            pg44.evaluate("SRP.app.menuCuenta(false)"); pg44.click('#btn-cuenta'); pg44.click('#btn-cambiar-perfil'); pg44.wait_for_timeout(200)
        entrar_como(pg44, uid); pg44.wait_for_timeout(900)
    entrar44('u-admin-1')
    d44=pg44.evaluate("""async () => { await SRP.demo.cargar(); const j = (await SRP.almacen.todos('jornadas')).filter(x => SRP.demo.es(x.id)), porOrg = {};
      j.forEach(x => { porOrg[x.organizacion_id] = (porOrg[x.organizacion_id] || 0) + 1; });
      const ext = j.filter(x => x.organizacion_id !== 'o-sedema');
      return { orgs: Object.keys(porOrg).sort(), sinVeh: ext.every(x => !x.vehiculo_id && !x.chofer && !x.personal && !x.apoyo), emp: SRP.ref.catalogoPorId['demo-org-empresa'].tipo_organizacion,
               cuentas: SRP.ref.usuarios.filter(u => SRP.demo.es(u.id) && u.organizacion_id !== 'o-sedema').map(u => [u.perfil, u.area_id, (u.coordinadores_ids || [])[0] || null]) }; }""")
    CU44=[['CABO',None,None]]*9
    ok(d44['orgs']==sorted(['demo-org-empresa','o-alc-09003','o-alc-09007','o-green-cover','o-paot','o-reforestamos','o-sedema','o-sobse']) and d44['sinVeh'] and d44['emp']=='Empresa privada' and sorted(map(str,d44['cuentas']))==sorted(map(str,CU44)),
       'los datos de demostración traen instituciones de fuera: sus jornadas sin personal, chófer ni vehículo; sus cabos, sin área y sin coordinadores guardados: %s' % d44)
    pg44.evaluate("SRP.app.mostrarVista('supervision')"); pg44.wait_for_timeout(600)
    abrir_sup(pg44)
    pg44.click('#sup-tipos .chip[data-tipo=todo]'); pg44.wait_for_timeout(900)
    esperar(pg44, "!!document.querySelector('details.sup-grupo .sup-inst')", 20000)
    t44=pg44.evaluate("""(() => { const gs = [...document.querySelectorAll('details.sup-grupo')];
      const grupos = gs.map(g => [g.querySelector('summary span').textContent, g.open]);
      const filas = gs.flatMap(g => [...g.querySelectorAll('.sup-inst')].map(b => [...b.querySelectorAll('span')].map(x => x.textContent.trim())));
      const clases = [...new Set([...document.querySelectorAll('.sup-inst')].map(b => b.dataset.org))];
      return { titulo: document.getElementById('sup-t-quien').textContent, grupos, filas, clases, total: Number(document.querySelector('.sup-cifra b').textContent.replace(/,/g, '')) }; })()""")
    suma44=sum(int(f[1].replace(',','')) for f in t44['filas']) if t44 else -1
    ok(t44 and t44['titulo']=='Quién plantó' and [g[0] for g in t44['grupos']][0]=='Gobierno de la Ciudad' and not any(g[1] for g in t44['grupos']) and 'Secretaría del Medio Ambiente (SEDEMA)' in [f[0] for f in t44['filas']] and len(t44['filas'])==8 and suma44==t44['total'] and pg44.get_attribute('#caja-sup-organizacion','hidden') is None,
       'Supervisión de la Administración dice quién plantó, por grupo (cerrados de inicio) y por institución —SEDEMA y las siete de fuera—, y suman el total de la Ciudad: %s = %s' % (t44 and [(f[0],f[1]) for f in t44['filas']], t44 and t44['total']))
    pg44.click('details.sup-grupo summary >> nth=0'); pg44.wait_for_timeout(300)
    ok(pg44.evaluate("document.querySelector('details.sup-grupo').open"),'un grupo se despliega al tocarlo')
    izp44=next(f for f in t44['filas'] if f[0]=='Alcaldía Iztapalapa')
    pg44.click('#sup-filtros summary'); pg44.wait_for_timeout(150); pg44.select_option('#sup-organizacion','o-alc-09007'); pg44.wait_for_timeout(900)
    f44=[pg44.inner_text('.sup-cifra b >> nth=0'), pg44.locator('.sup-tabla-cabos tbody tr').count(), pg44.inner_text('#sup-filtros-texto'),
         pg44.locator('details[data-seccion=instituciones]').count(), pg44.inner_text('.sup-cifra >> nth=2')]
    ok(f44[0]==izp44[1] and f44[1]==4 and f44[2]=='Más filtros (1)' and f44[3]==0 and '3 de 3' in f44[4],
       'con la institución elegida quedan sólo sus árboles, sus 3 cabos (2 de demostración y el de arranque) y su coordinador, que también registra; «3 de 3 cabos» no cuenta al coordinador; y no se desglosa: %s' % f44)
    with pg44.expect_download() as dc44: pg44.click('#btn-sup-csv')
    csv44=open(dc44.value.path(), encoding='utf-8').read()
    ok(dc44.value.suggested_filename=='Arboles_todo_ALC_IZP.csv' and csv44.split('\r\n')[0].startswith('﻿"Folio","Fecha de plantación","Jornada","Jornada compartida","Institución que ejecuta","Quién registró"') and '"Alcaldía Iztapalapa"' in csv44 and 'SEDEMA' not in csv44,
       'la tabla para Excel dice la institución que ejecuta y se nombra por ella: %s' % dc44.value.suggested_filename)
    pg44.select_option('#sup-organizacion',''); pg44.wait_for_timeout(900)
    anio_con_datos(pg44, 900)
    with pg44.expect_download() as dp44: pg44.click('#btn-sup-pdf')
    dp44.value.save_as(sal('informe_org.pdf'))
    from pypdf import PdfReader as _Pdf44
    txt44=' '.join(' '.join((p.extract_text() or '') for p in _Pdf44(sal('informe_org.pdf')).pages).split())
    ok('POR INSTITUCIÓN' in txt44 and 'Viveros y Paisaje Ejemplo' in txt44 and 'Alcaldía Iztapalapa' in txt44,'el informe anual de la Ciudad trae el desglose por institución')
    # Un cabo de la alcaldía ve sólo lo suyo, sin filtro ni desglose de institución
    entrar44('u-demo-z2'); pg44.evaluate("SRP.app.mostrarVista('supervision')"); pg44.wait_for_timeout(700)
    abrir_sup(pg44)
    # Con la base de demostración el cálculo tarda: se espera a que los datos sean ya los de esta cuenta
    esperar(pg44, "!!(SRP.supervision.datos && SRP.supervision.datos.usuario && SRP.supervision.datos.usuario.id === 'u-demo-z2')", 6000); pg44.wait_for_timeout(300)
    z44=pg44.evaluate("""({ orgs: [...new Set(SRP.supervision.datos.jornadas.map(j => SRP.indicadores.organizacionDe(j)))],
      cabos: SRP.supervision.datos.jornadas.every(j => SRP.permisos.personasDe(j.dato || j).includes('u-demo-z2') || j.registros.some(r => r.cabo_id === 'u-demo-z2')) ? ['u-demo-z2'] : 'ajenas',
      titulo: document.getElementById('titulo-supervision').textContent, filtro: !document.getElementById('caja-sup-organizacion').hidden, desglose: !!document.querySelector('details[data-seccion=instituciones]') })""")
    ok(z44=={'orgs':['o-alc-09007'],'cabos':['u-demo-z2'],'titulo':'Mi avance','filtro':False,'desglose':False},'un cabo de la alcaldía ve sólo las jornadas en que trabajó (suyas, en relevo o compartidas) en «Mi avance», sin filtro ni desglose de instituciones: %s' % z44)
    entrar44('u-admin-1')
    q44=pg44.evaluate("async () => { await SRP.demo.quitar(); return [!!(await SRP.almacen.catalogo('demo-org-empresa')), !!(await SRP.almacen.catalogo('o-alc-09007'))]; }")
    ok(q44==[False,True],'al quitar la demostración se va también la empresa de demostración; la alcaldía, que es de arranque, se queda')
    ok(not err44,'sin errores en consola: %s' % err44[:2])
    ctx44.close()


    # ---------- UNA CUENTA DE PRUEBA POR TIPO Y REINICIO DE LOS DATOS DE PRUEBA ----------
    ctx45=b.new_context(viewport={'width':390,'height':844}); pg45=ctx45.new_page(); err45=[]
    pg45.on('pageerror', lambda e: err45.append(str(e))); pg45.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err45.append(m.text))
    pg45.goto(BASE); pg45.wait_for_timeout(1300)
    op45=pg45.eval_on_selector_all('#sel-usuario-prueba option','l=>l.map(o=>o.textContent)')
    PAOT='Procuraduría Ambiental y del Ordenamiento Territorial (PAOT)'
    ok(op45==['Administración SIA Ejemplo — Administración global','Zutana Ríos Ejemplo — Dirección','Perengano Gómez Ejemplo — Coordinación','Fulana de Tal Ejemplo — Cabo',
              'Mengano Paz Ejemplo — Dirección, Alcaldía Iztapalapa','Sergio Navarro Ejemplo — Coordinación, Alcaldía Iztapalapa','Ramiro Torres Ejemplo — Cabo, Alcaldía Iztapalapa'],
       'la entrada de prueba ofrece una cuenta por rol distinto: los cuatro perfiles de la Secretaría y los tres de una alcaldía; las demás cuentas de arranque existen pero no se listan: %s' % op45)
    c45=pg45.evaluate("SRP.ref.usuarios.filter(u => !SRP.ref.esSedema(u.organizacion_id)).map(u => [u.perfil, u.area_id, (u.coordinadores_ids || []).length ? u.coordinadores_ids.every(c => SRP.ref.usuarioPorId[c].organizacion_id === u.organizacion_id) : null])")
    ok(sorted(map(str,c45))==sorted(map(str,[['COORDINADOR',None,None]]*4+[['CABO',None,None]]*4+[['DIRECTIVO',None,None]])),'las cuentas de fuera no llevan área ni coordinadores guardados: la Coordinación trabaja con toda su institución: %s' % c45)
    # Con demostración, sus cuentas van aparte, en su grupo
    pg45.select_option('#sel-usuario-prueba','u-admin-1'); pg45.click('#btn-entrar-prueba'); pg45.wait_for_timeout(700)
    pg45.evaluate("SRP.demo.cargar()"); pg45.wait_for_timeout(200)
    esperar(pg45,"SRP.ref.usuarios.some(u => SRP.demo.es(u.id))",90000)
    pg45.evaluate("SRP.sesion.cerrar(); SRP.app.mostrarAcceso()"); pg45.wait_for_timeout(400)
    g45=pg45.evaluate("""(() => { const s = document.getElementById('sel-usuario-prueba'); const g = s.querySelector('optgroup');
      return { fuera: [...s.children].filter(x => x.tagName === 'OPTION').length, grupo: g ? g.label : null, demo: g ? g.children.length : 0 }; })()""")
    ok(g45=={'fuera':7,'grupo':None,'demo':0},'con los datos de demostración cargados la lista sigue igual: sus 16 cuentas no se ofrecen para entrar: %s' % g45)
    # Un teléfono con un sello anterior al de reinicio vuelve a empezar aunque tenga capturas
    pg45.evaluate("""async () => { await SRP.almacen.guardarConBitacora('plantaciones', { id: 'pl-45', jornada_id: null, estatus: 'activo', cabo_id: 'u-cabo-1', lat: 19.43, lng: -99.13, especie_id: 'ESP-0002', fecha_plantacion: '2026-09-20' }, null);
      localStorage.setItem(SRP.CONFIG.CLAVE_SELLO, '2026-09-29-instituciones'); }""")
    pg45.reload(); pg45.wait_for_timeout(1800)
    # El aviso sale poco después de arrancar: se espera a verlo, no un tiempo fijo
    esperar(pg45, "(() => { const a = document.getElementById('aviso'); return !!a && !a.hidden && /Se reiniciaron/.test(a.textContent); })()", 8000)
    r45=pg45.evaluate("""async () => ({ arr: SRP.almacen.arranque, arbol: !!(await SRP.almacen.uno('plantaciones', 'pl-45')), demo: (await SRP.almacen.todos('jornadas')).filter(j => SRP.demo.es(j.id)).length,
      cuentas: (await SRP.almacen.todos('usuarios')).length, sello: localStorage.getItem(SRP.CONFIG.CLAVE_SELLO) === SRP.CONFIG.SELLO_DATOS })""")
    aviso45=pg45.inner_text('#aviso') if pg45.is_visible('#aviso') else ''
    ok(r45=={'arr':'reiniciado','arbol':False,'demo':0,'cuentas':13,'sello':True} and 'Se reiniciaron los datos de prueba' in aviso45,
       'un teléfono con un sello anterior al de reinicio vuelve a empezar —sin capturas ni demostración, con las 13 cuentas— y lo avisa: %s' % r45)
    ok(not err45,'sin errores en consola: %s' % err45[:2])
    ctx45.close()


    # ---------- PROGRAMAS POR INSTITUCIÓN Y CIERRE DE EMPRESAS PRIVADAS ----------
    ctx46=b.new_context(viewport={'width':390,'height':844}, geolocation={'latitude':19.432,'longitude':-99.133}, permissions=['geolocation']); pg46=ctx46.new_page(); err46=[]
    pg46.on('pageerror', lambda e: err46.append(str(e))); pg46.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err46.append(m.text))
    pg46.goto(BASE); pg46.wait_for_timeout(1300)
    def programas46(uid):
        pg46.evaluate("SRP.sesion.cerrar(); SRP.app.mostrarAcceso()"); pg46.wait_for_timeout(300)
        entrar_como(pg46, uid); pg46.wait_for_timeout(700)
        pg46.evaluate("SRP.app.mostrarVista('registrar')"); pg46.wait_for_timeout(500)
        return pg46.eval_on_selector_all('#ini-programa option','l=>l.map(o=>o.textContent.trim()).filter(t => t && !t.startsWith("Seleccione"))')
    pr46={u: programas46(u) for u in ['u-cabo-alc','u-cabo-gob','u-cabo-osc','u-cabo-emp']}
    RU=['Reforestación Urbana']
    ok(pr46=={'u-cabo-alc':RU,'u-cabo-gob':RU+['Centro Histórico'],'u-cabo-osc':RU,'u-cabo-emp':['Palmeras']},'una empresa privada sólo puede elegir «Palmeras»; alcaldías y organizaciones civiles, sólo «Reforestación Urbana»; Gobierno de la CDMX, también «Centro Histórico»: %s' % pr46)
    v46=pg46.evaluate("(() => { document.getElementById('ini-programa').innerHTML += '<option value=\"p-refor\">x</option>'; document.getElementById('ini-programa').value = 'p-refor'; document.getElementById('ini-nombre').value = 'Prueba'; document.getElementById('ini-meta').value = '3'; SRP.activa.iniciarJornada(); return document.getElementById('ini-errores').textContent; })()")
    ok('no está disponible para su institución' in v46,'aunque se fuerce otro programa, una empresa no puede iniciar la jornada con él')
    jz46=iniciar_jornada(pg46,'Palmeras del camellón', programa='p-palmeras')
    registrar(pg46,'aile','ESP-0002', programa='p-palmeras'); pg46.wait_for_timeout(300)
    pg46.evaluate("""async () => { const j = await SRP.almacen.uno('jornadas', '%s'); j.estatus = 'cerrada'; j.fecha_cierre = SRP.util.ahoraISO(); await SRP.almacen.guardarConBitacora('jornadas', j, null); }""" % jz46); pg46.wait_for_timeout(300)
    reporte_de(pg46,'Palmeras del camellón')
    c46=[pg46.is_hidden('#caja-cie-personal'), pg46.is_hidden('#caja-cie-apoyo'), pg46.is_hidden('#caja-cie-chofer'), pg46.is_hidden('#caja-cie-vehiculo'), pg46.is_visible('#cie-observaciones')]
    ok(c46==[True,True,True,True,True],'el cierre de una jornada de empresa privada no pide personal participante, personal de apoyo, chófer ni vehículo; sí observaciones: %s' % c46)
    pg46.click('#btn-cierre-cerrar'); pg46.wait_for_timeout(200)
    programas46('u-cabo-gob')
    jg46=iniciar_jornada(pg46,'Jornada PAOT')
    registrar(pg46,'aile','ESP-0002'); pg46.wait_for_timeout(300)
    pg46.evaluate("""async () => { const j = await SRP.almacen.uno('jornadas', '%s'); j.estatus = 'cerrada'; j.fecha_cierre = SRP.util.ahoraISO(); await SRP.almacen.guardarConBitacora('jornadas', j, null); }""" % jg46); pg46.wait_for_timeout(300)
    reporte_de(pg46,'Jornada PAOT')
    g46=[pg46.is_hidden('#caja-cie-personal'), pg46.is_hidden('#caja-cie-apoyo'), pg46.is_hidden('#caja-cie-chofer'), pg46.is_hidden('#caja-cie-vehiculo')]
    ok(g46==[True,True,True,True],'en otra institución de fuera tampoco se piden personal ni vehículo: %s' % g46)
    pg46.click('#btn-cierre-cerrar'); pg46.wait_for_timeout(200)
    # Un teléfono con capturas y el programa de antes: «Palmeras y compensaciones» pasa a «Palmeras» y llega «Compensaciones»
    pg46.evaluate("""async () => { await SRP.almacen._tx(['programas'], 'readwrite', tx => { SRP.almacen.ponerCatalogo(tx, Object.assign({}, SRP.ref.catalogoPorId['p-palmeras'], { nombre: 'Palmeras y compensaciones', clave: 'PALMERAS_COMPENSACIONES' })); tx.objectStore('programas').delete('p-compensaciones'); });
      localStorage.setItem(SRP.CONFIG.CLAVE_SELLO, SRP.CONFIG.SELLO_REINICIO + '-previo'); }""")
    pg46.reload(); pg46.wait_for_timeout(1800)
    m46=pg46.evaluate("""async () => ({ arr: SRP.almacen.arranque, pal: [(await SRP.almacen.catalogo('p-palmeras')).nombre, (await SRP.almacen.catalogo('p-palmeras')).clave], comp: !!(await SRP.almacen.catalogo('p-compensaciones')), jornada: !!(await SRP.almacen.uno('jornadas', '%s')) })""" % jz46)
    ok(m46=={'arr':'conservado','pal':['Palmeras','PALMERAS'],'comp':True,'jornada':True},'un teléfono con capturas conserva lo capturado, renombra «Palmeras y compensaciones» a «Palmeras» y recibe «Compensaciones»: %s' % m46)
    ok(not err46,'sin errores en consola: %s' % err46[:2])
    ctx46.close()


    # ---------- COORDINACIÓN EN CADA INSTITUCIÓN, PROGRAMAS POR TIPO Y CIERRE SÓLO SEDEMA CON PERSONAL ----------
    ctx47=b.new_context(viewport={'width':390,'height':844}, timezone_id='America/Mexico_City', geolocation={'latitude':19.357,'longitude':-99.06}, permissions=['geolocation']); pg47=ctx47.new_page(); err47=[]
    pg47.on('pageerror', lambda e: err47.append(str(e))); pg47.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err47.append(m.text))
    pg47.goto(BASE); pg47.wait_for_timeout(1300)
    def entrar47(uid):
        pg47.evaluate("SRP.sesion.cerrar(); SRP.app.mostrarAcceso()"); pg47.wait_for_timeout(300)
        entrar_como(pg47, uid); pg47.wait_for_timeout(700)
    def programas47(uid):
        entrar47(uid); pg47.evaluate("SRP.app.mostrarVista('registrar')"); pg47.wait_for_timeout(500)
        return [pg47.eval_on_selector_all('#ini-programa option','l=>l.map(o=>o.textContent.trim()).filter(t => t && !t.startsWith("Seleccione"))'), pg47.input_value('#ini-programa')]
    pr47={u: programas47(u) for u in ['u-cabo-1','u-coord-alc','u-coord-gob','u-coord-emp','u-coord-osc']}
    ok(pr47=={'u-cabo-1':[['Reforestación Urbana','Centro Histórico','Compensaciones','Palmeras','Territorios de Paz','Utopías','Solicitud especial'],''],'u-coord-alc':[['Reforestación Urbana'],'p-refor'],'u-coord-gob':[['Reforestación Urbana','Centro Histórico'],''],
              'u-coord-emp':[['Palmeras'],'p-palmeras'],'u-coord-osc':[['Reforestación Urbana'],'p-refor']},
       'SEDEMA elige entre todos los programas, sin preselección; Gobierno de la CDMX, entre «Reforestación Urbana» y «Centro Histórico»; alcaldías y organizaciones civiles tienen sólo «Reforestación Urbana», y las empresas sólo «Palmeras», ya puesto: %s' % pr47)
    # Alta: fuera de la Secretaría hay cabo y coordinador; el cabo ya no se asigna a una coordinación
    entrar47('u-admin-1'); pg47.evaluate("SRP.app.mostrarVista('usuarios')"); pg47.wait_for_timeout(500)
    pg47.click('#btn-usr-agregar'); pg47.wait_for_timeout(300)
    pg47.select_option('#usr-tipo-org','Empresa privada'); pg47.wait_for_timeout(150); pg47.select_option('#usr-organizacion','o-green-cover'); pg47.wait_for_timeout(150)
    pf47=pg47.eval_on_selector_all('#usr-perfil option','l=>l.map(o=>o.textContent).filter(t=>!t.startsWith("Seleccione"))')
    pg47.select_option('#usr-perfil','CABO'); pg47.wait_for_timeout(150)
    co47=pg47.locator('#caja-usr-coordinador').count()==0
    ok(pf47==['Cabo','Coordinación','Dirección'] and co47,
       'en el alta de una institución de fuera se elige cabo, coordinador o directivo; el cabo ya no se asigna a un coordinador: %s' % pf47)
    pg47.fill('#usr-nombre-completo','Irma Palmera Ejemplo'); pg47.fill('#usr-correo','irma.palmera@ejemplo.local'); pg47.fill('#usr-cargo','Cabo de cuadrilla')
    pg47.click('#form-usuario button[type=submit]'); pg47.wait_for_timeout(600)
    n47=pg47.evaluate("(() => { const u = SRP.ref.usuarios.find(x => x.correo === 'irma.palmera@ejemplo.local'); return u ? [u.organizacion_id, u.perfil, 'coordinadores_ids' in u, u.area_id] : null; })()")
    ok(n47==['o-green-cover','CABO',False,None],'se da de alta un cabo de Green Cover, sin coordinador asignado: %s' % n47)
    # Alcance del coordinador de fuera: los cabos de su institución
    a47=pg47.evaluate("""(() => { const u = SRP.ref.usuarioPorId['u-coord-alc'], p = SRP.ref.usuarioPorId;
      return { cabos: SRP.indicadores.cabosAsignados(u), suyo: SRP.permisos.alcanza(u, { cabo_id: 'u-cabo-alc' }, p), sedema: SRP.permisos.alcanza(u, { cabo_id: 'u-cabo-1' }, p),
               paot: SRP.permisos.alcanza(u, { cabo_id: 'u-cabo-gob' }, p), emp: SRP.indicadores.cabosAsignados(p['u-coord-emp']).sort() }; })()""")
    ok(a47=={'cabos':['u-cabo-alc'],'suyo':True,'sedema':False,'paot':False,'emp':sorted([n47 and pg47.evaluate("SRP.ref.usuarios.find(x => x.correo === 'irma.palmera@ejemplo.local').id"),'u-cabo-emp'])},
       'el coordinador de la alcaldía ve y corrige lo de los cabos de su institución, nunca lo de SEDEMA ni lo de otra; el de la empresa cuenta a todos los suyos: %s' % a47)
    # El cabo de la alcaldía cierra su jornada: sin personal ni vehículo; su coordinador la ve en Supervisión
    entrar47('u-cabo-alc')
    jz47=iniciar_jornada(pg47,'Camellón coordinado')
    registrar(pg47,'aile','ESP-0002'); pg47.wait_for_timeout(300)
    pg47.evaluate("""async () => { const j = await SRP.almacen.uno('jornadas', '%s'); j.estatus = 'cerrada'; j.fecha_cierre = SRP.util.ahoraISO(); await SRP.almacen.guardarConBitacora('jornadas', j, null); }""" % jz47); pg47.wait_for_timeout(300)
    reporte_de(pg47,'Camellón coordinado')
    z47=[pg47.is_hidden('#caja-cie-'+c) for c in ['personal','apoyo','chofer','vehiculo']]+[pg47.is_hidden('label[for=cie-encargado]'), pg47.is_visible('#cie-observaciones'), pg47.is_visible('#cie-hora')]
    ok(z47==[True]*7,'el cierre del cabo de una alcaldía pide sólo observaciones y hora: %s' % z47)
    pg47.click('#btn-cierre-cerrar'); pg47.wait_for_timeout(200)
    mz47=pg47.evaluate("""async () => { const j = await SRP.almacen.uno('jornadas', '%s'); const regs = (await SRP.almacen.todos('plantaciones')).filter(r => r.jornada_id === j.id && r.estatus === 'activo');
      const m = SRP.reportes.modelo(regs, Object.assign({}, j, { personal: 'Persona Ejemplo', apoyo: 'Otra Ejemplo', chofer: 'Chofer Ejemplo', vehiculo_tipo: 'Pipa', vehiculo_placa: 'PRU 001', vehiculo_modelo: 'X' }), j.fecha, null);
      return [m.identificacion.filter(x => x[0] === 'Institución que ejecuta').map(x => x[1]), m.personal.length, m.vehiculo.length]; }""" % jz47)
    ok(mz47==[['Alcaldía Iztapalapa'],0,0],'el reporte de fuera dice la institución y no imprime personal ni vehículo, aunque la jornada los traiga de antes: %s' % mz47)
    entrar47('u-coord-alc'); pg47.evaluate("SRP.app.mostrarVista('supervision')"); pg47.wait_for_timeout(800)
    abrir_sup(pg47)
    s47=[pg47.inner_text('#titulo-supervision'), pg47.eval_on_selector_all('#sup-cabo option','l=>l.map(o=>o.textContent).filter(t=>!t.startsWith("Todos"))'), pg47.is_hidden('#caja-sup-organizacion')]
    ok(s47[0]=='Supervisión' and s47[1]==['Ramiro Torres Ejemplo'] and s47[2],'el coordinador de la alcaldía tiene Supervisión con sus cabos y sin filtro de institución: %s' % s47)
    # SEDEMA: cierre completo y la institución también en su reporte
    entrar47('u-cabo-1')
    js47=iniciar_jornada(pg47,'Glorieta SEDEMA')
    registrar(pg47,'aile','ESP-0002'); pg47.wait_for_timeout(300)
    pg47.evaluate("""async () => { const j = await SRP.almacen.uno('jornadas', '%s'); j.estatus = 'cerrada'; j.fecha_cierre = SRP.util.ahoraISO(); await SRP.almacen.guardarConBitacora('jornadas', j, null); }""" % js47); pg47.wait_for_timeout(300)
    reporte_de(pg47,'Glorieta SEDEMA')
    v47=[pg47.is_visible('#caja-cie-'+c) for c in ['personal','apoyo','chofer','vehiculo']]
    ok(v47==[True]*4,'el cierre de SEDEMA pide personal participante, personal de apoyo, chófer y vehículo: %s' % v47)
    pg47.click('#btn-cierre-cerrar'); pg47.wait_for_timeout(200)
    ms47=pg47.evaluate("""async () => { const j = await SRP.almacen.uno('jornadas', '%s'); const regs = (await SRP.almacen.todos('plantaciones')).filter(r => r.jornada_id === j.id && r.estatus === 'activo');
      return SRP.reportes.modelo(regs, j, j.fecha, null).identificacion.filter(x => x[0] === 'Institución que ejecuta').map(x => x[1]); }""" % js47)
    ok(ms47==['Secretaría del Medio Ambiente (SEDEMA)'],'el reporte de SEDEMA también dice la institución que ejecuta: %s' % ms47)
    # «Jornadas de voluntariado» se retira: con uso se desactiva; sin uso se quita
    PREVIO="SRP.CONFIG.SELLO_REINICIO + '-previo'"
    pg47.evaluate("""async () => { await SRP.almacen._tx(['programas'], 'readwrite', tx => SRP.almacen.ponerCatalogo(tx, { id: 'p-voluntariado', tipo: 'programa', clave: 'JORNADAS_VOLUNTARIADO', nombre: 'Jornadas de voluntariado', activo: true,
        creado_por_id: 'u-admin-1', fecha_creacion: '2026-09-01T09:00:00-06:00', editado_por_id: null, fecha_ultima_edicion: null }));
      const j = await SRP.almacen.uno('jornadas', '%s'); j.programa_id = 'p-voluntariado'; await SRP.almacen.guardarConBitacora('jornadas', j, null);
      localStorage.setItem(SRP.CONFIG.CLAVE_SELLO, %s); }""" % (js47, PREVIO))
    pg47.reload(); pg47.wait_for_timeout(1800)
    u47=pg47.evaluate("""async () => { const p = await SRP.almacen.catalogo('p-voluntariado'); return { arr: SRP.almacen.arranque, existe: !!p, activo: p ? p.activo : null,
      ofrece: SRP.ref.programasPara('o-sedema').some(x => x.id === 'p-voluntariado') }; }""")
    ok(u47=={'arr':'conservado','existe':True,'activo':False,'ofrece':False},'un teléfono con una jornada de «Jornadas de voluntariado» conserva la referencia, pero el programa queda inactivo y ya no se ofrece: %s' % u47)
    pg47.evaluate("""async () => { const j = await SRP.almacen.uno('jornadas', '%s'); j.programa_id = 'p-refor'; await SRP.almacen.guardarConBitacora('jornadas', j, null);
      localStorage.setItem(SRP.CONFIG.CLAVE_SELLO, %s); }""" % (js47, PREVIO))
    pg47.evaluate("""async () => { const ps = (await SRP.almacen.todos('plantaciones')).filter(r => r.programa_id === 'p-voluntariado');
      await SRP.almacen._tx(['plantaciones'], 'readwrite', tx => ps.forEach(r => tx.objectStore('plantaciones').put(Object.assign({}, r, { programa_id: 'p-refor' })))); }""")
    pg47.reload(); pg47.wait_for_timeout(1800)
    d47=pg47.evaluate("async () => !!(await SRP.almacen.catalogo('p-voluntariado'))")
    ok(d47 is False,'sin nada que lo use, «Jornadas de voluntariado» se quita del catálogo')
    # El sello de reinicio de este bloque vuelve a empezar los teléfonos del anterior
    pg47.evaluate("localStorage.setItem(SRP.CONFIG.CLAVE_SELLO, '2026-09-30-usuarios')")
    pg47.reload(); pg47.wait_for_timeout(1800)
    ok(pg47.evaluate("SRP.almacen.arranque")=='reiniciado','un teléfono con el sello del bloque anterior vuelve a empezar con las cuentas nuevas')
    ok(not err47,'sin errores en consola: %s' % err47[:2])
    ctx47.close()


    # ---------- QUIÉN USA CADA PROGRAMA, EN CATÁLOGOS ----------
    ctx48=b.new_context(viewport={'width':1280,'height':900}); pg48=ctx48.new_page(); err48=[]
    pg48.on('pageerror', lambda e: err48.append(str(e))); pg48.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err48.append(m.text))
    pg48.goto(BASE); pg48.wait_for_timeout(1300)
    def entrar48(uid):
        pg48.evaluate("SRP.sesion.cerrar(); SRP.app.mostrarAcceso()"); pg48.wait_for_timeout(300)
        entrar_como(pg48, uid); pg48.wait_for_timeout(700)
    def programas48(uid):
        entrar48(uid); pg48.evaluate("SRP.app.mostrarVista('registrar')"); pg48.wait_for_timeout(500)
        return [pg48.eval_on_selector_all('#ini-programa option','l=>l.map(o=>o.textContent.trim()).filter(t => t && !t.startsWith("Seleccione"))'), pg48.input_value('#ini-programa')]
    ok(pg48.evaluate("typeof SRP.CONFIG.PROGRAMAS_POR_TIPO_INSTITUCION")=='undefined','la regla de programas por institución no vive en la configuración')
    entrar48('u-admin-1')
    pg48.click('.pestana[data-vista=configuracion]'); pg48.wait_for_timeout(300); pg48.click('.cfg-tarjeta[data-ir=catalogos]'); pg48.wait_for_timeout(500)
    q48=pg48.evaluate("""(() => { const r = {}; document.querySelectorAll('#tabla-catalogo tbody tr').forEach(tr => { const c = tr.querySelector('[data-etiqueta="Quién lo usa"]'); r[tr.querySelector('.c-titulo').textContent] = c ? c.textContent : null; }); return r; })()""")
    ok(q48=={'Reforestación Urbana':'SEDEMA · Alcaldía · Gobierno de la CDMX · Organización civil','Centro Histórico':'SEDEMA · Gobierno de la CDMX','Palmeras':'SEDEMA · Empresa privada','Compensaciones':'Sólo SEDEMA','Territorios de Paz':'Sólo SEDEMA','Utopías':'Sólo SEDEMA','Solicitud especial':'Sólo SEDEMA'},
       'Catálogos › Programas dice quién usa cada programa: %s' % q48)
    pg48.click('#btn-cat-agregar'); pg48.wait_for_timeout(300)
    t48=[pg48.is_visible('#cat-tipos-org-botones'), pg48.eval_on_selector_all('#cat-tipos-org-botones .chip','l=>l.map(b=>[b.textContent, b.getAttribute("aria-pressed")])')]
    ok(t48==[True,[['Alcaldía','false'],['Gobierno de la CDMX','false'],['Empresa privada','false'],['Organización civil','false']]],'un programa nuevo ofrece los cuatro tipos de institución, sin marcar: sólo SEDEMA mientras no se marque otro: %s' % t48)
    pg48.fill('#cat-nombre','Arbolado escolar'); pg48.click('#cat-tipos-org-botones .chip[data-tipo="Alcaldía"]')
    pg48.click('#form-catalogo button[type=submit]'); pg48.wait_for_timeout(600)
    n48=pg48.evaluate("(() => { const p = SRP.ref.catalogos.find(c => c.tipo === 'programa' && c.nombre === 'Arbolado escolar'); return p ? p.tipos_organizacion : null; })()")
    ok(n48==['Alcaldía'],'se agrega «Arbolado escolar» para SEDEMA y las alcaldías: %s' % n48)
    accion(pg48, pg48.locator('#tabla-catalogo tbody tr', has_text='Palmeras'),'editar'); pg48.wait_for_timeout(300)
    e48=pg48.eval_on_selector_all('#cat-tipos-org-botones .chip[aria-pressed="true"]','l=>l.map(b=>b.textContent)')
    pg48.click('#cat-tipos-org-botones .chip[data-tipo="Organización civil"]')
    pg48.click('#form-catalogo button[type=submit]'); pg48.wait_for_timeout(600)
    p48=pg48.evaluate("""async () => [SRP.ref.catalogoPorId['p-palmeras'].tipos_organizacion, (await SRP.almacen.todos('bitacora')).filter(b => b.entidad_id === 'p-palmeras' && b.accion === 'EDITADO').map(b => b.detalle).pop()]""")
    ok(e48==['Empresa privada'] and p48[0]==['Empresa privada','Organización civil'] and 'tipos_organizacion' in (p48[1] or ''),'al editar «Palmeras» se ve lo marcado; se suma Organización civil y queda en la bitácora: %s %s' % (e48, p48))
    ok(pg48.locator('#tabla-catalogo tbody tr', has_text='Palmeras').locator('[data-etiqueta="Quién lo usa"]').inner_text()=='SEDEMA · Empresa privada · Organización civil','y la lista lo refleja')
    pr48={u: programas48(u) for u in ['u-cabo-1','u-cabo-alc','u-cabo-gob','u-cabo-emp','u-cabo-osc']}
    ok(pr48=={'u-cabo-1':[['Reforestación Urbana','Arbolado escolar','Centro Histórico','Compensaciones','Palmeras','Territorios de Paz','Utopías','Solicitud especial'],''],'u-cabo-alc':[['Reforestación Urbana','Arbolado escolar'],''],
              'u-cabo-gob':[['Reforestación Urbana','Centro Histórico'],''],'u-cabo-emp':[['Palmeras'],'p-palmeras'],'u-cabo-osc':[['Reforestación Urbana','Palmeras'],'']},
       'Iniciar jornada ofrece a cada institución lo marcado en el catálogo, sin tocar la configuración; SEDEMA, todos: %s' % pr48)
    # Un teléfono con programas sin el dato: los de arranque toman los suyos; los agregados, sólo SEDEMA
    pg48.evaluate("""async () => { const c = await SRP.almacen.catalogos(); await SRP.almacen._tx(['programas'], 'readwrite', tx => c.filter(x => x.tipo === 'programa').forEach(x => { const n = Object.assign({}, x); delete n.tipos_organizacion; SRP.almacen.ponerCatalogo(tx, n); })); }""")
    pg48.reload(); pg48.wait_for_timeout(1800)
    z48=pg48.evaluate("""async () => { const c = (await SRP.almacen.catalogos()).filter(x => x.tipo === 'programa'), r = {}; c.forEach(x => { r[x.nombre] = x.tipos_organizacion; }); return r; }""")
    ok(z48=={'Reforestación Urbana':['Alcaldía','Gobierno de la CDMX','Organización civil'],'Centro Histórico':['Gobierno de la CDMX'],'Palmeras':['Empresa privada'],'Compensaciones':[],'Territorios de Paz':[],'Utopías':[],'Arbolado escolar':[],'Solicitud especial':[]},
       'al abrir, un programa sin el dato lo recibe: el de arranque, el suyo; el agregado, sólo SEDEMA: %s' % z48)
    ok(not err48,'sin errores en consola: %s' % err48[:2])
    ctx48.close()


    # ---------- DEMOSTRACIÓN CON TODAS LAS INSTITUCIONES, PERFILES Y PROGRAMAS ----------
    ctx49=b.new_context(viewport={'width':1280,'height':900}); pg49=ctx49.new_page(); err49=[]
    pg49.on('pageerror', lambda e: err49.append(str(e))); pg49.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err49.append(m.text))
    pg49.goto(BASE); pg49.wait_for_timeout(1300)
    pg49.select_option('#sel-usuario-prueba','u-admin-1'); pg49.click('#btn-entrar-prueba'); pg49.wait_for_timeout(700)
    pg49.evaluate("SRP.demo.cargar()"); pg49.wait_for_timeout(200)
    esperar(pg49,"SRP.ref.usuarios.some(u => u.id === 'u-demo-v1')",120000)
    pg49.wait_for_timeout(500)
    d49=pg49.evaluate("""async () => { const j = (await SRP.almacen.todos('jornadas')).filter(x => SRP.demo.es(x.id)), P = SRP.ref.usuarioPorId;
      const org = new Set(j.map(x => x.organizacion_id)), prog = new Set(j.map(x => x.programa_id)), quien = new Set(j.map(x => x.cabo_id));
      const prueba = SRP.ref.usuarios.filter(u => !SRP.demo.es(u.id) && SRP.permisos.de(u).registrar).map(u => u.id);
      const cuentas = SRP.ref.usuarios.filter(u => SRP.demo.es(u.id));
      return { orgs: [...org].sort(), progs: [...prog].sort(), sinDatos: prueba.filter(id => !quien.has(id)),
        perfiles: [...new Set([...quien].map(id => P[id].perfil))].sort(),
        fueraDePrograma: j.filter(x => !SRP.ref.programasPara(x.organizacion_id).some(p => p.id === x.programa_id)).length,
        fueraConPersonal: j.filter(x => x.organizacion_id !== 'o-sedema' && (x.personal || x.apoyo || x.chofer || x.vehiculo_id)).length,
        coordAjeno: cuentas.filter(u => (u.coordinadores_ids || []).some(c => P[c].organizacion_id !== u.organizacion_id)).map(u => u.id),
        orgDeLaCuenta: j.filter(x => x.organizacion_id !== (P[x.cabo_id].organizacion_id)).length,
        emp: SRP.indicadores.cabosAsignados(P['u-coord-emp']).sort() }; }""")
    ok(d49['orgs']==sorted(['o-sedema','o-alc-09007','o-alc-09003','o-paot','o-sobse','o-green-cover','o-reforestamos','demo-org-empresa']),
       'la demostración trae jornadas de la Secretaría y de una institución de cada tipo (dos alcaldías, PAOT, SOBSE, Green Cover, Reforestamos México y la empresa de demostración): %s' % d49['orgs'])
    ok(d49['progs']==['p-centro','p-compensaciones','p-palmeras','p-refor','p-solicitud'],'con los cuatro programas y las solicitudes: %s' % d49['progs'])
    ok(d49['sinDatos']==[] and d49['perfiles']==['CABO','COORDINADOR'],'cada cuenta de prueba que registra —cabos y coordinadores, de SEDEMA y de fuera— tiene jornadas: faltan %s' % d49['sinDatos'])
    ok(d49['fueraDePrograma']==0 and d49['fueraConPersonal']==0 and d49['orgDeLaCuenta']==0,
       'cada jornada usa un programa de su institución, va a nombre de la institución de quien la registró y, fuera de SEDEMA, sin personal, chófer ni vehículo: %s' % [d49['fueraDePrograma'], d49['fueraConPersonal'], d49['orgDeLaCuenta']])
    ok(d49['coordAjeno']==[] and d49['emp']==['u-cabo-emp','u-demo-v1'],'cada cabo de demostración depende de un coordinador de su institución; el de Green Cover coordina a sus dos cabos: %s' % d49['emp'])
    # Cada coordinador de fuera ve en Supervisión a sus cabos con datos
    pg49.evaluate("SRP.sesion.cerrar(); SRP.app.mostrarAcceso()"); pg49.wait_for_timeout(300)
    entrar_como(pg49, 'u-coord-osc'); pg49.wait_for_timeout(800)
    pg49.evaluate("SRP.app.mostrarVista('supervision')"); pg49.wait_for_timeout(800)
    abrir_sup(pg49)
    # Mientras se lee lo suyo no queda en pantalla nada de la cuenta anterior
    previo49=pg49.eval_on_selector_all('#sup-cabo option','l=>l.map(o=>o.textContent).filter(t=>!t.startsWith("Todos"))')
    ok(all(n in ('Andrea Solís Ejemplo','Carmen Ibarra Ejemplo (Coordinación)','Olivia Reyes Demo','Omar Fuentes Demo') for n in previo49),
       'al entrar con otra cuenta, la lista de cabos no conserva los nombres de la cuenta anterior: %s' % previo49)
    esperar(pg49,"[...document.querySelectorAll('#sup-cabo option')].some(o => o.textContent.includes('Olivia'))",20000)
    pg49.click('#sup-tipos .chip[data-tipo=todo]'); pg49.wait_for_timeout(900)
    s49=pg49.eval_on_selector_all('#sup-cabo option','l=>l.map(o=>o.textContent).filter(t=>!t.startsWith("Todos"))')
    ok(sorted(s49)==sorted(['Andrea Solís Ejemplo','Carmen Ibarra Ejemplo (Coordinación)','Olivia Reyes Demo','Omar Fuentes Demo']) and 'árboles' in pg49.inner_text('#sup-cuerpo'),
       'la coordinadora de Reforestamos ve en Supervisión a sus tres cabos y lo suyo, con cifras: %s' % s49)
    # Al quitarla, las cuentas de prueba se quedan sin sus jornadas de demostración
    q49=pg49.evaluate("async () => { await SRP.demo.quitar(); const j = await SRP.almacen.todos('jornadas'); return [j.filter(x => SRP.demo.es(x.id)).length, !!SRP.ref.usuarioPorId['u-coord-osc'], !!(await SRP.almacen.uno('usuarios', 'u-demo-o1'))]; }")
    ok(q49==[0,True,False],'al quitar la demostración no queda ninguna de sus jornadas; las cuentas de prueba siguen y las de demostración se van: %s' % q49)
    ok(not err49,'sin errores en consola: %s' % err49[:2])
    ctx49.close()


    # ---------- CONFIGURACIÓN DE LA ADMINISTRACIÓN GLOBAL ----------
    ctx50=b.new_context(viewport={'width':390,'height':844}, timezone_id='America/Mexico_City'); pg50=ctx50.new_page(); err50=[]
    pg50.on('pageerror', lambda e: err50.append(str(e))); pg50.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err50.append(m.text))
    pg50.goto(BASE); pg50.wait_for_timeout(1300)
    def entrar50(uid):
        pg50.evaluate("SRP.sesion.cerrar(); SRP.app.mostrarAcceso()"); pg50.wait_for_timeout(300)
        entrar_como(pg50, uid); pg50.wait_for_timeout(700)
    # Sólo la Administración global la tiene, y no se abre llamándola directamente
    sin50=[]
    for uid in ['u-coord-1','u-cabo-1','u-coord-alc']:
        entrar50(uid); pg50.evaluate("SRP.app.mostrarVista('configuracion')"); pg50.wait_for_timeout(300)
        sin50.append([pg50.get_attribute('.pestana[data-vista=configuracion]','hidden') is not None, pg50.is_hidden('#vista-configuracion')])
    ok(sin50==[[True,True]]*3,'coordinación y cabos no tienen «Configuración» en la barra ni la abren llamándola directamente: %s' % sin50)
    entrar50('u-admin-1')
    pg50.click('#btn-cuenta'); pg50.wait_for_timeout(200)
    m50=pg50.eval_on_selector_all('#menu-cuenta .menu-opcion:not([hidden])','l=>l.map(b=>b.textContent.trim())')
    pg50.evaluate("SRP.app.menuCuenta(false)"); pg50.click('.pestana[data-vista=configuracion]'); pg50.wait_for_timeout(600)
    t50=pg50.eval_on_selector_all('.cfg-tarjeta:not([hidden])','l=>l.map(t=>[t.dataset.ir || t.dataset.abrir, t.querySelector(".cfg-titulo").textContent, t.querySelector(".cfg-resumen").textContent])')
    # La bandeja de posibles duplicados vive en el servidor: con datos de prueba no hay tarjeta ni se abre
    dup50=pg50.evaluate("() => [document.querySelector('.cfg-tarjeta[data-ir=duplicados]').hidden, (SRP.app.mostrarVista('duplicados'), SRP.app.vista)]")
    pg50.evaluate("SRP.app.mostrarVista('configuracion')"); pg50.wait_for_timeout(400)
    ok(dup50==[True,'registros'],'con datos de prueba no hay tarjeta de posibles duplicados, y su vista no se abre: %s' % dup50)
    ok('Configuración' not in m50 and 'Catálogos' not in m50 and 'Usuarios' not in m50,'el menú de la cuenta no trae Configuración, Catálogos ni Usuarios: se entra por la barra: %s' % m50)
    ok([x[:2] for x in t50]==[['usuarios','Usuarios'],['catalogos','Catálogos'],['parametros','Parámetros'],['cambios','Registro de cambios'],['carga','Carga masiva'],['acerca','Acerca del sistema'],['ayuda','Ayuda y manuales']]
       and t50[0][2]=='13 cuentas' and t50[1][2]=='7 programas · 7 instituciones · 83 especies' and t50[2][2]=='11 valores · sólo consulta' and t50[3][2]=='Sin cambios todavía' and t50[4][2]=='Plantilla, revisión y carga' and t50[5][2].startswith('Versión ')
       and t50[6][2]=='Con correo de contacto',
       'Configuración muestra siete tarjetas con su resumen al día (la de la ayuda dice si ya hay correo de contacto): %s' % t50)
    # Cada tarjeta lleva a su apartado y éste vuelve a Configuración
    ida50=[]
    for dest in ['usuarios','catalogos','parametros','cambios','carga','acerca']:
        pg50.click('.cfg-tarjeta[data-ir=%s]' % dest); pg50.wait_for_timeout(500)
        abierta=pg50.is_visible('#vista-%s' % dest)
        pg50.locator('#vista-%s [data-volver-configuracion]' % dest).click(); pg50.wait_for_timeout(400)
        ida50.append(abierta and pg50.is_visible('#vista-configuracion'))
    ok(ida50==[True]*6,'cada tarjeta abre su apartado y «Configuración», arriba, regresa: %s' % ida50)
    # Parámetros: los valores que usa el sistema, sólo para consulta
    pg50.click('.cfg-tarjeta[data-ir=parametros]'); pg50.wait_for_timeout(500)
    p50=pg50.eval_on_selector_all('#cfg-parametros .cfg-cifra','l=>l.map(d=>d.textContent)')
    ok(p50==['3 m','150 m','500 m','Hasta ±10 m','Hasta ±30 m','100 m','15 s','17:00 h','60 s','800 × 600 px','10 en teléfono · 25 en computadora'] and pg50.locator('#vista-parametros input, #vista-parametros select, #vista-parametros textarea').count()==0,
       'Parámetros muestra los valores que usa el sistema, sin campos para cambiarlos: %s' % p50)
    # Registro de cambios: una edición de catálogo y una desactivación de cuenta
    pg50.evaluate("""async () => { SRP.app.mostrarVista('catalogos'); await new Promise(r => setTimeout(r, 300));
      SRP.catalogos.abrirFormulario(SRP.ref.catalogoPorId['p-palmeras']); document.querySelector('#cat-tipos-org-botones .chip[data-tipo="Organización civil"]').click(); await SRP.catalogos.guardar();
      await new Promise(r => setTimeout(r, 1100)); await SRP.usuarios.cambiarEstado(SRP.ref.usuarioPorId['u-cabo-gob']); }""")
    pg50.wait_for_timeout(500)
    pg50.evaluate("SRP.app.mostrarVista('cambios')"); pg50.wait_for_timeout(700)
    c50=[pg50.inner_text('#cmb-cuenta'), [x.replace('\n',' | ') for x in pg50.eval_on_selector_all('#cmb-lista .cmb-item','l=>l.map(li=>li.innerText)')]]
    hoy50=pg50.evaluate("SRP.util.formatearFecha(SRP.util.fechaHoy())")
    ok(c50[0]=='2 cambios' and c50[1][0].startswith(hoy50 + ' · ') and 'Desactivación de la cuenta Lucía Méndez Ejemplo (Procuraduría Ambiental y del Ordenamiento Territorial (PAOT))' in c50[1][0] and 'Por Administración SIA Ejemplo (Administración global)' in c50[1][0]
       and 'Edición del programa Palmeras' in c50[1][1] and 'Cambió: quién puede usarlo' in c50[1][1],
       'el registro de cambios dice qué cambió, sobre qué, quién y cuándo —día y hora del teléfono—, lo más reciente primero: %s' % c50)
    pg50.select_option('#cmb-sobre','usuario'); pg50.wait_for_timeout(300)
    f50=[pg50.inner_text('#cmb-cuenta'), pg50.locator('#cmb-lista .cmb-item').count(), pg50.eval_on_selector_all('#cmb-quien option','l=>l.map(o=>o.textContent)')]
    ok(f50[0]=='1 de 2 cambios' and f50[1]==1 and f50[2]==['Todas las personas','Administración SIA Ejemplo'],'se filtra por cuentas o catálogos y por quién hizo el cambio: %s' % f50)
    # Acerca del sistema
    pg50.evaluate("SRP.app.mostrarVista('acerca')"); pg50.wait_for_timeout(800)
    a50=pg50.inner_text('#cfg-acerca')
    ok(pg50.evaluate("SRP.CONFIG.VERSION + ' (' + SRP.CONFIG.ETAPA + ')'") in a50 and 'srp_db, versión 12' in a50 and 'sia-2026-09-22' in a50 and 'iecm-2022' in a50 and 'Pendientes de envío' in a50,
       'Acerca del sistema dice versión, base, capas y pendientes de este equipo')
    anchos50=[]
    for v in ['configuracion','parametros','cambios','acerca']:
        pg50.evaluate("SRP.app.mostrarVista('%s')" % v); pg50.wait_for_timeout(400); anchos50.append(pg50.evaluate("document.documentElement.scrollWidth"))
    ok(all(a<=390 for a in anchos50),'en el teléfono ninguna de las cuatro pantallas se sale de lado: %s' % anchos50)
    ok(not err50,'sin errores en consola: %s' % err50[:2])
    ctx50.close()


    # ---------- CATÁLOGO DE ESPECIES EN EXCEL Y CARGA MASIVA ----------
    import openpyxl as _xl51, datetime as _dt51
    CAR51=sal('carga_prueba.xlsx')
    _wb=_xl51.Workbook(); _ws=_wb.active; _ws.title='Árboles'
    _ws.append(['Latitud','Longitud','Nombre científico','Fecha de plantación','Programa','Tipo de institución','Institución'])
    for _r in [[19.3571,-99.0601,'Fraxinus uhdei',_dt51.datetime(2025,3,10),'Reforestación Urbana','Alcaldía','Iztapalapa'],
               [19.3573,99.0603,'fraxinus  UHDEI','2025-03-10','Reforestación Urbana','Alcaldía','Alcaldía Iztapalapa'],
               ['19,3575','-99,0605','Fraxinus uhdei','10/03/2025','REFOR_URBANA','alcaldia','iztapalapa'],
               [19.29,-99.17,'Fraxinus uhdei',_dt51.datetime(2024,11,1),'Palmeras','Gobierno de la CDMX','PAOT'],
               [19.43,-99.13,'Arbolus inventadus','2025-01-01','Reforestación Urbana','Gobierno de la CDMX','SEDEMA'],
               [20.5,-99.13,'Fraxinus uhdei','2025-01-01','Reforestación Urbana','Gobierno de la CDMX','SEDEMA'],
               [19.43,-99.13,'Fraxinus uhdei','2099-01-01','Reforestación Urbana','Gobierno de la CDMX','SEDEMA'],
               [19.43,-99.13,'Fraxinus uhdei','2025-02-02','Programa X','Empresa','Green Cover'],
               [19.43,-99.13,'Fraxinus uhdei','2025-02-02','Palmeras','Empresa privada','Otra Empresa SA'],
               [19.3571,-99.0601,'Fraxinus uhdei',_dt51.datetime(2025,3,10),'Reforestación Urbana','Alcaldía','Iztapalapa'],
               [None]*7]:
        _ws.append(_r)
    _wb.save(CAR51)
    ctx51=b.new_context(viewport={'width':390,'height':844}, accept_downloads=True, timezone_id='America/Mexico_City'); pg51=ctx51.new_page(); err51=[]
    pg51.on('pageerror', lambda e: err51.append(str(e))); pg51.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err51.append(m.text))
    pg51.goto(BASE); pg51.wait_for_timeout(1300)
    pg51.select_option('#sel-usuario-prueba','u-coord-1'); pg51.click('#btn-entrar-prueba'); pg51.wait_for_timeout(700)
    pg51.evaluate("SRP.app.mostrarVista('carga')"); pg51.wait_for_timeout(300)
    ok(pg51.is_hidden('#vista-carga') and not pg51.evaluate("SRP.permisos.puede('carga.masiva')"),'la carga masiva es sólo de la Administración global')
    pg51.evaluate("SRP.sesion.cerrar(); SRP.app.mostrarAcceso()"); pg51.wait_for_timeout(300)
    pg51.select_option('#sel-usuario-prueba','u-admin-1'); pg51.click('#btn-entrar-prueba'); pg51.wait_for_timeout(700)
    # El catálogo de especies en Excel, con todos sus campos
    pg51.evaluate("SRP.app.mostrarVista('catalogos')"); pg51.wait_for_timeout(500)
    ex51=pg51.is_hidden('#btn-cat-excel')
    pg51.click('#cat-tipos .chip[data-tipo=especie]'); pg51.wait_for_timeout(500)
    with pg51.expect_download() as d51: pg51.click('#btn-cat-excel')
    d51.value.save_as(sal('especies51.xlsx')); w51=_xl51.load_workbook(sal('especies51.xlsx')); h51=w51['especies']
    # El libro de origen vive en originales/, fuera de git: en un equipo sin esa carpeta (GitHub) no se compara
    ruta_o51=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'originales','16._Registro_plantaciones_catalogos_15_12_2026.xlsx')
    if os.path.exists(ruta_o51):
        o51=_xl51.load_workbook(ruta_o51)
        val51=lambda h: [[('' if c is None else c) for c in r] for r in h.iter_rows(values_only=True)]
        lim51=lambda t: [[(' '.join(c.split()) if isinstance(c,str) else c) for c in r] for r in t]
        ok(ex51 and d51.value.suggested_filename.startswith('CGO_ESPECIES_REFORESTACION_URBANA_') and w51.sheetnames==o51.sheetnames==['especies','diccionario_datos','catalogos'],
           'Catálogos › Especies descarga el catálogo con el nombre y las tres hojas del libro de origen; en otros catálogos no aparece el botón: %s' % w51.sheetnames)
        ok(val51(h51)==lim51(val51(o51['especies'])) and [h51.column_dimensions[l].width for l in 'ABCDEFGHIJKLM']==[o51['especies'].column_dimensions[l].width for l in 'ABCDEFGHIJKLM'],
           'la hoja «especies» sale igual que la del original: mismas trece columnas, mismos nombres de campo, las 83 especies con género, especie, paleta vegetal, fruto comestible y nota de discrepancia, y los mismos anchos')
        ok(val51(w51['diccionario_datos'])==val51(o51['diccionario_datos']) and [r[:4] for r in val51(w51['catalogos']) if any(r)]==[r[:4] for r in val51(o51['catalogos']) if any(r)],
           'las hojas «diccionario_datos» y «catalogos» van como en el original, con la cuenta de especies por valor al día')
    else:
        ok(ex51 and d51.value.suggested_filename.startswith('CGO_ESPECIES_REFORESTACION_URBANA_') and w51.sheetnames==['especies','diccionario_datos','catalogos'] and h51.max_row==84,
           'Catálogos › Especies descarga el catálogo con su nombre, sus tres hojas y las 83 especies: %s' % w51.sheetnames)
        ok(True, 'sin originales/ en este equipo: la hoja «especies» no se compara con el libro de origen')
        ok(True, 'sin originales/ en este equipo: «diccionario_datos» y «catalogos» no se comparan con el libro de origen')
    # Plantilla
    pg51.evaluate("SRP.app.mostrarVista('configuracion')"); pg51.wait_for_timeout(400); pg51.click('.cfg-tarjeta[data-ir=carga]'); pg51.wait_for_timeout(500)
    with pg51.expect_download() as d51: pg51.click('#btn-carga-plantilla')
    d51.value.save_as(sal('plantilla51.xlsx')); w51=_xl51.load_workbook(sal('plantilla51.xlsx'))
    ok(w51.sheetnames==['Árboles','Instrucciones','Especies','Programas','Instituciones'] and [c.value for c in w51['Árboles'][1]]==['Latitud','Longitud','Nombre científico','Fecha de plantación','Programa','Tipo de institución','Institución']
       and w51['Árboles'].max_row==1 and w51['Especies'].max_row==84 and w51['Programas'].max_row==7 and w51['Instituciones'].max_row==8,
       'la plantilla trae la hoja para llenar, las instrucciones y las listas válidas de especies, programas e instituciones: %s' % w51.sheetnames)
    va51=w51['Árboles'].data_validations.dataValidation
    ins51=' '.join(str(c.value) for f in w51['Instrucciones'].iter_rows() for c in f if c.value)
    ok(len(va51)==4 and sorted(str(v.sqref) for v in va51)==['C2:C6001','E2:E6001','F2:F6001','G2:G6001'] and all(v.errorStyle=='warning' for v in va51)
       and any("'Especies'!$A$2:$A$84" in v.formula1 for v in va51) and w51['Árboles'].auto_filter.ref=='A1:G1'
       and '6,000 renglones: es la carga histórica, de una sola vez' in ins51 and 'carga histórica' in ins51 and 'se eligen de una lista' in ins51,
       'en «Árboles», nombre científico, programa, tipo e institución se eligen de una lista (avisa sin impedir), la hoja trae filtro y las instrucciones dicen el límite y a nombre de quién quedan: %s' % [str(v.sqref) for v in va51])
    # Revisión de un Excel con renglones buenos y malos
    pg51.set_input_files('#carga-archivo', CAR51); pg51.wait_for_timeout(1500)
    r51=pg51.inner_text('#carga-resumen')
    pr51=pg51.eval_on_selector_all('.carga-problemas .cmb-item','l=>l.map(li=>[li.dataset.tipo, li.innerText.replace(/\\n/g," | ")])')
    ok('4 árboles listos para cargar, 1 con aviso' in r51 and '6 renglones con error' in r51 and '2 jornadas cerradas de 2 instituciones' in r51 and 'del 01-NOV-2024 al 10-MAR-2025' in r51,
       'la revisión dice cuántos árboles están listos, cuántos renglones tienen error y qué jornadas se formarán: %s' % r51.replace('\n',' | '))
    ok([x[0] for x in pr51]==['aviso','error','error','error','error','error','error'] and 'no está marcado hoy para Gobierno de la CDMX' in pr51[0][1] and 'Arbolus inventadus' in pr51[1][1]
       and 'fuera de la Ciudad' in pr51[2][1] and 'posterior a hoy' in pr51[3][1] and 'Programa X' in pr51[4][1] and 'Otra Empresa SA' in pr51[5][1] and 'Repite el renglón 2' in pr51[6][1],
       'cada problema dice su renglón, su columna y qué corregir; la especie que no está en el catálogo, el punto fuera, la fecha futura, lo que no existe y el renglón repetido no entran; el programa no marcado entra con aviso: %s' % [x[1][:40] for x in pr51])
    ok(pg51.evaluate("SRP.carga.revision.listos.length")==4 and pg51.evaluate("(async () => (await SRP.almacen.todos('jornadas')).filter(j => j.carga_id).length)()")==0,'revisar no guarda nada')
    with pg51.expect_download() as d51: pg51.click('#btn-carga-errores')
    d51.value.save_as(sal('problemas51.xlsx')); w51=_xl51.load_workbook(sal('problemas51.xlsx')).active
    ok(d51.value.suggested_filename=='Problemas_carga_prueba.xlsx' and w51.max_row==8 and [c.value for c in w51[1]][:5]==['Renglón','Tipo','Columna','Problema','Latitud'] and w51.cell(3,7).value=='Arbolus inventadus',
       'los renglones con problemas se descargan en Excel, con sus datos y el problema, para corregirlos')
    # Carga
    pg51.click('#btn-carga-cargar'); pg51.wait_for_timeout(400)
    cf51=pg51.inner_text('#dlg-confirmar')
    pg51.click('#btn-confirmar-si'); pg51.wait_for_timeout(1500)
    c51=pg51.evaluate("""async () => { const j = (await SRP.almacen.todos('jornadas')).filter(x => x.carga_id); const ids = new Set(j.map(x => x.id));
      const a = (await SRP.almacen.todos('plantaciones')).filter(x => ids.has(x.jornada_id)); const b = (await SRP.almacen.todos('bitacora')).filter(x => x.entidad === 'carga');
      return { lotes: [...new Set(j.map(x => x.carga_id))].length, j: j.map(x => [x.nombre, x.fecha, x.organizacion_id, x.programa_id, x.estatus, x.cabo_id, x.arboles_previstos]).sort(),
        a: a.length, folios: a.every(x => SRP.folio.valido(x.folio)), origen: [...new Set(a.map(x => x.punto_origen))], cabo: [...new Set(a.map(x => x.cabo_id))],
        bit: b.map(x => [x.entidad_id === j[0].carga_id, x.detalle]) }; }""")
    ok('Se formarán 2 jornadas cerradas' in cf51 and c51['lotes']==1 and c51['j']==[['Carga histórica · Iztapalapa','2025-03-10','o-alc-09007','p-refor','cerrada','u-admin-1',3],['Carga histórica · Tlalpan','2024-11-01','o-paot','p-palmeras','cerrada','u-admin-1',1]]
       and c51['a']==4 and c51['folios'] and c51['origen']==['manual'] and c51['cabo']==['u-admin-1'] and c51['bit']==[[True,'Archivo «carga_prueba.xlsx»: 4 árboles en 2 jornadas de 2 instituciones']],
       'al confirmar se cargan los 4 árboles en 2 jornadas cerradas de carga histórica, una por institución, fecha, programa y alcaldía, a nombre de quien carga, con folio y un renglón del lote en la bitácora: %s' % c51['j'])
    ok('Última carga: 4 árboles en 2 jornadas' in pg51.inner_text('#carga-hecha') and pg51.is_hidden('#carga-revision'),'al terminar se dice qué se cargó y la pantalla queda lista para otro archivo')
    # Los árboles son de la institución de su jornada (D360): los alcanza su coordinación, no la de la Secretaría,
    # aunque los subió la Administración; también al abrir otra vez, leído de las jornadas guardadas
    vis51=pg51.evaluate("""async () => { const j = (await SRP.almacen.todos('jornadas')).filter(x => x.carga_id); const ids = new Set(j.map(x => x.id));
      const a = (await SRP.almacen.todos('plantaciones')).filter(x => ids.has(x.jornada_id)), por = SRP.ref.usuarioPorId;
      const coords = Object.values(por).filter(u => u.perfil === 'COORDINADOR');
      const de = o => coords.find(u => u.organizacion_id === o), alc = de('o-alc-09007'), sed = de(SRP.CONFIG.ORGANIZACION_SEDEMA);
      const ve = u => u ? a.filter(x => SRP.permisos.alcanza(u, x, por)).length : null;
      const antes = [ve(alc), ve(sed)];
      SRP.ref.cargas = {}; await SRP.ref.recargar();
      return { antes, despues: [ve(alc), ve(sed)], quien: [alc && alc.id, sed && sed.id] }; }""")
    ok(vis51['antes']==[3,0] and vis51['despues']==[3,0],
       'los árboles de la carga los alcanza la coordinación de la institución de su jornada y no la de la Secretaría, aunque los subió la Administración; también al abrir otra vez: %s' % vis51)
    at51=pg51.evaluate("""async () => { const d = await SRP.indicadores.cargar(); const m = SRP.indicadores.calcular(d, SRP.indicadores.periodo('todo'), {}); const j = (await SRP.almacen.todos('jornadas')).filter(x => x.carga_id).map(x => x.id);
      return m.atender.filter(x => x.ids.some(id => j.includes(id))).map(x => x.tipo); }""")
    # En lo que se lee, quien registró es «Carga de históricos» y no quien subió el archivo; en los datos sigue su cuenta (D367)
    hi51=pg51.evaluate("""async () => { const d = await SRP.indicadores.cargar(), todo = SRP.indicadores.periodo('todo'), m = SRP.indicadores.calcular(d, todo, {}), H = SRP.ref.HISTORICOS;
      const j = (await SRP.almacen.todos('jornadas')).filter(x => x.carga_id), yo = SRP.sesion.usuario.id, solo = SRP.indicadores.calcular(d, todo, { cabo: H }), mias = SRP.indicadores.calcular(d, todo, { cabo: yo });
      const a = (await SRP.almacen.todos('plantaciones')).filter(x => j.some(y => y.id === x.jornada_id)), csv = SRP.informes.texto(solo);
      SRP.app.mostrarVista('registros'); await new Promise(r => setTimeout(r, 700)); const op = [...document.querySelectorAll('#filtro-cabo option')].map(o => o.textContent);
      const f = document.getElementById('filtro-cabo'); f.value = H; f.dispatchEvent(new Event('change', { bubbles: true })); await new Promise(r => setTimeout(r, 400)); const total = document.getElementById('registros-total').textContent, ficha = document.querySelector('#vista-registros .ficha-filtro').textContent.trim();
      await SRP.registros.verDetalle(a[0]); const det = document.getElementById('dlg-detalle-cuerpo').innerText.split('Historial')[0]; document.getElementById('dlg-detalle').close(); f.value = ''; f.dispatchEvent(new Event('change', { bubbles: true }));
      SRP.app.mostrarVista('jornadas'); await new Promise(r => setTimeout(r, 700)); const lista = document.getElementById('lista-jornadas').innerText;
      SRP.app.mostrarVista('usuarios'); await new Promise(r => setTimeout(r, 500)); const reg = SRP.usuarios.uso[yo] || 0;
      const rep = SRP.reportes.modelo(a.filter(x => x.jornada_id === j[0].id), j[0], j[0].fecha, { n: 1, total: 1 }); await SRP.app.mostrarVista('carga');
      return { fila: m.porCabo.filter(x => x.cabo_id === H).map(x => [x.nombre, x.arboles]), solo: solo.cifras.arboles, mias: mias.cifras.arboles, n: a.length, datos: j.every(x => x.cabo_id === yo) && a.every(x => x.cabo_id === yo),
        op: op.includes('Carga de históricos'), total, ficha, det: det.includes('Registró') && det.includes('Carga de históricos'), lista: lista.includes('Carga de históricos'), yo: Object.entries({ csv, det, lista, rep: rep.cabo }).filter(([, t]) => t.includes(SRP.util.nombreCompleto(SRP.sesion.usuario))).map(([k, t]) => [k, t.slice(Math.max(0, t.indexOf(SRP.util.nombreCompleto(SRP.sesion.usuario)) - 80)).slice(0, 160)]),
        csv: csv.split('Carga de históricos').length - 1, reg, rep: [rep.rotuloCabo, rep.cabo], arch: SRP.reportes.nombreArchivo(j[0], j[0].fecha, null) }; }""")
    ok(hi51['fila']==[['Carga de históricos',hi51['n']]] and hi51['solo']==hi51['n']==hi51['csv'] and hi51['mias']==0 and hi51['datos'] and hi51['op'] and str(hi51['n']) in hi51['total'] and 'Registró: Carga de históricos' in hi51['ficha'] and hi51['det'] and hi51['lista']
       and hi51["yo"]==[] and hi51['reg']==0 and hi51['rep']==['Registró:','Carga de históricos'] and hi51['arch'].startswith('Reporte_Carga_de_historicos_'),
       'lo cargado dice «Carga de históricos» en lugar de quien subió el archivo: Supervisión, el filtro, el detalle, Jornadas, Usuarios, el reporte y Excel; los datos no cambian, y el historial del árbol sigue diciendo quién lo subió: %s' % hi51)
    ok(at51==[],'las jornadas de carga histórica no aparecen en «Qué atender» como sin reporte ni con puntos por revisar: %s' % at51)
    pg51.evaluate("SRP.app.mostrarVista('cambios')"); pg51.wait_for_timeout(600)
    ok(pg51.inner_text('#cmb-lista .cmb-item >> nth=0').split('\n')[1]=='Carga masiva','el Registro de cambios muestra la carga masiva')
    # CSV con punto y coma, y un archivo sin las columnas
    open(sal('carga51.csv'),'w',encoding='utf-8-sig').write('Latitud;Longitud;Nombre científico;Fecha de plantación;Programa;Tipo de institución;Institución\n19.3,-99.2;Fraxinus uhdei;2025-05-05;Reforestación Urbana;Organización civil;Reforestamos México, A.C.\n'.replace('19.3,-99.2','19.3;-99.2'))
    pg51.evaluate("SRP.app.mostrarVista('carga')"); pg51.wait_for_timeout(400)
    pg51.set_input_files('#carga-archivo',sal('carga51.csv')); pg51.wait_for_timeout(1000)
    csv51=pg51.inner_text('#carga-resumen')
    open(sal('mala51.csv'),'w').write('lat,lon,especie\n19.3,-99.2,Fraxinus uhdei\n')
    pg51.set_input_files('#carga-archivo',sal('mala51.csv')); pg51.wait_for_timeout(800)
    ok('1 árbol listo para cargar' in csv51 and pg51.is_visible('#carga-error-archivo') and 'faltan columnas: Fecha de plantación, Programa, Tipo de institución, Institución' in pg51.inner_text('#carga-error-archivo') and pg51.is_hidden('#carga-revision'),
       'también se acepta CSV separado por punto y coma; un archivo sin las columnas se rechaza diciendo cuáles faltan')
    ok(pg51.evaluate("document.documentElement.scrollWidth")<=390,'la carga masiva no se sale de lado en el teléfono')
    ok(not err51,'sin errores en consola: %s' % err51[:2])
    ctx51.close()


    # ---------- «LEJOS DEL RESTO» FRENTE AL MÁS CERCANO Y APROBAR TODOS LOS PUNTOS ----------
    ctx52=b.new_context(viewport={'width':390,'height':844}, geolocation={'latitude':19.357,'longitude':-99.06}, permissions=['geolocation'], timezone_id='America/Mexico_City'); pg52=ctx52.new_page(); err52=[]
    pg52.on('pageerror', lambda e: err52.append(str(e))); pg52.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err52.append(m.text))
    pg52.goto(BASE); pg52.wait_for_timeout(1300)
    # Dos grupos a 200 m (una banqueta y el parque de enfrente) y un árbol solo a 400 m
    l52=pg52.evaluate("""(() => { const m = 1 / 111320, a = (id, n, e, esp) => ({ id, lat: 19.36 + n * m, lng: -99.06 + e * m / Math.cos(19.36 * Math.PI / 180), especie_id: esp, punto_origen: 'mapa' });
      const regs = [a('a1', 0, 0, 'ESP-0001'), a('a2', 0, 8, 'ESP-0002'), a('a3', 0, 16, 'ESP-0003'),
        a('b1', 200, 0, 'ESP-0004'), a('b2', 200, 8, 'ESP-0005'), a('b3', 200, 16, 'ESP-0006'), a('b4', 200, 24, 'ESP-0007'), a('b5', 200, 32, 'ESP-0008'), a('solo', -400, 0, 'ESP-0009')];
      const av = SRP.jornadas.avisos({ registros: regs }); return Object.keys(av).map(k => [k, av[k].map(x => x.tipo + ': ' + x.texto)]); })()""")
    ok(l52==[['solo',['lejos: Lejos del resto · a 400 m del más cercano']]],
       'con dos grupos de árboles juntos, «Lejos del resto» no marca un grupo entero: sólo el árbol que no tiene a nadie a menos de 150 m, y dice a cuánto está del más cercano: %s' % l52)
    # Tres árboles de la misma especie en el mismo punto: tres posibles duplicados por revisar
    pg52.select_option('#sel-usuario-prueba','u-cabo-1'); pg52.click('#btn-entrar-prueba'); pg52.wait_for_timeout(700)
    iniciar_jornada(pg52,'Alineación de palos verdes')
    for _ in range(3): registrar(pg52,'aile','ESP-0002')
    pg52.evaluate("SRP.app.mostrarVista('jornadas')"); pg52.wait_for_timeout(700)
    pg52.locator('#lista-jornadas .jornada-boton', has_text='Alineación de palos verdes').first.click(); pg52.wait_for_timeout(1200)
    b52=[pg52.is_visible('#btn-jornada-todos-bien'), pg52.inner_text('#btn-jornada-todos-bien')]
    pg52.click('#btn-jornada-todos-bien'); pg52.wait_for_timeout(400)
    cf52=pg52.inner_text('#dlg-confirmar')
    pg52.click('#btn-confirmar-si'); pg52.wait_for_timeout(900)
    r52=pg52.evaluate("""async () => { const j = (await SRP.almacen.todos('jornadas')).find(x => x.nombre === 'Alineación de palos verdes');
      const b = (await SRP.almacen.todos('bitacora')).filter(x => x.entidad_id === j.id && x.accion === 'EDITADO').map(x => x.detalle);
      return { rev: j.puntos_revisados.length, bit: b.pop(), boton: document.getElementById('btn-jornada-todos-bien').hidden,
        marcas: [...document.querySelectorAll('#jornada-lista .punto-jornada')].filter(li => /Revisado/.test(li.textContent)).length }; }""")
    ok(b52==[True,'Marcar los 3 como revisados'] and '¿Marcar los 3 puntos con aviso como revisados?' in cf52 and '3 posibles duplicados' in cf52,
       'con dos o más puntos por revisar, la ficha ofrece aprobarlos todos; antes pregunta y dice cuántos de cada aviso: %s' % b52)
    ok(r52=={'rev':3,'bit':'3 puntos revisados de una vez: están bien (1, 2, 3)','boton':True,'marcas':3},'al confirmar quedan los tres revisados, lo dice la bitácora con sus números y el botón se va: %s' % r52)
    pg52.click('#aviso .aviso-accion'); pg52.wait_for_timeout(900)
    ok(pg52.evaluate("(async () => (await SRP.almacen.todos('jornadas')).find(x => x.nombre === 'Alineación de palos verdes').puntos_revisados.length)()")==0 and pg52.is_visible('#btn-jornada-todos-bien'),
       '«Deshacer» los vuelve a dejar por revisar')
    # Con un solo punto pendiente no se ofrece: basta su «Está bien»
    pg52.locator('#jornada-lista button[data-accion="bien"]').first.click(); pg52.wait_for_timeout(700)
    pg52.locator('#jornada-lista button[data-accion="bien"]').first.click(); pg52.wait_for_timeout(700)
    ok(pg52.is_hidden('#btn-jornada-todos-bien') and pg52.locator('#jornada-lista button[data-accion="bien"]').count()==1,'con un solo punto por revisar el botón de todos no aparece: basta su «Está bien»')
    ok(not err52,'sin errores en consola: %s' % err52[:2])
    ctx52.close()


    # ---------- BUSCAR JORNADAS POR NOMBRE ----------
    ctx53=b.new_context(viewport={'width':390,'height':844}, geolocation={'latitude':19.357,'longitude':-99.06}, permissions=['geolocation'], timezone_id='America/Mexico_City'); pg53=ctx53.new_page(); err53=[]
    pg53.on('pageerror', lambda e: err53.append(str(e))); pg53.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err53.append(m.text))
    pg53.goto(BASE); pg53.wait_for_timeout(1300)
    pg53.select_option('#sel-usuario-prueba','u-cabo-1'); pg53.click('#btn-entrar-prueba'); pg53.wait_for_timeout(700)
    for nom in ['Parque Hundido, sección norte','Camellón Insurgentes','Parque de los Venados']:
        iniciar_jornada(pg53, nom); registrar(pg53,'aile','ESP-0002')
    # Venados: tres árboles iguales en el mismo punto (por revisar); Camellón: cerrada con 1 de 10 (no cuadra); Parque Hundido: cerrada y completa
    registrar(pg53,'aile','ESP-0002'); registrar(pg53,'aile','ESP-0002')
    pg53.evaluate("""async () => { for (const j of await SRP.almacen.todos('jornadas')) {
        if (j.nombre === 'Camellón Insurgentes') await SRP.almacen.guardarConBitacora('jornadas', Object.assign({}, j, { estatus: 'cerrada', fecha_cierre: SRP.util.ahoraISO() }), null);
        if (j.nombre === 'Parque Hundido, sección norte') await SRP.almacen.guardarConBitacora('jornadas', Object.assign({}, j, { estatus: 'cerrada', fecha_cierre: SRP.util.ahoraISO(), arboles_previstos: 1 }), null); } }""")
    pg53.evaluate("SRP.app.mostrarVista('jornadas')"); pg53.wait_for_timeout(700)
    pg53.click('#jornada-atajos .chip[data-atajo=todas]'); pg53.wait_for_timeout(400)
    def busca53(t):
        # La lista se filtra mientras se escribe: se lee cuando dos lecturas seguidas coinciden
        pg53.fill('#jornada-buscar', t); pg53.wait_for_timeout(500)
        leer = lambda: sorted(x.split('\n')[0] for x in pg53.eval_on_selector_all('#lista-jornadas .jornada','l=>l.map(x=>x.innerText)'))
        antes = leer()
        for _ in range(15):
            pg53.wait_for_timeout(200); ahora = leer()
            if ahora == antes: break
            antes = ahora
        return antes
    b53={t: busca53(t) for t in ['parque','PARQUE NORTE','camellon','hundido sección','']}
    ok(b53['parque']==['Parque Hundido, sección norte','Parque de los Venados'] and b53['PARQUE NORTE']==['Parque Hundido, sección norte'] and b53['camellon']==['Camellón Insurgentes']
       and b53['hundido sección']==['Parque Hundido, sección norte'] and len(b53[''])==3,
       'Jornadas busca por nombre mientras se escribe, sin distinguir mayúsculas ni acentos y con las palabras en cualquier orden: %s' % b53)
    busca53('vivero')
    v53=pg53.inner_text('#jornadas-vacio')
    pg53.click('#jornadas-vacio button[data-vacio=todas]'); pg53.wait_for_timeout(500)
    ok('Ninguna jornada coincide con «vivero».' in v53 and pg53.input_value('#jornada-buscar')=='' and pg53.locator('#lista-jornadas .jornada').count()==3,
       'sin coincidencias lo dice con lo buscado y «Ver todas» limpia la búsqueda: %s' % v53.replace('\n',' | '))
    def revision53(v):
        pg53.select_option('#jornada-revision', v); pg53.wait_for_timeout(500)
        return sorted(x.split('\n')[0] for x in pg53.eval_on_selector_all('#lista-jornadas .jornada','l=>l.map(x=>x.innerText)'))
    r53={v: revision53(v) for v in ['revisar','cuadra','pendiente','lista']}
    ok(r53['revisar']==['Parque de los Venados'] and r53['cuadra']==['Camellón Insurgentes'] and 'Parque Hundido, sección norte' in r53['lista']
       and r53['pendiente']==sorted(set(r53['revisar']+r53['cuadra'])) and not set(r53['lista']) & set(r53['pendiente']) and len(r53['lista'])+len(r53['pendiente'])==3,
       '«Pendientes» deja las jornadas con puntos por revisar, las que no cuadran, cualquiera de las dos o las que no tienen pendientes; el reporte no cuenta: %s' % r53)
    pg53.fill('#jornada-buscar','camellón'); pg53.wait_for_timeout(500)
    vr53=pg53.inner_text('#jornadas-vacio')
    pg53.click('#jornadas-vacio button[data-vacio=todas]'); pg53.wait_for_timeout(500)
    ok('Ninguna jornada coincide con «camellón» con estos filtros.' in vr53 and pg53.input_value('#jornada-revision')=='' and pg53.locator('#lista-jornadas .jornada').count()==3,
       'búsqueda y revisión se combinan; «Ver todas» quita las dos: %s' % vr53.replace('\n',' | '))
    ok(pg53.evaluate("document.documentElement.scrollWidth")<=390,'el buscador no saca la pantalla de lado en el teléfono')
    ok(not err53,'sin errores en consola: %s' % err53[:2])
    ctx53.close()

    # ---------- LA CARGA MASIVA RECONOCE LO YA CARGADO Y SE PUEDE DESHACER ----------
    CAR54=sal('carga54.csv')
    ENC54='Latitud,Longitud,Nombre científico,Fecha de plantación,Programa,Tipo de institución,Institución\n'
    REN54=['19.3571,-99.0601,Fraxinus uhdei,2025-03-10,Reforestación Urbana,Alcaldía,Iztapalapa',
           '19.3573,-99.0603,Fraxinus uhdei,2025-03-10,Reforestación Urbana,Alcaldía,Iztapalapa',
           '19.3575,-99.0605,Fraxinus uhdei,2025-03-10,Reforestación Urbana,Alcaldía,Iztapalapa',
           '19.29,-99.17,Fraxinus uhdei,2024-11-01,Reforestación Urbana,Gobierno de la CDMX,PAOT']
    open(CAR54,'w',encoding='utf-8').write(ENC54+'\n'.join(REN54)+'\n')
    ctx54=b.new_context(viewport={'width':390,'height':844}, timezone_id='America/Mexico_City'); pg54=ctx54.new_page(); err54=[]
    pg54.on('pageerror', lambda e: err54.append(str(e))); pg54.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err54.append(m.text))
    pg54.goto(BASE); pg54.wait_for_timeout(1300)
    pg54.select_option('#sel-usuario-prueba','u-admin-1'); pg54.click('#btn-entrar-prueba'); pg54.wait_for_timeout(700)
    # Un árbol registrado en campo con el mismo punto, especie, fecha e institución que el primer renglón
    pg54.evaluate("""async () => { const e = SRP.ref.deTipo('especie').find(x => x.nombre_cientifico === 'Fraxinus uhdei');
      const j = { id: 'jr-campo54', nombre: 'Camellón de campo', organizacion_id: 'o-alc-09007', estatus: 'cerrada', fecha: '2025-03-10', cabo_id: 'u-cabo-alc', programa_id: 'p-refor', carga_id: null };
      const a = { id: 'ar-campo54', estatus: 'activo', lat: 19.3571, lng: -99.0601, especie_id: e.id, fecha_plantacion: '2025-03-10', jornada_id: j.id, cabo_id: 'u-cabo-alc', programa_id: 'p-refor' };
      const tx = SRP.almacen.db.transaction(['jornadas','plantaciones'], 'readwrite'); tx.objectStore('jornadas').put(j); tx.objectStore('plantaciones').put(a);
      await new Promise(r => tx.oncomplete = r); }""")
    pg54.evaluate("SRP.app.mostrarVista('carga')"); pg54.wait_for_timeout(500)
    ok(pg54.is_visible('#titulo-carga-lotes') and pg54.is_visible('#carga-lotes-vacio') and pg54.locator('#carga-lotes li').count()==0,'la carga masiva tiene el apartado «Cargas hechas», vacío al principio')
    pg54.set_input_files('#carga-archivo', CAR54); pg54.wait_for_timeout(1200)
    r54=pg54.inner_text('#carga-resumen'); p54=pg54.inner_text('#carga-problemas')
    ok('3 árboles listos' in r54 and '1 renglón con error, que no se carga; de ellos, 1 ya estaba en el sistema' in r54 and 'ya se había cargado' not in r54
       and 'Ya está en el sistema: un árbol registrado en campo tiene el mismo punto, especie, fecha e institución' in p54,
       'un renglón igual a un árbol registrado en campo (punto, especie, fecha e institución) no entra, y se dice por qué: %s' % r54.replace('\n',' | '))
    pg54.click('#btn-carga-cargar'); pg54.wait_for_timeout(400); pg54.click('#btn-confirmar-si'); pg54.wait_for_timeout(1500)
    lote54=pg54.evaluate("(async () => (await SRP.almacen.todos('jornadas')).filter(j => j.carga_id).map(j => j.carga_id))()")
    ok(len(lote54)==2 and len(set(lote54))==1 and 'se deshace abajo, en «Cargas hechas»' in pg54.inner_text('#carga-hecha')
       and pg54.locator('#carga-lotes li').count()==1 and pg54.locator('#carga-lotes li button[data-lote]').count()==1 and 'Archivo «carga54.csv»: 3 árboles en 2 jornadas' in pg54.inner_text('#carga-lotes'),
       'cargado el archivo, «Cargas hechas» muestra el lote con su archivo y el botón «Deshacer carga»')
    # El mismo archivo otra vez: nada entra
    pg54.set_input_files('#carga-archivo', CAR54); pg54.wait_for_timeout(1200)
    r54=pg54.inner_text('#carga-resumen'); p54=pg54.inner_text('#carga-problemas')
    ok('0 árboles listos' in r54 and '4 renglones con error' in r54 and 'de ellos, 4 ya estaban en el sistema: este archivo ya se había cargado' in r54
       and p54.count('se cargó antes un árbol con el mismo punto')==3 and pg54.is_hidden('#btn-carga-cargar'),
       'subir otra vez el mismo archivo no carga nada: cada renglón dice que ya está en el sistema y el resumen, que el archivo ya se había cargado: %s' % r54.replace('\n',' | '))
    # El archivo con un renglón nuevo: sólo entra el nuevo
    open(CAR54,'w',encoding='utf-8').write(ENC54+'\n'.join(REN54+['19.2900,-99.1710,Fraxinus uhdei,2024-11-01,Reforestación Urbana,Gobierno de la CDMX,PAOT'])+'\n')
    pg54.set_input_files('#carga-archivo', CAR54); pg54.wait_for_timeout(1200)
    r54=pg54.inner_text('#carga-resumen')
    ok('1 árbol listo' in r54 and 'de ellos, 4 ya estaban en el sistema' in r54 and 'ya se había cargado' not in r54,
       'el mismo archivo, corregido y elegido otra vez con su mismo nombre, se vuelve a revisar; si trae renglones nuevos, sólo entran ésos: %s' % r54.replace('\n',' | '))
    # Deshacer: avisa de lo editado después y, al confirmar, quita el lote completo sin tocar lo de campo
    pg54.evaluate("""async () => { const ids = new Set((await SRP.almacen.todos('jornadas')).filter(j => j.carga_id).map(j => j.id));
      const a = (await SRP.almacen.todos('plantaciones')).find(x => ids.has(x.jornada_id)); a.fecha_ultima_edicion = SRP.util.ahoraISO(); a.editado_por_id = 'u-admin-1';
      const tx = SRP.almacen.db.transaction(['plantaciones'], 'readwrite'); tx.objectStore('plantaciones').put(a); await new Promise(r => tx.oncomplete = r); }""")
    pg54.click('#carga-lotes button[data-lote]'); pg54.wait_for_timeout(500)
    cf54=pg54.inner_text('#dlg-confirmar')
    ok('¿Quitar 3 árboles y 2 jornadas del archivo «carga54.csv»?' in cf54 and '1 árbol o jornada se editó después de cargarlos; también se quitan' in cf54 and 'conserva la carga' in cf54,
       'deshacer pide confirmar, dice cuántos árboles y jornadas quita, de qué archivo, y avisa lo editado después: %s' % cf54.replace('\n',' | ')[:200])
    pg54.click('#btn-confirmar-no'); pg54.wait_for_timeout(400)
    ok(pg54.evaluate("(async () => (await SRP.almacen.todos('jornadas')).filter(j => j.carga_id).length)()")==2,'si no se confirma, no se quita nada')
    pg54.click('#carga-lotes button[data-lote]'); pg54.wait_for_timeout(500)
    ok(pg54.is_disabled('#btn-confirmar-si') and pg54.inner_text('#confirmar-palabra-etiqueta')=='Para confirmar, escriba DESHACER','deshacer una carga pide escribir DESHACER: el botón espera')
    confirmar_escribiendo(pg54, 'DESHACER'); pg54.wait_for_timeout(1200)
    d54=pg54.evaluate("""async () => { const j = await SRP.almacen.todos('jornadas'), a = await SRP.almacen.todos('plantaciones'), b = await SRP.almacen.todos('bitacora');
      return { lote: j.filter(x => x.carga_id).length, j: j.map(x => x.id), a: a.map(x => x.id),
        bit: b.filter(x => x.entidad === 'carga').map(x => [x.accion, x.detalle]).sort() }; }""")
    ok(d54['lote']==0 and d54['j']==['jr-campo54'] and d54['a']==['ar-campo54']
       and d54['bit']==[['CREADO','Archivo «carga54.csv»: 3 árboles en 2 jornadas de 2 instituciones'],['ELIMINADO','Carga deshecha del archivo «carga54.csv»: 3 árboles y 2 jornadas quitados']],
       'al confirmar se quitan las 2 jornadas y los 3 árboles del lote, lo de campo se queda y la bitácora guarda la carga y que se deshizo: %s' % d54['bit'])
    ok(pg54.locator('#carga-lotes li[data-estado=deshecha]').count()==1 and pg54.locator('#carga-lotes button[data-lote]').count()==0 and 'Deshecha el' in pg54.inner_text('#carga-lotes')
       and 'Carga deshecha del archivo' in pg54.inner_text('#carga-hecha'),
       'el lote queda tachado como «Deshecha el…» y sin botón')
    pg54.evaluate("SRP.app.mostrarVista('carga')"); pg54.wait_for_timeout(500)
    pg54.set_input_files('#carga-archivo', CAR54); pg54.wait_for_timeout(1200)
    ok('4 árboles listos' in pg54.inner_text('#carga-resumen'),'deshecha la carga, el archivo se puede volver a cargar: '+pg54.inner_text('#carga-resumen').replace('\n',' | '))
    pg54.evaluate("SRP.app.mostrarVista('cambios')"); pg54.wait_for_timeout(600)
    pg54.evaluate("SRP.app.mostrarVista('configuracion')"); pg54.wait_for_timeout(600)
    res54=pg54.inner_text('.cfg-tarjeta[data-ir=carga] [data-resumen]')
    pg54.evaluate("SRP.app.mostrarVista('cambios')"); pg54.wait_for_timeout(600)
    ok(pg54.inner_text('#cmb-lista .cmb-item >> nth=0').split('\n')[1]=='Carga masiva deshecha' and res54=='1 carga hecha',
       'el Registro de cambios dice «Carga masiva deshecha» y la tarjeta cuenta sólo las cargas: %s' % res54)
    ok(pg54.evaluate("document.documentElement.scrollWidth")<=390,'«Cargas hechas» no se sale de lado en el teléfono')
    ok(not err54,'sin errores en consola: %s' % err54[:2])
    ctx54.close()

    # ---------- FILTROS POR ESPECIE, PROGRAMA, ALCALDÍA E INSTITUCIÓN ----------
    ctx55=b.new_context(viewport={'width':390,'height':844}, timezone_id='America/Mexico_City'); pg55=ctx55.new_page(); err55=[]
    pg55.on('pageerror', lambda e: err55.append(str(e))); pg55.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err55.append(m.text))
    pg55.goto(BASE); pg55.wait_for_timeout(1300)
    pg55.select_option('#sel-usuario-prueba','u-admin-1'); pg55.click('#btn-entrar-prueba'); pg55.wait_for_timeout(700)
    pg55.evaluate("async () => { await SRP.demo.cargar(); }"); pg55.wait_for_timeout(500)
    # Registros
    pg55.evaluate("SRP.app.mostrarVista('registros')"); pg55.wait_for_timeout(1500)
    pg55.evaluate("document.getElementById('filtro-mas-filtros').open = true"); pg55.wait_for_timeout(150)
    vis55=pg55.evaluate("['filtro-especie','filtro-programa','filtro-alcaldia','filtro-org'].map(id => !document.getElementById(id).closest('[hidden]'))")
    ok(vis55==[True]*4 and pg55.inner_text('#filtro-mas-filtros summary')=='Más filtros',
       'en Registros la Administración global filtra por especie, programa, alcaldía e institución, y el resumen dice sólo «Más filtros» (D359): %s' % pg55.inner_text('#filtro-mas-filtros summary'))
    esp55=pg55.evaluate("document.querySelector('#filtro-especie option:nth-child(2)').value")
    pg55.select_option('#filtro-especie', esp55); pg55.wait_for_timeout(500)
    r55=pg55.evaluate("(e) => ({ n: SRP.registros.filtrados.length, todos: SRP.registros.filtrados.every(r => (r.especie_id || '__otra') === e), total: SRP.registros.visibles.length })", esp55)
    fich55=pg55.inner_text('#filtros-activos')
    ok(r55['n']>0 and r55['todos'] and r55['n']<r55['total'] and 'Especie: ' in fich55,'elegir una especie deja sólo sus árboles y aparece su ficha: %s de %s' % (r55['n'], r55['total']))
    pg55.select_option('#filtro-especie',''); pg55.wait_for_timeout(300)
    pg55.select_option('#filtro-programa', pg55.evaluate("document.querySelector('#filtro-programa option:nth-child(2)').value")); pg55.wait_for_timeout(400)
    pg55.select_option('#filtro-alcaldia', pg55.evaluate("document.querySelector('#filtro-alcaldia option:nth-child(2)').value")); pg55.wait_for_timeout(400)
    r55=pg55.evaluate("() => { const f = SRP.registros.filtro; return SRP.registros.filtrados.every(r => r.programa_id === f.programa && SRP.ref.alcaldia(r.alcaldia) === f.alcaldia) }")
    ok(r55 and pg55.locator('#filtros-activos .ficha-filtro').count()==2,'programa y alcaldía se combinan, cada uno con su ficha')
    pg55.click('#btn-reiniciar-filtros'); pg55.wait_for_timeout(500)
    pg55.evaluate("document.getElementById('filtro-mas-filtros').open = true"); pg55.wait_for_timeout(150)
    d55=pg55.evaluate("""() => ({ grupos: [...document.querySelectorAll('#filtro-org optgroup')].map(g => g.label), tipo: document.getElementById('filtro-tipo-org') === null, bien: [...document.querySelectorAll('#filtro-org optgroup')].every(g => [...g.children].every(o => SRP.ref.catalogoPorId[o.value].tipo_organizacion === g.label)) })""")
    pg55.select_option('#filtro-org','o-green-cover'); pg55.wait_for_timeout(500)
    g55=pg55.evaluate("[SRP.registros.filtrados.length, SRP.registros.filtrados.every(r => SRP.registros.orgDe(r) === 'o-green-cover')]")
    ok(d55['tipo'] and len(d55['grupos'])>=2 and d55['bien'] and g55[0]>0 and g55[1],'la institución es una sola lista agrupada por tipo, y elegir una deja sólo sus árboles: %s, %s árboles' % (d55['grupos'], g55[0]))
    pg55.evaluate("SRP.registros.plegarFiltros(false)"); pg55.wait_for_timeout(200)
    pg55.click('#filtros-activos button[data-quitar=institucion]'); pg55.wait_for_timeout(500)
    ok(pg55.input_value('#filtro-org')=='' and pg55.evaluate("SRP.registros.filtrados.length==SRP.registros.visibles.length"),'la ficha de la institución la quita')
    # Paginador con muchas páginas en el teléfono: 1 2 3 … última, y la última lleva al final
    n55=pg55.eval_on_selector_all('#registros-paginas .paginador-botones > *','l=>l.map(x=>x.textContent.trim())')
    ult55=str(-(-pg55.evaluate("SRP.registros.visibles.length") // 10))
    pg55.click('#registros-paginas button[data-pagina="%s"]' % ult55); pg55.wait_for_timeout(600)
    m55=pg55.eval_on_selector_all('#registros-paginas .paginador-botones > *','l=>l.map(x=>x.textContent.trim())')
    ok(n55==['Atrás','1','2','3','…',ult55,'Siguiente'] and m55==['Atrás','1','…',str(int(ult55)-2),str(int(ult55)-1),ult55,'Siguiente'] and pg55.inner_text('#registros-paginas button[aria-current=page]')==ult55
       and pg55.evaluate("document.querySelector('#registros-paginas').scrollWidth <= document.querySelector('#registros-paginas').clientWidth"),
       'con muchas páginas, el teléfono ofrece Atrás, 1 2 3 … la última y Siguiente; la última lleva al final sin salirse de lado: %s → %s' % (n55, m55))
    # Jornadas
    pg55.evaluate("SRP.app.mostrarVista('jornadas')"); pg55.wait_for_timeout(2500)
    pg55.evaluate("document.getElementById('jornada-mas-filtros').open = true"); pg55.wait_for_timeout(150)
    alc55=pg55.evaluate("document.querySelector('#jornada-alcaldia option:nth-child(2)').value")
    pg55.select_option('#jornada-alcaldia', alc55); pg55.wait_for_timeout(1500)
    j55=pg55.evaluate("(a) => ({ n: SRP.jornadas.lista.length, todos: SRP.jornadas.lista.every(j => SRP.jornadas.alcaldiasFiltro(j).includes(a)), total: SRP.jornadas._todas.length })", alc55)
    ok(j55['n']>0 and j55['todos'] and j55['n']<j55['total'] and pg55.inner_text('#jornada-mas-filtros summary')=='Más filtros (1)' and alc55 in pg55.evaluate("document.getElementById('jornada-fichas').textContent"),
       'en Jornadas se filtra por alcaldía; el acordeón dice «Más filtros (1)» y la ficha, cuál: %s de %s' % (j55['n'], j55['total']))
    pg55.select_option('#jornada-alcaldia',''); pg55.wait_for_timeout(1200)
    j55=pg55.evaluate("""() => ({ orgs: [...document.querySelectorAll('#jornada-org option')].slice(1).map(o => o.value), grupos: [...document.querySelectorAll('#jornada-org optgroup')].map(g => g.label), tipo: document.getElementById('jornada-tipo-org') === null })""")
    pg55.select_option('#jornada-org','o-paot'); pg55.wait_for_timeout(1500)
    jp55=pg55.evaluate("SRP.jornadas.lista.length>0 && SRP.jornadas.lista.every(j => SRP.jornadas.orgDe(j) === 'o-paot')")
    ok(j55['tipo'] and 'o-sedema' in j55['orgs'] and 'o-paot' in j55['orgs'] and 'Gobierno de la CDMX' in j55['grupos'] and jp55,'en Jornadas la institución es una sola lista agrupada por tipo: Gobierno de la CDMX reúne SEDEMA y PAOT, y PAOT deja sólo sus jornadas')
    pg55.select_option('#jornada-org','o-green-cover') if pg55.locator('#jornada-org option[value=o-green-cover]').count() else None
    pg55.evaluate("Object.assign(SRP.jornadas.filtro, { texto: 'zzzz-no-existe' }); SRP.jornadas.pintarLista()"); pg55.wait_for_timeout(1200)
    pg55.click('#jornadas-vacio button[data-vacio]'); pg55.wait_for_timeout(1500)
    ok(pg55.evaluate("['alcaldia','organizacion'].every(k => SRP.jornadas.filtro[k] === '')") and pg55.input_value('#jornada-org')=='','«Ver todas» también quita alcaldía e institución')
    ok(pg55.evaluate("document.documentElement.scrollWidth")<=390,'los filtros nuevos no se salen de lado en el teléfono')
    # Catálogos › Instituciones: buscar y filtrar por tipo, agrupadas por tipo
    pg55.evaluate("SRP.app.mostrarVista('catalogos')"); pg55.wait_for_timeout(500)
    pg55.click('#cat-tipos .chip[data-tipo=organizacion]')
    esperar(pg55, "(() => { const f = [...document.querySelectorAll('#tabla-catalogo tbody tr[data-id]')]; return f.length > 0 && f.every(tr => (SRP.ref.catalogoPorId[tr.dataset.id] || {}).tipo === 'organizacion'); })()", 5000)
    orden55=pg55.evaluate("[...document.querySelectorAll('#tabla-catalogo tbody tr')].map(tr => SRP.ref.catalogoPorId[tr.dataset.id].tipo_organizacion)")
    idx55=[['Alcaldía','Gobierno de la CDMX','Empresa privada','Organización civil'].index(t) for t in orden55]
    ok(pg55.is_visible('#cat-buscar') and pg55.inner_text('#cat-buscar-etiqueta')=='Buscar institución' and pg55.is_visible('#cat-filtro-tipo') and idx55==sorted(idx55) and len(idx55)==pg55.evaluate("SRP.ref.deTipo('organizacion', false).length"),
       'Catálogos › Instituciones trae buscador y tipo, y la lista va agrupada por tipo de institución')
    esperar(pg55, "(() => { const b = document.getElementById('cat-buscar'); return !!b && !b.disabled && b.getClientRects().length > 0; })()", 8000)   # bajo carga, el catálogo tarda en pintarse
    pg55.fill('#cat-buscar','izta'); pg55.wait_for_timeout(300)
    b55=pg55.eval_on_selector_all('#tabla-catalogo tbody tr .c-titulo','l=>l.map(x=>x.innerText)')
    pg55.fill('#cat-buscar',''); pg55.select_option('#cat-filtro-tipo','Empresa privada'); pg55.wait_for_timeout(300)
    e55=pg55.evaluate("[...document.querySelectorAll('#tabla-catalogo tbody tr')].map(tr => SRP.ref.catalogoPorId[tr.dataset.id].tipo_organizacion)")
    ok(b55==['Iztacalco','Iztapalapa'] and e55 and set(e55)=={'Empresa privada'} and pg55.inner_text('#cat-cuenta').startswith(str(len(e55))+' de '+str(len(idx55))),
       'se busca por nombre sin acentos y se filtra por tipo: %s · %s' % (b55, pg55.inner_text('#cat-cuenta')))
    pg55.click('#cat-tipos .chip[data-tipo=especie]'); pg55.wait_for_timeout(400)
    # El catálogo de especies tarda en pintarse: se espera a verlo, no un tiempo fijo
    esperar(pg55, "document.getElementById('cat-buscar-etiqueta').textContent === 'Buscar especie'", 8000)
    ok(pg55.inner_text('#cat-buscar-etiqueta')=='Buscar especie' and pg55.is_hidden('#cat-filtro-tipo'),'en Especies el buscador vuelve a ser de especies y el tipo de institución no se ve')
    # Usuarios en escritorio: buscador, institución y «Dar de alta» alineados por abajo
    pg55.set_viewport_size({'width':1280,'height':800}); pg55.evaluate("SRP.app.mostrarVista('usuarios')"); pg55.wait_for_timeout(600)
    al55=pg55.evaluate("['usr-buscar','usr-filtro-org','btn-usr-agregar'].map(id => Math.round(document.getElementById(id).getBoundingClientRect().bottom))")
    ok(len(set(al55))==1,'en Usuarios el buscador, la institución y «Dar de alta» quedan alineados: %s' % al55)
    ctx55.close()
    # Un cabo: especie, programa y alcaldía sí; institución no (sólo ve la suya)
    ctx55=b.new_context(viewport={'width':390,'height':844}, timezone_id='America/Mexico_City'); pg55=ctx55.new_page()
    pg55.goto(BASE); pg55.wait_for_timeout(1300)
    pg55.select_option('#sel-usuario-prueba','u-cabo-1'); pg55.click('#btn-entrar-prueba'); pg55.wait_for_timeout(700)
    pg55.evaluate("SRP.app.mostrarVista('registros')"); pg55.wait_for_timeout(800)
    c55=pg55.evaluate("['filtro-especie','filtro-programa','filtro-alcaldia','filtro-org'].map(id => !document.getElementById(id).closest('[hidden]'))")
    pg55.evaluate("SRP.app.mostrarVista('jornadas')"); pg55.wait_for_timeout(800)
    cj55=pg55.evaluate("['jornada-alcaldia','jornada-org'].map(id => !document.getElementById(id).closest('[hidden]'))")
    ok(c55==[True,True,True,False] and cj55==[True,False],'el cabo filtra por especie, programa y alcaldía; la institución es de la Administración global: %s %s' % (c55, cj55))
    ok(not err55,'sin errores en consola: %s' % err55[:2])
    ctx55.close()

    # ---------- LISTAS QUE DEPENDEN DE LAS DEMÁS, SUPERVISIÓN CON SU ALCANCE, «QUIÉN REGISTRÓ» ----------
    ctx56=b.new_context(viewport={'width':390,'height':844}, timezone_id='America/Mexico_City'); pg56=ctx56.new_page(); err56=[]
    pg56.on('pageerror', lambda e: err56.append(str(e))); pg56.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err56.append(m.text))
    pg56.goto(BASE); pg56.wait_for_timeout(1300)
    pg56.select_option('#sel-usuario-prueba','u-admin-1'); pg56.click('#btn-entrar-prueba'); pg56.wait_for_timeout(700)
    pg56.evaluate("async () => { await SRP.demo.cargar(); }"); pg56.wait_for_timeout(500)
    org56 = "o => (SRP.ref.usuarioPorId[o.value] || {}).organizacion_id"
    pg56.evaluate("SRP.app.mostrarVista('registros')"); pg56.wait_for_timeout(1500)
    pg56.evaluate("document.getElementById('filtro-mas-filtros').open = true")
    et56=pg56.evaluate("[...document.querySelectorAll('label')].filter(l => /cabo$/.test(l.htmlFor) && !/caja/.test(l.htmlFor)).map(l => l.textContent)")
    co56=pg56.evaluate("[...document.querySelectorAll('#filtro-cabo option')].slice(1).filter(o => SRP.ref.usuarioPorId[o.value].perfil === 'COORDINADOR').every(o => o.textContent.endsWith('(Coordinación)'))")
    ok(set(et56)=={'Quién registró'} and len(et56)==4 and co56,'«Cabo» pasa a «Quién registró» en las cuatro pantallas que lo filtran, y la coordinación lleva su perfil en la lista: %s' % et56)
    antes56=pg56.evaluate("[document.querySelectorAll('#filtro-cabo option').length, document.querySelectorAll('#filtro-alcaldia option').length]")
    pg56.select_option('#filtro-org','o-paot'); pg56.wait_for_timeout(600)
    r56=pg56.evaluate("() => ({ cabos: [...document.querySelectorAll('#filtro-cabo option')].slice(1).map(o => (SRP.ref.usuarioPorId[o.value] || {}).organizacion_id), alc: document.querySelectorAll('#filtro-alcaldia option').length - 1, alcReal: new Set(SRP.registros.filtrados.map(r => SRP.ref.alcaldia(r.alcaldia))).size })")
    ok(r56['cabos'] and set(r56['cabos'])=={'o-paot'} and r56['alc']==r56['alcReal'] and len(r56['cabos'])<antes56[0]-1,
       'con una institución elegida, «Quién registró» y Alcaldía ofrecen sólo lo de esa institución: %s personas, %s alcaldías' % (len(r56['cabos']), r56['alc']))
    # Lo elegido se queda en su lista aunque otro filtro lo deje sin resultados
    pg56.select_option('#filtro-org',''); pg56.wait_for_timeout(500)
    otra56=pg56.evaluate("() => { const de = new Set(SRP.registros.visibles.filter(r => SRP.registros.orgDe(r) === 'o-paot').map(r => SRP.ref.alcaldia(r.alcaldia))); return [...document.querySelectorAll('#filtro-alcaldia option')].map(o => o.value).find(v => v && !de.has(v)); }")
    pg56.select_option('#filtro-alcaldia', otra56); pg56.wait_for_timeout(500)
    sin56=pg56.locator('#filtro-org option[value=o-paot]').count()
    # Una combinación sin árboles (como la que deja otro periodo): los dos valores se quedan elegidos
    pg56.evaluate("SRP.registros.filtro.organizacion = 'o-paot'; SRP.registros.filtro.tipo = 'Gobierno de la CDMX'; SRP.registros.aplicar()"); pg56.wait_for_timeout(500)
    k56=[pg56.input_value('#filtro-alcaldia'), pg56.input_value('#filtro-org'), pg56.evaluate("SRP.registros.filtrados.length")]
    ok(sin56==0 and k56==[otra56,'o-paot',0] and pg56.is_visible('#registros-vacio'),
       'con la alcaldía %s elegida, PAOT ya no se ofrece; y si una combinación queda sin árboles, lo elegido no se quita solo y el aviso ofrece quitar filtros: %s' % (otra56, k56))
    pg56.click('#btn-reiniciar-filtros'); pg56.wait_for_timeout(500)
    # Supervisión de la Administración: tipo e institución dependientes, y quién registró según la institución
    pg56.evaluate("SRP.app.mostrarVista('supervision')"); pg56.wait_for_timeout(2500)
    abrir_sup(pg56)
    pg56.evaluate("document.getElementById('sup-filtros').open = true")
    pg56.click('#sup-tipos .chip[data-tipo=todo]'); pg56.wait_for_timeout(1500)
    s56=pg56.evaluate("() => ({ grupos: [...document.querySelectorAll('#sup-organizacion optgroup')].map(g => g.label), tipo: document.getElementById('sup-tipo') === null })")
    alc56=pg56.evaluate("document.querySelector('#sup-organizacion optgroup[label=Alcaldía] option').value")
    pg56.select_option('#sup-organizacion', alc56); pg56.wait_for_timeout(1500)
    c56=pg56.evaluate("() => ({ cabos: [...document.querySelectorAll('#sup-cabo option')].slice(1).map(o => (SRP.ref.usuarioPorId[o.value] || {}).organizacion_id), n: SRP.supervision.modelo.cifras.arboles })")
    ok(s56['tipo'] and 'Alcaldía' in s56['grupos'] and len(s56['grupos'])>=2 and all(o==alc56 for o in c56['cabos']) and c56['n']>0,
       'Supervisión filtra por institución en una sola lista agrupada por tipo, que acota personas y cifras: %s' % s56['grupos'])
    pg56.select_option('#sup-organizacion','o-paot'); pg56.wait_for_timeout(1500)
    ok(pg56.input_value('#sup-organizacion')=='o-paot','y se cambia de institución sin pasar antes por el tipo')
    pg56.evaluate("SRP.app.mostrarVista('cambios')"); pg56.wait_for_timeout(500)
    ok(pg56.evaluate("document.querySelector('#cmb-sobre option').textContent")=='Todo','en el Registro de cambios la primera opción de «Sobre» es «Todo»')
    # Coordinación de alcaldía: Supervisión ofrece sólo lo suyo
    pg56.evaluate("SRP.sesion.iniciar(SRP.ref.usuarioPorId['u-coord-alc'])"); pg56.reload(); pg56.wait_for_selector('html[data-listo]'); esperar_avisos(pg56)
    pg56.evaluate("SRP.app.mostrarVista('registros')")
    pg56.wait_for_function("() => document.querySelectorAll('#filtro-alcaldia option').length > 1 && document.querySelectorAll('#filtro-programa option').length > 1", timeout=20000)
    ra56=pg56.evaluate("[document.querySelectorAll('#filtro-alcaldia option').length, document.querySelectorAll('#filtro-programa option').length]")
    pg56.evaluate("SRP.app.mostrarVista('supervision')"); pg56.wait_for_timeout(2500)
    abrir_sup(pg56)
    sa56=pg56.evaluate("[document.querySelectorAll('#sup-alcaldia option').length, document.querySelectorAll('#sup-programa option').length, !!document.getElementById('caja-sup-tipo')]")
    ok(sa56[0]<=ra56[0] and sa56[1]<=ra56[1] and sa56[0]<17 and not sa56[2],'la coordinación de una alcaldía ve en Supervisión sólo sus alcaldías y programas (%s), no las 16 ni los 4, y sin tipo de institución' % sa56)
    pg56.evaluate("SRP.sesion.iniciar(SRP.ref.usuarioPorId['u-cabo-alc'])"); pg56.reload(); pg56.wait_for_timeout(1800)
    pg56.evaluate("SRP.app.mostrarVista('supervision')"); pg56.wait_for_timeout(2500)
    abrir_sup(pg56)
    ok(pg56.inner_text('#sup-filtros-texto')=='Más filtros' and pg56.evaluate("document.querySelectorAll('#sup-programa option').length")<=2,
       'el cabo ve en «Mi avance» sólo sus programas, y el resumen dice sólo «Más filtros» (D359): %s' % pg56.inner_text('#sup-filtros-texto'))
    ok(not err56,'sin errores en consola: %s' % err56[:2])
    ctx56.close()

    # ---------- SUSTITUIR UN ÁRBOL PERDIDO; DUPLICADOS A 4 M ----------
    ctx57=b.new_context(viewport={'width':390,'height':844}, geolocation={'latitude':19.357,'longitude':-99.06,'accuracy':5}, permissions=['geolocation'], timezone_id='America/Mexico_City', accept_downloads=True)
    pg57=ctx57.new_page(); err57=[]
    pg57.on('pageerror', lambda e: err57.append(str(e))); pg57.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err57.append(m.text))
    pg57.goto(BASE); pg57.wait_for_timeout(1300)
    pg57.select_option('#sel-usuario-prueba','u-cabo-1'); pg57.click('#btn-entrar-prueba'); pg57.wait_for_timeout(800)
    iniciar_jornada(pg57, 'Camellón Tlalpan, tramo sur')
    orig57=registrar(pg57,'ahuehu','ESP-0070')
    jor57=pg57.evaluate("SRP.activa.jornada.id")
    # La jornada se cierra: la sustitución llega después
    pg57.evaluate("async (id) => { const j = await SRP.almacen.uno('jornadas', id); await SRP.activa.cambiarEstatus(j, 'cerrada'); }", jor57); pg57.wait_for_timeout(500)
    pg57.evaluate("SRP.app.mostrarVista('registros')"); pg57.wait_for_timeout(800)
    accion(pg57, '#lista-registros li[data-id="%s"]' % orig57, 'sustituir'); pg57.wait_for_timeout(400)
    ok(pg57.is_visible('#dlg-sustituir') and pg57.eval_on_selector_all('#sustituir-motivos .chip','l=>l.map(c=>c.textContent)')==['Vandalismo','Impacto vehicular','Robo','Muerte','Otro'],
       '«Sustituir» abre la ventana con los cinco motivos: vandalismo, impacto vehicular, robo, muerte y otro')
    pg57.click('#btn-sustituir-seguir'); pg57.wait_for_timeout(200)
    e1=pg57.inner_text('#sustituir-error')
    pg57.click('#sustituir-motivos .chip[data-motivo=OTRO]'); pg57.wait_for_timeout(150)
    vis_otro=pg57.is_visible('#sustituir-otro')
    pg57.click('#btn-sustituir-seguir'); pg57.wait_for_timeout(200)
    e2=pg57.inner_text('#sustituir-error')
    ok(e1=='Elija por qué se sustituye.' and vis_otro and e2=='Escriba el motivo.','el motivo es obligatorio y «Otro» pide escribirlo')
    pg57.fill('#sustituir-otro','Lo atropelló una grúa'); pg57.click('#btn-sustituir-seguir'); pg57.wait_for_timeout(400)
    if pg57.is_visible('#dlg-confirmar'): pg57.click('#btn-confirmar-si'); pg57.wait_for_timeout(600)   # la jornada estaba cerrada: se pregunta antes de reabrirla
    if pg57.is_visible('#dlg-confirmar'): pg57.click('#btn-confirmar-si'); pg57.wait_for_timeout(800)
    reabre57=pg57.evaluate("async (id) => (await SRP.almacen.uno('jornadas', id)).estatus", jor57)=='abierta'
    f57=pg57.evaluate("[SRP.app.vista, document.getElementById('titulo-registrar').textContent, document.getElementById('edicion-aviso').textContent, SRP.formulario.estado.especieId, SRP.activa.jornada && SRP.activa.jornada.id]")
    ok(reabre57 and f57[0]=='registrar' and f57[1]=='Sustituir árbol' and 'Sustituto del Ahuehuete' in f57[2] and 'otro: lo atropelló una grúa' in f57[2] and f57[3] is None and f57[4]==jor57,
       'la jornada cerrada se reabre y el formulario queda listo para el sustituto, en esa jornada y sin la especie del perdido: %s' % f57[2])
    pg57.click('#especies-recientes .chip-misma'); pg57.wait_for_timeout(150)
    pg57.click('#btn-ubicacion'); pg57.wait_for_timeout(700)
    dup57=pg57.evaluate("async () => (await SRP.formulario.avisos(SRP.formulario.valores())).filter(a => a.tipo === 'duplicado').length")
    ok(dup57==0,'el árbol perdido no cuenta como «posible duplicado» del sustituto, aunque esté en el mismo punto')
    pg57.click('#form-plantacion button[type=submit]'); pg57.wait_for_timeout(800)
    if pg57.is_visible('#dlg-confirmar'): pg57.click('#btn-confirmar-si'); pg57.wait_for_timeout(800)
    if pg57.is_visible('#dlg-resumen'): pg57.click('#btn-resumen-guardar'); pg57.wait_for_timeout(800)
    s57=pg57.evaluate("""async (o) => { const t = await SRP.almacen.todos('plantaciones'); const org = t.find(x => x.id === o); const n = t.find(x => x.sustituye_id === o);
      const b = await SRP.almacen.todos('bitacora');
      return { vista: SRP.app.vista, org: [org.estatus, org.sustituido_por_id === (n && n.id)], n: n && [n.jornada_id, n.motivo_sustitucion, n.motivo_sustitucion_otro, n.estatus, n.cabo_id],
        bit: b.filter(x => x.entidad_id === o || (n && x.entidad_id === n.id)).map(x => x.accion + ':' + x.detalle).sort(), id: n && n.id }; }""", orig57)
    ok(s57['vista']=='registros' and s57['org']==['sustituido',True] and s57['n']==[jor57,'OTRO','Lo atropelló una grúa','activo','u-cabo-1']
       and any(x.startswith('SUSTITUIDO:Sustituido por Ahuehuete: Otro: Lo atropelló una grúa') for x in s57['bit']) and any(x.startswith('CREADO:Sustituye a Ahuehuete') for x in s57['bit']),
       'al guardar, el sustituto queda en la jornada del perdido con su motivo; el perdido pasa a «sustituido» y cada uno lleva su renglón de historial: %s' % s57['bit'])
    sus57=s57['id']
    lista57=pg57.evaluate("[...document.querySelectorAll('#lista-registros li[data-id]')].map(li => [li.dataset.id, li.querySelector('.marca-sustituto') ? li.querySelector('.marca-sustituto').textContent : ''])")
    ok([x for x in lista57 if x[0]==orig57]==[] and [sus57,'Sustituto · Otro: Lo atropelló una grúa'] in lista57,'en Registros el perdido ya no aparece y el nuevo lleva la marca «Sustituto» con su motivo')
    # Detalle y ficha de la jornada
    pg57.evaluate("async (id) => SRP.registros.verDetalle(await SRP.almacen.uno('plantaciones', id))", sus57); pg57.wait_for_timeout(600)
    det57=pg57.inner_text('#dlg-detalle-cuerpo')
    pg57.click('#btn-detalle-cerrar'); pg57.wait_for_timeout(200)
    ok('Sustituye a' in det57 and 'Motivo de la sustitución' in det57 and 'Lo atropelló una grúa' in det57,'el detalle dice a qué árbol sustituye y por qué')
    pg57.evaluate("async (id) => { SRP.app.mostrarVista('jornadas'); await SRP.jornadas.abrir(id); }", jor57); pg57.wait_for_timeout(1500)
    j57=pg57.evaluate("[document.querySelectorAll('#jornada-lista .punto-jornada').length, document.querySelector('#jornada-lista .punto-num').dataset.tono, document.querySelector('.pin-num span') ? document.querySelector('.pin-num span').dataset.tono : 'sin mapa', getComputedStyle(document.querySelector('#jornada-lista .punto-num')).backgroundColor, document.querySelector('.leyenda-jornada').textContent]")
    ok(j57[0]==1 and j57[1]=='sust' and j57[2] in ('sust','sin mapa') and j57[3]=='rgb(107, 63, 160)' and 'Sustituto' in j57[4],
       'en la ficha de la jornada queda sólo el sustituto, con su punto morado en la lista y en el mapa, y la leyenda lo explica: %s' % j57[:4])
    # Supervisión: cuenta como plantado y se dice aparte, por motivo; el CSV lo trae
    pg57.evaluate("async (id) => { const j = await SRP.almacen.uno('jornadas', id); await SRP.activa.cambiarEstatus(j, 'cerrada'); }", jor57); pg57.wait_for_timeout(500)
    pg57.evaluate("SRP.app.mostrarVista('supervision')"); pg57.wait_for_timeout(1500)
    abrir_sup(pg57)
    pg57.click('#sup-tipos .chip[data-tipo=todo]'); pg57.wait_for_timeout(1000)
    m57=pg57.evaluate("[SRP.supervision.modelo.cifras.arboles, SRP.supervision.modelo.calidad.sustitutos, JSON.stringify(SRP.supervision.modelo.calidad.sustitutosMotivo), document.getElementById('sup-cuerpo').innerText.includes('Sustitutos plantados'), SRP.informes.texto(SRP.supervision.modelo).split('\\r\\n')[0]]")
    ok(m57[0]==1 and m57[1]==1 and m57[2]=='[["Otro",1]]' and m57[3] and '"Sustituto","Motivo de la sustitución"' in m57[4],
       'Supervisión cuenta el sustituto como plantado (el perdido ya no) y lo dice aparte por motivo; la tabla para Excel trae sus dos columnas: %s' % m57[:3])
    # Eliminar el sustituto devuelve el perdido; deshacer lo vuelve a sustituir
    pg57.evaluate("async (id) => { SRP.app.mostrarVista('registros'); await SRP.registros.eliminar(await SRP.almacen.uno('plantaciones', id)); }", sus57); pg57.wait_for_timeout(800)
    e57=pg57.evaluate("async (o) => { const x = await SRP.almacen.uno('plantaciones', o); return [x.estatus, x.sustituido_por_id]; }", orig57)
    pg57.evaluate("async (id) => SRP.registros.restaurar(await SRP.almacen.uno('plantaciones', id))", sus57); pg57.wait_for_timeout(800)
    r57=pg57.evaluate("async (o) => { const x = await SRP.almacen.uno('plantaciones', o); return [x.estatus, x.sustituido_por_id]; }", orig57)
    ok(e57==['activo',None] and r57==['sustituido',sus57],'si se elimina el sustituto, el árbol perdido vuelve a contar; al deshacer, vuelve a quedar sustituido: %s → %s' % (e57, r57))
    # La Administración no captura: no sustituye
    pg57.evaluate("SRP.sesion.iniciar(SRP.ref.usuarioPorId['u-admin-1'])"); pg57.reload(); pg57.wait_for_timeout(1500)
    ok(not pg57.evaluate("async (id) => SRP.permisos.puede('registro.sustituir', await SRP.almacen.uno('plantaciones', id))", sus57),'la Administración global no sustituye: no captura árboles')
    ok(not err57,'sin errores en consola: %s' % err57[:2])
    ctx57.close()

    # ---------- CADA ÁRBOL CON SU FECHA; JORNADA DE VARIOS DÍAS; RELEVO DE CABO Y SU AVISO ----------
    D = lambda n: (datetime.date.today()-datetime.timedelta(days=n)).isoformat()
    TXT = lambda f: f[8:10]+'-'+MESES[int(f[5:7])-1]+'-'+f[0:4]
    ctx58=b.new_context(viewport={'width':390,'height':844}, geolocation={'latitude':19.357,'longitude':-99.06,'accuracy':5}, permissions=['geolocation'], timezone_id='America/Mexico_City')
    pg58=ctx58.new_page(); err58=[]
    pg58.on('pageerror', lambda e: err58.append(str(e))); pg58.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err58.append(m.text))
    pg58.goto(BASE); pg58.wait_for_timeout(1300)
    pg58.select_option('#sel-usuario-prueba','u-admin-1'); pg58.click('#btn-entrar-prueba'); pg58.wait_for_timeout(700)
    pg58.evaluate("async () => { await SRP.demo.cargar(); }"); pg58.wait_for_timeout(500)
    pg58.evaluate("SRP.sesion.iniciar(SRP.ref.usuarioPorId['u-cabo-1'])"); pg58.reload(); pg58.wait_for_selector('html[data-listo]'); esperar_avisos(pg58)
    pg58.evaluate("async () => { for (const j of await SRP.activa.abiertas()) await SRP.activa.cambiarEstatus(j, 'cerrada'); SRP.activa.jornada = null; }"); pg58.wait_for_timeout(300)
    def arbol58(busq='ahuehu', esp='ESP-0070'):
        pg58.click('#btn-ubicacion'); pg58.wait_for_timeout(700)
        pg58.fill('#campo-especie', busq); pg58.wait_for_timeout(200); pg58.dispatch_event('.combo-opcion[data-id="%s"]' % esp, 'mousedown'); pg58.wait_for_timeout(150)
        previo = pg58.evaluate("SRP.formulario.estado.ultimoGuardado")
        pg58.click('#form-plantacion button[type=submit]')
        return guardado58(previo)
    def guardado58(previo):
        """Espera a que el árbol quede guardado y el formulario listo para el siguiente, aceptando las
        ventanas que salgan en el camino. Con los datos de demostración el guardado no tarda siempre lo mismo."""
        for _ in range(80):
            pg58.wait_for_timeout(150)
            # Cada ventana se acepta una vez y se espera a que cierre
            if pg58.is_visible('#dlg-confirmar'): pg58.click('#btn-confirmar-si'); esperar(pg58, "!document.getElementById('dlg-confirmar').open", 4000); continue
            if pg58.is_visible('#dlg-resumen'): pg58.click('#btn-resumen-guardar'); esperar(pg58, "!document.getElementById('dlg-resumen').open", 6000); continue
            if pg58.evaluate("p => SRP.formulario.estado.ultimoGuardado !== p && !!document.getElementById('campo-fecha').value && !document.querySelector('dialog[open]') && !document.getElementById('btn-revisar').disabled", previo): break
        pg58.wait_for_timeout(200)
        return pg58.evaluate("SRP.formulario.estado.ultimoGuardado")
    fecha58 = lambda id: pg58.evaluate("async (id) => (await SRP.almacen.uno('plantaciones', id)).fecha_plantacion", id)
    # Una jornada de hoy no pide fecha: no hay de dónde elegir
    iniciar_jornada(pg58, 'Hoy B140')
    ok(pg58.is_hidden('#caja-fecha-arbol') and pg58.input_value('#campo-fecha')==HOY,'en una jornada de hoy la fecha de plantación no se pide: es hoy')
    pg58.evaluate("async () => { await SRP.activa.cambiarEstatus(SRP.activa.jornada, 'cerrada'); SRP.activa.jornada = null; }"); pg58.wait_for_timeout(300)
    # Se inicia hoy con fecha de hace tres días (captura atrasada): los árboles llevan esa fecha
    jv=iniciar_jornada(pg58, 'Varios días B140', D(3))
    v1=[pg58.is_visible('#caja-fecha-arbol'), pg58.input_value('#campo-fecha'), pg58.get_attribute('#campo-fecha','min'), pg58.get_attribute('#campo-fecha','max'), pg58.inner_text('#fecha-arbol-ayuda')]
    ok(v1[:4]==[True, D(3), D(3), HOY] and TXT(D(3)) in v1[4],'en una jornada que empezó otro día se ve «Fecha de plantación», de su inicio a hoy; el día que se inicia arranca con la fecha de la jornada: %s' % v1[:4])
    a1=arbol58()
    # Al día siguiente de iniciarla: los árboles nuevos arrancan con hoy
    pg58.evaluate("async (id) => { const j = await SRP.almacen.uno('jornadas', id); j.fecha_inicio = new Date(Date.now() - 2 * 864e5).toISOString(); await SRP.almacen.guardarConBitacora('jornadas', j, null); SRP.activa.jornada = j; SRP.activa.fechaElegida = null; SRP.activa.confirmadaOtroDia = null; await SRP.activa.preparar(); }", jv); pg58.wait_for_timeout(400)
    ok(pg58.input_value('#campo-fecha')==HOY,'los días siguientes, el árbol nuevo arranca con la fecha de hoy')
    pg58.click('#btn-ubicacion'); pg58.wait_for_timeout(700)
    pg58.fill('#campo-especie','aile'); pg58.wait_for_timeout(200); pg58.dispatch_event('.combo-opcion[data-id="ESP-0002"]','mousedown'); pg58.wait_for_timeout(150)
    pg58.click('#form-plantacion button[type=submit]'); pg58.wait_for_timeout(600)
    c58=[pg58.is_visible('#dlg-confirmar') and pg58.inner_text('#dlg-confirmar-titulo'), pg58.inner_text('#dlg-confirmar-puntos') if pg58.is_visible('#dlg-confirmar') else '']
    ok(c58[0]=='Jornada de otro día' and 'queda con fecha de plantación ' + HOY_TXT in c58[1] and '«Fecha de plantación»' in c58[1],'guardar en la jornada de otro día confirma y dice con qué fecha queda el árbol: %s' % c58[1].replace(chr(10),' | '))
    a2=guardado58(a1)
    # Elegir otro día: se conserva para el árbol siguiente de la jornada
    pg58.fill('#campo-fecha', D(1)); pg58.dispatch_event('#campo-fecha','change'); pg58.wait_for_timeout(150)
    a3=arbol58('aile','ESP-0002')
    sigue58=pg58.input_value('#campo-fecha')
    ok([fecha58(a1), fecha58(a2), fecha58(a3)]==[D(3), HOY, D(1)] and sigue58==D(1),'cada árbol lleva el día en que se plantó (%s) y el día elegido se queda para el siguiente: %s' % ([fecha58(a1), fecha58(a2), fecha58(a3)], sigue58))
    # No antes del inicio de la jornada ni después de hoy
    pg58.fill('#campo-fecha', D(5)); pg58.dispatch_event('#campo-fecha','change'); pg58.click('#form-plantacion button[type=submit]'); pg58.wait_for_timeout(400)
    e58=pg58.inner_text('#resumen-errores')
    ok('anterior al inicio de la jornada (' + TXT(D(3)) + ')' in e58,'una fecha antes del inicio de la jornada no se acepta: %s' % e58.replace(chr(10),' | '))
    pg58.fill('#campo-fecha', HOY); pg58.dispatch_event('#campo-fecha','change'); pg58.wait_for_timeout(150)
    fr58=pg58.text_content('#franja-jornada-texto')
    ok(TXT(D(3)) + ' al ' + HOY_TXT in fr58,'la franja dice los días de la jornada: %s' % fr58)
    pg58.evaluate("SRP.formulario.limpiar()")
    # Ficha de la jornada: días, y cada punto de otro día con su fecha
    pg58.evaluate("async (id) => { SRP.app.mostrarVista('jornadas'); await SRP.jornadas.abrir(id); }", jv); pg58.wait_for_timeout(1500)
    sub58=pg58.inner_text('#jornada-sub'); det58=pg58.eval_on_selector_all('#jornada-lista .punto-detalle','l=>l.map(x=>x.textContent)')
    ok(TXT(D(3)) + ' al ' + HOY_TXT in sub58 and not det58[0].startswith(TXT(D(3))) and det58[1].startswith(HOY_TXT) and det58[2].startswith(TXT(D(1))),
       'la ficha de la jornada dice sus días y los puntos de otro día llevan su fecha: %s' % [sub58, [d[:12] for d in det58]])
    # Editar la fecha de la jornada: la toman los árboles del día de inicio; los de otros días conservan la suya
    pg58.click('#btn-jornada-editar'); pg58.wait_for_timeout(300)
    pg58.fill('#ej-fecha', HOY); pg58.dispatch_event('#ej-fecha','change'); pg58.click('#btn-ej-guardar')
    pg58.wait_for_function("() => !document.getElementById('dlg-editar-jornada').open || !!document.getElementById('ej-errores').textContent.trim()", timeout=20000)
    ej58=pg58.inner_text('#ej-errores') if pg58.is_visible('#ej-errores') else ''
    ok(pg58.is_visible('#dlg-editar-jornada') and 'no puede empezar después de ese día' in ej58 and TXT(D(1)) in ej58,
       'la jornada no puede empezar después de un árbol plantado otro día: %s' % ej58.replace(chr(10),' | '))
    pg58.fill('#ej-fecha', D(4)); pg58.dispatch_event('#ej-fecha','change'); pg58.click('#btn-ej-guardar')
    esperar(pg58, "async () => !document.getElementById('dlg-editar-jornada').open && (await SRP.almacen.uno('plantaciones', '%s')).fecha_plantacion === '%s'" % (a1, D(4)), 15000)
    ok([fecha58(a1), fecha58(a2), fecha58(a3)]==[D(4), HOY, D(1)],'al cambiar la fecha de la jornada, sus árboles del día de inicio la toman y los de otros días conservan la suya: %s' % [fecha58(a1), fecha58(a2), fecha58(a3)])
    # Supervisión: cada árbol cuenta en el día en que se plantó
    pg58.evaluate("async (id) => { const j = await SRP.almacen.uno('jornadas', id); await SRP.activa.cambiarEstatus(j, 'cerrada'); }", jv); pg58.wait_for_timeout(400)
    s58=pg58.evaluate("""async (id) => { const I = SRP.indicadores, d = await I.cargar();
      const c = (a, b) => { const m = I.calcular(d, I.periodo('rango', a, b), {}); return [m.detalle.filter(x => x.jornada === 'Varios días B140').length, m.jornadas.some(j => j.id === id)]; };
      return [c('%s', '%s'), c('%s', '%s'), c('%s', '%s'), c('%s', '%s')]; }""" % (HOY, HOY, D(1), D(1), D(4), D(4), D(2), D(2)), jv)
    ok(s58==[[1, True], [1, True], [1, True], [0, False]],'en Supervisión cada árbol cuenta en el periodo de su fecha de plantación, y la jornada aparece en cada periodo en que plantó: %s' % s58)
    # Mover un árbol de otro día conserva su fecha
    j2=pg58.evaluate("async () => { const u = SRP.sesion.usuario; const j = { id: 'jr-b140-destino', nombre: 'Destino B140', fecha: '%s', cabo_id: u.id, estatus: 'cerrada', programa_id: 'p-refor', organizacion_id: u.organizacion_id, fecha_inicio: new Date().toISOString(), puntos_revisados: [], relevo_id: null, relevos: [] }; await SRP.almacen.guardarConBitacora('jornadas', j, null); return j.id; }" % D(6))
    pg58.evaluate("async (a) => { await SRP.jornadas.mover(await SRP.almacen.uno('plantaciones', a[0]), await SRP.almacen.uno('jornadas', a[1])); }", [a3, j2]); pg58.wait_for_timeout(500)
    mv58=pg58.inner_text('#aviso')
    ok(fecha58(a3)==D(1) and 'conserva su fecha, ' + TXT(D(1)) in mv58,'mover a otra jornada un árbol plantado otro día conserva su fecha: %s' % mv58)

    # --- Sustituir con fecha ---
    pg58.evaluate("SRP.app.mostrarVista('registros')"); pg58.wait_for_timeout(800)
    pg58.evaluate("async (id) => SRP.registros.sustituir(await SRP.almacen.uno('plantaciones', id))", a1); pg58.wait_for_timeout(400)
    sf=[pg58.input_value('#sustituir-fecha'), pg58.get_attribute('#sustituir-fecha','min'), pg58.get_attribute('#sustituir-fecha','max')]
    ok(sf==[HOY, D(4), HOY],'«Sustituir» pide la fecha de la sustitución: hoy de inicio, desde la plantación del árbol perdido hasta hoy: %s' % sf)
    pg58.click('#sustituir-motivos .chip[data-motivo=ROBO]'); pg58.fill('#sustituir-fecha', D(5)); pg58.click('#btn-sustituir-seguir'); pg58.wait_for_timeout(200)
    es58=pg58.inner_text('#sustituir-error')
    ok('anterior a la plantación del árbol perdido (' + TXT(D(4)) + ')' in es58,'la sustitución no puede ser de antes de que se plantara el perdido: %s' % es58)
    pg58.fill('#sustituir-fecha', D(2)); pg58.click('#btn-sustituir-seguir')
    pg58.wait_for_function("() => document.getElementById('dlg-confirmar').open || !!SRP.formulario.estado.sustitucion", timeout=20000)
    if pg58.is_visible('#dlg-confirmar'): pg58.click('#btn-confirmar-si')   # la jornada estaba cerrada: se pregunta antes de reabrirla
    pg58.wait_for_function("() => !!SRP.formulario.estado.sustitucion && !!document.getElementById('campo-fecha').value", timeout=20000)
    f58=pg58.evaluate("[document.getElementById('campo-fecha').value, !document.getElementById('caja-fecha-arbol').hidden, document.getElementById('edicion-aviso').textContent]")
    ok(f58[0]==D(2) and f58[1] and 'plantado el ' + TXT(D(2)) in f58[2],'el formulario del sustituto llega con esa fecha, a la vista: %s' % f58)
    pg58.click('#especies-recientes .chip-misma'); pg58.wait_for_timeout(150)
    pg58.click('#btn-ubicacion'); pg58.wait_for_timeout(700)
    pg58.click('#form-plantacion button[type=submit]'); pg58.wait_for_timeout(800)
    ok(not pg58.is_visible('#dlg-confirmar'),'la sustitución no vuelve a preguntar por la jornada de otro día: su fecha ya se eligió')
    if pg58.is_visible('#dlg-confirmar'): pg58.click('#btn-confirmar-si'); pg58.wait_for_timeout(700)
    if pg58.is_visible('#dlg-resumen'): pg58.click('#btn-resumen-guardar'); pg58.wait_for_timeout(800)
    su58=pg58.evaluate("async (o) => { const n = (await SRP.almacen.todos('plantaciones')).find(x => x.sustituye_id === o); return n && [n.fecha_plantacion, n.jornada_id]; }", a1)
    ok(su58==[D(2), jv],'el sustituto queda en la jornada del perdido con la fecha de la sustitución: %s' % su58)
    pg58.evaluate("async (id) => { const j = await SRP.almacen.uno('jornadas', id); if (j.estatus === 'abierta') await SRP.activa.cambiarEstatus(j, 'cerrada'); }", jv); pg58.wait_for_timeout(300)
    s58b=pg58.evaluate("""async () => { const I = SRP.indicadores, d = await I.cargar(); const m = I.calcular(d, I.periodo('rango', '%s', '%s'), {}); return [m.detalle.filter(x => x.jornada === 'Varios días B140').map(x => x.sustituto)]; }""" % (D(2), D(2)))
    ok(s58b==[['Sí']],'Supervisión cuenta el sustituto en el periodo en que se plantó: %s' % s58b)

    # --- Relevo de cabo ---
    pg58.evaluate("SRP.app.mostrarVista('registrar')"); pg58.wait_for_timeout(500)
    jr=iniciar_jornada(pg58, 'Relevo B140')
    r1=arbol58()
    ok(not pg58.evaluate("async (id) => SRP.permisos.puede('jornada.relevo', await SRP.almacen.uno('jornadas', id))", jr),'el cabo no hace relevos')
    pg58.evaluate("SRP.sesion.iniciar(SRP.ref.usuarioPorId['u-coord-1'])"); pg58.reload(); pg58.wait_for_timeout(1500)
    pg58.evaluate("async (id) => { SRP.app.mostrarVista('jornadas'); await SRP.jornadas.abrir(id); }", jr); pg58.wait_for_timeout(1500)
    vis58=pg58.is_visible('#btn-jornada-relevo')
    pg58.click('#btn-jornada-relevo'); pg58.wait_for_timeout(300)
    op58=pg58.eval_on_selector_all('#relevo-quien option','l=>l.map(o=>o.value).filter(Boolean)')
    ok(vis58 and pg58.is_visible('#dlg-relevo') and 'u-cabo-1' not in op58 and 'u-demo-c1' in op58 and 'u-demo-c4' in op58 and all(pg58.evaluate("id => SRP.ref.usuarioPorId[id].organizacion_id", x)=='o-sedema' for x in op58),
       'la coordinación ve «Relevo de cabo» en una jornada abierta y elige entre los demás cabos de su institución, de cualquier cuadrilla: %s' % op58)
    pg58.click('#btn-relevo-hacer'); esperar(pg58, "!!document.getElementById('relevo-error').innerText.trim()", 4000)
    ok(pg58.inner_text('#relevo-error')=='Elija el cabo que sigue registrando.','sin elegir cabo no se hace el relevo')
    pg58.select_option('#relevo-quien','u-demo-c1'); pg58.click('#btn-relevo-hacer'); pg58.wait_for_timeout(900)
    rl58=pg58.evaluate("async (id) => { const j = await SRP.almacen.uno('jornadas', id); const b = (await SRP.bitacora.deEntidad(id)).filter(x => x.accion === 'RELEVO').map(x => x.detalle); return [j.cabo_id, j.relevo_id, j.relevos.map(x => [x.cabo_id, x.por_id]), b]; }", jr)
    ok(rl58[0]=='u-cabo-1' and rl58[1]=='u-demo-c1' and rl58[2]==[['u-demo-c1','u-coord-1']] and len(rl58[3])==1 and rl58[3][0].startswith('Registra ') and 'titular' in rl58[3][0],
       'el relevo pasa la jornada al cabo elegido; el titular no cambia y queda en el historial: %s' % rl58)
    ok('relevo: ' in pg58.inner_text('#jornada-sub') and 'Relevo hecho' in pg58.inner_text('#aviso'),'la ficha dice quién registra ahora: %s' % pg58.inner_text('#jornada-sub'))
    # El titular ya no registra en ella
    pg58.evaluate("SRP.sesion.iniciar(SRP.ref.usuarioPorId['u-cabo-1'])"); pg58.reload(); esperar(pg58, "document.getElementById('dlg-confirmar').open", 6000)
    av58a=[pg58.is_visible('#dlg-confirmar'), pg58.inner_text('#dlg-confirmar-titulo') if pg58.is_visible('#dlg-confirmar') else '', pg58.inner_text('#dlg-confirmar-texto') if pg58.is_visible('#dlg-confirmar') else '', pg58.is_hidden('#btn-confirmar-no')]
    ok(av58a[0] and av58a[1]=='Relevo de cabo' and 'pasó a' in av58a[2] and 'ya no registra en ella' in av58a[2] and 'Lo hizo' in av58a[2] and av58a[3],'al entrar, el cabo que deja la jornada lee un aviso con «Entendido»: a quién pasó y quién hizo el relevo: %s' % av58a)
    if pg58.is_visible('#dlg-confirmar'): pg58.click('#btn-confirmar-si'); pg58.wait_for_timeout(300)
    pg58.reload(); pg58.wait_for_timeout(1500)
    ok(not pg58.is_visible('#dlg-confirmar'),'el aviso del relevo sale una sola vez')
    t58=pg58.evaluate("async (id) => [ (await SRP.activa.abiertas()).some(j => j.id === id), SRP.permisos.puede('jornada.registrar', await SRP.almacen.uno('jornadas', id)) ]", jr)
    pg58.evaluate("async (id) => { SRP.app.mostrarVista('jornadas'); await SRP.jornadas.abrir(id); }", jr); pg58.wait_for_timeout(1500)
    ok(t58==[False, False] and pg58.is_hidden('#btn-jornada-faltante') and pg58.is_visible('#jornada-detalle'),'el titular sigue viendo su jornada, pero ya no registra en ella: %s' % t58)
    # El cabo del relevo la tiene activa, ve lo ya plantado y registra a su nombre
    pg58.evaluate("SRP.sesion.iniciar(SRP.ref.usuarioPorId['u-demo-c1'])"); pg58.reload(); esperar(pg58, "document.getElementById('dlg-confirmar').open", 6000)
    av58b=[pg58.is_visible('#dlg-confirmar'), pg58.inner_text('#dlg-confirmar-titulo') if pg58.is_visible('#dlg-confirmar') else '', pg58.inner_text('#dlg-confirmar-texto') if pg58.is_visible('#dlg-confirmar') else '', pg58.is_hidden('#btn-confirmar-no')]
    ok(av58b[0] and av58b[1]=='Relevo de cabo' and 'Recibió la jornada «Relevo B140» en relevo de' in pg58.inner_text('#dlg-confirmar') and 'ya puede registrar en ella' in pg58.inner_text('#dlg-confirmar') and av58b[3],'el cabo que recibe la jornada lee que la recibió y de quién: %s' % av58b[2])
    if pg58.is_visible('#dlg-confirmar'): pg58.click('#btn-confirmar-si'); pg58.wait_for_timeout(300)
    pg58.evaluate("SRP.app.mostrarVista('registrar')"); pg58.wait_for_timeout(600)
    pg58.evaluate("async (id) => { SRP.activa.jornada = await SRP.almacen.uno('jornadas', id); await SRP.activa.preparar(); }", jr); pg58.wait_for_timeout(400)
    fz58=pg58.text_content('#franja-jornada-texto')
    r2=arbol58('aile','ESP-0002')
    a58=pg58.evaluate("async (a) => { const x = await SRP.almacen.uno('plantaciones', a[0]); return [x.jornada_id === a[1], x.cabo_id]; }", [r2, jr])
    ok('relevo de ' in fz58 and a58==[True, 'u-demo-c1'],'el cabo del relevo registra en esa jornada y cada árbol queda a su nombre: %s · %s' % (fz58, a58))
    pg58.evaluate("async (id) => { SRP.app.mostrarVista('jornadas'); await SRP.jornadas.abrir(id); }", jr); pg58.wait_for_timeout(1500)
    vr58=pg58.evaluate("[document.querySelectorAll('#jornada-lista .punto-jornada').length, document.querySelector('#jornada-lista .punto-jornada .btn-tuerca') ? [...document.querySelectorAll('#jornada-lista .punto-jornada')][0].querySelector('[data-accion=editar]') !== null : false]")
    ok(vr58==[2, False],'en la ficha ve también lo que plantó el titular, sin poder editarlo: %s' % vr58)
    # La coordinación la devuelve al titular
    pg58.evaluate("SRP.sesion.iniciar(SRP.ref.usuarioPorId['u-coord-1'])"); pg58.reload(); pg58.wait_for_timeout(1500)
    pg58.evaluate("async (id) => { SRP.app.mostrarVista('jornadas'); await SRP.jornadas.abrir(id); }", jr); pg58.wait_for_timeout(1500)
    pg58.click('#btn-jornada-relevo'); pg58.wait_for_timeout(300)
    t1=pg58.eval_on_selector_all('#relevo-quien option','l=>l.map(o=>[o.value,o.textContent])')[1]
    pg58.select_option('#relevo-quien','u-cabo-1'); pg58.click('#btn-relevo-hacer'); pg58.wait_for_timeout(900)
    dv58=pg58.evaluate("async (id) => { const j = await SRP.almacen.uno('jornadas', id); return [j.relevo_id, j.relevos.length]; }", jr)
    ok(t1[0]=='u-cabo-1' and 'titular' in t1[1] and dv58==[None, 2],'la coordinación puede devolverla al titular, que aparece primero: %s %s' % (t1, dv58))
    # Mientras sigue abierta, el titular lee al entrar que volvió a él
    pg58.evaluate("SRP.sesion.iniciar(SRP.ref.usuarioPorId['u-cabo-1'])"); pg58.reload(); pg58.wait_for_selector('html[data-listo]'); esperar_avisos(pg58)
    av58c=[pg58.is_visible('#dlg-confirmar'), pg58.inner_text('#dlg-confirmar-titulo') if pg58.is_visible('#dlg-confirmar') else '', pg58.inner_text('#dlg-confirmar-texto') if pg58.is_visible('#dlg-confirmar') else '', pg58.is_hidden('#btn-confirmar-no')]
    ok(av58c[0] and av58c[1]=='Relevo de cabo' and 'volvió a usted' in av58c[2] and av58c[3],'cuando la coordinación se la devuelve, el titular lee que volvió a él: %s' % av58c[2])
    if pg58.is_visible('#dlg-confirmar'): pg58.click('#btn-confirmar-si'); pg58.wait_for_timeout(300)
    pg58.evaluate("SRP.sesion.iniciar(SRP.ref.usuarioPorId['u-coord-1'])"); pg58.reload(); pg58.wait_for_timeout(1500)
    # Supervisión: cada quien con sus árboles; filtrar por el cabo del relevo encuentra la jornada
    pg58.evaluate("async (id) => { const j = await SRP.almacen.uno('jornadas', id); await SRP.activa.cambiarEstatus(j, 'cerrada'); }", jr); pg58.wait_for_timeout(300)
    sv58=pg58.evaluate("""async (id) => { const I = SRP.indicadores, d = await I.cargar(), p = I.periodo('rango', '%s', '%s');
      const m = I.calcular(d, p, {}), c = I.calcular(d, p, { cabo: 'u-demo-c1' });
      const de = x => (m.porCabo.find(k => k.cabo_id === x) || {}).arboles;
      return [de('u-cabo-1'), de('u-demo-c1'), c.cifras.arboles, c.jornadas.some(j => j.id === id)]; }""" % (HOY, HOY), jr)
    ok(sv58[1]==1 and sv58[2]==1 and sv58[3],'Supervisión cuenta a cada cabo sus árboles y el filtro «Quién registró» encuentra la jornada del relevo: %s' % sv58)
    rep58=pg58.evaluate("async (id) => { const j = await SRP.almacen.uno('jornadas', id); const regs = await SRP.activa.registrosDe(j); return SRP.reportes.modelo(regs, j, j.fecha, j).identificacion.find(x => x[0] === 'Relevo de cabo'); }", jr)
    ok(rep58 is not None and 'desde el ' + HOY_TXT in rep58[1],'el reporte de la jornada dice el relevo: %s' % rep58)
    pg58.evaluate("SRP.sesion.iniciar(SRP.ref.usuarioPorId['u-cabo-1'])"); pg58.reload(); pg58.wait_for_selector('html[data-listo]'); esperar_avisos(pg58)
    ok(not pg58.is_visible('#dlg-confirmar'), 'de una jornada ya cerrada no se avisa el relevo')
    pg58.evaluate("SRP.sesion.iniciar(SRP.ref.usuarioPorId['u-admin-1'])"); pg58.reload(); pg58.wait_for_timeout(1300)
    ok(not pg58.evaluate("SRP.permisos.puede('jornada.relevo', { cabo_id: 'u-cabo-1', estatus: 'abierta' })"),'la Administración global no hace relevos: lo decide la coordinación')
    ok(not err58,'sin errores en consola: %s' % err58[:2])
    ctx58.close()

    # ---------- LA MISMA ZONA DE FILTROS EN TODOS LOS MÓDULOS ----------
    ctx59=b.new_context(viewport={'width':390,'height':844}, timezone_id='America/Mexico_City'); pg59=ctx59.new_page(); err59=[]
    pg59.on('pageerror', lambda e: err59.append(str(e))); pg59.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err59.append(m.text))
    pg59.goto(BASE); pg59.wait_for_timeout(1300)
    pg59.select_option('#sel-usuario-prueba','u-admin-1'); pg59.click('#btn-entrar-prueba'); pg59.wait_for_timeout(700)
    pg59.evaluate("async () => { await SRP.demo.cargar(); }"); pg59.wait_for_timeout(500)
    # Jornadas: «Más filtros» trae «Reporte» (generado o sin generar), con su ficha y «Quitar filtros»
    pg59.evaluate("SRP.app.mostrarVista('jornadas')"); pg59.wait_for_timeout(2500)
    pg59.evaluate("SRP.jornadas.aplicarAtajo('todas')"); pg59.wait_for_timeout(2000)
    pg59.evaluate("document.getElementById('jornada-mas-filtros').open = true")
    z59=pg59.evaluate("""() => ({ listas: [...document.querySelectorAll('#jornada-mas-filtros select')].filter(s => !s.closest('[hidden]')).map(s => document.querySelector('label[for=' + s.id + ']').textContent),
      resumen: document.getElementById('jornada-mas-filtros-texto').textContent, total: SRP.jornadas.lista.length, cerradas: SRP.jornadas.lista.filter(j => j.estatus === 'cerrada').length })""")
    ok('Reporte' not in z59['listas'] and 'Origen' not in z59['listas'] and 'reporte' not in z59['resumen'] and len(z59['listas'])<=5,'«Más filtros» de Jornadas lleva sólo listas: quién registró, programa, alcaldía e institución: %s' % z59['listas'])
    pg59.select_option('#jornada-revision','pendiente'); pg59.wait_for_timeout(2000)
    r59=pg59.evaluate("[SRP.jornadas.lista.length, document.getElementById('jornada-fichas').textContent, document.getElementById('jornada-quitar').hidden]")
    ok(r59[0]<z59['total'] and 'pendiente' in r59[1].lower() and not r59[2],'«Pendientes» deja las jornadas con puntos por revisar o que no cuadran, con su ficha y «Quitar filtros»: %s de %s' % (r59[0], z59['total']))
    pg59.click('#jornada-fichas button[data-quitar=revision]'); pg59.wait_for_timeout(2000)
    ok(pg59.input_value('#jornada-revision')=='' and pg59.evaluate("SRP.jornadas.lista.length")==z59['total'],'la ficha quita el filtro con la ×')
    # Fotografías: la misma zona, con jornada, especie, programa y alcaldía
    pg59.evaluate("SRP.app.mostrarVista('galeria')"); pg59.wait_for_timeout(2500)
    pg59.evaluate("document.getElementById('galeria-mas').open = true")
    g59=pg59.evaluate("""() => ({ listas: [...document.querySelectorAll('#galeria-mas select')].map(s => document.querySelector('label[for=' + s.id + ']').textContent), n: SRP.galeria.fotos.length,
      esp: [...document.querySelectorAll('#galeria-especie option')].map(o => o.value).filter(Boolean) })""")
    pg59.select_option('#galeria-especie', g59['esp'][0]); pg59.wait_for_timeout(2000)
    ge59=pg59.evaluate("[SRP.galeria.fotos.length, SRP.galeria.fotos.every(r => (r.especie_id || '__otra') === SRP.galeria.filtro.especie), document.getElementById('galeria-fichas').textContent, [...document.querySelectorAll('#galeria-jornada option')].length]")
    ok(g59['listas']==['Jornada','Quién registró','Especie','Programa','Alcaldía','Institución'] and 0<ge59[0]<g59['n'] and ge59[1] and ge59[2].startswith('Especie: '),
       'Fotografías tiene la misma zona, con jornada, especie, programa, alcaldía e institución; elegir una especie deja sus fotografías y su ficha: %s de %s' % (ge59[0], g59['n']))
    pg59.click('#galeria-quitar'); pg59.wait_for_timeout(1500)
    # Jornadas: programa, fichas y «Quitar filtros»
    pg59.evaluate("SRP.app.mostrarVista('jornadas')"); pg59.wait_for_timeout(2500)
    pg59.evaluate("document.getElementById('jornada-mas-filtros').open = true")
    tj59=pg59.evaluate("SRP.jornadas.lista.length")
    pr59=pg59.evaluate("[...document.querySelectorAll('#jornada-programa option')].map(o => o.value).filter(Boolean)")
    pg59.select_option('#jornada-programa', pr59[-1]); pg59.wait_for_timeout(2500)
    j59=pg59.evaluate("[SRP.jornadas.lista.length, SRP.jornadas.lista.every(j => j.dato.programa_id === SRP.jornadas.filtro.programa), document.getElementById('jornada-fichas').textContent, document.getElementById('jornada-quitar').hidden]")
    ok(len(pr59)>=2 and 0<j59[0]<tj59 and j59[1] and j59[2].startswith('Programa: ') and not j59[3],'Jornadas filtra por programa, con su ficha y «Quitar filtros»: %s de %s' % (j59[0], tj59))
    pg59.select_option('#jornada-revision','lista'); pg59.wait_for_timeout(2500)
    ok(pg59.locator('#jornada-fichas .ficha-filtro').count()==2 and 'Sin pendientes' in pg59.inner_text('#jornada-fichas'),'la revisión también tiene su ficha: %s' % pg59.inner_text('#jornada-fichas').replace(chr(10),' · '))
    pg59.click('#jornada-quitar'); pg59.wait_for_timeout(2500)
    ok(pg59.evaluate("SRP.jornadas.lista.length")==tj59 and pg59.input_value('#jornada-programa')=='' and pg59.input_value('#jornada-revision')=='' and pg59.is_hidden('#jornada-quitar'),'«Quitar filtros» de Jornadas vuelve a todas')
    # Supervisión: «Un periodo», «Más filtros:» y fichas
    pg59.evaluate("SRP.app.mostrarVista('supervision')"); pg59.wait_for_timeout(2500)
    abrir_sup(pg59)
    pg59.click('#sup-tipos .chip[data-tipo=todo]'); pg59.wait_for_timeout(1500)
    pg59.evaluate("document.getElementById('sup-filtros').open = true")
    al59=pg59.evaluate("[...document.querySelectorAll('#sup-alcaldia option')].map(o => o.value).filter(Boolean)[0]")
    pg59.select_option('#sup-alcaldia', al59); pg59.wait_for_timeout(1800)
    s59=pg59.evaluate("[document.querySelector('#sup-tipos .chip[data-tipo=rango]').textContent.trim(), document.getElementById('sup-filtros-texto').textContent, document.getElementById('sup-fichas').textContent, document.getElementById('btn-sup-quitar').hidden]")
    ok(s59[0]=='Un periodo' and s59[1]=='Más filtros (1)' and s59[2]=='Alcaldía: ' + al59 and not s59[3],'Supervisión dice «Un periodo» y «Más filtros (1)», y lleva la ficha de lo elegido: %s' % s59)
    # D359: en el teléfono, los cinco periodos van en un renglón, cada uno en una línea (antes «Un periodo» se partía)
    for ancho59 in (390, 360):
        pg59.set_viewport_size({'width': ancho59, 'height': 800}); pg59.wait_for_timeout(300)
        c59=pg59.evaluate("[...document.querySelectorAll('#sup-tipos .chip')].map(c => { const b = c.getBoundingClientRect(); return [Math.round(b.top), Math.round(b.height)]; })")
        ok(len(c59)==5 and len({t for t, _ in c59})==1 and all(h<=46 for _, h in c59),'a %d px, los cinco periodos de Supervisión caben en un renglón: %s' % (ancho59, c59))
    pg59.set_viewport_size({'width': 390, 'height': 844})
    pg59.click('#sup-fichas button[data-quitar=alcaldia]'); pg59.wait_for_timeout(1500)
    ok(pg59.input_value('#sup-alcaldia')=='' and pg59.is_hidden('#btn-sup-quitar'),'la ficha de Supervisión quita su filtro')
    # D359: en Registros y Jornadas, igual: los cuatro periodos en un renglón; y «Más filtros» empieza plegado cada vez
    # que se entra a la sección, aunque se haya dejado abierto (en el teléfono la app sigue en memoria y lo recordaba)
    for vista59, panel59, boton59, atajos59 in (('registros', 'panel-filtros', 'btn-filtros', 'filtro-atajos'), ('jornadas', 'jornada-panel-filtros', 'jornada-btn-filtros', 'jornada-atajos')):
        pg59.evaluate("SRP.app.mostrarVista('%s')" % vista59); pg59.wait_for_timeout(1500)
        if pg59.evaluate("document.getElementById('%s').dataset.abierto" % panel59) != 'true': pg59.click('#' + boton59); pg59.wait_for_timeout(300)
        for ancho59 in (390, 360):
            pg59.set_viewport_size({'width': ancho59, 'height': 800}); pg59.wait_for_timeout(300)
            c59=pg59.evaluate("[...document.querySelectorAll('#%s .chip')].map(c => { const b = c.getBoundingClientRect(); return [Math.round(b.top), Math.round(b.width)]; })" % atajos59)
            ok(len(c59)==4 and len({t for t, _ in c59})==1 and all(w>0 for _, w in c59),'a %d px, los cuatro periodos de %s caben en un renglón: %s' % (ancho59, vista59, c59))
        pg59.set_viewport_size({'width': 390, 'height': 844})
    pg59.evaluate("SRP.app.mostrarVista('registros')"); pg59.wait_for_timeout(1200)
    pg59.click('#filtro-mas-filtros summary'); pg59.wait_for_timeout(300)
    abierto59=pg59.evaluate("document.getElementById('filtro-mas-filtros').open")
    pg59.evaluate("SRP.app.mostrarVista('supervision')"); pg59.wait_for_timeout(1200)
    pg59.evaluate("SRP.app.mostrarVista('registros')"); pg59.wait_for_timeout(1200)
    ok(abierto59 and not pg59.evaluate("document.getElementById('filtro-mas-filtros').open") and pg59.inner_text('#filtro-mas-filtros-texto')=='Más filtros',
       '«Más filtros» de Registros, abierto a mano, está plegado al volver a la sección y dice sólo «Más filtros»')
    # Usuarios: perfil y tipo de institución, dependientes
    pg59.evaluate("SRP.app.mostrarVista('usuarios')"); pg59.wait_for_timeout(1200)
    esperar(pg59, "document.querySelectorAll('#vista-usuarios tbody tr').length > 0", 6000)   # la tabla se pinta cuando termina de leer
    tu59=pg59.locator('#vista-usuarios tbody tr').count()
    pg59.select_option('#usr-filtro-perfil','COORDINADOR'); pg59.wait_for_timeout(500)
    u1=pg59.evaluate("[document.querySelectorAll('#vista-usuarios tbody tr').length, [...document.querySelectorAll('#vista-usuarios tbody tr')].every(tr => tr.textContent.includes('Coordinación'))]")
    u2=pg59.evaluate("[[...document.querySelectorAll('#usr-filtro-org optgroup')].map(g => g.label), document.getElementById('usr-filtro-tipo') === null, [...document.querySelectorAll('#usr-filtro-org optgroup')].every(g => [...g.children].every(o => SRP.ref.catalogoPorId[o.value].tipo_organizacion === g.label))]")
    alc59=pg59.evaluate("(document.querySelector('#usr-filtro-org optgroup[label=Alcaldía] option') || {}).value || ''")
    pg59.select_option('#usr-filtro-org', alc59); pg59.wait_for_timeout(500)
    u3=pg59.locator('#vista-usuarios tbody tr').count()
    ok(0<u1[0]<tu59 and u1[1] and len(u2[0])>=2 and u2[1] and u2[2] and alc59 and u3<=u1[0],'Usuarios filtra por perfil y por institución; la lista de instituciones va agrupada por tipo, en un solo control: %s de %s, %s · %s' % (u1[0], tu59, u3, u2[0]))
    pg59.select_option('#usr-filtro-perfil',''); pg59.select_option('#usr-filtro-org',''); pg59.wait_for_timeout(300)
    # Sustituir un árbol plantado hoy: no hay otro día que elegir, y se dice
    # Sin esperas fijas: en GitHub (21-11-2026) la lista aún no estaba y la ventana no se abrió
    pg59.evaluate("SRP.sesion.iniciar(SRP.ref.usuarioPorId['u-cabo-1'])"); pg59.reload(); pg59.wait_for_selector('html[data-listo]'); aceptar_avisos(pg59)
    if pg59.is_visible('#dlg-confirmar'): pg59.click('#btn-confirmar-si'); pg59.wait_for_timeout(300)
    pg59.evaluate("SRP.app.mostrarVista('registros')")
    pg59.wait_for_function("() => (SRP.registros.visibles || []).some(x => x.estatus === 'activo' && !x.sustituido_por_id)", timeout=20000)
    h59=pg59.evaluate("""async () => { const r = Object.assign({}, SRP.registros.visibles.find(x => x.estatus === 'activo' && !x.sustituido_por_id), { fecha_plantacion: SRP.util.fechaHoy() });
      await SRP.registros.sustituir(r); const f = document.getElementById('sustituir-fecha');
      return [f.value === SRP.util.fechaHoy(), document.getElementById('caja-sustituir-fecha').hidden, document.getElementById('sustituir-fecha-fija').hidden, document.getElementById('sustituir-fecha-fija').textContent]; }""")
    ok(h59[:3]==[True, True, False] and h59[3].startswith('Fecha de la sustitución: hoy, '),'al sustituir un árbol plantado hoy no se pregunta la fecha: se dice «Fecha de la sustitución: hoy»: %s' % h59[3])
    pg59.click('#btn-sustituir-cerrar')
    ok(not err59,'sin errores en consola: %s' % err59[:2])
    ctx59.close()

    # ---------- COLONIAS PRIORITARIAS PARA REFORESTAR ----------
    ctx60=b.new_context(viewport={'width':390,'height':844}, geolocation={'latitude':19.357,'longitude':-99.06,'accuracy':5}, permissions=['geolocation'], timezone_id='America/Mexico_City', accept_downloads=True)
    pg60=ctx60.new_page(); err60=[]
    pg60.on('pageerror', lambda e: err60.append(str(e))); pg60.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err60.append(m.text))
    pg60.goto(BASE); pg60.wait_for_timeout(1300)
    pg60.select_option('#sel-usuario-prueba','u-cabo-1'); pg60.click('#btn-entrar-prueba'); pg60.wait_for_timeout(800)
    c60=pg60.evaluate("""() => { const c = SRP.CAPAS.prioritarias, P = SRP.prioritarias; const f = c.geojson.features;
      return { n: f.length, props: [...new Set(f.flatMap(x => Object.keys(x.properties)))].sort(), niveles: [...new Set(f.map(x => x.properties.prioridad))].sort(), version: c.meta.version,
        dentro: P.de(19.4728, -99.1560), fuera: P.de(19.10, -99.30), textos: P.NIVELES.map(x => x[1]) }; }""")
    ok(c60['n']==2243 and c60['props']==['alcaldia','colonia','id','prioridad'] and c60['niveles']==[0,1,2,3,4] and c60['version']=='priorizacion-2026-10-01',
       'la capa de colonias prioritarias trae 2,243 colonias y sólo colonia, alcaldía y prioridad (sin marginación, población ni pobreza): %s' % c60['props'])
    ok(c60['dentro'] and c60['dentro']['colonia']=='Aguilera' and c60['dentro']['texto']=='Media' and c60['fuera'] is None and c60['textos']==['Muy alta','Alta','Media','Baja','Muy baja'],
       'un punto dice la prioridad de su colonia, y fuera de la capa queda sin dato: %s' % c60['dentro'])
    # La jornada se ubica al iniciarla; su colonia es la que se pinta en el mapa del árbol
    pg60.evaluate("SRP.app.mostrarVista('registrar')"); pg60.wait_for_timeout(500)
    pg60.click('#btn-ini-detectar'); pg60.wait_for_timeout(1200)
    pg60.fill('#ini-nombre','Prioritarias B142'); pg60.fill('#ini-fecha', HOY); pg60.select_option('#ini-programa','p-refor'); pg60.fill('#ini-meta','10'); pg60.click('#btn-iniciar-jornada'); pg60.wait_for_timeout(700)
    pg60.click('#btn-ubicacion'); pg60.wait_for_timeout(1500)
    # El punto del árbol es una mira chica con el punto exacto al centro (prueba en campo del 19-11-2026: el pin estorbaba)
    m60=pg60.evaluate("""() => { const el = SRP.mapa.marcador.getElement(), r = el.getBoundingClientRect(), m = document.getElementById('mapa').getBoundingClientRect();
      const p = SRP.mapa.mapa.latLngToContainerPoint([SRP.mapa.lat, SRP.mapa.lng]);
      return [el.getAttribute('aria-label'), el.hasAttribute('title'), Math.round(r.width), Math.round(r.height),
        Math.abs(r.left + r.width / 2 - m.left - p.x) < 1.5 && Math.abs(r.top + r.height / 2 - m.top - p.y) < 1.5, !!el.querySelector('.pin-aro')]; }""")
    ok(m60==['Ubicación del árbol', False, 44, 44, True, True],
       'el punto del árbol es una mira con el punto exacto al centro, de 44 px para arrastrarla, sin etiqueta flotante y con su nombre para el lector de pantalla: %s' % m60)
    # Las colonias empiezan apagadas (prueba en campo del 19-11-2026): el botón de capas sigue a la vista para encenderlas
    i60=pg60.evaluate("[document.querySelectorAll('#mapa path.pri-colonia').length, document.querySelector('#mapa .pri-capas-boton').dataset.activa, String(document.querySelector('#mapa [data-pri=ver]').checked)]")
    ok(i60==[0, 'false', 'false'], 'al abrir la aplicación, las colonias de la jornada están apagadas en el mapa del árbol: %s' % i60)
    pg60.evaluate("SRP.prioritarias.alternar()"); pg60.wait_for_timeout(400)
    f60=pg60.evaluate("""() => { const c = document.querySelector('#mapa .pri-capas'); const b = c.querySelector('.pri-capas-boton'); const r = b.getBoundingClientRect(), m = document.getElementById('mapa').getBoundingClientRect();
      return { sobre: r.top >= m.top && r.bottom <= m.bottom && r.right <= m.right && r.left >= m.left, tam: [Math.round(r.width), Math.round(r.height)], simple: !c.querySelector('[data-pri=nivel]') && !!c.querySelector('[data-pri=opacidad]') && c.querySelector('.pri-capas-panel').hidden, activa: [b.dataset.activa, String(c.querySelector('[data-pri=ver]').checked)],
      trazos: document.querySelectorAll('#mapa path.pri-colonia').length, nivel: document.querySelectorAll('#mapa path.pri-nivel-3').length, opacidad: getComputedStyle(document.querySelector('#mapa .pane-prioritarias')).opacity,
      textos: [document.getElementById('dato-prioridad'), document.getElementById('mapa-prioritarias'), document.querySelector('#vista-registrar .campo-prioridad')].map(x => !!x), enPunto: /[Pp]rioridad/.test(document.getElementById('campo-punto').textContent),
      debajo: Number(getComputedStyle(document.querySelector('#mapa .pane-prioritarias')).zIndex) < Number(getComputedStyle(document.querySelector('#mapa .leaflet-marker-pane')).zIndex),
      color: [0, 1, 2, 3, 4].map(n => { const i = document.createElement('i'); i.className = 'pri-muestra pri-nivel-' + n; document.body.appendChild(i); const c = getComputedStyle(i).backgroundColor; i.remove(); return c; }) }; }""")
    ok(f60['trazos']==1 and f60['nivel']==1 and f60['debajo'] and f60['opacidad']=='0.45' and f60['activa']==['true','true'] and f60['color']==['rgb(249, 231, 191)','rgb(244, 197, 110)','rgb(232, 138, 46)','rgb(194, 66, 27)','rgb(127, 29, 18)'],
       'encendidas, el mapa del árbol pinta sólo el polígono de la colonia de la jornada, con el color de su prioridad y debajo del marcador: %s' % [f60['trazos'], f60['activa']])
    ok(f60['sobre'] and f60['tam'][0]>=44 and f60['tam'][1]>=44 and f60['simple'],'el control es un solo botón de buen tamaño sobre el mapa, con su panel cerrado, con opacidad y sin niveles: %s' % f60['tam'])
    ok(f60['textos']==[False, False, False] and not f60['enPunto'],'Nuevo registro no dice la prioridad como dato del punto ni bajo las coordenadas: %s' % f60['textos'])
    s60=pg60.evaluate("(() => { const s = document.getElementById('mapa-simbologia'); return [!s.hidden, s.textContent.trim(), s.querySelectorAll('.pri-muestra').length, !!s.querySelector('.pri-nivel-3')]; })()")
    ok(s60==[False, '', 0, False],'con una sola colonia pintada no hay simbología bajo el mapa: la prioridad ya va junto a la colonia de la jornada: %s' % s60)
    # El botón apaga y enciende el polígono; se recuerda, y usarlo no mueve el punto del árbol
    p60=pg60.evaluate("[SRP.mapa.lat, SRP.mapa.lng]")
    pg60.click('#mapa .pri-capas-boton'); pg60.wait_for_timeout(300)
    panel60=pg60.evaluate("(() => { const c = document.querySelector('#mapa .pri-capas'), p = c.querySelector('.pri-capas-panel'); return [!p.hidden, c.querySelector('.pri-capas-boton').getAttribute('aria-expanded'), [...p.querySelectorAll('label')].map(l => l.textContent.trim()), [...p.querySelectorAll('[data-pri=base]')].filter(r => r.checked).map(r => r.value)]; })()")
    ok(panel60==[True, 'true', ['Satélite', 'Calles', 'Colonias de la jornada', 'Opacidad 45 %'], ['satelite']],'el botón de capas abre el mapa base —satélite o calles—, las colonias de la jornada y su opacidad: %s' % panel60)
    pg60.click('#mapa [data-pri=ver]'); pg60.wait_for_timeout(300)
    a60=pg60.evaluate("[document.querySelectorAll('#mapa path.pri-colonia').length, String(document.querySelector('#mapa [data-pri=ver]').checked), JSON.parse(localStorage.getItem('srp_capa_prioritarias_3')).campo.ver, getComputedStyle(document.querySelector('#mapa .pri-capas')).display !== 'none', document.getElementById('mapa-simbologia').hidden]")
    pg60.click('#mapa [data-pri=ver]'); pg60.wait_for_timeout(300)
    b60=pg60.evaluate("[document.querySelectorAll('#mapa path.pri-colonia').length, String(document.querySelector('#mapa [data-pri=ver]').checked)]")
    ok(a60==[0, 'false', False, True, True] and b60==[1, 'true'] and pg60.evaluate("[SRP.mapa.lat, SRP.mapa.lng]")==p60,'la casilla apaga el polígono y su simbología, sigue a la vista para encenderlo y lo elegido se recuerda; usarla no mueve el punto: %s %s' % (a60, b60))
    # Mapa base: calles en lugar de la imagen; vale para todos los mapas y se recuerda
    capas60=lambda: pg60.evaluate("(() => { const u = []; SRP.mapa.mapa.eachLayer(l => { if (l._url) u.push((l._url.indexOf('/services/') > 0 ? l._url.split('/services/')[1].split('/MapServer')[0] : 'google:' + l._url.split('lyrs=')[1].split('&')[0])); }); return u; })()")
    sat60=capas60()
    pg60.click('#mapa [data-pri=base][value=calles]'); pg60.wait_for_timeout(400)
    cred60=lambda: pg60.inner_text('#mapa .leaflet-control-attribution')
    cal60=[capas60(), pg60.evaluate("localStorage.getItem('srp_mapa_base')"), 'Datos del mapa: © Google' in cred60() and 'Imagen' not in cred60(), pg60.evaluate("[SRP.mapa.lat, SRP.mapa.lng]")==p60, pg60.evaluate("document.querySelectorAll('#mapa path.pri-colonia').length")]
    ok(sat60==['google:y'] and cal60==[['google:m'],'calles',True,True,1],
       'con «Calles» el mapa cambia la imagen por el plano de calles, con su crédito; el punto y la colonia siguen en su lugar y lo elegido se recuerda: %s %s' % (sat60, cal60))
    # Sin Google sin cuenta (SIN_CUENTA: null, la salida que dice config.js) el mapa vuelve a Esri, con sus créditos completos
    pg60.evaluate("() => { window._sinCuenta60 = SRP.CONFIG.MAPA.GOOGLE.SIN_CUENTA; SRP.CONFIG.MAPA.GOOGLE.SIN_CUENTA = null; SRP.mapa.cambiarBase('satelite'); }"); pg60.wait_for_timeout(400)
    esri60=[capas60(), cred60()]
    pg60.evaluate("SRP.mapa.cambiarBase('calles')"); pg60.wait_for_timeout(400)
    esri60+=[capas60(), cred60()]
    pg60.evaluate("() => { SRP.CONFIG.MAPA.GOOGLE.SIN_CUENTA = window._sinCuenta60; SRP.mapa.cambiarBase('calles'); }"); pg60.wait_for_timeout(400)
    ok(esri60[0]==['World_Imagery','Reference/World_Transportation','Reference/World_Boundaries_and_Places'] and all(x in esri60[1] for x in ['Powered by Esri','Vantor','OpenStreetMap']) and 'Maxar' not in esri60[1] and 'Google' not in esri60[1]
       and esri60[2]==['World_Street_Map'] and 'Calles: Esri' in esri60[3] and capas60()==['google:m'],
       'con SIN_CUENTA en null el mapa vuelve a Esri: satélite con nombres o calles, con «Powered by Esri», Vantor y OpenStreetMap; al reponerlo vuelve Google: %s' % esri60)
    pg60.keyboard.press('Escape'); pg60.wait_for_timeout(200)
    ok(pg60.evaluate("document.querySelector('#mapa .pri-capas-panel').hidden"),'Escape cierra el panel de capas')
    pg60.fill('#campo-especie','ahuehu'); pg60.wait_for_timeout(200); pg60.dispatch_event('.combo-opcion[data-id="ESP-0070"]','mousedown'); pg60.wait_for_timeout(150)
    pg60.click('#form-plantacion button[type=submit]'); pg60.wait_for_timeout(800)
    if pg60.is_visible('#dlg-resumen'): pg60.click('#btn-resumen-guardar'); pg60.wait_for_timeout(700)
    g60=pg60.evaluate("async () => { const r = await SRP.almacen.uno('plantaciones', SRP.formulario.estado.ultimoGuardado); return [!!r, Object.keys(r).filter(k => /priorid/.test(k))]; }")
    ok(g60==[True, []],'la prioridad es referencia: el registro guardado no lleva ningún campo de prioridad')
    j60=pg60.evaluate("SRP.activa.jornada.id")
    pg60.evaluate("async (id) => { SRP.app.mostrarVista('jornadas'); await SRP.jornadas.abrir(id); }", j60); pg60.wait_for_timeout(1800)
    jf60=pg60.evaluate("[!!document.getElementById('jornada-prioridad'), !!document.querySelector('#jornada-mapa .pri-capas-boton') && !document.querySelector('#jornada-mapa [data-pri=nivel]'), document.querySelectorAll('#jornada-mapa path.pri-colonia').length, document.querySelectorAll('#jornada-lista .punto-prioridad').length, document.getElementById('jornada-sub').textContent]")
    base60=pg60.evaluate("(() => { const u = []; SRP.jornadas.mapa.eachLayer(l => { if (l._url) u.push((l._url.indexOf('/services/') > 0 ? l._url.split('/services/')[1].split('/MapServer')[0] : 'google:' + l._url.split('lyrs=')[1].split('&')[0])); }); return [u, document.querySelector('#jornada-mapa [data-pri=base][value=calles]').checked, document.getElementById('jornada-simbologia').textContent.trim()]; })()")
    ok(base60==[['google:m'], True, ''],'el mapa de la ficha usa el mapa base elegido y, con una sola colonia, tampoco lleva simbología: %s' % base60)
    pg60.evaluate("SRP.mapa.cambiarBase('satelite')")
    ok(jf60[:4]==[False, True, 1, 0] and 'prioridad alta' in jf60[4].lower(),'la ficha de la jornada dice su prioridad, sin desglose ni prioridad por punto, y su mapa pinta su colonia con el mismo botón: %s' % jf60[4])
    # Supervisión: árboles por nivel de prioridad, en pantalla, en el informe y en la tabla
    # Al volver a abrir la aplicación empiezan apagadas otra vez, para cualquier perfil; la opacidad elegida se recuerda
    pg60.evaluate("() => { SRP.prioritarias.estado('campo').opacidad = 0.6; SRP.prioritarias.guardar(); }")
    pg60.evaluate("SRP.sesion.iniciar(SRP.ref.usuarioPorId['u-admin-1'])"); pg60.reload(); pg60.wait_for_timeout(1500)
    r60=pg60.evaluate("(() => { const e = SRP.prioritarias.estado('campo'); return [e.ver, e.opacidad]; })()")
    ok(r60==[False, 0.6], 'al volver a abrir la aplicación las colonias empiezan apagadas otra vez, con la opacidad que se eligió: %s' % r60)
    pg60.evaluate("async () => { await SRP.demo.cargar(); }"); pg60.wait_for_timeout(500)
    pg60.evaluate("SRP.app.mostrarVista('supervision')"); pg60.wait_for_timeout(2500)
    abrir_sup(pg60)
    anio_con_datos(pg60, 2500)
    esperar(pg60, "document.querySelectorAll('#sup-mapa-prioridad path.pri-colonia').length > 0", 15000)
    s60=pg60.evaluate("""() => { const m = SRP.supervision.modelo, p = m.prioridad; const sec = document.querySelector('details[data-seccion=prioridad]');
      return { suma: p.niveles.reduce((s, x) => s + x.n, 0) + p.sin, arboles: m.cifras.arboles, altas: 'altas' in p, resumen: sec.querySelector('summary').textContent, filas: [...sec.querySelectorAll('tbody tr td:first-child')].map(td => td.textContent.trim()),
        lema: sec.querySelector('.sup-prioridad-lema').textContent, mapa: sec.querySelectorAll('#sup-mapa-prioridad path.pri-colonia').length, col: Object.keys(p.colonias).length, nota: sec.querySelector('#sup-prioridad-colonias').textContent,
        ctl: [!!sec.querySelector('#sup-mapa-prioridad .pri-capas-boton'), !sec.querySelector('#sup-mapa-prioridad [data-pri=ver]'), sec.querySelectorAll('#sup-mapa-prioridad [data-pri=nivel]').length, getComputedStyle(sec.querySelector('#sup-mapa-prioridad .pane-prioritarias')).opacity], csv: /[Pp]rioridad/.test(SRP.informes.texto(m).split('\\r\\n')[0]),
        det: 'prioridad' in m.detalle[0], porArbol: (() => { const c = {}; SRP.supervision.datos.jornadas.filter(j => j.estatus !== 'abierta').forEach(j => j.registros.forEach(r => { const q = SRP.prioritarias.de(r.lat, r.lng); if (q) c[q.prioridad] = (c[q.prioridad] || 0) + 1; })); return p.niveles.every(x => (c[x.prioridad] || 0) >= x.n) && p.niveles.some(x => x.n); })() }; }""")
    ok(s60['suma']==s60['arboles']>0 and not s60['altas'] and s60['filas'][:5]==['Muy alta','Alta','Media','Baja','Muy baja'] and 'alta o muy alta' not in s60['lema'] and 'alta o muy alta' not in s60['resumen'] and ' en prioridad ' in s60['lema'] and 0 < s60['mapa'] == s60['col'] < 2243 and 'donde hay árboles' in s60['nota'] and s60['porArbol'],
       'Supervisión cuenta cada árbol en la prioridad de la colonia donde quedó, cada nivel por separado (suman el total), y pinta las colonias con árboles: %s · %s de 2243 colonias' % (s60['lema'], s60['mapa']))
    ok(not s60['csv'] and not s60['det'],'la tabla de árboles para Excel no trae prioridad por árbol')
    ok(s60['ctl']==[True, True, 5, '0.9'],'el mapa de Supervisión lleva el control de niveles y opacidad, sin interruptor (ahí la capa es el mapa) y con su propia opacidad: %s' % s60['ctl'])
    with pg60.expect_download() as d60: pg60.click('#btn-sup-pdf')
    d60.value.save_as(sal('informe_prioridad.pdf'))
    from pypdf import PdfReader as _Pdf60
    t60=' '.join(' '.join((p.extract_text() or '') for p in _Pdf60(sal('informe_prioridad.pdf')).pages).split())
    ok('POR PRIORIDAD DE LA COLONIA' in t60 and 'Alta y muy alta' not in t60,'el informe en PDF trae el apartado «Por prioridad de la colonia»')
    # El informe dice siempre de cuándo a cuándo, con fechas: en el encabezado y en el pie de cada página
    np60=len(_Pdf60(sal('informe_prioridad.pdf')).pages); an60=pg60.evaluate("SRP.supervision.modelo.periodo.desde.slice(0, 4)")
    # El corte de hoy sólo cuando el año sigue en curso
    ok(('Año %s' % an60) in t60 and ('Periodo: del 01-ENE-%s al 31-DIC-%s' % (an60, an60) + (' (corte al ' if an60 == HOY[:4] else '')) in t60 and t60.count('Periodo: del 01-ENE-%s al 31-DIC-%s' % (an60, an60)) == np60 + 1,
       'el informe anual dice sus fechas —del 1 de enero al 31 de diciembre, con el corte de hoy— en el encabezado y en el pie de sus %d páginas' % np60)
    tp60=pg60.evaluate("() => { const I = SRP.informes, m = SRP.supervision.modelo; const todo = Object.assign({}, m, { periodo: SRP.indicadores.periodo('todo') }), dia = Object.assign({}, m, { periodo: SRP.indicadores.periodo('rango', '2026-09-10', '2026-09-10') }); return [I.textoPeriodo(todo), I.textoPeriodo(dia), SRP.util.formatearFecha(SRP.util.fechaHoy())]; }")
    ok(re.fullmatch(r'Periodo: del \d{2}-[A-Z]{3}-\d{4} al ' + tp60[2], tp60[0]) is not None and tp60[1]=='Periodo: 10-SEP-2026','«Todo el registro» se dice del primer registro a hoy, y un solo día, con su fecha: %s' % tp60[:2])
    # Fotografías va por páginas, como Registros y Jornadas
    pg60.evaluate("SRP.app.mostrarVista('galeria')"); pg60.wait_for_timeout(1500)
    pg60.evaluate("SRP.galeria.aplicarAtajo('todas')")
    esperar(pg60, "(document.querySelector('#galeria-paginas .paginador-texto') || {}).textContent?.startsWith('Mostrando 1–25 de ') && SRP.galeria.fotos.length > 25 && document.getElementById('galeria-cuenta').textContent.split(' ')[0].replace(',', '') === String(SRP.galeria.fotos.length)", 20000)
    fg60=pg60.evaluate("[SRP.galeria.fotos.length, document.querySelectorAll('#galeria-rejilla .galeria-foto').length, !document.getElementById('galeria-paginas').hidden, document.querySelector('#galeria-paginas .paginador-texto').textContent, document.getElementById('galeria-cuenta').textContent.split(' ')[0], document.querySelector('#galeria-paginas select[data-tam]').value]")
    ok(fg60[0] > 25 and fg60[1] == 25 and fg60[2] and fg60[3].startswith('Mostrando 1–25 de ') and fg60[4].replace(',', '') == str(fg60[0]) and fg60[5] == '25',
       'Fotografías muestra 25 por página con su paginador; la cuenta sigue siendo de todas las filtradas: %s' % fg60)
    pg60.click('#galeria-paginas button[data-paso="1"]')
    esperar(pg60, "document.querySelector('#galeria-paginas .paginador-texto').textContent.startsWith('Mostrando 26–50 ') && !!document.querySelector('#galeria-rejilla .galeria-foto')", 15000)
    fg60b=pg60.evaluate("[SRP.galeria.pagina, document.querySelector('#galeria-paginas .paginador-texto').textContent.slice(0, 16), !!document.querySelector('#galeria-rejilla .galeria-foto')]")
    pg60.evaluate("document.querySelector('#galeria-periodo [data-rapido=anio]').click()"); esperar(pg60, "SRP.galeria.pagina === 1", 15000)
    ok(fg60b == [2, 'Mostrando 26–50 ', True] and pg60.evaluate("SRP.galeria.pagina") == 1, '«Siguiente» pasa a la segunda página y cambiar el filtro vuelve a la primera: %s' % fg60b)
    ok(not err60,'sin errores en consola: %s' % err60[:2])
    ctx60.close()

    # ---------- LA PRIORIDAD EN LA JORNADA Y EN TODOS LOS INFORMES ----------
    ctx61=b.new_context(viewport={'width':390,'height':844}, geolocation={'latitude':19.357,'longitude':-99.06,'accuracy':5}, permissions=['geolocation'], timezone_id='America/Mexico_City', accept_downloads=True)
    pg61=ctx61.new_page(); err61=[]
    pg61.on('pageerror', lambda e: err61.append(str(e))); pg61.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err61.append(m.text))
    pg61.goto(BASE); pg61.wait_for_timeout(1300)
    pg61.select_option('#sel-usuario-prueba','u-cabo-1'); pg61.click('#btn-entrar-prueba'); pg61.wait_for_timeout(800)
    # Al iniciar la jornada: detectar la ubicación dice la prioridad de la colonia
    pg61.evaluate("SRP.app.mostrarVista('registrar')"); pg61.wait_for_timeout(500)
    i0=pg61.is_hidden('#ini-lugar')
    pg61.click('#btn-ini-detectar'); pg61.wait_for_timeout(1200)
    e61=pg61.evaluate("() => { const l = document.getElementById('ini-lugar'); return [l.textContent.replace(/\\s+/g, ' ').trim(), !!l.querySelector('.pri-marca .pri-nivel-3'), document.documentElement.scrollWidth <= document.documentElement.clientWidth]; }")
    ok(i0 and ' · Col. ' in e61[0] and e61[0].endswith('· prioridad Alta') and e61[1] and e61[2],
       'al iniciar la jornada, lo detectado va en un renglón: alcaldía · colonia · la prioridad con su muestra de color: %s' % e61)
    pg61.fill('#ini-nombre','Prioridad B143'); pg61.fill('#ini-fecha', HOY); pg61.select_option('#ini-programa','p-refor'); pg61.fill('#ini-meta','10'); pg61.click('#btn-iniciar-jornada'); pg61.wait_for_timeout(700)
    j61=pg61.evaluate("SRP.activa.jornada.id")
    fr0=pg61.text_content('#franja-jornada-texto')
    ok('prioridad alta' in fr0.lower(),'la franja de la jornada activa dice su prioridad desde antes del primer árbol (la de su ubicación): %s' % fr0.replace(chr(10),' · '))
    registrar(pg61,'ahuehu','ESP-0070'); registrar(pg61,'aile','ESP-0002')
    # Un árbol en otra colonia, de prioridad distinta: la jornada conserva la de su ubicación
    otro61=pg61.evaluate("""async () => { const f = SRP.CAPAS.prioritarias.geojson.features.find(x => x.properties.prioridad === 1); const a = f.geometry.coordinates[0][0]; const lng = (a[0][0] + a[1][0] + a[2][0]) / 3, lat = (a[0][1] + a[1][1] + a[2][1]) / 3;
      const base = await SRP.almacen.uno('plantaciones', SRP.formulario.estado.ultimoGuardado); const p = SRP.prioritarias.de(lat, lng);
      await SRP.almacen.guardarConBitacora('plantaciones', Object.assign({}, base, { id: 'b143-otro', lat, lng, folio: null }), null); return p && p.texto; }""")
    pg61.evaluate("async () => { await SRP.activa.cambiarEstatus(SRP.activa.jornada, 'cerrada'); SRP.activa.jornada = null; }"); pg61.wait_for_timeout(400)
    pg61.evaluate("SRP.app.mostrarVista('jornadas')"); pg61.wait_for_timeout(1500)
    t61=pg61.evaluate("id => { const li = document.querySelector('#lista-jornadas li[data-clave=\"' + id + '\"]'); const p = li.querySelector('.jornada-lugar .pri-marca'); return [p.textContent.trim(), !!p.querySelector('.pri-muestra.pri-nivel-3')]; }", j61)
    ok(otro61 and t61==['prioridad Alta', True],'la tarjeta de la jornada marca su prioridad junto a su colonia —la de la colonia donde se ubicó, aunque un árbol caiga en otra— con su muestra de color: %s' % t61[0])
    ok(pg61.locator('#jornada-filtro-prioridad').count()==0,'la prioridad se lee en la tarjeta; no es un filtro de Jornadas')
    pg61.evaluate("async (id) => { await SRP.jornadas.abrir(id); }", j61); pg61.wait_for_timeout(1500)
    esperar(pg61, "document.querySelectorAll('#jornada-lista .punto-jornada').length === 3 && /prioridad/.test(document.getElementById('jornada-sub').textContent)", 6000)   # la lista se pinta por partes
    fi61=pg61.evaluate("[document.getElementById('jornada-sub').textContent, document.querySelectorAll('#jornada-lista .punto-prioridad').length, /Árboles por prioridad/.test(document.getElementById('jornada-detalle').textContent)]")
    ok('prioridad alta' in fi61[0].lower() and 'de 3 árboles' not in fi61[0] and fi61[1:]==[0, False],
       'la ficha dice sólo la prioridad de la jornada: sin desglose y sin prioridad por punto: %s' % fi61[0])
    # El reporte de la jornada: sólo su prioridad
    rep61=pg61.evaluate("""async (id) => { const j = await SRP.almacen.uno('jornadas', id); const regs = await SRP.activa.registrosDe(j); const m = SRP.reportes.modelo(regs, j, j.fecha, j);
      const de = k => (m.identificacion.find(x => x[0] === k) || [])[1]; const c = m.ejemplares.cabecera.indexOf('Prioridad');
      return [de('Prioridad de reforestación'), de('Árboles por prioridad de la colonia') || null, c, m.notaPrecision.includes('modelo de priorización')]; }""", j61)
    ok(rep61==['Alta', None, -1, False],
       'el reporte de la jornada lleva su prioridad, sin desglose por nivel ni columna de prioridad por árbol: %s' % rep61)
    reporte_de(pg61, 'Prioridad B143')
    pg61.click('#btn-cierre-previa') if pg61.locator('#btn-cierre-previa').count() else pg61.click('#form-cierre button[type=submit]')
    pg61.wait_for_timeout(1500)
    pv61=pg61.inner_text('#previa-hoja') if pg61.is_visible('#previa-hoja') else ''
    ok('Prioridad de reforestación' in pv61 and 'de 3 árboles' not in pv61 and 'Árboles por prioridad de la colonia' not in pv61,'la vista previa del reporte lo muestra así')
    if pg61.is_visible('#dlg-previa'):
        with pg61.expect_download() as d61: pg61.click('#btn-previa-generar')
        d61.value.save_as(sal('reporte_prioridad.pdf'))
        from pypdf import PdfReader as _Pdf61
        tx61=' '.join(' '.join((p.extract_text() or '') for p in _Pdf61(sal('reporte_prioridad.pdf')).pages).split())
        ok('Prioridad de reforestación' in tx61 and 'de 3 árboles' not in tx61 and 'Prioridad' not in tx61.split('Ejemplares plantados'.upper())[-1],'y el PDF del reporte también: prioridad de la jornada, sin columna «Prioridad» por árbol')
    pg61.wait_for_timeout(800)
    pg61.evaluate("SRP.app.mostrarVista('jornadas')"); pg61.wait_for_timeout(1500)
    # Informe de Supervisión: la tabla de jornadas trae su prioridad
    sp61=pg61.evaluate("""async (id) => { const I = SRP.indicadores, d = await I.cargar(); const m = I.calcular(d, I.periodo('todo'), {}); const j = m.jornadas.find(x => x.id === id); return j && j.prioridad; }""", j61)
    ok(sp61=='Alta','el informe de Supervisión lleva la prioridad de cada jornada: %s' % sp61)
    ok(not err61,'sin errores en consola: %s' % err61[:2])
    ctx61.close()

    # ---------- ctx62: la solicitud es un programa: pide quién lo solicita y su descripción ----------
    ctx62=b.new_context(viewport={'width':390,'height':844}, geolocation={'latitude':19.357,'longitude':-99.06,'accuracy':5}, permissions=['geolocation'], timezone_id='America/Mexico_City', accept_downloads=True)
    pg62=ctx62.new_page(); err62=[]
    pg62.on('pageerror', lambda e: err62.append(str(e))); pg62.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err62.append(m.text))
    pg62.goto(BASE); pg62.wait_for_timeout(1300)
    pg62.select_option('#sel-usuario-prueba','u-cabo-1'); pg62.click('#btn-entrar-prueba'); pg62.wait_for_timeout(800)
    # No se pregunta el origen: «Solicitud especial» es una opción de Programa, la última
    pg62.evaluate("SRP.app.mostrarVista('registrar')"); pg62.wait_for_timeout(500)
    a62=pg62.evaluate("[!!document.getElementById('ini-origen'), document.getElementById('ini-solicitud').hidden, [...document.getElementById('ini-programa').options].map(o => o.textContent)]")
    ok(a62[0] is False and a62[1] is True and a62[2][0]=='Seleccione un programa' and a62[2][1]=='Reforestación Urbana' and a62[2][-1]=='Solicitud especial','al iniciar una jornada no se pregunta el origen; «Solicitud especial» es la última opción de Programa y sus datos no se piden todavía: %s' % a62[2])
    jp62=iniciar_jornada(pg62,'De programa B166')
    g62=pg62.evaluate("async id => { const j = await SRP.almacen.uno('jornadas', id); return ['origen' in j, j.programa_id, j.solicitante_id, j.solicitante_otro, j.solicitud_descripcion]; }", jp62)
    ok(g62==[False, 'p-refor', None, '', ''] and 'Solicita' not in pg62.text_content('#franja-jornada-texto'),'una jornada de otro programa se guarda sin campo de origen y con los datos de la solicitud vacíos: %s' % g62)
    registrar(pg62,'ahuehu','ESP-0070')
    pg62.evaluate("async () => { await SRP.activa.cambiarEstatus(SRP.activa.jornada, 'cerrada'); SRP.activa.jornada = null; await SRP.activa.preparar(); }"); pg62.wait_for_timeout(500)
    # Una solicitud: pide quién lo solicita y de qué se trata
    pg62.evaluate("SRP.app.mostrarVista('registrar')"); pg62.wait_for_timeout(500)
    pg62.fill('#ini-nombre','Solicitud B166'); pg62.fill('#ini-fecha', HOY); pg62.fill('#ini-meta','10')
    pg62.select_option('#ini-programa','p-solicitud'); pg62.wait_for_timeout(150)
    b62=pg62.evaluate("[document.getElementById('ini-solicitud').hidden, document.getElementById('caja-ini-solicitante-otro').hidden, [...document.getElementById('ini-solicitante').options].some(o => o.value === 's-sobse'), [...document.getElementById('ini-solicitante').options].pop().textContent, document.getElementById('ini-solicitud-descripcion').tagName, [...document.querySelectorAll('#ini-solicitante optgroup')].map(g => g.label), [...document.getElementById('ini-solicitante').options].some(o => /^o-/.test(o.value)), document.querySelector('label[for=ini-solicitud-descripcion]').textContent.replace('*','').trim()]")
    ok(b62==[False, True, True, 'Otra instancia', 'TEXTAREA', ['Dependencia de gobierno'], False, 'Descripción de la solicitud'] and pg62.evaluate("document.querySelector('#ini-solicitante optgroup option').textContent") == 'Oficina de la Secretaría','con el programa «Solicitud» aparecen quién lo solicita (del catálogo, agrupados por tipo, y «Otra instancia») y la descripción, en varios renglones: %s' % b62)
    pg62.click('#btn-iniciar-jornada'); pg62.wait_for_timeout(400)
    e62=pg62.inner_text('#ini-errores') if pg62.is_visible('#ini-errores') else ''
    ok('Elija quién lo solicita' in e62 and pg62.is_visible('#panel-iniciar-jornada'),'sin solicitante la solicitud no se inicia: %s' % e62.replace(chr(10),' · '))
    pg62.select_option('#ini-solicitante','__otra'); pg62.wait_for_timeout(150)
    pg62.click('#btn-iniciar-jornada'); pg62.wait_for_timeout(400)
    e62b=pg62.inner_text('#ini-errores') if pg62.is_visible('#ini-errores') else ''
    ok('Escriba el nombre de la instancia' in e62b and pg62.is_visible('#caja-ini-solicitante-otro'),'«Otra instancia» pide su nombre: %s' % e62b.replace(chr(10),' · '))
    pg62.select_option('#ini-solicitante','s-sobse'); pg62.click('#btn-iniciar-jornada'); pg62.wait_for_timeout(400)
    e62c=pg62.inner_text('#ini-errores') if pg62.is_visible('#ini-errores') else ''
    ok('Escriba de qué se trata la solicitud' in e62c and pg62.is_visible('#panel-iniciar-jornada'),'la descripción de la solicitud es obligatoria: %s' % e62c.replace(chr(10),' · '))
    # Otro programa esconde el bloque y no exige nada; volver a «Solicitud especial» conserva lo escrito
    pg62.select_option('#ini-programa','p-refor'); pg62.wait_for_timeout(150); oc62=pg62.is_hidden('#ini-solicitud')
    pg62.select_option('#ini-programa','p-solicitud'); pg62.wait_for_timeout(150)
    ok(oc62 and pg62.is_visible('#ini-solicitud') and pg62.input_value('#ini-solicitante')=='s-sobse','con otro programa el bloque se esconde; al volver a «Solicitud especial», sigue lo elegido')
    pg62.fill('#ini-solicitud-descripcion','Compensación por obra.\nOficio de la dependencia.'); pg62.click('#btn-iniciar-jornada'); pg62.wait_for_timeout(700)
    j62=pg62.evaluate("SRP.activa.jornada && SRP.activa.jornada.id")
    h62=pg62.evaluate("async id => { const j = await SRP.almacen.uno('jornadas', id); return [j.programa_id, j.solicitante_id, j.solicitante_otro, j.solicitud_descripcion, j.organizacion_id]; }", j62)
    fr62=pg62.text_content('#franja-jornada-texto')
    ok(h62==['p-solicitud','s-sobse','','Compensación por obra.\nOficio de la dependencia.','o-sedema'] and 'Solicita: Secretaría de Obras y Servicios (SOBSE)' in fr62,'la solicitud se guarda con su solicitante, que no es quien ejecuta, y su descripción en dos renglones; la franja lo dice: %s' % h62)
    registrar(pg62,'ahuehu','ESP-0070', programa='p-solicitud'); registrar(pg62,'aile','ESP-0002', programa='p-solicitud')
    pa62=pg62.evaluate("async id => (await SRP.almacen.todos('plantaciones')).filter(r => r.jornada_id === id).map(r => r.programa_id)", j62)
    ok(pa62==['p-solicitud','p-solicitud'],'los árboles de una solicitud toman el programa «Solicitud especial»')
    pg62.evaluate("async () => { await SRP.activa.cambiarEstatus(SRP.activa.jornada, 'cerrada'); SRP.activa.jornada = null; }"); pg62.wait_for_timeout(400)
    # Jornadas: la marca en la tarjeta; se filtra con Programa, no hay filtro «Origen»
    pg62.evaluate("SRP.app.mostrarVista('jornadas')"); pg62.wait_for_timeout(1500)
    c62=pg62.evaluate("""([p, n]) => { const t = id => { const m = document.querySelector('#lista-jornadas li[data-clave="' + id + '"] .jornada-solicitud'); return m ? m.textContent.trim() : ''; };
      return [t(p), t(n), !!document.getElementById('jornada-origen'), [...document.getElementById('jornada-programa').options].map(o => o.textContent)]; }""", [j62, jp62])
    ok(c62[0]=='Solicita: Secretaría de Obras y Servicios (SOBSE)' and c62[1]=='' and c62[2] is False and 'Solicitud especial' in c62[3],
       'la tarjeta de la jornada dice quién lo solicita; el filtro «Origen» no existe y «Solicitud especial» está en el de Programa: %s' % c62[3])
    pg62.evaluate("document.getElementById('jornada-mas-filtros').open = true")
    pg62.select_option('#jornada-programa','p-solicitud'); pg62.wait_for_timeout(900)
    d62=pg62.evaluate("([p, n]) => [SRP.jornadas.lista.some(j => j.id === p), SRP.jornadas.lista.some(j => j.id === n), document.getElementById('jornada-fichas').textContent]", [j62, jp62])
    ok(d62[0] and not d62[1] and 'Programa: Solicitud especial' in d62[2],'las solicitudes se filtran con Programa, con su ficha: %s' % d62[2])
    pg62.click('#jornada-quitar'); pg62.wait_for_timeout(800)
    # La ficha lo dice y «Editar jornada» lo corrige
    pg62.evaluate("async (id) => { await SRP.jornadas.abrir(id); }", j62); pg62.wait_for_timeout(1200)
    s62=pg62.inner_text('#jornada-sub')
    ok('solicita Secretaría de Obras y Servicios (SOBSE)' in s62,'la ficha de la jornada dice quién lo solicita: %s' % s62)
    pg62.click('#btn-jornada-editar'); pg62.wait_for_timeout(400)
    f62=pg62.evaluate("[!!document.getElementById('ej-origen'), document.getElementById('ej-programa').value, document.getElementById('ej-solicitud').hidden, document.getElementById('ej-solicitante').value, document.getElementById('ej-solicitud-descripcion').value]")
    pg62.select_option('#ej-solicitante','__otra'); pg62.fill('#ej-solicitante-otro','Metro'); pg62.click('#btn-ej-guardar'); pg62.wait_for_timeout(900)
    k62=pg62.evaluate("""async id => { const j = await SRP.almacen.uno('jornadas', id); const b = (await SRP.almacen.todos('bitacora')).filter(x => x.entidad_id === id && x.accion === 'EDITADO' && /^Campos/.test(x.detalle || '')).pop();
      return [j.programa_id, j.solicitante_id, j.solicitante_otro, b && b.detalle, SRP.solicitud.texto(j)]; }""", j62)
    ok(f62==[False,'p-solicitud',False,'s-sobse','Compensación por obra.\nOficio de la dependencia.'] and k62[:3]==['p-solicitud', None, 'Metro'] and 'solicitante_id' in (k62[3] or '') and k62[4]=='Solicita: Metro','«Editar jornada» trae la solicitud y la corrige a una instancia fuera del catálogo; queda en la bitácora: %s' % k62[3])
    # El reporte de la jornada
    r62=pg62.evaluate("""async ([p, n]) => { const de = async id => { const j = await SRP.almacen.uno('jornadas', id); const regs = await SRP.activa.registrosDe(j); const m = SRP.reportes.modelo(regs, j, j.fecha, j);
      const v = k => (m.identificacion.find(x => x[0] === k) || [])[1]; return [v('Programa'), v('Solicitado por'), v('Descripción de la solicitud')]; }; return [await de(p), await de(n)]; }""", [j62, jp62])
    ok(r62[0]==['Solicitud especial','Metro','Compensación por obra.\nOficio de la dependencia.'] and r62[1][0]=='Reforestación Urbana' and not r62[1][1] and not r62[1][2],'el reporte de la jornada dice el programa «Solicitud especial», quién lo solicitó y la descripción; con otro programa no aparecen: %s' % r62)
    # Indicadores: solicitudes del periodo, filtro por programa y columnas del CSV
    i62=pg62.evaluate("""async id => { const I = SRP.indicadores, d = await I.cargar(); const m = I.calcular(d, I.periodo('todo'), {}); const f = I.calcular(d, I.periodo('todo'), { programa: 'p-solicitud' }); const g = I.calcular(d, I.periodo('todo'), { programa: 'p-refor' });
      const csv = SRP.informes.texto(f).split('\\r\\n'); const j = m.jornadas.find(x => x.id === id);
      return [m.cifras.jornadas, m.cifras.arboles, m.solicitudes.jornadas, m.solicitudes.arboles, m.solicitudes.solicitantes.map(x => [x.solicitante, x.jornadas, x.arboles]), f.cifras.jornadas, f.cifras.arboles, g.cifras.jornadas, g.cifras.arboles, g.solicitudes.jornadas,
        csv[0].endsWith('"Quién lo solicita","Descripción de la solicitud"') && !csv[0].includes('Origen de la jornada'), csv[1].includes('"Solicitud especial"') && csv[1].includes('"Metro","Compensación por obra.'), j && j.solicitante,
        m.porPrograma.map(x => [x.clave, x.arboles])]; }""", j62)
    ok(i62[:4]==[2,3,1,2] and i62[4]==[['Metro',1,2]] and i62[5:10]==[1,2,1,1,0] and i62[10] and i62[11] and i62[12]=='Metro' and sorted(i62[13])==[['Reforestación Urbana',1],['Solicitud especial',2]],'los indicadores cuentan las solicitudes por solicitante y como programa; el CSV lleva quién lo solicita y la descripción, sin origen: %s' % i62[:10])
    pg62.evaluate("SRP.app.mostrarVista('supervision')"); pg62.wait_for_timeout(1500)
    abrir_sup(pg62)
    pg62.evaluate("() => { SRP.supervision.periodo = SRP.indicadores.periodo('todo'); SRP.supervision.pintar(); }"); pg62.wait_for_timeout(900)
    U62="[(document.getElementById('sup-t-solicitudes') || {}).textContent || '', (document.querySelector('.sup-solicitudes-lema') || {}).textContent || '', !!document.getElementById('sup-origen'), [...document.getElementById('sup-programa').options].map(o => o.value)]"
    u62=pg62.evaluate(U62)
    ok(u62[0]=='' and u62[2] is False and 'p-solicitud' in u62[3],'«Mi avance» del cabo no trae el apartado «Solicitudes» ni el filtro «Origen»; las filtra con Programa: %s' % u62[3])
    # Quien supervisa sí lo ve
    def como62(uid):
        pg62.evaluate("id => SRP.sesion.iniciar(SRP.ref.usuarioPorId[id])", uid); pg62.reload(); pg62.wait_for_timeout(1800)
        pg62.evaluate("SRP.app.mostrarVista('supervision')"); pg62.wait_for_timeout(1500)
        abrir_sup(pg62)
        pg62.evaluate("() => { SRP.supervision.periodo = SRP.indicadores.periodo('todo'); SRP.supervision.pintar(); }"); pg62.wait_for_timeout(900)
    como62('u-coord-1')
    u62=pg62.evaluate(U62)
    ok('Solicitudes' in u62[0] and '1 de 2 jornadas y 2 de 3 árboles (67 %)' in u62[1],'Supervisión muestra el apartado «Solicitudes»: %s' % u62[1])
    pg62.evaluate("document.getElementById('sup-filtros').open = true")
    pg62.select_option('#sup-programa','p-refor'); pg62.wait_for_timeout(900)
    w62=pg62.evaluate("[!!document.querySelector('.sup-solicitudes-lema'), document.getElementById('sup-fichas').textContent, SRP.supervision.modelo.cifras.arboles]")
    ok(w62[0]==False and 'Programa: Reforestación Urbana' in w62[1] and w62[2]==1,'con otro programa en el filtro, el apartado de solicitudes no aparece: %s' % w62)
    como62('u-cabo-1')
    # Un solicitante que aparece en una jornada cuenta como usado; cambiar de programa vacía los datos de la solicitud
    y62=pg62.evaluate("""async id => { const j = await SRP.almacen.uno('jornadas', id); await SRP.almacen.guardarConBitacora('jornadas', Object.assign({}, j, { solicitante_id: 's-sobse', solicitante_otro: '' }), null);
      const u = (await SRP.ref.usosDe('catalogos'))['s-sobse']; return u && u.jornadas; }""", j62)
    pg62.evaluate("SRP.app.mostrarVista('jornadas')"); pg62.wait_for_timeout(1200)
    pg62.evaluate("async (id) => { await SRP.jornadas.abrir(id); }", j62); pg62.wait_for_timeout(1200)
    pg62.click('#btn-jornada-editar'); pg62.wait_for_timeout(400)
    pg62.select_option('#ej-programa','p-refor'); pg62.wait_for_timeout(150); oe62=pg62.is_hidden('#ej-solicitud')
    pg62.click('#btn-ej-guardar'); pg62.wait_for_timeout(900)
    z62=pg62.evaluate("async id => { const j = await SRP.almacen.uno('jornadas', id); const a = (await SRP.almacen.todos('plantaciones')).filter(r => r.jornada_id === id).map(r => r.programa_id); return [j.programa_id, j.solicitante_id, j.solicitante_otro, j.solicitud_descripcion, a]; }", j62)
    ok(y62==1 and oe62 and z62==['p-refor', None, '', '', ['p-refor','p-refor']],'el solicitante de una jornada cuenta como usado; al pasar la jornada a otro programa, los datos de la solicitud se vacían y sus árboles toman el programa nuevo: %s' % z62)
    # «Solicitud especial» no se carga por archivo: no trae quién lo solicita
    cg62=pg62.evaluate("SRP.CONFIG.PROGRAMA_SOLICITUD")
    ok(cg62=='p-solicitud' and pg62.evaluate("SRP.ref.catalogoPorId['p-solicitud'].nombre")=='Solicitud especial','«Solicitud especial» es un valor del catálogo de programas, que el sistema reconoce por su identificador')
    ok(not err62,'sin errores en consola: %s' % err62[:2])
    ctx62.close()

    # ---------- ctx63: sin conexión: versión nueva sin quedarse a medias, indicador de pendientes, borrador del árbol y botón «atrás» ----------
    raiz63 = _tf.mkdtemp()
    for _n in ['index.html', 'sw.js', 'manifest.webmanifest']: _sh.copy(os.path.join(_app, _n), raiz63)
    for _d in ['js', 'css', 'vendor', 'assets']: _enlazar(os.path.join(_app, _d), os.path.join(raiz63, _d))
    estado63 = {'cortar': False}
    class _H63(_hs.SimpleHTTPRequestHandler):
        def do_GET(self):
            # La versión nueva «no termina de bajar»: su capa de colonias responde con error
            if estado63['cortar'] and 'capa-colonias.js' in self.path and 'v=9.9.9' in self.path: self.send_error(503); return
            super().do_GET()
        def log_message(self, *a): pass
    srv63 = _hs.ThreadingHTTPServer(('127.0.0.1', 8094), _ft.partial(_H63, directory=raiz63))
    _th.Thread(target=srv63.serve_forever, daemon=True).start()
    B63 = 'http://127.0.0.1:8094/'
    ctx63 = b.new_context(viewport={'width':390,'height':844}, geolocation={'latitude':19.432,'longitude':-99.133,'accuracy':5}, permissions=['geolocation'])
    pg63 = ctx63.new_page(); err63 = []
    pg63.on('pageerror', lambda e: err63.append(str(e))); pg63.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and '503' not in m.text and err63.append(m.text))
    pg63.goto(B63); pg63.wait_for_timeout(1500)
    ok(esperar(pg63, "!!(navigator.serviceWorker && navigator.serviceWorker.controller)", 20000), 'la copia queda con su service worker')
    c63 = pg63.evaluate("(async () => { const ks = await caches.keys(); const c = await (await caches.open(ks[0])).keys(); return c.map(x => x.url); })()")
    ok(all(any(i in u for u in c63) for i in ['icono-192.png', 'icono-512.png', 'icono-512-maskable.png']), 'los iconos de instalación quedan guardados para abrir sin señal')
    pg63.fill('#acceso-correo', 'cabo@ejemplo.local'); pg63.fill('#acceso-clave', 'x'); pg63.click('#form-acceso button[type=submit]'); pg63.wait_for_timeout(900)
    iniciar_jornada(pg63, 'Jornada sin señal 63')
    def arbol63(lat):
        ctx63.set_geolocation({'latitude': lat, 'longitude': -99.133, 'accuracy': 5})
        pg63.click('#btn-ubicacion'); pg63.wait_for_timeout(900)
        pg63.fill('#campo-especie', 'fres'); pg63.wait_for_timeout(200); pg63.dispatch_event('.combo-opcion[data-id="ESP-0029"]', 'mousedown'); pg63.wait_for_timeout(150)
        pg63.click('#form-plantacion button[type=submit]'); pg63.wait_for_timeout(1200)
        if pg63.is_visible('#dlg-resumen'): pg63.click('#btn-resumen-guardar'); pg63.wait_for_timeout(700)
    # El indicador cuenta lo pendiente también sin señal
    ctx63.set_offline(True); pg63.wait_for_timeout(400)
    arbol63(19.4320); arbol63(19.4323)
    ind63 = pg63.inner_text('#conexion').replace('\n', ' ')
    ok('Sin conexión' in ind63 and '2' in ind63 and 'Al día' not in ind63 and '2 registros por enviar' in pg63.get_attribute('#conexion', 'aria-label'),
       'sin señal, el indicador dice cuántos registros esperan envío: «%s»' % ind63)
    # El árbol a medias vuelve tras recargar
    ctx63.set_geolocation({'latitude': 19.4326, 'longitude': -99.1334, 'accuracy': 5})
    pg63.click('#btn-ubicacion'); pg63.wait_for_timeout(900)
    pg63.fill('#campo-especie', 'fres'); pg63.wait_for_timeout(200); pg63.dispatch_event('.combo-opcion[data-id="ESP-0029"]', 'mousedown'); pg63.wait_for_timeout(150)
    pg63.fill('#campo-comentarios', 'árbol a medias'); pg63.set_input_files('#foto-archivo', sal('arbol.jpg')); pg63.wait_for_timeout(900)
    pg63.reload()
    esperar(pg63, "!!SRP.formulario.estado.foto && /recuperó/.test(document.getElementById('aviso').innerText)", 15000)
    m63 = pg63.evaluate("[SRP.mapa.lat, SRP.formulario.estado.especieId, document.getElementById('campo-comentarios').value, !!SRP.formulario.estado.foto, document.getElementById('aviso').innerText.slice(0, 40)]")
    ok(m63[:4] == [19.4326, 'ESP-0029', 'árbol a medias', True] and 'recuperó' in m63[4], 'tras recargar sin señal, el árbol a medias vuelve con punto, especie, comentario y fotografía, y se avisa: %s' % m63)
    n63 = pg63.evaluate("(async () => (await SRP.almacen.todos('plantaciones')).length)()")
    pg63.click('#form-plantacion button[type=submit]'); pg63.wait_for_timeout(1200)
    if pg63.is_visible('#dlg-resumen'): pg63.click('#btn-resumen-guardar'); pg63.wait_for_timeout(700)
    ok(pg63.evaluate("(async () => (await SRP.almacen.todos('plantaciones')).length)()") == n63 + 1 and pg63.evaluate("localStorage.getItem(SRP.formulario.CLAVE_BORRADOR)") is None, 'al guardarlo se borra el borrador')
    pg63.click('#btn-ubicacion'); pg63.wait_for_timeout(900); pg63.fill('#campo-comentarios', 'se descarta')
    pg63.click('.pestana[data-vista=jornadas]'); pg63.wait_for_timeout(300); pg63.click('#btn-confirmar-si'); pg63.wait_for_timeout(400)
    ok(pg63.evaluate("localStorage.getItem(SRP.formulario.CLAVE_BORRADOR)") is None, 'descartar el árbol al cambiar de sección borra el borrador')
    # El botón «atrás» del navegador
    pg63.evaluate("SRP.app.mostrarVista('registros')"); pg63.wait_for_timeout(400)
    pg63.go_back(); pg63.wait_for_timeout(500); v63a = pg63.evaluate("SRP.app.vista")
    pg63.go_forward(); pg63.wait_for_timeout(500); v63b = pg63.evaluate("SRP.app.vista")
    ok([v63a, v63b] == ['jornadas', 'registros'] and pg63.url.startswith(B63), '«atrás» y «adelante» del navegador cambian de sección sin salir de la aplicación: %s' % [v63a, v63b])
    pg63.evaluate("SRP.app.mostrarVista('registrar')"); pg63.wait_for_timeout(500); pg63.click('#btn-ubicacion'); pg63.wait_for_timeout(900)
    pg63.go_back(); pg63.wait_for_timeout(500)
    ok(pg63.evaluate("SRP.app.vista") == 'registrar' and pg63.evaluate("SRP.mapa.lat") is not None and 'Guarde el árbol' in pg63.inner_text('#aviso'), 'con un árbol a medias, «atrás» no saca de «Nuevo registro» y lo dice')
    pg63.evaluate("SRP.formulario.limpiar()")
    pg63.click('#conexion'); pg63.wait_for_timeout(300); pg63.go_back(); pg63.wait_for_timeout(400)
    ok(pg63.evaluate("!document.querySelector('dialog[open]')") and pg63.evaluate("SRP.app.vista") == 'registrar', 'con una ventana abierta, «atrás» la cierra')
    # Dos avisos seguidos de que volvió la señal no envían dos veces
    ctx63.set_offline(False); pg63.evaluate("window.dispatchEvent(new Event('online'))"); pg63.wait_for_timeout(3500)
    f63 = pg63.evaluate("(async () => (await SRP.almacen.todos('plantaciones')).map(r => r.folio))()")
    ok(all(f63) and sorted(int(x[-5:]) for x in f63) == list(range(1, len(f63) + 1)), 'al volver la señal cada árbol recibe un solo folio, consecutivo: %s' % sorted(f63))
    # Una versión nueva que no termina de bajar no deja el teléfono sin aplicación
    v63 = pg63.evaluate("SRP.CONFIG.VERSION")
    _i63 = os.path.join(raiz63, 'index.html'); _t63 = open(_i63, encoding='utf-8').read()
    open(_i63, 'w', encoding='utf-8').write(_t63.replace('?v=' + v63, '?v=9.9.9'))
    estado63['cortar'] = True
    pg63.reload(); pg63.wait_for_timeout(5000)
    a63 = pg63.evaluate("[typeof SRP !== 'undefined' && SRP.CONFIG.VERSION, typeof SRP !== 'undefined' && !!SRP.almacen.db]")
    ok(a63 == [v63, True], 'si la versión nueva no termina de bajar, se sigue abriendo la anterior completa: %s' % a63)
    pg63.reload(); pg63.wait_for_timeout(4000)
    ok(pg63.evaluate("SRP.CONFIG.VERSION") == v63 and pg63.is_visible('#vista-registrar'), 'y así en cada recarga')
    estado63['cortar'] = False
    pg63.reload(); pg63.wait_for_timeout(9000)
    d63 = pg63.evaluate("(async () => [SRP.CONFIG.VERSION, await caches.keys(), (await SRP.almacen.todos('plantaciones')).length, [...document.querySelectorAll('script[src]')].filter(e => !e.src.includes('v=9.9.9')).length])()")
    ok(d63 == ['9.9.9', ['srp-9.9.9'], len(f63), 0], 'cuando la versión nueva queda completa se aplica sola, sin mezclar archivos y con los registros intactos: %s' % d63)
    ok(pg63.evaluate("SRP.conexion.actualizada") == {'de': v63, 'a': '9.9.9'}, 'y al recargar sola dice «Se actualizó a la versión …»: %s' % pg63.evaluate("SRP.conexion.actualizada"))
    pg63.reload(); pg63.wait_for_timeout(2500)
    ok(pg63.evaluate("SRP.conexion.actualizada") is None, 'el aviso sale una sola vez: al volver a abrir ya no')
    ok(not err63, 'sin errores en consola: %s' % err63[:2])
    ctx63.close(); srv63.shutdown(); _desenlazar(raiz63); _sh.rmtree(raiz63, ignore_errors=True)

    # ---------- ctx64: lo que se descarga: tabla sin fórmulas, letra del sistema en el PDF, totales que suman y eliminados por día local ----------
    from pypdf import PdfReader as _Pdf64
    ctx64 = b.new_context(viewport={'width':1280,'height':900}, timezone_id='America/Mexico_City', geolocation={'latitude':19.4326,'longitude':-99.1332,'accuracy':5}, permissions=['geolocation'], accept_downloads=True)
    pg64 = ctx64.new_page(); err64 = []
    pg64.on('pageerror', lambda e: err64.append(str(e))); pg64.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err64.append(m.text))
    pg64.goto(BASE); pg64.wait_for_timeout(1200)
    pg64.select_option('#sel-usuario-prueba', 'u-cabo-1'); pg64.click('#btn-entrar-prueba'); pg64.wait_for_timeout(900)
    hoy64 = pg64.evaluate("SRP.util.fechaHoy()")
    antes64 = pg64.evaluate("SRP.indicadores.sumarDias(SRP.util.fechaHoy(), -40)")
    # Una jornada que empezó hace cuarenta días y hoy planta otro árbol; su nombre empieza como una fórmula
    iniciar_jornada(pg64, '=1+1 Jacarandā', antes64)
    def arbol64(lat, hoy):
        ctx64.set_geolocation({'latitude': lat, 'longitude': -99.1332, 'accuracy': 5})
        pg64.click('#btn-ubicacion'); pg64.wait_for_timeout(900)
        pg64.fill('#campo-especie', 'fres'); pg64.wait_for_timeout(200); pg64.dispatch_event('.combo-opcion[data-id="ESP-0029"]', 'mousedown'); pg64.wait_for_timeout(150)
        if hoy: pg64.evaluate("document.getElementById('btn-fecha-hoy').click()"); pg64.wait_for_timeout(150)
        pg64.click('#form-plantacion button[type=submit]'); pg64.wait_for_timeout(800)
        if pg64.is_visible('#dlg-confirmar'): pg64.click('#btn-confirmar-si'); pg64.wait_for_timeout(800)
        if pg64.is_visible('#dlg-resumen'): pg64.click('#btn-resumen-guardar'); pg64.wait_for_timeout(600)
    arbol64(19.4326, False); arbol64(19.4329, True)
    pg64.click('#btn-jornada-cerrar'); pg64.wait_for_timeout(300); pg64.click('#btn-confirmar-si'); pg64.wait_for_timeout(1200)
    f64 = pg64.evaluate("(async () => (await SRP.almacen.todos('plantaciones')).map(r => r.fecha_plantacion).sort())()")
    pg64.click('.pestana[data-vista=supervision]'); pg64.wait_for_timeout(900)
    abrir_sup(pg64)
    pg64.evaluate("(h) => { SRP.supervision.periodo = SRP.indicadores.periodo('rango', h, h); SRP.supervision.pintar(); }", hoy64); pg64.wait_for_timeout(600)
    m64 = pg64.evaluate("(() => { const m = SRP.supervision.modelo; return [m.cifras.jornadas, m.cifras.arboles, m.serie.casillas.reduce((s, c) => s + c.jornadas, 0), m.serie.casillas.reduce((s, c) => s + c.arboles, 0)]; })()")
    ok(f64 == [antes64, hoy64] and m64 == [1, 1, 1, 1], 'una jornada de varios días cuenta en la casilla del día en que plantó: la columna de jornadas suma el total: %s' % m64)
    c64 = pg64.evaluate("SRP.informes.texto(SRP.supervision.modelo).split('\\r\\n')[1]")
    ok('"\'=1+1 Jacarandā"' in c64 and ',"-99.' in c64, 'en la tabla CSV un nombre que empieza con «=» lleva apóstrofo y no se calcula; la longitud sigue siendo una cifra: %s' % c64[25:60])
    k64 = pg64.evaluate("['=A1', '+1', '-x', '@s', '\\tq', '-99.13', '-5', 'x=1', ''].map(v => SRP.informes.texto({ detalle: [{ folio: v }] }).split('\\r\\n')[1].split(',')[0])")
    ok(k64 == ['"\'=A1"', '"\'+1"', '"\'-x"', '"\'@s"', '"\'\tq"', '"-99.13"', '"-5"', '"x=1"', '""'], 'y lo mismo con «+», «-», «@» y tabulador, sin tocar las cifras negativas: %s' % k64)
    def pdf64(ruta, clic):
        with pg64.expect_download() as d: clic()
        d.value.save_as(ruta); rd = _Pdf64(ruta)
        emb = sorted({(x.idnum, str(x.get_object().get('/BaseFont'))) for pag in rd.pages for x in (pag['/Resources'].get('/Font') or {}).values() if '/DescendantFonts' in x.get_object()})
        return ' '.join(' '.join((pag.extract_text() or '') for pag in rd.pages).split()), emb, os.path.getsize(ruta)
    t64, e64, p64 = pdf64(sal('informe_b150.pdf'), lambda: pg64.click('#btn-sup-pdf'))
    ok(len(e64) == 3 and all('Roboto' in x[1] for x in e64) and '=1+1 Jacarandā' in t64 and p64 < 200000,
       'el informe en PDF lleva Roboto incrustada y escribe bien una letra con macrón: %s, %d KB' % ([x[1] for x in e64], p64 // 1024))
    ok(re.search(r'Generado el \d{2}-[A-Z]{3}-\d{4}, \d{2}:\d{2} h', t64) is not None and 'Árboles por jornada 1 ' in t64, 'el sello lleva la fecha como en todo el sistema y la hora de 24 horas: %s' % re.findall(r'Generado el [^P]{0,24}', t64)[:1])
    reporte_de(pg64, 'Jacarandā')
    pg64.click('#btn-cierre-previa') if pg64.locator('#btn-cierre-previa').count() else pg64.click('#form-cierre button[type=submit]')
    pg64.wait_for_timeout(1500)
    r64, er64, pr64 = pdf64(sal('reporte_b150.pdf'), lambda: pg64.click('#btn-previa-generar'))
    ok(len(er64) == 3 and '=1+1 Jacarandā' in r64 and pr64 < 250000, 'y el reporte de la jornada también: %d KB' % (pr64 // 1024))
    pg64.wait_for_timeout(600)
    # Lo eliminado a las once y media de la noche es del día en que se eliminó, no del siguiente
    d64 = pg64.evaluate("""(() => { const I = SRP.indicadores, hoy = SRP.util.fechaHoy(), yo = SRP.sesion.usuario.id;
      const tarde = I.aFecha(hoy); tarde.setHours(23, 30);
      const j = { id: 'j64', fecha: hoy, estatus: 'cerrada', nombre: 'J', cabo_id: yo, dato: {}, registros: [] };
      const e = { id: 'a64', jornada_id: 'j64', cabo_id: yo, fecha_plantacion: hoy, fecha_ultima_edicion: tarde.toISOString() };
      const de = p => I.calcular({ jornadas: [j], eliminados: [e], ediciones: [], cabos: [] }, p, {}).trazabilidad.eliminados;
      return [tarde.toISOString().slice(0, 10) !== hoy, de(I.periodo('rango', hoy, hoy)), de(I.periodo('rango', I.sumarDias(hoy, 1), I.sumarDias(hoy, 1)))]; })()""")
    ok(d64 == [True, 1, 0], 'un árbol eliminado de noche cuenta en su día local, igual que las ediciones: %s' % d64)
    ok(not err64, 'sin errores en consola: %s' % err64[:2])
    ctx64.close()

    # ---------- ctx65: una sola jornada con dos toques, el reporte cuenta al entregarse y caduca si la jornada cambia, sustituir pregunta antes de reabrir ----------
    ctx65 = b.new_context(viewport={'width':1280,'height':900}, timezone_id='America/Mexico_City', geolocation={'latitude':19.4326,'longitude':-99.1332,'accuracy':5}, permissions=['geolocation'], accept_downloads=True)
    pg65 = ctx65.new_page(); err65 = []
    pg65.on('pageerror', lambda e: err65.append(str(e))); pg65.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err65.append(m.text))
    pg65.goto(BASE); pg65.wait_for_timeout(1200)
    pg65.select_option('#sel-usuario-prueba', 'u-cabo-1'); pg65.click('#btn-entrar-prueba'); pg65.wait_for_timeout(900)
    J65 = "(async () => (await SRP.almacen.todos('jornadas')).map(j => [j.nombre, j.estatus, !!j.reporte_en]))()"
    pg65.fill('#ini-nombre', 'Doble toque B151'); pg65.fill('#ini-fecha', HOY); pg65.select_option('#ini-programa', 'p-refor'); pg65.fill('#ini-meta', '10')
    pg65.evaluate("(() => { document.getElementById('ini-coord-lat').value = '19.432600'; document.getElementById('ini-coord-lng').value = '99.133200'; SRP.activa.aplicarCoordenadas(); })()")
    pg65.evaluate("(() => { const f = document.getElementById('form-iniciar-jornada'); f.requestSubmit(); f.requestSubmit(); })()")
    esperar(pg65, "!!SRP.activa.jornada && !document.getElementById('btn-ubicacion').disabled", 5000); pg65.wait_for_timeout(500)
    ok(pg65.evaluate(J65) == [['Doble toque B151', 'abierta', False]], 'dos toques seguidos en «Iniciar jornada» inician una sola jornada: %s' % pg65.evaluate(J65))
    def arbol65(lat):
        ctx65.set_geolocation({'latitude': lat, 'longitude': -99.1332, 'accuracy': 5})
        previo = pg65.evaluate("SRP.formulario.estado.ultimoGuardado")
        pg65.click('#btn-ubicacion'); pg65.wait_for_timeout(900)
        if not pg65.evaluate("!!SRP.formulario.estado.especieId"):
            pg65.fill('#campo-especie', 'fres'); pg65.wait_for_timeout(200); pg65.dispatch_event('.combo-opcion[data-id="ESP-0029"]', 'mousedown'); pg65.wait_for_timeout(150)
        pg65.click('#form-plantacion button[type=submit]')
        for _ in range(60):
            pg65.wait_for_timeout(150)
            if pg65.is_visible('#dlg-resumen'): pg65.click('#btn-resumen-guardar'); esperar(pg65, "!document.getElementById('dlg-resumen').open", 6000); continue
            if pg65.evaluate("p => SRP.formulario.estado.ultimoGuardado !== p && !document.querySelector('dialog[open]')", previo): break
        pg65.wait_for_timeout(300)
        return pg65.evaluate("SRP.formulario.estado.ultimoGuardado")
    a65 = arbol65(19.4326); b65 = arbol65(19.4329)
    pg65.click('#btn-jornada-cerrar'); pg65.wait_for_timeout(300); pg65.click('#btn-confirmar-si'); pg65.wait_for_timeout(1200)
    # La vista previa no es el reporte: cuenta cuando el PDF se entrega
    reporte_de(pg65, 'Doble toque B151')
    pg65.click('#btn-cierre-previa') if pg65.locator('#btn-cierre-previa').count() else pg65.click('#form-cierre button[type=submit]')
    esperar(pg65, "document.getElementById('dlg-previa').open", 6000); pg65.wait_for_timeout(600)
    ok(pg65.evaluate(J65) == [['Doble toque B151', 'cerrada', False]], 'abrir la vista previa no da el reporte por generado')
    with pg65.expect_download() as d65: pg65.click('#btn-previa-generar')
    esperar(pg65, "(async () => !!(await SRP.almacen.todos('jornadas'))[0].reporte_en)()", 6000); pg65.wait_for_timeout(500)
    ok(pg65.evaluate(J65) == [['Doble toque B151', 'cerrada', True]], 'al entregar el PDF el reporte queda generado')
    # Si la jornada cambia después, el reporte deja de estar vigente
    pg65.evaluate("async id => { await SRP.registros.eliminar(await SRP.almacen.uno('plantaciones', id)); }", b65); pg65.wait_for_timeout(600)
    bit65 = pg65.evaluate("(async () => (await SRP.almacen.todos('bitacora')).map(x => x.detalle || '').filter(t => /reporte/i.test(t)))()")
    ok(pg65.evaluate(J65) == [['Doble toque B151', 'cerrada', False]] and 'Reporte generado' in bit65 and any('deja de estar vigente: se eliminó un árbol' in t for t in bit65),
       'eliminar un árbol de una jornada con reporte lo deja sin vigencia, con constancia en la bitácora: %s' % bit65)
    pg65.evaluate("async () => { const j = (await SRP.almacen.todos('jornadas'))[0]; j.reporte_en = new Date().toISOString(); await SRP.almacen.guardarConBitacora('jornadas', j, null); }"); pg65.wait_for_timeout(200)
    # Sustituir un árbol de una jornada cerrada: se pregunta antes de reabrirla y vuelve a cerrarse
    def sustituir65():
        pg65.evaluate("async id => { await SRP.registros.sustituir(await SRP.almacen.uno('plantaciones', id)); }", a65); pg65.wait_for_timeout(500)
        pg65.locator('#sustituir-motivos .chip').first.click(); pg65.wait_for_timeout(150)
        pg65.evaluate("(() => { SRP.registros.seguirSustitucion(); })()"); esperar(pg65, "document.getElementById('dlg-confirmar').open", 5000); pg65.wait_for_timeout(200)
    sustituir65()
    t65 = pg65.inner_text('#dlg-confirmar')
    ok('Jornada cerrada' in t65 and '¿Reabrir «Doble toque B151» para registrar el sustituto?' in t65 and 'reporte deja de estar vigente' in t65 and pg65.evaluate(J65) == [['Doble toque B151', 'cerrada', True]],
       'sustituir un árbol de una jornada cerrada pregunta antes de reabrirla y avisa del reporte')
    pg65.click('#btn-confirmar-no'); pg65.wait_for_timeout(500)
    ok(pg65.evaluate(J65) == [['Doble toque B151', 'cerrada', True]] and pg65.evaluate("SRP.app.vista") != 'registrar', 'si se cancela la pregunta, la jornada sigue cerrada y con su reporte')
    sustituir65(); pg65.click('#btn-confirmar-si'); esperar(pg65, "SRP.app.vista === 'registrar'", 5000); pg65.wait_for_timeout(500)
    ok(pg65.evaluate(J65) == [['Doble toque B151', 'abierta', False]], 'al aceptar se reabre para registrar el sustituto y el reporte deja de contar')
    pg65.click('#btn-cancelar-edicion'); pg65.wait_for_timeout(900)
    ok(pg65.evaluate(J65) == [['Doble toque B151', 'cerrada', False]] and 'volvió a cerrarse' in pg65.inner_text('#aviso'), 'al cancelar la sustitución la jornada vuelve a cerrarse: %s' % pg65.inner_text('#aviso')[:60])
    sustituir65(); pg65.click('#btn-confirmar-si'); esperar(pg65, "SRP.app.vista === 'registrar'", 5000); pg65.wait_for_timeout(500)
    ctx65.set_geolocation({'latitude': 19.4321, 'longitude': -99.1331, 'accuracy': 5})
    pg65.click('#especies-recientes .chip-misma'); pg65.wait_for_timeout(150)
    pg65.click('#btn-ubicacion'); pg65.wait_for_timeout(1000); pg65.click('#form-plantacion button[type=submit]')
    for _ in range(40):
        pg65.wait_for_timeout(150)
        if pg65.is_visible('#dlg-resumen'): pg65.click('#btn-resumen-guardar'); esperar(pg65, "!document.getElementById('dlg-resumen').open", 6000); continue
        if pg65.evaluate("SRP.app.vista") != 'registrar': break
    pg65.wait_for_timeout(600)
    e65 = pg65.evaluate("(async () => (await SRP.almacen.todos('plantaciones')).map(r => r.estatus).sort())()")
    ok(pg65.evaluate(J65) == [['Doble toque B151', 'cerrada', False]] and e65 == ['activo', 'eliminado', 'sustituido'] and 'volvió a cerrarse' in pg65.inner_text('#aviso'),
       'al guardar el sustituto la jornada vuelve a cerrarse y pide generar de nuevo el reporte: %s' % e65)
    ok(not err65, 'sin errores en consola: %s' % err65[:2])
    ctx65.close()

    # ---------- ctx66: fecha máxima al día, mapas de Supervisión con sus controles al alcance, indicador fácil de tocar ----------
    ctx66 = b.new_context(viewport={'width':390,'height':844}, timezone_id='America/Mexico_City', geolocation={'latitude':19.4326,'longitude':-99.1332,'accuracy':5}, permissions=['geolocation'])
    pg66 = ctx66.new_page(); err66 = []
    pg66.on('pageerror', lambda e: err66.append(str(e))); pg66.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err66.append(m.text))
    pg66.goto(BASE); pg66.wait_for_timeout(1200)
    pg66.select_option('#sel-usuario-prueba', 'u-cabo-1'); pg66.click('#btn-entrar-prueba'); pg66.wait_for_timeout(900)
    # La aplicación quedó abierta desde ayer: el calendario de la jornada deja elegir hoy
    m66 = pg66.evaluate("(() => { const c = document.getElementById('ini-fecha'); c.max = SRP.indicadores.sumarDias(SRP.util.fechaHoy(), -1); SRP.activa.mostrarInicio(true); return [c.max, SRP.util.fechaHoy()]; })()")
    ok(m66[0] == m66[1], 'al mostrar «Iniciar jornada» la fecha máxima es la de hoy, aunque la aplicación lleve abierta desde ayer: %s' % m66)
    t66 = pg66.evaluate("(() => { const c = document.getElementById('conexion'), r = c.getBoundingClientRect(), d = getComputedStyle(c, '::after'); return [Math.round(r.height), Math.round(parseFloat(d.height)), d.position]; })()")
    ok(t66[0] <= 36 and t66[1] >= 44 and t66[2] == 'absolute', 'el indicador de conexión se ve igual y se toca en 44 px o más de alto: %s' % t66)
    iniciar_jornada(pg66, 'Mapas B152'); registrar(pg66, 'fres', 'ESP-0029')
    pg66.click('#btn-jornada-cerrar'); pg66.wait_for_timeout(300); pg66.click('#btn-confirmar-si'); pg66.wait_for_timeout(1200)
    pg66.click('.pestana[data-vista=supervision]'); abrir_sup(pg66); esperar(pg66, "!!document.querySelector('#sup-mapa .leaflet-container, #sup-mapa.leaflet-container')", 8000); pg66.wait_for_timeout(600)
    a66 = pg66.evaluate("[...document.querySelectorAll('.sup-mapa')].map(m => [m.getAttribute('role'), /tabla de al lado/.test(m.getAttribute('aria-label') || ''), m.querySelectorAll('a[href], button, [tabindex]').length > 0])")
    ok(len(a66) >= 1 and all(x == ['group', True, True] for x in a66), 'los mapas de Supervisión no se declaran imagen: sus controles se alcanzan y la etiqueta remite a la tabla: %s' % a66)
    ok(not err66, 'sin errores en consola: %s' % err66[:2])
    ctx66.close()

    # ---------- ctx67: catálogo de solicitantes, aparte del de instituciones ----------
    ctx67 = b.new_context(viewport={'width':390,'height':844}, timezone_id='America/Mexico_City', geolocation={'latitude':19.357,'longitude':-99.06,'accuracy':5}, permissions=['geolocation'])
    pg67 = ctx67.new_page(); err67 = []
    pg67.on('pageerror', lambda e: err67.append(str(e))); pg67.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err67.append(m.text))
    pg67.goto(BASE); pg67.wait_for_timeout(1300)
    pg67.select_option('#sel-usuario-prueba','u-admin-1'); pg67.click('#btn-entrar-prueba'); pg67.wait_for_timeout(800)
    # De arranque: las 16 alcaldías sin la palabra, tres dependencias y diputadas y diputados
    s67 = pg67.evaluate("""() => { const l = SRP.ref.deTipo('solicitante', false), de = t => l.filter(s => s.tipo_solicitante === t).map(s => s.nombre);
      return { n: l.length, alc: de('Alcaldía').length, sinPalabra: l.every(s => !/^Alcald/i.test(s.nombre)), dep: de('Dependencia de gobierno'), con: de('Congreso'),
        ids: ['s-alc-09003', 's-sobse', 's-segiagua', 's-jefatura', 's-diputados'].every(id => (SRP.ref.catalogoPorId[id] || {}).tipo === 'solicitante'), orgs: SRP.ref.deTipo('organizacion', false).length,
        dominio: SRP.ESQUEMA.dominios.tipo_solicitante.join('|') === SRP.ref.TIPOS_SOLICITANTE.join('|') }; }""")
    ok(s67 == {'n':21,'alc':16,'sinPalabra':True,'dep':['Jefatura de Gobierno','Oficina de la Secretaría','Secretaría de Gestión Integral del Agua (SEGIAGUA)','Secretaría de Obras y Servicios (SOBSE)'],'con':['Diputadas y diputados'],'ids':True,'orgs':21,'dominio':True},
       'los solicitantes de arranque son las 16 alcaldías sin la palabra «Alcaldía», la Oficina de la Secretaría, SOBSE, SEGIAGUA, Jefatura de Gobierno y Diputadas y diputados; las instituciones no cambian: %s' % s67)
    # Catálogos › Solicitantes: su pestaña, buscador, tipo y lista agrupada
    pg67.evaluate("SRP.app.mostrarVista('catalogos')"); pg67.wait_for_timeout(500)
    pg67.click('#cat-tipos .chip[data-tipo=solicitante]'); pg67.wait_for_timeout(500)
    t67 = pg67.evaluate("""() => { const T = SRP.ref.TIPOS_SOLICITANTE, filas = [...document.querySelectorAll('#tabla-catalogo tbody tr')], idx = filas.map(tr => T.indexOf(SRP.ref.catalogoPorId[tr.dataset.id].tipo_solicitante));
      const t = id => document.getElementById(id).textContent.trim();
      return [t('cat-cuenta'), t('btn-cat-agregar'), !document.getElementById('cat-nota-sol').hidden, document.getElementById('cat-nota-org').hidden, t('cat-buscar-etiqueta'), t('cat-filtro-tipo-etiqueta'),
        idx.join() === idx.slice().sort((a, b) => a - b).join(), filas[0].querySelector('.c-titulo').textContent, [...document.querySelectorAll('#tabla-catalogo thead th')].map(th => th.textContent).includes('Clave'),
        [...document.getElementById('cat-filtro-tipo').options].map(o => o.value).filter(Boolean).join('|') === T.join('|')]; }""")
    ok(t67 == ['21 solicitantes · 18 inactivos','Agregar solicitante',True,True,'Buscar solicitante','Tipo de solicitante',True,'Jefatura de Gobierno',False,True],
       'Catálogos › Solicitantes trae su nota, buscador y tipo, la lista agrupada por tipo y en orden alfabético, sin clave a la vista: %s' % t67)
    pg67.fill('#cat-buscar','izta'); pg67.wait_for_timeout(300)
    b67 = pg67.eval_on_selector_all('#tabla-catalogo tbody tr .c-titulo','l=>l.map(x=>x.innerText)')
    pg67.fill('#cat-buscar',''); pg67.select_option('#cat-filtro-tipo','Congreso'); pg67.wait_for_timeout(300)
    f67 = [pg67.eval_on_selector_all('#tabla-catalogo tbody tr .c-titulo','l=>l.map(x=>x.innerText)'), pg67.inner_text('#cat-cuenta')]
    pg67.select_option('#cat-filtro-tipo',''); pg67.wait_for_timeout(300)
    ok(b67 == ['Iztacalco','Iztapalapa'] and f67 == [['Diputadas y diputados'],'1 de 21 solicitantes · 18 inactivos'],'los solicitantes se buscan por nombre y se filtran por tipo: %s · %s' % (b67, f67))
    # Agregar: tipo de la lista y nombre único; la clave la pone el sistema
    pg67.click('#btn-cat-agregar'); pg67.wait_for_timeout(400)
    g67 = [pg67.inner_text('#dlg-catalogo-titulo'), pg67.is_hidden('#cat-clave'), pg67.is_hidden('#cat-tipo-org'), pg67.is_visible('#cat-tipo-sol'),
           pg67.eval_on_selector_all('#cat-tipo-sol option','l=>l.map(o=>o.value).filter(Boolean)')]
    pg67.fill('#cat-nombre','jefatura de gobierno'); pg67.click('#form-catalogo button[type=submit]'); pg67.wait_for_timeout(400)
    e67 = pg67.inner_text('#cat-errores') if pg67.is_visible('#cat-errores') else ''
    ok(g67 == ['Agregar solicitante', True, True, True, ['Dependencia de gobierno','Congreso','Empresa','Organización civil','Escuela','Vecinos']] and 'Ya existe un solicitante con ese nombre' in e67 and 'Elija el tipo de solicitante' in e67 and pg67.is_visible('#dlg-catalogo'),
       'al agregar un solicitante se piden nombre único y tipo, de siete; la clave no se muestra: %s' % e67.replace(chr(10),' · '))
    pg67.fill('#cat-nombre','Escuela Primaria Ejemplo'); pg67.select_option('#cat-tipo-sol','Escuela'); pg67.click('#form-catalogo button[type=submit]'); pg67.wait_for_timeout(600)
    n67 = pg67.evaluate("""async () => { const s = SRP.ref.deTipo('solicitante', false).find(x => x.nombre === 'Escuela Primaria Ejemplo'); if (!s) return null;
      const bt = (await SRP.almacen.todos('bitacora')).filter(x => x.entidad_id === s.id).map(x => x.accion + ' ' + x.entidad + ' ' + (x.detalle || ''));
      return { id: s.id, d: [s.tipo, s.clave, s.tipo_solicitante, s.activo, s.creado_por_id], bt, cuenta: document.getElementById('cat-cuenta').textContent }; }""")
    ok(pg67.is_hidden('#dlg-catalogo') and n67 and n67['d'] == ['solicitante','ESCUELA_PRIMARIA_EJEMPLO','Escuela',True,'u-admin-1'] and n67['bt'] == ['CREADO catalogo solicitante ESCUELA_PRIMARIA_EJEMPLO'] and n67['cuenta'] == '22 solicitantes · 18 inactivos',
       'el solicitante nuevo se guarda con su tipo, la clave que pone el sistema y su renglón de bitácora: %s' % (n67 and n67['d']))
    id67 = n67['id']
    # «Quién lo solicita» lo ofrece en su grupo; las instituciones no salen ahí
    # De arranque sólo se ofrecen los activos: Oficina de la Secretaría, Jefatura de Gobierno y SOBSE (y el nuevo)
    q67 = pg67.evaluate("""id => { const s = document.createElement('select'); s.innerHTML = SRP.solicitud.opciones(null); const g = [...s.querySelectorAll('optgroup')];
      return [g.map(x => x.label), [...g[0].children].map(o => o.textContent), [...s.options].some(o => o.value === id), [...s.options].some(o => /^o-/.test(o.value)), s.options[0].value, [...s.options].pop().textContent]; }""", id67)
    ok(q67 == [['Dependencia de gobierno','Escuela'], ['Oficina de la Secretaría','Jefatura de Gobierno','Secretaría de Obras y Servicios (SOBSE)'], True, False, '', 'Otra instancia'],
       '«Quién lo solicita» ofrece sólo los activos, agrupados por tipo, con el solicitante nuevo y «Otra instancia» al final; ninguna institución: %s' % q67[:2])
    # Las alcaldías, al activarse, van en su grupo en orden alfabético y sin la palabra
    qa67 = pg67.evaluate("""() => { const ids = ['s-alc-09007', 's-alc-09010']; ids.forEach(i => { SRP.ref.catalogoPorId[i].activo = true; });
      const s = document.createElement('select'); s.innerHTML = SRP.solicitud.opciones(null); ids.forEach(i => { SRP.ref.catalogoPorId[i].activo = false; });
      const g = [...s.querySelectorAll('optgroup')].find(x => x.label === 'Alcaldía'); return g ? [...g.children].map(o => o.textContent) : null; }""")
    ok(qa67 == ['Álvaro Obregón','Iztapalapa'], 'las alcaldías activas van en su grupo, en orden alfabético y sin la palabra: %s' % qa67)
    # Editar: se corrigen nombre y tipo
    pg67.locator('#tabla-catalogo tbody tr', has_text='Escuela Primaria Ejemplo').locator('.c-titulo').click(); pg67.wait_for_timeout(400)
    h67 = [pg67.inner_text('#dlg-catalogo-titulo'), pg67.input_value('#cat-tipo-sol'), pg67.is_enabled('#cat-tipo-sol')]
    pg67.fill('#cat-nombre','Comité vecinal Ejemplo'); pg67.select_option('#cat-tipo-sol','Vecinos'); pg67.click('#form-catalogo button[type=submit]'); pg67.wait_for_timeout(600)
    k67 = pg67.evaluate("""async id => { const s = SRP.ref.catalogoPorId[id]; const b = (await SRP.almacen.todos('bitacora')).filter(x => x.entidad_id === id && x.accion === 'EDITADO').pop();
      return [s.nombre, s.tipo_solicitante, s.clave, b && b.detalle]; }""", id67)
    ok(h67 == ['Editar solicitante','Escuela',True] and k67 == ['Comité vecinal Ejemplo','Vecinos','ESCUELA_PRIMARIA_EJEMPLO','Campos: nombre, tipo_solicitante'],
       'un solicitante se edita: cambian nombre y tipo, la clave no, y la bitácora dice qué campos: %s' % k67)
    # Con uso no se elimina; desactivado deja de ofrecerse, pero la jornada que lo tiene lo conserva
    u67 = pg67.evaluate("""async id => { await SRP.almacen._tx(['jornadas'], 'readwrite', tx => tx.objectStore('jornadas').put({ id: 'j-sol-67', nombre: 'Solicitud de vecinos', cabo_id: 'u-cabo-1', organizacion_id: 'o-sedema',
        programa_id: 'p-solicitud', fecha: '2026-09-01', estatus: 'cerrada', solicitante_id: id, solicitante_otro: '', solicitud_descripcion: 'x' }));
      const j = await SRP.almacen.uno('jornadas', 'j-sol-67'); return [SRP.solicitud.texto(j), SRP.solicitud.clave(j) === id]; }""", id67)
    pg67.click('#cat-tipos .chip[data-tipo=solicitante]'); pg67.wait_for_timeout(500)
    fila67 = pg67.locator('#tabla-catalogo tbody tr', has_text='Comité vecinal Ejemplo')
    ac67 = fila67.locator('button[data-accion]').evaluate_all('l=>l.map(b=>b.dataset.accion)')
    accion(pg67, fila67, 'estado'); pg67.wait_for_timeout(600)
    d67 = pg67.evaluate("""id => { const s = document.createElement('select'); s.innerHTML = SRP.solicitud.opciones(null); const t = document.createElement('select'); t.innerHTML = SRP.solicitud.opciones(id);
      return [SRP.ref.catalogoPorId[id].activo, [...s.options].some(o => o.value === id), [...t.options].some(o => o.value === id), document.getElementById('cat-cuenta').textContent]; }""", id67)
    ok(u67 == ['Solicita: Comité vecinal Ejemplo', True] and ac67 == ['editar','estado'] and '1 jornada' in fila67.inner_text() and d67 == [False, False, True, '22 solicitantes · 19 inactivos'],
       'un solicitante con jornadas no ofrece «Eliminar»; desactivado ya no sale en «Quién lo solicita», salvo en la jornada que ya lo tiene: %s' % d67)
    # Sin uso sí se elimina
    pg67.evaluate("SRP.almacen._tx(['jornadas'], 'readwrite', tx => tx.objectStore('jornadas').delete('j-sol-67'))"); pg67.wait_for_timeout(200)
    pg67.click('#cat-tipos .chip[data-tipo=solicitante]'); pg67.wait_for_timeout(500)
    accion(pg67, pg67.locator('#tabla-catalogo tbody tr', has_text='Comité vecinal Ejemplo'), 'eliminar'); pg67.wait_for_timeout(500)
    confirmar_escribiendo(pg67, 'eliminar'); pg67.wait_for_timeout(700)
    ok(pg67.evaluate("id => !SRP.ref.catalogoPorId[id]", id67) and pg67.inner_text('#cat-cuenta') == '21 solicitantes · 18 inactivos','un solicitante sin uso se elimina del catálogo')
    # Al abrir: una jornada cuyo solicitante era una institución pasa a su solicitante o queda escrita
    pg67.evaluate("""() => SRP.almacen._tx(['jornadas'], 'readwrite', tx => { const j = (id, s) => tx.objectStore('jornadas').put({ id, nombre: 'Solicitud de antes', cabo_id: 'u-cabo-1', organizacion_id: 'o-sedema', programa_id: 'p-solicitud',
        fecha: '2026-09-01', estatus: 'cerrada', solicitante_id: s, solicitante_otro: '', solicitud_descripcion: 'x' });
      j('j-a67', 'o-sobse'); j('j-b67', 'o-alc-09007'); j('j-c67', 'o-paot'); j('j-d67', 's-jefatura'); })""")
    pg67.reload(); pg67.wait_for_timeout(1600)
    m67 = pg67.evaluate("""async () => { await SRP.ref.recargar(); const r = []; for (const id of ['j-a67', 'j-b67', 'j-c67', 'j-d67']) { const j = await SRP.almacen.uno('jornadas', id); r.push([j.solicitante_id, j.solicitante_otro, SRP.solicitud.solicitante(j), j.solicitud_descripcion]); } return r; }""")
    ok(m67 == [['s-sobse','','Secretaría de Obras y Servicios (SOBSE)','x'],['s-alc-09007','','Iztapalapa','x'],[None,'Procuraduría Ambiental y del Ordenamiento Territorial (PAOT)','Procuraduría Ambiental y del Ordenamiento Territorial (PAOT)','x'],['s-jefatura','','Jefatura de Gobierno','x']],
       'al abrir, la jornada que tenía una institución como solicitante pasa al solicitante que le corresponde o queda escrita como otra instancia: %s' % m67)
    # Un teléfono con capturas y el sello anterior recibe el catálogo de solicitantes sin perder nada
    pg67.evaluate("""async () => { const sol = SRP.ref.deTipo('solicitante', false).map(s => s.id);
      await SRP.almacen._tx(['solicitantes'], 'readwrite', tx => sol.forEach(id => tx.objectStore('solicitantes').delete(id))); localStorage.setItem(SRP.CONFIG.CLAVE_SELLO, '2026-09-30c-programas'); }""")
    pg67.reload(); pg67.wait_for_timeout(1800)
    c67 = pg67.evaluate("""async () => { await SRP.ref.recargar(); return [SRP.ref.deTipo('solicitante', true).length, (await SRP.almacen.todos('jornadas')).filter(j => /67$/.test(j.id)).length, localStorage.getItem(SRP.CONFIG.CLAVE_SELLO) === SRP.CONFIG.SELLO_DATOS]; }""")
    ok(c67 == [3, 4, True],'un teléfono con capturas y el sello anterior recibe los solicitantes de arranque, con los tres activos de arranque, y conserva sus jornadas: %s' % c67)
    ok(not err67, 'sin errores en consola: %s' % err67[:2])
    ctx67.close()

    # ---------- ctx68: editar la jornada desde «Nuevo registro», árboles de la jornada en el mapa y aviso de jornada completa
    ctx68 = contexto_llano(viewport={'width':390,'height':844}, timezone_id='America/Mexico_City', geolocation={'latitude':19.4326,'longitude':-99.1332,'accuracy':5}, permissions=['geolocation'])
    pg68 = ctx68.new_page(); err68 = []
    pg68.on('pageerror', lambda e: err68.append(str(e))); pg68.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err68.append(m.text))
    pg68.goto(BASE); pg68.wait_for_timeout(1200)
    pg68.select_option('#sel-usuario-prueba', 'u-cabo-1'); pg68.click('#btn-entrar-prueba'); pg68.wait_for_timeout(900)
    pg68.fill('#ini-nombre', 'Mapa B154'); pg68.fill('#ini-fecha', HOY); pg68.select_option('#ini-programa', 'p-refor'); pg68.fill('#ini-meta', '3')
    pg68.evaluate("(() => { document.getElementById('ini-coord-lat').value = '19.432600'; document.getElementById('ini-coord-lng').value = '99.133200'; SRP.activa.aplicarCoordenadas(); })()")
    pg68.evaluate("document.getElementById('form-iniciar-jornada').requestSubmit()")
    esperar(pg68, "!!SRP.activa.jornada && !document.getElementById('btn-ubicacion').disabled", 5000); pg68.wait_for_timeout(500)
    PUNTOS68 = "document.querySelectorAll('#mapa .punto-plantado').length"
    # La tarjeta de cada árbol dura un segundo: se anota en la página al mostrarse, no cuando la prueba alcanza a mirar
    TARJETA68 = """() => { window._tarjeta68 = false; const f = SRP.formulario;
      if (!f._vigia68) { const antes = f.confirmarGuardado; f._vigia68 = true;
        f.confirmarGuardado = function (...a) { const r = antes.apply(this, a); window._tarjeta68 = getComputedStyle(document.getElementById('confirmacion-guardado')).display !== 'none'; return r; }; } }"""
    ok(pg68.is_visible('#btn-franja-editar') and 'Editar jornada' in pg68.inner_text('#btn-franja-editar') and 'btn-editar' in pg68.get_attribute('#btn-franja-editar', 'class'),
       'la franja de la jornada activa trae «Editar jornada», con el color de editar')
    ok(pg68.evaluate(PUNTOS68) == 0 and not pg68.is_visible('#mapa-plantados'), 'sin árboles en la jornada, el mapa de registro no trae puntos ni su renglón')
    def arbol68(lat):
        ctx68.set_geolocation({'latitude': lat, 'longitude': -99.1332, 'accuracy': 5})
        previo = pg68.evaluate("SRP.formulario.estado.ultimoGuardado"); pg68.evaluate(TARJETA68)
        pg68.click('#btn-ubicacion'); pg68.wait_for_timeout(900)
        if not pg68.evaluate("!!SRP.formulario.estado.especieId"):
            pg68.fill('#campo-especie', 'fres'); pg68.wait_for_timeout(200); pg68.dispatch_event('.combo-opcion[data-id="ESP-0029"]', 'mousedown'); pg68.wait_for_timeout(150)
        pg68.click('#form-plantacion button[type=submit]')
        visto = {'completa': '', 'exceso': ''}
        for _ in range(60):
            pg68.wait_for_timeout(150)
            if pg68.is_visible('#dlg-resumen'): pg68.click('#btn-resumen-guardar'); esperar(pg68, "!document.getElementById('dlg-resumen').open", 6000); continue
            # Pasado lo previsto se pregunta antes de guardar: se lee la pregunta y se acepta
            if pg68.is_visible('#dlg-confirmar'): visto['exceso'] = pg68.inner_text('#dlg-confirmar'); pg68.click('#btn-confirmar-si'); pg68.wait_for_timeout(200); continue
            # El último previsto abre «Jornada completa», que espera respuesta: se lee y se sigue registrando
            if pg68.is_visible('#dlg-completa'):
                visto['completa'] = pg68.inner_text('#dlg-completa'); visto['tarjeta'] = pg68.evaluate("window._tarjeta68")
                pg68.wait_for_timeout(2000); visto['sigue'] = pg68.is_visible('#dlg-completa')
                pg68.click('#btn-completa-seguir'); pg68.wait_for_timeout(200); continue
            if pg68.evaluate("p => SRP.formulario.estado.ultimoGuardado !== p && !document.querySelector('dialog[open]')", previo): break
        visto['confirmacion'] = pg68.evaluate("window._tarjeta68")
        pg68.wait_for_timeout(300)
        return pg68.evaluate("SRP.formulario.estado.ultimoGuardado"), visto
    a68, v1 = arbol68(19.43260)
    ok(pg68.evaluate(PUNTOS68) == 1 and pg68.evaluate("SRP.mapa.marcador === null") and '1 árbol ya registrado' in pg68.inner_text('#mapa-plantados-texto') and not pg68.is_visible('#btn-plantado-ver'),
       'al guardar, el árbol queda en el mapa como punto, sin marcador, y el renglón dice cuántos hay: %s' % pg68.inner_text('#mapa-plantados-texto'))
    ok(v1['confirmacion'] and v1['completa'] == '', 'con 1 de 3 la confirmación de guardado no habla de la jornada completa')
    b68, v2 = arbol68(19.43267)
    ok(pg68.evaluate(PUNTOS68) == 2 and v2['completa'] == '', 'el segundo árbol suma su punto: %s' % pg68.evaluate(PUNTOS68))
    # Tocar un punto dice qué árbol es y no mueve ni pone el marcador
    pg68.evaluate("id => SRP.mapa.plantados[id].marcador.getElement().click()", a68); pg68.wait_for_timeout(300)
    r68 = pg68.inner_text('#mapa-plantados-texto')
    ok('Fresno' in r68 and 'plantado el' in r68 and pg68.is_visible('#btn-plantado-ver') and pg68.evaluate("SRP.mapa.lat === null && SRP.mapa.marcador === null"),
       'tocar un punto dice qué árbol es y no coloca el marcador: %s' % r68)
    ok(pg68.evaluate("(() => { const t = document.querySelector('#mapa .etiqueta-plantado'); return !!t && /Fresno/.test(t.textContent); })()"), 'el punto elegido enseña su etiqueta sobre el mapa')
    esperar(pg68, "(id => { const p = SRP.mapa.plantados[id]; return !!p && SRP.folio.valido(p.registro.folio); })('%s')" % a68, 8000)
    et68 = pg68.evaluate("id => SRP.mapa.plantados[id].marcador.getTooltip().getContent()", a68)
    ok('PROVISIONAL' not in et68 and re.search(r'Fresno · [A-Z]{3}-\d{3}-\d{5}', et68) is not None, 'la etiqueta del punto toma el folio en cuanto llega, sin «PROVISIONAL»: %s' % et68)
    pg68.click('#btn-plantado-ver'); esperar(pg68, "document.getElementById('dlg-detalle').open", 4000); pg68.wait_for_timeout(400)
    ok(pg68.evaluate("document.getElementById('dlg-detalle').open") and 'Fresno' in pg68.inner_text('#dlg-detalle'), '«Ver» abre la ficha de ese árbol sin salir de «Nuevo registro»')
    pg68.evaluate("document.getElementById('dlg-detalle').close()"); pg68.wait_for_timeout(200)
    ok(pg68.evaluate("SRP.app.vista") == 'registrar', 'al cerrar la ficha se sigue en «Nuevo registro»')
    # Editar la jornada desde la franja: mismo formulario, y se queda donde estaba
    pg68.click('#btn-franja-editar'); esperar(pg68, "document.getElementById('dlg-editar-jornada').open", 4000)
    ok(pg68.input_value('#ej-nombre') == 'Mapa B154' and pg68.input_value('#ej-meta') == '3', 'el botón abre «Editar jornada» con los datos de la jornada activa')
    pg68.fill('#ej-nombre', 'Mapa B154 corregida'); pg68.click('#btn-ej-guardar')
    esperar(pg68, "!document.getElementById('dlg-editar-jornada').open", 5000); pg68.wait_for_timeout(500)
    ok(pg68.evaluate("SRP.app.vista") == 'registrar' and 'Mapa B154 corregida' in pg68.text_content('#franja-jornada-texto') and pg68.evaluate("SRP.activa.jornada.nombre") == 'Mapa B154 corregida' and pg68.evaluate(PUNTOS68) == 2,
       'al guardar se sigue en «Nuevo registro», con la franja y los puntos al día: %s' % pg68.text_content('#franja-jornada-texto')[:60])
    bit68 = pg68.evaluate("(async () => (await SRP.almacen.todos('bitacora')).filter(x => x.entidad === 'jornada' && x.accion === 'EDITADO').map(x => x.detalle))()")
    ok(any('nombre' in t for t in bit68), 'la edición desde la franja deja su renglón de bitácora: %s' % bit68)
    # El tercer árbol completa lo previsto: lo dice una ventana propia, que no se cierra sola, y queda escrito en la franja
    c68, v3 = arbol68(19.43272)
    ok('Jornada completa' in v3['completa'] and 'Registró los 3 árboles previstos en la jornada «' in v3['completa'] and 'Cerrar jornada' in v3['completa'] and 'Seguir registrando' in v3['completa'] and v3.get('tarjeta') is False and v3.get('sigue') is True,
       'al llegar a lo previsto se abre «Jornada completa», distinta de la tarjeta de cada árbol: nombra la jornada, ofrece cerrarla o seguir y no se cierra sola: «%s»' % v3['completa'].replace(chr(10), ' | '))
    ok(pg68.is_visible('#franja-siguiente') and pg68.inner_text('#franja-siguiente').strip() == 'Siguiente: cerrar la jornada.' and pg68.is_visible('#franja-guardado'),
       'la franja deja escrito que se plantó lo previsto, junto a la franja «Guardado»')
    ok(not pg68.is_visible('#dlg-completa') and pg68.evaluate("SRP.activa.jornada && SRP.activa.jornada.estatus") == 'abierta', '«Seguir registrando» cierra la ventana y deja la jornada abierta')
    # El cuarto árbol rebasa lo previsto: tras «Seguir registrando» ya no se pregunta
    d68, v4 = arbol68(19.43278)
    ok(v4['exceso'] == '' and v4['completa'] == '' and v4['confirmacion']
       and 'Van 4 árboles: 1 más de los 3 previstos' in pg68.inner_text('#franja-siguiente'),
       'tras «Seguir registrando», el árbol de más se guarda sin preguntar, con su tarjeta de siempre, y la franja dice cuántos van de más: %s' % pg68.inner_text('#franja-siguiente')[:80])
    e68, v5 = arbol68(19.43284)
    ok(v5['exceso'] == '' and v5['completa'] == '' and pg68.evaluate("(async () => (await SRP.activa.registrosDe(SRP.activa.jornada)).length)()") == 5, 'el quinto tampoco pregunta')
    # El quinto sale de la jornada, para que lo que sigue parta de cuatro árboles
    pg68.evaluate("(async () => { const r = await SRP.almacen.uno('plantaciones', '%s'); await SRP.almacen.guardarConBitacora('plantaciones', Object.assign({}, r, { estatus: 'eliminado' }), SRP.bitacora.entrada('ELIMINADO', 'plantacion', r.id)); await SRP.activa.preparar(); })()" % e68); pg68.wait_for_timeout(700)
    # Al corregir un árbol, el mapa enseña los demás de su jornada; al eliminar uno, su punto se va
    pg68.evaluate("async id => SRP.formulario.editar(await SRP.almacen.uno('plantaciones', id))", b68); pg68.wait_for_timeout(900)
    ok(pg68.evaluate(PUNTOS68) == 3 and pg68.evaluate("id => !SRP.mapa.plantados[id]", b68) and pg68.evaluate("SRP.mapa.marcador !== null") and not pg68.is_visible('#btn-franja-editar'),
       'al corregir un árbol se ven los otros tres como puntos y el suyo con marcador')
    pg68.click('#btn-cancelar-edicion'); pg68.wait_for_timeout(600)
    pg68.evaluate("SRP.app.mostrarVista('registrar')"); pg68.wait_for_timeout(700)
    pg68.evaluate("async id => { await SRP.registros.eliminar(await SRP.almacen.uno('plantaciones', id)); }", d68); pg68.wait_for_timeout(800)
    ok(pg68.evaluate(PUNTOS68) == 3 and pg68.inner_text('#franja-siguiente').strip() == 'Siguiente: cerrar la jornada.', 'al eliminar un árbol desde «Nuevo registro» su punto sale del mapa y la franja vuelve a contar: %s' % pg68.evaluate(PUNTOS68))
    ok(pg68.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), 'con los tres botones de la franja, la pantalla del teléfono no se desborda')
    ok(pg68.evaluate("""(() => { const b = [...document.querySelectorAll('#franja-jornada-acciones .btn')].filter(x => !x.hidden).map(x => x.getBoundingClientRect()); return b.length === 3 && Math.abs(b[0].top - b[1].top) < 2 && b[0].height < 60 && b[1].height < 60 && b[2].top > b[0].bottom; })()"""),
       'en teléfono, «Editar jornada» y «Cambiar jornada» van en un renglón sin partirse y «Cerrar jornada» debajo')
    # Ficha del registro en computadora: «Editar» y «Sustituir árbol» uno junto al otro; sustitución con calendario al tocar el campo y «Hoy»
    pg68.set_viewport_size({'width': 1280, 'height': 900}); pg68.wait_for_timeout(300)
    pg68.evaluate("async id => SRP.registros.verDetalle(await SRP.almacen.uno('plantaciones', id))", a68); esperar(pg68, "document.getElementById('dlg-detalle').open", 4000); pg68.wait_for_timeout(500)
    pie68 = pg68.evaluate("(() => { const e = document.getElementById('btn-detalle-editar').getBoundingClientRect(), s = document.getElementById('btn-detalle-sustituir').getBoundingClientRect(); return [Math.abs(e.top - s.top) < 2, s.left - e.right]; })()")
    ok(pie68[0] and pie68[1] >= 6, 'en la ficha del registro, «Editar» y «Sustituir árbol» van uno junto al otro, separados: %s' % pie68)
    pg68.click('#btn-detalle-sustituir'); esperar(pg68, "document.getElementById('dlg-sustituir').open", 4000)
    ok(pg68.is_visible('#sustituir-fecha-fija') and pg68.is_hidden('#caja-sustituir-fecha'), 'un árbol plantado hoy sólo se sustituye hoy: se dice, sin campo de fecha')
    pg68.click('#btn-sustituir-cerrar'); pg68.wait_for_timeout(200)
    # Con un árbol plantado ayer sí hay qué elegir: el campo, con «Hoy» al lado
    import datetime as _dt68
    AYER68 = (_dt68.date.fromisoformat(HOY) - _dt68.timedelta(days=1)).isoformat()
    pg68.evaluate("async ([id, f]) => SRP.registros.sustituir(Object.assign({}, await SRP.almacen.uno('plantaciones', id), { fecha_plantacion: f }))", [a68, AYER68]); esperar(pg68, "document.getElementById('dlg-sustituir').open", 4000)
    sf68 = pg68.evaluate("(() => { const f = document.getElementById('sustituir-fecha'); return [f.disabled, document.getElementById('btn-sustituir-hoy').hidden, getComputedStyle(f).cursor, [...document.styleSheets].some(h => [...h.cssRules].some(r => /fecha-con-hoy.*calendar-picker-indicator/.test(r.selectorText || '') && r.style.display === 'none')) ? 'none' : 'visible', f.min, f.max]; })()")
    ok(sf68 == [False, False, 'pointer', 'none', AYER68, HOY], 'la fecha de la sustitución se elige tocando el campo, sin botón de calendario, con «Hoy» al lado y sólo los días válidos: %s' % sf68)
    pg68.fill('#sustituir-fecha', ''); pg68.click('#btn-sustituir-hoy')
    ok(pg68.input_value('#sustituir-fecha') == HOY, '«Hoy» pone la fecha de hoy en la sustitución')
    pg68.click('#btn-sustituir-cerrar'); pg68.wait_for_timeout(200)
    ok(not err68, 'sin errores en consola: %s' % err68[:2])
    ctx68.close()

    # ---------- ctx69: orden de las listas, sustituciones en la tarjeta, varios coordinadores por cabo y mapa de colonias intervenidas
    ctx69 = b.new_context(viewport={'width':1280,'height':900}, timezone_id='America/Mexico_City', geolocation={'latitude':19.4326,'longitude':-99.1332,'accuracy':5}, permissions=['geolocation'])
    pg69 = ctx69.new_page(); err69 = []
    pg69.on('pageerror', lambda e: err69.append(str(e))); pg69.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err69.append(m.text))
    pg69.goto(BASE); pg69.wait_for_timeout(1200)
    def entrar69(uid):
        pg69.evaluate("SRP.sesion.cerrar(); SRP.app.mostrarAcceso()"); pg69.wait_for_timeout(300)
        entrar_como(pg69, uid); pg69.wait_for_timeout(800)
    pg69.select_option('#sel-usuario-prueba', 'u-cabo-1'); pg69.click('#btn-entrar-prueba'); pg69.wait_for_timeout(900)
    AYER69 = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
    # Dos jornadas de días distintos, con dos árboles la primera y uno la segunda, guardados con el propio almacén
    pg69.evaluate("""async ([hoy, ayer]) => {
      const base = { cabo_id: 'u-cabo-1', organizacion_id: 'o-sedema', programa_id: 'p-refor', estatus: 'cerrada', arboles_previstos: 2, comentarios: '', ubicacion: '', puntos_revisados: [], alcaldia: 'Cuauhtémoc' };
      await SRP.almacen.guardarConBitacora('jornadas', Object.assign({}, base, { id: 'j69-a', nombre: 'Orden ayer', fecha: ayer, fecha_inicio: ayer + 'T15:00:00.000Z', fecha_cierre: ayer + 'T17:00:00.000Z' }), null);
      await SRP.almacen.guardarConBitacora('jornadas', Object.assign({}, base, { id: 'j69-b', nombre: 'Orden hoy', fecha: hoy, fecha_inicio: hoy + 'T15:00:00.000Z', fecha_cierre: hoy + 'T17:00:00.000Z' }), null);
      const arbol = (id, j, f, lat, extra) => SRP.almacen.guardarConBitacora('plantaciones', Object.assign({ id, jornada_id: j, estatus: 'activo', cabo_id: 'u-cabo-1', lat, lng: -99.1332, especie_id: 'ESP-0029', especie_otra: '',
        fecha_plantacion: f, fecha_registro: f + 'T16:0' + id.slice(-1) + ':00.000Z', programa_id: 'p-refor', alcaldia: 'Cuauhtémoc', colonia: '', punto_origen: 'gps', precision_gps: 5, comentarios: '', foto_base64: '' }, extra || {}), null);
      await arbol('a69-1', 'j69-a', ayer, 19.43260); await arbol('a69-2', 'j69-a', ayer, 19.43270, { sustituye_id: 'a69-0', motivo_sustitucion: 'ROBO' });
      await arbol('a69-3', 'j69-b', hoy, 19.43280);
    }""", [HOY, AYER69])
    pg69.evaluate("localStorage.removeItem('srp_orden_jornadas'); localStorage.removeItem('srp_orden_registros'); SRP.app.mostrarVista('jornadas')"); pg69.wait_for_timeout(1200)
    NOM69 = "[...document.querySelectorAll('#lista-jornadas .jornada-sitio')].map(e => e.textContent)"
    ok(pg69.evaluate(NOM69) == ['Orden hoy', 'Orden ayer'] and pg69.input_value('#jornadas-orden select') == 'reciente' and pg69.inner_text('#jornadas-orden label') == 'Ordenar',
       'Jornadas llega con lo más reciente primero y trae su lista «Ordenar»: %s' % pg69.evaluate(NOM69))
    pg69.select_option('#jornadas-orden select', 'antiguo'); pg69.wait_for_timeout(900)
    ok(pg69.evaluate(NOM69) == ['Orden ayer', 'Orden hoy'], 'con «Lo más antiguo primero» la lista se invierte: %s' % pg69.evaluate(NOM69))
    pg69.evaluate("SRP.app.mostrarVista('registros')"); pg69.wait_for_timeout(900)
    pg69.evaluate("SRP.app.mostrarVista('jornadas')"); pg69.wait_for_timeout(900)
    ok(pg69.evaluate(NOM69) == ['Orden ayer', 'Orden hoy'] and pg69.input_value('#jornadas-orden select') == 'antiguo' and not pg69.is_visible('#jornada-quitar'),
       'el orden elegido se conserva al volver y no cuenta como filtro')
    pg69.select_option('#jornadas-orden select', 'reciente'); pg69.wait_for_timeout(700)
    # La tarjeta cuenta las sustituciones
    c69 = pg69.evaluate("[...document.querySelectorAll('#lista-jornadas .jornada')].map(l => [l.querySelector('.jornada-sitio').textContent, [...l.querySelectorAll('.jornada-marcas .insignia-jornada')].map(c => c.textContent.trim())])")
    ok(not any('sustituci' in x for x in c69[0][1]) and '1 sustitución' in c69[1][1], 'la tarjeta de la jornada marca las sustituciones sólo cuando las hubo: %s' % [x[1] for x in c69])
    ok(pg69.evaluate("(() => { const l = [...document.querySelectorAll('#lista-jornadas .jornada')][0]; const a = l.querySelector('.jornada-avance-cifra').getBoundingClientRect(), e = l.querySelector('.jornada-avance-especies').getBoundingClientRect(), b = l.querySelector('.jornada-barra').getBoundingClientRect(); return Math.abs(a.bottom - e.bottom) < 8 && e.left > a.left && b.top >= a.bottom - 1 && b.width > 200; })()"),
       'en computadora el avance va en un renglón, con las especies a la derecha y la barra debajo')
    # Registros también se ordena
    pg69.evaluate("SRP.app.mostrarVista('registros')"); pg69.wait_for_timeout(900)
    R69 = "SRP.util.paginar(SRP.util.ordenar(SRP.registros.filtrados, 'registros'), 1, 'registros-paginas').items.map(r => r.id)"
    r1 = pg69.evaluate(R69); pg69.select_option('#registros-orden select', 'antiguo'); pg69.wait_for_timeout(600); r2 = pg69.evaluate(R69)
    ok(r1 == ['a69-3', 'a69-2', 'a69-1'] and r2 == ['a69-1', 'a69-2', 'a69-3'], 'Registros se ordena de lo más reciente a lo más antiguo y a la inversa: %s → %s' % (r1, r2))
    pg69.select_option('#registros-orden select', 'reciente'); pg69.wait_for_timeout(300)
    # Reportes y Fotografías traen la misma lista
    # Usuarios: etiquetas, sin coordinadores; la coordinación alcanza a todos los cabos de su institución
    entrar69('u-admin-1'); pg69.evaluate("SRP.app.mostrarVista('usuarios')"); pg69.wait_for_timeout(700)
    cab69 = pg69.eval_on_selector_all('#tabla-usuarios thead th', 'l => l.map(x => x.textContent.trim())')
    ok('Cargo' in cab69 and 'Perfil de captura' in cab69 and 'Coordinadores' not in cab69 and 'Cargo y rol' not in cab69 and pg69.inner_text('label[for=usr-filtro-perfil]') == 'Perfil de captura',
       'Usuarios dice «Cargo» y «Perfil de captura», sin la columna «Coordinadores»: %s' % cab69)
    def alta69(nombre, correo, perfil):
        pg69.click('#btn-usr-agregar'); pg69.wait_for_timeout(300)
        pg69.select_option('#usr-tipo-org', 'Gobierno de la CDMX'); pg69.wait_for_timeout(150); pg69.select_option('#usr-organizacion', 'o-sedema'); pg69.wait_for_timeout(150)
        pg69.select_option('#usr-area', 'a-dgsanpava'); pg69.fill('#usr-nombre-completo', nombre); pg69.fill('#usr-correo', correo); pg69.fill('#usr-cargo', 'Cuadrilla')
        pg69.select_option('#usr-perfil', perfil); pg69.wait_for_timeout(200)
    alta69('Segunda Coordinación Ejemplo', 'coordinacion.dos@ejemplo.local', 'COORDINADOR')
    et69 = [pg69.inner_text('label[for=usr-cargo]'), pg69.inner_text('label[for=usr-perfil]')]
    pg69.click('#form-usuario button[type=submit]'); pg69.wait_for_timeout(700)
    c2 = pg69.evaluate("SRP.ref.usuarios.find(u => u.correo === 'coordinacion.dos@ejemplo.local').id")
    ok(et69[0].startswith('Cargo') and 'rol' not in et69[0] and et69[1].startswith('Perfil de captura'), 'el alta dice «Cargo» y «Perfil de captura»: %s' % et69)
    alta69('Cabo Compartido Ejemplo', 'cabo.compartido@ejemplo.local', 'CABO')
    sin69 = pg69.locator('#usr-coordinadores').count() == 0
    pg69.click('#form-usuario button[type=submit]'); pg69.wait_for_timeout(700)
    cc69 = pg69.evaluate("(() => { const u = SRP.ref.usuarios.find(x => x.correo === 'cabo.compartido@ejemplo.local'); return u ? [u.id, 'coordinadores_ids' in u, 'coordinador_id' in u] : null; })()")
    ok(sin69 and cc69 and cc69[1] is False and cc69[2] is False, 'el alta de un cabo ya no pide coordinadores ni guarda el campo: %s' % cc69)
    # Las dos coordinaciones de la Secretaría alcanzan lo del cabo nuevo y lo cuentan con todos los de su institución
    al69 = pg69.evaluate("""([cabo, c2]) => { const P = SRP.ref.usuarioPorId, r = { cabo_id: cabo };
      const sedema = SRP.ref.usuarios.filter(u => u.activo && u.perfil === 'CABO' && u.organizacion_id === 'o-sedema').length;
      return [SRP.permisos.alcanza(P['u-coord-1'], r, P), SRP.permisos.alcanza(P[c2], r, P), SRP.permisos.alcanza(P['u-coord-alc'], r, P),
        SRP.indicadores.cabosAsignados(P['u-coord-1']).includes(cabo), SRP.indicadores.cabosAsignados(P[c2]).includes(cabo), SRP.indicadores.cabosAsignados(P[c2]).length >= sedema]; }""", [cc69[0], c2])
    ok(al69 == [True, True, False, True, True, True], 'cada coordinación de la Secretaría ve lo del cabo nuevo y lo cuenta con todos los de su institución; una de otra institución, no: %s' % al69)
    # Una cuenta guardada con coordinadores, de antes de la 1.4, los pierde al abrir la base
    v69 = pg69.evaluate("""async () => { const u = Object.assign({}, SRP.ref.usuarioPorId['u-cabo-1'], { coordinadores_ids: ['u-coord-1'], coordinador_id: 'u-coord-1' });
      await SRP.almacen.guardarConBitacora('usuarios', u, null); await SRP.almacen.normalizar(); const d = await SRP.almacen.uno('usuarios', 'u-cabo-1'); return ['coordinadores_ids' in d, 'coordinador_id' in d]; }""")
    ok(v69 == [False, False], 'una cuenta con coordinadores guardados los pierde al abrir la base: %s' % v69)
    pg69.evaluate("SRP.ref.recargar()"); pg69.wait_for_timeout(300)
    # Supervisión: el mapa de prioridad pinta sólo las colonias donde se plantó
    entrar69('u-coord-1'); pg69.evaluate("SRP.app.mostrarVista('supervision')"); pg69.wait_for_timeout(1500)
    abrir_sup(pg69)
    # De ayer a hoy: los tres árboles cualquier día, también el 1 de enero
    pg69.click('#sup-tipos .chip[data-tipo=rango]'); pg69.wait_for_timeout(300)
    pg69.fill('#sup-desde', AYER69); pg69.fill('#sup-hasta', HOY); pg69.click('#btn-sup-rango'); pg69.wait_for_timeout(1500)
    m69 = pg69.evaluate("""() => { const p = SRP.supervision.modelo.prioridad; const tr = document.querySelectorAll('#sup-mapa-prioridad path.pri-colonia');
      const capa = SRP.prioritarias.capas.get(SRP.supervision.mapaPrioridad); const eti = []; capa.eachLayer(l => eti.push(l.getTooltip().getContent()));
      return { col: Object.keys(p.colonias).length, suma: Object.values(p.colonias).reduce((a, b) => a + b, 0), conDato: p.niveles.reduce((a, x) => a + x.n, 0), trazos: tr.length, eti, nota: document.getElementById('sup-prioridad-colonias').textContent,
        contorno: document.querySelectorAll('#sup-mapa-prioridad path.pri-contorno').length }; }""")
    ok(m69['col'] == m69['trazos'] == 1 and m69['suma'] == m69['conDato'] == 3 and '3 árboles' in m69['eti'][0] and 'prioridad' in m69['eti'][0] and m69['contorno'] >= 16 and 'Se pinta la colonia donde hay árboles' in m69['nota'],
       'el mapa de prioridad pinta sólo la colonia intervenida, con su color, y su etiqueta dice cuántos árboles: %s' % m69['eti'])
    ok(not err69, 'sin errores en consola: %s' % err69[:2])
    ctx69.close()

    # ---------- ctx70: el reporte en la ficha de la jornada y las fotografías del cabo
    ctx70 = b.new_context(viewport={'width':390,'height':844}, timezone_id='America/Mexico_City', geolocation={'latitude':19.4326,'longitude':-99.1332,'accuracy':5}, permissions=['geolocation'], accept_downloads=True)
    pg70 = ctx70.new_page(); err70 = []
    pg70.on('pageerror', lambda e: err70.append(str(e))); pg70.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err70.append(m.text))
    pg70.goto(BASE); pg70.wait_for_timeout(1200)
    pg70.select_option('#sel-usuario-prueba', 'u-cabo-1'); pg70.click('#btn-entrar-prueba'); pg70.wait_for_timeout(900)
    FOTO70 = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=='
    pg70.evaluate("""async ([hoy, foto]) => {
      const base = { organizacion_id: 'o-sedema', programa_id: 'p-refor', estatus: 'cerrada', arboles_previstos: 1, comentarios: '', ubicacion: '', puntos_revisados: [], alcaldia: 'Cuauhtémoc', fecha: hoy, fecha_inicio: hoy + 'T15:00:00.000Z', fecha_cierre: hoy + 'T17:00:00.000Z' };
      await SRP.almacen.guardarConBitacora('jornadas', Object.assign({}, base, { id: 'j70-a', nombre: 'Reporte en ficha', cabo_id: 'u-cabo-1' }), null);
      await SRP.almacen.guardarConBitacora('jornadas', Object.assign({}, base, { id: 'j70-b', nombre: 'De otro cabo', cabo_id: 'u-cabo-alc', organizacion_id: 'o-alc-09007' }), null);
      const arbol = (id, j, cabo, f) => SRP.almacen.guardarConBitacora('plantaciones', { id, jornada_id: j, estatus: 'activo', cabo_id: cabo, lat: 19.4326, lng: -99.1332, especie_id: 'ESP-0029', especie_otra: '',
        fecha_plantacion: hoy, fecha_registro: hoy + 'T16:00:00.000Z', programa_id: 'p-refor', alcaldia: 'Cuauhtémoc', colonia: '', punto_origen: 'gps', gps_precision_m: 5, comentarios: '', foto_base64: f }, null);
      await arbol('a70-1', 'j70-a', 'u-cabo-1', foto); await arbol('a70-2', 'j70-b', 'u-cabo-alc', foto);
    }""", [HOY, FOTO70])
    # Sin pestaña Reportes: la ficha de la jornada genera el reporte
    nav70 = pg70.evaluate("[...document.querySelectorAll('#navegacion .pestana')].filter(b => !b.hidden).map(b => b.textContent.trim())")
    ok(nav70 == ['Nuevo registro', 'Jornadas', 'Registros', 'Mi avance'], 'el cabo tiene cuatro secciones; Reportes no es una de ellas: %s' % nav70)
    pg70.evaluate("SRP.app.mostrarVista('jornadas')"); pg70.wait_for_timeout(1000)
    t70 = pg70.evaluate("[...document.querySelectorAll('#lista-jornadas .jornada')].map(l => [l.querySelector('.jornada-sitio').textContent, (l.querySelector('.insignia-reporte') || {}).textContent || ''])")
    ok(t70 == [['Reporte en ficha', '']], 'la tarjeta de la jornada cerrada no pide reporte: %s' % t70)
    pg70.click('#lista-jornadas .jornada button'); pg70.wait_for_timeout(1200)
    b70 = pg70.evaluate("(() => { const b = document.getElementById('btn-jornada-reporte'); return [b.hidden, b.textContent.trim()]; })()")
    pg70.click('#btn-jornada-reporte'); pg70.wait_for_timeout(600)
    ok(b70 == [False, 'Generar reporte'] and pg70.is_visible('#dlg-cierre') and pg70.is_visible('#vista-jornadas') and 'Reporte en ficha' in pg70.evaluate("SRP.reportes.contexto.jornada.nombre + ' · ' + SRP.util.formatearFecha(SRP.reportes.contexto.fecha) + (SRP.reportes.contexto.jornada.total > 1 ? ' · Jornada ' + SRP.reportes.contexto.jornada.n + ' de ' + SRP.reportes.contexto.jornada.total : '')"),
       'la ficha de la jornada trae «Generar reporte», que abre los datos del cierre sin salir de Jornadas')
    pg70.fill('#cie-hora', '12:00'); pg70.click('#btn-cierre-generar'); esperar(pg70, "document.getElementById('dlg-previa').open", 8000); pg70.wait_for_timeout(600)
    with pg70.expect_download() as d70: pg70.click('#btn-previa-generar')
    esperar(pg70, "(async () => !!(await SRP.almacen.uno('jornadas', 'j70-a')).reporte_en)()", 8000); pg70.wait_for_timeout(900)
    ok(d70.value.suggested_filename.endswith('.pdf') and pg70.is_visible('#vista-jornadas') and pg70.is_visible('#jornada-detalle'), 'el PDF se entrega y se sigue en la ficha de la jornada: %s' % d70.value.suggested_filename)
    pg70.click('#btn-jornada-volver'); pg70.wait_for_timeout(900)
    ok('Reporte: hoy' in pg70.inner_text('#lista-jornadas .insignia-reporte'), 'al volver a la lista, la tarjeta dice «Reporte: hoy» y la hora: %s' % pg70.inner_text('#lista-jornadas .insignia-reporte'))
    # Las fotografías del cabo: desde «Mi avance», sólo las suyas, con descarga
    pg70.evaluate("SRP.app.mostrarVista('supervision')"); pg70.wait_for_timeout(1200)
    abrir_sup(pg70)
    ok(pg70.is_visible('#btn-sup-fotos') and pg70.evaluate("SRP.permisos.puede('galeria.descargar')"), '«Mi avance» del cabo trae «Fotografías»')
    pg70.click('#btn-sup-fotos'); pg70.wait_for_timeout(1200)
    g70 = pg70.evaluate("[SRP.app.vista, SRP.galeria.fotos.map(r => r.id), document.getElementById('btn-galeria-volver').textContent.trim(), !document.getElementById('galeria-nota'), document.getElementById('btn-galeria-zip').disabled, document.getElementById('galeria-cuenta').textContent]")
    ok(g70[0] == 'galeria' and g70[1] == ['a70-1'] and g70[2] == 'Mi avance' and g70[3] is True and g70[4] is False and g70[5].startswith('1 fotografía'),
       'el cabo ve sólo sus fotografías, con «Descargar todas», y el regreso dice «Mi avance»: %s' % g70[:3])
    with pg70.expect_download() as z70: pg70.click('#btn-galeria-zip')
    ok(z70.value.suggested_filename.endswith('.zip'), 'descarga sus fotografías en un ZIP: %s' % z70.value.suggested_filename)
    pg70.click('#galeria-rejilla .galeria-foto'); pg70.wait_for_timeout(600)
    ok(pg70.evaluate("!!document.querySelector('dialog[open]')"), 'y abre cada una en grande para descargarla')
    pg70.keyboard.press('Escape'); pg70.wait_for_timeout(300)
    pg70.click('#btn-galeria-volver'); pg70.wait_for_timeout(700)
    ok(pg70.evaluate("SRP.app.vista") == 'supervision', 'el regreso lleva a «Mi avance»')
    ok(pg70.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), 'sin desbordes en el teléfono')
    ok(not err70, 'sin errores en consola: %s' % err70[:2])
    ctx70.close()

    # ---------- ctx71: Nuevo registro compacto y tarjeta de jornada con avance ----------
    ctx71 = b.new_context(viewport={'width':390,'height':844}, geolocation={'latitude':19.357,'longitude':-99.06,'accuracy':5}, permissions=['geolocation'], timezone_id='America/Mexico_City')
    pg71 = ctx71.new_page(); pg71.on('pageerror', lambda e: errores.append('ctx71: ' + str(e)))
    pg71.goto(BASE); pg71.wait_for_timeout(1200)
    pg71.select_option('#sel-usuario-prueba', 'u-cabo-1'); pg71.click('#btn-entrar-prueba'); pg71.wait_for_timeout(700)
    iniciar_jornada(pg71, 'Compacta B157')
    # La franja: nombre, avance y acciones a la vista; el detalle, a pedido
    f71 = pg71.evaluate("(() => { const v = s => { const e = document.querySelector('#franja-jornada ' + s); return !!e && getComputedStyle(e).display !== 'none'; }; return [v('.franja-jornada-avance'), v('.franja-jornada-datos'), v('.pasos'), v('#btn-jornada-cerrar'), document.getElementById('btn-franja-detalle').textContent, document.querySelector('#franja-jornada .franja-jornada-avance').textContent.trim(), document.querySelectorAll('#franja-jornada svg.jornada-barra rect').length]; })()")
    ok(f71 == [True, False, False, True, 'Ver detalle', '0 de 10 árboles', 1], 'en teléfono la jornada activa enseña nombre, avance con su barra y acciones; fecha, lugar y pasos quedan en «Ver detalle»: %s' % f71)
    pg71.click('#btn-franja-detalle'); pg71.wait_for_timeout(150)
    g71 = pg71.evaluate("(() => { const v = s => getComputedStyle(document.querySelector('#franja-jornada ' + s)).display !== 'none'; const b = document.getElementById('btn-franja-detalle'); return [v('.franja-jornada-datos'), v('.pasos'), b.textContent, b.getAttribute('aria-expanded')]; })()")
    ok(g71 == [True, True, 'Ocultar detalle', 'true'], '«Ver detalle» despliega los datos y los pasos de la jornada: %s' % g71)
    pg71.click('#btn-franja-detalle'); pg71.wait_for_timeout(150)
    # Los datos del punto aparecen cuando hay punto
    ok(pg71.is_hidden('#campo-punto'), 'sin punto no se enseñan coordenadas, alcaldía ni colonia en blanco')
    r71 = registrar(pg71, 'ahuehu', 'ESP-0070')
    ok(bool(r71) and pg71.is_hidden('#dlg-resumen') and pg71.is_hidden('#campo-punto') and pg71.evaluate("document.querySelector('#franja-jornada .franja-jornada-avance').textContent.trim()") == '1 de 10 árboles', 'sin avisos el árbol se guarda de una vez, la franja cuenta 1 de 10 y el formulario vuelve a quedar sin punto')
    pg71.click('#btn-ubicacion'); pg71.wait_for_timeout(800)
    p71 = pg71.evaluate("(() => { const c = document.getElementById('campo-punto'), a = document.getElementById('dato-alcaldia').getBoundingClientRect(), k = document.getElementById('dato-colonia').getBoundingClientRect(); return [!c.hidden, document.getElementById('dato-alcaldia').textContent, getComputedStyle(document.querySelector('label[for=dato-alcaldia]')).position === 'absolute', c.getBoundingClientRect().height < 150]; })()")
    ok(p71[0] and p71[1] == 'Iztapalapa' and p71[2] and p71[3], 'con punto, alcaldía, colonia y coordenadas van en una ficha baja, sin rótulos a la vista: %s' % p71)
    # Un árbol lejos del resto: la revisión enseña los demás, ofrece cambiar de jornada y guardar es una decisión
    ctx71.set_geolocation({'latitude':19.29,'longitude':-99.13,'accuracy':5})
    pg71.click('#btn-ubicacion'); pg71.wait_for_timeout(800)
    pg71.fill('#campo-especie', 'aile'); pg71.wait_for_timeout(200); pg71.dispatch_event('.combo-opcion[data-id="ESP-0002"]', 'mousedown'); pg71.wait_for_timeout(150)
    pg71.click('#form-plantacion button[type=submit]'); pg71.wait_for_timeout(1200)
    l71 = [pg71.is_visible('#dlg-resumen'), pg71.inner_text('#btn-resumen-guardar').strip(), pg71.is_visible('#btn-resumen-cambiar'), pg71.inner_text('#btn-resumen-cambiar').strip(), pg71.locator('#revision-mapa .revision-otro').count(), 'cambie de jornada' in pg71.inner_text('#revision-avisos')]
    ok(l71 == [True, 'Guardar de todos modos', True, 'Cambiar jornada', 1, True], 'lejos de los demás, la revisión pinta el otro árbol en el mapa, ofrece «Cambiar jornada» y el botón dice «Guardar de todos modos»: %s' % l71)
    pg71.click('#btn-resumen-cambiar'); pg71.wait_for_timeout(500)
    ok(pg71.is_hidden('#dlg-resumen') and pg71.is_visible('#dlg-cambiar-jornada') and pg71.evaluate("SRP.formulario.estado.especieId") == 'ESP-0002', '«Cambiar jornada» cierra la revisión y abre el cambio, con el árbol todavía en el formulario')
    pg71.click('#btn-cambiar-cerrar'); pg71.wait_for_timeout(300)
    # Al editar, la revisión dice «Guardar cambios» y no ofrece cambiar de jornada
    pg71.evaluate("SRP.formulario.limpiar()"); pg71.wait_for_timeout(200)
    pg71.click('#btn-guardado-corregir'); pg71.wait_for_timeout(700)
    pg71.click('#form-plantacion button[type=submit]'); pg71.wait_for_timeout(1000)
    ok(pg71.is_visible('#dlg-resumen') and pg71.inner_text('#btn-resumen-guardar').strip() == 'Guardar cambios' and pg71.is_hidden('#btn-resumen-cambiar'), 'al corregir un árbol la revisión dice «Guardar cambios» y no ofrece cambiar de jornada')
    pg71.click('#btn-resumen-cerrar'); pg71.wait_for_timeout(200)
    ctx71.close()

    # ---------- ctx72: perfil Directivo: ve y descarga, no registra ni modifica; fuera de la Secretaría, sólo su institución ----------
    ctx72 = b.new_context(viewport={'width':1280,'height':900}, geolocation={'latitude':19.357,'longitude':-99.06,'accuracy':5}, permissions=['geolocation'], timezone_id='America/Mexico_City', accept_downloads=True)
    pg72 = ctx72.new_page(); pg72.on('pageerror', lambda e: errores.append('ctx72: ' + str(e)))
    pg72.goto(BASE); pg72.wait_for_timeout(1200)
    def entrar72(uid):
        if pg72.is_visible('#btn-cuenta'): pg72.click('#btn-cuenta'); pg72.click('#btn-cambiar-perfil'); pg72.wait_for_timeout(300)
        entrar_como(pg72, uid); pg72.wait_for_timeout(700)
    def jornada72(uid, nombre):
        entrar72(uid); iniciar_jornada(pg72, nombre); registrar(pg72, 'ahuehu', 'ESP-0070')
        return pg72.evaluate("async () => { const j = SRP.activa.jornada; await SRP.activa.cambiarEstatus(j, 'cerrada'); SRP.activa.jornada = null; return j.id; }")
    js72 = jornada72('u-cabo-1', 'Directivo Secretaría B158'); ja72 = jornada72('u-cabo-alc', 'Directivo alcaldía B158')
    # La jornada de la Secretaría ya tiene reporte; la de la alcaldía, no
    pg72.evaluate("async id => { const j = await SRP.almacen.uno('jornadas', id); await SRP.almacen.guardarConBitacora('jornadas', Object.assign({}, j, { reporte_en: '2026-10-01T18:00:00.000Z' }), SRP.bitacora.entrada('EDITADO', 'jornada', id, 'Reporte generado')); }", js72)
    entrar72('u-dir-1')
    d72 = pg72.evaluate("""(() => { const p = SRP.permisos, u = SRP.sesion.usuario, nav = document.getElementById('navegacion');
      return { etiqueta: p.de(u).etiqueta, alcance: p.de(u).alcance, vista: SRP.app.vista, registrar: nav.querySelector('[data-vista=registrar]').hidden,
        puede: ['registro.crear', 'jornada.crear', 'catalogo.administrar', 'usuario.administrar', 'carga.masiva'].map(a => p.puede(a)), fotos: p.puede('galeria.descargar'), config: document.querySelector('.pestana[data-vista=configuracion]').hidden }; })()""")
    ok(d72 == {'etiqueta':'Dirección','alcance':'todos','vista':'supervision','registrar':True,'puede':[False]*5,'fotos':True,'config':True},
       'el directivo de la Secretaría entra a Supervisión, ve toda la Ciudad, no tiene «Nuevo registro» ni Configuración y sí Fotografías: %s' % d72)
    pg72.evaluate("SRP.app.mostrarVista('jornadas')"); pg72.wait_for_timeout(700); pg72.evaluate("SRP.jornadas.aplicarAtajo('todas')"); pg72.wait_for_timeout(500)
    n72 = pg72.evaluate("[SRP.jornadas._todas.map(j => j.nombre).sort(), SRP.jornadas._todas.every(j => !SRP.permisos.puede('jornada.editar', j.dato) && !SRP.permisos.puede('jornada.eliminar', j.dato)), !document.getElementById('caja-jornada-org') || true]")
    ok(n72[0] == ['Directivo Secretaría B158', 'Directivo alcaldía B158'] and n72[1], 've las jornadas de todas las instituciones y no puede modificar ninguna: %s' % n72[0])
    pg72.click('#lista-jornadas .jornada:has-text("Directivo alcaldía B158") button'); pg72.wait_for_timeout(900)
    s72 = pg72.evaluate("['btn-jornada-reporte', 'btn-jornada-editar', 'btn-jornada-estado', 'btn-jornada-faltante', 'btn-jornada-siguiente'].map(id => { const e = document.getElementById(id); return !e || e.hidden || !e.offsetParent; })")
    ok(all(s72), 'en una jornada sin reporte el directivo no tiene nada que generar, editar, cerrar ni registrar: %s' % s72)
    pg72.evaluate("SRP.app.mostrarVista('jornadas')"); pg72.wait_for_timeout(600)
    pg72.click('#lista-jornadas .jornada:has-text("Directivo Secretaría B158") button'); pg72.wait_for_timeout(900)
    ok(pg72.is_visible('#btn-jornada-reporte') and pg72.inner_text('#btn-jornada-reporte').strip() == 'Descargar reporte' and pg72.is_hidden('#btn-jornada-editar'), 'en una jornada con reporte el botón dice «Descargar reporte»')
    pg72.click('#btn-jornada-reporte'); pg72.wait_for_timeout(900)
    ok(pg72.is_visible('#dlg-previa') and pg72.is_hidden('#dlg-cierre') and pg72.is_hidden('#btn-previa-corregir') and pg72.inner_text('#btn-previa-generar').strip() == 'Descargar PDF', 'abre la vista previa sin pasar por el cierre, sin «Corregir datos de cierre» y con «Descargar PDF»')
    antes72 = pg72.evaluate("async id => [(await SRP.almacen.uno('jornadas', id)).reporte_en, (await SRP.almacen.todos('bitacora')).length]", js72)
    with pg72.expect_download(timeout=60000) as dl72: pg72.click('#btn-previa-generar')
    pg72.wait_for_timeout(800)
    despues72 = pg72.evaluate("async id => [(await SRP.almacen.uno('jornadas', id)).reporte_en, (await SRP.almacen.todos('bitacora')).length]", js72)
    ok(dl72.value.suggested_filename.endswith('.pdf') and antes72 == despues72 and 'Reporte descargado' in pg72.inner_text('#aviso'), 'descarga el PDF y la jornada no cambia: ni la fecha del reporte ni el historial: %s' % despues72)
    # Registros: ve todo, sin editar ni eliminar
    pg72.evaluate("SRP.app.mostrarVista('registros')"); pg72.wait_for_timeout(800)
    r72 = pg72.evaluate("[document.getElementById('titulo-registros') ? document.getElementById('titulo-registros').textContent : '', SRP.registros.visibles.length, SRP.registros.visibles.some(r => SRP.permisos.puede('registro.editar', r) || SRP.permisos.puede('registro.eliminar', r) || SRP.permisos.puede('registro.sustituir', r))]")
    ok(r72[1] == 2 and r72[2] is False, 've los dos árboles y no puede editar, eliminar ni sustituir ninguno: %s' % r72)
    # El directivo de una alcaldía: sólo lo de su institución
    entrar72('u-dir-alc')
    pg72.evaluate("SRP.app.mostrarVista('jornadas')"); pg72.wait_for_timeout(700); pg72.evaluate("SRP.jornadas.aplicarAtajo('todas')"); pg72.wait_for_timeout(500)
    a72 = pg72.evaluate("[SRP.permisos.de(SRP.sesion.usuario).alcance, SRP.jornadas._todas.map(j => j.nombre), SRP.indicadores.cabosAsignados(SRP.sesion.usuario)]")
    pg72.evaluate("SRP.app.mostrarVista('registros')"); pg72.wait_for_timeout(800)
    ra72 = pg72.evaluate("[SRP.registros.visibles.length, SRP.registros.visibles.every(r => SRP.ref.usuarioPorId[r.cabo_id].organizacion_id === 'o-alc-09007')]")
    ok(a72 == ['institucion', ['Directivo alcaldía B158'], ['u-cabo-alc']] and ra72 == [1, True], 'el directivo de una alcaldía ve sólo las jornadas, los árboles y los cabos de su institución: %s %s' % (a72, ra72))
    # En Usuarios, el perfil se ofrece dentro y fuera de la Secretaría
    entrar72('u-admin-1'); pg72.evaluate("SRP.app.mostrarVista('usuarios')"); pg72.wait_for_timeout(700)
    u72 = pg72.evaluate("[Object.keys(SRP.PERFILES), SRP.PERFILES.DIRECTIVO.etiqueta, SRP.ref.usuarios.filter(u => u.perfil === 'DIRECTIVO').map(u => u.id).sort()]")
    ok(u72 == [['CABO','COORDINADOR','DIRECTIVO','ADMIN'], 'Dirección', ['u-dir-1','u-dir-alc']], 'el catálogo de perfiles tiene cuatro, con «Dirección», y hay una cuenta de prueba en la Secretaría y otra en una alcaldía: %s' % u72)
    ctx72.close()

    # ---------- ctx73: cada catálogo en su tabla: la migración reparte la tabla única sin perder nada ----------
    ctx73 = b.new_context(viewport={'width':1280,'height':900}, timezone_id='America/Mexico_City')
    pg73 = ctx73.new_page(); err73 = []
    pg73.on('pageerror', lambda e: err73.append(str(e))); pg73.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err73.append(m.text))
    pg73.route('**/*.js*', lambda r: r.abort())
    pg73.goto(BASE); pg73.wait_for_timeout(500)
    pg73.evaluate("""() => new Promise((ok, no) => { const r = indexedDB.open('srp_db', 7);
      r.onupgradeneeded = () => { const db = r.result;
        const pl = db.createObjectStore('plantaciones', { keyPath: 'id' }); ['estatus', 'jornada_id'].forEach(i => pl.createIndex(i, i));
        const us = db.createObjectStore('usuarios', { keyPath: 'id' }); const ca = db.createObjectStore('catalogos', { keyPath: 'id' });
        db.createObjectStore('bitacora', { keyPath: 'id' }).createIndex('entidad_id', 'entidad_id');
        const jo = db.createObjectStore('jornadas', { keyPath: 'id' }); jo.createIndex('cabo_id', 'cabo_id');
        const base = { activo: true, creado_por_id: 'u-admin-1', fecha_creacion: '2026-09-01T09:00:00-06:00', editado_por_id: null, fecha_ultima_edicion: null };
        us.put({ id: 'u-admin-1', correo: 'administracion@ejemplo.local', nombre_completo: 'Administración SIA Ejemplo', organizacion_id: 'o-sedema', area_id: 'a-b160', cargo_rol: 'Administración global', perfil: 'ADMIN', coordinadores_ids: [], activo: true, fecha_creacion: '2026-09-01T09:00:00-06:00', creado_por_id: null, fecha_ultima_edicion: null, editado_por_id: null });
        ca.put(Object.assign({ id: 'p-b160', tipo: 'programa', clave: 'B160', nombre: 'Programa B160', tipos_organizacion: ['Alcaldía'] }, base));
        ca.put(Object.assign({ id: 'a-b160', tipo: 'area', clave: 'AREA_B160', nombre: 'Área B160' }, base));
        ca.put(Object.assign({ id: 'ESP-9001', tipo: 'especie', clave: 'ESP-9001', nombre: 'Árbol B160', nombre_cientifico: 'Arbor centum', otros_nombres_comunes: '', tipo_distribucion: 'Nativa', formadecrecimiento: 'Árbol', id_snib: null, id_enciclovida: null }, base));
        ca.put(Object.assign({ id: 'v-B160', tipo: 'vehiculo', clave: 'B160', nombre: 'B 160', modelo: 'Dodge', tipo_vehiculo: 'Pipa' }, base));
        ca.put(Object.assign({ id: 'o-b160', tipo: 'organizacion', clave: 'ORG_B160', nombre: 'Institución B160', tipo_organizacion: 'Empresa privada' }, base));
        ca.put(Object.assign({ id: 's-b160', tipo: 'solicitante', clave: 'SOL_B160', nombre: 'Solicitante B160', tipo_solicitante: 'Vecinos' }, base));
        jo.put({ id: 'jr-b160', nombre: 'Jornada B160', cabo_id: 'u-admin-1', fecha: '2026-09-20', estatus: 'cerrada', programa_id: 'p-b160', vehiculo_id: 'v-B160', organizacion_id: 'o-b160', solicitante_id: 's-b160', origen: 'PROGRAMA' }); };
      r.onsuccess = () => { r.result.close(); ok(true); }; r.onerror = () => no(r.error); })""")
    pg73.unroute('**/*.js*'); pg73.reload(); pg73.wait_for_timeout(1800)
    m73 = pg73.evaluate("""async () => { const A = SRP.almacen, fila = async (t, id) => await A.uno(t, id);
      const filas = { programas: await fila('programas', 'p-b160'), areas: await fila('areas', 'a-b160'), especies: await fila('especies', 'ESP-9001'), vehiculos: await fila('vehiculos', 'v-B160'), instituciones: await fila('instituciones', 'o-b160'), solicitantes: await fila('solicitantes', 's-b160') };
      const usos = await SRP.ref.usosDe('catalogos');
      return { v: A.db.version, tablas: [...A.db.objectStoreNames].sort(), todas: Object.values(filas).every(Boolean), sinTipo: Object.values(filas).every(f => f && !('tipo' in f)),
        propios: [filas.programas.tipos_organizacion, filas.vehiculos.modelo, filas.instituciones.tipo_organizacion, filas.solicitantes.tipo_solicitante, filas.especies.nombre_cientifico],
        ajenos: ['modelo', 'nombre_cientifico', 'tipo_organizacion'].some(k => k in filas.areas),
        memoria: ['p-b160', 'a-b160', 'ESP-9001', 'v-B160', 'o-b160', 's-b160'].map(id => (SRP.ref.catalogoPorId[id] || {}).tipo),
        usos: ['p-b160', 'v-B160', 'o-b160', 's-b160', 'a-b160'].map(id => usos[id] || null), uno: (await A.catalogo('v-B160')).tipo }; }""")
    ok(m73['v'] == 12 and 'catalogos' not in m73['tablas'] and m73['tablas'] == sorted(['plantaciones','usuarios','bitacora','jornadas','programas','areas','especies','vehiculos','instituciones','solicitantes','envios','ajustes']),
       'la base queda en la versión 12, con sus diez tablas, la cola de envío y el sello del servidor, y sin la tabla única de catálogos: %s' % m73['tablas'])
    ok(m73['todas'] and m73['sinTipo'] and m73['propios'] == [['Alcaldía'], 'Dodge', 'Empresa privada', 'Vecinos', 'Arbor centum'] and m73['ajenos'] is False,
       'cada catálogo pasó a su tabla con sus campos, sin `tipo` y sin campos de otro catálogo: %s' % m73['propios'])
    ok(m73['memoria'] == ['programa', 'area', 'especie', 'vehiculo', 'organizacion', 'solicitante'] and m73['uno'] == 'vehiculo',
       'en memoria cada renglón sigue diciendo de qué catálogo es: %s' % m73['memoria'])
    ok(m73['usos'] == [{'jornadas': 1}, {'jornadas': 1}, {'jornadas': 1}, None, {'usuarios': 1}],
       'el uso de cada valor se cuenta contra su tabla; el solicitante de una jornada que no es solicitud se suelta: %s' % m73['usos'])
    # La pantalla de Catálogos sigue igual: guardar, desactivar y eliminar escriben en la tabla del catálogo
    pg73.select_option('#sel-usuario-prueba', 'u-admin-1'); pg73.click('#btn-entrar-prueba'); pg73.wait_for_timeout(700)
    g73 = pg73.evaluate("""async () => { const A = SRP.almacen;
      await A.guardarCatalogo({ id: 'a-nueva-b160', tipo: 'area', clave: 'NUEVA_B160', nombre: 'Área nueva B160', activo: true, creado_por_id: 'u-admin-1', fecha_creacion: SRP.util.ahoraISO(), editado_por_id: null, fecha_ultima_edicion: null, modelo: 'no debe guardarse' }, SRP.bitacora.entrada('CREADO', 'catalogo', 'a-nueva-b160', 'prueba'));
      const f = await A.uno('areas', 'a-nueva-b160'), enOtra = await A.uno('programas', 'a-nueva-b160');
      await A.borrarCatalogo({ id: 'a-nueva-b160', tipo: 'area' }, SRP.bitacora.entrada('ELIMINADO', 'catalogo', 'a-nueva-b160', 'prueba'));
      return [!!f, 'tipo' in f, 'modelo' in f, !!enOtra, !!(await A.uno('areas', 'a-nueva-b160')), (await A.catalogos()).length === SRP.ref.catalogos.length]; }""")
    ok(g73 == [True, False, False, False, False, True], 'guardar y eliminar un valor escriben en su tabla, sin `tipo` ni campos ajenos: %s' % g73)
    ok(err73 == [], 'la migración y la pantalla corren sin errores de consola: %s' % err73[:2])
    ctx73.close()

    # ---------- ctx74: menos filtros: seis atajos de periodo y una sola lista de instituciones ----------
    ctx74 = b.new_context(viewport={'width':390,'height':844}, timezone_id='America/Mexico_City')
    pg74 = ctx74.new_page(); err74 = []
    pg74.on('pageerror', lambda e: err74.append(str(e)))
    pg74.goto(BASE); pg74.wait_for_timeout(1200)
    pg74.select_option('#sel-usuario-prueba', 'u-admin-1'); pg74.click('#btn-entrar-prueba'); pg74.wait_for_timeout(900)
    pg74.evaluate("async () => { await SRP.demo.cargar(); }"); pg74.wait_for_timeout(600)
    medir74 = """(id) => { const cs = [...document.querySelectorAll('#' + id + ' .chip')]; const r = cs.map(c => c.getBoundingClientRect());
      return { textos: cs.map(c => c.firstChild.textContent.trim()), renglones: new Set(r.map(x => Math.round(x.top))).size, alto: Math.min(...r.map(x => Math.round(x.height))), ancho: document.documentElement.scrollWidth }; }"""
    for vista, caja, primero in (('jornadas', 'jornada-atajos', 'Todas'), ('registros', 'filtro-atajos', 'Todos')):
        pg74.evaluate("v => SRP.app.mostrarVista(v)", vista); pg74.wait_for_timeout(900)
        if vista == 'registros': abrir_filtros(pg74)
        t74 = pg74.evaluate(medir74, caja)
        ok(t74['textos'] == [primero, 'Hoy', 'Un día', 'Un periodo'] and t74['renglones'] == 1 and t74['alto'] >= 44 and t74['ancho'] <= 390,
           'en el teléfono, %s lleva cuatro atajos en un renglón, con área de toque y sin salirse de lado: %s' % (vista, t74))
    n74 = pg74.evaluate("""() => [...document.querySelectorAll('section[id^=vista-]')].map(s => [s.id.replace('vista-', ''), [...s.querySelectorAll('select, input[type=search], .chips[role=group]')].filter(e => !e.closest('form, dialog') && e.id && !e.id.endsWith('-orden-lista')).length]).filter(x => x[1] && x[0] !== 'acceso')""")
    ok(all(n <= 8 for _, n in n74) and not pg74.evaluate("['jornada-anio', 'jornada-mes', 'jornada-reporte', 'jornada-filtro-prioridad', 'jornada-tipo-org', 'filtro-anio', 'filtro-mes', 'filtro-tipo-org', 'sup-tipo', 'usr-filtro-tipo'].some(id => document.getElementById(id))"),
       'ninguna vista pasa de ocho filtros, y no hay filtros de año, mes, reporte, prioridad ni tipo de institución: %s' % n74)
    pg74.evaluate("SRP.app.mostrarVista('jornadas')"); pg74.wait_for_timeout(700)
    pg74.click('#jornada-atajos [data-atajo=periodo]'); pg74.click('#jornada-periodo [data-rapido=anio]')
    esperar(pg74, "SRP.jornadas.lista.length > 0 && !!document.querySelector('#jornada-fichas button[data-quitar=periodo]')", 15000)   # si no llegan, la comprobación lo dice
    f74 = pg74.evaluate("[document.getElementById('jornada-fichas').textContent, SRP.jornadas.lista.length]")
    pg74.click('#jornada-fichas button[data-quitar=periodo]')
    esperar(pg74, "document.querySelector('#jornada-atajos [data-atajo=todas]').getAttribute('aria-pressed') === 'true'", 15000)
    ok(pg74.evaluate("SRP.util.fechaHoy().slice(0, 4)") in f74[0] and f74[1] > 0 and pg74.get_attribute('#jornada-atajos [data-atajo=todas]', 'aria-pressed') == 'true',
       '«Este año» deja su ficha con el año, y quitarla vuelve a «Todas»: %s' % f74[0])
    pg74.set_viewport_size({'width': 1280, 'height': 900}); pg74.wait_for_timeout(400)
    ok(pg74.evaluate(medir74, 'jornada-atajos')['renglones'] == 1, 'con ancho, los cuatro atajos siguen en un renglón')
    ok(err74 == [], 'sin errores de consola: %s' % err74[:2])
    ctx74.close()

    # ---------- ctx75: Supervisión y «Mi avance» en resumen, con los desgloses plegados ----------
    ctx75 = b.new_context(viewport={'width':390,'height':844}, timezone_id='America/Mexico_City')
    pg75 = ctx75.new_page(); err75 = []
    pg75.on('pageerror', lambda e: err75.append(str(e)))
    pg75.goto(BASE); pg75.wait_for_timeout(1200)
    pg75.select_option('#sel-usuario-prueba', 'u-admin-1'); pg75.click('#btn-entrar-prueba'); pg75.wait_for_timeout(900)
    pg75.evaluate("async () => { await SRP.demo.cargar(); }"); pg75.wait_for_timeout(600)
    pg75.evaluate("SRP.app.mostrarVista('supervision')"); esperar(pg75, "!!SRP.supervision.modelo && !!document.querySelector('.sup-seccion')", 8000)
    anio_con_datos(pg75)
    s75 = pg75.evaluate("""() => { const v = document.getElementById('vista-supervision'), q = x => [...v.querySelectorAll(x)];
      const acc = document.getElementById('sup-acciones'), cif = v.querySelector('.sup-cifras'), ava = document.getElementById('sup-t-avance');
      return { alto: v.scrollHeight, ancho: document.documentElement.scrollWidth, cifras: q('.sup-cifra').length,
        secciones: q('details[data-seccion]').map(d => d.dataset.seccion), abiertas: q('details[data-seccion][open]').map(d => d.dataset.seccion),
        resumenes: q('details[data-seccion] > summary .sup-resumen').every(x => x.textContent.trim().length > 3),
        acciones: !!(cif.compareDocumentPosition(acc) & 4) && !!(acc.compareDocumentPosition(ava) & 4),
        activos: q('.sup-seccion-cuerpo > .sup-tabla-caja .sup-tabla-cabos tbody tr').length, sin: q('.sup-sin-jornadas tbody tr').length, cabos: SRP.supervision.modelo.porCabo.length,
        listaJornadas: !!document.getElementById('sup-t-jornadas'), enlace: !!v.querySelector('button[data-ver-jornadas]') }; }""")
    ok(s75['alto'] <= 5 * 844 and s75['ancho'] <= 390 and s75['cifras'] == 4 and s75['abiertas'] == ['cabos'] and len(s75['secciones']) >= 6 and s75['resumenes'],
       'en el teléfono, Supervisión cabe en pocas pantallas: cuatro cifras y los desgloses plegados, cada uno con su dato principal; sólo «Por cabo» abierto: %s px, %s' % (s75['alto'], s75['secciones']))
    ok(s75['acciones'], 'las descargas van bajo las cifras, antes de la gráfica y de los desgloses')
    ok(s75['activos'] + s75['sin'] == s75['cabos'] and s75['activos'] > 0 and not s75['listaJornadas'] and s75['enlace'],
       '«Por cabo» lista a quienes tuvieron jornadas y junta aparte a los %s que no; la lista de jornadas da paso a un enlace' % s75['sin'])
    pg75.click('details[data-seccion=alcaldias] > summary'); pg75.wait_for_timeout(900)
    m75 = pg75.evaluate("""() => { const c = document.getElementById('sup-mapa').getBoundingClientRect(); const t = document.querySelector('details[data-seccion=alcaldias] .sup-tabla');
      const r = [...t.querySelectorAll('tbody tr')].map(x => x.getBoundingClientRect()); const td = t.querySelector('tbody td').getBoundingClientRect();
      return [c.width > 200 && c.height > 200, !!document.querySelector('#sup-mapa path.sup-alcaldia'), r.every(x => x.right <= 390), td.width > 150, document.documentElement.scrollWidth]; }""")
    ok(m75[:4] == [True, True, True, True] and m75[4] <= 390, 'al abrir «Por alcaldía» se dibuja su mapa y la tabla se lee en renglones, sin partir nombres ni salirse de lado: %s' % m75)
    # Cerrar y volver a abrir una sección con mapa lo dibuja de nuevo, sin errores
    for sec75 in ('prioridad', 'alcaldias'):
        for _ in range(3 if sec75 == 'prioridad' else 2):
            pg75.click('details[data-seccion=%s] > summary' % sec75); pg75.wait_for_timeout(500)
    r75 = pg75.evaluate("[!!document.querySelector('#sup-mapa-prioridad path.pri-colonia'), !!document.querySelector('#sup-mapa path.sup-alcaldia'), SRP.prioritarias.controles.length]")
    ok(r75[0] and r75[1] and r75[2] <= 2 and err75 == [], 'cerrar y reabrir «Por prioridad» y «Por alcaldía» vuelve a dibujar sus mapas, sin errores: %s %s' % (r75, err75[:1]))
    pg75.click('details[data-seccion=prioridad] > summary'); pg75.wait_for_timeout(400)
    mes_con_datos(pg75)
    ok(sorted(pg75.evaluate("[...document.querySelectorAll('details[data-seccion][open]')].map(d => d.dataset.seccion)")) == ['alcaldias', 'cabos'], 'lo que se abrió sigue abierto al cambiar de periodo')
    p75 = pg75.evaluate("[SRP.supervision.periodo.desde, SRP.supervision.periodo.hasta]")
    pg75.click('button[data-ver-jornadas]'); pg75.wait_for_timeout(1500)
    j75 = pg75.evaluate("[SRP.app.vista, SRP.jornadas.filtro.desde, SRP.jornadas.filtro.hasta, document.querySelector('#jornada-atajos [data-atajo=periodo]').getAttribute('aria-pressed'), SRP.jornadas.lista.every(j => j.fecha >= SRP.jornadas.filtro.desde && j.fecha <= SRP.jornadas.filtro.hasta)]")
    ok(j75 == ['jornadas', p75[0], p75[1], 'true', True], '«Ver las jornadas del periodo» abre Jornadas con ese mismo periodo: %s' % j75)
    pg75.evaluate("SRP.jornadas.quitarFiltros(false)")
    # El cabo: tres cifras, sin pedidos ni constancia de cambios ni tabla CSV; conserva sus mapas
    pg75.evaluate("SRP.sesion.iniciar(SRP.ref.usuarioPorId['u-cabo-1'])"); pg75.reload(); pg75.wait_for_timeout(1800)
    pg75.evaluate("SRP.app.mostrarVista('supervision')"); esperar(pg75, "!!SRP.supervision.modelo && !!document.querySelector('.sup-cifras')", 8000)
    pg75.click('#sup-tipos .chip[data-tipo=todo]'); pg75.wait_for_timeout(1500)
    c75 = pg75.evaluate("""() => { const v = document.getElementById('vista-supervision'), q = x => [...v.querySelectorAll(x)];
      return { titulo: document.getElementById('titulo-supervision').textContent, cifras: q('.sup-cifra').length, abiertas: q('details[data-seccion][open]').length,
        secciones: q('details[data-seccion]').map(d => d.dataset.seccion), csv: document.getElementById('btn-sup-csv').hidden,
        calidad: document.getElementById('sup-t-calidad').textContent, texto: v.querySelector('details[data-seccion=calidad]').textContent, alto: v.scrollHeight }; }""")
    ok(c75['titulo'] == 'Mi avance' and c75['cifras'] == 3 and c75['abiertas'] == 0 and 'solicitudes' not in c75['secciones'] and 'cabos' not in c75['secciones'] and c75['csv']
       and c75['calidad'] == 'Mis registros' and 'Eliminados' not in c75['texto'] and 'Ediciones' not in c75['texto'] and c75['alto'] <= 3 * 844,
       '«Mi avance» del cabo: tres cifras, todo plegado, sin pedidos, eliminados, ediciones ni CSV: %s px, %s' % (c75['alto'], c75['secciones']))
    pg75.click('details[data-seccion=alcaldias] > summary'); pg75.click('details[data-seccion=prioridad] > summary'); pg75.wait_for_timeout(1200)
    ok(pg75.evaluate("!!document.querySelector('#sup-mapa .leaflet-pane, #sup-mapa.leaflet-container') && !!document.querySelector('#sup-mapa-prioridad .leaflet-pane, #sup-mapa-prioridad.leaflet-container')"),
       'el cabo conserva los dos mapas, dentro de sus secciones')
    pg75.set_viewport_size({'width': 1280, 'height': 900})
    pg75.evaluate("SRP.sesion.iniciar(SRP.ref.usuarioPorId['u-admin-1'])"); pg75.reload(); pg75.wait_for_timeout(1800)
    pg75.evaluate("SRP.app.mostrarVista('supervision')"); esperar(pg75, "!!SRP.supervision.modelo && !!document.querySelector('.sup-seccion')", 8000); pg75.wait_for_timeout(600)
    # En «Todo», para que haya tablas sea el día que sea: la semana en curso puede no tener jornadas cerradas
    pg75.click('#sup-tipos .chip[data-tipo=todo]'); esperar(pg75, "!!document.querySelector('.sup-tabla thead')", 8000)
    ok(pg75.evaluate("[...document.querySelectorAll('details[data-seccion]')].every(d => d.open) && getComputedStyle(document.querySelector('.sup-tabla thead')).position !== 'absolute'"),
       'con ancho, los desgloses se muestran abiertos y las tablas conservan sus columnas')
    ok(err75 == [], 'sin errores de consola: %s' % err75[:2])
    ctx75.close()

    # ---------- ctx76: eliminar un valor de catálogo pide escribir ELIMINAR ----------
    ctx76 = b.new_context(viewport={'width':390,'height':844}, timezone_id='America/Mexico_City')
    pg76 = ctx76.new_page(); err76 = []
    pg76.on('pageerror', lambda e: err76.append(str(e)))
    pg76.goto(BASE); pg76.wait_for_timeout(1200)
    pg76.select_option('#sel-usuario-prueba', 'u-admin-1'); pg76.click('#btn-entrar-prueba'); pg76.wait_for_timeout(900)
    pg76.evaluate("""async () => { await SRP.almacen.guardarCatalogo({ id: 'p-b164', tipo: 'programa', clave: 'B164', nombre: 'Programa sin uso B164', activo: true, creado_por_id: 'u-admin-1', fecha_creacion: SRP.util.ahoraISO() }, null);
      await SRP.ref.recargar(); }"""); pg76.evaluate("(() => { SRP.catalogos.eliminar(SRP.ref.catalogoPorId['p-b164']); })()"""); pg76.wait_for_timeout(900)
    e76 = pg76.evaluate("[document.getElementById('dlg-confirmar').open, !document.getElementById('dlg-confirmar-escribir').hidden, document.getElementById('confirmar-palabra-etiqueta').textContent, document.getElementById('btn-confirmar-si').disabled, document.activeElement.id, document.documentElement.scrollWidth]")
    ok(e76[:2] == [True, True] and e76[2] == 'Para confirmar, escriba ELIMINAR' and e76[3] and e76[4] == 'confirmar-palabra' and e76[5] <= 390, 'eliminar del catálogo pide escribir ELIMINAR; el botón espera: %s' % e76[2])
    pg76.screenshot(path=sal('b164_confirmar.png'))
    pg76.fill('#confirmar-palabra', 'ELIMINA'); pg76.wait_for_timeout(100); a76 = pg76.is_disabled('#btn-confirmar-si')
    pg76.click('#btn-confirmar-no'); pg76.wait_for_timeout(400)
    ok(a76 and pg76.evaluate("!!SRP.ref.catalogoPorId['p-b164']"), 'con la palabra incompleta no se activa, y «Cancelar» lo deja como estaba')
    pg76.evaluate("(() => { SRP.catalogos.eliminar(SRP.ref.catalogoPorId['p-b164']); })()"); pg76.wait_for_timeout(900)
    v76 = pg76.input_value('#confirmar-palabra'); pg76.fill('#confirmar-palabra', 'eliminar'); pg76.keyboard.press('Enter'); pg76.wait_for_timeout(900)
    ok(v76 == '' and pg76.evaluate("(async () => !(await SRP.almacen.uno('programas', 'p-b164')))()"), 'al volver a abrir, el campo viene vacío; escrita la palabra, Intro elimina')
    # Una confirmación que sí se deshace no pide escribir, y su botón queda activo
    pg76.evaluate("(() => { SRP.app.confirmar({ pregunta: '¿Cerrar?', boton: 'Cerrar', icono: 'candado' }); })()"); pg76.wait_for_timeout(300)
    ok(pg76.is_hidden('#dlg-confirmar-escribir') and not pg76.is_disabled('#btn-confirmar-si'), 'las demás confirmaciones no piden escribir nada')
    pg76.click('#btn-confirmar-no')
    ok(err76 == [], 'sin errores de consola: %s' % err76[:2])
    ctx76.close()

    # ---------- ctx77: la base pasa a la versión 9; espejos de campos en cada pantalla que escribe ----------
    ctx77 = b.new_context(viewport={'width':390,'height':844}, timezone_id='America/Mexico_City')
    pg77 = ctx77.new_page(); err77 = []
    pg77.on('pageerror', lambda e: err77.append(str(e)))
    pg77.goto(BASE); pg77.wait_for_timeout(1300)
    # Una base en la versión 8, con una jornada de pedido especial, otra programada y sus árboles
    pg77.evaluate("""async () => { SRP.almacen.db.close(); await new Promise(r => { const q = indexedDB.deleteDatabase(SRP.CONFIG.DB_NOMBRE); q.onsuccess = q.onerror = q.onblocked = () => r(); });
      await new Promise((ok, no) => { const q = indexedDB.open(SRP.CONFIG.DB_NOMBRE, 8);
        q.onupgradeneeded = () => { const db = q.result; db.createObjectStore('plantaciones', { keyPath: 'id' }).createIndex('jornada_id', 'jornada_id');
          ['usuarios', 'bitacora', 'jornadas', 'programas', 'areas', 'especies', 'vehiculos', 'instituciones', 'solicitantes'].forEach(t => db.createObjectStore(t, { keyPath: 'id' }));
          const tx = q.transaction; tx.objectStore('plantaciones').createIndex('estatus', 'estatus'); tx.objectStore('jornadas').createIndex('cabo_id', 'cabo_id'); tx.objectStore('bitacora').createIndex('entidad_id', 'entidad_id');
          const j = (id, extra) => tx.objectStore('jornadas').put(Object.assign({ id, nombre: 'Jornada ' + id, cabo_id: 'u-cabo-1', organizacion_id: 'o-sedema', programa_id: 'p-refor', fecha: '2026-09-20', estatus: 'cerrada', fecha_inicio: '2026-09-20T09:00:00-06:00', fecha_cierre: '2026-09-20T13:00:00-06:00', arboles_previstos: 2, puntos_revisados: [], relevos: [] }, extra));
          j('j-ped', { origen: 'PEDIDO', solicitante_id: 's-sobse', solicitante_otro: '', pedido_descripcion: 'Camellón' });
          j('j-pro', { origen: 'PROGRAMADA', solicitante_id: null, solicitante_otro: '', pedido_descripcion: '' });
          const a = (id, jor) => tx.objectStore('plantaciones').put({ id, jornada_id: jor, estatus: 'activo', cabo_id: 'u-cabo-1', programa_id: 'p-refor', lat: 19.4, lng: -99.1, fecha_plantacion: '2026-09-20', fecha_registro: '2026-09-20T10:00:00-06:00', especie_id: 'ESP-0002', especie_otra: '', comentarios: '', punto_origen: 'manual' });
          a('a-ped-1', 'j-ped'); a('a-ped-2', 'j-ped'); a('a-pro-1', 'j-pro'); };
        q.onsuccess = () => { q.result.close(); ok(); }; q.onerror = () => no(q.error); }); }""")
    pg77.reload(); pg77.wait_for_timeout(1800)
    m77 = pg77.evaluate("""async () => { const A = SRP.almacen, p = await A.uno('jornadas', 'j-ped'), q = await A.uno('jornadas', 'j-pro'), ar = await A.todos('plantaciones');
      return { v: A.db.version, ped: [p.programa_id, 'origen' in p, 'pedido_descripcion' in p, p.solicitante_id, p.solicitud_descripcion], pro: [q.programa_id, 'origen' in q, q.solicitud_descripcion],
        arboles: Object.fromEntries(ar.map(a => [a.id, a.programa_id])), programa: !!(await A.uno('programas', 'p-solicitud')) }; }""")
    ok(m77['v'] == 12 and m77['ped'] == ['p-solicitud', False, False, 's-sobse', 'Camellón'] and m77['pro'] == ['p-refor', False, ''] and m77['arboles'] == {'a-ped-1': 'p-solicitud', 'a-ped-2': 'p-solicitud', 'a-pro-1': 'p-refor'} and m77['programa'],
       'la migración 9 pasa el pedido especial al programa «Solicitud especial», con sus árboles, conserva solicitante y descripción y retira el origen: %s' % m77)
    # Espejos: «Iniciar jornada», la ficha de la jornada, y el alta de una cuenta y de un valor de catálogo
    pg77.select_option('#sel-usuario-prueba', 'u-cabo-1'); pg77.click('#btn-entrar-prueba'); pg77.wait_for_timeout(900)
    pg77.evaluate("SRP.app.mostrarVista('registrar')"); pg77.wait_for_timeout(600)
    if pg77.is_hidden('#panel-iniciar-jornada'):
        pg77.click('#btn-jornada-cambiar'); pg77.wait_for_timeout(200); pg77.click('#btn-cambiar-nueva'); pg77.wait_for_timeout(300)
    pg77.fill('#ini-nombre', 'Espejo B166'); pg77.wait_for_timeout(200)
    ESP77 = """sel => { const d = document.querySelector(sel + ' [data-espejo] details'); if (!d) return null; const filas = d.querySelectorAll('.espejo-ocultos tbody tr');
      const f = [...filas].map(tr => [tr.cells[0].textContent, tr.cells[1].textContent]);
      return { titulo: d.querySelector('.espejo-destino').textContent, campos: f.map(x => x[0]), valores: Object.fromEntries(f), sinNota: [...filas].filter(tr => !tr.cells[2].textContent.trim()).map(tr => tr.cells[0].textContent),
        visibles: [...d.querySelectorAll('.espejo-visibles tbody tr')].map(tr => tr.cells[0].textContent) }; }"""
    e77 = pg77.evaluate(ESP77, '#panel-iniciar-jornada')
    ok(e77 and 'tabla jornadas' in e77['titulo'] and 'nombre' in e77['visibles'] and e77['valores']['id'] == '(se fija al iniciar)' and e77['valores']['cabo_id'] == 'u-cabo-1' and 'nombre' not in e77['campos'] and 'origen' not in e77['campos'] and e77['sinNota'] == [],
       '«Iniciar jornada» enseña los campos que se guardarían y no se ven, cada uno con su nota: %s campos' % len(e77['campos'] if e77 else []))
    pg77.evaluate("SRP.app.mostrarVista('jornadas')"); pg77.wait_for_timeout(1000)
    pg77.evaluate("async () => { SRP.jornadas.aplicarAtajo('todas'); await SRP.jornadas.abrir('j-ped'); }"); pg77.wait_for_timeout(1500)
    f77 = pg77.evaluate(ESP77, '#ficha-col-lista')
    ok(f77 and f77['valores']['id'] == 'j-ped' and f77['valores']['organizacion_id'] == 'o-sedema' and 'solicitante_id' not in f77['campos'] and f77['sinNota'] == [],
       'la ficha de la jornada enseña los campos guardados que no se ven: %s' % (f77 and f77['campos'][:6]))
    # La simbología del mapa dice sólo los tipos de punto que hay; el control de la colonia es un solo botón
    l77 = pg77.evaluate("""() => { const p = document.getElementById('jornada-leyenda'); const vis = [...p.querySelectorAll('span')].filter(s => !s.hidden).map(s => s.textContent.trim());
      const tonos = [...new Set([...document.querySelectorAll('#jornada-mapa .pin-num span')].map(s => s.dataset.tono))];
      const caja = document.querySelector('#jornada-mapa .pri-capas');
      return [vis, tonos, !!caja && !caja.querySelector('[data-pri=nivel]') && !!caja.querySelector('[data-pri=opacidad]'), !!caja && caja.querySelectorAll('button').length === 1]; }""")
    ok(len(l77[0]) == len(l77[1]) >= 1 and 'Sustituto' not in l77[0] and 'Lejos del resto' not in l77[0], 'la simbología del mapa de la jornada dice sólo los tipos de punto que hay: %s' % l77[0])
    ok(l77[2] and l77[3], 'en la ficha, el control de capas es un solo botón, con opacidad y sin niveles')
    pg77.evaluate("SRP.sesion.iniciar(SRP.ref.usuarioPorId['u-admin-1'])"); pg77.reload(); pg77.wait_for_timeout(1800)
    pg77.evaluate("SRP.app.mostrarVista('usuarios')"); pg77.wait_for_timeout(1000)
    pg77.evaluate("SRP.usuarios.abrirFormulario(null)"); pg77.wait_for_timeout(500)
    u77 = pg77.evaluate(ESP77, '#form-usuario')
    pg77.evaluate("document.getElementById('dlg-usuario').close(); SRP.usuarios.abrirFormulario(SRP.ref.usuarioPorId['u-cabo-1'])"); pg77.wait_for_timeout(500)
    u77b = pg77.evaluate(ESP77, '#form-usuario')
    pg77.evaluate("document.getElementById('dlg-usuario').close()")
    ok(u77 and u77['campos'] == ['id', 'activo', 'creado_por_id', 'fecha_creacion', 'editado_por_id', 'fecha_ultima_edicion'] and u77['valores']['id'] == '(se fija al guardar)' and u77b['valores']['id'] == 'u-cabo-1' and u77['sinNota'] == [],
       'el alta y la edición de una cuenta enseñan lo que pone el sistema: %s' % (u77 and u77['valores']))
    pg77.evaluate("SRP.app.mostrarVista('catalogos')"); pg77.wait_for_timeout(1000)
    pg77.evaluate("SRP.catalogos.abrirFormulario(SRP.ref.catalogoPorId['p-solicitud'])"); pg77.wait_for_timeout(500)
    c77 = pg77.evaluate(ESP77, '#form-catalogo')
    pg77.evaluate("document.getElementById('dlg-catalogo').close()")
    ok(c77 and 'tabla programas' in c77['titulo'] and c77['valores']['id'] == 'p-solicitud' and 'nombre' not in c77['campos'] and 'nombre' in c77['visibles'], 'la edición de un valor de catálogo dice su tabla y lo que pone el sistema: %s' % (c77 and c77['titulo']))
    # «Sustituir árbol» no se parte en dos renglones
    pg77.evaluate("SRP.app.mostrarVista('registros')"); pg77.wait_for_timeout(1200)
    pg77.evaluate("SRP.registros.aplicarAtajo('todos')"); pg77.wait_for_timeout(800)
    pg77.locator('#lista-registros .registro').first.click(); pg77.wait_for_timeout(700)
    b77 = pg77.evaluate("""() => { const p = document.getElementById('detalle-pie'); const bs = [...p.querySelectorAll('.btn')].filter(b => !b.hidden).map(b => { const r = b.getBoundingClientRect(); return [b.textContent.trim(), Math.round(r.height), Math.round(r.right)]; });
      return [bs, document.documentElement.scrollWidth]; }""")
    fondo77 = pg77.evaluate("[getComputedStyle(document.documentElement).overflowY, document.getElementById('dlg-detalle').open]")
    ok(fondo77 == ['hidden', True], 'con un diálogo abierto, la página de atrás no se desplaza: %s' % fondo77)
    ok(len(b77[0]) >= 1 and all(h <= 56 and d <= 390 for _, h, d in b77[0]) and b77[1] <= 390, 'los botones del detalle caben en un renglón cada uno, sin partirse: %s' % b77[0])
    pg77.click('#dlg-detalle .dialogo-cerrar'); pg77.wait_for_timeout(300)
    ok(pg77.evaluate("getComputedStyle(document.documentElement).overflowY") != 'hidden', 'y al cerrarlo vuelve a desplazarse')
    ok(err77 == [], 'sin errores de consola: %s' % err77[:2])
    ctx77.close()




    # ---------- ctx78: especies escritas: lo que se escribió en «Otra especie», en una lista de consulta ----------
    ctx78 = b.new_context(viewport={'width':390,'height':844}, timezone_id='America/Mexico_City', accept_downloads=True)
    pg78 = ctx78.new_page(); err78 = []
    pg78.on('pageerror', lambda e: err78.append(str(e)))
    pg78.goto(BASE); pg78.wait_for_timeout(1300)
    def entrar78(uid):
        if pg78.is_hidden('#vista-acceso'):
            pg78.evaluate("document.getElementById('aviso').hidden = true; SRP.app.menuCuenta(false)"); pg78.click('#btn-cuenta'); pg78.click('#btn-cambiar-perfil'); pg78.wait_for_timeout(500)
        entrar_como(pg78, uid); pg78.wait_for_timeout(900)
    entrar78('u-admin-1')
    pg78.evaluate("SRP.app.mostrarVista('catalogos')"); pg78.wait_for_timeout(500); pg78.click('#cat-tipos .chip[data-tipo=especie]'); pg78.wait_for_timeout(500)
    sin78 = [pg78.inner_text('#btn-cat-escritas').strip(), pg78.locator('.cfg-tarjeta[data-ir=revision-especies]').count()]
    pg78.click('#btn-cat-escritas'); pg78.wait_for_timeout(600)
    ok('Ninguna especie escrita' in pg78.inner_text('#rev-vacio') and pg78.is_hidden('#btn-rev-excel') and pg78.locator('#rev-lista tbody tr').count() == 0 and pg78.is_hidden('#rev-caja'), 'sin «Otra especie» registrada, la lista lo dice y no ofrece descarga')
    pg78.evaluate("""async () => { const A = SRP.almacen;
      await A.guardarConBitacora('jornadas', { id: 'jr-78', nombre: 'Jornada 78', cabo_id: 'u-cabo-1', fecha: '2026-09-20', estatus: 'cerrada', programa_id: 'p-refor', organizacion_id: 'o-sedema', reporte_en: '2026-09-21T10:00:00Z' }, SRP.bitacora.entrada('CREADO', 'jornada', 'jr-78'));
      const a = (id, t, extra) => A.guardarConBitacora('plantaciones', Object.assign({ id, jornada_id: 'jr-78', estatus: 'activo', cabo_id: 'u-cabo-1', lat: 19.4326, lng: -99.1332, especie_id: null, especie_otra: t,
        programa_id: 'p-refor', fecha_plantacion: '2026-09-20', comentarios: '', fecha_registro: '2026-09-20T10:00:00Z' }, extra || {}), SRP.bitacora.entrada('CREADO', 'plantacion', id));
      await a('r78-1', 'Fresno'); await a('r78-2', 'fresno '); await a('r78-3', 'FRESNO', { cabo_id: 'u-coord-1', fecha_plantacion: '2026-09-22' }); await a('r78-4', 'Guayabo fresa'); await a('r78-5', 'no sé');
      await a('r78-6', 'Eliminado', { estatus: 'eliminado' }); await a('r78-7', '', { especie_id: 'ESP-0029' }); }""")
    pg78.click('#btn-rev-volver'); pg78.wait_for_timeout(700)
    con78 = [pg78.is_visible('#vista-catalogos'), pg78.get_attribute('#cat-tipos .chip[data-tipo=especie]', 'aria-pressed'), pg78.inner_text('#btn-cat-escritas').strip()]
    pg78.click('#cat-tipos .chip[data-tipo=programa]'); pg78.wait_for_timeout(400); otro78 = pg78.is_hidden('#btn-cat-escritas')
    pg78.click('#cat-tipos .chip[data-tipo=especie]'); pg78.wait_for_timeout(500)
    ok(sin78 == ['Especies escritas (0)', 0] and con78 == [True, 'true', 'Especies escritas (3)'] and otro78,
       '«Especies escritas» no es tarjeta de Configuración: se abre desde Catálogos › Especies, con su cuenta, y regresa ahí: %s · %s' % (sin78, con78))
    pg78.click('#btn-cat-escritas'); pg78.wait_for_timeout(600)
    g78 = pg78.evaluate("[...document.querySelectorAll('#rev-lista tbody tr')].map(l => [l.dataset.clave, l.querySelector('.c-resumen').textContent.split(' · ')[0], !!l.querySelector('.rev-parecida').textContent, l.querySelectorAll('button').length])")
    ok(g78 == [['fresno', '3 árboles', True, 0], ['guayabo fresa', '1 árbol', False, 0], ['no se', '1 árbol', False, 0]]
       and pg78.inner_text('#rev-cuenta') == '3 especies escritas · 5 árboles' and pg78.evaluate("document.querySelector('.pestana[aria-current]').dataset.vista") == 'configuracion',
       'lo escrito se agrupa sin distinguir mayúsculas ni espacios, sin los eliminados ni los que ya tienen especie; es sólo consulta, sin botones por renglón: %s · %s' % (g78, pg78.inner_text('#rev-cuenta')))
    t78 = pg78.inner_text('#rev-lista tbody tr >> nth=0')
    ok('«fresno»' in t78 and 'Fresno · Fraxinus uhdei' in pg78.inner_text('#rev-lista tbody tr >> nth=0 >> .rev-parecida') and '20-SEP-2026 al 22-SEP-2026' in t78 and 'Fulana' in t78
       and pg78.evaluate("document.documentElement.scrollWidth <= window.innerWidth"),
       'cada renglón dice las otras formas en que se escribió, quién, entre qué fechas y la parecida del catálogo, y cabe en el teléfono: %s' % t78)
    ancho78 = pg78.viewport_size
    pg78.set_viewport_size({'width': 1280, 'height': 900}); pg78.wait_for_timeout(300)
    tab78 = pg78.evaluate("(() => { const t = document.getElementById('rev-lista'); return [t.tagName, [...t.querySelectorAll('thead th')].map(h => h.textContent), [...t.querySelectorAll('tbody tr:first-child td')].filter(d => getComputedStyle(d).display !== 'none').map(d => d.textContent)]; })()")
    ok(tab78[0] == 'TABLE' and tab78[1] == ['Especie escrita', 'También escrita como', 'Árboles', 'Jornadas', 'Quién la escribió', 'Fechas', 'Parecida en el catálogo'] and tab78[2][0].lower() == '«fresno»' and tab78[2][2:4] == ['3', '1'] and len(tab78[2]) == 7,
       'en computadora las especies escritas van en una tabla con sus siete columnas: %s' % tab78[2])
    pg78.set_viewport_size(ancho78); pg78.wait_for_timeout(300)
    # La lista se descarga en Excel
    with pg78.expect_download() as dl78: pg78.click('#btn-rev-excel')
    import zipfile as zf78
    ruta78 = dl78.value.path(); x78 = zf78.ZipFile(ruta78); hoja78 = x78.read('xl/worksheets/sheet1.xml').decode('utf-8') + (x78.read('xl/sharedStrings.xml').decode('utf-8') if 'xl/sharedStrings.xml' in x78.namelist() else '')
    ok(dl78.value.suggested_filename.startswith('Especies_escritas_SRP_') and dl78.value.suggested_filename.endswith('.xlsx') and all(t in hoja78 for t in ['Especie escrita', 'Guayabo fresa', 'ESP-0029', 'Fraxinus uhdei']),
       'la lista se descarga en Excel con lo escrito y la especie parecida: %s' % dl78.value.suggested_filename)
    # Al editar el árbol y darle una especie del catálogo, deja de aparecer; nada se escribe desde esta pantalla
    antes78 = pg78.evaluate("async () => (await SRP.almacen.todos('bitacora')).length")
    pg78.evaluate("""async () => { const r = await SRP.almacen.uno('plantaciones', 'r78-5');
      await SRP.almacen.guardarConBitacora('plantaciones', Object.assign({}, r, { especie_id: 'ESP-0029', especie_otra: '' }), SRP.bitacora.entrada('EDITADO', 'plantacion', r.id)); await SRP.especiesRevision.preparar(); }""")
    q78 = pg78.evaluate("async () => [[...document.querySelectorAll('#rev-lista tbody tr')].map(l => l.dataset.clave), (await SRP.almacen.uno('plantaciones', 'r78-1')).especie_otra, (await SRP.almacen.todos('bitacora')).length]")
    ok(q78 == [['fresno', 'guayabo fresa'], 'Fresno', antes78 + 1], 'un árbol que toma una especie del catálogo sale de la lista; la pantalla no cambia ningún registro: %s' % q78)
    # Sólo la Administración global
    entrar78('u-coord-1'); pg78.evaluate("SRP.app.mostrarVista('revision-especies')"); pg78.wait_for_timeout(400)
    ok(pg78.is_hidden('#vista-revision-especies'), 'la coordinación no abre Especies escritas')
    ok(err78 == [], 'sin errores de consola: %s' % err78[:2])
    ctx78.close()

    # ---------- ctx79: mover a otra jornada: buscador por nombre y fecha del día ----------
    ctx79 = b.new_context(viewport={'width':390,'height':844}, timezone_id='America/Mexico_City')
    pg79 = ctx79.new_page(); err79 = []
    pg79.on('pageerror', lambda e: err79.append(str(e)))
    pg79.goto(BASE); pg79.wait_for_timeout(1300)
    pg79.select_option('#sel-usuario-prueba','u-cabo-1'); pg79.click('#btn-entrar-prueba'); pg79.wait_for_timeout(900)
    pg79.evaluate("""async () => { const A = SRP.almacen;
      const j = (id, nombre, fecha) => A.guardarConBitacora('jornadas', { id, nombre, cabo_id: 'u-cabo-1', fecha, estatus: 'cerrada', programa_id: 'p-refor', organizacion_id: 'o-sedema', fecha_inicio: fecha + 'T09:00:00-06:00', lat: 19.357, lng: -99.06, alcaldia: 'Iztapalapa', colonia: 'X' }, SRP.bitacora.entrada('CREADO', 'jornada', id));
      await j('m79-0', 'Origen', '2026-09-30');
      await j('m79-1', 'Jardín Buenos Aires', '2026-09-19'); await j('m79-2', 'Biblioteca Doctores', '2026-09-11'); await j('m79-3', 'Plaza cívica Centro', '2026-08-18');
      await j('m79-4', 'Escuela primaria Obrera', '2026-08-17'); await j('m79-5', 'Glorieta Narvarte', '2026-08-17'); await j('m79-6', 'Camellón Álamos', '2026-07-02');
      await A.guardarConBitacora('plantaciones', { id: 'a79', jornada_id: 'm79-0', estatus: 'activo', cabo_id: 'u-cabo-1', lat: 19.357, lng: -99.06, especie_id: 'ESP-0002', especie_otra: '', programa_id: 'p-refor', fecha_plantacion: '2026-09-30', comentarios: '', fecha_registro: '2026-09-30T10:00:00Z', alcaldia: 'Iztapalapa' }, SRP.bitacora.entrada('CREADO', 'plantacion', 'a79')); }""")
    pg79.evaluate("SRP.app.mostrarVista('jornadas')"); pg79.wait_for_timeout(900)
    pg79.evaluate("async () => { SRP.jornadas.aplicarAtajo('todas'); await SRP.jornadas.abrir('m79-0'); }"); pg79.wait_for_timeout(1500)
    pg79.evaluate("(async () => { SRP.jornadas.abrirMover(await SRP.almacen.uno('plantaciones', 'a79')); })()"); pg79.wait_for_timeout(600)
    m0 = pg79.evaluate("[document.getElementById('dlg-mover-jornada').open, !document.getElementById('mover-filtros').hidden, document.querySelectorAll('#lista-mover-jornadas button[data-id]').length, document.getElementById('mover-cuenta').textContent, document.documentElement.scrollWidth <= window.innerWidth]")
    ok(m0 == [True, True, 6, '', True], '«Mover a otra jornada» trae buscador y fecha cuando hay muchas jornadas, y de entrada las lista todas: %s' % m0)
    v79 = pg79.evaluate("(() => { const e = document.getElementById('mover-fecha').closest('.envoltura-vacio'); return e ? [e.dataset.vacio, e.querySelector('.texto-vacio').textContent] : null; })()")
    ok(v79 == ['true', 'Elija la fecha'], 'la fecha vacía dice «Elija la fecha», como las demás (en iPhone un campo de fecha vacío se ve en blanco): %s' % v79)
    pg79.fill('#mover-buscar', 'alamos'); pg79.wait_for_timeout(200)
    m1 = pg79.evaluate("[[...document.querySelectorAll('#lista-mover-jornadas .jornada-dia')].map(x => x.textContent), document.getElementById('mover-cuenta').textContent]")
    pg79.fill('#mover-buscar', ''); pg79.fill('#mover-fecha', '2026-08-17'); pg79.wait_for_timeout(200)
    m2 = pg79.evaluate("[[...document.querySelectorAll('#lista-mover-jornadas .jornada-dia')].map(x => x.textContent).sort(), document.getElementById('mover-cuenta').textContent]")
    pg79.fill('#mover-buscar', 'glorieta'); pg79.wait_for_timeout(200)
    m3 = pg79.evaluate("[...document.querySelectorAll('#lista-mover-jornadas .jornada-dia')].map(x => x.textContent)")
    pg79.fill('#mover-buscar', 'zzz'); pg79.wait_for_timeout(200)
    m4 = pg79.inner_text('#lista-mover-jornadas')
    ok(m1 == [['Camellón Álamos'], '1 de 6 jornadas'] and m2 == [['Escuela primaria Obrera', 'Glorieta Narvarte'], '2 de 6 jornadas'] and m3 == ['Glorieta Narvarte'] and 'Ninguna jornada con ese nombre en esa fecha' in m4,
       'se busca por nombre sin acentos, se acota a un día, las dos cosas se combinan y sin resultados se dice qué hacer: %s %s %s' % (m1, m2, m3))
    pg79.fill('#mover-buscar', 'glorieta'); pg79.wait_for_timeout(200); pg79.click('#lista-mover-jornadas button[data-id="m79-5"]'); pg79.wait_for_timeout(900)
    ok(pg79.evaluate("async () => (await SRP.almacen.uno('plantaciones', 'a79')).jornada_id") == 'm79-5', 'y el árbol se mueve a la jornada encontrada')
    # Con pocas jornadas no hace falta buscar; al reabrir, la búsqueda anterior no se queda
    pg79.evaluate("async () => { for (const id of ['m79-1', 'm79-2', 'm79-3']) await SRP.almacen.borrarConBitacora('jornadas', id, SRP.bitacora.entrada('ELIMINADO', 'jornada', id)); await SRP.jornadas.abrir('m79-5'); }"); pg79.wait_for_timeout(1500)
    pg79.evaluate("(async () => { SRP.jornadas.abrirMover(await SRP.almacen.uno('plantaciones', 'a79')); })()"); pg79.wait_for_timeout(600)
    m5 = pg79.evaluate("[document.getElementById('mover-filtros').hidden, document.getElementById('mover-buscar').value, document.querySelectorAll('#lista-mover-jornadas button[data-id]').length]")
    ok(m5 == [True, '', 3], 'con cinco jornadas o menos se listan sin buscador, y la búsqueda anterior no se conserva: %s' % m5)
    ok(err79 == [], 'sin errores de consola: %s' % err79[:2])
    ctx79.close()

    # ---------- ctx80: avisos: menos repetidos, ámbar para lo que no es falla, y «en curso» hasta que termine ----------
    ctx80 = b.new_context(viewport={'width':1280,'height':900}, timezone_id='America/Mexico_City')
    pg80 = ctx80.new_page(); err80 = []
    pg80.on('pageerror', lambda e: err80.append(str(e)))
    pg80.goto(BASE); pg80.wait_for_timeout(1300)
    pg80.select_option('#sel-usuario-prueba','u-admin-1'); pg80.click('#btn-entrar-prueba'); pg80.wait_for_timeout(900)
    pg80.evaluate("() => { window.__avisos = []; const o = SRP.util.anunciar; SRP.util.anunciar = function (m, t, op) { window.__avisos.push([m, t || 'exito']); return o.apply(this, arguments); }; document.getElementById('aviso').hidden = true; }")
    # Guardar un valor de catálogo no pone aviso flotante: la lista cambia a la vista
    pg80.evaluate("SRP.app.mostrarVista('catalogos')"); pg80.wait_for_timeout(500)
    pg80.click('#cat-tipos .chip[data-tipo=area]'); pg80.wait_for_timeout(300); pg80.click('#btn-cat-agregar'); pg80.wait_for_timeout(300)
    pg80.fill('#cat-nombre', 'Área B169'); pg80.click('#btn-cat-guardar'); pg80.wait_for_timeout(700)
    c80 = pg80.evaluate("[window.__avisos.length, document.getElementById('aviso').hidden, document.getElementById('dlg-catalogo').open, [...document.querySelectorAll('#tabla-catalogo tbody .c-titulo')].some(x => x.textContent === 'Área B169')]")
    ok(c80 == [0, True, False, True], 'guardar un valor de catálogo no pone aviso flotante: la lista ya lo muestra: %s' % c80)
    # Una regla que impide algo no es una falla: va en ámbar; lo que salió mal sigue en rojo
    pg80.evaluate("(async () => { await SRP.catalogos.cambiarEstado(SRP.ref.catalogoPorId['o-sedema']); await SRP.usuarios.cambiarEstado(SRP.sesion.usuario); })()"); pg80.wait_for_timeout(500)
    pg80.evaluate("SRP.permisos.exigir('registro.crear')"); pg80.wait_for_timeout(200)
    t80 = pg80.evaluate("window.__avisos.map(a => [a[0].slice(0, 22), a[1]])")
    ok(t80 == [['La Secretaría no se de', 'aviso'], ['No puede desactivar su', 'aviso'], ['No tiene permiso para ', 'alerta']], 'las reglas («la Secretaría no se desactiva», «no puede desactivar su cuenta») van en ámbar; la falta de permiso, en rojo: %s' % t80)
    # Un aviso «en curso» no se cierra solo; se quita al terminar o lo sustituye el resultado
    pg80.evaluate("SRP.util.anunciar('Generando reporte…', 'aviso', { fijo: true })"); pg80.wait_for_timeout(7200)
    f80 = pg80.evaluate("[document.getElementById('aviso').hidden, document.getElementById('aviso').dataset.fijo]")
    pg80.evaluate("SRP.util.anunciar('Reporte generado.', 'exito'); SRP.util.quitarAviso()"); pg80.wait_for_timeout(100)
    g80 = pg80.evaluate("[document.getElementById('aviso').hidden, document.querySelector('#aviso .aviso-texto').textContent]")
    pg80.evaluate("SRP.util.anunciar('Generando reporte…', 'aviso', { fijo: true }); SRP.util.quitarAviso()"); pg80.wait_for_timeout(100)
    ok(f80 == [False, 'true'] and g80 == [False, 'Reporte generado.'] and pg80.evaluate("document.getElementById('aviso').hidden"),
       '«Generando reporte…» sigue a la vista pasados 7 segundos; el resultado lo sustituye, y si no hay resultado se quita: %s %s' % (f80, g80))
    ok(err80 == [], 'sin errores de consola: %s' % err80[:2])
    ctx80.close()

    # ---------- ctx81: jornada completa, exceso y actualización de los árboles previstos al cerrar ----------
    ctx81 = contexto_llano(viewport={'width':390,'height':844}, geolocation={'latitude':19.4326,'longitude':-99.1332,'accuracy':5}, permissions=['geolocation'], timezone_id='America/Mexico_City')
    pg81 = ctx81.new_page(); err81 = []
    pg81.on('pageerror', lambda e: err81.append(str(e)))
    pg81.goto(BASE); pg81.wait_for_timeout(1300)
    pg81.select_option('#sel-usuario-prueba','u-cabo-1'); pg81.click('#btn-entrar-prueba'); pg81.wait_for_timeout(900)
    def jornada81(nombre, meta):
        pg81.evaluate("SRP.app.mostrarVista('registrar')"); pg81.wait_for_timeout(500)
        pg81.fill('#ini-nombre', nombre); pg81.fill('#ini-fecha', HOY); pg81.select_option('#ini-programa', 'p-refor'); pg81.fill('#ini-meta', str(meta)); pg81.click('#btn-iniciar-jornada'); pg81.wait_for_timeout(700)
        return pg81.evaluate("SRP.activa.jornada.id")
    def arbol81(n):
        """Guarda un árbol; devuelve qué ventana apareció: 'completa', 'exceso' o ''. No la contesta."""
        ctx81.set_geolocation({'latitude': 19.4326 + n * 0.00007, 'longitude': -99.1332, 'accuracy': 5})
        pg81.click('#btn-ubicacion'); pg81.wait_for_timeout(900)
        if not pg81.evaluate("!!SRP.formulario.estado.especieId"):
            pg81.fill('#campo-especie', 'fres'); pg81.wait_for_timeout(200); pg81.dispatch_event('.combo-opcion[data-id="ESP-0029"]', 'mousedown'); pg81.wait_for_timeout(150)
        pg81.click('#form-plantacion button[type=submit]')
        for _ in range(50):
            pg81.wait_for_timeout(150)
            if pg81.is_visible('#dlg-resumen'): pg81.click('#btn-resumen-guardar'); pg81.wait_for_timeout(300); continue
            if pg81.is_visible('#dlg-completa'): return 'completa'
            if pg81.is_visible('#dlg-confirmar'): return 'exceso'
            if pg81.is_visible('#franja-guardado') and not pg81.evaluate("!!document.querySelector('dialog[open]')") and pg81.evaluate("SRP.mapa.lat === null"): return ''
        return '?'
    # Jornada de 2: el segundo árbol la completa y «Cerrar jornada» la cierra sin volver a preguntar
    j1 = jornada81('Completa B170', 2)
    v81 = [arbol81(1), arbol81(2)]
    t81 = pg81.inner_text('#dlg-completa')
    pg81.click('#btn-completa-cerrar'); pg81.wait_for_timeout(1200)
    c81 = pg81.evaluate("async id => { const j = await SRP.almacen.uno('jornadas', id); return [j.estatus, j.arboles_previstos, SRP.activa.jornada === null, SRP.app.vista, !!document.querySelector('dialog[open]')]; }", j1)
    ok(v81 == ['', 'completa'] and 'Registró los 2 árboles previstos en la jornada «Completa B170».' in t81 and c81 == ['cerrada', 2, True, 'jornadas', False],
       '«Jornada completa» aparece con el último árbol previsto y su botón cierra la jornada de un toque, sin otra ventana, y lleva a su ficha: %s %s' % (v81, c81))
    # Jornada de 1: el segundo árbol pregunta; «Cancelar» no lo guarda y lo capturado sigue en pantalla
    j2 = jornada81('Exceso B170', 1)
    w81 = [arbol81(3)]
    pg81.keyboard.press('Escape'); pg81.wait_for_timeout(300)   # se cierra «Jornada completa» sin «Seguir registrando»
    w81.append(arbol81(4))
    q81 = pg81.inner_text('#dlg-confirmar')
    pg81.click('#btn-confirmar-no'); pg81.wait_for_timeout(600)
    n81 = pg81.evaluate("(async () => [(await SRP.activa.registrosDe(SRP.activa.jornada)).length, SRP.mapa.lat !== null, !!SRP.formulario.estado.especieId])()")
    ok(w81 == ['completa', 'exceso'] and 'Ya registró el árbol previsto' in q81 and 'Este sería el árbol 2 de la jornada «Exceso B170»' in q81 and n81 == [1, True, True],
       'con lo previsto ya registrado y «Jornada completa» cerrada sin «Seguir registrando», el siguiente árbol se pregunta; al cancelar no se guarda y lo capturado sigue en pantalla: %s' % n81)
    # Al aceptar se guarda; el tercero ya no pregunta. Al cerrar se ofrece actualizar los previstos
    pg81.click('#form-plantacion button[type=submit]'); pg81.wait_for_timeout(600)
    if pg81.is_visible('#dlg-resumen'): pg81.click('#btn-resumen-guardar'); pg81.wait_for_timeout(500)
    pg81.click('#btn-confirmar-si'); pg81.wait_for_timeout(1200)
    x81 = arbol81(5)
    pg81.evaluate("(() => { SRP.activa.cerrarJornada(); })()"); pg81.wait_for_timeout(500)
    p1 = pg81.inner_text('#dlg-confirmar'); pg81.click('#btn-confirmar-si'); pg81.wait_for_timeout(500)
    p2 = pg81.inner_text('#dlg-confirmar'); b2 = [pg81.inner_text('#btn-confirmar-si').strip(), pg81.inner_text('#btn-confirmar-no').strip()]
    pg81.click('#btn-confirmar-si'); pg81.wait_for_timeout(1500)
    u81 = pg81.evaluate("async id => { const j = await SRP.almacen.uno('jornadas', id); const b = (await SRP.bitacora.deEntidad(id)).map(x => x.detalle); return [j.estatus, j.arboles_previstos, b.some(t => /Árboles previstos: 1 → 3/.test(t)), document.getElementById('jornada-resultado').textContent]; }", j2)
    ok(x81 == '' and '2 árboles por encima de lo previsto (3 de 1)' in p1 and 'Se previó 1 árbol y se registraron 3. ¿Actualizar los árboles previstos a 3?' in p2 and b2 == ['Actualizar a 3', 'Dejar en 1']
       and u81[:3] == ['cerrada', 3, True] and 'Cuadra: 3 previstos y 3 registrados' in u81[3],
       'al cerrar con árboles de más se ofrece actualizar los previstos; al aceptar, la jornada cuadra y queda en su historial: %s · %s' % (b2, u81))
    # «Dejar en N» cierra igual y la conciliación dice cuántos sobran; la confirmación vuelve a decir «Cancelar»
    j3 = jornada81('Sobran B170', 1)
    arbol81(6); pg81.click('#btn-completa-seguir'); pg81.wait_for_timeout(300)
    s81 = arbol81(7); pg81.wait_for_timeout(600)
    ok(s81 == '' and pg81.evaluate("(async () => (await SRP.activa.registrosDe(SRP.activa.jornada)).length)()") == 2,
       'tras «Seguir registrando», el árbol siguiente se guarda sin volver a preguntar: ya se respondió: %s' % s81)
    pg81.evaluate("(() => { SRP.activa.cerrarJornada(); })()"); pg81.wait_for_timeout(500)
    pg81.click('#btn-confirmar-si'); pg81.wait_for_timeout(500); pg81.click('#btn-confirmar-no'); pg81.wait_for_timeout(1500)
    d81 = pg81.evaluate("async id => { const j = await SRP.almacen.uno('jornadas', id); return [j.estatus, j.arboles_previstos, document.getElementById('jornada-resultado').textContent]; }", j3)
    pg81.evaluate("(() => { SRP.app.confirmar({ pregunta: '¿Prueba?', boton: 'Sí' }); })()"); pg81.wait_for_timeout(200)
    ok(d81[:2] == ['cerrada', 1] and 'Sobra 1 registro' in d81[2] and pg81.inner_text('#btn-confirmar-no').strip() == 'Cancelar',
       '«Dejar en 1» cierra la jornada sin cambiar lo previsto y la conciliación dice que sobra uno; las demás confirmaciones siguen diciendo «Cancelar»: %s' % d81)
    pg81.click('#btn-confirmar-no')
    ok(err81 == [], 'sin errores de consola: %s' % err81[:2])
    ctx81.close()

    # ---------- ctx82: jornada con árboles en dos colonias: los dos polígonos, la ficha y el reporte ----------
    ctx82 = b.new_context(viewport={'width':390,'height':844}, geolocation={'latitude':19.4728,'longitude':-99.1560,'accuracy':5}, permissions=['geolocation'], timezone_id='America/Mexico_City')
    pg82 = ctx82.new_page(); err82 = []
    pg82.on('pageerror', lambda e: err82.append(str(e)))
    pg82.goto(BASE); pg82.wait_for_timeout(1300)
    pg82.select_option('#sel-usuario-prueba','u-cabo-1'); pg82.click('#btn-entrar-prueba'); pg82.wait_for_timeout(900)
    # Dos colonias vecinas de la capa: la de la jornada y otra, a pocos metros
    c82 = pg82.evaluate("""() => { const P = SRP.prioritarias, a = P.de(19.4728, -99.1560);
      for (let d = 1; d < 40; d++) for (const [x, y] of [[d, 0], [-d, 0], [0, d], [0, -d]]) {
        const lat = 19.4728 + x * 0.0005, lng = -99.1560 + y * 0.0005, o = P.de(lat, lng);
        if (o && o.id !== a.id) return { a, o, lat, lng }; }
      return null; }""")
    A82 = {'lat': 19.4728, 'lng': -99.1560}; O82 = {'lat': c82['lat'], 'lng': c82['lng']}
    t82 = pg82.evaluate("""([A, O]) => { const P = SRP.prioritarias, otra = P.de(O.lat, O.lng), nivel = P.NIVELES.find(x => x[0] !== otra.prioridad);
      const fuera = { lat: 19.10, lng: -99.30 };
      return { una: P.textoOtras([A, A, O], A), nombres: P.textoOtras([A, A, O], A, true), ninguna: P.textoOtras([A, A], A), fuera: P.textoOtras([A, fuera], A),
        dos: P.textoOtras([A, O, O], A), mapa: P.coloniaDeJornada([A, A, O], A), sola: P.coloniaDeJornada([], A), jornada: P.deJornada([A, O, O], A).id }; }""", [A82, O82])
    pri82 = 'de prioridad ' + c82['o']['texto'].lower()
    ok(t82['una'] == '1 árbol en otra colonia, ' + pri82 and t82['dos'] == '2 árboles en otra colonia, ' + pri82 and t82['ninguna'] == '' and t82['fuera'] == '',
       'los árboles que caen en otra colonia se dicen con la prioridad de la suya; sin ellos, o fuera de la capa, no se dice nada: %s' % [t82['una'], t82['dos']])
    ok(t82['nombres'] == '1 en %s, %s' % (c82['o']['colonia'], pri82), 'para el reporte, cada colonia va por su nombre: %s' % t82['nombres'])
    ok(t82['mapa'] == {str(c82['a']['id']): 2, str(c82['o']['id']): 1} and t82['sola'] == {str(c82['a']['id']): 0} and t82['jornada'] == c82['a']['id'],
       'el mapa recibe la colonia de la jornada y las de sus árboles; la prioridad de la jornada sigue siendo la de donde se ubicó, aunque haya más árboles en la otra: %s' % t82['mapa'])
    # En pantalla: la jornada se ubica en una colonia y uno de sus árboles cae en la vecina
    pg82.evaluate("SRP.app.mostrarVista('registrar')"); pg82.wait_for_timeout(500)
    pg82.click('#btn-ini-detectar'); pg82.wait_for_timeout(1200)
    pg82.fill('#ini-nombre', 'Dos colonias B171'); pg82.fill('#ini-fecha', HOY); pg82.select_option('#ini-programa', 'p-refor'); pg82.fill('#ini-meta', '5'); pg82.click('#btn-iniciar-jornada'); pg82.wait_for_timeout(700)
    j82 = pg82.evaluate("SRP.activa.jornada.id")
    pg82.evaluate("SRP.prioritarias.alternar()")   # las colonias empiezan apagadas: se encienden, como lo haría la persona
    trazos82 = lambda sel: pg82.evaluate("s => document.querySelectorAll(s + ' path.pri-colonia').length", sel)
    def arbol82(lat, lng):
        ctx82.set_geolocation({'latitude': lat, 'longitude': lng, 'accuracy': 5})
        pg82.click('#btn-ubicacion'); pg82.wait_for_timeout(1100)
        if not pg82.evaluate("!!SRP.formulario.estado.especieId"):
            pg82.fill('#campo-especie', 'fres'); pg82.wait_for_timeout(200); pg82.dispatch_event('.combo-opcion[data-id="ESP-0029"]', 'mousedown'); pg82.wait_for_timeout(150)
        pg82.click('#form-plantacion button[type=submit]'); pg82.wait_for_timeout(900)
        if pg82.is_visible('#dlg-resumen'): pg82.click('#btn-resumen-guardar'); pg82.wait_for_timeout(900)
        pg82.wait_for_timeout(1800)
    pg82.click('#btn-ubicacion'); pg82.wait_for_timeout(1300)
    antes82 = trazos82('#mapa')
    arbol82(19.4728, -99.1560)
    arbol82(c82['lat'], c82['lng'])
    n82 = pg82.evaluate("async id => (await SRP.activa.registrosDe(await SRP.almacen.uno('jornadas', id))).length", j82)
    pg82.click('#btn-ubicacion'); pg82.wait_for_timeout(1300)
    ok(n82 == 2 and antes82 == 1 and trazos82('#mapa') == 2, 'en Nuevo registro el mapa pinta la colonia de la jornada y, al caer un árbol en la vecina, también esa: %s' % [n82, antes82, trazos82('#mapa')])
    pg82.evaluate("SRP.app.mostrarVista('jornadas')"); pg82.wait_for_timeout(500); pg82.evaluate("SRP.jornadas.aplicarAtajo('todas')"); pg82.wait_for_timeout(400)
    pg82.locator('#lista-jornadas .jornada', has_text='Dos colonias B171').first.locator('.jornada-boton').click(); pg82.wait_for_timeout(1500)
    sub82 = pg82.inner_text('#jornada-sub')
    ok('prioridad ' + c82['a']['texto'].lower() in sub82 and '1 árbol en otra colonia, ' + pri82 in sub82 and trazos82('#jornada-mapa') == 2,
       'la ficha dice la prioridad de la jornada y, aparte, el árbol de la otra colonia; su mapa pinta los dos polígonos: %s' % sub82)
    simb82 = pg82.evaluate("[...document.querySelectorAll('#jornada-simbologia .pri-leyenda span')].map(s => s.textContent)")
    pg82.click('#jornada-mapa .pri-capas-boton'); pg82.wait_for_timeout(300)
    pg82.click('#jornada-mapa [data-pri=ver]'); pg82.wait_for_timeout(300)
    apag82 = [trazos82('#jornada-mapa'), pg82.is_hidden('#jornada-simbologia')]
    pg82.click('#jornada-mapa [data-pri=ver]'); pg82.wait_for_timeout(300)
    pg82.click('#jornada-mapa .pri-capas-boton'); pg82.wait_for_timeout(200)
    esperada82 = ['Colonias de la jornada, por prioridad:'] + [t for t in ['Muy alta', 'Alta', 'Media', 'Baja', 'Muy baja'] if t in (c82['a']['texto'], c82['o']['texto'])]
    ok(apag82 == [0, True] and trazos82('#jornada-mapa') == 2 and (simb82 == esperada82 if c82['a']['texto'] != c82['o']['texto'] else simb82 == []),
       'la casilla apaga y enciende los dos polígonos, y la simbología bajo el mapa dice la prioridad de cada color: %s' % simb82)
    r82 = pg82.evaluate("""async id => { const j = await SRP.almacen.uno('jornadas', id); const regs = await SRP.activa.registrosDe(j);
      const m = SRP.reportes.modelo(regs, j, j.fecha, j), i = m.identificacion.map(x => x[0]);
      return { fila: (m.identificacion.find(x => x[0] === 'Árboles en otra colonia') || [])[1], tras: i[i.indexOf('Árboles en otra colonia') - 1], previa: SRP.reportes.htmlPrevia(regs, j, j.fecha, j).includes('Árboles en otra colonia') }; }""", j82)
    ok(r82['fila'] == '1 en %s, %s' % (c82['o']['colonia'], pri82) and r82['tras'] == 'Prioridad de reforestación' and r82['previa'],
       'el reporte lleva el renglón «Árboles en otra colonia», debajo de la prioridad de la jornada, con el nombre de la colonia: %s' % r82['fila'])
    # Supervisión: cerrada la jornada, cada árbol cuenta en su colonia y el mapa pinta las dos
    sv82 = pg82.evaluate("""async id => { const j = await SRP.almacen.uno('jornadas', id); const regs = await SRP.activa.registrosDe(j);
      const fila = { id: j.id, dato: j, estatus: 'cerrada', registros: regs, cabo_id: j.cabo_id, fecha: j.fecha, personas: [j.cabo_id] };
      const p = SRP.indicadores.calcular({ jornadas: [fila], eliminados: [], ediciones: [], usuario: SRP.sesion.usuario, cabos: [], soloDe: null }, SRP.indicadores.periodo('semana'), { alcaldia: '', programa: '', cabo: '', organizacion: '' }).prioridad;
      return { colonias: p.colonias, niveles: p.niveles.filter(x => x.n).map(x => [x.texto, x.n]), altas: 'altas' in p }; }""", j82)
    esp82 = {}
    for t in (c82['a']['texto'], c82['o']['texto']): esp82[t] = esp82.get(t, 0) + 1
    ok(sv82['colonias'] == {str(c82['a']['id']): 1, str(c82['o']['id']): 1} and dict(map(tuple, sv82['niveles'])) == esp82 and not sv82['altas'],
       'en Supervisión cada árbol cuenta en la colonia donde quedó, aunque la jornada sea de otra, y cada nivel va por separado: %s' % sv82)
    # El campo que se escribe dentro de una ventana queda a la vista, entre la cabecera y el pie
    pg82.set_viewport_size({'width': 390, 'height': 430})
    pg82.click('#btn-jornada-editar'); pg82.wait_for_timeout(500)
    k82 = pg82.evaluate("""async () => { const d = document.getElementById('dlg-editar-jornada'), campos = [...d.querySelectorAll('textarea, input:not([type=hidden])')].filter(c => c.offsetParent);
      const c = campos[campos.length - 1]; d.scrollTop = 0; c.focus(); await new Promise(r => setTimeout(r, 600));
      const r = c.getBoundingClientRect(), cab = d.querySelector('.dialogo-cabecera').getBoundingClientRect(), pie = d.querySelector('.dialogo-pie').getBoundingClientRect();
      const fijo = getComputedStyle(d.querySelector('.dialogo-pie')).position; document.documentElement.classList.add('con-teclado');
      const suelto = getComputedStyle(d.querySelector('.dialogo-pie')).position; document.documentElement.classList.remove('con-teclado');
      return { visible: r.top >= cab.bottom - 1 && r.bottom <= pie.top + 1, desplazo: d.scrollTop > 0, fijo, suelto }; }""")
    ok(k82 == {'visible': True, 'desplazo': True, 'fijo': 'sticky', 'suelto': 'static'},
       'al enfocar un campo de una ventana en pantalla baja, el campo se lleva a la vista entre la cabecera y el pie; con el teclado fuera, el pie deja de estar fijo: %s' % k82)
    pg82.keyboard.press('Escape'); pg82.wait_for_timeout(200)
    ok(err82 == [], 'sin errores de consola: %s' % err82[:2])
    ctx82.close()

    # ---------- ctx83: revisión con botones en fila, cierre directo desde «Jornada completa» y edición por la Administración ----------
    ctx83 = contexto_llano(viewport={'width':1280,'height':900}, geolocation={'latitude':19.4326,'longitude':-99.1332,'accuracy':5}, permissions=['geolocation'], timezone_id='America/Mexico_City')
    pg83 = ctx83.new_page(); err83 = []
    pg83.on('pageerror', lambda e: err83.append(str(e)))
    pg83.goto(BASE); pg83.wait_for_timeout(1300)
    pg83.select_option('#sel-usuario-prueba','u-coord-1'); pg83.click('#btn-entrar-prueba'); pg83.wait_for_timeout(900)
    pg83.evaluate("SRP.app.mostrarVista('registrar')"); pg83.wait_for_timeout(500)
    pg83.fill('#ini-nombre', 'Cierre directo B174'); pg83.fill('#ini-fecha', HOY); pg83.select_option('#ini-programa', 'p-refor'); pg83.fill('#ini-meta', '2'); pg83.click('#btn-iniciar-jornada'); pg83.wait_for_timeout(700)
    j83 = pg83.evaluate("SRP.activa.jornada.id")
    def arbol83(lat, lng):
        ctx83.set_geolocation({'latitude': lat, 'longitude': lng, 'accuracy': 5})
        pg83.click('#btn-ubicacion'); pg83.wait_for_timeout(1100)
        if not pg83.evaluate("!!SRP.formulario.estado.especieId"):
            pg83.fill('#campo-especie', 'fres'); pg83.wait_for_timeout(200); pg83.dispatch_event('.combo-opcion[data-id="ESP-0029"]', 'mousedown'); pg83.wait_for_timeout(150)
        pg83.click('#form-plantacion button[type=submit]'); pg83.wait_for_timeout(1200)
    arbol83(19.4326, -99.1332)
    if pg83.is_visible('#dlg-resumen'): pg83.click('#btn-resumen-guardar')
    pg83.wait_for_timeout(2800)
    arbol83(19.4626, -99.1332)   # a más de tres kilómetros: abre la revisión con «Cambiar jornada»
    pie83 = pg83.evaluate("""() => { const a = document.getElementById('btn-resumen-cambiar').getBoundingClientRect(), b = document.getElementById('btn-resumen-guardar').getBoundingClientRect();
      return [document.getElementById('dlg-resumen').open, !document.getElementById('btn-resumen-cambiar').hidden, Math.abs(a.top - b.top) < 2, a.right <= b.left, Math.abs(a.width - b.width) < 2, Math.abs(a.height - b.height) < 2]; }""")
    ok(pie83 == [True, True, True, True, True, True], 'en computadora, «Cambiar jornada» y «Guardar de todos modos» van en un mismo renglón, del mismo tamaño: %s' % pie83)
    pg83.set_viewport_size({'width': 390, 'height': 844}); pg83.wait_for_timeout(300)
    tel83 = pg83.evaluate("(() => { const a = document.getElementById('btn-resumen-cambiar').getBoundingClientRect(), b = document.getElementById('btn-resumen-guardar').getBoundingClientRect(); return [a.bottom <= b.top, Math.abs(a.width - b.width) < 2]; })()")
    ok(tel83 == [True, True], 'en teléfono siguen uno debajo del otro, a todo lo ancho: %s' % tel83)
    pg83.set_viewport_size({'width': 1280, 'height': 900}); pg83.wait_for_timeout(300)
    pg83.click('#btn-resumen-guardar'); pg83.wait_for_timeout(1500)
    comp83 = pg83.is_visible('#dlg-completa')
    pg83.click('#btn-completa-cerrar'); pg83.wait_for_timeout(1800)
    c83 = pg83.evaluate("async id => { const j = await SRP.almacen.uno('jornadas', id); return [j.estatus, SRP.app.vista, !!document.querySelector('dialog[open]'), !document.getElementById('jornada-detalle').hidden, document.getElementById('aviso').textContent]; }", j83)
    ok(comp83 and c83[:4] == ['cerrada', 'jornadas', False, True] and 'cerrada' in c83[4] and 'Todo listo' in c83[4],
       'desde «Jornada completa», «Cerrar jornada» cierra sin otra ventana y lleva a la ficha, que dice qué sigue: %s' % c83)
    # La Administración global no registra árboles nuevos, pero sí los corrige: «Editar» abre el formulario
    pg83.evaluate("SRP.sesion.cerrar(); SRP.app.mostrarAcceso()"); pg83.wait_for_timeout(400)
    pg83.select_option('#sel-usuario-prueba','u-admin-1'); pg83.click('#btn-entrar-prueba'); pg83.wait_for_timeout(1000)
    pg83.evaluate("SRP.app.mostrarVista('registrar')"); pg83.wait_for_timeout(400)
    sin83 = pg83.evaluate("SRP.app.vista")
    pg83.evaluate("async id => { SRP.app.mostrarVista('jornadas'); await SRP.jornadas.abrir(id); }", j83); pg83.wait_for_timeout(1500)
    accion(pg83, '#jornada-lista', 'editar'); pg83.wait_for_timeout(1200)
    ed83 = pg83.evaluate("[SRP.app.vista, !document.getElementById('edicion-franja').hidden, document.getElementById('btn-revisar').textContent.trim(), document.getElementById('panel-iniciar-jornada').hidden, !!SRP.formulario.estado.especieId]")
    pg83.fill('#campo-comentarios', 'Corregido por la Administración'); pg83.click('#form-plantacion button[type=submit]'); pg83.wait_for_timeout(1000)
    if pg83.is_visible('#dlg-resumen'): pg83.click('#btn-resumen-guardar'); pg83.wait_for_timeout(1500)
    fin83 = pg83.evaluate("async id => [SRP.app.vista, (await SRP.activa.registrosDe(await SRP.almacen.uno('jornadas', id))).some(r => r.comentarios === 'Corregido por la Administración')]", j83)
    ok(sin83 == 'registros' and ed83 == ['registrar', True, 'Guardar cambios', True, True] and fin83 == ['jornadas', True],
       'la Administración global no abre «Nuevo registro», pero «Editar» desde la ficha sí le abre el formulario del árbol, guarda y vuelve a la jornada: %s · %s' % (ed83, fin83))
    ok(err83 == [], 'sin errores de consola: %s' % err83[:2])
    ctx83.close()

    # ---------- ctx84: paleta vegetal y fruto comestible en el catálogo de especies ----------
    ctx84 = contexto_llano(viewport={'width':1280,'height':900}, geolocation={'latitude':19.4326,'longitude':-99.1332,'accuracy':5}, permissions=['geolocation'], timezone_id='America/Mexico_City')
    pg84 = ctx84.new_page(); err84 = []
    pg84.on('pageerror', lambda e: err84.append(str(e)))
    pg84.goto(BASE); pg84.wait_for_timeout(1300)
    entrar_como(pg84, 'u-admin-1'); pg84.wait_for_timeout(900)
    d84 = pg84.evaluate("""() => { const e = SRP.ref.deTipo('especie', false), x = id => SRP.ref.catalogoPorId[id];
      return [e.length, e.filter(c => c.paleta_vegetal === 'No').map(c => c.id).sort().join(','), e.filter(c => c.fruto_comestible === 'Sí').length,
        e.every(c => ['Sí', 'No'].includes(c.paleta_vegetal) && ['Sí', 'No', 'Por determinar'].includes(c.fruto_comestible)), x('ESP-0078').nombre, x('ESP-0078').fruto_comestible]; }""")
    ok(d84 == [83, 'ESP-0059,ESP-0077,ESP-0078,ESP-0079,ESP-0080,ESP-0081,ESP-0082,ESP-0083', 17, True, 'Peral', 'Sí'],
       'el catálogo trae 83 especies: ocho fuera de la paleta (Guayabo japónico, Níspero, Peral, Ciruelo y las cuatro altas del vivero), 17 con fruto comestible, y todas con las dos respuestas: %s' % d84)
    pg84.evaluate("SRP.app.mostrarVista('catalogos')"); pg84.wait_for_timeout(400)
    pg84.click('#cat-tipos .chip[data-tipo=especie]'); pg84.wait_for_timeout(500)
    m84 = pg84.evaluate("""() => { const fila = id => document.querySelector('#tabla-catalogo tr[data-id="' + id + '"]');
      const marcas = id => [...fila(id).querySelectorAll('.marca-especie')].map(m => m.textContent);
      return [marcas('ESP-0078'), marcas('ESP-0029'), getComputedStyle(fila('ESP-0078').querySelector('.marca-fuera')).color === getComputedStyle(document.documentElement).getPropertyValue('--editar').trim().replace(/^#(..)(..)(..)$/, (m, r, g, b) => 'rgb(' + [r, g, b].map(h => parseInt(h, 16)).join(', ') + ')'),
        !document.getElementById('caja-cat-filtro-especie').hidden]; }""")
    ok(m84 == [['Fuera de la paleta', 'Fruto comestible'], [], True, True],
       'la lista marca «Fuera de la paleta» en ámbar y «Fruto comestible»; una especie de la paleta sin fruto comestible no lleva marca; el filtro «Mostrar» está a la vista: %s' % m84)
    pg84.select_option('#cat-filtro-especie', 'fruto'); pg84.wait_for_timeout(250)
    f84 = [pg84.locator('#tabla-catalogo tbody tr').count(), pg84.inner_text('#cat-cuenta').strip()]
    pg84.select_option('#cat-filtro-especie', 'fuera'); pg84.wait_for_timeout(250)
    f84 += [pg84.locator('#tabla-catalogo tbody tr').count(), pg84.inner_text('#cat-cuenta').strip()]
    pg84.click('#cat-tipos .chip[data-tipo=programa]'); pg84.wait_for_timeout(300)
    f84 += [pg84.is_hidden('#caja-cat-filtro-especie')]
    pg84.click('#cat-tipos .chip[data-tipo=especie]'); pg84.wait_for_timeout(400)
    f84 += [pg84.input_value('#cat-filtro-especie'), pg84.locator('#tabla-catalogo tbody tr').count()]
    ok(f84 == [17, '17 de 83 especies', 8, '8 de 83 especies', True, '', 83],
       '«Mostrar» deja sólo las de fruto comestible o sólo las de fuera de la paleta, con su cuenta; en otro catálogo no aparece y al volver empieza en «Todas»: %s' % f84)
    # Alta: las dos preguntas sin respuesta de inicio; las dos son obligatorias
    pg84.click('#btn-cat-agregar'); pg84.wait_for_timeout(300)
    a84 = pg84.evaluate("""() => [[...document.querySelectorAll('#cat-paleta-botones .chip')].map(b => b.textContent), [...document.querySelectorAll('#cat-fruto-botones .chip')].map(b => b.textContent),
      document.querySelectorAll('#cat-paleta-botones .chip[aria-pressed=true], #cat-fruto-botones .chip[aria-pressed=true]').length]""")
    pg84.fill('#cat-nombre', 'Especie B179'); pg84.fill('#cat-cientifico', 'Genus bciento')
    pg84.click('#form-catalogo button[type=submit]'); pg84.wait_for_timeout(300)
    e84 = [pg84.locator('#cat-errores li').count(), pg84.is_visible('#cat-paleta-error'), pg84.is_visible('#cat-fruto-error')]
    pg84.click('#cat-paleta-botones .chip[data-valor="Sí"]'); pg84.click('#cat-fruto-botones .chip[data-valor="No"]'); pg84.click('#cat-fruto-botones .chip[data-valor="Sí"]'); pg84.wait_for_timeout(100)
    e84 += [pg84.is_visible('#cat-paleta-error'), pg84.locator('#cat-fruto-botones .chip[aria-pressed=true]').count(), pg84.input_value('#cat-fruto')]
    pg84.click('#form-catalogo button[type=submit]'); pg84.wait_for_timeout(500)
    n84 = pg84.evaluate("(() => { const e = SRP.ref.catalogoPorId['ESP-0084']; return e && [e.nombre, e.paleta_vegetal, e.fruto_comestible]; })()")
    ok(a84 == [['Sí', 'No'], ['Sí', 'No', 'Por determinar'], 0] and e84 == [2, True, True, False, 1, 'Sí'] and n84 == ['Especie B179', 'Sí', 'Sí'],
       'al dar de alta, paleta vegetal (Sí, No) y fruto comestible (Sí, No, Por determinar) empiezan sin respuesta y son obligatorias; se elige una por pregunta y se guarda: %s · %s · %s' % (a84, e84, n84))
    # Editar: la respuesta guardada viene marcada y el cambio queda en la bitácora con su nombre de pantalla
    pg84.evaluate("SRP.catalogos.abrirFormulario(SRP.ref.catalogoPorId['ESP-0056'])"); pg84.wait_for_timeout(300)
    r84 = pg84.evaluate("[document.querySelector('#cat-paleta-botones .chip[aria-pressed=true]').textContent, document.querySelector('#cat-fruto-botones .chip[aria-pressed=true]').textContent]")
    pg84.click('#cat-fruto-botones .chip[data-valor="Por determinar"]'); pg84.click('#form-catalogo button[type=submit]'); pg84.wait_for_timeout(500)
    b84 = pg84.evaluate("""async () => { const b = (await SRP.almacen.todos('bitacora')).filter(x => x.entidad_id === 'ESP-0056').pop();
      return [SRP.ref.catalogoPorId['ESP-0056'].fruto_comestible, b && b.detalle, SRP.configuracion.CAMPO.fruto_comestible]; }""")
    ok(r84 == ['Sí', 'Sí'] and b84 == ['Por determinar', 'Campos: fruto_comestible', 'fruto comestible'],
       'al editar el Durazno sus respuestas vienen marcadas; el cambio se guarda y la bitácora lo registra: %s · %s' % (r84, b84))
    # Un teléfono que ya tenía capturas recibe las especies nuevas y las dos respuestas sin perder nada
    c84 = pg84.evaluate("""async () => {
      const vieja = Object.assign({}, SRP.ref.catalogoPorId['ESP-0029']); delete vieja.paleta_vegetal; delete vieja.fruto_comestible;
      const propia = Object.assign({}, SRP.ref.catalogoPorId['ESP-0084']); delete propia.paleta_vegetal; delete propia.fruto_comestible;
      await SRP.almacen._tx(SRP.almacen.TABLAS_CATALOGO, 'readwrite', tx => { SRP.almacen.ponerCatalogo(tx, vieja); SRP.almacen.ponerCatalogo(tx, propia); SRP.almacen.quitarCatalogo(tx, SRP.ref.catalogoPorId['ESP-0079']); });
      await SRP.almacen.completarCatalogos(); await SRP.ref.recargar();
      const x = id => SRP.ref.catalogoPorId[id];
      return [x('ESP-0029').paleta_vegetal, x('ESP-0029').fruto_comestible, !!x('ESP-0079') && x('ESP-0079').paleta_vegetal, x('ESP-0084').paleta_vegetal, x('ESP-0084').fruto_comestible]; }""")
    ok(c84 == ['Sí', 'No', 'No', '', 'Por determinar'],
       'en un teléfono con capturas, las especies del catálogo toman sus respuestas y la que falta se agrega; la que dio de alta la Administración queda con el fruto «Por determinar» y la paleta por declarar: %s' % c84)
    # Captura: una especie fuera de la paleta se avisa en la lista, y se registra igual
    pg84.evaluate("SRP.sesion.cerrar(); SRP.app.mostrarAcceso()"); pg84.wait_for_timeout(300)
    entrar_como(pg84, 'u-coord-1'); pg84.wait_for_timeout(900)
    pg84.evaluate("SRP.app.mostrarVista('registrar')"); pg84.wait_for_timeout(500)
    iniciar_jornada(pg84, 'Paleta B179'); pg84.wait_for_timeout(700)
    pg84.fill('#campo-especie', 'peral'); pg84.wait_for_timeout(300)
    o84 = pg84.evaluate("[document.querySelector('.combo-opcion[data-id=\"ESP-0078\"] small').textContent, document.querySelector('.combo-opcion[data-id=\"ESP-0056\"]') ? 1 : 0]")
    pg84.fill('#campo-especie', 'durazno'); pg84.wait_for_timeout(300)
    o84 += [pg84.evaluate("document.querySelector('.combo-opcion[data-id=\"ESP-0056\"] small').textContent")]
    ok(o84[0] == 'Pyrus communis · Fuera de la paleta vegetal' and 'Fuera de la paleta' not in o84[2],
       'en Nuevo registro, la lista de especies avisa «Fuera de la paleta vegetal» sólo en las que lo están: %s' % o84)
    ok(err84 == [], 'sin errores de consola: %s' % err84[:2])
    ctx84.close()

    # ---------- ctx85: opacidad de las colonias en los mapas de campo; sustitución en morado y sin la especie del perdido ----------
    ctx85 = contexto_llano(viewport={'width':1280,'height':900}, geolocation={'latitude':19.4326,'longitude':-99.1332,'accuracy':5}, permissions=['geolocation'], timezone_id='America/Mexico_City')
    pg85 = ctx85.new_page(); err85 = []
    pg85.on('pageerror', lambda e: err85.append(str(e)))
    pg85.goto(BASE); pg85.wait_for_timeout(1300)
    entrar_como(pg85, 'u-coord-1'); pg85.wait_for_timeout(900)
    iniciar_jornada(pg85, 'Opacidad B184'); pg85.wait_for_timeout(500)
    pg85.evaluate("SRP.prioritarias.alternar()")   # las colonias empiezan apagadas: se encienden, como lo haría la persona
    pg85.click('#btn-ubicacion'); pg85.wait_for_timeout(1100)
    pg85.fill('#campo-especie', 'fres'); pg85.wait_for_timeout(200); pg85.dispatch_event('.combo-opcion[data-id="ESP-0029"]', 'mousedown'); pg85.wait_for_timeout(150)
    pg85.click('#form-plantacion button[type=submit]'); pg85.wait_for_timeout(1200)
    if pg85.is_visible('#dlg-resumen'): pg85.click('#btn-resumen-guardar'); pg85.wait_for_timeout(1500)
    # Opacidad en el mapa de Nuevo registro: se elige, se aplica, se recuerda y la ficha de la jornada la usa igual
    pg85.click('#vista-registrar .pri-capas-boton'); pg85.wait_for_timeout(200)
    o85 = pg85.evaluate("""() => { const op = document.querySelector('#vista-registrar [data-pri=opacidad]'); return [op.value, op.min, op.max, op.disabled]; }""")
    pg85.fill('#vista-registrar [data-pri=opacidad]', '80'); pg85.dispatch_event('#vista-registrar [data-pri=opacidad]', 'input'); pg85.wait_for_timeout(200)
    a85 = pg85.evaluate("""() => [document.querySelector('#vista-registrar .pri-capas output').textContent, SRP.mapa.mapa.getPane('prioritarias').style.opacity,
      JSON.parse(localStorage.getItem(SRP.prioritarias.CLAVE)).campo.opacidad]""")
    pg85.click('#vista-registrar [data-pri=ver]'); pg85.wait_for_timeout(200)
    apagada85 = pg85.evaluate("document.querySelector('#vista-registrar [data-pri=opacidad]').disabled")
    pg85.click('#vista-registrar [data-pri=ver]'); pg85.wait_for_timeout(200)
    ok(o85 == ['45', '10', '100', False] and a85 == ['80 %', '0.8', 0.8] and apagada85,
       'en Nuevo registro, la opacidad de las colonias empieza en 45 %%, va de 10 a 100, se aplica y se recuerda; con las colonias apagadas se apaga: %s · %s' % (o85, a85))
    j85 = pg85.evaluate("SRP.activa.jornada.id")
    pg85.evaluate("async id => { SRP.app.mostrarVista('jornadas'); await SRP.jornadas.abrir(id); }", j85); pg85.wait_for_timeout(1500)
    f85 = pg85.evaluate("""() => { const c = document.querySelector('#jornada-mapa .pri-capas'); const op = c && c.querySelector('[data-pri=opacidad]');
      const pane = document.querySelector('#jornada-mapa .leaflet-prioritarias-pane'); return [op && op.value, pane && pane.style.opacity]; }""")
    ok(f85 == ['80', '0.8'], 'la ficha de la jornada tiene la misma barra y usa la opacidad elegida: %s' % f85)
    # Sustitución: morado, «Guardar sustituto», «Cancelar sustitución» y sin la especie del perdido
    r85 = pg85.evaluate("async id => (await SRP.activa.registrosDe(await SRP.almacen.uno('jornadas', id)))[0].id", j85)
    pg85.evaluate("async id => { await SRP.registros.sustituir(await SRP.almacen.uno('plantaciones', id)); }", r85); pg85.wait_for_timeout(500)
    pg85.click('#sustituir-motivos .chip[data-motivo=ROBO]'); pg85.click('#btn-sustituir-seguir'); pg85.wait_for_timeout(1200)
    s85 = pg85.evaluate("""() => { const v = getComputedStyle(document.documentElement).getPropertyValue('--sustituto').trim().toLowerCase();
      const hex = c => '#' + c.match(/\\d+/g).slice(0, 3).map(n => Number(n).toString(16).padStart(2, '0')).join('');
      return [SRP.formulario.estado.especieId, document.getElementById('campo-especie').value, document.getElementById('edicion-franja-titulo').textContent,
        document.getElementById('edicion-franja-folio').textContent.startsWith('Fresno · ') && document.getElementById('edicion-franja-folio').textContent.endsWith(' · Robo'),
        hex(getComputedStyle(document.getElementById('edicion-franja')).backgroundColor) === v,
        hex(getComputedStyle(document.querySelector('#vista-registrar .registrar-columnas')).borderTopColor) === v,
        document.getElementById('btn-revisar').textContent.trim(), document.getElementById('btn-cancelar-edicion').textContent.trim(),
        [...document.querySelectorAll('#especies-recientes .chip')].map(b => b.textContent + ':' + b.getAttribute('aria-pressed'))]; }""")
    ok(s85 == [None, '', 'Sustituyendo árbol', True, True, True, 'Guardar sustituto', 'Cancelar sustitución', ['La misma: Fresno:false']],
       'al sustituir, la franja y el marco son morados, la especie llega vacía y el primer botón rápido es «La misma»: %s' % s85)
    # «Cancelar sustitución» mide lo mismo que «Guardar sustituto», en computadora y en teléfono
    anchos85 = []
    for vp in ({'width': 1280, 'height': 900}, {'width': 390, 'height': 844}):
        pg85.set_viewport_size(vp); pg85.wait_for_timeout(300)
        anchos85.append(pg85.evaluate("(() => { const g = document.getElementById('btn-revisar').getBoundingClientRect(), c = document.getElementById('btn-cancelar-edicion').getBoundingClientRect(); return [Math.round(g.width) === Math.round(c.width), Math.round(g.left) === Math.round(c.left), c.top >= g.bottom]; })()"))
    pg85.set_viewport_size({'width': 1280, 'height': 900}); pg85.wait_for_timeout(300)
    ok(anchos85 == [[True, True, True], [True, True, True]], '«Cancelar sustitución» va debajo de «Guardar sustituto» y mide lo mismo, en computadora y en teléfono: %s' % anchos85)
    pg85.click('#btn-ubicacion'); pg85.wait_for_timeout(900)
    pg85.click('#form-plantacion button[type=submit]'); pg85.wait_for_timeout(500)
    e85 = [pg85.is_visible('#campo-especie-error'), pg85.evaluate("SRP.app.vista")]
    pg85.click('#especies-recientes .chip-misma'); pg85.wait_for_timeout(150)
    m85 = pg85.evaluate("[SRP.formulario.estado.especieId, document.querySelector('#especies-recientes .chip-misma').getAttribute('aria-pressed'), !document.getElementById('campo-especie-error')]")
    ok(e85 == [True, 'registrar'] and m85 == ['ESP-0029', 'true', True],
       'sin elegir especie el sustituto no se guarda; «La misma» la pone y quita el error: %s · %s' % (e85, m85))
    pg85.click('#btn-cancelar-edicion'); pg85.wait_for_timeout(900)
    c85 = pg85.evaluate("""() => [document.getElementById('vista-registrar').dataset.sustituyendo || '', document.getElementById('edicion-franja-titulo').textContent,
      document.getElementById('btn-cancelar-edicion').textContent.trim()]""")
    ok(c85 == ['', 'Editando registro', 'Cancelar edición'], 'al cancelar, el formulario deja el morado y sus textos de sustitución: %s' % c85)
    ok(err85 == [], 'sin errores de consola: %s' % err85[:2])
    ctx85.close()

    # ---------- ctx86: al iniciar la jornada en el teléfono, la captura empieza arriba ----------
    ctx86 = contexto_llano(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True, timezone_id='America/Mexico_City')
    pg86 = ctx86.new_page(); err86 = []
    pg86.on('pageerror', lambda e: err86.append(str(e)))
    pg86.goto(BASE); pg86.wait_for_timeout(1300)
    entrar_como(pg86, 'u-cabo-1'); pg86.wait_for_timeout(900)
    pg86.evaluate("SRP.app.mostrarVista('registrar')"); pg86.wait_for_timeout(500)
    pg86.fill('#ini-nombre', 'Arriba B185'); pg86.fill('#ini-fecha', HOY); pg86.select_option('#ini-programa', 'p-refor'); pg86.fill('#ini-meta', '5')
    pg86.evaluate("document.getElementById('btn-iniciar-jornada').scrollIntoView({ block: 'center' })"); pg86.wait_for_timeout(200)
    abajo86 = pg86.evaluate("scrollY")
    pg86.click('#btn-iniciar-jornada'); esperar(pg86, "!!SRP.activa.jornada", 3000); pg86.wait_for_timeout(600)
    a86 = pg86.evaluate("[scrollY, document.activeElement.id, document.getElementById('franja-jornada') ? document.getElementById('franja-jornada').getBoundingClientRect().top < innerHeight : true]")
    ok(abajo86 > 300 and a86 == [0, 'btn-ubicacion', True], 'al iniciar la jornada en el teléfono la pantalla vuelve arriba, con la jornada a la vista, y el foco queda en la ubicación: %s desde %s' % (a86, abajo86))
    # «Jornada completa»: el título recibe el foco sin marco, y si la ventana se estira, el contenido no se reparte
    pg86.evaluate("SRP.formulario.avisarCompleta(5)"); pg86.wait_for_timeout(400)
    c86 = pg86.evaluate("""() => { const d = document.getElementById('dlg-completa'), t = document.getElementById('dlg-completa-titulo'), x = document.getElementById('dlg-completa-texto');
      const pegados = () => Math.round(x.getBoundingClientRect().top - t.getBoundingClientRect().bottom);
      const normal = [Math.round(d.getBoundingClientRect().height), pegados()];
      d.style.height = '90vh'; const estirada = pegados(); d.style.height = '';
      return [document.activeElement.id, getComputedStyle(t).outlineStyle, normal[1], estirada, normal[0] < innerHeight * 0.75]; }""")
    ok(c86[0] == 'dlg-completa-titulo' and c86[1] == 'none' and c86[3] == c86[2] and c86[4],
       '«Jornada completa» pone el foco en su título sin marco, mide lo que su contenido y, si se estira, el contenido no se separa: %s' % c86)
    pg86.click('#btn-completa-seguir'); pg86.wait_for_timeout(300)
    ok(err86 == [], 'sin errores de consola: %s' % err86[:2])
    ctx86.close()

    # ---------- ctx87: Registrar jornada sin repeticiones; «Jornada completa» con «Cerrar jornada» primero ----------
    ctx87 = contexto_llano(viewport={'width':390,'height':844}, geolocation={'latitude':19.4326,'longitude':-99.1332,'accuracy':5}, permissions=['geolocation'], timezone_id='America/Mexico_City')
    pg87 = ctx87.new_page(); err87 = []
    pg87.on('pageerror', lambda e: err87.append(str(e)))
    pg87.goto(BASE); pg87.wait_for_timeout(1300)
    entrar_como(pg87, 'u-cabo-1'); pg87.wait_for_timeout(900)
    pg87.evaluate("SRP.app.mostrarVista('registrar')"); pg87.wait_for_timeout(500)
    pg87.click('#btn-ini-detectar'); pg87.wait_for_timeout(1500)
    r87 = pg87.evaluate("""() => { const vis = el => !!el && el.getClientRects().length > 0;
      const espejos = [...document.querySelectorAll('#vista-registrar .espejo, #vista-registrar [data-espejo]')].filter(vis);
      return [document.querySelectorAll('#ini-lugar .pri-marca').length, !document.querySelector('.pri-escala'),
        document.getElementById('ini-ubicacion').placeholder, !document.getElementById('ini-ubicacion-ayuda'),
        [...document.querySelectorAll('#vista-registrar summary')].filter(vis).filter(x => x.textContent.includes('Lo que viaja a la base')).length,
        vis(document.getElementById('espejo-campos'))]; }""")
    ok(r87 == [1, True, 'Calle y número, entre calles o tramo', True, 1, False],
       'Registrar jornada: la prioridad va con su marca en el renglón de lo detectado, la dirección lleva su ejemplo dentro y sólo se ve la sección de campos de la jornada: %s' % r87)
    iniciar_jornada(pg87, 'Orden B186'); pg87.wait_for_timeout(500)
    pg87.evaluate("SRP.formulario.avisarCompleta(3)"); pg87.wait_for_timeout(400)
    c87 = pg87.evaluate("""() => { const c = document.getElementById('btn-completa-cerrar').getBoundingClientRect(), s = document.getElementById('btn-completa-seguir').getBoundingClientRect();
      return [document.getElementById('dlg-completa-texto').textContent, c.top < s.top || (c.top === s.top && c.left < s.left)]; }""")
    pg87.click('#btn-completa-seguir'); pg87.wait_for_timeout(300)
    ok(c87 == ['Registró los 3 árboles previstos en la jornada «Orden B186».', True], '«Jornada completa» dice «en la jornada» y ofrece primero «Cerrar jornada»: %s' % c87)
    # «Especifique la especie» se marca obligatoria; «Revise antes de guardar» no repite de dónde sale el programa
    pg87.fill('#campo-especie', 'zzzz'); pg87.wait_for_timeout(200); pg87.dispatch_event('#op-otra', 'mousedown'); pg87.wait_for_timeout(200)
    o87 = pg87.evaluate("!!document.querySelector('label[for=campo-otra-especie] .obligatorio')")
    pg87.fill('#campo-otra-especie', 'Árbol raro'); pg87.click('#btn-ubicacion'); pg87.wait_for_timeout(1100)
    pg87.click('#form-plantacion button[type=submit]'); pg87.wait_for_timeout(900)
    v87 = pg87.evaluate("(() => { const d = document.getElementById('dlg-resumen'); return [d.open, d.textContent.includes('El de la jornada'), d.textContent.includes('Reforestación Urbana')]; })()")
    ok(o87 and v87 == [True, False, True], '«Especifique la especie» lleva su asterisco y la revisión dice el programa sin «El de la jornada»: %s · %s' % (o87, v87))
    ok(err87 == [], 'sin errores de consola: %s' % err87[:2])
    ctx87.close()

    # ---------- ctx88: la ubicación de la jornada es obligatoria ----------
    ctx88 = contexto_llano(viewport={'width':390,'height':844}, timezone_id='America/Mexico_City')
    pg88 = ctx88.new_page(); err88 = []
    pg88.on('pageerror', lambda e: err88.append(str(e)))
    pg88.add_init_script("window.__sinPuntoAutomatico = true")
    pg88.goto(BASE); pg88.wait_for_timeout(1300)
    entrar_como(pg88, 'u-cabo-1'); pg88.wait_for_timeout(900)
    pg88.evaluate("SRP.app.mostrarVista('registrar')"); pg88.wait_for_timeout(500)
    r88 = pg88.evaluate("[document.getElementById('etq-ini-punto').textContent.trim(), !!document.querySelector('#etq-ini-punto .obligatorio')]")
    pg88.fill('#ini-nombre', 'Sin punto B188'); pg88.fill('#ini-fecha', HOY); pg88.select_option('#ini-programa', 'p-refor'); pg88.fill('#ini-meta', '5')
    pg88.click('#btn-iniciar-jornada'); pg88.wait_for_timeout(600)
    e88 = pg88.evaluate("""() => [!!SRP.activa.jornada, document.getElementById('btn-ini-detectar-error') && document.getElementById('btn-ini-detectar-error').textContent.trim(),
      [...document.querySelectorAll('#ini-errores li')].map(l => l.textContent)]""")
    ok(r88 == ['Ubicación de la jornada *', True] and e88[0] is False and 'Ubique la jornada' in (e88[1] or '') and any('Ubique la jornada' in t for t in e88[2]),
       'Registrar jornada pide la ubicación con asterisco; sin ella no inicia y lo dice bajo el botón y en el resumen: %s · %s' % (r88, e88))
    pg88.evaluate("document.getElementById('ini-detalles-coord').open = true"); pg88.fill('#ini-coord-lat', '19.432600'); pg88.fill('#ini-coord-lng', '99.133200'); pg88.click('#btn-ini-coord-aplicar'); pg88.wait_for_timeout(300)
    q88 = pg88.evaluate("!document.getElementById('btn-ini-detectar-error')")
    pg88.click('#btn-iniciar-jornada'); pg88.wait_for_timeout(800)
    j88 = pg88.evaluate("SRP.activa.jornada && [SRP.activa.jornada.nombre, SRP.activa.jornada.punto_origen, SRP.activa.jornada.alcaldia]")
    ok(q88 and j88 == ['Sin punto B188', 'manual', 'Cuauhtémoc'], 'al capturar las coordenadas a mano el error se va y la jornada se registra con su punto: %s' % j88)
    # Recuadro de edición: no se repite lo que dice la franja; la prioridad va junto a la colonia y antes de la dirección
    pg88.evaluate("async () => { const j = SRP.activa.jornada; j.ubicacion = 'Calle Uno 123'; await SRP.almacen.guardarConBitacora('jornadas', j, null); SRP.app.mostrarVista('jornadas'); }"); pg88.wait_for_timeout(1200)
    o88 = pg88.evaluate("""() => { const l = document.querySelector('#lista-jornadas li .jornada-lugar'); const t = l.textContent.replace(/\\s+/g, ' ').trim();
      return [t, !!l.querySelector('.pri-marca .pri-muestra'), !document.querySelector('#lista-jornadas .jornada-prioridad')]; }""")
    ok(o88[0].startswith('Cuauhtémoc · Col. ') and ' · prioridad ' in o88[0] and o88[0].endswith(' · Calle Uno 123') and o88[1:] == [True, True],
       'la tarjeta dice alcaldía · colonia · prioridad con su muestra · dirección, sin renglón aparte de prioridad: %s' % o88)
    ok(err88 == [], 'sin errores de consola: %s' % err88[:2])
    ctx88.close()

    # ---------- ctx89: «Lo que viaja a la base», igual en todas las pantallas; sustitución en morado ----------
    ctx89 = contexto_llano(viewport={'width':1280,'height':900}, geolocation={'latitude':19.4326,'longitude':-99.1332,'accuracy':5}, permissions=['geolocation'], timezone_id='America/Mexico_City')
    pg89 = ctx89.new_page(); err89 = []
    pg89.on('pageerror', lambda e: err89.append(str(e)))
    pg89.goto(BASE); pg89.wait_for_timeout(1300)
    entrar_como(pg89, 'u-cabo-1'); pg89.wait_for_timeout(900)
    pg89.evaluate("SRP.app.mostrarVista('registrar')"); pg89.wait_for_timeout(500)
    pg89.fill('#ini-nombre', 'Espejo B188'); pg89.wait_for_timeout(200)
    caja89 = '#panel-iniciar-jornada [data-espejo="iniciar"]'
    pg89.click(caja89 + ' summary'); pg89.wait_for_timeout(300)
    s89 = pg89.evaluate("""sel => { const d = document.querySelector(sel + ' details'); const filas = c => [...d.querySelectorAll(c + ' tbody tr')].map(tr => [tr.cells[0].textContent, tr.cells[2].textContent]);
      return [d.open, d.querySelector('summary').textContent, d.querySelector('.espejo-destino').textContent.replace(/\\s+/g, ' '),
        Object.fromEntries(filas('.espejo-visibles')).nombre || '', filas('.espejo-ocultos').some(f => f[0] === 'id'), filas('.espejo-bitacora-tabla').length,
        [...document.querySelectorAll('#vista-registrar details')].filter(x => x.getClientRects().length && x.textContent.includes('Lo que viaja a la base')).length]; }""", caja89)
    ok(s89[0] and s89[1] == 'Lo que viaja a la base de datos' and 'srp_db › tabla jornadas' in s89[2] and 'esquema srp › tabla jornadas' in s89[2] and 'bitacora' in s89[2]
       and s89[3] and s89[4] and s89[5] == 9 and s89[6] == 1,
       'en Registrar jornada «Lo que viaja a la base de datos» se despliega y dice dónde se guarda, lo que se ve con su etiqueta, lo que no y su bitácora: %s' % s89)
    pg89.fill('#ini-nombre', 'Espejo B188 bis'); pg89.wait_for_timeout(300)
    ok(pg89.evaluate("document.querySelector('" + caja89 + " details').open"), 'al seguir escribiendo, la sección sigue abierta')
    iniciar_jornada(pg89, 'Espejo árbol B188'); pg89.wait_for_timeout(500)
    a89 = pg89.evaluate("""() => { const d = document.querySelector('#espejo-campos details'); const vis = [...d.querySelectorAll('#espejo-visibles tr')].map(tr => [tr.cells[0].textContent, tr.cells[2].textContent]);
      return [d.querySelector('summary').textContent, d.querySelector('.espejo-destino').textContent.includes('tabla plantaciones'), vis.some(f => f[0] === 'especie_id' && f[1]),
        document.querySelectorAll('#espejo-cuerpo tr').length > 10, document.querySelectorAll('#espejo-bitacora tr').length]; }""")
    ok(a89[:4] == ['Lo que viaja a la base de datos', True, True, True] and a89[4] == 9, 'en Nuevo registro, la misma sección para el árbol: %s' % a89)
    # Sustituir: franja e icono morados, textos nuevos
    pg89.click('#btn-ubicacion'); pg89.wait_for_timeout(1100)
    pg89.fill('#campo-especie', 'fres'); pg89.wait_for_timeout(200); pg89.dispatch_event('.combo-opcion[data-id="ESP-0029"]', 'mousedown'); pg89.wait_for_timeout(150)
    pg89.click('#form-plantacion button[type=submit]'); pg89.wait_for_timeout(1200)
    if pg89.is_visible('#dlg-resumen'): pg89.click('#btn-resumen-guardar'); pg89.wait_for_timeout(1500)
    r89 = pg89.evaluate("async () => (await SRP.activa.registrosDe(SRP.activa.jornada))[0].id")
    pg89.evaluate("async id => { await SRP.registros.sustituir(await SRP.almacen.uno('plantaciones', id)); }", r89); pg89.wait_for_timeout(500)
    t89 = pg89.evaluate("""() => { const v = getComputedStyle(document.documentElement).getPropertyValue('--sustituto').trim().toLowerCase();
      const hex = c => '#' + c.match(/\\d+/g).slice(0, 3).map(n => Number(n).toString(16).padStart(2, '0')).join('');
      const d = document.getElementById('dlg-sustituir');
      return [hex(getComputedStyle(d).borderTopColor) === v, hex(getComputedStyle(document.getElementById('dlg-sustituir-icono')).backgroundColor) === v,
        !!document.querySelector('#dlg-sustituir-icono svg'), document.getElementById('dlg-sustituir-texto').textContent.includes('se perdió por alguna razón. El nuevo árbol se registra en la misma jornada'),
        d.querySelector('legend').textContent.trim()]; }""")
    pg89.keyboard.press('Escape'); pg89.wait_for_timeout(200)
    ok(t89 == [True, True, True, True, 'Razón de la sustitución *'], '«Sustituir árbol» lleva la franja y el icono morados, y dice «se perdió por alguna razón» y «Razón de la sustitución»: %s' % t89)
    ok(err89 == [], 'sin errores de consola: %s' % err89[:2])
    ctx89.close()

    # ---------- ctx90: chips de programa, confirmación breve, nota de «Jornada completa» y deslizador de opacidad ----------
    ctx90 = contexto_llano(viewport={'width':390,'height':844}, geolocation={'latitude':19.4326,'longitude':-99.1332,'accuracy':5}, permissions=['geolocation'], timezone_id='America/Mexico_City')
    pg90 = ctx90.new_page(); err90 = []
    pg90.on('pageerror', lambda e: err90.append(str(e)))
    pg90.goto(BASE); pg90.wait_for_timeout(1300)
    entrar_como(pg90, 'u-cabo-1'); pg90.wait_for_timeout(900)
    # Sin jornadas propias: sólo el chip fijo de Reforestación Urbana
    pg90.evaluate("async () => { await SRP.almacen._tx(['jornadas'], 'readwrite', tx => tx.objectStore('jornadas').clear()); SRP.activa.mostrarInicio(true); }"); pg90.wait_for_timeout(600)
    v90 = pg90.evaluate("[...document.querySelectorAll('#ini-programa-chips .chip')].map(x => x.textContent)")
    ok(v90 == ['Reforestación Urbana'], 'quien no ha usado otros programas ve un solo chip, el de Reforestación Urbana: %s' % v90)
    # Con jornadas en otros programas: después del fijo, los que más ha usado, en ese orden
    pg90.evaluate("""async () => { const u = SRP.sesion.usuario; const j = (id, p) => ({ id, nombre: id, fecha: '2026-09-01', cabo_id: u.id, estatus: 'cerrada', programa_id: p });
      await SRP.almacen._tx(['jornadas'], 'readwrite', tx => { const s = tx.objectStore('jornadas'); [j('a', 'p-compensaciones'), j('b', 'p-centro'), j('c', 'p-centro'), j('d', 'p-refor')].forEach(x => s.put(x)); });
      SRP.activa.mostrarInicio(true); }"""); pg90.wait_for_timeout(600)
    p90 = pg90.evaluate("""() => { const c = [...document.querySelectorAll('#ini-programa-chips .chip')];
      return [!document.getElementById('ini-programa-chips').hidden, c.map(x => x.textContent), c.length && c[0].dataset.id,
        document.getElementById('ini-programa-chips').compareDocumentPosition(document.getElementById('ini-programa')) & Node.DOCUMENT_POSITION_FOLLOWING]; }""")
    ok(p90[0] and p90[1] == ['Reforestación Urbana', 'Centro Histórico', 'Compensaciones'] and p90[2] == 'p-refor' and p90[3],
       'sobre la lista: Reforestación Urbana primero y después los programas usados, del más usado al menos: %s' % p90)
    pg90.click('#ini-programa-chips .chip:nth-child(2)'); pg90.wait_for_timeout(200)
    q90 = pg90.evaluate("""() => [document.getElementById('ini-programa').value, [...document.querySelectorAll('#ini-programa-chips .chip')].map(c => c.getAttribute('aria-pressed'))]""")
    ok(q90[0] == pg90.evaluate("document.querySelector('#ini-programa-chips .chip:nth-child(2)').dataset.id") and q90[1] == ['false', 'true', 'false'],
       'tocar un chip elige ese programa en la lista y queda marcado: %s' % q90)
    pg90.select_option('#ini-programa', 'p-refor'); pg90.wait_for_timeout(150)
    ok(pg90.evaluate("[...document.querySelectorAll('#ini-programa-chips .chip')].map(c => c.getAttribute('aria-pressed'))") == ['true', 'false', 'false'],
       'elegir en la lista marca su chip')
    # Con el programa «Solicitud especial» desde un chip aparece su bloque, igual que desde la lista
    pg90.evaluate("""() => { const s = document.getElementById('ini-programa'); s.value = 'p-solicitud'; s.dispatchEvent(new Event('change', { bubbles: true })); }""")
    pg90.wait_for_timeout(200)
    sol90 = pg90.evaluate("!!document.querySelector('#ini-caja-solicitud input, #ini-caja-solicitud select') && getComputedStyle(document.getElementById('ini-caja-solicitud')).display !== 'none'")
    pg90.select_option('#ini-programa', 'p-refor'); pg90.wait_for_timeout(150)
    ok(sol90, 'el bloque de la solicitud sigue apareciendo con su programa')
    # Una institución con un solo programa no lleva chips
    pg90.evaluate("SRP.sesion.cerrar(); SRP.app.mostrarAcceso()"); pg90.wait_for_timeout(300)
    entrar_como(pg90, 'u-cabo-alc'); pg90.wait_for_timeout(900)
    pg90.evaluate("SRP.activa.mostrarInicio(true)"); pg90.wait_for_timeout(500)
    ok(pg90.is_hidden('#ini-programa-chips') and pg90.input_value('#ini-programa') == 'p-refor', 'con un solo programa posible no hay chips: ya viene elegido')
    ok(pg90.evaluate("SRP.formulario.DURACION_CONFIRMACION") == 1000, 'la confirmación al centro dura un segundo')
    ok('al cerrar se ajusta la cantidad prevista' in pg90.evaluate("document.querySelector('#dlg-completa .completa-nota').textContent"),
       '«Jornada completa» dice que al cerrar se ajusta la cantidad prevista')
    # El deslizador de opacidad: área de toque de 44 px y a todo lo ancho del panel de campo
    pg90.evaluate("SRP.sesion.cerrar(); SRP.app.mostrarAcceso()"); pg90.wait_for_timeout(300)
    entrar_como(pg90, 'u-cabo-1'); pg90.wait_for_timeout(900)
    iniciar_jornada(pg90, 'Deslizador B189'); pg90.wait_for_timeout(800)
    pg90.click('#mapa .pri-capas-boton'); pg90.wait_for_timeout(300)
    d90 = pg90.evaluate("""() => { const r = document.querySelector('#mapa [data-pri=opacidad]'); const p = r.closest('.pri-capas-panel');
      if (!r.getClientRects().length) return null; const a = r.getBoundingClientRect(), b = p.getBoundingClientRect();
      return [Math.round(a.height), Math.round(a.width), Math.round(b.width)]; }""")
    ok(d90 and d90[0] >= 44 and d90[1] >= d90[2] - 40, 'el deslizador de opacidad mide 44 px de alto y ocupa el ancho del panel: %s' % d90)
    ok(err90 == [], 'sin errores de consola: %s' % err90[:2])
    ctx90.close()

    # ---------- ctx91: la versión nueva se busca también con la app abierta, y se avisa al aplicarla ----------
    ctx91 = contexto_llano(viewport={'width':390,'height':844})
    pg91 = ctx91.new_page(); err91 = []
    pg91.on('pageerror', lambda e: err91.append(str(e)))
    pg91.goto(BASE); pg91.wait_for_timeout(1300)
    ok(pg91.evaluate("SRP.conexion.INTERVALO_VERSION") == 15 * 60 * 1000, 'con la app abierta se pregunta por una versión nueva cada 15 minutos')
    n91 = pg91.evaluate("""async () => { const c = SRP.conexion; let n = 0; const orig = c.buscarVersionNueva; c.buscarVersionNueva = () => { n += 1; };
      c.INTERVALO_VERSION = 200; c.vigilarVersion();
      for (let i = 0; i < 100 && n < 3; i++) await new Promise(r => setTimeout(r, 100));
      clearInterval(c._vigilancia); c.buscarVersionNueva = orig; return n; }""")
    ok(n91 >= 3, 'la pregunta se repite sola mientras la app está abierta: %s veces' % n91)
    pg91.evaluate("sessionStorage.setItem(SRP.conexion.CLAVE_ANTERIOR, '0.0.1')")
    pg91.reload(); pg91.wait_for_timeout(1300)
    v91 = pg91.evaluate("SRP.CONFIG.VERSION")
    a91 = pg91.evaluate("[document.getElementById('aviso').hidden, document.getElementById('aviso').innerText.trim(), document.getElementById('aviso').dataset.tipo]")
    ok(a91 == [False, 'Se actualizó a la versión ' + v91 + '.', 'exito'], 'tras recargar por una versión nueva, un aviso verde dice a cuál se actualizó: %s' % a91)
    ok(err91 == [], 'sin errores de consola: %s' % err91[:2])
    ctx91.close()

    # ---------- ctx92: el horario de la jornada va en Conciliación, no en el renglón de arriba ----------
    ctx92 = contexto_llano(viewport={'width':390,'height':844}, timezone_id='America/Mexico_City')
    pg92 = ctx92.new_page(); err92 = []
    pg92.on('pageerror', lambda e: err92.append(str(e)))
    pg92.goto(BASE); pg92.wait_for_timeout(1300)
    entrar_como(pg92, 'u-cabo-1'); pg92.wait_for_timeout(900)
    pg92.evaluate("""async () => { const u = SRP.sesion.usuario, hoy = SRP.util.fechaHoy();
      const iso = (h, m) => new Date(hoy + 'T' + String(h).padStart(2, '0') + ':' + String(m).padStart(2, '0') + ':00-06:00').toISOString();
      const j = { id: 'jr-b190', nombre: 'Horario B190', ubicacion: '', fecha: hoy, comentarios: '', programa_id: 'p-refor', cabo_id: u.id, estatus: 'cerrada',
        organizacion_id: u.organizacion_id, lat: 19.4326, lng: -99.1332, fecha_inicio: iso(17, 40), fecha_cierre: iso(19, 48), encargado_id: u.id, editado_por_id: null,
        fecha_ultima_edicion: null, arboles_previstos: 3, puntos_revisados: [], reporte_en: null };
      await SRP.almacen.guardarConBitacora('jornadas', j, null);
      const base = (await SRP.almacen.todos('plantaciones'))[0];
      const horas = [[17, 49], [18, 45], [19, 42]];
      for (let i = 0; i < 3; i++) await SRP.almacen.guardarConBitacora('plantaciones', Object.assign({}, base, { id: 'pl-b190-' + i, jornada_id: j.id, cabo_id: u.id, fecha_plantacion: hoy,
        fecha_registro: iso(horas[i][0], horas[i][1]), estatus: 'activo', lat: 19.4326 + i * 0.00005, lng: -99.1332, folio: null, sustituye_id: null }), null);
      SRP.app.mostrarVista('jornadas'); await SRP.jornadas.abrir(j.id); }""")
    pg92.wait_for_timeout(1500)
    h92 = pg92.evaluate("[document.getElementById('jornada-horario').hidden, document.getElementById('jornada-horario').textContent, document.getElementById('jornada-sub').textContent]")
    ok(h92[0] is False and h92[1] == 'Horario: 17:49 a 19:42 (1 h 53 min) · cerrada hoy a las 19:48 · 57 min entre árbol y árbol en promedio'
       and '17:49' not in h92[2] and '19:48' not in h92[2] and 'cerrada' in h92[2],
       'en Conciliación, el horario: del primer al último árbol, el cierre y el promedio entre árboles; arriba sólo «cerrada»: %s' % h92[:2])
    m92 = pg92.evaluate("""() => { const t = '2026-10-07T19:57:10-06:00'; SRP.jornadas.pintarHorario({ estatus: 'abierta' }, [{ fecha_registro: t }, { fecha_registro: '2026-10-07T19:57:40-06:00' }]);
      return document.getElementById('jornada-horario').textContent; }""")
    ok(m92 == 'Horario: 2 árboles, a las 19:57', 'dos árboles en el mismo minuto: sin duración ni promedio en cero: %s' % m92)
    ok(err92 == [], 'sin errores de consola: %s' % err92[:2])
    ctx92.close()

    # ---------- ctx93: en el teléfono, los filtros de Jornadas plegados; el renglón «Siguiente» sólo cuando agrega algo ----------
    ctx93 = contexto_llano(viewport={'width':390,'height':844}, timezone_id='America/Mexico_City')
    ctx93.add_init_script("window.__filtrosComoEnTelefono = true")
    pg93 = ctx93.new_page(); err93 = []
    pg93.on('pageerror', lambda e: err93.append(str(e)))
    pg93.goto(BASE); pg93.wait_for_timeout(1300)
    entrar_como(pg93, 'u-dir-1'); pg93.wait_for_timeout(900)
    # Una jornada abierta de un cabo, con su árbol: lo que sigue es cerrarla
    pg93.evaluate("""async () => { const u = 'u-cabo-1', hoy = SRP.util.fechaHoy(), t = SRP.derivacion.derivar(19.4326, -99.1332);
      await SRP.almacen.guardarConBitacora('jornadas', { id: 'jr-b194', nombre: 'Por cerrar B194', fecha: hoy, cabo_id: u, estatus: 'abierta', programa_id: 'p-refor', organizacion_id: 'o-sedema',
        arboles_previstos: 1, puntos_revisados: [], fecha_inicio: new Date().toISOString(), lat: 19.4326, lng: -99.1332, alcaldia: t.alcaldia, colonia: t.colonia }, null);
      await SRP.almacen.guardarConBitacora('plantaciones', { id: 'pl-b194', jornada_id: 'jr-b194', cabo_id: u, especie_id: 'ESP-0002', especie_otra: '', programa_id: 'p-refor', lat: 19.4326, lng: -99.1332,
        punto_origen: 'gps', gps_precision_m: 5, fecha_plantacion: hoy, fecha_registro: new Date().toISOString(), estatus: 'activo', alcaldia: t.alcaldia, colonia: t.colonia, uga: t.uga, capa_version: t.capa_version,
        folio: null, sustituye_id: null, comentarios: '' }, null);
      SRP.app.mostrarVista('jornadas'); }""")
    pg93.wait_for_timeout(1200)
    f93 = pg93.evaluate("""() => { const p = document.getElementById('jornada-panel-filtros'), t = document.querySelector('#lista-jornadas .jornada');
      return [p.getClientRects().length === 0, !!document.getElementById('jornada-btn-filtros').getClientRects().length, t ? Math.round(t.getBoundingClientRect().top) : null]; }""")
    ok(f93[0] and f93[1] and f93[2] is not None and f93[2] < 844, 'en el teléfono los filtros de Jornadas arrancan plegados, con su botón, y la primera jornada se ve en la primera pantalla: %s' % f93)
    pg93.click('#jornada-btn-filtros'); pg93.wait_for_timeout(200)
    pg93.click('#jornada-atajos [data-atajo=periodo]'); pg93.click('#jornada-periodo [data-rapido=anio]'); pg93.wait_for_timeout(600)
    pg93.click('#jornada-btn-filtros'); pg93.wait_for_timeout(200)
    g93 = pg93.evaluate("[document.getElementById('jornada-panel-filtros').getClientRects().length === 0, document.getElementById('jornada-filtros-cuenta').textContent, document.getElementById('jornada-fichas').innerText.trim()]")
    ok(g93[0] and g93[1] == '1' and HOY[:4] in g93[2], '«Filtros» los abre y los cierra; plegados, el botón dice cuántos hay y las fichas dicen cuáles: %s' % g93)
    # El Directivo no cierra jornadas: el renglón dice que lo hace el cabo
    pg93.evaluate("SRP.jornadas.abrir('jr-b194')"); pg93.wait_for_timeout(1200)
    d93 = pg93.evaluate("[document.getElementById('jornada-siguiente').hidden, document.getElementById('jornada-siguiente').textContent]")
    ok(d93[0] is False and d93[1].startswith('Siguiente: cerrar la jornada') and d93[1].endswith('(lo hace el cabo).'), 'el Directivo ve qué sigue con «(lo hace el cabo)», porque no puede hacerlo: %s' % d93)
    ok(err93 == [], 'sin errores de consola: %s' % err93[:2])
    ctx93.close()

    # ---------- ctx94: propuestas de la auditoría completa, en computadora ----------
    ctx94 = b.new_context(viewport={'width':1280,'height':800}, timezone_id='America/Mexico_City'); pg94 = ctx94.new_page(); err94 = []
    pg94.on('pageerror', lambda e: err94.append(str(e)))
    pg94.goto(BASE); pg94.wait_for_timeout(1300)
    # El aviso del acceso de prueba es una advertencia: ámbar, con el texto al día
    a94 = pg94.evaluate("""() => { const a = document.querySelector('#acceso-prueba .aviso-simulado'), s = getComputedStyle(a);
      return [a.textContent.trim(), s.borderLeftColor, s.color]; }""")
    ok(a94[0].endswith('Con el servidor, cada cuenta entra con su correo y su contraseña.') and 'proveedor' not in a94[0] and a94[1:] == ['rgb(217, 138, 30)', 'rgb(138, 75, 0)'],
       'el aviso del acceso de prueba va en ámbar y dice cómo se entrará con el servidor: %s' % a94)
    # Con datos de prueba el pie lleva el bloque; en la versión real, sólo el número
    v94 = pg94.evaluate("() => { const C = SRP.CONFIG, f = C.ES_FICTICIO; C.ES_FICTICIO = false; const real = SRP.util.textoVersion(); C.ES_FICTICIO = f; return [real, C.VERSION, document.getElementById('version').textContent, C.ETAPA]; }")
    ok(v94[0] == v94[1] and v94[2] == v94[1] + ' (' + v94[3] + ')', 'el pie dice «%s» con datos de prueba y «%s» en la versión real' % (v94[2], v94[0]))
    # «Colocar punto» y «Filtros» con su icono, como las demás acciones
    i94 = pg94.evaluate("['btn-ini-coord-aplicar', 'btn-coord-aplicar', 'btn-filtros', 'jornada-btn-filtros'].map(id => !!document.querySelector('#' + id + ' svg'))")
    ok(i94 == [True, True, True, True], '«Colocar punto» y «Filtros» llevan su icono: %s' % i94)
    # El texto de código, con la monoespaciada del proyecto
    c94 = pg94.evaluate("() => { const c = document.createElement('code'); document.body.appendChild(c); const f = getComputedStyle(c).fontFamily; c.remove(); return f; }")
    ok(c94.startswith('ui-monospace'), 'el texto de código usa la monoespaciada del proyecto: %s' % c94)
    entrar_como(pg94, 'u-admin-1'); pg94.wait_for_timeout(1000)
    # En computadora las listas empiezan de 25 en 25
    p94 = pg94.evaluate("[SRP.util.tamInicial(), SRP.util.paginar(Array(60).fill(0), 1, 'lista-de-prueba').items.length]")
    ok(p94 == [25, 25], 'en computadora las listas empiezan de 25 en 25: %s' % p94)
    # Los encabezados que ordenan se ven igual y responden en 44 px
    pg94.evaluate("SRP.app.mostrarVista('usuarios')"); pg94.wait_for_timeout(900)
    t94 = pg94.evaluate("""() => { const th = document.querySelector('#vista-usuarios .th-orden'), r = th.getBoundingClientRect();
      const en = y => { const e = document.elementFromPoint(r.left + 10, y); return !!e && e.closest('.th-orden') === th; };
      return [Math.round(r.height), en(r.top - 5), en(r.bottom + 5)]; }""")
    ok(t94[0] < 44 and t94[1] and t94[2], 'el encabezado que ordena mide %s px a la vista y responde en 44 px: %s' % (t94[0], t94))
    # La × del aviso flotante, igual
    pg94.evaluate("SRP.util.anunciar('Aviso de prueba.', 'aviso')"); pg94.wait_for_timeout(300)
    x94 = pg94.evaluate("""() => { const x = document.querySelector('#aviso .aviso-cerrar'), r = x.getBoundingClientRect();
      const en = (px, py) => { const e = document.elementFromPoint(px, py); return !!e && e.closest('.aviso-cerrar') === x; };
      return [Math.round(r.width), en(r.left + r.width / 2, r.top - 1), en(r.left + r.width / 2, r.bottom + 1)]; }""")
    ok(x94[0] < 44 and x94[1] and x94[2], 'la × del aviso mide %s px a la vista y responde en 44 px: %s' % (x94[0], x94))
    # La ficha de la jornada: cuándo y quién en un renglón; dónde, prioridad, estado y solicitud en otro
    pg94.evaluate("""async () => { const u = 'u-cabo-1', hoy = SRP.util.fechaHoy(), t = SRP.derivacion.derivar(19.4326, -99.1332);
      await SRP.almacen.guardarConBitacora('jornadas', { id: 'jr-b203', nombre: 'Ficha B203', fecha: hoy, cabo_id: u, estatus: 'abierta', programa_id: 'p-refor', organizacion_id: 'o-sedema',
        arboles_previstos: 1, puntos_revisados: [], fecha_inicio: new Date().toISOString(), lat: 19.4326, lng: -99.1332, alcaldia: t.alcaldia, colonia: t.colonia }, null);
      await SRP.almacen.guardarConBitacora('plantaciones', { id: 'pl-b203', jornada_id: 'jr-b203', cabo_id: u, especie_id: 'ESP-0002', especie_otra: '', programa_id: 'p-refor', lat: 19.4326, lng: -99.1332,
        punto_origen: 'gps', gps_precision_m: 5, fecha_plantacion: hoy, fecha_registro: new Date().toISOString(), estatus: 'activo', alcaldia: t.alcaldia, colonia: t.colonia, uga: t.uga, capa_version: t.capa_version,
        folio: null, sustituye_id: null, comentarios: '' }, null);
      SRP.app.mostrarVista('jornadas'); }""")
    pg94.wait_for_timeout(1200)
    pg94.evaluate("SRP.jornadas.abrir('jr-b203')"); pg94.wait_for_timeout(1500)
    f94 = pg94.evaluate("[[...document.querySelectorAll('#jornada-sub .ficha-renglon')].map(x => x.textContent), SRP.ref.nombreUsuario('u-cabo-1')]")
    ok(len(f94[0]) == 2 and f94[1] in f94[0][0] and 'abierta' not in f94[0][0] and f94[0][1].endswith('abierta'),
       'la ficha de la jornada dice cuándo y quién en un renglón, y dónde y su estado en otro: %s' % f94[0])
    # El crédito del mapa, plegado en un renglón también en computadora; al tocarlo se despliega. El de Google sin
    # cuenta cabe completo en un renglón: entonces no esconde nada. Con el de Esri, largo, se despliega.
    esperar(pg94, "!!document.querySelector('#jornada-mapa .leaflet-control-attribution')", 6000)
    credito94 = """() => { const a = document.querySelector('#jornada-mapa .leaflet-control-attribution'), m = document.getElementById('jornada-mapa');
      const h1 = a.getBoundingClientRect().height, cabe = a.scrollWidth <= a.clientWidth; a.click(); const h2 = a.getBoundingClientRect().height; a.click();
      return [Math.round(h1), Math.round(h2), a.getBoundingClientRect().width < m.getBoundingClientRect().width, cabe]; }"""
    k94 = pg94.evaluate(credito94)
    ok(k94[0] < 22 and (k94[1] > k94[0] or k94[3]) and k94[2], 'en computadora el crédito del mapa ocupa un renglón y, si no cabe, se despliega al tocarlo: %s' % k94)
    pg94.evaluate("() => { window._sinCuenta94 = SRP.CONFIG.MAPA.GOOGLE.SIN_CUENTA; SRP.CONFIG.MAPA.GOOGLE.SIN_CUENTA = null; SRP.mapa.cambiarBase(SRP.mapa.baseElegida()); }"); pg94.wait_for_timeout(400)
    e94 = pg94.evaluate(credito94)
    pg94.evaluate("() => { SRP.CONFIG.MAPA.GOOGLE.SIN_CUENTA = window._sinCuenta94; SRP.mapa.cambiarBase(SRP.mapa.baseElegida()); }"); pg94.wait_for_timeout(400)
    ok(e94[0] < 22 and not e94[3] and e94[1] > e94[0] and e94[2], 'con el crédito largo de Esri, en computadora ocupa un renglón y al tocarlo se despliega: %s' % e94)
    ok(err94 == [], 'sin errores de consola: %s' % err94[:2])
    ctx94.close()

    # ---------- ctx95: reportes y archivos: lo largo, lo que la letra no tiene, el CSV de Windows, el Excel y las fotografías ----------
    from pypdf import PdfReader as _Pdf95
    import openpyxl as _xl95, io as _io95
    ctx95 = b.new_context(viewport={'width':1280,'height':900}, timezone_id='America/Mexico_City', accept_downloads=True); pg95 = ctx95.new_page(); err95 = []
    pg95.on('pageerror', lambda e: err95.append(str(e)))
    pg95.goto(BASE); pg95.wait_for_timeout(1000)
    entrar_como(pg95, 'u-cabo-1'); pg95.wait_for_timeout(1000)
    # Una «Solicitud especial» con cada texto a su largo máximo y dos árboles: uno con un enlace en el comentario y
    # otro con emojis, otros alfabetos y acentos escritos aparte
    FRASE95 = 'Se plantó junto a la banqueta, frente a la escuela; el suelo estaba compactado y se agregó composta. '
    largo95 = lambda n: (FRASE95 * (n // len(FRASE95) + 1))[:n].strip()
    ENLACE95 = 'Ubicación exacta: https://www.google.com/maps/place/19%C2%B021%2725.2%22N+99%C2%B003%2736.0%22W/@19.3570000,-99.0600000,17z'
    RAROS95 = 'Árbol 🌳🌲 👩🏽\u200D🌾 · Jose\u0301 Pen\u0303a · \u202Eolarbá\u202C עץ شجرة'
    pg95.evaluate("""async ([nombre, ubicacion, comentarios, solicitante, descripcion, observaciones, enlace, raros]) => {
      const u = SRP.sesion.usuario, hoy = SRP.util.fechaHoy(), ahora = SRP.util.ahoraISO(), t = SRP.derivacion.derivar(19.357, -99.06), jid = 'jr-b239';
      await SRP.almacen.guardarConBitacora('jornadas', Object.assign(Object.fromEntries(SRP.reportes.CAMPOS.map(x => [x, ''])), { id: jid, nombre, fecha: hoy, cabo_id: u.id, encargado_id: u.id,
        estatus: 'cerrada', programa_id: 'p-solicitud', solicitante_id: null, solicitante_otro: solicitante, solicitud_descripcion: descripcion, ubicacion, comentarios, observaciones, hora: '18:00',
        organizacion_id: 'o-sedema', arboles_previstos: 2, puntos_revisados: [], fecha_inicio: ahora, fecha_cierre: ahora, lat: 19.357, lng: -99.06, alcaldia: t.alcaldia, colonia: t.colonia }), null);
      for (const [k, c] of [[1, enlace], [2, raros]]) {
        const id = 'pl-b239-' + k;
        await SRP.almacen.guardarConBitacora('plantaciones', { id, jornada_id: jid, cabo_id: u.id, especie_id: 'ESP-0070', especie_otra: '', programa_id: 'p-solicitud', lat: 19.357 + k * 0.00005, lng: -99.06,
          punto_origen: 'gps', gps_precision_m: 5, fecha_plantacion: hoy, fecha_registro: ahora, estatus: 'activo', alcaldia: t.alcaldia, colonia: t.colonia, uga: t.uga, capa_version: t.capa_version,
          folio: null, sustituye_id: null, comentarios: c, foto_id: null, foto_base64: null }, null); } }""",
        ['Solicitud larga ' + largo95(100), largo95(200), largo95(500), largo95(120), largo95(500), largo95(2000), ENLACE95, RAROS95])
    reporte_de(pg95, 'Solicitud larga'); pg95.click('#btn-cierre-generar'); pg95.wait_for_timeout(800)
    with pg95.expect_download(timeout=120000) as d95: pg95.click('#btn-previa-generar')
    d95.value.save_as(sal('reporte_largo.pdf')); pg95.wait_for_timeout(800)
    aviso95 = pg95.evaluate("() => document.getElementById('aviso').textContent")
    pdf95 = _Pdf95(sal('reporte_largo.pdf'))
    # Dónde cae cada texto: nada debajo del filete del pie (16 mm del borde) salvo el pie, y la columna «Precisión» en su lugar
    fuera95, x95 = [], {}
    for n95, p95 in enumerate(pdf95.pages, 1):
        def v95(texto, cm, tm, fd, fs):
            t = texto.strip(); yy = tm[5] * cm[3] + cm[5]
            if t and yy < 16 * 72 / 25.4 and not (t.startswith('SEDEMA, Sistema de Registro') or t.startswith('Página')): fuera95.append((n95, round(yy), t[:40]))
            if t == 'Precisión' and 'x' not in x95: x95['x'] = (tm[4] * cm[0] + cm[4]) * 25.4 / 72
        p95.extract_text(visitor_text=v95)
    texto95 = ' '.join(' '.join((p.extract_text() or '').split()) for p in pdf95.pages)
    ok(not fuera95 and 'Observaciones del cierre' in texto95, 'con una solicitud de textos largos ningún dato se sale por el pie: el recuadro sigue en la página siguiente: %s' % fuera95[:3])
    ok(x95.get('x', 0) >= 18 + 11 + 45, 'un enlace largo en un comentario no aplasta la columna «Especie»: «Precisión» empieza a los %.0f mm' % x95.get('x', 0))
    ok('José Peña' in texto95 and '🌳' not in texto95 and 'Árbol ?' in texto95 and aviso95.endswith('Algunos caracteres que la letra del PDF no tiene (emojis u otros alfabetos) salen como «?».'),
       'el acento escrito aparte se junta con su letra, lo que la letra no tiene sale como «?» y el aviso lo dice: %s' % aviso95[-120:])
    raiz95 = pdf95.trailer['/Root']; meta95 = pdf95.metadata or {}
    ok(str(meta95.get('/Title', '')).startswith('Reporte de la jornada de plantación · ') and str(raiz95.get('/Lang')) == 'es-MX'
       and bool(raiz95['/ViewerPreferences'].get('/DisplayDocTitle')) and str(meta95.get('/Author')) == 'Secretaría del Medio Ambiente de la Ciudad de México',
       'el PDF trae título, idioma y quién lo emite: %s' % dict(meta95))
    # El CSV que guarda Excel en español va en la codificación de Windows: se lee igual
    bytes95 = list('Latitud;Longitud;Nombre científico;Fecha de plantación\r\n19,357;-99,06;Taxodium mucronatum;2025-01-10\r\n'.encode('cp1252'))
    csv95 = pg95.evaluate("async b => (await SRP.excel.leer(new File([new Uint8Array(b)], 'excel_es.csv'))).filas", bytes95)
    ok(csv95[0] == ['Latitud', 'Longitud', 'Nombre científico', 'Fecha de plantación'] and csv95[1][2] == 'Taxodium mucronatum',
       'el CSV de Excel en español (codificación de Windows) se lee con sus acentos: %s' % csv95[0])
    # El Excel que genera el sistema se abre aunque un texto traiga U+FFFE o U+FFFF
    xl95 = pg95.evaluate("""async () => { const blob = SRP.excel.armar([{ nombre: 'Prueba', columnas: [{ titulo: 'Especie' }], filas: [['Especie \\uFFFE rara \\uFFFF']] }]);
      return [...new Uint8Array(await blob.arrayBuffer())]; }""")
    try: celda95 = _xl95.load_workbook(_io95.BytesIO(bytes(xl95))).active['A2'].value
    except Exception as e: celda95 = 'no se abre: %s' % e
    ok(celda95 == 'Especie  rara ', 'el Excel con U+FFFE o U+FFFF se abre, sin esos caracteres: %r' % celda95)
    # Fotografías: lo transparente de un PNG queda blanco; una HEIC que el navegador no abre dice qué hacer
    png95 = pg95.evaluate("""async () => { const c = document.createElement('canvas'); c.width = 40; c.height = 30;
      const g = c.getContext('2d'); g.fillStyle = '#2a7'; g.fillRect(10, 10, 20, 10);
      const blob = await new Promise(r => c.toBlob(r, 'image/png'));
      const f = await SRP.foto.comprimir(new File([blob], 'transparente.png', { type: 'image/png' }));
      const img = new Image(); img.src = f.datos; await img.decode();
      const d = document.createElement('canvas'); d.width = img.width; d.height = img.height; const h = d.getContext('2d'); h.drawImage(img, 0, 0);
      return [...h.getImageData(1, 1, 1, 1).data].slice(0, 3); }""")
    ok(min(png95) >= 245, 'un PNG transparente queda sobre blanco, no sobre negro: %s' % png95)
    pg95.evaluate("SRP.app.mostrarVista('registrar')"); pg95.wait_for_timeout(500)
    if pg95.is_visible('#panel-iniciar-jornada'): iniciar_jornada(pg95, 'Jornada de la HEIC')
    pg95.evaluate("document.getElementById('aviso').hidden = true")
    pg95.set_input_files('#foto-archivo', files=[{'name': 'IMG_0001.HEIC', 'mimeType': '', 'buffer': b'\x00\x00\x00\x18ftypheic\x00\x00\x00\x00mif1heic' + b'\x00' * 200}])
    esperar(pg95, "() => !document.getElementById('aviso').hidden", 6000)
    heic95 = pg95.evaluate("() => document.getElementById('aviso').textContent")
    ok('La fotografía está en formato HEIC, el de los iPhone, y este navegador no la puede abrir: guárdela como JPG o súbala desde el teléfono.' in heic95 and 'Intente con otra' not in heic95,
       'una fotografía HEIC que el navegador no abre dice qué hacer con ella: %s' % heic95)
    ok(err95 == [], 'sin errores de consola: %s' % err95[:2])
    ctx95.close()

    # ---------- ctx96: un mapa fijo que se quita antes de ajustar su tamaño no da error ----------
    ctx96 = b.new_context(viewport={'width':390,'height':844}, timezone_id='America/Mexico_City'); pg96 = ctx96.new_page(); err96 = []
    pg96.on('pageerror', lambda e: err96.append(str(e)))
    pg96.goto(BASE); pg96.wait_for_timeout(500)
    # La ficha de un árbol que se cierra en seguida: su mapa se quita y su contenedor se oculta antes del ajuste
    pg96.evaluate("""() => { const d = document.createElement('div'); d.id = 'mapa-b240'; d.style.height = '200px'; document.body.appendChild(d);
      const m = SRP.mapa.estatico('mapa-b240', 19.4326, -99.1332); m.remove(); d.style.display = 'none'; }""")
    pg96.wait_for_timeout(300)
    ok(err96 == [], 'el mapa fijo que se quita antes de ajustar su tamaño no da error: %s' % err96[:2])
    ctx96.close()
    # ---------- ctx97: dos atajos seguidos en Jornadas: la lista que termina tarde no pinta encima de la última ----------
    ctx97 = b.new_context(viewport={'width':1280,'height':900}, timezone_id='America/Mexico_City'); pg97 = ctx97.new_page()
    pg97.goto(BASE); pg97.wait_for_selector('html[data-listo]')
    pg97.select_option('#sel-usuario-prueba','u-admin-1'); pg97.click('#btn-entrar-prueba'); pg97.wait_for_function("() => SRP.sesion && SRP.sesion.usuario")
    # Tres jornadas de hace cinco días, con un árbol cada una
    pg97.evaluate("""async () => { const u = SRP.sesion.usuario, dia = new Date(Date.now() - 5 * 86400000), ahora = SRP.util.ahoraISO();
      const f = dia.getFullYear() + '-' + String(dia.getMonth() + 1).padStart(2, '0') + '-' + String(dia.getDate()).padStart(2, '0');
      for (let s = 0; s < 3; s++) {
        const jid = SRP.util.generarId(), id = SRP.util.generarId();
        await SRP.almacen.guardarConBitacora('jornadas', Object.assign({ id: jid, nombre: 'Jornada ' + (s + 1), fecha: f, comentarios: '', cabo_id: u.id, estatus: 'cerrada',
          fecha_inicio: new Date(dia.getTime() + (9 + s * 3) * 3600000).toISOString(), fecha_cierre: ahora, encargado_id: u.id, editado_por_id: u.id,
          fecha_ultima_edicion: ahora, arboles_previstos: null, puntos_revisados: [] }, Object.fromEntries(SRP.reportes.CAMPOS.map(x => [x, '']))), null);
        await SRP.almacen.guardarConBitacora('plantaciones', { id, jornada_id: jid, estatus: 'activo', cabo_id: u.id, lat: 19.36 + s / 100, lng: -99.17, punto_origen: 'gps',
          gps_precision_m: 6, alcaldia: 'Benito Juárez', alcaldia_cve: '09014', colonia: null, colonia_cve: null, uga: 'BJU-011',
          capa_version: SRP.derivacion.derivar(19.4326, -99.1332).capa_version, especie_id: 'ESP-0070', especie_otra: '', programa_id: 'p-refor', fecha_plantacion: f,
          comentarios: '', foto_id: null, foto_base64: null, fecha_registro: new Date(dia.getTime() + (9 + s * 3) * 3600000).toISOString(), fecha_ultima_edicion: null,
          editado_por_id: null, folio: null }, SRP.bitacora.entrada('CREADO', 'plantacion', id));
      } }""")
    pg97.evaluate("SRP.app.mostrarVista('jornadas')")
    esperar(pg97, "document.querySelectorAll('#lista-jornadas .jornada').length >= 3", 15000)
    # «Todas» se frena (cada jornada que pinta espera 100 ms) y «Hoy», tocado en seguida, termina antes
    r97 = pg97.evaluate("""async () => {
      const J = SRP.jornadas, original = J.jornadaGuardada.bind(J);
      let freno = true;
      J.jornadaGuardada = async (j) => { if (freno) await new Promise(r => setTimeout(r, 100)); return original(j); };
      J.aplicarAtajo('todas');
      await new Promise(r => setTimeout(r, 60));
      freno = false;
      J.aplicarAtajo('hoy');
      await new Promise(r => setTimeout(r, 3000));
      J.jornadaGuardada = original;
      return { marcado: document.querySelector('#jornada-atajos .chip[aria-pressed=true]').dataset.atajo,
               tarjetas: document.querySelectorAll('#lista-jornadas .jornada').length,
               pagina: SRP.util.paginar(J.lista, J.pagina, 'jornadas-paginas').items.length, todas: J._todas.length };
    }""")
    ok(r97['marcado'] == 'hoy' and r97['tarjetas'] == r97['pagina'] and r97['todas'] >= 3,
       'dos atajos seguidos en Jornadas: la lista que termina tarde no pinta encima, se ve la del atajo marcado: %s' % r97)
    ctx97.close()

    # ---------- ctx98: propuestas de pantalla de la auditoría: Usuarios por páginas, doble toque, borradores y avisos ----------
    ctx98 = b.new_context(viewport={'width':390,'height':844}, timezone_id='America/Mexico_City'); pg98 = ctx98.new_page(); err98 = []
    pg98.on('pageerror', lambda e: err98.append(str(e))); pg98.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err98.append(m.text))
    pg98.goto(BASE); pg98.wait_for_selector('html[data-listo]')
    # «Entrar» no se queda apagado si falla guardar lo que baja: el recuadro dice qué pasó, sin marcar campos
    e98 = pg98.evaluate("""async () => {
      SRP.sesion.autenticar = async () => { throw new DOMException('sin espacio', 'QuotaExceededError'); };
      document.getElementById('acceso-correo').value = 'cabo@ejemplo.local'; document.getElementById('acceso-clave').value = 'una contraseña';
      document.getElementById('form-acceso').requestSubmit(); await new Promise(r => setTimeout(r, 400));
      const caja = document.getElementById('acceso-errores'), bt = document.getElementById('form-acceso').querySelector('button[type="submit"]');
      return [caja.hidden, caja.textContent, bt.disabled, document.getElementById('acceso-correo').getAttribute('aria-invalid')]; }""")
    ok(e98[0] is False and e98[1].startswith('No se pudo entrar') and 'no tiene espacio libre' in e98[1] and e98[2] is False and e98[3] != 'true',
       'si guardar los catálogos falla por espacio al entrar, el botón vuelve y el recuadro lo dice, sin marcar el correo: %s' % e98[1][:80])
    pg98.reload(); pg98.wait_for_selector('html[data-listo]')
    pg98.select_option('#sel-usuario-prueba','u-admin-1'); pg98.click('#btn-entrar-prueba'); pg98.wait_for_function("() => SRP.sesion && SRP.sesion.usuario")
    # Usuarios por páginas, con el orden de la tabla para toda la lista; otro filtro vuelve a la página 1
    u98 = pg98.evaluate("""async () => {
      const base = SRP.ref.usuarios.find(u => u.perfil === 'CABO'), espera = () => new Promise(r => setTimeout(r, 300));
      for (let i = 0; i < 40; i++) { const u = Object.assign({}, base, { id: 'u-pag-' + i, nombre_completo: 'Zz Cuenta ' + String(i).padStart(2, '0') + ' Ejemplo', correo: 'pag' + i + '@ejemplo.local' });
        SRP.ref.usuarios.push(u); SRP.ref.usuarioPorId[u.id] = u; }
      SRP.app.mostrarVista('usuarios'); await espera();
      const nombres = () => [...document.querySelectorAll('#tabla-usuarios tbody tr .c-titulo')].map(x => x.firstChild.textContent.trim());
      const nav = document.getElementById('usr-paginas');
      const p1 = [nombres().length, nav.hidden, nav.querySelector('.paginador-texto').textContent];
      nav.querySelector('button[data-pagina="2"]').click(); await espera();
      const p2 = SRP.usuarios.pagina;
      const th = () => document.querySelector('#tabla-usuarios thead .th-orden[data-col="0"]');
      th().click(); await espera(); th().click(); await espera();
      nav.querySelector('button[data-pagina="1"]').click(); await espera();
      const desc = nombres()[0];
      const q = document.getElementById('usr-buscar'); q.value = 'zz cuenta'; q.dispatchEvent(new Event('input', { bubbles: true })); await espera();
      // En teléfono el encabezado no se ve: sus botones de orden salen del orden del teclado y siguen para el lector de pantalla
      const b = document.querySelector('#tabla-usuarios thead .th-orden');
      return { p1, p2, desc, pagina: SRP.usuarios.pagina, filas: nombres().length,
               tab: b.tabIndex, visible: getComputedStyle(document.querySelector('#tabla-usuarios thead')).visibility }; }""")
    ok(u98['p1'][0] == 10 and u98['p1'][1] is False and u98['p1'][2].startswith('Mostrando 1–10 de ') and u98['p2'] == 2,
       'Usuarios va por páginas de 10 en el teléfono, con el paginador de Registros: %s' % u98['p1'][2])
    ok(u98['desc'] == 'Zz Cuenta 39 Ejemplo' and u98['pagina'] == 1 and u98['filas'] == 10,
       'el orden de la tabla vale para toda la lista, no sólo para la página; otra búsqueda vuelve a la página 1: %s' % u98['desc'])
    ok(u98['tab'] == -1 and u98['visible'] == 'visible', 'en teléfono los botones de orden del encabezado, que no se ven, salen del orden del teclado y siguen para el lector de pantalla')
    # El punto «por revisar» y su leyenda llevan borde oscuro; la lista de jornadas, nombre fijo; los nombres de cabos, 24 px
    v98 = pg98.evaluate("""() => {
      const caja = document.createElement('div');
      caja.innerHTML = '<div class="pin-num"><span data-tono="rev">1</span></div><p class="leyenda-jornada"><i data-tono="rev"></i></p>' +
        '<table class="sup-tabla sup-tabla-cabos"><tbody><tr><td><button type="button" class="enlace-fila">Cabo de prueba</button></td></tr></tbody></table>';
      document.body.appendChild(caja);
      const texto = getComputedStyle(document.body).color;
      const r = [getComputedStyle(caja.querySelector('.pin-num span')).borderTopColor, getComputedStyle(caja.querySelector('.leyenda-jornada i')).borderTopColor, texto,
        caja.querySelector('.enlace-fila').getBoundingClientRect().height];
      caja.remove();
      const s = document.getElementById('lista-jornadas').closest('section');
      return r.concat([s.getAttribute('aria-label'), s.hasAttribute('aria-labelledby')]); }""")
    ok(v98[0] == v98[2] and v98[1] == v98[2] and v98[0] != 'rgb(255, 255, 255)', 'el punto «por revisar» y su leyenda llevan borde oscuro, como los demás: %s' % v98[:2])
    ok(v98[3] >= 24, 'los nombres de cabos de Supervisión miden al menos 24 px de alto: %s' % v98[3])
    ok(v98[4] == 'Lista de jornadas' and not v98[5], 'la lista de Jornadas tiene nombre fijo, no el de un texto que puede estar vacío')
    # Los datos de demostración: «de enero de 2024 a hoy», en la tarjeta y en la pregunta
    d98 = pg98.evaluate("""async () => { await SRP.demo.pintar(); const tarjeta = document.getElementById('demo-estado').textContent;
      const ya = SRP.app.confirmar; let pregunta = ''; SRP.app.confirmar = async (o) => { pregunta = o.pregunta; return false; };
      await SRP.demo.alCargar(); SRP.app.confirmar = ya; return [tarjeta, pregunta]; }""")
    ok('de enero de 2024 a hoy' in d98[0] and 'de enero de 2024 a hoy' in d98[1] and 'tres años' not in (d98[0] + d98[1]).lower(),
       'los datos de demostración dicen «de enero de 2024 a hoy», no «casi tres años»: %s' % d98[1])
    # Carga masiva con una sola jornada: «Se formará 1 jornada cerrada… marcada»
    carpeta98 = tempfile.mkdtemp(prefix='srp-carga98-'); arch98 = os.path.join(carpeta98, 'dos-arboles.csv')
    with open(arch98, 'w', encoding='utf-8', newline='') as f98:
        f98.write('Latitud,Longitud,Nombre científico,Fecha de plantación,Programa,Tipo de institución,Institución\n')
        for i98 in range(2): f98.write('%.6f,-99.070000,Taxodium mucronatum,2024-11-15,Reforestación Urbana,Alcaldía,Iztapalapa\n' % (19.3500 + i98 * 0.0001))
    pg98.evaluate("SRP.app.mostrarVista('carga')"); pg98.wait_for_selector('#carga-archivo', state='attached')
    pg98.set_input_files('#carga-archivo', arch98)
    esperar(pg98, "!document.getElementById('btn-carga-cargar').hidden", 15000)
    c98 = pg98.evaluate("""async () => { const revision = document.getElementById('carga-revision').textContent;
      const ya = SRP.app.confirmar; let puntos = []; SRP.app.confirmar = async (o) => { puntos = o.puntos; return false; };
      await SRP.carga.cargar(); SRP.app.confirmar = ya; return [revision, puntos.join(' | ')]; }""")
    ok('Se formará 1 jornada cerrada' in c98[0] and 'Se formará 1 jornada cerrada a su nombre, marcada como carga histórica.' in c98[1] and 'Se formarán 1' not in c98[0] + c98[1],
       'la carga masiva con una sola jornada dice «Se formará 1 jornada cerrada… marcada»')
    # Una jornada abierta y dos cerradas, con un árbol cada una, para el doble toque y el borrador del cierre
    pg98.evaluate("""async () => { const u = SRP.ref.usuarioPorId['u-cabo-1'], hoy = SRP.util.fechaHoy(), ahora = SRP.util.ahoraISO();
      for (const [jid, estatus] of [['j98-abierta', 'abierta'], ['j98-otra', 'abierta'], ['j98-cerrada', 'cerrada']]) {
        await SRP.almacen.guardarConBitacora('jornadas', Object.assign({ id: jid, nombre: 'Jornada ' + jid, fecha: hoy, comentarios: '', cabo_id: u.id, estatus,
          fecha_inicio: ahora, fecha_cierre: estatus === 'cerrada' ? ahora : null, encargado_id: u.id, editado_por_id: u.id, fecha_ultima_edicion: ahora,
          arboles_previstos: null, puntos_revisados: [], organizacion_id: u.organizacion_id, programa_id: 'p-refor', lat: 19.36, lng: -99.17 },
          Object.fromEntries(SRP.reportes.CAMPOS.map(x => [x, '']))), null);
        const id = 'a98-' + jid;
        await SRP.almacen.guardarConBitacora('plantaciones', { id, jornada_id: jid, estatus: 'activo', cabo_id: u.id, lat: 19.36, lng: -99.17, punto_origen: 'gps',
          gps_precision_m: 6, alcaldia: 'Benito Juárez', alcaldia_cve: '09014', colonia: null, colonia_cve: null, uga: 'BJU-011',
          capa_version: SRP.derivacion.derivar(19.4326, -99.1332).capa_version, especie_id: 'ESP-0070', especie_otra: '', programa_id: 'p-refor', fecha_plantacion: hoy,
          comentarios: '', foto_id: null, foto_base64: null, fecha_registro: ahora, fecha_ultima_edicion: null, editado_por_id: null, folio: null, organizacion_id: u.organizacion_id },
          SRP.bitacora.entrada('CREADO', 'plantacion', id));
      } }""")
    # «Cerrar jornada» dos veces seguidas cierra una sola vez: la misma bitácora que un solo toque
    k98 = pg98.evaluate("""async () => {
      const J = SRP.jornadas, ya = SRP.app.confirmar, ya2 = SRP.app.elegir; SRP.app.confirmar = async () => true; SRP.app.elegir = async () => 'si';
      const cuenta = async (id) => (await SRP.almacen.todos('bitacora')).filter(x => x.entidad_id === id).length;
      SRP.app.mostrarVista('jornadas');
      await J.abrir('j98-otra'); let antes = await cuenta('j98-otra'); await J.cambiarEstado(); const uno = (await cuenta('j98-otra')) - antes;
      await J.abrir('j98-abierta'); antes = await cuenta('j98-abierta'); await Promise.all([J.cambiarEstado(), J.cambiarEstado()]); const dos = (await cuenta('j98-abierta')) - antes;
      SRP.app.confirmar = ya; SRP.app.elegir = ya2;
      return [uno, dos, (await SRP.almacen.uno('jornadas', 'j98-abierta')).estatus, document.getElementById('btn-jornada-estado').textContent.trim()]; }""")
    ok(k98[0] >= 1 and k98[1] == k98[0] and k98[2] == 'cerrada' and 'Cerrando' not in k98[3],
       '«Cerrar jornada» con doble toque cierra una sola vez: la misma bitácora que un toque (%s y %s), y el botón vuelve a su texto: %s' % (k98[0], k98[1], k98[3]))
    # Los datos de cierre vuelven si se sale con «Atrás» o se recarga; al guardarlos, el borrador se va
    abrir98 = """async (id) => { const j = await SRP.almacen.uno('jornadas', id);
      const regs = (await SRP.almacen.todos('plantaciones')).filter(p => p.jornada_id === id && p.estatus === 'activo');
      await SRP.reportes.abrir(regs, j.fecha, j.cabo_id, { id, dato: j }); }"""
    pg98.evaluate(abrir98, 'j98-cerrada'); pg98.wait_for_selector('#dlg-cierre[open]')
    pg98.fill('#cie-observaciones', 'Suelo compactado en la jardinera norte'); pg98.fill('#cie-personal', 'Juan Pérez')
    pg98.keyboard.press('Escape'); pg98.wait_for_timeout(300)
    pg98.reload(); pg98.wait_for_selector('html[data-listo]'); pg98.wait_for_function("() => SRP.sesion && SRP.sesion.usuario")
    pg98.evaluate(abrir98, 'j98-cerrada'); pg98.wait_for_selector('#dlg-cierre[open]')
    b98 = pg98.evaluate("() => [document.getElementById('cie-observaciones').value, document.getElementById('cie-personal').value, document.getElementById('cie-recuperado').hidden]")
    ok(b98 == ['Suelo compactado en la jardinera norte', 'Juan Pérez', False],
       'los datos de cierre escritos vuelven después de salir con «Atrás» y recargar, con el aviso de que se recuperaron: %s' % b98)
    # «Ver vista previa» dos veces seguidas guarda el cierre una sola vez
    con_hora(pg98)
    p98 = pg98.evaluate("""async () => { const cuenta = async () => (await SRP.almacen.todos('bitacora')).filter(x => x.entidad_id === 'j98-cerrada' && /Datos de cierre/.test(x.detalle || '')).length;
      const antes = await cuenta(); await Promise.all([SRP.reportes.aceptar(), SRP.reportes.aceptar()]);
      return [(await cuenta()) - antes, document.getElementById('dlg-previa').open, localStorage.getItem('srp_borrador_cierre'),
        document.getElementById('btn-cierre-generar').textContent.trim()]; }""")
    ok(p98[0] == 1 and p98[1] is True and p98[2] is None and p98[3] == 'Ver vista previa',
       '«Ver vista previa» con doble toque guarda el cierre una vez y abre la vista previa; el borrador se quita: %s' % p98)
    pg98.keyboard.press('Escape'); pg98.wait_for_timeout(300)
    pg98.evaluate(abrir98, 'j98-cerrada'); pg98.wait_for_selector('#dlg-cierre[open]')
    ok(pg98.evaluate("document.getElementById('cie-recuperado').hidden"), 'ya guardados, los datos de cierre no dicen que se recuperó algo')
    pg98.keyboard.press('Escape'); pg98.wait_for_timeout(300)
    # «Registrar jornada» a medio llenar vuelve después de recargar, sólo para la misma cuenta
    pg98.evaluate("SRP.sesion.iniciar(SRP.ref.usuarioPorId['u-cabo-alc'])"); pg98.reload(); pg98.wait_for_selector('html[data-listo]')
    pg98.evaluate("SRP.app.mostrarVista('registrar')"); pg98.wait_for_selector('#panel-iniciar-jornada:not([hidden])')
    pg98.fill('#ini-nombre', 'Parque de los Venados'); pg98.fill('#ini-meta', '40'); pg98.wait_for_timeout(200)
    pg98.reload(); pg98.wait_for_selector('html[data-listo]')
    pg98.evaluate("SRP.app.mostrarVista('registrar')"); pg98.wait_for_selector('#panel-iniciar-jornada:not([hidden])'); pg98.wait_for_timeout(300)
    i98 = pg98.evaluate("() => [document.getElementById('ini-nombre').value, document.getElementById('ini-meta').value, document.getElementById('aviso').textContent]")
    ok(i98[0] == 'Parque de los Venados' and i98[1] == '40' and 'Se recuperó lo que había escrito para iniciar la jornada' in i98[2],
       '«Registrar jornada» a medio llenar vuelve después de recargar, con el aviso: %s' % i98[:2])
    pg98.evaluate("SRP.sesion.iniciar(SRP.ref.usuarioPorId['u-cabo-1'])"); pg98.reload(); pg98.wait_for_selector('html[data-listo]')
    pg98.evaluate("SRP.app.mostrarVista('registrar')"); pg98.wait_for_timeout(800)
    ok(pg98.evaluate("() => document.getElementById('panel-iniciar-jornada').hidden || document.getElementById('ini-nombre').value !== 'Parque de los Venados'"),
       'el borrador de «Registrar jornada» no le aparece a otra cuenta')
    ok(not err98, 'sin errores en consola: %s' % err98[:2])
    ctx98.close()

    # ---------- ctx99: cambios pedidos en campo: suelo o macetón, sin folio en el detalle, «Sustituir árbol» en morado, Fotografías del cabo sin «Cabo», hora de finalización obligatoria, revisar antes de cerrar, el cabo en el nombre de los archivos y el modo sol de inicio ----------
    ctx99 = b.new_context(viewport={'width':390,'height':844}, geolocation={'latitude':19.4326,'longitude':-99.1332,'accuracy':5}, permissions=['geolocation'], timezone_id='America/Mexico_City')
    pg99 = ctx99.new_page(); err99 = []
    pg99.on('pageerror', lambda e: err99.append(str(e))); pg99.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err99.append(m.text))
    pg99.goto(BASE); pg99.wait_for_selector('html[data-listo]')
    entrar_como(pg99, 'u-cabo-1'); pg99.wait_for_function("() => SRP.sesion && SRP.sesion.usuario")
    # Suelo o macetón: dos botones, con «Suelo» elegido
    jid99 = iniciar_jornada(pg99, 'Jornada del macetón', HOY)
    s99 = pg99.evaluate("""() => [[...document.querySelectorAll('#sitio-botones .chip')].map(b => b.textContent + ':' + b.getAttribute('aria-pressed')),
      SRP.formulario.registroPrevisto().sitio_plantacion, !!document.querySelector('label[for=campo-sitio] .obligatorio')]""")
    ok(s99 == [['Suelo:true', 'Macetón:false'], 'suelo', True], 'el formulario pregunta el sitio de plantación con «Suelo» y «Macetón», y cada árbol empieza en «Suelo»: %s' % s99)
    pg99.click('#btn-ubicacion'); pg99.wait_for_timeout(700)
    pg99.fill('#campo-especie', 'aile'); pg99.wait_for_timeout(200); pg99.dispatch_event('.combo-opcion[data-id="ESP-0002"]', 'mousedown'); pg99.wait_for_timeout(150)
    pg99.click('#sitio-botones .chip[data-sitio=maceton]')
    pg99.evaluate("async () => { await SRP.formulario.revisar([]); }"); pg99.wait_for_selector('#dlg-resumen[open]')
    f99 = pg99.evaluate("""() => { const f = [...document.querySelectorAll('#revision-lista .revision-fila')].find(x => x.querySelector('dt').textContent === 'Sitio de plantación');
      return f ? [f.querySelector('dd').textContent, !!f.querySelector('button[data-campo=sitio]')] : null; }""")
    ok(f99 == ['Macetón', True], 'la ficha «Revise antes de guardar» dice el sitio y lleva su «Editar»: %s' % f99)
    pg99.click('#btn-resumen-guardar'); pg99.wait_for_timeout(900)
    g99 = pg99.evaluate("""async () => { const r = await SRP.almacen.uno('plantaciones', SRP.formulario.estado.ultimoGuardado);
      return [r.id, r.sitio_plantacion, document.getElementById('campo-sitio').value, document.querySelector('#sitio-botones [aria-pressed=true]').dataset.sitio]; }""")
    id99 = g99[0]
    ok(g99[1:] == ['maceton', 'suelo', 'suelo'], 'el árbol se guarda en macetón y el formulario vuelve a «Suelo» para el siguiente: %s' % g99[1:])
    registrar(pg99, 'aile', 'ESP-0002')
    # La migración 11 deja en suelo lo que se guardó antes de que existiera el campo
    m99 = pg99.evaluate("""() => new Promise((resolver, fallar) => {
      const nombre = 'srp_prueba_migracion_' + Date.now(), a = indexedDB.open(nombre, 10);
      a.onupgradeneeded = () => { const s = a.result.createObjectStore('plantaciones', { keyPath: 'id' }); s.put({ id: 'viejo' }); s.put({ id: 'maceta', sitio_plantacion: 'maceton' }); };
      a.onerror = () => fallar(a.error);
      a.onsuccess = () => { a.result.close(); const b = indexedDB.open(nombre, 11);
        b.onupgradeneeded = () => SRP.almacen.MIGRACIONES[11](b.result, b.transaction);
        b.onerror = () => fallar(b.error);
        b.onsuccess = () => { const t = b.result.transaction('plantaciones').objectStore('plantaciones').getAll();
          t.onsuccess = () => { const r = t.result.map(x => x.id + ':' + x.sitio_plantacion).sort(); b.result.close(); indexedDB.deleteDatabase(nombre); resolver(r); }; }; }; })""")
    ok(m99 == ['maceta:maceton', 'viejo:suelo'], 'la migración 11 deja en «Suelo» los árboles guardados antes y no toca los que ya lo dicen: %s' % m99)
    # La migración 12 lleva el sello del servidor del navegador a la base, junto con la cola, y se lo pone a lo que ya esperaba;
    # sin sello guardado, lo que esperaba se queda sin él
    m12 = pg99.evaluate("""async () => {
      const migrar = (sello) => new Promise((resolver, fallar) => {
        const nombre = 'srp_prueba_migracion12_' + Date.now(), a = indexedDB.open(nombre, 11);
        a.onupgradeneeded = () => { const s = a.result.createObjectStore('envios', { keyPath: 'n', autoIncrement: true }); s.put({ tipo: 'registro.crear', registro_id: 'r1' }); s.put({ tipo: 'foto', registro_id: 'r1', sello: 'el-suyo' }); };
        a.onerror = () => fallar(a.error);
        a.onsuccess = () => { a.result.close();
          try { if (sello) localStorage.setItem(SRP.CONFIG.CLAVE_SELLO_SERVIDOR, sello); else localStorage.removeItem(SRP.CONFIG.CLAVE_SELLO_SERVIDOR); } catch (e) {}
          const b = indexedDB.open(nombre, 12);
          b.onupgradeneeded = () => SRP.almacen.MIGRACIONES[12](b.result, b.transaction);
          b.onerror = () => fallar(b.error);
          b.onsuccess = () => { const tx = b.result.transaction(['envios', 'ajustes']), e = tx.objectStore('envios').getAll(), s = tx.objectStore('ajustes').getAll();
            tx.oncomplete = () => { b.result.close(); indexedDB.deleteDatabase(nombre); localStorage.removeItem(SRP.CONFIG.CLAVE_SELLO_SERVIDOR);
              resolver({ ajustes: s.result.map(x => x.clave + '=' + x.valor), cola: e.result.map(x => x.tipo + ':' + (x.sello || '-')) }); }; }; }; });
      return [await migrar('20261029T200146.431413-297f632b'), await migrar(null)]; }""")
    ok(m12 == [{'ajustes': ['sello_servidor=20261029T200146.431413-297f632b'], 'cola': ['registro.crear:20261029T200146.431413-297f632b', 'foto:el-suyo']},
               {'ajustes': [], 'cola': ['registro.crear:-', 'foto:el-suyo']}] and pg99.evaluate("SRP.CONFIG.DB_VERSION") == 12,
       'la migración 12 lleva el sello del servidor a la base con la cola y se lo pone a lo que esperaba sin él; sin sello guardado no inventa uno: %s' % m12)
    # Detalle del registro: sin folio, con el sitio, y «Sustituir árbol» de contorno morado
    d99 = pg99.evaluate("""async id => { const r = await SRP.almacen.uno('plantaciones', id);
      SRP.app.mostrarVista('registros'); await SRP.registros.verDetalle(r);
      const c = document.getElementById('dlg-detalle-cuerpo'), filas = [...c.querySelectorAll('.revision-fila')].map(f => [f.querySelector('dt').textContent, f.querySelector('dd').textContent]);
      const b = document.getElementById('btn-detalle-sustituir'), e = document.getElementById('btn-detalle-editar');
      // Lo que se ve, sin el espejo de la base de la versión de prueba, que enseña todos los campos
      const visto = c.cloneNode(true); visto.querySelectorAll('.espejo').forEach(x => x.remove());
      return { primero: filas[0][0], etiquetas: filas.map(f => f[0]), sitio: (filas.find(f => f[0] === 'Sitio de plantación') || [])[1],
        folio: !!r.folio && visto.textContent.includes(r.folio), provisional: visto.querySelector('.folio-provisional') !== null,
        sustituir: [b.hidden, getComputedStyle(b).backgroundColor, getComputedStyle(b).color, getComputedStyle(b).borderTopColor], editar: getComputedStyle(e).backgroundColor }; }""", id99)
    ok(d99['primero'] == 'Especie' and 'Folio' not in d99['etiquetas'] and not d99['folio'] and not d99['provisional'] and d99['sitio'] == 'Macetón',
       'el detalle del registro no trae el folio, ni en el historial, y dice el sitio de plantación: %s' % d99['etiquetas'])
    ok(d99['sustituir'] == [False, 'rgb(255, 255, 255)', 'rgb(107, 63, 160)', 'rgb(107, 63, 160)'] and d99['editar'] == 'rgb(255, 255, 255)',
       '«Sustituir árbol» va de contorno morado, el color del sustituto, sin relleno, y «Editar» sigue blanco: %s' % d99['sustituir'])
    pg99.click('#btn-detalle-cerrar'); pg99.wait_for_timeout(200)
    # El sustituto llega con el sitio del árbol que reemplaza; la edición carga el del árbol y lo corrige
    t99 = pg99.evaluate("""async id => { const r = await SRP.almacen.uno('plantaciones', id);
      SRP.formulario.sustituir(r, 'ROBO', '', SRP.util.fechaHoy()); const sust = document.getElementById('campo-sitio').value; SRP.formulario.limpiar();
      SRP.formulario.editar(r); await new Promise(x => setTimeout(x, 300)); const edita = document.getElementById('campo-sitio').value;
      SRP.formulario.elegirSitio('suelo'); await SRP.formulario.guardar();
      const n = await SRP.almacen.uno('plantaciones', id), h = (await SRP.bitacora.historial(n)).find(x => x.accion === 'EDITADO');
      SRP.formulario.editar(n); await new Promise(x => setTimeout(x, 300)); SRP.formulario.elegirSitio('maceton'); await SRP.formulario.guardar();   // vuelve al macetón, para el reporte
      return [sust, edita, n.sitio_plantacion, h ? h.detalle : '']; }""", id99)
    ok(t99 == ['maceton', 'maceton', 'suelo', 'Campos: sitio_plantacion'], 'el sustituto toma el sitio del árbol que reemplaza; «Editar» carga el del árbol, lo corrige y el historial lo dice: %s' % t99)
    # Fotografías: el cabo no ve el renglón «Cabo»; nadie ve el folio
    FOTO99 = """async id => { const r = await SRP.almacen.uno('plantaciones', id); const c = document.createElement('canvas'); c.width = c.height = 8;
      const f = Object.assign({}, r, { foto_base64: c.toDataURL('image/jpeg'), foto_id: r.foto_id || SRP.util.generarId() });
      await SRP.galeria.abrir(f); const filas = [...document.querySelectorAll('#dlg-foto-datos dt')].map(x => x.textContent);
      document.getElementById('dlg-foto').close();
      const ya = SRP.reportes.entregarArchivo; let zip = ''; SRP.reportes.entregarArchivo = async (b, n) => { zip = n; return 'cancelado'; };
      SRP.galeria.fotos = [f]; await SRP.galeria.descargarTodas(); SRP.reportes.entregarArchivo = ya;
      return [filas, zip]; }"""
    pg99.evaluate("SRP.app.mostrarVista('galeria')"); pg99.wait_for_timeout(600)
    fc99 = pg99.evaluate(FOTO99, id99)
    ok('Registró' not in fc99[0] and 'Folio' not in fc99[0] and fc99[0][:2] == ['Jornada', 'Fecha de plantación'],
       'la ventana de una fotografía, con la sesión del cabo, no dice quién registró ni el folio: %s' % fc99[0])
    ok(fc99[1] == 'Fotografias_SRP_Fulana_de_Tal_Ejemplo.zip', 'el ZIP de las fotografías del cabo lleva su nombre: %s' % fc99[1])
    # El cabo en el nombre del informe y del CSV
    INFORME99 = """cabo => { const m = { periodo: { tipo: 'semana', desde: '2026-10-19', hasta: '2026-10-25' }, filtros: { alcaldia: '', programa: '', cabo, organizacion: '' } };
      return [SRP.informes.nombreArchivo(m, 'Informe', 'pdf'), SRP.informes.nombreArchivo(m, 'Arboles', 'csv')]; }"""
    n99 = pg99.evaluate(INFORME99, '')
    ok(n99 == ['Informe_semanal_2026-10-19_al_2026-10-25_Fulana_de_Tal_Ejemplo.pdf', 'Arboles_semanal_2026-10-19_al_2026-10-25_Fulana_de_Tal_Ejemplo.csv'],
       'el informe y el CSV que descarga el cabo llevan su nombre: %s' % n99)
    ok(pg99.evaluate("SRP.informes.COLUMNAS.some(c => c[0] === 'sitio' && c[1] === 'Sitio de plantación')"), 'el CSV de Supervisión trae la columna «Sitio de plantación»')
    # Cerrar con puntos por revisar: los dos árboles del mismo punto son un posible duplicado
    pg99.evaluate("SRP.app.mostrarVista('registrar')"); pg99.wait_for_timeout(500)
    pg99.click('#btn-jornada-cerrar'); pg99.wait_for_selector('#dlg-confirmar[open]')
    c99 = pg99.evaluate("""() => [document.getElementById('btn-confirmar-otro').hidden, document.getElementById('btn-confirmar-otro').textContent,
      document.getElementById('btn-confirmar-si').className, document.getElementById('dlg-confirmar-nota').textContent]""")
    ok(c99[0] is False and c99[1] == 'Revisar los 2 puntos' and 'btn-secundario' in c99[2] and 'uno por uno' in c99[3],
       'al cerrar con puntos por revisar se ofrece primero «Revisar los 2 puntos» y «Cerrar jornada» va de contorno: %s' % c99[:3])
    pg99.click('#btn-confirmar-otro'); esperar(pg99, "!document.getElementById('jornada-detalle').hidden", 6000); pg99.wait_for_timeout(800)
    v99 = pg99.evaluate("""id => [SRP.app.vista, SRP.jornadas.actual === id, SRP.jornadas.revisionCierre === id, document.activeElement && document.activeElement.dataset.accion,
      SRP.jornadas.guardada.estatus]""", jid99)
    ok(v99 == ['jornadas', True, True, 'bien', 'abierta'], 'lleva a la ficha de la jornada, sin cerrarla, con el foco en «Está bien» del primer punto: %s' % v99)
    pg99.evaluate("document.activeElement.click()"); pg99.wait_for_timeout(900)
    w99 = pg99.evaluate("""() => [document.getElementById('dlg-confirmar').open, document.activeElement && document.activeElement.dataset.accion,
      document.querySelectorAll('#jornada-lista button[data-accion=bien]').length]""")
    ok(w99 == [False, 'bien', 1], 'cada punto atendido lleva al siguiente: %s' % w99)
    pg99.evaluate("document.activeElement.click()"); pg99.wait_for_selector('#dlg-confirmar[open]'); pg99.wait_for_timeout(300)
    x99 = pg99.evaluate("""() => [document.getElementById('dlg-confirmar-texto').textContent, document.getElementById('btn-confirmar-otro').hidden]""")
    ok(x99[0].startswith('¿Cerrar la jornada «Jornada del macetón»') and x99[1] is True, 'sin puntos por revisar vuelve a preguntar si se cierra, ya sin «Revisar»: %s' % x99[0])
    pg99.click('#btn-confirmar-si'); pg99.wait_for_timeout(1500)
    ok(pg99.evaluate("async id => (await SRP.almacen.uno('jornadas', id)).estatus", jid99) == 'cerrada', 'y al confirmar la jornada queda cerrada')
    # Hora de finalización obligatoria: sin ella no hay vista previa
    pg99.evaluate("""async id => { const j = (await SRP.jornadas.jornadasAlcance()).find(x => x.id === id); await SRP.reportes.abrir(j.registros, j.fecha, j.cabo_id, j);
      document.getElementById('cie-hora').value = ''; }""", jid99)
    pg99.wait_for_selector('#dlg-cierre[open]')
    h99 = pg99.evaluate("""() => [!!document.querySelector('label[for=cie-hora] .obligatorio'), [...document.querySelectorAll('#form-cierre p.nota')].map(x => x.textContent).join(' ')]""")
    ok(h99[0] and 'La hora de finalización es obligatoria' in h99[1], 'la hora de finalización lleva asterisco y la nota lo dice: %s' % h99[1][:60])
    pg99.click('#btn-cierre-generar'); pg99.wait_for_timeout(600)
    e99 = pg99.evaluate("""() => [document.getElementById('dlg-cierre').open, document.getElementById('dlg-previa').open, document.getElementById('cie-hora').getAttribute('aria-invalid'),
      (document.getElementById('cie-hora-error') || {}).textContent, document.activeElement.id]""")
    ok(e99 == [True, False, 'true', 'Escriba la hora en que terminó la jornada o toque «Ahora».', 'cie-hora'],
       'sin hora de finalización el reporte no se arma: el campo se marca, dice qué falta y recibe el foco: %s' % e99)
    pg99.click('#btn-hora-ahora'); pg99.wait_for_timeout(200)
    ok(pg99.evaluate("document.getElementById('cie-hora-error') === null && !document.getElementById('cie-hora').hasAttribute('aria-invalid')"), '«Ahora» pone la hora y quita el aviso')
    pg99.click('#btn-cierre-generar'); esperar(pg99, "document.getElementById('dlg-previa').open", 8000); pg99.wait_for_timeout(400)
    p99 = pg99.evaluate("""() => { const t = [...document.querySelectorAll('#previa-hoja .previa-tabla')][0];
      return [[...t.querySelectorAll('thead th')].map(x => x.textContent), [...t.querySelectorAll('tbody tr')].map(r => r.children[2].textContent)]; }""")
    ok(p99[0][:5] == ['N.º', 'Especie', 'Sitio', 'Calle', 'Precisión'] and sorted(p99[1]) == ['Macetón', 'Suelo'],
       'con la hora, la vista previa sale; con un árbol en macetón, la tabla lleva la columna «Sitio»: %s' % p99)
    pg99.keyboard.press('Escape'); pg99.wait_for_timeout(300)
    # La coordinación sí ve quién registró cada fotografía, y sin filtro de cabo el informe no lleva nombre
    pg99.evaluate("SRP.sesion.iniciar(SRP.ref.usuarioPorId['u-coord-1'])"); pg99.reload(); pg99.wait_for_selector('html[data-listo]')
    pg99.wait_for_function("() => SRP.sesion && SRP.sesion.usuario && SRP.sesion.usuario.id === 'u-coord-1'")
    pg99.evaluate("SRP.app.mostrarVista('galeria')"); pg99.wait_for_timeout(600)
    fk99 = pg99.evaluate(FOTO99, id99)
    ok('Registró' in fk99[0] and 'Folio' not in fk99[0], 'la coordinación sí ve quién registró la fotografía, y tampoco el folio: %s' % fk99[0])
    nk99 = pg99.evaluate(INFORME99, ''), pg99.evaluate(INFORME99, 'u-cabo-1')
    ok(nk99[0][0] == 'Informe_semanal_2026-10-19_al_2026-10-25.pdf' and nk99[1][0].endswith('_Fulana_de_Tal_Ejemplo.pdf'),
       'el informe de la coordinación lleva el nombre del cabo sólo si filtra por uno: %s' % [nk99[0][0], nk99[1][0]])
    ok(not err99, 'sin errores en consola: %s' % err99[:2])
    ctx99.close()
    # El modo sol arranca encendido en un teléfono nuevo; si se apaga, sigue apagado
    ctx99s = _contexto_base(viewport={'width':390,'height':844}); pg99s = ctx99s.new_page()
    pg99s.goto(BASE); pg99s.wait_for_selector('html[data-listo]')
    sol99 = pg99s.evaluate("() => [document.documentElement.dataset.contraste, document.getElementById('btn-contraste').getAttribute('aria-checked'), getComputedStyle(document.body).color]")
    ok(sol99 == ['alto', 'true', 'rgb(0, 0, 0)'], 'un teléfono nuevo abre con el modo sol encendido: %s' % sol99)
    pg99s.evaluate("document.getElementById('btn-contraste').click()"); pg99s.reload(); pg99s.wait_for_selector('html[data-listo]')
    ok(pg99s.evaluate("[document.documentElement.dataset.contraste || null, document.getElementById('btn-contraste').getAttribute('aria-checked')]") == [None, 'false'],
       'si se apaga, sigue apagado al volver a abrir')
    ctx99s.close()

    # ---------- ctx100: la calle de cada árbol: el servidor simulado la pone al enviar, con las reglas de srp.calle; detalle, reporte, informe, Supervisión y CSV ----------
    # Los mismos puntos que la prueba del servidor (servidor/pruebas/recepcion.test.js): una calle de Benito Juárez, Periférico y el centro del Zócalo
    ctx100 = b.new_context(viewport={'width':1280,'height':900}, geolocation={'latitude':19.369020,'longitude':-99.168670,'accuracy':5}, permissions=['geolocation'], timezone_id='America/Mexico_City')
    ctx100.add_init_script(MODO_SOL_APAGADO)
    pg100 = ctx100.new_page(); err100 = []
    pg100.on('pageerror', lambda e: err100.append(str(e))); pg100.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err100.append(m.text))
    pg100.goto(BASE); pg100.wait_for_selector('html[data-listo]')
    entrar_como(pg100, 'u-cabo-1'); pg100.wait_for_function("() => SRP.sesion && SRP.sesion.usuario")
    t100 = pg100.evaluate("""() => { const K = SRP.calles; return [
      K.entre({ calle_entre_1: 'A', calle_entre_2: 'B' }), K.entre({ calle_entre_1: 'A', calle_entre_2: 'A' }), K.entre({ calle_entre_2: 'B' }),
      K.textoRed({ vialidad_red: 'primaria', vialidad_tipo: 'Vía de acceso controlado', calle_atiende: 'Gobierno de CDMX' }),
      K.textoRed({ vialidad_red: 'secundaria', calle_atiende: null }), K.textoRed({ vialidad_red: 'carretera o camino', calle_atiende: 'Gobierno Federal' }),
      K.textoRed({ vialidad_red: 'secundaria', calle_atiende: 'Alcaldía Xochimilco' }), K.textoRed({ vialidad_red: 'secundaria', calle_atiende: 'Alcaldías Tlalpan y Xochimilco' }),
      K.tramos([{ calle_entre_1: 'Pilares', calle_entre_2: 'Tlacoquemecatl' }, { calle_entre_1: 'Miguel Laurent', calle_entre_2: 'Tlacoquemecatl' },
        { calle_entre_1: 'Tlacoquemecatl', calle_entre_2: 'Miguel Laurent' }, { calle_entre_1: 'Amores', calle_entre_2: 'Amores' }]),
      K.quienes(['Gobierno de CDMX']), K.quienes(['A', 'B']), K.quienes(['A', 'B', 'C']), K.colonias(['a', 'b', 'c', 'd', 'e']),
      K.CAMPOS.every(c => SRP.cola.DEL_SERVIDOR.includes(c))]; }""")
    ok(t100 == ['entre A y B', 'a la altura de A', 'a la altura de B', 'Vía de acceso controlado · la atiende el Gobierno de CDMX', 'Calle secundaria · quién la atiende, por confirmar',
                'Carretera o camino · la atiende el Gobierno Federal', 'Calle secundaria · la atiende la Alcaldía Xochimilco', 'Calle secundaria · la atienden las Alcaldías Tlalpan y Xochimilco',
                ['entre Pilares y Miguel Laurent', 'a la altura de Amores'], 'Gobierno de CDMX', 'A y B', 'A y 2 más', 'a, b, c y 2 más', True],
       'la calle se dice «entre A y B» o «a la altura de», con su red y «la atiende la Alcaldía…» (no se lee como la alcaldía del árbol; «por confirmar» tampoco); las cuadras seguidas se juntan en un tramo: %s' % t100)
    # Un árbol nuevo espera su calle; al enviar, el servidor simulado le pone la misma que pondría srp.calle
    iniciar_jornada(pg100, 'Jornada de la calle', HOY)
    rid100 = registrar(pg100, 'aile', 'ESP-0002')
    a100 = pg100.evaluate("async id => { const r = await SRP.almacen.uno('plantaciones', id); return [r.calle_estado || null, SRP.calles.htmlFicha(r).includes('Se asigna al enviar')]; }", rid100)
    ok(a100 == [None, True], 'un árbol recién guardado no tiene calle: «Se asigna al enviar»: %s' % a100)
    c100 = pg100.evaluate("""async id => { await SRP.envio.enviar({ silencioso: true }); const r = await SRP.almacen.uno('plantaciones', id);
      return [SRP.calles.CAMPOS.map(k => r[k] === undefined ? null : r[k]), r.fecha_ultima_edicion || null]; }""", rid100)
    ok(c100 == [['ok', '0901400010051900024', '1.0.0', 'Calle Parroquia', 'Eje 2 Poniente (Gabriel Mancera)', 'Calle López Cotilla', None, 'secundaria', None, 'Alcaldía Benito Juárez', 'parroquia', 7], None],
       'al enviar, el árbol recibe la calle que le pone el servidor (la misma de srp.calle), sin contar como edición: %s' % c100)
    d100 = pg100.evaluate("""async id => { const r = await SRP.almacen.uno('plantaciones', id); SRP.app.mostrarVista('registros'); await SRP.registros.verDetalle(r);
      const f = [...document.querySelectorAll('#dlg-detalle-cuerpo .revision-fila')], i = f.findIndex(x => x.querySelector('dt').textContent === 'Calle');
      const res = i < 1 ? null : [f[i - 1].querySelector('dt').textContent, f[i].querySelector('dd').innerText.split('\\n')];
      document.getElementById('dlg-detalle').close(); return res; }""", rid100)
    ok(d100 == ['Colonia', ['Calle Parroquia', 'entre Eje 2 Poniente (Gabriel Mancera) y Calle López Cotilla', 'Calle secundaria · la atiende la Alcaldía Benito Juárez']],
       'el detalle lleva la calle bajo la colonia: entre qué calles va, su red y quién la atiende («la atiende la Alcaldía…», no se lee como la alcaldía del árbol): %s' % d100)
    # Corregir el punto vacía la calle hasta el siguiente envío, que la vuelve a calcular
    e100 = pg100.evaluate("""async id => { SRP.formulario.editar(await SRP.almacen.uno('plantaciones', id)); await new Promise(x => setTimeout(x, 400));
      SRP.mapa.colocar(19.315500, -99.078000, 'Punto colocado en el mapa.', { origen: 'mapa' }); SRP.formulario.alMoverPunto(19.315500, -99.078000);
      await new Promise(x => setTimeout(x, 300)); const v = SRP.formulario.registroPrevisto(), antes = [v.lat, v.calle_estado, v.calle];
      await SRP.formulario.guardar(); await new Promise(x => setTimeout(x, 500));
      await SRP.envio.enviar({ silencioso: true }); const r2 = await SRP.almacen.uno('plantaciones', id);
      return [antes, r2.calle, r2.vialidad_red, r2.calle_atiende, SRP.calles.textoCelda(r2)]; }""", rid100)
    ok(e100 == [[19.3155, None, None], 'Periférico (Canal de Garay)', 'primaria', 'Gobierno de CDMX', 'Periférico (Canal de Garay), entre Calle Morelos y Calle Jacarandas (vialidad primaria)'],
       'al corregir el punto, lo que se guarda va sin calle, y el siguiente envío pone la nueva; en el reporte, la vialidad primaria se marca: %s' % e100)
    # En medio del Zócalo no hay calle a 40 m
    ctx100.set_geolocation({'latitude':19.432600,'longitude':-99.133200,'accuracy':5})
    rid100b = registrar(pg100, 'aile', 'ESP-0002')
    l100 = pg100.evaluate("""async id => { await SRP.envio.enviar({ silencioso: true }); const r = await SRP.almacen.uno('plantaciones', id);
      return [r.calle_estado, r.calle || null, r.calle_version, SRP.calles.htmlFicha(r).startsWith('Sin calle a menos de 40 m'), SRP.calles.textoCelda(r)]; }""", rid100b)
    ok(l100 == ['lejos', None, '1.0.0', True, 'Sin calle a menos de 40 m'], 'lejos de toda calle, el árbol dice «Sin calle a menos de 40 m»: %s' % l100)
    # El reporte lleva la columna «Calle» después de la especie, y la precisión sigue en su columna
    r100 = pg100.evaluate("""async () => { const j = SRP.activa.jornada, regs = (await SRP.almacen.todos('plantaciones')).filter(r => r.jornada_id === j.id && r.estatus === 'activo');
      const m = SRP.reportes.modelo(regs, {}, j.fecha, j); return [m.ejemplares.cabecera, m.ejemplares.precision, m.ejemplares.calle, m.ejemplares.filas.map(f => f[2])]; }""")
    ok(r100 and r100[0][:4] == ['N.º', 'Especie', 'Calle', 'Precisión'] and r100[1:3] == [3, 2] and 'Sin calle a menos de 40 m' in r100[3],
       'el reporte de la jornada lleva la columna «Calle» después de la especie: %s' % (r100 and r100[0]))
    # Informe, Supervisión y CSV: por red vial, con quién la atiende, y las cuatro columnas de la calle
    pg100.evaluate("SRP.sesion.iniciar(SRP.ref.usuarioPorId['u-admin-1'])"); pg100.reload(); pg100.wait_for_selector('html[data-listo]')
    pg100.wait_for_function("() => SRP.sesion && SRP.sesion.usuario && SRP.sesion.usuario.id === 'u-admin-1'")
    q100 = pg100.evaluate("""async () => { const r = await SRP.demo.cargar(); const a = await SRP.almacen.todosLocales('plantaciones');
      const d = await SRP.indicadores.cargar(), m = SRP.indicadores.calcular(d, SRP.indicadores.periodo('anio'), {});
      const csv = SRP.informes.texto(m).split('\\r\\n'), cab = csv[0].replace('\\ufeff', '').split('","').map(x => x.replace(/"/g, ''));
      return { sin: a.filter(x => x.lat != null && !x.calle_estado).length, redes: m.calles.porRed.map(x => x.red), primaria: m.calles.porRed[0].atiende[0],
        versiones: m.calles.versiones, cab: cab.slice(cab.indexOf('Colonia'), cab.indexOf('Colonia') + 5), suma: m.calles.porRed.reduce((s, x) => s + x.arboles, 0) + m.calles.lejos + m.calles.porAsignar === m.cifras.arboles }; }""")
    ok(q100['sin'] == 0 and q100['redes'] == ['primaria', 'secundaria', 'carretera o camino'] and q100['primaria'] == 'Gobierno de CDMX' and q100['versiones'] == ['1.0.0'] and q100['suma'],
       'los datos de demostración llegan con su calle; por red vial, primarias del Gobierno de CDMX, y todo árbol cuenta en una red, sin calle cercana o por asignar: %s' % {k: q100[k] for k in ('sin', 'redes', 'primaria', 'suma')})
    ok(q100['cab'] == ['Colonia', 'Calle', 'Entre calles', 'Red vial', 'Quién atiende la calle'], 'la tabla para Excel suma la calle, entre qué calles, la red vial y quién la atiende: %s' % q100['cab'])
    pg100.evaluate("SRP.app.mostrarVista('supervision')"); pg100.wait_for_timeout(1500)
    pg100.click('#sup-tipos .chip[data-tipo=anio]'); pg100.wait_for_timeout(1200)
    s100 = pg100.evaluate("""() => { const d = document.querySelector('details[data-seccion=calles]'); if (!d) return null;
      return [d.querySelector('summary').textContent, [...d.querySelectorAll('.sup-subtitulo')].map(x => x.textContent), d.querySelector('p.nota:last-child').textContent]; }""")
    ok(s100 and 'en vialidades primarias' in s100[0] and len(s100[1]) >= 2 and s100[1][0].startswith('Vialidades primarias · Gobierno de CDMX') and s100[1][1].startswith('Calles secundarias · Alcaldía ') and 'versión 1.0.0' in s100[2],
       'Supervisión trae «Por calle»: una lista por red, con quién la atiende, y de dónde sale la capa: %s' % (s100 and s100[1]))
    # Una calle sin ninguna que la cruce, como una autopista, no lleva tramo: se busca en todas, no en la primera, que cambia con la fecha
    ok(pg100.evaluate("(() => { const t = [...document.querySelectorAll('details[data-seccion=calles] .sup-tramos')].filter(x => /^(entre|a la altura de) /.test(x.textContent)); return t.length; })()") >= 5,
       'bajo cada calle, entre qué calles quedaron sus árboles')
    ok(not err100, 'sin errores en consola: %s' % err100[:2])
    ctx100.close()

    # ---------- ctx101: la jornada compartida (la abre la Coordinación; sus cabos de apoyo registran a la vez y terminan su parte) y la Coordinación con toda su institución ----------
    ctx101 = b.new_context(viewport={'width':390,'height':844}, geolocation={'latitude':19.432600,'longitude':-99.133200,'accuracy':5}, permissions=['geolocation'], timezone_id='America/Mexico_City')
    ctx101.add_init_script(MODO_SOL_APAGADO)
    pg101 = ctx101.new_page(); err101 = []
    pg101.on('pageerror', lambda e: err101.append(str(e))); pg101.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err101.append(m.text))
    pg101.goto(BASE); pg101.wait_for_selector('html[data-listo]')
    entrar_como(pg101, 'u-admin-1'); pg101.wait_for_function("() => SRP.sesion && SRP.sesion.usuario")
    pg101.evaluate("async () => { await SRP.demo.cargar(); }")
    def como101(uid):
        pg101.evaluate("id => SRP.sesion.iniciar(SRP.ref.usuarioPorId[id])", uid); pg101.reload(); pg101.wait_for_selector('html[data-listo]')
        pg101.wait_for_function("id => SRP.sesion && SRP.sesion.usuario && SRP.sesion.usuario.id === id", arg=uid); pg101.wait_for_timeout(1200)
    # La Coordinación abre la jornada: en su ficha, «Cabos de apoyo» en lugar de «Relevo de cabo»
    como101('u-coord-1')
    pg101.evaluate("() => document.querySelectorAll('dialog[open]').forEach(d => d.close())")
    jid101 = iniciar_jornada(pg101, 'Evento masivo de prueba', HOY)
    pg101.evaluate("async id => { SRP.app.mostrarVista('jornadas'); await SRP.jornadas.abrir(id); }", jid101); pg101.wait_for_timeout(1500)
    ok(pg101.is_visible('#btn-jornada-apoyos') and pg101.is_hidden('#btn-jornada-relevo'), 'en la jornada que abrió la Coordinación, «Cabos de apoyo» ocupa el lugar de «Relevo de cabo»')
    pg101.click('#btn-jornada-apoyos'); pg101.wait_for_selector('#dlg-apoyos[open]')
    v101 = pg101.evaluate("""() => ({ ids: [...document.querySelectorAll('#apoyos-cabos .chip')].map(b => b.dataset.id), etiqueta: document.getElementById('apoyos-etiqueta').textContent,
      instrucciones: document.querySelector('#dlg-apoyos .instrucciones').innerText, abiertas: document.getElementById('apoyos-instrucciones').open, boton: document.getElementById('btn-apoyos-guardar').textContent })""")
    ok({'u-cabo-1', 'u-demo-c4', 'u-demo-c1'} <= set(v101['ids']) and 'u-cabo-alc' not in v101['ids'] and 'Secretaría del Medio Ambiente' in v101['etiqueta'],
       'la ventana ofrece a los cabos de toda la institución, de cualquier cuadrilla, y sólo de ella: %s' % v101['ids'][:6])
    ok(v101['abiertas'] and 'el mismo día del evento' in v101['instrucciones'] and 'no se puede abrir con fecha futura' in v101['instrucciones'] and 'Terminar mi parte' in v101['instrucciones'] and v101['boton'] == 'Guardar: sin cabos de apoyo',
       'las instrucciones de la jornada compartida, abiertas la primera vez, empiezan por abrirla el mismo día: %s' % v101['instrucciones'][:90])
    pg101.click('#apoyos-cabos .chip[data-id="u-cabo-1"]'); pg101.click('#apoyos-cabos .chip[data-id="u-demo-c4"]')
    ok(pg101.inner_text('#btn-apoyos-guardar') == 'Guardar: 2 cabos de apoyo', 'el botón dice cuántos cabos de apoyo quedan')
    pg101.click('#btn-apoyos-guardar')
    # La ficha se repinta con la jornada al día: se espera a que diga que es compartida
    pg101.wait_for_function("() => document.getElementById('jornada-sub').innerText.includes('compartida')", timeout=20000)
    f101 = pg101.evaluate("""async id => { const j = await SRP.almacen.uno('jornadas', id); return { apoyos: j.cabos_apoyo.map(a => [a.cabo_id, a.por_id, a.fin]),
      sub: document.getElementById('jornada-sub').innerText, bit: (await SRP.almacen.todos('bitacora')).filter(b => b.entidad_id === id && b.accion === 'APOYO').map(b => b.detalle) }; }""", jid101)
    ok(f101['apoyos'] == [['u-cabo-1', 'u-coord-1', None], ['u-demo-c4', 'u-coord-1', None]] and 'compartida' in f101['sub'] and '(Coordinación)' in f101['sub']
       and 'Cabos de apoyo: Fulana de Tal Ejemplo, Tomás Díaz Demo' in f101['sub'] and f101['bit'] == ['Agrega: Fulana de Tal Ejemplo, Tomás Díaz Demo'],
       'quedan los dos cabos de apoyo, la ficha dice que es compartida, quién coordina y quiénes la apoyan, y el historial lo anota: %s' % f101)
    # El cabo de apoyo: el aviso al entrar, la jornada entre las suyas, la franja y su árbol
    como101('u-demo-c4')
    esperar(pg101, "document.getElementById('dlg-confirmar').open", 10000)
    a101 = pg101.evaluate("() => { const d = document.getElementById('dlg-confirmar'); return d.open ? [document.getElementById('dlg-confirmar-titulo').textContent, d.innerText] : null; }")
    ok(a101 and a101[0] == 'Jornada compartida' and 'Ahora es cabo de apoyo en la jornada compartida «Evento masivo de prueba», que coordina Perengano Gómez Ejemplo' in a101[1] and 'Terminar mi parte' in a101[1],
       'al entrar, el cabo de apoyo lee una vez qué jornada, quién coordina y cómo funciona: %s' % (a101 and a101[1][:120]))
    if a101: pg101.click('#btn-confirmar-si'); pg101.wait_for_timeout(400)
    pg101.evaluate("SRP.app.mostrarVista('registrar')"); pg101.wait_for_timeout(800)
    pg101.click('#btn-jornada-cambiar'); pg101.wait_for_selector('#dlg-cambiar-jornada[open]')
    c101 = pg101.inner_text('#lista-jornadas-abiertas button[data-id="%s"]' % jid101)
    ok('compartida, coordina Perengano Gómez Ejemplo' in c101 and '0 suyos' in c101, 'la jornada compartida aparece entre las suyas, con quién coordina: %s' % c101)
    pg101.click('#lista-jornadas-abiertas button[data-id="%s"]' % jid101); pg101.wait_for_timeout(800)
    rid101 = registrar(pg101, 'aile', 'ESP-0002')
    r101 = pg101.evaluate("""async ([id, rid]) => { const r = await SRP.almacen.uno('plantaciones', rid); const j = await SRP.almacen.uno('jornadas', id);
      return { cabo: r.cabo_id, jornada: r.jornada_id, franja: document.getElementById('franja-jornada-texto').innerText, cerrar: document.getElementById('btn-jornada-cerrar').textContent,
        editar: document.getElementById('btn-franja-editar').hidden, puedeEditar: SRP.permisos.puede('jornada.editar', j) }; }""", [jid101, rid101])
    ok(r101['cabo'] == 'u-demo-c4' and r101['jornada'] == jid101 and 'Jornada compartida · coordina Perengano Gómez Ejemplo' in r101['franja'] and '1 suyo' in r101['franja'],
       'el cabo de apoyo registra en la jornada compartida, a su nombre; la franja dice quién coordina y cuántos son suyos: %s' % r101['franja'])
    ok(r101['cerrar'] == 'Terminar mi parte' and r101['editar'] and not r101['puedeEditar'], 'en lugar de «Cerrar jornada», «Terminar mi parte»; no edita los datos de la jornada')
    pg101.click('#btn-jornada-cerrar'); pg101.wait_for_selector('#dlg-confirmar[open]')
    t101 = pg101.inner_text('#dlg-confirmar')
    pg101.click('#btn-confirmar-si'); pg101.wait_for_timeout(1000)
    e101 = pg101.evaluate("async id => { const j = await SRP.almacen.uno('jornadas', id); return [j.cabos_apoyo.map(a => a.fin), (await SRP.activa.abiertas()).some(x => x.id === id)]; }", jid101)
    ok('¿Terminar su parte en «Evento masivo de prueba», con 1 árbol suyo?' in t101 and e101 == [[None, 'terminado'], False],
       '«Terminar mi parte» pregunta con cuántos árboles suyos, lo anota y la jornada sale de su lista: %s' % e101)
    # La Coordinación cierra: quien no ha terminado es un pendiente más; el reporte dice quién coordina y quién registró cada árbol
    como101('u-coord-1')
    p101 = pg101.evaluate("""async id => { const j = await SRP.almacen.uno('jornadas', id); const c = await SRP.activa.confirmacionCierre(j);
      const regs = await SRP.activa.registrosDe(j); const m = SRP.reportes.modelo(regs, j, j.fecha, j);
      return { puntos: c.puntos, nota: c.nota, rotulo: m.rotuloCabo, cabo: m.cabo, apoyos: (m.identificacion.find(x => x[0] === 'Cabos de apoyo') || [])[1],
        cab: m.ejemplares.cabecera, fila: m.ejemplares.filas[0] }; }""", jid101)
    ok(p101['puntos'][:1] == ['Fulana de Tal Ejemplo no ha terminado su parte: todavía no llega ningún árbol suyo.'] and 'aún no envía no se recibirán hasta que reabra la jornada' in p101['nota'],
       'al cerrar, el cabo de apoyo que no ha terminado es un pendiente más, y la nota dice qué pasa con lo suyo: %s' % p101['puntos'])
    ok(p101['rotulo'] == 'Jornada compartida, coordina:' and p101['cabo'] == 'Perengano Gómez Ejemplo' and p101['apoyos'] == 'Fulana de Tal Ejemplo (0 árboles) y Tomás Díaz Demo (1 árbol)'
       and p101['cab'][-1] == 'Cabo' and p101['fila'][-1] == 'Tomás Díaz Demo',
       'el reporte dice quién coordina, sus cabos de apoyo con sus árboles y, en la tabla, quién registró cada uno: %s' % {k: p101[k] for k in ('rotulo', 'apoyos', 'cab')})
    # La Coordinación trabaja con toda su institución: corrige el árbol de un cabo de otra cuadrilla, no el de otra institución
    q101 = pg101.evaluate("""async () => { const ps = await SRP.almacen.todos('plantaciones');
      const de = id => ps.find(p => p.cabo_id === id && p.estatus === 'activo');
      return [SRP.permisos.de(SRP.sesion.usuario).alcance, SRP.permisos.puede('registro.editar', de('u-demo-c5')), SRP.permisos.puede('registro.editar', de('u-cabo-alc') || de('u-demo-z2'))]; }""")
    ok(q101 == ['institucion', True, False], 'la Coordinación corrige los árboles de cualquier cabo de su institución, no los de otra: %s' % q101)
    # Usuarios ya no asigna coordinadores
    como101('u-admin-1')
    pg101.evaluate("SRP.app.mostrarVista('usuarios')"); pg101.wait_for_selector('#tabla-usuarios .c-resumen', timeout=20000)
    u101 = pg101.evaluate("""() => { SRP.usuarios.abrirFormulario(SRP.ref.usuarioPorId['u-coord-1']);
      const r = [!document.getElementById('caja-usr-coordinador'), [...document.querySelectorAll('#tabla-usuarios thead th')].map(t => t.textContent.replace(/[↑↓↕]/g, '').trim()).includes('Coordinadores'),
        document.getElementById('usr-perfil-ayuda').textContent, document.querySelector('#tabla-usuarios .c-resumen').textContent];
      document.getElementById('dlg-usuario').close(); return r; }""")
    ok(u101[0] and not u101[1] and 'todos los cabos de su institución' in u101[2] and 'coordina' not in u101[3],
       'Usuarios ya no asigna coordinadores: sin el campo, sin la columna, y la ayuda del perfil lo dice: %s' % u101[2:])
    ok(not err101, 'sin errores en consola: %s' % err101[:2])
    ctx101.close()

    # ---------- ctx102: abrir la jornada compartida desde el formulario y la franja, el filtro «Tipo de jornada» y los datos de demostración con compartidas y relevos ----------
    ctx102 = b.new_context(viewport={'width':390,'height':844}, geolocation={'latitude':19.432600,'longitude':-99.133200,'accuracy':5}, permissions=['geolocation'], timezone_id='America/Mexico_City')
    ctx102.add_init_script(MODO_SOL_APAGADO)
    pg102 = ctx102.new_page(); err102 = []
    pg102.on('pageerror', lambda e: err102.append(str(e))); pg102.on('console', lambda m: m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text and err102.append(m.text))
    pg102.goto(BASE); pg102.wait_for_selector('html[data-listo]')
    entrar_como(pg102, 'u-admin-1'); pg102.wait_for_function("() => SRP.sesion && SRP.sesion.usuario")
    pg102.evaluate("async () => { await SRP.demo.cargar(); }")
    def como102(uid):
        pg102.evaluate("id => SRP.sesion.iniciar(SRP.ref.usuarioPorId[id])", uid); pg102.reload(); pg102.wait_for_selector('html[data-listo]')
        pg102.wait_for_function("id => SRP.sesion && SRP.sesion.usuario && SRP.sesion.usuario.id === id", arg=uid)
        aceptar_avisos(pg102)
        pg102.evaluate("() => document.querySelectorAll('dialog[open]').forEach(d => d.close())")
    def formulario102():
        pg102.evaluate("SRP.app.mostrarVista('registrar')"); pg102.wait_for_function("() => !document.getElementById('panel-iniciar-jornada').hidden || !document.getElementById('franja-jornada').hidden", timeout=20000)
        if pg102.is_hidden('#panel-iniciar-jornada'):
            pg102.click('#btn-jornada-cambiar'); pg102.wait_for_timeout(250); pg102.click('#btn-cambiar-nueva'); pg102.wait_for_timeout(400)
    def elegir102(sel, valor):
        pg102.evaluate("([s, v]) => { const e = document.querySelector(s); e.value = v; e.dispatchEvent(new Event('change', { bubbles: true })); }", [sel, valor]); pg102.wait_for_timeout(1200)
    # Espera a que se cumpla, sin tiempo fijo: con el equipo lento la lista tarda más en rehacerse
    def cumple102(expr, ms=30000):
        try: pg102.wait_for_function(expr, timeout=ms); return True
        except Exception: return False
    # Los datos de demostración traen compartidas y relevos; hoy, una compartida y un relevo abiertos; ninguna cuenta guarda coordinadores
    d102 = pg102.evaluate("""async () => { const j = (await SRP.almacen.todos('jornadas')).filter(x => SRP.demo.es(x.id)), a = await SRP.almacen.todos('plantaciones'), u = await SRP.almacen.todos('usuarios');
      const comp = j.filter(x => x.cabos_apoyo.length), rel = j.filter(x => x.relevos.length), hoy = SRP.util.fechaHoy();
      const autores = x => new Set(a.filter(r => r.jornada_id === x.id && r.estatus === 'activo').map(r => r.cabo_id)).size;
      const deSuInstitucion = x => x.cabos_apoyo.every(c => SRP.ref.usuarioPorId[c.cabo_id].organizacion_id === x.organizacion_id);
      return { comp: comp.length, rel: rel.length, varios: comp.filter(x => autores(x) > 1).length, misma: comp.every(deSuInstitucion),
        titulares: [...new Set(comp.map(x => SRP.ref.usuarioPorId[x.cabo_id].perfil))], fines: [...new Set(comp.flatMap(x => x.cabos_apoyo.map(c => String(c.fin))))].sort(),
        abierta: comp.filter(x => x.estatus === 'abierta').map(x => [x.cabo_id, x.fecha === hoy, SRP.permisos.vigentes(x)]),
        relevoHoy: rel.filter(x => x.estatus === 'abierta').map(x => [x.cabo_id, x.relevo_id, x.fecha === hoy]),
        conCoord: u.filter(x => (x.coordinadores_ids || []).length).length }; }""")
    ok(d102['comp'] >= 35 and d102['varios'] == d102['comp'] and d102['misma'] and d102['titulares'] == ['COORDINADOR'] and d102['fines'] == ['null', 'quitado', 'terminado'],
       'la demostración trae unas 40 jornadas compartidas, abiertas por coordinaciones, con cabos de su institución que terminan, a los que quitan o que olvidan terminar: %s' % {k: d102[k] for k in ('comp', 'fines')})
    ok(d102['rel'] >= 18 and d102['abierta'] == [['u-demo-k1', True, ['u-demo-c3', 'u-demo-c5']]] and d102['relevoHoy'] == [['u-demo-c2', 'u-demo-c1', True]] and d102['conCoord'] == 0,
       'trae unos 20 relevos; hoy quedan abiertas la compartida de Estela (Rocío y Yolanda) y el relevo de Julián a Marisol; ninguna cuenta guarda coordinadores: %s' % {k: d102[k] for k in ('rel', 'abierta', 'relevoHoy', 'conCoord')})
    # El cabo no ve «¿Quién registra en esta jornada?»; la Coordinación sí, con «Sólo yo»
    como102('u-cabo-1'); formulario102()
    ok(pg102.evaluate("document.documentElement.dataset.avisos") == 'listos', 'al terminar los avisos de entrada, la página lo marca («listos») para que las pruebas no esperen un tiempo fijo')
    sinPregunta102 = pg102.is_hidden('#ini-caja-quien')
    como102('u-coord-1'); formulario102()
    ok(sinPregunta102 and pg102.is_visible('#ini-caja-quien') and pg102.is_hidden('#ini-caja-apoyos') and pg102.get_attribute('#ini-quien .chip[data-quien="solo"]', 'aria-pressed') == 'true',
       'sólo la Coordinación ve «¿Quién registra en esta jornada?», y arranca en «Sólo yo»')
    pg102.fill('#ini-nombre', 'Evento desde el formulario'); pg102.select_option('#ini-programa', 'p-refor'); pg102.fill('#ini-meta', '60'); pg102.fill('#ini-fecha', HOY)
    pg102.click('#btn-ini-detectar'); pg102.wait_for_timeout(800)
    pg102.click('#ini-quien .chip[data-quien="varios"]'); pg102.wait_for_timeout(200)
    f102 = pg102.evaluate("() => ({ ids: [...document.querySelectorAll('#ini-apoyos .chip')].map(b => b.dataset.id), boton: document.getElementById('btn-iniciar-jornada').textContent })")
    ok({'u-cabo-1', 'u-demo-c1', 'u-demo-c4'} <= set(f102['ids']) and 'u-cabo-alc' not in f102['ids'] and f102['boton'] == 'Iniciar jornada compartida',
       'con «Varios cabos» salen los cabos de su institución, y el botón dice «Iniciar jornada compartida»: %s' % f102['boton'])
    pg102.click('#btn-iniciar-jornada'); pg102.wait_for_timeout(600)
    ok(pg102.is_visible('#ini-apoyos-error') and 'Marque a los cabos que registran con usted' in pg102.inner_text('#ini-apoyos-error'), 'con «Varios cabos» y ninguno marcado, pide marcarlos o elegir «Sólo yo»')
    pg102.click('#ini-apoyos .chip[data-id="u-cabo-1"]'); pg102.click('#ini-apoyos .chip[data-id="u-demo-c4"]')
    pg102.reload(); pg102.wait_for_selector('html[data-listo]'); aceptar_avisos(pg102)
    pg102.evaluate("() => document.querySelectorAll('dialog[open]').forEach(d => d.close())"); formulario102()
    ok(pg102.is_visible('#ini-caja-apoyos') and [pg102.get_attribute('#ini-apoyos .chip[data-id="%s"]' % x, 'aria-pressed') for x in ('u-cabo-1', 'u-demo-c4', 'u-demo-c1')] == ['true', 'true', 'false'],
       'una recarga a medio llenar no pierde «Varios cabos» ni los cabos marcados')
    pg102.fill('#ini-fecha', HOY); pg102.click('#btn-ini-detectar'); pg102.wait_for_timeout(800)
    pg102.click('#btn-iniciar-jornada')
    cumple102("() => document.getElementById('aviso').textContent.includes('cabos de apoyo')")
    aviso102 = pg102.evaluate("document.getElementById('aviso').textContent")
    # La jornada y su bitácora se guardan juntas al iniciar: se espera a que estén, sin tiempo fijo
    for _ in range(60):
        if pg102.evaluate("async () => { const j = SRP.activa.jornada && await SRP.almacen.uno('jornadas', SRP.activa.jornada.id); return !!j && (await SRP.almacen.todos('bitacora')).some(x => x.entidad_id === j.id && x.accion === 'APOYO'); }"): break
        pg102.wait_for_timeout(500)
    pg102.evaluate("() => document.querySelectorAll('dialog[open]').forEach(d => d.close())")
    n102 = pg102.evaluate("""async () => { const j = await SRP.almacen.uno('jornadas', SRP.activa.jornada.id);
      const bit = (await SRP.almacen.todos('bitacora')).filter(x => x.entidad_id === j.id).sort((a, b) => a.fecha.localeCompare(b.fecha) || (a.accion === 'CREADO' ? -1 : 1)).map(x => x.accion + ': ' + x.detalle);
      return { id: j.id, vigentes: SRP.permisos.vigentes(j), titular: j.cabo_id, bit }; }""")
    ok(n102['vigentes'] == ['u-cabo-1', 'u-demo-c4'] and n102['titular'] == 'u-coord-1' and n102['bit'][1].startswith('APOYO: Agrega: Fulana de Tal Ejemplo, Tomás Díaz Demo') and 'con 2 cabos de apoyo' in aviso102,
       'la jornada nace compartida: la Coordinación, titular; sus cabos de apoyo, en la jornada y en la bitácora; el aviso dice con cuántos: %s' % n102['bit'])
    # La franja: «Cabos de apoyo», y la ventana desde ahí, sin salir de Nuevo registro
    ok(pg102.is_visible('#btn-franja-apoyos') and pg102.is_visible('#btn-jornada-cerrar'), 'en la franja de su jornada, la Coordinación tiene «Cabos de apoyo»')
    pg102.click('#btn-franja-apoyos'); pg102.wait_for_selector('#dlg-apoyos[open]')
    pg102.click('#apoyos-cabos .chip[data-id="u-demo-c1"]'); pg102.click('#btn-apoyos-guardar')
    for _ in range(60):
        if pg102.evaluate("async id => SRP.permisos.vigentes(await SRP.almacen.uno('jornadas', id)).length === 3 && !document.getElementById('dlg-apoyos').open", n102['id']): break
        pg102.wait_for_timeout(500)
    v102 = pg102.evaluate("async id => [SRP.permisos.vigentes(await SRP.almacen.uno('jornadas', id)), SRP.app.vista, !document.getElementById('franja-jornada').hidden]", n102['id'])
    ok(v102 == [['u-cabo-1', 'u-demo-c4', 'u-demo-c1'], 'registrar', True], 'desde la franja se agrega un cabo y se sigue en Nuevo registro: %s' % v102)
    como102('u-demo-c4')
    pg102.evaluate("async id => { SRP.activa.jornada = await SRP.almacen.uno('jornadas', id); SRP.app.mostrarVista('registrar'); await SRP.activa.preparar(); }", n102['id']); pg102.wait_for_timeout(800)
    ok(pg102.is_hidden('#btn-franja-apoyos') and 'Terminar mi parte' in pg102.inner_text('#btn-jornada-cerrar'), 'el cabo de apoyo no tiene «Cabos de apoyo» en su franja')
    # Con otra jornada suya abierta, iniciada después, el cabo de apoyo elige la compartida y se queda en ella
    iniciar_jornada(pg102, 'Propia del cabo de apoyo', HOY)
    pg102.evaluate("() => document.querySelectorAll('dialog[open]').forEach(d => d.close())")
    pg102.click('#btn-jornada-cambiar'); pg102.wait_for_selector('#dlg-cambiar-jornada[open]')
    pg102.click('#lista-jornadas-abiertas button[data-id="%s"]' % n102['id']); pg102.wait_for_timeout(1000)
    ok(pg102.evaluate("SRP.activa.jornada && SRP.activa.jornada.id") == n102['id'] and 'Terminar mi parte' in pg102.inner_text('#btn-jornada-cerrar'),
       'con otra jornada suya abierta más reciente, el cabo de apoyo puede elegir la compartida y Nuevo registro se queda en ella')
    # El filtro «Tipo de jornada»: Jornadas, como Coordinación
    como102('u-coord-1')
    pg102.evaluate("SRP.app.mostrarVista('jornadas')"); pg102.wait_for_timeout(1500)
    pg102.click('#jornada-atajos .chip[data-atajo="todas"]'); pg102.wait_for_timeout(1000)
    elegir102('#jornada-compartida', 'si')
    cumple102("() => SRP.jornadas.filtro.compartida === 'si' && SRP.jornadas.lista.length > 0 && SRP.jornadas.lista.every(j => SRP.jornadas.compartida(j.dato)) && document.getElementById('jornada-mas-filtros-texto').textContent === 'Más filtros (1)' && [...document.querySelectorAll('#lista-jornadas li.jornada')].length > 0 && [...document.querySelectorAll('#lista-jornadas li.jornada')].every(li => ((li.querySelector('.jornada-cabo') || {}).textContent || '').includes('compartida con'))")
    j102 = pg102.evaluate("""() => ({ opciones: [...document.getElementById('jornada-compartida').options].map(o => o.textContent), tarjetas: [...document.querySelectorAll('#lista-jornadas li.jornada')].map(li => (li.querySelector('.jornada-cabo') || {}).textContent || ''),
      fichas: [...document.querySelectorAll('#jornada-fichas .ficha-filtro span')].map(x => x.textContent), resumen: document.getElementById('jornada-mas-filtros-texto').textContent,
      total: SRP.jornadas.lista.length, todas: SRP.jornadas.lista.every(j => SRP.jornadas.compartida(j.dato)) })""")
    ok(j102['opciones'] == ['Todas', 'Compartidas', 'No compartidas'] and j102['todas'] and j102['total'] >= 10 and all('compartida con' in t for t in j102['tarjetas'])
       and j102['fichas'] == ['Jornadas compartidas'] and j102['resumen'] == 'Más filtros (1)',
       'Jornadas: «Tipo de jornada» deja sólo las compartidas; cada tarjeta dice «compartida con N cabos»; la ficha y el resumen lo dicen: %s' % {k: j102[k] for k in ('total', 'fichas', 'resumen')})
    elegir102('#jornada-compartida', 'no')
    ok(cumple102("() => SRP.jornadas.lista.length > 0 && SRP.jornadas.lista.every(j => !SRP.jornadas.compartida(j.dato)) && ![...document.querySelectorAll('#lista-jornadas .jornada-cabo')].some(x => x.textContent.includes('compartida'))"),
       'con «No compartidas» no queda ninguna compartida')
    pg102.click('#jornada-quitar')
    ok(cumple102("() => SRP.jornadas.filtro.compartida === '' && document.getElementById('jornada-compartida').value === ''"), '«Quitar filtros» quita también el tipo de jornada')
    # Registros, como cabo de apoyo: sus árboles en compartidas
    como102('u-demo-c3')
    pg102.evaluate("SRP.app.mostrarVista('registros')"); pg102.wait_for_timeout(1500)
    elegir102('#filtro-compartida', 'si')
    r102 = pg102.evaluate("""async () => { const js = Object.fromEntries((await SRP.almacen.todos('jornadas')).map(j => [j.id, j]));
      return [SRP.registros.filtrados.length, SRP.registros.filtrados.every(r => r.cabo_id === 'u-demo-c3' && SRP.jornadas.compartida(js[r.jornada_id])),
        [...document.querySelectorAll('#filtros-activos .ficha-filtro span')].map(x => x.textContent)]; }""")
    ok(r102[0] > 0 and r102[1] and r102[2] == ['Jornadas compartidas'], 'Registros: el cabo ve sus árboles de las jornadas compartidas en que participó: %s' % r102)
    # Supervisión, como directivo: los indicadores, el informe y el CSV
    como102('u-dir-1')
    pg102.evaluate("SRP.app.mostrarVista('supervision')"); pg102.wait_for_timeout(2500)
    pg102.evaluate("document.querySelector('#sup-tipos .chip[data-tipo=todo]').click()"); pg102.wait_for_timeout(1500)
    elegir102('#sup-compartida', 'si')
    s102 = pg102.evaluate("""async () => { const m = SRP.supervision.modelo, csv = SRP.informes.texto(m).split('\\r\\n'), cab = csv[0].split('","');
      const i = cab.indexOf('Jornada compartida'), filas = csv.slice(1).filter(Boolean);
      return { jornadas: m.cifras.jornadas, cerradas: (await SRP.almacen.todos('jornadas')).filter(j => j.estatus === 'cerrada' && SRP.jornadas.compartida(j)).length,
        i, si: filas.every(f => f.split('","')[i] === 'Sí'), n: filas.length, archivo: SRP.informes.nombreArchivo(m, 'Informe', 'pdf'),
        fichas: [...document.querySelectorAll('#sup-fichas .ficha-filtro span')].map(x => x.textContent) }; }""")
    ok(s102['jornadas'] == s102['cerradas'] and s102['jornadas'] >= 35 and s102['i'] == 3 and s102['si'] and s102['n'] > 1000 and '_Compartidas' in s102['archivo'] and s102['fichas'] == ['Jornadas compartidas'],
       'Supervisión: con «Compartidas» cuentan sólo ellas; el CSV trae «Jornada compartida» y el nombre del informe lo dice: %s' % {k: s102[k] for k in ('jornadas', 'cerradas', 'n', 'archivo')})
    # Fotografías se queda con sus ocho filtros, el máximo: ahí la jornada compartida se elige en «Jornada»
    como102('u-admin-1')
    pg102.evaluate("SRP.app.mostrarVista('galeria')"); pg102.wait_for_timeout(2000)
    ok(pg102.evaluate("!document.getElementById('galeria-compartida') && !document.getElementById('galeria-tipo')"), 'Fotografías no suma «Tipo de jornada»: se queda en ocho filtros')
    # Quitar la demostración conserva la compartida donde alguien registró algo propio, con quienes registran en ella
    q102 = pg102.evaluate("""async () => { const j = (await SRP.almacen.todos('jornadas')).find(x => SRP.demo.es(x.id) && x.estatus === 'abierta' && x.cabos_apoyo.length);
      const a = (await SRP.almacen.todos('plantaciones')).find(r => r.jornada_id === j.id);
      await SRP.almacen.ponerLocal('plantaciones', Object.assign({}, a, { id: 'propio-102', cabo_id: 'u-cabo-1', folio: null }));
      const r = await SRP.demo.quitar();
      return [r.jornadas, ['u-demo-k1', 'u-demo-c3', 'u-demo-c5'].every(id => !!SRP.ref.usuarioPorId[id]), !SRP.ref.usuarioPorId['u-demo-c6']]; }""")
    ok(q102 == [1, True, True], 'quitar la demostración conserva la compartida con un árbol propio y a su coordinación y sus cabos de apoyo: %s' % q102)
    ok(not err102, 'sin errores en consola: %s' % err102[:2])
    ctx102.close()

    # ---------- ctx103: la compartida en campo: lo que no se puede se dice en la ficha, quitar a un cabo se confirma y el cierre avisa de sus árboles ----------
    ctx103 = b.new_context(viewport={'width': 390, 'height': 844})
    pg103 = ctx103.new_page(); err103 = []
    pg103.on('pageerror', lambda e: err103.append(str(e))); pg103.on('console', lambda m: m.type == 'error' and 'net::' not in m.text and 'Failed to load' not in m.text and err103.append(m.text))
    pg103.goto(BASE); pg103.wait_for_selector('html[data-listo]')
    def como103(uid):
        pg103.evaluate("id => SRP.sesion.iniciar(SRP.ref.usuarioPorId[id])", uid); pg103.reload(); pg103.wait_for_selector('html[data-listo]'); aceptar_avisos(pg103)
    como103('u-coord-1')
    j103 = iniciar_jornada(pg103, 'Compartida B261')
    pg103.evaluate("async id => { const j = await SRP.almacen.uno('jornadas', id); await SRP.jornadas.guardarApoyos(j, ['u-cabo-1']); }", j103)
    def ficha103():
        pg103.evaluate("async id => { SRP.app.mostrarVista('jornadas'); await SRP.jornadas.abrir(id); }", j103)
        pg103.wait_for_function("() => document.getElementById('jornada-titulo').textContent.includes('Compartida B261')", timeout=20000)
        return pg103.evaluate("""() => ({ nota: document.getElementById('jornada-nota-acciones').hidden ? '' : document.getElementById('jornada-nota-acciones').textContent,
          eliminar: !document.getElementById('btn-jornada-eliminar').hidden, relevo: !document.getElementById('btn-jornada-relevo').hidden })""")
    # La Coordinación titular, con su cabo trabajando y la jornada vacía: no la elimina, y se dice por qué
    f103 = ficha103()
    ok(f103['nota'] == 'No se puede eliminar: Fulana de Tal Ejemplo no ha terminado su parte y puede tener árboles sin enviar. Primero quite a Fulana de Tal Ejemplo en «Cabos de apoyo», o espere a que termine.'
       and not f103['eliminar'] and not f103['relevo'], 'una compartida con su cabo trabajando no ofrece «Eliminar jornada» y dice qué falta: %s' % f103)
    # El cierre lo dice: lo que el cabo aún no envía no se recibirá hasta reabrirla
    c103 = pg103.evaluate("async id => (await SRP.activa.confirmacionCierre(await SRP.almacen.uno('jornadas', id))).nota", j103)
    ok(c103 == 'Se puede cerrar de todos modos. Los árboles que Fulana de Tal Ejemplo aún no envía no se recibirán hasta que reabra la jornada.', 'el cierre dice qué pasa con los árboles del cabo de apoyo: %s' % c103)
    # Quitar al cabo se confirma; «Cancelar» lo deja como estaba
    def quitar103(confirmar):
        pg103.click('#btn-jornada-apoyos'); pg103.wait_for_selector('#dlg-apoyos[open]')
        pg103.click('#apoyos-cabos .chip[data-id="u-cabo-1"]'); pg103.click('#btn-apoyos-guardar')
        pg103.wait_for_selector('#dlg-confirmar[open]')
        d = pg103.evaluate("() => [document.getElementById('dlg-confirmar-titulo').textContent, document.getElementById('dlg-confirmar-texto').textContent, document.getElementById('dlg-confirmar-nota').textContent, document.getElementById('btn-confirmar-si').textContent]")
        pg103.click('#btn-confirmar-si' if confirmar else '#btn-confirmar-no')
        pg103.wait_for_function("() => !document.getElementById('dlg-confirmar').open", timeout=10000)
        if not confirmar and pg103.evaluate("() => document.getElementById('dlg-apoyos').open"): pg103.evaluate("() => document.getElementById('dlg-apoyos').close()")
        pg103.wait_for_timeout(600)
        return d, pg103.evaluate("async id => SRP.permisos.vigentes(await SRP.almacen.uno('jornadas', id))", j103)
    d103, v103 = quitar103(False)
    ok(d103 == ['Quitar de la jornada', '¿Quitar a Fulana de Tal Ejemplo de «Compartida B261»?', 'Lo que registró hasta ahora se recibe, aunque llegue después porque estaba sin señal. Desde este momento ya no podrá registrar en ella.', 'Quitar']
       and v103 == ['u-cabo-1'], 'quitar a un cabo de apoyo pide confirmar, y «Cancelar» lo deja: %s' % [d103, v103])
    d103, v103 = quitar103(True)
    ok(v103 == [], 'al confirmar, el cabo sale de la jornada: %s' % v103)
    f103 = ficha103()
    ok(f103['eliminar'] and not f103['relevo'] and f103['nota'] == '', 'sin cabos trabajando, la compartida vacía se puede eliminar; relevo, nunca: %s' % f103)
    # Otra Coordinación de la misma institución ve por qué no hay «Relevo de cabo»
    pg103.evaluate("""async id => { const j = await SRP.almacen.uno('jornadas', id); await SRP.jornadas.guardarApoyos(j, ['u-cabo-1']);
      await SRP.almacen.guardarConBitacora('usuarios', Object.assign({}, SRP.ref.usuarioPorId['u-coord-1'], { id: 'u-coord-103', correo: 'coordinacion.103@ejemplo.local',
        nombre_completo: 'Segunda Coordinación Ejemplo' }), null); await SRP.ref.recargar(); }""", j103)
    como103('u-coord-103')
    f103 = ficha103()
    ok(not f103['relevo'] and 'Jornada compartida: no se pasa a otro cabo. La Coordinación agrega o quita cabos de apoyo.' in f103['nota'],
       'en una compartida no hay relevo, y la ficha lo dice: %s' % f103)
    # El cabo de apoyo no pasa los árboles de la compartida a otra jornada
    como103('u-cabo-1')
    pg103.evaluate("async id => { SRP.app.mostrarVista('jornadas'); await SRP.jornadas.abrirMover({ id: 'x103', jornada_id: id, cabo_id: 'u-cabo-1' }); }", j103)
    pg103.wait_for_timeout(500)
    ok('Es de una jornada compartida: sólo la Coordinación lo pasa a otra jornada.' in pg103.evaluate("() => document.getElementById('aviso').textContent"), 'el cabo de apoyo no mueve un árbol de la compartida: %s' % pg103.evaluate("() => document.getElementById('aviso').textContent"))
    ok(not err103, 'sin errores en consola: %s' % err103[:2])
    ctx103.close()

    # ---------- ctx104: las cifras de Supervisión y de los informes: el % de cada calle, las calles en dos redes, los cabos que trabajaron, la cita de la capa y los porcentajes del reporte ----------
    from pypdf import PdfReader as _Pdf104
    ctx104 = b.new_context(viewport={'width': 1280, 'height': 900}, accept_downloads=True, timezone_id='America/Mexico_City')
    pg104 = ctx104.new_page(); err104 = []
    pg104.on('pageerror', lambda e: err104.append(str(e))); pg104.on('console', lambda m: m.type == 'error' and 'net::' not in m.text and 'Failed to load' not in m.text and err104.append(m.text))
    pg104.goto(BASE); pg104.wait_for_selector('html[data-listo]')
    entrar_como(pg104, 'u-admin-1'); pg104.wait_for_function("() => SRP.sesion && SRP.sesion.usuario")
    # El cálculo, con datos sintéticos: una calle con tramos en dos redes, una compartida y un cabo que sólo fue de apoyo
    u104 = pg104.evaluate("""() => { const I = SRP.indicadores, F = '2026-09-22';
      const arbol = (id, j, cabo, red, extra) => Object.assign({ id, jornada_id: j, cabo_id: cabo, lat: 19.48, lng: -99.18, alcaldia: 'Azcapotzalco', colonia: 'CENTRO', especie_id: 'ESP-0002',
        programa_id: 'p-refor', punto_origen: 'gps', gps_precision_m: 6, fecha_plantacion: F, fecha_registro: F + 'T10:00:00Z', calle_estado: 'ok', calle_llave: 'EJE 4 NORTE', calle: 'Eje 4 Norte',
        vialidad_red: red, calle_atiende: red === 'primaria' ? 'Gobierno de CDMX' : 'Alcaldía Azcapotzalco', calle_version: '1.0.0' }, extra || {});
      const jor = (id, cabo, meta, regs) => ({ id, clave: id, fecha: F, cabo_id: cabo, estatus: 'cerrada', nombre: 'J ' + id, registros: regs,
        dato: { id, fecha: F, cabo_id: cabo, estatus: 'cerrada', programa_id: 'p-refor', arboles_previstos: meta, puntos_revisados: [] } });
      const datos = { cabos: ['u-cabo-1', 'u-cabo-9', 'u-cabo-7'], eliminados: [], ediciones: [], jornadas: [
        // La compartida: la titular es la Coordinación; registran ella y dos cabos de apoyo
        jor('C1', 'u-coord-1', 10, [arbol('a1', 'C1', 'u-cabo-1', 'primaria'), arbol('a2', 'C1', 'u-cabo-1', 'primaria'), arbol('a3', 'C1', 'u-cabo-1', 'primaria'),
          arbol('a4', 'C1', 'u-cabo-9', 'secundaria'), arbol('a5', 'C1', 'u-cabo-9', 'secundaria'), arbol('a6', 'C1', 'u-coord-1', 'secundaria', { calle_llave: 'CALLE 5', calle: 'Calle 5' })]),
        jor('J2', 'u-cabo-9', 2, [arbol('b1', 'J2', 'u-cabo-9', null, { calle_estado: 'lejos', calle_llave: null, calle: null })]),
        // Una jornada cerrada sin árboles: su titular no registró nada
        jor('J3', 'u-cabo-7', 5, [])] };
      const p = I.periodo('rango', F, F), m = I.calcular(datos, p, {}, F), solo = I.calcular(Object.assign({}, datos, { soloDe: 'u-cabo-1', jornadas: [datos.jornadas[0]] }), p, {}, F);
      const lista = r => m.calles.porCalle.filter(x => x.red === r).map(x => [x.calle, x.arboles]);
      return { redes: m.calles.porRed.map(x => [x.red, x.calles, x.arboles]), primaria: lista('primaria'), secundaria: lista('secundaria'),
        cabos: [m.cifras.cabosActivos, m.cifras.cabosAsignados], porCabo: m.porCabo.map(x => [x.cabo_id, x.jornadas, x.arboles, x.ultima]),
        otros: [m.cifras.conOtros, solo.cifras.conOtros, solo.cifras.arboles, solo.cifras.arbolesConMeta, solo.cifras.meta],
        pct: [I.textoPct1(1768, 22100), I.textoPct1(84, 22100), I.textoPct1(7, 22100), I.textoPct1(0, 10), I.textoPct1(1, 21), I.textoPct1(22100, 22100)] }; }""")
    ok(u104['redes'] == [['primaria', 1, 3], ['secundaria', 2, 3]] and u104['primaria'] == [['Eje 4 Norte', 3]] and u104['secundaria'] == [['Eje 4 Norte', 2], ['Calle 5', 1]],
       'una calle con tramos en dos redes va en las dos listas, cada una con sus árboles, y cada lista suma lo que dice su red: %s' % {k: u104[k] for k in ('redes', 'primaria', 'secundaria')})
    ok(u104['cabos'] == [2, 3] and u104['porCabo'] == [['u-cabo-1', 1, 3, '2026-09-22'], ['u-cabo-9', 2, 3, '2026-09-22'], ['u-coord-1', 1, 1, '2026-09-22'], ['u-cabo-7', 0, 0, '2026-09-22']],
       '«cabos que trabajaron» son los cabos con árboles, y las jornadas de cada uno, aquellas donde registró, aunque sea de apoyo: %s' % {k: u104[k] for k in ('cabos', 'porCabo')})
    ok(u104['otros'] == [False, True, 3, 6, 10], 'en Mi avance del cabo de apoyo, lo previsto es de sus jornadas, con todos los que registraron, y se marca: %s' % u104['otros'])
    ok(u104['pct'] == ['8.0 %', '0.4 %', 'menos de 0.1 %', '0.0 %', '4.8 %', '100.0 %'], 'el porcentaje de una calle va con un decimal, y lo que no llega a 0.1 %% lo dice: %s' % u104['pct'])
    # Los porcentajes del reporte de jornada: 21 árboles, 2 especies de 4 y 13 de 1
    r104 = pg104.evaluate("""() => { const regs = []; let n = 0;
      const poner = (especie, k) => { for (let i = 0; i < k; i++) regs.push({ id: 'r' + (++n), especie_otra: especie, cabo_id: 'u-cabo-1', alcaldia: 'Coyoacán', fecha_plantacion: '2026-09-22', punto_origen: 'gps', gps_precision_m: 5 }); };
      poner('Fresno', 4); poner('Jacaranda', 4); for (let e = 1; e <= 13; e++) poner('Especie ' + e, 1);
      const m = SRP.reportes.modelo(regs, {}, '2026-09-22', null);
      return { textos: [...new Set(m.totales.map(t => t.pctTexto))], suma: Math.round(m.totales.reduce((s, t) => s + t.pct, 0) * 10) / 10, nota: m.notaTotales,
        igual: SRP.reportes.modelo(regs.slice(0, 8), {}, '2026-09-22', null).notaTotales }; }""")
    ok(r104['textos'] == ['19.0 %', '4.8 %'] and r104['suma'] == 100.4 and 'Cada porcentaje está redondeado a un decimal; la suma puede diferir de 100 en unas décimas.' in r104['nota']
       and 'redondeado' not in r104['igual'], 'el reporte de jornada da cada porcentaje con un decimal y, cuando no suman 100 justo, lo dice: %s' % r104)
    # Con la demostración, como Dirección, «Todo»: cada calle con su porcentaje y cada lista igual a su renglón
    pg104.evaluate("async () => { await SRP.demo.cargar(); }")
    pg104.evaluate("id => SRP.sesion.iniciar(SRP.ref.usuarioPorId[id])", 'u-dir-1'); pg104.reload(); pg104.wait_for_selector('html[data-listo]'); aceptar_avisos(pg104)
    pg104.evaluate("SRP.app.mostrarVista('supervision')"); pg104.wait_for_function("() => !!document.querySelector('#sup-tipos .chip[data-tipo=todo]')", timeout=20000)
    pg104.evaluate("document.querySelector('#sup-tipos .chip[data-tipo=todo]').click()")
    pg104.wait_for_function("() => SRP.supervision.modelo && SRP.supervision.modelo.periodo.tipo === 'todo' && !!document.querySelector('details[data-seccion=calles]')", timeout=30000)
    CALLES104 = """() => { const m = SRP.supervision.modelo, total = m.cifras.arboles, num = t => Number(t.replace(/,/g, '')), sec = document.querySelector('details[data-seccion=calles]');
      const tablas = [...sec.querySelectorAll('table.sup-tabla')], celdas = tr => [...tr.querySelectorAll('td')].map(td => td.textContent);
      const redes = [...tablas[0].querySelectorAll('tbody tr')].map(celdas).filter(f => f[2] !== '—');
      const listas = tablas.slice(1).map(t => [...t.querySelectorAll('tbody tr')].map(tr => [tr.querySelector('td').firstChild.textContent, num(celdas(tr)[1]), celdas(tr)[2]]));
      const malas = listas.flat().filter(([, n, p]) => p !== SRP.indicadores.textoPct1(n, total));
      const nombres = listas.map(l => new Set(l.map(x => x[0]))), enDos = [...nombres[0] || []].filter(x => nombres.slice(1).some(s => s.has(x))).length;
      return { total, redes: redes.length, listas: listas.length, filas: listas.flat().length, malas: malas.slice(0, 3), nMalas: malas.length,
        suman: redes.map((f, i) => [num(f[3]), (listas[i] || []).reduce((s, x) => s + x[1], 0), num(f[2]), (listas[i] || []).length]),
        redPct: redes.map(f => f[4]), enDos, nota: sec.querySelector('p.nota:last-child').textContent }; }"""
    c104 = pg104.evaluate(CALLES104)
    ok(c104['nMalas'] == 0 and c104['filas'] > 100 and c104['listas'] == c104['redes'] >= 2,
       'Supervisión, «Todo»: cada calle dice su %% del total con un decimal, redondeado por sí solo (%d calles): %s' % (c104['filas'], c104['malas']))
    ok(all(s[0] == s[1] and s[2] == s[3] for s in c104['suman']), 'cada lista de calles suma los árboles y las calles de su red: %s (%d calles en dos redes)' % (c104['suman'], c104['enDos']))
    ok(all(re.fullmatch(r'\d+\.\d %|menos de 0\.1 %', p) for p in c104['redPct']), 'la tabla de las redes, con el mismo decimal: %s' % c104['redPct'])
    cita104 = pg104.evaluate("SRP.calles.CITA")
    ok(cita104 in c104['nota'] and 'Red Nacional de Caminos 2025 (INEGI, SICT, IMT)' in cita104 and 'Portal de Datos Abiertos de la Ciudad de México' in cita104
       and 'esas transformaciones no son del INEGI ni de SEMOVI, ni están respaldadas por ellos' in cita104, 'el pie de «Por calle» lleva la cita completa de la capa')
    # Con «Compartidas»: cuentan los cabos que registraron árboles, y nadie con árboles aparece sin jornadas
    pg104.evaluate("([s, v]) => { const e = document.querySelector(s); e.value = v; e.dispatchEvent(new Event('change', { bubbles: true })); }", ['#sup-compartida', 'si'])
    pg104.wait_for_function("() => SRP.supervision.modelo && SRP.supervision.modelo.filtros.compartida === 'si'", timeout=30000)
    k104 = pg104.evaluate("""async () => { const m = SRP.supervision.modelo, d = await SRP.indicadores.cargar();
      const con = new Set(d.jornadas.filter(j => j.estatus !== 'abierta' && SRP.jornadas.siCompartida(j.dato) === 'si').flatMap(j => j.registros.map(r => r.cabo_id)).filter(id => d.cabos.includes(id)));
      return { activos: m.cifras.cabosActivos, asignados: m.cifras.cabosAsignados, esperados: con.size, sinJornadas: m.porCabo.filter(x => x.arboles && !x.jornadas).map(x => x.nombre),
        cifra: [...document.querySelectorAll('.sup-cifra')].map(x => x.textContent).find(t => t.includes('cabos trabajaron')) }; }""")
    ok(k104['activos'] == k104['esperados'] and k104['activos'] > 0 and not k104['sinJornadas'] and k104['cifra'].startswith('%d de %d' % (k104['activos'], k104['asignados'])),
       'con «Compartidas», «cabos que trabajaron» cuenta a los cabos con árboles en ellas y nadie con árboles queda «sin jornadas»: %s' % k104)
    c104b = pg104.evaluate(CALLES104)
    ok(c104b['nMalas'] == 0 and all(s[0] == s[1] and s[2] == s[3] for s in c104b['suman']), 'con «Compartidas», igual: cada calle con su porcentaje y cada lista suma su red: %s' % c104b['suman'])
    # El informe PDF dice lo mismo que la pantalla
    with pg104.expect_download() as d104: pg104.click('#btn-sup-pdf')
    ruta104 = sal('informe_cifras_104.pdf'); d104.value.save_as(ruta104)
    t104 = ' '.join(' '.join((p.extract_text() or '') for p in _Pdf104(ruta104).pages).split())
    ok('Cabos que trabajaron %d de %d' % (k104['activos'], k104['asignados']) in t104 and 'Red Nacional de Caminos 2025 (INEGI, SICT, IMT)' in t104
       and 'Portal de Datos Abiertos de la Ciudad de México' in t104 and 'esas transformaciones no son del INEGI ni de SEMOVI, ni están respaldadas por ellos' in t104,
       'el informe PDF cuenta los mismos cabos y lleva la cita completa de la capa')
    pc104 = re.findall(r'(\d[\d,]*) (\d+\.\d %|menos de 0\.1 %) (\d[\d,]*)', t104[t104.find('POR RED VIAL'):t104.find('POR ESPECIE')])
    ok(len(pc104) > 10 and all(pg104.evaluate("([n, t]) => SRP.indicadores.textoPct1(n, SRP.supervision.modelo.cifras.arboles) === t", [int(n.replace(',', '')), p]) for n, p, _ in pc104),
       'en el PDF, cada calle con el mismo porcentaje de un decimal (%d renglones revisados)' % len(pc104))
    # Mi avance del cabo de apoyo, con «Compartidas»: sus árboles, y lo previsto de sus jornadas con todos los que registraron
    apoyo104 = pg104.evaluate("""async () => { const a = await SRP.almacen.todos('plantaciones'), j = Object.fromEntries((await SRP.almacen.todos('jornadas')).map(x => [x.id, x]));
      const r = a.find(x => x.estatus === 'activo' && j[x.jornada_id] && j[x.jornada_id].estatus === 'cerrada' && SRP.jornadas.compartida(j[x.jornada_id]) && SRP.ref.usuarioPorId[x.cabo_id].perfil === 'CABO');
      return r && r.cabo_id; }""")
    pg104.evaluate("id => SRP.sesion.iniciar(SRP.ref.usuarioPorId[id])", apoyo104); pg104.reload(); pg104.wait_for_selector('html[data-listo]'); aceptar_avisos(pg104)
    pg104.evaluate("() => document.querySelectorAll('dialog[open]').forEach(d => d.close())")
    pg104.evaluate("SRP.app.mostrarVista('supervision')"); pg104.wait_for_function("() => !!document.querySelector('#sup-tipos .chip[data-tipo=todo]')", timeout=20000)
    pg104.evaluate("document.querySelector('#sup-tipos .chip[data-tipo=todo]').click()")
    pg104.wait_for_function("() => SRP.supervision.modelo && SRP.supervision.modelo.periodo.tipo === 'todo'", timeout=30000)
    pg104.evaluate("([s, v]) => { const e = document.querySelector(s); e.value = v; e.dispatchEvent(new Event('change', { bubbles: true })); }", ['#sup-compartida', 'si'])
    pg104.wait_for_function("() => SRP.supervision.modelo && SRP.supervision.modelo.filtros.compartida === 'si'", timeout=30000)
    a104 = pg104.evaluate("() => document.querySelector('.sup-cifras').textContent")
    ok('árboles suyos' in a104 and 'sus jornadas, con todos los que registraron:' in a104, 'Mi avance del cabo de apoyo dice «árboles suyos» y que lo previsto es de sus jornadas, con todos los que registraron: %s' % a104)
    pg104.evaluate("id => SRP.sesion.iniciar(SRP.ref.usuarioPorId[id])", 'u-admin-1'); pg104.reload(); pg104.wait_for_selector('html[data-listo]')
    pg104.evaluate("SRP.demo.quitar()")
    ok(not err104, 'sin errores en consola: %s' % err104[:2])
    ctx104.close()

    # ---------- ctx105: la compartida en pantalla: la franja de la Coordinación, la ventana «Cabos de apoyo», el siguiente paso y «Terminar mi parte» ----------
    ctx105 = b.new_context(viewport={'width': 390, 'height': 844}, timezone_id='America/Mexico_City')
    pg105 = ctx105.new_page(); err105 = []
    pg105.on('pageerror', lambda e: err105.append(str(e))); pg105.on('console', lambda m: m.type == 'error' and 'net::' not in m.text and 'Failed to load' not in m.text and err105.append(m.text))
    pg105.goto(BASE); pg105.wait_for_selector('html[data-listo]')
    entrar_como(pg105, 'u-admin-1'); pg105.wait_for_function("() => SRP.sesion && SRP.sesion.usuario")
    pg105.evaluate("async () => { await SRP.demo.cargar(); }")
    def como105(uid):
        pg105.evaluate("id => SRP.sesion.iniciar(SRP.ref.usuarioPorId[id])", uid); pg105.reload(); pg105.wait_for_selector('html[data-listo]'); aceptar_avisos(pg105)
        pg105.evaluate("() => document.querySelectorAll('dialog[open]').forEach(d => d.close())")
    # La compartida de hoy de la demostración: la abrió Estela (u-demo-k1), con dos cabos de apoyo
    como105('u-demo-k1')
    jid105 = pg105.evaluate("async () => (await SRP.almacen.todos('jornadas')).find(j => SRP.demo.es(j.id) && j.estatus === 'abierta' && j.cabos_apoyo.length && j.fecha === SRP.util.fechaHoy()).id")
    pg105.evaluate("async id => { SRP.app.mostrarVista('registrar'); SRP.activa.jornada = await SRP.almacen.uno('jornadas', id); await SRP.activa.preparar(); document.querySelectorAll('dialog[open]').forEach(d => d.close()); }", jid105)
    pg105.wait_for_selector('#franja-jornada-texto .franja-jornada-compartida')
    f105 = pg105.evaluate("""async id => { const j = await SRP.almacen.uno('jornadas', id), e = document.querySelector('#franja-jornada-texto .franja-jornada-compartida');
      const r = e.getBoundingClientRect(), b = e.querySelector('button[data-apoyos]');
      return { texto: e.textContent, esperado: SRP.activa.textoCompartida(j), visible: r.height > 0 && getComputedStyle(e).display !== 'none', boton: !!b, alto: b ? Math.round(b.getBoundingClientRect().height) : 0,
        detalle: document.getElementById('franja-jornada').dataset.detalle, datos: document.querySelector('#franja-jornada-texto .franja-jornada-datos').textContent }; }""", jid105)
    ok(re.fullmatch(r'Compartida · \d+ cabos? registrando(, \d+ (terminó|terminaron))?', f105['texto']) and f105['texto'] == f105['esperado'] and f105['visible'] and f105['boton'] and f105['alto'] >= 48
       and f105['detalle'] == 'cerrado' and 'compartida' not in f105['datos'],
       'la franja de la Coordinación dice cómo van sus cabos de apoyo, a la vista en el teléfono aun con el detalle cerrado, y se toca: %s' % f105)
    # Al tocarla se abre «Cabos de apoyo»: con 10 cabos o menos, sin buscador; instrucciones abiertas la primera vez y «Guardar» fijo al pie
    pg105.click('#franja-jornada-texto button[data-apoyos]'); pg105.wait_for_selector('#dlg-apoyos[open]')
    pg105.wait_for_function("() => document.querySelectorAll('#apoyos-cabos .chip[data-id]').length > 0")
    v105 = pg105.evaluate("""async id => { const d = document.getElementById('dlg-apoyos'), g = document.getElementById('btn-apoyos-guardar').getBoundingClientRect();
      const regs = (await SRP.almacen.porIndice('plantaciones', 'jornada_id', id)).filter(r => r.estatus === 'activo'), cuenta = {};
      regs.forEach(r => { cuenta[r.cabo_id] = (cuenta[r.cabo_id] || 0) + 1; });
      const hoy = SRP.util.fechaHoy(), otras = new Set();
      (await SRP.almacen.todos('jornadas')).filter(j => j.id !== id && j.estatus === 'abierta' && j.fecha === hoy).forEach(j => [j.relevo_id || j.cabo_id].concat(SRP.permisos.vigentes(j)).forEach(x => otras.add(x)));
      const filas = [...document.querySelectorAll('#apoyos-cabos .chip[data-id]')].map(c => [c.dataset.id, c.textContent]);
      const malArboles = filas.filter(([i, t]) => cuenta[i] ? !t.includes('· ' + cuenta[i] + (cuenta[i] === 1 ? ' árbol' : ' árboles')) : /· \\d+ árbol/.test(t)).map(f => f[0]);
      const malOtras = filas.filter(([i, t]) => otras.has(i) !== t.includes('· tiene otra jornada abierta')).map(f => f[0]);
      return { n: filas.length, buscar: !document.getElementById('apoyos-caja-buscar').hidden, instrucciones: document.getElementById('apoyos-instrucciones').open,
        pie: !!document.getElementById('btn-apoyos-guardar').closest('.dialogo-pie'), guardarVisible: g.bottom <= window.innerHeight && g.top >= 0, malArboles, malOtras,
        conArboles: filas.filter(([i]) => cuenta[i]).length, conOtras: filas.filter(([i]) => otras.has(i)).length }; }""", jid105)
    ok(2 <= v105['n'] <= 10 and not v105['buscar'] and v105['instrucciones'] and v105['pie'] and v105['guardarVisible'],
       'con %d cabos, «Cabos de apoyo» va sin buscador, con las instrucciones abiertas la primera vez y «Guardar» fijo al pie, a la vista sin desplazarse' % v105['n'])
    ok(not v105['malArboles'] and not v105['malOtras'] and v105['conArboles'] >= 2 and v105['conOtras'] >= 1,
       'cada cabo dice cuántos árboles lleva en la jornada y si hoy tiene otra jornada abierta (%d con árboles, %d con otra): %s' % (v105['conArboles'], v105['conOtras'], v105['malArboles'] + v105['malOtras']))
    # Marcado: fondo azul claro, borde azul de 2 px y la palomita; sin marcar, sin palomita
    m105 = pg105.evaluate("""() => { const s = c => { const g = getComputedStyle(c); return [g.backgroundColor, g.borderTopWidth, g.borderTopColor, getComputedStyle(c.querySelector('svg')).visibility]; };
      return { si: s(document.querySelector('#apoyos-cabos .chip[aria-pressed="true"]')), no: s(document.querySelector('#apoyos-cabos .chip[aria-pressed="false"]')) }; }""")
    ok(m105['si'] == ['rgb(231, 240, 250)', '2px', 'rgb(27, 95, 170)', 'visible'] and m105['no'][3] == 'hidden' and m105['no'][0] != m105['si'][0],
       'un cabo marcado tiene fondo azul claro, borde azul de 2 px y palomita, y ya no parece un botón: %s' % m105)
    # Con más de 10 cabos en la institución sale el buscador; la segunda vez, las instrucciones van plegadas
    pg105.click('#btn-apoyos-cerrar'); pg105.wait_for_function("() => !document.getElementById('dlg-apoyos').open")
    pg105.evaluate("""() => { ['Úrsula Ávila Prueba', 'Óscar Núñez Prueba', 'Iñaki Peña Prueba', 'Zoe Ruiz Prueba'].forEach((n, i) => {
      const u = { id: 'u-105-' + i, nombre_completo: n, perfil: 'CABO', activo: true, organizacion_id: 'o-sedema' }; SRP.ref.usuarios.push(u); SRP.ref.usuarioPorId[u.id] = u; }); }""")
    pg105.click('#franja-jornada-texto button[data-apoyos]'); pg105.wait_for_selector('#dlg-apoyos[open]')
    pg105.wait_for_function("() => document.querySelectorAll('#apoyos-cabos .chip[data-id]').length > 10")
    ok(pg105.evaluate("!document.getElementById('apoyos-caja-buscar').hidden && !document.getElementById('apoyos-instrucciones').open && document.getElementById('apoyos-buscar').value === ''"),
       'con más de 10 cabos sale el buscador; la segunda vez, las instrucciones van plegadas')
    # El buscador: con o sin acentos; sin coincidencias, lo dice
    nombre105 = 'Óscar'
    pg105.fill('#apoyos-buscar', nombre105.lower().replace('í', 'i').replace('á', 'a').replace('é', 'e').replace('ó', 'o').replace('ú', 'u'))
    b105 = pg105.evaluate("() => [...document.querySelectorAll('#apoyos-cabos .chip[data-id]')].filter(c => !c.hidden).map(c => c.textContent)")
    pg105.fill('#apoyos-buscar', 'zzzz')
    z105 = pg105.evaluate("() => [[...document.querySelectorAll('#apoyos-cabos .chip[data-id]')].filter(c => !c.hidden).length, !document.getElementById('apoyos-sin-resultados').hidden]")
    ok(len(b105) == 1 and nombre105 in b105[0] and z105 == [0, True],
       'el buscador deja a la vista los cabos con ese nombre, sin importar acentos («oscar» halla a Óscar), y sin coincidencias dice «Ningún cabo con ese nombre.»: %s' % b105[:3])
    pg105.click('#btn-apoyos-cerrar'); pg105.wait_for_function("() => !document.getElementById('dlg-apoyos').open")
    # El cabo de apoyo: en la ficha tiene «Registrar árbol», como el titular, aunque su jornada activa sea otra (en la
    # prueba en campo del 19-11-2026 no lo tenía y no hallaba cómo registrar); «Terminar mi parte» dice lo que de verdad pasa
    como105('u-demo-c3')
    pg105.evaluate("async id => { SRP.activa.jornada = null; SRP.app.mostrarVista('jornadas'); await SRP.jornadas.abrir(id); }", jid105)
    pg105.wait_for_function("() => !document.getElementById('btn-jornada-faltante').hidden", timeout=20000)
    f105 = pg105.evaluate("() => [document.getElementById('btn-jornada-faltante').textContent.trim(), document.getElementById('jornada-siguiente').hidden]")
    ok(f105 == ['Registrar árbol', True], 'en una compartida, el cabo de apoyo tiene «Registrar árbol» en la ficha, como el titular: %s' % f105)
    pg105.click('#btn-jornada-faltante'); pg105.wait_for_timeout(700)
    r105 = pg105.evaluate("() => [SRP.app.vista, SRP.activa.jornada && SRP.activa.jornada.id]")
    ok(r105 == ['registrar', jid105], '«Registrar árbol» lo lleva a Nuevo registro con la compartida como jornada activa: %s' % r105)
    # En su lista de Jornadas, la compartida donde es cabo de apoyo va en otro color y dice qué es
    ASIGNADAS105 = """async () => { SRP.app.mostrarVista('jornadas'); SRP.jornadas.aplicarAtajo('todas'); await SRP.jornadas.pintarLista();
      return [...document.querySelectorAll('#lista-jornadas li[data-asignada]')].map(li => [li.dataset.asignada, (SRP.jornadas.lista.find(x => x.clave === li.dataset.clave) || {}).id,
        li.querySelector('.insignia-asignada').textContent, getComputedStyle(li.querySelector('.jornada-boton')).borderLeftWidth,
        li.querySelector('.jornada-boton').getAttribute('aria-label').split('. ')[0]]); }"""
    a105 = pg105.evaluate(ASIGNADAS105)
    ok(a105 == [['compartida', jid105, 'Compartida: usted es cabo de apoyo', '6px', 'Compartida: usted es cabo de apoyo']],
       'en la lista de Jornadas, la compartida donde es cabo de apoyo va con franja de color y dice «Compartida: usted es cabo de apoyo»: %s' % a105)
    pg105.evaluate("async id => { SRP.app.mostrarVista('registrar'); SRP.activa.jornada = await SRP.almacen.uno('jornadas', id); await SRP.activa.preparar(); SRP.activa.terminarParte(); }", jid105)
    pg105.wait_for_selector('#dlg-confirmar[open]')
    t105 = pg105.evaluate("document.getElementById('dlg-confirmar').innerText")
    pg105.click('#btn-confirmar-no'); pg105.wait_for_function("() => !document.getElementById('dlg-confirmar').open")
    ok('Ya no podrá registrar en ella; la seguirá viendo en Jornadas.' in t105 and 'sale de su lista' not in t105, '«Terminar mi parte» dice que ya no podrá registrar y que la seguirá viendo en Jornadas')
    # La del relevo de hoy, marcada para quien la recibió; la Coordinación que abrió la compartida no ve nada marcado
    como105('u-demo-c1')
    m105 = [[x[0], x[2]] for x in pg105.evaluate(ASIGNADAS105)]
    como105('u-demo-k1')
    k105 = pg105.evaluate(ASIGNADAS105)
    ok(m105 == [['relevo', 'Relevo: ahora registra usted']] and k105 == [],
       'la jornada que recibió en relevo va marcada «Relevo: ahora registra usted»; la Coordinación no ve marcada la compartida que abrió: %s' % [m105, k105])
    # Quien sólo la mira lee en el siguiente paso quiénes registran
    como105('u-admin-1')
    pg105.evaluate("async id => { SRP.app.mostrarVista('jornadas'); await SRP.jornadas.abrir(id); }", jid105)
    pg105.wait_for_function("() => !document.getElementById('jornada-siguiente').hidden && document.getElementById('jornada-siguiente').textContent.length > 0", timeout=20000)
    s105 = pg105.evaluate("document.getElementById('jornada-siguiente').textContent")
    ok(re.fullmatch(r'Siguiente: registrar (los árboles que faltan|el primer árbol)( \(\d+ de \d+\))?; los registran la Coordinación y sus cabos de apoyo\.', s105) is not None,
       'en una compartida, quien sólo la mira lee que registran la Coordinación y sus cabos de apoyo, no «(lo hace el cabo)»: %s' % s105)
    # El aviso de posible duplicado al guardar es de la misma especie, como en la revisión de la jornada (prueba en campo
    # del 19-11-2026: avisaba entre especies distintas plantadas a pocos metros)
    d105 = pg105.evaluate("""async () => {
      const j = (await SRP.almacen.todos('jornadas')).find(x => SRP.demo.es(x.id) && x.estatus === 'abierta');
      SRP.activa.jornada = j; SRP.formulario.estado.editando = null; SRP.formulario.estado.sustitucion = null;
      const regs = await SRP.activa.registrosDe(j), r = regs.find(x => x.especie_id), usadas = new Set(regs.map(x => x.especie_id));
      const otra = (await SRP.almacen.todos('especies')).find(e => !usadas.has(e.id));
      const dup = async (especie_id) => (await SRP.formulario.avisos({ punto_origen: 'manual', lat: r.lat, lng: r.lng, especie_id, especie_otra: '' }))
        .filter(a => a.tipo === 'duplicado').length;
      return [await dup(r.especie_id), await dup(otra.id)]; }""")
    ok(d105 == [1, 0], 'al guardar, el posible duplicado es de la misma especie: otra especie en el mismo punto no avisa: %s' % d105)
    pg105.evaluate("SRP.demo.quitar()")
    ok(not err105, 'sin errores en consola: %s' % err105[:2])
    ctx105.close()

    # ---------- ctx106: «Ayuda y manual»: el manual en PDF de esta versión para todas las cuentas, el de la Administración sólo para ella, y el correo para fallas o mantenimiento (D362) ----------
    ctx106 = b.new_context(viewport={'width': 390, 'height': 844}, accept_downloads=True, timezone_id='America/Mexico_City')
    pg106 = ctx106.new_page(); err106 = []
    pg106.on('pageerror', lambda e: err106.append(str(e))); pg106.on('console', lambda m: m.type == 'error' and 'net::' not in m.text and 'Failed to load' not in m.text and err106.append(m.text))
    pg106.goto(BASE); pg106.wait_for_selector('html[data-listo]')
    entrar_como(pg106, 'u-cabo-1'); pg106.wait_for_function("() => SRP.sesion && SRP.sesion.usuario"); aceptar_avisos(pg106)
    pg106.evaluate("() => document.querySelectorAll('dialog[open]').forEach(d => d.close())")
    from urllib.parse import quote
    manual106 = lambda nombre: open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'docs', 'manual', nombre), 'rb').read()
    estado106 = lambda: pg106.evaluate("() => { const e = document.getElementById('ayuda-estado'); return { visible: !e.hidden, texto: e.textContent, tipo: e.dataset.tipo }; }")
    # El cabo: en el menú de su cuenta, «Ayuda y manual»; la ventana trae sólo el manual del personal
    pg106.click('#btn-cuenta'); pg106.wait_for_selector('#menu-cuenta:not([hidden])')
    m106 = pg106.evaluate("() => { const b = document.getElementById('btn-ayuda'), r = b.getBoundingClientRect(); return { texto: b.textContent.trim(), visible: r.height > 0, icono: !!b.querySelector('svg') }; }")
    pg106.click('#btn-ayuda'); pg106.wait_for_selector('#dlg-ayuda[open]')
    a106 = pg106.evaluate("""() => ({ menu: document.getElementById('menu-cuenta').hidden, personal: !document.getElementById('btn-manual-personal').hidden,
      admin: !document.getElementById('btn-manual-administracion').hidden, contacto: !document.getElementById('ayuda-contacto').hidden,
      version: document.getElementById('ayuda-version').textContent, esperada: SRP.CONFIG.VERSION, correo: SRP.CONFIG.AYUDA.CORREO,
      estado: document.getElementById('ayuda-estado').hidden })""")
    ok(m106['texto'] == 'Ayuda y manual' and m106['visible'] and m106['icono'] and a106['menu'] and a106['personal'] and not a106['admin']
       and a106['version'] == a106['esperada'] and a106['correo'] == 'soporte.sedema.cdmx@gmail.com' and a106['contacto'] and a106['estado'],
       'el cabo abre «Ayuda y manual» desde el menú de su cuenta: el manual del personal, de esta versión, sin el de la Administración; con el correo de soporte de la configuración: %s %s' % (m106, a106))
    with pg106.expect_download() as d106: pg106.click('#btn-manual-personal')
    datos106 = open(d106.value.path(), 'rb').read()
    pg106.wait_for_function("() => !document.getElementById('ayuda-estado').hidden && !document.getElementById('btn-manual-personal').disabled")
    e106 = estado106()
    ok(d106.value.suggested_filename == 'Manual-Personal-SRP-%s.pdf' % a106['esperada'] and datos106[:5] == b'%PDF-' and datos106 == manual106('Manual-Personal-SRP.pdf')
       and e106['tipo'] == 'exito' and e106['texto'] == 'Manual descargado: %s.' % d106.value.suggested_filename,
       'el manual se descarga con la versión en el nombre, es el PDF del proyecto y la ventana dice que se descargó: %s · %s · %d bytes' % (d106.value.suggested_filename, e106, len(datos106)))
    # El correo, cuando la configuración lo trae: con su enlace para escribir (el asunto dice la versión) y «Copiar el correo»
    pg106.evaluate("() => { document.getElementById('dlg-ayuda').close(); SRP.CONFIG.AYUDA.CORREO = 'soporte.srp@ejemplo.local'; SRP.ayuda.abrir(); }")
    c106 = pg106.evaluate("""() => { const a = document.getElementById('ayuda-correo'), r = a.getBoundingClientRect();
      return { visible: !document.getElementById('ayuda-contacto').hidden && r.height > 0, texto: a.textContent, href: a.getAttribute('href'), estado: document.getElementById('ayuda-estado').hidden }; }""")
    ok(c106['visible'] and c106['texto'] == 'soporte.srp@ejemplo.local' and c106['href'] == 'mailto:soporte.srp@ejemplo.local?subject=' + quote('Sistema de Registro de Plantaciones, versión ' + a106['esperada'], safe='')
       and c106['estado'],
       'con el correo en la configuración, la ventana lo muestra con su enlace para escribir y la versión en el asunto; al abrirla otra vez, el mensaje anterior ya no está: %s' % c106)
    if MOTOR == 'chromium': ctx106.grant_permissions(['clipboard-read', 'clipboard-write'])
    pg106.click('#btn-ayuda-copiar'); pg106.wait_for_function("() => !document.getElementById('ayuda-estado').hidden")
    k106 = pg106.evaluate("async () => { let leido = null; try { leido = await navigator.clipboard.readText(); } catch (e) {} return { texto: document.getElementById('ayuda-estado').textContent, leido }; }")
    ok((k106['texto'] == 'Correo copiado: soporte.srp@ejemplo.local.' and k106['leido'] == 'soporte.srp@ejemplo.local') if MOTOR == 'chromium'
       else k106['texto'] in ('Correo copiado: soporte.srp@ejemplo.local.', 'No se pudo copiar. Mantenga el dedo sobre el correo para seleccionarlo.'),
       '«Copiar el correo» lo deja en el portapapeles: %s' % k106)
    # La Administración global: la tarjeta de Configuración abre la misma ventana, con los dos manuales
    pg106.evaluate("id => { document.getElementById('dlg-ayuda').close(); SRP.sesion.iniciar(SRP.ref.usuarioPorId[id]); }", 'u-admin-1')
    pg106.reload(); pg106.wait_for_selector('html[data-listo]'); aceptar_avisos(pg106)
    pg106.evaluate("() => { document.querySelectorAll('dialog[open]').forEach(d => d.close()); SRP.app.mostrarVista('configuracion'); }")
    t106 = pg106.evaluate("() => { const t = document.querySelector('#cfg-tarjetas [data-abrir=\"ayuda\"]'), r = t.getBoundingClientRect(); return { titulo: t.querySelector('.cfg-titulo').textContent, visible: r.height > 0, icono: !!t.querySelector('.cfg-icono svg') }; }")
    pg106.click('#cfg-tarjetas [data-abrir="ayuda"]'); pg106.wait_for_selector('#dlg-ayuda[open]')
    v106 = pg106.evaluate("() => ({ vista: SRP.app.vista, personal: !document.getElementById('btn-manual-personal').hidden, admin: !document.getElementById('btn-manual-administracion').hidden, contacto: !document.getElementById('ayuda-contacto').hidden })")
    ok(t106['titulo'] == 'Ayuda y manuales' and t106['visible'] and t106['icono'] and v106 == {'vista': 'configuracion', 'personal': True, 'admin': True, 'contacto': True},
       'la Administración global abre la ayuda desde su tarjeta de Configuración, sin salir de ahí, con los dos manuales: %s %s' % (t106, v106))
    # Sin señal y sin haberlo bajado antes, la ventana dice que hace falta señal y el botón vuelve a quedar listo
    ctx106.set_offline(True)
    pg106.click('#btn-manual-administracion')
    pg106.wait_for_function("() => !document.getElementById('ayuda-estado').hidden && !document.getElementById('btn-manual-administracion').disabled")
    s106 = estado106()
    ctx106.set_offline(False)
    ok(s106['tipo'] == 'alerta' and s106['texto'] == 'No se pudo descargar el manual. La primera vez necesita señal: inténtelo de nuevo cuando la tenga.',
       'sin señal, el manual que no se ha bajado no se descarga y la ventana lo dice: %s' % s106)
    with pg106.expect_download() as d106b: pg106.click('#btn-manual-administracion')
    datos106b = open(d106b.value.path(), 'rb').read()
    ok(d106b.value.suggested_filename == 'Manual-Administracion-SRP-%s.pdf' % a106['esperada'] and datos106b == manual106('Manual-Administracion-SRP.pdf'),
       'con señal, el manual de la Administración se descarga: %s · %d bytes' % (d106b.value.suggested_filename, len(datos106b)))
    ok(not err106, 'sin errores en consola: %s' % err106[:2])
    ctx106.close()

    # ---------- ctx107: reportes de campo del 15-12-2026: el acercamiento del mapa, el punto del GPS siempre a la vista, la ubicación aproximada y la especie escrita primero ----------
    ctx107 = b.new_context(viewport={'width': 390, 'height': 844}, permissions=['geolocation'], geolocation={'latitude': 19.4326, 'longitude': -99.1332, 'accuracy': 60}, timezone_id='America/Mexico_City')
    pg107 = ctx107.new_page(); err107 = []
    pg107.on('pageerror', lambda e: err107.append(str(e))); pg107.on('console', lambda m: m.type == 'error' and 'net::' not in m.text and 'Failed to load' not in m.text and err107.append(m.text))
    pg107.goto(BASE); pg107.wait_for_selector('html[data-listo]')
    # «Mostrar contraseña» al entrar: en campo se falló cuatro veces sin ver qué se escribía. Una casilla que siempre empieza sin marcar
    CLAVE107 = "() => { const c = document.getElementById('acceso-clave'), b = document.getElementById('chk-acceso-mostrar'); return [c.type, b.labels[0].innerText.trim(), b.checked, c.value]; }"
    pg107.fill('#acceso-clave', 'Hola 107'); k107 = [pg107.evaluate(CLAVE107)]
    pg107.click('.acceso-ver >> text=Mostrar contraseña'); k107.append(pg107.evaluate(CLAVE107)); alto107 = pg107.evaluate("() => document.getElementById('chk-acceso-mostrar').labels[0].getBoundingClientRect().height")
    pg107.focus('#chk-acceso-mostrar'); pg107.keyboard.press('Space'); k107.append(pg107.evaluate(CLAVE107)); pg107.keyboard.press('Space')
    ok(k107 == [['password', 'Mostrar contraseña', False, 'Hola 107'], ['text', 'Mostrar contraseña', True, 'Hola 107'], ['password', 'Mostrar contraseña', False, 'Hola 107']] and alto107 >= 44,
       '«Mostrar contraseña», tocando el texto o con la barra espaciadora, deja ver lo escrito y lo vuelve a ocultar, sin borrarlo: %s, %s px' % (k107, alto107))
    # La entrada (D365): la meta, la ventana y a dónde escribir, sin desbordar en teléfono ni en computadora; en computadora, dos mitades
    ENTRADA107 = """() => { const r = s => document.querySelector(s).getBoundingClientRect(), v = r('.acceso-ventana'), f = r('.acceso-frase'), e = r('#form-acceso [type=submit]');
      return { frase: document.querySelector('.acceso-frase').textContent, paso: document.getElementById('acceso-paso').textContent, desborda: document.documentElement.scrollWidth > innerWidth,
        arriba: f.bottom <= v.top, alLado: f.right <= v.left, entrar: e.bottom <= innerHeight, imagen: document.querySelector('.acceso-ciudad').naturalWidth > 0,
        correo: document.getElementById('acceso-correo-ayuda').textContent, enlace: document.getElementById('acceso-correo-ayuda').href.startsWith('mailto:' + SRP.CONFIG.AYUDA.CORREO + '?subject=No%20puedo%20entrar'), boton: document.getElementById('btn-acceso-copiar').offsetHeight > 0 }; }"""
    e107 = [pg107.evaluate(ENTRADA107)]
    for ancho, alto in ((360, 640), (820, 1180), (1280, 640)):
        pg107.set_viewport_size({'width': ancho, 'height': alto}); pg107.wait_for_timeout(150); e107.append(pg107.evaluate(ENTRADA107))
    pg107.set_viewport_size({'width': 390, 'height': 844})
    ok(all(x['frase'] == 'Un millón de árboles para 2030' and x['paso'] == 'Iniciar sesión' and not x['desborda'] and x['entrar'] and x['imagen'] and x['correo'] == 'soporte.sedema.cdmx@gmail.com' and x['enlace'] and x['boton'] for x in e107)
       and all(x['arriba'] for x in e107[:3]) and e107[3]['alLado'],
       'la entrada lleva la meta, la ventana con «Entrar» a la vista y el correo de «¿No puede entrar?», sin desbordar en cuatro tamaños; en computadora, lado a lado: %s' % e107)
    c107 = pg107.evaluate("""async () => { let copiado = null; const antes = navigator.clipboard.writeText;
      navigator.clipboard.writeText = async t => { copiado = t; }; document.getElementById('btn-acceso-copiar').click(); await new Promise(r => setTimeout(r, 100)); const bien = document.getElementById('aviso').textContent;
      navigator.clipboard.writeText = async () => { throw new Error('no'); }; document.getElementById('btn-acceso-copiar').click(); await new Promise(r => setTimeout(r, 100)); const mal = document.getElementById('aviso').textContent;
      navigator.clipboard.writeText = antes; return [copiado, bien, mal]; }""")
    ok(c107[0] == 'soporte.sedema.cdmx@gmail.com' and 'Correo copiado' in c107[1] and 'No se pudo copiar' in c107[2], '«Copiar correo» lo copia y lo dice; si el navegador no deja, dice cómo: %s' % c107)
    entrar_como(pg107, 'u-cabo-1'); pg107.wait_for_function("() => SRP.sesion && SRP.sesion.usuario"); aceptar_avisos(pg107)
    pg107.evaluate("() => { document.querySelectorAll('dialog[open]').forEach(d => d.close()); SRP.app.mostrarVista('registrar'); }"); pg107.wait_for_timeout(400)
    if pg107.is_hidden('#panel-iniciar-jornada'):
        pg107.click('#btn-jornada-cambiar'); pg107.wait_for_timeout(200); pg107.click('#btn-cambiar-nueva'); pg107.wait_for_timeout(300)
    pg107.fill('#ini-nombre', 'Jornada de campo 107'); pg107.click('#btn-ini-hoy'); pg107.select_option('#ini-programa', 'p-refor'); pg107.fill('#ini-meta', '5')
    pg107.click('#btn-ini-detectar'); pg107.wait_for_timeout(700)
    ok('aproximada' not in pg107.inner_text('#ini-detectado') + pg107.inner_text('#panel-iniciar-jornada'), 'con ±60 m la jornada se ubica sin hablar de ubicación aproximada')
    pg107.click('#btn-iniciar-jornada'); pg107.wait_for_timeout(700); aceptar_avisos(pg107)
    # Dos toques en «Cambiar de jornada» con el teléfono lento: el segundo no vuelve a abrir la ventana sobre lo que ya se eligió
    pg107.evaluate("""() => { const A = SRP.activa, antes = A.abiertas; let n = 0; window.antes107 = antes;
      A.abiertas = async () => { await new Promise(r => setTimeout(r, n++ ? 900 : 100)); return antes.call(A); };
      const b = document.getElementById('btn-jornada-cambiar'); b.click(); b.click(); }""")
    pg107.wait_for_selector('#dlg-cambiar-jornada[open]'); pg107.click('#btn-cambiar-nueva'); pg107.wait_for_timeout(1300)
    t107 = pg107.evaluate("() => { SRP.activa.abiertas = window.antes107; return [document.getElementById('dlg-cambiar-jornada').open, document.getElementById('panel-iniciar-jornada').hidden]; }")
    ok(t107 == [False, False], 'dos toques en «Cambiar de jornada» abren la ventana una sola vez: %s' % t107)
    pg107.evaluate("() => document.querySelectorAll('dialog[open]').forEach(d => d.close())"); pg107.click('#btn-iniciar-cancelar'); pg107.wait_for_timeout(500)
    # Dos árboles a 3 m se distinguen en el mapa: se acerca hasta 22 y la imagen se amplía cuando el proveedor ya no trae más cerca
    z107 = pg107.evaluate("""() => { const m = SRP.mapa.mapa, C = SRP.CONFIG.MAPA; m.setView([19.4326, -99.1332], 30, { animate: false });
      const a = m.latLngToContainerPoint([19.4326, -99.1332]), b = m.latLngToContainerPoint([19.4326 + 3 / 111320, -99.1332]), nativos = [];
      m.eachLayer(l => { if (l instanceof L.TileLayer) nativos.push(l.options.maxNativeZoom, l.options.maxZoom); });
      return { zoom: m.getZoom(), px3m: Math.round(Math.abs(a.y - b.y)), nativos, topes: [C.ZOOM_NATIVO, C.GOOGLE.ZOOM_NATIVO, C.ZOOM_MAX] }; }""")
    ok(z107['zoom'] == 22 and z107['px3m'] >= 70 and z107['topes'] == [19, 21, 22] and z107['nativos'] and all(x in (19, 21, 22) for x in z107['nativos']),
       'el mapa se acerca hasta 22: dos árboles a 3 m quedan a %s puntos de la pantalla: %s' % (z107['px3m'], z107))
    VIS107 = """() => { const m = SRP.mapa, q = m.lat === null ? null : m.mapa.latLngToContainerPoint([m.lat, m.lng]), t = m.mapa.getSize();
      return { precision: m.lat === null ? null : m.precision, zoom: m.mapa.getZoom(), aLaVista: !!q && q.x >= 0 && q.y >= 0 && q.x <= t.x && q.y <= t.y, texto: document.getElementById('mapa-estado').textContent }; }"""
    leer107 = lambda lat, lng, ac, ms=900: (ctx107.set_geolocation({'latitude': lat, 'longitude': lng, 'accuracy': ac}), pg107.wait_for_timeout(ms), pg107.evaluate(VIS107))[2]
    pg107.evaluate("() => { SRP.mapa.limpiar(); SRP.mapa.mapa.setView([19.40, -99.15], 13, { animate: false }); }")
    pg107.click('#btn-ubicacion'); pg107.wait_for_timeout(900); g107 = [pg107.evaluate(VIS107)]
    # La segunda lectura cae 130 m al norte: antes el punto quedaba fuera del mapa
    g107.append(leer107(19.4326 + 130 / 111320, -99.1332, 25))
    ok([x['precision'] for x in g107] == [60, 25] and all(x['aLaVista'] for x in g107) and [x['zoom'] for x in g107] == [17, 19], 'cada lectura mejor del GPS deja el punto a la vista, y con una que sirve el mapa se acerca: %s' % [{k: x[k] for k in ('precision', 'zoom', 'aLaVista')} for x in g107])
    # Si la persona acercó más, se respeta; si arrastró el mapa, no se le mueve
    pg107.evaluate("() => SRP.mapa.mapa.setZoom(21, { animate: false })")
    c107 = leer107(19.4326, -99.1332, 9)
    ok(c107['precision'] == 9 and c107['zoom'] == 21 and c107['aLaVista'], 'si acercó el mapa mientras llega el GPS, se queda su acercamiento y el punto sigue a la vista: %s' % {k: c107[k] for k in ('precision', 'zoom', 'aLaVista')})
    ctx107.set_geolocation({'latitude': 19.4326, 'longitude': -99.1332, 'accuracy': 60}); pg107.click('#btn-ubicacion'); pg107.wait_for_timeout(900)
    a107 = pg107.evaluate("() => { const m = SRP.mapa.mapa; m.fire('dragstart'); m.panBy([0, -120], { animate: false }); const c = m.getCenter(); return [c.lat, c.lng]; }")
    d107 = leer107(19.4326 + 40 / 111320, -99.1332, 9); b107 = pg107.evaluate("() => { const c = SRP.mapa.mapa.getCenter(); return [c.lat, c.lng]; }")
    ok(a107 == b107 and d107['precision'] == 9, 'si arrastró el mapa, la lectura siguiente mueve el punto pero no el mapa')
    # El teléfono que sólo da la ubicación aproximada (±2 km): no se pone el árbol ahí; se dice cómo dar la precisa, y con el GPS entra solo
    ctx107.set_geolocation({'latitude': 19.4400, 'longitude': -99.1400, 'accuracy': 2000})
    pg107.evaluate("() => { SRP.mapa.limpiar(); SRP.CONFIG.MAPA.GPS_AFINAR_MS = 2500; }"); pg107.click('#btn-ubicacion'); pg107.wait_for_timeout(900)
    x107 = pg107.evaluate(VIS107); pg107.wait_for_function("() => SRP.mapa.vigilancia == null", timeout=15000); y107 = pg107.evaluate(VIS107)
    ok(x107['precision'] is None and 'aproximada (±2,000 m)' in x107['texto'] and y107['precision'] is None and 'la ubicación precisa' in y107['texto'] and 'toque el mapa' in y107['texto'],
       'con la ubicación aproximada del teléfono el árbol no se coloca, y se dice qué hacer: %s' % y107['texto'])
    pg107.evaluate("() => { SRP.CONFIG.MAPA.GPS_AFINAR_MS = 30000; }"); pg107.click('#btn-ubicacion'); pg107.wait_for_timeout(600)
    h107 = leer107(19.4327, -99.1333, 8)
    ok(h107['precision'] == 8 and h107['aLaVista'], 'y en cuanto llega una lectura buena, el punto se coloca')
    # La especie que se llama como lo escrito sale primero, aunque otra lo tenga entre sus otros nombres
    e107 = pg107.evaluate("""() => { const f = SRP.formulario, i = f.el('campo-especie'), ver = q => { i.value = q; f.estado.especieId = null; f.filtrarEspecies();
        return [...f.el('lista-especies').querySelectorAll('[role="option"]')].map(o => o.textContent.trim()); };
      const r = { vaca: ver('pata de vaca'), pata: ver('PATA'), fresno: ver('fresno'), cientifico: ver('bauhinia'), todas: ver('').length }; f.cerrarCombo(); i.value = ''; return r; }""")
    ok(len(e107['vaca']) >= 2 and e107['vaca'][0].startswith('Pata de vaca') and e107['pata'][0].startswith('Pata de vaca') and e107['fresno'] and e107['fresno'][0].startswith('Fresno')
       and e107['cientifico'] and 'Bauhinia' in e107['cientifico'][0] and e107['todas'] > 50,
       'al buscar una especie sale primero la que se llama así: %s' % {k: (v[:3] if isinstance(v, list) else v) for k, v in e107.items()})
    # Al salir, la entrada vuelve con la contraseña oculta aunque se haya dejado a la vista
    pg107.evaluate("() => { document.querySelectorAll('dialog[open]').forEach(d => d.close()); SRP.sesion.cerrar(); SRP.app.mostrarAcceso(); }"); pg107.wait_for_timeout(300)
    s107 = pg107.evaluate(CLAVE107)
    ok(s107 == ['password', 'Mostrar contraseña', False, ''], 'al volver a la entrada la contraseña empieza oculta y vacía: %s' % s107)
    ok(not err107, 'sin errores en consola: %s' % err107[:2])
    ctx107.close()

    # ---------- ctx108: el correo de las cuentas (D368): apagado no se ve nada; encendido, «¿Olvidó su contraseña?» y «Tengo un código» contra un servidor simulado con el contrato del SIA ----------
    err108 = []
    def abrir108(encendido, ancla=''):
        ctx = b.new_context(viewport={'width': 360, 'height': 740}, service_workers='block', timezone_id='America/Mexico_City')
        ctx.route('**/js/config.js*', config108(encendido)); ctx.route('**/srp/api/**', api108); ctx.clock.install()
        p = ctx.new_page(); p.on('pageerror', lambda e: err108.append(str(e))); p.goto(BASE + ancla); p.wait_for_selector('html[data-listo]')
        return ctx, p
    def config108(encendido):
        def ruta(r):
            t = r.fetch().text(); assert '  ES_FICTICIO: true,' in t and '    CORREO_CUENTAS: false\n' in t.replace('\r\n', '\n')
            t = t.replace('  ES_FICTICIO: true,', '  ES_FICTICIO: false,')
            r.fulfill(body=t.replace('CORREO_CUENTAS: false', 'CORREO_CUENTAS: true') if encendido else t, content_type='application/javascript; charset=utf-8')
        return ruta
    pedidos108, turno108 = [], {}
    def api108(r):
        ruta = r.request.url.split('/srp/api')[-1]; pedidos108.append([ruta, json.loads(r.request.post_data or '{}')])
        estado, cuerpo = turno108.get(ruta, (404, None))
        if estado == 0: r.abort()
        elif cuerpo is None: r.fulfill(status=estado, content_type='text/html', body='<html>no</html>')
        else: r.fulfill(status=estado, content_type='application/json', body=json.dumps(cuerpo))
    ENVIADO108 = (200, {'ok': True, 'mensaje': 'Si la cuenta existe, le llegará un correo con un código.'})
    P108 = """() => { const v = id => !document.getElementById(id).hidden, e = [...document.querySelectorAll('#vista-acceso .errores')].find(x => !x.hidden), b = document.getElementById('btn-codigo-otro');
      return { paso: ['form-acceso', 'form-temporal', 'form-olvide', 'form-codigo'].filter(v).join(), titulo: document.getElementById('acceso-paso').textContent, enlaces: v('acceso-enlaces') && document.getElementById('acceso-enlaces').getBoundingClientRect().height > 0,
        error: e ? e.innerText : '', marcado: [...document.querySelectorAll('#vista-acceso [aria-invalid=true]')].map(x => x.id).join(), aviso: v('codigo-aviso') ? document.getElementById('codigo-aviso').textContent : '',
        otro: [b.textContent, b.disabled], foco: document.activeElement.id, hash: location.hash, desborda: document.documentElement.scrollWidth > innerWidth }; }"""
    # Apagado, como sale la 1.0.10: ni los enlaces ni la dirección del correo abren nada
    ctx108, pg108 = abrir108(False, '#codigo'); x108 = pg108.evaluate(P108); ctx108.close()
    ok(x108['paso'] == 'form-acceso' and not x108['enlaces'] and x108['hash'] == '' and pedidos108 == [], 'con el correo de las cuentas apagado no se ve nada, y la dirección con #codigo abre la entrada de siempre: %s' % x108)
    ctx108, pg108 = abrir108(True, '#codigo'); x108 = pg108.evaluate(P108)
    ok(x108['paso'] == 'form-codigo' and x108['titulo'] == 'Ponga su contraseña con el código' and x108['hash'] == '' and x108['foco'] == 'codigo-correo' and x108['otro'] == ['Pedir otro código', False], 'encendido, la dirección con #codigo abre «Tengo un código»: %s' % x108)
    pg108.click('#form-codigo [data-volver]'); x108 = pg108.evaluate(P108)
    ok(x108['paso'] == 'form-acceso' and x108['enlaces'] and not x108['desborda'], 'y se puede volver a la entrada, que tiene los dos enlaces: %s' % x108)
    pg108.evaluate("() => { location.hash = '#codigo'; }"); pg108.wait_for_function("() => !document.getElementById('form-codigo').hidden"); pg108.click('#form-codigo [data-volver]')
    # «¿Olvidó su contraseña?»: sin correo no pide nada; el servidor que no tiene la ruta, sin señal o con demasiados intentos, se dice
    pg108.click('#btn-acceso-olvide'); pg108.click('#btn-olvide-enviar'); x108 = pg108.evaluate(P108)
    ok('Escriba su correo' in x108['error'] and x108['marcado'] == 'olvide-correo' and pedidos108 == [], 'pedir el código sin correo lo marca y no manda nada: %s' % x108)
    pg108.fill('#olvide-correo', 'fulana@ejemplo.local'); m108 = []
    for respuesta in ((404, None), (0, None), (503, None), (429, {'codigo': 'DEMASIADOS_INTENTOS', 'mensaje': 'Demasiadas solicitudes desde esta conexión.'})):
        turno108['/acceso/olvide'] = respuesta; pg108.click('#btn-olvide-enviar'); pg108.wait_for_function("() => !document.getElementById('btn-olvide-enviar').disabled"); x108 = pg108.evaluate(P108); m108.append([x108['paso'], x108['error'].split('\n')[-1], x108['marcado']])
    ok([m[0::2] for m in m108] == [['form-olvide', '']] * 4 and [m[1] for m in m108] == ['Esta función todavía no está disponible.', 'Hace falta conexión con el servidor. Intente de nuevo cuando tenga señal.',
       'El servidor está ocupado por ahora. Espere un minuto e intente de nuevo.', 'Demasiadas solicitudes desde esta conexión.'], 'lo que impide pedir el código se dice sin marcar el correo: %s' % m108)
    turno108['/acceso/olvide'] = ENVIADO108; pedidos108.clear(); pg108.click('#btn-olvide-enviar'); pg108.wait_for_function("() => !document.getElementById('form-codigo').hidden"); x108 = pg108.evaluate(P108)
    ok(pedidos108 == [['/acceso/olvide', {'correo': 'fulana@ejemplo.local'}]] and x108['aviso'] == ENVIADO108[1]['mensaje'] and pg108.input_value('#codigo-correo') == 'fulana@ejemplo.local' and x108['foco'] == 'codigo-numero'
       and x108['otro'][1] and x108['otro'][0].startswith('Pedir otro código en ') and not x108['desborda'], 'pedido el código, pasa a escribirlo con el correo puesto y el mensaje del servidor, sin decir si la cuenta existe: %s' % x108)
    pg108.clock.run_for(61000); e108 = pg108.evaluate(P108)['otro']
    pg108.fill('#codigo-numero', '12 34 56'); n108 = pg108.input_value('#codigo-numero'); pedidos108.clear(); pg108.click('#btn-codigo-otro'); pg108.wait_for_function("() => document.getElementById('btn-codigo-otro').textContent.includes(' en ')"); x108 = pg108.evaluate(P108)
    ok(e108 == ['Pedir otro código', False] and n108 == '123456' and len(pedidos108) == 1 and pg108.input_value('#codigo-numero') == '' and x108['otro'][1] and x108['aviso'],
       '«Pedir otro código» se enciende al minuto, lo pide al mismo correo, borra el escrito y vuelve a esperar; la casilla quita los espacios: %s, %s' % (n108, x108))
    # Lo que falta se dice antes de mandarlo; lo que el servidor no acepta, en su campo y con su mensaje
    pedidos108.clear(); pg108.fill('#codigo-numero', '123'); pg108.fill('#codigo-nueva', 'Arbol nuevo 2026'); pg108.fill('#codigo-otra', 'Arbol nuevo 2027'); pg108.click('#btn-codigo-guardar'); x108 = pg108.evaluate(P108)
    ok(x108['marcado'] == 'codigo-numero,codigo-otra' and 'lleva 6 números' in x108['error'] and 'no coinciden' in x108['error'] and pedidos108 == [], 'un código incompleto o dos contraseñas distintas no se mandan: %s' % x108)
    pg108.fill('#codigo-numero', '123 456'); pg108.fill('#codigo-otra', 'Arbol nuevo 2026'); m108 = []
    for respuesta in ((400, {'codigo': 'CODIGO_INVALIDO', 'mensaje': 'El código no es correcto o ya venció.'}), (400, {'codigo': 'NUEVA_INVALIDA', 'mensaje': 'La contraseña debe llevar números.'}),
                      (429, {'codigo': 'DEMASIADOS_INTENTOS', 'mensaje': 'Demasiados intentos con ese código.'}), (404, None)):
        turno108['/acceso/codigo'] = respuesta; pg108.click('#btn-codigo-guardar'); pg108.wait_for_function("() => !document.getElementById('btn-codigo-guardar').disabled"); x108 = pg108.evaluate(P108); m108.append([x108['paso'], x108['marcado'], x108['error'].split('\n')[-1]])
    ok(m108 == [['form-codigo', 'codigo-numero', 'El código no es correcto o ya venció. Revíselo o toque «Pedir otro código».'], ['form-codigo', 'codigo-nueva', 'La contraseña debe llevar números.'],
       ['form-codigo', '', 'Demasiados intentos con ese código.'], ['form-codigo', '', 'Esta función todavía no está disponible.']], 'lo que el servidor no acepta va en su campo, con su mensaje: %s' % m108)
    # Al terminar no entra solo: vuelve a la entrada con el correo puesto y sin dejar contraseñas en la pantalla
    turno108['/acceso/codigo'] = (200, {'ok': True}); pedidos108.clear(); pg108.click('#chk-codigo-mostrar'); v108 = pg108.get_attribute('#codigo-otra', 'type'); pg108.click('#btn-codigo-guardar'); pg108.wait_for_function("() => !document.getElementById('form-acceso').hidden")
    x108 = pg108.evaluate(P108); q108 = pg108.evaluate("() => [document.getElementById('acceso-correo').value, document.getElementById('codigo-nueva').value, document.getElementById('aviso').textContent, !!SRP.sesion.usuario]")
    ok(v108 == 'text' and pedidos108 == [['/acceso/codigo', {'correo': 'fulana@ejemplo.local', 'codigo': '123456', 'nueva': 'Arbol nuevo 2026'}]] and x108['foco'] == 'acceso-clave' and q108[:2] == ['fulana@ejemplo.local', ''] and 'Listo. Ya puede entrar con su contraseña nueva.' in q108[2] and not q108[3],
       'con el código aceptado vuelve a la entrada, con el correo puesto, y no entra solo: %s, %s' % (q108, x108['foco']))
    ok(not err108, 'sin errores en la página: %s' % err108[:2])
    ctx108.close()

    # ---------- ctx109: subrayar texto en una lista no abre nada: el correo de una cuenta se puede copiar sin que salte «Editar cuenta»; un toque normal sí abre ----------
    ctx109 = b.new_context(viewport={'width': 1280, 'height': 900}, timezone_id='America/Mexico_City')
    pg109 = ctx109.new_page(); err109 = []
    pg109.on('pageerror', lambda e: err109.append(str(e))); pg109.on('console', lambda m: m.type == 'error' and 'net::' not in m.text and 'Failed to load' not in m.text and err109.append(m.text))
    pg109.goto(BASE); pg109.wait_for_selector('html[data-listo]')
    entrar_como(pg109, 'u-admin-1'); pg109.wait_for_function("() => SRP.sesion && SRP.sesion.usuario"); aceptar_avisos(pg109)
    pg109.evaluate("() => document.querySelectorAll('dialog[open]').forEach(d => d.close())")
    def subrayar109(sel):
        """Oprime el mouse al principio del texto, lo arrastra hasta el final y lo suelta, como quien lo subraya para copiarlo."""
        pg109.evaluate("s => document.querySelector(s).scrollIntoView({ block: 'center' })", sel); pg109.wait_for_timeout(300)
        caja = pg109.evaluate("""s => { const r = document.createRange(); r.selectNodeContents(document.querySelector(s));
          const c = r.getBoundingClientRect(); return [c.left, c.right, c.top + c.height / 2]; }""", sel)
        pg109.evaluate("() => getSelection().removeAllRanges()")
        pg109.mouse.move(caja[0] + 1, caja[2]); pg109.mouse.down(); pg109.mouse.move((caja[0] + caja[1]) / 2, caja[2], steps=4); pg109.mouse.move(caja[1] - 1, caja[2], steps=4); pg109.mouse.up(); pg109.wait_for_timeout(300)
        return pg109.evaluate("() => getSelection().toString().trim()")
    def tocar109(sel):
        """Un clic normal en medio del texto, sin arrastrar."""
        c = pg109.evaluate("s => { const r = document.createRange(); r.selectNodeContents(document.querySelector(s)); const b = r.getBoundingClientRect(); return [(b.left + b.right) / 2, b.top + b.height / 2]; }", sel)
        pg109.mouse.click(c[0], c[1]); pg109.wait_for_timeout(400)
        return [pg109.evaluate("() => [...document.querySelectorAll('dialog[open]')].map(d => d.id).join()"), pg109.evaluate("() => getSelection().toString().trim()")]
    abiertos109 = "() => [...document.querySelectorAll('dialog[open]')].map(d => d.id).join()"
    # Usuarios: subrayar el correo de una cuenta no abre «Editar cuenta»; tocar la misma fila, sí
    pg109.evaluate("SRP.app.mostrarVista('usuarios')"); pg109.wait_for_selector('#tabla-usuarios tbody tr[data-id]'); pg109.wait_for_timeout(500)
    celda109 = pg109.evaluate("""() => { const tr = [...document.querySelectorAll('#tabla-usuarios tbody tr[data-id]')].find(f => f.textContent.includes('@'));
      const td = [...tr.cells].find(c => c.textContent.includes('@')); td.id = 'celda-correo-109'; return td.textContent.trim(); }""")
    s109 = subrayar109('#celda-correo-109'); d109 = pg109.evaluate(abiertos109)
    ok('@' in s109 and s109 in celda109 and d109 == '', 'en Usuarios, subrayar el correo de una cuenta lo deja seleccionado y no abre «Editar cuenta»: «%s», abiertos: «%s»' % (s109, d109))
    t109 = [tocar109('#celda-correo-109'), tocar109('#celda-correo-109')]
    ok(t109 == [['', ''], ['dlg-usuario', '']], 'el clic que sigue sobre lo subrayado sólo lo quita, y el siguiente, un toque normal, abre «Editar cuenta»: %s' % t109)
    pg109.evaluate("() => document.querySelectorAll('dialog[open]').forEach(d => d.close())")
    # Con el teclado se abre igual: Intro en la tuerca y en «Editar»
    pg109.focus('#tabla-usuarios tbody tr[data-id] .btn-tuerca'); pg109.keyboard.press('Enter'); pg109.wait_for_timeout(200)
    pg109.focus('#tabla-usuarios tbody tr[data-id] button[data-accion=editar]'); pg109.keyboard.press('Enter'); pg109.wait_for_timeout(300); d109 = pg109.evaluate(abiertos109)
    ok(d109 == 'dlg-usuario', 'con el teclado, «Editar» en la tuerca abre la cuenta: «%s»' % d109)
    pg109.evaluate("() => document.querySelectorAll('dialog[open]').forEach(d => d.close())")
    # Catálogos: subrayar un nombre no abre la edición
    pg109.evaluate("SRP.app.mostrarVista('catalogos')"); pg109.wait_for_timeout(500)
    hay109 = pg109.evaluate("""() => { const tr = [...document.querySelectorAll('#tabla-catalogo tbody tr[data-id]')].find(f => !SRP.catalogos.esFija(SRP.ref.catalogoPorId[f.dataset.id]));
      if (!tr) return false; tr.cells[0].id = 'celda-cat-109'; return true; }""")
    s109 = subrayar109('#celda-cat-109') if hay109 else ''; d109 = pg109.evaluate(abiertos109)
    ok(hay109 and s109 and d109 == '', 'en Catálogos, subrayar el nombre no abre la edición: «%s», abiertos: «%s»' % (s109, d109))
    t109 = [tocar109('#celda-cat-109'), tocar109('#celda-cat-109')]
    ok(t109 == [['', ''], ['dlg-catalogo', '']], 'el clic que sigue lo quita y un toque normal sí la abre: %s' % t109)
    pg109.evaluate("() => document.querySelectorAll('dialog[open]').forEach(d => d.close())")
    # Registros: subrayar la especie de un árbol no abre su detalle (con los datos de demostración, para que haya árboles)
    pg109.evaluate("async () => { await SRP.demo.cargar(() => {}); await SRP.demo.refrescar(); }")
    pg109.evaluate("SRP.app.mostrarVista('registros')"); pg109.wait_for_selector('#lista-registros .registro[data-id]')
    hay109 = pg109.evaluate("() => { const e = document.querySelector('#lista-registros .registro[data-id] .registro-especie'); if (!e) return false; e.id = 'esp-109'; return true; }")
    s109 = subrayar109('#esp-109') if hay109 else ''; d109 = pg109.evaluate(abiertos109)
    ok(hay109 and s109 and d109 == '', 'en Registros, subrayar la especie no abre el detalle: «%s», abiertos: «%s»' % (s109, d109))
    t109 = [tocar109('#esp-109'), tocar109('#esp-109')]
    ok(t109 == [['', ''], ['dlg-detalle', '']], 'el clic que sigue lo quita y un toque normal sí lo abre: %s' % t109)
    pg109.evaluate("() => document.querySelectorAll('dialog[open]').forEach(d => d.close())")
    ok(not err109, 'sin errores en la página: %s' % err109[:2])
    ctx109.close()

    b.close()




print('\n'.join(res)); print('ERRORES CONSOLA:',errores or 'ninguno')
print('fallas:',sum(r.startswith('FALLA') for r in res),'de',len(res))
raise SystemExit(1 if any(r.startswith('FALLA') for r in res) else 0)
