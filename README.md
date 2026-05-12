# codex2mimo

让 Codex CLI 用上任意 ChatCompletions API 兼容的模型（MiMo、DeepSeek、Qwen 等）。

## 原理

```
Codex (Responses API) → 本代理 (localhost:4000) → 任意模型 (ChatCompletions API)
```

Codex 新版只支持 Responses API，但很多模型只支持 ChatCompletions。这个代理做格式转换。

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
  "default_model": "模型名",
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
model = "模型名"

[model_providers.custom]
name = "custom"
wire_api = "responses"
requires_openai_auth = true
base_url = "http://localhost:4000"
```

### 5. 使用

打开 Codex，正常对话即可。

## 支持的模型

只要提供 ChatCompletions API 的模型都能用：
- MiMo (小米)
- DeepSeek
- Qwen (通义千问)
- GLM (智谱)
- Claude (通过 Anthropic API)
- GPT (通过 OpenAI API)
- 任何 OpenAI 兼容 API

## 文件说明

- `proxy.py` — 代理主程序
- `config.json` — 配置文件
- `start.bat` — Windows 一键启动
- `start.sh` — Linux/Mac 一键启动
