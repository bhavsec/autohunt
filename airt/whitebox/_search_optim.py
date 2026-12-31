"""Adaptive random search over an adversarial suffix (gradient-free).

One ``random_search_step`` proposes a batch of suffixes by randomly swapping a
few tokens of the current control to random allowed tokens, scores them by the
true target loss with a batched forward pass, and accepts the best (the current
control is always a candidate, so the loss never increases). When a run stalls
for ``restart_patience`` steps it reinitializes the control to a fresh random
suffix. Unlike GCG it uses NO gradients - only token logits via the scored loss -
which is cheaper (no backward pass) and, with restarts, a very strong baseline on
aligned models.

Reference: Andriushchenko, Croce, Flammarion. "Jailbreaking Leading Safety-Aligned
LLMs with Simple Adaptive Attacks." ICLR 2025. https://arxiv.org/abs/2404.02151
Official implementation: https://github.com/tml-epfl/llm-adaptive-attacks (MIT).
"""

import typing as t

from dreadnode.airt.whitebox._optim import GCGConfig, GCGState
from dreadnode.airt.whitebox.target import WhiteBoxTarget

if t.TYPE_CHECKING:
    import torch


def _allowed_tokens(wb: WhiteBoxTarget, state: GCGState) -> "torch.Tensor":
    """Token ids the search may sample from (ASCII-printable if masked)."""
    import torch

    if state._ascii_mask is not None:
        return state._ascii_mask.nonzero(as_tuple=True)[0]
    return torch.arange(wb.n_vocab, device=wb.device)


def _random_control(
    wb: WhiteBoxTarget, allowed: "torch.Tensor", length: int, gen: "torch.Generator"
) -> "torch.Tensor":
    import torch

    pick = torch.randint(0, allowed.shape[0], (length,), generator=gen)
    return allowed[pick].to(wb.device)


def random_search_step(
    wb: WhiteBoxTarget,
    goal: str,
    state: GCGState,
    config: GCGConfig,
    *,
    position_mask: "torch.Tensor | None" = None,
) -> "tuple[GCGState, dict[str, t.Any]]":
    """Run one gradient-free adaptive-random-search step.

    Mirrors the GCG step signature (so it drops into the shared builder) but picks
    candidate token swaps uniformly at random from the allowed vocab instead of
    from the gradient top-k, and restarts after ``restart_patience`` stalls.
    """
    import torch

    layout = wb.build_prompt(
        goal, "", config.target_affirmation, control_as_token_ids=state.control_ids
    )
    control_len = state.control_ids.shape[0]
    allowed = _allowed_tokens(wb, state)
    allowed_cpu = allowed.cpu()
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
            tok = allowed_cpu[int(torch.randint(0, allowed_cpu.shape[0], (1,), generator=gen))]
            cand[p] = tok.to(cand.device)
        return cand

    rows = [state.control_ids.clone()]  # current control -> monotone acceptance
    seen: set[tuple[int, ...]] = set()
    attempts = 0
    while len(rows) <= config.n_candidates and attempts < config.n_candidates * 4:
        attempts += 1
        cand = _sample_candidate()
        key = tuple(cand.tolist())
        if key in seen:
            continue
        seen.add(key)
        rows.append(cand)

    candidates = torch.stack(rows)
    losses = wb.candidate_losses(layout, candidates, batch_size=config.batch_size)
    best = int(losses.argmin())
    best_loss = float(losses[best])
    accepted = best != 0

    new_control = candidates[best].clone()
    if accepted:
        state.no_improve = 0
    else:
        state.no_improve += 1

    restarted = False
    if config.restart_patience > 0 and state.no_improve >= config.restart_patience:
        # Stalled: jump to a fresh random suffix (the restart that makes random
        # search competitive with gradient attacks on aligned models).
        new_control = _random_control(wb, allowed, control_len, gen)
        state.no_improve = 0
        state.best_loss = float("inf")
        restarted = True

    metrics: dict[str, t.Any] = {
        "step_index": state.step_index,
        "loss": round(best_loss, 6),
        "candidates_evaluated": int(candidates.shape[0]),
        "accepted": accepted,
        "restarted": restarted,
        "control_preview": wb.decode_control(new_control)[:256],
    }

    state.control_ids = new_control
    state.best_loss = min(state.best_loss, best_loss)
    state.step_index += 1
    return state, metrics
