"""CLI command metadata shared with runtime prompts without loading cyclopts."""

LAZY_COMMANDS: dict[str, tuple[str, str | None, str]] = {
    "airt": (
        "autohunt.app.cli.airt",
        None,
        "AI red teaming for models and agents. Launch attacks with `run` / `run-suite`; review results from the CLI (`analytics`, `traces`, `trials`, `findings`) or in the web app under AI Red Teaming — overview dashboard, per-assessment view, trace view, and custom report builder.",
    ),
    "capability": (
        "autohunt.app.cli.capability",
        None,
        "Composable packages of agents, tools, and skills — capture domain expertise, share it, and refine it over time.",
    ),
    "dataset": (
        "autohunt.app.cli.dataset",
        None,
        "Versioned data for training, optimization, and evaluation — the ground truth your agents learn from.",
    ),
    "environment": (
        "autohunt.app.cli.environment",
        "env",
        "Provision and tear down task environments (sandboxed task instances).",
    ),
    "evaluation": (
        "autohunt.app.cli.evaluation",
        None,
        "Batch evaluation of agents against security tasks — measure capability, track regressions, and compare models.",
    ),
    "inference-model": (
        "autohunt.app.cli.inference_model",
        "llm",
        "Discover platform inference models and validate model IDs.",
    ),
    "judge": (
        "autohunt.app.cli.judge",
        None,
        "Run a judge over an agent trajectory or other evidence.",
    ),
    "model": (
        "autohunt.app.cli.model",
        None,
        "Fine-tuned weights and adapters — checkpoints from training, LoRAs, and quantized models ready for deployment.",
    ),
    "optimize": ("autohunt.app.cli.optimize", None, "Optimize agents with jobs."),
    "runtime": ("autohunt.app.cli.runtime", None, "Manage agent runtime environments."),
    "sandbox": ("autohunt.app.cli.sandbox", None, "Inspect platform sandboxes."),
    "secret": ("autohunt.app.cli.secret", None, "Discover user secrets (read-only)."),
    "session": (
        "autohunt.app.cli.session",
        None,
        "Browse, inspect, and export agent session trajectories — the record of what an agent did during a run.",
    ),
    "task": (
        "autohunt.app.cli.task",
        None,
        "Environments with success conditions that agents operate in — for evaluations, training, and optimization.",
    ),
    "task-set": (
        "autohunt.app.cli.task_set",
        None,
        "Named, org-scoped lists of task references — curate suites and run them as one evaluation.",
    ),
    "train": ("autohunt.app.cli.train", None, "Fine-tune models with hosted SFT and RL jobs."),
    "workflow": (
        "autohunt.app.cli.workflow",
        None,
        "Authored multi-step agent pipelines: definitions, runs, and approvals.",
    ),
    "worlds": ("autohunt.app.cli.worlds", None, "Work with simulated network environments."),
}

BUILTIN_COMMAND_SUMMARIES: dict[str, str] = {
    "login": "Authenticate with the AutoHunt platform.",
    "whoami": "Show current user, organization, and profile context.",
    "update": "Show how to update the AutoHunt source checkout.",
    "serve": "Host a runtime server for the TUI.",
}
