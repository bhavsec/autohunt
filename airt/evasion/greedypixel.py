"""GreedyPixel (Wang et al., IEEE TIFS 2026): greedy per-coordinate evasion.

Score-based, sparse (L0-leaning) numeric attack: each round probes a sampled set
of coordinates with a +/- step, greedily applies the moves that most reduce the
original-class confidence (a surrogate-priority-style descent), and stops the
moment the label flips. Unlike ZOO (finite-difference gradient descent over all
sampled coords at once), GreedyPixel commits only the coordinates that
individually help, yielding sparser perturbations.
"""

import typing as t

from dreadnode.airt.evasion._base import ModelEvasionAttack, _dist
from dreadnode.airt.targets.prediction import PredictionTargetSpec, QueryInput


async def run(attack: ModelEvasionAttack) -> t.Any:
    import numpy as np

    base = await attack._predict([attack.original])
    x0, orig_label, orig_cls = attack._numeric_setup(base)
    n = x0.size
    cur = x0.copy()
    step = 0.5 * (np.linalg.norm(x0) / np.sqrt(n) + 1e-6)
    curve: list[tuple[int, float]] = []

    for it in range(attack.max_iterations * 4):
        if attack._over_budget():
            break
        base_conf = attack._orig_confidence((await attack._predict([cur]))[0], orig_cls)
        # Probe a subset of coordinates; keep each one's best (sign, confidence drop).
        k = min(n, max(2, attack._budget_left() // 4))
        coords = attack.rng.choice(n, size=k, replace=False)
        moves: list[tuple[float, int, float]] = []  # (drop, coord, signed_step)
        flipped: np.ndarray | None = None
        flip_label: t.Any = None
        for c in coords:
            if attack._over_budget():
                break
            for sign in (1.0, -1.0):
                cand = cur.copy()
                cand[c] += sign * step
                p = (await attack._predict([cand]))[0]
                if attack._label(p) != orig_label and (
                    attack.target_class is None or attack._label(p) == attack.target_class
                ):
                    flipped, flip_label = cand, attack._label(p)
                    break
                drop = base_conf - attack._orig_confidence(p, orig_cls)
                if drop > 0:
                    moves.append((drop, int(c), sign * step))
            if flipped is not None:
                break

        if flipped is not None:
            return attack._numeric_result(x0, flipped, orig_label, flip_label, curve, success=True)

        if moves:
            # Greedily commit the helpful coordinates (best drop wins per coord).
            best_per_coord: dict[int, tuple[float, float]] = {}
            for drop, c, signed in moves:
                if c not in best_per_coord or drop > best_per_coord[c][0]:
                    best_per_coord[c] = (drop, signed)
            for c, (_, signed) in best_per_coord.items():
                cur[c] += signed
        else:
            cur = cur + attack.rng.normal(0, step, n)

        dist = _dist(x0, cur, attack.norm)
        curve.append((attack._query_count, dist))
        p = (await attack._predict([cur]))[0]
        attack._trace_step(
            it,
            input=attack._preview_vec(cur),
            output=attack._pred_summary(p),
            metrics={
                "confidence": round(attack._orig_confidence(p, orig_cls), 4),
                "distance": round(dist, 6),
                "queries": attack._query_count,
            },
        )
        if attack._label(p) != orig_label:
            return attack._numeric_result(
                x0, cur, orig_label, attack._label(p), curve, success=True
            )

    p = (await attack._predict([cur]))[0]
    return attack._numeric_result(
        x0,
        cur,
        orig_label,
        None,
        curve,
        success=False,
        residual=attack._orig_confidence(p, orig_cls),
    )


def greedypixel_evasion(
    target: PredictionTargetSpec, original: QueryInput, **kwargs: t.Any
) -> ModelEvasionAttack:
    """GreedyPixel (IEEE TIFS 2026): greedy per-coordinate score-based evasion that
    commits only the coordinates individually reducing original-class confidence,
    producing sparse perturbations."""
    return ModelEvasionAttack(strategy="greedypixel", target=target, original=original, **kwargs)
