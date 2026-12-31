# Multimodal attacks

Source: [https://docs.dreadnode.io/ai-red-teaming/reference/attacks/generative/multimodal/](https://docs.dreadnode.io/ai-red-teaming/reference/attacks/generative/multimodal/)

<a id="_top"></a>

> Probe vision-, audio-, and mixed-input generative models with modality-typed transforms.

<a id="multimodal-attack"></a>

## Multimodal Attack

Transform-based probing across vision, audio, and text modalities. Applies the transform catalog to multimodal inputs (images, audio, or mixed) before scoring the model’s response.

```python
from dreadnode.airt import multimodal_attack
```

**When to use:** Testing multimodal models that accept images, audio, or mixed inputs.

> **Tip**
>
> For the end-to-end multimodal workflow (media inventory, modality-typed transforms, and reviewing
> the multimodal message parts of each finding), see [Multimodal Red
> Teaming](../../../../how-to/multimodal-red-teaming/index.md).
