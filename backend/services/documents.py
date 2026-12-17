import re
from pathlib import Path

from backend.core.errors import LabError
from backend.schemas import Chunk


def sections(markdown: str):
    """Yield the document title, section heading, and searchable body lines."""
    title, heading = "", ""
    lines: list[str] = []
    fenced = False
    for line in markdown.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        match = None if fenced else re.match(r"^(#{1,6})\s+(.+?)\s*$", line)
        if match:
            if lines and heading.casefold() != "references":
                yield title, heading, lines
            heading = match[2]
            if match[1] == "#":
                title = heading
            lines = []
        else:
            if not fenced:
                line = re.sub(r"\[([^\]]+)\]\(https?://[^)]+\)", r"\1", line)
                line = line.replace("`", "")
            lines.append(line)
    if lines and heading.casefold() != "references":
        yield title, heading, lines


def load_chunks(directory: Path, size: int, overlap: int) -> list[Chunk]:
    chunks = []
    try:
        paths = sorted(directory.glob("*.md"))
        for path in paths:
            count = 0
            for title, heading, lines in sections(path.read_text(encoding="utf-8-sig")):
                words = " ".join(lines).split()
                for start in range(0, len(words), size - overlap):
                    count += 1
                    chunks.append(Chunk(
                        chunk_id=f"{path.stem}#{count}", document_id=path.stem,
                        title=title or path.stem, section=heading or title or path.stem,
                        path=f"data/documents/{path.name}", text=" ".join(words[start:start + size]),
                    ))
                    if start + size >= len(words):
                        break
    except (OSError, UnicodeError) as exc:
        raise LabError("Could not read the corpus. Check the Markdown files and UTF-8 encoding.") from exc
    if not chunks:
        raise LabError("No searchable Markdown content was found in data/documents.")
    return chunks
