"""Fotos reales de producto con respaldo de íconos, y el interruptor que alterna.

Lo que importa acá: que en «Dibujos» no se pida ni una foto (es el seguro por
si hay que dejar de mostrar imágenes bajadas) y que una foto que falta nunca
deje un hueco ni una imagen rota.
"""
import hashlib
import json
import pathlib
import re
import unittest

import tests.test_lista_compras as base


class ImagenesTest(unittest.TestCase):
    setUp = base.ListaComprasTest.setUp
    tearDown = base.ListaComprasTest.tearDown

    def abrir(self, ancho=390, modo=None, lista=None):
        p = self.page
        self.pedidos = []
        p.on('request', lambda r: self.pedidos.append(r.url))
        p.set_viewport_size({'width': ancho, 'height': 860})
        p.goto(base.support.HTTP_APP)
        if modo is not None:
            p.evaluate("m => localStorage.setItem('la-imagenes-v1', m)", modo)
        if lista is not None:
            p.evaluate("d => localStorage.setItem('la-lista-v1', d)", json.dumps(lista))
        self.pedidos.clear()
        p.reload()
        p.wait_for_function(
            "() => document.querySelectorAll('#catalog-list [data-product-id]').length === 91",
            timeout=30000)
        return p

    def ids_con_foto(self):
        return self.page.evaluate("() => [...FOTOS]")

    # --------------------------------------------------------- el interruptor
    def test_el_interruptor_existe_es_visible_y_se_entiende(self):
        for ancho in (390, 320):
            with self.subTest(ancho=ancho):
                p = self.abrir(ancho)
                b = p.locator('#toggle-imagenes')
                self.assertTrue(b.is_visible(), 'el interruptor tiene que verse')
                caja = b.bounding_box()
                self.assertGreaterEqual(caja['height'], 44, 'objetivo táctil')
                self.assertGreaterEqual(caja['width'], 44)
                # Dice en qué modo está, incluso cuando el texto se oculta en móvil.
                self.assertIn('foto', (b.get_attribute('aria-label') or '').lower())
                self.assertEqual(b.get_attribute('aria-pressed'), 'true')
                # No desborda la fila de controles.
                self.assertFalse(p.evaluate(
                    "() => document.documentElement.scrollWidth > document.documentElement.clientWidth"))

    def test_el_interruptor_cambia_el_modo_y_vuelve(self):
        p = self.abrir()
        self.assertEqual(p.evaluate("() => document.documentElement.dataset.imagenes"), 'si')
        p.locator('#toggle-imagenes').click()
        self.assertEqual(p.evaluate("() => document.documentElement.dataset.imagenes"), 'no')
        self.assertEqual(p.locator('#toggle-imagenes').get_attribute('aria-pressed'), 'false')
        self.assertIn('Dibujos', p.locator('#toggle-imagenes').inner_text())
        p.locator('#toggle-imagenes').click()
        self.assertEqual(p.evaluate("() => document.documentElement.dataset.imagenes"), 'si')
        self.assertIn('Fotos', p.locator('#toggle-imagenes').inner_text())

    def test_el_modo_elegido_sobrevive_a_la_recarga(self):
        p = self.abrir()
        p.locator('#toggle-imagenes').click()
        self.assertEqual(p.evaluate("() => localStorage.getItem('la-imagenes-v1')"), 'no')
        p.reload()
        p.wait_for_function(
            "() => document.querySelectorAll('#catalog-list [data-product-id]').length === 91",
            timeout=30000)
        self.assertEqual(p.evaluate("() => document.documentElement.dataset.imagenes"), 'no',
                         'al reabrir tenía que seguir en Dibujos')
        self.assertEqual(p.locator('#toggle-imagenes').get_attribute('aria-pressed'), 'false')

    def test_en_dibujos_no_se_pide_ninguna_foto(self):
        """El seguro: en «Dibujos» ningún .jpg se descarga."""
        p = self.abrir(modo='no')
        jpgs = [u for u in self.pedidos if u.endswith('.jpg')]
        self.assertEqual(jpgs, [], f'se pidieron fotos en modo Dibujos: {jpgs[:3]}')
        self.assertEqual(
            p.evaluate("() => [...document.querySelectorAll('img[data-foto]')]"
                       ".filter(i => i.getAttribute('src').endsWith('.jpg')).length"), 0)

    def test_al_pasar_a_dibujos_las_tarjetas_quedan_con_el_svg(self):
        p = self.abrir()
        p.locator('#toggle-imagenes').click()
        self.assertEqual(
            p.evaluate("() => [...document.querySelectorAll('#catalog-list img[data-foto]')]"
                       ".filter(i => !i.getAttribute('src').endsWith('.svg')).length"), 0,
            'en Dibujos todas las imágenes del catálogo son el SVG')

    def test_en_fotos_se_usa_el_jpg_de_cada_producto_que_lo_tenga(self):
        p = self.abrir()
        conFoto = self.ids_con_foto()
        if not conFoto:
            self.skipTest('todavía no hay fotos en productos/; el modo Fotos cae al dibujo')
        for pid in conFoto[:5]:
            src = p.locator(f'.product[data-product-id="{pid}"] img[data-foto]').get_attribute('src')
            with self.subTest(producto=pid):
                self.assertTrue(src.endswith(f'productos/{pid}.jpg'), src)

    # ------------------------------------------------- respaldo de los íconos
    def test_un_producto_sin_foto_muestra_su_icono_de_categoria(self):
        p = self.abrir()
        sinFoto = [i for i in p.evaluate("() => catalog.map(p => p.id)")
                   if i not in self.ids_con_foto()]
        if not sinFoto:
            self.skipTest('todos los productos tienen foto')
        tarjeta = p.locator(f'.product[data-product-id="{sinFoto[0]}"]')
        # El ícono está siempre, debajo; y hay exactamente uno por tarjeta.
        self.assertEqual(tarjeta.locator('.photo-icon svg').count(), 1)
        self.assertTrue(tarjeta.locator('.photo-icon').is_visible())

    def test_toda_tarjeta_tiene_su_icono_debajo_pase_lo_que_pase(self):
        for modo in ('si', 'no'):
            with self.subTest(modo=modo):
                p = self.abrir(modo=modo)
                self.assertEqual(p.locator('#catalog-list .photo-icon').count(), 91,
                                 'el respaldo de íconos tiene que estar en las 91 tarjetas')

    def test_una_foto_que_no_carga_cae_al_dibujo_y_despues_al_icono(self):
        p = self.abrir()
        # Primera caída: la foto no está → se usa el SVG del catálogo.
        caida = p.evaluate("""() => new Promise(resolve => {
            const img = document.querySelector('#catalog-list img[data-foto]');
            img.setAttribute('data-respaldo', 'productos/arroz.svg');
            img.src = 'productos/no-existe-esta-foto.jpg';
            setTimeout(() => resolve({src: img.getAttribute('src'), oculta: img.hidden}), 900);
        })""")
        self.assertTrue(caida['src'].endswith('.svg'), caida)
        self.assertFalse(caida['oculta'], 'con el dibujo disponible no hay que esconder nada')
        # Segunda caída: tampoco está el dibujo → se apaga y queda el ícono.
        final = p.evaluate("""() => new Promise(resolve => {
            const img = document.querySelector('#catalog-list img[data-foto]');
            img.src = 'productos/tampoco-existe.svg';
            setTimeout(() => resolve({oculta: img.hidden,
                icono: !!document.querySelector('#catalog-list .photo-icon svg')}), 900);
        })""")
        self.assertTrue(final['oculta'], 'la imagen rota se apaga')
        self.assertTrue(final['icono'], 'y queda el ícono de la categoría')

    def test_la_foto_propia_del_usuario_se_respeta_en_los_dos_modos(self):
        """La foto que sube el usuario es suya: no es una imagen bajada, así que
        el interruptor no la toca."""
        propia = ('data:image/gif;base64,'
                  'R0lGODlhAQABAIAAAP///wAAACwAAAAAAQABAAACAkQBADs=')
        for modo in ('si', 'no'):
            with self.subTest(modo=modo):
                p = self.abrir(modo=modo, lista={'yerba': {'qty': 1, 'bought': False,
                                                           'photo': propia}})
                src = p.locator('#shopping-list [data-product-id="yerba"] img[data-foto]'
                                ).get_attribute('src')
                self.assertEqual(src, propia)
                alt = p.locator('#shopping-list [data-product-id="yerba"] img[data-foto]'
                                ).get_attribute('alt')
                self.assertIn('propia', alt.lower())

    # ------------------------------------------------------------ carga suave
    def test_las_fotos_se_cargan_sin_bloquear_el_primer_pintado(self):
        p = self.abrir()
        atributos = p.evaluate("""() => [...document.querySelectorAll('img[data-foto]')]
            .map(i => ({lazy: i.getAttribute('loading'), dec: i.getAttribute('decoding'),
                        w: i.getAttribute('width'), h: i.getAttribute('height')}))""")
        self.assertTrue(atributos)
        for a in atributos:
            self.assertEqual(a['lazy'], 'lazy')
            self.assertEqual(a['dec'], 'async')
            # Alto y ancho declarados: la grilla no salta cuando entra la foto.
            self.assertTrue(a['w'] and a['h'])

    def test_la_app_no_pide_nada_raro_al_abrir(self):
        self.abrir()
        rotos = [u for u in self.pedidos
                 if not u.startswith('data:') and 'favicon' not in u
                 and not u.endswith(('.jpg', '.svg', '.json', '/', '.html'))]
        self.assertEqual(rotos, [], f'pedidos inesperados: {rotos[:3]}')


