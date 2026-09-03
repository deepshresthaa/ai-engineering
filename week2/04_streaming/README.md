# Streaming LLM Responses

Streaming means displaying an LLM response as the model generates it, instead of waiting for the complete response before showing anything to the user.

Rather than this:

```text
User sends request -> model generates the full answer -> application displays it
```

the application can stream:

```text
User sends request -> model generates a chunk -> application displays the chunk
                              -> model generates next chunk -> application displays it
```

## Why stream responses?

Streaming improves the human experience. Even when the model needs the same amount of time to produce the full answer, the reader sees progress immediately. This lowers the perceived wait time and makes the system feel faster, more responsive, and interactive.

It is especially useful for chat interfaces, long explanations, generated code, and any response a person is waiting to read.

## `stream=True` vs. `stream=False`

The right choice depends on who consumes the output.

| Consumer of the response | Recommended setting | Reason |
| --- | --- | --- |
| Human reader | `stream=True` | Show content as it is generated to provide immediate feedback and improve interactivity. |
| Another program, agent, or tool | `stream=False` | The next step usually needs the complete response before it can reliably parse or use it. |

Tools commonly expect a complete payload, often in a structured format such as JSON. Sending partial JSON or an incomplete tool result can cause parsing errors or give the tool insufficient context. For this reason, wait for the full response when it will be passed directly to a machine or tool.

## Practical guidance

- Use `stream=True` when the final output is primarily meant for a person.
- Use `stream=False` when the response will be passed to a tool, stored as structured data, or used as input to another automated step.
- A workflow can use both: wait for complete structured results in internal tool calls, then stream the final user-facing explanation.

Streaming changes how quickly users see output; it does not make the model generate the entire answer faster. Its main benefit is better perceived performance and a more natural interactive experience.
