# dreadnode.storage

Source: [https://docs.dreadnode.io/sdk/storage/](https://docs.dreadnode.io/sdk/storage/)

<a id="_top"></a>

> API reference for the dreadnode.storage module.

<a id="azureblobcredentials"></a>

## AzureBlobCredentials

```python
AzureBlobCredentials(
    account_name: str,
    account_key: str | None = None,
    sas_token: str | None = None,
    connection_string: str | None = None,
    tenant_id: str | None = None,
    client_id: str | None = None,
    client_secret: str | None = None,
    use_managed_identity: bool = False,
)
```

Azure Blob Storage / ADLS Gen2 credentials.

Supports multiple authentication methods:

- Connection string
- Account key
- SAS token
- Service principal (client credentials)
- Managed identity (when running on Azure)

<a id="account_key"></a>

### account\_key

```python
account_key: str | None = None
```

Storage account access key.

<a id="account_name"></a>

### account\_name

```python
account_name: str
```

Azure storage account name.

<a id="client_id"></a>

### client\_id

```python
client_id: str | None = None
```

Azure AD client/application ID.

<a id="client_secret"></a>

### client\_secret

```python
client_secret: str | None = None
```

Azure AD client secret.

<a id="connection_string"></a>

### connection\_string

```python
connection_string: str | None = None
```

Full connection string (overrides other auth).

<a id="sas_token"></a>

### sas\_token

```python
sas_token: str | None = None
```

Shared Access Signature token.

<a id="tenant_id"></a>

### tenant\_id

```python
tenant_id: str | None = None
```

Azure AD tenant ID for service principal auth.

<a id="use_managed_identity"></a>

### use\_managed\_identity

```python
use_managed_identity: bool = False
```

Use Azure Managed Identity for auth.

<a id="to_storage_options"></a>

### to\_storage\_options

```python
to_storage_options() -> dict[str, Any]
```

Convert to adlfs storage options.

<a id="gcscredentials"></a>

## GCSCredentials

```python
GCSCredentials(
    project: str | None = None,
    token: str | None = None,
    access: str = "full_control",
    use_anonymous: bool = False,
)
```

Google Cloud Storage credentials.

Supports multiple authentication methods:

- Service account JSON key file
- Service account JSON key content
- Application Default Credentials (ADC)
- Anonymous access (for public buckets)

<a id="access"></a>

### access

```python
access: str = 'full_control'
```

Access level: read\_only, read\_write, full\_control.

<a id="project"></a>

### project

```python
project: str | None = None
```

GCP project ID.

<a id="token"></a>

### token

```python
token: str | None = None
```

Path to service account JSON key file, or the JSON content itself.

<a id="use_anonymous"></a>

### use\_anonymous

```python
use_anonymous: bool = False
```

Use anonymous access (public buckets only).

<a id="to_storage_options-1"></a>

### to\_storage\_options

```python
to_storage_options() -> dict[str, Any]
```

Convert to gcsfs storage options.

<a id="miniocredentials"></a>

## MinioCredentials

```python
MinioCredentials(
    access_key_id: str,
    secret_access_key: str,
    session_token: str | None = None,
    endpoint_url: str | None = None,
    region: str | None = None,
)
```

MinIO credentials.

<a id="s3credentials"></a>

## S3Credentials

```python
S3Credentials(
    access_key_id: str,
    secret_access_key: str,
    session_token: str | None = None,
    endpoint_url: str | None = None,
    region: str | None = None,
)
```

AWS S3 / S3-compatible (R2, MinIO) credentials.

<a id="sessionstore"></a>

## SessionStore

```python
SessionStore(path: Path)
```

SQLite-backed session metadata and message index with FTS5 search.

<a id="first_user_message"></a>

### first\_user\_message

```python
first_user_message(
    session_id: str, *, max_len: int = 200
) -> str | None
```

Return the content of the first user message in a session, truncated.

<a id="first_user_messages"></a>

### first\_user\_messages

```python
first_user_messages(
    session_ids: list[str], *, max_len: int = 200
) -> dict[str, str]
```

Batch-fetch first user message for multiple sessions.

<a id="persist_session"></a>

### persist\_session

```python
persist_session(
    *,
    session_id: str,
    model: str,
    project: str | None,
    capability: str | None,
    agent: str | None,
    title: str | None,
    created_at: datetime,
    updated_at: datetime | None = None,
    message_count: int = 0,
    trajectory: dict[str, Any] | None = None,
    messages: Sequence[Message] | None = None,
) -> None
```

Atomically persist session metadata and messages in one transaction.

<a id="storage"></a>

## Storage

```python
Storage(
    profile: Profile | None = None,
    cache: Path | None = None,
    api: ApiClient | None = None,
    provider: StorageProvider | None = None,
    *,
    default_project: str | None = None,
)
```

Storage manager for local and remote storage.

Directory structure:

```python
~/.dreadnode/
  packages/
    datasets/
    agents/
    models/
    tools/
    environments/
  capabilities/
    <capability_name>/
      capability.yaml
  cas/
    sha256/
      ab/cd/...
  artifacts/
  reports/
    <YYYYMMDD-HHMMSS>-<title>.md
  tool-output/
    <YYYYMMDD-HHMMSS>-<tool_call_id>.txt
  projects/
    <project_key>/
      <run_id>/
        spans.jsonl
        metrics.jsonl
  sessions/
    sessions.sqlite3
    <session_id>/
      spans_<session_id>.jsonl
  optimizations/
    <job_id>/
      iter-<NNNN>/
        <candidate_short_hash>/   ← materialized capability tree
        candidate.json            ← input dict
      job.json                    ← terminal-only frontier hashes
```

Remote operations use an fsspec-compatible object-storage client. In a
managed sandbox, the local cache remains on the sandbox filesystem; it is
not an object-storage mount.

Workspace credentials allow remote reads, writes, and prefix-scoped listing
under `cas/` and `artifacts/`. They do not allow deletion or access to
other workspace object-storage namespaces. Traced values larger than 10 KB
upload to `cas/objects/`. Older SDK clients upload them to the workspace
root, which is denied, so they keep those values inline in the trace.

Create storage manager.

**Parameters:**

- **`profile`**
  (`Profile | None`, default:
  `None`
  )
  –Authenticated profile for RBAC context.
- **`cache`**
  (`Path | None`, default:
  `None`
  )
  –Root cache directory. Defaults to ~/.dreadnode.
- **`api`**
  (`ApiClient | None`, default:
  `None`
  )
  –API client for remote operations (blob credentials + registry uploads).
- **`provider`**
  (`StorageProvider | None`, default:
  `None`
  )
  –Storage provider for remote operations (s3, r2, minio).
- **`default_project`**
  (`str | None`, default:
  `None`
  )
  –Default project key.

<a id="api"></a>

### api

```python
api: ApiClient | None
```

Get the API client.

<a id="artifacts_path"></a>

### artifacts\_path

```python
artifacts_path: Path
```

Path to artifacts CAS.

<a id="can_sync"></a>

### can\_sync

```python
can_sync: bool
```

Whether remote sync is possible (has API client and profile).

<a id="capabilities_path"></a>

### capabilities\_path

```python
capabilities_path: Path
```

Path to capabilities directory.

<a id="cas_path"></a>

### cas\_path

```python
cas_path: Path
```

Path to CAS directory.

<a id="local_capability_state_path"></a>

### local\_capability\_state\_path

```python
local_capability_state_path: Path
```

Path to persisted local capability state.

<a id="oci_registry_url"></a>

### oci\_registry\_url

```python
oci_registry_url: str
```

Get the OCI Distribution v2 registry URL.

<a id="optimizations_path"></a>

### optimizations\_path

```python
optimizations_path: Path
```

Path to optimization artifacts directory.

<a id="packages_path"></a>

### packages\_path

```python
packages_path: Path
```

Path to packages directory.

<a id="profile"></a>

### profile

```python
profile: Profile | None
```

Get the current profile.

<a id="project_key"></a>

### project\_key

```python
project_key: str
```

Get the project key.

<a id="project_path"></a>

### project\_path

```python
project_path: Path
```

Path to current project directory.

<a id="projects_path"></a>

### projects\_path

```python
projects_path: Path
```

Path to projects directory.

<a id="remote_bucket"></a>

### remote\_bucket

```python
remote_bucket: str
```

Get the remote storage bucket from credentials.

<a id="remote_prefix"></a>

### remote\_prefix

```python
remote_prefix: str
```

Get the remote storage prefix from credentials.

<a id="reports_path"></a>

### reports\_path

```python
reports_path: Path
```

Path to the reports directory written by the `report` tool.

<a id="session_db_path"></a>

### session\_db\_path

```python
session_db_path: Path
```

Path to the local SQLite session index.

<a id="session_store"></a>

### session\_store

```python
session_store: SessionStore
```

Lazy SQLite-backed session metadata and message store.

<a id="sessions_path"></a>

### sessions\_path

```python
sessions_path: Path
```

Path to sessions directory.

<a id="tool_output_path"></a>

### tool\_output\_path

```python
tool_output_path: Path
```

Path to the offloaded tool-output directory.

<a id="workspace_capabilities_path"></a>

### workspace\_capabilities\_path

```python
workspace_capabilities_path: Path
```

Path to workspace capability cache directory (CAP-LOAD-007).

<a id="artifact_blob_path"></a>

### artifact\_blob\_path

```python
artifact_blob_path(oid: str) -> Path
```

Path to artifact blob in workspace CAS.

<a id="blob_exists"></a>

### blob\_exists

```python
blob_exists(oid: str) -> bool
```

Check if blob exists in local CAS.

<a id="blob_path"></a>

### blob\_path

```python
blob_path(oid: str) -> Path
```

Path to blob in CAS.

<a id="download_blob"></a>

### download\_blob

```python
download_blob(oid: str) -> Path
```

Download blob from remote to local CAS.

<a id="download_blobs"></a>

### download\_blobs

```python
download_blobs(
    oids: list[str], *, skip_existing: bool = True
) -> tuple[int, int]
```

Download multiple blobs from remote storage.

**Parameters:**

- **`oids`**
  (`list[str]`)
  –Object IDs to download.
- **`skip_existing`**
  (`bool`, default:
  `True`
  )
  –Skip blobs that already exist locally.

**Returns:**

- `tuple[int, int]`
  –Tuple of (downloaded\_count, skipped\_count).

<a id="get_artifact"></a>

### get\_artifact

```python
get_artifact(oid: str) -> Path
```

Get artifact from workspace CAS, downloading if needed.

<a id="get_blob"></a>

### get\_blob

```python
get_blob(oid: str) -> Path
```

Get blob from local CAS.

<a id="get_manifest"></a>

### get\_manifest

```python
get_manifest(
    package_type: PackageType, name: str, version: str
) -> str
```

Get manifest.json content.

<a id="hash_files"></a>

### hash\_files

```python
hash_files(
    paths: list[Path], algo: str = "sha256"
) -> dict[Path, str]
```

Compute hashes for multiple files.

**Parameters:**

- **`paths`**
  (`list[Path]`)
  –Files to hash.
- **`algo`**
  (`str`, default:
  `'sha256'`
  )
  –Hash algorithm.

**Returns:**

- `dict[Path, str]`
  –Mapping of path to hash.

<a id="latest_version"></a>

### latest\_version

```python
latest_version(
    package_type: PackageType, name: str
) -> str | None
```

Get latest version.

<a id="list_local_runs"></a>

### list\_local\_runs

```python
list_local_runs() -> list[str]
```

List locally cached run IDs for the current project.

<a id="list_versions"></a>

### list\_versions

```python
list_versions(
    package_type: PackageType, name: str
) -> list[str]
```

List available versions.

<a id="manifest_exists"></a>

### manifest\_exists

```python
manifest_exists(
    package_type: PackageType, name: str, version: str
) -> bool
```

Check if manifest exists.

<a id="manifest_path"></a>

### manifest\_path

```python
manifest_path(
    package_type: PackageType, name: str, version: str
) -> Path
```

Path to manifest.json.

<a id="oci_client"></a>

### oci\_client

```python
oci_client() -> OCIRegistryClient
```

Create an OCI registry client for push/pull operations.

<a id="optimization_candidate_path"></a>

### optimization\_candidate\_path

```python
optimization_candidate_path(
    job_id: str | UUID, iteration: int, candidate_hash: str
) -> Path
```

Path to a specific candidate’s materialized capability tree.

`candidate_hash` is shortened to 12 chars in the path so directory
names stay readable; pass a content-derived hex digest (e.g.
`hashlib.sha256(canonical_json).hexdigest()`).

<a id="optimization_iteration_path"></a>

### optimization\_iteration\_path

```python
optimization_iteration_path(
    job_id: str | UUID, iteration: int
) -> Path
```

Path to a specific iteration’s artifacts under a job.

Iterations are zero-padded so directory listings sort correctly.

<a id="optimization_job_path"></a>

### optimization\_job\_path

```python
optimization_job_path(job_id: str | UUID) -> Path
```

Path to a specific optimization job’s artifacts.

<a id="package_path"></a>

### package\_path

```python
package_path(
    package_type: PackageType,
    name: str,
    version: str | None = None,
) -> Path
```

Path to package directory.

Returns: ~/.dreadnode/packages///[version/]

<a id="remote_artifact_path"></a>

### remote\_artifact\_path

```python
remote_artifact_path(oid: str) -> str
```

Remote path for artifact blob.

<a id="remote_blob_exists"></a>

### remote\_blob\_exists

```python
remote_blob_exists(oid: str) -> bool
```

Check if blob exists in remote storage.

<a id="remote_blob_path"></a>

### remote\_blob\_path

```python
remote_blob_path(oid: str) -> str
```

Remote path for blob, including the provider bucket.

<a id="resolve"></a>

### resolve

```python
resolve(
    uri: str, **storage_options: Any
) -> tuple[AbstractFileSystem, str]
```

Resolve URI to filesystem and path.

<a id="run_path"></a>

### run\_path

```python
run_path(run_id: str | UUID) -> Path
```

Path to run directory for trace data.

<a id="session_path"></a>

### session\_path

```python
session_path(session_id: str | UUID) -> Path
```

Path to a session directory.

<a id="session_spans_path"></a>

### session\_spans\_path

```python
session_spans_path(
    session_id: str | UUID, ext: str = "jsonl"
) -> Path
```

Path to a session-scoped tracing file.

<a id="store_artifact"></a>

### store\_artifact

```python
store_artifact(source: Path, *, upload: bool = True) -> str
```

Store artifact in workspace CAS and optionally upload to remote.

**Parameters:**

- **`source`**
  (`Path`)
  –Path to the file to store.
- **`upload`**
  (`bool`, default:
  `True`
  )
  –Whether to upload to remote storage immediately.

**Returns:**

- `str`
  –The oid (sha256:) of the stored artifact.

<a id="store_blob"></a>

### store\_blob

```python
store_blob(oid: str, source: Path) -> Path
```

Store blob in local CAS.

<a id="store_manifest"></a>

### store\_manifest

```python
store_manifest(
    package_type: PackageType,
    name: str,
    version: str,
    content: str,
) -> Path
```

Store manifest.json.

<a id="trace_path"></a>

### trace\_path

```python
trace_path(
    run_id: str | UUID, filename: str = "spans.jsonl"
) -> Path
```

Path to trace file within a run directory.

**Parameters:**

- **`run_id`**
  (`str | UUID`)
  –The run identifier.
- **`filename`**
  (`str`, default:
  `'spans.jsonl'`
  )
  –Full filename with extension (e.g., ‘spans.jsonl’, ‘spans.parquet’).

**Returns:**

- `Path`
  –Full path to the trace file.

<a id="upload_artifact"></a>

### upload\_artifact

```python
upload_artifact(oid: str) -> None
```

Upload artifact from workspace CAS to remote storage.

<a id="upload_blob"></a>

### upload\_blob

```python
upload_blob(oid: str) -> None
```

Upload blob from local CAS to remote.

<a id="upload_blobs"></a>

### upload\_blobs

```python
upload_blobs(
    files: dict[Path, str], *, skip_existing: bool = True
) -> tuple[int, int]
```

Upload multiple blobs to remote storage.

**Parameters:**

- **`files`**
  (`dict[Path, str]`)
  –Mapping of local path to oid.
- **`skip_existing`**
  (`bool`, default:
  `True`
  )
  –Skip blobs that already exist remotely.

**Returns:**

- `tuple[int, int]`
  –Tuple of (uploaded\_count, skipped\_count).

<a id="from_provider"></a>

## from\_provider

```python
from_provider(
    provider: StorageProvider,
    credentials: dict[str, Any] | None = None,
) -> AbstractFileSystem
```

Create filesystem from provider and credentials.

**Parameters:**

- **`provider`**
  (`StorageProvider`)
  –Storage provider type.
- **`credentials`**
  (`dict[str, Any] | None`, default:
  `None`
  )
  –Provider-specific credentials dict.

**Returns:**

- `AbstractFileSystem`
  –Configured filesystem instance.

**Raises:**

- `ValueError`
  –If provider is unsupported or credentials missing.
- `ImportError`
  –If required package not installed.
