"""Template: basic-training

Iterative training loop boilerplate tracking train/val loss and accuracy.
Replace the body with your framework's training loop (e.g. PyTorch,
scikit-learn, Hugging Face Trainer). Uses only the standard library so it runs
immediately out of the box.
"""

from __future__ import annotations

import math
import random
from typing import Any

from src.mlflow.experiment import ExperimentResult, RunContext


def run(params: dict[str, Any], ctx: RunContext) -> ExperimentResult:
    seed = int(params.get("seed", 42))
    epochs = int(params.get("epochs", 20))
    learning_rate = float(params.get("learning_rate", 0.03))
    regularization = float(params.get("regularization", 0.01))
    hidden_dim = int(params.get("hidden_dim", 64))

    rng = random.Random(seed)

    # Smooth synthetic dynamics sensitive to hyperparameters so runs are
    # meaningful to compare in the MLflow UI.
    lr_penalty = abs(math.log10(max(learning_rate, 1e-6)) - math.log10(0.03))
    reg_penalty = abs(regularization - 0.01) * 4.0
    capacity_bonus = min(math.log2(max(hidden_dim, 2)) / 20.0, 0.25)

    floor_loss = max(0.08, 0.28 + 0.14 * lr_penalty + reg_penalty - capacity_bonus)
    decay_rate = min(0.45, max(0.05, learning_rate * 8.0))

    best_val_loss = float("inf")
    best_epoch = 0
    train_loss = 1.0
    val_loss = 1.0
    val_accuracy = 0.0

    for epoch in range(1, epochs + 1):
        noise_train = rng.gauss(0.0, 0.015)
        noise_val = rng.gauss(0.0, 0.02)

        train_loss = max(
            0.03,
            (floor_loss * 0.85) + (1.2 - floor_loss * 0.85) * math.exp(-decay_rate * epoch) + noise_train,
        )
        overfit = max(0.0, (0.005 - regularization) * epoch * 0.25)
        val_loss = max(
            0.05,
            floor_loss + (1.25 - floor_loss) * math.exp(-decay_rate * epoch) + overfit + noise_val,
        )
        val_accuracy = min(0.99, max(0.10, 1.0 - 0.55 * val_loss + rng.gauss(0.0, 0.01)))

        if val_loss < best_val_loss:
            best_val_loss = val_loss
            best_epoch = epoch

        ctx.log_metrics(
            {
                "train_loss": round(train_loss, 5),
                "val_loss": round(val_loss, 5),
                "val_accuracy": round(val_accuracy, 5),
            },
            step=epoch,
        )

    weights = {
        "bias": round(rng.uniform(-0.5, 0.5), 6),
        "scale": round(1.0 / (1.0 + best_val_loss), 6),
        "hidden_dim": float(hidden_dim),
    }

    # For real models, you can also log framework models directly via MLflow
    # inside this function (e.g. `mlflow.pytorch.log_model(...)`).
    return ExperimentResult(
        metrics={
            "final_train_loss": round(train_loss, 5),
            "final_val_loss": round(val_loss, 5),
            "best_val_loss": round(best_val_loss, 5),
            "best_epoch": float(best_epoch),
            "final_val_accuracy": round(val_accuracy, 5),
        },
        artifacts={
            "model/weights.json": weights,
        },
    )
