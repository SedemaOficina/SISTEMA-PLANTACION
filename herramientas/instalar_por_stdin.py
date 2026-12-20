"""INSTALADOR POR LA ENTRADA ESTÁNDAR: arma servidor/db/srp/srp-instalar-por-stdin.sql con los guiones que corre
instalar.sql, en su orden y dentro de una sola transacción. El SIA aplica el SQL de cada módulo con psql por la
entrada estándar, y por esa vía `\\ir` no encuentra los archivos. Lleva las siglas en el nombre porque el SIA busca el
archivo por su nombre en todas las carpetas de su base, y otro módulo ya tiene un instalar-por-stdin.sql.

También arma migracion-2-bosques.sql: lo mismo para la base que YA tiene la versión 1 instalada (la del SIA con la 1.0.11),
con sólo los guiones 11 a 13, en una transacción. Cada migración siguiente se agrega a MIGRACIONES.

Uso:  python herramientas/instalar_por_stdin.py            los escribe
      python herramientas/instalar_por_stdin.py --revisar  sólo dice si están al día (sale con 1 si no)

El archivo no se edita a mano: pruebas/auditoria.py y herramientas/empaquetar.py comprueban que sea lo que arma este
programa con los guiones de su carpeta. Sólo usa la biblioteca estándar."""
import os, re, sys

CARPETA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'servidor', 'db', 'srp')
NOMBRE = 'srp-instalar-por-stdin.sql'
CABECERA = """-- INSTALACIÓN COMPLETA DEL ESQUEMA srp POR LA ENTRADA ESTÁNDAR, en una sola transacción: o queda todo o no queda
-- nada. Trae juntos, en el orden de instalar.sql, los guiones %s a %s: por la entrada estándar, `\\ir` no encuentra los
-- archivos. Lo corre quien administra la base, desde cualquier carpeta. Requiere PostGIS y el esquema territorio con
-- su rol territorio_lectura.
--
--   psql -d <base> -v ON_ERROR_STOP=on < srp-instalar-por-stdin.sql
--
-- NO SE EDITA: lo arma el SRP a partir de los guiones (herramientas/instalar_por_stdin.py), y la entrega se detiene si
-- no coinciden. Después siguen los pasos de la cuenta srp_api, al principio de 10-srp-rol-y-grants.sql."""

# Las migraciones de la base ya instalada: nombre del archivo y los guiones que corre, en su orden
MIGRACIONES = {
    'migracion-2-bosques.sql': ('11-srp-bosques.sql', '12-srp-bosques-datos.sql', '13-srp-bosques-ajuste.sql'),
}
CABECERA_MIGRACION = """-- MIGRACIÓN 2 DEL ESQUEMA srp: los bosques urbanos. Para la base que YA tiene instalada la versión 1 (la de la 1.0.0 a la
-- 1.0.11); una instalación nueva la trae dentro de srp-instalar-por-stdin.sql y NO la corre. En una sola transacción: o queda
-- todo o no queda nada, y no vacía ni cambia ningún registro capturado (sólo pone el bosque y quita la calle a los árboles que
-- caen dentro de uno, y el área a las jornadas). Se detiene sola si no está la versión 1 o si ya está la 2.
-- Trae juntos los guiones %s: por la entrada estándar, `\\ir` no encuentra los archivos.
--
--   psql -d <base> -v ON_ERROR_STOP=on < migracion-2-bosques.sql
--
-- NO SE EDITA: lo arma el SRP (herramientas/instalar_por_stdin.py) y la entrega se detiene si no coincide con los guiones."""


def armar_migracion(nombre, carpeta=CARPETA):
    guiones = MIGRACIONES[nombre]
    partes = [CABECERA_MIGRACION % ', '.join(g[:2] for g in guiones), '', '\\set ON_ERROR_STOP on', 'BEGIN;', '']
    for g in guiones:
        texto = open(os.path.join(carpeta, g), encoding='utf-8', newline='').read().replace('\r\n', '\n')
        if re.search(r'(?m)^\s*\\', texto):
            raise ValueError('%s lleva una orden de psql (un renglón que empieza con «\\»)' % g)
        partes += ['-- ═══ %s ═══' % g, texto.rstrip('\n'), '']
    return '\n'.join(partes + ['COMMIT;', ''])


def migraciones_al_dia(carpeta=CARPETA):
    return all(os.path.isfile(os.path.join(carpeta, n)) and
               open(os.path.join(carpeta, n), encoding='utf-8', newline='').read() == armar_migracion(n, carpeta) for n in MIGRACIONES)


def armar(carpeta=CARPETA):
    guiones = re.findall(r'(?m)^\\ir\s+(\S+)', open(os.path.join(carpeta, 'instalar.sql'), encoding='utf-8').read())
    if not guiones:
        raise ValueError('instalar.sql no corre ningún guion con \\ir')
    partes = [CABECERA % (guiones[0][:2], guiones[-1][:2]), '', '\\set ON_ERROR_STOP on', 'BEGIN;', '']
    for g in guiones:
        texto = open(os.path.join(carpeta, g), encoding='utf-8', newline='').read().replace('\r\n', '\n')
        # Una orden de psql dentro de un guion cambiaría lo que hace esta vía; ninguno la lleva
        if re.search(r'(?m)^\s*\\', texto):
            raise ValueError('%s lleva una orden de psql (un renglón que empieza con «\\»)' % g)
        partes += ['-- ═══ %s ═══' % g, texto.rstrip('\n'), '']
    return '\n'.join(partes + ['COMMIT;', ''])


def al_dia(carpeta=CARPETA):
    ruta = os.path.join(carpeta, NOMBRE)
    return os.path.isfile(ruta) and open(ruta, encoding='utf-8', newline='').read() == armar(carpeta)


if __name__ == '__main__':
    if '--revisar' in sys.argv[1:]:
        bien = al_dia() and migraciones_al_dia()
        print('%s y las migraciones están al día' % NOMBRE if bien else '%s o una migración no corresponde a los guiones: vuelva a armarlos' % NOMBRE)
        sys.exit(0 if bien else 1)
    with open(os.path.join(CARPETA, NOMBRE), 'w', encoding='utf-8', newline='\n') as f:
        f.write(armar())
    print('Escrito %s' % os.path.join(CARPETA, NOMBRE))
    for n in MIGRACIONES:
        with open(os.path.join(CARPETA, n), 'w', encoding='utf-8', newline='\n') as f:
            f.write(armar_migracion(n))
        print('Escrito %s' % os.path.join(CARPETA, n))
