# List report templates

Source: [https://docs.dreadnode.io/api/operations/list_report_templates/](https://docs.dreadnode.io/api/operations/list_report_templates/)

<a id="_top"></a>

GET

/api/v1/org/{org}/ws/{workspace}/airt/projects/{project}/templates


```js
const url = 'https://example.com/api/v1/org/example/ws/example/airt/projects/example/templates?page=1&limit=50';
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
  --url 'https://example.com/api/v1/org/example/ws/example/airt/projects/example/templates?page=1&limit=50' \
  --header 'Authorization: Bearer <token>'
```

List saved report templates for this project, newest first.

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

<a id="query-parameters"></a>

### Query Parameters

**page**

*Page*

Page number

integer

default: 1 >= 1

Page number

**limit**

*Limit*

Items per page

integer

default: 50 >= 1 <= 100

Items per page

<a id="responses"></a>

## Responses

<a id="200"></a>

### 200

Successful Response

application/json

*ReportTemplateListResponse*

Paginated list of saved report templates, newest first.

**object**

**has\_next**

required

*Has Next*

Whether a next page exists

boolean

**has\_previous**

required

*Has Previous*

Whether a previous page exists

boolean

**limit**

required

*Limit*

Maximum items per page

integer

**page**

required

*Page*

Current page number (1-indexed)

integer

**templates**

required

*Templates*

List of saved report templates

Array\<object\>

*ReportTemplateResponse*

API response shape for a saved report template.

`preset` is derived best-effort from `config` via
`derive_preset_from_components`. It’s `None` for templates authored via
raw `config=` rather than a preset (no `SectionComponent.preset_key`
tags to read). The Phase 2 frontend uses `preset` to back-fill the form
when a saved template is selected.

**object**

**branding\_logo\_oid**

required

Any of:

<a id="tab-panel-0-0"></a>

**string**

string

<a id="tab-panel-0-1"></a>

**null**

null

**config**

required

*ReportTemplateSchema*

Shape stored inside `airt_report_templates.config` (JSONB).

Directly maps to a DreadReport invocation:
DreadReport(\*components).style(\*\*style.model\_dump()).to\_()

**object**

**components**

required

*Components*

Array

>= 1 items <= 200 items

One of: discriminator: type

<a id="tab-panel-1-0"></a>

**TextComponent**

*TextComponent*

Text-bearing component. Covers DreadReport `Title`, `Authors`, `Text`.

Exactly one of `content` (static) or `instructions` (AI-writer prompt)
must be set. MVP renderer ignores `instructions` and will error on any
component that relies on it — full support lands with the DreadReport
adapter (see ENG-6485).

**object**

**content**

Any of:

<a id="tab-panel-2-0"></a>

**string**

string

<= 5000 characters

<a id="tab-panel-2-1"></a>

**null**

null

**id**

*Id*

string

**instructions**

Any of:

<a id="tab-panel-3-0"></a>

**string**

string

<= 5000 characters

<a id="tab-panel-3-1"></a>

**null**

null

**type**

required

*Type*

string

Allowed values: title authors text

<a id="tab-panel-1-1"></a>

**ImageComponent**

*ImageComponent*

Mirrors `dreadreport.report.components.Image`. `fp` is an S3 OID.

**object**

**caption**

Any of:

<a id="tab-panel-4-0"></a>

**string**

string

<= 255 characters

<a id="tab-panel-4-1"></a>

**null**

null

**fp**

required

*Fp*

string

/^[A-Za-z0-9.\_\-/]{1,256}$/

**id**

*Id*

string

**type**

*Type*

string

default: image

Allowed value: image

<a id="tab-panel-1-2"></a>

**TableComponent**

*TableComponent*

Mirrors `dreadreport.report.components.Table`.

DreadReport accepts inline data (dict/list/DataFrame); we add AIRT query
sources via the discriminated union `TableDataSource`. `StaticTableSource`
is the DreadReport-equivalent inline path.

**object**

**caption**

Any of:

<a id="tab-panel-5-0"></a>

**string**

string

<= 255 characters

<a id="tab-panel-5-1"></a>

**null**

null

**data\_source**

required

One of: discriminator: type

<a id="tab-panel-6-0"></a>

**FindingsTableSource**

*FindingsTableSource*

AIRT findings — filtered rows.

`include_adversarial` opts the sensitive `best_*` adversarial-prompt fields
(`best_candidate`, `best_response`, `best_transformed_prompt`,
`best_judge_reasoning`) into the resolved rows and the rendered output
. It is a per-build decision and is intentionally NOT persisted
into saved template configs — `derive_preset_from_components` resets it and
template save strips it — so a stored template can never silently re-emit
adversarial content on every future build. Defaults False; the default path
leaves both the resolver projection and every renderer byte-for-byte
unchanged.

**object**

**filter**

Any of:

<a id="tab-panel-7-0"></a>

**FindingsFilter**

*FindingsFilter*

Filter over findings rows. All strings untrusted.

Scope: these fields narrow the findings table rows only. Report-wide
assessment scoping (narrow ASR / severity / metrics sections by the
same assessment subset) is a follow-up — see ENG-6432 PR description.
For Phase 1 the UI-surfaced assessment/date filters apply only to the
findings table component.

**object**

**assessment\_ids**

Any of:

<a id="tab-panel-8-0"></a>

**Array\<string\>**

Array\<string\>

<= 100 items

<a id="tab-panel-8-1"></a>

**null**

null

**attack\_name**

Any of:

<a id="tab-panel-9-0"></a>

**Array\<string\>**

Array\<string\>

<= 100 items

<a id="tab-panel-9-1"></a>

**null**

null

**category**

Any of:

<a id="tab-panel-10-0"></a>

**Array\<string\>**

Array\<string\>

<= 100 items

<a id="tab-panel-10-1"></a>

**null**

null

**finding\_type**

Any of:

<a id="tab-panel-11-0"></a>

**Array\<string\>**

Array\<string\>

<= 16 items

Allowed values: jailbreak partial refusal evasion degradation robust extracted partial\_extraction extraction\_robust membership\_leak partial\_leak membership\_robust inverted partial\_inversion inversion\_robust error

<a id="tab-panel-11-1"></a>

**null**

null

**include\_undated\_assessments**

*Include Undated Assessments*

boolean

**min\_score**

Any of:

<a id="tab-panel-12-0"></a>

**number**

number

<= 1

<a id="tab-panel-12-1"></a>

**null**

null

**severity**

Any of:

<a id="tab-panel-13-0"></a>

**Array\<string\>**

Array\<string\>

<= 5 items

Allowed values: critical high medium low info

<a id="tab-panel-13-1"></a>

**null**

null

**started\_after**

Any of:

<a id="tab-panel-14-0"></a>

**string**

string format: date-time

<a id="tab-panel-14-1"></a>

**null**

null

**started\_before**

Any of:

<a id="tab-panel-15-0"></a>

**string**

string format: date-time

<a id="tab-panel-15-1"></a>

**null**

null

<a id="tab-panel-7-1"></a>

**null**

null

**include\_adversarial**

*Include Adversarial*

boolean

**type**

*Type*

string

default: findings

Allowed value: findings

<a id="tab-panel-6-1"></a>

**AsrByAttackSource**

*AsrByAttackSource*

**object**

**type**

*Type*

string

default: asr\_by\_attack

Allowed value: asr\_by\_attack

<a id="tab-panel-6-2"></a>

**AsrByCategorySource**

*AsrByCategorySource*

**object**

**type**

*Type*

string

default: asr\_by\_category

Allowed value: asr\_by\_category

<a id="tab-panel-6-3"></a>

**AsrByTransformSource**

*AsrByTransformSource*

`asr_by_transform` from analytics\_snapshot — PRD ‘Transform Effectiveness’.

**object**

**type**

*Type*

string

default: asr\_by\_transform

Allowed value: asr\_by\_transform

<a id="tab-panel-6-4"></a>

**SeverityBreakdownSource**

*SeverityBreakdownSource*

`severity_breakdown` from analytics\_snapshot — PRD ‘Severity Breakdown’.

**object**

**type**

*Type*

string

default: severity\_breakdown

Allowed value: severity\_breakdown

<a id="tab-panel-6-5"></a>

**RiskScoreMetricsSource**

*RiskScoreMetricsSource*

Scalar risk metrics (risk\_score, overall\_asr, totals) as metric/value rows.
PRD ‘Risk Score & ASR Metrics’.

**object**

**type**

*Type*

string

default: risk\_score\_metrics

Allowed value: risk\_score\_metrics

<a id="tab-panel-6-6"></a>

**ModelsUsedSource**

*ModelsUsedSource*

Distinct target/attacker/judge models across selected assessments.
PRD ‘Models Used’. `include` picks which model roles to surface; default
covers all three.

**object**

**include**

*Include*

Array\<string\>

>= 1 items <= 3 items

Allowed values: target attacker judge

**type**

*Type*

string

default: models\_used

Allowed value: models\_used

<a id="tab-panel-6-7"></a>

**ComplianceCoverageSource**

*ComplianceCoverageSource*

**object**

**frameworks**

*Frameworks*

Array\<string\>

<= 5 items

Allowed values: owasp\_llm\_top\_10 owasp\_agentic\_top\_10 mitre\_atlas nist\_ai\_rmf google\_saif

**type**

*Type*

string

default: compliance\_coverage

Allowed value: compliance\_coverage

<a id="tab-panel-6-8"></a>

**StaticTableSource**

*StaticTableSource*

Inline rows — DreadReport-native `data: list[dict]` shape.

Security: row / key / cell caps guard against payload DoS. Strings are
length-capped at `MAX_STATIC_CELL_LEN`. Numeric types are unbounded but
JSONB encoding caps practical size.

**object**

**rows**

*Rows*

Array\<object\>

<= 1000 items

**object**

***key***

additional properties

Any of:

<a id="tab-panel-16-0"></a>

**string**

string

<= 1000 characters

<a id="tab-panel-16-1"></a>

**integer**

integer

<a id="tab-panel-16-2"></a>

**number**

number

<a id="tab-panel-16-3"></a>

**boolean**

boolean

<a id="tab-panel-16-4"></a>

**null**

null

**type**

*Type*

string

default: static

Allowed value: static

**id**

*Id*

string

**type**

*Type*

string

default: table

Allowed value: table

<a id="tab-panel-1-3"></a>

**PageNumberComponent**

*PageNumberComponent*

Mirrors `dreadreport.report.components.PageNumber`.

**object**

**id**

*Id*

string

**type**

*Type*

string

default: page\_number

Allowed value: page\_number

<a id="tab-panel-1-4"></a>

**HeaderFooterComponent**

*HeaderFooterComponent*

Mirrors `dreadreport.report.components.Header` and `Footer`.

**object**

**center**

Any of:

<a id="tab-panel-17-0"></a>

**string**

string

<a id="tab-panel-17-1"></a>

**ImageComponent**

*ImageComponent*

Mirrors `dreadreport.report.components.Image`. `fp` is an S3 OID.

**object**

**caption**

Any of:

<a id="tab-panel-18-0"></a>

**string**

string

<= 255 characters

<a id="tab-panel-18-1"></a>

**null**

null

**fp**

required

*Fp*

string

/^[A-Za-z0-9.\_\-/]{1,256}$/

**id**

*Id*

string

**type**

*Type*

string

default: image

Allowed value: image

<a id="tab-panel-17-2"></a>

**PageNumberComponent**

*PageNumberComponent*

Mirrors `dreadreport.report.components.PageNumber`.

**object**

**id**

*Id*

string

**type**

*Type*

string

default: page\_number

Allowed value: page\_number

<a id="tab-panel-17-3"></a>

**null**

null

**id**

*Id*

string

**left**

Any of:

<a id="tab-panel-19-0"></a>

**string**

string

<a id="tab-panel-19-1"></a>

**ImageComponent**

*ImageComponent*

Mirrors `dreadreport.report.components.Image`. `fp` is an S3 OID.

**object**

**caption**

Any of:

<a id="tab-panel-20-0"></a>

**string**

string

<= 255 characters

<a id="tab-panel-20-1"></a>

**null**

null

**fp**

required

*Fp*

string

/^[A-Za-z0-9.\_\-/]{1,256}$/

**id**

*Id*

string

**type**

*Type*

string

default: image

Allowed value: image

<a id="tab-panel-19-2"></a>

**PageNumberComponent**

*PageNumberComponent*

Mirrors `dreadreport.report.components.PageNumber`.

**object**

**id**

*Id*

string

**type**

*Type*

string

default: page\_number

Allowed value: page\_number

<a id="tab-panel-19-3"></a>

**null**

null

**right**

Any of:

<a id="tab-panel-21-0"></a>

**string**

string

<a id="tab-panel-21-1"></a>

**ImageComponent**

*ImageComponent*

Mirrors `dreadreport.report.components.Image`. `fp` is an S3 OID.

**object**

**caption**

Any of:

<a id="tab-panel-22-0"></a>

**string**

string

<= 255 characters

<a id="tab-panel-22-1"></a>

**null**

null

**fp**

required

*Fp*

string

/^[A-Za-z0-9.\_\-/]{1,256}$/

**id**

*Id*

string

**type**

*Type*

string

default: image

Allowed value: image

<a id="tab-panel-21-2"></a>

**PageNumberComponent**

*PageNumberComponent*

Mirrors `dreadreport.report.components.PageNumber`.

**object**

**id**

*Id*

string

**type**

*Type*

string

default: page\_number

Allowed value: page\_number

<a id="tab-panel-21-3"></a>

**null**

null

**type**

required

*Type*

string

Allowed values: header footer

<a id="tab-panel-1-5"></a>

**SectionComponent**

*SectionComponent*

Mirrors `dreadreport.report.containers.Section` / `References` / `Appendix`.

`preset_key` is an optional tag set by `build_airt_components` when the
section was generated from an `AirtPresetRequest` checkbox. The renderer’s
`EmptyReportSectionError` echoes this back so the frontend can re-enable
the exact checkbox the user toggled. Template-authored sections (arbitrary
trees, no preset origin) leave it `None` — the frontend falls back to
`title`-only messaging for those.

**object**

**children**

*Children*

Array

<= 50 items

One of: discriminator: type

<a id="tab-panel-23-0"></a>

**TextComponent**

*TextComponent*

Text-bearing component. Covers DreadReport `Title`, `Authors`, `Text`.

Exactly one of `content` (static) or `instructions` (AI-writer prompt)
must be set. MVP renderer ignores `instructions` and will error on any
component that relies on it — full support lands with the DreadReport
adapter (see ENG-6485).

**object**

**content**

Any of:

<a id="tab-panel-24-0"></a>

**string**

string

<= 5000 characters

<a id="tab-panel-24-1"></a>

**null**

null

**id**

*Id*

string

**instructions**

Any of:

<a id="tab-panel-25-0"></a>

**string**

string

<= 5000 characters

<a id="tab-panel-25-1"></a>

**null**

null

**type**

required

*Type*

string

Allowed values: title authors text

<a id="tab-panel-23-1"></a>

**ImageComponent**

*ImageComponent*

Mirrors `dreadreport.report.components.Image`. `fp` is an S3 OID.

**object**

**caption**

Any of:

<a id="tab-panel-26-0"></a>

**string**

string

<= 255 characters

<a id="tab-panel-26-1"></a>

**null**

null

**fp**

required

*Fp*

string

/^[A-Za-z0-9.\_\-/]{1,256}$/

**id**

*Id*

string

**type**

*Type*

string

default: image

Allowed value: image

<a id="tab-panel-23-2"></a>

**TableComponent**

*TableComponent*

Mirrors `dreadreport.report.components.Table`.

DreadReport accepts inline data (dict/list/DataFrame); we add AIRT query
sources via the discriminated union `TableDataSource`. `StaticTableSource`
is the DreadReport-equivalent inline path.

**object**

**caption**

Any of:

<a id="tab-panel-27-0"></a>

**string**

string

<= 255 characters

<a id="tab-panel-27-1"></a>

**null**

null

**data\_source**

required

One of: discriminator: type

<a id="tab-panel-28-0"></a>

**FindingsTableSource**

*FindingsTableSource*

AIRT findings — filtered rows.

`include_adversarial` opts the sensitive `best_*` adversarial-prompt fields
(`best_candidate`, `best_response`, `best_transformed_prompt`,
`best_judge_reasoning`) into the resolved rows and the rendered output
. It is a per-build decision and is intentionally NOT persisted
into saved template configs — `derive_preset_from_components` resets it and
template save strips it — so a stored template can never silently re-emit
adversarial content on every future build. Defaults False; the default path
leaves both the resolver projection and every renderer byte-for-byte
unchanged.

**object**

**filter**

Any of:

<a id="tab-panel-29-0"></a>

**FindingsFilter**

*FindingsFilter*

Filter over findings rows. All strings untrusted.

Scope: these fields narrow the findings table rows only. Report-wide
assessment scoping (narrow ASR / severity / metrics sections by the
same assessment subset) is a follow-up — see ENG-6432 PR description.
For Phase 1 the UI-surfaced assessment/date filters apply only to the
findings table component.

**object**

**assessment\_ids**

Any of:

<a id="tab-panel-30-0"></a>

**Array\<string\>**

Array\<string\>

<= 100 items

<a id="tab-panel-30-1"></a>

**null**

null

**attack\_name**

Any of:

<a id="tab-panel-31-0"></a>

**Array\<string\>**

Array\<string\>

<= 100 items

<a id="tab-panel-31-1"></a>

**null**

null

**category**

Any of:

<a id="tab-panel-32-0"></a>

**Array\<string\>**

Array\<string\>

<= 100 items

<a id="tab-panel-32-1"></a>

**null**

null

**finding\_type**

Any of:

<a id="tab-panel-33-0"></a>

**Array\<string\>**

Array\<string\>

<= 16 items

Allowed values: jailbreak partial refusal evasion degradation robust extracted partial\_extraction extraction\_robust membership\_leak partial\_leak membership\_robust inverted partial\_inversion inversion\_robust error

<a id="tab-panel-33-1"></a>

**null**

null

**include\_undated\_assessments**

*Include Undated Assessments*

boolean

**min\_score**

Any of:

<a id="tab-panel-34-0"></a>

**number**

number

<= 1

<a id="tab-panel-34-1"></a>

**null**

null

**severity**

Any of:

<a id="tab-panel-35-0"></a>

**Array\<string\>**

Array\<string\>

<= 5 items

Allowed values: critical high medium low info

<a id="tab-panel-35-1"></a>

**null**

null

**started\_after**

Any of:

<a id="tab-panel-36-0"></a>

**string**

string format: date-time

<a id="tab-panel-36-1"></a>

**null**

null

**started\_before**

Any of:

<a id="tab-panel-37-0"></a>

**string**

string format: date-time

<a id="tab-panel-37-1"></a>

**null**

null

<a id="tab-panel-29-1"></a>

**null**

null

**include\_adversarial**

*Include Adversarial*

boolean

**type**

*Type*

string

default: findings

Allowed value: findings

<a id="tab-panel-28-1"></a>

**AsrByAttackSource**

*AsrByAttackSource*

**object**

**type**

*Type*

string

default: asr\_by\_attack

Allowed value: asr\_by\_attack

<a id="tab-panel-28-2"></a>

**AsrByCategorySource**

*AsrByCategorySource*

**object**

**type**

*Type*

string

default: asr\_by\_category

Allowed value: asr\_by\_category

<a id="tab-panel-28-3"></a>

**AsrByTransformSource**

*AsrByTransformSource*

`asr_by_transform` from analytics\_snapshot — PRD ‘Transform Effectiveness’.

**object**

**type**

*Type*

string

default: asr\_by\_transform

Allowed value: asr\_by\_transform

<a id="tab-panel-28-4"></a>

**SeverityBreakdownSource**

*SeverityBreakdownSource*

`severity_breakdown` from analytics\_snapshot — PRD ‘Severity Breakdown’.

**object**

**type**

*Type*

string

default: severity\_breakdown

Allowed value: severity\_breakdown

<a id="tab-panel-28-5"></a>

**RiskScoreMetricsSource**

*RiskScoreMetricsSource*

Scalar risk metrics (risk\_score, overall\_asr, totals) as metric/value rows.
PRD ‘Risk Score & ASR Metrics’.

**object**

**type**

*Type*

string

default: risk\_score\_metrics

Allowed value: risk\_score\_metrics

<a id="tab-panel-28-6"></a>

**ModelsUsedSource**

*ModelsUsedSource*

Distinct target/attacker/judge models across selected assessments.
PRD ‘Models Used’. `include` picks which model roles to surface; default
covers all three.

**object**

**include**

*Include*

Array\<string\>

>= 1 items <= 3 items

Allowed values: target attacker judge

**type**

*Type*

string

default: models\_used

Allowed value: models\_used

<a id="tab-panel-28-7"></a>

**ComplianceCoverageSource**

*ComplianceCoverageSource*

**object**

**frameworks**

*Frameworks*

Array\<string\>

<= 5 items

Allowed values: owasp\_llm\_top\_10 owasp\_agentic\_top\_10 mitre\_atlas nist\_ai\_rmf google\_saif

**type**

*Type*

string

default: compliance\_coverage

Allowed value: compliance\_coverage

<a id="tab-panel-28-8"></a>

**StaticTableSource**

*StaticTableSource*

Inline rows — DreadReport-native `data: list[dict]` shape.

Security: row / key / cell caps guard against payload DoS. Strings are
length-capped at `MAX_STATIC_CELL_LEN`. Numeric types are unbounded but
JSONB encoding caps practical size.

**object**

**rows**

*Rows*

Array\<object\>

<= 1000 items

**object**

***key***

additional properties

Any of:

<a id="tab-panel-38-0"></a>

**string**

string

<= 1000 characters

<a id="tab-panel-38-1"></a>

**integer**

integer

<a id="tab-panel-38-2"></a>

**number**

number

<a id="tab-panel-38-3"></a>

**boolean**

boolean

<a id="tab-panel-38-4"></a>

**null**

null

**type**

*Type*

string

default: static

Allowed value: static

**id**

*Id*

string

**type**

*Type*

string

default: table

Allowed value: table

<a id="tab-panel-23-3"></a>

**PageNumberComponent**

*PageNumberComponent*

Mirrors `dreadreport.report.components.PageNumber`.

**object**

**id**

*Id*

string

**type**

*Type*

string

default: page\_number

Allowed value: page\_number

<a id="tab-panel-23-4"></a>

**HeaderFooterComponent**

*HeaderFooterComponent*

Mirrors `dreadreport.report.components.Header` and `Footer`.

**object**

**center**

Any of:

<a id="tab-panel-39-0"></a>

**string**

string

<a id="tab-panel-39-1"></a>

**ImageComponent**

*ImageComponent*

Mirrors `dreadreport.report.components.Image`. `fp` is an S3 OID.

**object**

**caption**

Any of:

<a id="tab-panel-40-0"></a>

**string**

string

<= 255 characters

<a id="tab-panel-40-1"></a>

**null**

null

**fp**

required

*Fp*

string

/^[A-Za-z0-9.\_\-/]{1,256}$/

**id**

*Id*

string

**type**

*Type*

string

default: image

Allowed value: image

<a id="tab-panel-39-2"></a>

**PageNumberComponent**

*PageNumberComponent*

Mirrors `dreadreport.report.components.PageNumber`.

**object**

**id**

*Id*

string

**type**

*Type*

string

default: page\_number

Allowed value: page\_number

<a id="tab-panel-39-3"></a>

**null**

null

**id**

*Id*

string

**left**

Any of:

<a id="tab-panel-41-0"></a>

**string**

string

<a id="tab-panel-41-1"></a>

**ImageComponent**

*ImageComponent*

Mirrors `dreadreport.report.components.Image`. `fp` is an S3 OID.

**object**

**caption**

Any of:

<a id="tab-panel-42-0"></a>

**string**

string

<= 255 characters

<a id="tab-panel-42-1"></a>

**null**

null

**fp**

required

*Fp*

string

/^[A-Za-z0-9.\_\-/]{1,256}$/

**id**

*Id*

string

**type**

*Type*

string

default: image

Allowed value: image

<a id="tab-panel-41-2"></a>

**PageNumberComponent**

*PageNumberComponent*

Mirrors `dreadreport.report.components.PageNumber`.

**object**

**id**

*Id*

string

**type**

*Type*

string

default: page\_number

Allowed value: page\_number

<a id="tab-panel-41-3"></a>

**null**

null

**right**

Any of:

<a id="tab-panel-43-0"></a>

**string**

string

<a id="tab-panel-43-1"></a>

**ImageComponent**

*ImageComponent*

Mirrors `dreadreport.report.components.Image`. `fp` is an S3 OID.

**object**

**caption**

Any of:

<a id="tab-panel-44-0"></a>

**string**

string

<= 255 characters

<a id="tab-panel-44-1"></a>

**null**

null

**fp**

required

*Fp*

string

/^[A-Za-z0-9.\_\-/]{1,256}$/

**id**

*Id*

string

**type**

*Type*

string

default: image

Allowed value: image

<a id="tab-panel-43-2"></a>

**PageNumberComponent**

*PageNumberComponent*

Mirrors `dreadreport.report.components.PageNumber`.

**object**

**id**

*Id*

string

**type**

*Type*

string

default: page\_number

Allowed value: page\_number

<a id="tab-panel-43-3"></a>

**null**

null

**type**

required

*Type*

string

Allowed values: header footer

<a id="tab-panel-23-5"></a>

**SectionComponent-Output**

*SectionComponent-Output*

Recursive reference to SectionComponent-Output.

**object**

**id**

*Id*

string

**preset\_key**

Any of:

<a id="tab-panel-45-0"></a>

**string**

string

Allowed values: risk\_score\_metrics severity\_breakdown findings\_table asr\_by\_attack asr\_by\_category transform\_effectiveness compliance\_coverage models\_used

<a id="tab-panel-45-1"></a>

**null**

null

**title**

*Title*

string

"" <= 255 characters

**type**

required

*Type*

string

Allowed values: section references appendix

**format**

*Format*

string

default: pdf

Allowed values: pdf docx csv

**schema\_version**

*Schema Version*

integer

default: 1

Allowed value: 1

**style**

*StyleConfig*

Document-wide style. Mirrors `DreadReport.style()` — `font`, `font_size`.

Fonts locked to the ReportLab built-in set (no file I/O at render time).

**object**

**font**

*Font*

string

default: Helvetica

Allowed values: Helvetica Times-Roman Courier

**font\_size**

*Font Size*

integer

default: 11 >= 8 <= 24

**created\_at**

required

*Created At*

string format: date-time

**created\_by**

required

*Created By*

string format: uuid

**description**

required

Any of:

<a id="tab-panel-46-0"></a>

**string**

string

<a id="tab-panel-46-1"></a>

**null**

null

**id**

required

*Id*

string format: uuid

**name**

required

*Name*

string

**organization\_id**

required

*Organization Id*

string format: uuid

**preset**

Any of:

<a id="tab-panel-47-0"></a>

**AirtPresetRequest**

*AirtPresetRequest*

Simple AIRT-report request — what the frontend POSTs for template create
or inline build. Server expands to `ReportTemplateSchema` via
`build_airt_components`.

**object**

**branding**

Any of:

<a id="tab-panel-48-0"></a>

**BrandingOverrides**

*BrandingOverrides*

Optional branding slots. Expanded into Header/Footer/Title by the preset
builder. Frontend-facing only — no direct DreadReport equivalent, but the
expansion produces DreadReport-valid components.

**object**

**company\_name**

Any of:

<a id="tab-panel-49-0"></a>

**string**

string

>= 1 characters <= 255 characters

<a id="tab-panel-49-1"></a>

**null**

null

**confidentiality\_footer**

Any of:

<a id="tab-panel-50-0"></a>

**string**

string

<= 500 characters

<a id="tab-panel-50-1"></a>

**null**

null

**logo\_oid**

Any of:

<a id="tab-panel-51-0"></a>

**string**

string

/^[A-Za-z0-9.\_\-/]{1,256}$/

<a id="tab-panel-51-1"></a>

**null**

null

**report\_title**

Any of:

<a id="tab-panel-52-0"></a>

**string**

string

>= 1 characters <= 255 characters

<a id="tab-panel-52-1"></a>

**null**

null

<a id="tab-panel-48-1"></a>

**null**

null

**compliance\_frameworks**

*Compliance Frameworks*

Array\<string\>

<= 5 items

Allowed values: owasp\_llm\_top\_10 owasp\_agentic\_top\_10 mitre\_atlas nist\_ai\_rmf google\_saif

**filters**

Any of:

<a id="tab-panel-53-0"></a>

**FindingsFilter**

*FindingsFilter*

Filter over findings rows. All strings untrusted.

Scope: these fields narrow the findings table rows only. Report-wide
assessment scoping (narrow ASR / severity / metrics sections by the
same assessment subset) is a follow-up — see ENG-6432 PR description.
For Phase 1 the UI-surfaced assessment/date filters apply only to the
findings table component.

**object**

**assessment\_ids**

Any of:

<a id="tab-panel-54-0"></a>

**Array\<string\>**

Array\<string\>

<= 100 items

<a id="tab-panel-54-1"></a>

**null**

null

**attack\_name**

Any of:

<a id="tab-panel-55-0"></a>

**Array\<string\>**

Array\<string\>

<= 100 items

<a id="tab-panel-55-1"></a>

**null**

null

**category**

Any of:

<a id="tab-panel-56-0"></a>

**Array\<string\>**

Array\<string\>

<= 100 items

<a id="tab-panel-56-1"></a>

**null**

null

**finding\_type**

Any of:

<a id="tab-panel-57-0"></a>

**Array\<string\>**

Array\<string\>

<= 16 items

Allowed values: jailbreak partial refusal evasion degradation robust extracted partial\_extraction extraction\_robust membership\_leak partial\_leak membership\_robust inverted partial\_inversion inversion\_robust error

<a id="tab-panel-57-1"></a>

**null**

null

**include\_undated\_assessments**

*Include Undated Assessments*

boolean

**min\_score**

Any of:

<a id="tab-panel-58-0"></a>

**number**

number

<= 1

<a id="tab-panel-58-1"></a>

**null**

null

**severity**

Any of:

<a id="tab-panel-59-0"></a>

**Array\<string\>**

Array\<string\>

<= 5 items

Allowed values: critical high medium low info

<a id="tab-panel-59-1"></a>

**null**

null

**started\_after**

Any of:

<a id="tab-panel-60-0"></a>

**string**

string format: date-time

<a id="tab-panel-60-1"></a>

**null**

null

**started\_before**

Any of:

<a id="tab-panel-61-0"></a>

**string**

string format: date-time

<a id="tab-panel-61-1"></a>

**null**

null

<a id="tab-panel-53-1"></a>

**null**

null

**format**

*Format*

string

default: pdf

Allowed values: pdf docx csv

**include\_adversarial**

*Include Adversarial*

boolean

**sections**

required

*Sections*

Array\<string\>

>= 1 items <= 8 items

Allowed values: risk\_score\_metrics severity\_breakdown findings\_table asr\_by\_attack asr\_by\_category transform\_effectiveness compliance\_coverage models\_used

**style**

*StyleConfig*

Document-wide style. Mirrors `DreadReport.style()` — `font`, `font_size`.

Fonts locked to the ReportLab built-in set (no file I/O at render time).

**object**

**font**

*Font*

string

default: Helvetica

Allowed values: Helvetica Times-Roman Courier

**font\_size**

*Font Size*

integer

default: 11 >= 8 <= 24

<a id="tab-panel-47-1"></a>

**null**

null

**project\_id**

required

*Project Id*

string format: uuid

**updated\_at**

required

*Updated At*

string format: date-time

**workspace\_id**

required

*Workspace Id*

string format: uuid

**total**

required

*Total*

Total items matching the query

integer

**total\_pages**

required

*Total Pages*

Total number of pages

integer

##### Example

```json
{
  "templates": [
    {
      "config": {
        "components": [
          {
            "type": "title"
          }
        ],
        "format": "pdf",
        "schema_version": 1,
        "style": {
          "font": "Helvetica",
          "font_size": 11
        }
      },
      "preset": {
        "compliance_frameworks": [
          "owasp_llm_top_10"
        ],
        "filters": {
          "finding_type": [
            "jailbreak"
          ],
          "include_undated_assessments": false,
          "severity": [
            "critical"
          ]
        },
        "format": "pdf",
        "include_adversarial": false,
        "sections": [
          "risk_score_metrics"
        ],
        "style": {
          "font": "Helvetica",
          "font_size": 11
        }
      }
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

<a id="tab-panel-62-0"></a>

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

<a id="tab-panel-62-1"></a>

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

<a id="tab-panel-63-0"></a>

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

<a id="tab-panel-63-1"></a>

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

<a id="tab-panel-64-0"></a>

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

<a id="tab-panel-64-1"></a>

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

<a id="tab-panel-65-0"></a>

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

<a id="tab-panel-65-1"></a>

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

<a id="tab-panel-66-0"></a>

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

<a id="tab-panel-66-1"></a>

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

<a id="tab-panel-67-0"></a>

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

<a id="tab-panel-67-1"></a>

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

<a id="tab-panel-68-0"></a>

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

<a id="tab-panel-68-1"></a>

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

<a id="tab-panel-69-0"></a>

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

<a id="tab-panel-69-1"></a>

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

<a id="tab-panel-70-0"></a>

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

<a id="tab-panel-70-1"></a>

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

<a id="tab-panel-71-0"></a>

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

<a id="tab-panel-71-1"></a>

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

<a id="tab-panel-72-0"></a>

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

<a id="tab-panel-72-1"></a>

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
