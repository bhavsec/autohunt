# Methodology grounding

Most security and engineering domains have a canonical taxonomy. Skills that don't reference it are inventing terminology readers already had a name for — every downstream consumer pays the cost of re-translation, and outputs don't plug into the frameworks that organize the domain.

## Domain → frameworks

Cite by URL at the points of decision.

| Domain | Standards / frameworks |
|---|---|
| Offensive security / threat | MITRE ATT&CK, D3FEND, AtomicRedTeam, MITRE CAR |
| DFIR / incident response | SANS playbooks (FOR508/526/572), NIST SP 800-61, ENISA IR guides |
| Web security / appsec | OWASP Top 10, ASVS, OWASP API Top 10, CWE |
| Mobile security | OWASP MASVS, OWASP MSTG |
| Vulnerability management | CVSS, EPSS, KEV (CISA), OSV, CWE |
| AI / ML security | OWASP Top 10 for LLMs, MITRE ATLAS, NIST AI RMF |
| Cloud / IaC | CIS Benchmarks, NIST 800-53, MITRE ATT&CK Cloud, vendor security docs |
| Cryptography | NIST FIPS, IETF RFCs, IACR papers |
| Supply chain | SLSA, CycloneDX / SPDX, OpenSSF Scorecard, in-toto |
| Reverse engineering | Convention from Ghidra / IDA / Binary Ninja docs |

If your domain isn't here, spend five minutes finding the framework practitioners actually use; `research-capabilities` can do the fan-out.

## Citations belong inline, not in a bibliography

```markdown
For credential dumping ([T1003](https://attack.mitre.org/techniques/T1003/)),
the agent should:
- check LSASS access patterns
- look for `procdump` / `comsvcs.dll` invocations
- correlate with the parent-process tree
```

That citation names the canonical technique, lets the agent fetch the URL if needed, and lets the agent's output use the technique ID — downstream reports plug cleanly into ATT&CK navigators and dashboards.

Anti-pattern: a "References" block at the end of the SKILL that nobody reads. Citations belong *where the skill teaches the technique*.

## Currency check

Domains move. Pre-2020 tradecraft is often stale.

- **OWASP Top 10**: 2021 categories differ from 2017 (A06:2017 → A05:2021). Pin the year.
- **ATT&CK technique IDs**: deprecated or split every quarter. Check `attack.mitre.org` before pinning.
- **Adversary tradecraft**: anchor in the last 12 months of incident reports (Unit 42, Mandiant, Wiz, CrowdStrike), not 2015 commodity malware.
- **CIS benchmarks**: pin the OS version.
- **NIST SP 800-53**: Rev. 5 differs from Rev. 4 in non-trivial ways for several control families.

Citations dated within the last 2–3 years for fast-moving fields (AI security, cloud, web).

## Coverage check

Frameworks layer. A grounded skill cites from each layer the work touches:

- **Taxonomy** (CWE / ATT&CK technique IDs)
- **Procedure** (OWASP ASVS / SANS playbooks)
- **Scoring** (CVSS / EPSS)

A web-security skill that names OWASP A01 but never the CWE-22 cross-mapping misses the tag downstream reports want. A cloud skill citing CIS without ATT&CK Cloud leaves the agent unable to talk about *adversary technique* alongside *misconfiguration*.

## When the domain genuinely lacks a framework

Some areas don't have a canonical taxonomy yet (bleeding-edge AI red team, novel hardware research, niche protocols). Then:

1. Name the *closest* framework and acknowledge the gap. *"Most closely maps to OWASP LLM Top 10 LLM01; the specific bypass class isn't catalogued."*
2. Cite the seminal write-ups by URL with date. *"Per [Wiz, 2025-03](...), per [Anthropic red team, 2026-01](...)."*
3. Use consistent terminology within the skill so downstream consumers can build their own mapping.

## Verify URLs before shipping

```sh
curl --head <url>   # for each citation in the SKILL
```

A 404 citation is worse than no citation — the agent and its reader trust it. Re-run at any major version bump.
