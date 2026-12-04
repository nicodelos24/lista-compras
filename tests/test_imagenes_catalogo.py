"""Las imágenes del catálogo: que existan, que coincidan y que nunca dejen un hueco.

Dos capas, a propósito:

* `CatalogoDatosTest` no necesita navegador. Son las comprobaciones que
  impiden que las tres copias del catálogo (los SVG, `productos.json` y la
  copia embebida de `index.html`) se separen entre sí. Corren siempre.
* `ImagenesEnPantallaTest` sí necesita Chromium. Si Playwright no está
  instalado se SALTA con el motivo a la vista, nunca pasa en silencio.
"""
import json
import pathlib
import re
import unittest

RAIZ = pathlib.Path(__file__).resolve().parents[1]
CATALOGO = json.loads((RAIZ / 'productos.json').read_text(encoding='utf-8'))
INDEX = (RAIZ / 'index.html').read_text(encoding='utf-8')


def catalogo_embebido():
    """Lee la copia que usa file:// sin ejecutar JavaScript."""
    bloque = re.search(r'const embeddedCatalog=\[(.*?)\n\]\.flatMap', INDEX, re.S)
    assert bloque, 'no está el bloque embeddedCatalog en index.html'
    salida = []
    for cat, filas in json.loads('[' + bloque.group(1) + ']'):
        for id_, nombre, precio, alt in filas:
            salida.append({'id': id_, 'nombre': nombre, 'categoria': cat,
                           'precio_uyu': precio, 'texto_alternativo': alt})
    return salida


class CatalogoDatosTest(unittest.TestCase):
    def test_los_91_productos_tienen_su_svg(self):
        self.assertEqual(len(CATALOGO), 91)
        faltan = [p['id'] for p in CATALOGO
                  if not (RAIZ / p['archivo_imagen']).is_file()]
        self.assertEqual(faltan, [], 'productos sin ilustración')
        self.assertTrue(all(p['archivo_imagen'] == f"productos/{p['id']}.svg"
                            for p in CATALOGO))

    def test_cada_foto_corresponde_a_un_producto_del_catalogo(self):
        """Antes acá no podía haber ni una foto. Nico pidió fotos reales para
        reconocer el producto de un vistazo, así que ahora conviven: lo que no
        puede haber es una foto suelta que no sea de ningún producto, ni un
        producto sin su dibujo de respaldo."""
        ids = {p['id'] for p in CATALOGO}
        sueltas = sorted(x.name for x in (RAIZ / 'productos').glob('*.jpg')
                         if x.stem not in ids)
        self.assertEqual(sueltas, [], 'fotos que no son de ningún producto')
        svgs = sorted(x.stem for x in (RAIZ / 'productos').glob('*.svg'))
        self.assertEqual(svgs, sorted(ids),
                         'sobran o faltan SVG respecto del catálogo')

    def test_cada_producto_tiene_texto_alternativo_util(self):
        vacios = [p['id'] for p in CATALOGO if not p.get('texto_alternativo', '').strip()]
        self.assertEqual(vacios, [], 'productos sin texto alternativo')
        textos = [p['texto_alternativo'] for p in CATALOGO]
        repetidos = sorted({t for t in textos if textos.count(t) > 1})
        self.assertEqual(repetidos, [], 'dos productos con el mismo texto alternativo')
        # Describe el dibujo, no repite el nombre pelado que ya está en el <h3>.
        iguales = [p['id'] for p in CATALOGO
                   if p['texto_alternativo'].strip().lower() == p['nombre'].strip().lower()]
        self.assertEqual(iguales, [], 'el alt no puede ser sólo el nombre del producto')

    def test_la_copia_de_file_y_productos_json_dicen_lo_mismo(self):
        """Si se separan, con doble clic se ve un catálogo y por HTTP otro."""
        campos = ('id', 'nombre', 'categoria', 'precio_uyu', 'texto_alternativo')
        json_ = sorted(tuple(p[c] for c in campos) for p in CATALOGO)
        html_ = sorted(tuple(p[c] for c in campos) for p in catalogo_embebido())
        self.assertEqual(json_, html_)

    def test_las_ilustraciones_son_livianas_y_de_tamano_uniforme(self):
        pesos = {}
        for p in CATALOGO:
            ruta = RAIZ / p['archivo_imagen']
            texto = ruta.read_text(encoding='utf-8')
            pesos[p['id']] = ruta.stat().st_size
            self.assertIn('viewBox="0 0 96 96"', texto, f'{p["id"]}: rejilla distinta')
            self.assertIn('role="img"', texto)
            self.assertNotIn('<image', texto, f'{p["id"]}: no se incrusta un bitmap')
        total = sum(pesos.values())
        peor = max(pesos.items(), key=lambda kv: kv[1])
        self.assertLess(total, 150 * 1024, f'el catálogo entero pesa {total} B')
        self.assertLess(peor[1], 3 * 1024, f'{peor[0]} pesa {peor[1]} B')

    def test_la_paleta_es_cerrada(self):
        """Consistencia medida, no prometida: un color inventado se nota.

        `productos/paleta.json` lo escribe el generador desde su constante
        PALETA, así que esto compara los dibujos contra la paleta declarada,
        no contra un número que haya que ir subiendo a mano.
        """
        paleta = {c.lower() for c in
                  json.loads((RAIZ / 'productos' / 'paleta.json').read_text())}
        self.assertLessEqual(len(paleta), 48, 'la paleta dejó de ser chica')
        usados = {}
        for p in CATALOGO:
            for c in re.findall(r'#[0-9a-fA-F]{6}',
                                (RAIZ / p['archivo_imagen']).read_text(encoding='utf-8')):
                usados.setdefault(c.lower(), p['id'])
        intrusos = {c: usados[c] for c in usados if c not in paleta}
        self.assertEqual(intrusos, {}, f'colores fuera de la paleta: {intrusos}')


