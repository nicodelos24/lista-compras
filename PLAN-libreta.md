# Plan — La libreta (la función principal)

> Estado: **propuesta para aprobar**. Nada de código hasta que Nico diga "dale".
> Fecha: 2026-12-02 · Autor: hermes · Proyecto: Lista-compras

## La idea en una frase

La app tiene dos caras: **armás** la lista cómodo, con fotos y todo lindo; **en el súper** usás una
**libreta de papel** que se tacha con el dedo y que puede pasar totalmente desapercibida.

El catálogo con fotos es la puerta de entrada. La libreta es el producto.

---

## 1 · Los dos modos

### Modo ARMAR (el de hoy, mejorado)
- Catálogo visual con foto por producto, búsqueda y filtro por categoría.
- Tocar un producto lo manda a la libreta (no a una "lista" con tarjetas).
- Tres formas de tener la foto: **la predeterminada**, **subir una** del carrete, **sacar una** con la cámara.
- Sigue habiendo cantidad, pero es secundaria: se toca + para sumar, nada más.

### Modo LIBRETA (el nuevo, el importante)
- Pantalla completa de cuaderno. **Sin fotos, sin tarjetas, sin precios grandes, sin marca.**
- Lo que hay que comprar, escrito a mano, línea por línea.
- Pasar el dedo sobre un renglón lo **tacha** con un trazo que se dibuja.
- Un deshacer sutil abajo. Nada más.

Navegación: dos pestañas abajo, **Armar** y **Libreta**. En modo discreto la barra desaparece.

---

## 2 · Cómo se ve la libreta

**Papel escolar uruguayo**, que es lo que hace que se reconozca al instante:

| Pieza | Detalle |
|---|---|
| Hoja | crema (`#F6F2E6`), nunca blanco puro: el blanco grita "pantalla" |
| Renglones | azul muy suave cada 32 px, con la línea del margen en rojo pálido a la izquierda |
| Encuadernado | anillas arriba (o lomo a la izquierda) con sombra de relieve |
| Texto | tinta azul oscura, **fuente manuscrita real**, tamaño 18–20 px, línea base pegada al renglón |
| Irregularidad | cada renglón con una rotación de ±0,5° y un arranque apenas distinto: escrito, no tipografiado |
| Al tachar | trazo irregular de birome sobre el renglón, no una línea recta de CSS |
| Completado | el trazo se dibuja de izquierda a derecha (SVG `stroke-dashoffset`, ~180 ms) y queda |
| Cantidad | a la derecha, chiquita y gris, como anotada con lápiz: `×2` |

**Fuente:** una sola WOFF2 self-hosted (tipo *Caveat* o *Patrick Hand*), embebida en el archivo.
Cero CDN, sigue siendo un solo `index.html`.

---

## 3 · El gesto

- **Arrastrar el dedo sobre un renglón** → se tacha. Es el gesto principal, el que se siente.
- **Tocar** también tacha: nadie tiene que descubrir el arrastre, y sirve con teclado.
- **Deshacer** abajo, discreto: texto chico («deshacer») que aparece sólo después de tachar, se va solo a los 6 s.
- **Teclado**: Espacio tacha, `Ctrl/⌘+Z` deshace.
- Vibración corta al tachar, si el teléfono la soporta.

---

## 4 · Modo discreto (el motivo de todo)

El problema real: en el súper, una lista con fotos, colores y precios se ve desde lejos.
El modo discreto tiene que hacer que la pantalla parezca **una app de notas cualquiera**.

Cuando está activo:
- Fondo **papel oscuro**: casi negro (`#14140F`), tinta gris cálida. Como escribir en la oscuridad.
  Desde dos metros no se ve nada; de cerca, se lee perfecto.
- Se va **todo** lo que no sea la libreta: marca, pestañas, contadores, totales, sombras, colores.
- Sin animaciones que llamen la atención (el tachado queda instantáneo).
- Tipografía y márgenes idénticos al claro: la misma libreta, de noche.
- Un gesto chico para volver (mantener presionado el borde superior, o doble toque) — nada visible.

Y un segundo nivel, opcional: **«bajar brillo»**, que oscurece el contenido sobre el fondo oscuro
sin tocar la configuración del teléfono. Si molesta, se saca.

**No** se muestra el total en modo discreto. Los precios son justo lo que delata.

---

## 5 · El catálogo: muchos productos, pocas marcas

Hoy hay 33 productos, y entre ellos tres yerbas distintas. Al revés de lo que sirve.

Nuevo criterio: **~90 productos genéricos**, uno por cosa que se compra, sin variantes de marca.
Yerba, arroz, azúcar, aceite, fideos, harina, sal, café, leche, queso, manteca, yogur, huevos, pan,
detergente, lavandina, jabón, papel higiénico, shampoo, cepillo de dientes, bolsas de residuos…

- Una entrada por producto, con nombre genérico («Yerba», «Arroz», «Detergente»).
- Con **foto de referencia** cuando se consigue; si no, un **ícono SVG propio** por categoría.
- La marca no aparece: se compra «arroz», no «arroz Saman».
- Al agregar se puede ajustar la cantidad y, si se quiere, dejar una nota corta («el de caja azul»).

---

## 6 · Las fotos

- **Predeterminada**: la del catálogo.
- **Subir**: elegir del carrete.
- **Sacar foto**: `capture="environment"` en el `input` — abre la cámara trasera directo.
- Se guardan comprimidas a 320×320 en el navegador (ya funciona así y está aprobado).

Las fotos se ven **sólo en el modo Armar**. En la libreta no existen: la libreta es texto.

---

## 7 · Qué NO cambia

- Un solo `index.html` autocontenido, sin dependencias, sin build. Se abre con doble clic.
- Todo se guarda en el teléfono (localStorage). Nada sale de la máquina.
- La estética que el revisor aprobó: verde bosque, menta, superficies limpias.
- Los 14 tests siguen siendo la red: cada cambio los tiene que mantener en verde.

---

## 8 · Cómo se reparte

| Paso | Quién | Qué entrega |
|---|---|---|
| 1 | **web-researcher** | catálogo de ~90 productos genéricos con foto de referencia o `null` |
| 2 | **visual-designer** | la libreta: papel, renglones, encuadernado, fuente, el trazo del tachado y el modo oscuro — en un HTML de referencia |
| 3 | **frontend-senior-developer-designer** | lo implementa en la app, con los gestos y la persistencia |
| 4 | **ui-ux-reviewer** | crítica medida: contraste en papel oscuro, tamaño de renglón, gesto del tachado, discreción real |

---

## 9 · Decisiones que necesito de Nico

1. **¿Una sola libreta o varias?** (súper, feria, ferretería…). Propongo **una sola** al principio: menos
   botones, más rápido. Después se agregan pestañas de libreta si hacen falta.
2. **¿Fuente manuscrita embebida o la cursiva del sistema?** Propongo **embebida**: la cursiva del sistema
   en Android/iOS es fea y distinta en cada teléfono. Cuesta unos 30 KB y hace toda la diferencia.
3. **¿Papel escolar con renglones azules y margen rojo, o libreta de tapas negras?** Propongo **escolar**:
   se reconoce al instante y da el aire retro que pediste.
4. **¿El modo discreto es un interruptor aparte, o "papel oscuro" ya es discreto?** Propongo las dos cosas:
   «papel oscuro» como tema de la libreta, y «modo discreto» que además esconde todo lo demás.

Con esas cuatro respuestas, arranco el reparto.
