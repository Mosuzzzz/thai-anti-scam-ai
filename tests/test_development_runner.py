"""Runner, integrity and report checks for Development Evaluation V0.1."""

from copy import deepcopy
from importlib import import_module
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tests.runtime_fixtures import load_response_templates
from thai_ai import engine, response


_ROOT = Path(__file__).resolve().parents[1]
_FIRST = "DEV-V01-001"
_LAST = "DEV-V01-032"


class _CheckoutFixtureTests(unittest.TestCase):
    def setUp(self):
        self.runner = import_module("scripts.development_runner")

        # Model a pinned checkout independently of whether Runtime edits have been committed.
        blobs = {path.relative_to(_ROOT).as_posix(): path.read_bytes()
                 for path in (_ROOT / "thai_ai").rglob("*.py")}
        read_git = self.runner._git

        def read_checkout(root, *args):
            if args[:2] == ("cat-file", "blob"):
                _, _, path = args[-1].partition(":")
                if path in blobs:
                    return blobs[path]
            return read_git(root, *args)

        self.enterContext(patch.object(self.runner, "_git", side_effect=read_checkout))


class DevelopmentRunnerTests(_CheckoutFixtureTests):
    def test_two_real_engine_passes_receive_identical_unmodified_inputs(self):
        samples = json.loads((_ROOT / "datasets/development/v0.1.json").read_bytes())["samples"]
        original = engine.select_response, engine._decide_with_registry, response._TemplateRegistry.get
        with patch.object(engine, "process_text", wraps=engine.process_text) as process:
            report = self.runner.run_evaluation(_ROOT)
        self.assertEqual([call.args for call in process.call_args_list],
                         [(sample["input"],) for sample in samples] * 2)
        self.assertTrue(all(not call.kwargs for call in process.call_args_list))
        self.assertEqual((engine.select_response, engine._decide_with_registry,
                          response._TemplateRegistry.get), original)
        self.assertEqual(report["integrity"]["status"], "pass")
        self.assertRegex(report["metadata"]["head"], r"^[a-f0-9]{40}$")
        self.assertEqual(report["metadata"]["worktree_before"], report["metadata"]["worktree_after"])
        self.assertIn("thai_ai.engine", report["metadata"]["source_import_paths"])
        self.assertEqual(report["primary_metrics"]["coverage"], {"evaluated": 32, "total": 32})
        self.assertEqual(report["reproducibility"]["status"], "match")
        self.assertEqual(report["official_gate"]["status"], "pass")
        first = report["samples"][_FIRST]
        self.assertEqual(first["regression_case_id"], "DEV-001")
        self.assertEqual(first["internal_evidence"]["registry_snapshot"]["status"], "pass")
        self.assertEqual(first["internal_evidence"]["winner_reference"]["status"], "pass")
        self.assertEqual(report["samples"][_LAST]["internal_evidence"]["template_path"]["actual"],
                         ["EMPTY_INPUT", "empty"])
        self.assertEqual(first["manual_review"]["status"], "pending_review")
        self.assertIsNone(first["manual_review"]["reviewer"])

    def test_evidence_mismatch_keeps_primary_and_blocks_published_scores(self):
        process = engine.process_text
        calls = 0

        def different_response(text):
            nonlocal calls
            calls += 1
            result = process(text)
            if calls == 33:
                return type(result)(result.intent, "ข้อความจำลองที่เปลี่ยน", result.rule_id)
            return result

        with patch.object(engine, "process_text", side_effect=different_response):
            report = self.runner.run_evaluation(_ROOT)
        row = report["samples"][_FIRST]
        self.assertEqual(row["primary_result"]["response"], "สวัสดีครับ ยินดีที่ได้คุยด้วยครับ")
        self.assertNotEqual(row["primary_result"], row["evidence_result"])
        self.assertEqual(row["internal_evidence"]["template_path"]["status"], "not_verified")
        self.assertEqual(report["reproducibility"]["status"], "mismatch")
        self.assertIn("reproducibility_mismatch", report["official_gate"]["reasons"])
        self.assertEqual(report["primary_metrics"]["accuracy"]["value"], 1)
        self.assertEqual(report["official_metrics"]["accuracy"]["status"], "suppressed")
        self.assertEqual(report["official_baseline_comparison"]["accuracy_delta"]["status"], "suppressed")

    def test_retired_wording_fails_even_when_primary_and_evidence_agree(self):
        approved = load_response_templates()
        archived = json.loads((_ROOT / "datasets/regression/v0.1.json").read_bytes())["response_templates"]
        samples = {
            "DEV-V01-009": "capabilities",
            "DEV-V01-021": "help",
            "DEV-V01-025": "unknown_no_match",
        }
        retired = {
            (archived[name]["intent"], archived[name]["path"]): archived[name]["text"]
            for name in samples.values()
        }
        lookup = response._TemplateRegistry.get

        def return_retired_template(registry, intent, path):
            if (intent, path) in retired:
                return retired[intent, path]
            return lookup(registry, intent, path)

        with patch.object(response._TemplateRegistry, "get", return_retired_template):
            report = self.runner.run_evaluation(_ROOT)

        self.assertEqual(report["reproducibility"]["status"], "match")
        for sample_id, template_id in samples.items():
            with self.subTest(template_id=template_id):
                row = report["samples"][sample_id]
                self.assertEqual(row["public_comparison"]["status"], "match")
                self.assertEqual(row["primary_result"], row["evidence_result"])
                self.assertEqual(row["response_template"], {
                    "status": "fail",
                    "actual": archived[template_id]["text"],
                    "expected": approved[template_id]["text"],
                })
                self.assertEqual(row["contract_status"], "fail")
                self.assertIn("TEMPLATE_MISMATCH", row["error_categories"])
        self.assertEqual(report["contract"], {"pass": 20, "fail": 12, "not_verified": 0})

    def test_unavailable_evidence_run_remains_distinct_from_a_runtime_exception(self):
        with patch.object(self.runner, "_evidence_pass", return_value=({}, {})):
            report = self.runner.run_evaluation(_ROOT)
        self.assertEqual(report["reproducibility"]["status"], "not_verified")
        self.assertIn("reproducibility_not_verified", report["official_gate"]["reasons"])
        self.assertEqual(report["primary_metrics"]["coverage"]["evaluated"], 32)
        self.assertEqual(report["samples"][_FIRST]["evidence_status"], "missing")

    def test_missing_internal_evidence_does_not_block_matching_public_results(self):
        collect = self.runner._evidence_pass

        def without_instrumentation(*args):
            outcomes, _ = collect(*args)
            return outcomes, {}

        with patch.object(self.runner, "_evidence_pass", side_effect=without_instrumentation):
            report = self.runner.run_evaluation(_ROOT)
        self.assertEqual(report["reproducibility"]["status"], "match")
        self.assertEqual(report["official_gate"]["status"], "pass")
        self.assertEqual(report["samples"][_FIRST]["internal_evidence"]["template_path"]["status"], "not_verified")

    def test_misattributed_but_tracked_source_file_blocks_the_engine(self):
        wrong_source = str(_ROOT / "thai_ai/result.py")
        with (patch.object(engine, "__file__", wrong_source),
              patch.object(engine.__spec__, "origin", wrong_source),
              patch.object(engine, "process_text") as process):
            report = self.runner.run_evaluation(_ROOT)
        process.assert_not_called()
        self.assertEqual(report["integrity"]["status"], "fail")
        self.assertIn("thai_ai.engine", " ".join(report["integrity"]["issues"]))
        self.assertEqual(report["official_gate"]["status"], "blocked")

    def test_exception_snapshot_propagation_does_not_break_later_samples(self):
        process = engine.process_text

        def faulty(text):
            if text == "สวัสดีครับ":
                try:
                    raise RuntimeError("fixture cause")
                except RuntimeError as cause:
                    raise ValueError("disallowed_control at code-point offset 1 (U+0000)") from cause
            return process(text)

        original = engine.select_response
        with patch.object(engine, "process_text", side_effect=faulty):
            report = self.runner.run_evaluation(_ROOT)
        row = report["samples"][_FIRST]
        self.assertEqual(row["primary_status"], "runtime_exception")
        self.assertEqual(row["primary_result"]["raw_code_point_offset"], 1)
        self.assertEqual(row["primary_result"]["cause_chain"][0]["exception_type"], "builtins.RuntimeError")
        self.assertEqual(row["public_comparison"]["status"], "match")
        self.assertEqual(report["samples"][_LAST]["intent_status"], "correct")
        self.assertIs(engine.select_response, original)

    def test_mapping_mismatch_detected_before_engine_invocation(self):
        reader = self.runner._read_inputs

        def altered(root):
            data = reader(root)
            data["regression"]["cases"][0]["fixture"]["value"] = "ข้อความที่ไม่ตรง"
            return data

        with (patch.object(self.runner, "_read_inputs", side_effect=altered),
              patch.object(engine, "process_text") as process):
            report = self.runner.run_evaluation(_ROOT)
        process.assert_not_called()
        self.assertEqual(report["integrity"]["status"], "fail")
        self.assertIn("DEV-V01-001", " ".join(report["integrity"]["issues"]))
        self.assertIn("EVALUATION_INTEGRITY", report["official_gate"]["reasons"])

    def test_pinned_hash_and_runtime_blob_mismatches_block_the_engine(self):
        digest = self.runner._sha256
        git = self.runner._git

        def wrong_blob(root, *args):
            if args[0] == "cat-file" and args[-1].endswith(":thai_ai/engine.py"):
                return b"unexpected runtime source"
            return git(root, *args)

        for replacement, target in (
            (lambda data: "0" * 64 if b'"DEV-V01-001"' in data else digest(data), "_sha256"),
            (wrong_blob, "_git"),
        ):
            with (self.subTest(target=target), patch.object(self.runner, target, side_effect=replacement),
                  patch.object(engine, "process_text") as process):
                report = self.runner.run_evaluation(_ROOT)
                process.assert_not_called()
                self.assertEqual(report["integrity"]["status"], "fail")
                self.assertEqual(report["official_gate"]["status"], "blocked")

    def test_source_changed_after_collection_keeps_primary_metrics(self):
        snapshot = self.runner._snapshot
        first = snapshot(_ROOT)
        second = deepcopy(first)
        second["manifest"]["thai_ai/engine.py"] = "0" * 64
        with patch.object(self.runner, "_snapshot", side_effect=(first, second)):
            report = self.runner.run_evaluation(_ROOT)
        self.assertEqual(report["primary_metrics"]["correct"], 32)
        self.assertEqual(report["reproducibility"]["status"], "match")
        self.assertIn("EVALUATION_INTEGRITY", report["official_gate"]["reasons"])
        self.assertEqual(report["official_baseline_comparison"]["macro_f1_delta"]["status"], "suppressed")


