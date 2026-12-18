import json
from pathlib import Path
from types import SimpleNamespace
import unittest
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

class Widgets:
    def __init__(self, **values):
        self.values = dict(fonte_csv=str(ROOT / "data/base_orcamento.csv"), **values)
    def text(self, name, default, *_):
        self.values.setdefault(name, default)
    dropdown = text
    def get(self, name):
        return self.values[name]

def notebook(**values):
    w = Widgets(**values)
    n = json.loads((ROOT / "Orcamento-IA-Databricks.ipynb").read_text(encoding="utf-8"))
    out = {"dbutils": SimpleNamespace(widgets=w),"display": lambda *_: None,"displayHTML": lambda *_: None}
    for i,c in enumerate(n["cells"]):
        if c["cell_type"] == "code":
            exec(compile("".join(c["source"]), f"notebook-cell-{i}", "exec"), out)
    return out,w

class Endpoint:
    def __init__(self, response):
        self.response = response
        self.calls = []
    def sql(self, query, args):
        self.calls.append((query,args))
        if isinstance(self.response, Exception):
            raise self.response
        return SimpleNamespace(first=lambda: {"resposta": json.dumps(self.response)})

class PartOne(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original,cls.w = notebook()
        cls.missing,_ = notebook(caso="sem_evidencia")

    def test_original_numeric_baseline(self):
        d=self.original
        self.assertEqual(int(d["total_mes"].desvio),5_940_000)
        self.assertEqual(int(d["acum"].desvio),9_120_000)
        self.assertEqual(set(d["evidencias"]),{"PRJ-073","CTR-072","CHG-071"})
        self.assertEqual(d["valor_em_aberto"],0)
        self.assertTrue(d["mensal"].loc[10:12,"realizado"].isna().all())

    def test_missing_evidence_does_not_change_amount_or_make_up_cause(self):
        d=self.missing
        self.assertEqual(int(d["total_mes"].desvio),5_940_000)
        self.assertEqual(d["valor_explicado"],5_340_000)
        self.assertEqual(d["valor_em_aberto"],600_000)
        text=d["explicacao_base"]()
        self.assertIn("R$ 6.000,00. Sem evidência identificada",text)
        self.assertNotIn("CHG-071",text)
        self.assertEqual(d["plano_base"]()["proxima_acao"],"buscar_evidencia")

    def test_valid_model_plan_changes_only_order_and_permitted_action(self):
        d,w=notebook()
        model=Endpoint({"ordem_evidencias":["CHG-071","PRJ-073","CTR-072"],"proxima_acao":"revisar_forecast"})
        d["spark"]=model
        w.values["modelo_ia"]="sandbox-model"
        text=d["responder"]("Priorize o que é recorrente.")
        self.assertIn("Rascunho de IA",text)
        self.assertLess(text.index("CHG-071"),text.index("PRJ-073"))
        self.assertIn("R$ 59.400,00",text)
        self.assertEqual(len(model.calls),1)
        query,bound=model.calls[0]
        self.assertIn("ai_query('sandbox-model', :pedido)",query)
        self.assertIn("Priorize o que é recorrente.",bound["pedido"])

    def test_unknown_duplicate_missing_ids_and_extra_field_rejected(self):
        d=self.original
        for p in [
          {"ordem_evidencias":["PRJ-073","CTR-072","FAKE-999"],"proxima_acao":"revisar_forecast"},
          {"ordem_evidencias":["PRJ-073","PRJ-073","CTR-072"],"proxima_acao":"revisar_forecast"},
          {"ordem_evidencias":["PRJ-073","CTR-072"],"proxima_acao":"revisar_forecast"},
          {"ordem_evidencias":["PRJ-073","CTR-072","CHG-071"],"proxima_acao":"revisar_forecast","valor":999},
          {"ordem_evidencias":["PRJ-073","CTR-072","CHG-071"],"proxima_acao":"autorizar_compra"}
        ]:
            with self.subTest(p=p), self.assertRaises(ValueError):d["validar_plano"](json.dumps(p))

    def test_unsupported_amount_can_never_trigger_forecast_recommendation(self):
        d=self.missing
        with self.assertRaises(ValueError):
            d["validar_plano"](json.dumps({"ordem_evidencias":["PRJ-073","CTR-072"],"proxima_acao":"revisar_forecast"}))

    def test_unavailable_endpoint_preserves_baseline(self):
        d,w=notebook()
        d["spark"]=Endpoint(RuntimeError("offline"))
        w.values["modelo_ia"]="sandbox-model"
        text=d["responder"]("Explique.")
        self.assertIn("IA indisponível",text)
        self.assertIn("R$ 59.400,00",text)

    def test_invalid_output_is_not_rendered_verbatim(self):
        d,w=notebook()
        d["spark"]=Endpoint({"ordem_evidencias":["UNKNOWN-999"],"proxima_acao":"revisar_forecast","valor":999})
        w.values["modelo_ia"]="sandbox-model"
        text=d["responder"]("Explique.")
        self.assertIn("Saída da IA rejeitada",text)
        self.assertNotIn("UNKNOWN-999",text)
        self.assertIn("R$ 59.400,00",text)

    def test_no_endpoint_never_calls_the_model(self):
        d,_=notebook()
        model=Endpoint(RuntimeError("should never be queried"))
        d["spark"]=model
        self.assertIn("Resumo calculado",d["responder"]("Explique."))
        self.assertEqual(model.calls,[])

    def test_net_zero_does_not_erase_pendencies(self):
        d=self.original
        frame=pd.DataFrame([{"item":"A","desvio":100,"evidencia":""},
                            {"item":"B","desvio":-100,"evidencia":""}])
        _,pending,explained,unexplained=d["pacote_evidencias"](frame,0)
        self.assertEqual((len(pending),explained,unexplained),(2,0,0))

    def test_normalization_catches_duplicate_scenario_keys(self):
        d=self.original
        base=pd.read_csv(ROOT/"data/base_orcamento.csv",dtype=str,keep_default_na=False)
        duplicate=base.iloc[[0]].copy()
        duplicate.loc[:,"mes"]="01"
        duplicate.loc[:,"cenario"]="ORÇADO "
        with self.assertRaisesRegex(ValueError,"duplicadas"):
            d["preparar"](pd.concat([base,duplicate],ignore_index=True))

if __name__=="__main__":
    unittest.main()
