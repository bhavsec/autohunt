# Device Verify Page

Source: [https://docs.dreadnode.io/api/operations/device_verify_page/](https://docs.dreadnode.io/api/operations/device_verify_page/)

<a id="_top"></a>

GET

/login/device


```js
const url = 'https://example.com/login/device';
const options = {method: 'GET'};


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
  --url https://example.com/login/device
```

Redirect to frontend device verification page.

<a id="parameters"></a>

## Parameters

<a id="query-parameters"></a>

### Query Parameters

**code**

Any of:

<a id="tab-panel-0-0"></a>

**string**

string

<a id="tab-panel-0-1"></a>

**null**

null

<a id="responses"></a>

## Responses

<a id="307"></a>

### 307

Successful Response

<a id="422"></a>

### 422

Validation Error

application/json

*HTTPValidationError*

**object**

**detail**

*Detail*

Array\<object\>

*ValidationError*

**object**

**ctx**

*Context*

**object**

**input**

*Input*

**loc**

required

*Location*

Array

**msg**

required

*Message*

string

**type**

required

*Error Type*

string

##### Example (generated)

```json
{
  "detail": [
    {
      "ctx": {},
      "input": "example",
      "loc": [
        "example"
      ],
      "msg": "example",
      "type": "example"
    }
  ]
}
```
