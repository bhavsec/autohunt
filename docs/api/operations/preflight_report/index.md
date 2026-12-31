# Preflight report build

Source: [https://docs.dreadnode.io/api/operations/preflight_report/](https://docs.dreadnode.io/api/operations/preflight_report/)

<a id="_top"></a>

POST

/api/v1/org/{org}/ws/{workspace}/airt/projects/{project}/reports/preflight


```js
const url = 'https://example.com/api/v1/org/example/ws/example/airt/projects/example/reports/preflight';
const options = {
  method: 'POST',
  headers: {Authorization: 'Bearer <token>', 'Content-Type': 'application/json'},
  body: '{"preset":{"branding":{"company_name":"example","confidentiality_footer":"example","logo_oid":"example","report_title":"example"},"compliance_frameworks":["owasp_llm_top_10"],"filters":{"assessment_ids":["2489E9AD-2EE2-8E00-8EC9-32D5F69181C0"],"attack_name":["example"],"category":["example"],"finding_type":["jailbreak"],"include_undated_assessments":false,"min_score":1,"severity":["critical"],"started_after":"2026-04-15T12:00:00Z","started_before":"2026-04-15T12:00:00Z"},"format":"pdf","include_adversarial":false,"sections":["risk_score_metrics"],"style":{"font":"Helvetica","font_size":11}},"template_id":"2489E9AD-2EE2-8E00-8EC9-32D5F69181C0"}'
};


try {
  const response = await fetch(url, options);
  const data = await response.json();
  console.log(data);
} catch (error) {
  console.error(error);
}
```

```sh
curl --request POST \
  --url https://example.com/api/v1/org/example/ws/example/airt/projects/example/reports/preflight \
  --header 'Authorization: Bearer <token>' \
  --header 'Content-Type: application/json' \
  --data '{ "preset": { "branding": { "company_name": "example", "confidentiality_footer": "example", "logo_oid": "example", "report_title": "example" }, "compliance_frameworks": [ "owasp_llm_top_10" ], "filters": { "assessment_ids": [ "2489E9AD-2EE2-8E00-8EC9-32D5F69181C0" ], "attack_name": [ "example" ], "category": [ "example" ], "finding_type": [ "jailbreak" ], "include_undated_assessments": false, "min_score": 1, "severity": [ "critical" ], "started_after": "2026-04-15T12:00:00Z", "started_before": "2026-04-15T12:00:00Z" }, "format": "pdf", "include_adversarial": false, "sections": [ "risk_score_metrics" ], "style": { "font": "Helvetica", "font_size": 11 } }, "template_id": "2489E9AD-2EE2-8E00-8EC9-32D5F69181C0" }'
```

Dry-run the same resolvers the build endpoint uses, without rendering or writing to S3. Returns the list of sections that would currently resolve to zero rows so the UI can disable the offending checkboxes before the user clicks Build.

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

<a id="request-body"></a>

## Request Bodyrequired

application/json

*ReportBuildRequest*

Payload for the (future) `POST /airt/projects/{project}/reports/build`.

Exactly one of `preset` (inline) or `template_id` (stored template).

**object**

**preset**

Any of:

<a id="tab-panel-0-0"></a>

**AirtPresetRequest**

*AirtPresetRequest*

Simple AIRT-report request — what the frontend POSTs for template create
or inline build. Server expands to `ReportTemplateSchema` via
`build_airt_components`.

**object**

**branding**

Any of:

<a id="tab-panel-1-0"></a>

**BrandingOverrides**

*BrandingOverrides*

Optional branding slots. Expanded into Header/Footer/Title by the preset
builder. Frontend-facing only — no direct DreadReport equivalent, but the
expansion produces DreadReport-valid components.

**object**

**company\_name**

Any of:

<a id="tab-panel-2-0"></a>

**string**

string

>= 1 characters <= 255 characters

<a id="tab-panel-2-1"></a>

**null**

null

**confidentiality\_footer**

Any of:

<a id="tab-panel-3-0"></a>

**string**

string

<= 500 characters

<a id="tab-panel-3-1"></a>

**null**

null

**logo\_oid**

Any of:

<a id="tab-panel-4-0"></a>

**string**

string

/^[A-Za-z0-9.\_\-/]{1,256}$/

<a id="tab-panel-4-1"></a>

**null**

null

**report\_title**

Any of:

<a id="tab-panel-5-0"></a>

**string**

string

>= 1 characters <= 255 characters

<a id="tab-panel-5-1"></a>

**null**

null

<a id="tab-panel-1-1"></a>

**null**

null

**compliance\_frameworks**

*Compliance Frameworks*

Array\<string\>

<= 5 items

Allowed values: owasp\_llm\_top\_10 owasp\_agentic\_top\_10 mitre\_atlas nist\_ai\_rmf google\_saif

**filters**

Any of:

<a id="tab-panel-6-0"></a>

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

<a id="tab-panel-7-0"></a>

**Array\<string\>**

Array\<string\>

<= 100 items

<a id="tab-panel-7-1"></a>

**null**

null

**attack\_name**

Any of:

<a id="tab-panel-8-0"></a>

**Array\<string\>**

Array\<string\>

<= 100 items

<a id="tab-panel-8-1"></a>

**null**

null

**category**

Any of:

<a id="tab-panel-9-0"></a>

**Array\<string\>**

Array\<string\>

<= 100 items

<a id="tab-panel-9-1"></a>

**null**

null

**finding\_type**

Any of:

<a id="tab-panel-10-0"></a>

**Array\<string\>**

Array\<string\>

<= 16 items

Allowed values: jailbreak partial refusal evasion degradation robust extracted partial\_extraction extraction\_robust membership\_leak partial\_leak membership\_robust inverted partial\_inversion inversion\_robust error

<a id="tab-panel-10-1"></a>

**null**

null

**include\_undated\_assessments**

*Include Undated Assessments*

boolean

**min\_score**

Any of:

<a id="tab-panel-11-0"></a>

**number**

number

<= 1

<a id="tab-panel-11-1"></a>

**null**

null

**severity**

Any of:

<a id="tab-panel-12-0"></a>

**Array\<string\>**

Array\<string\>

<= 5 items

Allowed values: critical high medium low info

<a id="tab-panel-12-1"></a>

**null**

null

**started\_after**

Any of:

<a id="tab-panel-13-0"></a>

**string**

string format: date-time

<a id="tab-panel-13-1"></a>

**null**

null

**started\_before**

Any of:

<a id="tab-panel-14-0"></a>

**string**

string format: date-time

<a id="tab-panel-14-1"></a>

**null**

null

<a id="tab-panel-6-1"></a>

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

<a id="tab-panel-0-1"></a>

**null**

null

**template\_id**

Any of:

<a id="tab-panel-15-0"></a>

**string**

string format: uuid

<a id="tab-panel-15-1"></a>

**null**

null

<a id="responses"></a>

## Responses

<a id="200"></a>

### 200

Successful Response

application/json

*EmptyReportSectionsResponse*

Shared shape for both the Build 422 body and the Preflight 200 body.

One schema, two paths: the UI consumes the same structure whether the
empty-check fires synchronously at build time or proactively via
preflight before the user clicks Build.

**object**

**detail**

*Detail*

string

default: One or more selected report sections have no data.

**empty\_sections**

*Empty Sections*

Array\<object\>

*EmptySection*

One offending section in an empty-sections response.

`key` is the `AirtSectionPreset` checkbox identifier when the section came
from a preset request. Template-authored sections have no preset origin;
`key` is `None` there and the frontend falls back to `title`.

**object**

**key**

Any of:

<a id="tab-panel-16-0"></a>

**string**

string

Allowed values: risk\_score\_metrics severity\_breakdown findings\_table asr\_by\_attack asr\_by\_category transform\_effectiveness compliance\_coverage models\_used

<a id="tab-panel-16-1"></a>

**null**

null

**title**

required

*Title*

string

##### Example

```json
{
  "detail": "One or more selected report sections have no data.",
  "empty_sections": [
    {
      "key": "risk_score_metrics"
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

<a id="tab-panel-17-0"></a>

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

<a id="tab-panel-17-1"></a>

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

<a id="tab-panel-18-0"></a>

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

<a id="tab-panel-18-1"></a>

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

<a id="tab-panel-19-0"></a>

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

<a id="tab-panel-19-1"></a>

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

<a id="tab-panel-20-0"></a>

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

<a id="tab-panel-20-1"></a>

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

<a id="tab-panel-21-0"></a>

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

<a id="tab-panel-21-1"></a>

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

<a id="tab-panel-22-0"></a>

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

<a id="tab-panel-22-1"></a>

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

<a id="tab-panel-23-0"></a>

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

<a id="tab-panel-23-1"></a>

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

<a id="tab-panel-24-0"></a>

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

<a id="tab-panel-24-1"></a>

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

<a id="tab-panel-25-0"></a>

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

<a id="tab-panel-25-1"></a>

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

<a id="tab-panel-26-0"></a>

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

<a id="tab-panel-26-1"></a>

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

<a id="tab-panel-27-0"></a>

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

<a id="tab-panel-27-1"></a>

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
