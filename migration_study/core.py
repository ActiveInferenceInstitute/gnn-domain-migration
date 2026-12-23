"""Synthetic complete checklists, effort-aware occupancy baseline and arrival surveys for Study 25."""

from __future__ import annotations

import math
import random
import statistics

SEED_BASE = 25000
REGIONS = 8
DEV_REGIONS = 4
SITES_PER_REGION = 2
DAYS = 24
DEV_DAYS = 12
ARRIVALS = (5, 8, 11, 13, 6, 9, 12, 15)
TRUE_BETA = 0.45
TRAVEL_EFFORT_HOURS = 2.0
SURVEY_VISITS = 32
ACCESSIBILITY = (1.0, 0.9, 0.5, 0.4, 0.8, 0.3, 0.2, 0.15)
EFFORT_LEVELS = (1.0, 1.5, 2.0, 2.5, 3.0, 4.0)
BETA_GRID = tuple(round(0.20 + 0.05 * index, 2) for index in range(13))


def detection_probability(effort: float, beta: float = TRUE_BETA) -> float:
    return 1.0 - math.exp(-beta * effort)


def visit_outcome(rng: random.Random, region: int, day: int, effort: float) -> int:
    if day < ARRIVALS[region]:
        return 0
    return 1 if rng.random() < detection_probability(effort) else 0


def make_checklists() -> dict:
    rng = random.Random(SEED_BASE)
    rows = []
    checklist_id = 0
    for region in range(REGIONS):
        for site in range(SITES_PER_REGION):
            n_visits = max(1, round(1 + ACCESSIBILITY[region] * 7))
            for _ in range(n_visits):
                day = rng.randint(1, DAYS)
                effort = rng.choice(EFFORT_LEVELS)
                detected = visit_outcome(rng, region, day, effort)
                split = "development" if region < DEV_REGIONS and day <= DEV_DAYS else "held_out"
                rows.append(
                    {
                        "checklist_id": checklist_id,
                        "region": region,
                        "site": site,
                        "day": day,
                        "effort": effort,
                        "detected": detected,
                        "split": split,
                    }
                )
                checklist_id += 1
    return {
        "schema": "migration-pilot-checklists/v1",
        "regions": REGIONS,
        "development_regions": list(range(DEV_REGIONS)),
        "sites_per_region": SITES_PER_REGION,
        "days": DAYS,
        "development_days": DEV_DAYS,
        "arrival_days": list(ARRIVALS),
        "true_beta": TRUE_BETA,
        "checklists": rows,
        "note": "synthetic complete checklists with effort and presence/detection draws; arrival days are a sealed simulated migration benchmark",
    }


def repeat_visit_summary(rows: list[dict]) -> dict:
    counts: dict[tuple[int, int], int] = {}
    for row in rows:
        key = (row["region"], row["site"])
        counts[key] = counts.get(key, 0) + 1
    repeated_sites = sum(1 for count in counts.values() if count >= 2)
    return {
        "distinct_sites": len(counts),
        "repeated_visit_sites": repeated_sites,
        "min_visits_per_site": min(counts.values()),
        "max_visits_per_site": max(counts.values()),
        "all_sites_repeated": repeated_sites == len(counts),
    }


def split_summary(rows: list[dict]) -> dict:
    development = [row for row in rows if row["split"] == "development"]
    held_out = [row for row in rows if row["split"] == "held_out"]
    dev_cells = {(row["region"] < DEV_REGIONS, row["day"] <= DEV_DAYS) for row in development}
    held_cells = {(row["region"] < DEV_REGIONS, row["day"] <= DEV_DAYS) for row in held_out}
    return {
        "development_rows": len(development),
        "held_out_rows": len(held_out),
        "development_regions": sorted({row["region"] for row in development}),
        "held_out_regions": sorted({row["region"] for row in held_out}),
        "development_days": [min(row["day"] for row in development), max(row["day"] for row in development)],
        "held_out_days": [min(row["day"] for row in held_out), max(row["day"] for row in held_out)],
        "development_region_season_cells": sorted(dev_cells),
        "held_out_region_season_cells": sorted(held_cells),
        "split_leakage": bool(dev_cells & held_cells),
    }


def _sigmoid(value: float) -> float:
    clipped = max(-30.0, min(30.0, value))
    return 1.0 / (1.0 + math.exp(-clipped))


