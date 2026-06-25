#!/usr/bin/env python3
"""
AI 深度文章邮件 - 每天发送
从全球源获取一篇 AI 深度文章，翻译为中文，邮件发送
"""

import os
import sys
import random
from datetime import datetime

# Windows GBK 编码兼容
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# 确保能找到 scripts 模块
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
from content_fetcher import get_ai_article
from translator import translate_to_chinese
from email_sender import send_email, build_article_html

# 加载环境变量
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))


def main():
    print(f"\n{'='*60}")
    print(f"📰 AI 深度文章定时任务 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}")

    # 1. 获取 AI 文章
    print("🔍 正在从全球源获取 AI 深度文章...")
    article = get_ai_article()
    if not article:
        print("❌ 未获取到 AI 文章")
        return 1

    print(f"📌 原文标题: {article['title']}")
    print(f"📎 来源: {article['source']}")
    print(f"📄 内容长度: {len(article.get('content', article.get('summary', '')))} 字符")

    # 2. 翻译为中文
    print("🌐 正在翻译为中文（深度文章翻译需要较长时间）...")
    article["title"] = translate_to_chinese(article["title"])
    article["content"] = translate_to_chinese(article.get("content", article.get("summary", "")))

    print(f"📝 中文标题: {article['title']}")

    # 3. 邮件主题
    weekdays = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
    today = weekdays[datetime.now().weekday()]
    subject = f"📰 {today} AI 深度阅读 | {article['title'][:50]}"

    # 4. 构建 HTML 并发送
    print("📧 正在发送邮件...")
    html = build_article_html(article)
    success = send_email(subject, html)

    if success:
        print("🎉 AI 深度文章发送完成!")
        return 0
    else:
        print("⚠️ 邮件发送未成功（可能未配置 SMTP）")
        return 1


if __name__ == "__main__":
    sys.exit(main())
