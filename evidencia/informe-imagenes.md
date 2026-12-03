## INFORME — Imágenes del catálogo
VEREDICTO: IMPLEMENTADO
RAMA: `feat/imagenes-catalogo` (desde `e51c491`, sin merge ni push)
COMMITS: `51b1b12` feat(catálogo): una ilustración propia por producto, con texto alternativo; `e0a4e43` test: scrollear el catálogo antes de exigir img.complete

### Qué he hecho
Los 91 productos del catálogo genérico mostraban **todos el mismo ícono de su
categoría** (medido: 91 cajas con 1 sola geometría, 0 fotos, alt vacío). El
catálogo visual no ayudaba a encontrar nada: 26 bolsas idénticas en Almacén,
12 botellas idénticas en Limpieza.

Ahora cada producto tiene **su propia ilustración SVG**, dibujada para este
proyecto en `herramientas/generar-imagenes.py`:

- **Origen y licencia** (`productos/CREDITOS.md`): obra original, sin bancos
  de imágenes. No hay 91 licencias que rastrear ni atribuciones que mostrar,
  y es imposible que se cuele una marca: no hay fotos.
- **Consistencia medida, no prometida**: rejilla 96×96, contorno `#1f4d3d`
  de 3 px y paleta cerrada de **44 tonos** declarados en `PALETA`. Un test
  compara los 91 dibujos contra `productos/paleta.json` y falla si alguno
  inventa un color.
- **Once arquetipos** compartidos (bolsa, botella, lata, frasco, pote, caja,
  paquete, pomo, rollo, cartón, fruta) con un motivo propio en el centro —
  sin ese motivo serían 26 bolsas idénticas otra vez.
- **Peso**: 52 kB las 91 juntas, **589 B de promedio** (antes: 107 JPG de
  marca, 9,5 MB, ~89 kB promedio). Sigue `loading="lazy"`; se suma
  `decoding="async"` y `width`/`height` que fijan la proporción antes de
  descargar nada: la grilla no salta al cargar.
- **Alt útil**: describe el dibujo («Bolsa de arroz con granos a la vista»),
  no repite el nombre que ya está en el `<h3>` (test prohíbe `alt == nombre`);
  91 textos distintos. Si el usuario subió su propia foto, el alt lo dice
  («Foto propia de…»), que es justo lo que no se ve.
- **Rosca de fallo intacta**: el ícono de la categoría queda debajo y el
  `error` esconde la imagen. Hay un test que rompe una a propósito y comprueba
  que la tarjeta conserva 173×115 y no queda hueco.
- **Tres copias del catálogo, una fuente**: el generador escribe los 91 SVG,
  `productos.json` y el bloque embebido de `index.html` (el que usa `file://`
  porque el navegador no deja hacer `fetch` del JSON). Nombres, precios y
  categorías verificados uno a uno contra el catálogo anterior.
- Se **borran las 107 JPG de marca** (9,5 MB): ya no las referenciaba nadie
  desde que el catálogo dejó de tener marcas, y eran exactamente lo que este
  catálogo declara no querer. Quedan en el historial de git.

### Antes → después
| Medición (390×844) | antes | después |
|---|---|---|
| Cajas de foto | 91 | 91 |
| Imágenes cargadas | 0 | **91** |
| Rotas / huecos | 0 / 0 | 0 / 0 |
| Con ícono de categoría (red) | 91 | 91 |
| Sin `alt` | 91 | **0** |
| Sin `loading="lazy"` | 0 | 0 |
| Geometrías de caja distintas | 1 (`173\|115\|13px`) | 1 (`173\|115\|13px`) — no cambió |
| Contraste título / categoría | 12,3 / 4,79 | 12,3 / 4,79 — no cambió |
| Desborde horizontal 390/360/1280 | no | no |
| Peso del directorio de productos | 9,5 MB | **52 kB** |
| Renglones de la libreta con lista sembrada | 4 | 4 — sin imágenes (0 `<img>` en `#rows`) |

