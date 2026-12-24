"""Validate financial-model input/result snapshot integrity without recalculating economics."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / "datasets" / "financial_model_v2"
SCENARIOS = ("conservative", "base", "optimistic")
GROUPS = {"fot", "contractors", "digital", "other", "ai", "implementation"}
REQUIRED_RESULT_KEYS = {
    "status",
    "as_is",
    "to_be_without_ai",
    "to_be_full",
    "ai_tco_including_implementation",
    "gross",
    "net",
    "cash_actual",
    "hours_before",
    "hours_after",
    "hours_released",
    "roi_pct",
    "contribution_pp",
    "remaining_rub",
    "confirmed_goal",
}


def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def validate_scenario(name: str) -> list[str]:
    errors: list[str] = []
    input_path = MODEL / f"economics_input_{name}_90d.json"
    result_path = MODEL / f"economics_result_{name}_90d.json"
    if not input_path.is_file() or not result_path.is_file():
        return [f"{name}: missing input/result snapshot"]
    data = load_json(input_path)
    result = load_json(result_path)

    if data.get("scenario") != name:
        errors.append(f"{name}: scenario name mismatch")
    if data.get("status") != "model" or result.get("status") != "model":
        errors.append(f"{name}: unexpected status")
    if data.get("scope") != "MVNO_demo_90d_v2":
        errors.append(f"{name}: unexpected scope marker")
    if not data.get("start") or data.get("budget") is None:
        errors.append(f"{name}: incomplete period or budget")
    if any(key not in result for key in REQUIRED_RESULT_KEYS):
        errors.append(f"{name}: incomplete saved result schema")
    if result.get("confirmed_goal") is not False or result.get("cash_actual") is not None:
        errors.append(f"{name}: result must remain unconfirmed/model-only")

    rows = data.get("rows")
    if not isinstance(rows, list) or not rows:
        errors.append(f"{name}: empty cost ledger")
        return errors
    ids = [row.get("id") for row in rows]
    groups = {row.get("group") for row in rows}
    if None in ids or len(ids) != len(set(ids)):
        errors.append(f"{name}: missing or duplicate stable cost IDs")
    if groups != GROUPS:
        errors.append(f"{name}: cost groups do not match the six-group contract")
    for row in rows:
        if row.get("before") is None or row.get("after") is None or not row.get("source"):
            errors.append(f"{name}: incomplete row {row.get('id')}")
            break
        if row["before"] < 0 or row["after"] < 0:
            errors.append(f"{name}: negative amount in row {row.get('id')}")
            break
    if result.get("as_is") != data.get("budget"):
        errors.append(f"{name}: saved snapshot budget mismatch")
    return errors


def main() -> int:
    errors = [error for name in SCENARIOS for error in validate_scenario(name)]
    if errors:
        print("\n".join(errors))
        return 1
    print("Three saved model snapshots passed schema, provenance, and stable-ID checks.")
    print("No economics were recalculated; use the authorized Economics service for business results.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
