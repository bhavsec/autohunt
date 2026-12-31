# Get project item type

Source: [https://docs.dreadnode.io/api/operations/get_project_item_type/](https://docs.dreadnode.io/api/operations/get_project_item_type/)

<a id="_top"></a>

GET

/api/v1/org/{org}/ws/{workspace}/projects/{project}/item-types/{identifier}


```js
const url = 'https://example.com/api/v1/org/example/ws/example/projects/example/item-types/example';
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
  --url https://example.com/api/v1/org/example/ws/example/projects/example/item-types/example \
  --header 'Authorization: Bearer <token>'
```

Get one registry or legacy project type with visibility-filtered usage.

<a id="authorizations"></a>

## Authorizations

- **[OAuth2PasswordBearer](../../index.md#oauth2passwordbearer)**
- **[APIKeyCookie](../../index.md#apikeycookie)**
- **[APIKeyHeader](../../index.md#apikeyheader)**

<a id="parameters"></a>

## Parameters

<a id="path-parameters"></a>

### Path Parameters

**identifier**

required

*Identifier*

string

**org**

required

*Org*

Organization slug

string

Organization slug

**project**

required

*Project*

Project slug or UUID

string

Project slug or UUID

**workspace**

required

*Workspace*

Workspace slug

string

Workspace slug

<a id="responses"></a>

## Responses

<a id="200"></a>

### 200

Successful Response

application/json

*ProjectItemTypeDetail*

**object**

**current\_contract**

required

Any of:

<a id="tab-panel-0-0"></a>

**ItemTypeContractResponse**

*ItemTypeContractResponse*

The validated immutable contract for one exact registry version.

**object**

**definition\_id**

required

*Definition Id*

string format: uuid

**description**

required

*Description*

string

**emission\_guidance**

required

*Emission Guidance*

string

**examples**

required

*Examples*

Array\<object\>

**object**

***key***

additional properties

any

**identifier**

required

*Identifier*

string

**intended\_use**

required

*Intended Use*

string

**json\_schema**

required

*Json Schema*

**object**

***key***

additional properties

any

**label**

required

*Label*

string

**plural\_label**

required

*Plural Label*

string

**render**

required

*RegistryRenderMetadata*

Constrained display hints; arbitrary renderer configuration is forbidden.

**object**

**badge\_fields**

*Badge Fields*

Array\<string\>

<= 8 items

**description\_field**

Any of:

<a id="tab-panel-1-0"></a>

**string**

string

>= 1 characters <= 64 characters

<a id="tab-panel-1-1"></a>

**null**

null

**title\_field**

Any of:

<a id="tab-panel-2-0"></a>

**string**

string

>= 1 characters <= 64 characters

<a id="tab-panel-2-1"></a>

**null**

null

**version**

required

*ItemTypeVersionSummary*

Identity and lifecycle for one immutable published registry version.

**object**

**compatible\_with\_predecessor**

required

Any of:

<a id="tab-panel-3-0"></a>

**boolean**

boolean

<a id="tab-panel-3-1"></a>

**null**

null

**contract\_hash**

required

*Contract Hash*

string

**id**

required

*Id*

string format: uuid

**predecessor\_version\_id**

required

Any of:

<a id="tab-panel-4-0"></a>

**string**

string format: uuid

<a id="tab-panel-4-1"></a>

**null**

null

**published\_at**

required

*Published At*

string format: date-time

**schema\_hash**

required

*Schema Hash*

string

**state**

required

*State*

string

Allowed values: draft active deprecated disabled

**version**

required

*Version*

integer

>= 1

<a id="tab-panel-0-1"></a>

**null**

null

**producer\_usage**

required

*Producer Usage*

Array\<object\>

*ProjectItemTypeProducerUsage*

Caller-visible project items grouped by producer and stored version.

**object**

**capability\_name**

required

*Capability Name*

string

**capability\_version**

required

Any of:

<a id="tab-panel-5-0"></a>

**string**

string

<a id="tab-panel-5-1"></a>

**null**

null

**stored\_version**

required

Any of:

<a id="tab-panel-6-0"></a>

**ItemTypeVersionSummary**

*ItemTypeVersionSummary*

Identity and lifecycle for one immutable published registry version.

**object**

**compatible\_with\_predecessor**

required

Any of:

<a id="tab-panel-7-0"></a>

**boolean**

boolean

<a id="tab-panel-7-1"></a>

**null**

null

**contract\_hash**

required

*Contract Hash*

string

**id**

required

*Id*

string format: uuid

**predecessor\_version\_id**

required

Any of:

<a id="tab-panel-8-0"></a>

**string**

string format: uuid

<a id="tab-panel-8-1"></a>

**null**

null

**published\_at**

required

*Published At*

string format: date-time

**schema\_hash**

required

*Schema Hash*

string

**state**

required

*State*

string

Allowed values: draft active deprecated disabled

**version**

required

*Version*

integer

>= 1

<a id="tab-panel-6-1"></a>

**null**

null

**visible\_item\_count**

required

*Visible Item Count*

integer

>= 1

**summary**

required

*ProjectItemTypeSummary*

Registry metadata merged with caller-visible project usage.

**object**

**current\_version**

required

Any of:

<a id="tab-panel-9-0"></a>

**ItemTypeVersionSummary**

*ItemTypeVersionSummary*

Identity and lifecycle for one immutable published registry version.

**object**

**compatible\_with\_predecessor**

required

Any of:

<a id="tab-panel-10-0"></a>

**boolean**

boolean

<a id="tab-panel-10-1"></a>

**null**

null

**contract\_hash**

required

*Contract Hash*

string

**id**

required

*Id*

string format: uuid

**predecessor\_version\_id**

required

Any of:

<a id="tab-panel-11-0"></a>

**string**

string format: uuid

<a id="tab-panel-11-1"></a>

**null**

null

**published\_at**

required

*Published At*

string format: date-time

**schema\_hash**

required

*Schema Hash*

string

**state**

required

*State*

string

Allowed values: draft active deprecated disabled

**version**

required

*Version*

integer

>= 1

<a id="tab-panel-9-1"></a>

**null**

null

**definition\_id**

required

Any of:

<a id="tab-panel-12-0"></a>

**string**

string format: uuid

<a id="tab-panel-12-1"></a>

**null**

null

**definition\_state**

required

Any of:

<a id="tab-panel-13-0"></a>

**string**

string

Allowed values: draft active deprecated disabled

<a id="tab-panel-13-1"></a>

**null**

null

**description**

required

Any of:

<a id="tab-panel-14-0"></a>

**string**

string

<a id="tab-panel-14-1"></a>

**null**

null

**emission\_guidance**

required

Any of:

<a id="tab-panel-15-0"></a>

**string**

string

<a id="tab-panel-15-1"></a>

**null**

null

**identifier**

required

*Identifier*

string

**intended\_use**

required

Any of:

<a id="tab-panel-16-0"></a>

**string**

string

<a id="tab-panel-16-1"></a>

**null**

null

**label**

required

*Label*

string

**legacy\_item\_count**

required

*Legacy Item Count*

integer

**plural\_label**

required

*Plural Label*

string

**referenced\_versions**

required

*Referenced Versions*

Array\<object\>

*ItemTypeReferencedVersion*

An exact registry version stored by caller-visible project items.

**object**

**version**

required

*ItemTypeVersionSummary*

Identity and lifecycle for one immutable published registry version.

**object**

**compatible\_with\_predecessor**

required

Any of:

<a id="tab-panel-17-0"></a>

**boolean**

boolean

<a id="tab-panel-17-1"></a>

**null**

null

**contract\_hash**

required

*Contract Hash*

string

**id**

required

*Id*

string format: uuid

**predecessor\_version\_id**

required

Any of:

<a id="tab-panel-18-0"></a>

**string**

string format: uuid

<a id="tab-panel-18-1"></a>

**null**

null

**published\_at**

required

*Published At*

string format: date-time

**schema\_hash**

required

*Schema Hash*

string

**state**

required

*State*

string

Allowed values: draft active deprecated disabled

**version**

required

*Version*

integer

>= 1

**visible\_item\_count**

required

*Visible Item Count*

integer

>= 1

**render**

required

Any of:

<a id="tab-panel-19-0"></a>

**RegistryRenderMetadata**

*RegistryRenderMetadata*

Constrained display hints; arbitrary renderer configuration is forbidden.

**object**

**badge\_fields**

*Badge Fields*

Array\<string\>

<= 8 items

**description\_field**

Any of:

<a id="tab-panel-20-0"></a>

**string**

string

>= 1 characters <= 64 characters

<a id="tab-panel-20-1"></a>

**null**

null

**title\_field**

Any of:

<a id="tab-panel-21-0"></a>

**string**

string

>= 1 characters <= 64 characters

<a id="tab-panel-21-1"></a>

**null**

null

<a id="tab-panel-19-1"></a>

**null**

null

**resolution**

required

*Resolution*

string

Allowed values: registry legacy

**source**

required

Any of:

<a id="tab-panel-22-0"></a>

**string**

string

Allowed values: builtin imported migration

<a id="tab-panel-22-1"></a>

**null**

null

**visible\_item\_count**

required

*Visible Item Count*

integer

##### Example

```json
{
  "current_contract": {
    "version": {
      "state": "draft"
    }
  },
  "producer_usage": [
    {
      "stored_version": {
        "state": "draft"
      }
    }
  ],
  "summary": {
    "current_version": {
      "state": "draft"
    },
    "definition_state": "draft",
    "referenced_versions": [
      {
        "version": {
          "state": "draft"
        }
      }
    ],
    "resolution": "registry",
    "source": "builtin"
  }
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
