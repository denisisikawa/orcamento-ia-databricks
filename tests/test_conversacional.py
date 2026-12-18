"""Local tests for the conversational notebook. No endpoint is called."""
import json
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
NB = ROOT / "Justificativa-Conversacional.ipynb"

def carregar(caso="original"):
    class Widgets:
        def text(self, *args): pass
        def dropdown(self, *args): pass
        def get(self, k):
            return {"fonte_csv": str(ROOT/"data"/"base_orcamento.csv"), "caso": caso,
                    "pacote": "Software", "mes": "7", "modelo_ia": "",
                    "pergunta": "O que levo para o forecast?"}[k]
    e = dict(dbutils=SimpleNamespace(widgets=Widgets()), display=lambda *x: None,
             displayHTML=lambda *x: None, print=lambda *x: None)
    for i,c in enumerate(json.loads(NB.read_text(encoding="utf-8"))["cells"]):
        if c["cell_type"] == "code":
            exec(compile("".join(c["source"]), f"{NB}:cell-{i}", "exec"), e)
    return e

def saida(texto, fontes):
    return json.dumps({"comentario":texto,"fontes":fontes})

class TestJustificativa(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.e = carregar()
        cls.lacuna = carregar("sem_evidencia")

    def test_cifra_e_contexto_real(self):
        e = self.e
        c = e["contexto_gerencial"]()
        self.assertEqual(c["centavos_brl"]["DESVIO_ORCADO"],5940000)
        self.assertEqual(c["centavos_brl"]["RECORRENTE"],1440000)
        self.assertEqual(c["centavos_brl"]["MES_ANTERIOR"],int(e["mensal"].loc[6,"realizado"]))

    def test_prosa_do_modelo_e_preservada(self):
        e = self.e
        chamadas = []
        def consultar(p):
            chamadas.append(p)
            return saida("Acima do plano em {{DESVIO_ORCADO}}. Não carregaria {{PONTUAL}} na previsão.",
                         ["PRJ-073"])
        estado, texto, fontes = e["justificar"]("O que levo para agosto?", consultar)
        self.assertTrue(estado.startswith("Justificativa gerada por IA"))
        self.assertEqual(texto,"Acima do plano em R$ 59.400,00. Não carregaria R$ 45.000,00 na previsão.")
        self.assertEqual(fontes,["PRJ-073"])
        self.assertIn("O que levo para agosto?",chamadas[0])

    def test_falta_nota_nao_apaga_desvio(self):
        c = self.lacuna["contexto_gerencial"]()
        self.assertEqual(c["centavos_brl"]["DESVIO_ORCADO"],5940000)
        self.assertEqual(c["centavos_brl"]["SEM_EVIDENCIA"],600000)
        self.assertEqual(c["centavos_brl"]["RECORRENTE"],840000)
        self.assertNotIn("CHG-071",c["fontes"])

    def test_retem_comentario_que_omite_lacuna(self):
        e = self.lacuna
        self.assertEqual(e["justificar"]("Por quê?",lambda p:saida(
            "O desvio foi de {{DESVIO_ORCADO}} e devemos revisar o forecast.", []))[0], "Resposta retida")
        self.assertIn("R$ 6.000,00",e["justificar"]("Por quê?",lambda p:saida(
            "Há {{SEM_EVIDENCIA}} em aberto; eu pediria o comprovante antes de concluir.", []))[1])

    def test_retem_dinheiro_inventado_e_id_inexistente(self):
        e = self.e
        for s in [saida("O orçamento vai aumentar R$ 99 mil no próximo ciclo.", []),
                  saida("O realizado de {{REALIZADO}} está acima do esperado.",["FAKE-99"]),
                  saida("Já está confirmado um valor recorrente de {{RECORRENTE}} no próximo ciclo.", [])]:
            self.assertEqual(e["justificar"]("Por quê?",lambda p:s)[0],"Resposta retida")

    def test_sem_endpoint_nao_simula_resposta(self):
        self.assertEqual(self.e["justificar"]("Por quê?")[0], "IA não executada")

if __name__ == "__main__":
    unittest.main()
