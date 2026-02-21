"""
fs_tools.py — Core File System Tools for Resume Processing

Provides four tools:
  - read_file       : Read PDF, TXT, or DOCX files and extract text
  - list_files      : List files in a directory (optionally filtered by extension)
  - write_file      : Write text content to a file (creates dirs as needed)
  - search_in_file  : Case-insensitive keyword search with surrounding context
"""

import os
import datetime
from pathlib import Path
from typing import Optional


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _extract_txt(filepath: str) -> str:
    with open(filepath, "r", encoding="utf-8", errors="replace") as fh:
        return fh.read()


def _extract_pdf(filepath: str) -> str:
    try:
        import pypdf
    except ImportError:
        raise ImportError(
            "pypdf is required to read PDF files. Install it with: pip install pypdf"
        )
    text_parts = []
    with open(filepath, "rb") as fh:
        reader = pypdf.PdfReader(fh)
        for page in reader.pages:
            page_text = page.extract_text() or ""
            text_parts.append(page_text)
    return "\n".join(text_parts)


def _extract_docx(filepath: str) -> str:
    try:
        import docx
    except ImportError:
        raise ImportError(
            "python-docx is required to read DOCX files. Install it with: pip install python-docx"
        )
    doc = docx.Document(filepath)
    paragraphs = [para.text for para in doc.paragraphs]
    return "\n".join(paragraphs)


# ---------------------------------------------------------------------------
# Tool 1 — read_file
# ---------------------------------------------------------------------------

def read_file(filepath: str) -> dict:
    """
    Read a resume file and extract its text content.

    Supported formats: .txt, .pdf, .docx

    Args:
        filepath: Absolute or relative path to the file.

    Returns:
        {
            "success": bool,
            "filepath": str,
            "content": str,          # extracted text (empty on failure)
            "metadata": {
                "filename": str,
                "extension": str,
                "size_bytes": int,
                "modified": str       # ISO-8601 timestamp
            },
            "error": str | None       # present only on failure
        }
    """
    path = Path(filepath)

    if not path.exists():
        return {
            "success": False,
            "filepath": str(filepath),
            "content": "",
            "metadata": {},
            "error": f"File not found: {filepath}",
        }

    if not path.is_file():
        return {
            "success": False,
            "filepath": str(filepath),
            "content": "",
            "metadata": {},
            "error": f"Path is not a file: {filepath}",
        }

    ext = path.suffix.lower()
    stat = path.stat()
    metadata = {
        "filename": path.name,
        "extension": ext,
        "size_bytes": stat.st_size,
        "modified": datetime.datetime.fromtimestamp(stat.st_mtime).isoformat(),
    }

    try:
        if ext == ".txt":
            content = _extract_txt(str(path))
        elif ext == ".pdf":
            content = _extract_pdf(str(path))
        elif ext == ".docx":
            content = _extract_docx(str(path))
        else:
            return {
                "success": False,
                "filepath": str(filepath),
                "content": "",
                "metadata": metadata,
                "error": f"Unsupported file type '{ext}'. Supported: .txt, .pdf, .docx",
            }
    except Exception as exc:
        return {
            "success": False,
            "filepath": str(filepath),
            "content": "",
            "metadata": metadata,
            "error": str(exc),
        }

    return {
        "success": True,
        "filepath": str(path.resolve()),
        "content": content,
        "metadata": metadata,
        "error": None,
    }


# ---------------------------------------------------------------------------
# Tool 2 — list_files
# ---------------------------------------------------------------------------

