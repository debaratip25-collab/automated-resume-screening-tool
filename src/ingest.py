from __future__ import annotations
from pathlib import Path
import re

from docx import Document
from pdfminer.high_level import extract_text as pdf_extract_text

WHITESPACE_RE = re.compile(r"\s+")

def normalize_text(text: str) -> str:
    text = text.replace("\x00", " ")
    text = WHITESPACE_RE.sub(" ", text)
    return text.strip()

def read_text(path: str) -> str:
    p = Path(path)
    suf = p.suffix.lower()

    if suf == ".pdf":
        txt = pdf_extract_text(str(p))
    elif suf == ".docx":
        doc = Document(str(p))
        txt = "\n".join([para.text for para in doc.paragraphs])
    else:
        txt = p.read_text(encoding="utf-8", errors="ignore")

    return normalize_text(txt)