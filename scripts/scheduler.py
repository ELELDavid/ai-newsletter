#!/usr/bin/env python3
"""
定时调度器 - 按东八区 (UTC+8) 时间决定发送内容
- 每天 8:00-22:00：每小时发送一条 AI 小知识
- 每天 9:00：发送一篇 AI 深度文章
"""

import os
import sys
from datetime import datetime, timezone, timedelta

# Windows GBK 编码兼容
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

# 东八区时区
TZ_CST = timezone(timedelta(hours=8))


def get_beijing_time() -> datetime:
    """获取当前东八区时间"""
    return datetime.now(TZ_CST)


def main():
    workflow_type = os.getenv("WORKFLOW_TYPE", "auto")
    now_utc = datetime.now(timezone.utc)
    now_bj = now_utc.astimezone(TZ_CST)

    print(f"\n{'='*60}")
    print(f"🕐 UTC 时间: {now_utc.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🕐 北京时间: {now_bj.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"📋 触发类型: {workflow_type}")
    print(f"{'='*60}")

    send_tip = False
    send_article = False

    if workflow_type == "tip":
        send_tip = True
    elif workflow_type == "article":
        send_article = True
    elif workflow_type == "both":
        send_tip = True
        send_article = True
    else:
        # auto 模式：按东八区时间自动判断
        hour = now_bj.hour
        minute = now_bj.minute

        # 每天早上 9:00-9:06 发送 AI 深度文章
        if hour == 9 and minute < 10:
            send_article = True

        # 每天 8:00-22:00 发送 AI 小知识
        if 8 <= hour <= 22:
            send_tip = True

    # 执行发送
    exit_code = 0

    if send_tip:
        print("\n💡 触发 AI 小知识发送...")
        from send_ai_tip import main as send_tip_main

        if send_tip_main() != 0:
            exit_code = 1
    else:
        print("\n⏭️ 当前时段不发送 AI 小知识（仅 8:00-22:00 发送）")

    if send_article:
        print("\n📰 触发 AI 深度文章发送...")
        from send_ai_article import main as send_article_main

        if send_article_main() != 0:
            exit_code = 1
    else:
        print("\n⏭️ 当前时段不发送 AI 深度文章（仅 9:00 发送）")

    return exit_code


if __name__ == "__main__":
    sys.exit(main())
