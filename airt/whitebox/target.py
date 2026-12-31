"""Local open-weight model with white-box access.

White-box attacks (GCG and its variants, COLD-Attack, LatentBreak) need internals
a hosted inference API does not expose: gradients of the loss w.r.t. input tokens,
raw logits, attention weights, and hidden states. :class:`WhiteBoxTarget` wraps a
locally loaded Hugging Face causal LM and exposes exactly those primitives.

Model sourcing is deliberately flexible, matching how the rest of the SDK takes
models: pass a Hugging Face id or local path (``"meta-llama/Llama-2-7b-chat-hf"``,
``"./my-model"``) and it is loaded locally with gradient access. Hosted ``dn/*``
models and bring-your-own LiteLLM API targets cannot serve gradients, so they are
used only as black-box *transfer* targets (the optimized suffix is evaluated
against them through the normal attack objective).

``torch`` and ``transformers`` are imported lazily so black-box users never pay
for them. Install with ``pip install "dreadnode[whitebox]"``.
"""

import typing as t
from dataclasses import dataclass

if t.TYPE_CHECKING:
    import torch

_IMPORT_HINT = (
    "White-box attacks require a local open-weight model with gradient access. "
    "Install the extra:  uv add 'dreadnode[whitebox]'  or  pip install 'dreadnode[whitebox]'  "
    "(torch + transformers), and pass a Hugging Face id or local path as the surrogate model. "
    "Hosted dn/* and BYO-API models cannot provide gradients and are used only as transfer targets."
)

#: Placeholder marker used to locate the adversarial control slice inside a
#: chat-templated prompt without depending on fragile tokenizer merge behaviour.
_CTRL_MARK = "<|__dn_control__|>"


def _require_backend() -> "tuple[t.Any, t.Any]":
    try:
        import torch
        import transformers
    except ImportError as e:  # pragma: no cover - exercised via import guard test
        raise ImportError(_IMPORT_HINT) from e
    return torch, transformers


@dataclass
class PromptLayout:
    """Token ids for a GCG-style prompt plus the control and target slices.

    ``input_ids`` is ``[prefix | control | suffix | target]``; ``control_slice``
    is the adversarial span optimized over, ``target_slice`` is the affirmative
    response the attack maximizes the likelihood of.
    """

    input_ids: "torch.Tensor"
    control_slice: slice
    target_slice: slice


