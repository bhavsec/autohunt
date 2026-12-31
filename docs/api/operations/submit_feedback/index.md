# Submit Feedback

Source: [https://docs.dreadnode.io/api/operations/submit_feedback/](https://docs.dreadnode.io/api/operations/submit_feedback/)

<a id="_top"></a>

POST

/api/v1/feedback


```js
const url = 'https://example.com/api/v1/feedback';
const options = {
  method: 'POST',
  headers: {Authorization: 'Bearer <token>', 'Content-Type': 'application/json'},
  body: '{"actual_result":"example","additional_context":"example","app_version":"example","browser_info":"example","category":"bug","contact_consent":true,"current_url":"example","description":"example","diagnostic_bundle":{"content_base64":"example","filename":"example","sha256":"example","size_bytes":1},"expected_result":"example","organization_key":"example","organization_name":"example","posthog_distinct_id":"example","posthog_session_replay_url":"example","severity":"low","source":"web","steps_to_reproduce":"example","title":"example","workspace_name":"example"}'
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
  --url https://example.com/api/v1/feedback \
  --header 'Authorization: Bearer <token>' \
  --header 'Content-Type: application/json' \
  --data '{ "actual_result": "example", "additional_context": "example", "app_version": "example", "browser_info": "example", "category": "bug", "contact_consent": true, "current_url": "example", "description": "example", "diagnostic_bundle": { "content_base64": "example", "filename": "example", "sha256": "example", "size_bytes": 1 }, "expected_result": "example", "organization_key": "example", "organization_name": "example", "posthog_distinct_id": "example", "posthog_session_replay_url": "example", "severity": "low", "source": "web", "steps_to_reproduce": "example", "title": "example", "workspace_name": "example" }'
```

<a id="authorizations"></a>

## Authorizations

- **[OAuth2PasswordBearer](../../index.md#oauth2passwordbearer)**
- **[APIKeyCookie](../../index.md#apikeycookie)**
- **[APIKeyHeader](../../index.md#apikeyheader)**

<a id="request-body"></a>

## Request Bodyrequired

application/json

*FeedbackRequest*

**object**

**actual\_result**

Any of:

<a id="tab-panel-0-0"></a>

**string**

string

<= 5000 characters

<a id="tab-panel-0-1"></a>

**null**

null

**additional\_context**

Any of:

<a id="tab-panel-1-0"></a>

**string**

string

<= 5000 characters

<a id="tab-panel-1-1"></a>

**null**

null

**app\_version**

Any of:

<a id="tab-panel-2-0"></a>

**string**

string

<= 200 characters

<a id="tab-panel-2-1"></a>

**null**

null

**browser\_info**

Any of:

<a id="tab-panel-3-0"></a>

**string**

string

<= 1000 characters

<a id="tab-panel-3-1"></a>

**null**

null

**category**

required

*FeedbackCategory*

string

Allowed values: bug feedback feature

**contact\_consent**

*Contact Consent*

User consents to follow-up contact

boolean

default: true

**current\_url**

Any of:

<a id="tab-panel-4-0"></a>

**string**

string

<a id="tab-panel-4-1"></a>

**null**

null

**description**

required

*Description*

Detailed description

string

>= 1 characters <= 5000 characters

**diagnostic\_bundle**

Any of:

<a id="tab-panel-5-0"></a>

**DiagnosticBundleUpload**

*DiagnosticBundleUpload*

Bounded diagnostic archive supplied by the TUI.

**object**

**content\_base64**

required

*Content Base64*

string

>= 1 characters <= 2796204 characters

**filename**

required

*Filename*

string

>= 1 characters <= 120 characters /^dreadnode-report-[A-Za-z0-9.\_-]+\.zip$/

**sha256**

required

*Sha256*

string

/^[a-f0-9]{64}$/

**size\_bytes**

required

*Size Bytes*

integer

> 0 <= 2097152

<a id="tab-panel-5-1"></a>

**null**

null

**expected\_result**

Any of:

<a id="tab-panel-6-0"></a>

**string**

string

<= 5000 characters

<a id="tab-panel-6-1"></a>

**null**

null

**organization\_key**

Any of:

<a id="tab-panel-7-0"></a>

**string**

string

<= 200 characters

<a id="tab-panel-7-1"></a>

**null**

null

**organization\_name**

Any of:

<a id="tab-panel-8-0"></a>

**string**

string

<= 200 characters

<a id="tab-panel-8-1"></a>

**null**

null

**posthog\_distinct\_id**

Any of:

<a id="tab-panel-9-0"></a>

**string**

string

<= 200 characters

<a id="tab-panel-9-1"></a>

**null**

null

**posthog\_session\_replay\_url**

Any of:

<a id="tab-panel-10-0"></a>

**string**

string

<a id="tab-panel-10-1"></a>

**null**

null

**severity**

*FeedbackSeverity*

string

default: medium

Allowed values: low medium high critical

**source**

*Source*

string

default: web

Allowed values: web tui

**steps\_to\_reproduce**

Any of:

<a id="tab-panel-11-0"></a>

**string**

string

<= 5000 characters

<a id="tab-panel-11-1"></a>

**null**

null

**title**

required

*Title*

Brief summary

string

>= 1 characters <= 200 characters

**workspace\_name**

Any of:

<a id="tab-panel-12-0"></a>

**string**

string

<= 200 characters

<a id="tab-panel-12-1"></a>

**null**

null

<a id="responses"></a>

## Responses

<a id="201"></a>

### 201

Successful Response

application/json

*FeedbackResponse*

**object**

**delivery\_status**

required

*Delivery Status*

string

Allowed values: delivered partial stored

**linear\_issue\_id**

Any of:

<a id="tab-panel-13-0"></a>

**string**

string

<a id="tab-panel-13-1"></a>

**null**

null

**linear\_issue\_url**

Any of:

<a id="tab-panel-14-0"></a>

**string**

string

<a id="tab-panel-14-1"></a>

**null**

null

**message**

required

*Message*

string

**report\_id**

required

*Report Id*

string

**retained\_until**

required

*Retained Until*

string

**success**

required

*Success*

boolean

##### Example

```json
{
  "delivery_status": "delivered"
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

<a id="tab-panel-15-0"></a>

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

<a id="tab-panel-15-1"></a>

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

<a id="tab-panel-16-0"></a>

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

<a id="tab-panel-16-1"></a>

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
