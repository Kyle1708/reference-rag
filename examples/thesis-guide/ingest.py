from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Chunk:
    id: str
    source: str
    heading: str
    text: str
    pages: tuple[int, ...] = ()
    uri: str = ""

    @property
    def searchable(self) -> str:
        return f"{self.heading}\n{self.text}"


def windows(text: str, size: int = 240, overlap: int = 40) -> list[str]:
    if not 0 <= overlap < size:
        raise ValueError("需要 0 <= overlap < size")
    parts = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
        parts.append(text[start:end])
        if end == len(text):
            break
        start = end - overlap
    return parts


def sections(path: Path) -> list[tuple[str, str]]:
    heading = path.stem
    lines = []
    result = []
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if line.startswith(("# ", "## ")):
            if body := "\n".join(lines).strip():
                result.append((heading, body))
            heading = line.split(" ", 1)[1].strip()
            lines = []
        else:
            lines.append(line)
    if body := "\n".join(lines).strip():
        result.append((heading, body))
    return result


def load_chunks(folder: Path = ROOT / "资料") -> list[Chunk]:
    chunks = []
    for path in sorted(folder.glob("*.md")):
        for section_no, (heading, body) in enumerate(sections(path), 1):
            for part_no, text in enumerate(windows(body), 1):
                key = f"{path.stem}.{section_no}.{part_no}"
                chunks.append(Chunk(key, path.name, heading, text))
    if not chunks:
        raise ValueError(f"{folder} 没有可用的 Markdown 正文")
    return chunks
