import json
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
NB = ROOT / "Comentario-Executivo.ipynb"

def invoke(caso="original", idioma="PT-BR", endpoint="", spark=None, **extra):
    values = dict(fonte_csv=str(ROOT/"data/base_orcamento.csv"), pacote="Software", mes="7",
                  caso=caso, idioma=idioma, modelo_ia=endpoint,
                  modo="Comentario CFO / CFO commentary", pergunta="")
    values.update(extra)
    html = []
    class Widgets:
        def text(self, *args): pass
        def dropdown(self, *args): pass
        def get(self, key): return values[key]
    scope = dict(dbutils=SimpleNamespace(widgets=Widgets()), display=lambda x: None,
                 displayHTML=html.append, print=lambda *a: None, spark=spark, _test_widgets=values)
    for i, cell in enumerate(json.loads(NB.read_text(encoding="utf-8"))["cells"]):
        if cell["cell_type"] == "code":
            exec(compile("".join(cell["source"]), f"{NB}:cell-{i}", "exec"), scope)
    return scope, html

SOURCES = ["PRJ-073","CTR-072","CHG-071"]

def response(missing=False, en=False):
    if en:
        p = ("July software spending was {{REALIZADO}}, {{DESVIO_ORCADO}} over budget. The one-time ERP rollout "
             "accounted for {{PONTUAL}}. Keep it out of the recurring forecast baseline. Review the license and "
             "pricing assumptions behind {{RECORRENTE}} in CRM and Microsoft 365 before updating the forecast.")
        return dict(titulo="Software spending: keep ERP out of the run rate", comentario=p, fontes=SOURCES[:])
    if missing:
        p = ("Em julho, Software somou {{REALIZADO}}, {{DESVIO_ORCADO}} acima do orçamento. A implantação pontual "
             "do ERP explica {{PONTUAL}} e deve ficar fora da base recorrente. Confirme a continuidade de "
             "{{RECORRENTE}} do CRM. Dos {{COM_EVIDENCIA}} com evidência, investigue separadamente "
             "os {{SEM_EVIDENCIA}} sem causa documentada antes de rever a previsão.")
        return dict(titulo="Software: separar o ERP e investigar a lacuna", comentario=p, fontes=SOURCES[:2])
    p = ("Software somou {{REALIZADO}} em julho, {{DESVIO_ORCADO}} acima do orçamento. A implantação pontual "
         "do ERP explicou {{PONTUAL}}, ou {{PCT_PONTUAL}} do desvio. A recomendação é excluir esse gasto da "
         "base recorrente e confirmar a continuidade de {{RECORRENTE}} de CRM e Microsoft 365 antes de revisar a projeção.")
    return dict(titulo="Software: ERP pontual explica a maior parte do desvio", comentario=p, fontes=SOURCES[:])

