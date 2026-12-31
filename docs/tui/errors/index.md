# Errors & retries

Source: [https://docs.dreadnode.io/tui/errors/](https://docs.dreadnode.io/tui/errors/)

<a id="_top"></a>

> What happens when a model errors, a tool raises, a network drops, or an agent stalls — what retries run silently and what you see in the transcript.

Things fail. A model 429s, a tool raises, a websocket drops. The agent runtime has a narrow set of retries it runs silently and a narrow set of failure modes that surface directly in the transcript. This page maps both.

<a id="silent-llm-retries"></a>

## Silent LLM retries

Transient LLM errors trigger a backoff loop with jitter. The agent retries the same call; the step budget is not consumed.

**Retried:** `RateLimitError`, `Timeout`, `APIConnectionError`, `APIConnectionTimeoutError`, `ServiceUnavailableError`, `InternalServerError`, `BadGatewayError`, generic `APIError`.

**Not retried:** `BadRequestError`, `AuthenticationError`, `ContextWindowExceededError`. The last one triggers [overflow recovery](../compaction/index.md#automatic-compaction-on-overflow) instead.

Defaults, configurable on the `Agent` config:

| Setting | Default |
| --- | --- |
| `backoff_max_tries` | 8 |
| `backoff_max_time` | 300 s |
| `backoff_base_factor` | 1.0 |
| `backoff_jitter` | `True` |

Wait time is `base_factor * 2**attempt` plus uniform jitter in `[0, base_factor]`. Each attempt emits a `GenerationRetry` event and surfaces in the transcript as a system line:

```text
RateLimitError — retrying in 4s (attempt 3/8): provider is rate-limiting your key
```

If retries exhaust, the turn ends with `stop_reason="error"` and a final `GenerationError` row.

<a id="blocked-and-truncated-responses"></a>

## Blocked and truncated responses

A provider can complete a generation without raising an error but with nothing useful to show. Two `generation_stop_reason` values mean that, and each surfaces a yellow **Model** warning in the TUI and web transcript:

| `generation_stop_reason` | What you see |
| --- | --- |
| `content_filter` | Response blocked by the content filter, /rewind and rephrase. |
| `length` | Response hit the output limit, ask it to continue. |

If the provider returned partial text, that text remains visible immediately before the warning; if it returned no text, there is no blank assistant row. Every other stop reason (`stop`, `tool_calls`) is a normal completion and shows nothing.

Read-only transcripts — the sessions monitoring workspace and evaluation sample detail — show the same warning without the suggested next step, since the reader there is reviewing someone else’s run rather than driving it.

The rewind matters: history is replayed verbatim on every turn, so rephrasing on its own leaves the blocked prompt in context and the filter usually fires again. [`/rewind`](../slash-commands/index.md) truncates the transcript at an earlier user message, dropping the blocked exchange before you retry. The empty assistant message a filtered generation leaves behind is kept in the transcript as the record of what happened, but is not replayed to the provider.

The generation stop reason is stored on the assistant message, so the warning remains after reconnecting or resuming the session. ATIF exports include it at `step.extra.dreadnode.generation_stop_reason` on the same agent step rather than adding a synthetic system step.

<a id="tool-call-failures"></a>

## Tool-call failures

There are no tool-level retries. When a tool raises, one of two things happens.

**Caught exceptions** (the default, unless the tool overrides with `catch=`) become a structured error result the agent sees on its next step. The agent typically adapts — corrects its arguments, picks a different tool, gives up gracefully.

**Uncaught exceptions** (tools that opt out with `catch=False` or a narrower exception list) abort the whole turn. The transcript shows a `ToolError` row labeled with the tool’s display name and the exception message; `stop_reason` becomes `"error"`. Send a follow-up prompt to continue, or let the agent try again in a new turn.

> **Note**
>
> Tools have **no timeout** at the tool level. The `bash` and `python` tools have their own
> 120-second default, but a custom tool can run indefinitely unless it implements its own timeout.
> `Esc` is still available to cancel the turn.

<a id="agent-stop-reasons"></a>

## Agent stop reasons

Every agent run ends with one of four `stop_reason` values. These are separate from provider-level `generation_stop_reason` values such as `content_filter`. The transcript describes the first three; the fourth is rarer but worth knowing.

| Reason | When it happens |
| --- | --- |
| `finished` | Clean completion — the agent stopped because it was done |
| `max_steps_reached` | Step budget exhausted in autonomous mode. Surfaces as “reached the maximum number of steps. Send a follow-up message to continue” |
| `error` | An exception propagated past the agent loop — bad tool, bad model call, unrecovered retry |
| `stalled` | The model returned assistant text with no tool calls while stop conditions were configured and none fired — the agent “ran out of ideas” without hitting its completion criterion |

`stalled` only fires when the agent is running with explicit stop conditions (typically a configured goal or `finish` tool). A default interactive session won’t produce it.

<a id="network-drops"></a>

## Network drops

LLM streaming is not incremental — Dreadnode uses non-streamed `acompletion` calls. A mid-call network drop surfaces as an `APIConnectionError` and falls into the retry loop; the whole call reissues from scratch.

The TUI-to-runtime connection **is** streamed. If it drops, the client reconnects and resubscribes using the last sequence number it saw. If the server’s ring buffer has rolled past that sequence, the session is marked `stale` in the session browser and the context bar shows `replay gap after N`. The badge is informational — there is no automatic backfill. The next event you see may skip over some history, but the transcript as stored on the platform is intact.

<a id="cancelling-a-turn"></a>

## Cancelling a turn

`Esc` walks the [escape ladder](../keyboard/index.md#escape-ladder). When the agent is busy, the final step cancels the in-flight turn: the local asyncio task is cancelled and a cancel request is sent to the runtime, which cancels the task wrapping the model call. `Ctrl+Q` does the same thing — press once to cancel, twice within three seconds to quit. (`Ctrl+C` is reserved for copying selected text; see [Selecting and copying text](../keyboard/index.md#selecting-and-copying-text).)

An in-flight tool call is force-marked `errored` in the session state when the turn is cancelled. The agent sees the error on resume if you send another message.

<a id="distinct-error-types-in-the-transcript"></a>

## Distinct error types in the transcript

Different error sources render with different titles so you can tell them apart:

| Title | Source |
| --- | --- |
| `generation` | Model call errored. Body includes provider-classified error type; auth-key bodies are split out so you don’t paste a key into a chat |
| `tool-name` | A tool raised. Title is the tool’s display label, body is the exception message |
| `agent` | The agent loop itself threw — rare |
| `runtime` | The runtime process errored. A 401 triggers re-authentication |

All render the same way — a `✗` marker, the title, and the body.
