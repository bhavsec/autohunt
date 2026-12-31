# List Grouped Sessions

Source: [https://docs.dreadnode.io/api/operations/list_grouped_sessions/](https://docs.dreadnode.io/api/operations/list_grouped_sessions/)

<a id="_top"></a>

GET

/api/v1/org/{org}/ws/{workspace}/sessions/grouped


```js
const url = 'https://example.com/api/v1/org/example/ws/example/sessions/grouped?archived=active&include_workload_sessions=false&page=1&limit=20';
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
  --url 'https://example.com/api/v1/org/example/ws/example/sessions/grouped?archived=active&include_workload_sessions=false&page=1&limit=20' \
  --header 'Authorization: Bearer <token>'
```

List visible sessions grouped by workflow/session group.

Pagination is by group key. The `group=None` bucket represents legacy
sessions with no group.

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

**user\_id**

Any of:

<a id="tab-panel-0-0"></a>

**string**

string format: uuid

<a id="tab-panel-0-1"></a>

**null**

null

Optional user ID to scope to a single session owner.

**project\_id**

Any of:

<a id="tab-panel-1-0"></a>

**Array\<string\>**

Array\<string\>

<a id="tab-panel-1-1"></a>

**null**

null

Filter by one or more project IDs.

**agent**

Any of:

<a id="tab-panel-2-0"></a>

**Array\<string\>**

Array\<string\>

<a id="tab-panel-2-1"></a>

**null**

null

Filter by one or more session agents.

**model**

Any of:

<a id="tab-panel-3-0"></a>

**Array\<string\>**

Array\<string\>

<a id="tab-panel-3-1"></a>

**null**

null

Filter by one or more session models.

**origin**

Any of:

<a id="tab-panel-4-0"></a>

**Array\<string\>**

Array\<string\>

<a id="tab-panel-4-1"></a>

**null**

null

Filter by one or more session origins.

**user**

Any of:

<a id="tab-panel-5-0"></a>

**Array\<string\>**

Array\<string\>

<a id="tab-panel-5-1"></a>

**null**

null

Filter by one or more session owner IDs.

**archived**

*Archived*

Session-state filter (active / inactive / archived / any).

string

default: active

Allowed values: active inactive archived any

Session-state filter (active / inactive / archived / any).

**label**

Any of:

<a id="tab-panel-6-0"></a>

**Array\<string\>**

Array\<string\>

<a id="tab-panel-6-1"></a>

**null**

null

Label filter as `key:value`; repeat for OR within a key.

**search**

Any of:

<a id="tab-panel-7-0"></a>

**string**

string

<= 200 characters

<a id="tab-panel-7-1"></a>

**null**

null

Free-form session search.

**include\_workload\_sessions**

*Include Workload Sessions*

Include workload-origin sessions.

boolean

Include workload-origin sessions.

**page**

*Page*

Page number

integer

default: 1 >= 1

Page number

**limit**

*Limit*

Groups per page

integer

default: 20 >= 1 <= 100

Groups per page

<a id="responses"></a>

## Responses

<a id="200"></a>

### 200

Successful Response

application/json

*GroupedSessionListResponse*

Paginated grouped session list.

**object**

**groups**

required

*Groups*

Session groups

Array\<object\>

*GroupedSessionEntry*

**object**

**group**

required

Any of:

<a id="tab-panel-8-0"></a>

**SessionGroupSummary**

*SessionGroupSummary*

Visible rollup for one session group.

**object**

**active\_session\_count**

required

*Active Session Count*

integer

**capability**

required

Any of:

<a id="tab-panel-9-0"></a>

**string**

string

<a id="tab-panel-9-1"></a>

**null**

null

**capability\_version**

required

Any of:

<a id="tab-panel-10-0"></a>

**string**

string

<a id="tab-panel-10-1"></a>

**null**

null

**completed\_at**

required

Any of:

<a id="tab-panel-11-0"></a>

**string**

string format: date-time

<a id="tab-panel-11-1"></a>

**null**

null

**created\_at**

required

*Created At*

string format: date-time

**evaluation\_id**

required

Any of:

<a id="tab-panel-12-0"></a>

**string**

string format: uuid

<a id="tab-panel-12-1"></a>

**null**

null

**evaluation\_item\_attempt\_id**

required

Any of:

<a id="tab-panel-13-0"></a>

**string**

string format: uuid

<a id="tab-panel-13-1"></a>

**null**

null

**evaluation\_item\_id**

required

Any of:

<a id="tab-panel-14-0"></a>

**string**

string format: uuid

<a id="tab-panel-14-1"></a>

**null**

null

**id**

required

*Id*

string format: uuid

**kind**

required

*Kind*

string

Allowed values: worker\_run evaluation\_item workflow workflow\_run

**last\_activity\_at**

required

Any of:

<a id="tab-panel-15-0"></a>

**string**

string format: date-time

<a id="tab-panel-15-1"></a>

**null**

null

**message\_count**

required

*Message Count*

integer

**runtime\_id**

required

Any of:

<a id="tab-panel-16-0"></a>

**string**

string format: uuid

<a id="tab-panel-16-1"></a>

**null**

null

**session\_count**

required

*Session Count*

integer

**started\_at**

required

Any of:

<a id="tab-panel-17-0"></a>

**string**

string format: date-time

<a id="tab-panel-17-1"></a>

**null**

null

**status**

required

Any of:

<a id="tab-panel-18-0"></a>

**string**

string

Allowed values: running completed failed cancelled

<a id="tab-panel-18-1"></a>

**null**

null

**title**

required

Any of:

<a id="tab-panel-19-0"></a>

**string**

string

<a id="tab-panel-19-1"></a>

**null**

null

**total\_tokens**

required

*Total Tokens*

integer

**updated\_at**

required

*Updated At*

string format: date-time

**worker**

required

Any of:

<a id="tab-panel-20-0"></a>

**string**

string

<a id="tab-panel-20-1"></a>

**null**

null

<a id="tab-panel-8-1"></a>

**null**

null

**sessions**

required

*Sessions*

Array\<object\>

*SessionResponse*

Session response for list and detail views.

**object**

**agent**

required

Any of:

<a id="tab-panel-21-0"></a>

**string**

string

<a id="tab-panel-21-1"></a>

**null**

null

**archived\_at**

required

Any of:

<a id="tab-panel-22-0"></a>

**string**

string format: date-time

<a id="tab-panel-22-1"></a>

**null**

null

**created\_at**

required

*Created At*

string format: date-time

**created\_by**

Any of:

<a id="tab-panel-23-0"></a>

**SessionCreatorResponse**

*SessionCreatorResponse*

Small denormalized view of a user attached to a session.

Used for both the creator (`created_by`, from the eager-loaded
`SessionORM.user`) and the sharer (`shared_by`, from
`SessionORM.shared_by_user`) — the role is carried by the field name, not
the type. The user’s id is embedded here alongside their email, so clients
render attribution without a follow-up request. Only the creator has a
separate raw id on the session (`user_id`); `shared_by.id` is the
sharer’s only id on the wire.

**object**

**email**

required

*Email*

string

**full\_name**

Any of:

<a id="tab-panel-24-0"></a>

**string**

string

<a id="tab-panel-24-1"></a>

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

<a id="tab-panel-23-1"></a>

**null**

null

**frozen\_at**

required

Any of:

<a id="tab-panel-25-0"></a>

**string**

string format: date-time

<a id="tab-panel-25-1"></a>

**null**

null

**frozen\_by**

required

Any of:

<a id="tab-panel-26-0"></a>

**string**

string

Allowed values: evaluation user

<a id="tab-panel-26-1"></a>

**null**

null

**group**

Any of:

<a id="tab-panel-27-0"></a>

**SessionGroupSummary**

*SessionGroupSummary*

Visible rollup for one session group.

**object**

**active\_session\_count**

required

*Active Session Count*

integer

**capability**

required

Any of:

<a id="tab-panel-28-0"></a>

**string**

string

<a id="tab-panel-28-1"></a>

**null**

null

**capability\_version**

required

Any of:

<a id="tab-panel-29-0"></a>

**string**

string

<a id="tab-panel-29-1"></a>

**null**

null

**completed\_at**

required

Any of:

<a id="tab-panel-30-0"></a>

**string**

string format: date-time

<a id="tab-panel-30-1"></a>

**null**

null

**created\_at**

required

*Created At*

string format: date-time

**evaluation\_id**

required

Any of:

<a id="tab-panel-31-0"></a>

**string**

string format: uuid

<a id="tab-panel-31-1"></a>

**null**

null

**evaluation\_item\_attempt\_id**

required

Any of:

<a id="tab-panel-32-0"></a>

**string**

string format: uuid

<a id="tab-panel-32-1"></a>

**null**

null

**evaluation\_item\_id**

required

Any of:

<a id="tab-panel-33-0"></a>

**string**

string format: uuid

<a id="tab-panel-33-1"></a>

**null**

null

**id**

required

*Id*

string format: uuid

**kind**

required

*Kind*

string

Allowed values: worker\_run evaluation\_item workflow workflow\_run

**last\_activity\_at**

required

Any of:

<a id="tab-panel-34-0"></a>

**string**

string format: date-time

<a id="tab-panel-34-1"></a>

**null**

null

**message\_count**

required

*Message Count*

integer

**runtime\_id**

required

Any of:

<a id="tab-panel-35-0"></a>

**string**

string format: uuid

<a id="tab-panel-35-1"></a>

**null**

null

**session\_count**

required

*Session Count*

integer

**started\_at**

required

Any of:

<a id="tab-panel-36-0"></a>

**string**

string format: date-time

<a id="tab-panel-36-1"></a>

**null**

null

**status**

required

Any of:

<a id="tab-panel-37-0"></a>

**string**

string

Allowed values: running completed failed cancelled

<a id="tab-panel-37-1"></a>

**null**

null

**title**

required

Any of:

<a id="tab-panel-38-0"></a>

**string**

string

<a id="tab-panel-38-1"></a>

**null**

null

**total\_tokens**

required

*Total Tokens*

integer

**updated\_at**

required

*Updated At*

string format: date-time

**worker**

required

Any of:

<a id="tab-panel-39-0"></a>

**string**

string

<a id="tab-panel-39-1"></a>

**null**

null

<a id="tab-panel-27-1"></a>

**null**

null

**group\_id**

required

Any of:

<a id="tab-panel-40-0"></a>

**string**

string format: uuid

<a id="tab-panel-40-1"></a>

**null**

null

**id**

required

*Id*

string format: uuid

**labels**

*Labels*

Labels attached to this session as `{key: [value, ...]}`.

**object**

***key***

additional properties

Array\<string\>

**last\_message\_at**

required

Any of:

<a id="tab-panel-41-0"></a>

**string**

string format: date-time

<a id="tab-panel-41-1"></a>

**null**

null

**message\_count**

required

*Message Count*

integer

**model**

required

*Model*

string

**origin**

*Origin*

Session origin (SES-ORG-001). `user` for interactive sessions, `eval` for evaluation-worker sessions, `worker` for capability-worker sessions.

string

default: user

Allowed values: user eval worker

**pinned**

Any of:

<a id="tab-panel-42-0"></a>

**boolean**

boolean

<a id="tab-panel-42-1"></a>

**null**

null

**preview\_text**

Any of:

<a id="tab-panel-43-0"></a>

**string**

string

<a id="tab-panel-43-1"></a>

**null**

null

**project\_id**

required

Any of:

<a id="tab-panel-44-0"></a>

**string**

string format: uuid

<a id="tab-panel-44-1"></a>

**null**

null

**project\_key**

Any of:

<a id="tab-panel-45-0"></a>

**string**

string

<a id="tab-panel-45-1"></a>

**null**

null

**project\_name**

required

Any of:

<a id="tab-panel-46-0"></a>

**string**

string

<a id="tab-panel-46-1"></a>

**null**

null

**recent\_message\_count**

Any of:

<a id="tab-panel-47-0"></a>

**integer**

integer

<= 25

<a id="tab-panel-47-1"></a>

**null**

null

**runtime\_id**

required

Any of:

<a id="tab-panel-48-0"></a>

**string**

string format: uuid

<a id="tab-panel-48-1"></a>

**null**

null

**shared\_at**

Any of:

<a id="tab-panel-49-0"></a>

**string**

string format: date-time

<a id="tab-panel-49-1"></a>

**null**

null

**shared\_by**

Any of:

<a id="tab-panel-50-0"></a>

**SessionCreatorResponse**

*SessionCreatorResponse*

Small denormalized view of a user attached to a session.

Used for both the creator (`created_by`, from the eager-loaded
`SessionORM.user`) and the sharer (`shared_by`, from
`SessionORM.shared_by_user`) — the role is carried by the field name, not
the type. The user’s id is embedded here alongside their email, so clients
render attribution without a follow-up request. Only the creator has a
separate raw id on the session (`user_id`); `shared_by.id` is the
sharer’s only id on the wire.

**object**

**email**

required

*Email*

string

**full\_name**

Any of:

<a id="tab-panel-51-0"></a>

**string**

string

<a id="tab-panel-51-1"></a>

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

<a id="tab-panel-50-1"></a>

**null**

null

**title**

required

Any of:

<a id="tab-panel-52-0"></a>

**string**

string

<a id="tab-panel-52-1"></a>

**null**

null

**updated\_at**

required

*Updated At*

string format: date-time

**usage**

required

*SessionUsageResponse*

Aggregated token usage for a session.

All fields are derived at read time from per-message usage columns on
`session_messages`. Pre-migration sessions (no usage data) report
zeros; new sessions with no inference yet report zeros and
`last_generation_input_tokens=None`.

**object**

**compaction\_count**

required

*Compaction Count*

integer

**current\_cache\_creation\_input\_tokens**

required

*Current Cache Creation Input Tokens*

integer

**current\_cache\_read\_input\_tokens**

required

*Current Cache Read Input Tokens*

integer

**current\_cost\_usd**

required

Any of:

<a id="tab-panel-53-0"></a>

**number**

number

<a id="tab-panel-53-1"></a>

**null**

null

**current\_input\_tokens**

required

*Current Input Tokens*

integer

**current\_message\_count**

required

*Current Message Count*

Non-compacted message count — the subset the transcript paginates. `current` means the current era (consistent with the other `current_*` usage fields), NOT a pagination page; it diverges from `total_message_count` once the session has been compacted.

integer

**current\_output\_tokens**

required

*Current Output Tokens*

integer

**current\_tool\_call\_count**

required

*Current Tool Call Count*

integer

**last\_generation\_input\_tokens**

required

Any of:

<a id="tab-panel-54-0"></a>

**integer**

integer

<a id="tab-panel-54-1"></a>

**null**

null

**total\_cache\_creation\_input\_tokens**

required

*Total Cache Creation Input Tokens*

integer

**total\_cache\_read\_input\_tokens**

required

*Total Cache Read Input Tokens*

integer

**total\_cost\_usd**

required

Any of:

<a id="tab-panel-55-0"></a>

**number**

number

<a id="tab-panel-55-1"></a>

**null**

null

**total\_input\_tokens**

required

*Total Input Tokens*

integer

**total\_message\_count**

required

*Total Message Count*

Lifetime message count — every message, compacted included.

integer

**total\_output\_tokens**

required

*Total Output Tokens*

integer

**total\_tool\_call\_count**

required

*Total Tool Call Count*

integer

**user\_id**

required

*User Id*

string format: uuid

**visibility**

required

*Visibility*

Discovery visibility only: private means unlisted, workspace means listed. Both are readable with workspace access.

string

Allowed values: private workspace

**workspace\_id**

required

*Workspace Id*

string format: uuid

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
  "groups": [
    {
      "group": {
        "kind": "worker_run",
        "status": "running"
      },
      "sessions": [
        {
          "frozen_by": "evaluation",
          "group": {
            "kind": "worker_run",
            "status": "running"
          },
          "origin": "user",
          "visibility": "private"
        }
      ]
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

<a id="tab-panel-56-0"></a>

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

<a id="tab-panel-56-1"></a>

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

<a id="tab-panel-57-0"></a>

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

<a id="tab-panel-57-1"></a>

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

<a id="tab-panel-58-0"></a>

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

<a id="tab-panel-58-1"></a>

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

<a id="tab-panel-59-0"></a>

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

<a id="tab-panel-59-1"></a>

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

<a id="tab-panel-60-0"></a>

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

<a id="tab-panel-60-1"></a>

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

<a id="tab-panel-61-0"></a>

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

<a id="tab-panel-61-1"></a>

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
