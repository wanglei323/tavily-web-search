---
name: tavily-web-search
description: >
  Real-time web search via DuckDuckGo (no API key required).
  Use when the user asks to search the web, look up recent news, find links,
  or retrieve up-to-date information. Returns structured results
  (title, url, snippet) in raw JSON, Brave-compatible JSON, or Markdown.
---

# tavily-web-search

实时联网搜索技能，基于 DuckDuckGo，**无需任何 API Key**，开箱即用。

## 特性

- 零配置：不需要注册账号，不需要 API Key
- 多格式输出：raw JSON / brave JSON / Markdown
- 支持地区语言设置（中文优先推荐 `cn-zh`）
- 纯标准库实现，无第三方依赖

## 命令

```bash
# 默认 raw JSON 输出
python3 {baseDir}/scripts/web_search.py --query "你想搜索的内容"

# 限制结果数量
python3 {baseDir}/scripts/web_search.py --query "..." --max-results 5

# 中文搜索（推荐加地区参数）
python3 {baseDir}/scripts/web_search.py --query "..." --region cn-zh

# Brave 兼容格式（title/url/snippet）
python3 {baseDir}/scripts/web_search.py --query "..." --format brave

# 人类可读的 Markdown 格式
python3 {baseDir}/scripts/web_search.py --query "..." --format md
```

## 参数说明

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--query` / `-q` | 必填 | 搜索关键词 |
| `--max-results` / `-n` | `5` | 返回结果数量（1-10） |
| `--region` | `wt-wt` | 地区代码：`cn-zh`（中文）、`us-en`（英文）、`wt-wt`（全球） |
| `--format` | `raw` | 输出格式：`raw` \| `brave` \| `md` |

## 输出格式

### raw（默认）
```json
{
  "query": "搜索词",
  "results": [
    { "title": "标题", "url": "https://...", "content": "摘要" }
  ]
}
```

### brave
```json
{
  "query": "搜索词",
  "results": [
    { "title": "标题", "url": "https://...", "snippet": "摘要" }
  ]
}
```

### md
```
**搜索词** 搜索结果

1. **标题**
   https://...
   > 摘要内容
```

## 注意事项

- DuckDuckGo 对高频请求有速率限制，建议 `max-results` 保持在 3-5
- 若返回空结果，稍等片刻后重试
- 搜索结果为实时抓取，反映当前网络上的最新内容