class ExecutiveNotebookTest(unittest.TestCase):
    def test_slide_accepted_comes_from_model_and_is_copyable(self):
        calls = []
        def sql(query, args):
            calls.append((query,args))
            return SimpleNamespace(first=lambda: {"resposta":json.dumps(response())})
        env, html = invoke(endpoint="system.ai.gpt-oss-120b", spark=SimpleNamespace(sql=sql))
        self.assertEqual(env["estado_slide"],"accepted")
        self.assertEqual(len(calls),1)
        self.assertIn("ai_query('system.ai.gpt-oss-120b', :pedido)",calls[0][0])
        self.assertIn("CFO slide in Brazilian Portuguese",calls[0][1]["pedido"])
        self.assertIn("formal, plain business language",calls[0][1]["pedido"])
        self.assertIn("R$ 105,4 mil",env["slide"]["comentario"])
        self.assertIn("76%",env["slide"]["comentario"])
        block, refs = html[-1].split("</pre>")
        self.assertNotIn("PRJ-073",block)
        self.assertIn("PRJ-073",refs)

    def test_en_number_localization(self):
        env,_=invoke(idioma="EN")
        state,_,slide=env["executivo"]("EN",lambda p:json.dumps(response(en=True)))
        self.assertEqual(state,"accepted")
        self.assertIn("BRL 105.4k",slide["comentario"])
        self.assertIn("BRL 59.4k",slide["comentario"])

    def test_missing_note_forces_explicit_gap(self):
        env,_=invoke(caso="sem_evidencia")
        data=response(missing=True)
        state,_,slide=env["executivo"]("PT-BR",lambda p:json.dumps(data))
        self.assertEqual(state,"accepted")
        self.assertIn("R$ 6 mil",slide["comentario"])
        self.assertNotIn("CHG-071",slide["fontes"])
        data["comentario"]=data["comentario"].replace("{{SEM_EVIDENCIA}}","o lançamento")
        self.assertEqual(env["executivo"]("PT-BR",lambda p:json.dumps(data))[0],"rejected")

    def test_bad_amount_unknown_reference_and_arbitrary_percent_rejected(self):
        env,_=invoke()
        for key,value in [
            ("comentario",response()["comentario"].replace("{{RECORRENTE}}","R$ 36 mil")),
            ("comentario",response()["comentario"].replace("{{PCT_PONTUAL}}","77%")),
            ("fontes",["PRJ-073","FAKE-99","CHG-071"]),
            ("titulo","<span>Exec</span>"),
        ]:
            r=response()
            r[key]=value
            self.assertEqual(env["executivo"]("PT-BR",lambda p:json.dumps(r))[0],"rejected")

    def test_endpoint_missing_or_unavailable_never_fakes_slide(self):
        env,_=invoke()
        self.assertEqual(env["estado_slide"],"not_run")
        self.assertIsNone(env["slide"])
        def erro(p): raise RuntimeError("mock service error")
        self.assertEqual(env["executivo"]("PT-BR",erro)[0],"endpoint_error")

    def test_zero_variance_no_evidence_no_fabrication(self):
        env,_=invoke(mes="1")
        reply=dict(titulo="Software em linha com o orçamento",
                   comentario="Em janeiro, a despesa de software somou {{REALIZADO}}, em linha com o orçamento. "
                   "O recorte não mostra variação a explicar. Não há evidência neste fechamento para alterar a "
                   "projeção com base em desvios de software.", fontes=[])
        self.assertEqual(env["executivo"]("PT-BR",lambda p:json.dumps(reply))[0],"accepted")
        self.assertEqual(env["contexto_gerencial"]()["centavos_brl"]["DESVIO_ORCADO"],0)



class InvestigationNotebookTest(unittest.TestCase):
    def run_question(self, question, output, idioma="PT-BR", caso="original"):
        calls = []
        def sql(query, args):
            calls.append(args["pedido"])
            return SimpleNamespace(first=lambda: {"resposta": json.dumps(output)})
        env, html = invoke(caso=caso, idioma=idioma, endpoint="system.ai.gpt-oss-120b",
                           spark=SimpleNamespace(sql=sql), modo="Investigacao / Investigation",
                           pergunta=question)
        return env, html, calls

    def test_july_vs_run_rate_questions_have_different_contextual_answers(self):
        july = dict(status="supported", resposta="O ERP pontual explica {{PRJ-073}} do desvio de julho.",
                    limite="O ERP não deve ser extrapolado para agosto.", fontes=["PRJ-073"])
        trend = dict(status="supported", resposta="Agosto ficou {{M08_DESVIO}} acima do orçamento e setembro, {{M09_DESVIO}}.",
                     limite="Os totais dos meses seguintes não confirmam qual contrato causou o aumento.", fontes=[])
        a, _, ca = self.run_question("O que explica julho?", july)
        b, html, cb = self.run_question("O gasto mudou de patamar em agosto e setembro?", trend)
        self.assertEqual(a["estado_investigacao"], "accepted")
        self.assertEqual(b["estado_investigacao"], "accepted")
        self.assertNotEqual(a["resposta_investigacao"], b["resposta_investigacao"])
        self.assertIn("answer the exact question", cb[0])
        self.assertIn("for a trend question", cb[0])
        self.assertIn("or start from the default monthly summary", cb[0])
        info = json.loads(cb[0].split("\n", 1)[1])
        self.assertNotEqual(json.loads(ca[0].split("\n", 1)[1])["pergunta"], info["pergunta"])
        self.assertIsNone(info["fatos"]["monthly_totals"][9]["realizado"])
        self.assertEqual(info["fatos"]["display_amounts_brl"]["M08_DESVIO"]["display"], "R$ 15,9 mil")
        self.assertEqual(info["fatos"]["monthly_totals"][7]["evidence_scope"],
                         "aggregate_only_no_cause_evidence_provided")
        self.assertEqual(info["fatos"]["bridge_notes"]["PRJ-073"]["month"], 7)
        self.assertNotIn("centavos_brl", info["fatos"])
        self.assertIn("do not establish its cause", cb[0])
        self.assertEqual(html[-1].count("R$ 15,9 mil"), 2)

    def test_insufficient_data_and_english(self):
        out = dict(status="insufficient", resposta="October actuals are not in the dataset.",
                   limite="Load October actuals before comparing them to budget.", fontes=[])
        env, html, calls = self.run_question("What caused the October variance?", out, idioma="EN")
        self.assertEqual(env["resposta_investigacao"]["status"], "insufficient")
        self.assertIn("Insufficient data", html[-1])
        self.assertIn("directly in English", calls[0])

    def test_rejects_unknown_actual_and_unavailable_citation(self):
        out = dict(status="supported", resposta="Outubro ficou {{M10_REALIZADO}}.",
                   limite="Confira o realizado.", fontes=[])
        self.assertEqual(self.run_question("Outubro?", out)[0]["estado_investigacao"], "rejected")
        out.update(resposta="A nota explica o desvio.", fontes=["CHG-071"])
        self.assertEqual(self.run_question("Licenças?", out, caso="sem_evidencia")[0]["estado_investigacao"], "rejected")

    def test_blank_question_does_not_call_model(self):
        env, _, calls = self.run_question(" ", {})
        self.assertEqual(env["estado_investigacao"],"invalid_question")
        self.assertEqual(calls,[])


    def test_rejects_extra_currency_unit_even_with_correct_amount_marker(self):
        for idioma, unit in [("PT-BR", "centavos"), ("PT-BR", "mil reais"), ("EN", "cents")]:
            out = dict(status="supported", resposta="Above budget: {{M08_DESVIO}} " + unit + ".",
                       limite="Review the ledger before updating the forecast.", fontes=[])
            env, _, _ = self.run_question("August?", out, idioma=idioma)
            self.assertEqual(env["estado_investigacao"], "rejected", unit)

