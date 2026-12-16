"""Testes do ARA 950 — contas, filtro, ranking, validações, servidor."""

import json
import os
import sys
import threading
import unittest
import urllib.error
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from bolso.core import (  # noqa: E402
    APARELHOS, MODELOS, cache_kv_gb, catalogo, grafico_svg, ram_necessaria_gb,
    recomendar, tamanho_gb, velocidade_tok_s,
)
from bolso.server import criar_servidor  # noqa: E402


class TestContas(unittest.TestCase):
    def test_tamanho_parametros_vezes_bits(self):
        # 7B em Q4: 7 × 4/8 × 1,08 = 3,78 GB
        self.assertAlmostEqual(tamanho_gb(7.0, 4), 3.78)
        # 1B em Q8: 1 × 1 × 1,08
        self.assertAlmostEqual(tamanho_gb(1.0, 8), 1.08)
        # metade dos bits, metade do tamanho
        self.assertAlmostEqual(tamanho_gb(3.0, 2) * 2, tamanho_gb(3.0, 4))

    def test_cache_kv_cresce_com_contexto_e_modelo(self):
        self.assertAlmostEqual(cache_kv_gb(7.0, 8192), 8.192 * 7 * 0.02)
        self.assertGreater(cache_kv_gb(7.0, 16384), cache_kv_gb(7.0, 4096))
        self.assertGreater(cache_kv_gb(14.0, 4096), cache_kv_gb(1.0, 4096))

    def test_ram_soma_arquivo_kv_e_runtime(self):
        esperado = tamanho_gb(3.0, 4) + cache_kv_gb(3.0, 4096) + 0.35
        self.assertAlmostEqual(ram_necessaria_gb(3.0, 4, 4096), esperado)

    def test_velocidade_limitada_pela_banda(self):
        # banda 25 GB/s, arquivo 2,5 GB → 25/2,5 × 0,65 = 6,5 tok/s
        self.assertAlmostEqual(velocidade_tok_s(25.0, 2.5), 6.5)
        # modelo menor = mais rápido no mesmo aparelho
        self.assertGreater(velocidade_tok_s(25.0, tamanho_gb(1.0, 4)),
                           velocidade_tok_s(25.0, tamanho_gb(7.0, 4)))
        with self.assertRaises(ValueError):
            velocidade_tok_s(25.0, 0)


class TestRecomendacao(unittest.TestCase):
    def test_demo_deterministica_e_coerente(self):
        r1, r2 = recomendar(), recomendar()
        self.assertEqual(r1, r2)
        self.assertEqual(r1["aparelho"]["id"], "celular_medio")
        self.assertEqual(r1["tarefa"], "conversa")
        self.assertIsNotNone(r1["recomendado"])
        self.assertEqual(r1["recomendado"]["posicao"], 1)
        # todo modelo está dentro ou fora, sem sumir nem duplicar
        ids = [a["id"] for a in r1["na_mochila"] + r1["fora_da_mochila"]]
        self.assertEqual(sorted(ids), sorted(m["id"] for m in MODELOS))

    def test_filtro_por_ram_com_folga(self):
        r = recomendar()
        disponivel = r["aparelho"]["ram_disponivel_gb"]
        teto = disponivel * 0.9  # margem de 10%
        for a in r["na_mochila"]:
            self.assertLessEqual(a["escolha"]["ram_necessaria_gb"], teto)
            self.assertGreaterEqual(a["escolha"]["folga_gb"], 0)
        for a in r["fora_da_mochila"]:
            # nem a menor quantização cabe com a folga pedida
            self.assertGreater(a["menor_ram_possivel_gb"], teto)

    def test_ranking_por_pontuacao_decrescente(self):
        r = recomendar({"aparelho": "desktop", "tarefa": "codigo"})
        pontos = [a["escolha"]["pontuacao"] for a in r["na_mochila"]]
        self.assertEqual(pontos, sorted(pontos, reverse=True))
        self.assertEqual([a["posicao"] for a in r["na_mochila"]],
                         list(range(1, len(pontos) + 1)))

    def test_aparelho_maior_cabe_mais(self):
        entrada = recomendar({"aparelho": "celular_entrada"})
        desktop = recomendar({"aparelho": "desktop"})
        self.assertLess(len(entrada["na_mochila"]),
                        len(desktop["na_mochila"]))
        self.assertEqual(len(desktop["fora_da_mochila"]), 0)

    def test_margem_maior_exclui_mais(self):
        frouxa = recomendar({"margem_folga_pct": 0})
        apertada = recomendar({"margem_folga_pct": 80})
        self.assertLessEqual(len(apertada["na_mochila"]),
                             len(frouxa["na_mochila"]))

    def test_contexto_limitado_ao_maximo_do_modelo(self):
        r = recomendar({"aparelho": "desktop", "contexto_tokens": 131072})
        bolinha = next(a for a in r["na_mochila"] if a["id"] == "bolinha-05")
        self.assertEqual(bolinha["contexto_uso"], 4096)
        self.assertTrue(bolinha["contexto_limitado"])

    def test_aparelho_personalizado(self):
        r = recomendar({"aparelho": {"nome": "Tablet da gaveta",
                                     "ram_gb": 6, "banda_gb_s": 18,
                                     "reserva_sistema_gb": 2}})
        self.assertEqual(r["aparelho"]["nome"], "Tablet da gaveta")
        self.assertEqual(r["aparelho"]["ram_disponivel_gb"], 4.0)

    def test_escolha_e_melhor_quantizacao_que_cabe(self):
        r = recomendar({"aparelho": "notebook_leve", "tarefa": "resumo"})
        for a in r["na_mochila"]:
            cabem = [o for o in a["opcoes"] if o["cabe_com_folga"]]
            self.assertEqual(a["escolha"]["pontuacao"],
                             max(o["pontuacao"] for o in cabem))


