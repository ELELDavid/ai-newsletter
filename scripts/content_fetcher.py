"""
内容抓取模块 - 从全球多个免费源获取 AI 相关资讯
支持: Hacker News, ArXiv, 多个 AI 博客 RSS
新增: 抓取原文完整内容
"""

import random
import re
import requests
import feedparser
from datetime import datetime
from html import unescape
from typing import Optional

try:
    from bs4 import BeautifulSoup
    HAS_BS4 = True
except ImportError:
    HAS_BS4 = False

# ============================================================
# 数据源配置
# ============================================================

AI_RSS_FEEDS = [
    "https://news.mit.edu/topic/artificial-intelligence2/feed",
    "https://blogs.nvidia.com/feed/",
    "https://openai.com/blog/rss.xml",
    "https://blog.google/technology/ai/rss/",
    "https://www.deepmind.com/blog/rss.xml",
    "https://machinelearningmastery.com/feed/",
    "https://www.marktechpost.com/feed/",
    "https://syncedreview.com/feed/",
    "https://www.unite.ai/feed/",
    "http://export.arxiv.org/rss/cs.AI",
    "http://export.arxiv.org/rss/cs.CL",
    "http://export.arxiv.org/rss/cs.CV",
    "http://export.arxiv.org/rss/cs.LG",
    "https://huggingface.co/blog/feed.xml",
    "https://towardsdatascience.com/feed",
    "https://www.analyticsvidhya.com/feed/",
]

AI_TIP_KEYWORDS = [
    "prompt engineering", "LLM", "GPT", "transformer", "attention mechanism",
    "fine-tuning", "RLHF", "embedding", "vector database", "RAG",
    "retrieval augmented", "chain of thought", "token", "hallucination",
    "diffusion model", "stable diffusion", "GAN", "neural network",
    "deep learning", "machine learning", "reinforcement learning",
    "NLP", "computer vision", "multi-modal", "zero-shot", "few-shot",
    "LoRA", "quantization", "Mixture of Experts", "MoE",
    "GPU", "CUDA", "TPU", "inference", "training",
    "open source", "weights", "checkpoint", "dataset", "benchmark",
    "AGI", "alignment", "safety", "red teaming", "constitutional AI",
    "agent", "autonomous", "tool use", "function calling", "plugin",
    "semantic search", "knowledge graph", "graph neural network",
]


def _clean_html(raw_html: str) -> str:
    """去除 HTML 标签"""
    clean = re.sub(r"<[^>]+>", "", raw_html)
    clean = unescape(clean)
    return clean.strip()


def _clean_text(text: str) -> str:
    """清理文本：合并多余空白、去掉空行"""
    text = re.sub(r"\n\s*\n", "\n\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


# ============================================================
# 原文完整内容抓取
# ============================================================

def _is_valid_url(url: str) -> bool:
    """检查 URL 是否可抓取"""
    if not url or not url.startswith("http"):
        return False
    # 跳过 PDF 等非 HTML 资源
    skip_ext = (".pdf", ".zip", ".tar", ".gz", ".png", ".jpg", ".mp4")
    if any(url.lower().endswith(ext) for ext in skip_ext):
        return False
    return True


def fetch_full_content(url: str, max_chars: int = 5000) -> str:
    """
    从 URL 抓取文章完整内容
    使用 BeautifulSoup 提取正文
    """
    if not _is_valid_url(url):
        return ""

    try:
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            "Accept": "text/html,application/xhtml+xml",
            "Accept-Language": "en-US,en;q=0.9",
        }
        resp = requests.get(url, headers=headers, timeout=20, allow_redirects=True)
        resp.raise_for_status()

        # 确保是 HTML
        content_type = resp.headers.get("Content-Type", "")
        if "html" not in content_type and "text" not in content_type:
            return ""

        html = resp.text

        if HAS_BS4:
            return _extract_with_bs4(html, max_chars)
        else:
            return _extract_simple(html, max_chars)

    except Exception as e:
        print(f"    ⚠ 抓取原文失败 ({url[:60]}): {e}")
        return ""


