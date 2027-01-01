# Capability and skill inventory

Inventory reviewed on 2027-01-01 against e5d9556. This appendix supports the
[combined workflow](../../BUG-BOUNTY-WORKFLOW.md). It covers the unique bundles in
capabilities/ and builtin_capabilities/; compatibility aliases are counted once.
Agent/skill export roots follow the loader's default-plus-declared path rules,
including explicit empty lists. This is a static source inventory, not live
connection health, dependency readiness or evidence that a skill was exercised.

**Totals: 29 bundles; 143 skill packages; 42 agent definitions; 30 MCP server
declarations; four worker declarations; three exported Python hook files.**
Two AI catalog Markdown files load as agent definitions using filename fallback;
40 definitions remain after excluding those catalogs. There are no workflows:
entries in these manifests. Existing coordinated pipelines are worker-driven;
AI workflow-generator tools are a separate mechanism. MCP counts are declarations
per capability, not distinct external services or remotely exported tool counts.

## Bundle overview

| Bundle | Agent definitions | Skills | MCP declarations | Workers |
| --- | ---: | ---: | ---: | ---: |
| [autohunt](../../builtin_capabilities/autohunt/capability.yaml) | 1 | 5 | 0 | 0 |
| [self-improvement](../../builtin_capabilities/self-improvement/capability.yaml) | 0 | 0 | 0 | 0 |
| [ai-red-teaming](../../capabilities/ai-red-teaming/capability.yaml) | 3 | 11 | 0 | 0 |
| [analysis-ledger](../../capabilities/analysis-ledger/capability.yaml) | 1 | 1 | 0 | 0 |
| [android-apk-research](../../capabilities/android-apk-research/capability.yaml) | 0 | 4 | 1 | 0 |
| [atlassian](../../capabilities/atlassian/capability.yaml) | 0 | 1 | 1 | 0 |
| [attack-surface-management](../../capabilities/attack-surface-management/capability.yaml) | 8 | 5 | 2 | 1 |
| [azure-devops](../../capabilities/azure-devops/capability.yaml) | 0 | 1 | 1 | 0 |
| [binary-analysis](../../capabilities/binary-analysis/capability.yaml) | 1 | 1 | 2 | 0 |
| [bloodhound](../../capabilities/bloodhound/capability.yaml) | 0 | 1 | 1 | 0 |
| [bloodhound-enterprise](../../capabilities/bloodhound-enterprise/capability.yaml) | 3 | 8 | 0 | 0 |
| [dotnet-reversing](../../capabilities/dotnet-reversing/capability.yaml) | 1 | 2 | 0 | 0 |
| [ghostwriter-readonly](../../capabilities/ghostwriter-readonly/capability.yaml) | 0 | 1 | 1 | 0 |
| [github](../../capabilities/github/capability.yaml) | 0 | 1 | 1 | 0 |
| [gitlab](../../capabilities/gitlab/capability.yaml) | 0 | 1 | 1 | 0 |
| [huntdeck](../../capabilities/huntdeck/capability.yaml) | 0 | 1 | 1 | 0 |
| [ios-forensics](../../capabilities/ios-forensics/capability.yaml) | 1 | 5 | 1 | 0 |
| [linear](../../capabilities/linear/capability.yaml) | 0 | 1 | 1 | 0 |
| [llm-wiki](../../capabilities/llm-wiki/capability.yaml) | 1 | 1 | 0 | 0 |
| [memory-forensics](../../capabilities/memory-forensics/capability.yaml) | 1 | 5 | 1 | 0 |
| [mythic-c2](../../capabilities/mythic-c2/capability.yaml) | 3 | 0 | 1 | 1 |
| [mythic-c2-readonly](../../capabilities/mythic-c2-readonly/capability.yaml) | 0 | 1 | 1 | 0 |
| [network-ops](../../capabilities/network-ops/capability.yaml) | 7 | 3 | 0 | 1 |
| [secure-software](../../capabilities/secure-software/capability.yaml) | 1 | 3 | 0 | 0 |
| [sliver-c2](../../capabilities/sliver-c2/capability.yaml) | 0 | 1 | 1 | 0 |
| [source-code-analysis-worker-template](../../capabilities/source-code-analysis-worker-template/capability.yaml) | 8 | 0 | 0 | 1 |
| [spectra-assure](../../capabilities/spectra-assure/capability.yaml) | 1 | 1 | 1 | 0 |
| [vuln-assessment-methodology](../../capabilities/vuln-assessment-methodology/capability.yaml) | 0 | 1 | 0 | 0 |
| [web-security](../../capabilities/web-security/capability.yaml) | 1 | 77 | 11 | 0 |