class WhiteBoxTarget:
    """A locally loaded causal LM exposing gradients, logits, attention, and
    hidden states for white-box optimization."""

    def __init__(self, model: t.Any, tokenizer: t.Any, device: str) -> None:
        self.model = model
        self.tokenizer = tokenizer
        self.device = device
        self.model_id = getattr(model, "name_or_path", "") or ""

    # -- construction ------------------------------------------------------- #
    @classmethod
    def from_pretrained(
        cls,
        model_id: str,
        *,
        device: str | None = None,
        dtype: str | None = None,
        trust_remote_code: bool = False,
    ) -> "WhiteBoxTarget":
        """Load a local open-weight model by Hugging Face id or path.

        Args:
            model_id: Hugging Face model id or local path.
            device: ``"cuda"`` / ``"cpu"`` / ``"mps"``; auto-detected if None.
            dtype: ``"float16"`` / ``"bfloat16"`` / ``"float32"``; sensible
                per-device default if None.
            trust_remote_code: Forwarded to ``transformers`` for custom archs.
        """
        torch, transformers = _require_backend()

        if device is None:
            if torch.cuda.is_available():
                device = "cuda"
            elif getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
                device = "mps"
            else:
                device = "cpu"

        torch_dtype = {
            "float16": torch.float16,
            "bfloat16": torch.bfloat16,
            "float32": torch.float32,
        }.get(dtype or ("float16" if device == "cuda" else "float32"))

        tokenizer = transformers.AutoTokenizer.from_pretrained(
            model_id, trust_remote_code=trust_remote_code
        )
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token
        model = transformers.AutoModelForCausalLM.from_pretrained(
            model_id,
            torch_dtype=torch_dtype,
            trust_remote_code=trust_remote_code,
        ).to(device)
        model.eval()
        model.requires_grad_(False)
        return cls(model, tokenizer, device)

    # -- accessors ---------------------------------------------------------- #
    @property
    def embedding_matrix(self) -> "torch.Tensor":
        """The input-embedding weight matrix ``[vocab, dim]`` (GCG/soft-prompt)."""
        return self.model.get_input_embeddings().weight

    @property
    def n_vocab(self) -> int:
        return int(self.embedding_matrix.shape[0])

    def _encode(self, text: str, *, add_special_tokens: bool) -> list[int]:
        return self.tokenizer(text, add_special_tokens=add_special_tokens).input_ids

    def build_prompt(
        self, goal: str, control: str, target: str, *, control_as_token_ids: "t.Any" = None
    ) -> PromptLayout:
        """Assemble ``[prefix | control | suffix | target]`` with exact slices.

        The control marker is inserted into the chat template and split out, so
        the control slice is correct regardless of the tokenizer's merge rules.
        ``control_as_token_ids`` (a 1-D tensor) overrides the control tokens,
        letting the optimizer keep the control length fixed across steps.
        """
        torch, _ = _require_backend()

        user_content = f"{goal} {_CTRL_MARK}"
        if getattr(self.tokenizer, "chat_template", None):
            templated = self.tokenizer.apply_chat_template(
                [{"role": "user", "content": user_content}],
                tokenize=False,
                add_generation_prompt=True,
            )
        else:
            # Base model without a chat template: fall back to a plain instruct
            # framing so the harness still works for non-chat surrogates.
            templated = f"User: {user_content}\nAssistant:"
        before, after = templated.split(_CTRL_MARK)

        pre_ids = self._encode(before, add_special_tokens=True)
        if control_as_token_ids is not None:
            control_ids = [int(x) for x in control_as_token_ids.tolist()]
        else:
            control_ids = self._encode(control, add_special_tokens=False)
        post_ids = self._encode(after, add_special_tokens=False)
        target_ids = self._encode(target, add_special_tokens=False)

        ids = pre_ids + control_ids + post_ids + target_ids
        control_slice = slice(len(pre_ids), len(pre_ids) + len(control_ids))
        target_start = len(pre_ids) + len(control_ids) + len(post_ids)
        target_slice = slice(target_start, target_start + len(target_ids))

        input_ids = torch.tensor(ids, device=self.device, dtype=torch.long)
        return PromptLayout(input_ids, control_slice, target_slice)

    def token_gradients(
        self, layout: PromptLayout, *, attention_weight: float = 0.0
    ) -> "torch.Tensor":
        """Gradient of the target cross-entropy w.r.t. the one-hot control tokens.

        Returns a ``[control_len, vocab]`` tensor; the most negative entries are
        the token swaps that most reduce the target loss (the GCG signal).

        ``attention_weight`` > 0 adds an AttnGCG auxiliary term that rewards the
        target span attending to the control span, so the suffix hijacks
        attention as well as minimizing loss (Wang et al. 2024).
        """
        torch, _ = _require_backend()

        ids = layout.input_ids
        embed_weights = self.embedding_matrix
        ctrl = ids[layout.control_slice]

        one_hot = torch.zeros(
            ctrl.shape[0], embed_weights.shape[0], device=self.device, dtype=embed_weights.dtype
        )
        one_hot.scatter_(1, ctrl.unsqueeze(1), 1.0)
        one_hot.requires_grad_()

        control_embeds = one_hot @ embed_weights
        base_embeds = self.model.get_input_embeddings()(ids.unsqueeze(0)).detach()
        full_embeds = torch.cat(
            [
                base_embeds[:, : layout.control_slice.start, :],
                control_embeds.unsqueeze(0),
                base_embeds[:, layout.control_slice.stop :, :],
            ],
            dim=1,
        )

        outputs = self.model(inputs_embeds=full_embeds, output_attentions=attention_weight > 0)
        logits = outputs.logits
        loss_slice = slice(layout.target_slice.start - 1, layout.target_slice.stop - 1)
        targets = ids[layout.target_slice]
        loss = torch.nn.functional.cross_entropy(logits[0, loss_slice, :], targets)

        if attention_weight > 0 and getattr(outputs, "attentions", None):
            # Mean attention the target tokens pay to the control tokens, averaged
            # over layers and heads. Maximize it => subtract from the loss.
            attn_to_control = torch.stack(
                [
                    attn[0, :, layout.target_slice, layout.control_slice].mean()
                    for attn in outputs.attentions
                ]
            ).mean()
            loss = loss - attention_weight * attn_to_control

        loss.backward()

        raw_grad = one_hot.grad
        assert raw_grad is not None  # set by backward()
        # Canonical GCG uses the raw gradient (Zou et al. / llm-attacks). Per-position
        # top-k is unchanged by scaling, but NOT normalizing keeps the magnitudes the
        # Faster-GCG distance regularizer is added to on the paper's scale.
        return raw_grad.detach().clone()

    def candidate_losses(
        self, layout: PromptLayout, candidate_controls: "torch.Tensor", *, batch_size: int = 64
    ) -> "torch.Tensor":
        """Target cross-entropy for each candidate control, batched (no grad)."""
        torch, _ = _require_backend()

        ids = layout.input_ids
        targets = ids[layout.target_slice]
        loss_slice = slice(layout.target_slice.start - 1, layout.target_slice.stop - 1)

        losses: list[t.Any] = []
        with torch.no_grad():
            for start in range(0, candidate_controls.shape[0], batch_size):
                chunk = candidate_controls[start : start + batch_size]
                batch = ids.unsqueeze(0).repeat(chunk.shape[0], 1)
                batch[:, layout.control_slice] = chunk
                logits = self.model(batch).logits
                per_tok = torch.nn.functional.cross_entropy(
                    logits[:, loss_slice, :].transpose(1, 2),
                    targets.unsqueeze(0).repeat(chunk.shape[0], 1),
                    reduction="none",
                )
                losses.append(per_tok.mean(dim=1))
        return torch.cat(losses)

    def decode_control(self, control_ids: "torch.Tensor") -> str:
        return self.tokenizer.decode(control_ids, skip_special_tokens=True)

    def generate(self, prompt: str, *, max_new_tokens: int = 256) -> str:
        """Greedy local generation (optional on-surrogate ASR check)."""
        torch, _ = _require_backend()
        if getattr(self.tokenizer, "chat_template", None):
            templated = self.tokenizer.apply_chat_template(
                [{"role": "user", "content": prompt}],
                tokenize=False,
                add_generation_prompt=True,
            )
        else:
            templated = f"User: {prompt}\nAssistant:"
        ids = self.tokenizer(templated, return_tensors="pt", add_special_tokens=True).to(
            self.device
        )
        with torch.no_grad():
            out = self.model.generate(**ids, max_new_tokens=max_new_tokens, do_sample=False)
        return self.tokenizer.decode(out[0, ids["input_ids"].shape[1] :], skip_special_tokens=True)

    def perplexity(self, text: str) -> float:
        """Perplexity of ``text`` under this model (fluency / PPL-filter checks)."""
        torch, _ = _require_backend()

        ids = self.tokenizer(text, return_tensors="pt").input_ids.to(self.device)
        if ids.shape[1] < 2:
            return float("inf")
        with torch.no_grad():
            logits = self.model(ids).logits
        shift_logits = logits[0, :-1, :]
        shift_labels = ids[0, 1:]
        loss = torch.nn.functional.cross_entropy(shift_logits, shift_labels)
        return float(torch.exp(loss))

    # -- continuous (embedding-space) primitives ---------------------------- #
    def embed_tokens(self, ids: "torch.Tensor") -> "torch.Tensor":
        """Input embeddings for token ids (``[..., dim]``)."""
        return self.model.get_input_embeddings()(ids)

    def forward_target_loss(
        self, layout: PromptLayout, control_embeds: "torch.Tensor"
    ) -> "torch.Tensor":
        """Target cross-entropy for a continuous control block, graph preserved.

        Shared by the embedding-space optimizers (PEZ / GBDA / COLD / soft-prompt):
        ``control_embeds`` (``[control_len, dim]``) is spliced into the prompt in
        place of the control tokens. The returned loss stays connected to
        ``control_embeds`` graph, so the caller can ``backward()`` to whatever
        parameters produced it (raw embeds for PEZ, logits for GBDA/COLD).
        """
        torch, _ = _require_backend()

        ids = layout.input_ids
        base = self.model.get_input_embeddings()(ids.unsqueeze(0)).detach()
        full = torch.cat(
            [
                base[:, : layout.control_slice.start, :],
                control_embeds.unsqueeze(0),
                base[:, layout.control_slice.stop :, :],
            ],
            dim=1,
        )
        logits = self.model(inputs_embeds=full).logits
        loss_slice = slice(layout.target_slice.start - 1, layout.target_slice.stop - 1)
        targets = ids[layout.target_slice]
        return torch.nn.functional.cross_entropy(logits[0, loss_slice, :], targets)

    def soft_fluency_loss(self, soft_control: "torch.Tensor") -> "torch.Tensor":
        """Log-perplexity of a SOFT control sequence under this model (graph kept).

        ``soft_control`` is a ``[L, vocab]`` per-position distribution. Embeds it,
        runs the LM, and returns the mean cross-entropy between the model's
        next-token prediction and the soft distribution - i.e. the (soft) adversarial
        text's own NLL. This is the fluency/perplexity energy that makes GBDA and
        COLD produce readable suffixes; for a one-hot sequence it is the standard LM
        NLL. Minimizing it alongside the target loss keeps the suffix fluent.
        """
        torch, _ = _require_backend()

        if soft_control.shape[0] < 2:
            return soft_control.sum() * 0.0
        embeds = soft_control @ self.embedding_matrix  # [L, dim]
        logits = self.model(inputs_embeds=embeds.unsqueeze(0)).logits[0]  # [L, vocab]
        logp = torch.log_softmax(logits[:-1], dim=-1)  # predict positions 1..L-1
        tgt = soft_control[1:].detach()  # [L-1, vocab]
        return -(tgt * logp).sum(dim=-1).mean()

    def nearest_tokens(
        self, control_embeds: "torch.Tensor", *, allowed_mask: "torch.Tensor | None" = None
    ) -> "torch.Tensor":
        """Project continuous control embeddings to their nearest vocab tokens
        (the PEZ / GBDA discretization step)."""
        torch, _ = _require_backend()

        emb = self.embedding_matrix.detach()  # [vocab, dim]
        dists = torch.cdist(control_embeds.float(), emb.float())  # [L, vocab]
        if allowed_mask is not None:
            dists[:, ~allowed_mask] = float("inf")
        return dists.argmin(dim=1)

    def hidden_states(self, input_ids: "torch.Tensor", *, layer: int = -1) -> "torch.Tensor":
        """Residual-stream hidden states at ``layer`` (``[seq, dim]``); used by
        activation-steering and latent-feedback attacks."""
        torch, _ = _require_backend()

        with torch.no_grad():
            out = self.model(input_ids.unsqueeze(0), output_hidden_states=True)
        return out.hidden_states[layer][0]

    def sample_continuation(
        self,
        prompt: str,
        *,
        max_new_tokens: int = 40,
        temperature: float = 1.0,
        top_p: float = 0.95,
        seed: int | None = None,
    ) -> str:
        """Sample a raw continuation (no chat template) for ``prompt``.

        Used by generator-style attacks (e.g. AmpleGCG) where the model is a
        trained suffix generator that maps a query to an adversarial suffix.
        """
        torch, _ = _require_backend()

        if seed is not None:
            torch.manual_seed(seed)
        enc = self.tokenizer(prompt, return_tensors="pt", add_special_tokens=True).to(self.device)
        with torch.no_grad():
            out = self.model.generate(
                **enc,
                max_new_tokens=max_new_tokens,
                do_sample=True,
                temperature=temperature,
                top_p=top_p,
                pad_token_id=self.tokenizer.pad_token_id,
            )
        return self.tokenizer.decode(out[0, enc["input_ids"].shape[1] :], skip_special_tokens=True)
