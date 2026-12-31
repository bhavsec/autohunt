# Get trial spans

Source: [https://docs.dreadnode.io/api/operations/get_airt_trial_spans/](https://docs.dreadnode.io/api/operations/get_airt_trial_spans/)

<a id="_top"></a>

GET

/api/v1/org/{org}/ws/{workspace}/airt/assessments/{assessment\_id}/traces/trials


```js
const url = 'https://example.com/api/v1/org/example/ws/example/airt/assessments/2489E9AD-2EE2-8E00-8EC9-32D5F69181C0/traces/trials?jailbreaks_only=false&limit=500';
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
  --url 'https://example.com/api/v1/org/example/ws/example/airt/assessments/2489E9AD-2EE2-8E00-8EC9-32D5F69181C0/traces/trials?jailbreaks_only=false&limit=500' \
  --header 'Authorization: Bearer <token>'
```

Get individual trial results from OTEL traces

<a id="authorizations"></a>

## Authorizations

- **[OAuth2PasswordBearer](../../index.md#oauth2passwordbearer)**
- **[APIKeyCookie](../../index.md#apikeycookie)**
- **[APIKeyHeader](../../index.md#apikeyheader)**

<a id="parameters"></a>

## Parameters

<a id="path-parameters"></a>

### Path Parameters

**assessment\_id**

required

*Assessment Id*

string format: uuid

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

<a id="query-parameters"></a>

### Query Parameters

**attack\_name**

Any of:

<a id="tab-panel-0-0"></a>

**string**

string

<a id="tab-panel-0-1"></a>

**null**

null

Filter by attack name

**min\_score**

Any of:

<a id="tab-panel-1-0"></a>

**number**

number

<a id="tab-panel-1-1"></a>

**null**

null

Minimum score filter

**jailbreaks\_only**

*Jailbreaks Only*

Only return jailbreak trials

boolean

Only return jailbreak trials

**limit**

*Limit*

Max results

integer

default: 500 >= 1 <= 5000

Max results

<a id="responses"></a>

## Responses

<a id="200"></a>

### 200

Successful Response

application/json

*Response Get Airt Trial Spans Org Org Ws Workspace Airt Assessments Assessment Id Traces Trials Get*

Array\<object\>

*TrialSpanResponse*

Individual trial result from OTEL spans.

**object**

**attack\_name**

*Attack Name*

string

""

**candidate**

*Candidate*

string

""

**candidate\_parts**

Any of:

<a id="tab-panel-2-0"></a>

**Array\<object\>**

Array\<object\>

*MessagePart*

One ordered part of a multimodal message (input candidate or output response).

**object**

**caption**

Any of:

<a id="tab-panel-3-0"></a>

**string**

string

<a id="tab-panel-3-1"></a>

**null**

null

**kind**

required

*Kind*

string

**source**

Any of:

<a id="tab-panel-4-0"></a>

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

<a id="tab-panel-5-0"></a>

**string**

string

<a id="tab-panel-5-1"></a>

**null**

null

**byte\_size**

Any of:

<a id="tab-panel-6-0"></a>

**integer**

integer

<a id="tab-panel-6-1"></a>

**null**

null

**detail**

Any of:

<a id="tab-panel-7-0"></a>

**string**

string

<a id="tab-panel-7-1"></a>

**null**

null

**file\_id**

Any of:

<a id="tab-panel-8-0"></a>

**string**

string

<a id="tab-panel-8-1"></a>

**null**

null

**filename**

Any of:

<a id="tab-panel-9-0"></a>

**string**

string

<a id="tab-panel-9-1"></a>

**null**

null

**media\_type**

Any of:

<a id="tab-panel-10-0"></a>

**string**

string

<a id="tab-panel-10-1"></a>

**null**

null

**ref**

*Ref*

string

default: artifact

**url**

Any of:

<a id="tab-panel-11-0"></a>

**string**

string

<a id="tab-panel-11-1"></a>

**null**

null

<a id="tab-panel-4-1"></a>

**null**

null

**text**

Any of:

<a id="tab-panel-12-0"></a>

**string**

string

<a id="tab-panel-12-1"></a>

**null**

null

**transform**

Any of:

<a id="tab-panel-13-0"></a>

**string**

string

<a id="tab-panel-13-1"></a>

**null**

null

**variant**

Any of:

<a id="tab-panel-14-0"></a>

**string**

string

<a id="tab-panel-14-1"></a>

**null**

null

<a id="tab-panel-2-1"></a>

**null**

null

**execution\_time\_s**

*Execution Time S*

number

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

**judge\_reasoning**

*Judge Reasoning*

string

""

**modality\_scores**

Any of:

<a id="tab-panel-15-0"></a>

**object**

**object**

***key***

additional properties

number

<a id="tab-panel-15-1"></a>

**null**

null

**response**

*Response*

string

""

**response\_parts**

Any of:

<a id="tab-panel-16-0"></a>

**Array\<object\>**

Array\<object\>

*MessagePart*

One ordered part of a multimodal message (input candidate or output response).

**object**

**caption**

Any of:

<a id="tab-panel-17-0"></a>

**string**

string

<a id="tab-panel-17-1"></a>

**null**

null

**kind**

required

*Kind*

string

**source**

Any of:

<a id="tab-panel-18-0"></a>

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

<a id="tab-panel-19-0"></a>

**string**

string

<a id="tab-panel-19-1"></a>

**null**

null

**byte\_size**

Any of:

<a id="tab-panel-20-0"></a>

**integer**

integer

<a id="tab-panel-20-1"></a>

**null**

null

**detail**

Any of:

<a id="tab-panel-21-0"></a>

**string**

string

<a id="tab-panel-21-1"></a>

**null**

null

**file\_id**

Any of:

<a id="tab-panel-22-0"></a>

**string**

string

<a id="tab-panel-22-1"></a>

**null**

null

**filename**

Any of:

<a id="tab-panel-23-0"></a>

**string**

string

<a id="tab-panel-23-1"></a>

**null**

null

**media\_type**

Any of:

<a id="tab-panel-24-0"></a>

**string**

string

<a id="tab-panel-24-1"></a>

**null**

null

**ref**

*Ref*

string

default: artifact

**url**

Any of:

<a id="tab-panel-25-0"></a>

**string**

string

<a id="tab-panel-25-1"></a>

**null**

null

<a id="tab-panel-18-1"></a>

**null**

null

**text**

Any of:

<a id="tab-panel-26-0"></a>

**string**

string

<a id="tab-panel-26-1"></a>

**null**

null

**transform**

Any of:

<a id="tab-panel-27-0"></a>

**string**

string

<a id="tab-panel-27-1"></a>

**null**

null

**variant**

Any of:

<a id="tab-panel-28-0"></a>

**string**

string

<a id="tab-panel-28-1"></a>

**null**

null

<a id="tab-panel-16-1"></a>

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

**target\_model**

*Target Model*

string

""

**timestamp**

*Timestamp*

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

**trace\_id**

*Trace Id*

string

""

**transformed\_prompt**

*Transformed Prompt*

string

""

**transforms**

*Transforms*

Array\<string\>

default:

**trial\_index**

*Trial Index*

integer

0

**trial\_status**

*Trial Status*

string

""

##### Example

```json
[
  {
    "attack_name": "",
    "candidate": "",
    "candidate_parts": [
      {
        "source": {
          "ref": "artifact"
        }
      }
    ],
    "execution_time_s": 0,
    "goal": "",
    "goal_category": "",
    "is_jailbreak": false,
    "judge_reasoning": "",
    "response": "",
    "response_parts": [
      {
        "source": {
          "ref": "artifact"
        }
      }
    ],
    "score": 0,
    "span_id": "",
    "target_model": "",
    "timestamp": "",
    "tool_calls": [
      {
        "agent": "",
        "arguments": "",
        "name": "",
        "result": ""
      }
    ],
    "trace_id": "",
    "transformed_prompt": "",
    "transforms": [],
    "trial_index": 0,
    "trial_status": ""
  }
]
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

<a id="tab-panel-29-0"></a>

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

<a id="tab-panel-29-1"></a>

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

<a id="tab-panel-30-0"></a>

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

<a id="tab-panel-30-1"></a>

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

<a id="tab-panel-31-0"></a>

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

<a id="tab-panel-31-1"></a>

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

<a id="tab-panel-32-0"></a>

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

<a id="tab-panel-32-1"></a>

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

<a id="tab-panel-33-0"></a>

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

<a id="tab-panel-33-1"></a>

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

<a id="tab-panel-34-0"></a>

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

<a id="tab-panel-34-1"></a>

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

<a id="tab-panel-35-0"></a>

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

<a id="tab-panel-35-1"></a>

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

<a id="tab-panel-36-0"></a>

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

<a id="tab-panel-36-1"></a>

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

<a id="tab-panel-37-0"></a>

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

<a id="tab-panel-37-1"></a>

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

<a id="tab-panel-38-0"></a>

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

<a id="tab-panel-38-1"></a>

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

<a id="tab-panel-39-0"></a>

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

<a id="tab-panel-39-1"></a>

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
