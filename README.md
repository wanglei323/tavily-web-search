# tavily-web-search

> 实时联网搜索 Skill，基于 DuckDuckGo，无需 API Key，开箱即用。

一个为 AI Agent（WorkBuddy / OpenClaw 等）设计的网页搜索技能包。  
灵感来自 [tavily-search](https://github.com/Jacky1n7/openclaw-skill-tavily-search)，但完全免费、零配置。

---

## ✨ 特性

- **零依赖** — 纯 Python 标准库实现，不需要安装任何第三方包
- **免 API Key** — 基于 DuckDuckGo HTML 接口，无需注册账号
- **多格式输出** — raw JSON / Brave 兼容 JSON / Markdown
- **中文友好** — 支持 `cn-zh` 地区参数，中文搜索效果更好

---

## 📦 目录结构

```
tavily-web-search/
├── skill/
│   ├── SKILL.md              # 技能描述（AI 读取）
│   └── scripts/
│       └── web_search.py     # 核心搜索脚本
├── dist/
│   ├── tavily-web-search.skill           # 打包后的技能文件
│   └── tavily-web-search.manifest.json   # 文件清单
├── README.md
└── .gitignore
```

---

## 🚀 快速使用

```bash
# 基本搜索
python skill/scripts/web_search.py --query "2026年最新AI大模型"

# 中文搜索，返回5条，Markdown格式
python skill/scripts/web_search.py --query "考研报考人数" --region cn-zh --max-results 5 --format md

# 返回 Brave 兼容 JSON
python skill/scripts/web_search.py --query "latest news" --format brave
```

---

## 📋 参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--query` / `-q` | 必填 | 搜索关键词 |
| `--max-results` / `-n` | `5` | 返回数量（1-10） |
| `--region` | `wt-wt` | 地区：`cn-zh` / `us-en` / `wt-wt` |
| `--format` | `raw` | 格式：`raw` / `brave` / `md` |

---

## 🔧 在 AI Agent 中使用

安装到 WorkBuddy / OpenClaw 后，AI 会自动调用 `{baseDir}/scripts/web_search.py` 执行搜索。

---

## 📄 License

MIT
