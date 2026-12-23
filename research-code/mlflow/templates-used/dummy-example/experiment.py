"""Dummy example template demonstrating how `mlflow/templates-used/` works.

To use a preexisting template (like `basic-training`), drag and drop its folder
from `mlflow-reusable/templates/` into `mlflow/templates-used/`, then run:

    python mlflow/run_experiment.py --template basic-training

Delete this `dummy-example/` folder once you add your own template or project
experiments in `src/`.
"""

from __future__ import annotations

import random
from typing import Any

from experiment import ExperimentResult, RunContext


def run(params: dict[str, Any], ctx: RunContext) -> ExperimentResult:
    seed = int(params.get("seed", 0))
    num_steps = int(params.get("num_steps", 5))
    scale = float(params.get("scale", 1.0))

    rng = random.Random(seed)
    measurements: list[float] = []

    for step in range(1, num_steps + 1):
        value = round(scale * (step / num_steps) + rng.uniform(-0.05, 0.05), 4)
        measurements.append(value)
        ctx.log_metric("signal", value, step=step)

    mean_signal = round(sum(measurements) / max(len(measurements), 1), 4)
    return ExperimentResult(
        metrics={
            "mean_signal": mean_signal,
            "max_signal": max(measurements),
        },
        artifacts={
            "outputs/measurements.json": {"steps": num_steps, "values": measurements},
        },
    )