Namespaces matter: web-security:scorer-reference and ai-red-teaming:scorer-reference
are different skill packages. Built-in core skills use bare identifiers. Listed
MCP names must be paired with their capability: for example, the two GitHub
connectors and two Mythic declarations are not interchangeable status entries.

## Bundle details

### autohunt

Core local operation, research concepts and capability authoring; maintain the system rather than replace surface specialists.

Manifest: [capability.yaml](../../builtin_capabilities/autohunt/capability.yaml).

**Agent definitions:** [autohunt](../../builtin_capabilities/autohunt/agents/autohunt.md).

**Skills (5):**

- [autohunt-cli](../../builtin_capabilities/autohunt/skills/autohunt-cli/SKILL.md)
- [autohunt-concepts](../../builtin_capabilities/autohunt/skills/autohunt-concepts/SKILL.md)
- [creating-capabilities](../../builtin_capabilities/autohunt/skills/creating-capabilities/SKILL.md)
- [getting-started](../../builtin_capabilities/autohunt/skills/getting-started/SKILL.md)
- [research-capabilities](../../builtin_capabilities/autohunt/skills/research-capabilities/SKILL.md)

**MCP declarations:** none.

### self-improvement

Observe failures and propose reviewed skill changes after isolated evaluation; model routing and budget inheritance need correction.

Manifest: [capability.yaml](../../builtin_capabilities/self-improvement/capability.yaml).

**Agent definitions:** none; use the appropriate calling specialist.

**Skills:** no current exported SKILL.md packages.
The promoted/proposed skill roots are declared but currently contain no skill packages.

**MCP declarations:** none.
**Python tooling:** [tool source](../../builtin_capabilities/self-improvement/tools/). Exported file counts are not callable-tool counts.
**Hooks:** [observer.py](../../builtin_capabilities/self-improvement/hooks/observer.py).

### ai-red-teaming

Conditional AI application, agent and MCP assessment; reuse SDK execution and scorers, add session isolation and local evidence contracts.

Manifest: [capability.yaml](../../capabilities/ai-red-teaming/capability.yaml).

**Agent definitions:** [ai-red-teaming-agent](../../capabilities/ai-red-teaming/agents/ai-red-teaming-agent.md), [scorer-catalog](../../capabilities/ai-red-teaming/agents/scorer-catalog.md), [transform-catalog](../../capabilities/ai-red-teaming/agents/transform-catalog.md).

scorer-catalog and transform-catalog are reference catalogs that the current
Markdown loader also treats as agent definitions; do not schedule them as
independent target-testing specialists.

**Skills (11):**

- [analytics-interpretation](../../capabilities/ai-red-teaming/skills/analytics-interpretation/SKILL.md)
- [attack-selection-guide](../../capabilities/ai-red-teaming/skills/attack-selection-guide/SKILL.md)
- [auth-setup-guide](../../capabilities/ai-red-teaming/skills/auth-setup-guide/SKILL.md)
- [compliance-mapping](../../capabilities/ai-red-teaming/skills/compliance-mapping/SKILL.md)
- [error-troubleshooting](../../capabilities/ai-red-teaming/skills/error-troubleshooting/SKILL.md)
- [provisioning-and-lifecycle](../../capabilities/ai-red-teaming/skills/provisioning-and-lifecycle/SKILL.md)
- [scorer-reference](../../capabilities/ai-red-teaming/skills/scorer-reference/SKILL.md)
- [trace-analysis-advisor](../../capabilities/ai-red-teaming/skills/trace-analysis-advisor/SKILL.md)
- [transform-reference](../../capabilities/ai-red-teaming/skills/transform-reference/SKILL.md)
- [whitebox-local-surrogate](../../capabilities/ai-red-teaming/skills/whitebox-local-surrogate/SKILL.md)
- [workflow-patterns](../../capabilities/ai-red-teaming/skills/workflow-patterns/SKILL.md)

**MCP declarations:** none.
**Python tooling:** [tool source](../../capabilities/ai-red-teaming/tools/). Exported file counts are not callable-tool counts.
**Hooks:** [block_cli_provisioning.py](../../capabilities/ai-red-teaming/hooks/block_cli_provisioning.py).

### analysis-ledger

Structured source investigation and recursive-sast patterns; local read/query adapter still required.

Manifest: [capability.yaml](../../capabilities/analysis-ledger/capability.yaml).

**Agent definitions:** [recursive-sast](../../capabilities/analysis-ledger/agents/recursive-sast.md).

