"""Markdown 按标题层级切块（简单实现：遇到 # 标题行时，将上一段归入上一标题）。"""

from __future__ import annotations

import re

MAX_CHARS = 2000


def chunk_markdown(text: str) -> list[dict[str, str]]:
    text = text.strip()
    if not text:
        return [{"content": "", "heading_path": ""}]

    parts: list[dict[str, str]] = []
    heading_re = re.compile(r"^(#{1,6})\s+(.+)$")
    current_heading = ""
    buf: list[str] = []

    def flush_with_heading(h: str):
        content = "\n".join(buf).strip()
        if not content:
            return
        for piece in _split_oversized(content, MAX_CHARS):
            parts.append({"content": piece, "heading_path": h})

    lines = text.split("\n")
    for line in lines:
        m = heading_re.match(line)
        if m:
            flush_with_heading(current_heading)
            buf = []
            level = len(m.group(1))
            title = m.group(2).strip()
            if level <= 2:
                current_heading = title
            else:
                current_heading = f"{current_heading}/{title}" if current_heading else title
        else:
            buf.append(line)

    flush_with_heading(current_heading)

    if not parts:
        for piece in _split_oversized(text, MAX_CHARS):
            parts.append({"content": piece, "heading_path": ""})
    return parts


def _split_oversized(content: str, max_len: int) -> list[str]:
    if len(content) <= max_len:
        return [content]
    out: list[str] = []
    i = 0
    while i < len(content):
        out.append(content[i : i + max_len])
        i += max_len
    return out
