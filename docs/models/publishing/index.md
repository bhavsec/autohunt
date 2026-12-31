# Publishing

Source: [https://docs.dreadnode.io/models/publishing/](https://docs.dreadnode.io/models/publishing/)

<a id="_top"></a>

> Package a trained model as a Dreadnode artifact, write model.yaml, and push a version to the registry.

Publishing a model is two decisions: what goes into the directory, and which framework the registry should record. Everything downstream — version comparison, metric attachment, pulling — operates on what you push here.

<a id="the-directory-shape"></a>

## The directory shape

```text
support-assistant/
  model.yaml               # required — the manifest
  model.safetensors
  config.json
  tokenizer.json
  tokenizer_config.json
  special_tokens_map.json
```

Every file under the directory (except `model.yaml` and OS junk like `.DS_Store`) becomes an artifact. Constrain the set explicitly with `files:` when the directory contains things you don’t want published.

See the [manifest reference](../manifest-reference/index.md) for every accepted field.

<a id="minimum-manifest"></a>

## Minimum manifest

```yaml
name: support-assistant
version: 0.1.0
```

`framework` is inferred from the file extensions present, in priority order: any `.safetensors` → `safetensors`; otherwise any `.onnx` → `onnx`; otherwise any `.pt`/`.pth`/`.bin` → `pytorch`; otherwise `safetensors`. A directory with both a PyTorch checkpoint and a safetensors file resolves to `safetensors`.

<a id="full-fine-tune"></a>

## Full fine-tune

Fill in the catalog metadata so the Hub record is useful to someone who didn’t train the model:

```yaml
name: support-assistant
version: 1.0.0
summary: 7B assistant fine-tuned on support tickets.
framework: safetensors
architecture: LlamaForCausalLM
task: text-generation
base_model: meta-llama/Llama-3.1-8B-Instruct
dataset_refs:
  - acme/[email protected]
license: apache-2.0
language: [en]
tags: [assistant, support, sft]
task_categories: [conversational]
size_category: 1-7B
```

`base_model` and `dataset_refs` form the training provenance chain — downstream consumers follow the links to understand what went into the weights.

<a id="lora-adapter"></a>

## LoRA adapter

LoRAs are published the same way as a full model, with a smaller file set and a `base_model` pointer:

```yaml
name: support-assistant-lora
version: 0.3.0
summary: LoRA adapter for Llama-3.1-8B-Instruct, rank 16.
framework: safetensors
base_model: meta-llama/Llama-3.1-8B-Instruct
dataset_refs:
  - acme/[email protected]
files:
  - adapter_config.json
  - adapter_model.safetensors
  - tokenizer.json
  - tokenizer_config.json
  - special_tokens_map.json
```

Explicit `files:` prevents accidentally shipping a full checkpoint alongside the adapter.

<a id="onnx-export"></a>

## ONNX export

```yaml
name: support-classifier-onnx
version: 0.1.0
framework: onnx
task: sequence-classification
architecture: DistilBertForSequenceClassification
```

ONNX models are usually single-file. Let the discovery rules pick it up, or declare it explicitly with `files:`.

<a id="inspect-before-pushing"></a>

## Inspect before pushing

```bash
dn model inspect ./support-assistant
```

```plaintext
[email protected]
  framework:    safetensors
  task:         text-generation
  architecture: LlamaForCausalLM


Files
┃ Path                        ┃
┇ model.safetensors           ┇
┇ config.json                 ┇
┇ tokenizer.json              ┇
┇ tokenizer_config.json       ┇
┇ special_tokens_map.json     ┇
```

`inspect` reads `model.yaml`, hashes each file, and prints the manifest the registry would record. Use it as a local pre-flight.

> **Note**
>
> `dn model inspect` is fully local — no API call, no authentication needed. It’s safe to run in CI
> to validate a `model.yaml` change before the push step.

<a id="push-to-the-registry"></a>

## Push to the registry

```bash
dn model push ./support-assistant
```

```plaintext
Pushed acme/[email protected] (sha256:ab3c7f...)
```

The CLI validates the manifest, hashes every artifact, uploads only the files the registry doesn’t already have, and writes the versioned manifest. Re-publishing a checkpoint with a single changed file ships only that file.

A published version is immutable. Pushing changed content under an existing `version` is rejected with a `409` error; bump `version` in `model.yaml` and push again. Pushing identical content again succeeds and changes nothing. Only organization owners can publish a new version of a public model.

Override the registry name with `--name`, or cross-publish into another organization you have write access to:

```bash
dn model push ./support-assistant --name acme-research/support-assistant
```

<a id="dry-run"></a>

### Dry-run

```bash
dn model push ./support-assistant --skip-upload
```

Runs every local step and stops before the HTTP upload. Useful for CI validation before paying the bytes.

<a id="publish-from-python"></a>

### Publish from Python

```python
import dreadnode as dn


dn.configure(server="https://app.dreadnode.io", api_key="dn_...", organization="acme")


result = dn.push_model("./support-assistant")
print(result.package_name, result.package_version)
# acme/support-assistant 1.0.0
```

`dn.push_model` accepts the same `skip_upload` and `name` arguments as the CLI. The returned `PushResult` carries `manifest_digest`, `blobs_uploaded`, and `blobs_skipped`.

<a id="control-visibility"></a>

## Control visibility

Models are **private to your organization by default**. Visibility is name-level — every version of `acme/support-assistant` shares one setting.

| Action | Command |
| --- | --- |
| Make the model public | `dn model publish support-assistant` |
| Restrict it again | `dn model unpublish support-assistant` |
| Publish at push time | `dn model push ./... --publish` |

`publish` and `unpublish` accept multiple names and reject version-qualified refs — the switch flips the whole family.

> **Caution**
>
> Public models are visible to every Dreadnode organization. Double-check that training data
> provenance, license terms, and any embedded credentials permit public release before publishing.

<a id="what-to-reach-for-next"></a>

## What to reach for next

- Shortest end-to-end push → [Quickstart](../quickstart/index.md)
- Compare versions, attach metrics, tag aliases → [Versions & metrics](../versions/index.md)
- Browse what’s in the registry and pull a version → [Catalog](../catalog/index.md)
- Download and load a published model → [Using in code](../using/index.md)
- Every `model.yaml` field → [Manifest reference](../manifest-reference/index.md)
- Every CLI verb → [`dn model`](../../cli/model/index.md)
