#!/usr/bin/env python3
"""Report language: English is what the rules compute with and what JSON holds; Japanese is what the reader sees.

Three ways a string becomes Japanese, each written once:
- L(en, ja)  a sentence built in code, both versions side by side where it is built
- T(text)    a fixed text (title, option, concern, label) looked up by its English in examples/ja.json
- V(value)   a value inside a sentence: yes/no, missing, lists and known words; the case's own text stays as written
Logic never compares translated text: option names, verdicts and ratings stay English until they are printed.
A text without a translation is printed in English, never dropped. Standard library only. See references/language.md.
"""
from __future__ import annotations

import json
import re
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path

CATALOGUE = Path(__file__).resolve().parent.parent / "examples" / "ja.json"
_lang = "en"


@contextmanager
def using(lang: str):
    """Write in this language inside the block (German: persona titles only, the rest in English)."""
    global _lang
    before, _lang = _lang, lang
    try:
        yield
    finally:
        _lang = before


def japanese() -> bool:
    return _lang == "ja"


@lru_cache(maxsize=1)
def catalogue() -> dict[str, str]:
    return {en: ja for part in json.loads(CATALOGUE.read_text(encoding="utf-8")).values() for en, ja in part.items()}


def L(en: str, ja: str) -> str:
    return ja if japanese() else en


def T(text):
    """The Japanese of a fixed text; a text extended with known sentences is translated piece by piece."""
    if not japanese() or not isinstance(text, str):
        return text
    cat = catalogue()
    for key in (text, text.replace("_", " ")):
        if key in cat:
            return cat[key]
    for extra in (k for k in cat if k.startswith(" ")):
        if text.endswith(extra):
            return T(text[:-len(extra)]) + cat[extra].strip()
    return text


def V(value):
    if not japanese():
        return value
    if isinstance(value, bool):
        return "あり" if value else "なし"
    if value is None:
        return "不明"
    if isinstance(value, (list, tuple, set)):
        return "、".join(str(V(v)) for v in value) or "なし"
    if isinstance(value, str):
        done = T(value)
        parts = value.split(", ")
        if done == value and len(parts) > 1 and any(T(p) != p for p in parts):
            return "、".join(str(V(p)) for p in parts)
        return done
    return value


def tidy(md: str) -> str:
    """Japanese punctuation where pieces built for both languages meet; text in other scripts is left alone."""
    if not japanese():
        return md
    md = re.sub(r"(?<=[ぁ-んァ-ヶー一-龥）」。]) ?\((B\d+(?:, \"[^\"\n]*\")?)\)", r"（\1）", md)
    md = re.sub(r"（([^（）()\n]*)\)", r"（\1）", md)
    md = re.sub(r"(?<=[ぁ-んァ-ヶー一-龥）」]): ", "：", md)
    md = re.sub(r"(?<=[ぁ-んァ-ヶー一-龥）」。%]); ", "；", md)
    md = re.sub(r"。\.(?=\s|$)", "。", md)
    return re.sub(r"(?<=[ぁ-んァ-ヶー一-龥）」])\.(?=\s|$)", "。", md)