class TestValidacoes(unittest.TestCase):
    def test_aparelho_desconhecido(self):
        with self.assertRaises(ValueError):
            recomendar({"aparelho": "geladeira"})

    def test_tarefa_desconhecida(self):
        with self.assertRaises(ValueError):
            recomendar({"tarefa": "adivinhacao"})

    def test_contexto_invalido(self):
        for ruim in (0, 100, -5, "4096", 4096.5, True):
            with self.assertRaises(ValueError):
                recomendar({"contexto_tokens": ruim})

    def test_margem_invalida(self):
        for ruim in (-1, 95, "dez"):
            with self.assertRaises(ValueError):
                recomendar({"margem_folga_pct": ruim})

    def test_campo_desconhecido(self):
        with self.assertRaises(ValueError):
            recomendar({"baixar_modelo": True})

    def test_aparelho_personalizado_invalido(self):
        with self.assertRaises(ValueError):  # reserva >= RAM
            recomendar({"aparelho": {"ram_gb": 4, "banda_gb_s": 10,
                                     "reserva_sistema_gb": 4}})
        with self.assertRaises(ValueError):  # falta RAM
            recomendar({"aparelho": {"banda_gb_s": 10}})

    def test_catalogo_completo_e_rotulado(self):
        c = catalogo()
        self.assertIn("fictícios", c["aviso"])
        self.assertEqual(set(c["aparelhos"]), set(APARELHOS))
        for m in c["modelos"]:
            self.assertEqual(set(m["aptidoes"]), set(c["tarefas"]))


class TestGrafico(unittest.TestCase):
    def test_grafico_deterministico(self):
        self.assertEqual(grafico_svg(), grafico_svg())
        svg = grafico_svg()
        self.assertTrue(svg.startswith("<svg"))
        self.assertIn("RAM disponível", svg)
        for m in MODELOS:
            self.assertIn(m["nome"], svg)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = criar_servidor(0)  # porta efêmera
        cls.porta = cls.servidor.server_address[1]
        cls.fio = threading.Thread(target=cls.servidor.serve_forever,
                                   daemon=True)
        cls.fio.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()
        cls.servidor.server_close()

    def _get(self, rota):
        with urllib.request.urlopen(
                f"http://127.0.0.1:{self.porta}{rota}", timeout=5) as resp:
            return resp.status, resp.read().decode("utf-8")

    def _post(self, rota, corpo):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}{rota}",
            data=json.dumps(corpo).encode("utf-8"),
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))

    def test_health(self):
        status, corpo = self._get("/api/health")
        dados = json.loads(corpo)
        self.assertEqual(status, 200)
        self.assertEqual(dados["ok"], True)
        self.assertEqual(dados["agente"], "ara950")
        self.assertEqual(dados["porta"], 9500)

    def test_demo(self):
        status, corpo = self._get("/api/demo")
        dados = json.loads(corpo)
        self.assertEqual(status, 200)
        self.assertEqual(dados["recomendado"]["nome"],
                         recomendar()["recomendado"]["nome"])

    def test_post_recomendar(self):
        status, dados = self._post(
            "/api/recomendar",
            {"aparelho": "celular_entrada", "tarefa": "traducao"})
        self.assertEqual(status, 200)
        self.assertEqual(dados["aparelho"]["id"], "celular_entrada")
        self.assertEqual(dados["tarefa"], "traducao")

    def test_post_invalido_400(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self._post("/api/recomendar", {"aparelho": "geladeira"})
        self.assertEqual(ctx.exception.code, 400)

    def test_pagina_mochila(self):
        status, corpo = self._get("/")
        self.assertEqual(status, 200)
        self.assertIn("mochila", corpo)
        self.assertIn("/api/recomendar", corpo)
        self.assertNotIn("http://", corpo.replace("http://127.0.0.1", ""))
        self.assertNotIn("https://", corpo)

    def test_rota_desconhecida_404(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self._get("/api/nada")
        self.assertEqual(ctx.exception.code, 404)


if __name__ == "__main__":
    unittest.main()
