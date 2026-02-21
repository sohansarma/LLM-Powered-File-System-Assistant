"""
llm_file_assistant.py — LLM-Powered File Assistant using Claude + Tool Use

Integrates fs_tools (read_file, list_files, write_file, search_in_file) with
Claude claude-opus-4-6 via the Anthropic API.  Claude autonomously decides which
tools to call based on the user's natural-language query.

Usage:
    python llm_file_assistant.py

Example queries:
    "Read all resumes in the resumes folder"
    "Find resumes mentioning Python experience"
    "Create a summary file for resume_john_doe.txt"
    "List all PDF files in the resumes directory"
"""

import json
import os
import sys
from typing import Any

import anthropic

from fs_tools import list_files, read_file, search_in_file, write_file

# ---------------------------------------------------------------------------
# Tool Schemas  (JSON Schema format required by the Claude Messages API)
# ---------------------------------------------------------------------------

TOOLS: list[dict] = [
    {
        "name": "read_file",
        "description": (
            "Read a resume or any text-based file (TXT, PDF, DOCX) and return its "
            "full text content together with file metadata such as size and last-modified date."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "filepath": {
                    "type": "string",
                    "description": "Absolute or relative path to the file to read.",
                }
            },
            "required": ["filepath"],
        },
    },
    {
        "name": "list_files",
        "description": (
            "List all files inside a directory. Optionally filter by file extension "
            "(e.g. '.pdf', '.txt', '.docx'). Returns name, path, size, and modified date "
            "for each matching file."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "directory": {
                    "type": "string",
                    "description": "Path to the directory to scan.",
                },
                "extension": {
                    "type": "string",
                    "description": (
                        "Optional file extension filter such as '.pdf' or '.txt'. "
                        "Omit to return all file types."
                    ),
                },
            },
            "required": ["directory"],
        },
    },
    {
        "name": "write_file",
        "description": (
            "Write text content to a file at the given path. Parent directories are "
            "created automatically if they do not exist. Use this to save summaries, "
            "reports, or any generated content."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "filepath": {
                    "type": "string",
                    "description": "Destination file path (e.g. 'output/summary_john.txt').",
                },
                "content": {
                    "type": "string",
                    "description": "The text content to write into the file.",
                },
            },
            "required": ["filepath", "content"],
        },
    },
    {
        "name": "search_in_file",
        "description": (
            "Search for a keyword inside a single file (case-insensitive). Returns "
            "every occurrence together with surrounding context so you can understand "
            "how the keyword is used. Supports TXT, PDF, and DOCX files."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "filepath": {
                    "type": "string",
                    "description": "Path to the file to search.",
                },
                "keyword": {
                    "type": "string",
                    "description": "The search term (case-insensitive).",
                },
                "context_chars": {
                    "type": "integer",
                    "description": (
                        "Number of characters of surrounding text to include "
                        "around each match. Default is 100."
                    ),
                },
            },
            "required": ["filepath", "keyword"],
        },
    },
]

# ---------------------------------------------------------------------------
# Tool dispatcher
# ---------------------------------------------------------------------------

def _dispatch_tool(name: str, tool_input: dict) -> Any:
    """
    Execute the named fs_tool with the given inputs and return a JSON-serialisable result.
    """
    if name == "read_file":
        return read_file(**tool_input)
    if name == "list_files":
        return list_files(**tool_input)
    if name == "write_file":
        return write_file(**tool_input)
    if name == "search_in_file":
        return search_in_file(**tool_input)
    raise ValueError(f"Unknown tool: {name}")


# ---------------------------------------------------------------------------
# Agentic loop
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = """You are a helpful resume file assistant. You have access to
four file-system tools:

  • read_file      — read a file (TXT, PDF, DOCX) and extract its text
  • list_files     — list files in a directory, optionally filtered by type
  • write_file     — write text content to a file
  • search_in_file — search for keywords inside a file with context

When the user asks about resumes or files, use the appropriate tools
to fulfil the request. Be concise and helpful in your final answers.
Default resume directory: resumes/
"""