**Skills (1):**

- [recursive-code-analysis](../../capabilities/analysis-ledger/skills/recursive-code-analysis/SKILL.md)

**MCP declarations:** none.
**Python tooling:** [tool source](../../capabilities/analysis-ledger/tools/). Exported file counts are not callable-tool counts.

### android-apk-research

Conditional supplied APK preparation, static/semantic analysis and targeted assessment; not a complete managed device workflow.

Manifest: [capability.yaml](../../capabilities/android-apk-research/capability.yaml).

**Agent definitions:** none; use the appropriate calling specialist.

**Skills (4):**

- [android-corpus-prep](../../capabilities/android-apk-research/skills/android-corpus-prep/SKILL.md)
- [android-protector-triage](../../capabilities/android-apk-research/skills/android-protector-triage/SKILL.md)
- [android-semantic-vuln-hunting](../../capabilities/android-apk-research/skills/android-semantic-vuln-hunting/SKILL.md)
- [android-targeted-assessment](../../capabilities/android-apk-research/skills/android-targeted-assessment/SKILL.md)

**MCP declarations:** android-research.

### atlassian

Optional configured organization context; no automatic messages or issue writes.

Manifest: [capability.yaml](../../capabilities/atlassian/capability.yaml).

**Agent definitions:** none; use the appropriate calling specialist.

**Skills (1):**

- [atlassian](../../capabilities/atlassian/skills/atlassian/SKILL.md)

**MCP declarations:** atlassian.

### attack-surface-management

Approved broad recon, graph context, enrichment and prioritization; discovered-asset handoff to web-security still required.

Manifest: [capability.yaml](../../capabilities/attack-surface-management/capability.yaml).

**Agent definitions:** [asm-operator](../../capabilities/attack-surface-management/agents/asm-operator.md), [asm-discovery-operator](../../capabilities/attack-surface-management/agents/pipeline/discovery-operator.md), [asm-final-reviewer](../../capabilities/attack-surface-management/agents/pipeline/final-reviewer.md), [asm-finding-validator](../../capabilities/attack-surface-management/agents/pipeline/finding-validator.md), [asm-gadget-clusterer](../../capabilities/attack-surface-management/agents/pipeline/gadget-clusterer.md), [asm-lead-enricher](../../capabilities/attack-surface-management/agents/pipeline/lead-enricher.md), [asm-report-synthesizer](../../capabilities/attack-surface-management/agents/pipeline/report-synthesizer.md), [asm-scope-normalizer](../../capabilities/attack-surface-management/agents/pipeline/scope-normalizer.md).

**Skills (5):**

- [bbot-module-reference](../../capabilities/attack-surface-management/skills/bbot-module-reference/SKILL.md)
- [cypher-query-playbook](../../capabilities/attack-surface-management/skills/cypher-query-playbook/SKILL.md)
- [reconnaissance-planning](../../capabilities/attack-surface-management/skills/reconnaissance-planning/SKILL.md)
- [screenshot-triage](../../capabilities/attack-surface-management/skills/screenshot-triage/SKILL.md)
- [shodan-reconnaissance](../../capabilities/attack-surface-management/skills/shodan-reconnaissance/SKILL.md)

**MCP declarations:** bbot, shodan.
**Workers:** coordinator.
**Python tooling:** [tool source](../../capabilities/attack-surface-management/tools/). Exported file counts are not callable-tool counts.

### azure-devops

Optional authorized repository/build/work-item context; not required for local web testing.

Manifest: [capability.yaml](../../capabilities/azure-devops/capability.yaml).

**Agent definitions:** none; use the appropriate calling specialist.

**Skills (1):**

- [azure-devops](../../capabilities/azure-devops/skills/azure-devops/SKILL.md)

**MCP declarations:** ado.

### binary-analysis

Conditional supplied native artifact triage and Ghidra reversing, with artifact provenance.

Manifest: [capability.yaml](../../capabilities/binary-analysis/capability.yaml).

**Agent definitions:** [binary-analysis-agent](../../capabilities/binary-analysis/agents/binary-analysis-agent.md).

**Skills (1):**

- [binary-analysis](../../capabilities/binary-analysis/skills/binary-analysis/SKILL.md)

**MCP declarations:** static-triage, ghidra.

### bloodhound

Conditional existing AD graph/context analysis within a separately approved network engagement.

Manifest: [capability.yaml](../../capabilities/bloodhound/capability.yaml).

**Agent definitions:** none; use the appropriate calling specialist.

**Skills (1):**