def _extract_with_bs4(html: str, max_chars: int) -> str:
    """用 BeautifulSoup 智能提取正文"""
    soup = BeautifulSoup(html, "lxml")

    # 移除无用元素
    for tag in soup.find_all(["script", "style", "nav", "footer",
                               "header", "aside", "noscript", "iframe"]):
        tag.decompose()

    # 按优先级查找正文容器
    content_selectors = [
        "article",
        '[role="main"]',
        ".post-content",
        ".article-content",
        ".entry-content",
        ".content",
        "main",
        "#content",
        ".post",
        ".article",
    ]

    content_elem = None
    for selector in content_selectors:
        content_elem = soup.select_one(selector)
        if content_elem:
            break

    if not content_elem:
        content_elem = soup.body or soup

    # 提取文本
    text = content_elem.get_text(separator="\n", strip=True)

    # 如果内容太短（可能提取失败），回退到 body
    if len(text) < 200 and content_elem != soup.body and soup.body:
        text = soup.body.get_text(separator="\n", strip=True)

    text = _clean_text(text)

    if len(text) > max_chars:
        # 截断到合适的位置（尽量在段落边界）
        text = text[:max_chars]
        last_para = max(text.rfind("\n\n"), text.rfind(". "), text.rfind("。"))
        if last_para > max_chars * 0.7:
            text = text[:last_para + 1]
        text += "\n\n... (内容已截断)"

    return text


def _extract_simple(html: str, max_chars: int) -> str:
    """简易正文提取（无 BeautifulSoup 时回退）"""
    # 移除 script/style 标签
    html = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", html, flags=re.DOTALL | re.I)
    # 移除 HTML 标签
    text = re.sub(r"<[^>]+>", "\n", html)
    text = unescape(text)
    text = _clean_text(text)

    if len(text) > max_chars:
        text = text[:max_chars]
        last_para = max(text.rfind("\n\n"), text.rfind(". "))
        if last_para > max_chars * 0.7:
            text = text[:last_para + 1]
        text += "\n\n... (内容已截断)"

    return text


# ============================================================
# 各数据源抓取
# ============================================================

def fetch_hacker_news_ai(count: int = 10) -> list[dict]:
    """从 Hacker News API 获取 AI 相关热门帖子"""
    try:
        resp = requests.get(
            "https://hacker-news.firebaseio.com/v0/topstories.json", timeout=15
        )
        ids = resp.json()[:100]
    except Exception:
        return []

    items = []
    for item_id in ids[:50]:
        try:
            item = requests.get(
                f"https://hacker-news.firebaseio.com/v0/item/{item_id}.json",
                timeout=10,
            ).json()
            if not item:
                continue
            title = item.get("title", "")
            url = item.get("url", f"https://news.ycombinator.com/item?id={item_id}")
            text = item.get("text", "")

            combined = (title + " " + text).lower()
            if not any(kw.lower() in combined for kw in AI_TIP_KEYWORDS):
                continue

            items.append({
                "title": _clean_html(title),
                "url": url,
                "summary": _clean_html(text[:300]) if text else "",
                "source": "Hacker News",
                "date": datetime.fromtimestamp(item.get("time", 0)).strftime("%Y-%m-%d"),
            })
            if len(items) >= count:
                break
        except Exception:
            continue

    return items


