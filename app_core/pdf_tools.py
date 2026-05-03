from pathlib import Path
from pypdf import PdfReader

def extract_pdf_text(path: Path, max_chars: int = 120000) -> tuple[str, int]:
    reader = PdfReader(str(path))
    pages_text = []
    for page in reader.pages:
        try:
            pages_text.append(page.extract_text() or "")
        except Exception:
            pages_text.append("")
    text = "\n\n".join(pages_text).strip()
    return text[:max_chars], len(reader.pages)

def compact_paper_context(text: str, max_chars: int = 45000) -> str:
    text = "\n".join(line.strip() for line in text.splitlines() if line.strip())
    if len(text) <= max_chars:
        return text
    first = text[: max_chars // 3]
    last = text[- max_chars // 3:]
    lower = text.lower()
    parts = [first]
    for key in ["method", "methodology", "results", "discussion", "limitation", "conclusion", "future work"]:
        idx = lower.find(key)
        if idx != -1:
            parts.append(text[idx: idx + 5000])
    parts.append(last)
    joined = "\n\n---\n\n".join(parts)
    return joined[:max_chars]
