"""Export the audited July cases from the same code used in the Databricks notebook.

Local only. Synthetic fixture, endpoint deliberately blank, no network calls.
"""
import argparse
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "data/base_orcamento.csv"
NOTEBOOK = ROOT / "Orcamento-IA-Databricks.ipynb"
DEFAULT = ROOT / "results/part-one.json"

class LocalWidgets:
    def __init__(self, scenario):
        self.values = dict(fonte_csv=str(CSV), modelo_ia="", pacote="Software", mes="7", caso=scenario)
    def text(self, name, default, *_):
        self.values.setdefault(name, default)
    dropdown = text
    def get(self, name):
        return self.values[name]

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def run_case(scenario, notebook):
    g = dict(dbutils=SimpleNamespace(widgets=LocalWidgets(scenario)), display=lambda *_: None,
             displayHTML=lambda *_: None, print=lambda *_: None)
    for i, c in enumerate(notebook["cells"]):
        if c["cell_type"] == "code":
            exec(compile("".join(c["source"]), f"notebook-cell-{i}", "exec"), g)
    t = g["total_mes"]
    known = int(g["valor_explicado"])
    unknown = int(g["valor_em_aberto"])
    if known + unknown != int(t.desvio):
        raise ValueError("Evidence totals do not reconcile.")
    return {
        "budget_cents": int(t.orcado), "actual_cents": int(t.realizado), "variance_cents": int(t.desvio),
        "explained_cents": known, "unexplained_cents": unknown,
        "evidence": [{"id":i,"item":r["item"],"variance_cents":r["desvio_cent"],
                      "classification":r["classificacao"]} for i,r in g["evidencias"].items()],
        "unexplained_items": [{"item":r["item"],"variance_cents":r["desvio_cent"]} for r in g["em_aberto"]],
    }

def snapshot():
    n = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
    cases = {scenario:run_case(scenario,n) for scenario in ("original","sem_evidencia")}
    if any(cases["original"][k] != cases["sem_evidencia"][k]
           for k in ("budget_cents","actual_cents","variance_cents")):
        raise ValueError("Removing supporting evidence must not change the financial result.")
    return {"schema_version":1,"currency":"BRL","month":"2026-07","package":"Software",
            "source":"synthetic fixture","execution":"local notebook; no model endpoint",
            "csv_sha256":sha(CSV),"notebook_sha256":sha(NOTEBOOK),"cases":cases}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,default=DEFAULT)
    p.add_argument("--check",action="store_true",help="Compare with the checked-in snapshot without writing.")
    args = p.parse_args()
    value = json.dumps(snapshot(),ensure_ascii=False,sort_keys=True,indent=2)+"\n"
    if args.check:
        if args.output.read_text(encoding="utf-8") != value:
            p.error("Snapshot out of date; regenerate from the notebook.")
        print("Snapshot matches both local scenarios; no model was called.")
    else:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(value,encoding="utf-8")
        print(args.output)
if __name__=="__main__":
    main()