def list_files(directory: str, extension: Optional[str] = None) -> list:
    """
    List files in a directory, optionally filtered by extension.

    Args:
        directory : Path to the directory to scan.
        extension : Optional filter (e.g. '.pdf', '.txt', '.docx').
                    Case-insensitive. Pass None to list all files.

    Returns:
        List of dicts, each containing:
        {
            "name": str,
            "filepath": str,
            "extension": str,
            "size_bytes": int,
            "modified": str    # ISO-8601 timestamp
        }
        Returns an empty list (not an error dict) when the directory is
        empty or no files match. Raises ValueError for missing directories.
    """
    dir_path = Path(directory)

    if not dir_path.exists():
        raise ValueError(f"Directory not found: {directory}")
    if not dir_path.is_dir():
        raise ValueError(f"Path is not a directory: {directory}")

    norm_ext = extension.lower() if extension else None
    if norm_ext and not norm_ext.startswith("."):
        norm_ext = f".{norm_ext}"

    results = []
    for entry in sorted(dir_path.iterdir()):
        if not entry.is_file():
            continue
        if norm_ext and entry.suffix.lower() != norm_ext:
            continue
        stat = entry.stat()
        results.append(
            {
                "name": entry.name,
                "filepath": str(entry.resolve()),
                "extension": entry.suffix.lower(),
                "size_bytes": stat.st_size,
                "modified": datetime.datetime.fromtimestamp(
                    stat.st_mtime
                ).isoformat(),
            }
        )

    return results


# ---------------------------------------------------------------------------
# Tool 3 — write_file
# ---------------------------------------------------------------------------

def write_file(filepath: str, content: str) -> dict:
    """
    Write text content to a file, creating parent directories if needed.

    Args:
        filepath: Destination path (absolute or relative).
        content : Text content to write (UTF-8).

    Returns:
        {
            "success": bool,
            "filepath": str,
            "bytes_written": int,
            "created_dirs": bool,   # True if new directories were created
            "error": str | None
        }
    """
    path = Path(filepath)

    created_dirs = False
    try:
        if not path.parent.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            created_dirs = True

        encoded = content.encode("utf-8")
        path.write_bytes(encoded)

        return {
            "success": True,
            "filepath": str(path.resolve()),
            "bytes_written": len(encoded),
            "created_dirs": created_dirs,
            "error": None,
        }
    except Exception as exc:
        return {
            "success": False,
            "filepath": str(filepath),
            "bytes_written": 0,
            "created_dirs": created_dirs,
            "error": str(exc),
        }


# ---------------------------------------------------------------------------
# Tool 4 — search_in_file
# ---------------------------------------------------------------------------

def search_in_file(filepath: str, keyword: str, context_chars: int = 100) -> dict:
    """
    Search for a keyword inside a file (case-insensitive).

    Reads the file via read_file(), then searches the extracted text.

    Args:
        filepath     : Path to the file to search.
        keyword      : Search term (case-insensitive).
        context_chars: Number of characters to include before/after each match
                       as surrounding context. Default: 100.

    Returns:
        {
            "success": bool,
            "filepath": str,
            "keyword": str,
            "match_count": int,
            "matches": [
                {
                    "position": int,       # character offset in the full text
                    "match": str,          # the exact matched text
                    "context": str         # surrounding text snippet
                },
                ...
            ],
            "error": str | None
        }
    """
    read_result = read_file(filepath)
    if not read_result["success"]:
        return {
            "success": False,
            "filepath": str(filepath),
            "keyword": keyword,
            "match_count": 0,
            "matches": [],
            "error": read_result["error"],
        }

    text = read_result["content"]
    text_lower = text.lower()
    keyword_lower = keyword.lower()
    kw_len = len(keyword_lower)

    matches = []
    start = 0
    while True:
        pos = text_lower.find(keyword_lower, start)
        if pos == -1:
            break
        ctx_start = max(0, pos - context_chars)
        ctx_end = min(len(text), pos + kw_len + context_chars)
        matches.append(
            {
                "position": pos,
                "match": text[pos : pos + kw_len],
                "context": text[ctx_start:ctx_end],
            }
        )
        start = pos + kw_len  # advance past current match

    return {
        "success": True,
        "filepath": str(Path(filepath).resolve()),
        "keyword": keyword,
        "match_count": len(matches),
        "matches": matches,
        "error": None,
    }