class DevelopmentReportTests(_CheckoutFixtureTests):
    def test_renderers_share_primary_gate_contract_review_and_baseline_values(self):
        runner = import_module("scripts.development_runner")
        renderer = import_module("scripts.development_report")
        with patch.object(runner, "_evidence_pass", return_value=({}, {})):
            report = runner.run_evaluation(_ROOT)
        self.assertEqual(renderer.render_json(report), renderer.render_json(report))
        self.assertEqual(renderer.render_markdown(report), renderer.render_markdown(report))
        decoded = json.loads(renderer.render_json(report))
        formatted = renderer.render_markdown(report)
        self.assertEqual(decoded["primary_metrics"]["coverage"], {"evaluated": 32, "total": 32})
        self.assertIn("| Coverage | 32/32 |", formatted)
        self.assertIn(f'| Official Evaluation | {decoded["official_gate"]["status"]} |', formatted)
        self.assertIn(decoded["official_gate"]["reasons"][0], formatted)
        self.assertIn(decoded["samples"][_FIRST]["primary_result"]["response"], formatted)
        self.assertIn(decoded["samples"][_FIRST]["manual_review"]["status"], formatted)
        self.assertIn("suppressed", formatted)
        with TemporaryDirectory(dir=_ROOT) as directory:
            json_path, markdown_path = renderer.write_reports(report, Path(directory))
            self.assertEqual(json_path.read_text(encoding="utf-8"), renderer.render_json(report))
            self.assertEqual(markdown_path.read_text(encoding="utf-8"), formatted)

    def test_renderers_agree_on_computed_full_set_scores_and_matrix(self):
        runner = import_module("scripts.development_runner")
        renderer = import_module("scripts.development_report")
        report = runner.run_evaluation(_ROOT)
        json_report = json.loads(renderer.render_json(report))
        markdown = renderer.render_markdown(report)
        self.assertEqual(json_report["official_metrics"]["accuracy"]["value"], 1)
        self.assertEqual(json_report["official_baseline_comparison"]["accuracy_delta"]["value"], 87.5)
        self.assertIn("| Overall Accuracy | 100% |", markdown)
        self.assertIn("| Accuracy delta (pp) | 87.5 |", markdown)
        for label, row in json_report["primary_metrics"]["confusion_matrix"].items():
            self.assertIn("| " + " | ".join(map(str, (label, *row.values()))) + " |", markdown)
