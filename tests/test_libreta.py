"""Modo Libreta: pestañas, el gesto de tachar, deshacer, teclado y modo discreto.

El tachado NO es un estado nuevo: es el mismo `bought` que usa Armar, así que
cada prueba comprueba también que los dos modos cuentan lo mismo.
"""
import json
import unittest

import tests.test_lista_compras as base

LISTA = {
    'yerba': {'qty': 1, 'bought': False},
    'leche': {'qty': 2, 'bought': False},
    'pan': {'qty': 1, 'bought': False},
    'fideos': {'qty': 3, 'bought': False},
}


class LibretaTest(unittest.TestCase):
    setUp = base.ListaComprasTest.setUp
    tearDown = base.ListaComprasTest.tearDown

    def abrir(self, lista=None, vista=None, ancho=390):
        """Siembra la lista y entra a la libreta por la pestaña, como el dueño."""
        p = self.page
        p.set_viewport_size({'width': ancho, 'height': 840})
        p.goto(base.support.HTTP_APP)
        p.evaluate(
            "d => { localStorage.setItem('la-lista-v1', d.lista);"
            "       if (d.vista) localStorage.setItem('la-libreta-v1', d.vista); }",
            {'lista': json.dumps(lista if lista is not None else LISTA),
             'vista': json.dumps(vista) if vista else None},
        )
        p.reload()
        p.locator('.tabbar [data-modo="libreta"]').click()
        p.locator('.line').first.wait_for()
        return p

    # ------------------------------------------------------------ pestañas
    def test_dos_pestanas_abajo_armar_y_libreta(self):
        p = self.abrir()
        tabs = p.locator('.tabbar button')
        self.assertEqual(tabs.count(), 2)
        self.assertEqual([tabs.nth(i).inner_text().strip() for i in range(2)], ['Armar', 'Libreta'])
        self.assertEqual(p.locator('.tabbar [data-modo="libreta"]').get_attribute('aria-current'), 'page')
        self.assertTrue(p.locator('#vista-libreta').is_visible())
        self.assertFalse(p.locator('#vista-armar').is_visible())
        # La barra queda al alcance del pulgar, abajo y con altura de toque.
        caja = p.locator('.tabbar').bounding_box()
        self.assertGreaterEqual(caja['y'] + caja['height'], 840 - 1)
        for i in range(2):
            self.assertGreaterEqual(tabs.nth(i).bounding_box()['height'], 44)
        p.locator('.tabbar [data-modo="armar"]').click()
        self.assertTrue(p.locator('#vista-armar').is_visible())
        self.assertFalse(p.locator('#vista-libreta').is_visible())

    # -------------------------------------------------------------- tachar
    def test_tocar_un_renglon_lo_tacha_dibuja_el_trazo_y_persiste(self):
        p = self.abrir()
        linea = p.locator('.line').first
        self.assertEqual(linea.get_attribute('aria-pressed'), 'false')
        self.assertEqual(
            linea.locator('.stroke path').evaluate('n => getComputedStyle(n).strokeDashoffset'), '1px')
        linea.click()
        self.assertEqual(linea.get_attribute('aria-pressed'), 'true')
        # El trazo se dibuja con stroke-dashoffset y queda en 0 al terminar.
        p.wait_for_function(
            "() => getComputedStyle(document.querySelector('.line[aria-pressed=\"true\"] .stroke path')).strokeDashoffset === '0px'",
            timeout=2000)
        duracion = linea.locator('.stroke path').evaluate(
            'n => getComputedStyle(n).transitionDuration')
        self.assertEqual(duracion, '0.18s')
        # Tachar ES comprar: el mismo estado que usa Armar, ya persistido.
        p.wait_for_function("JSON.parse(localStorage.getItem('la-lista-v1'))['yerba'].bought === true")
        p.reload()
        p.locator('.line').first.wait_for()
        self.assertEqual(p.locator('.line').first.get_attribute('aria-pressed'), 'true')
        p.locator('.tabbar [data-modo="armar"]').click()
        self.assertTrue(p.locator('#shopping-list [data-bought="yerba"]').is_checked())

    def test_arrastrar_el_dedo_sobre_el_renglon_tambien_tacha(self):
        p = self.abrir()
        linea = p.locator('.line').nth(1)
        caja = linea.bounding_box()
        y = caja['y'] + caja['height'] / 2
        p.mouse.move(caja['x'] + 10, y)
        p.mouse.down()
        for paso in range(1, 7):
            p.mouse.move(caja['x'] + 10 + paso * (caja['width'] - 20) / 6, y)
        p.mouse.up()
        self.assertEqual(linea.get_attribute('aria-pressed'), 'true')
        self.assertEqual(p.locator('.line[aria-pressed="true"]').count(), 1,
                         'el arrastre tacha ese renglón y no dispara además el click')

    def test_un_arrastre_vertical_scrollea_y_no_tacha(self):
        p = self.abrir()
        linea = p.locator('.line').first
        caja = linea.bounding_box()
        p.mouse.move(caja['x'] + 40, caja['y'] + caja['height'] / 2)
        p.mouse.down()
        for paso in range(1, 6):
            p.mouse.move(caja['x'] + 40, caja['y'] + caja['height'] / 2 + paso * 14)
        p.mouse.up()
        self.assertEqual(p.locator('.line[aria-pressed="true"]').count(), 0)

    # ------------------------------------------------------------ deshacer
    def test_deshacer_aparece_al_tachar_y_vuelve_atras(self):
        p = self.abrir()
        undo = p.locator('#libreta-undo')
        self.assertTrue(undo.is_hidden())
        p.locator('.line').first.click()
        self.assertTrue(undo.is_visible())
        self.assertEqual(undo.inner_text().strip(), 'deshacer')
        undo.click()
        self.assertEqual(p.locator('.line').first.get_attribute('aria-pressed'), 'false')
        self.assertTrue(undo.is_hidden())
        self.assertEqual(p.evaluate("JSON.parse(localStorage.getItem('la-lista-v1'))['yerba'].bought"), False)

    def test_deshacer_se_va_solo_a_los_seis_segundos(self):
        p = self.abrir()
        p.locator('.line').first.click()
        self.assertTrue(p.locator('#libreta-undo').is_visible())
        p.wait_for_timeout(4000)
        self.assertTrue(p.locator('#libreta-undo').is_visible(), 'a los 4 s todavía está')
        p.wait_for_selector('#libreta-undo', state='hidden', timeout=4000)
        # Se fue el deshacer, no el tachado.
        self.assertEqual(p.locator('.line').first.get_attribute('aria-pressed'), 'true')

    # ------------------------------------------------------------- teclado
    def test_espacio_tacha_y_control_z_deshace(self):
        p = self.abrir()
        linea = p.locator('.line').first
        linea.focus()
        p.keyboard.press('Space')
        self.assertEqual(linea.get_attribute('aria-pressed'), 'true')
        p.keyboard.press('Control+z')
        self.assertEqual(linea.get_attribute('aria-pressed'), 'false')

    # -------------------------------------------------------- cantidad ×N
    def test_la_cantidad_va_a_la_derecha_chiquita_y_en_gris(self):
        p = self.abrir()
        linea = p.locator('.line').nth(1)          # Leche ×2
        cant = linea.locator('.cant')
        self.assertEqual(cant.inner_text().strip(), '×2')
        datos = linea.evaluate("""n => {
            const e = n.querySelector('.entry'), c = n.querySelector('.cant');
            return {nombreX: e.getBoundingClientRect().right, cantX: c.getBoundingClientRect().left,
                    filaDerecha: n.getBoundingClientRect().right,
                    px: parseFloat(getComputedStyle(c).fontSize),
                    pxNombre: parseFloat(getComputedStyle(e).fontSize),
                    colorCant: getComputedStyle(c).color, colorNombre: getComputedStyle(e).color};
        }""")
        self.assertGreater(datos['cantX'], datos['nombreX'], 'la cantidad va después del nombre')
        self.assertLess(datos['filaDerecha'] - datos['cantX'], 60, 'pegada al margen derecho')
        self.assertLess(datos['px'], datos['pxNombre'], 'más chica que el nombre')
        self.assertNotEqual(datos['colorCant'], datos['colorNombre'], 'en gris lápiz, no en tinta')

    # ------------------------------------------------------- papel y modo
    def test_papel_oscuro_es_un_tema_no_esconde_nada(self):
        p = self.abrir()
        p.locator('#toggle-papel').click()
        self.assertEqual(p.evaluate("document.documentElement.dataset.papel"), 'oscuro')
        self.assertEqual(p.locator('.paper').evaluate('n => getComputedStyle(n).backgroundColor'),
                         'rgb(20, 20, 15)')
        # Sigue siendo la app: pestañas y total a la vista.
        self.assertTrue(p.locator('.tabbar').is_visible())
        self.assertTrue(p.locator('#libreta-foot').is_visible())
        self.assertIn('$', p.locator('#libreta-total').inner_text())

    def test_modo_discreto_esconde_marca_pestanas_contadores_y_precios(self):
        p = self.abrir()
        p.locator('#toggle-discreto').click()
        self.assertEqual(p.evaluate("document.documentElement.hasAttribute('data-discreto')"), True)
        for selector in ('.tabbar', '#libreta-foot', '.libreta-tools', '#vista-armar'):
            with self.subTest(selector=selector):
                self.assertTrue(p.locator(selector).is_hidden(), selector)
        self.assertNotIn('$', p.inner_text('body'), 'los precios son lo que delata')
        # La libreta sí se sigue leyendo.
        self.assertEqual(p.locator('.line').count(), len(LISTA))
        self.assertEqual(p.locator('.paper').evaluate('n => getComputedStyle(n).backgroundColor'),
                         'rgb(20, 20, 15)')
        # Y el tachado deja de animarse: nada que llame la atención.
        self.assertEqual(
            p.locator('.stroke path').first.evaluate('n => getComputedStyle(n).transitionDuration'), '0s')

    def test_del_modo_discreto_se_sale_con_escape_y_queda_guardado(self):
        p = self.abrir()
        p.locator('#toggle-discreto').click()
        self.assertTrue(p.locator('.tabbar').is_hidden())
        p.keyboard.press('Escape')
        self.assertEqual(p.evaluate("document.documentElement.hasAttribute('data-discreto')"), False)
        self.assertTrue(p.locator('.tabbar').is_visible())
        self.assertEqual(p.evaluate("JSON.parse(localStorage.getItem('la-libreta-v1')).discreto"), False)

    def test_la_vista_elegida_sobrevive_a_la_recarga(self):
        p = self.abrir()
        p.locator('#toggle-papel').click()
        p.reload()
        p.locator('.line').first.wait_for()
        self.assertEqual(p.evaluate("document.documentElement.dataset.modo"), 'libreta')
        self.assertEqual(p.evaluate("document.documentElement.dataset.papel"), 'oscuro')

    # ------------------------------------------------------ renglones y hoja
    def test_la_hoja_tiene_renglones_de_32px_y_la_letra_manuscrita(self):
        p = self.abrir()
        alturas = p.evaluate("[...document.querySelectorAll('.line')].map(n => Math.round(n.getBoundingClientRect().height))")
        self.assertEqual(set(alturas), {32}, 'un renglón por línea, 32 px como el papel')
        entrada = p.locator('.entry').first
        self.assertIn('Patrick Hand', entrada.evaluate('n => getComputedStyle(n).fontFamily'))
        self.assertGreaterEqual(parseo := parse_px(entrada.evaluate('n => getComputedStyle(n).fontSize')), 18)
        self.assertLessEqual(parseo, 20)
        # Escrito, no tipografiado: cada renglón con su propia inclinación.
        rotaciones = p.evaluate("[...document.querySelectorAll('.entry')].map(n => getComputedStyle(n).transform)")
        self.assertGreater(len(set(rotaciones)), 1, 'no todos los renglones iguales')
        # La fuente viaja dentro del archivo: ni un pedido a la red.
        self.assertEqual(p.evaluate("""() => performance.getEntriesByType('resource')
            .filter(r => /\\.(woff2?|ttf|otf)$/.test(r.name) || r.initiatorType === 'css' && /font/.test(r.name)).length"""), 0)

    def test_sin_productos_la_libreta_lo_dice_en_vez_de_quedar_en_blanco(self):
        p = self.page
        p.set_viewport_size({'width': 390, 'height': 840})
        p.goto(base.support.HTTP_APP)
        p.evaluate("localStorage.setItem('la-lista-v1', '{}')")
        p.reload()
        p.locator('.tabbar [data-modo="libreta"]').click()
        self.assertEqual(p.locator('.line').count(), 0)
        self.assertTrue(p.locator('#libreta-empty').is_visible())
        self.assertIn('Armar', p.locator('#libreta-empty').inner_text())


def parse_px(valor):
    return float(valor.replace('px', ''))


if __name__ == '__main__':
    unittest.main(verbosity=2)
