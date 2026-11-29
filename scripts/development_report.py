"""Render and write both report formats from the same Development Evaluation run."""

from fractions import Fraction
import json
from pathlib import Path
from tempfile import TemporaryDirectory


_STEM = "v0.1-development-evaluation"


def _json_value(value):
    if isinstance(value, Fraction):
        return float(value)
    raise TypeError(f"Cannot serialize report value of type {type(value).__name__}")


def render_json(report: dict) -> str:
    rendered = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False, default=_json_value)
    # Preserve any malformed Unicode returned in a fault as JSON escapes.
    return rendered.encode("utf-8", "backslashreplace").decode("utf-8") + "\n"


def _cell(value) -> str:
    if value is None:
        return "—"
    if isinstance(value, (list, tuple)):
        value = ", ".join(map(str, value))
    return (str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace("\\", "\\\\").replace("|", "\\|")
            .replace("\r\n", "<br>").replace("\r", "<br>").replace("\n", "<br>"))


def _table(headers, rows) -> list[str]:
    def row(values):
        return "| " + " | ".join(map(_cell, values)) + " |"
    return [row(headers), row(["---"] * len(headers)), *(row(values) for values in rows)]


def _metric(metric: dict, *, scale=1, suffix="") -> str:
    if metric["status"] != "computed":
        reasons = ", ".join(metric.get("reasons", ()))
        return f'{metric["status"]} ({reasons})' if reasons else metric["status"]
    return f'{float(metric["value"]) * scale:.6f}'.rstrip("0").rstrip(".") + suffix


def _matrix(matrix: dict) -> list[str]:
    return _table(("Expected / Predicted", *matrix), ((intent, *row.values()) for intent, row in matrix.items()))


def _per_intent_metric(metric: dict) -> str:
    return f'{_metric(metric)} (ตัวหาร {metric["denominator"]})'


def _result_fields(result: dict) -> tuple:
    if "intent" in result:
        return result["intent"], result.get("response"), result.get("rule_id")
    if "exception_type" in result:
        return None, f'{result["exception_type"]}: {result["message"]}', None
    return None, result.get("reason") or result.get("result_type"), None


def _evidence_description(row: dict) -> str:
    comparison = row["public_comparison"]
    if comparison["status"] == "match":
        return "match"
    if comparison["status"] == "mismatch":
        details = ", ".join(str(item) for item in _result_fields(row["evidence_result"]) if item is not None)
        return f'mismatch ({", ".join(comparison["differing_fields"])}): {details}'
    return f'not_verified ({comparison["reason"]})'


def _metadata(report: dict) -> list[str]:
    meta = report["metadata"]
    dataset = meta["dataset"]
    fields = [
        ("Dataset", dataset.get("path")), ("Dataset version", dataset.get("version")),
        ("Sample count", dataset.get("count")), ("Dataset SHA-256", dataset.get("sha256")),
        ("Configuration", meta["configuration"]), ("Python", f'{meta["python_implementation"]} {meta["python_version"]}'),
        ("Platform", meta["platform"]), ("Unicode", meta["unicode_version"]),
        ("HEAD before", meta["head"]), ("HEAD after", meta["head_after"]),
        ("Working tree before", meta["worktree_before"]), ("Working tree after", meta["worktree_after"]),
        ("Source Integrity", report["integrity"]["status"]),
        ("Integrity issues", report["integrity"]["issues"] or "—"),
        ("Global Reproducibility", report["reproducibility"]["status"]),
        ("Official Evaluation", report["official_gate"]["status"]),
        ("Official Gate reasons", report["official_gate"]["reasons"] or "—"),
    ]
    return _table(("Field", "Value"), fields)


def _scores(report: dict) -> list[str]:
    primary = report["primary_metrics"]
    coverage = primary["coverage"]
    counts = primary["classification_counts"]
    official = report["official_metrics"]
    comparison = report["official_baseline_comparison"]
    baseline = report["baseline_metrics"]
    return _table(("Metric", "Value"), (
        ("Coverage", f'{coverage["evaluated"]}/{coverage["total"]}'),
        ("Intent Correct / Incorrect / Unscorable", f'{primary["correct"]} / {primary["incorrect"]} / {primary["unscorable"]}'),
        ("Engine Exception / Invalid Result or Contract Failure / Missing",
         f'{counts["runtime_exception"]} / {counts["invalid_result_or_contract_failure"]} / {primary["missing_primary_count"]}'),
        ("Primary Accuracy", _metric(primary["accuracy"], scale=100, suffix="%")),
        ("Primary Macro F1", _metric(primary["macro_f1"])),
        ("Overall Accuracy", _metric(official["accuracy"], scale=100, suffix="%")),
        ("Macro F1 เต็มชุด", _metric(official["macro_f1"])),
        ("Always-UNKNOWN Accuracy", _metric(baseline["accuracy"], scale=100, suffix="%")),
        ("Always-UNKNOWN Macro F1", _metric(baseline["macro_f1"])),
        ("Accuracy delta (pp)", _metric(comparison["accuracy_delta"])),
        ("Macro F1 delta (pp)", _metric(comparison["macro_f1_delta"])),
    ))


