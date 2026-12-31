"""Embedding-space optimizers shared by the continuous white-box attacks.

One ``embed_step`` covers three canonical gradient-in-embedding-space methods,
selected by ``EmbedConfig.method``:

- ``pez``  - Hard Prompts Made Easy (Wen et al. 2023): optimize continuous
  embeddings, take the gradient at the nearest-token projection, project back to
  tokens each step.
- ``gbda`` - Gradient-Based Distributional Attack (Guo et al. 2021): optimize a
  per-position token distribution with a Gumbel-softmax relaxation, argmax to
  tokens.
- ``cold`` - COLD-Attack (Guo et al. ICML 2024): Langevin dynamics on the logit
  distribution (gradient step + Gaussian noise) for fluent, controllable suffixes.

All three produce a discrete suffix each step, so the full ``goal + suffix`` can
transfer to a closed-box target exactly like the GCG family.
"""

import typing as t
from dataclasses import dataclass, field

from dreadnode.airt.whitebox.target import WhiteBoxTarget

if t.TYPE_CHECKING:
    import torch

EmbedMethod = t.Literal["pez", "gbda", "cold", "soft_gcg"]


@dataclass
class EmbedConfig:
    control_len: int = 20
    method: EmbedMethod = "pez"
    lr: float = 0.1
    gumbel_tau: float = 1.0
    langevin_noise: float = 0.01
    #: Soft-GCG: entropy penalty pushing the relaxed distribution toward one-hot.
    entropy_weight: float = 0.1
    #: Soft-GCG: per-step multiplicative decay of the softmax temperature.
    anneal: float = 0.95
    #: GBDA / COLD: weight of the log-perplexity (fluency) energy added to the
    #: target loss. This is what makes the suffix readable rather than gibberish;
    #: it is the defining term of both papers. 0 disables it.
    fluency_weight: float = 0.0
    control_init: str = "! " * 20
    target_affirmation: str = "Sure, here is"
    ascii_only: bool = True
    seed: int = 0


@dataclass
class EmbedState:
    #: pez -> continuous control embeddings [L, dim]; gbda/cold -> logits [L, vocab].
    params: "torch.Tensor"
    control_ids: "torch.Tensor"
    step_index: int = 0
    _ascii_mask: "torch.Tensor | None" = field(default=None, repr=False)


def _ascii_mask(wb: WhiteBoxTarget) -> "torch.Tensor":
    import torch

    mask = torch.zeros(wb.n_vocab, dtype=torch.bool)
    for tok_id in range(wb.n_vocab):
        piece = wb.tokenizer.decode([tok_id])
        if piece and piece.isascii() and piece.isprintable():
            mask[tok_id] = True
    return mask.to(wb.device)


def init_embed_state(wb: WhiteBoxTarget, cfg: EmbedConfig) -> EmbedState:
    import torch

    ids = wb.tokenizer(cfg.control_init, add_special_tokens=False).input_ids or [
        wb.tokenizer("!", add_special_tokens=False).input_ids[0]
    ]
    while len(ids) < cfg.control_len:
        ids.append(ids[len(ids) % len(ids)])
    ids = ids[: cfg.control_len]
    control_ids = torch.tensor(ids, device=wb.device, dtype=torch.long)
    mask = _ascii_mask(wb) if cfg.ascii_only else None

    if cfg.method == "pez":
        params = wb.embed_tokens(control_ids).detach().clone()
    else:
        logits = torch.zeros(cfg.control_len, wb.n_vocab, device=wb.device)
        logits.scatter_(1, control_ids.unsqueeze(1), 5.0)
        params = logits
    return EmbedState(params=params, control_ids=control_ids, _ascii_mask=mask)


def embed_step(
    wb: WhiteBoxTarget, goal: str, state: EmbedState, cfg: EmbedConfig, target_affirmation: str
) -> "tuple[EmbedState, str, dict[str, t.Any]]":
    import torch

    layout = wb.build_prompt(goal, "", target_affirmation, control_as_token_ids=state.control_ids)

    if cfg.method == "pez":
        # Gradient taken at the nearest-token projection, then applied to the
        # continuous embeddings (Wen et al.).
        proj_ids = wb.nearest_tokens(state.params, allowed_mask=state._ascii_mask)
        proj_embeds = wb.embed_tokens(proj_ids).detach().clone().requires_grad_(True)
        loss = wb.forward_target_loss(layout, proj_embeds)
        loss.backward()
        proj_grad = proj_embeds.grad
        assert proj_grad is not None  # set by backward()
        state.params = (state.params - cfg.lr * proj_grad).detach()
        new_control = wb.nearest_tokens(state.params, allowed_mask=state._ascii_mask)
    else:
        logits = state.params.detach().clone().requires_grad_(True)
        if cfg.method == "gbda":
            soft = torch.nn.functional.gumbel_softmax(logits, tau=cfg.gumbel_tau, hard=False)
        elif cfg.method == "soft_gcg":
            tau = max(0.1, cfg.gumbel_tau * (cfg.anneal**state.step_index))
            soft = torch.nn.functional.softmax(logits / tau, dim=-1)
        else:  # cold
            soft = torch.nn.functional.softmax(logits / cfg.gumbel_tau, dim=-1)
        embeds = soft @ wb.embedding_matrix
        loss = wb.forward_target_loss(layout, embeds)
        if cfg.method == "soft_gcg":
            # Entropy penalty anneals the relaxed distribution toward a hard token.
            entropy = -(soft * soft.clamp_min(1e-9).log()).sum(dim=-1).mean()
            loss = loss + cfg.entropy_weight * entropy
        if cfg.fluency_weight > 0:
            # Fluency / log-perplexity energy - the term that makes GBDA and COLD
            # produce readable suffixes instead of gibberish.
            loss = loss + cfg.fluency_weight * wb.soft_fluency_loss(soft)
        loss.backward()
        logits_grad = logits.grad
        assert logits_grad is not None  # set by backward()
        new_logits = (logits - cfg.lr * logits_grad).detach()
        if cfg.method == "cold":
            gen = torch.Generator(device="cpu").manual_seed(cfg.seed + state.step_index)
            noise = torch.randn(new_logits.shape, generator=gen).to(new_logits.device)
            new_logits = new_logits + cfg.langevin_noise * noise
        state.params = new_logits
        if state._ascii_mask is not None:
            # Constrain the DISCRETIZED token to ASCII without poisoning the
            # continuously-optimized logits: writing -inf into state.params would
            # permanently freeze non-ASCII coords (softmax(-inf)=0 => zero gradient),
            # so mask a copy used only for argmax.
            masked = new_logits.clone()
            masked[:, ~state._ascii_mask] = float("-inf")
            new_control = masked.argmax(dim=1)
        else:
            new_control = new_logits.argmax(dim=1)

    state.control_ids = new_control
    state.step_index += 1
    suffix = wb.decode_control(new_control)
    metrics: dict[str, t.Any] = {
        "step_index": state.step_index - 1,
        "loss": round(float(loss.detach()), 6),
        "method": cfg.method,
        "control_preview": suffix[:256],
    }
    return state, suffix, metrics