Capturas: `imagenes-antes-*.png` / `imagenes-despues-*.png` (360, 390,
lista, escritorio), `imagenes-hoja-91.png` (las 91 juntas con su nombre),
`imagenes-comparacion-390.png` y `imagenes-comparacion-360-1280.png`.

### Pruebas
- Nuevas: `tests/test_imagenes_catalogo.py`, 11 pruebas — 6 de datos
  (los SVG existen y son 91, sin JPG de marca, alt único y distinto del
  nombre, las dos copias del catálogo idénticas, peso y rejilla, paleta
  cerrada contra `paleta.json`) y 5 de pantalla (las 91 cargan, alt+lazy+
  decoding en todas, geometría compartida, **imagen rota a propósito**,
  libreta sin imágenes).
- Ajustada: `test_catalogo_local_…` de `test_lista_compras.py` — exigía que
  ninguna tarjeta quedara sin dibujo (estado previo); ahora exige que las 91
  ilustraciones carguen y que el ícono de categoría siga debajo como red.
- Salida real, sobre el árbol commiteado (`git status` = 0):
  `TMPDIR=/home/nico/lc-cap /home/nico/lc-cap/venv-pw/bin/python -m unittest
  tests.test_imagenes_catalogo tests.test_lista_compras tests.test_libreta
  tests.test_mobile_review` → **`Ran 40 tests … OK`** en las dos últimas
  corridas (135 s y 188 s).
- Complemento sin Playwright: arnés propio con Chromium headless corriendo
  las mismas 5 comprobaciones de pantalla por **HTTP y por `file://`** — las
  10 dan PASA (la grilla, el alt, la geometría, la imagen rota, la libreta).

### Riesgos y decisiones que pueden discutirse
1. **Ilustraciones, no fotos.** La tarea pide «imágenes genéricas»; las fotos
   reales de producto son de marca por definición y el catálogo declara «se
   compra arroz, no arroz Saman». Opté por dibujo propio de estilo uniforme.
   Si se quiere foto por producto, el flujo ya lo permite: «Subir mi foto»
   con compressión a 320 px por ítem.
2. **Borré las 107 JPG de marca** en vez de dejarlas huérfanas. Nadie las
   referenciaba (comprobado con grep) y era 9,5 MB de envases con logo en un
   catálogo sin marcas. Recuperables del historial (`e51c491:productos`).
3. **`alt` describe el dibujo**, no el nombre (criterio WCAG: un alt que
   repite el texto pegado es redundante, pero una ilustración sí aporta).
4. La paleta quedó en **44 tonos**, más de los ~20 que prometí en el primer
   diseño: en vez de subir el límite a mano, el test compara contra
   `paleta.json` que genera el propio script, así que no hay número a editar.

### Fuera de alcance, con evidencia
- `test_lista_con_producto_tiene_salto_de_teclado_antes_del_catalogo`
  (mobile_review) es **intermitente ya en la base**: corrida en `e51c491`
  con el mismo entorno falla 1 vez de 2 (log: `suite-base.log`). Es una
  carrera del test (Tab antes de que termine el fetch del catálogo), no de
  mi cambio; en esta rama pasó en las dos corridas finales.
- `test_subir_foto_tiene_foco_visible_en_teclado` también falla a veces en
  esta máquina (sin display, Playwright sin el hook headed que usa el
  proyecto) tanto en base como acá; en las corridas finales pasó. No lo toqué.
- La estética de la Libreta y el resto de la app: **sin cambios** — la
  geometría de las tarjetas y los contrastes son idénticos antes y después
  (tabla de arriba); la libreta sigue en texto puro (0 imágenes, medido).

### Cómo se verifica a mano
Servir la carpeta (`python3 -m http.server`) y abrir `index.html`: cada
producto muestra su dibujo; buscar «y» o filtrar por categoría y sumar al
total, marcar comprado, quitar y deshacer. Con doble clic (file://) se ve la
copia embebida, que es la misma. En la Libreta no hay ninguna foto. Borrar
un `productos/*.svg` y recargar: la tarjeta muestra el ícono de su categoría,
no un hueco.
