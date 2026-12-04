# la lista

Una lista de compras para el súper, pensada para usar con el teléfono en la
mano mientras caminás entre las góndolas. Elegís productos de un catálogo con
foto, la app te va sumando un total aproximado, y vas tachando lo que ya
pusiste en el carro. Nada se manda a ningún servidor: **tu lista vive en tu
teléfono y en ningún otro lado**.

La app está publicada en **<https://nicodelos24.github.io/lista-compras/>** y
también funciona abriendo el archivo con doble clic, sin internet. Tiene dos
caras de la misma lista: **Armar**, que es el catálogo con fotos, precios y
cantidades; y **Libreta**, que es la misma lista escrita a mano sobre una hoja
con renglones, donde tachás con el dedo. Las dos muestran lo mismo —tachar un
renglón en la Libreta *es* marcar comprado en Armar— así que podés armar la
compra sentado en casa y después, en el súper, pasarte a la Libreta, que se lee
de un vistazo y no tiene nada que tocar sin querer.

---

## Cómo está hecha

**Un solo archivo.** Toda la app es `index.html`: el HTML, el CSS y el
JavaScript van adentro. No hay build, no hay `npm install`, no hay
dependencias, no hay framework. Se abre con doble clic y anda.

```
index.html          ← la app entera (112 kB)
productos.json      ← el catálogo: 91 productos
productos/<id>.jpg  ← la foto de cada producto
productos/<id>.svg  ← el dibujo de cada producto (el respaldo)
herramientas/       ← dos scripts de mantenimiento
tests/              ← 69 pruebas automáticas
evidencia/          ← capturas y reportes de cada cambio
```

Esto no es pereza, es una decisión: una app de una sola página que no se toca
todos los días **no debería necesitar un entorno de desarrollo para arreglarle
una coma**. Dentro de seis meses, abrir `index.html` en cualquier editor y
buscar el texto que querés cambiar va a seguir funcionando. Un proyecto con
build tiene que reinstalarse antes de poder tocarse, y esa es exactamente la
fricción que hace que nunca se arregle.

**Dónde se guardan tus cosas.** En el `localStorage` del navegador, con tres
claves:

| Clave | Qué guarda |
|---|---|
| `la-lista-v1` | Tu lista: qué producto, cuántos, cuáles ya compraste, y la foto propia si subiste una |
| `la-libreta-v1` | Si estás en Armar o en Libreta, y si el papel es claro u oscuro |
| `la-imagenes-v1` | Si estás viendo fotos o dibujos |

Nada de eso sale del teléfono. Si borrás los datos del navegador, se borra la
lista: no hay copia en ninguna nube.

---

## El catálogo

**91 productos genéricos**, repartidos en 8 categorías:

| Categoría | Productos |
|---|---|
| Almacén | 26 |
| Limpieza | 12 |
| Verdulería | 12 |
| Lácteos | 10 |
| Perfumería | 10 |
| Bebidas | 8 |
| Galletitas y alfajores | 8 |
| Yerba y mate | 5 |

Genéricos quiere decir que el producto es «Yerba», no «Yerba Canarias de 1 kg».
Uno va al súper a comprar yerba y decide la marca en la góndola, mirando el
precio del día. Los datos no tienen marcas; las **fotos** sí muestran envases
de marcas conocidas, porque son lo que hace que reconozcas el producto de un
vistazo, pero eso es presentación y se puede apagar (ver abajo).

**Los precios son aproximados y están escritos a mano** en `productos.json`.
No hay ninguna conexión con ningún súper: sirven para saber si la compra te va
a dar $1.500 o $4.000, no para controlar el ticket. Por eso la app dice
«aprox.» en cada precio y «Total aprox.» abajo.

---

## Fotos o dibujos

Cada producto tiene **dos imágenes**: una foto real (`productos/<id>.jpg`) y un
dibujo propio (`productos/<id>.svg`). El botón **Fotos / Dibujos**, al lado del
buscador, cambia entre las dos y se acuerda de tu elección.

Hay una razón concreta para que ese botón exista. Las fotos salen de las fichas
de tiendas uruguayas y **nadie nos cedió derechos sobre ellas**: mientras la app
sea personal y gratuita el riesgo es bajo, pero el día que haya que dejar de
mostrarlas, se apagan con un toque y la app sigue entera, con sus 91
ilustraciones propias. El detalle completo, con la fuente de cada foto, está en
**[`productos/FOTOS.md`](productos/FOTOS.md)**. Las ilustraciones son obra del
proyecto y están documentadas en
**[`productos/CREDITOS.md`](productos/CREDITOS.md)**.

En modo Dibujos **no se descarga ninguna foto**. No es que se oculten: el modo
cambia antes de dibujar la pantalla, así que el navegador nunca llega a
pedirlas.

Hoy hay **89 fotos activas de 91**. `pan` y `papel-de-cocina` quedaron afuera
solos: sus archivos son idénticos entre sí, o sea la imagen de relleno que
sirve la tienda cuando no tiene foto del producto. Esos dos se ven con su
dibujo.

---

## Cómo se mantiene

### Agregar un producto

Abrí `productos.json` y agregá una entrada como esta:

