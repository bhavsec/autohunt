# Reconnect runtime (deprecated)

Source: [https://docs.dreadnode.io/api/operations/reconnect_runtime/](https://docs.dreadnode.io/api/operations/reconnect_runtime/)

<a id="_top"></a>

Deprecated

POST

/api/v1/org/{org}/ws/{workspace}/runtimes/{runtime\_id}/reconnect


```js
const url = 'https://example.com/api/v1/org/example/ws/example/runtimes/example/reconnect';
const options = {
  method: 'POST',
  headers: {Authorization: 'Bearer <token>', 'Content-Type': 'application/json'},
  body: '{"requested_runtime_limit_seconds":1,"secret_ids":["2489E9AD-2EE2-8E00-8EC9-32D5F69181C0"]}'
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
  --url https://example.com/api/v1/org/example/ws/example/runtimes/example/reconnect \
  --header 'Authorization: Bearer <token>' \
  --header 'Content-Type: application/json' \
  --data '{ "requested_runtime_limit_seconds": 1, "secret_ids": [ "2489E9AD-2EE2-8E00-8EC9-32D5F69181C0" ] }'
```

RT-API-022: deprecated alias for start.

`start` returns the sandbox’s credential without disturbing it, which is
what reconnect meant. A paused runtime still 409s, and a runtime with
nothing live still cold-starts — both as reconnect did. Retained only for
clients released before the credential model changed.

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

**runtime\_id**

required

*Runtime Id*

Runtime key or UUID

string

Runtime key or UUID

<a id="request-body"></a>

## Request Body

application/json

Any of:

<a id="tab-panel-0-0"></a>

**RuntimeStartRequest**

*RuntimeStartRequest*

Inputs for materializing a runtime or issuing a client credential.

**object**

**requested\_runtime\_limit\_seconds**

Any of:

<a id="tab-panel-1-0"></a>

**integer**

integer

>= 60

<a id="tab-panel-1-1"></a>

**null**

null

**secret\_ids**

Any of:

<a id="tab-panel-2-0"></a>

**Array\<string\>**

Array\<string\>

<a id="tab-panel-2-1"></a>

**null**

null

<a id="tab-panel-0-1"></a>

**null**

null

##### Example (generated)

```json
{
  "requested_runtime_limit_seconds": 1,
  "secret_ids": [
    "2489E9AD-2EE2-8E00-8EC9-32D5F69181C0"
  ]
}
```

<a id="responses"></a>

## Responses

<a id="200"></a>

### 200

Successful Response

application/json

*RuntimeStartResponse*

Response from start, including the requesting client’s credential.

**object**

**config\_digest**

required

*Config Digest*

string

**config\_version**

required

*Config Version*

string

**created\_at**

required

*Created At*

string format: date-time

**created\_by**

Any of:

<a id="tab-panel-3-0"></a>

**string**

string format: uuid

<a id="tab-panel-3-1"></a>

**null**

null

**description**

Any of:

<a id="tab-panel-4-0"></a>

**string**

string

<a id="tab-panel-4-1"></a>

**null**

null

**id**

required

*Id*

string format: uuid

**instance**

Any of:

<a id="tab-panel-5-0"></a>

**RuntimeInstanceData**

*RuntimeInstanceData*

Current sandbox materialization for a durable runtime.

**object**

**actual\_runtime\_limit\_seconds**

Any of:

<a id="tab-panel-6-0"></a>

**integer**

integer

<a id="tab-panel-6-1"></a>

**null**

null

**billed\_credits**

*Billed Credits*

integer

0

**configured\_runtime\_limit\_seconds**

Any of:

<a id="tab-panel-7-0"></a>

**integer**

integer

<a id="tab-panel-7-1"></a>

**null**

null

**configured\_runtime\_limit\_source\_level**

Any of:

<a id="tab-panel-8-0"></a>

**string**

string

Allowed values: l1\_platform\_max l1\_platform\_default l2\_org\_max l3\_org\_default l4\_requested

<a id="tab-panel-8-1"></a>

**null**

null

**created\_at**

required

*Created At*

string format: date-time

**estimated\_total\_credits**

*Estimated Total Credits*

integer

0

**expires\_at**

Any of:

<a id="tab-panel-9-0"></a>

**string**

string format: date-time

<a id="tab-panel-9-1"></a>

**null**

null

**pause\_reason**

Any of:

<a id="tab-panel-10-0"></a>

**string**

string

Allowed values: timeout user insufficient\_credits member\_limit\_exceeded

<a id="tab-panel-10-1"></a>

**null**

null

**provider**

required

*Provider*

string

**provider\_sandbox\_id**

required

*Provider Sandbox Id*

string

**requested\_runtime\_limit\_seconds**

Any of:

<a id="tab-panel-11-0"></a>

**integer**

integer

<a id="tab-panel-11-1"></a>

**null**

null

**requested\_runtime\_limit\_source\_level**

Any of:

<a id="tab-panel-12-0"></a>

**string**

string

Allowed values: l1\_platform\_max l1\_platform\_default l2\_org\_max l3\_org\_default l4\_requested

<a id="tab-panel-12-1"></a>

**null**

null

**running\_credits**

*Running Credits*

integer

0

**runtime\_limited\_by\_credits**

*Runtime Limited By Credits*

boolean

**sandbox\_id**

required

*Sandbox Id*

string format: uuid

**sandbox\_url**

Any of:

<a id="tab-panel-13-0"></a>

**string**

string

<a id="tab-panel-13-1"></a>

**null**

null

**startup\_timing**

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

**state**

required

*State*

string

Allowed values: running paused killed

**supports\_pause**

*Supports Pause*

Whether the backing provider can suspend this sandbox. Clients omit the pause affordance when false rather than offering an operation that returns 409. Read this field; do not infer it from `provider`. See RT-INS-008.

boolean

**total\_runtime\_seconds**

required

*Total Runtime Seconds*

integer

<a id="tab-panel-5-1"></a>

**null**

null

**key**

required

*Key*

string

**materialization\_stale**

*Materialization Stale*

boolean

**name**

required

*Name*

string

**owned\_by\_me**

*Owned By Me*

Whether the requesting user owns this runtime and may operate it.

boolean

**project\_id**

required

Any of:

<a id="tab-panel-15-0"></a>

**string**

string format: uuid

<a id="tab-panel-15-1"></a>

**null**

null

**project\_key**

Any of:

<a id="tab-panel-16-0"></a>

**string**

string

<a id="tab-panel-16-1"></a>

**null**

null

**project\_name**

Any of:

<a id="tab-panel-17-0"></a>

**string**

string

<a id="tab-panel-17-1"></a>

**null**

null

**sandbox\_token**

required

*Sandbox Token*

string

**status**

required

*Status*

string

Allowed values: idle running paused

**updated\_at**

required

*Updated At*

string format: date-time

**workspace\_id**

required

*Workspace Id*

string format: uuid

##### Example

```json
{
  "instance": {
    "billed_credits": 0,
    "configured_runtime_limit_source_level": "l1_platform_max",
    "estimated_total_credits": 0,
    "pause_reason": "timeout",
    "requested_runtime_limit_source_level": "l1_platform_max",
    "running_credits": 0,
    "runtime_limited_by_credits": false,
    "state": "running",
    "supports_pause": false
  },
  "materialization_stale": false,
  "owned_by_me": false,
  "status": "idle"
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

<a id="tab-panel-28-0"></a>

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

<a id="tab-panel-28-1"></a>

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