def run_query(query: str, client: anthropic.Anthropic, verbose: bool = False) -> str:
    """
    Send a user query to Claude and execute any tool calls it makes.

    Returns the final text response from Claude.
    """
    messages: list[dict] = [{"role": "user", "content": query}]

    while True:
        # Stream to avoid timeout on large responses; collect via get_final_message()
        with client.messages.stream(
            model="claude-opus-4-6",
            max_tokens=4096,
            thinking={"type": "adaptive"},
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        ) as stream:
            response = stream.get_final_message()

        if verbose:
            print(f"\n[DEBUG] stop_reason={response.stop_reason}", file=sys.stderr)

        # Collect any tool-use blocks
        tool_use_blocks = [b for b in response.content if b.type == "tool_use"]

        # No tools called — Claude is done
        if response.stop_reason == "end_turn" and not tool_use_blocks:
            text_parts = [
                b.text for b in response.content if hasattr(b, "text")
            ]
            return "\n".join(text_parts).strip()

        # Append full assistant turn (preserves tool_use blocks required by API)
        messages.append({"role": "assistant", "content": response.content})

        # Execute each tool and collect results
        tool_results = []
        for block in tool_use_blocks:
            if verbose:
                print(
                    f"[DEBUG] Calling tool '{block.name}' with {json.dumps(block.input, indent=2)}",
                    file=sys.stderr,
                )
            try:
                result = _dispatch_tool(block.name, block.input)
                result_str = json.dumps(result, ensure_ascii=False, indent=2)
                is_error = False
            except Exception as exc:
                result_str = json.dumps({"error": str(exc)})
                is_error = True

            if verbose:
                preview = result_str[:300] + ("..." if len(result_str) > 300 else "")
                print(f"[DEBUG] Tool result: {preview}", file=sys.stderr)

            tool_results.append(
                {
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": result_str,
                    "is_error": is_error,
                }
            )

        # Feed results back to Claude
        messages.append({"role": "user", "content": tool_results})


# ---------------------------------------------------------------------------
# Interactive CLI
# ---------------------------------------------------------------------------

BANNER = """
╔══════════════════════════════════════════════════════╗
║         Resume File Assistant  (Claude Opus 4.6)     ║
║  Type your query, or 'quit' / 'exit' to leave.       ║
║  Prefix with 'v:' to enable verbose tool debug logs. ║
╚══════════════════════════════════════════════════════╝

Example queries:
  • Read all resumes in the resumes folder
  • Find resumes mentioning Python experience
  • Create a summary file for resume_john_doe.txt
  • List all PDF files in the resumes directory
  • Search for 'machine learning' in resume_jane_smith.txt
"""


def main() -> None:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        sys.exit(
            "Error: ANTHROPIC_API_KEY environment variable is not set.\n"
            "Export it before running:  export ANTHROPIC_API_KEY=sk-ant-..."
        )

    client = anthropic.Anthropic(api_key=api_key)
    print(BANNER)

    while True:
        try:
            raw = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not raw:
            continue
        if raw.lower() in {"quit", "exit", "q"}:
            print("Goodbye!")
            break

        verbose = False
        if raw.lower().startswith("v:"):
            verbose = True
            raw = raw[2:].strip()

        print("\nAssistant: ", end="", flush=True)
        try:
            answer = run_query(raw, client, verbose=verbose)
            print(answer)
        except anthropic.AuthenticationError:
            print("Authentication failed — check your ANTHROPIC_API_KEY.")
        except anthropic.RateLimitError:
            print("Rate limited by the API. Please wait a moment and retry.")
        except anthropic.APIError as exc:
            print(f"API error ({exc.status_code}): {exc.message}")
        except Exception as exc:
            print(f"Unexpected error: {exc}")
        print()


if __name__ == "__main__":
    main()