```json
{
  "id": "arroz",
  "nombre": "Arroz",
  "categoria": "Almacén",
  "precio_uyu": 75,
  "archivo_imagen": "productos/arroz.svg",
  "texto_alternativo": "Bolsa de arroz con granos a la vista",
  "fuente": "ilustracion-propia"
}
```

- **`id`** es el nombre del archivo de sus imágenes. Sin espacios ni acentos.
- **`categoria`** tiene que ser una de las ocho de la tabla de arriba, escrita
  igual. Si ponés una nueva, aparece sola en el filtro.
- **`texto_alternativo`** es lo que escucha alguien que usa lector de pantalla.
  No lo dejes vacío: hay un test que falla si falta o si está repetido.

El producto aparece en el catálogo apenas guardás. Si todavía no tiene imagen,
se ve con el ícono de su categoría: no queda un hueco ni una imagen rota.

**Ojo:** el catálogo vive en dos lugares —`productos.json` y una copia embebida
dentro de `index.html`, que es la que se usa cuando abrís el archivo con doble
clic (bajo `file://` el navegador no deja leer el JSON). `tests/test_imagenes_catalogo.py`
falla si las dos copias se separan.

### Agregar o cambiar una foto

1. Poné el archivo en `productos/<id>.jpg`. Cuadrada, fondo blanco, menos de
   120 kB.
2. Corré `python3 herramientas/registrar_fotos.py`.

Ese script mira qué fotos hay y actualiza la lista `FOTOS` dentro de
`index.html`. También **descarta las repetidas**: si dos productos tienen el
mismo archivo, es la imagen de relleno de la tienda y no una foto, así que los
deja con su dibujo. Te lo dice por pantalla.

### Volver a la versión de solo dibujos

Dos caminos, según el alcance:

- **Para quien usa la app:** el botón Fotos / Dibujos. Es por persona y por
  navegador.
- **Para todos, de una:** borrá los `.jpg` de `productos/` y corré
  `python3 herramientas/registrar_fotos.py`. La lista `FOTOS` queda vacía y la
  app vuelve a ser 100 % ilustraciones propias, sin tocar una línea de lógica.

Y si hay que deshacer todo el cambio de fotos, el tag **`respaldo-iconos-svg`**
apunta a la versión anterior a las fotos:

```bash
git reset --hard respaldo-iconos-svg
git push origin main
```

### Regenerar las ilustraciones

```bash
python3 herramientas/generar-imagenes.py --index
```

Reescribe los 91 SVG, `productos.json` y la copia embebida del catálogo desde
una sola fuente de verdad, que es el propio script. Si alguna vez las tres se
separan, es un bug del script y no una edición a mano que haya que repetir en
tres lados.

---

## Cómo se prueba

**69 pruebas automáticas** que abren la app en un Chromium de verdad y la usan
como la usaría una persona. Necesitás Python con Playwright:

```bash
python -m pip install playwright
python -m playwright install chromium
PYTHONPATH=. python -m unittest discover -s tests
```

Tardan unos tres o cuatro minutos. Qué cubre cada archivo:

| Archivo | Qué prueba |
|---|---|
| `test_lista_compras.py` | Lo básico: buscar, filtrar, agregar, cantidades, total, comprado, que todo sobreviva a recargar |
| `test_libreta.py` | El modo Libreta: pestañas, tachar con el dedo, deshacer, teclado, modo discreto |
| `test_imagenes.py` | Fotos, el interruptor y el respaldo: que en Dibujos no se pida ni un `.jpg` |
| `test_imagenes_catalogo.py` | Que las copias del catálogo coincidan y que ninguna imagen deje un hueco |
| `test_mobile_review.py` | Que a 360 px no haya desborde y los objetivos táctiles lleguen a 44 px |
| `test_correcciones_movil.py` | Contador por producto, filas compactas y la salida del modo discreto |

Dos cosas que conviene saber antes de tocarlos:

- **Cada test levanta su propio Chromium.** Son lentos a propósito: no hay
  estado compartido entre pruebas, así que un test nunca ensucia al siguiente.
- **Si algo falla sólo cuando corrés la suite entera**, no es contaminación: es
  que la máquina va cargada y aparece una carrera que estaba escondida. Pasó una
  vez y la causa era un defecto real de la app, no del test. Está contado en
  [`docs/HISTORIA.md`](docs/HISTORIA.md).

---

## Cómo se publica

GitHub Pages sirve la rama **`main`** tal cual está. No hay build ni pipeline:
lo que hay en `main` es lo que ve la gente, un minuto después del push.

```bash
git push origin main
```

Antes de publicar, corré la suite completa. Si algo está en rojo, no publiques:
no hay staging donde darse cuenta después.

---

## Para entender por qué las cosas son como son

- **[`docs/HISTORIA.md`](docs/HISTORIA.md)** — todo lo que se hizo, en orden,
  con el commit de cada cosa y la razón de cada decisión.
- **[`productos/FOTOS.md`](productos/FOTOS.md)** — de dónde sale cada foto y la
  salvedad de licencia.
- **[`productos/CREDITOS.md`](productos/CREDITOS.md)** — las ilustraciones.
- **[`PLAN-libreta.md`](PLAN-libreta.md)** — el diseño del modo Libreta antes
  de construirlo.
- **`evidencia/`** — capturas y mediciones de cada cambio, con el antes y el
  después.
