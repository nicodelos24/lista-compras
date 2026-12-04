#!/usr/bin/env python3
"""Registra en index.html qué productos tienen foto real.

La app se abre con doble clic, sin servidor, y bajo file:// un fetch está
bloqueado: por eso la lista de fotos va embebida en el HTML en vez de ser un
JSON aparte. Este script la regenera leyendo productos/*.jpg, así nunca se
piden fotos que no existen (y no hay 404 ni huecos).

    python3 herramientas/registrar_fotos.py

Solo toca la línea `const FOTOS=new Set([...]);`. No toca productos.json.
"""
import hashlib
import json
import pathlib
import re
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
HTML = RAIZ / 'index.html'
FOTOS = RAIZ / 'productos'
PATRON = re.compile(r'const FOTOS=new Set\(\[[^\]]*\]\);')


def main() -> int:
    catalogo = json.loads((RAIZ / 'productos.json').read_text(encoding='utf-8'))
    ids = {p['id'] for p in catalogo}
    candidatas = [f for f in sorted(FOTOS.glob('*.jpg')) if f.stem in ids]

    # Cuando una tienda no tiene foto del producto sirve siempre la misma imagen
    # de relleno. Se detecta sola: dos archivos idénticos no son dos fotos.
    porContenido: dict[str, list[str]] = {}
    for f in candidatas:
        porContenido.setdefault(hashlib.md5(f.read_bytes()).hexdigest(), []).append(f.stem)
    repetidas = sorted(i for grupo in porContenido.values() if len(grupo) > 1 for i in grupo)

    conFoto = sorted(f.stem for f in candidatas if f.stem not in repetidas)
    huerfanas = sorted(f.name for f in FOTOS.glob('*.jpg') if f.stem not in ids)

    texto = HTML.read_text(encoding='utf-8')
    nuevo, n = PATRON.subn(
        'const FOTOS=new Set(' + json.dumps(conFoto, ensure_ascii=False) + ');', texto)
    if n != 1:
        print('No encontré la línea `const FOTOS=new Set([...]);` en index.html', file=sys.stderr)
        return 1
    if nuevo != texto:
        HTML.write_text(nuevo, encoding='utf-8')

    print(f'fotos registradas: {len(conFoto)} de {len(ids)} productos')
    if repetidas:
        print(f'descartadas por repetidas (relleno de la tienda): {", ".join(repetidas)}')
    if huerfanas:
        print('fotos sin producto en el catálogo (ignoradas):', ', '.join(huerfanas))
    faltan = sorted(ids - set(conFoto))
    if faltan:
        print(f'sin foto (se ven con su dibujo): {len(faltan)}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
