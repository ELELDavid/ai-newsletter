"""
邮件发送模块 - 通过 SMTP 发送 HTML 格式邮件
邮件中包含完整原文内容，无需跳转外链
"""

import os
import re
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from typing import Optional


def send_email(
    subject: str,
    body_html: str,
    to_emails: Optional[list[str]] = None,
) -> bool:
    """
    发送 HTML 邮件
    """
    smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_user = os.getenv("SMTP_USER", "")
    smtp_password = os.getenv("SMTP_PASSWORD", "")

    if not smtp_user or not smtp_password:
        print("❌ 未配置 SMTP 凭据，跳过邮件发送")
        print("   请在 .env 或 GitHub Secrets 中设置 SMTP_USER 和 SMTP_PASSWORD")
        return False

    if to_emails is None:
        to_emails_str = os.getenv("TO_EMAILS", "")
        to_emails = [e.strip() for e in to_emails_str.split(",") if e.strip()]

    if not to_emails:
        print("❌ 未配置收件人，跳过邮件发送")
        return False

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = smtp_user
    msg["To"] = ", ".join(to_emails)
    msg["Date"] = datetime.now().strftime("%a, %d %b %Y %H:%M:%S +0800")

    msg.attach(MIMEText(body_html, "html", "utf-8"))

    try:
        server = smtplib.SMTP(smtp_host, smtp_port, timeout=30)
        server.starttls()
        server.login(smtp_user, smtp_password)
        server.sendmail(smtp_user, to_emails, msg.as_string())
        server.quit()
        print(f"✅ 邮件已发送至: {', '.join(to_emails)}")
        return True
    except smtplib.SMTPAuthenticationError:
        print("❌ SMTP 认证失败，请检查邮箱和密码/授权码")
        return False
    except Exception as e:
        print(f"❌ 邮件发送失败: {e}")
        return False


def _text_to_html(text: str) -> str:
    """将纯文本转为 HTML 段落"""
    # 转义 HTML 特殊字符
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    # 按双换行分段
    paragraphs = re.split(r"\n\s*\n", text)
    html_parts = []
    for p in paragraphs:
        p = p.strip()
        if not p:
            continue
        # 单换行转 <br>
        p = p.replace("\n", "<br>")
        html_parts.append(f"<p style=\"margin:0 0 12px;\">{p}</p>")
    return "\n".join(html_parts)


def _build_source_link(item: dict) -> str:
    """生成原文链接 HTML（如果有 URL 的话）"""
    url = item.get("url", "")
    if not url:
        return ""
    return (
        f'<a href="{url}" style="display:inline-block;color:#667eea;'
        f'text-decoration:none;font-size:13px;padding:6px 16px;'
        f'border:1px solid #667eea;border-radius:4px;">'
        f'🔗 查看原文出处</a>'
    )



def build_tip_html(tip: dict) -> str:
    """构建 AI 小知识邮件 HTML - 包含完整原文"""
    content_html = _text_to_html(tip.get("content", tip.get("summary", "")))

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body style="margin:0;padding:0;background-color:#f5f5f5;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;">
<table width="100%" cellpadding="0" cellspacing="0" style="background-color:#f5f5f5;padding:20px 0;">
<tr><td align="center">
<table width="620" cellpadding="0" cellspacing="0" style="background:#fff;border-radius:12px;overflow:hidden;box-shadow:0 2px 12px rgba(0,0,0,0.08);">
    <!-- Header -->
    <tr><td style="background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);padding:25px 35px;text-align:center;">
        <h1 style="color:#fff;margin:0;font-size:20px;">🤖 AI 小知识 · 每日充电</h1>
        <p style="color:rgba(255,255,255,0.85);margin:6px 0 0;font-size:12px;">全球 AI 资讯 · 中文翻译 · 每天进步一点点</p>
    </td></tr>
    <!-- Content -->
    <tr><td style="padding:25px 35px 15px;">
        <h2 style="color:#222;margin:0 0 18px;font-size:18px;line-height:1.5;border-left:4px solid #667eea;padding-left:14px;">{tip['title']}</h2>
        <div style="color:#444;font-size:14px;line-height:1.9;text-align:justify;">
            {content_html}
        </div>
        <div style="margin-top:18px;padding-top:12px;border-top:1px solid #eee;">
            <p style="color:#999;margin:0 0 8px;font-size:12px;">
                📎 来源: {tip['source']} &nbsp;|&nbsp; 📅 日期: {tip['date']}
            </p>
            {_build_source_link(tip)}
        </div>
    </td></tr>
    <!-- Footer -->
    <tr><td style="background:#fafafa;padding:18px 35px;text-align:center;">
        <p style="color:#bbb;margin:0;font-size:11px;">
            由 AI 知识邮件机器人自动发送 &nbsp;|&nbsp; 内容来自全球公开 RSS 源<br>
            如需退订，请联系管理员
        </p>
    </td></tr>
</table>
</td></tr>
</table>
</body>
</html>"""


def build_article_html(article: dict) -> str:
    """构建 AI 文章邮件 HTML - 包含完整原文"""
    content_html = _text_to_html(article.get("content", article.get("summary", "")))

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body style="margin:0;padding:0;background-color:#f5f5f5;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;">
<table width="100%" cellpadding="0" cellspacing="0" style="background-color:#f5f5f5;padding:20px 0;">
<tr><td align="center">
<table width="650" cellpadding="0" cellspacing="0" style="background:#fff;border-radius:12px;overflow:hidden;box-shadow:0 2px 12px rgba(0,0,0,0.08);">
    <!-- Header -->
    <tr><td style="background:linear-gradient(135deg,#f093fb 0%,#f5576c 100%);padding:25px 35px;text-align:center;">
        <h1 style="color:#fff;margin:0;font-size:20px;">📰 AI 深度文章 · 今日精选</h1>
        <p style="color:rgba(255,255,255,0.85);margin:6px 0 0;font-size:12px;">全球前沿 AI 研究 · 中文翻译 · 深度阅读</p>
    </td></tr>
    <!-- Content -->
    <tr><td style="padding:28px 38px 15px;">
        <h2 style="color:#222;margin:0 0 20px;font-size:20px;line-height:1.5;border-left:4px solid #f5576c;padding-left:14px;">{article['title']}</h2>
        <div style="color:#444;font-size:15px;line-height:1.95;text-align:justify;">
            {content_html}
        </div>
        <div style="margin-top:20px;padding-top:14px;border-top:1px solid #eee;">
            <p style="color:#999;margin:0 0 8px;font-size:12px;">
                📎 来源: {article['source']} &nbsp;|&nbsp; 📅 日期: {article['date']}
            </p>
            {_build_source_link(article)}
        </div>
    </td></tr>
    <!-- Footer -->
    <tr><td style="background:#fafafa;padding:18px 35px;text-align:center;">
        <p style="color:#bbb;margin:0;font-size:11px;">
            由 AI 知识邮件机器人自动发送 &nbsp;|&nbsp; 内容来自全球公开学术/技术源<br>
            如需退订，请联系管理员
        </p>
    </td></tr>
</table>
</td></tr>
</table>
</body>
</html>"""
