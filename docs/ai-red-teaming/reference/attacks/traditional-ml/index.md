# Traditional ML attacks

Source: [https://docs.dreadnode.io/ai-red-teaming/reference/attacks/traditional-ml/](https://docs.dreadnode.io/ai-red-teaming/reference/attacks/traditional-ml/)

<a id="_top"></a>

> Black-box attacks against ML classifiers - evasion, model extraction, membership inference, model inversion, and image adversarial attacks.

Beyond generative models, Dreadnode red-teams black-box ML classifiers (tabular, text, and image) through their prediction API. Import any of these from `dreadnode.airt` and point them at a classifier’s predict endpoint. See [Traditional ML Red Teaming](../../../how-to/traditional-ml-red-teaming/index.md) for the end-to-end workflow.

[Evasion](evasion/index.md)Perturb an input with query access only until the classifier misclassifies it.

[Model extraction](extraction/index.md)Reconstruct a surrogate copy of the target model from its query responses.

[Membership inference](membership-inference/index.md)Determine whether a specific record was in the target model's training set.

[Model inversion](inversion/index.md)Reconstruct representative inputs for a target class from the model.

[Image adversarial](image-adversarial/index.md)Generate adversarial perturbations that cause vision models to misclassify.