class ImagenesEnPantallaTest(unittest.TestCase):
    def setUp(self):
        try:
            from playwright.sync_api import sync_playwright
        except ImportError as e:            # pragma: no cover - depende de la máquina
            self.skipTest(f'Playwright no está instalado: {e}')
        import tests.test_lista_compras as base
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(
            headless=True, executable_path='/usr/sbin/chromium', args=['--no-sandbox'])
        self.page = self.browser.new_page(viewport={'width': 390, 'height': 844})
        self.base = base
        self.page.goto(base.APP)

    def tearDown(self):
        if hasattr(self, 'browser'):
            self.browser.close()
            self.playwright.stop()

    def estado(self):
        return self.page.evaluate("""() => {
            const cajas = [...document.querySelectorAll('.product-photo')];
            let cargadas = 0, rotas = 0, huecos = 0, sinAlt = 0, sinLazy = 0;
            for (const caja of cajas) {
                const img = caja.querySelector('img');
                const icono = caja.querySelector('.photo-icon svg');
                const visible = img && getComputedStyle(img).display !== 'none';
                const ok = img && img.complete && img.naturalWidth > 0;
                if (ok && visible) cargadas++;
                if (img && img.complete && !ok && visible) rotas++;
                const iconoVisible = icono && icono.getBoundingClientRect().width > 0;
                if (!(ok && visible) && !iconoVisible) huecos++;
                if (img && !(img.getAttribute('alt') || '').trim()) sinAlt++;
                if (img && img.getAttribute('loading') !== 'lazy') sinLazy++;
            }
            return {total: cajas.length, cargadas, rotas, huecos, sinAlt, sinLazy};
        }""")

    def test_las_91_tarjetas_muestran_su_ilustracion(self):
        import tests.support as support
        support.pasar_catalogo(self.page)
        e = self.estado()
        self.assertEqual(e['total'], 91)
        self.assertEqual(e['cargadas'], 91, 'las 91 ilustraciones tienen que cargar')
        self.assertEqual(e['rotas'], 0)
        self.assertEqual(e['huecos'], 0)

    def test_toda_imagen_tiene_alt_y_carga_perezosa(self):
        e = self.estado()
        self.assertEqual(e['sinAlt'], 0, 'ninguna imagen sin texto alternativo')
        self.assertEqual(e['sinLazy'], 0, 'todas con loading="lazy"')
        alts = self.page.evaluate(
            "[...document.querySelectorAll('.product-photo img')].map(i => i.alt)")
        self.assertEqual(len(set(alts)), 91, 'un texto alternativo distinto por producto')

    def test_una_imagen_rota_no_deja_la_tarjeta_deteriorada(self):
        """La prueba que importa: romper una a propósito y mirar qué queda.

        Desde que hay fotos, la caída tiene dos escalones (foto → dibujo →
        ícono). Acá se mira el último: se saca el respaldo para que la imagen
        no tenga a dónde caer."""
        p = self.page
        p.evaluate("""() => {
            const img = document.querySelector('[data-product-id="arroz"] img');
            img.removeAttribute('data-respaldo');
            img.src = 'productos/no-existe-a-proposito.svg';
        }""")
        p.wait_for_function(
            "document.querySelector('[data-product-id=arroz] img').hidden === true")
        caja = p.locator('[data-product-id="arroz"] .product-photo')
        icono = caja.locator('.photo-icon svg')
        self.assertTrue(icono.is_visible(), 'queda el ícono de la categoría')
        # La caja conserva su tamaño: la grilla no se desarma por una imagen menos.
        otra = p.locator('[data-product-id="fideos"] .product-photo').bounding_box()
        self.assertEqual(
            [round(caja.bounding_box()['width']), round(caja.bounding_box()['height'])],
            [round(otra['width']), round(otra['height'])])

    def test_todas_las_cajas_de_foto_comparten_la_misma_geometria(self):
        cajas = self.page.evaluate("""() => {
            const vistos = new Set();
            for (const c of document.querySelectorAll('.product-photo')) {
                const s = getComputedStyle(c), r = c.getBoundingClientRect();
                vistos.add([Math.round(r.width), Math.round(r.height), s.padding,
                            s.overflow, s.backgroundImage].join('|'));
            }
            return [...vistos];
        }""")
        self.assertEqual(len(cajas), 1, f'las tarjetas no son iguales: {cajas}')

    def test_la_libreta_sigue_sin_imagenes(self):
        """La libreta es texto. Si se le cuela una foto, deja de ser discreta."""
        p = self.page
        p.goto(self.base.support.HTTP_APP)
        p.evaluate("localStorage.setItem('la-lista-v1', JSON.stringify("
                   "{arroz: {qty: 2, bought: false}, yerba: {qty: 1, bought: false}}))")
        p.reload()
        p.locator('.tabbar [data-modo="libreta"]').click()
        self.assertEqual(p.locator('#rows li').count(), 2)
        self.assertEqual(p.locator('#rows img').count(), 0, 'la libreta no lleva fotos')


if __name__ == '__main__':
    unittest.main(verbosity=2)