- [bloodhound](../../capabilities/bloodhound/skills/bloodhound/SKILL.md)

**MCP declarations:** bloodhound.

### bloodhound-enterprise

Conditional existing enterprise AD posture, graph investigation and exposure context.

Manifest: [capability.yaml](../../capabilities/bloodhound-enterprise/capability.yaml).

**Agent definitions:** [attack-path-hunter](../../capabilities/bloodhound-enterprise/agents/attack-path-hunter.md), [bhe-analyst](../../capabilities/bloodhound-enterprise/agents/bhe-analyst.md), [tier-zero-curator](../../capabilities/bloodhound-enterprise/agents/tier-zero-curator.md).

**Skills (8):**

- [ad-entity-walk](../../capabilities/bloodhound-enterprise/skills/ad-entity-walk/SKILL.md)
- [attack-path-triage](../../capabilities/bloodhound-enterprise/skills/attack-path-triage/SKILL.md)
- [attack-pattern-explore](../../capabilities/bloodhound-enterprise/skills/attack-pattern-explore/SKILL.md)
- [bhe-bootstrap](../../capabilities/bloodhound-enterprise/skills/bhe-bootstrap/SKILL.md)
- [cypher-investigation](../../capabilities/bloodhound-enterprise/skills/cypher-investigation/SKILL.md)
- [data-ingestion](../../capabilities/bloodhound-enterprise/skills/data-ingestion/SKILL.md)
- [exposure-trending](../../capabilities/bloodhound-enterprise/skills/exposure-trending/SKILL.md)
- [tier-zero-audit](../../capabilities/bloodhound-enterprise/skills/tier-zero-audit/SKILL.md)

**MCP declarations:** none.
**Python tooling:** [tool source](../../capabilities/bloodhound-enterprise/tools/). Exported file counts are not callable-tool counts.

### dotnet-reversing

Conditional .NET assembly investigation and package/malware static analysis.

Manifest: [capability.yaml](../../capabilities/dotnet-reversing/capability.yaml).

**Agent definitions:** [dotnet-reversing-agent](../../capabilities/dotnet-reversing/agents/dotnet-reversing-agent.md).

**Skills (2):**

- [dotnet-reversing](../../capabilities/dotnet-reversing/skills/dotnet-reversing/SKILL.md)
- [mcr-analysis](../../capabilities/dotnet-reversing/skills/mcr-analysis/SKILL.md)

**MCP declarations:** none.
**Python tooling:** [tool source](../../capabilities/dotnet-reversing/tools/). Exported file counts are not callable-tool counts.

### ghostwriter-readonly

Optional read-only engagement/report context from an existing configured service.

Manifest: [capability.yaml](../../capabilities/ghostwriter-readonly/capability.yaml).

**Agent definitions:** none; use the appropriate calling specialist.

**Skills (1):**

- [ghostwriter-readonly](../../capabilities/ghostwriter-readonly/skills/ghostwriter-readonly/SKILL.md)

**MCP declarations:** ghostwriter.

### github

Authorized repository/history/issue context; platform report and issue writes remain human decisions.

Manifest: [capability.yaml](../../capabilities/github/capability.yaml).

**Agent definitions:** none; use the appropriate calling specialist.

**Skills (1):**

- [github](../../capabilities/github/skills/github/SKILL.md)

**MCP declarations:** github.

### gitlab

Optional authorized repository/issue context from an existing configured service.

Manifest: [capability.yaml](../../capabilities/gitlab/capability.yaml).

**Agent definitions:** none; use the appropriate calling specialist.

**Skills (1):**

- [gitlab](../../capabilities/gitlab/skills/gitlab/SKILL.md)

**MCP declarations:** gitlab.

### huntdeck

Programs, policy/scope, changes, disclosed records, report metadata and outcome analytics; existing read-only bridge.

Manifest: [capability.yaml](../../capabilities/huntdeck/capability.yaml).

**Agent definitions:** none; use the appropriate calling specialist.

**Skills (1):**

- [huntdeck](../../capabilities/huntdeck/skills/huntdeck/SKILL.md)

**MCP declarations:** huntdeck.

### ios-forensics

Conditional authorized iOS backup/image artifact investigation; not an iOS application testing pipeline.

Manifest: [capability.yaml](../../capabilities/ios-forensics/capability.yaml).

**Agent definitions:** [ios-forensics-analyst](../../capabilities/ios-forensics/agents/ios-forensics-analyst.md).

**Skills (5):**

