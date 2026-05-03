import math
import re
from collections import Counter

SECTION_NAMES = ["abstract", "introduction", "literature review", "method", "methodology", "results", "discussion", "conclusion", "references"]

def _sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if len(s.strip()) > 20]

def heuristic_ai_detection(text: str) -> dict:
    sents = _sentences(text)
    words = re.findall(r"[A-Za-z']+", text.lower())
    total_words = max(len(words), 1)
    avg_sent_len = total_words / max(len(sents), 1)
    common = Counter(words).most_common(30)
    repetition = sum(c for _, c in common[:10]) / total_words
    transition_words = len(re.findall(r"\b(furthermore|moreover|therefore|however|additionally|consequently|notably|overall|in conclusion)\b", text.lower()))
    transition_density = transition_words / max(len(sents), 1)
    very_uniform = 1 if 16 <= avg_sent_len <= 28 else 0
    score = 25 + (repetition * 100) + (transition_density * 35) + (very_uniform * 18)
    score = max(0, min(100, round(score, 1)))
    label = "Likely AI-assisted" if score >= 65 else "Mixed / needs review" if score >= 40 else "Likely human-written"
    return {
        "ai_likelihood": score,
        "label": label,
        "sentence_count": len(sents),
        "word_count": total_words,
        "signals": {
            "average_sentence_length": round(avg_sent_len, 1),
            "repetition_ratio": round(repetition, 3),
            "transition_density": round(transition_density, 3),
        },
        "disclaimer": "This is a transparent heuristic, not a guaranteed AI detector.",
    }

def local_quality_snapshot(text: str) -> dict:
    lower = text.lower()
    sections_found = [s for s in SECTION_NAMES if s in lower]
    refs = len(re.findall(r"\b(19|20)\d{2}\b", text)) + len(re.findall(r"\bet al\.\b", lower))
    words = re.findall(r"\w+", text)
    word_count = len(words)
    section_score = min(100, round(len(set(sections_found)) / 7 * 100))
    citation_score = min(100, refs * 6)
    length_score = min(100, round(math.log(max(word_count, 10), 1.08) - 35))
    return {
        "word_count": word_count,
        "sections_found": sorted(set(sections_found)),
        "section_score": section_score,
        "citation_signal": citation_score,
        "length_signal": max(0, length_score),
    }
