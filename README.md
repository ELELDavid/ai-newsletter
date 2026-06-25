# 🤖 AI 知识邮件推送

每小时一封 AI 小知识 + 每天一篇 AI 深度文章，全球资讯自动翻译为中文，推送到你的邮箱。

## ✨ 功能

| 频率 | 内容 | 来源 |
|------|------|------|
| ⏰ **每小时** | 一条 AI 小知识/贴士 | Hacker News, 全球 AI RSS |
| 📰 **每天 9:00** | 一篇 AI 深度文章 | ArXiv 论文, AI 博客精选 |
| 🌐 | 全球英文源 → 中文翻译 | DeepL / OpenAI / 免费 API |
| 📧 | 精美 HTML 邮件 | SMTP（Gmail/QQ邮箱等） |

## 🚀 快速开始

### 1. 克隆项目

```bash
git clone <your-repo-url>
cd ai-newsletter
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env，填入你的 SMTP 邮箱配置
```

**必须配置**：
```env
SMTP_HOST=smtp.gmail.com      # SMTP 服务器
SMTP_PORT=587
SMTP_USER=your-email@gmail.com # 发件邮箱
SMTP_PASSWORD=your-app-password # 应用专用密码
TO_EMAILS=recipient@example.com # 收件人
```

**可选翻译 API（至少选一个，都不填则使用免费 MyMemory）**：
```env
DEEPL_API_KEY=your-key    # DeepL 翻译（推荐，每月50万字符免费）
OPENAI_API_KEY=your-key   # OpenAI 翻译（质量最好，需付费）
```

### 4. 本地测试

```bash
# 测试 AI 小知识
python scripts/send_ai_tip.py

# 测试 AI 文章
python scripts/send_ai_article.py
```

### 5. 配置 GitHub Actions

1. 将项目推送到 GitHub
2. 在仓库 `Settings → Secrets and variables → Actions` 添加以下 Secrets：

| Secret | 说明 |
|--------|------|
| `SMTP_HOST` | SMTP 服务器地址 |
| `SMTP_PORT` | SMTP 端口（587） |
| `SMTP_USER` | 发件邮箱 |
| `SMTP_PASSWORD` | 邮箱应用专用密码 |
| `TO_EMAILS` | 收件人邮箱 |
| `DEEPL_API_KEY` | （可选）DeepL API Key |
| `OPENAI_API_KEY` | （可选）OpenAI API Key |

3. GitHub Actions 会自动按 cron 调度运行，也可以在 Actions 页面手动触发。

## 📅 调度说明

```
每小时第 7 分钟  →  发送 AI 小知识
每天 UTC 01:07   →  发送 AI 深度文章（北京时间 9:07）
```

使用 UTC 时间，北京时间 = UTC + 8。

## 📂 项目结构

```
.
├── .github/workflows/ai-newsletter.yml  # GitHub Actions 工作流
├── scripts/
│   ├── content_fetcher.py               # 全球 AI 内容抓取
│   ├── translator.py                    # 英文→中文翻译
│   ├── email_sender.py                  # SMTP 邮件发送
│   ├── send_ai_tip.py                   # 每小时小知识入口
│   └── send_ai_article.py               # 每天文章入口
├── .env.example                         # 环境变量模板
├── requirements.txt                     # Python 依赖
└── README.md
```

## 🌍 数据源

- **Hacker News** API — 硅谷技术社区 AI 热门讨论
- **ArXiv** — cs.AI / cs.CL / cs.CV / cs.LG 最新论文
- **MIT News** / **NVIDIA Blog** / **OpenAI Blog** / **DeepMind Blog** / **Google AI Blog**
- **Hugging Face Blog** / **Towards Data Science** / **MarkTechPost** / **Unite.AI**
- 更多全球 AI 源持续添加中...

## 🔧 技术栈

- Python 3.11+
- `feedparser` — RSS 解析
- `deep-translator` — 翻译
- GitHub Actions — 定时调度
