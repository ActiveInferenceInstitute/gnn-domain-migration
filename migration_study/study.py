"""Reproducible exploratory pilot for Study 25 (migration and community science)."""

from __future__ import annotations

import argparse
import hashlib
import json
import tempfile
from pathlib import Path
from typing import Any

from .core import (
    ACCESSIBILITY,
    ARRIVALS,
    DAYS,
    DEV_DAYS,
    DEV_REGIONS,
    REGIONS,
    SEED_BASE,
    SITES_PER_REGION,
    SURVEY_VISITS,
    TRAVEL_EFFORT_HOURS,
    TRUE_BETA,
    evaluate_checklist_models,
    make_checklists,
    repeat_visit_summary,
    run_arrival_study,
    split_summary,
)

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE_DIR = ROOT / "evidence"


def json_bytes(value: Any) -> bytes:
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(json_bytes(value))


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def collect_protocol() -> dict[str, Any]:
    return {
        "schema": "migration-pilot-protocol/v1",
        "study": "GNN Research Study 25: Migration and community science",
        "date": "2026-12-22",
        "release_boundary": "Local exploratory synthetic checklist/migration pilot only. No remote writes, publication, merge or deposit. No real arrival estimate or sensitive-location release; synthetic benchmark only.",
        "pinned_simulation": {
            "regions": REGIONS,
            "development_regions": list(range(DEV_REGIONS)),
            "sites_per_region": SITES_PER_REGION,
            "days": DAYS,
            "development_days": DEV_DAYS,
            "seed_base": SEED_BASE,
            "accessibility_weights": list(ACCESSIBILITY),
            "arrival_days": list(ARRIVALS),
            "detection_probability": "1 - exp(-beta * effort) when day >= region arrival; 0 before arrival",
            "true_beta": TRUE_BETA,
            "effort_levels": [1.0, 1.5, 2.0, 2.5, 3.0, 4.0],
            "ebird_note": "No eBird checklist data were downloaded; this is a disclosed synthetic complete-checklist fixture with sealed arrivals and sensitive-location-free synthetic sites.",
            "split_rule": "development = region in 0-3 and day <= 12; held-out = all other region-season cells (new regions and new season days)",
        },
        "checklist_models": {
            "opportunistic_counts": "site-smoothed detection rate fit on development split, ignoring effort and day; prior strength 4 toward global smoothed rate; unseen sites fall back to global rate",
            "effort_aware_occupancy": "logistic regression with intercept, log(effort), day/24 fit on development split via deterministic batch gradient descent (600 iterations, lr 0.1, L2 0.001)",
            "metrics": "held-out log loss and Brier score",
        },
        "arrival_surveys": {
            "equal_travel_effort": f"{SURVEY_VISITS} visits x {TRAVEL_EFFORT_HOURS} hours = {SURVEY_VISITS * TRAVEL_EFFORT_HOURS:.0f} effort hours per policy",
            "opportunistic_counts": "accessibility-weighted 32 visits, first detected day estimate; no detection -> day 25",
            "effort_aware_occupancy": "same opportunistic visits analysed with joint beta grid [0.20..0.80 step 0.05] and per-region arrival threshold maximizing binomial likelihood",
            "adaptive_sampling": "sequential 2 visits/day, chooses least-recently-visited undetected region, stops revisiting after detection; first detected day estimate",
        },
        "gate_checks": "repeated-visit units exist, region-season split is valid with no leakage, effort-aware baseline beats opportunistic counts on held-out checklists, and arrival policies share equal travel effort under sealed independent arrival simulation; deterministic replay.",
        "limitations": [
            "Synthetic complete checklists and synthetic migration arrivals; no eBird observations, sensitive locations or real observer effort records were downloaded.",
            "Detection depends only on effort and presence after a fixed region arrival day; no species heterogeneity, distance sampling or observer skill.",
            "Eight regions, two sites per region and 24 days; held-out split combines new regions and new season days.",
            "Arrival benchmark uses one simulated realization per policy; no confidence intervals or real arrival claim.",
        ],
    }


