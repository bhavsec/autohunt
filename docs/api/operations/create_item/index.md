# Create item

Source: [https://docs.dreadnode.io/api/operations/create_item/](https://docs.dreadnode.io/api/operations/create_item/)

<a id="_top"></a>

POST

/api/v1/org/{org}/ws/{workspace}/projects/{project}/items


```js
const url = 'https://example.com/api/v1/org/example/ws/example/projects/example/items';
const options = {
  method: 'POST',
  headers: {Authorization: 'Bearer <token>', 'Content-Type': 'application/json'},
  body: '{"capability":"example","capability_version":"example","data":{},"dedupe_key":"example","item_type":"example","links":[{"relationship":"example","target_item_id":"2489E9AD-2EE2-8E00-8EC9-32D5F69181C0","target_ref":"example"}],"notes":"example","ref":"example","schema_ref":"example","session_id":"2489E9AD-2EE2-8E00-8EC9-32D5F69181C0","source":"api","span_id":"example","status":"open","title":"example","trace_id":"example"}'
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
  --url https://example.com/api/v1/org/example/ws/example/projects/example/items \
  --header 'Authorization: Bearer <token>' \
  --header 'Content-Type: application/json' \
  --data '{ "capability": "example", "capability_version": "example", "data": {}, "dedupe_key": "example", "item_type": "example", "links": [ { "relationship": "example", "target_item_id": "2489E9AD-2EE2-8E00-8EC9-32D5F69181C0", "target_ref": "example" } ], "notes": "example", "ref": "example", "schema_ref": "example", "session_id": "2489E9AD-2EE2-8E00-8EC9-32D5F69181C0", "source": "api", "span_id": "example", "status": "open", "title": "example", "trace_id": "example" }'
```

Create a structured item in a project (used by the runtime report\_item tool).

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

*CreateItemRequest*

**object**

**capability**

Any of:

<a id="tab-panel-0-0"></a>

**string**

string

<= 255 characters

<a id="tab-panel-0-1"></a>

**null**

null

**capability\_version**

Any of:

<a id="tab-panel-1-0"></a>

**string**

string

<= 64 characters

<a id="tab-panel-1-1"></a>

**null**

null

**data**

*Data*

**object**

***key***

additional properties

any

**dedupe\_key**

Any of:

<a id="tab-panel-2-0"></a>

**string**

string

<= 64 characters

<a id="tab-panel-2-1"></a>

**null**

null

**item\_type**

required

*Item Type*

string

>= 1 characters <= 64 characters

**links**

Any of:

<a id="tab-panel-3-0"></a>

**Array\<object\>**

Array\<object\>

<= 100 items

*CreateItemLinkRequest*

Create a directed link from the path item to a target.

The target is addressed by `target_item_id` (UUID) or `target_ref` (the
agent-assigned ref) — exactly one. Refs let agents link without juggling UUIDs.

**object**

**relationship**

required

*Relationship*

string

>= 1 characters <= 64 characters

**target\_item\_id**

Any of:

<a id="tab-panel-4-0"></a>

**string**

string format: uuid

<a id="tab-panel-4-1"></a>

**null**

null

**target\_ref**

Any of:

<a id="tab-panel-5-0"></a>

**string**

string

<= 128 characters

<a id="tab-panel-5-1"></a>

**null**

null

<a id="tab-panel-3-1"></a>

**null**

null

**notes**

Any of:

<a id="tab-panel-6-0"></a>

**string**

string

<= 4000 characters

<a id="tab-panel-6-1"></a>

**null**

null

**ref**

Any of:

<a id="tab-panel-7-0"></a>

**string**

string

<= 128 characters

<a id="tab-panel-7-1"></a>

**null**

null

**schema\_ref**

Any of:

<a id="tab-panel-8-0"></a>

**string**

string

<= 255 characters

<a id="tab-panel-8-1"></a>

**null**

null

**session\_id**

Any of:

<a id="tab-panel-9-0"></a>

**string**

string format: uuid

<a id="tab-panel-9-1"></a>

**null**

null

**source**

*Source*

string

default: api

Allowed values: api runtime extracted

**span\_id**

Any of:

<a id="tab-panel-10-0"></a>

**string**

string

<= 16 characters

<a id="tab-panel-10-1"></a>

**null**

null

**status**

Any of:

<a id="tab-panel-11-0"></a>

**string**

string

Allowed values: open triaged verified resolved dismissed

<a id="tab-panel-11-1"></a>

**null**

null

**title**

Any of:

<a id="tab-panel-12-0"></a>

**string**

string

<= 512 characters

<a id="tab-panel-12-1"></a>

**null**

null

**trace\_id**

Any of:

<a id="tab-panel-13-0"></a>

**string**

string

<= 32 characters

<a id="tab-panel-13-1"></a>

**null**

null

<a id="responses"></a>

## Responses

<a id="201"></a>

### 201

Successful Response

application/json

*ItemResponse*

**object**

**capability**

required

Any of:

<a id="tab-panel-14-0"></a>

**string**

string

<a id="tab-panel-14-1"></a>

**null**

null

**capability\_version**

required

Any of:

<a id="tab-panel-15-0"></a>

**string**

string

<a id="tab-panel-15-1"></a>

**null**

null

**created\_at**

required

*Created At*

string format: date-time

**created\_by**

required

Any of:

<a id="tab-panel-16-0"></a>

**string**

string format: uuid

<a id="tab-panel-16-1"></a>

**null**

null

**data**

required

*Data*

**object**

***key***

additional properties

any

**dedupe\_key**

required

Any of:

<a id="tab-panel-17-0"></a>

**string**

string

<a id="tab-panel-17-1"></a>

**null**

null

**disposition**

required

Any of:

<a id="tab-panel-18-0"></a>

**object**

**object**

***key***

additional properties

any

<a id="tab-panel-18-1"></a>

**null**

null

**effective\_status**

required

Any of:

<a id="tab-panel-19-0"></a>

**string**

string

<a id="tab-panel-19-1"></a>

**null**

null

**id**

required

*Id*

string format: uuid

**item\_type**

required

*Item Type*

string

**item\_type\_definition\_id**

Any of:

<a id="tab-panel-20-0"></a>

**string**

string format: uuid

<a id="tab-panel-20-1"></a>

**null**

null

**item\_type\_version\_id**

Any of:

<a id="tab-panel-21-0"></a>

**string**

string format: uuid

<a id="tab-panel-21-1"></a>

**null**

null

**organization\_id**

required

*Organization Id*

string format: uuid

**project\_id**

required

*Project Id*

string format: uuid

**ref**

required

Any of:

<a id="tab-panel-22-0"></a>

**string**

string

<a id="tab-panel-22-1"></a>

**null**

null

**schema\_ref**

required

Any of:

<a id="tab-panel-23-0"></a>

**string**

string

<a id="tab-panel-23-1"></a>

**null**

null

**session\_id**

required

Any of:

<a id="tab-panel-24-0"></a>

**string**

string format: uuid

<a id="tab-panel-24-1"></a>

**null**

null

**source**

required

*Source*

string

Allowed values: api runtime extracted

**span\_id**

required

Any of:

<a id="tab-panel-25-0"></a>

**string**

string

<a id="tab-panel-25-1"></a>

**null**

null

**title**

required

Any of:

<a id="tab-panel-26-0"></a>

**string**

string

<a id="tab-panel-26-1"></a>

**null**

null

**trace\_id**

required

Any of:

<a id="tab-panel-27-0"></a>

**string**

string

<a id="tab-panel-27-1"></a>

**null**

null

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
  "source": "api"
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