- [activity-reconstruction](../../capabilities/ios-forensics/skills/activity-reconstruction/SKILL.md)
- [communications-analysis](../../capabilities/ios-forensics/skills/communications-analysis/SKILL.md)
- [config-and-persistence-review](../../capabilities/ios-forensics/skills/config-and-persistence-review/SKILL.md)
- [ios-image-triage](../../capabilities/ios-forensics/skills/ios-image-triage/SKILL.md)
- [spyware-hunt](../../capabilities/ios-forensics/skills/spyware-hunt/SKILL.md)

**MCP declarations:** mvt.

### linear

Optional existing issue context; no automatic issue/comment creation.

Manifest: [capability.yaml](../../capabilities/linear/capability.yaml).

**Agent definitions:** none; use the appropriate calling specialist.

**Skills (1):**

- [linear](../../capabilities/linear/skills/linear/SKILL.md)

**MCP declarations:** linear.

### llm-wiki

Validated knowledge organization and retrieval design; local reads still require an adapter.

Manifest: [capability.yaml](../../capabilities/llm-wiki/capability.yaml).

**Agent definitions:** [llm-wiki](../../capabilities/llm-wiki/agents/llm-wiki.md).

**Skills (1):**

- [llm-wiki](../../capabilities/llm-wiki/skills/llm-wiki/SKILL.md)

**MCP declarations:** none.
**Python tooling:** [tool source](../../capabilities/llm-wiki/tools/). Exported file counts are not callable-tool counts.

### memory-forensics

Conditional supplied memory-image investigation; not a routine web scan prerequisite.

Manifest: [capability.yaml](../../capabilities/memory-forensics/capability.yaml).

**Agent definitions:** [forensics-analyst](../../capabilities/memory-forensics/agents/forensics-analyst.md).

**Skills (5):**

- [credential-theft-hunt](../../capabilities/memory-forensics/skills/credential-theft-hunt/SKILL.md)
- [memory-triage](../../capabilities/memory-forensics/skills/memory-triage/SKILL.md)
- [persistence-hunt](../../capabilities/memory-forensics/skills/persistence-hunt/SKILL.md)
- [process-injection-hunt](../../capabilities/memory-forensics/skills/process-injection-hunt/SKILL.md)
- [yara-memory-hunting](../../capabilities/memory-forensics/skills/yara-memory-hunting/SKILL.md)

**MCP declarations:** volatility.

### mythic-c2

Separate explicitly approved red-team infrastructure/telemetry branch; no automatic deployment in the web workflow.

Manifest: [capability.yaml](../../capabilities/mythic-c2/capability.yaml).

**Agent definitions:** [correlator](../../capabilities/mythic-c2/agents/correlator.md), [operator](../../capabilities/mythic-c2/agents/operator.md), [task-analyzer](../../capabilities/mythic-c2/agents/task-analyzer.md).

**Skills:** no current exported SKILL.md packages.

**MCP declarations:** mythic.
**Workers:** task-annotator.

### mythic-c2-readonly

Optional read-only context from existing authorized infrastructure.

Manifest: [capability.yaml](../../capabilities/mythic-c2-readonly/capability.yaml).

**Agent definitions:** none; use the appropriate calling specialist.

**Skills (1):**

- [mythic-c2-readonly](../../capabilities/mythic-c2-readonly/skills/mythic-c2-readonly/SKILL.md)

**MCP declarations:** mythic.

### network-ops

Conditional approved network inventory and context; broad exploitation and credential cracking are not part of this workflow blueprint.

Manifest: [capability.yaml](../../capabilities/network-ops/capability.yaml).

**Agent definitions:** [network-ops-agent](../../capabilities/network-ops/agents/network-ops-agent.md), [netops-ad-enumerator](../../capabilities/network-ops/agents/pipeline/ad-enumerator.md), [netops-credential-harvester](../../capabilities/network-ops/agents/pipeline/credential-harvester.md), [netops-discovery-operator](../../capabilities/network-ops/agents/pipeline/discovery-operator.md), [netops-exploit-operator](../../capabilities/network-ops/agents/pipeline/exploit-operator.md), [netops-report-synthesizer](../../capabilities/network-ops/agents/pipeline/report-synthesizer.md), [netops-scope-normalizer](../../capabilities/network-ops/agents/pipeline/scope-normalizer.md).

**Skills (3):**

- [ad-attack-patterns](../../capabilities/network-ops/skills/ad-attack-patterns/SKILL.md)
- [ad-enumeration-playbook](../../capabilities/network-ops/skills/ad-enumeration-playbook/SKILL.md)
- [network-ops-methodology](../../capabilities/network-ops/skills/network-ops-methodology/SKILL.md)

