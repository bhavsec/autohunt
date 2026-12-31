# Publishing

Source: [https://docs.dreadnode.io/datasets/publishing/](https://docs.dreadnode.io/datasets/publishing/)

<a id="_top"></a>

> Push versions to the registry, control visibility, cut new versions, and retire old ones.

Publishing a dataset is two decisions: which bytes go into the registry, and who can see them. `dn dataset push` handles the upload; visibility is a separate, name-level switch you can flip at any time.

<a id="push-a-version"></a>

## Push a version

```bash
dn dataset push ./support-prompts
```

```plaintext
Pushed acme/[email protected] (sha256:9ab81fc1...)
```

The CLI reads `dataset.yaml`, validates the manifest, hashes every artifact, uploads only the files the registry doesn’t already have, and registers the new version. Re-publishing a dataset with one added row only ships the delta.

<a id="override-the-registry-name"></a>

### Override the registry name

```bash
dn dataset push ./support-prompts --name intent-eval-set
```

Use `--name` when the directory and registry names diverge, or to publish into another org (`--name another-org/intent-eval-set`) you have write access to. Without `--name`, the name from `dataset.yaml` (or the directory name) is prefixed with your active organization.

<a id="dry-run-before-uploading"></a>

### Dry-run before uploading

```bash
dn dataset push ./support-prompts --skip-upload
```

`--skip-upload` runs every local step — schema validation, blob hashing, manifest build — and stops before the HTTP upload. Use it to verify the package cleanly in CI or when you want to know what will happen without committing bytes to the registry.

<a id="publish-directly-from-python"></a>

### Publish directly from Python

```python
import dreadnode as dn


dn.configure(server="https://app.dreadnode.io", api_key="dn_...", organization="acme")


result = dn.push_dataset("./support-prompts")
print(result.package_name, result.package_version)
# acme/support-prompts 0.1.0
```

`dn.push_dataset` accepts the same `skip_upload` and `name` arguments as the CLI. The returned `PushResult` carries `manifest_digest`, `blobs_uploaded`, `blobs_skipped`, and any `errors`.

<a id="control-visibility"></a>

## Control visibility

Datasets are **private to your organization by default**. Visibility is name-level — every version of `acme/support-prompts` shares the same setting.

| Action | Command |
| --- | --- |
| Make the dataset public | `dn dataset publish support-prompts` |
| Restrict it again | `dn dataset unpublish support-prompts` |
| Publish at push time | `dn dataset push ./support-prompts --publish` |

`publish` and `unpublish` accept multiple names:

```bash
dn dataset publish support-prompts classify-intent
```

They reject version-qualified references (`[email protected]`) because visibility is not per-version. Flip the switch once and every version follows.

> **Caution**
>
> Public datasets are visible to every Dreadnode organization and appear in the shared catalog. Do
> not publish datasets that contain customer data, credentials, or anything you would not paste into
> a public GitHub repo.

<a id="cut-a-new-version"></a>

## Cut a new version

**dataset.yaml**

```yaml
version: 0.2.0
```

```bash
dn dataset push ./support-prompts
# → acme/[email protected]
```

Each push requires a fresh, semver-valid version. A published version is immutable: pushing changed content under an existing version is rejected with a `409` error, while pushing identical content again succeeds and changes nothing. Only organization owners can publish a new version of a public dataset. Older versions remain accessible by their pinned references — downstream evaluations and training jobs that pointed at `@0.1.0` keep working.

Downstream consumers don’t move until you update their references. Adopt `@0.2.0` deliberately: update the evaluation manifest or training config, rerun, compare.

<a id="retire-a-version"></a>

## Retire a version

```bash
dn dataset delete acme/[email protected]
```

`delete` requires a version — there’s no “delete the whole family” verb. The CLI confirms before deleting; pass `--yes` for automation:

```bash
dn dataset delete acme/[email protected] --yes
```

Deletion is permanent. Evaluations, training jobs, and cached pulls that reference the deleted version will fail to resolve.

<a id="what-to-reach-for-next"></a>

## What to reach for next

- Make sure the bytes are right before you publish → [Authoring](../authoring/index.md)
- Find it in the registry after publishing → [Catalog](../catalog/index.md)
- Load it from Python or feed it into a training job → [Using in code](../using/index.md)
- Every CLI verb → [`dn dataset`](../../cli/dataset/index.md)
