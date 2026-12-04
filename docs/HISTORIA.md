# Historia del proyecto

Qué se hizo, en qué orden, con el commit de cada cosa y —sobre todo— **por qué**.
Esto es para volver dentro de seis meses y entender las decisiones sin tener
que adivinarlas leyendo el código.

Todo pasó entre el 2 y el 3 de diciembre de 2026.

---

## 1. La app inicial · `cd1fc70`

Catálogo, lista, cantidades, total, marcar comprado, foto propia por producto,
todo guardado en el navegador. Una sola página, sin build, sin dependencias.

Arrancó con **107 productos con marca**: «Yerba Canarias 1 kg», «Leche
Conaprole larga vida», y así. Eso se iba a volver un problema enseguida.

---

## 2. El plan de la Libreta · `c44e988`

Antes de escribir una línea del modo Libreta se escribió
[`PLAN-libreta.md`](../PLAN-libreta.md): cómo se iba a ver la hoja, cómo se
tacha, qué pasa con el modo discreto. Sirvió para discutir el diseño en texto,
que es mucho más barato que discutirlo en código.

---

## 3. Catálogo genérico + modo Libreta · `e51c491`

Dos cambios grandes juntos.

### El catálogo pasó de 107 productos con marca a 91 genéricos

| | antes (`cd1fc70`) | después (`e51c491`) |
|---|---|---|
| Productos | 107 | 91 |
| Menciones de marca en los datos | 84 | **0** |

**Por qué:** uno no va al súper a comprar «Yerba Canarias de 1 kg», va a
comprar yerba y elige la marca en la góndola mirando el precio del día. Un
catálogo con marcas obliga a mantener precios por marca y por presentación —que
cambian todas las semanas— para una app cuyo total es aproximado igual. Con
productos genéricos el catálogo es estable: «yerba» va a seguir siendo yerba
dentro de dos años.

### El modo Libreta

La misma lista, escrita a mano sobre una hoja crema con renglones y anillas,
con tipografía manuscrita incrustada en el archivo (así se ve igual sin
internet y sin pedirle nada a ningún servidor de fuentes).

Qué tiene: tachar un renglón con el dedo (deslizando o tocando), deshacer,
papel claro u oscuro, y **modo discreto**, que esconde todo lo que no sea la
lista para no andar mostrando la pantalla llena de precios en la fila de la
caja.

> **Decisión: tachar en la Libreta ES marcar comprado en Armar.**
> No se inventó un estado nuevo. Los dos modos leen y escriben el mismo campo
> `bought`, así que nunca pueden decir cosas distintas. Si fueran dos estados
> separados habría que sincronizarlos, y tarde o temprano se desincronizan.
> Cada prueba de `test_libreta.py` comprueba también que Armar cuenta lo mismo.

---

## 4. Una ilustración propia por producto · `51b1b12` → `7822f79` → `78c1f8a`

Las fotos de marca que venían de antes pesaban **9,5 MB** y mostraban envases
con logo en un catálogo que justamente había dejado de tener marcas. Se
reemplazaron por **91 ilustraciones SVG dibujadas para el proyecto**, con
texto alternativo propio cada una.

| | fotos de marca | ilustraciones |
|---|---|---|
| Total | 9,5 MB | 52 kB |
| Promedio | ~89 kB | 587 B |

Las 91 ilustraciones juntas pesan menos que **una sola** de las fotos
anteriores. En un teléfono con datos, eso es la diferencia entre que el
catálogo cargue o no.

> **Decisión: el ícono de la categoría se pinta DEBAJO de la imagen.**
> Cada tarjeta tiene su ícono de categoría siempre, y la imagen encima. Si la
> imagen no está o no carga, no hay que hacer nada: queda el ícono. Nunca un
> hueco, nunca el cuadradito de imagen rota. Esta decisión es la que después
> hizo que sumar fotos fuera casi gratis.

Se publicó en `78c1f8a`. El detalle está en
[`productos/CREDITOS.md`](../productos/CREDITOS.md).

---

## 5. El celular: 3 columnas y tarjetas compactas · `257bd6c`, `fa197c1`, `db59e99`

Nico probó la app publicada en el teléfono y pidió tres cosas: tres productos
por fila en vez de dos, tarjetas más compactas acordes a las ilustraciones, y
que los precios dijeran **«aprox.»**, porque la app es estimativa y no tiene
precios reales.

Medido a 390 y 320 px: 3 columnas, sin desborde horizontal, sin nombres
cortados.

El `+` para agregar quedó en **30 px visibles** flotando sobre la esquina de la
ilustración, pero con **44 px de área táctil** gracias a un `::before`
invisible centrado (`fa197c1`).

