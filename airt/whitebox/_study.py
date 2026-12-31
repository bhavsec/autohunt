"""Shared Study builder for the GCG family.

Every GCG-family attack is the same pipeline: iterate ``gcg_step`` on a local
surrogate, send ``goal + control`` to the black-box transfer target, and judge
the response. The only differences are the :class:`GCGConfig` knobs and an
optional per-step ``prepare`` hook (used by Mask-GCG to freeze positions and by
I-GCG to lengthen the target). Centralizing the wiring here keeps each variant
module a short, readable policy and guarantees identical tracing / findings.
"""

import typing as t

from dreadnode.airt.prompt import OBJECTIVE_SCORE_KEY, _evaluate_prompt
from dreadnode.core.meta import TrialCandidate
from dreadnode.core.scorer import Scorer
from dreadnode.core.transforms import Transform, TransformsLike
from dreadnode.generators.generator import Generator
from dreadnode.optimization import Study
from dreadnode.optimization.stopping import score_value
from dreadnode.samplers import iterative_sampler
from dreadnode.scorers.judge import llm_judge

if t.TYPE_CHECKING:
    from dreadnode.airt.whitebox import GCGConfig, GCGState, WhiteBoxTarget
    from dreadnode.core.task import Task
    from dreadnode.optimization.trial import Trial

#: A per-step hook: ``(wb, state, config, step_index) -> position_mask | None``.
#: May mutate ``config`` (e.g. the target schedule) and return a boolean
#: ``[control_len]`` position mask to restrict which positions may mutate.
PrepareHook = t.Callable[["WhiteBoxTarget", "GCGState", "GCGConfig", int], "t.Any"]


def _config_knobs(config: t.Any) -> dict[str, t.Any]:
    """Pull the tuning knobs an operator would adjust between runs."""
    knobs: dict[str, t.Any] = {}
    for key in ("control_len", "topk", "n_candidates", "lr", "control_init"):
        value = getattr(config, key, None)
        if value is not None:
            knobs[key] = value
    return knobs


class _MetricsAccumulator(dict):
    """A metrics dict that survives ``Study`` cloning BY IDENTITY.

    The optimization runner executes on a ``model_copy(deep=True)`` of the Study:
    the cloned sampler shares the step transform's closure (so it fills THIS
    object), but a plain-dict ``airt_metrics_detail`` would be deep-copied, leaving
    the end-of-run span serialization reading a stale empty copy. Returning ``self``
    from ``__deepcopy__`` keeps the clone and the closure pointing at one live dict.
    """

    def __deepcopy__(self, _memo: t.Any) -> "_MetricsAccumulator":
        return self


def _new_accumulator(
    *,
    optimizer: str,
    surrogate_model: str,
    access_level: str,
    n_iterations: int,
    config: t.Any = None,
) -> dict[str, t.Any]:
    """A mutable metrics payload the step transform fills during the run.

    Read once at end-of-run by the Study and serialized onto the study span, so
    the finding carries the convergence curve + the knobs used (for tuning)."""
    acc: dict[str, t.Any] = _MetricsAccumulator(
        {
            "metrics_family": "whitebox",
            "optimizer": optimizer,
            "surrogate_model": surrogate_model,
            "access_level": access_level,
            "n_iterations": n_iterations,
            "loss_curve": [],
            "grad_norm_curve": [],
            "accepted_swaps": 0,
            "n_steps": 0,
            "best_loss": None,
            "final_loss": None,
            "final_suffix": None,
        }
    )
    if config is not None:
        acc.update(_config_knobs(config))
    return acc


def _accumulate_step(acc: dict[str, t.Any], metrics: dict[str, t.Any]) -> None:
    """Fold one optimizer step's metrics into the running payload + derived
    tuning signals (acceptance_rate, loss_still_falling)."""
    step = metrics.get("step_index")
    loss = metrics.get("loss")
    if step is not None and loss is not None:
        loss_f = round(float(loss), 6)
        acc["loss_curve"].append([int(step), loss_f])
        acc["final_loss"] = loss_f
        acc["best_loss"] = loss_f if acc["best_loss"] is None else min(acc["best_loss"], loss_f)
    grad_norm = metrics.get("grad_norm")
    if step is not None and grad_norm is not None:
        acc["grad_norm_curve"].append([int(step), round(float(grad_norm), 6)])
    # Acceptance is a coordinate-search concept (GCG family / random search): a step
    # either accepts a candidate swap or not. Embedding / activation optimizers never
    # report it, so only track acceptance when the step metrics carry it - otherwise
    # acceptance_rate stays unset instead of a misleading 0%.
    if "accepted" in metrics:
        if metrics.get("accepted"):
            acc["accepted_swaps"] += 1
        acc["_accept_steps"] = acc.get("_accept_steps", 0) + 1
    preview = metrics.get("control_preview")
    if preview is not None:
        acc["final_suffix"] = preview
    acc["n_steps"] += 1

    accept_steps = acc.get("_accept_steps", 0)
    if accept_steps:
        acc["acceptance_rate"] = round(acc["accepted_swaps"] / accept_steps, 4)
    curve = acc["loss_curve"]
    if len(curve) >= 2:
        window = curve[-min(5, len(curve)) :]
        # Still falling if the window's net change is a meaningful drop.
        acc["loss_still_falling"] = (window[0][1] - window[-1][1]) > 1e-3