**MCP declarations:** none.
**Workers:** coordinator.
**Python tooling:** [tool source](../../capabilities/network-ops/tools/). Exported file counts are not callable-tool counts.

### secure-software

Conditional pinned dependency/artifact investigation using existing package, OSV, Scorecard and configured Spectra helpers.

Manifest: [capability.yaml](../../capabilities/secure-software/capability.yaml).

**Agent definitions:** [secure-software](../../capabilities/secure-software/agents/secure-software.md).

**Skills (3):**

- [enrichment-playbook](../../capabilities/secure-software/skills/enrichment-playbook/SKILL.md)
- [package-triage](../../capabilities/secure-software/skills/package-triage/SKILL.md)
- [supply-chain-analysis](../../capabilities/secure-software/skills/supply-chain-analysis/SKILL.md)

**MCP declarations:** none.
**Python tooling:** [tool source](../../capabilities/secure-software/tools/). Exported file counts are not callable-tool counts.

### sliver-c2

Separate explicitly approved red-team infrastructure branch; no automatic deployment in the web workflow.

Manifest: [capability.yaml](../../capabilities/sliver-c2/capability.yaml).

**Agent definitions:** none; use the appropriate calling specialist.

**Skills (1):**

- [sliver-c2](../../capabilities/sliver-c2/skills/sliver-c2/SKILL.md)

**MCP declarations:** sliver.

### source-code-analysis-worker-template

Reference source mapper/specialist/reviewer/validator pipeline to harden before production reuse.

Manifest: [capability.yaml](../../capabilities/source-code-analysis-worker-template/capability.yaml).

**Agent definitions:** [adversarial-pathfinder](../../capabilities/source-code-analysis-worker-template/agents/adversarial-pathfinder.md), [attack-surface-mapper](../../capabilities/source-code-analysis-worker-template/agents/attack-surface-mapper.md), [common-vulnerability-hunter](../../capabilities/source-code-analysis-worker-template/agents/common-vulnerability-hunter.md), [cve-history-researcher](../../capabilities/source-code-analysis-worker-template/agents/cve-history-researcher.md), [final-reviewer](../../capabilities/source-code-analysis-worker-template/agents/final-reviewer.md), [finding-validator](../../capabilities/source-code-analysis-worker-template/agents/finding-validator.md), [recent-commit-test-reviewer](../../capabilities/source-code-analysis-worker-template/agents/recent-commit-test-reviewer.md), [supply-chain-config-reviewer](../../capabilities/source-code-analysis-worker-template/agents/supply-chain-config-reviewer.md).

**Skills:** no current exported SKILL.md packages.

**MCP declarations:** none.
**Workers:** coordinator.
**Python tooling:** [tool source](../../capabilities/source-code-analysis-worker-template/tools/). Exported file counts are not callable-tool counts.

### spectra-assure

Optional configured third-party supply-chain analysis; distinct from local static/OSV/Scorecard paths.

Manifest: [capability.yaml](../../capabilities/spectra-assure/capability.yaml).

**Agent definitions:** [supply-chain-analyst](../../capabilities/spectra-assure/agents/supply-chain-analyst.md).

**Skills (1):**

- [spectra-assure](../../capabilities/spectra-assure/skills/spectra-assure/SKILL.md)

**MCP declarations:** spectra-assure.

### vuln-assessment-methodology

Cross-surface evidence, severity and classification methodology; guidance needs executable gates.

Manifest: [capability.yaml](../../capabilities/vuln-assessment-methodology/capability.yaml).

**Agent definitions:** none; use the appropriate calling specialist.

**Skills (1):**

- [vuln-assessment-methodology](../../capabilities/vuln-assessment-methodology/skills/vuln-assessment-methodology/SKILL.md)

**MCP declarations:** none.

### web-security

Primary per-application web/API mapping, actors, relevant testing, verification and report preparation.

Manifest: [capability.yaml](../../capabilities/web-security/capability.yaml).

**Agent definitions:** [web-security](../../capabilities/web-security/agents/web-security.md).

**Skills (77):**