> **Decisión: el patrón `toque44`.**
> El control se ve del tamaño que pide el diseño, pero su zona sensible es un
> cuadrado de 44 px —el mínimo accesible— centrado sobre él. Así el `+` no tapa
> la ilustración y el dedo igual le pega. Los tests no lo verifican leyendo el
> CSS: usan `elementFromPoint` en las cuatro esquinas de ese cuadrado.

Primera versión del `+`: era demasiado grande y tapaba el producto. Nico lo
dijo, se achicó, y recién ahí se publicó.

---

## 6. Las tres correcciones del celular · `8ddfbc2`

Nico usó la app publicada y encontró tres cosas concretas.

### Contador por producto

Tocabas `+` y el producto sólo aparecía allá abajo, en «Tu lista»: no había
ninguna señal de que algo hubiera pasado. Ahora cada tarjeta con unidades
muestra el número sobre la ilustración, y un `−` para bajar la cantidad.

El contador va posicionado en absoluto, así que **la tarjeta mide exactamente
lo mismo con contador y sin él** (160 px, medido a 320 y 390).

### «Tu lista» compacta

Cada ítem ocupaba ~200 px para mostrar muy poco. Pasó a **filas de 74 px**
(79 con un nombre largo a 320): check, miniatura, nombre + categoría, y a la
derecha cantidad, foto y quitar, con el precio aproximado debajo.

> **Decisión: la miniatura ES el botón de foto.**
> Antes «Subir mi foto» era un renglón con su propio texto. Tocar la imagen
> para cambiar la imagen es lo que uno espera, y ahorra una línea entera por
> producto. En escritorio, donde sobra espacio, queda además el ícono de cámara.

El precio terminó en la columna derecha y no al lado del nombre: se probó al
lado y **a 320 px se montaba sobre el campo de cantidad**. Se vio en la
captura, no en el CSS.

### El modo discreto no tenía salida — bug real

Entrabas al modo discreto y no salías: el gesto de mantener presionado el borde
no se descubre, el botón «atrás» del teléfono cerraba el navegador, y al
reabrir seguías adentro. Tres causas, tres arreglos:

1. Un botón **«‹ Salir»** visible arriba a la derecha, de 44 px.
2. Al entrar se empuja una entrada de historial propia, así **el atrás del
   teléfono sale del modo** en vez de cerrar la app.
3. **El modo discreto dejó de guardarse.**

> **Decisión: el modo discreto es de la sesión, no una preferencia.**
> El papel claro/oscuro y la pestaña sí se guardan, porque son gustos. El modo
> discreto es algo que elegís para *este rato en la fila de la caja*. Si se
> guardara, reabrir la app te dejaría otra vez adentro sin pedirlo — que es
> exactamente el bug que encontró Nico.

---

## 7. Fotos reales con interruptor · `85829d0`, publicado en `eced9c6`

Nico quiso fotos de producto de verdad, porque se reconoce el producto al
instante, **pero conservando los dibujos** por si algún día monetiza la app y
tiene que dejar de usar imágenes bajadas.

Se sumaron 91 fotos (2,5 MB en total, la más pesada 60 kB) y un interruptor
**Fotos / Dibujos** al lado del buscador, que recuerda la elección.

> **Decisión: en «Dibujos» no se descarga ni una foto.**
> No se ocultan con CSS: el modo cambia *antes* de dibujar la pantalla, así que
> ningún `<img>` llega a apuntar a un `.jpg`. Ésa es la diferencia entre un
> interruptor cosmético y un interruptor que de verdad sirve como seguro. Hay un
> test que lo comprueba espiando los pedidos de red.

> **Decisión: la lista de fotos va embebida en el HTML, no en un JSON aparte.**
> La app tiene que abrirse con doble clic, y bajo `file://` el navegador no deja
> leer un JSON. Un `const FOTOS = new Set([...])` dentro del archivo funciona en
> los dos mundos. Lo regenera `herramientas/registrar_fotos.py`.

**89 fotos activas de 91.** `pan` y `papel-de-cocina` quedaron afuera solos:
sus archivos son byte-idénticos, o sea la imagen de relleno que sirve la tienda
cuando no tiene foto del producto. El script descarta las repetidas
automáticamente y esos dos productos se ven con su dibujo — el respaldo de
íconos probándose con datos reales en vez de con un test inventado.

### Dos defectos que sólo se vieron mirando la captura

- Los dibujos usan `mix-blend-mode: multiply` para apoyarse en el degradado de
  la tarjeta. Sobre una **foto**, ese mismo filtro dejaba pasar el ícono de
  atrás por las zonas blancas del envase: se veían las dos imágenes encimadas.
- Foto y dibujo se cruzaban a medio pintar mientras cargaban.

Ninguno de los dos se nota leyendo el CSS. Es la razón por la que todo cambio
visual de este proyecto se mira en una captura antes de darlo por bueno.

### La salvedad de licencia

