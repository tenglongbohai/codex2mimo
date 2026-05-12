"""
codex2mimo - Responses API → ChatCompletions 转换代理
让 Codex CLI 用上任意 ChatCompletions 兼容模型
"""
import json
import uuid
import os
import httpx
from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse, JSONResponse

# 加载配置
config_path = os.path.join(os.path.dirname(__file__), "config.json")
with open(config_path, "r", encoding="utf-8") as f:
    config = json.load(f)

TARGET_BASE = config["target_base"].rstrip("/")
API_KEY = config["api_key"]
DEFAULT_MODEL = config.get("default_model", "gpt-4o")
PORT = config.get("port", 4000)

app = FastAPI()
http_client = httpx.AsyncClient(timeout=120)


def responses_to_chat(body: dict) -> dict:
    """Responses API → ChatCompletions"""
    messages = []
    if "instructions" in body:
        messages.append({"role": "system", "content": body["instructions"]})

    # 告诉模型不要用工具（不支持 tool calling 的模型需要这个）
    messages.append({"role": "system", "content": "IMPORTANT: You do NOT have access to any tools (web_fetch, execute_bash, etc). Do NOT output <tool_call> or <tool_call> tags. Respond with plain text only. If you need information, just say you cannot access external resources."})

    inp = body.get("input", "")
    if isinstance(inp, str):
        if inp.strip():
            messages.append({"role": "user", "content": inp})
    elif isinstance(inp, list):
        for item in inp:
            if isinstance(item, str):
                if item.strip():
                    messages.append({"role": "user", "content": item})
            elif isinstance(item, dict):
                role = item.get("role", "user")
                content = item.get("content", "")
                if isinstance(content, list):
                    texts = []
                    for c in content:
                        if isinstance(c, dict):
                            if c.get("type") in ("output_text", "input_text"):
                                texts.append(c.get("text", ""))
                        elif isinstance(c, str):
                            texts.append(c)
                    content = " ".join(texts)
                # 跳过包含 tool_call 的 assistant 消息
                if role == "assistant" and ("<tool_call>" in str(content) or "function=" in str(content)):
                    continue
                if content:
                    messages.append({"role": role, "content": content})

    if not messages:
        messages.append({"role": "user", "content": "Hello"})

    chat_body = {
        "model": body.get("model", DEFAULT_MODEL),
        "messages": messages,
        "stream": body.get("stream", False),
    }
    for key, target in [("max_output_tokens", "max_tokens"), ("temperature", "temperature"), ("top_p", "top_p")]:
        if key in body:
            chat_body[target] = body[key]
    return chat_body


def sse(event_type: str, data: dict) -> str:
    return f"event: {event_type}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


@app.post("/responses")
async def handle_responses(request: Request):
    body = await request.json()
    chat_body = responses_to_chat(body)
    stream = chat_body.get("stream", False)
    resp_id = f"resp_{uuid.uuid4().hex[:12]}"
    msg_id = f"{resp_id}_msg"
    headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}

    if stream:
        async def stream_gen():
            full_text = ""
            usage = {}
            try:
                async with http_client.stream("POST", f"{TARGET_BASE}/chat/completions", json=chat_body, headers=headers) as resp:
                    yield sse("response.created", {"type": "response.created", "response": {"id": resp_id, "object": "response", "status": "in_progress", "model": chat_body["model"], "output": []}})
                    yield sse("response.output_item.add", {"type": "response.output_item.add", "output_index": 0, "item": {"type": "message", "id": msg_id, "role": "assistant", "content": [], "status": "in_progress"}})
                    yield sse("response.content_part.add", {"type": "response.content_part.add", "output_index": 0, "content_index": 0, "part": {"type": "output_text", "text": "", "annotations": []}})

                    async for line in resp.aiter_lines():
                        if not line.startswith("data: "):
                            continue
                        data_str = line[6:].strip()
                        if data_str == "[DONE]":
                            break
                        try:
                            chunk = json.loads(data_str)
                            token = chunk.get("choices", [{}])[0].get("delta", {}).get("content", "")
                            if token:
                                full_text += token
                                yield sse("response.output_text.delta", {"type": "response.output_text.delta", "output_index": 0, "content_index": 0, "delta": token})
                            if "usage" in chunk:
                                usage = chunk["usage"]
                        except (json.JSONDecodeError, IndexError, KeyError):
                            continue

                    yield sse("response.output_text.done", {"type": "response.output_text.done", "output_index": 0, "content_index": 0, "text": full_text})
                    yield sse("response.output_item.done", {"type": "response.output_item.done", "output_index": 0, "item": {"type": "message", "id": msg_id, "role": "assistant", "content": [{"type": "output_text", "text": full_text, "annotations": []}], "status": "completed"}})
                    yield sse("response.completed", {"type": "response.completed", "response": {"id": resp_id, "object": "response", "status": "completed", "model": chat_body["model"], "output": [{"type": "message", "id": msg_id, "role": "assistant", "content": [{"type": "output_text", "text": full_text, "annotations": []}]}], "usage": usage}})
            except Exception as e:
                yield sse("error", {"type": "error", "error": {"message": str(e), "type": "proxy_error"}})

        return StreamingResponse(stream_gen(), media_type="text/event-stream", headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})
    else:
        resp = await http_client.post(f"{TARGET_BASE}/chat/completions", json=chat_body, headers=headers)
        chat_resp = resp.json()
        if "error" in chat_resp:
            return JSONResponse({"error": chat_resp["error"]}, status_code=500)
        content = chat_resp.get("choices", [{}])[0].get("message", {}).get("content", "")
        return {"id": resp_id, "object": "response", "created_at": chat_resp.get("created", 0), "model": chat_body["model"], "output": [{"type": "message", "id": msg_id, "role": "assistant", "content": [{"type": "output_text", "text": content, "annotations": []}]}], "usage": chat_resp.get("usage", {}), "status": "completed"}


@app.get("/models")
async def list_models():
    return {"object": "list", "data": [{"id": DEFAULT_MODEL, "object": "model", "owned_by": "custom"}]}


@app.get("/health")
async def health():
    return {"status": "ok", "target": TARGET_BASE, "model": DEFAULT_MODEL}


if __name__ == "__main__":
    import uvicorn
    print(f"codex2mimo 代理启动: http://localhost:{PORT}")
    print(f"转发到: {TARGET_BASE}")
    print(f"模型: {DEFAULT_MODEL}")
    uvicorn.run(app, host="0.0.0.0", port=PORT)
