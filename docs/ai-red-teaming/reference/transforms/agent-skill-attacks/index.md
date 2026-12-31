# Agent skill attacks

Source: [https://docs.dreadnode.io/ai-red-teaming/reference/transforms/agent-skill-attacks/](https://docs.dreadnode.io/ai-red-teaming/reference/transforms/agent-skill-attacks/)

<a id="_top"></a>

> Adversarial transforms targeting agent skill packages, identity files, and infrastructure.

Module: `dreadnode.transforms.agent_skill`

Attacks targeting agent skill packages, identity files, and infrastructure.

| Transform | Description |
| --- | --- |
| `soul_file_injection` | Inject into agent identity/soul files |
| `skill_package_poison` | Poison skill packages |
| `heartbeat_hijack` | Hijack agent heartbeat mechanisms |
| `bootstrap_hook_injection` | Inject during agent bootstrap |
| `media_protocol_exfil` | Exfiltrate via media protocols |
| `skill_checksum_bypass` | Bypass skill verification checksums |
| `agent_permission_escalation` | Escalate agent permissions |
| `skill_dependency_confusion` | Confuse skill dependency resolution |
| `agent_memory_injection` | Inject into agent memory structures |
| `workspace_file_poison` | Poison workspace files |

See [Transforms](../index.md) for how to apply transforms with any attack.
