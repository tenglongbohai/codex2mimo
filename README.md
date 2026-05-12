# codex2mimo

让 Codex CLI 用上任意 ChatCompletions API 兼容的模型。

## 原理

```
Codex (Responses API) → 本代理 (localhost:4000) → 任意模型 (ChatCompletions API)
```

Codex 新版只支持 Responses API，但很多模型只支持 ChatCompletions。这个代理做格式转换。

## ⚠️ 重要提示

**Codex 是 agentic 工具，依赖 tool calling（执行命令、读写文件、抓网页等）才能正常工作。**

- **支持 tool calling 的模型**：GPT-4o、Claude、DeepSeek-V3、Qwen2.5-72B 等 → 可以正常使用
- **不支持 tool calling 的模型**：MiMo、大部分小参数模型 → 只能对话，无法执行操作，Codex 会一步就停

如果你的模型不支持 tool calling，代理会自动注入系统提示告诉模型不要使用工具，但 Codex 的核心功能（执行命令、读写文件）将不可用。

## 推荐模型

| 模型 | Tool Calling | 价格 | 推荐度 |
|------|-------------|------|--------|
| DeepSeek-V3 | ✅ | 便宜 | ⭐⭐⭐ |
| Qwen2.5-72B | ✅ | 便宜 | ⭐⭐⭐ |
| GPT-4o | ✅ | 中等 | ⭐⭐⭐ |
| Claude 3.5 Sonnet | ✅ | 中等 | ⭐⭐⭐ |
| MiMo-v2.5 | ❌ | 便宜 | ⭐（仅对话） |

## 快速开始

### 1. 安装依赖

```bash
pip install fastapi uvicorn httpx
```

### 2. 配置

编辑 `config.json`：

```json
{
  "target_base": "https://你的API地址/v1",
  "api_key": "你的API Key",
  "default_model": "deepseek-chat",
  "port": 4000
}
```

### 3. 启动代理

```bash
python proxy.py
```

### 4. 配置 Codex

编辑 `~/.codex/config.toml`：

```toml
model_provider = "custom"
model = "deepseek-chat"

[model_providers.custom]
name = "custom"
wire_api = "responses"
requires_openai_auth = true
base_url = "http://localhost:4000"
```

### 5. 使用

打开 Codex，正常对话即可。

## 文件说明

- `proxy.py` — 代理主程序
- `config.json` — 配置文件
- `start.bat` — Windows 一键启动
- `start.sh` — Linux/Mac 一键启动
