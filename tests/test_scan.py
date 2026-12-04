import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "skills", "pdpa-audit", "scripts")
sys.path.insert(0, SCRIPT)
import scan  # noqa: E402

RULES = scan.load_rules()


def ids(result):
    return {f["id"] for f in result["findings"]}


class ScannerTests(unittest.TestCase):
    def test_rules_compile(self):
        import re
        for r in RULES["line_rules"]:
            re.compile(r["pattern"], re.I)
        for r in RULES["absence_rules"]:
            re.compile(r["present"], re.I)

    def test_vulnerable_app_flags_seeded_issues(self):
        res = scan.scan(os.path.join(ROOT, "examples", "vulnerable-app"), RULES)
        expected = {
            "PII-01", "SPC-01", "SEC-01", "SEC-02", "SEC-04", "SEC-05", "SEC-06", "LOG-01",
            "URL-01", "TRK-01", "XBD-01", "XBD-02", "CON-02", "ADM-01", "TRN-01", "CON-01",
            "CON-04", "RTS-01", "RTS-03", "RTS-05", "RET-01", "SEC-07", "SEC-06A", "GOV-05",
            "TRK-02", "MKT-02", "FIN-01"}
        missing = expected - ids(res)
        # FIN-01 is covered via credit_score; others must all be present.
        self.assertFalse(missing, "scanner missed: %s" % sorted(missing))

    def test_secret_values_are_redacted(self):
        res = scan.scan(os.path.join(ROOT, "examples", "vulnerable-app"), RULES)
        for f in res["findings"]:
            if f["id"] == "SEC-04":
                self.assertNotIn("s3cr3tK3yValue99", f["evidence"])
                self.assertNotIn("livekeyvalue12345", f["evidence"])

    def test_clean_app_has_no_actionable_findings(self):
        res = scan.scan(os.path.join(ROOT, "examples", "clean-app"), RULES)
        actionable = [f for f in res["findings"] if f["severity"] != "low"]
        self.assertEqual(actionable, [], actionable)

    def test_ignore_flag(self):
        res = scan.scan(os.path.join(ROOT, "examples", "vulnerable-app"), RULES, ["app.py"])
        self.assertNotIn("SEC-05", ids(res))  # SEC-05 only occurs in app.py

    def test_cli_json_and_exit_code(self):
        cmd = [sys.executable, os.path.join(SCRIPT, "scan.py"),
               os.path.join(ROOT, "examples", "vulnerable-app"), "--fail-on", "high"]
        p = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(p.returncode, 1)
        data = json.loads(p.stdout)
        self.assertGreater(data["summary"]["total"], 10)

    def test_false_positive_guards(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "tests"))
            with open(os.path.join(d, "tests", "a.test.js"), "w") as fh:
                fh.write("const password = 'Sup3rS3cretPw!';\n")
            with open(os.path.join(d, "b.js"), "w") as fh:
                fh.write("console.log('token saved to file');\n// keystroke handler\nconst email = 1;\n")
            res = scan.scan(d, RULES)
            self.assertNotIn("SEC-04", ids(res))
            self.assertNotIn("LOG-01", ids(res))
            self.assertNotIn("PRF-01", ids(res))

    def test_markdown_output(self):
        res = scan.scan(os.path.join(ROOT, "examples", "vulnerable-app"), RULES)
        md = scan.to_markdown(res)
        self.assertIn("# PDPA scan results", md)


if __name__ == "__main__":
    unittest.main()
