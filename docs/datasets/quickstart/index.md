# Quickstart

Source: [https://docs.dreadnode.io/datasets/quickstart/](https://docs.dreadnode.io/datasets/quickstart/)

<a id="_top"></a>

> Author a dataset directory, publish a version to your organization, and reference it from an evaluation.

Package a parquet file as a Dreadnode dataset, push it, and pin the result in an evaluation — all from the CLI.

<a id="prerequisites"></a>

## Prerequisites

- The Dreadnode CLI authenticated (`dn login`) — see [Authentication](../../getting-started/authentication/index.md)
- Python with `pyarrow` and `pandas` installed
- One dataset in tabular shape (parquet, csv, json, or jsonl)

<a id="1-lay-out-the-directory"></a>

## 1. Lay out the directory

```text
support-prompts/
  dataset.yaml
  train.parquet
```

A minimal `dataset.yaml`:

**dataset.yaml**

```yaml
name: support-prompts
version: 0.1.0
summary: Sampled support tickets for intent evaluation.
format: parquet
```

`name` and `version` are optional — the directory name fills in for `name`, and `version` defaults to `0.1.0`. Fill them in anyway; the registry record is easier to read with them set. See the [manifest reference](../manifest-reference/index.md) for every field.

<a id="2-inspect-locally"></a>

## 2. Inspect locally

```bash
dn dataset inspect ./support-prompts
```

```plaintext
[email protected]
  format:  parquet
  rows:    1,234


         Schema
┏━━━━━━━━━━━━┳━━━━━━━━━━━┓
┃ Column     ┃ Type      ┃
┡━━━━━━━━━━━━╇━━━━━━━━━━━┩
│ ticket_id  │ string    │
│ body       │ string    │
│ intent     │ string    │
└────────────┴───────────┘
```

`inspect` reads `dataset.yaml`, loads each artifact to confirm it parses, and infers schema and row count when the manifest omits them. Use it as your local pre-flight — if this fails, the push will too.

<a id="3-push-to-the-registry"></a>

## 3. Push to the registry

```bash
dn dataset push ./support-prompts
```

```plaintext
Pushed acme/[email protected] (sha256:9ab81fc1...)
```

The version goes to your organization (`acme` here) and is visible only to that org by default. The qualified name is `org/name@version`.

<a id="4-load-it-from-code"></a>

## 4. Load it from code

```python
import dreadnode as dn
from dreadnode.datasets import Dataset


dn.pull_package(["dataset://acme/support-prompts:0.1.0"])
dataset = Dataset("acme/support-prompts", version="0.1.0")


df = dataset.to_pandas()
print(df.head())
```

`pull_package` downloads the version you just pushed; `Dataset(...)` opens it by name. See [Using in code](../using/index.md) for every entry point and the difference between `pull_package` and `load_package`.

<a id="5-bump-a-version"></a>

## 5. Bump a version

Edit the dataset source, bump `version` in `dataset.yaml`, and push again:

```bash
# dataset.yaml
version: 0.2.0
```

```bash
dn dataset push ./support-prompts
# → acme/[email protected]
```

Older versions stay in the registry. Point downstream configs at `@0.2.0` when you’re ready to adopt the change.

<a id="what-to-reach-for-next"></a>

## What to reach for next

- Use HuggingFace data or add splits → [Authoring](../authoring/index.md)
- Make the dataset public, retire a version, or restrict visibility → [Publishing](../publishing/index.md)
- Feed the dataset into evaluations, training, or AIRT → [Using in code](../using/index.md)
- Browse what’s already in the registry → [Catalog](../catalog/index.md)
- Every CLI verb → [`dn dataset`](../../cli/dataset/index.md)
