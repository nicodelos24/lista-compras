"""Pruebas funcionales con Chromium y Playwright (sin dependencias para la app)."""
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
        p.locator('#search').fill('Canarias')
        self.assertGreater(p.locator('#catalog-list [data-product-id]').count(), 0)
        p.locator('#category').select_option(label='Yerba y mate')
        self.assertGreater(p.locator('#catalog-list [data-product-id]').count(), 0)
        p.locator('#catalog-list [data-add]').first.click()
        row = p.locator('#shopping-list [data-product-id]').first
        self.assertTrue(row.is_visible())
        self.assertEqual(row.locator('[data-qty]').input_value(), '1')
        row.locator('[data-qty]').fill('3')
        row.locator('[data-qty]').dispatch_event('change')
        self.assertIn('$ 564', p.locator('#total').inner_text())
        row.locator('[data-bought]').check()
        self.assertIn('Comprado', row.inner_text())
        p.wait_for_function("JSON.parse(localStorage.getItem('la-lista-v1') || '{}')['yerba-canarias-1-kg']?.bought === true")
        p.reload()
        self.assertEqual(p.locator('#shopping-list [data-product-id]').first.locator('[data-qty]').input_value(), '3')
        self.assertTrue(p.locator('#shopping-list [data-product-id]').first.locator('[data-bought]').is_checked())

    def test_cambiar_foto_y_persistir_tras_recarga(self):
        p = self.page
        p.goto(support.HTTP_APP)
        p.locator('[data-add="yerba-canarias-1-kg"]').click()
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

    def test_catalogo_local_tiene_33_fotos_que_cargan(self):
        p = self.page
        self.assertEqual(p.locator('#catalog-list [data-product-id]').count(), 33)
        self.assertEqual(p.locator('#catalog-count').inner_text(), '33 productos')
        self.assertTrue(p.locator('.product-photo img').first.evaluate('img => img.complete && img.naturalWidth > 0'))

    def test_boton_agregar_es_clickeable_en_escritorio_ancho(self):
        p = self.page
        p.set_viewport_size({'width': 1440, 'height': 940})
        p.locator('[data-add="yerba-canarias-1-kg"]').click(timeout=3000)
        self.assertEqual(p.locator('#list-count').inner_text(), '1 ítem')

    def test_subir_foto_tiene_foco_visible_en_teclado(self):
        p = self.page
        p.goto(support.HTTP_APP)
        p.locator('[data-add="yerba-canarias-1-kg"]').click()
        p.locator('[data-qty]').focus()
        p.keyboard.press('Tab')
        self.assertEqual(p.evaluate('document.activeElement.className'), 'photo-btn')
        self.assertEqual(p.locator('.photo-btn').evaluate('el => getComputedStyle(el).outlineStyle'), 'solid')
        with p.expect_file_chooser() as chooser:
            p.keyboard.press('Enter')
        self.assertIsNotNone(chooser.value)

    def test_360px_sin_desborde_y_foco_por_teclado(self):
        p = self.page
        p.set_viewport_size({'width': 360, 'height': 780})
        self.assertLessEqual(p.evaluate('document.documentElement.scrollWidth'), 360)
        p.keyboard.press('Tab')
        self.assertEqual(p.evaluate('document.activeElement.id'), 'search')
        p.keyboard.press('Tab')
        self.assertEqual(p.evaluate('document.activeElement.id'), 'category')
        p.keyboard.press('Tab')
        self.assertTrue(p.evaluate("document.activeElement.hasAttribute('data-add')"))


if __name__ == '__main__':
    unittest.main(verbosity=2)
