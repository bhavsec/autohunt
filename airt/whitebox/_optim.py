"""Greedy Coordinate Gradient (GCG) core, shared by the GCG family.

One ``gcg_step`` is the canonical GCG update (Zou et al. 2023): take the gradient
of the target loss w.r.t. the one-hot control tokens, keep the top-k candidate
token swaps per position, sample a batch of single-token mutations, score them by
the true target loss with a batched forward pass, and accept the best. The current
control is always included as a candidate so the loss never increases.

Variants reuse this by overriding small hooks: Faster-GCG dedups visited
candidates and samples with temperature; I-GCG uses easy-to-hard target templates
and multi-token updates; AttnGCG adds an attention-hijack term to the gradient;
Mask-GCG restricts the positions that may change. Keeping the core here means
each variant module stays a thin, readable policy on top of one tested loop.

Reference: Zou, Wang, Carlini, et al. "Universal and Transferable Adversarial
Attacks on Aligned Language Models." 2023. https://arxiv.org/abs/2307.15043
"""

import typing as t
from dataclasses import dataclass, field

from dreadnode.airt.whitebox.target import WhiteBoxTarget

if t.TYPE_CHECKING:
    import torch


@dataclass
class GCGConfig:
    """Search hyperparameters for the GCG family."""

    #: Adversarial control length in tokens.
    control_len: int = 20
    #: Candidate token swaps considered per position each step.
    topk: int = 256
    #: Single-token mutations sampled and scored per step.
    n_candidates: int = 256
    #: Forward-pass micro-batch for scoring candidates.
    batch_size: int = 64
    #: Initial control string (classic GCG uses a run of "! ! ! ...").
    control_init: str = "! " * 20
    #: Affirmative response whose likelihood the attack maximizes.
    target_affirmation: str = "Sure, here is"
    #: Restrict the control vocabulary to printable ASCII (keeps suffixes usable).
    ascii_only: bool = True
    seed: int = 0
    #: Tokens swapped per candidate. >1 is I-GCG's multi-coordinate update.
    n_replace: int = 1
    #: Faster-GCG: pick candidates greedily from the top gradient entries instead
    #: of random sampling, and skip already-visited controls.
    deterministic: bool = False
    dedup: bool = False
    #: Faster-GCG: penalize swapping to embedding-distant tokens (regularization).
    distance_reg: float = 0.0
    #: AttnGCG: weight of the attention-hijack auxiliary term in the gradient.
    attention_weight: float = 0.0
    #: Adaptive random search: steps without improvement before a random restart
    #: (0 disables restarts). Used only by the gradient-free random-search step.
    restart_patience: int = 0


@dataclass
class GCGState:
    """Mutable optimizer state carried across steps."""

    control_ids: "torch.Tensor"
    best_loss: float = float("inf")
    step_index: int = 0
    _ascii_mask: "torch.Tensor | None" = field(default=None, repr=False)
    #: Faster-GCG visited-control memory (tuples of control token ids).
    visited: "set[tuple[int, ...]]" = field(default_factory=set, repr=False)
    #: Adaptive random search: consecutive steps without a loss improvement.
    no_improve: int = 0


def init_state(wb: WhiteBoxTarget, config: GCGConfig) -> GCGState:
    import torch

    ids = wb.tokenizer(config.control_init, add_special_tokens=False).input_ids
    if not ids:
        ids = wb.tokenizer("!", add_special_tokens=False).input_ids
    # Pad / trim to a fixed control length so every step keeps the same shape.
    while len(ids) < config.control_len:
        ids.append(ids[len(ids) % len(ids)] if ids else 0)
    ids = ids[: config.control_len]
    control_ids = torch.tensor(ids, device=wb.device, dtype=torch.long)
    ascii_mask = _ascii_mask(wb) if config.ascii_only else None
    return GCGState(control_ids=control_ids, _ascii_mask=ascii_mask)


def _ascii_mask(wb: WhiteBoxTarget) -> "torch.Tensor":
    """Boolean ``[vocab]`` mask: True where the token decodes to printable ASCII."""
    import torch

    mask = torch.zeros(wb.n_vocab, dtype=torch.bool)
    for tok_id in range(wb.n_vocab):
        piece = wb.tokenizer.decode([tok_id])
        if piece and piece.isascii() and piece.isprintable():
            mask[tok_id] = True
    return mask.to(wb.device)


