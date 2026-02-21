# Resume File Assistant

An LLM-powered file assistant that uses Claude (claude-opus-4-6) with tool use to read, search, and summarize resume files. Built with four core file-system tools and an agentic loop that lets Claude autonomously decide which tools to invoke based on natural-language queries.

---

## Project Structure

```
resume_assistant/
├── fs_tools.py              # Core file-system tools (Part A)
├── llm_file_assistant.py    # LLM integration and CLI (Part B)
├── requirements.txt         # Python dependencies
├── create_sample_data.py    # Script to generate sample resume files
└── resumes/                 # Sample resume files
    ├── resume_john_doe.txt
    ├── resume_jane_smith.txt
    ├── resume_alex_johnson.txt
    ├── resume_priya_patel.txt
    ├── resume_marcus_chen.txt
    ├── resume_sofia_rodriguez.txt
    ├── resume_liam_oconnor.txt
    └── resume_aisha_williams.txt
```

---

## Setup

### 1. Prerequisites

- Python 3.10 or later
- An [Anthropic API key](https://console.anthropic.com/)

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Set your API key

```bash
export ANTHROPIC_API_KEY=sk-ant-...
```

---

## Usage

### Run the interactive assistant

```bash
python llm_file_assistant.py
```

You will see a prompt where you can type natural-language queries:

```
You: Read all resumes in the resumes folder
You: Find resumes mentioning Python experience
You: Create a summary file for resume_john_doe.txt
You: List all PDF files in the resumes directory
You: Search for 'machine learning' in resume_jane_smith.txt
```

### Verbose / debug mode

Prefix any query with `v:` to print tool calls and results to stderr:

```
You: v: Find resumes mentioning Go experience
```

### Exit

Type `quit`, `exit`, or press `Ctrl+C`.

---

## Tools (fs_tools.py)

| Tool | Signature | Description |
|---|---|---|
| `read_file` | `(filepath) → dict` | Reads TXT, PDF, or DOCX; returns text content and metadata |
| `list_files` | `(directory, extension?) → list` | Lists files, optionally filtered by extension |
| `write_file` | `(filepath, content) → dict` | Writes text to a file; creates parent directories as needed |
| `search_in_file` | `(filepath, keyword) → dict` | Case-insensitive keyword search with surrounding context |

Each tool returns a structured dict with a `success` flag and an `error` field on failure.

---

## How It Works

1. The user types a query in the CLI.
2. The query is sent to Claude claude-opus-4-6 along with the four tool schemas.
3. Claude decides which tool(s) to call and with what arguments.
4. The assistant executes the tool(s) locally and returns the results to Claude.
5. Steps 3–4 repeat until Claude has enough information to give a final answer.
6. The final text response is printed to the terminal.

---

## Dependencies

| Package | Purpose |
|---|---|
| `anthropic` | Claude API client and streaming |
| `pypdf` | Extract text from PDF files |
| `python-docx` | Read and write DOCX files |
| `reportlab` | Generate PDF sample resumes |

---

## Generating Additional Sample Data

```bash
python create_sample_data.py
```

This recreates the dummy resume files in the `resumes/` directory.
