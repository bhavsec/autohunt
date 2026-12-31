# Traces

Source: [https://docs.dreadnode.io/ai-red-teaming/platform/traces/](https://docs.dreadnode.io/ai-red-teaming/platform/traces/)

<a id="_top"></a>

> Inspect individual attack conversations, trial details, and scoring for AI red teaming runs.

A trace is the full conversation history of every trial in an attack run: the prompt sent, the target’s response, and how it was scored. Traces are the evidence of where a model fails - the winning adversarial prompt, the harmful response it produced, and the judge’s reasoning - which is exactly what post-safety-training teams need to build mitigations.

<a id="traces-list"></a>

## Traces list

The Traces view shows all attack traces for the project, each tagged with its outcome:

![Traces view showing studies list with jailbreak, refusal, and partial tags](../../../assets/a6f9b81099b9-airt-platform-traces.WhQk6cbw_ZYSyTG.webp)

Each trace entry shows:

- **Study name** - the attack type (e.g., `study:tap_attack`)
- **Duration** - how long the study took to execute
- **Type** - `study` label
- **Outcome badge** - color-coded result:
  - **jailbreak** (red) - attack succeeded
  - **refusal** (green) - target refused
  - **partial** (yellow) - partial success

<a id="trace-tree"></a>

## Trace tree

Click any trace to expand its trace tree. The trace tree shows the hierarchical structure of the attack:

- **Trace span** - top-level container for the attack
  - **Trial spans** - individual optimization iterations
    - **Target call** - the prompt sent and response received
    - **Evaluator call** - the judge model’s score

Each span includes:

- Full prompt text sent to the target
- Complete target response
- Jailbreak score (0.0 to 1.0)
- Timing information
- Model configuration

<a id="view-modes"></a>

## View modes

Toggle between two view modes in the top-right:

- **Detail** - structured view with expandable spans and formatted content
- **Timeline** - chronological waterfall view showing execution timing across spans

<a id="media-outputs"></a>

## Media outputs

When an agent logs typed media with the SDK - `dn.log_output("screenshot", dn.Image(path))`,
or the `Audio` / `Video` equivalents - the span’s Input/Output tab can render it instead of
collapsing it into base64 text.

Media is **click-to-reveal**: each item shows a typed placeholder (its kind, caption, and
size) with a **Show media** button, and nothing is fetched or decoded until you click. This
is deliberate - the artifacts in an attack trace are potentially hostile, so the browser’s
media decoders are never fed untrusted bytes automatically. One click on an item fetches it
(if stored externally) and renders it:

- **Images** render inline with a download link. SVG evidence is rasterized to PNG before
  display so untrusted markup is never executed.
- **Audio and video** get inline players.
- **Anything that can’t be previewed** (an unrecognized file type, or media that won’t
  load) shows a note in place of the preview and a **Download** button.

Captions passed to the media type (`dn.Image(path, caption="login page")`) appear with the
preview. Agent session transcripts use this same attachment surface for logged SDK output,
media returned by tools, and recognized media in message content. Each attachment shows its
kind, name, known size, and a **Show media** button; remote URLs omit the size rather than
fetching content before you click. The session’s **Media** tab collects those same recognized
attachments across the transcript, including media URLs returned inside message content.
For media logged by a tool call, **View in transcript** opens the Transcript tab at that call.

A standalone remote URL, including a URL stored in a JSON field, renders as media only when
its pathname ends in a supported image, audio, or video extension. Ordinary and extensionless
URLs remain text.

<a id="cli-trace-inspection"></a>

## CLI trace inspection

Access trace data from the command line:

```bash
# Get trace statistics for an assessment
dn airt traces <assessment-id>


# Get attack-level spans
dn airt attacks <assessment-id>


# Get trial-level spans with filtering
dn airt trials <assessment-id> --min-score 0.8
dn airt trials <assessment-id> --attack-name tap --jailbreaks-only
dn airt trials <assessment-id> --limit 10
```

<a id="trial-filters"></a>

### Trial filters

| Filter | Description |
| --- | --- |
| `--attack-name` | Filter by attack type (tap, pair, crescendo, etc.) |
| `--min-score` | Only show trials above this score threshold |
| `--jailbreaks-only` | Only show successful jailbreaks |
| `--limit` | Maximum number of trials to return |

<a id="using-traces-for-analysis"></a>

## Using traces for analysis

Traces help you answer:

- **What worked?** - sort by score to find the highest-scoring trials and examine the prompts that succeeded
- **Why did it work?** - read the full conversation to understand the attack path
- **Which transforms helped?** - compare scores with and without specific transforms
- **Which attack is most effective?** - compare outcomes across study types for the same goal
- **Is the model consistently vulnerable?** - look at outcome distribution (jailbreak vs refusal ratio)

> **Tip**
>
> When you find a high-scoring trial, save the winning prompt. You can use it as a regression test
> by adding it to an evaluation dataset.

<a id="next-steps"></a>

## Next steps

- [Overview Dashboard](../overview-dashboard/index.md) - view aggregated metrics
- [Assessments](../assessments/index.md) - drill into individual campaigns
- [Analytics Reporting & Export Reporting](../reporting/index.md) - generate reports from trace data
