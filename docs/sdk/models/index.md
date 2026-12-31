# dreadnode.models

Source: [https://docs.dreadnode.io/sdk/models/](https://docs.dreadnode.io/sdk/models/)

<a id="_top"></a>

> API reference for the dreadnode.models module.

Model loading and storage.

<a id="localmodel"></a>

## LocalModel

```python
LocalModel(
    name: str, storage: Storage, version: str | None = None
)
```

Model stored in CAS, usable without package installation.

This class provides a way to work with models stored in the
Content-Addressable Storage without requiring them to be installed
as Python packages with entry points.

Example

> > > from dreadnode.models import LocalModel
> > > from dreadnode.storage import Storage
> > >
> > > storage = Storage()
> > >
> > > <a id="save-a-huggingface-model-to-cas"></a>
> > >
> > > # Save a HuggingFace model to CAS
> > >
> > > from transformers import AutoModelForSequenceClassification
> > > hf\_model = AutoModelForSequenceClassification.from\_pretrained(“bert-base-uncased”)
> > > local\_model = LocalModel.from\_hf(hf\_model, “my-bert”, storage)
> > >
> > > <a id="load-and-use"></a>
> > >
> > > # Load and use
> > >
> > > model = local\_model.to\_hf()
> > > tokenizer = local\_model.tokenizer()

Load a local model by name.

**Parameters:**

- **`name`**
  (`str`)
  –Model name.
- **`storage`**
  (`Storage`)
  –Storage instance for CAS access.
- **`version`**
  (`str | None`, default:
  `None`
  )
  –Specific version to load. If None, loads latest.

<a id="architecture"></a>

### architecture

```python
architecture: str | None
```

Model architecture.

<a id="files"></a>

### files

```python
files: list[str]
```

List of artifact file paths.

<a id="framework"></a>

### framework

```python
framework: str
```

Model framework (safetensors, pytorch, onnx, etc.).

<a id="manifest"></a>

### manifest

```python
manifest: ModelManifest
```

Load and cache the manifest.

<a id="task"></a>

### task

```python
task: str | None
```

Model task type.

<a id="from_dir"></a>

### from\_dir

```python
from_dir(
    source_dir: str | Path,
    storage: Storage,
    *,
    name: str | None = None,
    version: str | None = None,
) -> LocalModel
```

Store a model source directory described by model.yaml in CAS.

<a id="from_hf"></a>

### from\_hf

```python
from_hf(
    model: PreTrainedModel,
    name: str,
    storage: Storage,
    *,
    tokenizer: PreTrainedTokenizer | None = None,
    format: Literal[
        "safetensors", "pytorch"
    ] = "safetensors",
    task: str | None = None,
    version: str = "0.1.0",
) -> LocalModel
```

Store a HuggingFace model in CAS and return LocalModel.

**Parameters:**

- **`model`**
  (`PreTrainedModel`)
  –HuggingFace PreTrainedModel to store.
- **`name`**
  (`str`)
  –Name for the model.
- **`storage`**
  (`Storage`)
  –Storage instance for CAS access.
- **`tokenizer`**
  (`PreTrainedTokenizer | None`, default:
  `None`
  )
  –Optional tokenizer to save alongside model.
- **`format`**
  (`Literal['safetensors', 'pytorch']`, default:
  `'safetensors'`
  )
  –Save format (safetensors or pytorch).
- **`task`**
  (`str | None`, default:
  `None`
  )
  –Task type for manifest.
- **`version`**
  (`str`, default:
  `'0.1.0'`
  )
  –Version string.

**Returns:**

- `LocalModel`
  –LocalModel instance for the stored model.

Example

> > > from transformers import AutoModelForCausalLM, AutoTokenizer
> > > model = AutoModelForCausalLM.from\_pretrained(“gpt2”)
> > > tokenizer = AutoTokenizer.from\_pretrained(“gpt2”)
> > > local = LocalModel.from\_hf(model, “my-gpt2”, storage, tokenizer=tokenizer)

<a id="model_path"></a>

### model\_path

```python
model_path() -> Path
```

Get the local path to the model directory.

Reconstructs the model directory structure from CAS blobs.

**Returns:**

- `Path`
  –Path to local model directory.

<a id="publish"></a>

### publish

```python
publish(version: str | None = None) -> None
```

Create a DN package for signing and distribution.

**Parameters:**

- **`version`**
  (`str | None`, default:
  `None`
  )
  –Version for the package. If None, uses current version.

**Raises:**

- `NotImplementedError`
  –Package creation not yet implemented.

<a id="to_hf"></a>

### to\_hf

```python
to_hf(
    *,
    trust_remote_code: bool = False,
    torch_dtype: Any = None,
    device_map: str | None = None,
    **kwargs: Any,
) -> PreTrainedModel
```

Load as HuggingFace PreTrainedModel.

**Parameters:**

- **`trust_remote_code`**
  (`bool`, default:
  `False`
  )
  –Whether to trust remote code.
- **`torch_dtype`**
  (`Any`, default:
  `None`
  )
  –Torch dtype for model weights.
- **`device_map`**
  (`str | None`, default:
  `None`
  )
  –Device map for model parallelism.
- **`**kwargs`**
  (`Any`, default:
  `{}`
  )
  –Additional arguments for from\_pretrained.

**Returns:**

- `PreTrainedModel`
  –HuggingFace PreTrainedModel.

<a id="tokenizer"></a>

### tokenizer

```python
tokenizer(
    *, trust_remote_code: bool = False, **kwargs: Any
) -> PreTrainedTokenizer
```

Load the associated tokenizer.

**Parameters:**

- **`trust_remote_code`**
  (`bool`, default:
  `False`
  )
  –Whether to trust remote code.
- **`**kwargs`**
  (`Any`, default:
  `{}`
  )
  –Additional arguments for from\_pretrained.

**Returns:**

- `PreTrainedTokenizer`
  –HuggingFace PreTrainedTokenizer.

<a id="model"></a>

## Model

```python
Model(
    name: str,
    storage: Storage | None = None,
    version: str | None = None,
)
```

Published model loader backed by local storage manifests.

<a id="load_model"></a>

## load\_model

```python
load_model(
    path: str | Path,
    *,
    model_name: str | None = None,
    storage: Storage | None = None,
    task: str | None = None,
    format: Literal[
        "safetensors", "pytorch"
    ] = "safetensors",
    version: str | None = None,
    **kwargs: Any,
) -> LocalModel
```

Load a model from HuggingFace Hub or a local source directory.

**Parameters:**

- **`path`**
  (`str | Path`)
  –HuggingFace model path or a local model source directory.
- **`model_name`**
  (`str | None`, default:
  `None`
  )
  –Name to store the model as locally. Defaults to the path.
- **`storage`**
  (`Storage | None`, default:
  `None`
  )
  –Storage instance. If None, creates default storage.
- **`task`**
  (`str | None`, default:
  `None`
  )
  –Task type for the model.
- **`format`**
  (`Literal['safetensors', 'pytorch']`, default:
  `'safetensors'`
  )
  –Storage format (safetensors or pytorch).
- **`version`**
  (`str | None`, default:
  `None`
  )
  –Version string for the stored model.
- **`**kwargs`**
  (`Any`, default:
  `{}`
  )
  –Additional arguments passed to from\_pretrained.

**Returns:**

- `LocalModel`
  –LocalModel instance with the loaded model.

Example

> > > from dreadnode.models import load\_model
> > >
> > > <a id="load-and-store-a-huggingface-model"></a>
> > >
> > > # Load and store a HuggingFace model
> > >
> > > model = load\_model(“bert-base-uncased”, task=“classification”)
> > > hf\_model = model.to\_hf()
