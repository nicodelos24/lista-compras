#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Genera las 91 ilustraciones del catálogo de Lista-compras.

Por qué un generador y no una carpeta de fotos
----------------------------------------------
Las imágenes son obra propia del proyecto: se dibujan acá, en SVG, sobre una
rejilla de 96x96 y con una paleta cerrada. Eso resuelve de una sola vez los
cuatro problemas del pedido:

  · licencia      — no hay fuente de terceros que atribuir ni que caducar;
  · marcas        — es imposible que se cuele un logo: no hay fotos;
  · consistencia  — todas salen del mismo trazo y de la misma paleta;
  · peso          — ~0,7 kB por producto contra ~100 kB de una foto.

Salida:
  productos/<id>.svg      una ilustración por producto
  productos.json          el catálogo con archivo_imagen y texto_alternativo
  (el bloque embebido de index.html se actualiza con --index)

Uso:
  python3 herramientas/generar-imagenes.py [--index]
"""
import argparse
import json
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / 'productos'

# --------------------------------------------------------------- paleta
# Derivada del verde bosque y el menta que ya usa la app. Todos los tonos
# están desaturados a propósito: 91 dibujos juntos tienen que leerse como
# un catálogo, no como una bolsa de caramelos.
INK = '#1f4d3d'      # contorno, siempre el mismo
BLA = '#ffffff'
MEN = '#dcecdf'      # cuerpo neutro
MEN2 = '#bcdcc7'     # tapa / sombra del neutro
CRE = '#f2e7cc'      # harinas, lácteos claros
TRI = '#e3cb97'      # cereal, galletita
PAN = '#d79a62'      # pan, batata, horneado
COB = '#c8763c'      # zanahoria, naranja
ROJ = '#c75a48'      # tomate, salsas
VIN = '#8e3b4e'      # vino, membrillo
VER = '#8dba74'      # verdura
VER2 = '#6b9d58'     # verdura oscura
AGU = '#c3dbe8'      # agua
AZU = '#7fa9c6'      # limpieza fría
AZU2 = '#4f7f9e'
LIL = '#b4aacd'      # perfumería
AMA = '#efcd72'      # manteca, aceite, banana
CAF = '#8a5a3c'      # café, cacao
CAF2 = '#b5804f'     # dulce de leche
GRI = '#cfd6d2'      # metal, aluminio
ROS = '#e6b9b4'      # jabón, higiene

# Segundo nivel: las sombras y luces de los tonos de arriba. Están acá y no
# sueltas en cada dibujo para que la paleta sea de verdad cerrada — el test
# `test_la_paleta_es_cerrada` falla si un dibujo inventa un color propio.
GRANO = '#cbb98d'    # grano claro sobre crema
TRI_S = '#c6a86f'    # trigo, sombra
TRI_D = '#a8894f'    # trigo, oscuro
AMA_S = '#d7ab45'    # ámbar, sombra
AMA_D = '#a8812f'    # ámbar, oscuro
AMA_C = '#f7e3a6'    # ámbar, claro
VER_D = '#55803f'    # verde, oscuro
VER_C = '#aed49a'    # verde, claro
VER_P = '#cdd468'    # verde pera
MEN_C = '#a8cbb4'    # menta, lado en sombra
CAF_D = '#6d4328'    # café, oscuro
CAF_M = '#a9633e'    # café medio: lenteja, poroto
ROJ_D = '#a3473a'    # rojo, oscuro
ROJ_C = '#e07a63'    # rojo, claro
VIN_C = '#a9566a'    # vino, claro
VIN_D = '#5f2a38'    # vino, oscuro
COB_C = '#dc9560'    # cobre, claro
AZU_D = '#4f7f9e'    # azul, oscuro
AZU_C = '#9dc0d6'    # azul, claro
CRE_C = '#f0dcc6'    # crema, claro
CRE_S = '#e7cfa6'    # crema, sombra
LIL_C = '#c9c0de'    # lila, claro
ROS_C = '#f0d2cd'    # rosa, claro
ROS_D = '#dba8a2'    # rosa, oscuro

PALETA = (INK, BLA, MEN, MEN2, CRE, TRI, PAN, COB, ROJ, VIN, VER, VER2, AGU,
          AZU, LIL, AMA, CAF, CAF2, GRI, ROS, GRANO, TRI_S, TRI_D, AMA_S,
          AMA_D, AMA_C, VER_D, VER_C, VER_P, MEN_C, CAF_D, CAF_M, ROJ_D,
          ROJ_C, VIN_C, VIN_D, COB_C, AZU_D, AZU_C, CRE_C, CRE_S, LIL_C,
          ROS_C, ROS_D)

CABECERA = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96" '
            'width="96" height="96" role="img" aria-label="{alt}">'
            '<g fill="none" stroke="' + INK + '" stroke-width="3" '
            'stroke-linejoin="round" stroke-linecap="round">')
PIE = '</g></svg>'


# ------------------------------------------------------- piezas sueltas
def plano(d, relleno):
    return f'<path d="{d}" fill="{relleno}"/>'


def linea(d, ancho: float = 3):
    return f'<path d="{d}" stroke-width="{ancho}"/>'


def punto(cx, cy, r, color):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}" stroke="none"/>'


def elipse(cx, cy, rx, ry, color, rot=None):
    t = f' transform="rotate({rot} {cx} {cy})"' if rot else ''
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{color}"{t}/>'


def elipsep(cx, cy, rx, ry, color, rot=None):
    """Elipse decorativa: sin contorno, para granos y burbujas chicas."""
    t = f' transform="rotate({rot} {cx} {cy})"' if rot else ''
    return (f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{color}" '
            f'stroke="none"{t}/>')


# ---------------------------------------------------------- arquetipos
# Cada arquetipo deja un hueco claro en el centro para el motivo que
# distingue al producto; sin eso, 26 productos de Almacén serían 26 bolsas
# iguales, que es exactamente el problema que vinimos a resolver.

def bolsa(cuerpo, sello, dentro=''):
    """Bolsa de pie con sello arriba y ventana blanca. Centro: (48, 54)."""
    return (plano('M28 16h40v11H28z', sello) +
            plano('M26 27h44l-4 46a7 7 0 0 1-7 6H37a7 7 0 0 1-7-6z', cuerpo) +
            plano('M36 43h24v22H36z', BLA) + dentro)


def botella(cuerpo, tapa, etiqueta, dentro=''):
    """Botella de hombro alto. Etiqueta: (48, 62)."""
    return (plano('M39 9h18v11H39z', tapa) +
            plano('M41 20h14v6c0 5 9 8 9 17v37a7 7 0 0 1-7 7H39a7 7 0 0 1-7-7V43'
                  'c0-9 9-12 9-17z', cuerpo) +
            plano('M32 52h32v20H32z', etiqueta) + dentro)


def botella_gatillo(cuerpo, etiqueta, dentro=''):
    """Pulverizador con gatillo. Etiqueta: (48, 62)."""
    return (plano('M44 10h10v10H44z', MEN2) +
            plano('M44 12h-14l-4 8h18z', MEN2) +
            linea('M30 20v7') +
            plano('M38 20h20c5 0 7 4 7 9v45a6 6 0 0 1-6 6H37a6 6 0 0 1-6-6V29'
                  'c0-5 2-9 7-9z', cuerpo) +
            plano('M33 50h30v22H33z', etiqueta) + dentro)


def lata(cuerpo, tapa, banda, dentro='', alta=False):
    """Lata cilíndrica. Banda: (48, 52) o (48, 50) si es alta."""
    y, h = (20, 56) if alta else (28, 48)
    return (plano(f'M29 {y}h38v{h - 6}a6 6 0 0 1-6 6H35a6 6 0 0 1-6-6z', cuerpo) +
            elipse(48, y, 19, 6.5, tapa) +
            plano(f'M29 {y + 16}h38v18H29z', banda) + dentro)


def frasco(cuerpo, tapa, relleno, dentro=''):
    """Frasco con tapa a rosca. Contenido: (48, 60)."""
    return (plano('M33 11h30v11H33z', tapa) +
            plano('M37 22h22v6H37z', tapa) +
            plano('M31 28h34v40a9 9 0 0 1-9 9H40a9 9 0 0 1-9-9z', cuerpo) +
            plano('M31 46h34v22a9 9 0 0 1-9 9H40a9 9 0 0 1-9-9z', relleno) + dentro)


def pote(cuerpo, tapa, dentro=''):
    """Pote de yogur / queso crema, tronco invertido. Centro: (48, 56)."""
    return (plano('M27 28h42v8H27z', tapa) +
            plano('M30 36h36l-4 36a7 7 0 0 1-7 6H41a7 7 0 0 1-7-6z', cuerpo) + dentro)


def caja(frente, tapa, lado, dentro=''):
    """Caja en tres cuartos. Frente: (46, 54)."""
    return (plano('M27 31h38v46H27z', frente) +
            plano('M27 31l9-10h38l-9 10z', tapa) +
            plano('M65 31l9-10v46l-9 10z', lado) + dentro)


def caja_baja(frente, tapa, lado, dentro=''):
    """Caja chata (gelatina, toallitas). Frente: (46, 60)."""
    return (plano('M27 45h38v32H27z', frente) +
            plano('M27 45l9-10h38l-9 10z', tapa) +
            plano('M65 45l9-10v32l-9 10z', lado) + dentro)


def paquete(cuerpo, crimp, dentro=''):
    """Envoltorio tipo flow-pack con los extremos plegados. Centro: (48, 49)."""
    return (plano('M24 34h48v30H24z', cuerpo) +
            plano('M24 34l-8-5v40l8-5z', crimp) +
            plano('M72 34l8-5v40l-8-5z', crimp) + dentro)


def pomo(cuerpo, tapa, dentro=''):
    """Pomo con el extremo plegado abajo. Centro: (48, 44)."""
    return (plano('M40 9h16v11H40z', tapa) +
            plano('M37 20h22v44l4 14H33l4-14z', cuerpo) +
            linea('M33 78h30') + dentro)


def rollo(papel, tapa, nucleo, alto=False):
    """Rollo de papel visto de frente."""
    y = 24 if alto else 30
    return (plano(f'M31 {y}h34v{76 - y}a5 5 0 0 1-5 5H36a5 5 0 0 1-5-5z', papel) +
            elipse(48, y, 17, 7, tapa) +
            elipse(48, y, 6, 2.6, nucleo))


def brick(frente, tapa, dentro=''):
    """Cartón tetra. Frente: (48, 55)."""
    return (plano('M32 28h32v50H32z', frente) +
            plano('M32 28l6-9h32l-6 9z', tapa) +
            plano('M64 28l6-9v50l-6 9z', tapa) + dentro)


def carton_leche(frente, techo, dentro=''):
    """Cartón de leche con techito a dos aguas. Frente: (48, 58)."""
    return (plano('M31 36h34v42H31z', frente) +
            plano('M31 36l17-18 17 18z', techo) +
            linea('M48 18v7') + dentro)


def redondo(color, hoja=None, r=25, cy=55, tallo=True):
    """Fruta o verdura redonda, con tallo y hoja opcional."""
    piezas = [f'<circle cx="48" cy="{cy}" r="{r}" fill="{color}"/>']
    if tallo:
        piezas.append(linea(f'M48 {cy - r}v-7'))
    if hoja:
        piezas.append(plano(f'M48 {cy - r - 3}c6-8 16-8 16-8s0 10-9 11-7-3-7-3z', hoja))
    return ''.join(piezas)


# ------------------------------------------------------------- motivos
def granos(color, y=54):
    return ''.join(elipsep(x, y + dy, 4.4, 2.6, color, rot)
                   for x, dy, rot in [(43, -5, -20), (53, -5, 18), (41, 2, 15),
                                      (50, 3, -14), (56, 1, 25), (45, 8, -8)])


def puntitos(color, y=54):
    return ''.join(punto(x, y + dy, 1.7, color)
                   for x, dy in [(42, -5), (48, -6), (54, -4), (44, 1), (51, 2),
                                 (57, 0), (42, 7), (48, 8), (54, 6)])


def ondas(color):
    return ''.join(f'<path d="M30 {y}c5-4 9 4 14 0s9-4 14 0 9 4 12 0" '
                   f'stroke="{color}" stroke-width="3.2" fill="none"/>'
                   for y in (42, 50, 58))


def espiga(color):
    return (f'<path d="M48 66V42" stroke="{color}" stroke-width="3"/>' +
            ''.join(f'<path d="M48 {y}c-6 0-9-3-9-6 4 0 9 2 9 6z" fill="{color}" '
                    f'stroke="none"/><path d="M48 {y}c6 0 9-3 9-6-4 0-9 2-9 6z" '
                    f'fill="{color}" stroke="none"/>' for y in (48, 55, 62)))


def cubos(color):
    return ''.join(f'<rect x="{x}" y="{y}" width="9" height="9" fill="{color}" '
                   f'stroke="{INK}" stroke-width="2"/>'
                   for x, y in [(39, 45), (50, 45), (39, 56), (50, 56)])


def burbujas(color, puntos_=((38, 40), (48, 34), (58, 41), (43, 29), (54, 27))):
    return ''.join(f'<circle cx="{x}" cy="{y}" r="3.4" fill="{color}" '
                   f'stroke="{INK}" stroke-width="2"/>' for x, y in puntos_)


def girasol(petalo, centro):
    import math
    p = ''.join(
        f'<ellipse cx="{48 + 8.5 * math.cos(math.radians(a)):.1f}" '
        f'cy="{54 + 8.5 * math.sin(math.radians(a)):.1f}" rx="4.6" ry="2.9" '
        f'fill="{petalo}" stroke="none" '
        f'transform="rotate({a} {48 + 8.5 * math.cos(math.radians(a)):.1f} '
        f'{54 + 8.5 * math.sin(math.radians(a)):.1f})"/>'
        for a in range(0, 360, 45))
    return p + punto(48, 54, 5, centro)


def aceitunas(color, hueso):
    return ''.join(elipsep(x, y, 5.4, 6.6, color) + punto(x, y, 1.9, hueso)
                   for x, y in [(43, 56), (54, 52), (49, 64)])


def rodajas(color):
    return ''.join(f'<path d="M{x} 48a6 6 0 0 1 12 0 6 6 0 0 1-12 0z" fill="{color}" '
                   f'stroke="{INK}" stroke-width="2"/>' for x in (36, 50))


# ------------------------------------------------------------- catálogo
# (id, nombre, categoria, precio, texto alternativo, dibujo)
# El precio y el nombre vienen del catálogo aprobado: este script NO los
# cambia, sólo les agrega la ilustración y el texto alternativo.
P = []


def add(id_, nombre, cat, precio, alt, dibujo):
    P.append({'id': id_, 'nombre': nombre, 'categoria': cat, 'precio_uyu': precio,
              'alt': alt, 'svg': dibujo})


# --- Almacén -----------------------------------------------------------
add('arroz', 'Arroz', 'Almacén', 75, 'Bolsa de arroz con granos a la vista',
    bolsa(CRE, MEN2, granos(GRANO)))
add('fideos', 'Fideos', 'Almacén', 65, 'Paquete de fideos largos',
    paquete(TRI, TRI_S, ondas(TRI_D)))
add('polenta', 'Polenta', 'Almacén', 45, 'Paquete de polenta de maíz',
    bolsa(AMA, AMA_S, puntitos(AMA_D)))
add('harina', 'Harina', 'Almacén', 60, 'Bolsa de harina con una espiga de trigo',
    bolsa(CRE, MEN2, espiga(TRI_S)))
add('pan', 'Pan', 'Almacén', 50, 'Pan casero con tres cortes arriba',
    plano('M20 56c0-14 12-24 28-24s28 10 28 24c0 10-7 16-28 16s-28-6-28-16z', PAN) +
    linea('M34 44l6-8M46 42l6-8M58 44l6-8'))
add('aceite-girasol', 'Aceite girasol', 'Almacén', 110,
    'Botella de aceite de girasol', botella(AMA, AMA_S, BLA, girasol(AMA, CAF)))
add('aceite-de-oliva', 'Aceite de oliva', 'Almacén', 280,
    'Botella de aceite de oliva', botella(VER2, VER_D, BLA,
                                          aceitunas(VER, VER_D)))
add('azucar', 'Azúcar', 'Almacén', 55, 'Bolsa de azúcar con terrones',
    bolsa(BLA, MEN2, cubos(MEN)))
add('sal', 'Sal', 'Almacén', 25, 'Salero con sal cayendo',
    plano('M34 36h28l4 34a8 8 0 0 1-8 9H38a8 8 0 0 1-8-9z', BLA) +
    plano('M36 22h24v14H36z', MEN2) +
    ''.join(punto(x, y, 1.8, INK) for x, y in [(43, 29), (48, 27), (53, 29), (48, 32)]) +
    puntitos(MEN2, 62))
add('cafe', 'Café', 'Almacén', 230, 'Frasco de café en grano',
    frasco(CRE, CAF, CAF,
           ''.join(elipsep(x, y, 5, 6.4, CAF_D, r) +
                   f'<path d="M{x} {y - 5}v10" stroke="{CAF2}" stroke-width="1.8" '
                   f'transform="rotate({r} {x} {y})"/>'
                   for x, y, r in [(42, 58, -18), (54, 55, 14), (48, 68, 4)])))
add('te', 'Té', 'Almacén', 95, 'Caja de té con un saquito colgando',
    caja(MEN, MEN2, MEN_C,
         plano('M40 46h14l-3 16H43z', BLA) + linea('M47 46v-9h8', 2.4)))
add('miel', 'Miel', 'Almacén', 140, 'Frasco de miel',
    frasco(CRE, AMA, AMA, plano('M40 54c4 4 12 4 16 0v12a8 8 0 0 1-16 0z', AMA_S)))
add('dulce-de-membrillo', 'Dulce de membrillo', 'Almacén', 100,
    'Pan de dulce de membrillo cortado',
    plano('M22 40h52v32H22z', VIN) + plano('M22 40l6-8h52l-6 8z', VIN_C) +
    plano('M74 40l6-8v32l-6 8z', VIN_C) + linea('M40 40v32M58 40v32', 2.4))
add('dulce-de-batata', 'Dulce de batata', 'Almacén', 90,
    'Pan de dulce de batata cortado',
    plano('M22 40h52v32H22z', COB) + plano('M22 40l6-8h52l-6 8z', COB_C) +
    plano('M74 40l6-8v32l-6 8z', COB_C) + linea('M40 40v32M58 40v32', 2.4))
add('lentejas', 'Lentejas', 'Almacén', 70, 'Bolsa de lentejas',
    bolsa(MEN, MEN2, ''.join(elipsep(x, y, 4.2, 3.4, CAF_M)
                             for x, y in [(42, 48), (53, 49), (47, 56), (57, 57),
                                          (41, 59), (50, 62)])))
add('porotos', 'Porotos', 'Almacén', 85, 'Bolsa de porotos',
    bolsa(CRE, MEN2, ''.join(elipsep(x, y, 5.2, 3.2, CAF_M, r)
                             for x, y, r in [(43, 48, -25), (54, 50, 20),
                                             (46, 58, 12), (56, 60, -18)])))
add('gofio', 'Gofio', 'Almacén', 105, 'Paquete de gofio con el polvo tostado',
    bolsa(TRI, TRI_S,
          plano('M37 63c2-9 6-14 11-14s9 5 11 14z', TRI_D) +
          ''.join(punto(x, y, 1.6, TRI_D)
                  for x, y in [(42, 47), (48, 45), (54, 48)])))
add('cacao', 'Cacao', 'Almacén', 170, 'Lata de cacao en polvo',
    lata(CAF2, CAF, CAF, puntitos(CRE_C, 52)))
add('pure-de-tomate', 'Puré de tomate', 'Almacén', 55, 'Caja de puré de tomate',
    brick(ROJ, ROJ_D, redondo(ROJ_C, VER, r=11, cy=56, tallo=False)))
add('atun', 'Atún', 'Almacén', 100, 'Lata de atún con anilla',
    plano('M22 44h52v20a8 8 0 0 1-8 8H30a8 8 0 0 1-8-8z', MEN) +
    elipse(48, 44, 26, 9, GRI) +
    f'<circle cx="48" cy="44" r="7" fill="none" stroke="{INK}" stroke-width="2.6"/>' +
    linea('M22 58h52', 2.4))
add('mayonesa', 'Mayonesa', 'Almacén', 110, 'Pomo de mayonesa',
    pomo(CRE, MEN2, plano('M40 34h16v18H40z', AMA)))
add('ketchup', 'Ketchup', 'Almacén', 95, 'Pomo de kétchup',
    pomo(ROJ, ROJ_D, plano('M40 34h16v18H40z', BLA)))
add('vinagre', 'Vinagre', 'Almacén', 50, 'Botella de vinagre',
    plano('M41 9h14v11H41z', MEN2) +
    plano('M43 20h10v10c0 4 7 7 7 14v32a7 7 0 0 1-7 7H43a7 7 0 0 1-7-7V44'
          'c0-7 7-10 7-14z', AMA) +
    plano('M36 56h24v16H36z', BLA) + linea('M41 64h14', 2.4))
add('gelatina', 'Gelatina', 'Almacén', 35, 'Caja de gelatina',
    caja_baja(ROJ, ROJ_D, ROJ_C,
              plano('M38 54h18v10a9 9 0 0 1-18 0z', ROJ_C) + linea('M38 54h18', 2.4)))
add('salchichas', 'Salchichas', 'Almacén', 130, 'Paquete de salchichas',
    plano('M24 30h48v40H24z', BLA) +
    ''.join(plano(f'M32 {y}h32a5 5 0 0 1 0 10H32a5 5 0 0 1 0-10z', ROS)
            for y in (36, 48, 60)))
add('aceitunas', 'Aceitunas', 'Almacén', 95, 'Frasco de aceitunas',
    frasco(MEN, VER2, VER_C, aceitunas(VER, VER_D)))

# --- Bebidas -----------------------------------------------------------
add('agua-sin-gas', 'Agua sin gas', 'Bebidas', 82, 'Botella de agua sin gas',
    botella(AGU, AZU, BLA, linea('M48 56c-4 5-6 8-6 11a6 6 0 0 0 12 0c0-3-2-6-6-11z', 2.6)))
add('agua-con-gas', 'Agua con gas', 'Bebidas', 79, 'Botella de agua con gas',
    botella(AGU, VER2, BLA, ''.join(punto(x, y, 2.2, AZU2)
                                    for x, y in [(42, 58), (48, 62), (54, 57),
                                                 (45, 67), (53, 68)])))
add('gaseosa', 'Gaseosa', 'Bebidas', 148, 'Botella de gaseosa',
    botella(CAF, ROJ, BLA, burbujas(AGU, ((41, 60), (49, 57), (56, 62), (46, 68)))))
add('jugo-en-polvo', 'Jugo en polvo', 'Bebidas', 35, 'Sobre de jugo en polvo',
    plano('M28 26h40v44H28z', COB) + linea('M28 34h40M28 62h40', 2.4) +
    plano('M40 40h16v16H40z', BLA) + punto(48, 48, 5, COB))
add('jugo-saborizado', 'Jugo saborizado', 'Bebidas', 118, 'Botella de jugo saborizado',
    botella(AMA, COB, BLA, redondo(COB, VER, r=9, cy=62, tallo=False)))
add('cerveza', 'Cerveza', 'Bebidas', 90, 'Botella de cerveza',
    plano('M43 8h10v8H43z', ROJ) +
    plano('M43 16h10v10c0 5 8 8 8 17v30a7 7 0 0 1-7 7H42a7 7 0 0 1-7-7V43'
          'c0-9 8-12 8-17z', CAF) +
    plano('M35 54h26v18H35z', TRI) + linea('M41 63h14', 2.4))
add('vino', 'Vino', 'Bebidas', 220, 'Botella de vino',
    plano('M43 8h10v9H43z', VIN_D) +
    plano('M42 17h12v18c0 4 8 7 8 16v29a7 7 0 0 1-7 7H41a7 7 0 0 1-7-7V51'
          'c0-9 8-12 8-16z', VIN) +
    plano('M34 58h28v16H34z', CRE) + linea('M40 66h16', 2.4))
add('energizante', 'Energizante', 'Bebidas', 85, 'Lata de bebida energizante',
    lata(AZU, GRI, AZU_D, plano('M50 42l-9 14h7l-4 12 12-16h-7z', AMA), alta=True))

# --- Galletitas y alfajores -------------------------------------------
add('alfajor', 'Alfajor', 'Galletitas y alfajores', 65,
    'Alfajor bañado, cortado al medio',
    f'<circle cx="48" cy="48" r="26" fill="{CAF}"/>' +
    plano('M22 44h52v8H22z', CAF2) + linea('M22 48h52', 2.4) +
    f'<circle cx="48" cy="48" r="26" fill="none" stroke="{INK}" stroke-width="3"/>')
add('galletitas-rellenas', 'Galletitas rellenas', 'Galletitas y alfajores', 30,
    'Paquete de galletitas rellenas',
    paquete(CAF, CAF_D,
            f'<circle cx="48" cy="49" r="13" fill="{CAF2}"/>' +
            plano('M35 46h26v6H35z', BLA) +
            ''.join(punto(x, y, 1.5, CAF_D)
                    for x, y in [(43, 42), (53, 42), (43, 56), (53, 56)])))
add('galletitas-surtidas', 'Galletitas surtidas', 'Galletitas y alfajores', 155,
    'Caja de galletitas surtidas',
    caja_baja(MEN, MEN2, MEN_C,
              f'<circle cx="38" cy="60" r="7" fill="{TRI}"/>'
              f'<circle cx="52" cy="58" r="7" fill="{CAF2}"/>'
              f'<rect x="42" y="66" width="14" height="8" fill="{PAN}" '
              f'stroke="{INK}" stroke-width="2.4"/>'))
add('galletita-maria', 'Galletita maría', 'Galletitas y alfajores', 90,
    'Paquete de galletitas tipo maría',
    paquete(CRE, MEN2,
            f'<circle cx="48" cy="49" r="13" fill="{TRI}"/>' + puntitos(TRI_S, 49)))
add('galletitas-banadas', 'Galletitas bañadas', 'Galletitas y alfajores', 100,
    'Paquete de galletitas bañadas en chocolate',
    paquete(CAF2, CAF,
            f'<circle cx="48" cy="49" r="13" fill="{CAF}"/>' +
            linea('M40 44c3 3 5 3 8 0s5-3 8 0', 2.6) +
            linea('M40 54c3 3 5 3 8 0s5-3 8 0', 2.6)))
add('bizcochos', 'Bizcochos', 'Galletitas y alfajores', 60, 'Bizcochos de panadería',
    plano('M18 52c0-8 6-12 12-12 2-6 8-8 12-5 4-5 12-5 16 0 4-3 10-1 12 5 6 0 10 4 10 12'
          'c0 10-10 16-31 16s-31-6-31-16z', PAN) +
    linea('M30 52h36', 2.6))
add('tostadas', 'Tostadas', 'Galletitas y alfajores', 85, 'Paquete de tostadas',
    paquete(CRE, MEN2,
            f'<rect x="36" y="38" width="24" height="22" rx="3" fill="{TRI}"/>' +
            f'<rect x="40" y="44" width="24" height="22" rx="3" fill="{PAN}" '
            f'stroke="{INK}" stroke-width="3"/>'))
add('galletitas-de-agua', 'Galletitas de agua', 'Galletitas y alfajores', 70,
    'Paquete de galletitas de agua',
    paquete(MEN, MEN2,
            f'<rect x="37" y="38" width="22" height="22" rx="2" fill="{CRE}"/>' +
            puntitos(MEN_C, 49)))

# --- Lácteos -----------------------------------------------------------
add('leche', 'Leche', 'Lácteos', 65, 'Cartón de leche',
    carton_leche(BLA, MEN, plano('M38 52h20v16H38z', AGU)))
add('yogur', 'Yogur', 'Lácteos', 90, 'Pote de yogur',
    pote(BLA, ROS, plano('M36 48h24l-2 18a6 6 0 0 1-6 5h-8a6 6 0 0 1-6-5z', ROS)))
add('queso', 'Queso', 'Lácteos', 320, 'Cuña de queso con ojos',
    plano('M48 20 84 76H12z', AMA) +
    plano('M12 76h72l-4 8H16z', AMA_S) +
    ''.join(punto(x, y, 3.4, AMA_S)
            for x, y in [(48, 44), (38, 62), (58, 62), (48, 70)]))
add('queso-crema', 'Queso crema', 'Lácteos', 190, 'Pote de queso crema',
    pote(BLA, MEN2, plano('M36 48h24l-2 18a6 6 0 0 1-6 5h-8a6 6 0 0 1-6-5z', CRE)))
add('queso-rallado', 'Queso rallado', 'Lácteos', 250, 'Sobre de queso rallado',
    bolsa(BLA, AMA, ''.join(elipsep(x, y, 4.6, 2, AMA, r)
                            for x, y, r in [(42, 48, -20), (53, 50, 15), (45, 55, 10),
                                            (55, 57, -15), (48, 61, 5)])))
add('manteca', 'Manteca', 'Lácteos', 107, 'Pan de manteca en su envoltorio',
    plano('M16 44h44v28H16z', BLA) + plano('M16 44l6-8h44l-6 8z', MEN2) +
    plano('M16 72l6 8h44l-6-8z', MEN2) +
    plano('M60 38h22v30H60z', AMA) + plano('M60 38l6-6h22l-6 6z', AMA_C) +
    linea('M60 38v30', 2.4))
add('dulce-de-leche', 'Dulce de leche', 'Lácteos', 135, 'Pote de dulce de leche',
    pote(CRE, CAF2, plano('M36 48h24l-2 18a6 6 0 0 1-6 5h-8a6 6 0 0 1-6-5z', CAF2)))
add('crema-de-leche', 'Crema de leche', 'Lácteos', 85, 'Cartón de crema de leche',
    brick(BLA, MEN2, plano('M38 48h20v18H38z', CRE) + linea('M40 57h16', 2.4)))
add('flan', 'Flan', 'Lácteos', 70, 'Flan con caramelo en un plato',
    plano('M30 44h36l-5 26a8 8 0 0 1-8 6H43a8 8 0 0 1-8-6z', AMA) +
    plano('M30 44h36l-2 10H32z', CAF2) +
    plano('M20 76h56a4 4 0 0 1-4 6H24a4 4 0 0 1-4-6z', MEN))
add('leche-chocolatada', 'Leche chocolatada', 'Lácteos', 45,
    'Cartón de leche chocolatada con pajita',
    brick(CAF2, CAF, plano('M38 48h20v18H38z', BLA)) +
    linea('M60 24v-12h8', 3))

# --- Limpieza ----------------------------------------------------------
add('detergente-ropa', 'Detergente ropa', 'Limpieza', 135,
    'Bidón de detergente para ropa con asa',
    plano('M41 9h16v10H41z', AZU2) +
    plano('M30 19h36c4 0 6 3 6 8v47a7 7 0 0 1-7 7H31a7 7 0 0 1-7-7V27c0-5 2-8 6-8z', AZU) +
    plano('M72 30h6a5 5 0 0 1 0 14h-6z', AZU) +
    plano('M30 48h30v22H30z', BLA) +
    burbujas(AGU, ((38, 59), (48, 56), (54, 63))))
add('jabon-en-polvo', 'Jabón en polvo', 'Limpieza', 200, 'Caja de jabón en polvo',
    caja(AZU, AZU2, AZU_C, puntitos(BLA, 56) + burbujas(BLA, ((38, 40), (54, 38)))))
add('detergente-lavavajillas', 'Detergente lavavajillas', 'Limpieza', 180,
    'Botella de detergente para lavar los platos',
    plano('M43 8h10v8H43z', VER2) +
    plano('M41 16h14v8c0 4 8 6 8 15v35a7 7 0 0 1-7 7H40a7 7 0 0 1-7-7V39'
          'c0-9 8-11 8-15z', VER) +
    plano('M33 50h30v20H33z', BLA) + burbujas(MEN, ((40, 60), (49, 57), (56, 63))))
add('lavandina', 'Lavandina', 'Limpieza', 90, 'Botella de lavandina',
    botella(BLA, AZU2, AGU, linea('M40 62h16M44 56l8 12M52 56l-8 12', 2.6)))
add('limpiador', 'Limpiador', 'Limpieza', 100, 'Limpiador con gatillo',
    botella_gatillo(MEN, BLA, burbujas(MEN2, ((40, 60), (49, 58), (56, 64)))))
add('quitagrasa', 'Quitagrasa', 'Limpieza', 95, 'Quitagrasa con gatillo',
    botella_gatillo(AMA, BLA, linea('M40 58c4 4 4 8 0 12M48 56c5 5 5 11 0 16'
                                    'M56 58c4 4 4 8 0 12', 2.6)))
add('papel-higienico', 'Papel higiénico', 'Limpieza', 120, 'Rollo de papel higiénico',
    rollo(BLA, MEN, MEN2))
add('papel-de-cocina', 'Papel de cocina', 'Limpieza', 60, 'Rollo de papel de cocina',
    rollo(BLA, CRE, MEN2, alto=True) + linea('M48 36v44', 2.2))
add('bolsas-de-residuos', 'Bolsas de residuos', 'Limpieza', 70,
    'Bolsa de residuos cerrada con un nudo',
    plano('M28 42c0-8 8-12 20-12s20 4 20 12c0 14-4 32-8 36H36c-4-4-8-22-8-36z', GRI) +
    plano('M38 32l6-12 4 8 4-8 6 12z', MEN2) + linea('M40 52c4 4 4 10 0 14', 2.4))
add('desodorante-de-ambiente', 'Desodorante de ambiente', 'Limpieza', 90,
    'Aerosol desodorante de ambiente',
    plano('M42 8h12v8H42z', MEN2) + plano('M38 16h20v10H38z', GRI) +
    plano('M34 26h28v44a8 8 0 0 1-8 8H42a8 8 0 0 1-8-8z', VER) +
    plano('M34 44h28v18H34z', BLA) +
    ''.join(punto(x, y, 1.8, VER2) for x, y in [(66, 12), (72, 8), (72, 17)]))
add('esponja', 'Esponja', 'Limpieza', 45, 'Esponja de dos capas',
    plano('M18 36h60a4 4 0 0 1 4 4v10H14V40a4 4 0 0 1 4-4z', AMA) +
    plano('M14 50h68v14a4 4 0 0 1-4 4H18a4 4 0 0 1-4-4z', VER) +
    ''.join(punto(x, 43, 2, AMA_S) for x in (26, 38, 50, 62, 72)))
add('papel-de-aluminio', 'Papel de aluminio', 'Limpieza', 95,
    'Caja de papel de aluminio con el rollo',
    plano('M14 46h68v24H14z', AZU) + plano('M14 46l6-10h68l-6 10z', AZU_C) +
    elipse(76, 58, 8, 11, GRI) + linea('M22 58h46', 2.4))

# --- Yerba y mate ------------------------------------------------------
add('yerba', 'Yerba', 'Yerba y mate', 210, 'Paquete de yerba',
    bolsa(VER, VER2,
          plano('M48 44c-9 2-13 9-13 15 0 6 5 9 9 9 7 0 12-10 12-24z', VER2) +
          linea('M48 68c0-10 2-18 8-24', 2.4)))
add('mate', 'Mate', 'Yerba y mate', 350, 'Mate de calabaza con bombilla',
    plano('M28 50c0-12 9-20 20-20s20 8 20 20c0 14-9 26-20 26S28 64 28 50z', CAF2) +
    plano('M28 46h40c0 4-1 7-1 7H29s-1-3-1-7z', CAF) +
    linea('M60 46l10-24M70 22l6 3', 3.4))
add('bombilla', 'Bombilla', 'Yerba y mate', 180, 'Bombilla de mate',
    linea('M34 72L66 26', 5) +
    plano('M62 30c4-7 7-10 10-8s0 7-5 13z', GRI) +
    plano('M36 68c-7 5-12 12-9 16 4 4 11 0 17-8z', GRI) +
    ''.join(punto(x, y, 1.5, INK) for x, y in [(31, 76), (35, 73), (34, 79)]))
add('termo', 'Termo', 'Yerba y mate', 850, 'Termo con tapa',
    plano('M38 20h20v6H38z', MEN2) +
    plano('M34 26h28v48a8 8 0 0 1-8 8H42a8 8 0 0 1-8-8z', VER2) +
    plano('M34 44h28v18H34z', CRE) +
    plano('M62 34h7a4 4 0 0 1 0 12h-7z', VER2))
add('bolso-matero', 'Bolso matero', 'Yerba y mate', 280, 'Bolso matero con correa',
    plano('M24 42h48v28a8 8 0 0 1-8 8H32a8 8 0 0 1-8-8z', CAF2) +
    plano('M24 42h48v10H24z', CAF) +
    linea('M34 42c0-10 6-16 14-16s14 6 14 16', 3.2) +
    plano('M42 56h12v10H42z', TRI))

# --- Verdulería --------------------------------------------------------
add('papa', 'Papa', 'Verdulería', 40, 'Papa entera con la piel marcada',
    plano('M20 52c0-14 12-24 28-24s28 8 28 22-10 24-28 24-28-8-28-22z', TRI) +
    ''.join(punto(x, y, 2.2, TRI_S) for x, y in [(36, 46), (52, 42), (58, 58), (40, 60)]))
add('cebolla', 'Cebolla', 'Verdulería', 50, 'Cebolla entera con el tallo',
    plano('M48 28c12 0 24 10 24 24s-11 22-24 22-24-8-24-22 12-24 24-24z', CRE_S) +
    linea('M40 36c-2 12-2 24 0 34M56 36c2 12 2 24 0 34', 2.4) +
    linea('M48 28l-5-10M48 28l5-10', 2.8))
add('zanahoria', 'Zanahoria', 'Verdulería', 45, 'Zanahoria con sus hojas verdes',
    plano('M48 82L32 44c8-6 24-6 32 0z', COB) +
    linea('M40 52h16M36 62h24', 2.4) +
    plano('M48 40c-4-10-12-14-12-14s2 10 8 14zM48 40c4-10 12-14 12-14s-2 10-8 14z', VER))
add('tomate', 'Tomate', 'Verdulería', 95, 'Tomate rojo con el cabito verde',
    redondo(ROJ, VER) +
    linea('M40 46c-3 4-3 10 0 14', 2.4))
add('lechuga', 'Lechuga', 'Verdulería', 55, 'Lechuga de hojas abiertas',
    plano('M26 74c-8-16-4-32 8-38 6 10 6 28 0 38z', VER2) +
    plano('M70 74c8-16 4-32-8-38-6 10-6 28 0 38z', VER2) +
    plano('M34 76c-6-20 2-38 14-42 12 4 20 22 14 42z', VER) +
    linea('M48 36v40M48 52c-4 2-7 5-9 9M48 58c4 2 7 5 9 9', 2.4))
add('mandioca', 'Mandioca', 'Verdulería', 65, 'Raíz de mandioca',
    plano('M22 62c0-10 8-18 18-22 10-4 22-6 30-2 6 3 6 9 0 13-8 6-18 14-28 18'
          '-10 4-20 2-20-7z', CAF2) +
    linea('M34 54c8-4 18-8 28-9', 2.4))
add('zapallo', 'Zapallo', 'Verdulería', 55, 'Zapallo con sus gajos marcados',
    plano('M48 32c14 0 26 9 26 22s-12 22-26 22-26-9-26-22 12-22 26-22z', COB) +
    linea('M38 36c-4 10-4 26 0 34M58 36c4 10 4 26 0 34', 2.6) +
    linea('M48 32v-8', 3))
add('batata', 'Batata', 'Verdulería', 55, 'Batata de piel morada',
    plano('M22 58c2-12 12-22 24-24 12-2 24 2 28 10 4 8-4 16-16 20-12 4-28 8-34 2'
          '-3-3-3-6-2-8z', VIN) +
    ''.join(punto(x, y, 1.9, VIN_C) for x, y in [(36, 52), (50, 48), (58, 58)]))
add('manzana', 'Manzana', 'Verdulería', 95, 'Manzana roja con una hoja',
    plano('M48 36c7-5 16-4 20 3 5 8 2 24-5 32-4 5-8 4-11 2-2-1-6-1-8 0-3 2-7 3-11-2'
          '-7-8-10-24-5-32 4-7 13-8 20-3z', ROJ) +
    linea('M48 36V24', 3) + plano('M48 28c5-7 13-7 13-7s0 8-7 9-6-2-6-2z', VER))
add('banana', 'Banana', 'Verdulería', 65, 'Banana madura',
    plano('M24 38c0 22 14 38 34 38 8 0 14-4 14-8 0-3-3-5-8-5-16 0-28-12-28-27'
          'c0-4-2-6-6-6s-6 3-6 8z', AMA) +
    linea('M30 40c2 18 14 30 30 32', 2.4))
add('naranja', 'Naranja', 'Verdulería', 55, 'Naranja con los gajos marcados',
    redondo(COB, VER) + linea('M48 42v26M36 55h24', 2.2))
add('pera', 'Pera', 'Verdulería', 95, 'Pera verde con una hoja',
    plano('M48 30c3 6 2 10-2 14-7 6-12 12-12 20 0 9 7 14 14 14s14-5 14-14'
          'c0-8-5-14-12-20-4-4-5-8-2-14z', VER_P) +
    linea('M48 30V20', 3) + plano('M48 24c5-6 12-6 12-6s0 7-6 8-6-2-6-2z', VER))

# --- Perfumería --------------------------------------------------------
add('jabon-de-tocador', 'Jabón de tocador', 'Perfumería', 45, 'Jabón con espuma',
    plano('M20 50h44a8 8 0 0 1 8 8v8a8 8 0 0 1-8 8H28a8 8 0 0 1-8-8z', ROS) +
    plano('M20 50l8-8h44l-8 8z', ROS_C) +
    burbujas(BLA, ((34, 32), (46, 26), (58, 33), (68, 24))))
add('shampoo', 'Shampoo', 'Perfumería', 170, 'Botella de shampoo',
    plano('M40 8h16v10H40z', LIL) +
    plano('M34 18h28v52a9 9 0 0 1-9 9H43a9 9 0 0 1-9-9z', LIL_C) +
    plano('M34 42h28v22H34z', BLA) + burbujas(LIL, ((41, 52), (49, 49), (56, 54))))
add('acondicionador', 'Acondicionador', 'Perfumería', 170, 'Botella de acondicionador',
    plano('M40 8h16v10H40z', ROS) +
    plano('M36 18h24c5 0 7 4 7 10v42a9 9 0 0 1-9 9H42a9 9 0 0 1-9-9V28c0-6 2-10 7-10z',
          ROS_C) +
    plano('M33 42h30v22H33z', BLA) +
    linea('M40 50c4 4 4 8 0 12M48 48c5 5 5 11 0 16M56 50c4 4 4 8 0 12', 2.6))
add('crema-dental', 'Crema dental', 'Perfumería', 90, 'Pomo de crema dental',
    pomo(BLA, AZU2, plano('M38 30h20v12H38z', AZU) +
         linea('M40 50c3 3 5 3 8 0s5-3 8 0', 2.6)))
add('enjuague-bucal', 'Enjuague bucal', 'Perfumería', 130, 'Botella de enjuague bucal',
    plano('M38 8h20v9H38z', MEN2) +
    plano('M34 17h28c4 0 6 3 6 8v45a8 8 0 0 1-8 8H38a8 8 0 0 1-8-8V25c0-5 2-8 4-8z',
          MEN) +
    plano('M30 44h36v22H30z', BLA) + linea('M40 55h16M48 47v16', 2.6))
add('cepillo-de-dientes', 'Cepillo de dientes', 'Perfumería', 85,
    'Cepillo de dientes con las cerdas hacia arriba',
    plano('M40 72h16c0 6-3 10-8 10s-8-4-8-10z', AGU) +
    plano('M42 26h12v46H42z', AZU) +
    plano('M40 14h16v12H40z', BLA) +
    linea('M43 14v-6M48 14v-7M53 14v-6', 2.6))
add('desodorante', 'Desodorante', 'Perfumería', 140, 'Desodorante en aerosol',
    plano('M42 8h12v7H42z', MEN2) + plano('M38 15h20v9H38z', GRI) +
    plano('M34 24h28v46a8 8 0 0 1-8 8H42a8 8 0 0 1-8-8z', LIL) +
    plano('M34 42h28v20H34z', BLA) + linea('M41 52h14', 2.6))
add('crema-corporal', 'Crema corporal', 'Perfumería', 160, 'Pote de crema corporal',
    plano('M28 30h40v8H28z', ROS) +
    plano('M30 38h36v30a9 9 0 0 1-9 9H39a9 9 0 0 1-9-9z', BLA) +
    plano('M30 52h36v16a9 9 0 0 1-9 9H39a9 9 0 0 1-9-9z', ROS) +
    burbujas(ROS_C, ((40, 46), (56, 45))))
add('toallitas-femeninas', 'Toallitas femeninas', 'Perfumería', 130,
    'Paquete de toallitas femeninas',
    caja_baja(ROS, ROS_C, ROS_D,
              plano('M36 54h20c2 6 2 14 0 20H36c-2-6-2-14 0-20z', BLA) +
              linea('M46 54v20', 2.4)))
add('panales', 'Pañales', 'Perfumería', 420, 'Paquete de pañales',
    plano('M20 32h56v44H20z', AGU) + plano('M20 32l6-8h56l-6 8z', AZU_C) +
    plano('M76 32l6-8v44l-6 8z', AZU_C) +
    plano('M34 44h26c0 10-3 18-13 22-10-4-13-12-13-22z', BLA) +
    linea('M38 50h18', 2.4))


# --------------------------------------------------------------- salida
def escribir_svgs():
    DESTINO.mkdir(parents=True, exist_ok=True)
    for p in P:
        alt = p['alt'].replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;')
        cuerpo = CABECERA.format(alt=alt) + p['svg'] + PIE
        (DESTINO / f"{p['id']}.svg").write_text(cuerpo + '\n', encoding='utf-8')
    return len(P)


def escribir_json():
    datos = [{'id': p['id'], 'nombre': p['nombre'], 'categoria': p['categoria'],
              'precio_uyu': p['precio_uyu'],
              'archivo_imagen': f"productos/{p['id']}.svg",
              'texto_alternativo': p['alt'],
              'fuente': 'ilustracion-propia'} for p in P]
    (RAIZ / 'productos.json').write_text(
        json.dumps(datos, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    (DESTINO / 'paleta.json').write_text(
        json.dumps(sorted(set(PALETA)), indent=1) + '\n', encoding='utf-8')
    return len(datos)


def bloque_embebido():
    """El mismo catálogo, agrupado por categoría, para abrir con doble clic.

    file:// no deja hacer fetch del JSON, así que index.html lleva una copia.
    Que la genere este script es lo que garantiza que las dos no se separen.
    """
    orden, por_cat = [], {}
    for p in P:
        if p['categoria'] not in por_cat:
            por_cat[p['categoria']] = []
            orden.append(p['categoria'])
        por_cat[p['categoria']].append(p)
    lineas = []
    for cat in orden:
        filas = []
        for p in por_cat[cat]:
            filas.append(f'[{json.dumps(p["id"], ensure_ascii=False)},'
                         f'{json.dumps(p["nombre"], ensure_ascii=False)},'
                         f'{p["precio_uyu"]},'
                         f'{json.dumps(p["alt"], ensure_ascii=False)}]')
        cuerpo, actual = [], ''
        for fila in filas:
            if actual and len(actual) + len(fila) > 112:
                cuerpo.append(actual.rstrip(','))
                actual = ''
            actual += fila + ','
        if actual:
            cuerpo.append(actual.rstrip(','))
        texto = ',\n  '.join(cuerpo)
        lineas.append(f'[{json.dumps(cat, ensure_ascii=False)},[{texto}]]')
    return ('const embeddedCatalog=[\n' + ',\n'.join(lineas) +
            '\n].flatMap(([categoria,items])=>items.map(([id,nombre,precio_uyu,'
            'texto_alternativo])=>({id,nombre,categoria,precio_uyu,'
            'archivo_imagen:`productos/${id}.svg`,texto_alternativo})));')


def escribir_index():
    ruta = RAIZ / 'index.html'
    texto = ruta.read_text(encoding='utf-8')
    patron = re.compile(r'const embeddedCatalog=\[.*?\}\)\)\);', re.S)
    if not patron.search(texto):
        raise SystemExit('no encontré el bloque embeddedCatalog en index.html')
    ruta.write_text(patron.sub(lambda _: bloque_embebido(), texto, count=1),
                    encoding='utf-8')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--index', action='store_true',
                    help='también reescribe el catálogo embebido de index.html')
    args = ap.parse_args()

    ids = [p['id'] for p in P]
    if len(ids) != len(set(ids)):
        repetidos = sorted({i for i in ids if ids.count(i) > 1})
        raise SystemExit(f'ids repetidos: {repetidos}')
    n = escribir_svgs()
    escribir_json()
    if args.index:
        escribir_index()
    peso = sum((DESTINO / f"{p['id']}.svg").stat().st_size for p in P)
    print(f'{n} ilustraciones · {peso / 1024:.1f} kB en total · '
          f'{peso / n:.0f} B de promedio')


if __name__ == '__main__':
    main()
