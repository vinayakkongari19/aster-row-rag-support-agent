import re
from pathlib import Path
from app.models import Chunk

def parse_front_matter(text: str):
    if not text.startswith("---"):
        return {}, text
    parts = text.split("---", 2)
    if len(parts) != 3:
        return {}, text
    metadata = {}
    for line in parts[1].strip().splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        value = value.strip()
        if value.lower() in {"true", "false"}:
            value = value.lower() == "true"
        metadata[key.strip()] = value
    return metadata, parts[2].lstrip()

def load_chunks(kb_dir: Path):
    chunks = []
    for path in sorted(kb_dir.glob("*.md")):
        metadata, body = parse_front_matter(path.read_text(encoding="utf-8"))
        title = str(metadata.get("title", path.name))
        headings = []
        current = []
        current_heading = "Document overview"

        def flush():
            text = "\n".join(current).strip()
            if text:
                chunks.append(Chunk(
                    filename=path.name,
                    title=title,
                    heading=current_heading,
                    text=text,
                    metadata=dict(metadata),
                ))

        for line in body.splitlines():
            match = re.match(r"^(#{1,6})\s+(.*)$", line)
            if match:
                flush()
                current.clear()
                level = len(match.group(1))
                heading = match.group(2).strip()
                headings[:] = headings[:level-1]
                headings.append(heading)
                current_heading = " > ".join(headings)
            else:
                current.append(line)
        flush()
    return chunks