def fetch_arxiv_ai(count: int = 10) -> list[dict]:
    """从 ArXiv RSS 获取 AI/ML 最新论文摘要"""
    items = []
    for feed_url in [
        "http://export.arxiv.org/rss/cs.AI",
        "http://export.arxiv.org/rss/cs.CL",
        "http://export.arxiv.org/rss/cs.CV",
        "http://export.arxiv.org/rss/cs.LG",
    ]:
        try:
            feed = feedparser.parse(feed_url)
            for entry in feed.entries[:max(3, count // 4)]:
                summary = _clean_html(
                    entry.get("summary", entry.get("description", ""))
                )

                # ArXiv 摘要通常是完整的，但也可以尝试抓取 HTML 版
                arxiv_id = entry.link.replace("http://arxiv.org/abs/", "")
                html_url = f"https://arxiv.org/html/{arxiv_id}"

                items.append({
                    "title": _clean_html(entry.title),
                    "url": html_url,  # HTML 版更好抓取
                    "summary": summary,
                    "source": f"ArXiv",
                    "date": entry.get("published", "")[:10],
                })
        except Exception:
            continue
        if len(items) >= count:
            break

    return items[:count]


def fetch_rss_feeds(count: int = 10) -> list[dict]:
    """从多个 AI RSS 源抓取最新文章"""
    all_items = []
    feeds = AI_RSS_FEEDS.copy()
    random.shuffle(feeds)

    for feed_url in feeds[:8]:
        try:
            feed = feedparser.parse(feed_url)
            for entry in feed.entries[:3]:
                title = _clean_html(entry.get("title", ""))
                summary = _clean_html(
                    entry.get("summary", entry.get("description", ""))
                )
                link = entry.get("link", "")
                date_str = entry.get("published", entry.get("updated", ""))[:10]

                if not title:
                    continue

                all_items.append({
                    "title": title,
                    "url": link,
                    "summary": summary,
                    "source": feed.feed.get("title", "RSS Feed"),
                    "date": date_str,
                })
        except Exception:
            continue

    random.shuffle(all_items)
    return all_items[:count]


def fetch_newsapi_ai(api_key: str, count: int = 10) -> list[dict]:
    """从 NewsAPI 获取 AI 相关新闻（可选）"""
    if not api_key:
        return []

    try:
        resp = requests.get(
            "https://newsapi.org/v2/everything",
            params={
                "q": "artificial intelligence OR machine learning OR large language model",
                "language": "en",
                "sortBy": "publishedAt",
                "pageSize": count,
                "apiKey": api_key,
            },
            timeout=15,
        )
        data = resp.json()
        if data.get("status") != "ok":
            return []

        return [
            {
                "title": art.get("title", ""),
                "url": art.get("url", ""),
                "summary": art.get("description", "") or "",
                "source": art.get("source", {}).get("name", "NewsAPI"),
                "date": art.get("publishedAt", "")[:10],
            }
            for art in data.get("articles", [])
        ]
    except Exception:
        return []


# ============================================================
# 对外接口
# ============================================================

def get_ai_tip() -> Optional[dict]:
    """
    获取一条 AI 小知识——包含完整原文内容
    """
    tips = fetch_hacker_news_ai(count=20) + fetch_rss_feeds(count=10)

    if not tips:
        return _get_fallback_tip()

    tip = random.choice(tips)

    # 抓取完整原文
    print(f"    📄 正在抓取原文: {tip['url'][:80]}...")
    full_content = fetch_full_content(tip["url"], max_chars=2500)

    if full_content:
        tip["content"] = full_content
    else:
        # 抓取失败就用摘要
        tip["content"] = tip["summary"]

    return tip


def get_ai_article() -> Optional[dict]:
    """
    获取一篇 AI 深度文章——包含完整原文内容
    """
    articles = (
        fetch_arxiv_ai(count=10) +
        fetch_hacker_news_ai(count=10) +
        fetch_rss_feeds(count=10)
    )

    if not articles:
        return _get_fallback_article()

    # 优先选有摘要且较长的
    articles_with_summary = [a for a in articles if len(a.get("summary", "")) > 50]
    if articles_with_summary:
        article = random.choice(articles_with_summary)
    else:
        article = random.choice(articles)

    # 抓取完整原文（文章允许更长）
    print(f"    📄 正在抓取原文: {article['url'][:80]}...")
    full_content = fetch_full_content(article["url"], max_chars=8000)

    if full_content:
        article["content"] = full_content
    else:
        article["content"] = article["summary"]

    return article


def _get_fallback_tip() -> dict:
    """内置 AI 小知识（网络不可用时使用）"""
    fallbacks = [
        {
            "title": "什么是 RAG（检索增强生成）？",
            "url": "",
            "content": (
                "RAG（Retrieval-Augmented Generation，检索增强生成）是一种将信息检索系统与大语言模型（LLM）"
                "结合的技术架构。\n\n"
                "工作流程：\n"
                "1. 用户提出问题\n"
                "2. 系统从知识库（向量数据库）中检索相关文档片段\n"
                "3. 将检索到的文档作为上下文，连同用户问题一起输入 LLM\n"
                "4. LLM 基于这些文档生成准确的回答\n\n"
                "核心优势：\n"
                "- 大幅减少幻觉（Hallucination）：模型回答有据可查\n"
                "- 实时更新：只需更新知识库，无需重新训练模型\n"
                "- 可追溯：每个回答都能追溯到源文档\n\n"
                "应用场景：企业知识库问答、客服系统、法律/医疗文档分析等。"
            ),
            "source": "AI Knowledge Base",
            "date": datetime.now().strftime("%Y-%m-%d"),
        },
        {
            "title": "Prompt Engineering 核心技巧",
            "url": "",
            "content": (
                "提示工程（Prompt Engineering）是设计和优化输入提示以引导大语言模型生成期望输出的技术。\n\n"
                "两大核心技巧：\n\n"
                "1. Chain-of-Thought（思维链）\n"
                "在提示中加入「让我们一步一步思考」或给出推理示例，让模型展示推理过程。"
                "这能显著提高数学、逻辑推理任务的准确率。\n\n"
                "2. Few-Shot Prompting（少样本提示）\n"
                "在提示中提供 2-5 个示例，让模型理解你期望的输入输出格式。"
                "示例的质量比数量更重要。\n\n"
                "进阶技巧：\n"
                "- Role Prompting：给模型设定角色（「你是一位资深数据科学家」）\n"
                "- Structured Output：要求 JSON、表格等结构化输出\n"
                "- Self-Consistency：多次采样取多数答案\n\n"
                "推荐资源：https://www.promptingguide.ai/"
            ),
            "source": "AI Knowledge Base",
            "date": datetime.now().strftime("%Y-%m-%d"),
        },
        {
            "title": "LoRA: 低秩适应——大模型微调的革命性技术",
            "url": "",
            "content": (
                "LoRA（Low-Rank Adaptation，低秩适应）是微软于 2021 年提出的大模型高效微调方法。\n\n"
                "核心思想：\n"
                "冻结预训练模型的全部权重，在 Transformer 的每一层注入可训练的低秩分解矩阵。"
                "原始权重 W 保持不变，只训练两个小矩阵 A 和 B，使得 W' = W + BA。\n\n"
                "关键优势：\n"
                "- 参数效率：只需训练原模型的 0.1%-1% 参数\n"
                "- 显存节省：可在单张消费级 GPU 上微调 70B 模型\n"
                "- 无推理延迟：训练后将 BA 合并到 W 中，推理速度不变\n"
                "- 可插拔：不同任务的 LoRA 权重可以热插拔\n\n"
                "典型配置：rank=8~64，alpha=16~128，通常只对 Q/V 注意力矩阵做 LoRA。\n"
                "论文：https://arxiv.org/abs/2106.09685"
            ),
            "source": "AI Knowledge Base",
            "date": datetime.now().strftime("%Y-%m-%d"),
        },
    ]
    return random.choice(fallbacks)


def _get_fallback_article() -> dict:
    """内置 AI 文章（网络不可用时使用）"""
    return {
        "title": "Attention Is All You Need — 改变一切的 Transformer 架构",
        "url": "",
        "content": (
            "2017 年，Google 团队发表了《Attention Is All You Need》，提出了 Transformer 架构，"
            "彻底改变了深度学习的格局。\n\n"

            "一、背景\n"
            "在 Transformer 之前，序列建模主要依赖 RNN/LSTM/GRU。这些循环结构的核心问题是：\n"
            "1. 难以并行化：必须按时间步顺序计算\n"
            "2. 长程依赖：梯度在长序列中容易消失\n"
            "3. 训练速度慢\n\n"

            "二、Transformer 核心创新\n\n"
            "1. 自注意力机制（Self-Attention）\n"
            "每个输入 Token 都会与序列中的所有 Token 计算注意力分数，从而直接建模任意距离的依赖关系。\n"
            "公式：Attention(Q,K,V) = softmax(QK^T/√d_k)V\n\n"

            "2. 多头注意力（Multi-Head Attention）\n"
            "并行运行多组注意力（8 头或 16 头），每组关注不同的表示子空间，"
            "让模型同时关注句法、语义、位置等多种关系。\n\n"

            "3. 位置编码（Positional Encoding）\n"
            "由于没有循环结构，Transformer 用正弦/余弦函数为每个位置生成唯一的编码，"
            "使模型能感知 Token 的顺序。\n\n"

            "4. 残差连接与层归一化\n"
            "每个子层（注意力和 FFN）都加了残差连接和 LayerNorm，确保深层网络稳定训练。\n\n"

            "三、影响与遗产\n"
            "- GPT 系列：只用 Decoder，引领了生成式 AI 的爆发\n"
            "- BERT：只用 Encoder，在 NLU 任务上达到 SOTA\n"
            "- Claude/Gemini/Llama：现代 LLM 的基石\n"
            "- 扩展到视觉（ViT）、语音、多模态等领域\n"
            "- 论文被引超 10 万次\n\n"

            "四、关键洞察\n"
            "「Attention Is All You Need」这个名字本身就是宣言——注意力机制足够强大，"
            "可以替代所有循环和卷积结构。这一洞察在 7 年后被充分验证：从最初的 65M 参数，"
            "到如今的万亿参数模型，Transformer 的架构几乎没变，只是规模在增长。"
        ),
        "source": "ArXiv (cs.CL)",
        "date": "2017-06-12",
    }
