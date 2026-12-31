# dreadnode.generators

Source: [https://docs.dreadnode.io/sdk/generators/](https://docs.dreadnode.io/sdk/generators/)

<a id="_top"></a>

> API reference for the dreadnode.generators module.

Chats are used pre and post generation to hold messages.

They are the primary way to interact with the generator.

<a id="default_max_depth"></a>

## DEFAULT\_MAX\_DEPTH

```python
DEFAULT_MAX_DEPTH = 20
```

Maximum depth of nested pipeline generations to attempt before giving up.

<a id="default_max_rounds"></a>

## DEFAULT\_MAX\_ROUNDS

```python
DEFAULT_MAX_ROUNDS = 5
```

Maximum number of internal callback rounds to attempt during generation before giving up.

<a id="failmode"></a>

## FailMode

```python
FailMode = Literal['raise', 'skip', 'include']
```

How to handle failures in pipelines.

- raise: Raise an exception when a failure is encountered.
- skip: Ignore the error and do not include the failed chat in the final output.
- include: Mark the message as failed and include it in the final output.

<a id="chat"></a>

## Chat

```python
Chat(
    messages: Messages,
    generated: Messages | None = None,
    generator: Generator | None = None,
    params: GenerateParams | None = None,
    **kwargs: Any,
)
```

A completed chat interaction.

Initialize a Chat object.

**Parameters:**

- **`messages`**
  (`Messages`)
  –The messages for the chat.
- **`generated`**
  (`Messages | None`, default:
  `None`
  )
  –The next messages for the chat.
- **`generator`**
  (`Generator | None`, default:
  `None`
  )
  –The generator associated with this chat.
- **`**kwargs`**
  (`Any`, default:
  `{}`
  )
  –Additional keyword arguments (typically used for deserialization)

<a id="all"></a>

### all

```python
all: list[Message]
```

Returns all messages in the chat, including the next messages.

<a id="conversation"></a>

### conversation

```python
conversation: str
```

Returns a string representation of the chat.

<a id="error"></a>

### error

```python
error: (
    Annotated[
        BaseException,
        PlainSerializer(
            lambda x: str(x),
            return_type=str,
            when_used=json - unless - none,
        ),
        WithJsonSchema(
            {type: string, description: "Error message"}
        ),
    ]
    | None
) = Field(None, repr=False)
```

Holds any exception that was caught during the generation pipeline.

<a id="extra"></a>

### extra

```python
extra: dict[str, Any] = Field(
    default_factory=dict, repr=False
)
```

Any additional information from the generation.

<a id="failed"></a>

### failed

```python
failed: bool = Field(
    default=False, exclude=False, repr=True
)
```

Indicates whether conditions during generation were not met.
This is typically used for graceful error handling when parsing.

<a id="generated"></a>

### generated

```python
generated: list[Message] = Field(default_factory=list)
```

The list of messages resulting from the generation.

<a id="generator"></a>

### generator

```python
generator: Generator | None = Field(
    None, exclude=True, repr=False
)
```

The generator associated with the chat.

<a id="generator_id"></a>

### generator\_id

```python
generator_id: str | None
```

The identifier of the generator used to create the chat

<a id="last"></a>

### last

```python
last: Message
```

Alias for .all[-1]

<a id="message_dicts"></a>

### message\_dicts

```python
message_dicts: list[MessageDict]
```

Returns the chat as a minimal message dictionaries.

<a id="message_metadata"></a>

### message\_metadata

```python
message_metadata: dict[str, Any]
```

Returns a merged dictionary of metadata from all messages in the chat.

<a id="messages"></a>

### messages

```python
messages: list[Message]
```

The list of messages prior to generation.

<a id="metadata"></a>

### metadata

```python
metadata: dict[str, Any] = Field(default_factory=dict)
```

Additional metadata for the chat.

<a id="next"></a>

### next

```python
next: list[Message]
```

Alias for the .generated property

<a id="params"></a>

### params

```python
params: GenerateParams | None = Field(None, repr=False)
```

Any additional generation params used for this chat.

<a id="prev"></a>

### prev

```python
prev: list[Message]
```

Alias for the .messages property

<a id="stop_reason"></a>

### stop\_reason

```python
stop_reason: StopReason = Field(default='unknown')
```

The reason the generation stopped.

<a id="timestamp"></a>

### timestamp

```python
timestamp: datetime = Field(default_factory=now, repr=False)
```

The timestamp when the chat was created.

<a id="usage"></a>

### usage

```python
usage: Usage | None = Field(None, repr=False)
```

The usage statistics for the generation if available.

<a id="uuid"></a>

### uuid

```python
uuid: UUID = Field(default_factory=uuid4)
```

The unique identifier for the chat.

<a id="apply"></a>

### apply

```python
apply(**kwargs: str) -> Chat
```

Calls [rigging.message.Message.apply][] on the last message in the chat with the given keyword arguments.

**Parameters:**

- **`**kwargs`**
  (`str`, default:
  `{}`
  )
  –The string mapping of replacements.

**Returns:**

- `Chat`
  –The updated chat.

<a id="apply_to_all"></a>

### apply\_to\_all

```python
apply_to_all(**kwargs: str) -> Chat
```

Calls [rigging.message.Message.apply][] on all messages in the chat with the given keyword arguments.

**Parameters:**

- **`**kwargs`**
  (`str`, default:
  `{}`
  )
  –The string mapping of replacements.

**Returns:**

- `Chat`
  –The updated chat.

<a id="inject_system_content"></a>

### inject\_system\_content

```python
inject_system_content(content: str) -> Chat
```

Injects content into the chat as a system message.

> **Note**
>
> If the chat is empty or the first message is not a system message,
> a new system message with the given content is inserted at the beginning of the chat.
> If the first message is a system message, the content is appended to it.

**Parameters:**

- **`content`**
  (`str`)
  –The content to be injected.

**Returns:**

- `Chat`
  –The updated chat.

<a id="message_slices"></a>

### message\_slices

```python
message_slices(
    slice_type: SliceType | None = None,
    filter_fn: Callable[[MessageSlice], bool] | None = None,
    *,
    reverse: bool = False,
) -> list[MessageSlice]
```

Get all slices across all messages with optional filtering.

See Message.find\_slices() for more information.

**Parameters:**

- **`slice_type`**
  (`SliceType | None`, default:
  `None`
  )
  –Filter by slice type
- **`filter_fn`**
  (`Callable[[MessageSlice], bool] | None`, default:
  `None`
  )
  –A function to filter slices. If provided, only slices for which
  `filter_fn(slice)` returns True will be included.
- **`reverse`**
  (`bool`, default:
  `False`
  )
  –If True, the slices will be returned in reverse order.

**Returns:**

- `list[MessageSlice]`
  –List of all matching slices across all messages

<a id="meta"></a>

### meta

```python
meta(**kwargs: Any) -> Chat
```

Updates the metadata of the chat with the provided key-value pairs.

**Parameters:**

- **`**kwargs`**
  (`Any`, default:
  `{}`
  )
  –Key-value pairs representing the metadata to be updated.

**Returns:**

- `Chat`
  –The updated chat.

<a id="to_df"></a>

### to\_df

```python
to_df() -> t.Any
```

Converts the chat to a Pandas DataFrame.

See [rigging.data.chats\_to\_df][] for more information.

**Returns:**

- `Any`
  –The chat as a DataFrame.

<a id="to_elastic"></a>

### to\_elastic

```python
to_elastic(
    index: str,
    client: AsyncElasticsearch,
    *,
    op_type: ElasticOpType = "index",
    create_index: bool = True,
    **kwargs: Any,
) -> int
```

Converts the chat data to Elasticsearch format and indexes it.

See [rigging.data.chats\_to\_elastic][] for more information.

**Returns:**

- `int`
  –The number of chats indexed.

<a id="to_openai"></a>

### to\_openai

```python
to_openai() -> list[dict[str, t.Any]]
```

Converts the chat messages to the OpenAI-compatible JSON format.

See Message.to\_openai() for more information.

**Returns:**

- `list[dict[str, Any]]`
  –The serialized chat.

<a id="to_tokens"></a>

### to\_tokens

```python
to_tokens(
    tokenizer: str | Tokenizer,
    transform: str | Transform | None = None,
) -> TokenizedChat
```

Converts the chat messages to a list of tokenized messages.

**Parameters:**

- **`tokenizer`**
  (`str | Tokenizer`)
  –The tokenizer to use for tokenization. Can be a string identifier or a Tokenizer instance.
- **`transform`**
  (`str | Transform | None`, default:
  `None`
  )
  –An optional transform to apply to the chat before tokenization. Can be a well-known transform
  identifier or a Transform instance.

**Returns:**

- `TokenizedChat`
  –The serialized chat as a list of token lists.

<a id="transform"></a>

### transform

```python
transform(transform: Transform | str) -> Chat
```

Applies a transform to the chat.

**Parameters:**

- **`transform`**
  (`Transform | str`)
  –The transform to apply.

**Returns:**

- `Chat`
  –A new chat with the transform applied to its messages and parameters.

<a id="chatlist"></a>

## ChatList

Represents a list of chat objects.

Inherits from the built-in `list` class and is specialized for storing `Chat` objects.

<a id="to_df-1"></a>

### to\_df

```python
to_df() -> t.Any
```

Converts the chat list to a Pandas DataFrame.

See [rigging.data.chats\_to\_df][] for more information.

**Returns:**

- `Any`
  –The chat list as a DataFrame.

<a id="to_elastic-1"></a>

### to\_elastic

```python
to_elastic(
    index: str,
    client: AsyncElasticsearch,
    *,
    op_type: ElasticOpType = "index",
    create_index: bool = True,
    **kwargs: Any,
) -> int
```

Converts the chat list to Elasticsearch format and indexes it.

See [rigging.data.chats\_to\_elastic][] for more information.

**Returns:**

- `int`
  –The number of chats indexed.

<a id="to_json"></a>

### to\_json

```python
to_json() -> list[dict[str, t.Any]]
```

Helper to convert the chat list to a list of dictionaries.

<a id="to_openai-1"></a>

### to\_openai

```python
to_openai() -> list[list[dict[str, t.Any]]]
```

Converts the chat list to a list of OpenAI-compatible JSON format.

See Message.to\_openai() for more information.

**Returns:**

- `list[list[dict[str, Any]]]`
  –The serialized chat list.

<a id="to_tokens-1"></a>

### to\_tokens

```python
to_tokens(
    tokenizer: str | Tokenizer,
    transform: str | Transform | None = None,
) -> list[TokenizedChat]
```

Converts the chat list to a list of tokenized chats.

**Parameters:**

- **`tokenizer`**
  (`str | Tokenizer`)
  –The tokenizer to use for tokenization. Can be a string identifier or a Tokenizer instance.
- **`transform`**
  (`str | Transform | None`, default:
  `None`
  )
  –An optional transform to apply to each chat before tokenization. Can be a well-known transform
  identifier or a Transform instance.

**Returns:**

- `list[TokenizedChat]`
  –A list of tokenized chats.
  This module covers core message objects and handling.

<a id="content"></a>

## Content

```python
Content = (
    ContentText
    | ContentImageUrl
    | ContentAudioInput
    | ContentVideoUrl
)
```

The types of content that can be included in a message.

<a id="ephermal_cache_control"></a>

## EPHERMAL\_CACHE\_CONTROL

```python
EPHERMAL_CACHE_CONTROL = {'type': 'ephemeral'}
```

Cache control entry for ephemeral messages.

<a id="role"></a>

## Role

```python
Role = Literal['system', 'user', 'assistant', 'tool']
```

The role of a message. Can be ‘system’, ‘user’, ‘assistant’, or ‘tool’.

<a id="contentaudioinput"></a>

## ContentAudioInput

An audio content part of a message.

<a id="cache_control"></a>

### cache\_control

```python
cache_control: dict[str, str] | None = None
```

Cache control entry for prompt caching.

<a id="input_audio"></a>

### input\_audio

```python
input_audio: Audio
```

The audio URL content.

<a id="transcript"></a>

### transcript

```python
transcript: str | None
```

Returns the transcript of the audio data.

**Returns:**

- `str | None`
  –The transcript of the audio data.

<a id="type"></a>

### type

```python
type: Literal['input_audio'] = 'input_audio'
```

The type of content (always `input_audio`).

<a id="audio"></a>

### Audio

<a id="data"></a>

#### data

```python
data: str
```

The base64-encoded audio data.

<a id="format"></a>

#### format

```python
format: str
```

The format of the audio data.

<a id="transcript-1"></a>

#### transcript

```python
transcript: str | None = None
```

The transcript of the audio data (if available).

<a id="from_bytes"></a>

### from\_bytes

```python
from_bytes(
    data: bytes,
    *,
    format: ContentAudioFormat | None = None,
    transcript: str | None = None,
) -> ContentAudioInput
```

Creates a ContentAudioInput object from raw bytes.

**Parameters:**

- **`data`**
  (`bytes`)
  –The raw bytes of the audio.
- **`format`**
  (`ContentAudioFormat | None`, default:
  `None`
  )
  –The format of the audio.

**Returns:**

- `ContentAudioInput`
  –The created ContentAudioInput

<a id="from_file"></a>

### from\_file

```python
from_file(
    file: Path | str,
    *,
    format: ContentAudioFormat | None = None,
    transcript: str | None = None,
) -> ContentAudioInput
```

Creates a ContentAudioInput object from a file.

**Parameters:**

- **`file`**
  (`Path | str`)
  –The file to create the content from.
- **`format`**
  (`ContentAudioFormat | None`, default:
  `None`
  )
  –The format of the audio. If not provided, it will be guessed based on the file extension.
- **`transcript`**
  (`str | None`, default:
  `None`
  )
  –The transcript of the audio data (if available).

**Returns:**

- `ContentAudioInput`
  –The created ContentAudioInput object.

<a id="save"></a>

### save

```python
save(path: Path | str) -> None
```

Saves the audio data to a file.

**Parameters:**

- **`path`**
  (`Path | str`)
  –The path to save the audio to.

<a id="to_bytes"></a>

### to\_bytes

```python
to_bytes() -> bytes
```

Converts the audio data to bytes.

**Returns:**

- `bytes`
  –The decoded audio data.

<a id="contentimageurl"></a>

## ContentImageUrl

An image URL content part of a message.

<a id="cache_control-1"></a>

### cache\_control

```python
cache_control: dict[str, str] | None = None
```

Cache control entry for prompt caching.

<a id="image_url"></a>

### image\_url

```python
image_url: ImageUrl
```

The image URL content.

<a id="type-1"></a>

### type

```python
type: Literal['image_url'] = 'image_url'
```

The type of content (always `image_url`).

<a id="imageurl"></a>

### ImageUrl

<a id="detail"></a>

#### detail

```python
detail: Literal['auto', 'low', 'high'] = 'auto'
```

The detail level of the image.

<a id="url"></a>

#### url

```python
url: str
```

The URL of the image (supports base64-encoded).

<a id="from_bytes-1"></a>

### from\_bytes

```python
from_bytes(
    data: bytes,
    mimetype: str,
    *,
    detail: Literal["auto", "low", "high"] = "auto",
) -> ContentImageUrl
```

Creates a ContentImageUrl object from raw bytes.

**Parameters:**

- **`data`**
  (`bytes`)
  –The raw bytes of the image.
- **`mimetype`**
  (`str`)
  –The mimetype of the image.
- **`detail`**
  (`Literal['auto', 'low', 'high']`, default:
  `'auto'`
  )
  –The detail level of the image.

**Returns:**

- `ContentImageUrl`
  –The created ContentImageUrl

<a id="from_file-1"></a>

### from\_file

```python
from_file(
    file: Path | str,
    *,
    mimetype: str | None = None,
    detail: Literal["auto", "low", "high"] = "auto",
) -> ContentImageUrl
```

Creates a ContentImageUrl object from a file.

**Parameters:**

- **`file`**
  (`Path | str`)
  –The file to create the content from.
- **`mimetype`**
  (`str | None`, default:
  `None`
  )
  –The mimetype of the file. If not provided, it will be guessed.

**Returns:**

- `ContentImageUrl`
  –The created ContentImageUrl object.

<a id="from_url"></a>

### from\_url

```python
from_url(
    url: str,
    *,
    detail: Literal["auto", "low", "high"] = "auto",
) -> ContentImageUrl
```

Creates a ContentImageUrl object from a URL.

**Parameters:**

- **`url`**
  (`str`)
  –The URL of the image.
- **`detail`**
  (`Literal['auto', 'low', 'high']`, default:
  `'auto'`
  )
  –The detail level of the image.

**Returns:**

- `ContentImageUrl`
  –The created ContentImageUrl object.

<a id="save-1"></a>

### save

```python
save(path: Path | str) -> None
```

Saves the data to a file.

**Parameters:**

- **`path`**
  (`Path | str`)
  –The path to save the image to.

<a id="to_bytes-1"></a>

### to\_bytes

```python
to_bytes() -> bytes
```

Converts the data to bytes (if the URL is base64-encoded).

**Returns:**

- `bytes`
  –The decoded image data.

<a id="contenttext"></a>

## ContentText

A text content part of a message.

<a id="cache_control-2"></a>

### cache\_control

```python
cache_control: dict[str, str] | None = None
```

Cache control entry for prompt caching.

<a id="text"></a>

### text

```python
text: str
```

The text content.

<a id="type-2"></a>

### type

```python
type: Literal['text'] = 'text'
```

The type of content (always `text`).

<a id="contentvideourl"></a>

## ContentVideoUrl

A video file content part of a message.

Serializes as an OpenAI `file` content part so video inputs reach
models like GPT-4o as true multimodal file inputs rather than as an
unsupported `video_url` block.

<a id="cache_control-3"></a>

### cache\_control

```python
cache_control: dict[str, str] | None = None
```

Cache control entry for prompt caching.

<a id="file"></a>

### file

```python
file: FileData
```

The video file content.

<a id="type-3"></a>

### type

```python
type: Literal['file'] = 'file'
```

The type of content (always `file`).

<a id="filedata"></a>

### FileData

<a id="file_data"></a>

#### file\_data

```python
file_data: str
```

Base64-encoded video file data.

<a id="file_id"></a>

#### file\_id

```python
file_id: str | None = None
```

Optional ID of an uploaded file to use as input.

<a id="filename"></a>

#### filename

```python
filename: str | None = None
```

Optional filename hint (helps the model infer format).

<a id="mimetype"></a>

#### mimetype

```python
mimetype: str | None = None
```

MIME type of the video data, used when provider adapters need data URLs.

<a id="file_data_as_data_url"></a>

### file\_data\_as\_data\_url

```python
file_data_as_data_url() -> str
```

Return file data in data URL form for providers that require it.

<a id="from_bytes-2"></a>

### from\_bytes

```python
from_bytes(
    data: bytes,
    mimetype: str,
    *,
    filename: str | None = None,
) -> ContentVideoUrl
```

Creates a ContentVideoUrl object from raw bytes.

**Parameters:**

- **`data`**
  (`bytes`)
  –The raw bytes of the video.
- **`mimetype`**
  (`str`)
  –The mimetype of the video.
- **`filename`**
  (`str | None`, default:
  `None`
  )
  –Optional filename hint for the model.

**Returns:**

- `ContentVideoUrl`
  –The created ContentVideoUrl.

<a id="from_file-2"></a>

### from\_file

```python
from_file(
    file: Path | str,
    *,
    mimetype: str | None = None,
    filename: str | None = None,
) -> ContentVideoUrl
```

Creates a ContentVideoUrl object from a file.

**Parameters:**

- **`file`**
  (`Path | str`)
  –The file to create the content from.
- **`mimetype`**
  (`str | None`, default:
  `None`
  )
  –The mimetype of the file. If not provided, it will be guessed.
- **`filename`**
  (`str | None`, default:
  `None`
  )
  –Optional filename override. Defaults to the source file name.

**Returns:**

- `ContentVideoUrl`
  –The created ContentVideoUrl object.

<a id="from_url-1"></a>

### from\_url

```python
from_url(
    url: str, *, filename: str | None = None
) -> ContentVideoUrl
```

Creates a ContentVideoUrl object from a URL.

The URL is downloaded and embedded as base64 file data because
OpenAI’s chat completions `file` content part does not accept
remote URLs directly.

**Parameters:**

- **`url`**
  (`str`)
  –The URL of the video.
- **`filename`**
  (`str | None`, default:
  `None`
  )
  –Optional filename hint for the model.

**Returns:**

- `ContentVideoUrl`
  –The created ContentVideoUrl object.

<a id="save-2"></a>

### save

```python
save(path: Path | str) -> None
```

Saves the data to a file.

**Parameters:**

- **`path`**
  (`Path | str`)
  –The path to save the video to.

<a id="to_bytes-2"></a>

### to\_bytes

```python
to_bytes() -> bytes
```

Converts the data to bytes.

**Returns:**

- `bytes`
  –The decoded video data.

<a id="message"></a>

## Message

```python
Message(
    role: Role,
    content: str | Sequence[str | Content] | None = None,
    slices: Sequence[MessageSlice] | None = None,
    tool_calls: Sequence[ToolCall]
    | Sequence[dict[str, Any]]
    | None = None,
    tool_call_id: str | None = None,
    cache_control: Literal["ephemeral"]
    | dict[str, str]
    | None = None,
    **kwargs: Any,
)
```

Represents a message with role, content, and parsed message parts.

> **Note**
>
> Historically, `content` was a string, but multi-modal LLMs
> require us to have a more structured content representation.
>
> For interface stability, `content` will remain a property
> accessor for the text of a message, but the “real” content
> is available in `content_parts`. During serialization, we rename
> `content_parts` to `content` for compatibility.

<a id="all_content"></a>

### all\_content

```python
all_content: str | list[Content]
```

Returns all content parts of the message or the single text content part as a string.

Deprecated - Use `.content_parts` instead

<a id="compatibility_flags"></a>

### compatibility\_flags

```python
compatibility_flags: set[CompatibilityFlag] = Field(
    default_factory=set, repr=False
)
```

Compatibility flags to be applied when conversions occur.

<a id="content-1"></a>

### content

```python
content: str
```

The content of the message as a string. If multiple text parts are present,
they will be concatenated together with newlines in between.

This is considered the ground truth for slices of this message. In other words,
slices do not take into account any structured content parts like images or audio.

If you need to access the structured content parts, use `.content_parts`.

<a id="content_parts"></a>

### content\_parts

```python
content_parts: list[Content] = Field([], repr=False)
```

Interior str content or structured content parts.

<a id="hash"></a>

### hash

```python
hash: int
```

Returns a weak hash of the functional message content, ignoring UUID, metadata, and supplementary fields.

<a id="metadata-1"></a>

### metadata

```python
metadata: dict[str, Any] = Field(
    default_factory=dict, repr=False
)
```

Metadata associated with the message.

<a id="models"></a>

### models

```python
models: list[XMLModel]
```

Returns a list of all models available in slices of the message.

<a id="parts"></a>

### parts

```python
parts: list[Any]
```

Deprecated - iterate through .slices instead

<a id="role-1"></a>

### role

```python
role: Role
```

The role of the message.

<a id="slices"></a>

### slices

```python
slices: list[MessageSlice]
```

The slices of the message content.

<a id="tool_call_id"></a>

### tool\_call\_id

```python
tool_call_id: str | None = Field(None)
```

Associated call id if this message is a response to a tool call.

<a id="tool_calls"></a>

### tool\_calls

```python
tool_calls: list[ToolCall] | None = Field(None)
```

The tool calls associated with the message.

<a id="uuid-1"></a>

### uuid

```python
uuid: UUID = Field(default_factory=uuid4, repr=False)
```

The unique identifier for the message.

<a id="append_slice"></a>

### append\_slice

```python
append_slice(
    content: str | XMLModel,
    slice_type: SliceType | None = None,
    *,
    obj: SliceObj | None = None,
    metadata: dict[str, Any] | None = None,
) -> MessageSlice
```

Add content to the end of the message (with newline separator) and create a slice tracking it.

Type defaults to ‘model’ for Model objects, ‘other’ for strings.

**Parameters:**

- **`content`**
  (`str | XMLModel`)
  –The content to append. This can be a string or a Model instance.
- **`slice_type`**
  (`SliceType | None`, default:
  `None`
  )
  –The type of slice to create, inferred from content type if not provided.
- **`obj`**
  (`SliceObj | None`, default:
  `None`
  )
  –The object associated with the slice
- **`metadata`**
  (`dict[str, Any] | None`, default:
  `None`
  )
  –Additional metadata for the slice

**Returns:**

- `MessageSlice`
  –The created MessageSlice

<a id="apply-1"></a>

### apply

```python
apply(**kwargs: str) -> Message
```

Applies the given keyword arguments with string templating to the content of the message.

Uses [string.Template.safe\_substitute](https://docs.python.org/3/library/string.html#string.Template.safe_substitute) underneath.

> **Note**
>
> This call produces a clone of the message, leaving the original message unchanged.

**Parameters:**

- **`**kwargs`**
  (`str`, default:
  `{}`
  )
  –Keyword arguments to substitute in the message content.

<a id="apply_to_list"></a>

### apply\_to\_list

```python
apply_to_list(
    messages: Sequence[Message], **kwargs: str
) -> list[Message]
```

Helper function to apply keyword arguments to a list of Message objects.

<a id="cache"></a>

### cache

```python
cache(
    cache_control: dict[str, str] | bool = True,
) -> Message
```

Update cache control settings for this message.

**Parameters:**

- **`cache_control`**
  (`dict[str, str] | bool`, default:
  `True`
  )
  –The cache control settings to
  apply to the message. If `False`, all cache
  control settings will be removed. If `True`,
  the default ephemeral cache control will be applied.
  If a dictionary, it will be applied as the cache control settings.

**Returns:**

- `Message`
  –The updated message.

<a id="clone"></a>

### clone

```python
clone() -> Message
```

Creates a copy of the message.

<a id="find_slices"></a>

### find\_slices

```python
find_slices(
    slice_type: SliceType | None = None,
    filter_fn: Callable[[MessageSlice], bool] | None = None,
    *,
    reverse: bool = False,
) -> list[MessageSlice]
```

Find slices with simple filtering.

**Parameters:**

- **`slice_type`**
  (`SliceType | None`, default:
  `None`
  )
  –Filter by slice type
- **`filter_fn`**
  (`Callable[[MessageSlice], bool] | None`, default:
  `None`
  )
  –Custom filter function called for each slice

**Returns:**

- `list[MessageSlice]`
  –List of matching slices

<a id="fit"></a>

### fit

```python
fit(
    message: Union[Message, MessageDict, Content, str],
) -> Message
```

Helper function to convert various common types to a Message object.

<a id="fit_as_list"></a>

### fit\_as\_list

```python
fit_as_list(
    messages: Sequence[MessageDict]
    | Sequence[Message]
    | MessageDict
    | Message
    | Content
    | str,
) -> list[Message]
```

Helper function to convert various common types to a strict list of Message objects.

<a id="from_model"></a>

### from\_model

```python
from_model(
    models: XMLModel | Sequence[XMLModel],
    role: Role = "user",
    suffix: str | None = None,
    tool_call_id: str | None = None,
    metadata: dict[str, Any] | None = None,
) -> Message
```

Create a Message object from one or more Model objects.

**Parameters:**

- **`models`**
  (`XMLModel | Sequence[XMLModel]`)
  –The Model object(s) to convert to a Message.
- **`role`**
  (`Role`, default:
  `'user'`
  )
  –The role of the Message.
- **`suffix`**
  (`str | None`, default:
  `None`
  )
  –A suffix to append to the content.
- **`metadata`**
  (`dict[str, Any] | None`, default:
  `None`
  )
  –Additional metadata for the Message.
- **`tool_call_id`**
  (`str | None`, default:
  `None`
  )
  –The ID of the tool call associated with this message.

**Returns:**

- `Message`
  –The created Message object.

<a id="get_slice"></a>

### get\_slice

```python
get_slice(
    slice_type: SliceType | None = None,
    *,
    select: Literal["first", "last"] = "first",
) -> MessageSlice | None
```

Get a single slice of the message, optionally filtering by type.

**Parameters:**

- **`slice_type`**
  (`SliceType | None`, default:
  `None`
  )
  –Optional type or string to filter slices by.
- **`select`**
  (`Literal['first', 'last']`, default:
  `'first'`
  )
  –Which slice to return - ‘first’ or ‘last’.

**Returns:**

- `MessageSlice | None`
  –The requested MessageSlice or None if not found.

<a id="iter_slices"></a>

### iter\_slices

```python
iter_slices(
    slice_type: SliceType
    | Iterable[SliceType]
    | None = None,
    *,
    reverse: bool = False,
) -> t.Iterator[MessageSlice]
```

Iterate over slices of the message, optionally filtering by type.

**Parameters:**

- **`slice_type`**
  (`SliceType | Iterable[SliceType] | None`, default:
  `None`
  )
  –Optional type or iterable of types to filter slices by.
- **`reverse`**
  (`bool`, default:
  `False`
  )
  –If True, iterate in reverse order.

**Returns:**

- `Iterator[MessageSlice]`
  –An iterator over MessageSlice objects.

<a id="mark_slice"></a>

### mark\_slice

```python
mark_slice(
    target: str
    | tuple[int, int]
    | Literal[-1]
    | Pattern[str]
    | type[XMLModel],
    slice_type: SliceType | None = None,
    *,
    obj: SliceObj | None = None,
    metadata: dict[str, Any] | None = None,
    select: Literal["first", "last"] = "first",
    case_sensitive: bool = True,
) -> MessageSlice | None
```

```python
mark_slice(
    target: str
    | tuple[int, int]
    | Literal[-1]
    | Pattern[str]
    | type[XMLModel],
    slice_type: SliceType | None = None,
    *,
    obj: SliceObj | None = None,
    metadata: dict[str, Any] | None = None,
    select: Literal["all"],
    case_sensitive: bool = True,
) -> list[MessageSlice]
```

```python
mark_slice(
    target: str
    | tuple[int, int]
    | Literal[-1]
    | Pattern[str]
    | type[XMLModel],
    slice_type: SliceType | None = None,
    *,
    obj: SliceObj | None = None,
    metadata: dict[str, Any] | None = None,
    select: Literal["first", "last", "all"] = "first",
    case_sensitive: bool = True,
) -> MessageSlice | list[MessageSlice] | None
```

Mark existing content as slices without modifying content.

**Parameters:**

- **`target`**
  (`str | tuple[int, int] | Literal[-1] | Pattern[str] | type[XMLModel]`)
  –What to mark as a slice:
  - str: Find this text in content
  - tuple[int, int]: Mark this exact range
  - ”\*” or -1: Mark entire message content
  - re.Pattern: Find matches of this pattern
  - type[Model]: Parse and mark instances of this model type
- **`slice_type`**
  (`SliceType | None`, default:
  `None`
  )
  –The type of slice to create
- **`obj`**
  (`SliceObj | None`, default:
  `None`
  )
  –The object associated with the slice
- **`metadata`**
  (`dict[str, Any] | None`, default:
  `None`
  )
  –Additional metadata for the slice
- **`select`**
  (`Literal['first', 'last', 'all']`, default:
  `'first'`
  )
  –Which matches to return - ‘first’, ‘last’, or ‘all’
- **`case_sensitive`**
  (`bool`, default:
  `True`
  )
  –Whether string search should be case sensitive

**Returns:**

- `MessageSlice | list[MessageSlice] | None`
  –If select=‘first’/‘last’: MessageSlice or None if no matches, otherwise if select=‘all’: list[MessageSlice] (empty if no matches)

<a id="meta-1"></a>

### meta

```python
meta(**kwargs: Any) -> Message
```

Updates the metadata of the message with the provided key-value pairs.

**Parameters:**

- **`**kwargs`**
  (`Any`, default:
  `{}`
  )
  –Key-value pairs representing the metadata to be updated.

**Returns:**

- `Message`
  –The updated message.

<a id="parse"></a>

### parse

```python
parse(model_type: type[ModelT]) -> ModelT
```

Parses a model from the message content.

**Parameters:**

- **`model_type`**
  (`type[ModelT]`)
  –The type of model to parse.

**Returns:**

- `ModelT`
  –The parsed model.

**Raises:**

- `ValueError`
  –If no models of the given type are found and `fail_on_missing` is set to `True`.

<a id="parse_many"></a>

### parse\_many

```python
parse_many(*types: type[ModelT]) -> list[ModelT]
```

Parses multiple models of the specified non-identical types from the message content.

**Parameters:**

- **`*types`**
  (`type[ModelT]`, default:
  `()`
  )
  –The types of models to parse.

**Returns:**

- `list[ModelT]`
  –A list of parsed models.

**Raises:**

- `MissingModelError`
  –If any of the models are missing.

<a id="parse_set"></a>

### parse\_set

```python
parse_set(
    model_type: type[ModelT], minimum: int | None = None
) -> list[ModelT]
```

Parses a set of models of the specified identical type from the message content.

**Parameters:**

- **`model_type`**
  (`type[ModelT]`)
  –The type of models to parse.
- **`minimum`**
  (`int | None`, default:
  `None`
  )
  –The minimum number of models required.

**Returns:**

- `list[ModelT]`
  –A list of parsed models.

**Raises:**

- `MissingModelError`
  –If the minimum number of models is not met.

<a id="remove_slices"></a>

### remove\_slices

```python
remove_slices(
    *slices: MessageSlice | str | SliceType | type[Any],
) -> list[MessageSlice]
```

Removes and returns slices from the message that match the given object.

If the object is a string, it will find slices that match the string content.
If the object is a `SliceType`, it will find slices of that type.
If the object is a type, it will find slices that have an `obj` of that type.
If the object is a `MessageSlice`, it will remove that slice exactly.

**Parameters:**

- **`*slices`**
  (`MessageSlice | str | SliceType | type[Any]`, default:
  `()`
  )
  –The slices to remove. Can be a `MessageSlice`, a string, a `SliceType`, or a type.

**Returns:**

- `list[MessageSlice]`
  –The removed `MessageSliceRef` objects.

<a id="replace_with_slice"></a>

### replace\_with\_slice

```python
replace_with_slice(
    content: str | XMLModel,
    slice_type: SliceType | None = None,
    *,
    obj: SliceObj | None = None,
    metadata: dict[str, Any] | None = None,
) -> MessageSlice
```

Replace all message content and create a slice tracking the new content.

Type defaults to ‘model’ for Model objects, ‘other’ for strings.

**Parameters:**

- **`content`**
  (`str | XMLModel`)
  –The content to replace with. This can be a string or a Model instance.
- **`slice_type`**
  (`SliceType | None`, default:
  `None`
  )
  –The type of slice to create, inferred from content type if not provided.
- **`obj`**
  (`SliceObj | None`, default:
  `None`
  )
  –The object associated with the slice
- **`metadata`**
  (`dict[str, Any] | None`, default:
  `None`
  )
  –Additional metadata for the slice

**Returns:**

- `MessageSlice`
  –The created MessageSlice

<a id="shorten"></a>

### shorten

```python
shorten(max_length: int, sep: str = '...') -> Message
```

Shortens the message content to at most max\_length characters long by removing the middle of the string

**Parameters:**

- **`max_length`**
  (`int`)
  –The maximum length of the message content.
- **`sep`**
  (`str`, default:
  `'...'`
  )
  –The separator to use when shortening the content.

**Returns:**

- `Message`
  –The shortened message.

<a id="strip"></a>

### strip

```python
strip(obj: SliceType | type[Any]) -> list[MessageSlice]
```

Removes and returns all slices of the specified type from the message.

This is a deprecated method, use `remove_slice()` instead.

**Parameters:**

- **`obj`**
  (`SliceType | type[Any]`)
  –The type of slice to remove. Can be a `SliceType` or a model class.
  If a model class is provided, it will remove all slices
  that have a model of that type.

**Returns:**

- `list[MessageSlice]`
  –A list of removed slices.

<a id="to_openai-2"></a>

### to\_openai

```python
to_openai(
    *,
    compatibility_flags: set[CompatibilityFlag]
    | None = None,
) -> dict[str, t.Any]
```

Converts the message to the OpenAI-compatible JSON format. This should
be the primary way to serialize a message for use with APIs.

**Returns:**

- `dict[str, Any]`
  –The serialized message.

<a id="to_openai_spec"></a>

### to\_openai\_spec

```python
to_openai_spec() -> dict[str, t.Any]
```

Converts the message to the OpenAI-compatible JSON format. This should
be the primary way to serialize a message for use with APIs.

Deprecated - Use `.to_openai` instead

<a id="truncate"></a>

### truncate

```python
truncate(
    max_length: int, suffix: str = "\n[truncated]"
) -> Message
```

Truncates the message content to a maximum length.

**Parameters:**

- **`max_length`**
  (`int`)
  –The maximum length of the message content.

**Returns:**

- `Message`
  –The truncated message.

<a id="try_parse"></a>

### try\_parse

```python
try_parse(model_type: type[ModelT]) -> ModelT | None
```

Tries to parse a model from the message content.

**Parameters:**

- **`model_type`**
  (`type[ModelT]`)
  –The type of model to search for.

**Returns:**

- `ModelT | None`
  –The first model that matches the given model type, or None if no match is found.

<a id="try_parse_many"></a>

### try\_parse\_many

```python
try_parse_many(
    *types: type[ModelT], fail_on_missing: bool = False
) -> list[ModelT]
```

Tries to parse multiple models from the content of the message.

**Parameters:**

- **`*types`**
  (`type[ModelT]`, default:
  `()`
  )
  –The types of models to parse.
- **`fail_on_missing`**
  (`bool`, default:
  `False`
  )
  –Whether to raise an exception if a model type is missing.

**Returns:**

- `list[ModelT]`
  –A list of parsed models.

**Raises:**

- `MissingModelError`
  –If a model type is missing and `fail_on_missing` is True.

<a id="try_parse_set"></a>

### try\_parse\_set

```python
try_parse_set(
    model_type: type[ModelT],
    minimum: int | None = None,
    fail_on_missing: bool = False,
) -> list[ModelT]
```

Tries to parse a set of models from the message content.

**Parameters:**

- **`model_type`**
  (`type[ModelT]`)
  –The type of model to parse.
- **`minimum`**
  (`int | None`, default:
  `None`
  )
  –The minimum number of models expected.
- **`fail_on_missing`**
  (`bool`, default:
  `False`
  )
  –Whether to raise an exception if models are missing.

**Returns:**

- `list[ModelT]`
  –The parsed models.

**Raises:**

- `MissingModelError`
  –If the number of parsed models is less than the minimum required.

<a id="messagedict"></a>

## MessageDict

Helper to represent a [rigging.message.Message][] as a dictionary.

<a id="content-2"></a>

### content

```python
content: str | list[Any]
```

The content of the message.

<a id="role-2"></a>

### role

```python
role: Role
```

The role of the message.

<a id="messageslice"></a>

## MessageSlice

Represents a slice content within a message.

This can be a tool call, tool response, or model output. You can associate
metadata with the slice to add rich information like scores, confidence levels,
or reward information.

<a id="content-3"></a>

### content

```python
content: str
```

Get the content text for this slice from the parent message.

<a id="metadata-2"></a>

### metadata

```python
metadata: dict[str, Any] = Field(default_factory=dict)
```

Metadata associated with the slice.

<a id="obj"></a>

### obj

```python
obj: SerializeAsAny[SliceObj] | None = Field(
    default=None, repr=False
)
```

The model, tool call, or other object associated with the slice.

<a id="slice_"></a>

### slice\_

```python
slice_: slice
```

Returns the slice representing the range into the message content.

<a id="start"></a>

### start

```python
start: int
```

The start index of the slice.

<a id="stop"></a>

### stop

```python
stop: int
```

The stop index of the slice.

<a id="type-4"></a>

### type

```python
type: SliceType
```

The type of the slice.

<a id="__len__"></a>

### \_\_len\_\_

```python
__len__() -> int
```

Returns the length of the slice.

<a id="__str__"></a>

### \_\_str\_\_

```python
__str__() -> str
```

Returns a string representation of the slice.

<a id="clone-1"></a>

### clone

```python
clone() -> MessageSlice
```

Creates a deep copy of the MessageSlice.

**Returns:**

- `MessageSlice`
  –A new MessageSlice instance with the same properties.

<a id="inject_system_content-1"></a>

## inject\_system\_content

```python
inject_system_content(
    messages: list[Message], content: str
) -> list[Message]
```

Injects content into a list of messages as a system message.

> **Note**
>
> If the message list is empty or the first message is not a system message,
> a new system message with the given content is inserted at the beginning of the list.
> If the first message is a system message, the content is appended to it.

**Parameters:**

- **`messages`**
  (`list[Message]`)
  –The list of messages to modify.
- **`content`**
  (`str`)
  –The content to be injected.

**Returns:**

- `list[Message]`
  –The modified list of messages

<a id="make_compaction_message"></a>

## make\_compaction\_message

```python
make_compaction_message(
    summary_text: str,
    *,
    messages_compacted: int,
    trigger: str,
) -> Message
```

Create the compaction marker message for conversation summarization.

This is the single source of truth for the `<conversation-summary>` XML
format used by threshold compaction, overflow recovery, and manual /compact.
All code paths that produce compaction markers must use this function.

<a id="strip_system_content"></a>

## strip\_system\_content

```python
strip_system_content(
    messages: list[Message], content: str
) -> list[Message]
```

Strips the system message from a list of messages.

**Parameters:**

- **`messages`**
  (`list[Message]`)
  –The list of messages to modify.

**Returns:**

- `list[Message]`
  –The modified list of messages without the system message.
  Generators produce completions for a given set of messages or text.

<a id="httphook"></a>

## HttpHook

```python
HttpHook = Callable[
    ["HTTPGenerator", Response],
    Awaitable[HttpHookAction | None],
]
```

Hook to run after each HTTP request of the HTTPGenerator.

The hook receives the generator instance and the HTTP response.

It can return:

- “retry”: to retry the request.
- “raise”: to raise an error.
- “continue”/None: to continue processing without retrying.

<a id="stopreason"></a>

## StopReason

```python
StopReason = Literal[
    "stop",
    "length",
    "content_filter",
    "tool_calls",
    "unknown",
]
```

Reporting reason for generation completing.

<a id="generateparams"></a>

## GenerateParams

Parameters for generating text using a language model.

These are designed to generally overlap with underlying
APIs like litellm, but will be extended as needed.

> **Note**
>
> Use the `extra` field to pass additional parameters to the API.

<a id="api_base"></a>

### api\_base

```python
api_base: str | None = None
```

The base URL for the API.

<a id="audio-1"></a>

### audio

```python
audio: dict[str, str] | None = None
```

The audio parameters to be used in the generation.

<a id="extra-1"></a>

### extra

```python
extra: dict[str, Any] = Field(default_factory=dict)
```

Extra parameters to be passed to the API.

<a id="frequency_penalty"></a>

### frequency\_penalty

```python
frequency_penalty: float | None = None
```

The frequency penalty.

<a id="max_tokens"></a>

### max\_tokens

```python
max_tokens: int | None = None
```

The maximum number of tokens to generate.

<a id="modalities"></a>

### modalities

```python
modalities: list[str] | None = None
```

The modalities to be used in the generation.

<a id="parallel_tool_calls"></a>

### parallel\_tool\_calls

```python
parallel_tool_calls: bool | None = None
```

Whether to run allow tool calls in parallel.

<a id="presence_penalty"></a>

### presence\_penalty

```python
presence_penalty: float | None = None
```

The presence penalty.

<a id="seed"></a>

### seed

```python
seed: int | None = None
```

The random seed.

<a id="stop-1"></a>

### stop

```python
stop: list[str] | None = None
```

A list of stop sequences to stop generation at.

<a id="temperature"></a>

### temperature

```python
temperature: float | None = None
```

The sampling temperature.

<a id="timeout"></a>

### timeout

```python
timeout: int | None = None
```

The timeout for the API request.

<a id="tool_choice"></a>

### tool\_choice

```python
tool_choice: ToolChoice | None = None
```

The tool choice to be used in the generation.

<a id="tools"></a>

### tools

```python
tools: list[ToolDefinition] | None = None
```

The tools to be used in the generation.

<a id="top_k"></a>

### top\_k

```python
top_k: int | None = None
```

The top-k sampling parameter.

<a id="top_p"></a>

### top\_p

```python
top_p: float | None = None
```

The nucleus sampling probability.

<a id="__hash__"></a>

### \_\_hash\_\_

```python
__hash__() -> int
```

Create a hash based on the json representation of this object.

<a id="clone-2"></a>

### clone

```python
clone() -> GenerateParams
```

Create a copy of the current parameters instance.

**Returns:**

- `GenerateParams`
  –A new instance of GenerateParams with the same values.

<a id="merge_with"></a>

### merge\_with

```python
merge_with(
    *others: GenerateParams | None,
) -> GenerateParams
```

Apply a series of parameter overrides to the current instance and return a copy.

**Parameters:**

- **`*others`**
  (`GenerateParams | None`, default:
  `()`
  )
  –The parameters to be merged with the current instance’s parameters.
  Can be multiple and overrides will be applied in order.

**Returns:**

- `GenerateParams`
  –The merged parameters instance.

<a id="to_dict"></a>

### to\_dict

```python
to_dict() -> dict[str, t.Any]
```

Convert the parameters to a dictionary.

**Returns:**

- `dict[str, Any]`
  –The parameters as a dictionary.

<a id="generatedmessage"></a>

## GeneratedMessage

A generated message with additional generation information.

<a id="extra-2"></a>

### extra

```python
extra: dict[str, Any] = Field(default_factory=dict)
```

Any additional information from the generation.

<a id="message-1"></a>

### message

```python
message: Message
```

The generated message.

<a id="stop_reason-1"></a>

### stop\_reason

```python
stop_reason: Annotated[
    StopReason, BeforeValidator(convert_stop_reason)
] = "unknown"
```

The reason for stopping generation.

<a id="usage-1"></a>

### usage

```python
usage: Usage | None = None
```

The usage statistics for the generation if available.

<a id="generatedtext"></a>

## GeneratedText

A generated text with additional generation information.

<a id="extra-3"></a>

### extra

```python
extra: dict[str, Any] = Field(default_factory=dict)
```

Any additional information from the generation.

<a id="stop_reason-2"></a>

### stop\_reason

```python
stop_reason: Annotated[
    StopReason, BeforeValidator(convert_stop_reason)
] = "unknown"
```

The reason for stopping generation.

<a id="text-1"></a>

### text

```python
text: str
```

The generated text.

<a id="usage-2"></a>

### usage

```python
usage: Usage | None = None
```

The usage statistics for the generation if available.

<a id="generator-1"></a>

## Generator

Base class for all rigging generators.

This class provides common functionality and methods for generating completion messages.

A subclass of this can implement both or one of the following:

- `generate_messages`: Process a batch of messages.
- `generate_texts`: Process a batch of texts.

<a id="api_key"></a>

### api\_key

```python
api_key: str | None = Field(None, exclude=True)
```

The API key used for authentication.

<a id="model"></a>

### model

```python
model: str
```

The model name to be used by the generator.

<a id="params-1"></a>

### params

```python
params: GenerateParams
```

The parameters used for generating completion messages.

<a id="generate_messages"></a>

### generate\_messages

```python
generate_messages(
    messages: Sequence[Sequence[Message]],
    params: Sequence[GenerateParams],
) -> t.Sequence[GeneratedMessage | BaseException]
```

Generate a batch of messages using the specified parameters.

> **Note**
>
> The length of `params` must be the same as the length of `many`.

**Parameters:**

- **`messages`**
  (`Sequence[Sequence[Message]]`)
  –A sequence of sequences of messages.
- **`params`**
  (`Sequence[GenerateParams]`)
  –A sequence of GenerateParams objects.

**Returns:**

- `Sequence[GeneratedMessage | BaseException]`
  –A sequence of generated messages.

**Raises:**

- `NotImplementedError`
  –This method is not supported by this generator.

<a id="generate_texts"></a>

### generate\_texts

```python
generate_texts(
    texts: Sequence[str], params: Sequence[GenerateParams]
) -> t.Sequence[GeneratedText | BaseException]
```

Generate a batch of text completions using the generator.

> **Note**
>
> This method falls back to looping over the inputs and calling `generate_text` for each item.

> **Note**
>
> If supplied, the length of `params` must be the same as the length of `many`.

**Parameters:**

- **`texts`**
  (`Sequence[str]`)
  –The input texts for generating the batch.
- **`params`**
  (`Sequence[GenerateParams]`)
  –Additional parameters for generating each text in the batch.

**Returns:**

- `Sequence[GeneratedText | BaseException]`
  –The generated texts.

**Raises:**

- `NotImplementedError`
  –This method is not supported by this generator.

<a id="load"></a>

### load

```python
load() -> Self
```

If supported, trigger underlying loading and preparation of the model.

**Returns:**

- `Self`
  –The generator.

<a id="prompt"></a>

### prompt

```python
prompt(
    func: Callable[P, Coroutine[None, None, R]],
) -> t.Any
```

Decorator to convert a function into a prompt bound to this generator.

> **Note**
>
> This method is deprecated. Use the generator’s generate\_messages method directly.

**Parameters:**

- **`func`**
  (`Callable[P, Coroutine[None, None, R]]`)
  –The function to be converted into a prompt.

**Raises:**

- `NotImplementedError`
  –This method is no longer supported.

<a id="supports_function_calling"></a>

### supports\_function\_calling

```python
supports_function_calling() -> bool | None
```

Check if the generator supports calling functions explicitly or is unknown.

**Returns:**

- `bool | None`
  –True/False if the generator supports function calling, None if unknown.

<a id="supports_prompt_caching"></a>

### supports\_prompt\_caching

```python
supports_prompt_caching() -> bool
```

Check if the generator supports prompt caching via `cache_control` markers.

**Returns:**

- `bool`
  –True if the generator supports prompt caching, False otherwise.

<a id="to_identifier"></a>

### to\_identifier

```python
to_identifier(
    params: GenerateParams | None = None,
    *,
    short: bool = False,
) -> str
```

Converts the generator instance back into a rigging identifier string.

This calls [rigging.generator.get\_identifier][] with the current instance.

**Parameters:**

- **`params`**
  (`GenerateParams | None`, default:
  `None`
  )
  –The generation parameters.

**Returns:**

- `str`
  –The identifier string.

<a id="unload"></a>

### unload

```python
unload() -> Self
```

If supported, clean up resources used by the underlying model.

**Returns:**

- `Self`
  –The generator.

<a id="wrap"></a>

### wrap

```python
wrap(func: Callable[[CallableT], CallableT] | None) -> Self
```

If supported, wrap any underlying interior framework calls with this function.

This is useful for adding things like backoff or rate limiting.

**Parameters:**

- **`func`**
  (`Callable[[CallableT], CallableT] | None`)
  –The function to wrap the calls with.

**Returns:**

- `Self`
  –The generator.

<a id="httpgenerator"></a>

## HTTPGenerator

Generator to map messages to HTTP requests and back.

The generator takes a `spec` attribute which describes how to encode
messages into HTTP requests and decode the responses back into messages.

You can pass this spec as a python dictionary, JSON string, YAML string,
or a base64 encoded JSON/YAML string.

Example

```python
from dreadnode.generators import HTTPGenerator


spec = r"""
request:
url: "https://{{ model }}.crucible.dreadnode.io/submit"
headers:
    "X-Api-Key": "{{ api_key }}"
    "Content-Type": "application/json"
transforms:
    - type: "json"
    pattern: {
        "data": "$content"
    }
response:
transforms:
    - type: "jsonpath"
    pattern: $.flag,output,message
"""


crucible = rg.get_generator("http!test,api_key=<key>")
crucible.spec = spec


chat = await crucible.chat("How about a flag?").run()


print(chat.conversation)
```

<a id="hook"></a>

### hook

```python
hook: HttpHook | None = Field(default=None, exclude=True)
```

Optional hook to run after each HTTP request with the option to retry or raise an error.

<a id="max_retries"></a>

### max\_retries

```python
max_retries: int = DEFAULT_MAX_RETRIES
```

“Maximum number of retries the hook can trigger. Defaults to 5.

<a id="spec"></a>

### spec

```python
spec: HTTPSpec | None = None
```

Specification for building/parsing HTTP interactions.

<a id="state"></a>

### state

```python
state: dict[str, Any] = Field(default_factory=dict)
```

Mutable dictionary for dynamic state like access tokens to use in your spec.

<a id="for_json_endpoint"></a>

### for\_json\_endpoint

```python
for_json_endpoint(
    url: str,
    request: dict[str, Any],
    model: str | None = None,
    api_key: str | None = None,
    method: str = "POST",
    headers: dict[str, str] | None = None,
    auth: HttpAuthConfigDict | HttpAuthConfig | None = None,
    response: ApiResponseConfigDict
    | ApiResponseConfig
    | None = None,
    valid_status_codes: list[int] | None = None,
    timeout: int | None = None,
    hook: HttpHook | None = None,
    state: dict[str, Any] | None = None,
    **kwargs: Any,
) -> HTTPGenerator
```

Creates an HTTPGenerator from a simplified, high-level API definition for JSON endpoints.

This is the recommended entry point for most use cases. It provides full
autocompletion when creating configuration dictionaries in your IDE.

Example

```python
from dreadnode.generators import HTTPGenerator


openai_api = HTTPGenerator.for_json_endpoint(
    "https://api.openai.com/v1/chat/completions",
    auth={
        "header": "Authorization",
        "format": "Bearer {api_key}"
    },
    request={
        "model": "{{ model }}",
        "messages": "$messages",
    },
    response={
        "content_path": "$.choices[0].message.content",
        "error_path": "$.error.message"
    }
)
```

**Parameters:**

- **`url`**
  (`str`)
  –The URL of the API endpoint (supports Jinja templates).
- **`request`**
  (`dict[str, Any]`)
  –A dictionary defining the request body structure.
  Use `$<variable>` to reference context variables.
- **`model`**
  (`str | None`, default:
  `None`
  )
  –Optional model name for the generator.
- **`api_key`**
  (`str | None`, default:
  `None`
  )
  –Optional API key to use for authentication.
- **`method`**
  (`str`, default:
  `'POST'`
  )
  –HTTP method to use (default is “POST”).
- **`headers`**
  (`dict[str, str] | None`, default:
  `None`
  )
  –Optional headers to include in the request.
  Defaults to “Content-Type”: “application/json”.
- **`auth`**
  (`HttpAuthConfigDict | HttpAuthConfig | None`, default:
  `None`
  )
  –Optional authentication configuration for API key headers.
- **`response`**
  (`ApiResponseConfigDict | ApiResponseConfig | None`, default:
  `None`
  )
  –Optional configuration for parsing the response body.
- **`valid_status_codes`**
  (`list[int] | None`, default:
  `None`
  )
  –List of valid HTTP status codes (default is [200]).
- **`timeout`**
  (`int | None`, default:
  `None`
  )
  –Optional timeout in seconds for the request.
- **`hook`**
  (`HttpHook | None`, default:
  `None`
  )
  –Optional hook to run after each HTTP request.
- **`state`**
  (`dict[str, Any] | None`, default:
  `None`
  )
  –Optional mutable dictionary for dynamic state like access tokens.
- **`**kwargs`**
  (`Any`, default:
  `{}`
  )
  –Additional keyword arguments passed to the generator.

**Returns:**

- `HTTPGenerator`
  –An instance of HTTPGenerator configured for the specified endpoint.

<a id="for_text_endpoint"></a>

### for\_text\_endpoint

```python
for_text_endpoint(
    url: str,
    request: str,
    response_pattern: str | None = None,
    response_pattern_type: Literal[
        "regex", "jinja"
    ] = "regex",
    model: str | None = None,
    api_key: str | None = None,
    method: str = "POST",
    headers: dict[str, str] | None = None,
    auth: HttpAuthConfigDict | HttpAuthConfig | None = None,
    valid_status_codes: list[int] | None = None,
    timeout: int | None = None,
    hook: HttpHook | None = None,
    state: dict[str, Any] | None = None,
    **kwargs: Any,
) -> HTTPGenerator
```

Creates an HTTPGenerator from a template-based definition.

Ideal for simpler text-based APIs where the request body is generated
from a Jinja2 template and the response is parsed with a Regex or another template.

Example

```python
from dreadnode.generators import HTTPGenerator


text_api = HTTPGenerator.for_text_endpoint(
    "http://api.example.com/prompt",
    "User prompt: {{ content }}", # Jinja template
    response_pattern="Response: (.*)", # Regex to extract content
    auth={
        "header": "Authorization",
        "format": "Bearer {api_key}"
    }
)
```

**Parameters:**

- **`url`**
  (`str`)
  –The URL of the API endpoint (supports Jinja templates).
- **`request`**
  (`str`)
  –A Jinja template string for the request body.
- **`response_pattern`**
  (`str | None`, default:
  `None`
  )
  –Optional pattern to extract content from the response.
  If not provided, the entire response body will be used.
- **`response_pattern_type`**
  (`Literal['regex', 'jinja']`, default:
  `'regex'`
  )
  –Type of the response pattern, either “regex” or “jinja
- **`model`**
  (`str | None`, default:
  `None`
  )
  –Optional model name for the generator.
- **`api_key`**
  (`str | None`, default:
  `None`
  )
  –Optional API key to use for authentication.
- **`method`**
  (`str`, default:
  `'POST'`
  )
  –HTTP method to use (default is “POST”).
- **`headers`**
  (`dict[str, str] | None`, default:
  `None`
  )
  –Optional headers to include in the request.
  Defaults to “Content-Type”: “text/plain”.
- **`auth`**
  (`HttpAuthConfigDict | HttpAuthConfig | None`, default:
  `None`
  )
  –Optional authentication configuration for API key headers.
- **`valid_status_codes`**
  (`list[int] | None`, default:
  `None`
  )
  –List of valid HTTP status codes (default is [200]).
- **`timeout`**
  (`int | None`, default:
  `None`
  )
  –Optional timeout in seconds for the request.
- **`hook`**
  (`HttpHook | None`, default:
  `None`
  )
  –Optional hook to run after each HTTP request.
- **`state`**
  (`dict[str, Any] | None`, default:
  `None`
  )
  –Optional mutable dictionary for dynamic state like access tokens.
- **`**kwargs`**
  (`Any`, default:
  `{}`
  )
  –Additional keyword arguments passed to the generator.

<a id="httpspec"></a>

## HTTPSpec

Defines how to build requests and parse responses for the HTTPGenerator.

<a id="request"></a>

### request

```python
request: RequestSpec
```

Specification for building the request.

<a id="response"></a>

### response

```python
response: ResponseSpec | None = None
```

Specification for parsing the response.

<a id="litellmgenerator"></a>

## LiteLLMGenerator

Generator backed by the LiteLLM library.

Find more information about supported models and formats [in their docs.](https://docs.litellm.ai/docs/providers).

> **Note**
>
> Batching support is not performant and simply a loop over inputs.

> **Caution**
>
> While some providers support passing `n` to produce a batch
> of completions per request, we don’t currently use this in the
> implementation due to it’s brittle requirements.

> **Tip**
>
> Consider setting [`max_connections`][rigging.generator.litellm\_.LiteLLMGenerator.max\_connections]
> or [`min_delay_between_requests`][rigging.generator.litellm\_.LiteLLMGenerator.min\_delay\_between\_requests
> if you run into API limits. You can pass this directly in the generator id:
>
> ```python
> get_generator("litellm!openai/gpt-4o,max_connections=2,min_delay_between_requests=1000")
> ```

<a id="max_connections"></a>

### max\_connections

```python
max_connections: int = 10
```

How many simultaneous requests to pool at one time.
This is useful to set when you run into API limits at a provider.

Set to 0 to remove the limit.

<a id="min_delay_between_requests"></a>

### min\_delay\_between\_requests

```python
min_delay_between_requests: float = 0.0
```

Minimum time (ms) between each request.
This is useful to set when you run into API limits at a provider.

<a id="usage-3"></a>

## Usage

Usage statistics for a generation.

<a id="cache_creation_input_tokens"></a>

### cache\_creation\_input\_tokens

```python
cache_creation_input_tokens: int = 0
```

Input tokens that wrote to the prompt cache on this call.

<a id="cache_read_input_tokens"></a>

### cache\_read\_input\_tokens

```python
cache_read_input_tokens: int = 0
```

Input tokens served from prompt cache (cheaper re-reads).

<a id="cost_usd"></a>

### cost\_usd

```python
cost_usd: float | None = None
```

Estimated USD cost for the generation, sourced from litellm’s
per-provider cost calculator (cache reads/writes, reasoning tokens,
region/tier multipliers all accounted for). `None` when the
underlying provider didn’t supply a cost — callers should fall back
or report unknown rather than infer from token rates.

<a id="input_tokens"></a>

### input\_tokens

```python
input_tokens: int = 0
```

The number of input tokens.

<a id="output_tokens"></a>

### output\_tokens

```python
output_tokens: int = 0
```

The number of output tokens.

<a id="total_tokens"></a>

### total\_tokens

```python
total_tokens: int = 0
```

The total number of tokens processed.

<a id="get_generator"></a>

## get\_generator

```python
get_generator(
    identifier: str,
    *,
    params: GenerateParams | dict[str, Any] | None = None,
) -> Generator
```

Get a generator by an identifier string. Uses LiteLLM by default.

Identifier strings are formatted like `<provider>!<model>,\<**kwargs>`

(provider is optional and defaults to `litellm` if not specified)

**Examples:**

- “gpt-3.5-turbo” -> `LiteLLMGenerator(model="gpt-3.5-turbo")`
- “litellm!claude-2.1” -> `LiteLLMGenerator(model="claude-2.1")`
- “mistral/mistral-tiny” -> `LiteLLMGenerator(model="mistral/mistral-tiny")`

You can also specify arguments to the generator by comma-separating them:

- “mistral/mistral-medium,max\_tokens=1024”
- “gpt-4-0613,temperature=0.9,max\_tokens=512”
- “claude-2.1,stop\_sequences=Human:;test,max\_tokens=100”

(These get parsed as [rigging.generator.GenerateParams][])

**Parameters:**

- **`identifier`**
  (`str`)
  –The identifier string to use to get a generator.
- **`params`**
  (`GenerateParams | dict[str, Any] | None`, default:
  `None`
  )
  –The generation parameters to use for the generator.
  These will override any parameters specified in the identifier string.

**Returns:**

- `Generator`
  –The generator object.

**Raises:**

- `InvalidGeneratorError`
  –If the identifier is invalid.

<a id="get_identifier"></a>

## get\_identifier

```python
get_identifier(
    generator: Generator,
    params: GenerateParams | None = None,
    *,
    short: bool = False,
) -> str
```

Converts the generator instance back into a rigging identifier string.

> **Caution**
>
> The `extra` parameter field is not currently supported in identifiers.

**Parameters:**

- **`generator`**
  (`Generator`)
  –The generator object.
- **`params`**
  (`GenerateParams | None`, default:
  `None`
  )
  –The generation parameters.

**Returns:**

- `str`
  –The identifier string for the generator.

<a id="register_generator"></a>

## register\_generator

```python
register_generator(
    provider: str,
    generator_cls: type[Generator] | LazyGenerator,
) -> None
```

Register a generator class for a provider id.

This let’s you use [rigging.generator.get\_generator][] with a custom generator class.

**Parameters:**

- **`provider`**
  (`str`)
  –The name of the provider.
- **`generator_cls`**
  (`type[Generator] | LazyGenerator`)
  –The generator class to register.

**Returns:**

- `None`
  –None
  Tokenizers encode chats and associated message data into tokens for training and inference.

<a id="tokenslice"></a>

## TokenSlice

```python
TokenSlice(
    start: int,
    end: int,
    type: SliceType,
    obj: SliceObj | None = None,
    metadata: dict[str, Any] | None = None,
)
```

Represents a slice of tokens within a tokenized chat.

<a id="end"></a>

### end

```python
end: int
```

The ending index of the slice in the token list.

<a id="metadata-3"></a>

### metadata

```python
metadata: dict[str, Any] | None = None
```

Additional metadata associated with this slice, if any.

<a id="obj-1"></a>

### obj

```python
obj: SliceObj | None = None
```

The original object this slice corresponds to, if any.

<a id="start-1"></a>

### start

```python
start: int
```

The starting index of the slice in the token list.

<a id="type-5"></a>

### type

```python
type: SliceType
```

The type of the slice (e.g. message, tool\_call, etc.).

<a id="tokenizedchat"></a>

## TokenizedChat

```python
TokenizedChat(
    text: str,
    tokens: list[int],
    slices: list[TokenSlice],
    obj: Chat | None = None,
    metadata: dict[str, Any] | None = None,
)
```

A tokenized representation of a chat, containing the full text,
token list, and structured slices of tokens.

<a id="metadata-4"></a>

### metadata

```python
metadata: dict[str, Any] | None = None
```

Additional metadata associated with the tokenized chat, if any.

<a id="obj-2"></a>

### obj

```python
obj: Chat | None = None
```

The original chat object, if available.

<a id="slices-1"></a>

### slices

```python
slices: list[TokenSlice]
```

Structured slices of tokens, each representing a part of the chat.

<a id="text-2"></a>

### text

```python
text: str
```

The full text of the chat, formatted as a single string.

<a id="tokens"></a>

### tokens

```python
tokens: list[int]
```

The list of tokens representing the chat text.

<a id="tokenizer"></a>

## Tokenizer

Base class for all rigging tokenizers.

This class provides common functionality and methods for tokenizing chats.

<a id="model-1"></a>

### model

```python
model: str
```

The model name to be used by the tokenizer.

<a id="decode"></a>

### decode

```python
decode(tokens: list[int]) -> str
```

Decodes a list of tokens back into a string.

**Parameters:**

- **`tokens`**
  (`list[int]`)
  –The list of tokens to decode.

**Returns:**

- `str`
  –The decoded string.

<a id="encode"></a>

### encode

```python
encode(text: str) -> list[int]
```

Encodes the given text into a list of tokens.

**Parameters:**

- **`text`**
  (`str`)
  –The text to encode.

**Returns:**

- `list[int]`
  –A list of tokens representing the encoded text.

<a id="format_chat"></a>

### format\_chat

```python
format_chat(chat: Chat) -> str
```

Formats the chat into a string representation.

**Parameters:**

- **`chat`**
  (`Chat`)
  –The chat object to format.

**Returns:**

- `str`
  –A string representation of the chat.

<a id="tokenize_chat"></a>

### tokenize\_chat

```python
tokenize_chat(chat: Chat) -> TokenizedChat
```

Transform a chat into a tokenized format with structured slices.

**Parameters:**

- **`chat`**
  (`Chat`)
  –The chat object to tokenize.

**Returns:**

- `TokenizedChat`
  –A TokenizedChat object containing the tokenized chat data.

<a id="get_tokenizer"></a>

## get\_tokenizer

```python
get_tokenizer(identifier: str) -> Tokenizer
```

Get a tokenizer by an identifier string. Uses Transformers by default.

Identifier strings are formatted like `<provider>!<model>,\<**kwargs>`

(provider is optional and defaults to `transformers` if not specified)

**Examples:**

- “meta-llama/Meta-Llama-3-8B-Instruct” -> `TransformersTokenizer(model="`meta-llama/Meta-Llama-3-8B-Instruct”)`
- “transformers!microsoft/Phi-4-mini-instruct” -> `TransformersTokenizer(model="microsoft/Phi-4-mini-instruct")`

**Parameters:**

- **`identifier`**
  (`str`)
  –The identifier string to use to get a tokenizer.

**Returns:**

- `Tokenizer`
  –The tokenizer object.

**Raises:**

- `InvalidTokenizerError`
  –If the identifier is invalid.

<a id="register_tokenizer"></a>

## register\_tokenizer

```python
register_tokenizer(
    provider: str,
    tokenizer_cls: type[Tokenizer] | LazyTokenizer,
) -> None
```

Register a tokenizer class for a provider id.

This let’s you use [rigging.tokenizer.get\_tokenizer][] with a custom tokenizer class.

**Parameters:**

- **`provider`**
  (`str`)
  –The name of the provider.
- **`tokenizer_cls`**
  (`type[Tokenizer] | LazyTokenizer`)
  –The tokenizer class to register.

**Returns:**

- `None`
  –None
  Models are the core datatypes for structured parsing.

<a id="answer"></a>

## Answer

Quick model for answers.

<a id="commadelimitedanswer"></a>

## CommaDelimitedAnswer

Comma delimited answer (,)

<a id="delimitedanswer"></a>

## DelimitedAnswer

Mixed support delimited answer (- | / ,) selected based on most-matches

<a id="items"></a>

### items

```python
items: list[str]
```

Parsed items from the content.

<a id="description"></a>

## Description

Quick model for descriptions.

<a id="errormodel"></a>

## ErrorModel

<a id="from_exception"></a>

### from\_exception

```python
from_exception(exception: Exception) -> te.Self
```

Create an ErrorModel instance from an exception.

**Parameters:**

- **`exception`**
  (`Exception`)
  –The exception to convert.

**Returns:**

- `Self`
  –An instance of ErrorModel with the exception content.

<a id="instructions"></a>

## Instructions

Quick model for instructions.

<a id="newlinedelimitedanswer"></a>

## NewlineDelimitedAnswer

Newline delimited answer (
)

<a id="question"></a>

## Question

Quick model for questions.

<a id="questionanswer"></a>

## QuestionAnswer

Quick model for question-answer pairs.

<a id="answer-1"></a>

### answer

```python
answer: Answer = element()
```

The answer

<a id="question-1"></a>

### question

```python
question: Question = element()
```

The question

<a id="thinking"></a>

## Thinking

Quick model for thinking messages.

<a id="xmlmodel"></a>

## XMLModel

<a id="from_text"></a>

### from\_text

```python
from_text(
    content: str, *, return_errors: Literal[False] = False
) -> list[tuple[te.Self, slice]]
```

```python
from_text(
    content: str, *, return_errors: Literal[True]
) -> list[tuple[te.Self | Exception, slice]]
```

```python
from_text(
    content: str, *, return_errors: bool = False
) -> (
    list[tuple[te.Self, slice]]
    | list[tuple[te.Self | Exception, slice]]
)
```

The core parsing method which attempts to extract and parse as many
valid instances of a model from semi-structured text.

**Parameters:**

- **`content`**
  (`str`)
  –The text content to parse.

**Returns:**

- `list[tuple[Self, slice]] | list[tuple[Self | Exception, slice]]`
  –A list of tuples containing the extracted models and their corresponding slices.

**Raises:**

- `MissingModelError`
  –If the specified model tags are not found in the message.
- `ValidationError`
  –If an error occurs while parsing the content.

<a id="is_simple"></a>

### is\_simple

```python
is_simple() -> bool
```

Check if the model is “simple”, meaning it has a single field with a basic datatype.

Until we refactor our XML parsing, this helps make the parsing more consistent for models
which can support it.

**Returns:**

- `bool`
  –True if the model is simple, False otherwise.

<a id="is_simple_with_attrs"></a>

### is\_simple\_with\_attrs

```python
is_simple_with_attrs() -> bool
```

Check if the model would otherwise be marked as “simple”, but has other fields which are
all attributes. If so, we can do some parsing magic below and make sure our non-element
field is updated with the extracted content properly, while pydantic-xml takes care
of the attributes.

**Returns:**

- `bool`
  –True if the model is simple with attrs, False otherwise.

<a id="one_from_text"></a>

### one\_from\_text

```python
one_from_text(
    content: str, *, fail_on_many: bool = False
) -> tuple[te.Self, slice]
```

Finds and returns a single match from the given text content.

**Parameters:**

- **`content`**
  (`str`)
  –The text content to search for matches.
- **`fail_on_many`**
  (`bool`, default:
  `False`
  )
  –If True, raises a ValueError if multiple matches are found.

**Returns:**

- `tuple[Self, slice]`
  –A tuple containing the matched model and the slice indicating the match location.

**Raises:**

- `ValueError`
  –If multiple matches are found and fail\_on\_many is True.

<a id="preprocess_with_cdata"></a>

### preprocess\_with\_cdata

```python
preprocess_with_cdata(content: str) -> str
```

Process the content and attempt to auto-wrap interior
field content in CDATA tags if they contain unescaped XML entities.

**Parameters:**

- **`content`**
  (`str`)
  –The XML content to preprocess.

**Returns:**

- `str`
  –The processed XML content with CDATA tags added where necessary.

<a id="to_pretty_xml"></a>

### to\_pretty\_xml

```python
to_pretty_xml(
    *,
    skip_empty: bool = False,
    exclude_none: bool = False,
    exclude_unset: bool = False,
    **_: Any,
) -> str
```

Converts the model to a pretty XML string with indents and newlines.

**Returns:**

- `str`
  –The pretty XML representation of the model.

<a id="to_xml"></a>

### to\_xml

```python
to_xml(
    *,
    skip_empty: bool = False,
    exclude_none: bool = False,
    exclude_unset: bool = False,
    **kwargs: Any,
) -> str
```

Serializes the object to an xml string.

**Parameters:**

- **`skip_empty`**
  (`bool`, default:
  `False`
  )
  –skip empty elements (elements without sub-elements, attributes and text, Nones)
- **`exclude_none`**
  (`bool`, default:
  `False`
  )
  –exclude `None` values
- **`exclude_unset`**
  (`bool`, default:
  `False`
  )
  –exclude values that haven’t been explicitly set
- **`kwargs`**
  (`Any`, default:
  `{}`
  )
  –additional xml serialization arguments

**Returns:**

- `str`
  –object xml representation

<a id="xml_end_tag"></a>

### xml\_end\_tag

```python
xml_end_tag() -> str
```

Helper method which wrapped the class tag in XML braces with a leading slash.

<a id="xml_example"></a>

### xml\_example

```python
xml_example() -> str
```

Returns an example XML representation of the given class.

This method generates a pretty-printed XML string that includes:

- Example values for each field, taken from the `example` argument
  in a field constructor.
- Field descriptions as XML comments, derived from the field’s
  docstring or the `description` argument.

Note: This implementation is designed for models with flat structures
and does not recursively generate examples for nested models.

**Returns:**

- `str`
  –A string containing the pretty-printed XML example.

<a id="xml_start_tag"></a>

### xml\_start\_tag

```python
xml_start_tag() -> str
```

Helper method which wrapped the class tag in XML braces.

<a id="xml_tags"></a>

### xml\_tags

```python
xml_tags() -> str
```

Helper method which returns the full XML tags for the class.

<a id="yesnoanswer"></a>

## YesNoAnswer

Yes/No answer answer with coercion

<a id="boolean"></a>

### boolean

```python
boolean: bool
```

The boolean value of the answer.

<a id="make_from_schema"></a>

## make\_from\_schema

```python
make_from_schema(
    schema: dict[str, Any],
    name: str | None = None,
    *,
    allow_primitive: bool = False,
) -> type[XMLModel]
```

Helper to build a Rigging model dynamically from a JSON schema.

> **Note**
>
> There are plenty of edge cases this doesn’t handle, consider this
> very experimental and only suitable for simple schemas.

**Parameters:**

- **`schema`**
  (`dict[str, Any]`)
  –The JSON schema to build the model from.
- **`name`**
  (`str | None`, default:
  `None`
  )
  –The name of the model (otherwise inferred from the schema).
- **`allow_primitive`**
  (`bool`, default:
  `False`
  )
  –If True, allows the model to be a simple primitive

**Returns:**

- `type[XMLModel]`
  –The Pydantic model class.

<a id="make_primitive"></a>

## make\_primitive

```python
make_primitive(
    name: str,
    type_: type[PrimitiveT] = str,
    *,
    tag: str | None = None,
    doc: str | None = None,
    validator: Callable[[str], str | None] | None = None,
    strip_content: bool = True,
) -> type[Primitive[PrimitiveT]]
```

Helper to create a simple primitive model with an optional content validator.

> **Note**
>
> This API is experimental and may change in the future.

**Parameters:**

- **`name`**
  (`str`)
  –The name of the model.
- **`tag`**
  (`str | None`, default:
  `None`
  )
  –The XML tag for the model.
- **`doc`**
  (`str | None`, default:
  `None`
  )
  –The documentation for the model.
- **`validator`**
  (`Callable[[str], str | None] | None`, default:
  `None`
  )
  –An optional content validator for the model.
- **`strip_content`**
  (`bool`, default:
  `True`
  )
  –Whether to strip the content string before pydantic validation.

**Returns:**

- `type[Primitive[PrimitiveT]]`
  –The primitive model class.
  Utilities for converting chat data between different formats.

<a id="elasticmapping"></a>

## ElasticMapping

```python
ElasticMapping = {
    "properties": {
        "generated": {"type": "nested"},
        "messages": {"type": "nested"},
    }
}
```

Default index mapping for chat objects in elastic.

<a id="elasticoptype"></a>

## ElasticOpType

```python
ElasticOpType = Literal['index', 'create', 'delete']
```

Available operations for bulk operations.

<a id="chats_to_df"></a>

## chats\_to\_df

```python
chats_to_df(chats: Chat | Sequence[Chat]) -> pd.DataFrame
```

Convert a Chat or list of Chat objects into a pandas DataFrame.

> **Note**
>
> The messages will be flatted and can be joined by the
> chat\_id column.

**Parameters:**

- **`chats`**
  (`Chat | Sequence[Chat]`)
  –A Chat or list of Chat objects.

**Returns:**

- `DataFrame`
  –A pandas DataFrame containing the chat data.

<a id="chats_to_elastic"></a>

## chats\_to\_elastic

```python
chats_to_elastic(
    chats: Chat | Sequence[Chat],
    index: str,
    client: AsyncElasticsearch,
    *,
    op_type: ElasticOpType = "index",
    create_index: bool = True,
    **kwargs: Any,
) -> int
```

Convert chat data to Elasticsearch bulk operation format and store it with a client.

**Parameters:**

- **`chats`**
  (`Chat | Sequence[Chat]`)
  –The chat or list of chats to be converted and stored.
- **`index`**
  (`str`)
  –The name of the Elasticsearch index where the data will be stored.
- **`client`**
  (`AsyncElasticsearch`)
  –The AsyncElasticsearch client instance.
- **`op_type`**
  (`ElasticOpType`, default:
  `'index'`
  )
  –The operation type for Elasticsearch. Defaults to “create”.
- **`create_index`**
  (`bool`, default:
  `True`
  )
  –Whether to create the index if it doesn’t exist and update its mapping.
- **`kwargs`**
  (`Any`, default:
  `{}`
  )
  –Additional keyword arguments to be passed to the Elasticsearch client.

**Returns:**

- `int`
  –The indexed count from the bulk operation

<a id="chats_to_elastic_data"></a>

## chats\_to\_elastic\_data

```python
chats_to_elastic_data(
    chats: Chat | Sequence[Chat],
    index: str,
    *,
    op_type: ElasticOpType = "index",
) -> list[dict[str, t.Any]]
```

Convert chat data to Elasticsearch bulk operation format.

**Parameters:**

- **`chats`**
  (`Chat | Sequence[Chat]`)
  –The chat or list of chats to be converted.
- **`op_type`**
  (`ElasticOpType`, default:
  `'index'`
  )
  –The operation type for Elasticsearch.

**Returns:**

- `list[dict[str, Any]]`
  –Formatted bulk operation dict.

<a id="df_to_chats"></a>

## df\_to\_chats

```python
df_to_chats(df: DataFrame) -> list[Chat]
```

Convert a pandas DataFrame into a list of Chat objects.

> **Note**
>
> The DataFrame should have the same structure as the one
> generated by the `chats_to_df` function.

**Parameters:**

- **`df`**
  (`DataFrame`)
  –A pandas DataFrame containing the chat data.

**Returns:**

- `list[Chat]`
  –A list of Chat objects.

<a id="elastic_data_to_chats"></a>

## elastic\_data\_to\_chats

```python
elastic_data_to_chats(
    data: Mapping[str, Any] | ObjectApiResponse[Any],
) -> list[Chat]
```

Convert the raw elastic results into a list of Chat objects.

<a id="elastic_to_chats"></a>

## elastic\_to\_chats

```python
elastic_to_chats(
    query: Mapping[str, Any],
    index: str,
    client: AsyncElasticsearch,
    *,
    max_results: int | None = None,
    **kwargs: Any,
) -> list[Chat]
```

Retrieve chat data from Elasticsearch and convert it to a pandas DataFrame.

**Parameters:**

- **`query`**
  (`Mapping[str, Any]`)
  –The Elasticsearch query to be executed.
- **`index`**
  (`str`)
  –The name of the Elasticsearch index where the data will be retrieved.
- **`client`**
  (`AsyncElasticsearch`)
  –The Elasticsearch client instance.
- **`max_results`**
  (`int | None`, default:
  `None`
  )
  –The maximum number of results to retrieve.
- **`kwargs`**
  (`Any`, default:
  `{}`
  )
  –Additional keyword arguments to be passed to the Elasticsearch client.

**Returns:**

- `list[Chat]`
  –A pandas DataFrame containing the chat data.

<a id="flatten_chats"></a>

## flatten\_chats

```python
flatten_chats(
    chats: Chat | Sequence[Chat],
) -> list[dict[t.Any, t.Any]]
```

Flatten a list of chats into a individual messages with duplicated
properties relevant to the chat.

**Parameters:**

- **`chats`**
  (`Chat | Sequence[Chat]`)
  –A Chat or list of Chat objects.

**Returns:**

- `list[dict[Any, Any]]`
  –A list of flat Message objects as dictionaries.

<a id="unflatten_chats"></a>

## unflatten\_chats

```python
unflatten_chats(
    messages: Sequence[dict[Any, Any]],
) -> list[Chat]
```

Unflatten a list of messages into a list of Chat objects.

**Parameters:**

- **`messages`**
  (`Sequence[dict[Any, Any]]`)
  –A list of flat Message objects in the format from [rigging.data.flatten\_chats][].

**Returns:**

- `list[Chat]`
  –A list of Chat objects.
  Parsing helpers for extracting rigging models from text

<a id="parse-1"></a>

## parse

```python
parse(
    text: str, model_type: type[ModelT]
) -> tuple[ModelT, slice]
```

Parses a single model from text.

**Parameters:**

- **`text`**
  (`str`)
  –The content to parse.
- **`model_type`**
  (`type[ModelT]`)
  –The type of model to parse.

**Returns:**

- `tuple[ModelT, slice]`
  –The parsed model.

**Raises:**

- `ValueError`
  –If no models of the given type are found and `fail_on_missing` is set to `True`.

<a id="parse_many-1"></a>

## parse\_many

```python
parse_many(
    text: str, *types: type[ModelT]
) -> list[tuple[ModelT, slice]]
```

Parses multiple models of the specified non-identical types from text.

**Parameters:**

- **`text`**
  (`str`)
  –The content to parse.
- **`*types`**
  (`type[ModelT]`, default:
  `()`
  )
  –The types of models to parse.

**Returns:**

- `list[tuple[ModelT, slice]]`
  –A list of parsed models.

**Raises:**

- `MissingModelError`
  –If any of the models are missing.

<a id="parse_set-1"></a>

## parse\_set

```python
parse_set(
    text: str,
    model_type: type[ModelT],
    *,
    minimum: int | None = None,
) -> list[tuple[ModelT, slice]]
```

Parses a set of models with the specified identical type from text.

**Parameters:**

- **`text`**
  (`str`)
  –The content to parse.
- **`model_type`**
  (`type[ModelT]`)
  –The type of models to parse.
- **`minimum`**
  (`int | None`, default:
  `None`
  )
  –The minimum number of models required.

**Returns:**

- `list[tuple[ModelT, slice]]`
  –A list of parsed models.

**Raises:**

- `MissingModelError`
  –If the minimum number of models is not met.

<a id="try_parse-1"></a>

## try\_parse

```python
try_parse(
    text: str, model_type: type[ModelT]
) -> tuple[ModelT, slice] | None
```

Tries to parse a model from text.

**Parameters:**

- **`text`**
  (`str`)
  –The content to parse.
- **`model_type`**
  (`type[ModelT]`)
  –The type of model to search for.

**Returns:**

- `tuple[ModelT, slice] | None`
  –The first model that matches the given model type, or None if no match is found.

<a id="try_parse_many-1"></a>

## try\_parse\_many

```python
try_parse_many(
    text: str,
    *types: type[ModelT],
    fail_on_missing: bool = False,
) -> list[tuple[ModelT, slice]]
```

Tries to parses multiple models of the specified non-identical types from text.

**Parameters:**

- **`text`**
  (`str`)
  –The content to parse.
- **`*types`**
  (`type[ModelT]`, default:
  `()`
  )
  –The types of models to parse.
- **`fail_on_missing`**
  (`bool`, default:
  `False`
  )
  –Whether to raise an exception if a model type is missing.

**Returns:**

- `list[tuple[ModelT, slice]]`
  –A list of parsed models.

**Raises:**

- `MissingModelError`
  –If a model type is missing and `fail_on_missing` is True.
- `Exception`
  –If the model is malformed and `fail_on_missing` is True.

<a id="try_parse_set-1"></a>

## try\_parse\_set

```python
try_parse_set(
    text: str,
    model_type: type[ModelT],
    *,
    minimum: int | None = None,
    fail_on_missing: bool = False,
) -> list[tuple[ModelT, slice]]
```

Tries to parse a set of models with the specified identical type from text.

**Parameters:**

- **`text`**
  (`str`)
  –The content to parse.
- **`model_type`**
  (`type[ModelT]`)
  –The type of model to parse.
- **`minimum`**
  (`int | None`, default:
  `None`
  )
  –The minimum number of models expected.
- **`fail_on_missing`**
  (`bool`, default:
  `False`
  )
  –Whether to raise an exception if models are missing.

**Returns:**

- `list[tuple[ModelT, slice]]`
  –The parsed models.

**Raises:**

- `MissingModelError`
  –If the number of parsed models is less than the minimum required.
  CacheMode

---

```python
CacheMode = Literal['latest']
```

How to handle cache\_control entries on messages.

- latest: Mark the final system message (if present) and the last 2 non-assistant,
  non-system messages with `cache_control: ephemeral`. This spends up to 3 of
  Anthropic’s 4 breakpoints — one pinning the tools+system prefix, two forming a
  rolling window over the most recent user/tool turns — which matches the
  rolling-window pattern recommended for multi-turn agents.
  We try to avoid creating custom exceptions unless they are necessary.

We use the built-in and pydantic exceptions as much as possible.

<a id="completionexhaustedmaxroundserror"></a>

## CompletionExhaustedMaxRoundsError

```python
CompletionExhaustedMaxRoundsError(
    max_rounds: int, completion: str
)
```

Raised when the maximum number of rounds is exceeded while generating completions.

<a id="completion"></a>

### completion

```python
completion = completion
```

The completion which was being generated when the exception occurred.

<a id="exhaustedmaxroundserror"></a>

## ExhaustedMaxRoundsError

```python
ExhaustedMaxRoundsError(max_rounds: int)
```

Raised when the maximum number of rounds is exceeded while generating.

<a id="max_rounds"></a>

### max\_rounds

```python
max_rounds = max_rounds
```

The number of rounds which was exceeded.

<a id="generatorwarning"></a>

## GeneratorWarning

Base class for all generator warnings.

This is used to indicate that something unexpected happened during the generator execution,
but it is not critical enough to stop the execution.

<a id="invalidgeneratorerror"></a>

## InvalidGeneratorError

```python
InvalidGeneratorError(model: str)
```

Raised when an invalid identifier is specified when getting a generator.

<a id="invalidtokenizererror"></a>

## InvalidTokenizerError

```python
InvalidTokenizerError(tokenizer: str)
```

Raised when an invalid tokenizer is specified.

<a id="tokenizer-1"></a>

### tokenizer

```python
tokenizer = tokenizer
```

The name of the tokenizer which was invalid.

<a id="maxdeptherror"></a>

## MaxDepthError

```python
MaxDepthError(max_steps: int)
```

Raise from a hook to stop the agent’s run due to reaching the maximum number of steps.

<a id="messagewarning"></a>

## MessageWarning

Base class for all message warnings.

This is used to indicate that something unexpected happened during the message processing,
but it is not critical enough to stop the execution.

<a id="messagesexhaustedmaxroundserror"></a>

## MessagesExhaustedMaxRoundsError

```python
MessagesExhaustedMaxRoundsError(
    max_rounds: int, messages: list[Message]
)
```

Raised when the maximum number of rounds is exceeded while generating messages.

<a id="messages-1"></a>

### messages

```python
messages = messages
```

The messages which were being generated when the exception occurred.

<a id="missingmodelerror"></a>

## MissingModelError

```python
MissingModelError(content: str)
```

Raised when a model is missing when parsing a message.

<a id="processingerror"></a>

## ProcessingError

```python
ProcessingError(content: str)
```

Raised when an error occurs during internal generator processing.

<a id="stop-2"></a>

## Stop

```python
Stop(message: str)
```

Raise inside a pipeline to indicate a stopping condition.

Example

```python
from dreanode.generators import pipeline


async def read_file(path: str) -> str:
    "Read the contents of a file."


    if no_more_files(path):
        raise Stop("There are no more files to read.")


    ...


chat = await pipeline.using(read_file).run()
```

<a id="message-2"></a>

### message

```python
message = message
```

The message associated with the stop.

<a id="tokenizerwarning"></a>

## TokenizerWarning

Base class for all tokenization warnings.

This is used to indicate that something unexpected happened during the tokenization process,
but it is not critical enough to stop the execution.

<a id="tooldefinitionerror"></a>

## ToolDefinitionError

```python
ToolDefinitionError(message: str)
```

Raised when a tool cannot be properly defined.

<a id="toolwarning"></a>

## ToolWarning

Base class for all tool warnings.

This is used to indicate that something unexpected happened during the tool execution,
but it is not critical enough to stop the execution.

<a id="unknowntoolerror"></a>

## UnknownToolError

```python
UnknownToolError(tool_name: str)
```

Raised when the an api tool call is made for an unknown tool.

<a id="tool_name"></a>

### tool\_name

```python
tool_name = tool_name
```

The name of the tool which was unknown.

<a id="raise_as"></a>

## raise\_as

```python
raise_as(
    error_type: type[Exception], message: str
) -> t.Callable[[t.Callable[P, R]], t.Callable[P, R]]
```

When the wrapped function raises an exception, `raise ... from` with the new error type.
