# Las fotos de producto

## Qué son y de dónde salen

Las 91 `productos/<id>.jpg` son **fotos de producto tomadas de las fichas de
tiendas uruguayas** (las bajó el agente web-researcher). Sirven para una sola
cosa: que al abrir la app reconozcas el producto de un vistazo, que es más
rápido que leer el nombre.

| Origen | Fotos |
|---|---|
| disco.com.uy | 87 |
| tata.com.uy | 3 |
| commons.wikimedia.org | 1 |

## Licencia: leé esto antes de monetizar

**No hay una licencia que nos autorice a usarlas.** Son fotos de catálogo de
cada tienda y de cada marca; se bajaron para identificar el producto, no son
obra del proyecto y nadie nos cedió derechos sobre ellas. Mientras la app sea
una herramienta personal y gratuita el riesgo es bajo, pero **si alguna vez se
monetiza, hay que dejar de mostrarlas.**

Por eso existe el interruptor **Fotos / Dibujos** y por eso los dibujos
siguen en el repo. Hay dos formas de apagar las fotos:

1. **Por usuario:** el interruptor de la fila de controles. Queda guardado en
   el navegador y en modo «Dibujos» la app **no pide ni una foto**.
2. **Para todos, de una:** vaciar la lista `const FOTOS=new Set([...])` de
   `index.html` (o borrar los `.jpg` y correr
   `python3 herramientas/registrar_fotos.py`). La app vuelve a ser 100 %
   ilustraciones propias, sin tocar una línea de lógica ni un test.

Las ilustraciones SVG **no** se borran nunca: son el respaldo y son obra
propia. Ver `CREDITOS.md`.

## Peso

| | |
|---|---|
| 91 fotos | 2,5 MB |
| La más pesada | 60 kB (`papa.jpg`) |
| Tamaño | 500×500 |

Se cargan con `loading="lazy"` y `decoding="async"`, y con `width`/`height`
declarados: no bloquean el primer pintado y la grilla no salta. En el catálogo
sólo se descargan las que entran en pantalla.

## Si una foto falta o no carga

Cae sola, en dos escalones: primero al **dibujo SVG** del producto y, si ése
tampoco está, se apaga y queda el **ícono de su categoría**. Nunca hay un
hueco ni el ícono de imagen rota. `tests/test_imagenes.py` lo comprueba
rompiendo una imagen a propósito.

## Detalle por producto

