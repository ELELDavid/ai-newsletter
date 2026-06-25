#!/usr/bin/env python3
"""
AI 小知识邮件 - 每小时发送
从全球源获取一条 AI 小知识，翻译为中文，邮件发送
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
from content_fetcher import get_ai_tip
from translator import translate_to_chinese
from email_sender import send_email, build_tip_html

# 加载环境变量
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))


def main():
    print(f"\n{'='*60}")
    print(f"⏰ AI 小知识定时任务 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}")

    # 1. 获取 AI 小知识
    print("🔍 正在从全球源获取 AI 小知识...")
    tip = get_ai_tip()
    if not tip:
        print("❌ 未获取到 AI 小知识")
        return 1

    print(f"📌 原文标题: {tip['title']}")
    print(f"📎 来源: {tip['source']}")

    # 2. 翻译为中文
    print(f"🌐 正在翻译为中文...（内容 {len(tip.get('content', ''))} 字符）")
    tip["title"] = translate_to_chinese(tip["title"])
    tip["content"] = translate_to_chinese(tip.get("content", tip.get("summary", "")))

    print(f"📝 中文标题: {tip['title']}")

    # 3. 邮件主题加入随机 emoji 增加趣味性
    emojis = ["⚡", "💡", "🧠", "🚀", "✨", "🎯", "🔮", "🌟", "💎", "🔥"]
    emoji = random.choice(emojis)
    subject = f"{emoji} AI 小知识 | {tip['title'][:40]}"

    # 4. 构建 HTML 并发送
    print("📧 正在发送邮件...")
    html = build_tip_html(tip)
    success = send_email(subject, html)

    if success:
        print("🎉 AI 小知识发送完成!")
        return 0
    else:
        print("⚠️ 邮件发送未成功（可能未配置 SMTP）")
        return 1


if __name__ == "__main__":
    sys.exit(main())