class FotosEnDiscoTest(unittest.TestCase):
    """Sobre los archivos, sin navegador: lo que se registra tiene que ser una
    foto de verdad."""

    RAIZ = pathlib.Path(__file__).resolve().parent.parent

    def registradas(self):
        texto = (self.RAIZ / 'index.html').read_text(encoding='utf-8')
        crudo = re.search(r'const FOTOS=new Set\((\[[^\]]*\])\);', texto)
        if crudo is None:
            self.fail('index.html perdió la lista de fotos registradas')
        return json.loads(crudo.group(1))

    def test_cada_foto_registrada_existe_en_el_repo(self):
        for pid in self.registradas():
            with self.subTest(producto=pid):
                self.assertTrue((self.RAIZ / 'productos' / f'{pid}.jpg').is_file())

    def test_ninguna_foto_registrada_es_el_relleno_de_la_tienda(self):
        """Dos archivos idénticos no son dos fotos: es la imagen de «sin foto»
        que sirve la tienda. Esos productos van con su dibujo."""
        vistas = {}
        for pid in self.registradas():
            firma = hashlib.md5((self.RAIZ / 'productos' / f'{pid}.jpg').read_bytes()).hexdigest()
            self.assertNotIn(firma, vistas,
                             f'{pid} tiene la misma imagen que {vistas.get(firma)}')
            vistas[firma] = pid

    def test_cada_producto_sin_foto_conserva_su_dibujo(self):
        catalogo = json.loads((self.RAIZ / 'productos.json').read_text(encoding='utf-8'))
        registradas = set(self.registradas())
        for p in catalogo:
            if p['id'] not in registradas:
                with self.subTest(producto=p['id']):
                    self.assertTrue((self.RAIZ / p['archivo_imagen']).is_file(),
                                    'sin foto y sin dibujo quedaría sólo el ícono')


if __name__ == '__main__':
    unittest.main(verbosity=2)
