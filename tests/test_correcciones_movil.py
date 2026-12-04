"""Correcciones pedidas por Nico tras probar la app publicada en el celular.

1. Contador por producto en el catálogo (y − para bajar la cantidad).
2. «Tu lista» compacta: una fila por producto, ~72-88 px.
3. Modo discreto de la Libreta: salida visible, atrás del teléfono y recarga.
"""
import json
import unittest

import tests.test_lista_compras as base

LISTA = {'yerba': {'qty': 3, 'bought': False},
         'leche': {'qty': 1, 'bought': True},
         'aceite-de-oliva': {'qty': 2, 'bought': False}}

# El objetivo táctil puede ser el ::before (el control se ve chico para no tapar
# la ilustración, pero el dedo recibe 44 px). Esto mide lo que recibe el dedo.
AREA_TACTIL = """(sel) => {
  const el = document.querySelector(sel);
  if (!el) return null;
  const r = el.getBoundingClientRect();
  const cs = getComputedStyle(el, '::before');
  const usa = cs.content && cs.content !== 'none' && cs.content !== 'normal';
  if (usa && cs.width !== 'auto') return {w: parseFloat(cs.width), h: parseFloat(cs.height)};
  return {w: r.width, h: r.height};
}"""


class CorreccionesMovilTest(unittest.TestCase):
    setUp = base.ListaComprasTest.setUp
    tearDown = base.ListaComprasTest.tearDown

    def abrir(self, ancho=390, lista=None):
        p = self.page
        p.set_viewport_size({'width': ancho, 'height': 860})
        p.goto(base.support.HTTP_APP)
        p.evaluate("d => localStorage.setItem('la-lista-v1', d)",
                   json.dumps(lista if lista is not None else LISTA))
        p.reload()
        p.wait_for_function(
            "() => document.querySelectorAll('#catalog-list [data-product-id]').length === 91",
            timeout=30000)
        return p

    # ------------------------------------------------ 1. contador por producto
    def test_la_tarjeta_muestra_cuantas_unidades_hay_en_la_lista(self):
        for ancho in (390, 320):
            with self.subTest(ancho=ancho):
                p = self.abrir(ancho)
                conCuenta = p.locator('.product[data-product-id="yerba"] .cuenta')
                self.assertEqual(conCuenta.inner_text(), '3')
                self.assertTrue(conCuenta.is_visible())
                # Legible: no es un punto de 8 px.
                self.assertGreaterEqual(
                    conCuenta.evaluate('n => parseFloat(getComputedStyle(n).fontSize)'), 11)
                # Sin unidades en la lista no hay contador ni «−».
                sin = p.locator('.product[data-product-id="arroz"]')
                self.assertTrue(sin.locator('.cuenta').is_hidden())
                self.assertTrue(sin.locator('.menos-btn').is_hidden())

    def test_el_contador_no_cambia_el_tamano_de_la_tarjeta(self):
        p = self.abrir(320)
        tarjeta = p.locator('.product[data-product-id="arroz"]')
        alto_sin = tarjeta.bounding_box()['height']
        tarjeta.locator('.add-btn').click()
        p.wait_for_function(
            "() => !document.querySelector('.product[data-product-id=\"arroz\"] .cuenta').hidden")
        self.assertAlmostEqual(tarjeta.bounding_box()['height'], alto_sin, delta=0.5,
                               msg='la tarjeta mide igual con contador y sin él')

    def test_mas_suma_y_menos_resta_desde_la_tarjeta(self):
        p = self.abrir(390)
        tarjeta = p.locator('.product[data-product-id="arroz"]')
        tarjeta.locator('.add-btn').click()
        tarjeta.locator('.add-btn').click()
        self.assertEqual(tarjeta.locator('.cuenta').inner_text(), '2')
        self.assertEqual(p.evaluate("JSON.parse(localStorage.getItem('la-lista-v1')).arroz.qty"), 2)
        tarjeta.locator('.menos-btn').click()
        self.assertEqual(tarjeta.locator('.cuenta').inner_text(), '1')
        # Al llegar a cero el producto sale de la lista y el contador desaparece.
        tarjeta.locator('.menos-btn').click()
        self.assertTrue(tarjeta.locator('.cuenta').is_hidden())
        self.assertTrue(tarjeta.locator('.menos-btn').is_hidden())
        self.assertEqual(p.evaluate("JSON.parse(localStorage.getItem('la-lista-v1')).arroz"), None)

    def test_el_contador_sigue_a_lo_que_pasa_en_la_lista(self):
        p = self.abrir(390)
        self.assertEqual(p.locator('.product[data-product-id="yerba"] .cuenta').inner_text(), '3')
        fila = p.locator('#shopping-list [data-product-id="yerba"]')
        fila.locator('[data-qty]').fill('5')
        fila.locator('[data-qty]').dispatch_event('change')
        self.assertEqual(p.locator('.product[data-product-id="yerba"] .cuenta').inner_text(), '5')
        fila.locator('[data-remove]').click()
        self.assertTrue(p.locator('.product[data-product-id="yerba"] .cuenta').is_hidden())

    def test_mas_y_menos_conservan_44px_de_area_tactil(self):
        for ancho in (390, 320):
            with self.subTest(ancho=ancho):
                p = self.abrir(ancho)
                for sel in ('.add-btn', '.product.tiene .menos-btn'):
                    area = p.evaluate(AREA_TACTIL, sel)
                    self.assertGreaterEqual(area['w'], 44, sel)
                    self.assertGreaterEqual(area['h'], 44, sel)

    # ------------------------------------------------- 2. «Tu lista» compacta
    def test_cada_fila_de_la_lista_entra_en_un_renglon_compacto(self):
        for ancho in (390, 320):
            with self.subTest(ancho=ancho):
                p = self.abrir(ancho)
                filas = p.locator('#shopping-list .list-item')
                self.assertEqual(filas.count(), 3)
                for i in range(filas.count()):
                    alto = filas.nth(i).bounding_box()['height']
                    with self.subTest(fila=i):
                        self.assertGreaterEqual(alto, 60)
                        self.assertLessEqual(alto, 88, 'la fila dejó de ser compacta')

    def test_la_fila_tiene_todo_lo_que_hace_falta_y_nada_cortado(self):
        p = self.abrir(320)
        fila = p.locator('#shopping-list [data-product-id="yerba"]')
        self.assertEqual(fila.locator('[data-bought]').count(), 1)
        self.assertEqual(fila.locator('.item-photo-box').count(), 1)
        self.assertIn('Yerba', fila.locator('strong').inner_text())
        self.assertIn('Yerba', fila.locator('.line-cat').inner_text())
        self.assertIn('aprox.', fila.locator('.line-money').inner_text())
        self.assertEqual(fila.locator('[data-qty]').input_value(), '3')
        self.assertEqual(fila.locator('[data-remove]').count(), 1)
        # Nada se sale de la fila ni se pisa.
        self.assertTrue(p.evaluate("""() => {
            const f = document.querySelector('#shopping-list [data-product-id="yerba"]');
            const caja = f.getBoundingClientRect();
            return [...f.querySelectorAll('strong, .line-cat, .line-money, .qty')].every(n => {
                const r = n.getBoundingClientRect();
                return r.left >= caja.left - 1 && r.right <= caja.right + 1;
            });
        }"""), 'algún texto se sale de la fila')

    def test_subir_mi_foto_no_ocupa_un_renglon_propio(self):
        p = self.abrir(320)
        fila = p.locator('#shopping-list [data-product-id="yerba"]')
        # La miniatura ES el botón de foto: no hay un texto «Subir mi foto» suelto.
        self.assertNotIn('Subir mi foto', fila.inner_text())
        miniatura = fila.locator('.item-photo-box')
        self.assertEqual(miniatura.get_attribute('data-pick-photo'), 'yerba')
        self.assertIn('foto', (miniatura.get_attribute('aria-label') or '').lower())

    def test_los_controles_de_la_fila_mantienen_44px_tactiles(self):
        for ancho in (390, 320):
            with self.subTest(ancho=ancho):
                p = self.abrir(ancho)
                for sel in ('.check-wrap', '.item-photo-box', '.qty-label', '.remove-btn'):
                    area = p.evaluate(AREA_TACTIL, '#shopping-list ' + sel)
                    with self.subTest(sel=sel):
                        self.assertGreaterEqual(area['w'], 44, sel)
                        self.assertGreaterEqual(area['h'], 44, sel)

    def test_la_lista_no_desborda_a_lo_ancho(self):
        for ancho in (390, 320):
            with self.subTest(ancho=ancho):
                p = self.abrir(ancho)
                self.assertFalse(p.evaluate(
                    "() => document.documentElement.scrollWidth > document.documentElement.clientWidth"))

    # ------------------------------- 3. salida del modo discreto (bug de Nico)
    def entrar_en_discreto(self, ancho=390):
        p = self.abrir(ancho)
        p.locator('.tabbar [data-modo="libreta"]').click()
        p.locator('#toggle-discreto').click()
        self.assertTrue(p.evaluate("() => document.documentElement.hasAttribute('data-discreto')"))
        return p

    def test_el_modo_discreto_tiene_un_boton_visible_para_salir(self):
        for ancho in (390, 320):
            with self.subTest(ancho=ancho):
                p = self.entrar_en_discreto(ancho)
                salir = p.locator('#salir-discreto')
                self.assertTrue(salir.is_visible(), 'no hay salida visible')
                caja = salir.bounding_box()
                self.assertGreaterEqual(caja['height'], 44)
                self.assertGreaterEqual(caja['width'], 44)
                self.assertIn('Salir', salir.inner_text())
                salir.click()
                self.assertFalse(
                    p.evaluate("() => document.documentElement.hasAttribute('data-discreto')"))
                self.assertTrue(p.locator('.tabbar').is_visible(), 'volvió la app completa')

    def test_el_atras_del_telefono_sale_del_discreto_y_no_cierra_la_app(self):
        p = self.entrar_en_discreto()
        p.go_back()
        self.assertFalse(p.evaluate("() => document.documentElement.hasAttribute('data-discreto')"))
        # Seguimos dentro de la app, no en una página anterior ni en blanco.
        self.assertTrue(p.locator('.tabbar').is_visible())
        self.assertEqual(p.locator('#catalog-list [data-product-id]').count(), 91)

    def test_recargar_nunca_deja_atrapado_en_modo_discreto(self):
        p = self.entrar_en_discreto()
        p.reload()
        p.wait_for_function(
            "() => document.querySelectorAll('#catalog-list [data-product-id]').length === 91",
            timeout=30000)
        self.assertFalse(p.evaluate("() => document.documentElement.hasAttribute('data-discreto')"),
                         'al reabrir seguía en modo discreto')
        self.assertTrue(p.locator('.tabbar').is_visible())
        self.assertFalse(p.evaluate(
            "() => JSON.parse(localStorage.getItem('la-libreta-v1') || '{}').discreto === true"),
            'el modo discreto no se guarda: es de la sesión, no una preferencia')

    def test_el_circuito_completo_entrar_salir_entrar_atras_recargar(self):
        p = self.entrar_en_discreto()
        p.locator('#salir-discreto').click()
        self.assertFalse(p.evaluate("() => document.documentElement.hasAttribute('data-discreto')"))
        p.locator('#toggle-discreto').click()
        self.assertTrue(p.evaluate("() => document.documentElement.hasAttribute('data-discreto')"))
        p.go_back()
        self.assertFalse(p.evaluate("() => document.documentElement.hasAttribute('data-discreto')"))
        p.reload()
        p.wait_for_function(
            "() => document.querySelectorAll('#catalog-list [data-product-id]').length === 91",
            timeout=30000)
        self.assertFalse(p.evaluate("() => document.documentElement.hasAttribute('data-discreto')"))


if __name__ == '__main__':
    unittest.main(verbosity=2)