def fit_effort_aware_logistic(rows: list[dict]) -> list[float]:
    features = []
    labels = []
    for row in rows:
        features.append([1.0, math.log(row["effort"]), row["day"] / DAYS])
        labels.append(float(row["detected"]))
    weights = [-2.0, 1.0, 0.0]
    learning_rate = 0.1
    l2 = 0.001
    n = len(rows)
    for _ in range(600):
        gradients = [0.0, 0.0, 0.0]
        for x, y in zip(features, labels):
            p = _sigmoid(sum(w * value for w, value in zip(weights, x)))
            for index in range(3):
                gradients[index] += (p - y) * x[index]
        for index in range(3):
            regularization = l2 * weights[index] if index > 0 else 0.0
            weights[index] -= learning_rate * (gradients[index] / n + regularization)
    return weights


def predict_logistic(weights: list[float], row: dict) -> float:
    x = [1.0, math.log(row["effort"]), row["day"] / DAYS]
    return _sigmoid(sum(w * value for w, value in zip(weights, x)))


def log_loss(probabilities: list[float], labels: list[int]) -> float:
    return statistics.fmean(
        -math.log(max(1e-6, p if y else 1.0 - p)) for p, y in zip(probabilities, labels)
    )


def brier_score(probabilities: list[float], labels: list[int]) -> float:
    return statistics.fmean((p - y) ** 2 for p, y in zip(probabilities, labels))


def evaluate_checklist_models(rows: list[dict]) -> dict:
    train = [row for row in rows if row["split"] == "development"]
    test = [row for row in rows if row["split"] == "held_out"]
    global_rate = (sum(row["detected"] for row in train) + 1.0) / (len(train) + 2.0)
    site_counts: dict[tuple[int, int], tuple[int, int]] = {}
    for row in train:
        key = (row["region"], row["site"])
        detections, total = site_counts.get(key, (0, 0))
        site_counts[key] = (detections + row["detected"], total + 1)

    def naive_prediction(row: dict) -> float:
        detections, total = site_counts.get((row["region"], row["site"]), (0, 0))
        return (detections + 4.0 * global_rate) / (total + 4.0)

    labels = [row["detected"] for row in test]
    naive_probs = [naive_prediction(row) for row in test]
    weights = fit_effort_aware_logistic(train)
    aware_probs = [predict_logistic(weights, row) for row in test]
    return {
        "development_rows": len(train),
        "held_out_rows": len(test),
        "global_smoothed_rate": round(global_rate, 9),
        "opportunistic_counts": {
            "log_loss": round(log_loss(naive_probs, labels), 9),
            "brier": round(brier_score(naive_probs, labels), 9),
            "ignores_effort": True,
            "fallback_prior_strength": 4.0,
        },
        "effort_aware_occupancy": {
            "log_loss": round(log_loss(aware_probs, labels), 9),
            "brier": round(brier_score(aware_probs, labels), 9),
            "weights_intercept_log_effort_day": [round(w, 9) for w in weights],
            "features": ["intercept", "log(effort)", "day/24"],
            "fit": "batch gradient descent, 600 iterations, lr 0.1, L2 0.001 on development split",
        },
    }


def opportunistic_schedule() -> list[tuple[int, int]]:
    rng = random.Random(SEED_BASE + 100)
    weights = [max(0.05, value) for value in ACCESSIBILITY]
    regions = rng.choices(range(REGIONS), weights=weights, k=SURVEY_VISITS)
    return sorted((rng.randint(1, DAYS), region) for region in regions)


def adaptive_survey() -> list[dict]:
    rng = random.Random(SEED_BASE + 300)
    detected = [False] * REGIONS
    last_visit = [-99] * REGIONS
    visits = []
    used = 0
    for day in range(1, DAYS + 1):
        if used >= SURVEY_VISITS:
            break
        for _ in range(2):
            if used >= SURVEY_VISITS:
                break
            undetected = [region for region in range(REGIONS) if not detected[region]]
            candidates = undetected if undetected else list(range(REGIONS))
            region = min(candidates, key=lambda value: (last_visit[value], value))
            outcome = visit_outcome(rng, region, day, TRAVEL_EFFORT_HOURS)
            visits.append(
                {
                    "day": day,
                    "region": region,
                    "effort": TRAVEL_EFFORT_HOURS,
                    "detected": outcome,
                    "was_detected_before": detected[region],
                }
            )
            last_visit[region] = day
            if outcome:
                detected[region] = True
            used += 1
    return visits


