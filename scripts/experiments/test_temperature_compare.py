import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("temperature_compare", Path(__file__).with_name("temperature-compare.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def run(task, status, seed=101, temperature=0, flow=False, evidence=False, model="m"):
    return {"model": model, "evidence": evidence, "selfCheck": flow, "taskId": task, "seed": seed,
            "temperature": temperature, "status": status,
            "firstOutcome": "PASSED" if status == "PASS_FIRST_TRY" else "TESTS_FAILED"}


def folder(root, name, runs, temperature):
    path = Path(root) / name
    path.mkdir()
    (path / "runs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in runs), encoding="utf-8")
    (path / "conditions.json").write_text(json.dumps({"temperature": temperature, "seeds": sorted({r["seed"] for r in runs})}),
                                          encoding="utf-8")
    return str(path)


class TemperatureCompareTest(unittest.TestCase):
    def test_counts_per_seed_and_separates_always_sometimes_never(self):
        with tempfile.TemporaryDirectory() as root:
            cold = folder(root, "cold", [
                run("java-sum", "PASS_FIRST_TRY"), run("java-max", "FAIL_AFTER_RETRY"), run("java-min", "PASS_AFTER_FIX"),
                run("java-sum", "FAIL_AFTER_RETRY", flow="basic"),            # 다른 흐름은 세지 않는다
                run("java-sum", "FAIL_AFTER_RETRY", evidence=True)], 0)       # 근거 있는 실행도 세지 않는다
            warm = folder(root, "warm", [
                run("java-sum", "PASS_FIRST_TRY", 1, 0.8), run("java-sum", "FAIL_AFTER_RETRY", 2, 0.8),
                run("java-max", "PASS_AFTER_FIX", 1, 0.8), run("java-max", "FAIL_AFTER_RETRY", 2, 0.8),
                run("java-min", "PASS_FIRST_TRY", 1, 0.8), run("java-min", "PASS_FIRST_TRY", 2, 0.8)], 0.8)
            out = Path(root) / "out"
            self.assertEqual(0, mod.main(["--runs", "t0=" + cold, "t0.8=" + warm, "--out", str(out)]))
            report = json.loads((out / "temperature-compare.json").read_text(encoding="utf-8"))
            written = (out / "temperature-compare.md").read_text(encoding="utf-8")
            self.assertEqual(2, mod.main(["--runs", "t0=" + cold, "--out", cold + "/x"]))
        base, hot = (column["models"]["m"] for column in report["columns"])
        self.assertEqual((3, [2], [1], 2, 1, {}), (base["runs"], base["finalPassPerSeed"], base["firstPassPerSeed"],
                                                   base["alwaysPass"], base["neverPass"], base["mixed"]))
        self.assertEqual(([3, 1], [2, 1], 2.0, 1, 0), (hot["finalPassPerSeed"], hot["firstPassPerSeed"], hot["finalPassMean"],
                                                       hot["alwaysPass"], hot["neverPass"]))
        self.assertEqual({"java-max": "1/2", "java-sum": "1/2"}, hot["mixed"])
        self.assertEqual([0.8], hot["temperatures"])
        moved = report["comparedWithFirstColumn"]["m"]["t0.8"]
        self.assertEqual((["java-max"], ["java-sum"]), (moved["baseNeverNowSometimes"], moved["baseAlwaysNowNotAlways"]))
        self.assertIn("| m | t0.8 | 2 | 3 | 1.5 (1~2) | 2.0 (1~3) | 1 | 2 | 0 | 3 |", written)


if __name__ == "__main__":
    unittest.main()