Las fotos salen de fichas de disco.com.uy (87), tata.com.uy (3) y Wikimedia
(1), y **nadie nos cedió derechos sobre ellas**. Mientras la app sea personal y
gratuita el riesgo es bajo; si se monetiza, hay que apagarlas. Está escrito con
todas las letras, producto por producto, en
[`productos/FOTOS.md`](../productos/FOTOS.md).

---

## 8. La suite entera en verde · `d7a6237`

La suite fallaba **sólo cuando corría completa**, y fallaba en lugares
distintos cada vez. La sospecha inicial era contaminación entre módulos.

**No era.** Cada test levanta su propio Chromium, así que no hay estado que se
filtre. Lo que la suite completa aporta es **carga de máquina**, y la carga
destapa código no determinista. Eran tres cosas, y una era un defecto real de
la app:

### El salto de teclado llegaba tarde

`loadCatalog()` esperaba al `fetch` de `productos.json` para la primera
pintada. Durante esos ~100 ms la lista guardada no existía y «Ir a mi lista»
todavía no estaba en el orden de tabulado: **quien navega con teclado apretaba
Tab, caía en el buscador, y el salto le aparecía después, debajo del dedo.**

Ahora se pinta de entrada con la copia embebida y el `fetch` sólo refresca.
Medido con una sonda que aprieta Tab apenas vuelve `reload()`, con cuatro
Chromium de ruido en paralelo:

```
antes:   3 de 5 caían en 'search'
después: 5 de 5 caen en 'skip-list'
```

De yapa apareció un bug latente al lado: `catalog` se pisaba *antes* de
validar, así que un `productos.json` inválido dejaba la app con el catálogo
vacío en vez de caer a la copia embebida.

### Un test que nunca fue determinista

`expect_file_chooser` depende de cómo Chromium contabilice el gesto del
usuario, y bajo carga deja de abrir el diálogo. Se comprobó corriéndolo tres
veces sobre `db59e99` —la versión que ya estaba publicada, sin ninguno de estos
cambios—: 2 rojas y 1 verde. Ahora comprueba lo que la app sí controla, que es
que el Enter sobre el botón llegue al input de archivo.

### Dos floats comparados con `assertEqual`

`160.46871948242188 != 160.46875`. El redondeo de subpíxeles cambia en el
último decimal según cuánto esté trabajando la máquina.

> **Lección: cuando un test falla sólo en la suite completa, la máquina
> cargada es el microscopio, no el culpable.** No hay que subirle el timeout:
> hay que mirar qué está esperando el test sin decirlo. Una de las tres veces,
> lo que estaba escondido era un defecto real que afectaba a personas de verdad.

Verificación: la suite completa tres veces seguidas en verde, la tercera con
cuatro Chromium machacando la máquina en paralelo (tardó el doble, 387 s contra
190 s, y quedó verde igual).

> **Pendiente de integrar.** A diferencia de todo lo anterior, `d7a6237`
> todavía vive sólo en la rama `fix/suite-completa-verde`: no está en `main`.
> Los arreglos de los dos tests sí llegaron a `main` por otro camino, pero el
> del salto de teclado —el defecto real de la app— no.

---

## Línea de tiempo

| Commit | Qué |
|---|---|
| `cd1fc70` | App inicial: catálogo, lista, total, foto propia |
| `c44e988` | Plan escrito del modo Libreta |
| `e51c491` | Catálogo genérico de 91 productos + modo Libreta |
| `51b1b12` | 91 ilustraciones SVG propias, con texto alternativo |
| `78c1f8a` | Publicación de las ilustraciones |
| `257bd6c` | 3 columnas en móvil, tarjetas compactas, precio «aprox.» |
| `fa197c1` | El `+` se achica y deja ver la ilustración |
| `8ddfbc2` | Contador por producto, lista compacta, salida del modo discreto |
| `85829d0` | Fotos reales + interruptor Fotos/Dibujos |
| `eced9c6` | Publicación de las fotos y de las correcciones móviles |
| `fa98635` | Estado publicado actual |
| `d7a6237` | Suite completa verde y reproducible |

El tag **`respaldo-iconos-svg`** apunta a `db59e99`, la última versión sin
fotos, por si hay que volver.

---

## Lo que atraviesa todo el proyecto

**Nada se da por bueno sin medirlo.** Cada cambio visual tiene su captura a 390
y 320 px en `evidencia/`, y los números salen de medir el DOM, no de mirar el
CSS. Los dos defectos del punto 7 son la prueba de por qué: eran invisibles en
el código y obvios en la imagen.

**Las decisiones se escriben donde se toman.** Los comentarios del código
cuentan *por qué* algo es así —no qué hace, que se lee solo— y especialmente
qué pasó la vez que se hizo distinto.

**Lo que Nico encuentra usando la app pesa más que cualquier test.** Las tres
correcciones del punto 6 salieron de que probó la app publicada en su teléfono.
Ningún test habría encontrado que el modo discreto no tenía salida, porque el
test sabía el gesto secreto.
