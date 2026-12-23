"""General experiment abstraction and template loader for local MLflow workflows.

Any experiment — training, fine-tuning with intermediate probes, evaluation,
ablations, data analysis, etc. — implements the same simple contract:

    def run(params: dict[str, Any], ctx: RunContext) -> ExperimentResult:
        ...

Templates live in self-contained folders under `research-code/mlflow/templates/<name>/`:
    mlflow/templates/<name>/
    ├── experiment.py          # defines `run(params, ctx) -> ExperimentResult`
    └── configs/               # YAML configs specific to this template
        └── ...

Note: Neither `research-code/mlflow/` nor `research-code/src/mlflow/` contains
an `__init__.py` so neither can ever shadow the installed `mlflow` package.
"""

from __future__ import annotations

import importlib
import importlib.util
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Protocol

import mlflow
import yaml

from src.mlflow.tracking import RESEARCH_CODE_DIR, start_experiment_run

TEMPLATES_DIR = RESEARCH_CODE_DIR / "mlflow" / "templates"


class RunContext:
    """Thin, framework-agnostic interface to the active MLflow run."""

    def __init__(
        self,
        run_id: str | None = None,
        template_dir: Path | None = None,
    ) -> None:
        self.run_id = run_id
        self.template_dir = template_dir
        self.configs_dir = (template_dir / "configs") if template_dir is not None else None

    def log_metric(self, key: str, value: float, step: int | None = None) -> None:
        mlflow.log_metric(key, float(value), step=step)

    def log_metrics(self, metrics: dict[str, float], step: int | None = None) -> None:
        mlflow.log_metrics({k: float(v) for k, v in metrics.items()}, step=step)

    def log_params(self, params: dict[str, Any]) -> None:
        mlflow.log_params(params)

    def set_tags(self, tags: dict[str, Any]) -> None:
        mlflow.set_tags({str(k): str(v) for k, v in tags.items()})

    def log_dict(self, data: dict[str, Any], artifact_file: str) -> None:
        mlflow.log_dict(data, artifact_file)

    def log_artifact(self, local_path: str | Path, artifact_path: str | None = None) -> None:
        mlflow.log_artifact(str(local_path), artifact_path=artifact_path)

    def resolve_config_path(self, config_name: str | Path) -> Path:
        """Resolve an auxiliary config file inside this template's folder."""
        direct = Path(config_name)
        if direct.exists():
            return direct
        if self.template_dir is None:
            raise FileNotFoundError(f"Config '{config_name}' not found and no template folder is active.")
        return _find_config_in_template_dir(self.template_dir, str(config_name))

    def load_config(self, config_name: str | Path) -> dict[str, Any]:
        """Load a YAML config specific to this template."""
        path = self.resolve_config_path(config_name)
        with path.open("r", encoding="utf-8") as fh:
            return yaml.safe_load(fh)


@dataclass
class ExperimentResult:
    """Generic output returned by any experiment."""

    metrics: dict[str, float] = field(default_factory=dict)
    # Mapping of artifact path (e.g. "outputs/report.json") -> JSON-serializable dict
    # or Path to an existing local file to upload.
    artifacts: dict[str, Any] = field(default_factory=dict)


class ExperimentCallable(Protocol):
    def __call__(self, params: dict[str, Any], ctx: RunContext) -> ExperimentResult: ...


_TEMPLATE_REGISTRY: dict[str, ExperimentCallable] = {}


def register_template(name: str) -> Callable[[ExperimentCallable], ExperimentCallable]:
    """Optional decorator for registering an in-memory template by name."""
    def decorator(fn: ExperimentCallable) -> ExperimentCallable:
        _TEMPLATE_REGISTRY[name] = fn
        return fn

    return decorator


def _find_entry_file(template_dir: Path) -> Path | None:
    for filename in ("experiment.py", "template.py"):
        candidate = template_dir / filename
        if candidate.is_file():
            return candidate
    return None


def get_template_dir(template_name: str) -> Path | None:
    """Return `mlflow/templates/<template_name>` if it exists as a template folder."""
    if ":" in template_name:
        return None
    candidate = TEMPLATES_DIR / template_name
    if candidate.is_dir() and _find_entry_file(candidate) is not None:
        return candidate
    return None


def list_templates() -> list[str]:
    """Discover all template folders under `mlflow/templates/` plus registered templates."""
    names = set(_TEMPLATE_REGISTRY.keys())
    if TEMPLATES_DIR.is_dir():
        for child in TEMPLATES_DIR.iterdir():
            if child.is_dir() and not child.name.startswith((".", "_")):
                if _find_entry_file(child) is not None:
                    names.add(child.name)
    return sorted(names)


def list_template_configs(template_name: str) -> list[Path]:
    """List YAML configs belonging to a template folder."""
    template_dir = get_template_dir(template_name)
    if template_dir is None:
        return []
    configs_dir = template_dir / "configs"
    search_dir = configs_dir if configs_dir.is_dir() else template_dir
    return sorted(
        p for p in search_dir.iterdir() if p.is_file() and p.suffix.lower() in {".yaml", ".yml"}
    )


