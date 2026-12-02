"""Regresiones de la revisión visual móvil."""
import unittest
import tests.test_lista_compras as base


class MobileReviewTest(unittest.TestCase):
    setUp = base.ListaComprasTest.setUp
    tearDown = base.ListaComprasTest.tearDown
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