| Archivo | Producto | Marca de la foto | Fuente |
|---|---|---|---|
| `aceite-de-oliva.jpg` | Aceite de oliva | Colinas de Garzón | [disco.com.uy](https://www.disco.com.uy/product/aceite-de-oliva-colinas-de-garzon-olio-novo-2024/379425) |
| `aceite-girasol.jpg` | Aceite girasol | Óptimo | [disco.com.uy](https://www.disco.com.uy/product/aceite-girasol-optimo-maiz-900-ml/502002) |
| `aceitunas.jpg` | Aceitunas | Olivoni | [disco.com.uy](https://www.disco.com.uy/product/aceitunas-verdes-olivoni-720-g/379682) |
| `acondicionador.jpg` | Acondicionador | Sedal | [disco.com.uy](https://www.disco.com.uy/product/acondicionador-sedal-ceramidas-650-ml/550977) |
| `agua-con-gas.jpg` | Agua con gas | Salus | [disco.com.uy](https://www.disco.com.uy/product/agua-salus-con-gas-1-5-l/590075) |
| `agua-sin-gas.jpg` | Agua sin gas | Salus | [disco.com.uy](https://www.disco.com.uy/product/agua-salus-sin-gas-2-25-l/590415) |
| `alfajor.jpg` | Alfajor | Punta Ballena | [disco.com.uy](https://www.disco.com.uy/product/alfajor-triple-punta-ballena-60-g/602813) |
| `arroz.jpg` | Arroz | Saman | [disco.com.uy](https://www.disco.com.uy/product/arroz-blanco-saman-1-kg/523035) |
| `atun.jpg` | Atún | La Campagnola | [disco.com.uy](https://www.disco.com.uy/product/atun-en-aceite-la-campagnola-170-g/711001) |
| `azucar.jpg` | Azúcar | Bella Unión | [disco.com.uy](https://www.disco.com.uy/product/azucar-blanca-bella-union-1-kg/530051) |
| `banana.jpg` | Banana | — | [disco.com.uy](https://www.disco.com.uy/product/banana-organica-x-200g/414100) |
| `batata.jpg` | Batata | — | [disco.com.uy](https://www.disco.com.uy/product/boniato-importado/400762) |
| `bizcochos.jpg` | Bizcochos | — | [disco.com.uy](https://www.disco.com.uy/product/bizcochos-kg/299901) |
| `bolsas-de-residuos.jpg` | Bolsas de residuos | Unisold | [disco.com.uy](https://www.disco.com.uy/product/bolsa-residuo-en-rollo-unisold-50x62-cm-negra-10-un/344080) |
| `bolso-matero.jpg` | Bolso matero | — | [disco.com.uy](https://www.disco.com.uy/product/matera-lisboa-taupe/455964) |
| `bombilla.jpg` | Bombilla | — | [disco.com.uy](https://www.disco.com.uy/product/bombilla-lisa/940178) |
| `cacao.jpg` | Cacao | Nestlé | [disco.com.uy](https://www.disco.com.uy/product/cacao-en-polvo-nestle-200-g/620161) |
| `cafe.jpg` | Café | Bahía | [disco.com.uy](https://www.disco.com.uy/product/cafe-molido-bahia-100-g/641096) |
| `cebolla.jpg` | Cebolla | — | [disco.com.uy](https://www.disco.com.uy/product/cebolla-bandeja/400173) |
| `cepillo-de-dientes.jpg` | Cepillo de dientes | Colgate | [disco.com.uy](https://www.disco.com.uy/product/cepillo-de-dientes-colgate-smiles-barbie-2-un./633448) |
| `cerveza.jpg` | Cerveza | Patricia | [disco.com.uy](https://www.disco.com.uy/product/cerveza-patricia-960-ml/550431) |
| `crema-corporal.jpg` | Crema corporal | Nivea | [disco.com.uy](https://www.disco.com.uy/product/crema-corporal-nivea-piernas-relajadas-400-ml/683561) |
| `crema-de-leche.jpg` | Crema de leche | Calcar | [disco.com.uy](https://www.disco.com.uy/product/crema-de-leche-calcar-1-l/242367) |
| `crema-dental.jpg` | Crema dental | Kolynos | [disco.com.uy](https://www.disco.com.uy/product/crema-dental-kolynos-triple-frescura/958452) |
| `desodorante.jpg` | Desodorante | Rexona | [disco.com.uy](https://www.disco.com.uy/product/desodorante-rexona-powder/683334) |
| `desodorante-de-ambiente.jpg` | Desodorante de ambiente | Glade | [disco.com.uy](https://www.disco.com.uy/product/desodorante-de-ambiente-glade-aparato/353603) |
| `detergente-lavavajillas.jpg` | Detergente lavavajillas | Cristal | [disco.com.uy](https://www.disco.com.uy/product/deter-lavavajilla-cristal-ultra-640-cc/753122) |
| `detergente-ropa.jpg` | Detergente ropa | Nevex | [disco.com.uy](https://www.disco.com.uy/product/detergente-cristalino-nevex-limon-1.25-l/811746) |
| `dulce-de-batata.jpg` | Dulce de batata | Los Nietitos | [disco.com.uy](https://www.disco.com.uy/product/dulce-de-batata-los-nietitos/511333) |
| `dulce-de-leche.jpg` | Dulce de leche | Conaprole | [disco.com.uy](https://www.disco.com.uy/product/dulce-de-leche-conaprole-500-g/220376) |
| `dulce-de-membrillo.jpg` | Dulce de membrillo | Doña Elvira | [disco.com.uy](https://www.disco.com.uy/product/dulce-de-membrillo-dona-elvira/682887) |
| `energizante.jpg` | Energizante | Red Bull | [disco.com.uy](https://www.disco.com.uy/product/bebida-energizante-red-bull-250-ml/590578) |
| `enjuague-bucal.jpg` | Enjuague bucal | Biodent | [disco.com.uy](https://www.disco.com.uy/product/enjuague-bucal-biodent-zeta-290-ml/628692) |
| `esponja.jpg` | Esponja | — | [disco.com.uy](https://www.disco.com.uy/product/esponja-guante/353386) |
| `fideos.jpg` | Fideos | Adria | [disco.com.uy](https://www.disco.com.uy/product/fideos-adria-monitas-multicolor/730086) |
| `flan.jpg` | Flan | Conaprole | [disco.com.uy](https://www.disco.com.uy/product/flan-conaprole-viva-0-220-g/241268) |
| `galletita-maria.jpg` | Galletita maría | Famosa | [disco.com.uy](https://www.disco.com.uy/product/galletita-maria-famosa-300-g/745011) |
| `galletitas-banadas.jpg` | Galletitas bañadas | Portezuelo | [disco.com.uy](https://www.disco.com.uy/product/galletita-con-chips-banadas-portezuelo-160-g/602180) |
| `galletitas-de-agua.jpg` | Galletitas de agua | Famosa | [tata.com.uy](https://www.tata.com.uy/galletas-al-agua-famosa-255-g/p) |
| `galletitas-rellenas.jpg` | Galletitas rellenas | Portezuelo | [disco.com.uy](https://www.disco.com.uy/product/galletitas-rellenas-portezuelo-chocolate-110-g/602753) |
| `galletitas-surtidas.jpg` | Galletitas surtidas | Portezuelo | [disco.com.uy](https://www.disco.com.uy/product/galletitas-surtidas-portezuelo-400-g/690069) |
| `gaseosa.jpg` | Gaseosa | Paso de los Toros | [disco.com.uy](https://www.disco.com.uy/product/refresco-paso-de-los-toros-1-l/590175) |
| `gelatina.jpg` | Gelatina | Royal | [disco.com.uy](https://www.disco.com.uy/product/gelatina-royal-sin-sabor-14-g/619972) |
| `gofio.jpg` | Gofio | La Abundancia | [disco.com.uy](https://www.disco.com.uy/product/gofio-la-abundancia-450-g/630406) |
| `harina.jpg` | Harina | — | [disco.com.uy](https://www.disco.com.uy/product/harina-000-precio-lider/345176) |
| `jabon-de-tocador.jpg` | Jabón de tocador | Palmolive | [disco.com.uy](https://www.disco.com.uy/product/jabon-de-tocador-palmolive-150-g/600376) |
| `jabon-en-polvo.jpg` | Jabón en polvo | Nevex | [disco.com.uy](https://www.disco.com.uy/product/jabon-en-polvo-nevex-matic-800-g/711037) |
| `jugo-en-polvo.jpg` | Jugo en polvo | Clight | [disco.com.uy](https://www.disco.com.uy/product/refresco-clight-manzana-deliciosa-7-g/570401) |
| `jugo-saborizado.jpg` | Jugo saborizado | Salus | [disco.com.uy](https://www.disco.com.uy/product/agua-salus-frutte-pomelo-1-5-l/590216) |
| `ketchup.jpg` | Ketchup | Cololo | [disco.com.uy](https://www.disco.com.uy/product/ketchup-cololo-200-g/379589) |
| `lavandina.jpg` | Lavandina | Cristal | [disco.com.uy](https://www.disco.com.uy/product/agua-lavandina-en-gel-solucion-cristal-1-l/753112) |
| `leche.jpg` | Leche | Conaprole | [disco.com.uy](https://www.disco.com.uy/product/leche-entera-conaprole-larga-vida-1-l/240513) |
| `leche-chocolatada.jpg` | Leche chocolatada | Colet | [disco.com.uy](https://www.disco.com.uy/product/leche-chocolatada-colet-1-l/245885) |
| `lechuga.jpg` | Lechuga | — | [disco.com.uy](https://www.disco.com.uy/product/lechuga-crespa/400018) |
| `lentejas.jpg` | Lentejas | — | [disco.com.uy](https://www.disco.com.uy/product/lentejas-400-g/420130) |
| `limpiador.jpg` | Limpiador | Cif | [disco.com.uy](https://www.disco.com.uy/product/limpiador-cif-vidrios-900-ml/707269) |
| `mandioca.jpg` | Mandioca | — | [disco.com.uy](https://www.disco.com.uy/product/mandioca-x-300-g/471014) |
| `manteca.jpg` | Manteca | Conaprole | [disco.com.uy](https://www.disco.com.uy/product/manteca-conaprole-200-g/241115) |
| `manzana.jpg` | Manzana | — | [commons.wikimedia.org](https://commons.wikimedia.org/wiki/File:Red_Apple.jpg) |
| `mate.jpg` | Mate | — | [disco.com.uy](https://www.disco.com.uy/product/mate-con-bombilla-discovery-350-ml/455387) |
| `mayonesa.jpg` | Mayonesa | Heinz | [disco.com.uy](https://www.disco.com.uy/product/mayonesa-heinz-390-g/664296) |
| `miel.jpg` | Miel | Los Nietitos | [disco.com.uy](https://www.disco.com.uy/product/miel-los-nietitos-420g/665787) |
| `naranja.jpg` | Naranja | — | [disco.com.uy](https://www.disco.com.uy/product/naranja-importada-en-malla/405478) |
| `pan.jpg` | Pan | — | [disco.com.uy](https://www.disco.com.uy/product/pan-flauta/299023) |
| `panales.jpg` | Pañales | Pampers | [disco.com.uy](https://www.disco.com.uy/product/panales-pampers-confort-sec-x-xxg-44-un./621407) |
| `papa.jpg` | Papa | — | [disco.com.uy](https://www.disco.com.uy/product/papines-wellino-wernsing-750-g/233159) |
| `papel-de-aluminio.jpg` | Papel de aluminio | Darnel | [disco.com.uy](https://www.disco.com.uy/product/papel-de-aluminio-darnel-rollo-30-cm-x-4-m/625131) |
| `papel-de-cocina.jpg` | Papel de cocina | Maxim | [disco.com.uy](https://www.disco.com.uy/product/rollo-de-cocina-maxim-x-200/625511) |
| `papel-higienico.jpg` | Papel higiénico | Noble | [disco.com.uy](https://www.disco.com.uy/product/papel-higienico-noble-2-un./650211) |
| `pera.jpg` | Pera | — | [disco.com.uy](https://www.disco.com.uy/product/pera-importada/400157) |
| `polenta.jpg` | Polenta | — | [disco.com.uy](https://www.disco.com.uy/product/polenta-gourmet-400-g/630790) |
| `porotos.jpg` | Porotos | — | [disco.com.uy](https://www.disco.com.uy/product/porotos-revelacion-350-g/345521) |
| `pure-de-tomate.jpg` | Puré de tomate | Noel | [disco.com.uy](https://www.disco.com.uy/product/pure-de-tomate-noel-520-g/674746) |
| `queso.jpg` | Queso | Farming | [disco.com.uy](https://www.disco.com.uy/product/queso-magro-farming-fetas-200-g/271717) |
| `queso-crema.jpg` | Queso crema | Conaprole | [disco.com.uy](https://www.disco.com.uy/product/queso-crema-conacrem-conaprole-370-g/271780) |
| `queso-rallado.jpg` | Queso rallado | Conaprole | [disco.com.uy](https://www.disco.com.uy/product/queso-rallado-sbrinz-fino-conaprole-200-g/270430) |
| `quitagrasa.jpg` | Quitagrasa | — | [disco.com.uy](https://www.disco.com.uy/product/desengrasante-multiproposito/772233) |
| `sal.jpg` | Sal | Urusal | [disco.com.uy](https://www.disco.com.uy/product/sal-fina-urusal-yodada-500-g/662970) |
| `salchichas.jpg` | Salchichas | Schneck | [disco.com.uy](https://www.disco.com.uy/product/salchichas-alemanes-schneck-x-500-g/331225) |
| `shampoo.jpg` | Shampoo | Sedal | [disco.com.uy](https://www.disco.com.uy/product/shampoo-sedal-ceramidas-930ml/635226) |
| `te.jpg` | Té | La Virginia | [disco.com.uy](https://www.disco.com.uy/product/te-negro-la-virginia-x-12-sobres/601857) |
| `termo.jpg` | Termo | Stanley | [disco.com.uy](https://www.disco.com.uy/product/termo-stanley-1,4-l-azul/406441) |
| `toallitas-femeninas.jpg` | Toallitas femeninas | Ladysoft | [tata.com.uy](https://tata.com.uy/toallas-femeninas-ladysoft-clasica-con-alas-tela-suave-8-unid-/p) |
| `tomate.jpg` | Tomate | — | [tata.com.uy](https://tata.com.uy/tomate-500-g/p) |
| `tostadas.jpg` | Tostadas | — | [disco.com.uy](https://www.disco.com.uy/product/tostadas-dulces-180-g/296092) |
| `vinagre.jpg` | Vinagre | — | [disco.com.uy](https://www.disco.com.uy/product/vinagre-jerez-ybarra-250-ml/500366) |
| `vino.jpg` | Vino | Los Loros (Los Cerros de San Juan) | [disco.com.uy](https://www.disco.com.uy/product/vino-tinto-los-loros-tannat/602126) |
| `yerba.jpg` | Yerba | Canarias | [disco.com.uy](https://www.disco.com.uy/product/yerba-canarias-1-kg/649007) |
| `yogur.jpg` | Yogur | Conaprole | [disco.com.uy](https://www.disco.com.uy/product/yogur-conaprole-integral-500-g/241720) |
| `zanahoria.jpg` | Zanahoria | — | [disco.com.uy](https://www.disco.com.uy/product/zanahoria-organica/400112) |
| `zapallo.jpg` | Zapallo | — | [disco.com.uy](https://www.disco.com.uy/product/zapallo-kabutia-aprox-1-kg/412127) |
