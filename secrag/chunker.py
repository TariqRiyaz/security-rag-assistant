"""Step 2: cut the knowledge base into chunks (index cards), one topic each.

Every markdown file is split at its "## " headings. Each chunk keeps metadata:
which file it came from, which section, and which framework it belongs to.
Sections longer than max_words are split again, with a small overlap so no
idea is cut in half at the seam.
"""
import re
from dataclasses import dataclass
from pathlib import Path

FRAMEWORKS = {  # file name -> (short id prefix, framework label)
    "nist-incident-response.md": ("nist", "NIST incident response"),
    "attack-techniques.md": ("attack", "MITRE ATT&CK"),
    "playbooks.md": ("playbooks", "SOC playbook"),
    "iso27001-control-map.md": ("iso", "ISO/IEC 27001:2022"),
}
CODE_RE = re.compile(r"^(T\d{4}(?:\.\d{3})?|\d{1,2}\.\d{1,2})\b")


@dataclass
class Chunk:
    id: str          # e.g. "iso:5.26" or "playbooks:brute-force-successful-logon"
    source: str      # file name
    section: str     # heading text
    framework: str
    text: str


def slugify(heading):
    m = CODE_RE.match(heading)
    if m:
        return m.group(1).lower()
    return re.sub(r"[^a-z0-9]+", "-", heading.lower()).strip("-")


def split_words(text, max_words, overlap):
    words = text.split()
    if len(words) <= max_words:
        return [text]
    parts, start = [], 0
    while start < len(words):
        parts.append(" ".join(words[start:start + max_words]))
        if start + max_words >= len(words):
            break
        start += max_words - overlap
    return parts


def chunk_file(path, max_words=220, overlap=30):
    path = Path(path)
    prefix, framework = FRAMEWORKS.get(path.name, (path.stem, path.stem))
    chunks, heading, lines = [], None, []

    def flush():
        body = " ".join(l.strip() for l in lines if l.strip())
        if heading and body:
            for i, part in enumerate(split_words(body, max_words, overlap)):
                cid = f"{prefix}:{slugify(heading)}" + (f"-{i + 1}" if i else "")
                chunks.append(Chunk(cid, path.name, heading, framework, part))

    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            flush()
            heading, lines = line[3:].strip(), []
        elif heading is not None:
            lines.append(line)
    flush()
    return chunks


def load_knowledge_base(directory, max_words=220, overlap=30):
    chunks = []
    for path in sorted(Path(directory).glob("*.md")):
        chunks.extend(chunk_file(path, max_words, overlap))
    return chunks