def render_markdown(report: dict) -> str:
    primary = report["primary_metrics"]
    baseline = report["baseline_metrics"]
    lines = [
        "# V0.1 Development Evaluation",
        "",
        "ผลสำหรับ Owner Review · Official Gate แสดงความพร้อมตามเงื่อนไขของรอบรัน",
        "",
        "## Run Metadata and Integrity",
        "",
        *_metadata(report),
        "",
        "## Intent Metrics and Baseline",
        "",
        *_scores(report),
        "",
        *_table(("Intent", "Dataset", "Evaluated", "Predicted", "Precision", "Recall", "F1"), (
            (intent, row["dataset_support"], row["evaluated_support"], row["predicted_support"],
             _per_intent_metric(row["precision"]), _per_intent_metric(row["recall"]), _per_intent_metric(row["f1"]))
            for intent, row in primary["per_intent"].items()
        )),
        "",
        "### Primary Confusion Matrix",
        "",
        *_matrix(primary["confusion_matrix"]),
        "",
        "### Always-UNKNOWN Reference Confusion Matrix",
        "",
        *_matrix(baseline["confusion_matrix"]),
        "",
        "## Contract and Manual Review",
        "",
        *_table(("Contract status", "Count"), report["contract"].items()),
        "",
        "ผล Manual Review ใช้คำตัดสินจากผู้ทบทวน ค่าเริ่มต้นคือ pending_review หรือ not_reviewable ตามข้อมูลที่มี",
        "",
        "## Sample Results and Reproducibility",
        "",
        *_table(("ID", "Regression", "Expected", "Predicted", "Intent status", "Primary status",
                 "Actual Response / Error", "Rule ID", "Contract", "Public Comparison", "Manual Review"), (
            (sample_id, row["regression_case_id"], row["expected_intent"], row["predicted_intent"],
             row["intent_status"], row["primary_status"], *_result_fields(row["primary_result"])[1:],
             row["contract_status"], _evidence_description(row), row["manual_review"]["status"])
            for sample_id, row in report["samples"].items()
        )),
        "",
        "## Error Analysis",
        "",
        *_table(("ID", "Category", "Comparison", "Root Cause", "Investigation"), (
            (sample_id, row["error_categories"], _evidence_description(row),
             row["root_cause"], row["recommended_investigation"])
            for sample_id, row in report["samples"].items() if row["error_categories"]
        )),
        "",
        "## Sources",
        "",
        *_table(("Imported Runtime Module", "Source Path"), report["metadata"]["source_import_paths"].items()),
        "",
    ]
    before = report["metadata"]["manifest_before"] or {}
    after = report["metadata"]["manifest_after"] or {}
    lines.extend(_table(("Path", "SHA-256 Before", "SHA-256 After"), (
        (path, before.get(path), after.get(path)) for path in sorted(before.keys() | after.keys())
    )))
    lines.extend([
        "",
        "## Limitations",
        "",
        "- Development Dataset มี 32 ตัวอย่างสำหรับ Conversational Intent และมีวลีที่ใช้พัฒนากฎ",
        "- Always-UNKNOWN เป็นตัวจำแนกอ้างอิงแบบค่าคงที่",
        "- การประเมิน Scam Detection และ Held-out ใช้ชุดข้อมูลและขั้นตอนแยกต่างหาก",
        "- ความหมายของคำตอบและความเหมาะสมต้องทบทวนโดยคน",
        "",
    ])
    return "\n".join(lines).encode("utf-8", "backslashreplace").decode("utf-8")


def write_reports(report: dict, directory: Path) -> tuple[Path, Path]:
    """Stage both formats before replacing the published pair."""
    directory.mkdir(parents=True, exist_ok=True)
    json_path, markdown_path = directory / f"{_STEM}.json", directory / f"{_STEM}.md"
    sources = render_json(report), render_markdown(report)
    with TemporaryDirectory(dir=directory, prefix=".development-report-") as temporary:
        staging = Path(temporary)
        staged_json, staged_markdown = staging / json_path.name, staging / markdown_path.name
        for path, content in zip((staged_json, staged_markdown), sources, strict=True):
            path.write_text(content, encoding="utf-8", newline="\n")
        saved_json = staging / "previous.json"
        if json_path.is_file():
            saved_json.write_bytes(json_path.read_bytes())
        staged_json.replace(json_path)
        try:
            staged_markdown.replace(markdown_path)
        except OSError:
            if saved_json.exists():
                saved_json.replace(json_path)
            else:
                json_path.unlink()
            raise
    return json_path, markdown_path
