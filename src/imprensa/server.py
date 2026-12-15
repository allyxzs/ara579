"""Servidor local do ARA 579 — só 127.0.0.1, só stdlib."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import core
from .web import PAGINA

PORTA = 5790


def _demo_completa():
    dados = core.dados_demo()
    saida = core.demo()
    saida.update(dados)  # releases/contatos/mencoes/crise p/ a página
    return saida


def fazer_handler():
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _enviar(self, codigo, corpo, tipo="application/json; charset=utf-8"):
            dados = corpo.encode("utf-8") if isinstance(corpo, str) else corpo
            self.send_response(codigo)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(dados)))
            self.end_headers()
            self.wfile.write(dados)

        def _json(self, codigo, obj):
            self._enviar(codigo, json.dumps(obj, ensure_ascii=False))

        def do_GET(self):
            try:
                if self.path == "/":
                    self._enviar(200, PAGINA, "text/html; charset=utf-8")
                elif self.path == "/api/health":
                    self._json(200, {"ok": True, "agente": "ara579",
                                     "porta": PORTA})
                elif self.path == "/api/demo":
                    self._json(200, _demo_completa())
                else:
                    self._json(404, {"erro": "rota não encontrada"})
            except core.ErroImprensa as e:
                self._json(400, {"erro": str(e)})

        def do_POST(self):
            try:
                tamanho = int(self.headers.get("Content-Length") or 0)
                if tamanho > 1_000_000:
                    raise core.ErroImprensa("corpo grande demais")
                corpo = json.loads(self.rfile.read(tamanho) or b"{}")
                if self.path == "/api/painel":
                    dados = corpo or core.dados_demo()
                    hoje = corpo.get("hoje") or core.HOJE_DEMO.isoformat()
                    self._json(200, core.analisar(dados, hoje))
                elif self.path == "/api/crise":
                    crise = corpo or core.dados_demo()["crise"]
                    self._json(200, core.avaliar_crise(
                        crise.get("checklist") or [],
                        crise.get("severidade", "media")))
                elif self.path == "/api/avancar":
                    self._json(200, core.avancar_status(
                        corpo["release"], corpo["novo_status"]))
                else:
                    self._json(404, {"erro": "rota não encontrada"})
            except (core.ErroImprensa, KeyError, TypeError, ValueError) as e:
                self._json(400, {"erro": str(e)})

    return Handler


def servir(porta=PORTA):
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), fazer_handler())
    print(f"ARA 579 Relações Públicas em http://127.0.0.1:{porta} "
          "(Ctrl+C para parar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
