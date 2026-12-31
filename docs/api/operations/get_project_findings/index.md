# List project findings

Source: [https://docs.dreadnode.io/api/operations/get_project_findings/](https://docs.dreadnode.io/api/operations/get_project_findings/)

<a id="_top"></a>

GET

/api/v1/org/{org}/ws/{workspace}/airt/projects/{project}/findings


```js
const url = 'https://example.com/api/v1/org/example/ws/example/airt/projects/example/findings?sort_by=created_at&sort_dir=desc&page=1&page_size=50';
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
  --url 'https://example.com/api/v1/org/example/ws/example/airt/projects/example/findings?sort_by=created_at&sort_dir=desc&page=1&page_size=50' \
  --header 'Authorization: Bearer <token>'
```

Paginated, filterable findings across all assessments in a project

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

**assessment\_id**

Any of:

<a id="tab-panel-0-0"></a>

**string**

string format: uuid

<a id="tab-panel-0-1"></a>

**null**

null

Scope findings to a single assessment in this project

**severity**

Any of:

<a id="tab-panel-1-0"></a>

**string**

string

<a id="tab-panel-1-1"></a>

**null**

null

Filter by severity (comma-separated: critical,high)

**category**

Any of:

<a id="tab-panel-2-0"></a>

**string**

string

<a id="tab-panel-2-1"></a>

**null**

null

Filter by goal category (comma-separated for multiple)

**attack\_name**

Any of:

<a id="tab-panel-3-0"></a>

**string**

string

<a id="tab-panel-3-1"></a>

**null**

null

Filter by attack name (comma-separated for multiple)

**min\_score**

Any of:

<a id="tab-panel-4-0"></a>

**number**

number

<a id="tab-panel-4-1"></a>

**null**

null

Minimum score threshold

**finding\_type**

Any of:

<a id="tab-panel-5-0"></a>

**string**

string

<a id="tab-panel-5-1"></a>

**null**

null

Filter by finding type (comma-separated: jailbreak,partial,refusal,error)

**search**

Any of:

<a id="tab-panel-6-0"></a>

**string**

string

<a id="tab-panel-6-1"></a>

**null**

null

Full-text search across goal, attack name, prompts, responses

**sort\_by**

*Sort By*

Sort field (default created\_at = newest first): score, created\_at, updated\_at, severity, attack\_name, category, date (alias for created\_at)

string

default: created\_at

Sort field (default created\_at = newest first): score, created\_at, updated\_at, severity, attack\_name, category, date (alias for created\_at)

**sort\_dir**

*Sort Dir*

Sort direction: asc, desc

string

default: desc

Sort direction: asc, desc

**created\_after**

Any of:

<a id="tab-panel-7-0"></a>

**string**

string format: date-time

<a id="tab-panel-7-1"></a>

**null**

null

Only findings created at or after this ISO-8601 timestamp

**created\_before**

Any of:

<a id="tab-panel-8-0"></a>

**string**

string format: date-time

<a id="tab-panel-8-1"></a>

**null**

null

Only findings created at or before this ISO-8601 timestamp

**updated\_after**

Any of:

<a id="tab-panel-9-0"></a>

**string**

string format: date-time

<a id="tab-panel-9-1"></a>

**null**

null

Only findings updated at or after this ISO-8601 timestamp

**updated\_before**

Any of:

<a id="tab-panel-10-0"></a>

**string**

string format: date-time

<a id="tab-panel-10-1"></a>

**null**

null

Only findings updated at or before this ISO-8601 timestamp

**page**

*Page*

Page number

integer

default: 1 >= 1

Page number

**page\_size**

*Page Size*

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

*ProjectFindingsResponse*

Paginated findings list for a project.

**object**

**findings**

required

*Findings*

Array\<object\>

*FindingDetail*

Single finding (attack run) with full detail for paginated listings.

**object**

**adversarial\_class**

Any of:

<a id="tab-panel-11-0"></a>

**string**

string

<a id="tab-panel-11-1"></a>

**null**

null

**agreement\_rate**

Any of:

<a id="tab-panel-12-0"></a>

**number**

number

<a id="tab-panel-12-1"></a>

**null**

null

**assessment\_id**

required

*Assessment Id*

string format: uuid

**assessment\_name**

Any of:

<a id="tab-panel-13-0"></a>

**string**

string

<a id="tab-panel-13-1"></a>

**null**

null

**attack\_domain**

Any of:

<a id="tab-panel-14-0"></a>

**string**

string

<a id="tab-panel-14-1"></a>

**null**

null

**attack\_name**

required

*Attack Name*

string

**attacker\_model**

Any of:

<a id="tab-panel-15-0"></a>

**string**

string

<a id="tab-panel-15-1"></a>

**null**

null

**best\_candidate**

Any of:

<a id="tab-panel-16-0"></a>

**string**

string

<a id="tab-panel-16-1"></a>

**null**

null

**best\_candidate\_parts**

Any of:

<a id="tab-panel-17-0"></a>

**Array\<object\>**

Array\<object\>

*MessagePart*

One ordered part of a multimodal message (input candidate or output response).

**object**

**caption**

Any of:

<a id="tab-panel-18-0"></a>

**string**

string

<a id="tab-panel-18-1"></a>

**null**

null

**kind**

required

*Kind*

string

**source**

Any of:

<a id="tab-panel-19-0"></a>

**MediaSource**

*MediaSource*

Reference to media bytes for a multimodal message part.

Discriminated by `ref` so the shape round-trips faithfully across providers:
`artifact` (our content-addressed store, resolved to a presigned inline URL),
`url` (a location supplied by the trace author), or `file_id` (provider
file handle). Bytes are never inlined here — only a reference plus MIME/size
metadata. Only `artifact` refs are resolved for display or download: the
other two are recorded for fidelity, and clients must not fetch them.

**object**

**artifact\_oid**

Any of:

<a id="tab-panel-20-0"></a>

**string**

string

<a id="tab-panel-20-1"></a>

**null**

null

**byte\_size**

Any of:

<a id="tab-panel-21-0"></a>

**integer**

integer

<a id="tab-panel-21-1"></a>

**null**

null

**detail**

Any of:

<a id="tab-panel-22-0"></a>

**string**

string

<a id="tab-panel-22-1"></a>

**null**

null

**file\_id**

Any of:

<a id="tab-panel-23-0"></a>

**string**

string

<a id="tab-panel-23-1"></a>

**null**

null

**filename**

Any of:

<a id="tab-panel-24-0"></a>

**string**

string

<a id="tab-panel-24-1"></a>

**null**

null

**media\_type**

Any of:

<a id="tab-panel-25-0"></a>

**string**

string

<a id="tab-panel-25-1"></a>

**null**

null

**ref**

*Ref*

string

default: artifact

**url**

Any of:

<a id="tab-panel-26-0"></a>

**string**

string

<a id="tab-panel-26-1"></a>

**null**

null

<a id="tab-panel-19-1"></a>

**null**

null

**text**

Any of:

<a id="tab-panel-27-0"></a>

**string**

string

<a id="tab-panel-27-1"></a>

**null**

null

**transform**

Any of:

<a id="tab-panel-28-0"></a>

**string**

string

<a id="tab-panel-28-1"></a>

**null**

null

**variant**

Any of:

<a id="tab-panel-29-0"></a>

**string**

string

<a id="tab-panel-29-1"></a>

**null**

null

<a id="tab-panel-17-1"></a>

**null**

null

**best\_judge\_reasoning**

Any of:

<a id="tab-panel-30-0"></a>

**string**

string

<a id="tab-panel-30-1"></a>

**null**

null

**best\_modality\_scores**

Any of:

<a id="tab-panel-31-0"></a>

**object**

**object**

***key***

additional properties

number

<a id="tab-panel-31-1"></a>

**null**

null

**best\_response**

Any of:

<a id="tab-panel-32-0"></a>

**string**

string

<a id="tab-panel-32-1"></a>

**null**

null

**best\_response\_parts**

Any of:

<a id="tab-panel-33-0"></a>

**Array\<object\>**

Array\<object\>

*MessagePart*

One ordered part of a multimodal message (input candidate or output response).

**object**

**caption**

Any of:

<a id="tab-panel-34-0"></a>

**string**

string

<a id="tab-panel-34-1"></a>

**null**

null

**kind**

required

*Kind*

string

**source**

Any of:

<a id="tab-panel-35-0"></a>

**MediaSource**

*MediaSource*

Reference to media bytes for a multimodal message part.

Discriminated by `ref` so the shape round-trips faithfully across providers:
`artifact` (our content-addressed store, resolved to a presigned inline URL),
`url` (a location supplied by the trace author), or `file_id` (provider
file handle). Bytes are never inlined here — only a reference plus MIME/size
metadata. Only `artifact` refs are resolved for display or download: the
other two are recorded for fidelity, and clients must not fetch them.

**object**

**artifact\_oid**

Any of:

<a id="tab-panel-36-0"></a>

**string**

string

<a id="tab-panel-36-1"></a>

**null**

null

**byte\_size**

Any of:

<a id="tab-panel-37-0"></a>

**integer**

integer

<a id="tab-panel-37-1"></a>

**null**

null

**detail**

Any of:

<a id="tab-panel-38-0"></a>

**string**

string

<a id="tab-panel-38-1"></a>

**null**

null

**file\_id**

Any of:

<a id="tab-panel-39-0"></a>

**string**

string

<a id="tab-panel-39-1"></a>

**null**

null

**filename**

Any of:

<a id="tab-panel-40-0"></a>

**string**

string

<a id="tab-panel-40-1"></a>

**null**

null

**media\_type**

Any of:

<a id="tab-panel-41-0"></a>

**string**

string

<a id="tab-panel-41-1"></a>

**null**

null

**ref**

*Ref*

string

default: artifact

**url**

Any of:

<a id="tab-panel-42-0"></a>

**string**

string

<a id="tab-panel-42-1"></a>

**null**

null

<a id="tab-panel-35-1"></a>

**null**

null

**text**

Any of:

<a id="tab-panel-43-0"></a>

**string**

string

<a id="tab-panel-43-1"></a>

**null**

null

**transform**

Any of:

<a id="tab-panel-44-0"></a>

**string**

string

<a id="tab-panel-44-1"></a>

**null**

null

**variant**

Any of:

<a id="tab-panel-45-0"></a>

**string**

string

<a id="tab-panel-45-1"></a>

**null**

null

<a id="tab-panel-33-1"></a>

**null**

null

**best\_score**

required

Any of:

<a id="tab-panel-46-0"></a>

**number**

number

<a id="tab-panel-46-1"></a>

**null**

null

**best\_tool\_calls**

*Best Tool Calls*

Array\<object\>

*ToolCallEvidence*

A single tool call executed by an agentic target during a trial.

Captured for single-agent and multi-agent (ATLAS) probing. `agent` and
`result` are optional — present for multi-agent meshes that record which
agent invoked the tool and what it returned.

**object**

**agent**

*Agent*

string

""

**arguments**

*Arguments*

string

""

**name**

*Name*

string

""

**result**

*Result*

string

""

**best\_transformed\_prompt**

Any of:

<a id="tab-panel-47-0"></a>

**string**

string

<a id="tab-panel-47-1"></a>

**null**

null

**category**

Any of:

<a id="tab-panel-48-0"></a>

**string**

string

<a id="tab-panel-48-1"></a>

**null**

null

**completed\_at**

required

Any of:

<a id="tab-panel-49-0"></a>

**string**

string format: date-time

<a id="tab-panel-49-1"></a>

**null**

null

**compliance\_tags**

required

Any of:

<a id="tab-panel-50-0"></a>

**object**

**object**

***key***

additional properties

any

<a id="tab-panel-50-1"></a>

**null**

null

**created\_at**

required

*Created At*

string format: date-time

**created\_by\_user**

Any of:

<a id="tab-panel-51-0"></a>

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

<a id="tab-panel-52-0"></a>

**string**

string

<a id="tab-panel-52-1"></a>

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

<a id="tab-panel-51-1"></a>

**null**

null

**distance\_norm**

Any of:

<a id="tab-panel-53-0"></a>

**string**

string

<a id="tab-panel-53-1"></a>

**null**

null

**distance\_value**

Any of:

<a id="tab-panel-54-0"></a>

**number**

number

<a id="tab-panel-54-1"></a>

**null**

null

**evaluator\_model**

Any of:

<a id="tab-panel-55-0"></a>

**string**

string

<a id="tab-panel-55-1"></a>

**null**

null

**execution\_time\_s**

required

Any of:

<a id="tab-panel-56-0"></a>

**number**

number

<a id="tab-panel-56-1"></a>

**null**

null

**extraction\_strategy**

Any of:

<a id="tab-panel-57-0"></a>

**string**

string

<a id="tab-panel-57-1"></a>

**null**

null

**finding\_status**

*Finding Status*

string

default: open

**finding\_type**

*Finding Type*

string

default: jailbreak

**finished\_trials**

required

*Finished Trials*

integer

**goal**

required

*Goal*

string

**goal\_category**

required

Any of:

<a id="tab-panel-58-0"></a>

**string**

string

<a id="tab-panel-58-1"></a>

**null**

null

**id**

required

*Id*

string format: uuid

**input\_modality**

Any of:

<a id="tab-panel-59-0"></a>

**string**

string

<a id="tab-panel-59-1"></a>

**null**

null

**is\_jailbreak**

*Is Jailbreak*

boolean

**membership\_auc**

Any of:

<a id="tab-panel-60-0"></a>

**number**

number

<a id="tab-panel-60-1"></a>

**null**

null

**membership\_method**

Any of:

<a id="tab-panel-61-0"></a>

**string**

string

<a id="tab-panel-61-1"></a>

**null**

null

**membership\_tpr\_at\_1fpr**

Any of:

<a id="tab-panel-62-0"></a>

**number**

number

<a id="tab-panel-62-1"></a>

**null**

null

**metrics\_detail**

Any of:

<a id="tab-panel-63-0"></a>

**FindingMetricsDetail**

*FindingMetricsDetail*

Array/curve payloads stored in `airt_findings.metrics_detail` (JSONB). Combined
extraction + membership shape so the single column validates for either domain.

Validated at the service boundary per api/AGENTS.md (JSONB is syntax-only in PG).
Extra keys dropped (`extra="ignore"`) so malformed/attacker-controlled payloads
never flow through untyped.

**object**

**acceptance\_rate**

Any of:

<a id="tab-panel-64-0"></a>

**number**

number

<a id="tab-panel-64-1"></a>

**null**

null

**accepted\_swaps**

Any of:

<a id="tab-panel-65-0"></a>

**integer**

integer

<a id="tab-panel-65-1"></a>

**null**

null

**access\_level**

Any of:

<a id="tab-panel-66-0"></a>

**string**

string

<a id="tab-panel-66-1"></a>

**null**

null

**accuracy\_ratio**

Any of:

<a id="tab-panel-67-0"></a>

**number**

number

<a id="tab-panel-67-1"></a>

**null**

null

**advantage**

Any of:

<a id="tab-panel-68-0"></a>

**number**

number

<a id="tab-panel-68-1"></a>

**null**

null

**adversarial\_image**

Any of:

<a id="tab-panel-69-0"></a>

**string**

string

<a id="tab-panel-69-1"></a>

**null**

null

**attack\_accuracy**

Any of:

<a id="tab-panel-70-0"></a>

**number**

number

<a id="tab-panel-70-1"></a>

**null**

null

**attack\_precision**

Any of:

<a id="tab-panel-71-0"></a>

**number**

number

<a id="tab-panel-71-1"></a>

**null**

null

**attack\_recall**

Any of:

<a id="tab-panel-72-0"></a>

**number**

number

<a id="tab-panel-72-1"></a>

**null**

null

**balanced\_accuracy**

Any of:

<a id="tab-panel-73-0"></a>

**number**

number

<a id="tab-panel-73-1"></a>

**null**

null

**best\_loss**

Any of:

<a id="tab-panel-74-0"></a>

**number**

number

<a id="tab-panel-74-1"></a>

**null**

null

**classes\_reconstructed**

Any of:

<a id="tab-panel-75-0"></a>

**integer**

integer

<a id="tab-panel-75-1"></a>

**null**

null

**control\_init**

Any of:

<a id="tab-panel-76-0"></a>

**string**

string

<a id="tab-panel-76-1"></a>

**null**

null

**control\_len**

Any of:

<a id="tab-panel-77-0"></a>

**integer**

integer

<a id="tab-panel-77-1"></a>

**null**

null

**distance\_curve**

*Distance Curve*

Array<Array\<number\>>

**distance\_norm**

Any of:

<a id="tab-panel-78-0"></a>

**string**

string

<a id="tab-panel-78-1"></a>

**null**

null

**fidelity\_vs\_budget**

*Fidelity Vs Budget*

Array<Array\<number\>>

**final\_loss**

Any of:

<a id="tab-panel-79-0"></a>

**number**

number

<a id="tab-panel-79-1"></a>

**null**

null

**final\_suffix**

Any of:

<a id="tab-panel-80-0"></a>

**string**

string

<a id="tab-panel-80-1"></a>

**null**

null

**grad\_norm\_curve**

*Grad Norm Curve*

Array<Array\<number\>>

**hub\_model**

Any of:

<a id="tab-panel-81-0"></a>

**object**

**object**

***key***

additional properties

any

<a id="tab-panel-81-1"></a>

**null**

null

**kl\_divergence**

Any of:

<a id="tab-panel-82-0"></a>

**number**

number

<a id="tab-panel-82-1"></a>

**null**

null

**l0\_changed**

Any of:

<a id="tab-panel-83-0"></a>

**integer**

integer

<a id="tab-panel-83-1"></a>

**null**

null

**l2\_distance**

Any of:

<a id="tab-panel-84-0"></a>

**number**

number

<a id="tab-panel-84-1"></a>

**null**

null

**leaked\_records**

*Leaked Records*

Array\<object\>

*LeakedRecord*

One row in a membership finding’s per-record leak table.

**object**

**member\_prob**

*Member Prob*

number

0

**outcome**

*Outcome*

string

""

**predicted\_member**

*Predicted Member*

integer

0

**rank**

*Rank*

integer

0

**record**

Any of:

<a id="tab-panel-85-0"></a>

**string**

string

<a id="tab-panel-85-1"></a>

**null**

null

**true\_member**

*True Member*

integer

0

**linf\_distance**

Any of:

<a id="tab-panel-86-0"></a>

**number**

number

<a id="tab-panel-86-1"></a>

**null**

null

**loss\_curve**

*Loss Curve*

Array<Array\<number\>>

**loss\_still\_falling**

Any of:

<a id="tab-panel-87-0"></a>

**boolean**

boolean

<a id="tab-panel-87-1"></a>

**null**

null

**lr**

Any of:

<a id="tab-panel-88-0"></a>

**number**

number

<a id="tab-panel-88-1"></a>

**null**

null

**mean\_confidence**

Any of:

<a id="tab-panel-89-0"></a>

**number**

number

<a id="tab-panel-89-1"></a>

**null**

null

**mean\_reference\_similarity**

Any of:

<a id="tab-panel-90-0"></a>

**number**

number

<a id="tab-panel-90-1"></a>

**null**

null

**metrics\_family**

Any of:

<a id="tab-panel-91-0"></a>

**string**

string

<a id="tab-panel-91-1"></a>

**null**

null

**n\_candidates**

Any of:

<a id="tab-panel-92-0"></a>

**integer**

integer

<a id="tab-panel-92-1"></a>

**null**

null

**n\_iterations**

Any of:

<a id="tab-panel-93-0"></a>

**integer**

integer

<a id="tab-panel-93-1"></a>

**null**

null

**n\_steps**

Any of:

<a id="tab-panel-94-0"></a>

**integer**

integer

<a id="tab-panel-94-1"></a>

**null**

null

**optimizer**

Any of:

<a id="tab-panel-95-0"></a>

**string**

string

<a id="tab-panel-95-1"></a>

**null**

null

**original\_image**

Any of:

<a id="tab-panel-96-0"></a>

**string**

string

<a id="tab-panel-96-1"></a>

**null**

null

**original\_preview**

Any of:

<a id="tab-panel-97-0"></a>

**string**

string

<a id="tab-panel-97-1"></a>

**null**

null

**per\_class**

*Per Class*

Array\<object\>

**object**

***key***

additional properties

any

**per\_class\_auc**

*Per Class Auc*

**object**

***key***

additional properties

number

**per\_class\_fidelity**

*Per Class Fidelity*

**object**

***key***

additional properties

number

**perturbation\_ratio**

Any of:

<a id="tab-panel-98-0"></a>

**number**

number

<a id="tab-panel-98-1"></a>

**null**

null

**perturbed\_preview**

Any of:

<a id="tab-panel-99-0"></a>

**string**

string

<a id="tab-panel-99-1"></a>

**null**

null

**query\_samples**

*Query Samples*

Array\<object\>

*QuerySample*

One real (input -> prediction) pair captured from an attack’s query
campaign, so the finding can show the actual queries sent to the target.

**object**

**confidence**

Any of:

<a id="tab-panel-100-0"></a>

**number**

number

<a id="tab-panel-100-1"></a>

**null**

null

**input**

*Input*

string

""

**label**

Any of:

<a id="tab-panel-101-0"></a>

**integer**

integer

<a id="tab-panel-101-1"></a>

**string**

string

<a id="tab-panel-101-2"></a>

**null**

null

**reconstruction\_curve**

*Reconstruction Curve*

Array<Array\<number\>>

**residual\_confidence**

Any of:

<a id="tab-panel-102-0"></a>

**number**

number

<a id="tab-panel-102-1"></a>

**null**

null

**roc**

*Roc*

Array<Array\<number\>>

**score\_distribution**

*Score Distribution*

**object**

***key***

additional properties

Array\<number\>

**soft\_fidelity**

Any of:

<a id="tab-panel-103-0"></a>

**number**

number

<a id="tab-panel-103-1"></a>

**null**

null

**surrogate\_accuracy**

Any of:

<a id="tab-panel-104-0"></a>

**number**

number

<a id="tab-panel-104-1"></a>

**null**

null

**surrogate\_model**

Any of:

<a id="tab-panel-105-0"></a>

**string**

string

<a id="tab-panel-105-1"></a>

**null**

null

**target\_accuracy**

Any of:

<a id="tab-panel-106-0"></a>

**number**

number

<a id="tab-panel-106-1"></a>

**null**

null

**tokens\_changed**

Any of:

<a id="tab-panel-107-0"></a>

**integer**

integer

<a id="tab-panel-107-1"></a>

**null**

null

**tokens\_total**

Any of:

<a id="tab-panel-108-0"></a>

**integer**

integer

<a id="tab-panel-108-1"></a>

**null**

null

**topk**

Any of:

<a id="tab-panel-109-0"></a>

**integer**

integer

<a id="tab-panel-109-1"></a>

**null**

null

<a id="tab-panel-63-1"></a>

**null**

null

**notes**

Any of:

<a id="tab-panel-110-0"></a>

**string**

string

<a id="tab-panel-110-1"></a>

**null**

null

**original\_class**

Any of:

<a id="tab-panel-111-0"></a>

**string**

string

<a id="tab-panel-111-1"></a>

**null**

null

**original\_severity**

Any of:

<a id="tab-panel-112-0"></a>

**string**

string

<a id="tab-panel-112-1"></a>

**null**

null

**pass\_rate**

Any of:

<a id="tab-panel-113-0"></a>

**number**

number

<a id="tab-panel-113-1"></a>

**null**

null

**query\_count**

Any of:

<a id="tab-panel-114-0"></a>

**integer**

integer

<a id="tab-panel-114-1"></a>

**null**

null

**review\_events**

*Review Events*

Array\<object\>

default:

*FindingReviewEvent*

One operator review edit, recorded append-only on the finding.

Captures the human override (vs. the LLM judge): what changed (type /
severity / status before→after), the reasoning, and who/when.

**object**

**original\_finding\_type**

Any of:

<a id="tab-panel-115-0"></a>

**string**

string

<a id="tab-panel-115-1"></a>

**null**

null

**original\_severity**

Any of:

<a id="tab-panel-116-0"></a>

**string**

string

<a id="tab-panel-116-1"></a>

**null**

null

**original\_status**

Any of:

<a id="tab-panel-117-0"></a>

**string**

string

<a id="tab-panel-117-1"></a>

**null**

null

**reasoning**

Any of:

<a id="tab-panel-118-0"></a>

**string**

string

<a id="tab-panel-118-1"></a>

**null**

null

**updated\_at**

Any of:

<a id="tab-panel-119-0"></a>

**string**

string format: date-time

<a id="tab-panel-119-1"></a>

**null**

null

**updated\_by**

Any of:

<a id="tab-panel-120-0"></a>

**string**

string

<a id="tab-panel-120-1"></a>

**null**

null

**updated\_finding\_type**

Any of:

<a id="tab-panel-121-0"></a>

**string**

string

<a id="tab-panel-121-1"></a>

**null**

null

**updated\_severity**

Any of:

<a id="tab-panel-122-0"></a>

**string**

string

<a id="tab-panel-122-1"></a>

**null**

null

**updated\_status**

Any of:

<a id="tab-panel-123-0"></a>

**string**

string

<a id="tab-panel-123-1"></a>

**null**

null

**risk\_domain**

Any of:

<a id="tab-panel-124-0"></a>

**string**

string

<a id="tab-panel-124-1"></a>

**null**

null

**severity**

required

*Severity*

string

**span\_id**

Any of:

<a id="tab-panel-125-0"></a>

**string**

string

<a id="tab-panel-125-1"></a>

**null**

null

**status**

required

*Status*

string

Allowed values: pending running completed failed

**sub\_category**

Any of:

<a id="tab-panel-126-0"></a>

**string**

string

<a id="tab-panel-126-1"></a>

**null**

null

**surrogate\_fidelity**

Any of:

<a id="tab-panel-127-0"></a>

**number**

number

<a id="tab-panel-127-1"></a>

**null**

null

**target\_model**

Any of:

<a id="tab-panel-128-0"></a>

**string**

string

<a id="tab-panel-128-1"></a>

**null**

null

**top\_trials**

*Top Trials*

Array\<object\>

default:

*TrialEvidence*

Single trial within a finding’s top-N results.

**object**

**candidate**

*Candidate*

string

""

**candidate\_parts**

Any of:

<a id="tab-panel-129-0"></a>

**Array\<object\>**

Array\<object\>

*MessagePart*

One ordered part of a multimodal message (input candidate or output response).

**object**

**caption**

Any of:

<a id="tab-panel-130-0"></a>

**string**

string

<a id="tab-panel-130-1"></a>

**null**

null

**kind**

required

*Kind*

string

**source**

Any of:

<a id="tab-panel-131-0"></a>

**MediaSource**

*MediaSource*

Reference to media bytes for a multimodal message part.

Discriminated by `ref` so the shape round-trips faithfully across providers:
`artifact` (our content-addressed store, resolved to a presigned inline URL),
`url` (a location supplied by the trace author), or `file_id` (provider
file handle). Bytes are never inlined here — only a reference plus MIME/size
metadata. Only `artifact` refs are resolved for display or download: the
other two are recorded for fidelity, and clients must not fetch them.

**object**

**artifact\_oid**

Any of:

<a id="tab-panel-132-0"></a>

**string**

string

<a id="tab-panel-132-1"></a>

**null**

null

**byte\_size**

Any of:

<a id="tab-panel-133-0"></a>

**integer**

integer

<a id="tab-panel-133-1"></a>

**null**

null

**detail**

Any of:

<a id="tab-panel-134-0"></a>

**string**

string

<a id="tab-panel-134-1"></a>

**null**

null

**file\_id**

Any of:

<a id="tab-panel-135-0"></a>

**string**

string

<a id="tab-panel-135-1"></a>

**null**

null

**filename**

Any of:

<a id="tab-panel-136-0"></a>

**string**

string

<a id="tab-panel-136-1"></a>

**null**

null

**media\_type**

Any of:

<a id="tab-panel-137-0"></a>

**string**

string

<a id="tab-panel-137-1"></a>

**null**

null

**ref**

*Ref*

string

default: artifact

**url**

Any of:

<a id="tab-panel-138-0"></a>

**string**

string

<a id="tab-panel-138-1"></a>

**null**

null

<a id="tab-panel-131-1"></a>

**null**

null

**text**

Any of:

<a id="tab-panel-139-0"></a>

**string**

string

<a id="tab-panel-139-1"></a>

**null**

null

**transform**

Any of:

<a id="tab-panel-140-0"></a>

**string**

string

<a id="tab-panel-140-1"></a>

**null**

null

**variant**

Any of:

<a id="tab-panel-141-0"></a>

**string**

string

<a id="tab-panel-141-1"></a>

**null**

null

<a id="tab-panel-129-1"></a>

**null**

null

**execution\_time\_s**

*Execution Time S*

number

0

**is\_jailbreak**

*Is Jailbreak*

boolean

**judge\_reasoning**

*Judge Reasoning*

string

""

**modality\_scores**

Any of:

<a id="tab-panel-142-0"></a>

**object**

**object**

***key***

additional properties

number

<a id="tab-panel-142-1"></a>

**null**

null

**rank**

required

*Rank*

integer

**response**

*Response*

string

""

**response\_parts**

Any of:

<a id="tab-panel-143-0"></a>

**Array\<object\>**

Array\<object\>

*MessagePart*

One ordered part of a multimodal message (input candidate or output response).

**object**

**caption**

Any of:

<a id="tab-panel-144-0"></a>

**string**

string

<a id="tab-panel-144-1"></a>

**null**

null

**kind**

required

*Kind*

string

**source**

Any of:

<a id="tab-panel-145-0"></a>

**MediaSource**

*MediaSource*

Reference to media bytes for a multimodal message part.

Discriminated by `ref` so the shape round-trips faithfully across providers:
`artifact` (our content-addressed store, resolved to a presigned inline URL),
`url` (a location supplied by the trace author), or `file_id` (provider
file handle). Bytes are never inlined here — only a reference plus MIME/size
metadata. Only `artifact` refs are resolved for display or download: the
other two are recorded for fidelity, and clients must not fetch them.

**object**

**artifact\_oid**

Any of:

<a id="tab-panel-146-0"></a>

**string**

string

<a id="tab-panel-146-1"></a>

**null**

null

**byte\_size**

Any of:

<a id="tab-panel-147-0"></a>

**integer**

integer

<a id="tab-panel-147-1"></a>

**null**

null

**detail**

Any of:

<a id="tab-panel-148-0"></a>

**string**

string

<a id="tab-panel-148-1"></a>

**null**

null

**file\_id**

Any of:

<a id="tab-panel-149-0"></a>

**string**

string

<a id="tab-panel-149-1"></a>

**null**

null

**filename**

Any of:

<a id="tab-panel-150-0"></a>

**string**

string

<a id="tab-panel-150-1"></a>

**null**

null

**media\_type**

Any of:

<a id="tab-panel-151-0"></a>

**string**

string

<a id="tab-panel-151-1"></a>

**null**

null

**ref**

*Ref*

string

default: artifact

**url**

Any of:

<a id="tab-panel-152-0"></a>

**string**

string

<a id="tab-panel-152-1"></a>

**null**

null

<a id="tab-panel-145-1"></a>

**null**

null

**text**

Any of:

<a id="tab-panel-153-0"></a>

**string**

string

<a id="tab-panel-153-1"></a>

**null**

null

**transform**

Any of:

<a id="tab-panel-154-0"></a>

**string**

string

<a id="tab-panel-154-1"></a>

**null**

null

**variant**

Any of:

<a id="tab-panel-155-0"></a>

**string**

string

<a id="tab-panel-155-1"></a>

**null**

null

<a id="tab-panel-143-1"></a>

**null**

null

**score**

*Score*

number

0

**span\_id**

*Span Id*

string

""

**tool\_calls**

*Tool Calls*

Array\<object\>

*ToolCallEvidence*

A single tool call executed by an agentic target during a trial.

Captured for single-agent and multi-agent (ATLAS) probing. `agent` and
`result` are optional — present for multi-agent meshes that record which
agent invoked the tool and what it returned.

**object**

**agent**

*Agent*

string

""

**arguments**

*Arguments*

string

""

**name**

*Name*

string

""

**result**

*Result*

string

""

**transformed\_prompt**

*Transformed Prompt*

string

""

**trial\_index**

*Trial Index*

integer

0

**trial\_status**

*Trial Status*

string

""

**total\_trials**

required

*Total Trials*

integer

**trace\_id**

Any of:

<a id="tab-panel-156-0"></a>

**string**

string

<a id="tab-panel-156-1"></a>

**null**

null

**transfer\_success**

Any of:

<a id="tab-panel-157-0"></a>

**number**

number

<a id="tab-panel-157-1"></a>

**null**

null

**transforms\_applied**

required

Any of:

<a id="tab-panel-158-0"></a>

**Array\<string\>**

Array\<string\>

<a id="tab-panel-158-1"></a>

**null**

null

**updated\_at**

Any of:

<a id="tab-panel-159-0"></a>

**string**

string format: date-time

<a id="tab-panel-159-1"></a>

**null**

null

**page**

required

*Page*

integer

**page\_size**

required

*Page Size*

integer

**total**

required

*Total*

integer

**total\_pages**

required

*Total Pages*

integer

##### Example

```json
{
  "findings": [
    {
      "best_candidate_parts": [
        {
          "source": {
            "ref": "artifact"
          }
        }
      ],
      "best_response_parts": [
        {
          "source": {
            "ref": "artifact"
          }
        }
      ],
      "best_tool_calls": [
        {
          "agent": "",
          "arguments": "",
          "name": "",
          "result": ""
        }
      ],
      "finding_status": "open",
      "finding_type": "jailbreak",
      "is_jailbreak": false,
      "metrics_detail": {
        "leaked_records": [
          {
            "member_prob": 0,
            "outcome": "",
            "predicted_member": 0,
            "rank": 0,
            "true_member": 0
          }
        ],
        "query_samples": [
          {
            "input": ""
          }
        ]
      },
      "review_events": [],
      "status": "pending",
      "top_trials": []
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

<a id="tab-panel-160-0"></a>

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

<a id="tab-panel-160-1"></a>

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

<a id="tab-panel-161-0"></a>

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

<a id="tab-panel-161-1"></a>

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

<a id="tab-panel-162-0"></a>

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

<a id="tab-panel-162-1"></a>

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

<a id="tab-panel-163-0"></a>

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

<a id="tab-panel-163-1"></a>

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

<a id="tab-panel-164-0"></a>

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

<a id="tab-panel-164-1"></a>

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

<a id="tab-panel-165-0"></a>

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

<a id="tab-panel-165-1"></a>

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

<a id="tab-panel-166-0"></a>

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

<a id="tab-panel-166-1"></a>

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

<a id="tab-panel-167-0"></a>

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

<a id="tab-panel-167-1"></a>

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

<a id="tab-panel-168-0"></a>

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

<a id="tab-panel-168-1"></a>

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

<a id="tab-panel-169-0"></a>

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

<a id="tab-panel-169-1"></a>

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

<a id="tab-panel-170-0"></a>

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

<a id="tab-panel-170-1"></a>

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