def estimate_first_detection(visits: list[dict]) -> list[int]:
    estimates: list[int | None] = [None] * REGIONS
    for visit in visits:
        if visit["detected"]:
            region = visit["region"]
            if estimates[region] is None or visit["day"] < estimates[region]:
                estimates[region] = visit["day"]
    return [value if value is not None else DAYS + 1 for value in estimates]


def fit_effort_arrival_model(visits: list[dict]) -> dict:
    """Joint grid fit: detection beta and per-region threshold arrival day maximizing binomial likelihood."""
    best = None
    for beta in BETA_GRID:
        total_ll = 0.0
        estimates = []
        for region in range(REGIONS):
            region_visits = [visit for visit in visits if visit["region"] == region]
            best_t0 = None
            best_ll = -1e18
            for t0 in range(1, DAYS + 2):
                ll = 0.0
                for visit in region_visits:
                    p = detection_probability(visit["effort"], beta) if visit["day"] >= t0 else 0.0
                    p = min(0.999, max(0.001, p))
                    ll += visit["detected"] * math.log(p) + (1 - visit["detected"]) * math.log(1.0 - p)
                if ll > best_ll:
                    best_ll = ll
                    best_t0 = t0
            total_ll += best_ll
            estimates.append(best_t0)
        candidate = (total_ll, beta, estimates)
        if best is None or candidate[0] > best[0]:
            best = candidate
    assert best is not None
    return {"log_likelihood": round(best[0], 9), "fitted_beta": best[1], "arrival_estimates": best[2]}


def mean_absolute_arrival_error(estimates: list[int]) -> float:
    return statistics.fmean(abs(estimate - actual) for estimate, actual in zip(estimates, ARRIVALS))


def run_arrival_study() -> dict:
    opportunistic_rng = random.Random(SEED_BASE + 200)
    opportunistic_visits = []
    for day, region in opportunistic_schedule():
        opportunistic_visits.append(
            {
                "day": day,
                "region": region,
                "effort": TRAVEL_EFFORT_HOURS,
                "detected": visit_outcome(opportunistic_rng, region, day, TRAVEL_EFFORT_HOURS),
            }
        )
    naive_opportunistic_estimates = estimate_first_detection(opportunistic_visits)
    effort_model = fit_effort_arrival_model(opportunistic_visits)
    adaptive_visits = adaptive_survey()
    adaptive_estimates = estimate_first_detection(adaptive_visits)
    naive_opportunistic_error = mean_absolute_arrival_error(naive_opportunistic_estimates)
    effort_aware_error = mean_absolute_arrival_error(effort_model["arrival_estimates"])
    adaptive_error = mean_absolute_arrival_error(adaptive_estimates)

    def by_region(visits: list[dict]) -> dict[str, int]:
        counts = {str(region): 0 for region in range(REGIONS)}
        for visit in visits:
            counts[str(visit["region"])] += 1
        return counts

    return {
        "true_arrivals": list(ARRIVALS),
        "arrival_policies": {
            "opportunistic_counts": {
                "visits": len(opportunistic_visits),
                "total_effort_hours": round(sum(v["effort"] for v in opportunistic_visits), 9),
                "visits_per_region": by_region(opportunistic_visits),
                "arrival_estimates": naive_opportunistic_estimates,
                "mae_days": round(naive_opportunistic_error, 9),
                "estimate_rule": "first detected day across opportunistic visits; no detection -> day 25",
            },
            "effort_aware_occupancy": {
                "visits": len(opportunistic_visits),
                "same_visits_as": "opportunistic_counts",
                "total_effort_hours": round(sum(v["effort"] for v in opportunistic_visits), 9),
                "arrival_estimates": effort_model["arrival_estimates"],
                "mae_days": round(effort_aware_error, 9),
                "fitted_beta": effort_model["fitted_beta"],
                "estimate_rule": "joint beta grid [0.20..0.80 step 0.05] and per-region arrival threshold maximizing binomial likelihood",
            },
            "adaptive_sampling": {
                "visits": len(adaptive_visits),
                "total_effort_hours": round(sum(v["effort"] for v in adaptive_visits), 9),
                "visits_per_region": by_region(adaptive_visits),
                "arrival_estimates": adaptive_estimates,
                "mae_days": round(adaptive_error, 9),
                "estimate_rule": "sequential least-recently-visited undetected region, two visits/day, first detected day",
            },
        },
        "opportunistic_visits": opportunistic_visits,
        "adaptive_visits": adaptive_visits,
    }
