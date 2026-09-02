# Prompt Engineering: Support-Issue Classification

`main.py` demonstrates a structured prompt for classifying a NIC ASIA Bank customer complaint. It sends the complaint to a Groq-hosted model and prints exactly one category:

- `Transaction`
- `Technical`
- `Account`
- `OTHER` (for complaints outside those categories)

For example, the included complaint about resetting an ATM PIN should be classified as `Account`.

## Running the example

Install the required packages and provide a Groq API key in a `.env` file:

```env
GROQ_API_KEY=your_groq_api_key
```

Then run:

```bash
python main.py
```

You can also import `main` and pass any complaint string:

```python
from main import main

main("My transfer was deducted but the recipient has not received it.")
```

## Anatomy of the prompt

The prompt in `main.py` is deliberately split into clear sections. This makes its instructions easier for a model to follow and easier for a developer to maintain.

| Section | Purpose | How it is used here |
| --- | --- | --- |
| `#ROLE` | Gives the model relevant context and a working perspective. | Establishes the model as a NIC ASIA Bank customer-support assistant. |
| `#TASK` | States the single job to complete. | Classify the customer's issue. |
| `#CONSTRAINTS` | Limits acceptable decisions and reduces vague answers. | Restricts normal classifications to `Transaction`, `Technical`, or `Account`. |
| `#OUTPUT FORMAT` | Makes responses predictable for code to consume. | Requires a one-word category only; no explanation. |
| `#EXAMPLE` | Demonstrates the expected input-to-output mapping. | Shows an ATM cash-not-dispensed complaint mapped to `Transaction`. |
| `#FALLBACK` | Defines what to do when the normal choices do not apply. | Returns `OTHER` for unrelated complaints. |

The user's complaint is placed after these instructions, so the model receives the rules before the data it must classify.

## What a good classification prompt looks like

A reliable prompt is specific about the task, closed over the allowed outputs, and explicit about edge cases:

```text
# ROLE
You are a customer-support issue classifier for NIC ASIA Bank.

# TASK
Classify the user's complaint.

# CONSTRAINTS
Choose exactly one label: Transaction, Technical, Account, or OTHER.

# OUTPUT FORMAT
Return only the label. Do not add punctuation or an explanation.

# EXAMPLE
Complaint: The ATM deducted money but did not dispense cash.
Label: Transaction

# FALLBACK
Use OTHER when the complaint does not fit any listed category.

Complaint: {issue}
Label:
```

This form removes an ambiguity in the current code: `OTHER` is allowed by the fallback, so it should also be listed among the permitted labels. It also uses one label name consistently in the example and requested output.

## Zero-shot, one-shot, and few-shot prompting

The example in `main.py` uses **one-shot prompting**: it supplies one labeled example before asking the model to classify the real complaint.

| Approach | Purpose | Example |
| --- | --- | --- |
| Zero-shot | Use when the categories are simple and the instructions are sufficient. It is shorter and cheaper. | `Complaint: {issue}\nLabel:` with no examples. |
| One-shot | Use when one representative example clarifies the expected decision or output style. This is the approach in `main.py`. | ATM deducted cash but did not dispense it -> `Transaction`. |
| Few-shot | Use when category boundaries are subtle or common cases are easily confused. Include several diverse, labeled examples. | Transfer missing -> `Transaction`; app login failure -> `Technical`; PIN reset -> `Account`. |

A few-shot variant could be written as:

```text
# EXAMPLES
Complaint: My transfer was deducted but the recipient did not receive it.
Label: Transaction

Complaint: The mobile-banking app crashes when I sign in.
Label: Technical

Complaint: I need to reset my ATM PIN.
Label: Account
```

Examples should be realistic, representative, and formatted exactly like the desired response. They should clarify difficult boundaries rather than repeat nearly identical cases.

## Why the fallback matters

Without a fallback, a model may force an unrelated request into the closest category. `OTHER` provides a safe, explicit result for out-of-scope messages such as a question about branch locations or a non-banking topic. Application code can then route `OTHER` items for a different workflow or human review.

## Practical prompt-engineering checklist

- Assign a role that provides useful domain context.
- State one clear task.
- Enumerate every valid output, including the fallback label.
- Require a machine-friendly output format when code consumes the response.
- Start zero-shot; add one-shot or few-shot examples only when they improve classification quality.
- Test ambiguous and unrelated complaints, not just obvious examples.
