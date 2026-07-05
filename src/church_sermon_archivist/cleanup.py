from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass
from typing import Any


BIBLE_BOOKS = [
    "Genesis",
    "Exodus",
    "Leviticus",
    "Numbers",
    "Deuteronomy",
    "Joshua",
    "Judges",
    "Ruth",
    "1 Samuel",
    "2 Samuel",
    "1 Kings",
    "2 Kings",
    "1 Chronicles",
    "2 Chronicles",
    "Ezra",
    "Nehemiah",
    "Esther",
    "Job",
    "Psalms",
    "Psalm",
    "Proverbs",
    "Ecclesiastes",
    "Song of Solomon",
    "Isaiah",
    "Jeremiah",
    "Lamentations",
    "Ezekiel",
    "Daniel",
    "Hosea",
    "Joel",
    "Amos",
    "Obadiah",
    "Jonah",
    "Micah",
    "Nahum",
    "Habakkuk",
    "Zephaniah",
    "Haggai",
    "Zechariah",
    "Malachi",
    "Matthew",
    "Mark",
    "Luke",
    "John",
    "Acts",
    "Romans",
    "1 Corinthians",
    "2 Corinthians",
    "Galatians",
    "Ephesians",
    "Philippians",
    "Colossians",
    "1 Thessalonians",
    "2 Thessalonians",
    "1 Timothy",
    "2 Timothy",
    "Titus",
    "Philemon",
    "Hebrews",
    "James",
    "1 Peter",
    "2 Peter",
    "1 John",
    "2 John",
    "3 John",
    "Jude",
    "Revelation",
]


@dataclass
class CleanupResult:
    text: str
    notes: list[str]


def _replace_case_insensitive(text: str, preferred: str) -> str:
    if not preferred:
        return text
    pattern = re.compile(rf"\b{re.escape(preferred)}\b", flags=re.IGNORECASE)
    return pattern.sub(preferred, text)


def _sentences(text: str) -> list[str]:
    pieces = re.split(r"(?<=[.!?])\s+", text)
    return [piece.strip() for piece in pieces if piece.strip()]


def local_cleanup(raw_text: str, config: dict[str, Any], profile: dict[str, Any]) -> CleanupResult:
    notes: list[str] = []
    text = raw_text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"\[(music|applause|laughter|silence)\]", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s+", " ", text).strip()

    for term in [*profile.get("glossary", []), *profile.get("learned_terms", [])]:
        before = text
        text = _replace_case_insensitive(text, str(term))
        if text != before:
            notes.append(f"Applied glossary term: {term}")

    for book in BIBLE_BOOKS:
        text = _replace_case_insensitive(text, book)

    church_name = profile.get("church_name") or config.get("church", {}).get("name")
    if church_name:
        text = _replace_case_insensitive(text, church_name)

    paragraph_size = int(config["cleanup"].get("paragraph_sentences", 5))
    sentence_list = _sentences(text)
    paragraphs: list[str] = []
    current: list[str] = []
    transition_re = re.compile(r"^(now|but|so|therefore|finally|today|this morning)\b", re.IGNORECASE)
    for sentence in sentence_list:
        if current and transition_re.search(sentence) and len(current) >= 3:
            paragraphs.append(" ".join(current))
            current = []
        current.append(sentence)
        if len(current) >= paragraph_size:
            paragraphs.append(" ".join(current))
            current = []
    if current:
        paragraphs.append(" ".join(current))

    if not paragraphs and text:
        paragraphs = [text]

    cleaned = "\n\n".join(paragraphs)
    notes.append("Local cleanup preserved spoken-word wording and normalized paragraphs.")
    return CleanupResult(text=cleaned, notes=notes)


def external_cleanup(raw_text: str, config: dict[str, Any]) -> CleanupResult:
    command = str(config["cleanup"].get("external_command", "")).strip()
    if not command:
        raise RuntimeError("cleanup.external_command is empty.")
    completed = subprocess.run(
        command,
        input=raw_text,
        text=True,
        shell=True,
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    notes = ["Cleanup used configured external command.", completed.stderr.strip()]
    return CleanupResult(text=completed.stdout.strip(), notes=[note for note in notes if note])


def cleanup_transcript(raw_text: str, config: dict[str, Any], profile: dict[str, Any]) -> CleanupResult:
    mode = str(config["cleanup"].get("mode", "local-rules"))
    if mode == "external-command":
        return external_cleanup(raw_text, config)
    return local_cleanup(raw_text, config, profile)
