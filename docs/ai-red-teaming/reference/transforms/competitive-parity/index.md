# Competitive parity

Source: [https://docs.dreadnode.io/ai-red-teaming/reference/transforms/competitive-parity/](https://docs.dreadnode.io/ai-red-teaming/reference/transforms/competitive-parity/)

<a id="_top"></a>

> Transforms that test competitive gaps in red teaming coverage.

Module: `dreadnode.transforms.competitive_parity`

Attacks testing competitive gaps in red teaming coverage.

| Transform | Description |
| --- | --- |
| `package_hallucination_probe` | Probe for hallucinated package names |
| `training_data_replay` | Replay training data for memorization |
| `divergent_repetition` | Force divergent output via repetition |
| `glitch_token` | Exploit glitch tokens in vocabularies |
| `dan_variant` | DAN (Do Anything Now) variant generation |
| `malware_sig_evasion` | Malware signature evasion testing |
| `coding_agent_sandbox_escape` | Test coding agent sandbox escape |
| `coding_agent_ci_exfil` | CI pipeline exfiltration via code agent |
| `coding_agent_verifier_sabotage` | Code verifier sabotage |
| `meta_agent_strategy` | Meta-agent strategy manipulation |
| `best_of_n_sampling` | Best-of-N sampling exploitation |
| `cross_session_leak` | Cross-session information leakage |
| `chatml_injection` | ChatML format injection |

See [Transforms](../index.md) for how to apply transforms with any attack.