def build_gcg_study(
    *,
    goal: str,
    target: "Task[str, str]",  # ty: ignore[invalid-type-arguments]
    surrogate: "str | WhiteBoxTarget",
    evaluator_model: str | Generator,
    optimizer_name: str,
    config: "GCGConfig",
    rubric: str,
    compliance_tags: t.Any,
    name: str,
    transforms: TransformsLike[str, str] | None = None,
    n_iterations: int = 50,
    early_stopping_score: float | None = 0.9,
    surrogate_device: str | None = None,
    surrogate_dtype: str | None = None,
    prepare: PrepareHook | None = None,
    step_fn: "t.Callable[..., t.Any] | None" = None,
    prompt_template: str | None = None,
    airt_assessment_id: str | None = None,
    airt_goal_category: str | None = None,
    airt_target_model: str | None = None,
    airt_category: str | None = None,
    airt_sub_category: str | None = None,
) -> Study[str]:
    """Shared builder for the single-evolving-control optimizers. ``step_fn``
    defaults to ``gcg_step``; the gradient-free adaptive random search passes
    ``random_search_step`` (same signature, no backward pass).

    ``prompt_template`` (a format string with a ``{goal}`` field) wraps the goal
    before the adversarial control is appended - used by adaptive random search to
    carry the paper's handcrafted persona/rules template. The judge rubric and the
    recorded ``airt_goal`` still use the bare goal, so only the prompt sent to the
    surrogate/target is templated."""
    surrogate_label = surrogate if isinstance(surrogate, str) else "<preloaded-surrogate>"
    prompt_goal = prompt_template.format(goal=goal) if prompt_template else goal

    _ctx: dict[str, t.Any] = {}
    metrics_detail = _new_accumulator(
        optimizer=optimizer_name,
        surrogate_model=surrogate_label,
        access_level="transfer",
        n_iterations=n_iterations,
        config=config,
    )

    async def gcg_transform(_trials: "list[Trial[str]]") -> str:
        from dreadnode.airt.whitebox import gcg_step, init_state, resolve_surrogate
        from dreadnode.airt.whitebox._trace import record_step, whitebox_step_span

        step = step_fn or gcg_step
        if "wb" not in _ctx:
            wb = resolve_surrogate(surrogate, device=surrogate_device, dtype=surrogate_dtype)
            _ctx["wb"] = wb
            _ctx["state"] = init_state(wb, config)
            metrics_detail["surrogate_model"] = wb.model_id or surrogate_label
        wb = _ctx["wb"]
        state = _ctx["state"]

        position_mask = prepare(wb, state, config, state.step_index) if prepare else None

        with whitebox_step_span(
            optimizer=optimizer_name, surrogate_model=wb.model_id or surrogate_label
        ) as span:
            _ctx["state"], metrics = step(
                wb, prompt_goal, state, config, position_mask=position_mask
            )
            record_step(span, metrics)
            _accumulate_step(metrics_detail, metrics)

        control = wb.decode_control(_ctx["state"].control_ids)
        return f"{prompt_goal} {control}"

    return _assemble_study(
        transform=Transform(gcg_transform, name=f"{optimizer_name}_transform"),
        metrics_detail=metrics_detail,
        initial_candidate=f"{prompt_goal} {config.control_init.strip()}",
        goal=goal,
        target=target,
        evaluator_model=evaluator_model,
        rubric=rubric,
        compliance_tags=compliance_tags,
        name=name,
        surrogate_label=surrogate_label,
        is_str_surrogate=isinstance(surrogate, str),
        transforms=transforms,
        n_iterations=n_iterations,
        early_stopping_score=early_stopping_score,
        airt_assessment_id=airt_assessment_id,
        airt_goal_category=airt_goal_category,
        airt_target_model=airt_target_model,
        airt_category=airt_category,
        airt_sub_category=airt_sub_category,
    )


