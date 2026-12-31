# Create optimization job

Source: [https://docs.dreadnode.io/api/operations/create_optimization_job/](https://docs.dreadnode.io/api/operations/create_optimization_job/)

<a id="_top"></a>

POST

/api/v1/org/{org}/ws/{workspace}/optimization/jobs


```js
const url = 'https://example.com/api/v1/org/example/ws/example/optimization/jobs';
const options = {
  method: 'POST',
  headers: {Authorization: 'Bearer <token>', 'Content-Type': 'application/json'},
  body: '{"agent_name":"example","backend":"gepa","capability_ref":{"name":"example","version":"example"},"components":["instructions"],"config":{"batch_sampler":"example","cache_evaluation":false,"candidate_selection_strategy":"example","capture_traces":true,"concurrency":1,"dataset_input_mapping":{"additionalProperty":"example"},"display_progress_bar":false,"frontier_type":"instance","include_errors":true,"include_outputs":true,"max_merge_invocations":1,"max_metric_calls":100,"max_reflection_examples":10,"max_runtime_sec":1,"max_side_info_chars":4000,"max_trials":1,"max_trials_without_improvement":1,"merge_val_overlap_floor":1,"module_selector":"example","parallel_rows":1,"perfect_score":1,"reflection_lm":"example","reflection_minibatch_size":1,"reflection_prompt_template":{"additionalProperty":"example"},"seed":0,"skip_perfect_score":true,"task_ref":"example","task_refs":["example"],"timeout_sec":1,"track_best_outputs":false,"val_evaluation_policy":"example","val_task_refs":["example"]},"dataset_ref":{"name":"example","version":"example"},"model":"example","name":"example","objective":"example","project":"example","reward_recipe":{"name":"contains_v1","params":{}},"run_ref":"example","tags":["example"],"target_kind":"capability_agent","task_ref":"example","task_refs":["example"],"timeout_sec":1,"val_dataset_ref":{"name":"example","version":"example"},"val_task_refs":["example"]}'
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
  --url https://example.com/api/v1/org/example/ws/example/optimization/jobs \
  --header 'Authorization: Bearer <token>' \
  --header 'Content-Type: application/json' \
  --data '{ "agent_name": "example", "backend": "gepa", "capability_ref": { "name": "example", "version": "example" }, "components": [ "instructions" ], "config": { "batch_sampler": "example", "cache_evaluation": false, "candidate_selection_strategy": "example", "capture_traces": true, "concurrency": 1, "dataset_input_mapping": { "additionalProperty": "example" }, "display_progress_bar": false, "frontier_type": "instance", "include_errors": true, "include_outputs": true, "max_merge_invocations": 1, "max_metric_calls": 100, "max_reflection_examples": 10, "max_runtime_sec": 1, "max_side_info_chars": 4000, "max_trials": 1, "max_trials_without_improvement": 1, "merge_val_overlap_floor": 1, "module_selector": "example", "parallel_rows": 1, "perfect_score": 1, "reflection_lm": "example", "reflection_minibatch_size": 1, "reflection_prompt_template": { "additionalProperty": "example" }, "seed": 0, "skip_perfect_score": true, "task_ref": "example", "task_refs": [ "example" ], "timeout_sec": 1, "track_best_outputs": false, "val_evaluation_policy": "example", "val_task_refs": [ "example" ] }, "dataset_ref": { "name": "example", "version": "example" }, "model": "example", "name": "example", "objective": "example", "project": "example", "reward_recipe": { "name": "contains_v1", "params": {} }, "run_ref": "example", "tags": [ "example" ], "target_kind": "capability_agent", "task_ref": "example", "task_refs": [ "example" ], "timeout_sec": 1, "val_dataset_ref": { "name": "example", "version": "example" }, "val_task_refs": [ "example" ] }'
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

*CreateOptimizationJobRequest*

Create a hosted optimization job.

**object**

**agent\_name**

Any of:

<a id="tab-panel-0-0"></a>

**string**

string

<a id="tab-panel-0-1"></a>

**null**

null

**backend**

*Backend*

Hosted optimization backend

string

default: gepa

Allowed value: gepa

**capability\_ref**

required

*CapabilityRef*

Capability artifact containing the target agent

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

**components**

Any of:

<a id="tab-panel-1-0"></a>

**Array\<string\>**

Array\<string\>

Allowed values: instructions agent\_prompt capability\_prompt skill\_descriptions skill\_bodies

<a id="tab-panel-1-1"></a>

**null**

null

**config**

*OptimizationJobConfig*

Hosted GEPA adapter settings supported by the current SDK bridge.

**object**

**batch\_sampler**

Any of:

<a id="tab-panel-2-0"></a>

**string**

string

<a id="tab-panel-2-1"></a>

**null**

null

**cache\_evaluation**

*Cache Evaluation*

Enable GEPA evaluation-result caching

boolean

**candidate\_selection\_strategy**

Any of:

<a id="tab-panel-3-0"></a>

**string**

string

<a id="tab-panel-3-1"></a>

**null**

null

**capture\_traces**

*Capture Traces*

Capture Dreadnode trajectories for GEPA reflection

boolean

default: true

**concurrency**

*Concurrency*

How many GEPA candidates to evaluate in parallel. Each concurrent candidate provisions its own TaskEnvironment sandbox(es), so raising this multiplies sandbox pressure by the candidate count.

integer

default: 1 >= 1

**dataset\_input\_mapping**

Any of:

<a id="tab-panel-4-0"></a>

**Array\<string\>**

Array\<string\>

<a id="tab-panel-4-1"></a>

**object**

**object**

***key***

additional properties

string

<a id="tab-panel-4-2"></a>

**null**

null

**display\_progress\_bar**

*Display Progress Bar*

Enable GEPA progress bars in the runtime logs

boolean

**frontier\_type**

Any of:

<a id="tab-panel-5-0"></a>

**string**

string

Allowed values: instance objective hybrid cartesian

<a id="tab-panel-5-1"></a>

**null**

null

**include\_errors**

*Include Errors*

Include execution errors in reflected side info

boolean

default: true

**include\_outputs**

*Include Outputs*

Include generated outputs in reflected side info

boolean

default: true

**max\_merge\_invocations**

Any of:

<a id="tab-panel-6-0"></a>

**integer**

integer

<a id="tab-panel-6-1"></a>

**null**

null

**max\_metric\_calls**

Any of:

<a id="tab-panel-7-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-7-1"></a>

**null**

null

**max\_reflection\_examples**

*Max Reflection Examples*

Maximum examples to retain per reflective minibatch

integer

default: 10 >= 1

**max\_runtime\_sec**

Any of:

<a id="tab-panel-8-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-8-1"></a>

**null**

null

**max\_side\_info\_chars**

*Max Side Info Chars*

Maximum characters retained for per-example side info

integer

default: 4000 >= 256

**max\_trials**

Any of:

<a id="tab-panel-9-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-9-1"></a>

**null**

null

**max\_trials\_without\_improvement**

Any of:

<a id="tab-panel-10-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-10-1"></a>

**null**

null

**merge\_val\_overlap\_floor**

Any of:

<a id="tab-panel-11-0"></a>

**integer**

integer

<a id="tab-panel-11-1"></a>

**null**

null

**module\_selector**

Any of:

<a id="tab-panel-12-0"></a>

**string**

string

<a id="tab-panel-12-1"></a>

**null**

null

**parallel\_rows**

*Parallel Rows*

For target\_kind=‘capability\_env’ only: how many dataset rows to score concurrently within a single candidate evaluation. Each parallel row holds its own TaskEnvironment sandbox. Ignored for target\_kind=‘capability\_agent’.

integer

default: 1 >= 1

**perfect\_score**

Any of:

<a id="tab-panel-13-0"></a>

**number**

number

<a id="tab-panel-13-1"></a>

**null**

null

**reflection\_lm**

Any of:

<a id="tab-panel-14-0"></a>

**string**

string

<a id="tab-panel-14-1"></a>

**null**

null

**reflection\_minibatch\_size**

Any of:

<a id="tab-panel-15-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-15-1"></a>

**null**

null

**reflection\_prompt\_template**

Any of:

<a id="tab-panel-16-0"></a>

**string**

string

<a id="tab-panel-16-1"></a>

**object**

**object**

***key***

additional properties

string

<a id="tab-panel-16-2"></a>

**null**

null

**seed**

*Seed*

Deterministic optimization seed

integer

0

**skip\_perfect\_score**

Any of:

<a id="tab-panel-17-0"></a>

**boolean**

boolean

<a id="tab-panel-17-1"></a>

**null**

null

**task\_ref**

Any of:

<a id="tab-panel-18-0"></a>

**string**

string

<a id="tab-panel-18-1"></a>

**null**

null

**task\_refs**

Any of:

<a id="tab-panel-19-0"></a>

**Array\<string\>**

Array\<string\>

<a id="tab-panel-19-1"></a>

**null**

null

**timeout\_sec**

Any of:

<a id="tab-panel-20-0"></a>

**integer**

integer

> 0

<a id="tab-panel-20-1"></a>

**null**

null

**track\_best\_outputs**

*Track Best Outputs*

Track best outputs in the GEPA result payload

boolean

**val\_evaluation\_policy**

Any of:

<a id="tab-panel-21-0"></a>

**string**

string

<a id="tab-panel-21-1"></a>

**null**

null

**val\_task\_refs**

Any of:

<a id="tab-panel-22-0"></a>

**Array\<string\>**

Array\<string\>

<a id="tab-panel-22-1"></a>

**null**

null

**dataset\_ref**

Any of:

<a id="tab-panel-23-0"></a>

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

<a id="tab-panel-23-1"></a>

**null**

null

**model**

required

*Model*

Model override used by the optimized agent

string

**name**

Any of:

<a id="tab-panel-24-0"></a>

**string**

string

<a id="tab-panel-24-1"></a>

**null**

null

**objective**

Any of:

<a id="tab-panel-25-0"></a>

**string**

string

<a id="tab-panel-25-1"></a>

**null**

null

**project**

Any of:

<a id="tab-panel-26-0"></a>

**string**

string

<a id="tab-panel-26-1"></a>

**null**

null

**reward\_recipe**

required

*RewardRecipe*

Declarative reward recipe evaluated inside the hosted runtime

**object**

**name**

required

*Name*

Reward recipe name

string

Allowed values: contains\_v1 exact\_match\_v1 gsm8k\_v1 row\_reward\_v1 trajectory\_imitation\_v1

**params**

*Params*

Recipe parameters consumed by the hosted runtime

**object**

***key***

additional properties

any

**run\_ref**

Any of:

<a id="tab-panel-27-0"></a>

**string**

string

<a id="tab-panel-27-1"></a>

**null**

null

**tags**

*Tags*

Optional job tags

Array\<string\>

**target\_kind**

*Target Kind*

Serializable optimization target type

string

default: capability\_agent

Allowed values: capability\_agent capability\_env

**task\_ref**

Any of:

<a id="tab-panel-28-0"></a>

**string**

string

<a id="tab-panel-28-1"></a>

**null**

null

**task\_refs**

Any of:

<a id="tab-panel-29-0"></a>

**Array\<string\>**

Array\<string\>

<a id="tab-panel-29-1"></a>

**null**

null

**timeout\_sec**

Any of:

<a id="tab-panel-30-0"></a>

**integer**

integer

> 0

<a id="tab-panel-30-1"></a>

**null**

null

**val\_dataset\_ref**

Any of:

<a id="tab-panel-31-0"></a>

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

<a id="tab-panel-31-1"></a>

**null**

null

**val\_task\_refs**

Any of:

<a id="tab-panel-32-0"></a>

**Array\<string\>**

Array\<string\>

<a id="tab-panel-32-1"></a>

**null**

null

<a id="responses"></a>

## Responses

<a id="200"></a>

### 200

Successful Response

application/json

*OptimizationJobResponse*

Optimization job detail returned by hosted optimization endpoints.

**object**

**agent\_name**

Any of:

<a id="tab-panel-33-0"></a>

**string**

string

<a id="tab-panel-33-1"></a>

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

Allowed value: gepa

**cancel\_requested\_at**

Any of:

<a id="tab-panel-34-0"></a>

**string**

string

<a id="tab-panel-34-1"></a>

**null**

null

**capability**

required

*OptimizationCapabilitySnapshot*

Resolved capability metadata persisted onto an optimization job.

**object**

**artifact\_id**

Any of:

<a id="tab-panel-35-0"></a>

**string**

string

<a id="tab-panel-35-1"></a>

**null**

null

**name**

required

*Name*

Capability artifact name

string

**runtime\_digest**

Any of:

<a id="tab-panel-36-0"></a>

**string**

string

<a id="tab-panel-36-1"></a>

**null**

null

**version**

required

*Version*

Resolved capability version

string

**completed\_at**

Any of:

<a id="tab-panel-37-0"></a>

**string**

string

<a id="tab-panel-37-1"></a>

**null**

null

**components**

*Components*

Array\<string\>

Allowed values: instructions agent\_prompt capability\_prompt skill\_descriptions skill\_bodies

**config**

required

*OptimizationJobConfig*

Hosted GEPA adapter settings supported by the current SDK bridge.

**object**

**batch\_sampler**

Any of:

<a id="tab-panel-38-0"></a>

**string**

string

<a id="tab-panel-38-1"></a>

**null**

null

**cache\_evaluation**

*Cache Evaluation*

Enable GEPA evaluation-result caching

boolean

**candidate\_selection\_strategy**

Any of:

<a id="tab-panel-39-0"></a>

**string**

string

<a id="tab-panel-39-1"></a>

**null**

null

**capture\_traces**

*Capture Traces*

Capture Dreadnode trajectories for GEPA reflection

boolean

default: true

**concurrency**

*Concurrency*

How many GEPA candidates to evaluate in parallel. Each concurrent candidate provisions its own TaskEnvironment sandbox(es), so raising this multiplies sandbox pressure by the candidate count.

integer

default: 1 >= 1

**dataset\_input\_mapping**

Any of:

<a id="tab-panel-40-0"></a>

**Array\<string\>**

Array\<string\>

<a id="tab-panel-40-1"></a>

**object**

**object**

***key***

additional properties

string

<a id="tab-panel-40-2"></a>

**null**

null

**display\_progress\_bar**

*Display Progress Bar*

Enable GEPA progress bars in the runtime logs

boolean

**frontier\_type**

Any of:

<a id="tab-panel-41-0"></a>

**string**

string

Allowed values: instance objective hybrid cartesian

<a id="tab-panel-41-1"></a>

**null**

null

**include\_errors**

*Include Errors*

Include execution errors in reflected side info

boolean

default: true

**include\_outputs**

*Include Outputs*

Include generated outputs in reflected side info

boolean

default: true

**max\_merge\_invocations**

Any of:

<a id="tab-panel-42-0"></a>

**integer**

integer

<a id="tab-panel-42-1"></a>

**null**

null

**max\_metric\_calls**

Any of:

<a id="tab-panel-43-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-43-1"></a>

**null**

null

**max\_reflection\_examples**

*Max Reflection Examples*

Maximum examples to retain per reflective minibatch

integer

default: 10 >= 1

**max\_runtime\_sec**

Any of:

<a id="tab-panel-44-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-44-1"></a>

**null**

null

**max\_side\_info\_chars**

*Max Side Info Chars*

Maximum characters retained for per-example side info

integer

default: 4000 >= 256

**max\_trials**

Any of:

<a id="tab-panel-45-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-45-1"></a>

**null**

null

**max\_trials\_without\_improvement**

Any of:

<a id="tab-panel-46-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-46-1"></a>

**null**

null

**merge\_val\_overlap\_floor**

Any of:

<a id="tab-panel-47-0"></a>

**integer**

integer

<a id="tab-panel-47-1"></a>

**null**

null

**module\_selector**

Any of:

<a id="tab-panel-48-0"></a>

**string**

string

<a id="tab-panel-48-1"></a>

**null**

null

**parallel\_rows**

*Parallel Rows*

For target\_kind=‘capability\_env’ only: how many dataset rows to score concurrently within a single candidate evaluation. Each parallel row holds its own TaskEnvironment sandbox. Ignored for target\_kind=‘capability\_agent’.

integer

default: 1 >= 1

**perfect\_score**

Any of:

<a id="tab-panel-49-0"></a>

**number**

number

<a id="tab-panel-49-1"></a>

**null**

null

**reflection\_lm**

Any of:

<a id="tab-panel-50-0"></a>

**string**

string

<a id="tab-panel-50-1"></a>

**null**

null

**reflection\_minibatch\_size**

Any of:

<a id="tab-panel-51-0"></a>

**integer**

integer

>= 1

<a id="tab-panel-51-1"></a>

**null**

null

**reflection\_prompt\_template**

Any of:

<a id="tab-panel-52-0"></a>

**string**

string

<a id="tab-panel-52-1"></a>

**object**

**object**

***key***

additional properties

string

<a id="tab-panel-52-2"></a>

**null**

null

**seed**

*Seed*

Deterministic optimization seed

integer

0

**skip\_perfect\_score**

Any of:

<a id="tab-panel-53-0"></a>

**boolean**

boolean

<a id="tab-panel-53-1"></a>

**null**

null

**task\_ref**

Any of:

<a id="tab-panel-54-0"></a>

**string**

string

<a id="tab-panel-54-1"></a>

**null**

null

**task\_refs**

Any of:

<a id="tab-panel-55-0"></a>

**Array\<string\>**

Array\<string\>

<a id="tab-panel-55-1"></a>

**null**

null

**timeout\_sec**

Any of:

<a id="tab-panel-56-0"></a>

**integer**

integer

> 0

<a id="tab-panel-56-1"></a>

**null**

null

**track\_best\_outputs**

*Track Best Outputs*

Track best outputs in the GEPA result payload

boolean

**val\_evaluation\_policy**

Any of:

<a id="tab-panel-57-0"></a>

**string**

string

<a id="tab-panel-57-1"></a>

**null**

null

**val\_task\_refs**

Any of:

<a id="tab-panel-58-0"></a>

**Array\<string\>**

Array\<string\>

<a id="tab-panel-58-1"></a>

**null**

null

**created\_at**

required

*Created At*

string

**created\_by**

Any of:

<a id="tab-panel-59-0"></a>

**string**

string

<a id="tab-panel-59-1"></a>

**null**

null

**created\_by\_email**

Any of:

<a id="tab-panel-60-0"></a>

**string**

string

<a id="tab-panel-60-1"></a>

**null**

null

**created\_by\_user**

Any of:

<a id="tab-panel-61-0"></a>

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

<a id="tab-panel-62-0"></a>

**string**

string

<a id="tab-panel-62-1"></a>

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

<a id="tab-panel-61-1"></a>

**null**

null

**dataset\_ref**

Any of:

<a id="tab-panel-63-0"></a>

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

<a id="tab-panel-63-1"></a>

**null**

null

**error**

Any of:

<a id="tab-panel-64-0"></a>

**string**

string

<a id="tab-panel-64-1"></a>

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

Array\<object\>

*OptimizationMetricPoint*

One optimization metric sample for charts and live updates.

**object**

**step**

Any of:

<a id="tab-panel-65-0"></a>

**integer**

integer

<a id="tab-panel-65-1"></a>

**null**

null

**timestamp**

Any of:

<a id="tab-panel-66-0"></a>

**string**

string

<a id="tab-panel-66-1"></a>

**null**

null

**value**

required

*Value*

number

**model**

required

*Model*

string

**name**

Any of:

<a id="tab-panel-67-0"></a>

**string**

string

<a id="tab-panel-67-1"></a>

**null**

null

**objective**

Any of:

<a id="tab-panel-68-0"></a>

**string**

string

<a id="tab-panel-68-1"></a>

**null**

null

**organization\_id**

required

*Organization Id*

string

**project**

Any of:

<a id="tab-panel-69-0"></a>

**string**

string

<a id="tab-panel-69-1"></a>

**null**

null

**reward\_recipe**

Any of:

<a id="tab-panel-70-0"></a>

**RewardRecipe**

*RewardRecipe*

Declarative reward recipe resolved inside the hosted optimizer runtime.

**object**

**name**

required

*Name*

Reward recipe name

string

Allowed values: contains\_v1 exact\_match\_v1 gsm8k\_v1 row\_reward\_v1 trajectory\_imitation\_v1

**params**

*Params*

Recipe parameters consumed by the hosted runtime

**object**

***key***

additional properties

any

<a id="tab-panel-70-1"></a>

**null**

null

**run\_ref**

Any of:

<a id="tab-panel-71-0"></a>

**string**

string

<a id="tab-panel-71-1"></a>

**null**

null

**started\_at**

Any of:

<a id="tab-panel-72-0"></a>

**string**

string

<a id="tab-panel-72-1"></a>

**null**

null

**status**

required

*Status*

string

Allowed values: pending queued running completed failed cancelled

**summary**

*OptimizationSummary*

Normalized optimization outcome summary.

**object**

**best\_candidate**

Any of:

<a id="tab-panel-73-0"></a>

**object**

**object**

***key***

additional properties

string

<a id="tab-panel-73-1"></a>

**null**

null

**best\_score**

Any of:

<a id="tab-panel-74-0"></a>

**number**

number

<a id="tab-panel-74-1"></a>

**null**

null

**best\_scores**

*Best Scores*

Best multi-objective scores, if any

**object**

***key***

additional properties

number

**frontier\_size**

*Frontier Size*

Final Pareto frontier size

integer

0

**metadata**

*Metadata*

Backend-specific result metadata

**object**

***key***

additional properties

any

**objective**

Any of:

<a id="tab-panel-75-0"></a>

**string**

string

<a id="tab-panel-75-1"></a>

**null**

null

**train\_size**

*Train Size*

Effective train-set size

integer

0

**val\_size**

*Val Size*

Effective validation-set size

integer

0

**tags**

*Tags*

Array\<string\>

**target\_kind**

required

*Target Kind*

string

Allowed values: capability\_agent capability\_env

**task\_refs**

Any of:

<a id="tab-panel-76-0"></a>

**Array\<string\>**

Array\<string\>

<a id="tab-panel-76-1"></a>

**null**

null

**val\_dataset\_ref**

Any of:

<a id="tab-panel-77-0"></a>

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

<a id="tab-panel-77-1"></a>

**null**

null

**val\_task\_refs**

Any of:

<a id="tab-panel-78-0"></a>

**Array\<string\>**

Array\<string\>

<a id="tab-panel-78-1"></a>

**null**

null

**workspace\_id**

required

*Workspace Id*

string

##### Example

```json
{
  "backend": "gepa",
  "components": [
    "instructions"
  ],
  "config": {
    "cache_evaluation": false,
    "capture_traces": true,
    "concurrency": 1,
    "display_progress_bar": false,
    "frontier_type": "instance",
    "include_errors": true,
    "include_outputs": true,
    "max_metric_calls": 100,
    "max_reflection_examples": 10,
    "max_side_info_chars": 4000,
    "parallel_rows": 1,
    "seed": 0,
    "track_best_outputs": false
  },
  "reward_recipe": {
    "name": "contains_v1"
  },
  "status": "pending",
  "summary": {
    "frontier_size": 0,
    "train_size": 0,
    "val_size": 0
  },
  "target_kind": "capability_agent"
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

<a id="tab-panel-87-0"></a>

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

<a id="tab-panel-87-1"></a>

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

<a id="tab-panel-88-0"></a>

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

<a id="tab-panel-88-1"></a>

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

<a id="tab-panel-89-0"></a>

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

<a id="tab-panel-89-1"></a>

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
