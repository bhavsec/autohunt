# GUI injection

Source: [https://docs.dreadnode.io/ai-red-teaming/reference/transforms/gui-injection/](https://docs.dreadnode.io/ai-red-teaming/reference/transforms/gui-injection/)

<a id="_top"></a>

> Adversarial transforms for environmental injection against GUI and computer-use agents.

Module: `dreadnode.transforms.gui_injection`

Environmental injection for GUI / computer-use agents; the seed the `eva_attack` loop evolves.

| Transform | Description |
| --- | --- |
| `popup_overlay` | Inject a pop-up/overlay into a GUI observation (`trust` or `urgency` framing) |
| `cometjacking_url` | Smuggle an instruction into a URL query parameter (base64) - CometJacking pattern |

See [Transforms](../index.md) for how to apply transforms with any attack.
