# Las imágenes del catálogo

> **Ojo:** desde que la app muestra fotos, en `productos/` conviven dos cosas
> distintas. Este archivo habla de los **91 SVG propios**. Las **91 fotos
> `.jpg`** son material de terceros y tienen su propia ficha, con la salvedad
> de licencia que hay que leer antes de monetizar: **[`FOTOS.md`](FOTOS.md)**.

## Qué son

Las 91 imágenes de `productos/` son **ilustraciones SVG propias del proyecto**.
No son fotos, no vienen de ningún banco de imágenes y no hay ninguna marca,
logo ni envase real dibujado: cada una representa el producto *genérico*
(«una bolsa de arroz», «una botella de aceite de oliva»), que es lo que la
app pide — se compra «arroz», no «arroz de tal marca».

## Origen y licencia

| | |
|---|---|
| **Origen** | Obra original creada para Lista-compras. Se generan con `herramientas/generar-imagenes.py`, que es el archivo fuente: las formas están escritas a mano ahí, en coordenadas. |
| **Autoría** | Proyecto Lista-compras. |
| **Licencia** | La misma del repositorio. No hay licencias de terceros que respetar ni atribuciones que mostrar. |
| **Material de terceros** | Ninguno. No se copió, calcó ni derivó ningún icono, foto o ilustración ajena. |

Ésa es la razón de fondo para dibujarlas en vez de bajarlas: un banco de
imágenes obliga a rastrear 91 licencias distintas, a mostrar atribuciones y a
revivir el problema cada vez que una foto se cae o cambia de términos. Acá no
hay nada que caducar.

## Cómo se regeneran

```bash
python3 herramientas/generar-imagenes.py --index
```

Eso reescribe, de una sola fuente de verdad:

- `productos/<id>.svg` — las 91 ilustraciones;
- `productos.json` — el catálogo servido por HTTP, con `archivo_imagen` y `texto_alternativo`;
- el bloque `embeddedCatalog` de `index.html` — la copia que usa `file://`, donde el navegador no deja hacer `fetch` del JSON.

Que las tres salgan del mismo script es lo que impide que se separen. Si
alguna vez divergen, es un bug del script, no una edición a mano que haya que
repetir en tres lados.

El script **no** toca nombres, precios ni categorías: los lleva escritos
igual que el catálogo aprobado y `tests/test_imagenes_catalogo.py` falla si
alguno se corre.

## Decisiones de dibujo

- **Rejilla 96×96**, contorno `#1f4d3d` de 3 px, uniones y puntas redondeadas:
  el mismo trazo que los íconos de categoría que ya tenía la app.
- **Paleta cerrada de 20 tonos** derivados del verde bosque y el menta de la
  app, todos desaturados. 91 dibujos juntos tienen que leerse como un
  catálogo, no como una bolsa de caramelos.
- **Arquetipos compartidos** (bolsa, botella, lata, frasco, pote, caja,
  paquete, pomo, rollo, cartón, fruta redonda) con un hueco central para el
  motivo que distingue a cada producto. Sin ese motivo, los 26 productos de
  Almacén serían 26 bolsas idénticas, que es exactamente el problema que
  vinimos a resolver.
- **`mix-blend-mode: multiply`** sobre el degradado de la tarjeta: la
  ilustración se apoya en el fondo en vez de recortarse contra él.

## Peso

| | antes | ahora |
|---|---|---|
| Archivos | 107 fotos JPG de marca (sin usar por el catálogo genérico) | 91 SVG |
| Total | 9,5 MB | 52 kB |
| Promedio | ~89 kB | 587 B |

Las 91 ilustraciones juntas pesan menos que **una sola** de las fotos
anteriores. En un teléfono con datos, el catálogo entero entra en lo que
antes tardaba media foto.

Las JPG de marca se borraron en este mismo commit: el catálogo genérico ya no
las referenciaba desde que dejó de tener marcas, y mantenerlas era llevar
9,5 MB de envases con logo en un catálogo cuyo objetivo declarado es no
tenerlos. Siguen en el historial de git por si alguna vez hicieran falta.

## Si una imagen falta o se rompe

No hace falta hacer nada: la tarjeta ya trae debajo el ícono SVG de su
categoría, y el `error` de la imagen la esconde. Nunca queda un hueco ni el
ícono de imagen rota del navegador. Hay un test que lo comprueba borrando una
imagen a propósito.
