# ReAct: reasoning and action with tools

`main.py` is a small **ReAct** agent. ReAct means **Reason + Act**: the model decides what it needs next, calls one tool, reads the tool's result, and then decides again. It repeats until it emits a completion marker:

```text
Finish Action: <answer for the user>
```

The included shopping question demonstrates a two-step task. The agent first looks up the price of an iPhone 15 and then uses a calculator to subtract that price from the user's budget.

## Run the demonstration

From this directory, create a `.env` file with your Groq key:

```env
GROQ_API_KEY=your_groq_api_key
```

Install the project dependencies and run the script:

```bash
uv sync
uv run python main.py
```

If you do not use `uv`, install `python-dotenv` and `groq`, then run `python main.py`.

Typical output follows this sequence (the wording of `Thought` is model-generated):

```text
STEP 1
Thought: I need the price before I can calculate the remaining balance.
Action: get_product_price("iPhone 15")
Observation: 500

STEP 2
Thought: I can now subtract the price from 10000.
Action: calculator("10000 - 500")
Observation: 9500

STEP 3
Finish Action: The iPhone 15 costs 500 rupees, so you will have 9,500 rupees left.
```

## How the project works

The model does not execute Python directly. `main.py` owns the tools and the control loop.

### System flow

```mermaid
flowchart TD
    U[User question] --> M[Groq model]
    M --> R[Thought: decide the next step]
    R --> D{Enough information<br/>to answer?}
    D -- Yes --> F[Finish Action: final answer]
    D -- No --> A[Action: one tool call]
    A --> V{Known tool?}
    V -- get_product_price --> P[get_product_price product]
    V -- calculator --> C[calculator expression]
    V -- No --> NF[Observation: Tool not found]
    P --> O[Observation: real tool result]
    C --> O
    NF --> H[Append model response and observation to messages]
    O --> H
    H --> L{Maximum steps<br/>reached?}
    L -- No --> M
    L -- Yes --> S[Stop with max-steps message]
```

The arrows returning to the model are the ReAct loop: each real observation becomes context for the next decision. The application, not the model, runs the selected tool.

```text
User question
    -> model writes Thought and one Action
    -> Python validates and runs the named tool
    -> Python sends Observation back to the model
    -> model either chooses another Action or writes Finish Action
```

The two tools are deliberately simple:

| Tool | Purpose | Example |
| --- | --- | --- |
| `get_product_price(product)` | Reads a product price from the application's data. | `get_product_price("iPhone 15")` |
| `calculator(expression)` | Performs the arithmetic needed after a tool result. | `calculator("10000 - 500")` |

`run_agent()` keeps a `messages` list. After every action, it appends both the model's response and an `Observation:` containing the real tool result. That history is what lets the next model call reason from verified information rather than inventing a price or arithmetic result. The loop has a `max_steps` limit (five by default), which prevents an agent from running indefinitely if it cannot finish.

## The ReAct format used here

The system prompt requires exactly one action per turn:

```text
Thought: what I need to learn or do next
Action: tool_name("argument")
```

After an `Action`, the model must stop. The Python program then supplies the observation. When no more tools are needed, the model writes `Finish Action:` instead of an action. This separation matters: a model can propose an action, but only the application is allowed to run it and provide the result.

## When to use tool calling

Use tools when an answer depends on information or an operation outside the model's generated knowledge, for example:

- current prices, inventory, weather, schedules, account records, or documents;
- exact arithmetic, database lookup, search, code execution, or file processing;
- actions in another system, such as creating a ticket, sending a message, or making a booking.

For a stable explanation, brainstorming task, or a response based entirely on text the user has supplied, a normal chat completion is often enough. Tools add latency, cost, failure cases, and security considerations, so they should have a clear purpose.

## Why a pretrained or chat-only model is not enough for recent facts

A pretrained model learns from a fixed training dataset. Its internal knowledge can be incomplete, stale, or wrong for events after training. A normal chat model can also only use the text placed in its current conversation context; it does not automatically see your live database, API, or changing business data. Even when a user states a recent fact, long conversations can exceed the available context window, and a model should not be treated as a durable source of truth.

Tool calling solves the access problem: the application fetches the latest authoritative value at the moment it is needed and passes that result back as an observation. ReAct solves the control problem for multi-step work: the model can inspect each observation, decide whether it has enough evidence, and choose the next tool only when necessary. In this demo, the answer is grounded in the price tool's observed value and the calculator's observed result, not in a guessed price.

## Important implementation note

This is an educational example. `calculator()` uses Python's `eval()` for brevity, so do not expose arbitrary user-provided expressions in a real application. Replace it with a restricted arithmetic parser or a dedicated calculator service. Production agents should also use structured tool calls instead of regex parsing, validate tool inputs with schemas, enforce permissions, log actions, set timeouts, and require confirmation before consequential actions.
