"""Regresiones de la revisión visual móvil."""
import unittest
import tests.test_lista_compras as base


class MobileReviewTest(unittest.TestCase):
    setUp = base.ListaComprasTest.setUp
    tearDown = base.ListaComprasTest.tearDown
    def test_punto_de_marca_pegado_a_la_palabra(self):
        p = self.page
        gap = p.locator('.brand').evaluate("""brand => {
            const text = [...brand.childNodes].find(n => n.nodeType === Node.TEXT_NODE && n.textContent.includes('la lista'));
            const range = document.createRange(); range.selectNodeContents(text);
            return brand.lastElementChild.getBoundingClientRect().left - range.getBoundingClientRect().right;
        }""")
        self.assertLessEqual(gap, 2)

    def test_movimiento_reducido_omite_animacion_de_agregar(self):
        p = self.page
        p.emulate_media(reduced_motion='reduce')
        p.evaluate("() => { window.__animations = 0; document.querySelector('[data-add=\"yerba\"]').animate = function(){ window.__animations++ }; }")
        self.assertEqual(p.evaluate('window.__animations'), 0)
        p.locator('[data-add="yerba"]').evaluate('el => el.click()')
        self.assertEqual(p.evaluate('window.__animations'), 0)

    def test_rotulos_del_resumen_tienen_lectura_comoda(self):
        p = self.page
        p.locator('[data-add="yerba"]').click()
        size = p.locator('.summary-bottom').evaluate('el => parseFloat(getComputedStyle(el).fontSize)')
        self.assertGreaterEqual(size, 12)

    def test_quitar_da_deshacer_con_foto_cantidad_y_foco(self):
        p = self.page
        p.goto(base.support.HTTP_APP)
        p.set_viewport_size({'width': 360, 'height': 800})
        p.locator('[data-add="yerba"]').click()
        row = p.locator('#shopping-list [data-product-id]').first
        row.locator('[data-qty]').fill('3')
        row.locator('[data-qty]').dispatch_event('change')
        row.locator('[data-photo]').set_input_files({
            'name': 'propia.png', 'mimeType': 'image/png',
            'buffer': bytes.fromhex('89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4890000000b49444154789c636000020000050001a5f645400000000049454e44ae426082')
        })
        p.wait_for_function("document.querySelector('.item-photo')?.src.startsWith('data:image/jpeg')")
        photo = p.locator('.item-photo').get_attribute('src')
        p.locator('[data-remove]').focus()
        p.keyboard.press('Enter')
        self.assertEqual(p.locator('#shopping-list [data-product-id]').count(), 0)
        self.assertEqual(p.evaluate('document.activeElement.id'), 'undo-button')
        p.keyboard.press('Enter')
        row = p.locator('#shopping-list [data-product-id]').first
        self.assertEqual(row.locator('[data-qty]').input_value(), '3')
        self.assertEqual(row.locator('.item-photo').get_attribute('src'), photo)
        p.reload()
        self.assertEqual(p.locator('.item-photo').get_attribute('src'), photo)

    def test_vacio_ofrece_explorar_y_oculta_resumen_redundante(self):
        p = self.page
        p.set_viewport_size({'width': 360, 'height': 800})
        self.assertTrue(p.locator('.summary').is_hidden())
        p.get_by_role('button', name='Explorar productos').click()
        self.assertEqual(p.evaluate('document.activeElement.id'), 'search')
        p.locator('[data-add="yerba"]').click()
        self.assertTrue(p.locator('.summary').is_visible())

    def test_lista_con_producto_tiene_salto_de_teclado_antes_del_catalogo(self):
        p = self.page
        p.goto(base.support.HTTP_APP)
        p.set_viewport_size({'width': 360, 'height': 800})
        p.locator('[data-add="yerba"]').click()
        p.reload()
        # El salto aparece recién cuando la lista se pintó: esperarlo es parte
        # de lo que se prueba, no un parche de tiempos.
        p.wait_for_selector('#skip-list:not([hidden])', timeout=30000)
        p.keyboard.press('Tab')
        self.assertEqual(p.evaluate('document.activeElement.id'), 'skip-list')
        p.keyboard.press('Enter')
        self.assertTrue(p.evaluate("document.activeElement.hasAttribute('data-bought')"))

    def test_objetivos_tactiles_miden_al_menos_44(self):
        """El objetivo táctil incluye el área del ::before si la tiene: varios
        controles se ven chicos (para no tapar la ilustración ni estirar la fila)
        pero su zona de toque son 44 px. En móvil la miniatura es el botón de
        foto, así que se mide ésa y no el ícono de cámara, que está oculto."""
        p = self.page
        p.set_viewport_size({'width': 360, 'height': 800})
        p.locator('[data-add="yerba"]').click()
        p.wait_for_function("document.querySelector('.add-btn').getAnimations().length === 0")
        objetivos = p.evaluate("""() => {
            const objetivo = (el) => {
                const r = el.getBoundingClientRect();
                const cs = getComputedStyle(el, '::before');
                const usa = cs.content && cs.content !== 'none' && cs.content !== 'normal';
                if (usa && cs.width !== 'auto') return {width: parseFloat(cs.width),
                                                        height: parseFloat(cs.height)};
                return {width: r.width, height: r.height};
            };
            const visible = (sel) => [...document.querySelectorAll(sel)]
                .find(n => getComputedStyle(n).display !== 'none' && n.getClientRects().length);
            return Object.fromEntries(['.add-btn', '.check-wrap', '.remove-btn', '.item-photo-box']
                .map(sel => [sel, objetivo(visible(sel))]));
        }""")
        for selector, box in objetivos.items():
            with self.subTest(selector=selector):
                self.assertGreaterEqual(box['width'], 44, selector)
                self.assertGreaterEqual(box['height'], 44, selector)

    def test_catalogo_visible_en_primera_pantalla_360(self):
        p = self.page
        p.set_viewport_size({'width': 360, 'height': 800})
        hero_height = p.locator('.hero').bounding_box()['height']
        search_top = p.locator('#search').bounding_box()['y']
        first_bottom = p.locator('.product').first.bounding_box()
        first_bottom = first_bottom['y'] + first_bottom['height']
        print(f'layout360 hero={hero_height:.1f} search_y={search_top:.1f} first_bottom={first_bottom:.1f}')
        self.assertLessEqual(hero_height, 140)
        self.assertLessEqual(search_top, 460)
        self.assertLessEqual(first_bottom, 800)
