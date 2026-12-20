"""ENSAYO DE LA MIGRACIÓN 2 (bosques urbanos): el esquema que deja la migración sobre la 1.0.11 debe ser idéntico al de una
instalación nueva. Se instala la 1.0.11 (el guion de la entrega anterior, tomado de su etiqueta de git) y se le aplica
servidor/db/srp/migracion-2-bosques.sql; luego se instala en limpio la versión de hoy; de cada una se toma la huella del
esquema (columnas en su orden, restricciones, índices, funciones, disparadores, permisos de srp_api y versiones) y se comparan.

Cada instalación corre dentro de una transacción que termina en ROLLBACK: la base local queda como estaba. Aun así, no se
corre mientras otra cosa usa la base (el esquema srp se quita dentro de la transacción y otras sesiones esperan).

Uso (PYTHONUTF8=1, desde la carpeta del proyecto):  python pruebas/ensayo_migracion.py [commit-o-etiqueta-de-la-entrega-anterior]
Por omisión, afc2d3c (el commit de la 1.0.11, base de esta rama). Sale con código 1 si la huella difiere. */"""
import os, re, subprocess, sys, tempfile

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
PSQL = r'C:\Program Files\PostgreSQL\17\bin\psql.exe'
ETIQUETA = sys.argv[1] if len(sys.argv) > 1 else 'afc2d3c'
ENTORNO = dict(os.environ, PGCLIENTENCODING='UTF8')

def leer(ruta): return open(os.path.join(RAIZ, ruta), encoding='utf-8').read()
def sin_transaccion(t):
    t = re.sub(r'(?m)^BEGIN;\s*$', '', t, count=1)
    return re.sub(r'(?m)^COMMIT;\s*$(?![\s\S]*^COMMIT;)', '', t)

HUELLA = r"""
\echo ==HUELLA
SELECT 'col|'||c.relname||'|'||a.attnum||'|'||a.attname||'|'||format_type(a.atttypid,a.atttypmod)||'|'||a.attnotnull||'|'||coalesce(pg_get_expr(d.adbin,d.adrelid),'') AS l
 FROM pg_attribute a JOIN pg_class c ON c.oid=a.attrelid JOIN pg_namespace n ON n.oid=c.relnamespace LEFT JOIN pg_attrdef d ON d.adrelid=a.attrelid AND d.adnum=a.attnum
 WHERE n.nspname='srp' AND c.relkind IN ('r','p') AND a.attnum>0 AND NOT a.attisdropped
UNION ALL SELECT 'con|'||conrelid::regclass||'|'||conname||'|'||pg_get_constraintdef(oid) FROM pg_constraint WHERE connamespace='srp'::regnamespace
UNION ALL SELECT 'idx|'||indexdef FROM pg_indexes WHERE schemaname='srp'
UNION ALL SELECT 'fun|'||p.proname||'|'||pg_get_function_identity_arguments(p.oid)||'|'||md5(pg_get_functiondef(p.oid)) FROM pg_proc p WHERE pronamespace='srp'::regnamespace
UNION ALL SELECT 'trg|'||tgrelid::regclass||'|'||tgname||'|'||pg_get_triggerdef(oid) FROM pg_trigger WHERE tgrelid IN (SELECT oid FROM pg_class WHERE relnamespace='srp'::regnamespace) AND NOT tgisinternal
UNION ALL SELECT 'grant|'||grantee||'|'||table_name||'|'||privilege_type FROM information_schema.role_table_grants WHERE table_schema='srp' AND grantee='srp_api'
UNION ALL SELECT 'exec|'||p.proname||'|'||has_function_privilege('srp_api',p.oid,'EXECUTE') FROM pg_proc p WHERE pronamespace='srp'::regnamespace
UNION ALL SELECT 'ver|'||version||'|'||nombre FROM srp.migraciones
ORDER BY 1;
"""

def huella(cuerpo):
    guion = '\\set ON_ERROR_STOP on\nBEGIN;\nDROP SCHEMA IF EXISTS srp CASCADE;\n' + cuerpo + HUELLA + 'ROLLBACK;\n'
    with tempfile.NamedTemporaryFile('w', suffix='.sql', delete=False, encoding='utf-8') as f: f.write(guion)
    try:
        r = subprocess.run([PSQL, '-h', '127.0.0.1', '-U', 'srp_local_admin', '-d', 'srp_local', '-X', '-q', '-t', '-A', '-v', 'ON_ERROR_STOP=1', '-f', f.name],
                           capture_output=True, text=True, encoding='utf-8', env=ENTORNO)
    finally: os.unlink(f.name)
    if r.returncode: sys.exit('psql falló:\n' + r.stderr[-1500:])
    return [l for l in r.stdout.splitlines() if l and not l.startswith('==')]

anterior = subprocess.run(['git', 'show', ETIQUETA + ':servidor/db/srp/srp-instalar-por-stdin.sql'], capture_output=True, cwd=RAIZ).stdout.decode('utf-8')
if not anterior: sys.exit('No encuentro la etiqueta ' + ETIQUETA)
migrada = huella(sin_transaccion(anterior) + '\n' + sin_transaccion(leer('servidor/db/srp/migracion-2-bosques.sql')))
nueva = huella(sin_transaccion(leer('servidor/db/srp/srp-instalar-por-stdin.sql')))
dif = sorted(set(migrada) ^ set(nueva))
print('Huella: %d líneas migradas, %d de la instalación nueva, %d diferencias' % (len(migrada), len(nueva), len(dif)))
for l in dif[:30]: print(('solo migrada  ' if l in migrada else 'solo nueva    ') + l[:200])
print('OK la migración sobre %s deja el esquema idéntico al de una instalación nueva' % ETIQUETA if not dif else 'FALLA')
sys.exit(1 if dif else 0)