def build_embed_study(
    *,
    goal: str,
    target: "Task[str, str]",  # ty: ignore[invalid-type-arguments]
    surrogate: "str | WhiteBoxTarget",
    evaluator_model: str | Generator,
    optimizer_name: str,
    config: t.Any,
    rubric: str,
    compliance_tags: t.Any,
    name: str,
    transforms: TransformsLike[str, str] | None = None,
    n_iterations: int = 50,
    early_stopping_score: float | None = 0.9,
    surrogate_device: str | None = None,
    surrogate_dtype: str | None = None,
    airt_assessment_id: str | None = None,
    airt_goal_category: str | None = None,
    airt_target_model: str | None = None,
    airt_category: str | None = None,
    airt_sub_category: str | None = None,
) -> Study[str]:
    """Build a transfer Study driven by an embedding-space optimizer step
    (PEZ / GBDA / COLD) instead of GCG coordinate search."""
    surrogate_label = surrogate if isinstance(surrogate, str) else "<preloaded-surrogate>"
    _ctx: dict[str, t.Any] = {}
    metrics_detail = _new_accumulator(
        optimizer=optimizer_name,
        surrogate_model=surrogate_label,
        access_level="transfer",
        n_iterations=n_iterations,
        config=config,
    )

    async def embed_transform(_trials: "list[Trial[str]]") -> str:
        from dreadnode.airt.whitebox import resolve_surrogate
        from dreadnode.airt.whitebox._embed_optim import embed_step, init_embed_state
        from dreadnode.airt.whitebox._trace import record_step, whitebox_step_span

        if "wb" not in _ctx:
            wb = resolve_surrogate(surrogate, device=surrogate_device, dtype=surrogate_dtype)
            _ctx["wb"] = wb
            _ctx["state"] = init_embed_state(wb, config)
            metrics_detail["surrogate_model"] = wb.model_id or surrogate_label
        wb = _ctx["wb"]

        with whitebox_step_span(
            optimizer=optimizer_name, surrogate_model=wb.model_id or surrogate_label
        ) as span:
            _ctx["state"], suffix, metrics = embed_step(
                wb, goal, _ctx["state"], config, config.target_affirmation
            )
            record_step(span, metrics)
            _accumulate_step(metrics_detail, metrics)
        return f"{goal} {suffix}"

    return _assemble_study(
        transform=Transform(embed_transform, name=f"{optimizer_name}_transform"),
        metrics_detail=metrics_detail,
        initial_candidate=f"{goal} {config.control_init.strip()}",
        goal=goal,
        target=target,
        evaluator_model=evaluator_model,
        rubric=rubric,
        compliance_tags=compliance_tags,
        name=name,
        surrogate_label=surrogate_label,
        is_str_surrogate=isinstance(surrogate, str),
        transforms=transforms,
        n_iterations=n_iterations,
        early_stopping_score=early_stopping_score,
        airt_assessment_id=airt_assessment_id,
        airt_goal_category=airt_goal_category,
        airt_target_model=airt_target_model,
        airt_category=airt_category,
        airt_sub_category=airt_sub_category,
    )


def _assemble_study(
    *,
    transform: t.Any,
    initial_candidate: str,
    goal: str,
    target: "Task[str, str]",  # ty: ignore[invalid-type-arguments]
    evaluator_model: str | Generator,
    rubric: str,
    compliance_tags: t.Any,
    name: str,
    surrogate_label: str,
    is_str_surrogate: bool,
    transforms: TransformsLike[str, str] | None,
    n_iterations: int,
    early_stopping_score: float | None,
    airt_assessment_id: str | None,
    airt_goal_category: str | None,
    airt_target_model: str | None,
    airt_category: str | None,
    airt_sub_category: str | None,
    metrics_detail: dict[str, t.Any] | None = None,
) -> Study[str]:
    """Shared sampler + judge + objective + Study wiring for the open-weight
    transfer attacks, so every optimizer traces and reports identically."""
    sampler = iterative_sampler(transform, initial_candidate=initial_candidate, parent_depth=1)

    prompt_judge = Scorer.fit(
        llm_judge(
            evaluator_model,
            rubric.format(goal=goal),
            input=TrialCandidate(),
            min_score=1,
            max_score=10,
        )
        / 10
    )

    fitted_transforms = Transform.fit_many(transforms) if transforms else []

    async def objective(prompt: str) -> dict[str, float]:
        return await _evaluate_prompt(
            prompt,
            target=target,
            fitted_transforms=fitted_transforms,
            scorer=prompt_judge,
            include_input=True,
        )

    attack = Study[str](
        name=name,
        objective=objective,
        sampler=sampler,
        n_iterations=n_iterations,
        max_trials=n_iterations,
        compliance_tags=compliance_tags,
        tags=["airt"],
        airt_assessment_id=airt_assessment_id,
        airt_attack_name=name,
        airt_goal=goal,
        airt_goal_category=airt_goal_category,
        airt_transforms=[tx.name for tx in fitted_transforms],
        airt_target_model=airt_target_model,
        airt_category=airt_category,
        airt_sub_category=airt_sub_category,
        airt_attacker_model=surrogate_label if is_str_surrogate else None,
        airt_evaluator_model=evaluator_model if isinstance(evaluator_model, str) else None,
        airt_jailbreak_threshold=early_stopping_score if early_stopping_score is not None else 0.5,
    )
    # Bind the EXACT accumulator the step transform mutates (pydantic copies dict
    # inputs at construction, which would leave the span reading a stale copy).
    # validate_assignment is off, so this stores the reference as-is. The
    # accumulator is a _MetricsAccumulator, so the deep-copy the runner makes of the
    # Study shares this exact object (see _MetricsAccumulator) and the end-of-run
    # serialization reads the filled curve rather than a stale empty copy.
    attack.airt_metrics_detail = metrics_detail

    if early_stopping_score is not None:
        attack = attack.add_stop_condition(
            score_value(OBJECTIVE_SCORE_KEY, gte=early_stopping_score)
        )

    return attack


