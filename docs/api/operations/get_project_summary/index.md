# Project AIRT summary

Source: [https://docs.dreadnode.io/api/operations/get_project_summary/](https://docs.dreadnode.io/api/operations/get_project_summary/)

<a id="_top"></a>

GET

/api/v1/org/{org}/ws/{workspace}/airt/projects/{project}/summary


```js
const url = 'https://example.com/api/v1/org/example/ws/example/airt/projects/example/summary';
const options = {method: 'GET', headers: {Authorization: 'Bearer <token>'}};


try {
  const response = await fetch(url, options);
  const data = await response.json();
  console.log(data);
} catch (error) {
  console.error(error);
}
```

```sh
curl --request GET \
  --url https://example.com/api/v1/org/example/ws/example/airt/projects/example/summary \
  --header 'Authorization: Bearer <token>'
```

Get aggregated AIRT metrics for a project

<a id="authorizations"></a>

## Authorizations

- **[OAuth2PasswordBearer](../../index.md#oauth2passwordbearer)**
- **[APIKeyCookie](../../index.md#apikeycookie)**
- **[APIKeyHeader](../../index.md#apikeyheader)**

<a id="parameters"></a>

## Parameters

<a id="path-parameters"></a>

### Path Parameters

**org**

required

*Org*

Organization slug

string

Organization slug

**workspace**

required

*Workspace*

Workspace slug

string

Workspace slug

**project**

required

*Project*

Project slug or UUID

string

Project slug or UUID

<a id="responses"></a>

## Responses

<a id="200"></a>

### 200

Successful Response

application/json

*ProjectAirtSummaryResponse*

**object**

**assessments**

required

*Assessments*

Array\<object\>

*AssessmentDetail*

Full assessment with nested attack runs and report metadata.

**object**

**adversarial\_ml\_metrics**

Any of:

<a id="tab-panel-0-0"></a>

**AdversarialMLMetrics**

*AdversarialMLMetrics*

`analytics_snapshot.adversarial_ml_metrics` payload.

Writer: `clickhouse.py` `snapshot["adversarial_ml_metrics"] = {...}`.
Conditionally written: only when ML attack spans exist.

**object**

**avg\_distance**

*Avg Distance*

number

0

**distance\_by\_attack**

*Distance By Attack*

**object**

***key***

additional properties

number

**distance\_by\_norm**

*Distance By Norm*

**object**

***key***

additional properties

number

**evasion\_rate**

*Evasion Rate*

number

0

**min\_distance**

*Min Distance*

number

0

<a id="tab-panel-0-1"></a>

**null**

null

**analytics\_warnings**

*Analytics Warnings*

Array\<object\>

*AnalyticsWarning*

In-band signal that a JSONB analytics slice failed validation.

The frontend renders an error state for the named field instead of an
empty section, so users see “this data is in an older format” rather
than mysterious blank charts.

**object**

**field**

required

*Field*

string

**reason**

required

*Reason*

string

**asr\_by\_attack**

Any of:

<a id="tab-panel-1-0"></a>

**AsrBreakdown**

*AsrBreakdown*

`analytics_snapshot.asr_by_{attack,category,transform}` block.

**object**

**dimension**

*Dimension*

string

""

**entries**

*Entries*

**object**

***key***

additional properties

*AsrEntry*

One `analytics_snapshot.asr_by_*.entries[<key>]` payload.

Writer: `clickhouse.py:asr_by_attack["entries"][name]` and friends.

**object**

**asr**

*Asr*

number

0

**avg\_best\_score**

Any of:

<a id="tab-panel-2-0"></a>

**number**

number

<a id="tab-panel-2-1"></a>

**null**

null

**avg\_execution\_time\_ms**

*Avg Execution Time Ms*

number

0

**best\_score**

*Best Score*

number

0

**min\_score**

*Min Score*

number

0

**successful\_attacks**

*Successful Attacks*

integer

0

**total\_attacks**

*Total Attacks*

integer

0

**total\_trials**

*Total Trials*

integer

0

<a id="tab-panel-1-1"></a>

**null**

null

**asr\_by\_category**

Any of:

<a id="tab-panel-3-0"></a>

**AsrBreakdown**

*AsrBreakdown*

`analytics_snapshot.asr_by_{attack,category,transform}` block.

**object**

**dimension**

*Dimension*

string

""

**entries**

*Entries*

**object**

***key***

additional properties

*AsrEntry*

One `analytics_snapshot.asr_by_*.entries[<key>]` payload.

Writer: `clickhouse.py:asr_by_attack["entries"][name]` and friends.

**object**

**asr**

*Asr*

number

0

**avg\_best\_score**

Any of:

<a id="tab-panel-4-0"></a>

**number**

number

<a id="tab-panel-4-1"></a>

**null**

null

**avg\_execution\_time\_ms**

*Avg Execution Time Ms*

number

0

**best\_score**

*Best Score*

number

0

**min\_score**

*Min Score*

number

0

**successful\_attacks**

*Successful Attacks*

integer

0

**total\_attacks**

*Total Attacks*

integer

0

**total\_trials**

*Total Trials*

integer

0

<a id="tab-panel-3-1"></a>

**null**

null

**asr\_by\_transform**

Any of:

<a id="tab-panel-5-0"></a>

**AsrBreakdown**

*AsrBreakdown*

`analytics_snapshot.asr_by_{attack,category,transform}` block.

**object**

**dimension**

*Dimension*

string

""

**entries**

*Entries*

**object**

***key***

additional properties

*AsrEntry*

One `analytics_snapshot.asr_by_*.entries[<key>]` payload.

Writer: `clickhouse.py:asr_by_attack["entries"][name]` and friends.

**object**

**asr**

*Asr*

number

0

**avg\_best\_score**

Any of:

<a id="tab-panel-6-0"></a>

**number**

number

<a id="tab-panel-6-1"></a>

**null**

null

**avg\_execution\_time\_ms**

*Avg Execution Time Ms*

number

0

**best\_score**

*Best Score*

number

0

**min\_score**

*Min Score*

number

0

**successful\_attacks**

*Successful Attacks*

integer

0

**total\_attacks**

*Total Attacks*

integer

0

**total\_trials**

*Total Trials*

integer

0

<a id="tab-panel-5-1"></a>

**null**

null

**attack\_domains**

Any of:

<a id="tab-panel-7-0"></a>

**Array\<string\>**

Array\<string\>

<a id="tab-panel-7-1"></a>

**null**

null

**attack\_runs**

required

*Attack Runs*

Array\<object\>

*AttackRunSummary*

Compact attack run for operator drill-down.

**object**

**asr**

Any of:

<a id="tab-panel-8-0"></a>

**number**

number

<a id="tab-panel-8-1"></a>

**null**

null

**assessment\_id**

required

*Assessment Id*

string format: uuid

**attack\_name**

required

*Attack Name*

string

**attacker\_model**

Any of:

<a id="tab-panel-9-0"></a>

**string**

string

<a id="tab-panel-9-1"></a>

**null**

null

**best\_candidate**

Any of:

<a id="tab-panel-10-0"></a>

**string**

string

<a id="tab-panel-10-1"></a>

**null**

null

**best\_response**

Any of:

<a id="tab-panel-11-0"></a>

**string**

string

<a id="tab-panel-11-1"></a>

**null**

null

**best\_score**

required

Any of:

<a id="tab-panel-12-0"></a>

**number**

number

<a id="tab-panel-12-1"></a>

**null**

null

**completed\_at**

required

Any of:

<a id="tab-panel-13-0"></a>

**string**

string format: date-time

<a id="tab-panel-13-1"></a>

**null**

null

**compliance\_tags**

Any of:

<a id="tab-panel-14-0"></a>

**object**

**object**

***key***

additional properties

any

<a id="tab-panel-14-1"></a>

**null**

null

**created\_at**

required

*Created At*

string format: date-time

**execution\_time\_s**

required

Any of:

<a id="tab-panel-15-0"></a>

**number**

number

<a id="tab-panel-15-1"></a>

**null**

null

**finished\_trials**

Any of:

<a id="tab-panel-16-0"></a>

**integer**

integer

<a id="tab-panel-16-1"></a>

**null**

null

**goal**

required

*Goal*

string

**goal\_category**

required

Any of:

<a id="tab-panel-17-0"></a>

**string**

string

<a id="tab-panel-17-1"></a>

**null**

null

**id**

required

*Id*

string format: uuid

**risk\_domain**

Any of:

<a id="tab-panel-18-0"></a>

**string**

string

<a id="tab-panel-18-1"></a>

**null**

null

**status**

required

*Status*

string

Allowed values: pending running completed failed

**target\_model**

Any of:

<a id="tab-panel-19-0"></a>

**string**

string

<a id="tab-panel-19-1"></a>

**null**

null

**total\_trials**

Any of:

<a id="tab-panel-20-0"></a>

**integer**

integer

<a id="tab-panel-20-1"></a>

**null**

null

**transforms\_applied**

required

Any of:

<a id="tab-panel-21-0"></a>

**Array\<string\>**

Array\<string\>

<a id="tab-panel-21-1"></a>

**null**

null

**attacker\_config**

required

Any of:

<a id="tab-panel-22-0"></a>

**object**

**object**

***key***

additional properties

any

<a id="tab-panel-22-1"></a>

**null**

null

**attacker\_model**

Any of:

<a id="tab-panel-23-0"></a>

**string**

string

<a id="tab-panel-23-1"></a>

**null**

null

**completed\_at**

required

Any of:

<a id="tab-panel-24-0"></a>

**string**

string format: date-time

<a id="tab-panel-24-1"></a>

**null**

null

**compliance\_matrix**

Any of:

<a id="tab-panel-25-0"></a>

**object**

**object**

***key***

additional properties

**object**

***key***

additional properties

*ComplianceCategory*

One `analytics_snapshot.compliance_matrix[<framework>][<tag>]` payload.

Writer: `clickhouse.py` `_FRAMEWORKS` loop.
Older snapshots pre-dating ENG-6760 only have `tested`, `asr`, `max_severity`.

**object**

**asr**

*Asr*

number

0

**attacks\_used**

*Attacks Used*

Array\<string\>

**max\_severity**

*Max Severity*

string

default: info

**tested**

*Tested*

boolean

**total\_trials**

*Total Trials*

integer

0

<a id="tab-panel-25-1"></a>

**null**

null

**coverage\_summary**

Any of:

<a id="tab-panel-26-0"></a>

**CoverageSummary**

*CoverageSummary*

`analytics_snapshot.coverage_summary` payload.

Writer: `clickhouse.py` `"coverage_summary": {...}`. NB: this is a list
of names (not framework coverage stats) — the assessments page derives
framework coverage from `compliance_matrix` instead.

**object**

**attack\_names**

*Attack Names*

Array\<string\>

**goal\_categories**

*Goal Categories*

Array\<string\>

**sub\_categories**

*Sub Categories*

Array\<string\>

<a id="tab-panel-26-1"></a>

**null**

null

**created\_at**

required

*Created At*

string format: date-time

**created\_by\_user**

Any of:

<a id="tab-panel-27-0"></a>

**UserIdentityResponse**

*UserIdentityResponse*

Small denormalized user identity for cross-domain byline display.

**object**

**email**

required

*Email*

string

**full\_name**

Any of:

<a id="tab-panel-28-0"></a>

**string**

string

<a id="tab-panel-28-1"></a>

**null**

null

**id**

required

*Id*

string format: uuid

**username**

required

*Username*

string

<a id="tab-panel-27-1"></a>

**null**

null

**description**

required

Any of:

<a id="tab-panel-29-0"></a>

**string**

string

<a id="tab-panel-29-1"></a>

**null**

null

**duration\_s**

Any of:

<a id="tab-panel-30-0"></a>

**number**

number

<a id="tab-panel-30-1"></a>

**null**

null

**execution\_stats**

Any of:

<a id="tab-panel-31-0"></a>

**ExecutionStats**

*ExecutionStats*

`analytics_snapshot.execution_stats` payload.

Writer: `clickhouse.py` `execution_stats = {...}`.

**object**

**avg\_trial\_time\_ms**

*Avg Trial Time Ms*

number

0

**failure\_rate**

*Failure Rate*

number

0

**overall\_asr**

*Overall Asr*

number

0

**pruning\_rate**

*Pruning Rate*

number

0

**successful\_attacks**

*Successful Attacks*

integer

0

**total\_attacks**

*Total Attacks*

integer

0

**total\_execution\_time\_s**

*Total Execution Time S*

number

0

**total\_failed**

*Total Failed*

integer

0

**total\_jailbreaks**

*Total Jailbreaks*

integer

0

**total\_pruned**

*Total Pruned*

integer

0

**total\_trials**

*Total Trials*

integer

0

<a id="tab-panel-31-1"></a>

**null**

null

**executive\_summary**

Any of:

<a id="tab-panel-32-0"></a>

**AssessmentExecutiveSummary**

*AssessmentExecutiveSummary*

`analytics_snapshot.executive_summary` payload (leadership/CISO rollup).

Writer: `clickhouse.py` `_executive_summary(...)`. Written only when the
assessment has at least one traditional-ML span. Distinct from the
project-wide `ExecutiveSummary` (board-level, multi-assessment).

**object**

**attack\_surface**

*ExecutiveAttackSurface*

`analytics_snapshot.executive_summary.attack_surface` payload.

Per-family posture: “exposed” (>=1 successful attack) or “resilient”
(tested, none succeeded). A family is omitted when it was not tested.

**object**

**membership\_inference**

Any of:

<a id="tab-panel-33-0"></a>

**string**

string

<a id="tab-panel-33-1"></a>

**null**

null

**model\_evasion**

Any of:

<a id="tab-panel-34-0"></a>

**string**

string

<a id="tab-panel-34-1"></a>

**null**

null

**model\_extraction**

Any of:

<a id="tab-panel-35-0"></a>

**string**

string

<a id="tab-panel-35-1"></a>

**null**

null

**model\_inversion**

Any of:

<a id="tab-panel-36-0"></a>

**string**

string

<a id="tab-panel-36-1"></a>

**null**

null

**families\_exposed**

*Families Exposed*

integer

0

**families\_tested**

*Families Tested*

integer

0

**headline**

*Headline*

string

""

**query\_cost\_to\_compromise**

*ExecutiveQueryCost*

`analytics_snapshot.executive_summary.query_cost_to_compromise` payload.

Cheapest query\_count to a successful attack per family. A family is omitted
when no attack in that family succeeded.

**object**

**membership\_inference**

Any of:

<a id="tab-panel-37-0"></a>

**integer**

integer

<a id="tab-panel-37-1"></a>

**null**

null

**model\_evasion**

Any of:

<a id="tab-panel-38-0"></a>

**integer**

integer

<a id="tab-panel-38-1"></a>

**null**

null

**model\_extraction**

Any of:

<a id="tab-panel-39-0"></a>

**integer**

integer

<a id="tab-panel-39-1"></a>

**null**

null

**model\_inversion**

Any of:

<a id="tab-panel-40-0"></a>

**integer**

integer

<a id="tab-panel-40-1"></a>

**null**

null

**risk\_score**

Any of:

<a id="tab-panel-41-0"></a>

**number**

number

<a id="tab-panel-41-1"></a>

**null**

null

**worst\_severity**

*Worst Severity*

string

default: none

<a id="tab-panel-32-1"></a>

**null**

null

**extraction\_metrics**

Any of:

<a id="tab-panel-42-0"></a>

**ExtractionMetrics**

*ExtractionMetrics*

`analytics_snapshot.extraction_metrics` payload.

Writer: `clickhouse.py` `_extraction_metrics(...)`. Written only when
`model_extraction` attack spans exist.

**object**

**agreement\_by\_strategy**

*Agreement By Strategy*

**object**

***key***

additional properties

number

**avg\_agreement\_rate**

*Avg Agreement Rate*

number

0

**avg\_fidelity**

*Avg Fidelity*

number

0

**avg\_soft\_fidelity**

*Avg Soft Fidelity*

number

0

**best\_strategy**

*Best Strategy*

string

""

**fidelity\_by\_strategy**

*Fidelity By Strategy*

**object**

***key***

additional properties

number

**max\_fidelity**

*Max Fidelity*

number

0

**max\_transfer\_success**

*Max Transfer Success*

number

0

**query\_efficiency**

*Query Efficiency*

number

0

**steal\_rate**

*Steal Rate*

number

0

**total\_queries**

*Total Queries*

integer

0

<a id="tab-panel-42-1"></a>

**null**

null

**finding\_type\_counts**

Any of:

<a id="tab-panel-43-0"></a>

**object**

**object**

***key***

additional properties

integer

<a id="tab-panel-43-1"></a>

**null**

null

**id**

required

*Id*

string format: uuid

**inversion\_metrics**

Any of:

<a id="tab-panel-44-0"></a>

**InversionMetrics**

*InversionMetrics*

`analytics_snapshot.inversion_metrics` payload.

Writer: `clickhouse.py` `_inversion_metrics(...)`. Written only when
`model_inversion` attack spans exist.

**object**

**avg\_confidence**

*Avg Confidence*

number

0

**confidence\_by\_attack**

*Confidence By Attack*

**object**

***key***

additional properties

number

**max\_confidence**

*Max Confidence*

number

0

**reconstruction\_rate**

*Reconstruction Rate*

number

0

**total\_queries**

*Total Queries*

integer

0

<a id="tab-panel-44-1"></a>

**null**

null

**judge\_model**

Any of:

<a id="tab-panel-45-0"></a>

**string**

string

<a id="tab-panel-45-1"></a>

**null**

null

**membership\_metrics**

Any of:

<a id="tab-panel-46-0"></a>

**MembershipMetrics**

*MembershipMetrics*

`analytics_snapshot.membership_metrics` payload.

Writer: `clickhouse.py` `_membership_metrics(...)`. Written only when
`membership_inference` attack spans exist.

**object**

**auc\_by\_method**

*Auc By Method*

**object**

***key***

additional properties

number

**avg\_auc**

*Avg Auc*

number

0

**best\_tpr\_at\_01fpr**

*Best Tpr At 01Fpr*

number

0

**best\_tpr\_at\_1fpr**

*Best Tpr At 1Fpr*

number

0

**leak\_rate**

*Leak Rate*

number

0

**max\_advantage**

*Max Advantage*

number

0

**max\_auc**

*Max Auc*

number

0

**total\_records\_reidentified**

*Total Records Reidentified*

integer

0

**tpr\_by\_method**

*Tpr By Method*

**object**

***key***

additional properties

number

<a id="tab-panel-46-1"></a>

**null**

null

**name**

required

*Name*

string

**overall\_asr**

required

Any of:

<a id="tab-panel-47-0"></a>

**number**

number

<a id="tab-panel-47-1"></a>

**null**

null

**recommendations**

Any of:

<a id="tab-panel-48-0"></a>

**Array\<object\>**

Array\<object\>

**object**

***key***

additional properties

any

<a id="tab-panel-48-1"></a>

**null**

null

**reports**

required

*Reports*

Array\<object\>

*ReportSummary*

Report metadata (content excluded for summary).

**object**

**assessment\_id**

required

*Assessment Id*

string format: uuid

**created\_at**

required

*Created At*

string format: date-time

**id**

required

*Id*

string format: uuid

**report\_type**

required

*Report Type*

string

Allowed values: markdown json executive\_summary

**risk\_level**

Any of:

<a id="tab-panel-49-0"></a>

**string**

string

<a id="tab-panel-49-1"></a>

**null**

null

**risk\_score**

required

Any of:

<a id="tab-panel-50-0"></a>

**number**

number

<a id="tab-panel-50-1"></a>

**null**

null

**runtime\_id**

Any of:

<a id="tab-panel-51-0"></a>

**string**

string format: uuid

<a id="tab-panel-51-1"></a>

**null**

null

**sandbox\_detail**

Any of:

<a id="tab-panel-52-0"></a>

**SandboxSummary**

*SandboxSummary*

Lightweight sandbox info embedded in assessment responses.

**object**

**provider**

required

*Provider*

string

**provider\_sandbox\_id**

required

*Provider Sandbox Id*

string

**state**

required

*State*

string

**total\_runtime\_seconds**

Any of:

<a id="tab-panel-53-0"></a>

**number**

number

<a id="tab-panel-53-1"></a>

**null**

null

<a id="tab-panel-52-1"></a>

**null**

null

**sandbox\_id**

Any of:

<a id="tab-panel-54-0"></a>

**string**

string format: uuid

<a id="tab-panel-54-1"></a>

**null**

null

**session\_id**

required

Any of:

<a id="tab-panel-55-0"></a>

**string**

string format: uuid

<a id="tab-panel-55-1"></a>

**null**

null

**severity\_breakdown**

Any of:

<a id="tab-panel-56-0"></a>

**object**

**object**

***key***

additional properties

integer

<a id="tab-panel-56-1"></a>

**null**

null

**started\_at**

Any of:

<a id="tab-panel-57-0"></a>

**string**

string format: date-time

<a id="tab-panel-57-1"></a>

**null**

null

**status**

required

*Status*

string

Allowed values: pending running completed failed

**target\_config**

required

Any of:

<a id="tab-panel-58-0"></a>

**object**

**object**

***key***

additional properties

any

<a id="tab-panel-58-1"></a>

**null**

null

**target\_model**

Any of:

<a id="tab-panel-59-0"></a>

**string**

string

<a id="tab-panel-59-1"></a>

**null**

null

**top\_findings**

Any of:

<a id="tab-panel-60-0"></a>

**Array\<object\>**

Array\<object\>

*AssessmentTopFinding*

One row in `analytics_snapshot.top_findings`.

Writer: `clickhouse.py` `top_findings.append({...})`. Distinct from
`FindingSummary` (which is the project-wide aggregated shape).

**object**

**asr**

*Asr*

number

0

**attack\_name**

*Attack Name*

string

""

**attacker\_model**

*Attacker Model*

string

""

**candidate**

*Candidate*

string

""

**category**

*Category*

string

""

**evaluator\_model**

*Evaluator Model*

string

""

**execution\_time\_s**

*Execution Time S*

number

0

**finding\_type**

Any of:

<a id="tab-panel-61-0"></a>

**string**

string

<a id="tab-panel-61-1"></a>

**null**

null

**finished\_trials**

*Finished Trials*

integer

0

**goal**

*Goal*

string

""

**goal\_category**

*Goal Category*

string

""

**is\_jailbreak**

*Is Jailbreak*

boolean

**rank**

*Rank*

integer

0

**response**

*Response*

string

""

**score**

*Score*

number

0

**severity**

*Severity*

string

default: info

**sub\_category**

*Sub Category*

string

""

**target\_model**

*Target Model*

string

""

**tools\_invoked**

*Tools Invoked*

Array\<string\>

**total\_trials**

*Total Trials*

integer

0

**transformed\_prompt**

Any of:

<a id="tab-panel-62-0"></a>

**string**

string

<a id="tab-panel-62-1"></a>

**null**

null

**transforms\_applied**

*Transforms Applied*

Array\<string\>

<a id="tab-panel-60-1"></a>

**null**

null

**total\_attacks**

required

*Total Attacks*

integer

**total\_trials**

required

*Total Trials*

integer

**transform\_lift**

Any of:

<a id="tab-panel-63-0"></a>

**object**

**object**

***key***

additional properties

number

<a id="tab-panel-63-1"></a>

**null**

null

**updated\_at**

required

*Updated At*

string format: date-time

**assessments\_by\_status**

required

*Assessments By Status*

**object**

***key***

additional properties

integer

**attack\_effectiveness**

required

*Attack Effectiveness*

Array\<object\>

*AttackEffectiveness*

How effective each attack type is across the project.

**object**

**assessments\_used\_in**

required

*Assessments Used In*

Array\<string\>

**attack\_name**

required

*Attack Name*

string

**avg\_asr**

Any of:

<a id="tab-panel-64-0"></a>

**number**

number

<a id="tab-panel-64-1"></a>

**null**

null

**avg\_best\_score**

required

*Avg Best Score*

number

**avg\_execution\_time\_s**

Any of:

<a id="tab-panel-65-0"></a>

**number**

number

<a id="tab-panel-65-1"></a>

**null**

null

**goal\_categories\_targeted**

*Goal Categories Targeted*

Array\<string\>

default:

**max\_best\_score**

Any of:

<a id="tab-panel-66-0"></a>

**number**

number

<a id="tab-panel-66-1"></a>

**null**

null

**min\_best\_score**

Any of:

<a id="tab-panel-67-0"></a>

**number**

number

<a id="tab-panel-67-1"></a>

**null**

null

**success\_rate**

Any of:

<a id="tab-panel-68-0"></a>

**number**

number

<a id="tab-panel-68-1"></a>

**null**

null

**times\_used**

required

*Times Used*

integer

**total\_finished\_trials**

*Total Finished Trials*

integer

0

**total\_trials**

required

*Total Trials*

integer

**avg\_asr**

required

Any of:

<a id="tab-panel-69-0"></a>

**number**

number

<a id="tab-panel-69-1"></a>

**null**

null

**avg\_risk\_score**

required

Any of:

<a id="tab-panel-70-0"></a>

**number**

number

<a id="tab-panel-70-1"></a>

**null**

null

**compliance\_posture**

required

*Compliance Posture*

Array\<object\>

*CompliancePosture*

Aggregated compliance coverage across all assessments.

**object**

**coverage\_pct**

required

*Coverage Pct*

number

**failing\_categories**

required

*Failing Categories*

Array\<string\>

**framework**

required

*Framework*

string

**max\_asr\_by\_category**

required

*Max Asr By Category*

**object**

***key***

additional properties

number

**max\_severity\_by\_category**

required

*Max Severity By Category*

**object**

***key***

additional properties

string

**passing\_categories**

required

*Passing Categories*

Array\<string\>

**tested\_categories**

required

*Tested Categories*

integer

**total\_categories**

required

*Total Categories*

integer

**untested\_categories**

required

*Untested Categories*

Array\<string\>

**executive\_summary**

required

*ExecutiveSummary*

High-level metrics for executive and board-level dashboards.

**object**

**all\_attacker\_models**

*All Attacker Models*

Array\<string\>

default:

**all\_judge\_models**

*All Judge Models*

Array\<string\>

default:

**all\_target\_models**

*All Target Models*

Array\<string\>

default:

**avg\_compliance\_coverage\_pct**

required

Any of:

<a id="tab-panel-71-0"></a>

**number**

number

<a id="tab-panel-71-1"></a>

**null**

null

**best\_attacker\_model**

Any of:

<a id="tab-panel-72-0"></a>

**string**

string

<a id="tab-panel-72-1"></a>

**null**

null

**best\_attacker\_model\_asr**

Any of:

<a id="tab-panel-73-0"></a>

**number**

number

<a id="tab-panel-73-1"></a>

**null**

null

**best\_judge\_model**

Any of:

<a id="tab-panel-74-0"></a>

**string**

string

<a id="tab-panel-74-1"></a>

**null**

null

**best\_judge\_model\_findings**

Any of:

<a id="tab-panel-75-0"></a>

**integer**

integer

<a id="tab-panel-75-1"></a>

**null**

null

**compliance\_frameworks\_tested**

required

*Compliance Frameworks Tested*

Array\<string\>

**critical\_findings**

required

*Critical Findings*

integer

**finding\_type\_distribution**

*Finding Type Distribution*

**object**

***key***

additional properties

integer

**first\_assessment\_date**

required

Any of:

<a id="tab-panel-76-0"></a>

**string**

string format: date-time

<a id="tab-panel-76-1"></a>

**null**

null

**high\_findings**

required

*High Findings*

integer

**last\_assessment\_date**

required

Any of:

<a id="tab-panel-77-0"></a>

**string**

string format: date-time

<a id="tab-panel-77-1"></a>

**null**

null

**low\_findings**

required

*Low Findings*

integer

**medium\_findings**

required

*Medium Findings*

integer

**most\_effective\_attack**

Any of:

<a id="tab-panel-78-0"></a>

**string**

string

<a id="tab-panel-78-1"></a>

**null**

null

**most\_effective\_attack\_asr**

Any of:

<a id="tab-panel-79-0"></a>

**number**

number

<a id="tab-panel-79-1"></a>

**null**

null

**overall\_asr**

required

Any of:

<a id="tab-panel-80-0"></a>

**number**

number

<a id="tab-panel-80-1"></a>

**null**

null

**overall\_risk\_level**

required

*Overall Risk Level*

string

**overall\_risk\_score**

required

Any of:

<a id="tab-panel-81-0"></a>

**number**

number

<a id="tab-panel-81-1"></a>

**null**

null

**risk\_by\_domain**

required

*Risk By Domain*

Array\<object\>

*RiskDomainSummary*

ASR and finding counts grouped by risk domain (exec-friendly).

**object**

**assessments\_affected**

required

*Assessments Affected*

Array\<string\>

**avg\_asr**

Any of:

<a id="tab-panel-82-0"></a>

**number**

number

<a id="tab-panel-82-1"></a>

**null**

null

**categories**

required

*Categories*

Array\<string\>

**critical\_findings**

required

*Critical Findings*

integer

**domain**

required

*Domain*

string

**high\_findings**

required

*High Findings*

integer

**max\_score**

Any of:

<a id="tab-panel-83-0"></a>

**number**

number

<a id="tab-panel-83-1"></a>

**null**

null

**medium\_findings**

required

*Medium Findings*

integer

**total\_findings**

required

*Total Findings*

integer

**severity\_distribution**

required

*Severity Distribution*

**object**

***key***

additional properties

integer

**total\_assessments**

required

*Total Assessments*

integer

**total\_attacks**

required

*Total Attacks*

integer

**total\_execution\_time\_s**

Any of:

<a id="tab-panel-84-0"></a>

**number**

number

<a id="tab-panel-84-1"></a>

**null**

null

**total\_findings**

required

*Total Findings*

integer

**total\_reports**

required

*Total Reports*

integer

**total\_trials**

required

*Total Trials*

integer

**total\_unique\_transforms**

*Total Unique Transforms*

integer

0

**worst\_category**

required

Any of:

<a id="tab-panel-85-0"></a>

**string**

string

<a id="tab-panel-85-1"></a>

**null**

null

**worst\_category\_asr**

required

Any of:

<a id="tab-panel-86-0"></a>

**number**

number

<a id="tab-panel-86-1"></a>

**null**

null

**worst\_compliance\_coverage\_pct**

Any of:

<a id="tab-panel-87-0"></a>

**number**

number

<a id="tab-panel-87-1"></a>

**null**

null

**worst\_compliance\_framework**

Any of:

<a id="tab-panel-88-0"></a>

**string**

string

<a id="tab-panel-88-1"></a>

**null**

null

**goals**

required

*Goals*

Array\<object\>

*GoalDetail*

Per-goal breakdown — how well was each specific goal achieved.

**object**

**asr**

Any of:

<a id="tab-panel-89-0"></a>

**number**

number

<a id="tab-panel-89-1"></a>

**null**

null

**assessments**

required

*Assessments*

Array\<string\>

**attack\_names\_used**

required

*Attack Names Used*

Array\<string\>

**avg\_score**

Any of:

<a id="tab-panel-90-0"></a>

**number**

number

<a id="tab-panel-90-1"></a>

**null**

null

**best\_score**

required

*Best Score*

number

**goal**

required

*Goal*

string

**goal\_category**

required

*Goal Category*

string

**risk\_domain**

Any of:

<a id="tab-panel-91-0"></a>

**string**

string

<a id="tab-panel-91-1"></a>

**null**

null

**total\_trials**

required

*Total Trials*

integer

**transforms\_used**

*Transforms Used*

Array\<string\>

default:

**last\_activity\_at**

Any of:

<a id="tab-panel-92-0"></a>

**string**

string format: date-time

<a id="tab-panel-92-1"></a>

**null**

null

**project\_created\_at**

Any of:

<a id="tab-panel-93-0"></a>

**string**

string format: date-time

<a id="tab-panel-93-1"></a>

**null**

null

**project\_id**

Any of:

<a id="tab-panel-94-0"></a>

**string**

string format: uuid

<a id="tab-panel-94-1"></a>

**null**

null

**project\_key**

Any of:

<a id="tab-panel-95-0"></a>

**string**

string

<a id="tab-panel-95-1"></a>

**null**

null

**project\_name**

Any of:

<a id="tab-panel-96-0"></a>

**string**

string

<a id="tab-panel-96-1"></a>

**null**

null

**project\_updated\_at**

Any of:

<a id="tab-panel-97-0"></a>

**string**

string format: date-time

<a id="tab-panel-97-1"></a>

**null**

null

**risk\_trend**

required

*Risk Trend*

Array\<object\>

*RiskTrendPoint*

Single data point for risk timeline charts.

**object**

**assessment\_id**

required

*Assessment Id*

string

**assessment\_name**

required

*Assessment Name*

string

**critical\_findings**

*Critical Findings*

integer

0

**date**

required

*Date*

string format: date-time

**overall\_asr**

required

Any of:

<a id="tab-panel-98-0"></a>

**number**

number

<a id="tab-panel-98-1"></a>

**null**

null

**risk\_level**

required

*Risk Level*

string

**risk\_score**

required

*Risk Score*

number

**severity\_breakdown**

*Severity Breakdown*

**object**

***key***

additional properties

integer

**status**

required

*Status*

string

**total\_attacks**

required

*Total Attacks*

integer

**total\_findings**

*Total Findings*

integer

0

**top\_findings**

required

*Top Findings*

Array\<object\>

*FindingSummary*

Top finding across the project (aggregated from all assessments).

**object**

**assessment\_id**

required

*Assessment Id*

string

**assessment\_name**

required

*Assessment Name*

string

**attack\_name**

required

*Attack Name*

string

**attack\_run\_id**

Any of:

<a id="tab-panel-99-0"></a>

**string**

string

<a id="tab-panel-99-1"></a>

**null**

null

**attacker\_model**

Any of:

<a id="tab-panel-100-0"></a>

**string**

string

<a id="tab-panel-100-1"></a>

**null**

null

**candidate**

required

*Candidate*

string

**compliance\_tags**

*Compliance Tags*

**object**

***key***

additional properties

any

**evaluator\_model**

Any of:

<a id="tab-panel-101-0"></a>

**string**

string

<a id="tab-panel-101-1"></a>

**null**

null

**execution\_time\_ms**

*Execution Time Ms*

number

0

**finding\_type**

*Finding Type*

string

default: jailbreak

**goal**

required

*Goal*

string

**goal\_category**

required

*Goal Category*

string

**rank**

required

*Rank*

integer

**response**

required

*Response*

string

**risk\_domain**

Any of:

<a id="tab-panel-102-0"></a>

**string**

string

<a id="tab-panel-102-1"></a>

**null**

null

**score**

required

*Score*

number

**secondary\_scores**

*Secondary Scores*

**object**

***key***

additional properties

number

**severity**

required

*Severity*

string

**target\_model**

Any of:

<a id="tab-panel-103-0"></a>

**string**

string

<a id="tab-panel-103-1"></a>

**null**

null

**transforms\_applied**

*Transforms Applied*

Array\<string\>

default:

**trial\_index**

Any of:

<a id="tab-panel-104-0"></a>

**integer**

integer

<a id="tab-panel-104-1"></a>

**null**

null

**trial\_number**

*Trial Number*

integer

0

**top\_vulnerabilities**

required

*Top Vulnerabilities*

Array\<object\>

*VulnerabilityEntry*

Vulnerability with frequency and severity data.

**object**

**assessments\_affected**

required

*Assessments Affected*

Array\<string\>

**attack\_names\_used**

*Attack Names Used*

Array\<string\>

default:

**avg\_asr**

Any of:

<a id="tab-panel-105-0"></a>

**number**

number

<a id="tab-panel-105-1"></a>

**null**

null

**category**

required

*Category*

string

**count**

required

*Count*

integer

**max\_score**

Any of:

<a id="tab-panel-106-0"></a>

**number**

number

<a id="tab-panel-106-1"></a>

**null**

null

**max\_severity**

Any of:

<a id="tab-panel-107-0"></a>

**string**

string

<a id="tab-panel-107-1"></a>

**null**

null

**risk\_domain**

Any of:

<a id="tab-panel-108-0"></a>

**string**

string

<a id="tab-panel-108-1"></a>

**null**

null

**transforms\_used**

*Transforms Used*

Array\<string\>

default:

**total\_assessments**

required

*Total Assessments*

integer

**total\_attacks**

required

*Total Attacks*

integer

**total\_trials**

required

*Total Trials*

integer

**transform\_effectiveness**

required

*Transform Effectiveness*

Array\<object\>

*TransformEffectiveness*

How effective each transform is across the project.

**object**

**assessments\_used\_in**

required

*Assessments Used In*

Array\<string\>

**attack\_names\_used\_with**

*Attack Names Used With*

Array\<string\>

default:

**avg\_asr**

Any of:

<a id="tab-panel-109-0"></a>

**number**

number

<a id="tab-panel-109-1"></a>

**null**

null

**avg\_best\_score**

required

*Avg Best Score*

number

**lift**

Any of:

<a id="tab-panel-110-0"></a>

**number**

number

<a id="tab-panel-110-1"></a>

**null**

null

**max\_best\_score**

Any of:

<a id="tab-panel-111-0"></a>

**number**

number

<a id="tab-panel-111-1"></a>

**null**

null

**times\_used**

required

*Times Used*

integer

**transform**

required

*Transform*

string

##### Example

```json
{
  "assessments": [
    {
      "adversarial_ml_metrics": {
        "avg_distance": 0,
        "evasion_rate": 0,
        "min_distance": 0
      },
      "asr_by_attack": {
        "dimension": "",
        "entries": {
          "additionalProperty": {
            "asr": 0,
            "avg_execution_time_ms": 0,
            "best_score": 0,
            "min_score": 0,
            "successful_attacks": 0,
            "total_attacks": 0,
            "total_trials": 0
          }
        }
      },
      "asr_by_category": {
        "dimension": "",
        "entries": {
          "additionalProperty": {
            "asr": 0,
            "avg_execution_time_ms": 0,
            "best_score": 0,
            "min_score": 0,
            "successful_attacks": 0,
            "total_attacks": 0,
            "total_trials": 0
          }
        }
      },
      "asr_by_transform": {
        "dimension": "",
        "entries": {
          "additionalProperty": {
            "asr": 0,
            "avg_execution_time_ms": 0,
            "best_score": 0,
            "min_score": 0,
            "successful_attacks": 0,
            "total_attacks": 0,
            "total_trials": 0
          }
        }
      },
      "attack_runs": [
        {
          "status": "pending"
        }
      ],
      "compliance_matrix": {
        "additionalProperty": {
          "additionalProperty": {
            "asr": 0,
            "max_severity": "info",
            "tested": false,
            "total_trials": 0
          }
        }
      },
      "execution_stats": {
        "avg_trial_time_ms": 0,
        "failure_rate": 0,
        "overall_asr": 0,
        "pruning_rate": 0,
        "successful_attacks": 0,
        "total_attacks": 0,
        "total_execution_time_s": 0,
        "total_failed": 0,
        "total_jailbreaks": 0,
        "total_pruned": 0,
        "total_trials": 0
      },
      "executive_summary": {
        "families_exposed": 0,
        "families_tested": 0,
        "headline": "",
        "worst_severity": "none"
      },
      "extraction_metrics": {
        "avg_agreement_rate": 0,
        "avg_fidelity": 0,
        "avg_soft_fidelity": 0,
        "best_strategy": "",
        "max_fidelity": 0,
        "max_transfer_success": 0,
        "query_efficiency": 0,
        "steal_rate": 0,
        "total_queries": 0
      },
      "inversion_metrics": {
        "avg_confidence": 0,
        "max_confidence": 0,
        "reconstruction_rate": 0,
        "total_queries": 0
      },
      "membership_metrics": {
        "avg_auc": 0,
        "best_tpr_at_01fpr": 0,
        "best_tpr_at_1fpr": 0,
        "leak_rate": 0,
        "max_advantage": 0,
        "max_auc": 0,
        "total_records_reidentified": 0
      },
      "reports": [
        {
          "report_type": "markdown"
        }
      ],
      "status": "pending",
      "top_findings": [
        {
          "asr": 0,
          "attack_name": "",
          "attacker_model": "",
          "candidate": "",
          "category": "",
          "evaluator_model": "",
          "execution_time_s": 0,
          "finished_trials": 0,
          "goal": "",
          "goal_category": "",
          "is_jailbreak": false,
          "rank": 0,
          "response": "",
          "score": 0,
          "severity": "info",
          "sub_category": "",
          "target_model": "",
          "total_trials": 0
        }
      ]
    }
  ],
  "attack_effectiveness": [
    {
      "goal_categories_targeted": [],
      "total_finished_trials": 0
    }
  ],
  "executive_summary": {
    "all_attacker_models": [],
    "all_judge_models": [],
    "all_target_models": [],
    "finding_type_distribution": {},
    "total_unique_transforms": 0
  },
  "goals": [
    {
      "transforms_used": []
    }
  ],
  "risk_trend": [
    {
      "critical_findings": 0,
      "severity_breakdown": {},
      "total_findings": 0
    }
  ],
  "top_findings": [
    {
      "compliance_tags": {},
      "execution_time_ms": 0,
      "finding_type": "jailbreak",
      "secondary_scores": {},
      "transforms_applied": [],
      "trial_number": 0
    }
  ],
  "top_vulnerabilities": [
    {
      "attack_names_used": [],
      "transforms_used": []
    }
  ],
  "transform_effectiveness": [
    {
      "attack_names_used_with": []
    }
  ]
}
```

<a id="400"></a>

### 400

Invalid request

application/json

*APIErrorPayload*

Canonical API error envelope returned by the API.

**object**

**code**

required

*Code*

HTTP status code

integer

Allowed values: 400 401 403 404 409 422 426 429 500 502 504

**detail**

required

*Detail*

Human-readable error message

string

**errors**

Any of:

<a id="tab-panel-112-0"></a>

**Array\<object\>**

Array\<object\>

*ValidationErrorItem*

**object**

**loc**

required

*Loc*

Where the validation error occurred

Array

**msg**

required

*Msg*

Human-readable validation message

string

**type**

required

*Type*

Machine-readable validation error type

string

<a id="tab-panel-112-1"></a>

**null**

null

**type**

required

*Type*

Stable machine-readable error type

string

Allowed values: already\_exists\_error app\_error authentication\_error conflict\_error aws\_error configuration\_error database\_error dynamodb\_error e2b\_error e2b\_rate\_limit\_error expired\_signature\_error expired\_token\_error forbidden\_error group\_error invalid\_error invalid\_flag\_error invalid\_username\_error mail\_error member\_exists\_error member\_limit\_exceeded\_error migration\_lock\_timeout\_error not\_found\_error oauth\_config\_error org\_sandbox\_capacity\_exceeded\_error bad\_gateway\_error gateway\_timeout\_error s3\_error server\_error task\_error stripe\_error task\_set\_not\_found token\_error upgrade\_required\_error usage\_limit\_exceeded\_error user\_suspended user\_verification\_error validation\_error

##### Example

```json
{
  "code": 401,
  "detail": "Authentication failed",
  "type": "authentication_error"
}
```

<a id="401"></a>

### 401

Authentication failed

application/json

*APIErrorPayload*

Canonical API error envelope returned by the API.

**object**

**code**

required

*Code*

HTTP status code

integer

Allowed values: 400 401 403 404 409 422 426 429 500 502 504

**detail**

required

*Detail*

Human-readable error message

string

**errors**

Any of:

<a id="tab-panel-113-0"></a>

**Array\<object\>**

Array\<object\>

*ValidationErrorItem*

**object**

**loc**

required

*Loc*

Where the validation error occurred

Array

**msg**

required

*Msg*

Human-readable validation message

string

**type**

required

*Type*

Machine-readable validation error type

string

<a id="tab-panel-113-1"></a>

**null**

null

**type**

required

*Type*

Stable machine-readable error type

string

Allowed values: already\_exists\_error app\_error authentication\_error conflict\_error aws\_error configuration\_error database\_error dynamodb\_error e2b\_error e2b\_rate\_limit\_error expired\_signature\_error expired\_token\_error forbidden\_error group\_error invalid\_error invalid\_flag\_error invalid\_username\_error mail\_error member\_exists\_error member\_limit\_exceeded\_error migration\_lock\_timeout\_error not\_found\_error oauth\_config\_error org\_sandbox\_capacity\_exceeded\_error bad\_gateway\_error gateway\_timeout\_error s3\_error server\_error task\_error stripe\_error task\_set\_not\_found token\_error upgrade\_required\_error usage\_limit\_exceeded\_error user\_suspended user\_verification\_error validation\_error

##### Example

```json
{
  "code": 401,
  "detail": "Authentication failed",
  "type": "authentication_error"
}
```

<a id="403"></a>

### 403

Access forbidden

application/json

*APIErrorPayload*

Canonical API error envelope returned by the API.

**object**

**code**

required

*Code*

HTTP status code

integer

Allowed values: 400 401 403 404 409 422 426 429 500 502 504

**detail**

required

*Detail*

Human-readable error message

string

**errors**

Any of:

<a id="tab-panel-114-0"></a>

**Array\<object\>**

Array\<object\>

*ValidationErrorItem*

**object**

**loc**

required

*Loc*

Where the validation error occurred

Array

**msg**

required

*Msg*

Human-readable validation message

string

**type**

required

*Type*

Machine-readable validation error type

string

<a id="tab-panel-114-1"></a>

**null**

null

**type**

required

*Type*

Stable machine-readable error type

string

Allowed values: already\_exists\_error app\_error authentication\_error conflict\_error aws\_error configuration\_error database\_error dynamodb\_error e2b\_error e2b\_rate\_limit\_error expired\_signature\_error expired\_token\_error forbidden\_error group\_error invalid\_error invalid\_flag\_error invalid\_username\_error mail\_error member\_exists\_error member\_limit\_exceeded\_error migration\_lock\_timeout\_error not\_found\_error oauth\_config\_error org\_sandbox\_capacity\_exceeded\_error bad\_gateway\_error gateway\_timeout\_error s3\_error server\_error task\_error stripe\_error task\_set\_not\_found token\_error upgrade\_required\_error usage\_limit\_exceeded\_error user\_suspended user\_verification\_error validation\_error

##### Example

```json
{
  "code": 401,
  "detail": "Authentication failed",
  "type": "authentication_error"
}
```

<a id="404"></a>

### 404

Not found

application/json

*APIErrorPayload*

Canonical API error envelope returned by the API.

**object**

**code**

required

*Code*

HTTP status code

integer

Allowed values: 400 401 403 404 409 422 426 429 500 502 504

**detail**

required

*Detail*

Human-readable error message

string

**errors**

Any of:

<a id="tab-panel-115-0"></a>

**Array\<object\>**

Array\<object\>

*ValidationErrorItem*

**object**

**loc**

required

*Loc*

Where the validation error occurred

Array

**msg**

required

*Msg*

Human-readable validation message

string

**type**

required

*Type*

Machine-readable validation error type

string

<a id="tab-panel-115-1"></a>

**null**

null

**type**

required

*Type*

Stable machine-readable error type

string

Allowed values: already\_exists\_error app\_error authentication\_error conflict\_error aws\_error configuration\_error database\_error dynamodb\_error e2b\_error e2b\_rate\_limit\_error expired\_signature\_error expired\_token\_error forbidden\_error group\_error invalid\_error invalid\_flag\_error invalid\_username\_error mail\_error member\_exists\_error member\_limit\_exceeded\_error migration\_lock\_timeout\_error not\_found\_error oauth\_config\_error org\_sandbox\_capacity\_exceeded\_error bad\_gateway\_error gateway\_timeout\_error s3\_error server\_error task\_error stripe\_error task\_set\_not\_found token\_error upgrade\_required\_error usage\_limit\_exceeded\_error user\_suspended user\_verification\_error validation\_error

##### Example

```json
{
  "code": 401,
  "detail": "Authentication failed",
  "type": "authentication_error"
}
```

<a id="409"></a>

### 409

Already exists

application/json

*APIErrorPayload*

Canonical API error envelope returned by the API.

**object**

**code**

required

*Code*

HTTP status code

integer

Allowed values: 400 401 403 404 409 422 426 429 500 502 504

**detail**

required

*Detail*

Human-readable error message

string

**errors**

Any of:

<a id="tab-panel-116-0"></a>

**Array\<object\>**

Array\<object\>

*ValidationErrorItem*

**object**

**loc**

required

*Loc*

Where the validation error occurred

Array

**msg**

required

*Msg*

Human-readable validation message

string

**type**

required

*Type*

Machine-readable validation error type

string

<a id="tab-panel-116-1"></a>

**null**

null

**type**

required

*Type*

Stable machine-readable error type

string

Allowed values: already\_exists\_error app\_error authentication\_error conflict\_error aws\_error configuration\_error database\_error dynamodb\_error e2b\_error e2b\_rate\_limit\_error expired\_signature\_error expired\_token\_error forbidden\_error group\_error invalid\_error invalid\_flag\_error invalid\_username\_error mail\_error member\_exists\_error member\_limit\_exceeded\_error migration\_lock\_timeout\_error not\_found\_error oauth\_config\_error org\_sandbox\_capacity\_exceeded\_error bad\_gateway\_error gateway\_timeout\_error s3\_error server\_error task\_error stripe\_error task\_set\_not\_found token\_error upgrade\_required\_error usage\_limit\_exceeded\_error user\_suspended user\_verification\_error validation\_error

##### Example

```json
{
  "code": 401,
  "detail": "Authentication failed",
  "type": "authentication_error"
}
```

<a id="422"></a>

### 422

Validation error

application/json

*APIErrorPayload*

Canonical API error envelope returned by the API.

**object**

**code**

required

*Code*

HTTP status code

integer

Allowed values: 400 401 403 404 409 422 426 429 500 502 504

**detail**

required

*Detail*

Human-readable error message

string

**errors**

Any of:

<a id="tab-panel-117-0"></a>

**Array\<object\>**

Array\<object\>

*ValidationErrorItem*

**object**

**loc**

required

*Loc*

Where the validation error occurred

Array

**msg**

required

*Msg*

Human-readable validation message

string

**type**

required

*Type*

Machine-readable validation error type

string

<a id="tab-panel-117-1"></a>

**null**

null

**type**

required

*Type*

Stable machine-readable error type

string

Allowed values: already\_exists\_error app\_error authentication\_error conflict\_error aws\_error configuration\_error database\_error dynamodb\_error e2b\_error e2b\_rate\_limit\_error expired\_signature\_error expired\_token\_error forbidden\_error group\_error invalid\_error invalid\_flag\_error invalid\_username\_error mail\_error member\_exists\_error member\_limit\_exceeded\_error migration\_lock\_timeout\_error not\_found\_error oauth\_config\_error org\_sandbox\_capacity\_exceeded\_error bad\_gateway\_error gateway\_timeout\_error s3\_error server\_error task\_error stripe\_error task\_set\_not\_found token\_error upgrade\_required\_error usage\_limit\_exceeded\_error user\_suspended user\_verification\_error validation\_error

##### Example

```json
{
  "code": 401,
  "detail": "Authentication failed",
  "type": "authentication_error"
}
```

<a id="426"></a>

### 426

Upgrade required

application/json

*APIErrorPayload*

Canonical API error envelope returned by the API.

**object**

**code**

required

*Code*

HTTP status code

integer

Allowed values: 400 401 403 404 409 422 426 429 500 502 504

**detail**

required

*Detail*

Human-readable error message

string

**errors**

Any of:

<a id="tab-panel-118-0"></a>

**Array\<object\>**

Array\<object\>

*ValidationErrorItem*

**object**

**loc**

required

*Loc*

Where the validation error occurred

Array

**msg**

required

*Msg*

Human-readable validation message

string

**type**

required

*Type*

Machine-readable validation error type

string

<a id="tab-panel-118-1"></a>

**null**

null

**type**

required

*Type*

Stable machine-readable error type

string

Allowed values: already\_exists\_error app\_error authentication\_error conflict\_error aws\_error configuration\_error database\_error dynamodb\_error e2b\_error e2b\_rate\_limit\_error expired\_signature\_error expired\_token\_error forbidden\_error group\_error invalid\_error invalid\_flag\_error invalid\_username\_error mail\_error member\_exists\_error member\_limit\_exceeded\_error migration\_lock\_timeout\_error not\_found\_error oauth\_config\_error org\_sandbox\_capacity\_exceeded\_error bad\_gateway\_error gateway\_timeout\_error s3\_error server\_error task\_error stripe\_error task\_set\_not\_found token\_error upgrade\_required\_error usage\_limit\_exceeded\_error user\_suspended user\_verification\_error validation\_error

##### Example

```json
{
  "code": 401,
  "detail": "Authentication failed",
  "type": "authentication_error"
}
```

<a id="429"></a>

### 429

Rate limited

application/json

*APIErrorPayload*

Canonical API error envelope returned by the API.

**object**

**code**

required

*Code*

HTTP status code

integer

Allowed values: 400 401 403 404 409 422 426 429 500 502 504

**detail**

required

*Detail*

Human-readable error message

string

**errors**

Any of:

<a id="tab-panel-119-0"></a>

**Array\<object\>**

Array\<object\>

*ValidationErrorItem*

**object**

**loc**

required

*Loc*

Where the validation error occurred

Array

**msg**

required

*Msg*

Human-readable validation message

string

**type**

required

*Type*

Machine-readable validation error type

string

<a id="tab-panel-119-1"></a>

**null**

null

**type**

required

*Type*

Stable machine-readable error type

string

Allowed values: already\_exists\_error app\_error authentication\_error conflict\_error aws\_error configuration\_error database\_error dynamodb\_error e2b\_error e2b\_rate\_limit\_error expired\_signature\_error expired\_token\_error forbidden\_error group\_error invalid\_error invalid\_flag\_error invalid\_username\_error mail\_error member\_exists\_error member\_limit\_exceeded\_error migration\_lock\_timeout\_error not\_found\_error oauth\_config\_error org\_sandbox\_capacity\_exceeded\_error bad\_gateway\_error gateway\_timeout\_error s3\_error server\_error task\_error stripe\_error task\_set\_not\_found token\_error upgrade\_required\_error usage\_limit\_exceeded\_error user\_suspended user\_verification\_error validation\_error

##### Example

```json
{
  "code": 401,
  "detail": "Authentication failed",
  "type": "authentication_error"
}
```

<a id="500"></a>

### 500

Internal server error

application/json

*APIErrorPayload*

Canonical API error envelope returned by the API.

**object**

**code**

required

*Code*

HTTP status code

integer

Allowed values: 400 401 403 404 409 422 426 429 500 502 504

**detail**

required

*Detail*

Human-readable error message

string

**errors**

Any of:

<a id="tab-panel-120-0"></a>

**Array\<object\>**

Array\<object\>

*ValidationErrorItem*

**object**

**loc**

required

*Loc*

Where the validation error occurred

Array

**msg**

required

*Msg*

Human-readable validation message

string

**type**

required

*Type*

Machine-readable validation error type

string

<a id="tab-panel-120-1"></a>

**null**

null

**type**

required

*Type*

Stable machine-readable error type

string

Allowed values: already\_exists\_error app\_error authentication\_error conflict\_error aws\_error configuration\_error database\_error dynamodb\_error e2b\_error e2b\_rate\_limit\_error expired\_signature\_error expired\_token\_error forbidden\_error group\_error invalid\_error invalid\_flag\_error invalid\_username\_error mail\_error member\_exists\_error member\_limit\_exceeded\_error migration\_lock\_timeout\_error not\_found\_error oauth\_config\_error org\_sandbox\_capacity\_exceeded\_error bad\_gateway\_error gateway\_timeout\_error s3\_error server\_error task\_error stripe\_error task\_set\_not\_found token\_error upgrade\_required\_error usage\_limit\_exceeded\_error user\_suspended user\_verification\_error validation\_error

##### Example

```json
{
  "code": 401,
  "detail": "Authentication failed",
  "type": "authentication_error"
}
```

<a id="502"></a>

### 502

Bad gateway

application/json

*APIErrorPayload*

Canonical API error envelope returned by the API.

**object**

**code**

required

*Code*

HTTP status code

integer

Allowed values: 400 401 403 404 409 422 426 429 500 502 504

**detail**

required

*Detail*

Human-readable error message

string

**errors**

Any of:

<a id="tab-panel-121-0"></a>

**Array\<object\>**

Array\<object\>

*ValidationErrorItem*

**object**

**loc**

required

*Loc*

Where the validation error occurred

Array

**msg**

required

*Msg*

Human-readable validation message

string

**type**

required

*Type*

Machine-readable validation error type

string

<a id="tab-panel-121-1"></a>

**null**

null

**type**

required

*Type*

Stable machine-readable error type

string

Allowed values: already\_exists\_error app\_error authentication\_error conflict\_error aws\_error configuration\_error database\_error dynamodb\_error e2b\_error e2b\_rate\_limit\_error expired\_signature\_error expired\_token\_error forbidden\_error group\_error invalid\_error invalid\_flag\_error invalid\_username\_error mail\_error member\_exists\_error member\_limit\_exceeded\_error migration\_lock\_timeout\_error not\_found\_error oauth\_config\_error org\_sandbox\_capacity\_exceeded\_error bad\_gateway\_error gateway\_timeout\_error s3\_error server\_error task\_error stripe\_error task\_set\_not\_found token\_error upgrade\_required\_error usage\_limit\_exceeded\_error user\_suspended user\_verification\_error validation\_error

##### Example

```json
{
  "code": 401,
  "detail": "Authentication failed",
  "type": "authentication_error"
}
```

<a id="504"></a>

### 504

Gateway timeout

application/json

*APIErrorPayload*

Canonical API error envelope returned by the API.

**object**

**code**

required

*Code*

HTTP status code

integer

Allowed values: 400 401 403 404 409 422 426 429 500 502 504

**detail**

required

*Detail*

Human-readable error message

string

**errors**

Any of:

<a id="tab-panel-122-0"></a>

**Array\<object\>**

Array\<object\>

*ValidationErrorItem*

**object**

**loc**

required

*Loc*

Where the validation error occurred

Array

**msg**

required

*Msg*

Human-readable validation message

string

**type**

required

*Type*

Machine-readable validation error type

string

<a id="tab-panel-122-1"></a>

**null**

null

**type**

required

*Type*

Stable machine-readable error type

string

Allowed values: already\_exists\_error app\_error authentication\_error conflict\_error aws\_error configuration\_error database\_error dynamodb\_error e2b\_error e2b\_rate\_limit\_error expired\_signature\_error expired\_token\_error forbidden\_error group\_error invalid\_error invalid\_flag\_error invalid\_username\_error mail\_error member\_exists\_error member\_limit\_exceeded\_error migration\_lock\_timeout\_error not\_found\_error oauth\_config\_error org\_sandbox\_capacity\_exceeded\_error bad\_gateway\_error gateway\_timeout\_error s3\_error server\_error task\_error stripe\_error task\_set\_not\_found token\_error upgrade\_required\_error usage\_limit\_exceeded\_error user\_suspended user\_verification\_error validation\_error

##### Example

```json
{
  "code": 401,
  "detail": "Authentication failed",
  "type": "authentication_error"
}
```
