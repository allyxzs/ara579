"""Testes do ARA 579 — núcleo, demo/grafico determinísticos e servidor."""
import json
import os
import sys
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from imprensa import core, server  # noqa: E402


class TestReleases(unittest.TestCase):
    def test_novo_release_comeca_rascunho(self):
        r = core.novo_release("Título", "Porta-voz", "2026-12-20")
        self.assertEqual(r["status"], "rascunho")

    def test_fluxo_completo(self):
        r = core.novo_release("T", "P", "2026-12-20")
        for novo in ("revisao", "aprovado", "enviado", "publicado"):
            r = core.avancar_status(r, novo)
        self.assertEqual(r["status"], "publicado")

    def test_pular_etapa_falha(self):
        r = core.novo_release("T", "P", "2026-12-20")
        with self.assertRaises(core.ErroImprensa):
            core.avancar_status(r, "publicado")

    def test_voltar_para_revisao(self):
        r = dict(core.novo_release("T", "P", "2026-12-20"), status="aprovado")
        self.assertEqual(core.avancar_status(r, "revisao")["status"], "revisao")

    def test_resumo_demo(self):
        resumo = core.resumo_releases(core.dados_demo()["releases"])
        self.assertEqual(resumo["total"], 5)
        self.assertEqual(resumo["prontos_para_envio"],
                         ["Nova unidade de atendimento abre em janeiro"])
        self.assertEqual(len(resumo["atrasados"]), 1)
        self.assertEqual(resumo["atrasados"][0]["dias_atraso"], 5)


class TestMencoes(unittest.TestCase):
    def test_indice_sem_mencoes_eh_none(self):
        self.assertIsNone(core.pontuacao_reputacao([]))

    def test_indice_ponderado_pelo_alcance(self):
        mencoes = [
            {"veiculo": "A", "data": "2026-12-15", "tom": "positivo",
             "alcance_estimado": 9000},
            {"veiculo": "B", "data": "2026-12-15", "tom": "negativo",
             "alcance_estimado": 1000},
        ]
        self.assertEqual(core.pontuacao_reputacao(mencoes), 90.0)

    def test_tom_invalido(self):
        with self.assertRaises(core.ErroImprensa):
            core.pontuacao_reputacao([{"veiculo": "A", "data": "2026-12-15",
                                       "tom": "ótimo", "alcance_estimado": 1}])

    def test_resumo_e_serie(self):
        resumo = core.resumo_mencoes(core.dados_demo()["mencoes"])
        self.assertEqual(resumo["total"], 8)
        self.assertEqual(resumo["por_tom"],
                         {"positivo": 4, "neutro": 3, "negativo": 1})
        self.assertEqual(len(resumo["serie_diaria"]), 7)
        self.assertEqual(resumo["serie_diaria"][-1]["data"], "2026-12-15")
        self.assertIsNotNone(resumo["indice_reputacao"])


class TestContatosECrise(unittest.TestCase):
    def test_prioridade_contatos(self):
        prio = core.contatos_prioritarios(core.dados_demo()["contatos"])
        # Lúcia: relação 5, 25 dias sem contato -> 75, a maior.
        self.assertIn("Lúcia", prio[0]["nome"])
        self.assertEqual(prio[0]["prioridade"], 75)

    def test_relacionamento_fora_da_faixa(self):
        with self.assertRaises(core.ErroImprensa):
            core.contatos_prioritarios([{"nome": "X", "veiculo": "Y",
                                         "relacionamento": 9,
                                         "ultimo_contato": "2026-12-01"}])

    def test_crise_demo_critica(self):
        crise = core.dados_demo()["crise"]
        avaliacao = core.avaliar_crise(crise["checklist"], crise["severidade"])
        self.assertEqual(avaliacao["nivel"], "critico")
        self.assertEqual(avaliacao["percentual_feito"], 50)
        self.assertEqual(avaliacao["criticos_pendentes"],
                         ["Publicar nota oficial no canal próprio"])

    def test_crise_completa(self):
        avaliacao = core.avaliar_crise(
            [{"tarefa": "a", "feito": True, "critico": True}], "alta")
        self.assertEqual(avaliacao["nivel"], "pronto")

    def test_crise_vazia_falha(self):
        with self.assertRaises(core.ErroImprensa):
            core.avaliar_crise([])


class TestDemoGraficoServidor(unittest.TestCase):
    def test_demo_deterministica(self):
        self.assertEqual(core.demo(), core.demo())
        self.assertEqual(core.demo()["data_referencia"], "2026-12-15")

    def test_grafico_deterministico(self):
        svg = core.grafico_svg()
        self.assertEqual(svg, core.grafico_svg())
        self.assertIn("<svg", svg)
        self.assertIn("índice de reputação", svg)

    def test_servidor(self):
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.fazer_handler())
        porta = httpd.server_address[1]
        fio = threading.Thread(target=httpd.serve_forever, daemon=True)
        fio.start()
        try:
            def pegar(rota):
                with urllib.request.urlopen(
                        f"http://127.0.0.1:{porta}{rota}", timeout=5) as r:
                    return r.status, r.read().decode("utf-8")

            status, corpo = pegar("/api/health")
            self.assertEqual(status, 200)
            self.assertEqual(json.loads(corpo),
                             {"ok": True, "agente": "ara579", "porta": 5790})

            status, corpo = pegar("/api/demo")
            self.assertEqual(json.loads(corpo)["painel"]["releases"]["total"], 5)

            status, corpo = pegar("/")
            self.assertIn("sala de imprensa", corpo)
            self.assertIn("ARA 579", corpo)

            pedido = urllib.request.Request(
                f"http://127.0.0.1:{porta}/api/crise",
                data=json.dumps(core.dados_demo()["crise"]).encode(),
                headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(pedido, timeout=5) as r:
                self.assertEqual(json.loads(r.read())["nivel"], "critico")

            pedido = urllib.request.Request(
                f"http://127.0.0.1:{porta}/api/painel", data=b"{}",
                headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(pedido, timeout=5) as r:
                painel = json.loads(r.read())
            self.assertEqual(painel["mencoes"]["total"], 8)
        finally:
            httpd.shutdown()
            httpd.server_close()


if __name__ == "__main__":
    unittest.main()
