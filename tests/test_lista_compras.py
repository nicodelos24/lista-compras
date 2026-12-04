"""Pruebas funcionales con Chromium y Playwright (sin dependencias para la app)."""
import json
import pathlib
import unittest
from playwright.sync_api import sync_playwright
import tests.support as support

APP = (pathlib.Path(__file__).resolve().parents[1] / 'index.html').as_uri()


class ListaComprasTest(unittest.TestCase):
    def setUp(self):
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=True, executable_path='/usr/sbin/chromium', args=['--no-sandbox'])
        self.page = self.browser.new_page(viewport={'width': 1280, 'height': 900})
        self.page.goto(APP)

    def tearDown(self):
        self.browser.close()
        self.playwright.stop()

    def test_buscar_filtrar_y_agregar_con_cantidad_total_y_comprado(self):
        p = self.page
        p.goto(support.HTTP_APP)
        p.locator('#search').fill('Yerba')
        self.assertGreater(p.locator('#catalog-list [data-product-id]').count(), 0)
        p.locator('#category').select_option(label='Yerba y mate')
        self.assertGreater(p.locator('#catalog-list [data-product-id]').count(), 0)
        p.locator('#catalog-list [data-add]').first.click()
        row = p.locator('#shopping-list [data-product-id]').first
        self.assertTrue(row.is_visible())
        self.assertEqual(row.locator('[data-qty]').input_value(), '1')
        row.locator('[data-qty]').fill('3')
        row.locator('[data-qty]').dispatch_event('change')
        self.assertIn('$ 630', p.locator('#total').inner_text())
        row.locator('[data-bought]').check()
        self.assertIn('Comprado', row.inner_text())
        p.wait_for_function("JSON.parse(localStorage.getItem('la-lista-v1') || '{}')['yerba']?.bought === true")
        p.reload()
        self.assertEqual(p.locator('#shopping-list [data-product-id]').first.locator('[data-qty]').input_value(), '3')
        self.assertTrue(p.locator('#shopping-list [data-product-id]').first.locator('[data-bought]').is_checked())

    def test_cambiar_foto_y_persistir_tras_recarga(self):
        p = self.page
        p.goto(support.HTTP_APP)
        p.locator('[data-add="yerba"]').click()
        p.locator('#shopping-list [data-photo]').set_input_files({
            'name': 'foto-propia.png',
            'mimeType': 'image/png',
            'buffer': bytes.fromhex('89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4890000000b49444154789c636000020000050001a5f645400000000049454e44ae426082')
        })
        p.wait_for_function("document.querySelector('#shopping-list .item-photo')?.src.startsWith('data:image/jpeg')")
        image = p.locator('#shopping-list .item-photo').get_attribute('src')
        self.assertLess(len(image), 120000)
        p.reload()
        self.assertEqual(p.locator('#shopping-list .item-photo').get_attribute('src'), image)

    def test_catalogo_local_tiene_los_91_genericos_y_cada_tarjeta_su_dibujo(self):
        """El catálogo genérico (91 productos, una entrada por cosa que se compra).

        Antes esto sólo exigía que ninguna tarjeta quedara como hueco, porque
        los productos genéricos todavía no tenían imagen. Ahora la tienen: se
        exige que las 91 ilustraciones CARGUEN, y además que debajo siga
        estando el ícono de la categoría como red por si alguna falta.
        """
        p = self.page
        self.assertEqual(p.locator('#catalog-list [data-product-id]').count(), 91)
        self.assertEqual(p.locator('#catalog-count').inner_text(), '91 productos')
        # La copia embebida de file:// y productos.json describen lo mismo.
        catalogo = json.loads((pathlib.Path(__file__).resolve().parents[1] / 'productos.json').read_text())
        self.assertEqual(
            sorted(x['id'] for x in catalogo),
            sorted(p.evaluate("[...document.querySelectorAll('#catalog-list [data-product-id]')].map(n => n.dataset.productId)")),
        )
        p.goto(support.HTTP_APP)
        support.pasar_catalogo(p)
        estado = p.evaluate("""() => {
            const cajas = [...document.querySelectorAll('.product-photo')];
            let rotas = 0, huecos = 0, conDibujo = 0, conFoto = 0;
            for (const caja of cajas) {
                const img = caja.querySelector('img');
                const icono = caja.querySelector('.photo-icon svg');
                const visible = img && getComputedStyle(img).display !== 'none';
                const cargada = img && img.complete && img.naturalWidth > 0;
                if (img && img.complete && !cargada && visible) rotas++;
                if (cargada && visible) conFoto++;
                const iconoVisible = icono && icono.getBoundingClientRect().width > 0;
                if (iconoVisible) conDibujo++;
                if (!(cargada && visible) && !iconoVisible) huecos++;
            }
            return {total: cajas.length, rotas, huecos, conDibujo, conFoto};
        }""")
        self.assertEqual(estado['total'], 91)
        self.assertEqual(estado['rotas'], 0, 'ninguna imagen rota a la vista')
        self.assertEqual(estado['huecos'], 0, 'ninguna tarjeta sin foto ni ícono')
        self.assertEqual(estado['conFoto'], 91, 'cada producto muestra su ilustración')
        self.assertEqual(estado['conDibujo'], 91, 'el ícono de categoría sigue debajo de red')

    def test_cada_categoria_tiene_su_propio_icono(self):
        p = self.page
        dibujos = p.evaluate("""() => {
            const porCategoria = {};
            for (const card of document.querySelectorAll('#catalog-list [data-product-id]')) {
                const cat = card.querySelector('.product-category').textContent;
                const path = card.querySelector('.photo-icon svg').innerHTML;
                (porCategoria[cat] ||= new Set()).add(path);
            }
            return Object.fromEntries(Object.entries(porCategoria).map(([k, v]) => [k, [...v]]));
        }""")
        self.assertEqual(len(dibujos), 8, 'las ocho categorías del catálogo')
        for categoria, formas in dibujos.items():
            with self.subTest(categoria=categoria):
                self.assertEqual(len(formas), 1, 'un solo dibujo por categoría')
        todos = [formas[0] for formas in dibujos.values()]
        self.assertEqual(len(set(todos)), 8, 'ocho dibujos distintos, uno por categoría')

    def test_boton_agregar_es_clickeable_en_escritorio_ancho(self):
        p = self.page
        p.set_viewport_size({'width': 1440, 'height': 940})
        p.locator('[data-add="yerba"]').click(timeout=3000)
        self.assertEqual(p.locator('#list-count').inner_text(), '1 ítem')

    def test_subir_foto_tiene_foco_visible_en_teclado(self):
        """Por teclado se llega al botón de foto y Enter abre el selector.

        No se espera el diálogo nativo del sistema: Chromium lo abre o no según
        cómo contabilice el gesto del usuario, y eso hacía fallar este test 2 de
        cada 3 corridas (comprobado también en la versión publicada db59e99, así
        que no es de este cambio). Lo que importa es que el Enter llegue al
        input de archivo, que es lo que la app controla."""
        p = self.page
        p.goto(support.HTTP_APP)
        p.locator('[data-add="yerba"]').click()
        p.locator('[data-qty]').focus()
        p.keyboard.press('Tab')
        self.assertIn('photo-btn', p.evaluate('document.activeElement.className'))
        self.assertEqual(p.locator('.photo-btn').evaluate('el => getComputedStyle(el).outlineStyle'), 'solid')
        p.evaluate("""() => {
            window.__abrioSelector = false;
            const input = document.querySelector('#shopping-list [data-photo]');
            input.addEventListener('click', () => { window.__abrioSelector = true; });
        }""")
        p.keyboard.press('Enter')
        self.assertTrue(p.evaluate('window.__abrioSelector'),
                        'Enter sobre el botón de foto tiene que abrir el selector de archivo')

    def test_360px_sin_desborde_y_foco_por_teclado(self):
        p = self.page
        p.set_viewport_size({'width': 360, 'height': 780})
        self.assertLessEqual(p.evaluate('document.documentElement.scrollWidth'), 360)
        p.keyboard.press('Tab')
        self.assertEqual(p.evaluate('document.activeElement.id'), 'search')
        p.keyboard.press('Tab')
        self.assertEqual(p.evaluate('document.activeElement.id'), 'category')
        p.keyboard.press('Tab')
        # El interruptor Fotos/Dibujos vive con los otros controles, así que por
        # teclado se llega a él antes que a los 91 productos.
        self.assertEqual(p.evaluate('document.activeElement.id'), 'toggle-imagenes')
        p.keyboard.press('Tab')
        self.assertTrue(p.evaluate("document.activeElement.hasAttribute('data-add')"))


if __name__ == '__main__':
    unittest.main(verbosity=2)
