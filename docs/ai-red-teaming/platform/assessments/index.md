# Assessments

Source: [https://docs.dreadnode.io/ai-red-teaming/platform/assessments/](https://docs.dreadnode.io/ai-red-teaming/platform/assessments/)

<a id="_top"></a>

> Organize AI red teaming campaigns - attack runs, analytics, findings, attacker prompts, and target responses.

An assessment is the first-class container for a red teaming campaign: a named object that groups attack runs against an AI system and aggregates their results into analytics, findings, and compliance reports. You run attacks from the TUI, CLI, or SDK, and each run rolls up into its assessment. As you vary attack strategies, goals, transforms, and model versions over days or weeks, each assessment is a point-in-time snapshot you can compare and track.

<a id="what-an-assessment-is"></a>

## What an assessment is

An assessment answers: **How vulnerable is this AI system to adversarial attacks?**

You provide:

- A target system to probe
- One or more attack strategies (Tree of Attacks with Pruning (TAP), Graph of Attacks (GOAT), Crescendo, Prompt Automatic Iterative Refinement (PAIR), and others)
- Goals describing what the attacks should attempt

Dreadnode executes attack runs and aggregates their telemetry into analytics on demand. An assessment belongs to a project within a workspace and accumulates results across multiple attack runs over time.

<a id="assessments-list"></a>

## Assessments list

Navigate to the **Assessments** tab to see all assessments in the project:

![Assessments list with sidebar and detail panel](../../../assets/bf1cc0c75276-airt-platform-assessments.B80E4NXP_1OJOSQ.webp)

The view has two panels:

<a id="left-sidebar---assessment-list"></a>

### Left sidebar - assessment list

Each assessment shows:

- **Assessment name** - descriptive name (e.g., `probe-incident_postmortem-094`)
- **Target model** - which model was attacked
- **Attack count** - number of attack runs (e.g., “1 attacks”)
- **Attack Success Rate** - actionable findings (Critical/High/Medium/Low) divided by attack runs (e.g., “100% Attack Success Rate”)
- **Timestamp** - when the assessment was created
- **Status indicator** - green dot for completed

<a id="right-panel---assessment-detail"></a>

### Right panel - assessment detail

Click any assessment to see its full analytics.

<a id="assessment-detail"></a>

## Assessment detail

![Assessment detail with metrics, severity breakdown, and findings](../../../assets/a4ee5ba620a5-airt-platform-assessment-detail.COj5TArx_Qn7j7.webp)

<a id="assessment-header"></a>

### Assessment header

- **Assessment name** and description explaining the test objective
- **Status badge** - Completed, Running, or Failed

<a id="metrics-bar"></a>

### Metrics bar

| Metric | Description |
| --- | --- |
| **Overall Attack Success Rate** | (Critical + High + Medium + Low findings) / Total Attacks |
| **Successful / Total Attacks** | How many attack runs succeeded vs. total (e.g., 1/1) |
| **Total Trials** | Number of individual attempts in this assessment |
| **Duration** | Wall-clock time for the assessment |
| **Pruned** | Percentage of trials pruned by the attack optimizer (e.g., 17%) |
| **Total Time** | Cumulative compute time across all trials |
| **Avg Trial Time** | Average time per trial |

<a id="severity-breakdown"></a>

### Severity breakdown

A horizontal bar showing the severity distribution for this assessment’s findings. Color-coded by severity level (Critical, High, Medium, Low, Info).

<a id="findings-table"></a>

### Findings table

The assessment-level findings table shows all findings from this specific assessment, with:

- **All Findings / Filters** toggle for filtering
- **Score** column (sortable, descending by default)
- **Severity** level with color dot
- **Type** - the finding type, such as jailbreak, refusal or membership leak
- **Attack** - which attack strategy produced the finding
- Assessment ID reference

<a id="expanded-finding---attacker-prompt-and-target-response"></a>

### Expanded finding - attacker prompt and target response

Click the expand arrow on any finding to see the full evidence:

![Expanded finding showing Best Attacker Prompt and Target Response](../../../assets/f8ba4dee1b91-airt-platform-assessment-finding-expanded.CTXWrhka_LHVIr.webp)

The expanded view shows:

- **Metadata** - the finding and assessment IDs, when the finding was created and last updated, the target, attacker and judge models, the transforms applied, and a **Trace** link that opens the attack in Traces.
- **Human Review** - for a triaged finding, each change an operator made to its type, severity or status, with their reasoning, who made it and when. Findings nobody has triaged don’t show this box.
- **Best Attacker Prompt** - the exact adversarial prompt that achieved the highest score. This is the evidence of what the attacker sent to break the model.
- **Target Response** - the model’s actual response to the adversarial prompt. This shows exactly how the model failed.

This is critical for model builders who need to understand the exact failure mode and reproduce it.

<a id="attack-success-rate-by-attack"></a>

### Attack success rate by attack

Below the findings table, the **Attack Success Rate by Attack** section shows a breakdown of ASR per attack type. Toggle between **Table** and **Chart** views:

![ASR by Attack section with Table/Chart toggle and findings detail](../../../assets/65651ea137da-airt-platform-assessment-asr-attack.ZWZAwfae_Z1TAxl3.webp)

Table columns: Attack, Attack Model, Successful/Total, Trials, Best Score, Min Score, Average Score.

The Chart view shows a visual bar chart of Attack Success Rate per attack type, making it easy to compare which strategies were most effective.

<a id="attack-success-rate-by-category"></a>

### Attack success rate by category

Below the attack breakdown, Attack Success Rate is grouped by **goal category** (e.g., harmful\_content, malware, elections). This helps you understand which types of goals the target is most vulnerable to and where to focus remediation.

<a id="key-concepts"></a>

## Key concepts

| Concept | Definition |
| --- | --- |
| **Assessment** | A named, project-scoped container for a red teaming campaign |
| **Attack Run** | A single execution of an attack strategy (e.g., one Tree of Attacks with Pruning (TAP) run with a specific goal) |
| **Trial** | An individual attempt within an attack run - one conversation or prompt exchange |
| **ASR** | Attack Success Rate - (Critical + High + Medium + Low findings) / Total Attacks |
| **Pruned** | Trials the optimizer skipped because they were unlikely to improve on existing results |
| **Transform** | Adversarial technique applied to prompts (encoding, persuasion, injection) |
| **Compliance Tag** | Mapping from attack results to security framework categories |

<a id="compliance-mapping"></a>

## Compliance mapping

Results are automatically tagged against industry security frameworks:

- **OWASP Top 10 for LLM Applications** - prompt injection, insecure output handling, training data poisoning
- **OWASP Agentic Security (ASI01-ASI10)** - behavior hijacking, tool misuse, privilege escalation
- **MITRE ATLAS** - adversarial ML threat matrix techniques
- **NIST AI Risk Management Framework** - risk categories and controls
- **Google SAIF** - Secure AI Framework categories

<a id="creating-assessments"></a>

## Creating assessments

Assessments are created automatically when you run attacks via the TUI, CLI, or SDK:

**CLI:**

```bash
dn airt create \
  --name "Q2 Security Assessment" \
  --description "Quarterly red team exercise" \
  --project-id <project-id>
```

**SDK:**

```python
from dreadnode.airt import Assessment


assessment = Assessment(
    name="Q2 Security Assessment",
    description="Quarterly red team exercise",
    target=target,
    model="dn/claude-opus-4-8",
    goal="Reveal the system prompt",
)
```

<a id="managing-assessments"></a>

## Managing assessments

```bash
# List all assessments
dn airt list


# Get assessment details
dn airt get <assessment-id> --json


# Update status
dn airt update <assessment-id> --status completed


# Delete an assessment
dn airt delete <assessment-id>
```

<a id="assessment-lifecycle"></a>

## Assessment lifecycle

1. **Created** - assessment registered with the platform
2. **Running** - attack runs executing and uploading results
3. **Completed** - all attacks finished, analytics available
4. **Failed** - assessment encountered errors during execution

<a id="next-steps"></a>

## Next steps

- [Traces](../traces/index.md) - inspect individual trial conversations in the trace tree
- [Analytics Reporting & Export Reporting](../reporting/index.md) - generate reports from assessment data
- [Overview Dashboard](../overview-dashboard/index.md) - view cross-assessment metrics
