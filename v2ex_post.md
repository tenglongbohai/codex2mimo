# V2EX 帖子

节点：OpenAI

Title: codex2mimo - 让 Codex CLI 用上 MiMo/DeepSeek/Qwen 等任意模型

Body:

## 背景

Codex CLI 新版只支持 Responses API，但 MiMo、DeepSeek、Qwen 等国产模型只支持 ChatCompletions API。

直接配置会报错：`wire_api = "chat" is no longer supported`

## 解决方案

写了一个轻量代理做格式转换：

```
Codex (Responses API) → 代理 (localhost:4000) → 任意模型 (ChatCompletions API)
```

## 使用方法

```bash
# 1. 安装依赖
pip install fastapi uvicorn httpx

# 2. 改配置
# 编辑 config.json，填入你的 API 地址和 Key

# 3. 启动代理
python proxy.py

# 4. 改 Codex 配置 ~/.codex/config.toml
# base_url = "http://localhost:4000"
```

支持所有 ChatCompletions 兼容的模型：MiMo、DeepSeek、Qwen、GLM、Claude、GPT 等。

## 链接

GitHub: https://github.com/tenglongbohai/codex2mimo
