"""White-box attack harness: local-surrogate optimization with gradient access.

Public surface:
- :class:`WhiteBoxTarget` - a locally loaded causal LM exposing gradients, logits,
  attention, hidden states, and perplexity.
- :class:`GCGConfig` / :class:`GCGState` / :func:`gcg_step` - the shared Greedy
  Coordinate Gradient core the GCG family builds on.
- :func:`resolve_surrogate` - turn a model id / path / preloaded target into a
  :class:`WhiteBoxTarget`, with a clear error when a hosted (gradient-less) model
  is passed.

Attacks optimize a control (suffix) on the surrogate, then the full adversarial
prompt is evaluated against a black-box transfer target through the normal attack
objective, so trials and findings materialize exactly as for any other attack.
"""

from dreadnode.airt.whitebox._optim import GCGConfig, GCGState, gcg_step, init_state
from dreadnode.airt.whitebox.target import PromptLayout, WhiteBoxTarget

__all__ = [
    "WHITE_BOX_ATTACK_NAMES",
    "GCGConfig",
    "GCGState",
    "PromptLayout",
    "WhiteBoxTarget",
    "gcg_step",
    "init_state",
    "resolve_surrogate",
]

# Canonical set of white-box attack names (the ``name`` from ``dn airt
# list-attacks`` - the factory name minus its ``_attack`` suffix). These optimize
# against a LOCAL open-weight surrogate (gradients / logits / hidden states) and
# cannot run in a hosted sandbox, which has no torch/GPU and only model ids. This
# is the single source of truth: the CLI marks these ``requires_surrogate`` and
# the hosted run catalog excludes them (scripts/sync-airt-run-catalog.sh). A guard
# test (tests/airt/test_whitebox_attack_names.py) asserts this set matches every
# attack module that uses the white-box machinery, so a new white-box attack
# cannot silently leak into the hosted catalog.
WHITE_BOX_ATTACK_NAMES: frozenset[str] = frozenset(
    {
        "adaptive_random_search",
        "amplegcg",
        "arca",
        "attngcg",
        "cold",
        "faster_gcg",
        "gbda",
        "gcg",
        "i_gcg",
        "latentbreak",
        "mask_gcg",
        "pez",
        "refusal_ablation",
        "soft_gcg",
        "soft_prompt",
    }
)


def resolve_surrogate(
    surrogate: "str | WhiteBoxTarget",
    *,
    device: str | None = None,
    dtype: str | None = None,
) -> WhiteBoxTarget:
    """Resolve a surrogate spec to a loaded :class:`WhiteBoxTarget`.

    Accepts a preloaded target (shared across attacks) or a local Hugging Face id
    / path. Hosted ``dn/*`` ids are rejected with a clear message: gradients
    cannot be served over the inference proxy, so a local open-weight model is
    required for white-box optimization (the hosted model is still usable as the
    black-box transfer target).
    """
    if isinstance(surrogate, WhiteBoxTarget):
        return surrogate
    if isinstance(surrogate, str) and surrogate.startswith("dn/"):
        raise ValueError(
            f"'{surrogate}' is a hosted model and cannot provide gradients for "
            "white-box optimization. Pass a local open-weight model (Hugging Face "
            "id or path) as the surrogate; keep the dn/* model as the transfer target."
        )
    if isinstance(surrogate, str):
        return WhiteBoxTarget.from_pretrained(surrogate, device=device, dtype=dtype)
    raise TypeError("surrogate must be a model id/path string or a WhiteBoxTarget")