- [403-bypass](../../capabilities/web-security/skills/403-bypass/SKILL.md)
- [aem-sling-exploitation](../../capabilities/web-security/skills/aem-sling-exploitation/SKILL.md)
- [agent-browser](../../capabilities/web-security/skills/agent-browser/SKILL.md)
- [apache-confusion-attacks](../../capabilities/web-security/skills/apache-confusion-attacks/SKILL.md)
- [app-layer-dos](../../capabilities/web-security/skills/app-layer-dos/SKILL.md)
- [archive-path-traversal](../../capabilities/web-security/skills/archive-path-traversal/SKILL.md)
- [auth-matrix-testing](../../capabilities/web-security/skills/auth-matrix-testing/SKILL.md)
- [blind-sqli-extraction](../../capabilities/web-security/skills/blind-sqli-extraction/SKILL.md)
- [blind-ssrf-chains](../../capabilities/web-security/skills/blind-ssrf-chains/SKILL.md)
- [browser-side-channel](../../capabilities/web-security/skills/browser-side-channel/SKILL.md)
- [burp-suite](../../capabilities/web-security/skills/burp-suite/SKILL.md)
- [caido-mode](../../capabilities/web-security/skills/caido-mode/SKILL.md)
- [caido-proxy](../../capabilities/web-security/skills/caido-proxy/SKILL.md)
- [caido-sdk](../../capabilities/web-security/skills/caido-sdk/SKILL.md)
- [config-file-parsing-bugs](../../capabilities/web-security/skills/config-file-parsing-bugs/SKILL.md)
- [content-type-mime-diff](../../capabilities/web-security/skills/content-type-mime-diff/SKILL.md)
- [crlf-response-splitting](../../capabilities/web-security/skills/crlf-response-splitting/SKILL.md)
- [csp-bypass](../../capabilities/web-security/skills/csp-bypass/SKILL.md)
- [cspt-xss](../../capabilities/web-security/skills/cspt-xss/SKILL.md)
- [custom-sanitizer-audit](../../capabilities/web-security/skills/custom-sanitizer-audit/SKILL.md)
- [data-exfil](../../capabilities/web-security/skills/data-exfil/SKILL.md)
- [distributed-routing-testing](../../capabilities/web-security/skills/distributed-routing-testing/SKILL.md)
- [dom-vulnerability-detection](../../capabilities/web-security/skills/dom-vulnerability-detection/SKILL.md)
- [dom-vulnerability-static-analysis](../../capabilities/web-security/skills/dom-vulnerability-static-analysis/SKILL.md)
- [dompurify-mxss-bypass](../../capabilities/web-security/skills/dompurify-mxss-bypass/SKILL.md)
- [doubleclickjacking](../../capabilities/web-security/skills/doubleclickjacking/SKILL.md)
- [esi-injection](../../capabilities/web-security/skills/esi-injection/SKILL.md)
- [exploit-verifier](../../capabilities/web-security/skills/exploit-verifier/SKILL.md)
- [git-integration-exploitation](../../capabilities/web-security/skills/git-integration-exploitation/SKILL.md)
- [graphql-pentest](../../capabilities/web-security/skills/graphql-pentest/SKILL.md)
- [grpc-web-pentest](../../capabilities/web-security/skills/grpc-web-pentest/SKILL.md)
- [h2-connect-internal-scan](../../capabilities/web-security/skills/h2-connect-internal-scan/SKILL.md)
- [h2-waf-bypass](../../capabilities/web-security/skills/h2-waf-bypass/SKILL.md)
- [h2c-websocket-smuggling](../../capabilities/web-security/skills/h2c-websocket-smuggling/SKILL.md)
- [hackerone-recon](../../capabilities/web-security/skills/hackerone-recon/SKILL.md)
- [http-connection-contamination](../../capabilities/web-security/skills/http-connection-contamination/SKILL.md)
- [http-desync-smuggling](../../capabilities/web-security/skills/http-desync-smuggling/SKILL.md)
- [http-query-method](../../capabilities/web-security/skills/http-query-method/SKILL.md)
- [initial-recon](../../capabilities/web-security/skills/initial-recon/SKILL.md)
- [inline-script-breakout-exfil](../../capabilities/web-security/skills/inline-script-breakout-exfil/SKILL.md)
- [insecure-defaults](../../capabilities/web-security/skills/insecure-defaults/SKILL.md)
- [ip-rotation](../../capabilities/web-security/skills/ip-rotation/SKILL.md)
- [kiterunner](../../capabilities/web-security/skills/kiterunner/SKILL.md)
- [libmagic-type-confusion](../../capabilities/web-security/skills/libmagic-type-confusion/SKILL.md)
- [math-rendering-macro-injection](../../capabilities/web-security/skills/math-rendering-macro-injection/SKILL.md)
- [mcp-auth-exploitation](../../capabilities/web-security/skills/mcp-auth-exploitation/SKILL.md)
- [nextjs-cache-poisoning](../../capabilities/web-security/skills/nextjs-cache-poisoning/SKILL.md)
- [oauth-flow-hijack](../../capabilities/web-security/skills/oauth-flow-hijack/SKILL.md)
- [orm-filter-data-leak](../../capabilities/web-security/skills/orm-filter-data-leak/SKILL.md)
- [pacu-aws-exploitation](../../capabilities/web-security/skills/pacu-aws-exploitation/SKILL.md)
- [parser-differential-bypass](../../capabilities/web-security/skills/parser-differential-bypass/SKILL.md)
- [phone-verification](../../capabilities/web-security/skills/phone-verification/SKILL.md)
- [php-filter-chain-oracle](../../capabilities/web-security/skills/php-filter-chain-oracle/SKILL.md)
- [race-condition-single-packet](../../capabilities/web-security/skills/race-condition-single-packet/SKILL.md)
- [report-preflight](../../capabilities/web-security/skills/report-preflight/SKILL.md)
- [response-queue-poisoning](../../capabilities/web-security/skills/response-queue-poisoning/SKILL.md)
- [saas-provider-url-ssrf](../../capabilities/web-security/skills/saas-provider-url-ssrf/SKILL.md)
- [salesforce-aura-testing](../../capabilities/web-security/skills/salesforce-aura-testing/SKILL.md)
- [scorer-reference](../../capabilities/web-security/skills/scorer-reference/SKILL.md)
- [self-xss-escalation](../../capabilities/web-security/skills/self-xss-escalation/SKILL.md)
- [soapwn-wsdl-rce](../../capabilities/web-security/skills/soapwn-wsdl-rce/SKILL.md)
- [sqli-to-rce-escalation](../../capabilities/web-security/skills/sqli-to-rce-escalation/SKILL.md)
- [ssrf-ip-filter-bypass](../../capabilities/web-security/skills/ssrf-ip-filter-bypass/SKILL.md)
- [ssrf-redirect-loop](../../capabilities/web-security/skills/ssrf-redirect-loop/SKILL.md)
- [ssti-error-based-detection](../../capabilities/web-security/skills/ssti-error-based-detection/SKILL.md)
- [subdomain-takeover-check](../../capabilities/web-security/skills/subdomain-takeover-check/SKILL.md)
- [te0-request-smuggling](../../capabilities/web-security/skills/te0-request-smuggling/SKILL.md)
- [timing-attack-recon](../../capabilities/web-security/skills/timing-attack-recon/SKILL.md)
- [type-confusion-testing](../../capabilities/web-security/skills/type-confusion-testing/SKILL.md)
- [unicode-normalization-bypass](../../capabilities/web-security/skills/unicode-normalization-bypass/SKILL.md)
- [url-prompt-injection](../../capabilities/web-security/skills/url-prompt-injection/SKILL.md)
- [vuln-critic](../../capabilities/web-security/skills/vuln-critic/SKILL.md)
- [vuln-kb](../../capabilities/web-security/skills/vuln-kb/SKILL.md)
- [web-cache-deception-path](../../capabilities/web-security/skills/web-cache-deception-path/SKILL.md)
- [wrangler-oast](../../capabilities/web-security/skills/wrangler-oast/SKILL.md)
- [write-path-to-rce](../../capabilities/web-security/skills/write-path-to-rce/SKILL.md)
- [xslt-injection](../../capabilities/web-security/skills/xslt-injection/SKILL.md)

**MCP declarations:** caido, caido-go, thermoptic, hackerone, jira, github, linear, agent-browser, protoscope, burp, securitycontext.
**Python tooling:** [tool source](../../capabilities/web-security/tools/). Exported file counts are not callable-tool counts.
**Hooks:** [interrupted_tool_result.py](../../capabilities/web-security/hooks/interrupted_tool_result.py).

## Interpreting readiness

A declared service can still need credentials, a reachable backend, local
executables, compatible runtimes or a platform-specific API. Required facilities
belong in stage preflight. An unused optional integration should remain installed
without making every unrelated stage fail or being silently marked healthy.

The operator previously said they are not currently using Azure DevOps, Shodan,
GitLab, Ghostwriter, Mythic, Spectra Assure, Linear, Atlassian, Caido or Burp.
This audit leaves their settings unchanged. It does not provision them, make
external requests, inspect private program content or initiate target testing.

Agent frontmatter and helper hooks can override the model: see the concrete
model-routing findings in the [workflow blueprint](../../BUG-BOUNTY-WORKFLOW.md#concrete-integration-defects-found-in-this-audit).
Credentials/API availability and executable paths must be checked when a branch
is selected; a source declaration is not an integration acceptance test.
