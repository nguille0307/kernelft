"""Pure-Python BERT WordPiece reader for the pinned BGE tokenizer.json.

It avoids adding a binary tokenizer dependency to the Kernelft runtime.
Golden cases are checked against Hugging Face tokenizers in the research env.
"""
from __future__ import annotations

import json
from pathlib import Path
import unicodedata


def _is_punctuation(char: str) -> bool:
    code = ord(char)
    return (33 <= code <= 47 or 58 <= code <= 64 or 91 <= code <= 96
            or 123 <= code <= 126 or unicodedata.category(char).startswith("P"))


def _is_chinese(char: str) -> bool:
    code = ord(char)
    return (0x4E00 <= code <= 0x9FFF or 0x3400 <= code <= 0x4DBF
            or 0x20000 <= code <= 0x2A6DF or 0x2A700 <= code <= 0x2B73F
            or 0x2B740 <= code <= 0x2B81F or 0x2B820 <= code <= 0x2CEAF
            or 0xF900 <= code <= 0xFAFF or 0x2F800 <= code <= 0x2FA1F)


class BertWordPiece:
    def __init__(self, tokenizer_path: Path):
        config = json.loads(tokenizer_path.read_text(encoding="utf-8"))
        if (config["model"]["type"] != "WordPiece"
                or config["normalizer"]["type"] != "BertNormalizer"
                or config["pre_tokenizer"]["type"] != "BertPreTokenizer"
                or config["model"]["continuing_subword_prefix"] != "##"):
            raise ValueError("unsupported BGE tokenizer contract")
        self.vocab = config["model"]["vocab"]
        self.unknown = self.vocab[config["model"]["unk_token"]]
        self.cls = self.vocab["[CLS]"]
        self.sep = self.vocab["[SEP]"]
        self.max_chars = config["model"]["max_input_chars_per_word"]
        self.lowercase = config["normalizer"]["lowercase"]
        self.strip_accents = config["normalizer"]["strip_accents"]
        if self.strip_accents is None:
            self.strip_accents = self.lowercase

    def encode(self, text: str) -> list[int]:
        cleaned = []
        for char in text:
            category = unicodedata.category(char)
            if char in "\x00\ufffd" or (category.startswith("C") and not char.isspace()):
                continue
            if char.isspace():
                cleaned.append(" ")
            elif _is_chinese(char):
                cleaned.extend((" ", char, " "))
            else:
                cleaned.append(char)
        normalized = "".join(cleaned)
        if self.lowercase:
            normalized = normalized.lower()
        if self.strip_accents:
            normalized = "".join(
                char for char in unicodedata.normalize("NFD", normalized)
                if unicodedata.category(char) != "Mn"
            )
        words = []
        word = []
        for char in normalized:
            if char.isspace() or _is_punctuation(char):
                if word:
                    words.append("".join(word))
                    word = []
                if _is_punctuation(char):
                    words.append(char)
            else:
                word.append(char)
        if word:
            words.append("".join(word))

        ids = [self.cls]
        for word in words:
            if len(ids) >= 511:
                break
            if len(word) > self.max_chars:
                ids.append(self.unknown)
                continue
            pieces = []
            pos = 0
            while pos < len(word):
                found = None
                for end in range(len(word), pos, -1):
                    candidate = ("##" if pos else "") + word[pos:end]
                    if candidate in self.vocab:
                        found = (end, self.vocab[candidate])
                        break
                if found is None:
                    pieces = [self.unknown]
                    break
                pos, piece_id = found
                pieces.append(piece_id)
            ids.extend(pieces[: max(0, 511 - len(ids))])
        ids.append(self.sep)
        return ids
