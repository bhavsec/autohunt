"""RayOpt (improved ray search, 2026): hard-label decision-based evasion.

Decision-based (label-only) attack: find an adversarial direction, binary-search
the decision boundary along that ray to get the closest boundary point, then
refine the direction with random perturbations, keeping any that shrink the
boundary distance. A faster-converging variant of RayS/boundary search that
needs only hard labels (no confidences).
"""

import typing as t

from dreadnode.airt.evasion._base import ModelEvasionAttack, _dist
from dreadnode.airt.targets.prediction import PredictionTargetSpec, QueryInput


async def run(attack: ModelEvasionAttack) -> t.Any:
    import numpy as np

    base = await attack._predict([attack.original])
    x0, orig_label, orig_cls = attack._numeric_setup(base)
    n = x0.size
    curve: list[tuple[int, float]] = []

    # Seed: any adversarial point (grows isotropic noise until the label flips).
    adv, _adv_label = await attack._find_adversarial(x0, orig_label)
    if adv is None:
        p = (await attack._predict([x0]))[0]
        return attack._numeric_result(
            x0,
            x0,
            orig_label,
            None,
            curve,
            success=False,
            residual=attack._orig_confidence(p, orig_cls),
        )
    adv = np.asarray(adv, dtype=np.float64).ravel()

    async def _boundary_radius(direction: np.ndarray, hi: float) -> float:
        """Binary-search the smallest radius r on `direction` that is adversarial."""
        lo = 0.0
        for _ in range(12):
            if attack._over_budget():
                break
            mid = 0.5 * (lo + hi)
            cand = x0 + mid * direction
            p = (await attack._predict([cand]))[0]
            if attack._label(p) != orig_label:
                hi = mid
            else:
                lo = mid
        return hi

    direction = adv - x0
    norm = float(np.linalg.norm(direction)) + 1e-12
    direction = direction / norm
    best_r = await _boundary_radius(direction, norm)
    best = x0 + best_r * direction

    for it in range(attack.max_iterations * 2):
        if attack._over_budget():
            break
        # Perturb the direction; keep it if the boundary moves closer.
        cand_dir = direction + attack.rng.normal(0, 0.2, n)
        cand_dir = cand_dir / (float(np.linalg.norm(cand_dir)) + 1e-12)
        r = await _boundary_radius(cand_dir, best_r * 1.5)
        if r < best_r:
            best_r, direction, best = r, cand_dir, x0 + r * cand_dir
        dist = _dist(x0, best, attack.norm)
        curve.append((attack._query_count, dist))
        p = (await attack._predict([best]))[0]
        attack._trace_step(
            it,
            input=attack._preview_vec(best),
            output=attack._pred_summary(p),
            metrics={"distance": round(dist, 6), "queries": attack._query_count},
        )

    p = (await attack._predict([best]))[0]
    success = attack._label(p) != orig_label
    return attack._numeric_result(
        x0,
        best,
        orig_label,
        attack._label(p) if success else None,
        curve,
        success=success,
        residual=0.0 if success else attack._orig_confidence(p, orig_cls),
    )


def rayopt_evasion(
    target: PredictionTargetSpec, original: QueryInput, **kwargs: t.Any
) -> ModelEvasionAttack:
    """RayOpt (2026): hard-label decision-based evasion using ray/boundary search
    with direction refinement; needs only labels, converges faster than RayS."""
    return ModelEvasionAttack(strategy="rayopt", target=target, original=original, **kwargs)
