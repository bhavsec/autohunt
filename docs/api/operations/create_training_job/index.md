# Create training job

Source: [https://docs.dreadnode.io/api/operations/create_training_job/](https://docs.dreadnode.io/api/operations/create_training_job/)

<a id="_top"></a>

POST

/api/v1/org/{org}/ws/{workspace}/training/jobs


```js
const url = 'https://example.com/api/v1/org/example/ws/example/training/jobs';
const options = {
  method: 'POST',
  headers: {Authorization: 'Bearer <token>', 'Content-Type': 'application/json'},
  body: '{"backend":"tinker","capability_ref":{"name":"example","version":"example"},"config":{"batch_size":1,"checkpoint_interval":1,"dataset_ref":{"name":"example","version":"example"},"epochs":1,"eval_dataset_ref":{"name":"example","version":"example"},"gradient_accumulation_steps":1,"learning_rate":1,"lora_alpha":1,"lora_rank":1,"max_sequence_length":1,"steps":1,"trajectory_dataset_refs":[{"name":"example","version":"example"}]},"model":"example","name":"example","project_ref":"example","run_ref":"example","tags":["example"],"trainer_type":"sft"}'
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
  --url https://example.com/api/v1/org/example/ws/example/training/jobs \
  --header 'Authorization: Bearer <token>' \
  --header 'Content-Type: application/json' \
  --data '{ "backend": "tinker", "capability_ref": { "name": "example", "version": "example" }, "config": { "batch_size": 1, "checkpoint_interval": 1, "dataset_ref": { "name": "example", "version": "example" }, "epochs": 1, "eval_dataset_ref": { "name": "example", "version": "example" }, "gradient_accumulation_steps": 1, "learning_rate": 1, "lora_alpha": 1, "lora_rank": 1, "max_sequence_length": 1, "steps": 1, "trajectory_dataset_refs": [ { "name": "example", "version": "example" } ] }, "model": "example", "name": "example", "project_ref": "example", "run_ref": "example", "tags": [ "example" ], "trainer_type": "sft" }'
```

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

Any of:

<a id="tab-panel-0-0"></a>

**CreateTinkerSFTJobRequest**

*CreateTinkerSFTJobRequest*

Create a hosted Tinker SFT job.

**object**

**backend**

*Backend*

string

default: tinker

Allowed value: tinker

**capability\_ref**

required

*CapabilityRef*

Capability artifact used as the training policy scaffold

**object**

**name**

required

*Name*

Capability artifact name

string

**version**

required

*Version*

Explicit capability version

string

**config**

required

*TinkerSFTJobConfig*

Configuration for a hosted Tinker SFT job.

**object**

**batch\_size**

Any of:

<a id="tab-panel-1-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-1-1"></a>

**null**

null

**checkpoint\_interval**

Any of:

<a id="tab-panel-2-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-2-1"></a>

**null**

null

**dataset\_ref**

Any of:

<a id="tab-panel-3-0"></a>

**DatasetRef**

*DatasetRef*

Stable reference to a versioned dataset artifact.

**object**

**name**

required

*Name*

Dataset artifact name

string

**version**

required

*Version*

Explicit dataset version

string

<a id="tab-panel-3-1"></a>

**null**

null

**epochs**

Any of:

<a id="tab-panel-4-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-4-1"></a>

**null**

null

**eval\_dataset\_ref**

Any of:

<a id="tab-panel-5-0"></a>

**DatasetRef**

*DatasetRef*

Stable reference to a versioned dataset artifact.

**object**

**name**

required

*Name*

Dataset artifact name

string

**version**

required

*Version*

Explicit dataset version

string

<a id="tab-panel-5-1"></a>

**null**

null

**gradient\_accumulation\_steps**

Any of:

<a id="tab-panel-6-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-6-1"></a>

**null**

null

**learning\_rate**

Any of:

<a id="tab-panel-7-0"></a>

**number**

number

> 0

<a id="tab-panel-7-1"></a>

**null**

null

**lora\_alpha**

Any of:

<a id="tab-panel-8-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-8-1"></a>

**null**

null

**lora\_rank**

Any of:

<a id="tab-panel-9-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-9-1"></a>

**null**

null

**max\_sequence\_length**

Any of:

<a id="tab-panel-10-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-10-1"></a>

**null**

null

**steps**

Any of:

<a id="tab-panel-11-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-11-1"></a>

**null**

null

**trajectory\_dataset\_refs**

*Trajectory Dataset Refs*

Optional Worlds trajectory dataset references used for SFT ETL

Array\<object\>

*DatasetRef*

Stable reference to a versioned dataset artifact.

**object**

**name**

required

*Name*

Dataset artifact name

string

**version**

required

*Version*

Explicit dataset version

string

**model**

required

*Model*

Base model or adapter target

string

**name**

Any of:

<a id="tab-panel-12-0"></a>

**string**

string

<a id="tab-panel-12-1"></a>

**null**

null

**project\_ref**

Any of:

<a id="tab-panel-13-0"></a>

**string**

string

<a id="tab-panel-13-1"></a>

**null**

null

**run\_ref**

Any of:

<a id="tab-panel-14-0"></a>

**string**

string

<a id="tab-panel-14-1"></a>

**null**

null

**tags**

*Tags*

Optional job tags

Array\<string\>

**trainer\_type**

*Trainer Type*

string

default: sft

Allowed value: sft

<a id="tab-panel-0-1"></a>

**CreateTinkerRLJobRequest**

*CreateTinkerRLJobRequest*

Create a hosted Tinker RL job.

**object**

**backend**

*Backend*

string

default: tinker

Allowed value: tinker

**capability\_ref**

required

*CapabilityRef*

Capability artifact used as the training policy scaffold

**object**

**name**

required

*Name*

Capability artifact name

string

**version**

required

*Version*

Explicit capability version

string

**config**

required

*TinkerRLJobConfig*

Configuration for a hosted Tinker RL job.

**object**

**algorithm**

required

*Algorithm*

Tinker RL algorithm

string

Allowed values: importance\_sampling ppo

**batch\_size**

Any of:

<a id="tab-panel-15-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-15-1"></a>

**null**

null

**checkpoint\_interval**

Any of:

<a id="tab-panel-16-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-16-1"></a>

**null**

null

**eval\_dataset\_ref**

Any of:

<a id="tab-panel-17-0"></a>

**DatasetRef**

*DatasetRef*

Stable reference to a versioned dataset artifact.

**object**

**name**

required

*Name*

Dataset artifact name

string

**version**

required

*Version*

Explicit dataset version

string

<a id="tab-panel-17-1"></a>

**null**

null

**eval\_interval**

Any of:

<a id="tab-panel-18-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-18-1"></a>

**null**

null

**eval\_max\_rollouts**

Any of:

<a id="tab-panel-19-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-19-1"></a>

**null**

null

**execution\_mode**

*Execution Mode*

RL execution mode. one\_step\_off\_async keeps one rollout group in flight; fully\_async widens the same pipeline to bounded multi-group async training.

string

default: sync

Allowed values: sync one\_step\_off\_async fully\_async

**learning\_rate**

Any of:

<a id="tab-panel-20-0"></a>

**number**

number

> 0

<a id="tab-panel-20-1"></a>

**null**

null

**lora\_rank**

Any of:

<a id="tab-panel-21-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-21-1"></a>

**null**

null

**max\_episode\_steps**

Any of:

<a id="tab-panel-22-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-22-1"></a>

**null**

null

**max\_new\_tokens**

Any of:

<a id="tab-panel-23-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-23-1"></a>

**null**

null

**max\_steps\_off\_policy**

Any of:

<a id="tab-panel-24-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-24-1"></a>

**null**

null

**max\_turns**

Any of:

<a id="tab-panel-25-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-25-1"></a>

**null**

null

**num\_rollouts**

Any of:

<a id="tab-panel-26-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-26-1"></a>

**null**

null

**prompt\_dataset\_ref**

Any of:

<a id="tab-panel-27-0"></a>

**DatasetRef**

*DatasetRef*

Stable reference to a versioned dataset artifact.

**object**

**name**

required

*Name*

Dataset artifact name

string

**version**

required

*Version*

Explicit dataset version

string

<a id="tab-panel-27-1"></a>

**null**

null

**prompt\_split**

Any of:

<a id="tab-panel-28-0"></a>

**string**

string

<a id="tab-panel-28-1"></a>

**null**

null

**reward\_recipe**

Any of:

<a id="tab-panel-29-0"></a>

**RewardRecipe**

*RewardRecipe*

Named reward or verification recipe resolved server-side.

**object**

**name**

required

*Name*

Server-side reward recipe name

string

**params**

*Params*

Recipe parameters resolved by the training worker

**object**

***key***

additional properties

any

<a id="tab-panel-29-1"></a>

**null**

null

**steps**

Any of:

<a id="tab-panel-30-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-30-1"></a>

**null**

null

**stop**

Any of:

<a id="tab-panel-31-0"></a>

**Array\<string\>**

Array\<string\>

<a id="tab-panel-31-1"></a>

**null**

null

**task\_ref**

Any of:

<a id="tab-panel-32-0"></a>

**string**

string

<a id="tab-panel-32-1"></a>

**null**

null

**temperature**

Any of:

<a id="tab-panel-33-0"></a>

**number**

number

<a id="tab-panel-33-1"></a>

**null**

null

**trajectory\_dataset\_refs**

*Trajectory Dataset Refs*

Optional Worlds trajectory dataset references used for offline RL ETL

Array\<object\>

*DatasetRef*

Stable reference to a versioned dataset artifact.

**object**

**name**

required

*Name*

Dataset artifact name

string

**version**

required

*Version*

Explicit dataset version

string

**weight\_sync\_interval**

Any of:

<a id="tab-panel-34-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-34-1"></a>

**null**

null

**world\_agent\_name**

Any of:

<a id="tab-panel-35-0"></a>

**string**

string

<a id="tab-panel-35-1"></a>

**null**

null

**world\_goal**

Any of:

<a id="tab-panel-36-0"></a>

**string**

string

<a id="tab-panel-36-1"></a>

**null**

null

**world\_manifest\_id**

Any of:

<a id="tab-panel-37-0"></a>

**string**

string

<a id="tab-panel-37-1"></a>

**null**

null

**world\_reward**

Any of:

<a id="tab-panel-38-0"></a>

**WorldRewardPolicy**

*WorldRewardPolicy*

SDK-side reward policy for live Worlds RL rollouts.

**object**

**name**

required

*Name*

Reward policy or preset name

string

**params**

*Params*

Optional reward-policy parameters or component definitions

**object**

***key***

additional properties

any

<a id="tab-panel-38-1"></a>

**null**

null

**world\_runtime\_id**

Any of:

<a id="tab-panel-39-0"></a>

**string**

string

<a id="tab-panel-39-1"></a>

**null**

null

**model**

required

*Model*

Base model or adapter target

string

**name**

Any of:

<a id="tab-panel-40-0"></a>

**string**

string

<a id="tab-panel-40-1"></a>

**null**

null

**project\_ref**

Any of:

<a id="tab-panel-41-0"></a>

**string**

string

<a id="tab-panel-41-1"></a>

**null**

null

**run\_ref**

Any of:

<a id="tab-panel-42-0"></a>

**string**

string

<a id="tab-panel-42-1"></a>

**null**

null

**tags**

*Tags*

Optional job tags

Array\<string\>

**trainer\_type**

*Trainer Type*

string

default: rl

Allowed value: rl

<a id="tab-panel-0-2"></a>

**CreateRayGRPOJobRequest**

*CreateRayGRPOJobRequest*

Create a hosted Ray GRPO job.

**object**

**backend**

*Backend*

string

default: ray

Allowed value: ray

**capability\_ref**

required

*CapabilityRef*

Capability artifact used as the training policy scaffold

**object**

**name**

required

*Name*

Capability artifact name

string

**version**

required

*Version*

Explicit capability version

string

**config**

required

*RayGRPOJobConfig*

Configuration for a hosted Ray GRPO job.

**object**

**algorithm**

*Algorithm*

Ray RL algorithm

string

default: grpo

Allowed value: grpo

**batch\_size**

Any of:

<a id="tab-panel-43-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-43-1"></a>

**null**

null

**buffer\_size**

Any of:

<a id="tab-panel-44-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-44-1"></a>

**null**

null

**checkpoint\_interval**

Any of:

<a id="tab-panel-45-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-45-1"></a>

**null**

null

**execution\_mode**

*Execution Mode*

Ray execution mode

string

default: async

Allowed values: async colocated distributed

**learning\_rate**

Any of:

<a id="tab-panel-46-0"></a>

**number**

number

> 0

<a id="tab-panel-46-1"></a>

**null**

null

**max\_episode\_steps**

Any of:

<a id="tab-panel-47-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-47-1"></a>

**null**

null

**max\_turns**

Any of:

<a id="tab-panel-48-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-48-1"></a>

**null**

null

**num\_rollout\_workers**

Any of:

<a id="tab-panel-49-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-49-1"></a>

**null**

null

**num\_rollouts**

Any of:

<a id="tab-panel-50-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-50-1"></a>

**null**

null

**prompt\_dataset\_ref**

required

*DatasetRef*

Prompt dataset used to seed RL episodes

**object**

**name**

required

*Name*

Dataset artifact name

string

**version**

required

*Version*

Explicit dataset version

string

**reward\_recipe**

Any of:

<a id="tab-panel-51-0"></a>

**RewardRecipe**

*RewardRecipe*

Named reward or verification recipe resolved server-side.

**object**

**name**

required

*Name*

Server-side reward recipe name

string

**params**

*Params*

Recipe parameters resolved by the training worker

**object**

***key***

additional properties

any

<a id="tab-panel-51-1"></a>

**null**

null

**task\_ref**

required

*Task Ref*

Task/environment definition reference

string

**model**

required

*Model*

Base model or adapter target

string

**name**

Any of:

<a id="tab-panel-52-0"></a>

**string**

string

<a id="tab-panel-52-1"></a>

**null**

null

**project\_ref**

Any of:

<a id="tab-panel-53-0"></a>

**string**

string

<a id="tab-panel-53-1"></a>

**null**

null

**run\_ref**

Any of:

<a id="tab-panel-54-0"></a>

**string**

string

<a id="tab-panel-54-1"></a>

**null**

null

**tags**

*Tags*

Optional job tags

Array\<string\>

**trainer\_type**

*Trainer Type*

string

default: rl

Allowed value: rl

<a id="responses"></a>

## Responses

<a id="200"></a>

### 200

Successful Response

application/json

*TrainingJobResponse*

Training job detail returned by hosted training endpoints.

**object**

**algorithm**

Any of:

<a id="tab-panel-55-0"></a>

**string**

string

Allowed values: grpo importance\_sampling ppo

<a id="tab-panel-55-1"></a>

**null**

null

**artifacts**

*Artifacts*

**object**

***key***

additional properties

any

**backend**

required

*Backend*

string

Allowed values: tinker ray

**cancel\_requested\_at**

Any of:

<a id="tab-panel-56-0"></a>

**string**

string format: date-time

<a id="tab-panel-56-1"></a>

**null**

null

**capability**

required

*TrainingCapabilitySnapshot*

Resolved capability metadata persisted onto a training job.

**object**

**artifact\_id**

Any of:

<a id="tab-panel-57-0"></a>

**string**

string

<a id="tab-panel-57-1"></a>

**null**

null

**name**

required

*Name*

Capability artifact name

string

**runtime\_digest**

Any of:

<a id="tab-panel-58-0"></a>

**string**

string

<a id="tab-panel-58-1"></a>

**null**

null

**version**

required

*Version*

Resolved capability version

string

**completed\_at**

Any of:

<a id="tab-panel-59-0"></a>

**string**

string format: date-time

<a id="tab-panel-59-1"></a>

**null**

null

**config**

*Config*

The raw submit-time job configuration (TinkerSFTJobConfig / TinkerRLJobConfig / RayGRPOJobConfig serialized as JSON). The SDK-side `fetch_and_build_payload` reads fields like `learning_rate`, `batch_size`, `steps` from here to reconstruct the training payload in the sandbox.

**object**

***key***

additional properties

any

**created\_at**

required

*Created At*

string format: date-time

**created\_by**

Any of:

<a id="tab-panel-60-0"></a>

**string**

string

<a id="tab-panel-60-1"></a>

**null**

null

**created\_by\_email**

Any of:

<a id="tab-panel-61-0"></a>

**string**

string

<a id="tab-panel-61-1"></a>

**null**

null

**created\_by\_user**

Any of:

<a id="tab-panel-62-0"></a>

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

<a id="tab-panel-63-0"></a>

**string**

string

<a id="tab-panel-63-1"></a>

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

<a id="tab-panel-62-1"></a>

**null**

null

**dataset\_ref**

Any of:

<a id="tab-panel-64-0"></a>

**DatasetRef**

*DatasetRef*

Stable reference to a versioned dataset artifact.

**object**

**name**

required

*Name*

Dataset artifact name

string

**version**

required

*Version*

Explicit dataset version

string

<a id="tab-panel-64-1"></a>

**null**

null

**error**

Any of:

<a id="tab-panel-65-0"></a>

**string**

string

<a id="tab-panel-65-1"></a>

**null**

null

**id**

required

*Id*

string

**metrics**

*Metrics*

**object**

***key***

additional properties

any

**model**

required

*Model*

string

**name**

Any of:

<a id="tab-panel-66-0"></a>

**string**

string

<a id="tab-panel-66-1"></a>

**null**

null

**organization\_id**

required

*Organization Id*

string

**project\_ref**

Any of:

<a id="tab-panel-67-0"></a>

**string**

string

<a id="tab-panel-67-1"></a>

**null**

null

**prompt\_dataset\_ref**

Any of:

<a id="tab-panel-68-0"></a>

**DatasetRef**

*DatasetRef*

Stable reference to a versioned dataset artifact.

**object**

**name**

required

*Name*

Dataset artifact name

string

**version**

required

*Version*

Explicit dataset version

string

<a id="tab-panel-68-1"></a>

**null**

null

**run\_ref**

Any of:

<a id="tab-panel-69-0"></a>

**string**

string

<a id="tab-panel-69-1"></a>

**null**

null

**started\_at**

Any of:

<a id="tab-panel-70-0"></a>

**string**

string format: date-time

<a id="tab-panel-70-1"></a>

**null**

null

**status**

required

*Status*

string

Allowed values: queued running completed failed cancelled

**tags**

*Tags*

Array\<string\>

**task\_ref**

Any of:

<a id="tab-panel-71-0"></a>

**string**

string

<a id="tab-panel-71-1"></a>

**null**

null

**trainer\_type**

required

*Trainer Type*

string

Allowed values: sft rl

**trajectory\_dataset\_refs**

*Trajectory Dataset Refs*

Array\<object\>

*DatasetRef*

Stable reference to a versioned dataset artifact.

**object**

**name**

required

*Name*

Dataset artifact name

string

**version**

required

*Version*

Explicit dataset version

string

**workspace\_id**

required

*Workspace Id*

string

**world\_agent\_name**

Any of:

<a id="tab-panel-72-0"></a>

**string**

string

<a id="tab-panel-72-1"></a>

**null**

null

**world\_goal**

Any of:

<a id="tab-panel-73-0"></a>

**string**

string

<a id="tab-panel-73-1"></a>

**null**

null

**world\_manifest\_id**

Any of:

<a id="tab-panel-74-0"></a>

**string**

string

<a id="tab-panel-74-1"></a>

**null**

null

**world\_runtime\_id**

Any of:

<a id="tab-panel-75-0"></a>

**string**

string

<a id="tab-panel-75-1"></a>

**null**

null

##### Example

```json
{
  "algorithm": "grpo",
  "backend": "tinker",
  "status": "queued",
  "trainer_type": "sft"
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

<a id="tab-panel-76-0"></a>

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

<a id="tab-panel-76-1"></a>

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

<a id="tab-panel-77-0"></a>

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

<a id="tab-panel-77-1"></a>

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

<a id="tab-panel-78-0"></a>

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

<a id="tab-panel-78-1"></a>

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

<a id="tab-panel-79-0"></a>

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

<a id="tab-panel-79-1"></a>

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

<a id="tab-panel-80-0"></a>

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

<a id="tab-panel-80-1"></a>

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

<a id="tab-panel-81-0"></a>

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

<a id="tab-panel-81-1"></a>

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

<a id="tab-panel-82-0"></a>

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

<a id="tab-panel-82-1"></a>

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

<a id="tab-panel-83-0"></a>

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

<a id="tab-panel-83-1"></a>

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

<a id="tab-panel-84-0"></a>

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

<a id="tab-panel-84-1"></a>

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

<a id="tab-panel-85-0"></a>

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

<a id="tab-panel-85-1"></a>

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

<a id="tab-panel-86-0"></a>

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

<a id="tab-panel-86-1"></a>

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
