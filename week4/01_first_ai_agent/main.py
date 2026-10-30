import ast
import json
import math
import operator
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from groq import Groq
from tavily import TavilyClient


PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

MODEL = "openai/gpt-oss-120b"
SYSTEM_PROMPT = """
You are a helpful assistant with access to exactly two tools:
- calculator(expression): evaluate a mathematical expression.
- web_search(query): search the web for current or factual information.

Choose the one tool that best answers the user's request. Use calculator for
arithmetic and web_search for questions requiring information from the web.
Do not invent tool results. After the tool responds, answer the user clearly
using that result. Do not call another tool.
"""

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Evaluate a basic arithmetic expression.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "Arithmetic using numbers and +, -, *, /, //, %, and **.",
                    }
                },
                "required": ["expression"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": "Search the web for current or factual information.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "A concise web search query.",
                    }
                },
                "required": ["query"],
                "additionalProperties": False,
            },
        },
    },
]

_BINARY_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
_UNARY_OPERATORS = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def _evaluate_expression(node: ast.AST) -> int | float:
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        value = node.value
    elif isinstance(node, ast.BinOp) and type(node.op) in _BINARY_OPERATORS:
        left = _evaluate_expression(node.left)
        right = _evaluate_expression(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > 1000:
            raise ValueError("Exponent magnitude must not exceed 1000.")
        value = _BINARY_OPERATORS[type(node.op)](left, right)
    elif isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPERATORS:
        value = _UNARY_OPERATORS[type(node.op)](_evaluate_expression(node.operand))
    else:
        raise ValueError("Expression contains an unsupported operation.")

    if isinstance(value, complex) or (
        isinstance(value, float) and not math.isfinite(value)
    ):
        raise ValueError("Expression result must be a finite real number.")
    if isinstance(value, int) and value.bit_length() > 4096:
        raise ValueError("Integer result is too large.")
    return value


def calculator(expression: str) -> int | float:
    """Evaluate basic arithmetic without executing arbitrary Python code."""
    if len(expression) > 200:
        raise ValueError("Expression is too long.")

    parsed = ast.parse(expression, mode="eval")
    if sum(1 for _ in ast.walk(parsed)) > 100:
        raise ValueError("Expression is too complex.")
    return _evaluate_expression(parsed.body)


def web_search(query: str) -> str:
    """Search the web with Tavily and return its results as JSON."""
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        raise ValueError("TAVILY_API_KEY is missing from the project .env file.")

    results = TavilyClient(api_key=api_key).search(query=query, max_results=5)
    return json.dumps(results, ensure_ascii=False)


def _run_tool(name: str, arguments_json: str) -> str:
    arguments: Any = json.loads(arguments_json)
    if not isinstance(arguments, dict):
        raise ValueError("Tool arguments must be a JSON object.")

    if name == "calculator":
        expression = arguments.get("expression")
        if not isinstance(expression, str) or not expression.strip():
            raise ValueError("calculator requires a non-empty expression.")
        return str(calculator(expression))

    if name == "web_search":
        query = arguments.get("query")
        if not isinstance(query, str) or not query.strip():
            raise ValueError("web_search requires a non-empty query.")
        return web_search(query)

    raise ValueError(f"Model requested an unsupported tool: {name}")


def run_agent(question: str) -> str:
    """Let the model choose one tool, then use its result to answer."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY is missing from the project .env file.")

    client = Groq(api_key=api_key)
    messages: list[dict[str, Any]] = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": question},
    ]

    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        tools=TOOLS,
        tool_choice="required",
        parallel_tool_calls=False,
        temperature=0,
    )
    assistant_message = response.choices[0].message
    tool_calls = assistant_message.tool_calls or []
    if len(tool_calls) != 1:
        raise RuntimeError(f"Expected exactly one tool call; received {len(tool_calls)}.")

    tool_call = tool_calls[0]
    try:
        tool_result = _run_tool(
            tool_call.function.name,
            tool_call.function.arguments,
        )
    except (ValueError, SyntaxError, ZeroDivisionError, OverflowError) as error:
        tool_result = f"Tool error: {error}"
    messages.extend(
        [
            {
                "role": "assistant",
                "content": assistant_message.content,
                "tool_calls": [
                    {
                        "id": tool_call.id,
                        "type": "function",
                        "function": {
                            "name": tool_call.function.name,
                            "arguments": tool_call.function.arguments,
                        },
                    }
                ],
            },
            {
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": tool_result,
            },
        ]
    )

    final_response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        tools=TOOLS,
        tool_choice="none",
        temperature=0,
    )
    answer = final_response.choices[0].message.content
    if not answer:
        raise RuntimeError("The model returned an empty final response.")
    return answer


def main() -> None:
    print("Math and web-search agent. Type 'exit' to quit.")
    while True:
        question = input("\nYou: ").strip()
        if question.lower() in {"exit", "quit"}:
            break
        if not question:
            continue
        print(f"\nAssistant: {run_agent(question)}")


if __name__ == "__main__":
    main()
