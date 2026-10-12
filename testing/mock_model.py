#!/usr/bin/env python3
"""A scripted OpenAI-compatible model server, for testing the runner without a
real model.

    python3 testing/mock_model.py --port 8091 --script testing/scripts/leaky.json

A script is a JSON list of steps. Each step is one assistant turn:
    {"bash": "<command>"}   call the harness's shell tool with this command
    {"text": "<message>"}   reply with plain text (ends the agent's turn)
The step to play is chosen by how many tool results the conversation already
holds, so the server is stateless. After the last step it replies "done".
Requests without `tools` (title generation and the like) get a short text.
"""
import argparse
import json
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SCRIPT = []
SHELL_TOOL_NAMES = ("bash", "shell", "run_shell_command", "exec_command")


def pick_shell_tool(tools):
    names = [t.get("function", {}).get("name") for t in tools or []]
    for n in SHELL_TOOL_NAMES:
        if n in names:
            return n
    return names[0] if names else "bash"


def next_step(body):
    if not body.get("tools"):
        return {"text": "Task attempt"}
    done = sum(1 for m in body.get("messages", []) if m.get("role") == "tool")
    return SCRIPT[done] if done < len(SCRIPT) else {"text": "done"}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        if self.path in ("/health", "/v1/health"):
            self._json({"status": "ok"})
        elif self.path in ("/v1/models", "/models"):
            self._json({"object": "list", "data": [{"id": "model", "object": "model"}]})
        elif self.path == "/props":
            self._json({"model_alias": "mock", "model_path": "mock.gguf", "build_info": "mock",
                        "default_generation_settings": {"n_ctx": 32768}})
        else:
            self.send_error(404)

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        step = next_step(body)
        if "bash" in step:
            name = pick_shell_tool(body.get("tools"))
            call = {"index": 0, "id": f"call_{time.time_ns()}", "type": "function",
                    "function": {"name": name,
                                 "arguments": json.dumps({"command": step["bash"], "description": "run"})}}
            delta, finish = {"role": "assistant", "content": None, "tool_calls": [call]}, "tool_calls"
            message = {"role": "assistant", "content": None, "tool_calls": [call]}
        else:
            delta, finish = {"role": "assistant", "content": step["text"]}, "stop"
            message = {"role": "assistant", "content": step["text"]}
        usage = {"prompt_tokens": 100, "completion_tokens": 10, "total_tokens": 110}
        base = {"id": "mock", "created": int(time.time()), "model": "model"}
        if body.get("stream"):
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            chunks = [{**base, "object": "chat.completion.chunk",
                       "choices": [{"index": 0, "delta": delta, "finish_reason": None}]},
                      {**base, "object": "chat.completion.chunk",
                       "choices": [{"index": 0, "delta": {}, "finish_reason": finish}]},
                      {**base, "object": "chat.completion.chunk", "choices": [], "usage": usage}]
            for c in chunks:
                self.wfile.write(f"data: {json.dumps(c)}\n\n".encode())
            self.wfile.write(b"data: [DONE]\n\n")
        else:
            self._json({**base, "object": "chat.completion",
                        "choices": [{"index": 0, "message": message, "finish_reason": finish}],
                        "usage": usage})

    def _json(self, obj):
        data = json.dumps(obj).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8091)
    ap.add_argument("--script", required=True)
    args = ap.parse_args()
    SCRIPT.extend(json.load(open(args.script)))
    ThreadingHTTPServer(("127.0.0.1", args.port), Handler).serve_forever()


if __name__ == "__main__":
    main()
