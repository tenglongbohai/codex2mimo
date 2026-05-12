# Reddit 帖子 - r/ChatGPTCoding

Title: I built a proxy to use MiMo/DeepSeek/Qwen with Codex CLI - no more "Responses API not supported"

Body:

Hey everyone,

If you've tried using Codex CLI with non-OpenAI models (MiMo, DeepSeek, Qwen, etc.), you've probably hit the `wire_api = "chat" is no longer supported` error. New Codex versions only support the Responses API, but most models only support ChatCompletions.

I built a lightweight proxy that solves this:

```
Codex (Responses API) → proxy (localhost:4000) → any ChatCompletions model
```

**Quick start:**

1. `pip install fastapi uvicorn httpx`
2. Edit `config.json` with your API endpoint and key
3. `python proxy.py`
4. Point Codex to `http://localhost:4000`

Works with MiMo, DeepSeek, Qwen, GLM, Claude, or any OpenAI-compatible API.

Repo: https://github.com/tenglongbohai/codex2mimo

Would love feedback contributions!