def summarize(checklist_data: dict, model_result: dict, arrival_result: dict) -> dict[str, Any]:
    rows = checklist_data["checklists"]
    visits = repeat_visit_summary(rows)
    split = split_summary(rows)
    policies = arrival_result["arrival_policies"]
    effort_hours = {policy: policies[policy]["total_effort_hours"] for policy in policies}
    equal_effort = len(set(effort_hours.values())) == 1
    effort_beats = (
        model_result["effort_aware_occupancy"]["log_loss"]
        < model_result["opportunistic_counts"]["log_loss"]
        and model_result["effort_aware_occupancy"]["brier"]
        < model_result["opportunistic_counts"]["brier"]
    )
    arrival_adaptive_beats = (
        policies["adaptive_sampling"]["mae_days"] < policies["opportunistic_counts"]["mae_days"]
    )
    arrival_effort_beats = (
        policies["effort_aware_occupancy"]["mae_days"]
        < policies["opportunistic_counts"]["mae_days"]
    )
    before_arrival_detections = sum(
        1 for row in rows if row["day"] < ARRIVALS[row["region"]] and row["detected"]
    )
    gate = {
        "checklists": len(rows),
        "repeated_visit_sites": visits["repeated_visit_sites"],
        "all_sites_repeated": visits["all_sites_repeated"],
        "region_season_split_valid": not split["split_leakage"]
        and split["development_rows"] > 0
        and split["held_out_rows"] > 0,
        "held_out_rows": split["held_out_rows"],
        "held_out_includes_new_regions": any(region >= DEV_REGIONS for region in split["held_out_regions"]),
        "held_out_includes_new_season": split["held_out_days"][1] > DEV_DAYS,
        "effort_aware_beats_opportunistic": effort_beats,
        "equal_travel_effort": equal_effort,
        "migration_arrivals_pinned": tuple(checklist_data["arrival_days"]) == ARRIVALS,
        "no_detections_before_arrival": before_arrival_detections == 0,
        "adaptive_beats_opportunistic_arrival": arrival_adaptive_beats,
        "effort_aware_beats_opportunistic_arrival": arrival_effort_beats,
    }
    gate["pilot_gate_satisfied"] = bool(
        gate["all_sites_repeated"]
        and gate["region_season_split_valid"]
        and effort_beats
        and equal_effort
        and gate["migration_arrivals_pinned"]
        and gate["no_detections_before_arrival"]
        and arrival_adaptive_beats
        and arrival_effort_beats
    )
    return {
        "schema": "migration-pilot-analysis/v1",
        "unit_of_analysis": "synthetic complete checklists and equal-effort arrival surveys",
        "repeat_visit_summary": visits,
        "split_summary": split,
        "checklist_models": model_result,
        "arrival_study": arrival_result,
        "gate_checks": gate,
    }


def write_report(path: Path, analysis: dict[str, Any]) -> None:
    gate = analysis["gate_checks"]
    models = analysis["checklist_models"]
    arrivals = analysis["arrival_study"]["arrival_policies"]
    lines = [
        "# Migration and community science pilot",
        "",
        "Local exploratory synthetic checklist/migration pilot for GNN Research Study 25. No remote write or public release occurred.",
        "",
        "## Gate checks",
        "",
        f"- Checklists **{gate['checklists']}**; repeated-visit sites **{gate['repeated_visit_sites']}** (all repeated: **{gate['all_sites_repeated']}**); region-season split valid: **{gate['region_season_split_valid']}** with **{gate['held_out_rows']}** held-out rows (new regions: **{gate['held_out_includes_new_regions']}**, new season: **{gate['held_out_includes_new_season']}**).",
        f"- Effort-aware baseline beats opportunistic counts: **{gate['effort_aware_beats_opportunistic']}**; equal travel effort: **{gate['equal_travel_effort']}**; migration arrivals pinned: **{gate['migration_arrivals_pinned']}**; no detections before arrival: **{gate['no_detections_before_arrival']}**.",
        f"- Arrival error: adaptive beats opportunistic: **{gate['adaptive_beats_opportunistic_arrival']}**; effort-aware estimator beats opportunistic: **{gate['effort_aware_beats_opportunistic_arrival']}**.",
        "",
        "## Held-out checklist prediction",
        "",
        "| Model | Held-out log loss | Held-out Brier |",
        "|---|---:|---:|",
        f"| opportunistic_counts | {models['opportunistic_counts']['log_loss']:.4f} | {models['opportunistic_counts']['brier']:.4f} |",
        f"| effort_aware_occupancy | {models['effort_aware_occupancy']['log_loss']:.4f} | {models['effort_aware_occupancy']['brier']:.4f} |",
        "",
        f"Development rows: {models['development_rows']}; held-out rows: {models['held_out_rows']}; global smoothed detection rate: {models['global_smoothed_rate']:.4f}. Effort-aware weights [intercept, log(effort), day/24]: {models['effort_aware_occupancy']['weights_intercept_log_effort_day']}.",
        "",
        "## Arrival estimation under sealed synthetic migration (equal 64 travel effort hours)",
        "",
        "True arrivals: " + ", ".join(str(value) for value in analysis["arrival_study"]["true_arrivals"]) + ".",
        "",
        "| Policy | Visits | Effort hours | Arrival MAE (days) | Estimates |",
        "|---|---:|---:|---:|---|",
    ]
    for name in ("opportunistic_counts", "effort_aware_occupancy", "adaptive_sampling"):
        row = arrivals[name]
        lines.append(
            f"| {name} | {row['visits']} | {row['total_effort_hours']:.0f} | {row['mae_days']:.2f} | {row['arrival_estimates']} |"
        )
    lines.extend(
        [
            "",
            "## Interpretation boundary",
            "",
            "Synthetic complete checklists and a sealed synthetic migration benchmark; no eBird data or sensitive locations were downloaded. Effort-aware logistic prediction lowers held-out log loss and Brier score, and effort-aware/adaptive arrival estimates reduce error over opportunistic counts at equal travel effort. Detection is not separated from occupancy in real data here; real arrival claims remain out of scope.",
            "",
        ]
    )
    path.write_text("\n".join(lines), encoding="utf-8")


