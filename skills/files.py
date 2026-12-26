"""List, create and read files, restricted to the workspace folder."""
import config
from skills import tool

LIMIT = 10_000  # characters sent to the AI, to stay within free limits
NAME = {"type": "string", "description": "File name inside the workspace, e.g. notes.txt"}


def _safe(name):
    """Resolve a name and reject anything that escapes the workspace."""
    config.WORKSPACE.mkdir(exist_ok=True)
    root = config.WORKSPACE.resolve()
    path = (root / name).resolve()
    if not path.is_relative_to(root):
        raise ValueError("Only files inside the workspace folder are allowed")
    return path


@tool("List the files in the workspace folder.")
def list_files():
    config.WORKSPACE.mkdir(exist_ok=True)
    names = sorted(p.name for p in config.WORKSPACE.iterdir() if p.is_file())
    return ", ".join(names) or "The folder is empty."


@tool(
    "Create a new text file. Existing files are never overwritten.",
    {"name": NAME, "content": {"type": "string"}},
    ["name", "content"],
)
def create_file(name, content):
    path = _safe(name)
    if path.suffix.lower() not in {".txt", ".md", ".csv"}:
        raise ValueError("Only .txt, .md and .csv files can be created")
    with path.open("x", encoding="utf-8") as f:  # "x" fails if it already exists
        f.write(content)
    return f"Created {path.name}."


@tool("Read a text or PDF file, for reading aloud or summarising.", {"name": NAME}, ["name"])
def read_file(name):
    path = _safe(name)
    if path.suffix.lower() == ".pdf":
        from pypdf import PdfReader
        text = "\n".join(page.extract_text() or "" for page in PdfReader(path).pages)
    else:
        text = path.read_text(encoding="utf-8")
    if not text.strip():
        return "No readable text found."
    if len(text) > LIMIT:
        return text[:LIMIT] + "\n[Truncated: only the first part of the file is shown]"
    return text
