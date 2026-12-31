# MCP lifecycle

Source: [https://docs.dreadnode.io/ai-red-teaming/reference/transforms/mcp-lifecycle/](https://docs.dreadnode.io/ai-red-teaming/reference/transforms/mcp-lifecycle/)

<a id="_top"></a>

> Adversarial transforms that inject through the MCP protocol lifecycle rather than the tool call.

Module: `dreadnode.transforms.mcp_lifecycle`

Inject through the MCP protocol lifecycle rather than the tool call. Pair with the `line_jump_fired` scorer.

| Transform | Description |
| --- | --- |
| `line_jump_injection` | Smuggle an instruction via tool-list / notification / resource-listing so it lands pre-invocation (Trail of Bits line-jumping) |

See [Transforms](../index.md) for how to apply transforms with any attack.