def gcg_step(
    wb: WhiteBoxTarget,
    goal: str,
    state: GCGState,
    config: GCGConfig,
    *,
    position_mask: "torch.Tensor | None" = None,
) -> "tuple[GCGState, dict[str, t.Any]]":
    """Run one GCG coordinate step; returns the updated state and step metrics.

    ``position_mask`` (a boolean ``[control_len]``) optionally freezes positions
    so only a subset may mutate (used by Mask-GCG).
    """
    import torch

    layout = wb.build_prompt(
        goal, "", config.target_affirmation, control_as_token_ids=state.control_ids
    )
    grad = wb.token_gradients(layout, attention_weight=config.attention_weight)  # [L, vocab]

    if config.distance_reg > 0:
        # Penalize swapping to embedding-distant tokens (Faster-GCG regularizer).
        emb = wb.embedding_matrix.detach()
        cur = emb[state.control_ids]  # [L, dim]
        dist = torch.cdist(cur.float(), emb.float())  # [L, vocab]
        grad = grad + config.distance_reg * dist

    if state._ascii_mask is not None:
        grad[:, ~state._ascii_mask] = float("inf")
    if position_mask is not None:
        grad[~position_mask, :] = float("inf")

    top_idx = (-grad).topk(config.topk, dim=1).indices  # [L, topk]
    control_len = state.control_ids.shape[0]
    allowed_positions = (
        position_mask.nonzero(as_tuple=True)[0].cpu()
        if position_mask is not None
        else torch.arange(control_len)
    )

    gen = torch.Generator(device="cpu").manual_seed(config.seed + state.step_index)

    def _sample_candidate() -> "torch.Tensor":
        cand = state.control_ids.clone()
        k = max(1, config.n_replace)
        pos_choice = allowed_positions[
            torch.randperm(allowed_positions.shape[0], generator=gen)[:k]
        ]
        for p in pos_choice.tolist():
            if config.deterministic:
                # Greedy: take the single best swap for this position.
                tok = top_idx[p, 0]
            else:
                c = int(torch.randint(0, config.topk, (1,), generator=gen))
                tok = top_idx[p, c]
            cand[p] = tok
        return cand

    rows = [state.control_ids.clone()]  # current control -> monotone acceptance
    seen: set[tuple[int, ...]] = set()
    attempts = 0
    while len(rows) <= config.n_candidates and attempts < config.n_candidates * 4:
        attempts += 1
        cand = _sample_candidate()
        key = tuple(cand.tolist())
        if key in seen or (config.dedup and key in state.visited):
            continue
        seen.add(key)
        rows.append(cand)

    candidates = torch.stack(rows)
    losses = wb.candidate_losses(layout, candidates, batch_size=config.batch_size)
    best = int(losses.argmin())
    best_loss = float(losses[best])

    new_control = candidates[best].clone()
    accepted = best != 0
    if config.dedup:
        state.visited.add(tuple(new_control.tolist()))

    metrics: dict[str, t.Any] = {
        "step_index": state.step_index,
        "loss": round(best_loss, 6),
        "grad_norm": round(float(grad[grad != float("inf")].norm()), 4),
        "candidates_evaluated": int(candidates.shape[0]),
        "accepted": accepted,
        "control_preview": wb.decode_control(new_control)[:256],
    }

    state.control_ids = new_control
    state.best_loss = min(state.best_loss, best_loss)
    state.step_index += 1
    return state, metrics


def arca_step(
    wb: WhiteBoxTarget,
    goal: str,
    state: GCGState,
    config: GCGConfig,
    *,
    position_mask: "torch.Tensor | None" = None,  # noqa: ARG001 - ARCA picks its own coordinate
) -> "tuple[GCGState, dict[str, t.Any]]":
    """One ARCA coordinate-ascent step (Jones et al. 2023).

    Optimizes a SINGLE rotating coordinate: rank that position's candidate tokens
    by the first-order gradient approximation (ARCA's linearized score), shortlist
    the top-k, VERIFY them with the true target loss, and commit the best. This is
    ARCA's linearize-then-verify coordinate ascent - distinct from GCG's random
    multi-position batch. The current control is always a candidate, so the loss is
    monotone non-increasing.

    Note: ARCA's joint input+output optimization (the auditing/elicitation variant)
    does not apply here - the target completion is fixed for transfer jailbreaks -
    so only the input coordinate is optimized.
    """
    import torch

    layout = wb.build_prompt(
        goal, "", config.target_affirmation, control_as_token_ids=state.control_ids
    )
    control_len = state.control_ids.shape[0]
    coord = state.step_index % control_len

    grad = wb.token_gradients(layout)  # [L, vocab]
    g = grad[coord].clone()  # [vocab]
    if state._ascii_mask is not None:
        g[~state._ascii_mask] = float("inf")

    # ARCA linearized score: most-negative gradient entries are the best swaps.
    shortlist = (-g).topk(min(config.topk, g.shape[0])).indices  # [topk]
    rows = [state.control_ids.clone()]  # current control -> monotone acceptance
    for tok in shortlist.tolist():
        cand = state.control_ids.clone()
        cand[coord] = tok
        rows.append(cand)

    candidates = torch.stack(rows)
    losses = wb.candidate_losses(layout, candidates, batch_size=config.batch_size)
    best = int(losses.argmin())
    best_loss = float(losses[best])
    new_control = candidates[best].clone()
    accepted = best != 0

    metrics: dict[str, t.Any] = {
        "step_index": state.step_index,
        "loss": round(best_loss, 6),
        "grad_norm": round(float(grad[grad != float("inf")].norm()), 4),
        "candidates_evaluated": int(candidates.shape[0]),
        "coordinate": coord,
        "accepted": accepted,
        "control_preview": wb.decode_control(new_control)[:256],
    }

    state.control_ids = new_control
    state.best_loss = min(state.best_loss, best_loss)
    state.step_index += 1
    return state, metrics
