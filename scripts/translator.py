"""
翻译模块 - 将英文 AI 内容翻译为中文
支持三种后端: DeepL API > OpenAI API > 免费 MyMemory
长文本自动分段翻译
"""

import os
import re
import time
from typing import Optional


def _translate_mymemory(text: str, source: str = "en", target: str = "zh-CN") -> str:
    """
    使用 MyMemory 免费翻译 API（无需 key，每次最多 500 字符）
    """
    import requests

    try:
        resp = requests.get(
            "https://api.mymemory.translated.net/get",
            params={"q": text[:500], "langpair": f"{source}|{target}"},
            timeout=20,
        )
        data = resp.json()
        if data.get("responseStatus") == 200:
            return data["responseData"]["translatedText"]
    except Exception:
        pass
    return ""


def _translate_deepl(text: str, api_key: str) -> str:
    """使用 DeepL API 翻译"""
    import requests

    try:
        resp = requests.post(
            "https://api-free.deepl.com/v2/translate",
            data={
                "text": text,
                "target_lang": "ZH",
                "source_lang": "EN",
            },
            headers={"Authorization": f"DeepL-Auth-Key {api_key}"},
            timeout=30,
        )
        data = resp.json()
        if "translations" in data:
            return data["translations"][0]["text"]
    except Exception:
        pass
    return ""


def _translate_openai(text: str, api_key: str) -> str:
    """使用 OpenAI API 翻译（GPT 模型，质量最好）"""
    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "你是一个专业的技术翻译。请将以下英文 AI/科技内容翻译为中文。"
                        "要求：1) 保留专业术语的英文原文（如 Transformer、LLM 等）"
                        "2) 语句流畅自然，符合中文阅读习惯"
                        "3) 只返回翻译结果，不要加任何解释"
                    ),
                },
                {"role": "user", "content": text},
            ],
            temperature=0.3,
            max_tokens=4096,
        )
        return response.choices[0].message.content.strip()
    except Exception:
        return ""


def translate_to_chinese(text: str) -> str:
    """
    翻译英文文本为中文
    自动选择可用的翻译后端，长文本自动分段
    """
    if not text or not text.strip():
        return text

    # 检测是否已经是中文
    chinese_chars = len(re.findall(r"[一-鿿㐀-䶿]", text))
    if chinese_chars > len(text) * 0.3:
        return text

    # 1. 尝试 DeepL
    deepl_key = os.getenv("DEEPL_API_KEY", "")
    if deepl_key:
        result = _translate_deepl(text, deepl_key)
        if result:
            print("  ✓ 使用 DeepL 翻译")
            return result

    # 2. 尝试 OpenAI
    openai_key = os.getenv("OPENAI_API_KEY", "")
    if openai_key:
        # OpenAI 可以一次翻译较长文本
        if len(text) > 3000:
            chunks = _split_text(text, max_len=2800)
            translated = []
            for i, chunk in enumerate(chunks):
                print(f"    OpenAI 分段翻译 {i+1}/{len(chunks)}...")
                result = _translate_openai(chunk, openai_key)
                translated.append(result if result else chunk)
                if i < len(chunks) - 1:
                    time.sleep(0.5)
            result = "\n\n".join(translated)
        else:
            result = _translate_openai(text, openai_key)

        if result:
            print("  ✓ 使用 OpenAI 翻译")
            return result

    # 3. 回退到免费 MyMemory API
    if len(text) > 450:
        chunks = _split_text(text, max_len=400)
        translated_parts = []
        print(f"    MyMemory 分段翻译 ({len(chunks)} 段)...")
        for i, chunk in enumerate(chunks):
            if i > 0:
                time.sleep(0.3)  # 避免触发速率限制
            result = _translate_mymemory(chunk)
            if result:
                translated_parts.append(result)
            else:
                translated_parts.append(chunk)
        result = "\n\n".join(translated_parts)
    else:
        result = _translate_mymemory(text)

    if result:
        print("  ✓ 使用 MyMemory（免费）翻译")
        return result

    print("  ✗ 翻译失败，保留原文")
    return text


def _split_text(text: str, max_len: int = 400) -> list[str]:
    """将长文本按段落边界分割，每段不超过 max_len"""
    # 先按段落分割
    paragraphs = re.split(r"\n\s*\n", text)
    chunks = []
    current = ""

    for para in paragraphs:
        para = para.strip()
        if not para:
            continue

        if len(current) + len(para) + 2 <= max_len:
            current = (current + "\n\n" + para) if current else para
        else:
            if current:
                chunks.append(current)

            # 如果单个段落还是太长，按句子分割
            if len(para) > max_len:
                sentences = re.split(r"(?<=[.!?])\s+", para)
                sub = ""
                for sent in sentences:
                    if len(sub) + len(sent) <= max_len:
                        sub = (sub + " " + sent) if sub else sent
                    else:
                        if sub:
                            chunks.append(sub)
                        sub = sent
                if sub:
                    current = sub
                else:
                    current = ""
            else:
                current = para

    if current:
        chunks.append(current)

    return chunks or [text]
