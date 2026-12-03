"""Servidor HTTP local para pruebas deterministas de persistencia."""
import atexit
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

ROOT = Path(__file__).resolve().parents[1]


class QuietHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def log_message(self, format, *args):
        return None


server = ThreadingHTTPServer(('127.0.0.1', 0), QuietHandler)
Thread(target=server.serve_forever, daemon=True).start()
atexit.register(server.shutdown)
HTTP_APP = f'http://127.0.0.1:{server.server_port}/index.html'


def pasar_catalogo(pagina, paso=600, espera=120):
    """Scrollea todo el catálogo, como lo haría quien lo mira.

    Las fotos tienen `loading="lazy"` a propósito: las que quedan muy abajo
    del viewport NUNCA se descargan hasta que el usuario llega a ellas, así
    que un test que espere `img.complete` en toda la grilla sin scrollear se
    queda esperando para siempre. No es un bug de la app: es lo que pedimos.
    """
    alto = pagina.evaluate('document.documentElement.scrollHeight')
    for y in range(0, alto + paso, paso):
        pagina.evaluate(f'window.scrollTo(0, {y})')
        pagina.wait_for_timeout(espera)
    pagina.evaluate('window.scrollTo(0, 0)')
    pagina.wait_for_function(
        "[...document.querySelectorAll('.product-photo img')].every(i => i.complete)")
