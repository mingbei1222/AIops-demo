"""百炼 DashScope：向量与对话（配置来自 settings，禁止读 os.environ）。"""

from __future__ import annotations

import json
import re
from typing import Any

from src.core.config import settings


def _ensure_key() -> None:
    import dashscope
    dashscope.api_key = settings.dashscope_api_key


def embed_texts(texts: list[str]) -> list[list[float]]:
    """text-embedding-v3，批量调用。"""
    if not texts:
        return []
    _ensure_key()
    from dashscope import TextEmbedding

    model = settings.embedding_model or "text-embedding-v3"
    out: list[list[float]] = []
    batch_size = 8
    for i in range(0, len(texts), batch_size):
        batch = texts[i : i + batch_size]
        resp = TextEmbedding.call(model=model, input=batch)
        if getattr(resp, "status_code", 200) != 200:
            msg = getattr(resp, "message", str(resp))
            raise RuntimeError(f"Embedding API 失败: {msg}")
        emb_list = resp.output["embeddings"]
        emb_list = sorted(emb_list, key=lambda x: x.get("text_index", 0))
        for item in emb_list:
            out.append(item["embedding"])
    return out


def extract_qa_pairs(markdown_text: str) -> list[dict[str, str]]:
    """从整篇文档抽取若干 QA，返回 [{"question","answer"}, ...]。"""
    _ensure_key()
    from dashscope import Generation

    system = (
        "你是知识库编辑。根据给定的 Markdown 文档，抽取 3～12 条独立的问答对。"
        "问题要具体、可检索；答案要来自原文、可独立理解。"
        "只输出一个 JSON 数组，不要 markdown 代码围栏，不要其它文字。"
        '格式：[{"question":"...","answer":"..."},...]'
    )
    user = f"文档内容：\n\n{markdown_text[:28000]}"
    resp = Generation.call(
        model=settings.llm_model,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        result_format="message",
    )
    if getattr(resp, "status_code", 200) != 200:
        raise RuntimeError(getattr(resp, "message", str(resp)))
    out = resp.output
    if hasattr(out, "choices") and out.choices:
        text = out.choices[0].message.content
    elif hasattr(out, "text"):
        text = out.text
    elif isinstance(out, dict):
        text = out["choices"][0]["message"]["content"]
    else:
        text = str(out)
    return _parse_qa_json(text)


def _parse_qa_json(text: str) -> list[dict[str, str]]:
    text = text.strip()
    m = re.search(r"\[[\s\S]*\]", text)
    if m:
        text = m.group(0)
    data: Any = json.loads(text)
    if not isinstance(data, list):
        return []
    out: list[dict[str, str]] = []
    for item in data:
        if not isinstance(item, dict):
            continue
        q = str(item.get("question", "")).strip()
        a = str(item.get("answer", "")).strip()
        if q and a:
            out.append({"question": q, "answer": a})
    return out