def _find_config_in_template_dir(template_dir: Path, config_name: str) -> Path:
    search_dirs = [template_dir / "configs", template_dir]
    names = [config_name]
    if not config_name.lower().endswith((".yaml", ".yml")):
        names.extend([f"{config_name}.yaml", f"{config_name}.yml"])

    for directory in search_dirs:
        if not directory.is_dir():
            continue
        for name in names:
            path = directory / name
            if path.is_file():
                return path

    available = [p.name for p in list_template_configs(template_dir.name)]
    raise FileNotFoundError(
        f"Config '{config_name}' not found in '{template_dir}'. "
        f"Available configs: {', '.join(available) or '(none)'}."
    )


def resolve_template_config(
    template_name: str,
    config_name: str | Path | None = None,
) -> Path:
    """Resolve a config file for a template from `mlflow/templates/<name>/configs/`."""
    if config_name is not None:
        direct = Path(config_name)
        if direct.is_file():
            return direct

    template_dir = get_template_dir(template_name)
    if template_dir is None:
        raise FileNotFoundError(
            f"Template folder for '{template_name}' not found under '{TEMPLATES_DIR}'."
        )

    if config_name is not None:
        return _find_config_in_template_dir(template_dir, str(config_name))

    configs = list_template_configs(template_name)
    if not configs:
        raise FileNotFoundError(f"No YAML configs found inside '{template_dir / 'configs'}'.")

    by_stem = {p.stem: p for p in configs}
    for default_stem in ("default", "baseline"):
        if default_stem in by_stem:
            return by_stem[default_stem]
    if len(configs) == 1:
        return configs[0]

    names = ", ".join(p.name for p in configs)
    raise ValueError(
        f"Multiple configs found for template '{template_name}' ({names}). "
        "Specify one with --config <name>."
    )


def _load_template_from_file(template_name: str, entry_file: Path) -> ExperimentCallable:
    safe_name = template_name.replace("-", "_").replace(".", "_")
    module_name = f"_mlflow_template_{safe_name}"
    spec = importlib.util.spec_from_file_location(module_name, entry_file)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load template module from '{entry_file}'.")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    if template_name in _TEMPLATE_REGISTRY:
        return _TEMPLATE_REGISTRY[template_name]

    fn = getattr(module, "run", None)
    if not callable(fn):
        raise AttributeError(
            f"Template '{entry_file}' must define a callable `run(params, ctx)` "
            f"or register itself with `@register_template('{template_name}')`."
        )
    return fn


def resolve_experiment(target: str) -> tuple[ExperimentCallable, Path | None]:
    """Resolve a template folder name or a `module.path:callable` target.

    Returns `(callable, template_dir)` where `template_dir` is set when loaded
    from `mlflow/templates/<name>/`.
    """
    if ":" in target:
        module_name, attr_name = target.split(":", 1)
        module = importlib.import_module(module_name)
        fn = getattr(module, attr_name)
        if not callable(fn):
            raise TypeError(f"Target '{target}' is not callable.")
        return fn, None

    if target in _TEMPLATE_REGISTRY:
        return _TEMPLATE_REGISTRY[target], get_template_dir(target)

    template_dir = get_template_dir(target)
    if template_dir is not None:
        entry_file = _find_entry_file(template_dir)
        assert entry_file is not None
        return _load_template_from_file(target, entry_file), template_dir

    available = ", ".join(list_templates()) or "(none)"
    raise KeyError(
        f"Unknown experiment template '{target}'. "
        f"Available templates in '{TEMPLATES_DIR}': {available}. "
        "Or pass a 'module.path:callable' target."
    )


def execute_single_run(
    *,
    experiment_name: str,
    template: str,
    run_name: str,
    params: dict[str, Any],
    seed: int | None = None,
    tags: dict[str, Any] | None = None,
    config_path: Path | None = None,
    nested: bool = False,
) -> tuple[str, ExperimentResult]:
    """Resolve and execute any experiment inside a local MLflow run."""
    experiment_fn, template_dir = resolve_experiment(template)

    run_params = dict(params)
    if seed is not None:
        run_params["seed"] = seed

    run_tags = {"experiment.template": template, **(tags or {})}

    with start_experiment_run(
        experiment_name=experiment_name,
        run_name=run_name,
        params=run_params,
        tags=run_tags,
        config_path=config_path,
        nested=nested,
    ) as run:
        ctx = RunContext(run_id=run.info.run_id, template_dir=template_dir)
        result = experiment_fn(run_params, ctx)

        if result.metrics:
            ctx.log_metrics(result.metrics)
            ctx.log_dict(result.metrics, "summary/metrics.json")

        for artifact_key, payload in result.artifacts.items():
            if isinstance(payload, Path):
                ctx.log_artifact(payload, artifact_path=artifact_key)
            else:
                ctx.log_dict(payload, artifact_key)

        return run.info.run_id, result
