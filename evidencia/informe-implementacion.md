## INFORME — Programador
VEREDICTO: IMPLEMENTADO
RAMA: `feature/lista-compras`
COMMITS: `ef9ea61` Prioritize mobile shopping over introductory chrome; `f72997f` Expand shopping controls to reliable touch targets; `6b86561` Provide direct keyboard access to the populated list; `9038767` Turn the empty list into a direct catalog action; `b4979d3` Restore removed products with photos and stabilize reload tests; `9a4a5a3` Polish brand spacing, motion preference and summary legibility; `540e649` Capture mobile review at 360 and 390 pixels.

### Qué he hecho
- `index.html:10-13`: hero y vacío compactos en móvil, zonas táctiles de 44 px, marca agrupada y rótulos de 12 px; sin alterar la paleta.
- `index.html:19-25,55-63`: salto temprano «Ir a mi lista», botón «Explorar productos» que enfoca búsqueda, resumen oculto cuando la lista está vacía, y «Deshacer» con restauración de cantidad, foto y foco. Se omite la animación JS de agregar con movimiento reducido.
- `tests/test_mobile_review.py:9-97`: ocho regresiones de la revisión. `tests/support.py:1-21`: servidor local solo de pruebas para recargas deterministas; `tests/test_lista_compras.py:21-79`: pruebas de persistencia y selector de foto corren en HTTP, manteniendo la comprobación `file://` del catálogo local.

### Antes → después (360 × 800, medidas en CSS px)
1. Catálogo: encabezado hero ≈248 → 108; inicio del catálogo y=947 → búsqueda y=432,6 y primer producto completo hasta y=761,6. A 390 × 844: búsqueda y=432,6 y producto hasta y=761,6.
2. Zonas: agregar 32×32 → 44×44; comprado 20×37 → 44×44; quitar 26×26 → 44×44; foto 71×22,5 → 75×44.
3. Teclado: antes 35 controles de catálogo antes de la lista → primer Tab «Ir a mi lista» (90×44, y=19) con lista poblada; Enter enfoca su primera casilla.
4. Vacío: antes sin acción y con «0 comprados» → «Explorar productos» 153×44 (y=255,5), que enfoca búsqueda; resumen oculto hasta añadir un producto.
5. Quitar: antes sin Deshacer y foco en BODY → botón «Deshacer» 82×44 con foco directo; Enter restaura el producto, cantidad y foto propia, y enfoca su casilla.
Menores: hueco del punto de marca 12 → 0 px; rótulos del resumen 11 → 12 px; `button.animate()` 210 ms → no se ejecuta con movimiento reducido.

### Pruebas
- escritas: primera pantalla 360; zonas táctiles; salto de teclado; vacío/acción; Deshacer/foto/cantidad/foco; marca; movimiento reducido; legibilidad de resumen.
- salida real: `TMPDIR=/home/nico/.lc-tmp python3 -m unittest discover -s tests -v` → `Ran 14 tests in 44.775s`, `OK` (14 pasan, 0 fallan). `layout360 hero=108.0 search_y=432.6 first_bottom=761.6`.

### Cómo se verifica a mano
Abrir `/home/nico/Documentos/GitHub/Lista-compras/index.html` con doble clic. En móvil, tocar «Explorar productos», sumar una yerba, cambiar cantidad y foto, quitar y pulsar «Deshacer»; recargar para comprobar la foto. Con teclado, agregar un producto, recargar y usar Tab → Enter en «Ir a mi lista». Capturas nuevas: `evidencia/revision-360-vacio.png`, `evidencia/revision-360-lista.png`, `evidencia/revision-390-vacio.png`, `evidencia/revision-390-lista.png`.

### Desviaciones del plan / dudas
No se cambió el guardado de la app. Chromium de pruebas perdía a veces `localStorage` al recargar `file://`; las pruebas de recarga usan HTTP local y la comprobación de apertura directa se conserva. Con doble clic se usa la copia integrada de 33 productos; HTTP carga 107. `cobrowse_open` no está disponible en esta sesión (dos búsquedas sin resultados); capturas y mediciones se tomaron con Chromium local.

### Para el siguiente (revisores)
Inspeccionar en móvil real el acceso al catálogo con lista extensa y la subida de foto; revisar el flujo de «Deshacer» tras recargar y la diferencia de 33/107 productos entre `file://` y HTTP. La paleta, la imagen propia comprimida y `localStorage` de la app permanecen como estaban.
