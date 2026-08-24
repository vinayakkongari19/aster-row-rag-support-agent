from dataclasses import dataclass
from typing import Any

@dataclass
class Chunk:
    filename: str
    title: str
    heading: str
    text: str
    metadata: dict[str, Any]

@dataclass
class RetrievalResult:
    chunk: Chunk
    score: float