class CFORegressionTest(unittest.TestCase):
    def test_slide_rejects_duplicated_units_in_both_languages(self):
        for idioma, unit in [("EN", "centavos"), ("EN", " cents"), ("PT-BR", " mil reais")]:
            env, _ = invoke(idioma=idioma)
            out = response(en=idioma=="EN")
            out["comentario"] = out["comentario"].replace("{{PONTUAL}}", "{{PONTUAL}} " + unit.strip())
            self.assertEqual(env["executivo"](idioma, lambda _: json.dumps(out))[0],"rejected")

    def test_rerunning_only_the_final_cell_does_not_use_previous_scenario(self):
        calls = []
        def unexpected(*args, **kwargs):
            calls.append((args,kwargs))
            raise AssertionError("Stale inputs reached AI")
        env, html = invoke(idioma="EN", spark=SimpleNamespace(sql=unexpected))
        env["_test_widgets"].update(caso="sem_evidencia", modelo_ia="system.ai.gpt-oss-120b")
        env.pop("slide", None)
        final = json.loads(NB.read_text(encoding="utf-8"))["cells"][-1]
        exec(compile("".join(final["source"]), "final", "exec"), env)
        self.assertEqual(calls, [])
        self.assertIn("Select Run all", html[-1])
        self.assertNotIn("slide", env)

    def test_missing_evidence_scenario_runs_with_53_4k_documented_and_6k_unexplained(self):
        calls = []
        def sql(query, args):
            calls.append(json.loads(args["pedido"].split("\n",1)[1]))
            out = dict(titulo="July software overspend: verify the remaining gap",
                       comentario="July software spending totaled {{REALIZADO}}, {{DESVIO_ORCADO}} above budget. Documentation supports {{COM_EVIDENCIA}}, including the one-time ERP rollout of {{PONTUAL}} and documented CRM changes of {{RECORRENTE}}. The remaining {{SEM_EVIDENCIA}} is unexplained. Confirm the missing evidence before updating the recurring forecast.",
                       fontes=SOURCES[:2])
            return SimpleNamespace(first=lambda: {"resposta":json.dumps(out)})
        env, html = invoke(idioma="EN", caso="sem_evidencia", endpoint="system.ai.gpt-oss-120b",
                           spark=SimpleNamespace(sql=sql))
        self.assertEqual(env["estado_slide"], "accepted")
        self.assertEqual(calls[0]["caso"], "sem_evidencia")
        self.assertNotIn("CHG-071", calls[0]["fontes"])
        self.assertNotIn("percentual_pontual_no_desvio", calls[0])
        self.assertIn("BRL 53.4k", html[-1])
        self.assertIn("BRL 6k", html[-1])
        self.assertTrue(any("Scenario used: sem_evidencia" in h for h in html))