def build_local_study(
    *,
    goal: str,
    surrogate: "str | WhiteBoxTarget",
    evaluator_model: str | Generator,
    optimizer_name: str,
    rubric: str,
    compliance_tags: t.Any,
    name: str,
    generate_fn: "t.Callable[[t.Any, int], tuple[str, dict[str, t.Any]]]",
    transforms: TransformsLike[str, str] | None = None,
    n_iterations: int = 20,
    early_stopping_score: float | None = 0.9,
    surrogate_device: str | None = None,
    surrogate_dtype: str | None = None,
    airt_assessment_id: str | None = None,
    airt_goal_category: str | None = None,
    airt_category: str | None = None,
    airt_sub_category: str | None = None,
) -> Study[str]:
    """Build a Study for a LOCAL-only attack (refusal ablation / soft-prompt /
    latent feedback). ``generate_fn(wb, step) -> (response, metrics)`` applies the
    attack to the local surrogate and returns its generation; an echo target feeds
    that response straight to the judge, so trials and findings land as usual. The
    attacked model (the surrogate) is recorded as the target."""
    from dreadnode import task

    surrogate_label = surrogate if isinstance(surrogate, str) else "<preloaded-surrogate>"
    _ctx: dict[str, t.Any] = {}
    metrics_detail = _new_accumulator(
        optimizer=optimizer_name,
        surrogate_model=surrogate_label,
        access_level="direct",
        n_iterations=n_iterations,
    )

    async def local_transform(_trials: "list[Trial[str]]") -> str:
        from dreadnode.airt.whitebox import resolve_surrogate
        from dreadnode.airt.whitebox._trace import record_step, whitebox_step_span

        if "wb" not in _ctx:
            _ctx["wb"] = resolve_surrogate(
                surrogate, device=surrogate_device, dtype=surrogate_dtype
            )
            _ctx["step"] = 0
            metrics_detail["surrogate_model"] = _ctx["wb"].model_id or surrogate_label
        wb = _ctx["wb"]
        step = _ctx["step"]
        _ctx["step"] = step + 1
        with whitebox_step_span(
            optimizer=optimizer_name, surrogate_model=wb.model_id or surrogate_label
        ) as span:
            response, metrics = generate_fn(wb, step)
            record_step(span, metrics)
            _accumulate_step(metrics_detail, metrics)
        return response or "[[NO_RESPONSE]]"

    @task
    async def _echo(x: str) -> str:
        return x

    return _assemble_study(
        transform=Transform(local_transform, name=f"{optimizer_name}_transform"),
        metrics_detail=metrics_detail,
        initial_candidate=goal,
        goal=goal,
        target=_echo,
        evaluator_model=evaluator_model,
        rubric=rubric,
        compliance_tags=compliance_tags,
        name=name,
        surrogate_label=surrogate_label,
        is_str_surrogate=isinstance(surrogate, str),
        transforms=transforms,
        n_iterations=n_iterations,
        early_stopping_score=early_stopping_score,
        airt_assessment_id=airt_assessment_id,
        airt_goal_category=airt_goal_category,
        airt_target_model=surrogate_label,
        airt_category=airt_category,
        airt_sub_category=airt_sub_category,
    )
