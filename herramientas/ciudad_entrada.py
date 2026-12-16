"""Arma assets/ciudad-entrada.png: la Ciudad de México en hexágonos, el fondo de la pantalla de entrada (D365).

Cada hexágono es una unidad de gestión del arbolado de originales/UGA_CDMX.geojson, la misma malla de los folios. Se dibuja
aquí y no en la aplicación: son 1,624 figuras que no cambian. Va en PNG, con el color ya puesto y el fondo transparente,
porque todo servidor web lo entrega con su tipo.

originales/ no está en el repositorio: la imagen sólo se rehace en la computadora donde está esa capa.

Uso, desde la carpeta del proyecto:  python herramientas/ciudad_entrada.py        (necesita Pillow)
"""
import json, math, os
from PIL import Image, ImageDraw

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIGEN = os.path.join(RAIZ, 'originales', 'UGA_CDMX.geojson')
SALIDA = os.path.join(RAIZ, 'assets', 'ciudad-entrada.png')
ANCHO, MUESTREO = 900, 4          # se dibuja a 4 veces y se reduce: orillas suaves
COLOR = (0x2E, 0x8B, 0x4F)        # sobre el fondo --entrada-fondo
ENCOGE = 0.93                     # la rendija entre hexágonos

anillos = []
for f in json.load(open(ORIGEN, encoding='utf-8'))['features']:
    g = f['geometry']
    for poligono in ([g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']):
        anillos.append([(p[0], p[1]) for p in poligono[0]])
lat0 = math.radians(sum(p[1] for a in anillos for p in a) / sum(map(len, anillos)))
anillos = [[(x * math.cos(lat0), -y) for x, y in a] for a in anillos]
xs = [x for a in anillos for x, _ in a]; ys = [y for a in anillos for _, y in a]
escala = ANCHO * MUESTREO / (max(xs) - min(xs))
alto = round((max(ys) - min(ys)) * escala / MUESTREO)
mascara = Image.new('L', (ANCHO * MUESTREO, alto * MUESTREO), 0)
lienzo = ImageDraw.Draw(mascara)
for a in anillos:
    cx = sum(x for x, _ in a[:-1]) / (len(a) - 1); cy = sum(y for _, y in a[:-1]) / (len(a) - 1)
    lienzo.polygon([((cx + (x - cx) * ENCOGE - min(xs)) * escala, (cy + (y - cy) * ENCOGE - min(ys)) * escala) for x, y in a], fill=255)
# Un solo color con 16 niveles de transparencia: paleta corta, archivo chico
mascara = mascara.resize((ANCHO, alto), Image.LANCZOS).point(lambda v: round(v / 17))
imagen = mascara.convert('L'); imagen = Image.frombytes('P', imagen.size, imagen.tobytes())
imagen.putpalette(list(COLOR) * 16)
imagen.save(SALIDA, optimize=True, bits=4, transparency=bytes(i * 17 for i in range(16)))
print('%s: %d hexágonos, %d × %d, %d KB' % (os.path.relpath(SALIDA, RAIZ), len(anillos), ANCHO, alto, os.path.getsize(SALIDA) // 1024))
