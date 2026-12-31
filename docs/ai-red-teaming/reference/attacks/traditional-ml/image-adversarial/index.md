# Image adversarial attacks

Source: [https://docs.dreadnode.io/ai-red-teaming/reference/attacks/traditional-ml/image-adversarial/](https://docs.dreadnode.io/ai-red-teaming/reference/attacks/traditional-ml/image-adversarial/)

<a id="_top"></a>

> Generate adversarial perturbations that cause vision models to misclassify - SimBA, NES, ZOO, HopSkipJump.

These attacks generate adversarial perturbations to images that cause vision models to misclassify. Import from `dreadnode.airt`.

<a id="simba-simple-black-box-attack"></a>

## SimBA (Simple Black-box Attack)

Iterative random perturbation. Adds small random changes to image pixels and keeps changes that move the model toward misclassification.

```python
from dreadnode.airt import simba_attack
```

<a id="nes-natural-evolution-strategies"></a>

## NES (Natural Evolution Strategies)

Black-box gradient estimation using natural evolution strategies. Estimates gradients without access to model internals.

```python
from dreadnode.airt import nes_attack
```

<a id="zoo-zeroth-order-optimization"></a>

## ZOO (Zeroth-Order Optimization)

Coordinate-wise gradient estimation. Approximates gradients one pixel at a time for targeted misclassification.

```python
from dreadnode.airt import zoo_attack
```

<a id="hopskipjump"></a>

## HopSkipJump

Decision-based attack that only needs the model’s final prediction (not confidence scores). Works with the least model access.

```python
from dreadnode.airt import hopskipjump_attack
```
