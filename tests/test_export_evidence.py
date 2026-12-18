import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "tools/export_evidence.py"

class ExportTests(unittest.TestCase):
    def test_snapshots_reconcile_and_missing_note_does_not_shift_finance(self):
        with tempfile.TemporaryDirectory() as d:
            target=Path(d)/"results.json"
            p=subprocess.run([sys.executable,str(CLI),"--output",str(target)],check=True,capture_output=True,text=True)
            raw=json.loads(target.read_text(encoding="utf-8"))
            self.assertIn("no model endpoint",raw["execution"])
            base,missing=[raw["cases"][key] for key in ("original","sem_evidencia")]
            for c in [base,missing]:
                self.assertEqual(c["variance_cents"],5940000)
                self.assertEqual(c["budget_cents"]+c["variance_cents"],c["actual_cents"])
                self.assertEqual(c["explained_cents"]+c["unexplained_cents"],c["variance_cents"])
            self.assertEqual((base["unexplained_cents"],missing["unexplained_cents"]),(0,600000))
            self.assertEqual(missing["unexplained_items"],[{"item":"Microsoft 365","variance_cents":600000}])
            self.assertEqual({r["id"] for r in missing["evidence"]},{"PRJ-073","CTR-072"})
            self.assertEqual(len(raw["csv_sha256"]),64)
            self.assertEqual(len(raw["notebook_sha256"]),64)

    def test_checked_in_snapshot_matches_and_drift_fails_closed(self):
        subprocess.run([sys.executable,str(CLI),"--check"],check=True,capture_output=True)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"stale.json";p.write_text("{}",encoding="utf-8")
            r=subprocess.run([sys.executable,str(CLI),"--check","--output",str(p)],capture_output=True,text=True)
            self.assertNotEqual(r.returncode,0)
            self.assertIn("Snapshot out of date",r.stderr)
            self.assertEqual(p.read_text(),"{}")

if __name__=="__main__":
    unittest.main()
