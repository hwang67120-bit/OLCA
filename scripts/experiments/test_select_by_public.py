import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("select_by_public", Path(__file__).with_name("select-by-public.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def run(task, seed, outcome, public=0, hidden=0, status=None, flow=False, evidence=False):
    return {"model": "m", "evidence": evidence, "selfCheck": flow, "taskId": task, "seed": seed, "firstOutcome": outcome,
            "firstPublicFailed": public, "firstHoldoutFailed": hidden,
            "status": status or ("PASS_FIRST_TRY" if outcome == "PASSED" else "FAIL_AFTER_RETRY")}


def folder(root, name, runs):
    path = Path(root) / name
    path.mkdir()
    (path / "runs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in runs), encoding="utf-8")
    return str(path)


class SelectByPublicTest(unittest.TestCase):
    def test_selects_first_public_pass_and_scores_with_hidden(self):
        with tempfile.TemporaryDirectory() as root:
            warm = folder(root, "warm", [
                run("java-sum", 1, "TESTS_FAILED", public=2), run("java-sum", 2, "PASSED"),          # 둘째를 골라 통과
                run("java-max", 1, "TESTS_FAILED", hidden=3), run("java-max", 2, "PASSED"),          # 공개만 통과한 첫째를 골라 실패
                run("java-min", 1, "COMPILE_ERROR"), run("java-min", 2, "FORMAT_ERROR"),             # 사례 수 0이어도 고르지 않는다
                run("java-avg", 1, "PASSED"), run("java-avg", 2, "PASSED"),
                run("java-sum", 3, "PASSED", flow="basic"), run("java-min", 3, "PASSED", evidence=True)])
            out = Path(root) / "out"
            self.assertEqual(0, mod.main(["--runs", "t0.8=" + warm, "--out", str(out)]))
            s = json.loads((out / "select-by-public.json").read_text(encoding="utf-8"))["columns"][0]["models"]["m"]
            self.assertEqual(8, s["runs"])
            self.assertEqual(2.0, s["singleFirstPassMean"])
            self.assertEqual(dict(candidates=1, selected=2, selectedPass=1, selectedHiddenFail=1, anyCorrect=1), s["curve"][0])
            self.assertEqual(dict(candidates=2, selected=3, selectedPass=2, selectedHiddenFail=1, anyCorrect=3), s["curve"][1])
            self.assertEqual(["java-min"], s["neverCorrect"])
            self.assertEqual(["java-min"], s["neverPublicOk"])
            self.assertEqual({"java-max": "1/2", "java-sum": "1/2"}, s["sometimesCorrect"])
            self.assertEqual(["java-max"], s["correctExistsButNotSelected"])
            self.assertIn("골라서 통과", (out / "select-by-public.md").read_text(encoding="utf-8"))

    def test_pools_folders_in_given_order(self):
        with tempfile.TemporaryDirectory() as root:
            cold = folder(root, "cold", [run("java-sum", 101, "TESTS_FAILED", public=1), run("java-max", 101, "PASSED")])
            warm = folder(root, "warm", [run("java-sum", 1, "PASSED"), run("java-max", 1, "COMPILE_ERROR")])
            out = Path(root) / "out"
            self.assertEqual(0, mod.main(["--runs", "t0=" + cold, "t0.8=" + warm, "--out", str(out)]))
            columns = json.loads((out / "select-by-public.json").read_text(encoding="utf-8"))["columns"]
            self.assertEqual(["t0", "t0.8", "t0+t0.8"], [c["name"] for c in columns])
            self.assertEqual(2, columns[2]["models"]["m"]["curve"][-1]["selectedPass"])
            self.assertEqual([], columns[2]["models"]["m"]["neverCorrect"])

    def test_refuses_output_inside_source(self):
        with tempfile.TemporaryDirectory() as root:
            source = folder(root, "src", [run("java-sum", 1, "PASSED")])
            self.assertEqual(2, mod.main(["--runs", "a=" + source, "--out", str(Path(source) / "x")]))


if __name__ == "__main__":
    unittest.main()