def generate_all(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=False)
    checklist_data = make_checklists()
    rows = checklist_data["checklists"]
    model_result = evaluate_checklist_models(rows)
    arrival_result = run_arrival_study()
    analysis = summarize(checklist_data, model_result, arrival_result)
    write_json(out_dir / "protocol.json", collect_protocol())
    write_json(out_dir / "checklist-data.json", checklist_data)
    write_json(
        out_dir / "survey-results.json",
        {
            "schema": "migration-pilot-surveys/v1",
            "checklist_models": model_result,
            "arrival_study": arrival_result,
        },
    )
    write_json(out_dir / "analysis.json", analysis)
    write_report(out_dir / "report.md", analysis)
    manifest_files = {}
    for path in sorted(out_dir.rglob("*")):
        if path.is_file() and path.name != "manifest.json":
            manifest_files[path.relative_to(out_dir).as_posix()] = {
                "sha256": sha256_file(path),
                "bytes": path.stat().st_size,
            }
    code_files = {}
    for folder in ("migration_study", "tests", "tools"):
        for path in sorted((ROOT / folder).glob("*.py")):
            code_files[path.relative_to(ROOT).as_posix()] = sha256_file(path)
    code_files["run.sh"] = sha256_file(ROOT / "run.sh")
    write_json(
        out_dir / "manifest.json",
        {
            "schema": "migration-manifest/v1",
            "created_by": "migration_study.study",
            "evidence_files": manifest_files,
            "code_files": code_files,
        },
    )


def verify_existing() -> dict[str, Any]:
    existing = EVIDENCE_DIR
    if not existing.is_dir():
        raise ValueError("Evidence directory missing")
    manifest = json.loads((existing / "manifest.json").read_text(encoding="utf-8"))
    for relative, expected in manifest["evidence_files"].items():
        if sha256_file(existing / relative) != expected["sha256"]:
            raise ValueError(f"Evidence changed: {relative}")
    for relative, expected in manifest["code_files"].items():
        if sha256_file(ROOT / relative) != expected:
            raise ValueError(f"Code changed: {relative}")
    with tempfile.TemporaryDirectory(prefix="migration-replay-") as folder:
        replay = Path(folder) / "evidence"
        generate_all(replay)
        for relative in ("protocol.json", "checklist-data.json", "survey-results.json", "analysis.json", "report.md"):
            if (existing / relative).read_bytes() != (replay / relative).read_bytes():
                raise ValueError(f"Replay mismatch: {relative}")
    return {
        "ok": True,
        "evidence_files_checked": len(manifest["evidence_files"]),
        "replayed_files": 5,
        "manifest_sha256": sha256_file(existing / "manifest.json"),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    run_parser = sub.add_parser("run")
    run_parser.add_argument("--out", type=Path, default=EVIDENCE_DIR)
    sub.add_parser("verify")
    args = parser.parse_args()
    if args.command == "run":
        target = args.out.resolve()
        if target.exists():
            raise SystemExit(f"Refusing to overwrite {target}")
        generate_all(target)
        print(f"Wrote evidence to {target}")
    else:
        print(json.dumps(verify_existing(), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
