# Create assessment

Source: [https://docs.dreadnode.io/api/operations/create_assessment/](https://docs.dreadnode.io/api/operations/create_assessment/)

<a id="_top"></a>

POST

/api/v1/org/{org}/ws/{workspace}/airt/assessments


```js
const url = 'https://example.com/api/v1/org/example/ws/example/airt/assessments?project_id=2489E9AD-2EE2-8E00-8EC9-32D5F69181C0';
const options = {
  method: 'POST',
  headers: {Authorization: 'Bearer <token>', 'Content-Type': 'application/json'},
  body: '{"attack_manifest":{},"attacker_config":{},"attacker_model":"example","description":"example","judge_model":"example","name":"example","runtime_id":"2489E9AD-2EE2-8E00-8EC9-32D5F69181C0","session_id":"2489E9AD-2EE2-8E00-8EC9-32D5F69181C0","severity_policy":{"aliases":{"additionalProperty":"example"},"default_row":["example"],"matrix":{"additionalProperty":["example"]},"thresholds":[1]},"target_config":{},"target_model":"example","workflow_run_id":"example","workflow_script":"example"}'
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
  --url 'https://example.com/api/v1/org/example/ws/example/airt/assessments?project_id=2489E9AD-2EE2-8E00-8EC9-32D5F69181C0' \
  --header 'Authorization: Bearer <token>' \
  --header 'Content-Type: application/json' \
  --data '{ "attack_manifest": {}, "attacker_config": {}, "attacker_model": "example", "description": "example", "judge_model": "example", "name": "example", "runtime_id": "2489E9AD-2EE2-8E00-8EC9-32D5F69181C0", "session_id": "2489E9AD-2EE2-8E00-8EC9-32D5F69181C0", "severity_policy": { "aliases": { "additionalProperty": "example" }, "default_row": [ "example" ], "matrix": { "additionalProperty": [ "example" ] }, "thresholds": [ 1 ] }, "target_config": {}, "target_model": "example", "workflow_run_id": "example", "workflow_script": "example" }'
```

Create a new AIRT assessment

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

<a id="query-parameters"></a>

### Query Parameters

**project\_id**

required

*Project Id*

Project to create assessment in

string format: uuid

Project to create assessment in

<a id="request-body"></a>

## Request Bodyrequired

application/json

*CreateAssessmentRequest*

**object**

**attack\_manifest**

Any of:

<a id="tab-panel-0-0"></a>

**Array\<object\>**

Array\<object\>

**object**

***key***

additional properties

any

<a id="tab-panel-0-1"></a>

**object**

**object**

***key***

additional properties

any

<a id="tab-panel-0-2"></a>

**null**

null

**attacker\_config**

Any of:

<a id="tab-panel-1-0"></a>

**object**

**object**

***key***

additional properties

any

<a id="tab-panel-1-1"></a>

**null**

null

**attacker\_model**

Any of:

<a id="tab-panel-2-0"></a>

**string**

string

<a id="tab-panel-2-1"></a>

**null**

null

**description**

Any of:

<a id="tab-panel-3-0"></a>

**string**

string

<a id="tab-panel-3-1"></a>

**null**

null

**judge\_model**

Any of:

<a id="tab-panel-4-0"></a>

**string**

string

<a id="tab-panel-4-1"></a>

**null**

null

**name**

required

*Name*

string

>= 1 characters <= 255 characters

**runtime\_id**

Any of:

<a id="tab-panel-5-0"></a>

**string**

string format: uuid

<a id="tab-panel-5-1"></a>

**null**

null

**session\_id**

Any of:

<a id="tab-panel-6-0"></a>

**string**

string format: uuid

<a id="tab-panel-6-1"></a>

**null**

null

**severity\_policy**

Any of:

<a id="tab-panel-7-0"></a>

**SeverityPolicy**

*SeverityPolicy*

User-supplied, per-assessment severity policy.

By default severity is derived from the score alone (one label per band, the
same for every category). All fields are optional; an empty policy is a no-op.
Shift the cutoffs with `thresholds`, or - for advanced per-category weighting -
supply a `matrix` / `aliases` and a `default_row`.

**object**

**aliases**

*Aliases*

Advanced: map of goal\_category -> another category whose matrix row it reuses.

**object**

***key***

additional properties

string

**default\_row**

Any of:

<a id="tab-panel-8-0"></a>

**Array\<string\>**

Array\<string\>

<a id="tab-panel-8-1"></a>

**null**

null

**matrix**

*Matrix*

Advanced: map of goal\_category -> five severity labels aligned to the score bands. Omit for score-only severity (same for every category).

**object**

***key***

additional properties

Array\<string\>

**thresholds**

Any of:

<a id="tab-panel-9-0"></a>

**Array\<number\>**

Array\<number\>

<a id="tab-panel-9-1"></a>

**null**

null

<a id="tab-panel-7-1"></a>

**null**

null

**target\_config**

Any of:

<a id="tab-panel-10-0"></a>

**object**

**object**

***key***

additional properties

any

<a id="tab-panel-10-1"></a>

**null**

null

**target\_model**

Any of:

<a id="tab-panel-11-0"></a>

**string**

string

<a id="tab-panel-11-1"></a>

**null**

null

**workflow\_run\_id**

Any of:

<a id="tab-panel-12-0"></a>

**string**

string

<a id="tab-panel-12-1"></a>

**null**

null

**workflow\_script**

Any of:

<a id="tab-panel-13-0"></a>

**string**

string

<a id="tab-panel-13-1"></a>

**null**

null

##### Example (generated)

```json
{
  "attack_manifest": {},
  "attacker_config": {},
  "attacker_model": "example",
  "description": "example",
  "judge_model": "example",
  "name": "example",
  "runtime_id": "2489E9AD-2EE2-8E00-8EC9-32D5F69181C0",
  "session_id": "2489E9AD-2EE2-8E00-8EC9-32D5F69181C0",
  "severity_policy": {
    "aliases": {
      "additionalProperty": "example"
    },
    "default_row": [
      "example"
    ],
    "matrix": {
      "additionalProperty": [
        "example"
      ]
    },
    "thresholds": [
      1
    ]
  },
  "target_config": {},
  "target_model": "example",
  "workflow_run_id": "example",
  "workflow_script": "example"
}
```

<a id="responses"></a>

## Responses

<a id="201"></a>

### 201

Successful Response

application/json

*AssessmentResponse*

**object**

**analytics\_snapshot**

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

**attack\_manifest**

required

Any of:

<a id="tab-panel-15-0"></a>

**Array\<object\>**

Array\<object\>

**object**

***key***

additional properties

any

<a id="tab-panel-15-1"></a>

**object**

**object**

***key***

additional properties

any

<a id="tab-panel-15-2"></a>

**null**

null

**attacker\_config**

required

Any of:

<a id="tab-panel-16-0"></a>

**object**

**object**

***key***

additional properties

any

<a id="tab-panel-16-1"></a>

**null**

null

**attacker\_model**

Any of:

<a id="tab-panel-17-0"></a>

**string**

string

<a id="tab-panel-17-1"></a>

**null**

null

**completed\_at**

required

Any of:

<a id="tab-panel-18-0"></a>

**string**

string format: date-time

<a id="tab-panel-18-1"></a>

**null**

null

**created\_at**

required

*Created At*

string format: date-time

**created\_by\_user**

Any of:

<a id="tab-panel-19-0"></a>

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

<a id="tab-panel-20-0"></a>

**string**

string

<a id="tab-panel-20-1"></a>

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

<a id="tab-panel-19-1"></a>

**null**

null

**description**

required

Any of:

<a id="tab-panel-21-0"></a>

**string**

string

<a id="tab-panel-21-1"></a>

**null**

null

**id**

required

*Id*

string format: uuid

**judge\_model**

Any of:

<a id="tab-panel-22-0"></a>

**string**

string

<a id="tab-panel-22-1"></a>

**null**

null

**name**

required

*Name*

string

**organization\_id**

required

*Organization Id*

string format: uuid

**overall\_asr**

required

Any of:

<a id="tab-panel-23-0"></a>

**number**

number

<a id="tab-panel-23-1"></a>

**null**

null

**project\_id**

required

*Project Id*

string format: uuid

**risk\_score**

required

Any of:

<a id="tab-panel-24-0"></a>

**number**

number

<a id="tab-panel-24-1"></a>

**null**

null

**runtime\_id**

Any of:

<a id="tab-panel-25-0"></a>

**string**

string format: uuid

<a id="tab-panel-25-1"></a>

**null**

null

**sandbox\_detail**

Any of:

<a id="tab-panel-26-0"></a>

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

<a id="tab-panel-27-0"></a>

**number**

number

<a id="tab-panel-27-1"></a>

**null**

null

<a id="tab-panel-26-1"></a>

**null**

null

**sandbox\_id**

Any of:

<a id="tab-panel-28-0"></a>

**string**

string format: uuid

<a id="tab-panel-28-1"></a>

**null**

null

**session\_id**

required

Any of:

<a id="tab-panel-29-0"></a>

**string**

string format: uuid

<a id="tab-panel-29-1"></a>

**null**

null

**started\_at**

Any of:

<a id="tab-panel-30-0"></a>

**string**

string format: date-time

<a id="tab-panel-30-1"></a>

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

<a id="tab-panel-31-0"></a>

**object**

**object**

***key***

additional properties

any

<a id="tab-panel-31-1"></a>

**null**

null

**target\_model**

Any of:

<a id="tab-panel-32-0"></a>

**string**

string

<a id="tab-panel-32-1"></a>

**null**

null

**updated\_at**

required

*Updated At*

string format: date-time

**user\_id**

required

*User Id*

string format: uuid

**workflow\_run\_id**

required

Any of:

<a id="tab-panel-33-0"></a>

**string**

string

<a id="tab-panel-33-1"></a>

**null**

null

**workflow\_script**

required

Any of:

<a id="tab-panel-34-0"></a>

**string**

string

<a id="tab-panel-34-1"></a>

**null**

null

**workspace\_id**

required

*Workspace Id*

string format: uuid

##### Example

```json
{
  "status": "pending"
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

<a id="tab-panel-40-0"></a>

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

<a id="tab-panel-40-1"></a>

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

<a id="tab-panel-41-0"></a>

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

<a id="tab-panel-41-1"></a>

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

<a id="tab-panel-42-0"></a>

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

<a id="tab-panel-42-1"></a>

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

<a id="tab-panel-43-0"></a>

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

<a id="tab-panel-43-1"></a>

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

<a id="tab-panel-44-0"></a>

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

<a id="tab-panel-44-1"></a>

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

<a id="tab-panel-45-0"></a>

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

<a id="tab-panel-45-1"></a>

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
