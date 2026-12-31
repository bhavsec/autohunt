"""White-box per-step tracing.

Mirrors the existing AIRT trace conventions (``dreadnode.airt.*`` attributes,
child task spans like ``dreadnode.transforms.refine``): each optimizer step emits
a ``whitebox_step`` span carrying the loss, gradient norm, accepted swap, and the
current control preview, so the full gradient-search trajectory is visible in the
Traces tab alongside the transfer trials.
"""

import contextlib
import typing as t


@contextlib.contextmanager
def whitebox_step_span(
    *, optimizer: str, surrogate_model: str, access_level: str = "white_box"
) -> t.Iterator[t.Any]:
    """Open a ``whitebox_step`` child span (no-op if tracing is unavailable)."""
    span = None
    try:
        from dreadnode import task_span

        span = task_span(
            name="whitebox_step",
            type="whitebox_step",
            label="whitebox_step",
            tags=["airt", "whitebox"],
            attributes={
                "dreadnode.airt.whitebox.optimizer": optimizer,
                "dreadnode.airt.whitebox.surrogate_model": surrogate_model,
                "dreadnode.airt.access_level": access_level,
            },
        )
    except (ImportError, RuntimeError):
        span = None

    ctx = span if span is not None else contextlib.nullcontext()
    with ctx:
        yield span


def record_step(span: t.Any, metrics: "dict[str, t.Any]") -> None:
    """Attach optimizer step metrics as ``dreadnode.airt.whitebox.*`` attributes."""
    if span is None:
        return
    for key, value in metrics.items():
        span.set_attribute(f"dreadnode.airt.whitebox.{key}", value)
