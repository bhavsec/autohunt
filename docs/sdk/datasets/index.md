# dreadnode.datasets

Source: [https://docs.dreadnode.io/sdk/datasets/](https://docs.dreadnode.io/sdk/datasets/)

<a id="_top"></a>

> API reference for the dreadnode.datasets module.

<a id="dataset"></a>

## Dataset

```python
Dataset(
    name: str,
    storage: Storage | None = None,
    version: str | None = None,
)
```

Published dataset loader backed by local storage manifests.

<a id="localdataset"></a>

## LocalDataset

```python
LocalDataset(
    name: str, storage: Storage, version: str | None = None
)
```

Dataset stored in CAS, usable without package installation.

This class provides a way to work with datasets stored in the
Content-Addressable Storage without requiring them to be installed
as Python packages with entry points.

Example

> > > from dreadnode.datasets import LocalDataset
> > > from dreadnode.storage import Storage
> > >
> > > storage = Storage()
> > >
> > > <a id="create-from-huggingface-dataset"></a>
> > >
> > > # Create from HuggingFace dataset
> > >
> > > from datasets import load\_dataset
> > > hf\_ds = load\_dataset(“squad”, split=“train[:100]”)
> > > local\_ds = LocalDataset.from\_hf(hf\_ds, “my-squad”, storage)
> > >
> > > <a id="use-with-huggingface-features"></a>
> > >
> > > # Use with HuggingFace features
> > >
> > > ds = local\_ds.to\_hf()
> > > ds = ds.map(lambda x: {“lower”: x[“question”].lower()})
> > >
> > > <a id="load-existing-dataset"></a>
> > >
> > > # Load existing dataset
> > >
> > > local\_ds = LocalDataset(“my-squad”, storage)

Load a local dataset by name.

**Parameters:**

- **`name`**
  (`str`)
  –Dataset name.
- **`storage`**
  (`Storage`)
  –Storage instance for CAS access.
- **`version`**
  (`str | None`, default:
  `None`
  )
  –Specific version to load. If None, loads latest.

<a id="files"></a>

### files

```python
files: list[str]
```

List of artifact file paths.

<a id="format"></a>

### format

```python
format: str
```

Data format (parquet, csv, arrow, etc.).

<a id="manifest"></a>

### manifest

```python
manifest: DatasetManifest
```

Load and cache the manifest.

<a id="row_count"></a>

### row\_count

```python
row_count: int | None
```

Number of rows.

<a id="schema"></a>

### schema

```python
schema: dict[str, str]
```

Column schema.

<a id="splits"></a>

### splits

```python
splits: list[str] | None
```

Available splits, if any.

<a id="from_dir"></a>

### from\_dir

```python
from_dir(
    source_dir: str | Path,
    storage: Storage,
    *,
    name: str | None = None,
    version: str | None = None,
) -> LocalDataset
```

Store a dataset source directory described by dataset.yaml in CAS.

<a id="from_hf"></a>

### from\_hf

```python
from_hf(
    hf_dataset: Dataset | DatasetDict,
    name: str,
    storage: Storage,
    format: Literal[
        "parquet", "arrow", "feather"
    ] = "parquet",
    version: str = "0.1.0",
) -> LocalDataset
```

Store HuggingFace Dataset in CAS and return LocalDataset.

**Parameters:**

- **`hf_dataset`**
  (`Dataset | DatasetDict`)
  –HuggingFace Dataset or DatasetDict to store.
- **`name`**
  (`str`)
  –Name for the dataset.
- **`storage`**
  (`Storage`)
  –Storage instance for CAS access.
- **`format`**
  (`Literal['parquet', 'arrow', 'feather']`, default:
  `'parquet'`
  )
  –Output format (parquet, arrow, feather).
- **`version`**
  (`str`, default:
  `'0.1.0'`
  )
  –Version string.

**Returns:**

- `LocalDataset`
  –LocalDataset instance for the stored data.

Example

> > > from datasets import load\_dataset
> > > hf\_ds = load\_dataset(“squad”, split=“train[:100]”)
> > > local\_ds = LocalDataset.from\_hf(hf\_ds, “my-squad”, storage)

<a id="load"></a>

### load

```python
load(split: str | None = None) -> pa.Table
```

Load dataset as PyArrow Table.

**Parameters:**

- **`split`**
  (`str | None`, default:
  `None`
  )
  –Optional split name to load (e.g., “train”, “test”).
  If None, loads the first/only file.

**Returns:**

- `Table`
  –PyArrow Table with the data.

<a id="publish"></a>

### publish

```python
publish(version: str | None = None) -> None
```

Create a DN package for signing and distribution.

This converts the local dataset into a proper Python package
with entry points that can be installed and discovered.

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
to_hf(split: str | None = None) -> datasets.Dataset
```

Load and convert to HuggingFace Dataset.

**Parameters:**

- **`split`**
  (`str | None`, default:
  `None`
  )
  –Optional split to load.

**Returns:**

- `Dataset`
  –HuggingFace Dataset with full functionality.

<a id="to_pandas"></a>

### to\_pandas

```python
to_pandas(split: str | None = None) -> Any
```

Load as pandas DataFrame.

**Parameters:**

- **`split`**
  (`str | None`, default:
  `None`
  )
  –Optional split to load.

**Returns:**

- `Any`
  –pandas DataFrame.

<a id="load_dataset"></a>

## load\_dataset

```python
load_dataset(
    path: str | Path,
    *,
    dataset_name: str | None = None,
    storage: Storage | None = None,
    split: str | None = None,
    format: Literal[
        "parquet", "arrow", "feather"
    ] = "parquet",
    version: str | None = None,
    **kwargs: Any,
) -> LocalDataset
```

Load a dataset from HuggingFace Hub or a local source directory.

**Parameters:**

- **`path`**
  (`str | Path`)
  –HuggingFace dataset path or a local dataset source directory.
- **`dataset_name`**
  (`str | None`, default:
  `None`
  )
  –Name to store the dataset as locally. Defaults to the path.
- **`storage`**
  (`Storage | None`, default:
  `None`
  )
  –Storage instance. If None, creates default storage.
- **`split`**
  (`str | None`, default:
  `None`
  )
  –Dataset split to load (e.g., “train”, “test”, “train[:100]”).
- **`format`**
  (`Literal['parquet', 'arrow', 'feather']`, default:
  `'parquet'`
  )
  –Storage format (parquet, arrow, feather).
- **`version`**
  (`str | None`, default:
  `None`
  )
  –Version string for the stored dataset.
- **`**kwargs`**
  (`Any`, default:
  `{}`
  )
  –Additional arguments passed to HuggingFace’s load\_dataset.

**Returns:**

- `LocalDataset`
  –LocalDataset instance with the loaded data.

Example

> > > from dreadnode.datasets import load\_dataset
> > >
> > > <a id="load-and-store-a-huggingface-dataset"></a>
> > >
> > > # Load and store a HuggingFace dataset
> > >
> > > ds = load\_dataset(“squad”, split=“train[:100]”)
> > > ds = ds.to\_hf().map(lambda x: {“lower”: x[“question”].lower()})
> > >
> > > <a id="load-with-custom-name-and-storage"></a>
> > >
> > > # Load with custom name and storage
> > >
> > > ds = load\_dataset(“imdb”, dataset\_name=“my-imdb”, split=“train”)
