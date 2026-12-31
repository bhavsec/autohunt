# Create evaluation

Source: [https://docs.dreadnode.io/api/operations/create_evaluation/](https://docs.dreadnode.io/api/operations/create_evaluation/)

<a id="_top"></a>

POST

/api/v1/org/{org}/ws/{workspace}/evaluation


```js
const url = 'https://example.com/api/v1/org/example/ws/example/evaluation';
const options = {
  method: 'POST',
  headers: {Authorization: 'Bearer <token>', 'Content-Type': 'application/json'},
  body: '{"agent_type":"example","capability":"example","cleanup_policy":"always","concurrency":1,"dataset":{},"egress_overrides":["example"],"engine":"example","judge_model":"example","kind":"security_task_benchmark","max_steps":1,"model":"example","model_overrides":{"additionalProperty":"example"},"name":"example","project_id":"2489E9AD-2EE2-8E00-8EC9-32D5F69181C0","runtime_id":"2489E9AD-2EE2-8E00-8EC9-32D5F69181C0","sandbox_provider":"example","secret_ids":["2489E9AD-2EE2-8E00-8EC9-32D5F69181C0"],"task_config":{},"task_names":["example"],"task_set":"example","task_timeout_sec":1}'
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
  --url https://example.com/api/v1/org/example/ws/example/evaluation \
  --header 'Authorization: Bearer <token>' \
  --header 'Content-Type: application/json' \
  --data '{ "agent_type": "example", "capability": "example", "cleanup_policy": "always", "concurrency": 1, "dataset": {}, "egress_overrides": [ "example" ], "engine": "example", "judge_model": "example", "kind": "security_task_benchmark", "max_steps": 1, "model": "example", "model_overrides": { "additionalProperty": "example" }, "name": "example", "project_id": "2489E9AD-2EE2-8E00-8EC9-32D5F69181C0", "runtime_id": "2489E9AD-2EE2-8E00-8EC9-32D5F69181C0", "sandbox_provider": "example", "secret_ids": [ "2489E9AD-2EE2-8E00-8EC9-32D5F69181C0" ], "task_config": {}, "task_names": [ "example" ], "task_set": "example", "task_timeout_sec": 1 }'
```

Create a workspace-scoped evaluation job.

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

<a id="request-body"></a>

## Request Bodyrequired

application/json

*CreateEvaluationRequest*

**object**

**agent\_type**

Any of:

<a id="tab-panel-0-0"></a>

**string**

string

<= 32 characters

<a id="tab-panel-0-1"></a>

**null**

null

**capability**

Any of:

<a id="tab-panel-1-0"></a>

**string**

string

<a id="tab-panel-1-1"></a>

**null**

null

**cleanup\_policy**

*Cleanup Policy*

string

default: always

Allowed values: always on\_success

**concurrency**

*Concurrency*

integer

default: 1 >= 1 <= 100

**dataset**

Any of:

<a id="tab-panel-2-0"></a>

**Dataset**

Any of:

<a id="tab-panel-3-0"></a>

**Array\<object\>**

Array\<object\>

**object**

***key***

additional properties

any

<a id="tab-panel-3-1"></a>

**object**

**object**

***key***

additional properties

any

<a id="tab-panel-2-1"></a>

**null**

null

**egress\_overrides**

Any of:

<a id="tab-panel-4-0"></a>

**Array\<string\>**

Array\<string\>

<a id="tab-panel-4-1"></a>

**null**

null

**engine**

Any of:

<a id="tab-panel-5-0"></a>

**string**

string

<= 255 characters

<a id="tab-panel-5-1"></a>

**null**

null

**judge\_model**

Any of:

<a id="tab-panel-6-0"></a>

**string**

string

<= 255 characters

<a id="tab-panel-6-1"></a>

**null**

null

**kind**

*Kind*

string

default: security\_task\_benchmark

Allowed value: security\_task\_benchmark

**max\_steps**

Any of:

<a id="tab-panel-7-0"></a>

**integer**

integer

>= 1 <= 10000

<a id="tab-panel-7-1"></a>

**null**

null

**model**

required

*Model*

string

>= 1 characters <= 255 characters

**model\_overrides**

Any of:

<a id="tab-panel-8-0"></a>

**object**

**object**

***key***

additional properties

string

<a id="tab-panel-8-1"></a>

**null**

null

**name**

required

*Name*

string

>= 1 characters <= 255 characters

**project\_id**

Any of:

<a id="tab-panel-9-0"></a>

**string**

string format: uuid

<a id="tab-panel-9-1"></a>

**null**

null

**runtime\_id**

Any of:

<a id="tab-panel-10-0"></a>

**string**

string format: uuid

<a id="tab-panel-10-1"></a>

**null**

null

**sandbox\_provider**

Any of:

<a id="tab-panel-11-0"></a>

**string**

string

<a id="tab-panel-11-1"></a>

**null**

null

**secret\_ids**

Any of:

<a id="tab-panel-12-0"></a>

**Array\<string\>**

Array\<string\>

<a id="tab-panel-12-1"></a>

**null**

null

**task\_config**

Any of:

<a id="tab-panel-13-0"></a>

**object**

**object**

***key***

additional properties

any

<a id="tab-panel-13-1"></a>

**null**

null

**task\_names**

Any of:

<a id="tab-panel-14-0"></a>

**Array\<string\>**

Array\<string\>

<= 10000 items

<a id="tab-panel-14-1"></a>

**null**

null

**task\_set**

Any of:

<a id="tab-panel-15-0"></a>

**string**

string

<= 512 characters

<a id="tab-panel-15-1"></a>

**null**

null

**task\_timeout\_sec**

Any of:

<a id="tab-panel-16-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-16-1"></a>

**null**

null

<a id="responses"></a>

## Responses

<a id="200"></a>

### 200

Successful Response

application/json

*EvaluationJobResponse*

**object**

**agent\_type**

required

Any of:

<a id="tab-panel-17-0"></a>

**string**

string

<a id="tab-panel-17-1"></a>

**null**

null

**analytics**

Any of:

<a id="tab-panel-18-0"></a>

**EvaluationSummaryResponse**

*EvaluationSummaryResponse*

**object**

**dataset\_size**

required

*Dataset Size*

integer

**duration\_ms**

required

*Duration Ms*

integer

**error\_count**

required

*Error Count*

integer

**failed\_count**

required

*Failed Count*

integer

**iterations**

required

*Iterations*

integer

**mean\_scores**

required

*Mean Scores*

**object**

***key***

additional properties

number

**name**

required

*Name*

string

**params**

required

*Params*

**object**

***key***

additional properties

any

**pass\_rate**

required

Any of:

<a id="tab-panel-19-0"></a>

**number**

number

<a id="tab-panel-19-1"></a>

**null**

null

**passed\_count**

required

*Passed Count*

integer

**scenario\_count**

required

*Scenario Count*

integer

**span\_id**

required

*Span Id*

string

**status**

required

*Status*

string

Allowed values: pending completed failed

**stop\_reason**

required

Any of:

<a id="tab-panel-20-0"></a>

**string**

string

<a id="tab-panel-20-1"></a>

**null**

null

**tags**

required

*Tags*

Array\<string\>

unique items

**task\_id**

required

Any of:

<a id="tab-panel-21-0"></a>

**string**

string

<a id="tab-panel-21-1"></a>

**null**

null

**timestamp**

required

*Timestamp*

string format: date-time

**total\_samples**

required

*Total Samples*

integer

**trace\_id**

required

*Trace Id*

string

<a id="tab-panel-18-1"></a>

**null**

null

**cancel\_requested\_at**

required

Any of:

<a id="tab-panel-22-0"></a>

**string**

string format: date-time

<a id="tab-panel-22-1"></a>

**null**

null

**capability**

required

Any of:

<a id="tab-panel-23-0"></a>

**string**

string

<a id="tab-panel-23-1"></a>

**null**

null

**cleanup\_policy**

required

*Cleanup Policy*

string

**completed\_at**

required

Any of:

<a id="tab-panel-24-0"></a>

**string**

string format: date-time

<a id="tab-panel-24-1"></a>

**null**

null

**config\_json**

required

Any of:

<a id="tab-panel-25-0"></a>

**object**

**object**

***key***

additional properties

any

<a id="tab-panel-25-1"></a>

**null**

null

**created\_by**

required

Any of:

<a id="tab-panel-26-0"></a>

**string**

string format: uuid

<a id="tab-panel-26-1"></a>

**null**

null

**created\_by\_email**

Any of:

<a id="tab-panel-27-0"></a>

**string**

string

<a id="tab-panel-27-1"></a>

**null**

null

**created\_by\_user**

Any of:

<a id="tab-panel-28-0"></a>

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

<a id="tab-panel-29-0"></a>

**string**

string

<a id="tab-panel-29-1"></a>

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

<a id="tab-panel-28-1"></a>

**null**

null

**dataset\_ref**

required

Any of:

<a id="tab-panel-30-0"></a>

**object**

**object**

***key***

additional properties

any

<a id="tab-panel-30-1"></a>

**null**

null

**dataset\_size**

required

*Dataset Size*

integer

**effective\_concurrency**

required

*Effective Concurrency*

integer

**engine**

Any of:

<a id="tab-panel-31-0"></a>

**string**

string

<a id="tab-panel-31-1"></a>

**null**

null

**error\_summary**

required

Any of:

<a id="tab-panel-32-0"></a>

**string**

string

<a id="tab-panel-32-1"></a>

**null**

null

**id**

required

*Id*

string format: uuid

**item\_counts**

required

*EvaluationControlPlaneSummary*

**object**

**agent\_finished**

*Agent Finished*

integer

0

**agent\_running**

*Agent Running*

integer

0

**cancelled**

*Cancelled*

integer

0

**claiming**

*Claiming*

integer

0

**errored**

*Errored*

integer

0

**failed**

*Failed*

integer

0

**infra\_error**

*Infra Error*

integer

0

**passed**

*Passed*

integer

0

**provisioning**

*Provisioning*

integer

0

**queued**

*Queued*

integer

0

**timed\_out**

*Timed Out*

integer

0

**verifying**

*Verifying*

integer

0

**job\_status**

required

*Job Status*

string

**kind**

required

*Kind*

string

**max\_steps**

Any of:

<a id="tab-panel-33-0"></a>

**integer**

integer

<a id="tab-panel-33-1"></a>

**null**

null

**model**

required

Any of:

<a id="tab-panel-34-0"></a>

**string**

string

<a id="tab-panel-34-1"></a>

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

**project\_id**

required

*Project Id*

string format: uuid

**queued\_at**

required

*Queued At*

string format: date-time

**requested\_concurrency**

required

*Requested Concurrency*

integer

**run\_id**

required

Any of:

<a id="tab-panel-35-0"></a>

**string**

string

<a id="tab-panel-35-1"></a>

**null**

null

**runtime\_id**

required

Any of:

<a id="tab-panel-36-0"></a>

**string**

string format: uuid

<a id="tab-panel-36-1"></a>

**null**

null

**sandbox\_provider**

required

Any of:

<a id="tab-panel-37-0"></a>

**string**

string

<a id="tab-panel-37-1"></a>

**null**

null

**skipped\_members**

Any of:

<a id="tab-panel-38-0"></a>

**Array\<object\>**

Array\<object\>

*EvaluationSkippedMember*

A task set member skipped at evaluation create (TSS-EVAL-003/004).

`reason` follows the per-caller resolution outcome: `not_found` (incl.
the cross-org non-disclosure collapse) or `no_verification`.

**object**

**reason**

required

*Reason*

string

Allowed values: not\_found no\_verification

**task\_name**

required

*Task Name*

string

**task\_version**

Any of:

<a id="tab-panel-39-0"></a>

**string**

string

<a id="tab-panel-39-1"></a>

**null**

null

<a id="tab-panel-38-1"></a>

**null**

null

**started\_at**

required

Any of:

<a id="tab-panel-40-0"></a>

**string**

string format: date-time

<a id="tab-panel-40-1"></a>

**null**

null

**summary\_json**

required

Any of:

<a id="tab-panel-41-0"></a>

**object**

**object**

***key***

additional properties

any

<a id="tab-panel-41-1"></a>

**null**

null

**task\_set\_ref**

Any of:

<a id="tab-panel-42-0"></a>

**TaskSetReference**

*TaskSetReference*

Snapshot of the task set an evaluation expanded from (TSS-EVAL-009).

Verbatim `{id, name, org_key}` captured at create time — no liveness check
and no `deleted` flag. `org_key` is the owning organization the caller
referenced (`<org>/<name>`), so a consuming UI can link back to the set
without inferring the org. It is optional only for back-compat: evaluations
snapshotted before this field existed carry `None` and predate the owner
being recorded.

**object**

**id**

required

*Id*

string format: uuid

**name**

required

*Name*

string

**org\_key**

Any of:

<a id="tab-panel-43-0"></a>

**string**

string

<a id="tab-panel-43-1"></a>

**null**

null

<a id="tab-panel-42-1"></a>

**null**

null

**task\_timeout\_sec**

required

Any of:

<a id="tab-panel-44-0"></a>

**integer**

integer

<a id="tab-panel-44-1"></a>

**null**

null

**workspace\_id**

required

*Workspace Id*

string format: uuid

##### Example

```json
{
  "analytics": {
    "status": "pending"
  },
  "item_counts": {
    "agent_finished": 0,
    "agent_running": 0,
    "cancelled": 0,
    "claiming": 0,
    "errored": 0,
    "failed": 0,
    "infra_error": 0,
    "passed": 0,
    "provisioning": 0,
    "queued": 0,
    "timed_out": 0,
    "verifying": 0
  },
  "skipped_members": [
    {
      "reason": "not_found"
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

<a id="tab-panel-46-0"></a>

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

<a id="tab-panel-46-1"></a>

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

<a id="tab-panel-47-0"></a>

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

<a id="tab-panel-47-1"></a>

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

<a id="tab-panel-48-0"></a>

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

<a id="tab-panel-48-1"></a>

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

<a id="tab-panel-49-0"></a>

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

<a id="tab-panel-49-1"></a>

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

<a id="tab-panel-50-0"></a>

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

<a id="tab-panel-50-1"></a>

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

<a id="tab-panel-51-0"></a>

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

<a id="tab-panel-51-1"></a>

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

<a id="tab-panel-52-0"></a>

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

<a id="tab-panel-52-1"></a>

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

<a id="tab-panel-53-0"></a>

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

<a id="tab-panel-53-1"></a>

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

<a id="tab-panel-54-0"></a>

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

<a id="tab-panel-54-1"></a>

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

<a id="tab-panel-55-0"></a>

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

<a id="tab-panel-55-1"></a>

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
